"""
Real point-in-time macro-regime classification (Phase 8).

Replaces the hardcoded year-substring-bucketed macro data in
`data_fetcher.py::fetch_macro_data` (same VIX/CAPE/CPI number for an entire
year, e.g. every date containing "2021" or "2022" got identical values) with
real point-in-time series:

- `fed_funds_rate`         <- FRED FEDFUNDS (real, live through present)
- `cpi_inflation_rate`     <- FRED CPIAUCSL, YoY computed from the real index
- `yield_spread_10y_2y`    <- FRED T10Y2Y (real, live)
- `recession_indicator`    <- FRED USREC (real NBER-dated recession flag; the US
                             recession test reads the real-time Chauvet-Piger
                             probability, RECPROUSM156N -- see _recession_read)
- `vix_index`               <- real ^VIX daily close via the existing
                               DirectYahooChartFetcher live-fetch path
- `shiller_cape_pe`         <- Yale/Shiller's public ie_data.xls monthly
                               series (real, but genuinely lags live —
                               honestly tagged STALE_CARRIED_FORWARD past
                               ~45 days of real staleness, never fabricated)

`classify_macro_regime(as_of_date)` turns these into one of
{EXPANSION, BOOM, STAGFLATION, RECESSION, CRISIS}, or no regime when an input
a test needs was not measured.
"""

import html
import io
import logging
import math
import os
import re
import time
from bisect import bisect_right
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, Iterator, List, Optional, Tuple

import pandas as pd
import requests
from . import alfred, http_breaker

from .frames import datetime_index, ymd
from .sqlite_cache import GLOBAL_DIRECT_FETCHER, GLOBAL_DUCKDB_CACHE

# The KRBN cache helpers below log through this; it was referenced but never
# defined, so a disk-cache read error raised NameError instead of logging.
logger = logging.getLogger(__name__)

# FRED gets no custom User-Agent: requests' default, as its other two callers
# (fundamentals_history, autonomous_discovery) always sent. On 2026-10-06 the
# made-up admin@hommanalyst.org was taken out and the header became
# "AI_Stock_Analyst research"; FRED's edge refuses that -- and every custom name
# tried, and a browser string -- without an answer, so each request sat out its
# read timeout and a cold run took hours. FRED asks for no contact.

FRED_SERIES_IDS = {
    "fed_funds_rate": "FEDFUNDS",
    "cpi_index": "CPIAUCSL",
    "yield_spread_10y_2y": "T10Y2Y",
    "recession_indicator": "USREC",              # binary NBER-dated flag, used for regime classification
    "recession_probability": "RECPROUSM156N",     # real smoothed (Chauvet-Piger) probability, 0-100 scale
    "real_gdp_growth": "A191RL1Q225SBEA",         # real GDP % change, quarterly SAAR
    "m2_money_supply": "M2SL",                    # level (index), YoY computed the same way as CPI
    # Fed total assets, weekly (Wednesday level, millions USD): asset
    # purchases (QE), the instrument a policy rate at its floor leaves --
    # course-pdf-28 S3.2, "Geldpolitik und Instrumente der Zentralbanken".
    "central_bank_assets": "WALCL",
    "ppi_commodities": "PPIACO",                  # Producer Price Index, All Commodities -- real proxy for "commodity input inflation"
    # Fix-Design Phase 3, Factor 1 (Sector Wind) rebuild -- two real series the
    # course names (course-pdf-34.pdf S.9, F1 question list) that this codebase
    # previously lacked entirely. Both verified live against the real FRED
    # fredgraph.csv endpoint before use (not guessed):
    "business_inventories": "BUSINV",             # Total Business Inventories (Census/FRED, level, $M, monthly) -- verified live, 414 obs through 2026-06
    "consumer_sentiment": "UMCSENT",               # University of Michigan: Consumer Sentiment Index (real, monthly) -- verified live, 674 obs through 2026-06
    # Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild --
    # the spec's own defense-sector demand-driver example ("government
    # outlays / defense spending trend"). Real FRED series, verified live
    # against the real fredgraph.csv endpoint (quarterly $B, through 2026-04).
    "defense_spending": "FDEFX",                   # Federal Government National Defense Consumption Expenditures & Gross Investment
    # Fix-Design Phase 3, Factor 4 (Key Correlations) rebuild -- the one
    # genuinely missing series among the five course-named drivers (GDP/M2/
    # CPI/consumer-sentiment already fetched above for F1/F2; the 10Y yield
    # LEVEL itself was not, only its 10Y-2Y SPREAD via yield_spread_10y_2y).
    # DGS10 is already fetched elsewhere in this codebase for a different
    # purpose (fundamentals_history.py's WACC risk-free rate), but that
    # module's fetch has no full-history point-in-time-series machinery
    # reusable here -- this reuses the SAME real FRED series ID through this
    # module's own already-established fetch_fred_full_series/get_point_in_
    # time_fred_value machinery instead of a third parallel DGS10 fetcher.
    "treasury_10y_yield": "DGS10",
    # Fix-Design Phase 3, Factor 5 (Key Bandranges & Mean Reversion) rebuild
    # (course-pdf-34.pdf S4.1, "Corrected finding #4" -- see the module
    # comment block above `MIN_ZSCORE_OBSERVATIONS` below for the full
    # citation). Real, freely-available, no-API-key FRED series, verified
    # live against the real fredgraph.csv endpoint before use. Since
    # 2026-10-25 the Buffett-Ratio is built here too, from the Z1 equities
    # below and nominal GDP (see BUFFETT-RATIO below).
    "corp_equities_value": "NCBEILQ027S",          # Nonfinancial Corporate Business; Corporate Equities; Liability, Level ($M, quarterly) -- Q-Ratio numerator (replaces the DISCONTINUED MVEONWMVBSNNCB mnemonic, same real series, same title)
    "nonfin_corp_total_assets": "TABSNNCB",        # Nonfinancial Corporate Business; Total Assets, Level ($M, quarterly) -- Q-Ratio replacement-cost net-worth input
    "nonfin_corp_total_liabilities": "TLBSNNCB",   # Nonfinancial Corporate Business; Total Liabilities, Level ($M, quarterly) -- Q-Ratio replacement-cost net-worth input
    "nominal_gdp": "GDP",                          # Gross Domestic Product ($B, seasonally adjusted annual rate, quarterly) -- the Buffett-Ratio's and the corporate profit share's denominator (2026-10-25)
    # Fix-Design Phase 3, Factor 8 (Global Cost Trends) rebuild
    # (course-pdf-34.pdf S4.1): the spec's real "labour" term ("Employment
    # Cost Index"). Verified live against the real FRED fredgraph.csv
    # endpoint before use (not guessed): ECIALLCIV is a real quarterly
    # index ("Employment Cost Index: Total Compensation for All Civilian
    # Workers"), observations verified live through 2026-04. No equivalent
    # series existed anywhere in FRED_SERIES_IDS before this rebuild.
    "employment_cost_index": "ECIALLCIV",
    # Fix-Design Phase 3, Factor 10 (Ideology & Leadership / ESG) rebuild
    # (course-pdf-34.pdf S4.1): the spec's real "green-subsidy series"
    # input. ENGINEERING JUDGMENT CALL substitution, NOT a course citation
    # -- see get_point_in_time_green_subsidy_proxy_yoy's own docstring below
    # for the full citation and honest-proxy disclosure (no free FRED series
    # publishes government green-energy subsidy dollars directly; this is
    # the closest real, verifiable, no-API-key proxy this codebase could
    # find). "Total Construction Spending: Power in the United States"
    # (Census Bureau Construction Put-in-Place data, published via FRED) --
    # verified live against the real FRED fredgraph.csv endpoint before use:
    # real monthly $M series, observations verified live through 2026-06.
    "power_construction_spending": "TLPWRCONS",
    # Added for Factor 1's direction-of-travel read. Homm's own step-1 questions
    # name unemployment, order books ("Wie entwickelt sich die Auftragslage der
    # Unternehmen?") and corporate profit margins, and none of the three had a
    # series here. NEWORDER is nondefense capital goods excluding aircraft, the
    # standard leading order-book series.
    "unemployment_rate": "UNRATE",
    "manufacturers_new_orders": "NEWORDER",
    "corporate_profits_after_tax": "CP",
}

# Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild -- real
# World Bank annual indicator codes for the sector demand-drivers the course
# spec names that have no FRED equivalent (course-pdf-34.pdf S4.1: healthcare
# -> 65+ cohort growth, consumer/default -> population growth, tech ->
# internet penetration). Country code "WLD" is the World Bank's real World
# aggregate. Verified live against the real World Bank API before use (not
# guessed) -- see `get_point_in_time_world_bank_*` docstrings below for the
# real anchor values observed at verification time.
WORLD_BANK_INDICATOR_IDS = {
    "population_growth": "SP.POP.GROW",           # Population growth (annual %) -- consumer/default driver
    "elderly_population_total": "SP.POP.65UP.TO",  # Population ages 65 and above, total (count) -- healthcare driver, YoY derived (WB has no direct "65+ growth rate" series)
    "internet_penetration": "IT.NET.USER.ZS",      # Individuals using the Internet (% of population) -- tech driver
    # Fix-Design Phase 3, Factor 9 (Government Involvement) rebuild
    # (course-pdf-34.pdf S4.1): real central-government debt-to-GDP,
    # per-COUNTRY (not hardcoded "US" like the field this replaces,
    # `fetch_world_bank_gov_expenditure` in data_fetcher.py). Verified live
    # against the real World Bank API before use: real coverage for US
    # (2015-2024), GB, CA, IN, AU, CH; genuinely SPARSE/empty for some other
    # countries (e.g. DE has only a single real 1990 print, FR/JP/CN have
    # none at all in this specific WDI indicator) -- an honest real-data gap
    # this codebase reports via debt_to_gdp_provenance="UNAVAILABLE" rather
    # than fabricating a plausible-looking figure for those countries.
    "debt_to_gdp": "GC.DOD.TOTL.GD.ZS",            # Central government debt, total (% of GDP) -- Factor 9 driver
}

# ---------------------------------------------------------------------------
# THE COMPANY IS SCORED AGAINST THE ECONOMY IT OPERATES IN
#
# Every series above is a US series, and until 2026-09-09 a German company was
# scored on them. Stroeer (SAX.DE) sells German billboard space, and the engine
# read US GDP 3.4%, US unemployment 3.7% and UMCSENT 97.2 and called it an
# expansion. His method asks about the economy the industry operates in -- the
# "Branche, Industrie oder lokalen Volkswirtschaft" (course-pdf-34.pdf S4.1.6
# p.13). (Rule 5, 2026-10-18: this note used to cite one held-out case's score
# and sources as the reason.)
#
# THE EXCEPTION HE STATES HIMSELF. At 3.4 he keeps the US series for CORRELATION
# structure: "Dies laesst sich auch vom amerikanischen in den deutschen Markt
# uebertragen." So correlation work stays on the US series; only LEVEL
# indicators -- growth, inflation, employment, policy rates, sentiment -- follow
# the company's own economy.
#
# Every id below was verified live against the real fredgraph.csv endpoint on
# 2026-09-09 before being added, per this module's existing convention. Two are
# deliberately absent rather than guessed: euro-area M2 (MYAGM2EZM196N) is
# DISCONTINUED at 2017-03 and so cannot serve a 2019 question, and there is no
# published German 10Y-2Y spread series -- the term spread is derived from the
# real 10Y and 3-month prints instead. A field with no national series degrades
# to UNAVAILABLE; it never silently falls back to the US number, which is the
# whole bug this map exists to fix.
# ---------------------------------------------------------------------------

FRED_SERIES_IDS_BY_COUNTRY: Dict[str, Dict[str, str]] = {
    "DE": {
        "real_gdp_growth": "CLVMNACSCAB1GQDE",   # real GDP, chained volume, quarterly -- 142 obs 1991-01..2026-04
        "unemployment_rate": "LRHUTTTTDEM156S",  # harmonised unemployment rate -- 426 obs 1991-01..2026-06
        "cpi_index": "DEUCPIALLMINMEI",          # CPI all items -- 843 obs 1955-01..2025-03
        "fed_funds_rate": "ECBDFR",              # ECB deposit facility rate -- 10113 obs 1999-01..2026-09
        "treasury_10y_yield": "IRLTLT01DEM156N", # 10y government bond yield -- 842 obs 1956-05..2026-06
        "short_rate_3m": "IR3TIB01DEM156N",      # 3-month interbank -- 798 obs 1960-01..2026-06
        "consumer_sentiment": "CSCICP03DEM665S", # OECD consumer opinion survey -- 613 obs 1973-01..2024-01
        "manufacturers_new_orders": "DEUPROMANMISMEI",  # manufacturing production/orders -- 889 obs 1950-01..2024-01
        "recession_indicator": "DEUREC",         # OECD-based recession indicator -- 752 obs 1960-02..2022-09
        "business_confidence": "BSCICP03DEM665S",# OECD business opinion survey -- 734 obs 1962-12..2024-01
        "central_bank_assets": "ECBASSETSW",     # Eurosystem consolidated total assets, weekly
        "m2_money_supply": "MABMM301EZM189S",    # the euro area's M3, as for every euro country (2026-10-25)
        # OECD hourly earnings, manufacturing, index 2015=100, seasonally
        # adjusted, quarterly -- 1957-Q1..2026-Q2, ALFRED vintages from
        # 2011-05-09 (verified 2026-10-25 against the FRED API: as published
        # on 2019-05-28 its latest quarter was 2018-Q4). The German counterpart
        # of the ECI below: Factor 8's wage term for a German listing.
        "employment_cost_index": "DEUHOUREAQISMEI",
    },
    # EVERY OTHER COUNTRY OF THE EXCHANGE TABLE (2026-10-25, Rule 6). The same
    # fields by the OECD's, Eurostat's and the IMF's own series codes on FRED,
    # each filled in with the country's code -- one rule, not a list chosen for
    # anyone: LRHUTTTT{cc}M156S unemployment, {ccc}CPIALLMINMEI prices,
    # IRLTLT01{cc}M156N the 10-year yield, IR3TIB01{cc}M156N the 3-month rate,
    # CSCICP03 / BSCICP03{cc}M665S consumer and business confidence,
    # {ccc}PROMANMISMEI manufacturing production, {ccc}REC the OECD's recession
    # indicator, {ccc}HOUREAQISMEI or LCEAMN01{cc}Q661S hourly earnings in
    # manufacturing, MABMM301{cc}M189S broad money, IRSTCB01{cc}M156N the
    # central bank's rate; real GDP from Eurostat (CLVMNACSCAB1GQ{cc}) for the
    # EU and EEA, else the IMF's (NGDPRSAXDC{cc}Q). A euro country takes the
    # ECB's deposit rate and balance sheet, the euro area's M3 and, without a
    # national one, its 3-month rate. Generated by applying the codes to every
    # country and keeping those FRED has (probed 2026-10-25; each has ALFRED
    # vintages from 2019 or earlier, the IMF's GDP from 2021-06-14, before
    # which today's file is read under the period-end rule). A field FRED
    # does not carry for a country is absent and reads UNAVAILABLE -- Hong
    # Kong and Singapore have none.
    "AT": {
        "real_gdp_growth": "CLVMNACSCAB1GQAT",
        "unemployment_rate": "LRHUTTTTATM156S",
        "cpi_index": "AUTCPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01ATM156N",
        "short_rate_3m": "IR3TIB01EZM156N",
        "consumer_sentiment": "CSCICP03ATM665S",
        "business_confidence": "BSCICP03ATM665S",
        "manufacturers_new_orders": "AUTPROMANMISMEI",
        "recession_indicator": "AUTREC",
        "employment_cost_index": "LCEAMN01ATQ661S",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "AU": {
        "real_gdp_growth": "NGDPRSAXDCAUQ",
        "unemployment_rate": "LRHUTTTTAUM156S",
        "cpi_index": "AUSCPIALLQINMEI",
        "treasury_10y_yield": "IRLTLT01AUM156N",
        "short_rate_3m": "IR3TIB01AUM156N",
        "consumer_sentiment": "CSCICP03AUM665S",
        "business_confidence": "BSCICP03AUM665S",
        "manufacturers_new_orders": "AUSPROMANQISMEI",
        "recession_indicator": "AUSREC",
        "employment_cost_index": "LCEAMN01AUQ661S",
        "m2_money_supply": "MABMM301AUM189S",
    },
    "BE": {
        "real_gdp_growth": "CLVMNACSCAB1GQBE",
        "unemployment_rate": "LRHUTTTTBEM156S",
        "cpi_index": "BELCPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01BEM156N",
        "short_rate_3m": "IR3TIB01BEM156N",
        "consumer_sentiment": "CSCICP03BEM665S",
        "business_confidence": "BSCICP03BEM665S",
        "manufacturers_new_orders": "BELPROMANMISMEI",
        "recession_indicator": "BELREC",
        "employment_cost_index": "LCEAMN01BEQ661S",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "BR": {
        "real_gdp_growth": "NGDPRSAXDCBRQ",
        "unemployment_rate": "LRUNTTTTBRM156S",
        "cpi_index": "BRACPIALLMINMEI",
        "fed_funds_rate": "IRSTCB01BRM156N",
        "consumer_sentiment": "CSCICP03BRM665S",
        "business_confidence": "BSCICP03BRM665S",
        "manufacturers_new_orders": "BRAPROMANMISMEI",
        "recession_indicator": "BRAREC",
        "m2_money_supply": "MABMM301BRM189S",
    },
    "CA": {
        "real_gdp_growth": "NGDPRSAXDCCAQ",
        "unemployment_rate": "LRHUTTTTCAM156S",
        "cpi_index": "CANCPIALLMINMEI",
        "fed_funds_rate": "IRSTCB01CAM156N",
        "treasury_10y_yield": "IRLTLT01CAM156N",
        "short_rate_3m": "IR3TIB01CAM156N",
        "consumer_sentiment": "CSCICP03CAM665S",
        "manufacturers_new_orders": "CANPROMANMISMEI",
        "recession_indicator": "CANREC",
        "employment_cost_index": "CANHOUREAQISMEI",
        "m2_money_supply": "MABMM301CAM189S",
    },
    "CH": {
        "real_gdp_growth": "CLVMNACSCAB1GQCH",
        "unemployment_rate": "LRUNTTTTCHQ156S",
        "cpi_index": "CHECPIALLMINMEI",
        "treasury_10y_yield": "IRLTLT01CHM156N",
        "short_rate_3m": "IR3TIB01CHM156N",
        "consumer_sentiment": "CSCICP03CHM665S",
        "business_confidence": "BSCICP03CHM665S",
        "manufacturers_new_orders": "CHEPROMANQISMEI",
        "recession_indicator": "CHEREC",
        "m2_money_supply": "MABMM301CHM189S",
    },
    "DK": {
        "real_gdp_growth": "CLVMNACSCAB1GQDK",
        "unemployment_rate": "LRHUTTTTDKM156S",
        "cpi_index": "DNKCPIALLMINMEI",
        "fed_funds_rate": "IRSTCB01DKM156N",
        "treasury_10y_yield": "IRLTLT01DKM156N",
        "short_rate_3m": "IR3TIB01DKM156N",
        "consumer_sentiment": "CSCICP03DKM665S",
        "business_confidence": "BSCICP03DKM665S",
        "manufacturers_new_orders": "DNKPROMANMISMEI",
        "recession_indicator": "DNKREC",
        "employment_cost_index": "DNKHOUREAQISMEI",
        "m2_money_supply": "MABMM301DKM189S",
    },
    "ES": {
        "real_gdp_growth": "CLVMNACSCAB1GQES",
        "unemployment_rate": "LRHUTTTTESM156S",
        "cpi_index": "ESPCPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01ESM156N",
        "short_rate_3m": "IR3TIB01ESM156N",
        "consumer_sentiment": "CSCICP03ESM665S",
        "business_confidence": "BSCICP03ESM665S",
        "manufacturers_new_orders": "ESPPROMANMISMEI",
        "recession_indicator": "ESPREC",
        "employment_cost_index": "LCEAMN01ESQ661S",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "FI": {
        "real_gdp_growth": "CLVMNACSCAB1GQFI",
        "unemployment_rate": "LRHUTTTTFIM156S",
        "cpi_index": "FINCPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01FIM156N",
        "short_rate_3m": "IR3TIB01FIM156N",
        "consumer_sentiment": "CSCICP03FIM665S",
        "business_confidence": "BSCICP03FIM665S",
        "manufacturers_new_orders": "FINPROMANMISMEI",
        "recession_indicator": "FINREC",
        "employment_cost_index": "FINHOUREAQISMEI",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "FR": {
        "real_gdp_growth": "CLVMNACSCAB1GQFR",
        "unemployment_rate": "LRHUTTTTFRM156S",
        "cpi_index": "FRACPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01FRM156N",
        "short_rate_3m": "IR3TIB01FRM156N",
        "consumer_sentiment": "CSCICP03FRM665S",
        "business_confidence": "BSCICP03FRM665S",
        "manufacturers_new_orders": "FRAPROMANMISMEI",
        "recession_indicator": "FRAREC",
        "employment_cost_index": "LCEAMN01FRQ661S",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "GB": {
        "real_gdp_growth": "NGDPRSAXDCGBQ",
        "unemployment_rate": "LRHUTTTTGBM156S",
        "cpi_index": "GBRCPIALLMINMEI",
        "treasury_10y_yield": "IRLTLT01GBM156N",
        "short_rate_3m": "IR3TIB01GBM156N",
        "consumer_sentiment": "CSCICP03GBM665S",
        "business_confidence": "BSCICP03GBM665S",
        "manufacturers_new_orders": "GBRPROMANMISMEI",
        "recession_indicator": "GBRREC",
        "employment_cost_index": "LCEAMN01GBQ661S",
        "m2_money_supply": "MABMM301GBM189S",
    },
    "IN": {
        "cpi_index": "INDCPIALLMINMEI",
        "fed_funds_rate": "IRSTCB01INM156N",
        "business_confidence": "BSCICP03INM665S",
        "manufacturers_new_orders": "INDPROMANMISMEI",
        "recession_indicator": "INDREC",
        "m2_money_supply": "MABMM301INM189S",
    },
    "IT": {
        "real_gdp_growth": "CLVMNACSCAB1GQIT",
        "unemployment_rate": "LRHUTTTTITM156S",
        "cpi_index": "ITACPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01ITM156N",
        "short_rate_3m": "IR3TIB01ITM156N",
        "consumer_sentiment": "CSCICP03ITM665S",
        "business_confidence": "BSCICP03ITM665S",
        "manufacturers_new_orders": "ITAPROMANMISMEI",
        "recession_indicator": "ITAREC",
        "employment_cost_index": "LCEAMN01ITQ661S",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "JP": {
        "real_gdp_growth": "NGDPRSAXDCJPQ",
        "unemployment_rate": "LRHUTTTTJPM156S",
        "cpi_index": "JPNCPIALLMINMEI",
        "fed_funds_rate": "IRSTCB01JPM156N",
        "treasury_10y_yield": "IRLTLT01JPM156N",
        "short_rate_3m": "IR3TIB01JPM156N",
        "consumer_sentiment": "CSCICP03JPM665S",
        "business_confidence": "BSCICP03JPM665S",
        "manufacturers_new_orders": "JPNPROMANMISMEI",
        "recession_indicator": "JPNREC",
        "employment_cost_index": "LCEAMN01JPQ661S",
        "m2_money_supply": "MABMM301JPM189S",
    },
    "KR": {
        "real_gdp_growth": "NGDPRSAXDCKRQ",
        "unemployment_rate": "LRHUTTTTKRM156S",
        "cpi_index": "KORCPIALLMINMEI",
        "treasury_10y_yield": "IRLTLT01KRM156N",
        "short_rate_3m": "IR3TIB01KRM156N",
        "consumer_sentiment": "CSCICP03KRM665S",
        "business_confidence": "BSCICP03KRM665S",
        "manufacturers_new_orders": "KORPROMANMISMEI",
        "recession_indicator": "KORREC",
        "employment_cost_index": "LCEAMN01KRQ661S",
        "m2_money_supply": "MABMM301KRM189S",
    },
    "NL": {
        "real_gdp_growth": "CLVMNACSCAB1GQNL",
        "unemployment_rate": "LRHUTTTTNLM156S",
        "cpi_index": "NLDCPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01NLM156N",
        "short_rate_3m": "IR3TIB01NLM156N",
        "consumer_sentiment": "CSCICP03NLM665S",
        "business_confidence": "BSCICP03NLM665S",
        "manufacturers_new_orders": "NLDPROMANMISMEI",
        "employment_cost_index": "LCEAMN01NLQ661S",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "NO": {
        "real_gdp_growth": "CLVMNACSCAB1GQNO",
        "unemployment_rate": "LRHUTTTTNOM156S",
        "cpi_index": "NORCPIALLMINMEI",
        "treasury_10y_yield": "IRLTLT01NOM156N",
        "short_rate_3m": "IR3TIB01NOM156N",
        "business_confidence": "BSCICP03NOM665S",
        "manufacturers_new_orders": "NORPROMANMISMEI",
        "recession_indicator": "NORREC",
        "employment_cost_index": "NORHOUREAQISMEI",
        "m2_money_supply": "MABMM301NOM189S",
    },
    "PT": {
        "real_gdp_growth": "CLVMNACSCAB1GQPT",
        "unemployment_rate": "LRHUTTTTPTM156S",
        "cpi_index": "PRTCPIALLMINMEI",
        "fed_funds_rate": "ECBDFR",
        "treasury_10y_yield": "IRLTLT01PTM156N",
        "short_rate_3m": "IR3TIB01PTM156N",
        "consumer_sentiment": "CSCICP03PTM665S",
        "business_confidence": "BSCICP03PTM665S",
        "manufacturers_new_orders": "PRTPROMANMISMEI",
        "recession_indicator": "PRTREC",
        "employment_cost_index": "PRTHOUREAQISMEI",
        "m2_money_supply": "MABMM301EZM189S",
        "central_bank_assets": "ECBASSETSW",
    },
    "SE": {
        "real_gdp_growth": "CLVMNACSCAB1GQSE",
        "unemployment_rate": "LRHUTTTTSEM156S",
        "cpi_index": "SWECPIALLMINMEI",
        "treasury_10y_yield": "IRLTLT01SEM156N",
        "short_rate_3m": "IR3TIB01SEM156N",
        "consumer_sentiment": "CSCICP03SEM665S",
        "business_confidence": "BSCICP03SEM665S",
        "manufacturers_new_orders": "SWEPROMANMISMEI",
        "recession_indicator": "SWEREC",
        "employment_cost_index": "SWEHOUREAQISMEI",
        "m2_money_supply": "MABMM301SEM189S",
    },
}

# Fields that describe an ECONOMY and must follow the company's own country.
# Anything not listed here (correlation inputs, market-wide valuation
# composites like CAPE or the Buffett ratio) stays on the US/global series by
# design -- those are properties of the market being hedged against, not of the
# company's home economy.
COUNTRY_SCOPED_FIELDS = frozenset({
    "real_gdp_growth", "unemployment_rate", "cpi_index", "fed_funds_rate",
    "treasury_10y_yield", "consumer_sentiment", "manufacturers_new_orders",
    "recession_indicator", "m2_money_supply", "business_inventories", "central_bank_assets",
    # Wages are a level of the company's own economy too. Until 2026-10-25 the
    # US Employment Cost Index was Factor 8's wage term for every company, so a
    # German listing set US wages against German CPI.
    "employment_cost_index",
})


# The US real-GDP series (A191RL1Q225SBEA) is ALREADY a percent change. Every
# national series added here is a LEVEL, so it has to be differenced before it
# can sit in the same field -- publishing 767921.6 into `gdp_growth_rate`
# because the German series is denominated in millions of euros is the same
# units bug this repository has shipped before.
# Every non-US real GDP series in the map is a level (Eurostat's chain-linked
# volumes, the IMF's real GDP in domestic currency): differenced to a rate.
LEVEL_GDP_COUNTRIES = frozenset(c for c, ids in FRED_SERIES_IDS_BY_COUNTRY.items() if "real_gdp_growth" in ids)


# The US real GDP level (chained dollars, quarterly), read like every other
# country's level series (2026-11-14). FRED_SERIES_IDS["real_gdp_growth"]
# (A191RL1Q225SBEA) is the quarter's annualised change: the dossier printed it
# as "Real GDP Growth YoY", 4.0% for 2020-Q4 when real GDP stood 2.5% below a
# year earlier. It stays the growth driver of Factor 4's GDP beta.
US_REAL_GDP_LEVEL = "GDPC1"


def _real_gdp_level_series(country: Optional[str]) -> Optional[str]:
    """The country's real GDP level series, or None where it has none."""
    c = (country or "").upper()
    if c == "US":
        return US_REAL_GDP_LEVEL
    return series_id_for("real_gdp_growth", c) if c in LEVEL_GDP_COUNTRIES else None


def _real_gdp_growth_pct(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """Real GDP growth on the same quarter a year earlier, in percent, as
    published on the date; None where the country has no level series."""
    sid = _real_gdp_level_series(country)
    return _get_point_in_time_yoy(sid, as_of_date) if sid else None


def _real_gdp_quarter_change_pct(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """The latest quarter published by the date against the quarter before, in
    percent and not annualised; None where either is missing."""
    sid = _real_gdp_level_series(country)
    if not sid:
        return None
    series = fred_series_as_of(sid, as_of_date)
    cur = _latest_elapsed_observation(series, as_of_date)
    if cur is None:
        return None
    earlier = [d for d in series if d < cur[0]]
    if not earlier:
        return None
    prior = series[max(earlier)]
    return round((series[cur[0]] / prior - 1.0) * 100.0, 2) if prior > 0 else None


# Names for the series ids a macro line most often reads; any other id is
# printed as it is, with its country.
_SERIES_NAMES = {
    "FEDFUNDS": "Fed funds rate", "ECBDFR": "ECB deposit facility rate", "M2SL": "M2",
    "MABMM301EZM189S": "euro-area M3", "CPIAUCSL": "CPI, all urban consumers",
}


def macro_line_labels(country: Optional[str]) -> Dict[str, str]:
    """What each line of the dossier's macro block is for this listing's
    country: the country and the series read (2026-11-14). The block printed US
    names for every listing -- a German listing's ECB deposit rate as "Fed Funds
    Rate", its 10-year less 3-month spread as "10Y-2Y", the euro area's M3 as
    "M2" -- and every macro step spent words working out which was which."""
    c = (country or "").upper() or "country UNAVAILABLE"

    def series(field: str) -> str:
        sid = series_id_for(field, c) if country else None
        if not sid:
            return f"{c}: no series"
        return f"{c}: {_SERIES_NAMES[sid]}, {sid}" if sid in _SERIES_NAMES else f"{c}: {sid}"

    gdp_sid = _real_gdp_level_series(country)
    if c == "US":
        spread = "US: 10-year less 2-year Treasury, T10Y2Y"
    else:
        long_id = series_id_for("treasury_10y_yield", c) if country else None
        short_id = FRED_SERIES_IDS_BY_COUNTRY.get(c, {}).get("short_rate_3m")
        spread = (f"{c}: 10-year government bond yield {long_id} less 3-month rate {short_id}"
                  if long_id and short_id else f"{c}: no series")
    return {
        "gdp": (f"Real GDP Growth on the same quarter a year earlier ({c}: {gdp_sid})" if gdp_sid
                else f"Real GDP Growth YoY ({c}: no series)"),
        "fed_funds": f"Policy Rate ({series('fed_funds_rate')})",
        "cpi": f"CPI Inflation Rate YoY ({series('cpi_index')})",
        "spread": f"Yield Curve Spread, 10-year less short rate ({spread})",
        "m2": f"Money Supply YoY ({series('m2_money_supply')})",
        "vix": "CBOE VIX Volatility Index (US market)",
        "cape": "Shiller CAPE P/E Multiple (S&P composite, US market)",
        "sp500_pe": "S&P 500 Market P/E (US market)",
        "population": f"Population Growth YoY (World Bank SP.POP.GROW, {c})",
        "gov_exp": f"Central Government Expense % GDP (World Bank GC.XPN.TOTL.GD.ZS, {c})",
        "commodity": "Commodity Input Index YoY (US PPI, all commodities, PPIACO)",
        "recession": ("Recession Probability (US: Chauvet-Piger real-time, RECPROUSM156N)" if c == "US" else
                      f"Recession Probability ({c}: none -- the US real-time probability has no national "
                      f"equivalent)"),
    }


def _signed_pct(v: Optional[float]) -> str:
    return f"{v:+.1f}%" if v is not None else "UNAVAILABLE"


def _stagnating(gdp_yoy: Optional[float], gdp_quarter: Optional[float]) -> Optional[bool]:
    """His "stagnierende Wirtschaft" (course-pdf-28 p.13), measured: real GDP not
    above the quarter before, or not above its level a year earlier. His own
    theory reads it from the quarter's change (p.45: "Das Wirtschaftswachstum in
    den USA verringerte sich im ersten Quartal 2022 um 1,5%"). True when either
    measure shows no growth; False only when both show growth; None otherwise."""
    readings = [g for g in (gdp_yoy, gdp_quarter) if g is not None]
    if any(g <= 0.0 for g in readings):
        return True
    return False if len(readings) == 2 else None


def _term_spread(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """10y minus short rate, on/before `as_of_date`.

    FRED publishes T10Y2Y for the US but no equivalent spread series for
    Germany, so the German spread is derived from the two real prints it does
    publish (10y government bond less 3-month interbank) rather than borrowing
    the US curve, which describes a different central bank entirely.

    An unknown country (None or "") has no curve: None, not the US spread.
    """
    c = (country or "").upper()
    if not c:
        return None
    if c == "US":
        return get_point_in_time_fred_value(FRED_SERIES_IDS["yield_spread_10y_2y"], as_of_date)
    long_id = series_id_for("treasury_10y_yield", c)
    short_id = FRED_SERIES_IDS_BY_COUNTRY.get(c, {}).get("short_rate_3m")
    if not long_id or not short_id:
        return None
    lo = get_point_in_time_fred_value(long_id, as_of_date)
    sh = get_point_in_time_fred_value(short_id, as_of_date)
    return None if lo is None or sh is None else round(lo - sh, 4)


def series_id_for(field: str, country: Optional[str]) -> Optional[str]:
    """The FRED id for `field` in `country`, or None when that country has none.

    None is a real answer and must be treated as UNAVAILABLE by the caller.
    Falling back to the US id would reintroduce exactly the substitution this
    map exists to prevent -- and that includes an UNKNOWN country (None or
    ""), which used to be read as the US. Fields outside COUNTRY_SCOPED_FIELDS
    are market-wide by design and resolve to the same id for every company.
    """
    if field not in COUNTRY_SCOPED_FIELDS:
        return FRED_SERIES_IDS.get(field)
    c = (country or "").upper()
    if not c:
        return None
    if c == "US":
        return FRED_SERIES_IDS.get(field)
    return FRED_SERIES_IDS_BY_COUNTRY.get(c, {}).get(field)


# Shiller's data moved off the Yale econ server in 2023-2024 to his own site;
# the old econ.yale.edu/~shiller/data/ie_data.xls mirror is frozen at 2023-09
# (verified directly). His data page links the workbook under a folder that
# changes with each upload, so a pinned address freezes: this one was pinned
# 2026-08-20 as "live-updated" and holds rows to 2024-09, while the page's
# link held rows to 2026-10 (checked 2026-10-12: the two agree on every
# month to 2024-07; the pinned file's last rows were provisional -- its
# September 2024 price a part-month average, 5,520 against the month's
# 5,621, which the period-has-elapsed rule never reads). The link is read
# from the page (_shiller_workbook_urls); this address is the fallback, and
# the staleness rules flag what it lacks.
SHILLER_DATA_PAGE_URL = "https://shillerdata.com/"
SHILLER_CAPE_URL = "https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/ie_data.xls"
# The page's link to the workbook, on the site's own file host.
_SHILLER_WORKBOOK_LINK = re.compile(r'href="((?:https:)?//img1\.wsimg\.com/[^"]*/ie_data\.xls(?:\?[^"]*)?)"')
_SHILLER_HEADERS = {"User-Agent": "AI_Stock_Analyst research"}

PROVENANCE_REAL = "REAL"
PROVENANCE_STALE_CARRIED_FORWARD = "STALE_CARRIED_FORWARD"
PROVENANCE_UNAVAILABLE = "UNAVAILABLE"

REGIME_EXPANSION = "EXPANSION"
REGIME_BOOM = "BOOM"
REGIME_STAGFLATION = "STAGFLATION"
REGIME_RECESSION = "RECESSION"
REGIME_CRISIS = "CRISIS"

_fred_series_cache: Dict[str, Dict[str, float]] = {}
_vix_series_cache: Optional[Dict[str, float]] = None
# Start of the explicit-range VIX backfill (the index's published history
# begins 1990-01-02); a fetch window, not data.
_VIX_HISTORY_START = "1990-01-01"
_cape_series_cache: Optional[Dict[str, float]] = None
_shiller_frame_cache: Optional[pd.DataFrame] = None
_shiller_return_cache: Optional[Dict[str, float]] = None
_shiller_dividend_yield_cache: Optional[Dict[str, float]] = None
_shiller_price_cache: Optional[Dict[str, float]] = None
_shiller_quarterly_earnings_cache: Optional[Dict[str, float]] = None


def fetch_fred_full_series(series_id: str) -> Dict[str, float]:
    """
    Real full-history FRED series as {YYYY-MM-DD: value}, cached in-process
    AND on disk across process boundaries (the public fredgraph.csv endpoint
    returns every observation ever published for the series, not just the
    latest -- unlike the pre-existing `_fetch_fred_series_value` in
    `autonomous_discovery.py`, which discards everything but the last row).

    Fix-Design Phase 6 (open_lmt_case_study_flakiness.md): a transient
    network failure must never be cached as "this series has no data" --
    only a genuinely CONFIRMED server response (a real 200, whether it
    parses to a non-empty or a genuinely-empty series) is persisted, in
    either the in-process cache or the disk-backed one. A failure across all
    retry attempts leaves both caches untouched, so the next call (in this
    process or a fresh one) retries instead of trusting a poisoned result
    forever.
    """
    if series_id in _fred_series_cache:
        return _fred_series_cache[series_id]

    disk_key = f"FRED:{series_id}"
    disk_series = GLOBAL_DUCKDB_CACHE.get_macro_series(disk_key)
    if disk_series is not None:
        _fred_series_cache[series_id] = disk_series
        return disk_series

    series: Dict[str, float] = {}
    confirmed_response = False
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
    for attempt in range(3):
        try:
            res = http_breaker.get(url, timeout=20)
            if res.status_code == 200 and len(res.text) > 10:
                confirmed_response = True
                lines = [ln.strip() for ln in res.text.strip().split("\n") if ln.strip()]
                for ln in lines[1:]:
                    parts = ln.split(",")
                    if len(parts) == 2 and parts[1] != ".":
                        try:
                            series[parts[0]] = float(parts[1])
                        except ValueError:
                            continue
                break
        except Exception:
            time.sleep(1.0 + attempt)

    if confirmed_response:
        _fred_series_cache[series_id] = series
        GLOBAL_DUCKDB_CACHE.store_macro_series(disk_key, series)
    return series


# AS PUBLISHED (ALFRED, SOURCING_PLAN.md Phase 2, 2026-10-14). Every dated read
# of a FRED series goes through fred_series_as_of: the series as it had been
# published on the date, revisions after it left out (src/dal/alfred.py), or --
# where ALFRED has no vintage of it on that day -- today's file under the
# period-end rule below, with that residual. Which one each series was read
# from is kept for the run (fred_series_basis).
ALFRED_BASIS = "as published on the date (ALFRED)"
_series_basis: Dict[Tuple[str, str], str] = {}
# ONE VINTAGE PER ANALYSIS. A rolling or windowed computation (Factor 4's betas,
# the trend of an indicator over its window) reads a series at month-ends going
# back years. An analyst on the date reads that history as published on the
# date, each month-end of it by the period-end rule -- not each month-end's own
# vintage, which is a different question and would cost a request a month-end.
# Inside _vintage_of(as_of_date) every read takes the as_of_date vintage.
_vintage_day: ContextVar[Optional[str]] = ContextVar("fred_vintage_day", default=None)


@contextmanager
def _vintage_of(as_of_date: str) -> Iterator[None]:
    token = _vintage_day.set(as_of_date[:10])
    try:
        yield
    finally:
        _vintage_day.reset(token)


# The series one macro snapshot reads, and where from (build_real_macro_snapshot):
# exactly its own reads, so the record -- printed into every step's prompt --
# does not depend on what else the process had read that day.
_snapshot_basis: ContextVar[Optional[Dict[str, str]]] = ContextVar("fred_snapshot_basis", default=None)


def fred_series_as_of(series_id: str, as_of_date: str) -> Dict[str, float]:
    """The series as published on as_of_date (an alfred.PublishedSeries) when
    ALFRED has a vintage of it for that day, else today's FRED file."""
    vintage = _vintage_day.get()
    day = vintage if vintage and as_of_date[:10] <= vintage else as_of_date[:10]
    published = alfred.series_as_of(series_id, day)
    basis = ALFRED_BASIS if published is not None else (
        "today's FRED file, period-end rule (no FRED_API_KEY)" if alfred.api_key() is None
        else "today's FRED file, period-end rule (ALFRED has no vintage of it on that day)")
    _series_basis[(series_id, day)] = basis
    recorder = _snapshot_basis.get()
    if recorder is not None:
        recorder[series_id] = basis
    return published if published is not None else fetch_fred_full_series(series_id)


def fred_series_basis(as_of_date: str) -> Dict[str, str]:
    """{series id: where it was read from} for every series read for as_of_date."""
    day = as_of_date[:10]
    return {sid: basis for (sid, d), basis in sorted(_series_basis.items()) if d == day}


# ---------------------------------------------------------------------------
# WHEN IS AN OBSERVATION KNOWABLE?
#
# FRED (and Shiller) stamp an observation at the START of the period it
# summarises. A monthly row dated 2021-02-01 is February's average, published
# in March; a quarterly row dated 2021-01-01 is Q1 2021, published in late
# April; an annual row dated 2020-01-01 is all of 2020. Filtering on the stamp
# with `obs_date <= as_of_date` therefore handed a historical analysis a number
# from its own future -- up to a month on monthly series, up to a quarter on
# quarterly ones, a year on annual ones. Measured before this fix: LMT on
# 2021-02-11 read real GDP growth off the Q1-2021 row and the Buffett ratio off
# the 2020 annual row, neither of which existed on that date.
#
# THE RULE, identical to autonomous_discovery._point_in_time_fred_value so the
# dossier path and the scoring path cannot disagree about the same series on
# the same date:
#   - a DAILY series (median spacing of its last 40 observations <= 7 days)
#     keeps `obs_date <= as_of_date`: a daily print is knowable on its own date;
#   - any other series: an observation is eligible only once the NEXT
#     observation exists and is itself dated on or before as_of_date, which
#     proves the observation's own period had ended. The final observation of
#     a series is therefore never eligible -- nothing yet proves its period
#     closed -- which is conservative, never optimistic.
#   - fewer than two observations: the frequency cannot be established, so
#     nothing is eligible (the discovery path's version treated that case as
#     daily; this one does not guess).
#
# RESIDUAL, stated rather than patched: period end is not publication date
# (CPI for month M is published mid-M+1), so this can still be up to about one
# publication lag optimistic, and today's file carries every later revision.
# Closing that needs a real release calendar; an invented buffer would be its
# own fabrication. Since 2026-10-14 ALFRED is that calendar: a dated read takes
# the series as published on the date (fred_series_as_of), and this rule
# applies only where ALFRED has no vintage of a series on that day.
# ---------------------------------------------------------------------------
_DAILY_SPACING_MAX_DAYS = 7  # same classification threshold as autonomous_discovery._DAILY_GAP_DAYS
_FREQUENCY_SAMPLE_OBSERVATIONS = 40  # same sample autonomous_discovery uses to read a series' spacing

# id(series) -> (series, len, sorted dates, is_daily). Holding the series itself
# keeps its id from being reused while the entry exists, and the length check
# catches an in-place mutation.
_observation_index_memo: Dict[int, Tuple[Dict[str, float], int, List[str], bool]] = {}


def _observation_index(series: Dict[str, float]) -> Tuple[List[str], bool]:
    """(sorted observation dates, is_daily) for a {YYYY-MM-DD: value} series."""
    cached = _observation_index_memo.get(id(series))
    if cached is not None and cached[0] is series and cached[1] == len(series):
        return cached[2], cached[3]
    dates = sorted(series)
    tail = dates[-_FREQUENCY_SAMPLE_OBSERVATIONS:]
    gaps = sorted(
        g for g in (
            (datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days
            for a, b in zip(tail, tail[1:])
        ) if g > 0
    )
    is_daily = bool(gaps) and gaps[len(gaps) // 2] <= _DAILY_SPACING_MAX_DAYS
    _observation_index_memo[id(series)] = (series, len(series), dates, is_daily)
    return dates, is_daily


def _latest_elapsed_observation(series: Dict[str, float], as_of_date: str) -> Optional[Tuple[str, str]]:
    """(observation date, date its period is proven to have ended) of the latest
    observation knowable on `as_of_date`, or None. For a daily series both are
    the observation's own date; otherwise the second is the NEXT observation's
    date (see the rule above)."""
    if not series:
        return None
    dates, is_daily = _observation_index(series)
    n_on_or_before = bisect_right(dates, as_of_date)
    if isinstance(series, alfred.PublishedSeries) and as_of_date[:10] >= series.as_of:
        # Every observation in it had been published by its day: the latest is
        # knowable, and its period ended where the next one begins. (Read at an
        # earlier month-end of the same vintage, the period-end rule below.)
        if n_on_or_before == 0:
            return None
        d = dates[n_on_or_before - 1]
        return d, (d if is_daily else _next_period_start(dates, d))
    if is_daily:
        if n_on_or_before == 0:
            return None
        d = dates[n_on_or_before - 1]
        return d, d
    if n_on_or_before < 2:
        return None
    return dates[n_on_or_before - 2], dates[n_on_or_before - 1]


def _elapsed_observation_dates(series: Dict[str, float], as_of_date: str) -> List[str]:
    """Every observation date knowable on `as_of_date`, oldest first."""
    if not series:
        return []
    dates, is_daily = _observation_index(series)
    n_on_or_before = bisect_right(dates, as_of_date)
    if is_daily or (isinstance(series, alfred.PublishedSeries) and as_of_date[:10] >= series.as_of):
        return dates[:n_on_or_before]
    return dates[:max(0, n_on_or_before - 1)]


def _next_period_start(dates: List[str], d: str) -> str:
    """Where the period of observation `d` ends: the next observation's date
    in an as-published series, which does not hold it yet -- `d` plus the
    series' spacing in whole months (a month, a quarter, a year)."""
    tail = dates[-_FREQUENCY_SAMPLE_OBSERVATIONS:]
    gaps = sorted((datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days
                  for a, b in zip(tail, tail[1:]))
    months = max(1, round(gaps[len(gaps) // 2] / 30.44)) if gaps else 1
    return (pd.Timestamp(d) + pd.DateOffset(months=months)).strftime("%Y-%m-%d")


def _latest_on_or_before(series: Dict[str, float], date_str: str) -> Optional[str]:
    """Latest observation date <= date_str. Only for a date that is itself
    already knowable (e.g. a year before an elapsed observation) -- never as
    the point-in-time rule for as_of_date."""
    if not series:
        return None
    dates, _ = _observation_index(series)
    i = bisect_right(dates, date_str)
    return dates[i - 1] if i else None


def _staleness_days(as_of_date: str, period_end: str) -> int:
    """Days between the end of an observation's period and as_of_date."""
    return (datetime.strptime(as_of_date, "%Y-%m-%d") - datetime.strptime(period_end, "%Y-%m-%d")).days


def get_point_in_time_fred_observation(series_id: str, as_of_date: str) -> Optional[Tuple[str, float]]:
    """(observation date, value) of the latest FRED observation whose period had
    elapsed by as_of_date -- the rule above. None when there is none."""
    series = fred_series_as_of(series_id, as_of_date)
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None
    return obs[0], series[obs[0]]


def get_point_in_time_fred_value(series_id: str, as_of_date: str) -> Optional[float]:
    """Latest real observation whose period had elapsed by as_of_date -- no look-ahead, never fabricated."""
    obs = get_point_in_time_fred_observation(series_id, as_of_date)
    return obs[1] if obs is not None else None


def get_point_in_time_fred_history(series_id: str, as_of_date: str) -> Dict[str, float]:
    """Every observation of a FRED series knowable on as_of_date, by the same rule
    -- for callers that need the history rather than the latest print (e.g. a
    spending path across administrations). Empty when there is none."""
    series = fred_series_as_of(series_id, as_of_date)
    return {d: series[d] for d in _elapsed_observation_dates(series, as_of_date)}


# ---------------------------------------------------------------------------
# CURRENCY MOMENTUM (2026-10-18; read by Factor 6 under HOMM_CURRENCY_MOMENTUM)
#
# His Factor 6 lists the currency among the factors to check: "ob Industrien,
# Branchen, Länder sowie Währungen ein positives bzw. negatives Momentum haben"
# (course-pdf-34.pdf S4.1.6 p.13). The series is the BIS broad nominal
# effective exchange rate of a currency, monthly on FRED, chosen by the currency
# alone -- every currency in the map, not one case's. Probed 2026-10-18 on
# 2021-02-11: all twenty resolve as published (ALFRED).
# ---------------------------------------------------------------------------
BIS_EFFECTIVE_RATE_SERIES: Dict[str, str] = {
    ccy: f"NB{code}BIS" for ccy, code in (
        ("USD", "US"), ("EUR", "XM"), ("GBP", "GB"), ("JPY", "JP"), ("CHF", "CH"), ("CAD", "CA"), ("AUD", "AU"),
        ("SEK", "SE"), ("NOK", "NO"), ("DKK", "DK"), ("CNY", "CN"), ("HKD", "HK"), ("KRW", "KR"), ("INR", "IN"),
        ("BRL", "BR"), ("MXN", "MX"), ("ZAR", "ZA"), ("SGD", "SG"), ("NZD", "NZ"), ("PLN", "PL"))
}


def effective_exchange_rate_momentum(currency: Optional[str], as_of_date: Optional[str]) -> Dict[str, Any]:
    """The currency's broad effective exchange rate, latest month knowable on the
    date against the same month a year earlier: {series, now_date, now,
    prior_date, prior, change_pct}, or {reason} when it cannot be read."""
    if not currency or not as_of_date:
        return {"reason": "no currency or no analysis date"}
    series_id = BIS_EFFECTIVE_RATE_SERIES.get(currency.upper())
    if not series_id:
        return {"reason": f"no BIS effective exchange rate is mapped for {currency}"}
    history = get_point_in_time_fred_history(series_id, as_of_date)
    if not history:
        return {"reason": f"{series_id} has no observation knowable on {as_of_date}", "series": series_id}
    dates = sorted(history)
    now_date = dates[-1]
    year_before = f"{int(now_date[:4]) - 1}{now_date[4:]}"
    earlier = [d for d in dates if d <= year_before]
    if not earlier:
        return {"reason": f"{series_id} has no observation a year before {now_date}", "series": series_id}
    prior_date = earlier[-1]
    now, prior = history[now_date], history[prior_date]
    return {"series": series_id, "now_date": now_date, "now": now, "prior_date": prior_date, "prior": prior,
            "change_pct": round((now / prior - 1.0) * 100.0, 2)}


def format_effective_exchange_rate_momentum(currency: Optional[str], m: Dict[str, Any]) -> str:
    if "now" not in m:
        return f"CURRENCY_MOMENTUM: UNAVAILABLE -- {m.get('reason', 'not read')}"
    change = m["change_pct"]
    direction = "stronger" if change > 0 else "weaker" if change < 0 else "unchanged"
    return (f"CURRENCY_MOMENTUM ({currency}, BIS broad effective exchange rate {m['series']}, as published): "
            f"{m['now']:.2f} for {m['now_date'][:7]} against {m['prior']:.2f} for {m['prior_date'][:7]} "
            f"({change:+.2f}%) -- the {currency} is {direction} against "
            f"its trading partners' currencies over the year")


# Real, point-in-time commodity SPOT-price series, keyed by the same
# `commodity_name` string this codebase already stores on
# TickerMarketData.commodity_name (src/dal/models.py).
#
# WHY THIS IS DECLARED HERE RATHER THAN IMPORTED: the only other place in
# this codebase that names FRED commodity series IDs is
# src/dal/multi_asset_engine.py's COMMODITY_METRIC_REGISTRY, which is a
# known, separately-tracked fabrication source -- it stamps hardcoded
# cost/price constants with a real SHA-256 "integrity" hash so they look
# like verified data (open_multi_asset_engine_fake_commodity_data_gap.md).
# Its FRED *series IDs* are genuinely real, but importing that dict would
# pull the fabricated constants in alongside them, so the handful of IDs
# actually needed are re-declared here instead. Nothing else from that
# module is used.
#
# Each ID below is a real FRED series, the IMF's monthly benchmark price for
# one commodity (probed 2026-10-18 on 2019-12-01, 2021-02-11 and 2021-10-20:
# each resolves to the last month fully published by the date).
#
# Rule 5 (2026-10-18): until then the map held uranium alone, the commodity of
# one held-out case, so every other producer's spot read UNAVAILABLE. It now
# holds every commodity that a Yahoo industry produces alone and that FRED
# prices (data_fetcher._INDUSTRY_TO_COMMODITY says which industry). Not here:
# gold and silver (FRED's London fixing series are discontinued and resolve on
# no date), and metals no single industry produces (nickel, zinc, iron ore).
COMMODITY_SPOT_FRED_SERIES = {
    "Uranium (U3O8)": "PURANUSDM",
    "Copper": "PCOPPUSDM",
    "Aluminum": "PALUMUSDM",
    "Coal, Australian thermal": "PCOALAUUSDM",
    "Crude oil, WTI": "POILWTIUSDM",
    "Crude oil, Brent": "POILBREUSDM",
}


def fetch_point_in_time_commodity_spot(
    commodity_name: Optional[str], as_of_date: Optional[str]
) -> "tuple[Optional[float], str]":
    """
    Real, point-in-time commodity spot price for `commodity_name` as of
    `as_of_date`, via the existing real FRED machinery (disk-cached,
    no API key, no look-ahead -- see get_point_in_time_fred_value).

    Returns (price, provenance). Provenance is "FRED_REAL" only when a real
    observation knowable on as_of_date genuinely exists; otherwise
    (None, "UNAVAILABLE"), which the caller must carry as unavailable -- not
    replace with a fixture or constant. Never fabricates a price, and never
    caches a failure (fetch_fred_full_series already owns that discipline).

    Note this resolves the SPOT price only. Cash cost of production and the
    long-term incentive price have no machine-readable source in this
    codebase, so they are not resolved here and read UNAVAILABLE.
    """
    if not commodity_name or not as_of_date:
        return None, "UNAVAILABLE"
    series_id = COMMODITY_SPOT_FRED_SERIES.get(commodity_name)
    if not series_id:
        return None, "UNAVAILABLE"

    # LOOK-AHEAD GUARD (added after adversarial review, 2026-08-22).
    # get_point_in_time_fred_value's rule WAS `obs_date <= as_of_date`, which is
    # correct for a DAILY series but leaks future information on a MONTHLY one.
    # PURANUSDM observations are dated the 1st of the month but each carries
    # that WHOLE MONTH's average, published the following month -- so asking
    # for 2019-12-01 returned the 2019-12-01 observation (25.625), the average
    # of all of December 2019, from a vantage point on December 1st. That is a
    # full month of real look-ahead into a scoring input.
    #
    # Fixed by requiring the observation's own month to have fully ELAPSED
    # before as_of_date: take the latest observation dated strictly before the
    # first day of as_of_date's month. For 2019-12-01 that is 2019-11-01
    # (November's average, 24.988); for 2021-08-11, 2021-07-01 (32.339).
    # A correctness fix, not a tuning change.
    #
    # This guard used to live here alone. get_point_in_time_fred_value now
    # applies the same period-has-elapsed rule to every non-daily series (see
    # "WHEN IS AN OBSERVATION KNOWABLE?" above), and this resolver goes through
    # it, so there is one rule rather than two that could drift apart. On a
    # monthly series it selects exactly what the old month-start rule did.
    obs = get_point_in_time_fred_observation(series_id, as_of_date)
    if obs is None:
        return None, "UNAVAILABLE"
    val = obs[1]
    if val is None or val <= 0:
        return None, "UNAVAILABLE"
    return round(float(val), 4), "FRED_REAL"


def _point_in_time_pair_one_year_apart(series_id: str, as_of_date: str) -> Optional[Tuple[float, float]]:
    """(current, prior) for a YoY computation: the latest observation knowable on
    as_of_date, and the latest observation dated on or before one year before
    THAT observation (not one year before as_of_date).

    Anchoring the prior on the current observation's own date keeps the two
    exactly a year apart. Anchoring it on as_of_date would compare, e.g., July
    against the previous August whenever the newest monthly print is not yet
    provably elapsed -- an 11-month change reported as a year-over-year one.
    The prior is older than an already-knowable observation, so it is
    knowable too.
    """
    series = fred_series_as_of(series_id, as_of_date)
    cur = _latest_elapsed_observation(series, as_of_date)
    if cur is None:
        return None
    # Leap-day-safe: pd.DateOffset clamps 2020-02-29 -> 2019-02-28.
    prior_str = (pd.Timestamp(cur[0]) - pd.DateOffset(years=1)).strftime("%Y-%m-%d")
    prior_date = _latest_on_or_before(series, prior_str)
    if prior_date is None:
        return None
    return series[cur[0]], series[prior_date]


def _get_point_in_time_yoy(series_id: str, as_of_date: str) -> Optional[float]:
    """Real YoY %% change of a real FRED level series -- no fabricated rate, no look-ahead.

    None when either observation is missing, or when the prior value is not
    positive (a percent change off a zero or negative base is undefined).
    """
    pair = _point_in_time_pair_one_year_apart(series_id, as_of_date)
    if pair is None:
        return None
    cur_val, prior_val = pair
    # The history below records why the one-year offset is computed with
    # pd.DateOffset (now in _point_in_time_pair_one_year_apart) rather than
    # datetime.replace.
    # RULE-6 FINDING (fixed inline, real previously-undocumented bug found
    # while implementing Fix-Design Phase 3's Factor 4 rebuild): plain
    # `as_of_dt.replace(year=as_of_dt.year - 1)` raises ValueError for a
    # real Feb-29 leap-day as_of_date whenever the prior year isn't itself
    # a leap year (e.g. 2020-02-29 -> "day 29 must be in range 1..28 for
    # month 2 in year 2019") -- a real crash, not a data gap. This was
    # latent (never previously triggered) because every pre-Factor-4 caller
    # only ever passed a single real report/backtest as_of_date, which is
    # essentially never exactly Feb 29; Factor 4's new
    # `_month_end_anchors`/`_rolling_yoy_series` (below) is the first
    # caller to enumerate a full 60-month window of REAL calendar
    # month-end anchors, which genuinely includes Feb 29 on every real
    # backtest/report window spanning a leap year -- so this was always a
    # real bug in this shared function (used by F1/F2/F3's CPI/M2 YoY
    # lookups too), just never exercised until now. Fixed here (in scope:
    # blocks F4's own real regression outright) using pandas' DateOffset,
    # which real-world-correctly clamps Feb 29 -> Feb 28 in a non-leap
    # prior year instead of crashing (verified:
    # pd.Timestamp('2020-02-29') - pd.DateOffset(years=1) == 2019-02-28).
    if prior_val <= 0:
        return None
    return round((cur_val / prior_val - 1.0) * 100.0, 2)


def get_point_in_time_cpi_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """Real YoY inflation computed from the real CPIAUCSL index -- no fabricated rate."""
    sid = series_id_for("cpi_index", country)
    return _get_point_in_time_yoy(sid, as_of_date) if sid else None


def get_point_in_time_central_bank_assets_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """YoY change of the central bank's total assets (Fed: WALCL; Eurosystem:
    ECBASSETSW), or None -- the asset purchases a rate at its floor leaves."""
    sid = series_id_for("central_bank_assets", country)
    return _get_point_in_time_yoy(sid, as_of_date) if sid else None


def get_point_in_time_central_bank_assets_3m(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """The change of the central bank's total assets over the latest three months
    published by the date, in percent, or None (2026-11-14). A rise on the year
    can be purchases that ended months ago: the year read "+2.87%" when the
    Eurosystem's net purchases had stopped, and the line called it purchases
    that continue."""
    sid = series_id_for("central_bank_assets", country)
    if not sid:
        return None
    series = fred_series_as_of(sid, as_of_date)
    cur = _latest_elapsed_observation(series, as_of_date)
    if cur is None:
        return None
    prior_date = _latest_on_or_before(series, (pd.Timestamp(cur[0]) - pd.DateOffset(months=3)).strftime("%Y-%m-%d"))
    if prior_date is None or series[prior_date] <= 0:
        return None
    return round((series[cur[0]] / series[prior_date] - 1.0) * 100.0, 2)


def get_point_in_time_m2_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """Real YoY M2 money-supply growth from the real M2SL index."""
    sid = series_id_for("m2_money_supply", country)
    return _get_point_in_time_yoy(sid, as_of_date) if sid else None


# ---------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 4 (Key Correlations) rebuild -- real monthly
# macro driver series + a generic covariance/variance beta calculator, used
# to regress the real sector ETF's own real monthly returns (built in
# data_fetcher.py::compute_five_sector_macro_betas, which calls the
# functions below) against five real FRED series, per course-pdf-34.pdf
# S4.1: "Replace the single CAPM beta with five real point-in-time betas
# (GDP, M2, CPI, consumer sentiment, 10Y yield), regressed against the
# sector ETF."
#
# ENGINEERING JUDGMENT CALL, NOT a course citation: the course names the
# five headings but gives no regression methodology, window length, or
# beta-combination formula. This rebuild uses a standard 60-MONTH (5-year)
# trailing monthly window -- the same window length Bloomberg/Value Line
# use for a conventional "5Y monthly beta" -- and a minimum of 24 real
# aligned monthly observations before trusting a beta as real (below that,
# a covariance/variance estimate is too noisy to present as a real signal;
# returns None/UNAVAILABLE rather than a fabricated number).
BETA_REGRESSION_WINDOW_MONTHS = 60
MIN_BETA_OBSERVATIONS = 24


def _month_end_anchors(as_of_date: str, months_back: int) -> list:
    """
    Real month-end calendar anchors (YYYY-MM-DD) for the trailing
    `months_back` months ending on/before as_of_date. Pandas' "ME"
    (month-end) frequency naturally snaps DOWN to the last real completed
    month-end on/before as_of_date -- verified:
    `pd.date_range(end='2022-09-15', periods=N, freq='ME')`'s last anchor is
    2022-08-31, never the still-in-progress 2022-09-30 -- so this never
    reads a real value published after as_of_date (no look-ahead).
    """
    anchors = pd.date_range(end=as_of_date, periods=months_back, freq="ME")
    return [d.strftime("%Y-%m-%d") for d in anchors]


def _trailing_month_anchors(as_of_date: str, months_back: int) -> List[Tuple[int, str]]:
    """(k, the day k months before as_of_date) for k = months_back down to 0,
    oldest first. The last anchor is as_of_date itself, so a reader at it gives
    what had been published by the date; an earlier anchor reads by the
    period-end rule (`_elapsed_observation_dates`). A month-end clamps
    (2021-03-31 one month back is 2021-02-28)."""
    day = pd.Timestamp(as_of_date[:10])
    return [(k, (day - pd.DateOffset(months=k)).strftime("%Y-%m-%d")) for k in range(months_back, -1, -1)]


def _rolling_level_series(series_id: str, as_of_date: str, months_back: int) -> Dict[str, float]:
    """Real FRED value (already a level or already a rate) at each real monthly anchor -- the latest observation KNOWABLE at that anchor (get_point_in_time_fred_value's period-has-elapsed rule, so a monthly series reads the previous month at each month-end), skipping any anchor with no real coverage yet (never interpolated)."""
    out: Dict[str, float] = {}
    with _vintage_of(as_of_date):
        for anchor in _month_end_anchors(as_of_date, months_back):
            v = get_point_in_time_fred_value(series_id, anchor)
            if v is not None:
                out[anchor] = v
    return out


def _rolling_yoy_series(series_id: str, as_of_date: str, months_back: int) -> Dict[str, float]:
    """Real YoY %% growth of a real FRED level series, recomputed at each real monthly anchor (reuses `_get_point_in_time_yoy`'s existing point-in-time, no-look-ahead logic)."""
    out: Dict[str, float] = {}
    with _vintage_of(as_of_date):
        for anchor in _month_end_anchors(as_of_date, months_back):
            v = _get_point_in_time_yoy(series_id, anchor)
            if v is not None:
                out[anchor] = v
    return out


def _delta_series(level_series: Dict[str, float]) -> Dict[str, float]:
    """Real month-over-month point change of a real level series, keyed to the LATER date of each real chronologically-adjacent pair -- never interpolated across a genuine data gap."""
    dates = sorted(level_series.keys())
    return {cur: round(level_series[cur] - level_series[prev], 4) for prev, cur in zip(dates, dates[1:])}


def get_monthly_gdp_growth_series(as_of_date: str, months_back: int = BETA_REGRESSION_WINDOW_MONTHS) -> Dict[str, float]:
    """
    Real GDP driver for the Factor 4 GDP beta: real_gdp_growth (FRED
    A191RL1Q225SBEA) is ALREADY a quarterly SAAR growth RATE, not a level, so
    it's used directly (forward-filled onto each real monthly anchor via
    `get_point_in_time_fred_value`'s period-has-elapsed rule -- the latest
    quarter that had ENDED by the anchor, repeated across the ~3 months until
    the next quarter ends, which is the correct point-in-time behavior for a
    quarterly-only series, not a fabrication).
    """
    return _rolling_level_series(FRED_SERIES_IDS["real_gdp_growth"], as_of_date, months_back)


def get_monthly_m2_yoy_series(as_of_date: str, months_back: int = BETA_REGRESSION_WINDOW_MONTHS) -> Dict[str, float]:
    """Real M2 driver for the Factor 4 M2 beta: real YoY M2SL growth, recomputed at each real monthly anchor."""
    return _rolling_yoy_series(FRED_SERIES_IDS["m2_money_supply"], as_of_date, months_back)


def get_monthly_cpi_yoy_series(as_of_date: str, months_back: int = BETA_REGRESSION_WINDOW_MONTHS) -> Dict[str, float]:
    """Real CPI driver for the Factor 4 CPI beta: real YoY CPIAUCSL inflation, recomputed at each real monthly anchor."""
    return _rolling_yoy_series(FRED_SERIES_IDS["cpi_index"], as_of_date, months_back)


def get_monthly_consumer_sentiment_delta_series(as_of_date: str, months_back: int = BETA_REGRESSION_WINDOW_MONTHS) -> Dict[str, float]:
    """
    Real consumer-sentiment driver for the Factor 4 sentiment beta: UMCSENT
    is a bounded INDEX LEVEL with no natural "growth rate" (unlike GDP/M2/
    CPI, which are already rates), so this uses the real month-over-month
    POINT change instead -- reuses the exact same real UMCSENT fetcher
    F1 already established (`FRED_SERIES_IDS["consumer_sentiment"]`), per
    the spec's explicit instruction not to build a second one.
    """
    levels = _rolling_level_series(FRED_SERIES_IDS["consumer_sentiment"], as_of_date, months_back + 1)
    return _delta_series(levels)


def get_monthly_10y_yield_delta_series(as_of_date: str, months_back: int = BETA_REGRESSION_WINDOW_MONTHS) -> Dict[str, float]:
    """
    Real 10Y Treasury yield driver for the Factor 4 rate-sensitivity beta:
    DGS10 is a LEVEL (like consumer sentiment, not a growth rate), so this
    uses the real month-over-month POINT change (percentage points) --
    the standard "duration risk" convention for a bond-yield beta.
    """
    levels = _rolling_level_series(FRED_SERIES_IDS["treasury_10y_yield"], as_of_date, months_back + 1)
    return _delta_series(levels)


def compute_beta_and_correlation_from_aligned_series(
    dependent: Dict[str, float], independent: Dict[str, float]
) -> Tuple[Optional[float], Optional[float]]:
    """
    Returns (beta, correlation) computed from the SAME real, inner-joined
    aligned dates (never interpolated or fabricated for a date either side
    is missing):

    - beta = Cov(dependent, independent) / Var(independent) -- the standard
      finance CAPM-style beta formula, in the *independent* series' own
      natural units (e.g. percentage points of a 10Y-yield move, or a %
      GDP-growth-rate move). Returns None when fewer than
      MIN_BETA_OBSERVATIONS real aligned points exist, or the independent
      series has ~zero real variance (can't divide -- e.g. a genuinely flat
      macro print run).
    - correlation = Pearson r = Cov(dependent, independent) /
      (Std(dependent) * Std(independent)) -- mathematically bounded to
      [-1, 1] REGARDLESS of either series' units. Returns None under the
      same real-data gates as beta, plus the (extremely rare, for a real
      24+-month sector-ETF-return series) case where the DEPENDENT series
      itself has ~zero real variance.

    REAL BUG FIX (Fix-Design Phase 3, Factor 4 rebuild, found by independent
    review of this rebuild's own working tree, not a course citation):
    `compute_beta_from_aligned_series` (kept below as a thin wrapper around
    this function, for the pre-existing direct-beta callers/tests) returns
    ONLY the raw beta -- correct real regression math, but NOT comparable
    in magnitude across F4's five heterogeneous macro drivers, because each
    driver's real independent series has wildly different natural variance
    (10Y-yield and CPI YoY monthly point-changes are naturally small-
    variance vs. GDP/M2/sentiment deltas, especially over a window spanning
    2020's ZIRP-compressed-yield period). Cov/Var beta mechanically inflates
    for a low-variance independent series even when the real underlying
    co-movement is unremarkable -- verified against 4 real case-study
    tickers (LMT/CCJ/ATEC/OTLY), where the real SECTOR_10Y_YIELD_BETA term
    alone made up 80.8%-91.2% of the summed |beta| across all five real
    drivers, turning `evaluate_factor_4_correlations`'s "average |beta|
    magnitude" combination (src/workflows/macro/) into a disguised
    single-driver score rather than the genuine five-driver blend the
    course spec asks for. The real, scale-invariant correlation coefficient
    computed here is what `evaluate_factor_4_correlations` now averages
    across the five real drivers instead (see that function's own comment
    for the combination-formula detail) -- the raw per-driver beta values
    themselves are UNCHANGED and still reported/exposed, per the spec's own
    literal "five real point-in-time betas" wording.
    """
    common = sorted(set(dependent) & set(independent))
    if len(common) < MIN_BETA_OBSERVATIONS:
        return None, None
    dep = pd.Series([dependent[d] for d in common], dtype=float)
    indep = pd.Series([independent[d] for d in common], dtype=float)

    var_indep = indep.var()
    cov = dep.cov(indep)
    beta: Optional[float] = None
    if var_indep is not None and not pd.isna(var_indep) and var_indep > 1e-9 and cov is not None and not pd.isna(cov):
        raw_beta = cov / var_indep
        if math.isfinite(raw_beta):
            beta = round(float(raw_beta), 4)

    correlation: Optional[float] = None
    raw_corr = dep.corr(indep)
    if raw_corr is not None and not pd.isna(raw_corr) and math.isfinite(raw_corr):
        correlation = round(float(raw_corr), 4)

    return beta, correlation


def compute_beta_from_aligned_series(dependent: Dict[str, float], independent: Dict[str, float]) -> Optional[float]:
    """
    Standard finance covariance/variance beta: beta = Cov(dependent,
    independent) / Var(independent), computed ONLY over the real dates
    present in BOTH series (inner join on real monthly anchors) -- never
    interpolated or fabricated for a date either side is missing. Returns
    None (not a fabricated 0.0/1.0) when fewer than MIN_BETA_OBSERVATIONS
    real aligned points exist, or the independent series has ~zero real
    variance (can't divide -- e.g. a genuinely flat macro print run).

    Thin wrapper around `compute_beta_and_correlation_from_aligned_series`
    (see that function's own docstring for why F4's *combination* formula
    no longer uses this raw beta directly) -- kept as its own function
    since it predates the correlation addition and this exact signature is
    directly unit-tested and used by other real per-driver-beta reporting.
    """
    beta, _ = compute_beta_and_correlation_from_aligned_series(dependent, independent)
    return beta


def get_point_in_time_commodity_yoy(as_of_date: str) -> Optional[float]:
    """Real YoY producer-price commodity inflation from the real PPIACO index."""
    return _get_point_in_time_yoy(FRED_SERIES_IDS["ppi_commodities"], as_of_date)


def get_point_in_time_business_inventory_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real YoY growth in total business inventories (real FRED BUSINV level
    index) -- course-cited data need (course-pdf-34.pdf S.9, F1: "Wie
    entwickeln sich die Inventare der Unternehmen?"). None (never a
    fabricated rate) when there's no real observation on/before as_of_date.
    """
    sid = series_id_for("business_inventories", country)
    return _get_point_in_time_yoy(sid, as_of_date) if sid else None


def get_point_in_time_consumer_sentiment(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real University of Michigan Consumer Sentiment Index level on/before
    as_of_date -- course-cited data need (course-pdf-34.pdf S.9, F1: "Wie
    entwickelt sich die Konsumentenerwartung?"). Used as a level (the index
    already has well-known historical bands, e.g. sub-65 readings
    historically coincide with recessions) rather than a YoY delta -- an
    engineering choice, not a course-specified transform.
    """
    sid = series_id_for("consumer_sentiment", country)
    return get_point_in_time_fred_value(sid, as_of_date) if sid else None


def get_point_in_time_defense_spending_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real YoY growth in US federal defense consumption expenditures (real
    FRED FDEFX, quarterly $B) -- Factor 2's demand driver for a company whose
    industry name reads defence. ENGINEERING JUDGMENT, not his rule: until
    2026-11-25 this said "course-cited (course-pdf-34.pdf S4.1, F2: 'defense ->
    government outlays')", and his Factor 2 (S4.1.2) asks who the customers are
    and how large the addressable market is, naming no series and no industry
    (see DEMAND_FROM_TOOLS_ENV). Reuses the existing FRED
    point-in-time YoY machinery above. None (never a fabricated rate) when
    there's no real observation on/before as_of_date.

    FDEFX is the US government's outlay series, and no national equivalent is
    registered here: any other (or an unknown) country gets None, not the US
    series standing in for its own defense budget.
    """
    if (country or "").upper() != "US":
        return None
    return _get_point_in_time_yoy(FRED_SERIES_IDS["defense_spending"], as_of_date)


def get_point_in_time_eci_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real YoY growth in the wage index of `country`'s economy, as published on
    the date -- Factor 8's "labour" cost term (his question, course-pdf-34.pdf
    S4.1.8 p.14: "How strongly are the industry / the company affected by
    labour costs?"). The Employment Cost Index (ECIALLCIV) for the US, OECD
    hourly earnings (DEUHOUREAQISMEI) for Germany; None (UNAVAILABLE, never
    the US figure) for a country without a series in
    FRED_SERIES_IDS_BY_COUNTRY. Reuses the FRED point-in-time YoY machinery
    (the leap-day-safe logic used for CPI/M2/PPI above). None when there is
    no observation on/before as_of_date.
    """
    sid = series_id_for("employment_cost_index", country)
    return _get_point_in_time_yoy(sid, as_of_date) if sid else None


def _get_point_in_time_point_change(series_id: str, as_of_date: str) -> Optional[float]:
    """
    Real YoY CHANGE (absolute points, e.g. +2.00 fed-funds-rate points --
    NOT a percent-of-prior-value ratio) of a real FRED level series. A
    standalone sibling of `_get_point_in_time_yoy` (deliberately NOT a
    shared refactor of that function, to avoid touching the CPI/M2/PPI/
    defense-spending YoY call sites F1-F7 already depend on -- see this
    round's standing rule 7 "don't touch already-approved factor logic")
    that reuses the SAME leap-day-safe `pd.DateOffset` anchor arithmetic
    (`_get_point_in_time_yoy`'s own docstring explains why plain
    `.replace(year=...)` is unsafe for a real Feb-29 as_of_date). A percent
    change is the wrong transform for a rate series that can cross/sit near
    zero (e.g. FEDFUNDS in 2020-2021) -- Factor 8's real "financing" term
    needs the real point change instead.

    Both observations come from _point_in_time_pair_one_year_apart, so they
    obey the same period-has-elapsed rule and sit exactly a year apart.
    """
    pair = _point_in_time_pair_one_year_apart(series_id, as_of_date)
    if pair is None:
        return None
    cur_val, prior_val = pair
    return round(cur_val - prior_val, 4)


def get_point_in_time_fed_funds_change_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real YoY change in the company's own policy rate (absolute percentage
    points, e.g. the real ~+4.25pt YoY FEDFUNDS tightening print during
    2022-2023) -- Fix-Design Phase 3, Factor 8 (Global Cost Trends)
    rebuild's real "financing" term driver (course-pdf-34.pdf S4.1:
    "financing via rate change x the company's own real leverage"). None
    (never a fabricated delta) when there's no real observation a year
    before as_of_date.

    Follows `country` through the same `fed_funds_rate` mapping the snapshot's
    own `fed_funds_rate` level uses (ECBDFR for DE). It used to read FEDFUNDS
    for every company, so a German snapshot paired the ECB deposit rate
    (-0.40 on 2019-05-28) with the US Fed's +0.69pt change -- the US number
    standing in for a series this module already fetches for Germany.
    """
    sid = series_id_for("fed_funds_rate", country)
    return _get_point_in_time_point_change(sid, as_of_date) if sid else None


_world_bank_series_cache: Dict[Tuple[str, str], Dict[str, float]] = {}


def fetch_world_bank_full_series(indicator_code: str, country_code: str,
                                 source: Optional[int] = None) -> Dict[str, float]:
    """
    Real full-history World Bank annual series as {"YYYY": value}, cached
    in-process AND on disk across process boundaries -- the World Bank Open
    Data API returns every published annual observation for the
    (indicator, country) pair, unlike the pre-existing single-value fetchers
    in data_fetcher.py (`fetch_world_bank_population_growth` /
    `fetch_world_bank_gov_expenditure`), which only ever return the single
    most-recent print regardless of the caller's as_of_date -- the same
    real-fetch-with-history pattern as `fetch_fred_full_series` above,
    applied to World Bank instead of FRED so a real point-in-time lookup (no
    look-ahead) is possible.

    Fix-Design Phase 6 (open_lmt_case_study_flakiness.md): same
    never-cache-a-failure discipline as `fetch_fred_full_series` -- only a
    genuinely confirmed server response is persisted, in-process or on disk.
    """
    cache_key = (indicator_code, country_code)
    if cache_key in _world_bank_series_cache:
        return _world_bank_series_cache[cache_key]

    disk_key = f"WB:{country_code}:{indicator_code}"
    disk_series = GLOBAL_DUCKDB_CACHE.get_macro_series(disk_key)
    if disk_series is not None:
        _world_bank_series_cache[cache_key] = disk_series
        return disk_series

    series: Dict[str, float] = {}
    confirmed_response = False
    # `source`: the World Bank database an indicator lives in where it is not the
    # default one (the Worldwide Governance Indicators are source 3).
    url = (f"http://api.worldbank.org/v2/country/{country_code}/indicator/{indicator_code}?format=json&per_page=100"
           + (f"&source={source}" if source is not None else ""))
    for attempt in range(3):
        try:
            res = http_breaker.get(url, timeout=10)
            if res.status_code == 200:
                # Fix-Design Phase 6 adversarial-review finding: `confirmed_
                # response` must only flip True once the body has actually
                # been parsed -- setting it right after the status-code
                # check (before res.json()) meant a malformed/truncated 200
                # body (res.json() raising) still left confirmed_response
                # True after falling into the except block below, poisoning
                # the disk-persisted cache with an empty series exactly like
                # the bug this fix was built to eliminate, just disk-backed
                # now instead of in-process.
                data = res.json()
                confirmed_response = True
                if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list):
                    for entry in data[1]:
                        year = entry.get("date")
                        val = entry.get("value")
                        if year and val is not None:
                            try:
                                series[str(year)] = float(val)
                            except (TypeError, ValueError):
                                continue
                break
        except Exception:
            time.sleep(1.0 + attempt)

    if confirmed_response:
        _world_bank_series_cache[cache_key] = series
        GLOBAL_DUCKDB_CACHE.store_macro_series(disk_key, series)
    return series


def elapsed_world_bank_years(series: Dict[str, float], as_of_date: str) -> List[int]:
    """Years of an annual World Bank series whose period had ENDED before
    as_of_date, newest first.

    An annual observation dated Y summarises all of year Y, so nothing about
    it is knowable until Y is over. The rule here used to be `year <= as_of
    year`, which handed a 2021-02-11 analysis the 2021 annual figure -- a value
    first published in 2022. Same period-has-elapsed principle as the FRED
    monthly fix (get_point_in_time_fred_value / the commodity-spot resolver).

    RESIDUAL, not closed: the World Bank publishes year Y some months into
    Y+1, so early in a year the Y-1 figure may still be up to about half a year
    ahead of what was actually published. There is no vintage data here to
    close that honestly, and a guessed publication date would be its own
    fabrication.
    """
    as_of_year = int(as_of_date[:4])
    return sorted((int(y) for y in series if y.isdigit() and int(y) < as_of_year), reverse=True)


# ENGINEERING JUDGMENT (not a course rule, a staleness limit): the newest World
# Bank annual print may be at most this many years older than the analysis year
# to count as the value "as of" that date. The Bank publishes year Y during Y+1
# or Y+2, so 3 covers a normal publication lag. Without it, Germany's only
# debt-to-GDP print (1990, 20.85%) was reported as Germany's 2019 and 2021
# debt ratio.
MAX_WORLD_BANK_AGE_YEARS = 3


def recent_elapsed_world_bank_years(series: Dict[str, float], as_of_date: str) -> List[int]:
    """elapsed_world_bank_years, or [] when even the newest elapsed year is more
    than MAX_WORLD_BANK_AGE_YEARS older than the analysis year (a stale print
    is not the value as of that date)."""
    years = elapsed_world_bank_years(series, as_of_date)
    if not years or int(as_of_date[:4]) - years[0] > MAX_WORLD_BANK_AGE_YEARS:
        return []
    return years


def get_point_in_time_world_bank_value(indicator_code: str, country_code: str, as_of_date: str) -> Optional[float]:
    """Latest real World Bank annual observation whose year had ended by as_of_date -- no look-ahead, never fabricated."""
    series = fetch_world_bank_full_series(indicator_code, country_code)
    if not series:
        return None
    eligible_years = recent_elapsed_world_bank_years(series, as_of_date)
    if not eligible_years:
        return None
    return series[str(eligible_years[0])]


def get_point_in_time_world_bank_yoy(indicator_code: str, country_code: str, as_of_date: str) -> Optional[float]:
    """
    Real period-over-period %% change between the two most recent real
    annual World Bank observations whose year had ended by as_of_date. World Bank annual
    series occasionally have a reporting gap, so this is a genuine
    period-over-period change (not always exactly 1 calendar year apart) --
    always between the two REAL nearest observations, never interpolated or
    fabricated.
    """
    series = fetch_world_bank_full_series(indicator_code, country_code)
    if not series:
        return None
    eligible_years = recent_elapsed_world_bank_years(series, as_of_date)
    if len(eligible_years) < 2:
        return None
    cur_val = series[str(eligible_years[0])]
    prior_val = series[str(eligible_years[1])]
    if prior_val == 0:
        return None
    return round((cur_val / prior_val - 1.0) * 100.0, 2)


def get_point_in_time_world_bank_pp_delta(indicator_code: str, country_code: str, as_of_date: str) -> Optional[float]:
    """
    Real period-over-period percentage-POINT change (not %% change) between
    the two most recent real annual World Bank observations whose year had
    ended by as_of_date -- used for indicators that are themselves already a bounded
    percentage (e.g. internet penetration, 0-100%), where a raw pp delta is
    the more meaningful "how fast is this still growing" signal than a %%-
    of-a-percentage figure.
    """
    series = fetch_world_bank_full_series(indicator_code, country_code)
    if not series:
        return None
    eligible_years = recent_elapsed_world_bank_years(series, as_of_date)
    if len(eligible_years) < 2:
        return None
    cur_val = series[str(eligible_years[0])]
    prior_val = series[str(eligible_years[1])]
    return round(cur_val - prior_val, 2)


def get_point_in_time_population_growth(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real annual population growth rate of `country` (World Bank SP.POP.GROW),
    point-in-time (no look-ahead) -- replaces the old
    `fetch_world_bank_population_growth("US")` call in data_fetcher.py,
    which always returned the single latest print regardless of as_of_date
    (a real look-ahead-bias bug, fixed as part of the Factor 2 rebuild --
    see the RULE-6 comment on `MacroEconomicData.population_growth_provenance`).
    Consumer/default driver for Factor 2. None for an unknown country (it
    used to be the US figure for every company).
    """
    if not country:
        return None
    return get_point_in_time_world_bank_value(WORLD_BANK_INDICATOR_IDS["population_growth"], country.upper(), as_of_date)


def get_point_in_time_elderly_population_growth_yoy(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """
    Real 65+ population cohort YoY growth rate of `country`, derived from two real
    consecutive annual World Bank SP.POP.65UP.TO (total count) observations
    -- World Bank publishes no direct "65+ growth rate" indicator, so this
    computes the real rate from real counts rather than sourcing (or
    fabricating) a pre-built rate series. Verified live at implementation
    time: US 65+ cohort grew ~3.1-3.9%/yr YoY over 2022-2025, well above
    general population growth (~0.5-0.6%/yr over the same years) -- the real
    aging-driven divergence Factor 2's healthcare dispatch is meant to
    capture. Healthcare driver for Factor 2. None for an unknown country (it
    used to be the US figure for every company).
    """
    if not country:
        return None
    return get_point_in_time_world_bank_yoy(WORLD_BANK_INDICATOR_IDS["elderly_population_total"], country.upper(), as_of_date)


# World military expenditure in current USD -- SIPRI's series, as the World
# Bank republishes it -- for the World aggregate. Factor 6 asks which way an
# industry's momentum runs; for a defence company the industry's demand is
# what the world's governments spend on defence, and one country's outlays
# (FDEFX, Factor 2) are only part of it.
WORLD_MILITARY_EXPENDITURE = "MS.MIL.XPND.CD"
# ENGINEERING JUDGMENT (conservative, not a release calendar): SIPRI publishes
# a year's figure late in April of the next year, and the World Bank takes it
# up after that. The general World Bank rule (a year counts once it has ended)
# would hand a February analysis a figure first published that April, so this
# series is read as of six months before the analysis date. That can withhold
# a figure already out; it cannot hand over one that was not.
WORLD_MILITARY_EXPENDITURE_LAG_DAYS = 183


def get_point_in_time_world_military_expenditure(as_of_date: str) -> Dict[str, Any]:
    """The latest world military expenditure published by as_of_date, its
    growth on the year before, and its average annual growth over five years;
    {"available": False, ...} when there is none."""
    read_as_of = (datetime.strptime(as_of_date, "%Y-%m-%d")
                  - timedelta(days=WORLD_MILITARY_EXPENDITURE_LAG_DAYS)).strftime("%Y-%m-%d")
    series = fetch_world_bank_full_series(WORLD_MILITARY_EXPENDITURE, "WLD")
    years = recent_elapsed_world_bank_years(series, read_as_of) if series else []
    if not years:
        return {"available": False, "reason": f"no world military expenditure published by {as_of_date}"}
    y = years[0]
    value = series[str(y)]
    prior = series.get(str(y - 1))
    five = series.get(str(y - 5))
    return {
        "available": True, "year": y, "value_usd": value,
        "yoy_pct": round((value / prior - 1.0) * 100.0, 2) if prior else None,
        "cagr_5y_pct": round(((value / five) ** (1 / 5) - 1.0) * 100.0, 2) if five else None,
    }


def format_world_military_expenditure(wm: Dict[str, Any]) -> str:
    if not wm.get("available"):
        return f"WORLD MILITARY EXPENDITURE: UNAVAILABLE -- {wm.get('reason')}. A data gap, not a finding."
    yoy = f"{wm['yoy_pct']:+.1f}% on {wm['year'] - 1}" if wm.get("yoy_pct") is not None else "growth UNAVAILABLE"
    cagr = (f", {wm['cagr_5y_pct']:+.1f}% a year over the five years to {wm['year']}"
            if wm.get("cagr_5y_pct") is not None else "")
    return (f"WORLD MILITARY EXPENDITURE (World Bank {WORLD_MILITARY_EXPENDITURE}, World, current USD -- SIPRI's "
            f"series; the latest year published by the analysis date): {wm['year']}: USD "
            f"{wm['value_usd'] / 1e9:,.0f}bn, {yoy}{cagr}.")


def get_point_in_time_internet_penetration_yoy_pp(as_of_date: str) -> Optional[float]:
    """
    Real global internet-penetration YoY percentage-point change (World Bank
    IT.NET.USER.ZS, WORLD aggregate). WORLD (not US) is used deliberately:
    US penetration has been >90% and structurally flat for a decade (94.7%
    in 2024), which would make this driver a near-constant, uninformative
    signal for every tech ticker -- the real global figure (63.8% in 2021 ->
    73.6% in 2025, still adding ~2-3pp/yr) is where the real incremental TAM
    growth the course means by "internet penetration" is actually happening.
    ENGINEERING JUDGMENT CALL, not a course citation: the course does not
    specify which country/region's penetration to use. Tech driver for
    Factor 2.
    """
    return get_point_in_time_world_bank_pp_delta(WORLD_BANK_INDICATOR_IDS["internet_penetration"], "WLD", as_of_date)


def get_point_in_time_recession_probability(as_of_date: str, country: Optional[str]) -> Optional[float]:
    """Real smoothed recession probability (Chauvet-Piger, FRED RECPROUSM156N), rescaled from 0-100 to 0-1."""
    # No national equivalent of the Chauvet-Piger probability exists outside
    # the US. A non-US company -- or one whose country is unknown, which used
    # to be read as the US -- gets None (UNAVAILABLE) rather than the US
    # probability wearing its flag.
    if (country or "").upper() != "US":
        return None
    val = get_point_in_time_fred_value(FRED_SERIES_IDS["recession_probability"], as_of_date)
    return round(val / 100.0, 4) if val is not None else None


def get_point_in_time_vix(as_of_date: str) -> Optional[float]:
    """
    Real ^VIX daily close on/before as_of_date, cached in-process AND on disk
    across process boundaries.

    Fix-Design Phase 6 (open_lmt_case_study_flakiness.md): this previously
    always did a fresh, un-cached live fetch on every process (the DuckDB
    write inside `fetch_10year_history` is a side effect for the price-cache
    compaction's pre-populated stock universe, not something this function
    ever read back from) -- the exact same class of transient-failure/no-
    persistence risk already fixed for FRED/World-Bank series above.
    Confirmed via a real 5-run soak test to be the DOMINANT actual
    contributor to LMT's observed non-determinism: ^VIX itself returned
    genuinely different values (18.5 vs 21.99) across separate real process
    runs for the identical as_of_date, because a fresh live Yahoo fetch
    happened every single process with no disk fallback, and a real
    transient failure (observed directly: `fetch_10year_history` returning
    None on one live attempt during this same investigation) left VIX fully
    unavailable for that whole process with nothing persisted to fall back
    on.

    Also fixes a real date-alignment bug found in the same investigation:
    the raw DataFrame's DatetimeIndex carried a non-midnight time-of-day
    component (observed: "2021-02-11 08:00:00"), so comparing it against a
    bare date-only as_of_date string via `<=` silently EXCLUDED that day's
    own close (08:00:00 > 00:00:00 on the same calendar date) even though
    this function's own `<=` semantics clearly intend to include a same-day
    close when available, matching this codebase's established point-in-time
    convention elsewhere. Normalizing to date-only string keys (as the disk-
    persisted FRED/World-Bank series already do) removes the ambiguity.
    """
    global _vix_series_cache
    if _vix_series_cache is None:
        disk_series = GLOBAL_DUCKDB_CACHE.get_macro_series("VIX_CLOSE")
        if disk_series is not None:
            _vix_series_cache = disk_series
        else:
            df = GLOBAL_DIRECT_FETCHER.fetch_10year_history("^VIX")
            if df is None or df.empty:
                # Genuine live-fetch failure: do NOT cache -- leave
                # _vix_series_cache None so the next call (this process or a
                # fresh one) retries instead of trusting a poisoned result.
                return None
            series = {ymd(idx): round(float(close), 2) for idx, close in df["Close"].items()}
            _vix_series_cache = series
            GLOBAL_DUCKDB_CACHE.store_macro_series("VIX_CLOSE", series)

    if not _vix_series_cache:
        return None
    # The seeding fetch covers only the ten years before it ran, so an older
    # analysis date is outside the cached series. Extend it once with an
    # explicit-range fetch back to the index's history (the same explicit-
    # range fetch the price cache uses for early windows) rather than
    # reporting VIX unavailable for a date the source does cover.
    if min(_vix_series_cache) > as_of_date:
        older = GLOBAL_DIRECT_FETCHER.fetch_history_explicit_range("^VIX", _VIX_HISTORY_START, min(_vix_series_cache))
        if older is not None and not older.empty:
            extra = {ymd(idx): round(float(close), 2) for idx, close in older["Close"].items()}
            _vix_series_cache = {**extra, **_vix_series_cache}
            GLOBAL_DUCKDB_CACHE.store_macro_series("VIX_CLOSE", _vix_series_cache)
    eligible_dates = [d for d in _vix_series_cache if d <= as_of_date]
    if not eligible_dates:
        return None
    return _vix_series_cache[max(eligible_dates)]


# ---------------------------------------------------------------------------
# Factor 10's two series (course-pdf-34.pdf S4.1.10): the carbon price (KRBN)
# and US power-construction spending (TLPWRCONS), context for his question on
# ideological ESG objectives. The industry->exposure lookup they once fed was
# withdrawn on 2026-11-25 (src/workflows/macro/step_10_ideology_esg.py).
_krbn_hist_df = None


def _get_krbn_hist_df():
    """
    Lazily fetches and caches KRBN's real 10-year price history (see
    get_point_in_time_carbon_price's own docstring below for the full
    real-data citation).

    RULE-6 FINDING (fixed inline, found via this round's own live
    regression testing while implementing the Factor 10 rebuild -- NOT a
    course citation, and not present before this rebuild since KRBN is a
    brand-new real data source this round adds): a single live call to
    GLOBAL_DIRECT_FETCHER.fetch_10year_history("KRBN") made immediately
    after the SAME process has already made several other real Yahoo
    requests for the SAME ticker (its own OHLC price history via
    fetch_market_data, called moments earlier in the same real pipeline
    run) genuinely failed all 3 of that shared method's own built-in retry
    attempts in a real, directly-reproduced ~1-in-3 trial rate during
    verification (confirmed directly, not hypothesized: 3 fresh-process
    trials of DataFetcher().fetch_market_data("CCJ", ...) immediately
    followed by fetch_macro_data(...) returned carbon_price_provenance=
    "REAL" only once) -- a real, transient Yahoo rate-limit/cooldown window
    slightly longer than fetch_10year_history's own ~1-3s inter-attempt
    backoff can cover when this is a second rapid-fire real request burst
    to the same Yahoo host within a few seconds of the first. This already
    degrades HONESTLY (UNAVAILABLE, never a fabricated price -- see
    get_point_in_time_carbon_price's own docstring), but the resulting
    run-to-run FLAKINESS is real and undesirable, especially for a
    boundary-sensitive case (see the CCJ trough-cost xfail's own STATUS
    UPDATE in tests/test_pipeline.py, which documents this exact
    interaction). Fixed here with one extra real retry after a longer real
    cooldown pause (5s, well beyond fetch_10year_history's own longest
    single-attempt backoff) before honestly giving up -- deliberately does
    NOT touch DirectYahooChartFetcher itself (shared infra used by every
    other real price/VIX fetch in this codebase, out of this round's
    scope) -- still never fabricates a price if this second real attempt
    also fails. Kept as a shared helper (not duplicated in both
    get_point_in_time_carbon_price and get_point_in_time_carbon_price_yoy,
    which both need the same real cached DataFrame) per the DRY precedent
    this module already follows elsewhere (e.g. fetch_fred_full_series).

    REPRODUCIBILITY FIX (2026-08-24): the extra-retry mitigation described
    above reduced the flakiness but could not remove it, because the series
    was still memoized in a process-local global only -- every fresh process
    re-fetched KRBN live and could still lose the coin flip. Factor 10 was
    measured varying [6, 5, 6, 6] across four fresh processes on OTLY for
    exactly this reason, after the sector-ETF equivalent had already been
    fixed. The series is now read from, and written through to, the shared
    DuckDB price cache, so a single successful fetch makes every later process
    deterministic. The live fetch and its retry remain as the seeding path.
    """
    global _krbn_hist_df
    if _krbn_hist_df is not None:
        return _krbn_hist_df

    try:
        disk = GLOBAL_DUCKDB_CACHE.get_price_history("KRBN", "1970-01-01", "2100-01-01")
    except Exception as exc:
        logger.debug(f"KRBN disk cache read failed: {exc}")
        disk = None
    if disk is not None and not disk.empty:
        _krbn_hist_df = disk
        return _krbn_hist_df

    fetched = GLOBAL_DIRECT_FETCHER.fetch_10year_history("KRBN")
    if fetched is None:
        time.sleep(5.0)
        fetched = GLOBAL_DIRECT_FETCHER.fetch_10year_history("KRBN")
    if fetched is None or fetched.empty:
        # A failed or empty fetch is not memoised: it used to be kept in the
        # process-wide global, so one bad moment made carbon price UNAVAILABLE
        # for the rest of the process instead of being retried.
        return None
    _krbn_hist_df = fetched
    try:
        GLOBAL_DUCKDB_CACHE.store_price_history("KRBN", _krbn_hist_df)
    except Exception as exc:
        logger.debug(f"KRBN disk cache write failed: {exc}")
    return _krbn_hist_df


def get_point_in_time_carbon_price(as_of_date: str) -> "Tuple[Optional[float], str]":
    """
    Real global carbon-allowance price proxy: KraneShares Global Carbon ETF
    (KRBN) daily close on/before as_of_date. ENGINEERING JUDGMENT CALL, NOT
    a course citation (Fix-Design Phase 3, Factor 10 rebuild spec's own
    verbatim judgment-call label: "the exposure map is hand-built and
    engineering-labelled, defaulting to neutral for unmapped industries --
    honest about being a proxy beats both the current zero-information
    constant and a fake ESG feed" -- the same "honest proxy" principle
    applies here to the data SOURCE, not just the industry map). The course
    names a real "carbon-price series" input but FRED and World Bank (this
    codebase's two existing real, no-API-key macro sources) publish no
    EU-ETS or any other carbon-allowance price series at all (verified: no
    matching series id found in either). KRBN is a real, exchange-traded
    ETF (NYSEArca, real ticker, real daily quotes) that tracks the IHS
    Markit Global Carbon Index -- a market-cap-weighted basket of EU ETS,
    UK ETS, California Cap-and-Trade, and RGGI allowance futures -- so its
    real daily closing price is a genuine, live, freely-fetchable market
    proxy for the real direction of global carbon-price policy. Reuses the
    SAME real DirectYahooChartFetcher live-fetch path this module already
    uses for VIX (get_point_in_time_vix above), not a third parallel
    fetcher. Verified live at implementation time: KRBN traded in the
    low-to-mid $30s (2026-08), down from the high-$40s/low-$50s seen in
    2022 -- a real, well-documented EU ETS price pullback (oversupply/
    recession-fear driven), not an implausible number. Returns
    (None, UNAVAILABLE) -- never a fabricated price -- when the real Yahoo
    fetch has no observation on/before as_of_date (e.g. before KRBN's real
    2020-07-30 inception).
    """
    hist_df = _get_krbn_hist_df()
    if hist_df is None or hist_df.empty:
        return None, PROVENANCE_UNAVAILABLE
    # By calendar day: a freshly fetched frame carries Yahoo's session-open
    # timestamps, and a raw `index <= as_of_date` dropped that day's close.
    row = hist_df.loc[datetime_index(hist_df.index).normalize() <= pd.Timestamp(as_of_date)]
    if row.empty:
        return None, PROVENANCE_UNAVAILABLE
    return round(float(row["Close"].iloc[-1]), 2), PROVENANCE_REAL


def get_point_in_time_carbon_price_yoy(as_of_date: str) -> "Tuple[Optional[float], str]":
    """
    Real YoY %% change in the real KRBN carbon-price proxy (see
    get_point_in_time_carbon_price's own docstring for the full real-data
    citation) -- Factor 10's real "is carbon-price policy pressure rising or
    falling" input. Computed from two real daily closes (current and the
    real close nearest one calendar year earlier, via the same leap-day-safe
    pd.DateOffset arithmetic already used by _get_point_in_time_yoy /
    _get_point_in_time_point_change above), never interpolated across a
    real gap. Returns (None, UNAVAILABLE) -- never a fabricated rate --
    when either real endpoint is missing (e.g. as_of_date is within ~1 real
    year of KRBN's real 2020-07-30 inception).
    """
    hist_df = _get_krbn_hist_df()
    if hist_df is None or hist_df.empty:
        return None, PROVENANCE_UNAVAILABLE
    cur_row = hist_df.loc[datetime_index(hist_df.index).normalize() <= pd.Timestamp(as_of_date)]
    if cur_row.empty:
        return None, PROVENANCE_UNAVAILABLE
    cur_val = float(cur_row["Close"].iloc[-1])
    as_of_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    prior_str = (pd.Timestamp(as_of_dt) - pd.DateOffset(years=1)).strftime("%Y-%m-%d")
    prior_row = hist_df.loc[datetime_index(hist_df.index).normalize() <= pd.Timestamp(prior_str)]
    if prior_row.empty:
        return None, PROVENANCE_UNAVAILABLE
    prior_val = float(prior_row["Close"].iloc[-1])
    if prior_val <= 0:
        return None, PROVENANCE_UNAVAILABLE
    return round((cur_val / prior_val - 1.0) * 100.0, 2), PROVENANCE_REAL


def get_point_in_time_green_subsidy_proxy_yoy(as_of_date: str) -> Optional[float]:
    """
    Real green/clean-energy investment PROXY: YoY growth in FRED TLPWRCONS
    ("Total Construction Spending: Power in the United States", Census
    Bureau Construction Put-in-Place data, published via FRED).
    ENGINEERING JUDGMENT CALL, NOT a course citation (Fix-Design Phase 3,
    Factor 10 rebuild spec's own explicit instruction: "if the exact
    'green subsidy' concept doesn't have a clean single real FRED series,
    use the closest real, verifiable, honestly-labeled proxy and document
    the substitution as a judgment call"): no single free FRED series
    publishes government green-energy subsidy dollars directly (verified:
    no matching series id found, and FRED's own full-text search endpoint
    requires an API key this codebase does not use anywhere else). Power-
    sector construction spending is the closest real, verifiable, no-API-
    key, publicly documented proxy available: real US utility-scale power
    buildout over 2022-2026 (the real Inflation Reduction Act production/
    investment-tax-credit era) has been overwhelmingly renewables-weighted
    (EIA's own real generation-capacity-addition data shows solar+wind+
    storage were the large majority of new US utility-scale capacity in
    every year of this window), so a real acceleration in this real series
    plausibly tracks real green-subsidy-driven buildout, and a real
    deceleration plausibly tracks the opposite. This is an honest,
    disclosed SUBSTITUTION, not a claim that this series literally IS
    subsidy dollars. Reuses the existing generic `_get_point_in_time_yoy`
    (same leap-day-safe machinery already used for CPI/M2/PPI/defense-
    spending YoY above) rather than a new one-off. Returns None (never a
    fabricated rate) when there's no real observation on/before as_of_date.
    """
    return _get_point_in_time_yoy(FRED_SERIES_IDS["power_construction_spending"], as_of_date)


def _parse_shiller_date(raw_date: float) -> Optional[str]:
    """Yale's Date column encodes YYYY.MM as a float (e.g. 2023.09 = Sept 2023).

    A fraction that does not decode to a month 1-12 is not a date: None. It
    used to be clamped into range (a missing month became January), which
    stamped a real CAPE value on a month it was never observed for.
    """
    try:
        year = int(raw_date)
        month = int(round((raw_date - year) * 100))
    except (ValueError, TypeError):
        return None
    if not 1 <= month <= 12:
        return None
    return f"{year:04d}-{month:02d}-01"


def _fetch_shiller_frame() -> Optional[pd.DataFrame]:
    """Shiller's monthly workbook (its "Data" sheet), downloaded once per
    process and shared by the CAPE and the index-return series. Only a
    download that parsed into rows is memoised: a failed one used to be cached
    as an empty series, so a single network blip left CAPE UNAVAILABLE for the
    rest of the process instead of being retried -- the failure-poisoning
    class fixed for FRED and VIX."""
    global _shiller_frame_cache
    if _shiller_frame_cache is not None:
        return _shiller_frame_cache
    for url in _shiller_workbook_urls():
        try:
            # Asked under the project's own name (2026-10-06: the host answers it
            # exactly as it answered the bare browser string this used to send).
            res = http_breaker.get(url, timeout=30, headers=_SHILLER_HEADERS)
            if res.status_code != 200:
                logger.warning(f"Shiller download returned HTTP {res.status_code} from {url}")
                continue
            df = pd.read_excel(io.BytesIO(res.content), sheet_name="Data", skiprows=7)
            df = df[pd.to_numeric(df["Date"], errors="coerce").notna()]
        except Exception as exc:
            logger.warning(f"Shiller download/parse failed from {url} ({type(exc).__name__}: {exc})")
            continue
        if not df.empty:
            _shiller_frame_cache = df
            return df
    logger.warning("No Shiller workbook could be read; CAPE, the S&P dividend yield and P/E and the index "
                   "return are UNAVAILABLE")
    return None


def _shiller_workbook_urls() -> List[str]:
    """The workbook's address as Shiller's data page links it today, then the
    pinned SHILLER_CAPE_URL. A page that cannot be read or carries no link
    leaves the pinned address alone, with a warning: it may be out of date."""
    try:
        res = http_breaker.get(SHILLER_DATA_PAGE_URL, timeout=30, headers=_SHILLER_HEADERS)
        match = _SHILLER_WORKBOOK_LINK.search(res.text) if res.status_code == 200 else None
    except Exception as exc:
        logger.warning(f"Shiller's data page could not be read ({type(exc).__name__}: {exc})")
        match = None
    if match is None:
        logger.warning(f"No workbook link found on {SHILLER_DATA_PAGE_URL}; reading the pinned copy, which may "
                       f"end months before the analysis date")
        return [SHILLER_CAPE_URL]
    link = html.unescape(match.group(1))
    link = "https:" + link if link.startswith("//") else link
    return [link] if link == SHILLER_CAPE_URL else [link, SHILLER_CAPE_URL]


def fetch_shiller_cape_series() -> Dict[str, float]:
    """Real monthly Shiller CAPE series from Yale's public spreadsheet, fetched once per process."""
    global _cape_series_cache
    if _cape_series_cache is not None:
        return _cape_series_cache
    series: Dict[str, float] = {}
    df = _fetch_shiller_frame()
    if df is not None:
        for _, row in df.iterrows():
            date_str = _parse_shiller_date(float(row["Date"]))
            cape_val = row.get("CAPE")
            if date_str is not None and cape_val is not None and pd.notna(cape_val):
                series[date_str] = float(cape_val)
    if series:
        _cape_series_cache = series
    return series


def fetch_shiller_total_return_series() -> Dict[str, float]:
    """The S&P composite's monthly nominal total return from the same
    workbook, {month: return}: (P_t + D_t / 12) / P_t-1 - 1, where P is the
    month's average price and D the annualised dividend Shiller records for
    it. A month without both figures, or after one without a price, has no
    return."""
    global _shiller_return_cache
    if _shiller_return_cache is not None:
        return _shiller_return_cache
    df = _fetch_shiller_frame()
    rows = []
    if df is not None:
        for _, row in df.iterrows():
            date_str = _parse_shiller_date(float(row["Date"]))
            p, d = row.get("P"), row.get("D")
            if date_str is not None and p is not None and d is not None and pd.notna(p) and pd.notna(d) and p > 0:
                rows.append((date_str, float(p), float(d)))
    rows.sort()
    series: Dict[str, float] = {}
    for (m0, p0, _), (m1, p1, d1) in zip(rows, rows[1:]):
        if _months_apart(m0, m1) == 1:
            series[m1] = (p1 + d1 / 12.0) / p0 - 1.0
    if series:
        _shiller_return_cache = series
    return series


def fetch_shiller_dividend_yield_series() -> Dict[str, float]:
    """The S&P composite's dividend yield from the same workbook, {month:
    percent}: D / P x 100, where D is the annualised dividend Shiller records
    for the month and P its average price -- Homm's "Kurs-Dividenden-
    Verhältnis (englisch: dividend yield)", the index's dividends over its
    market value (course-pdf-28.pdf p.37). A month without both has none."""
    global _shiller_dividend_yield_cache
    if _shiller_dividend_yield_cache is not None:
        return _shiller_dividend_yield_cache
    df = _fetch_shiller_frame()
    series: Dict[str, float] = {}
    if df is not None:
        for _, row in df.iterrows():
            date_str = _parse_shiller_date(float(row["Date"]))
            p, d = row.get("P"), row.get("D")
            if date_str is not None and p is not None and d is not None and pd.notna(p) and pd.notna(d) and p > 0:
                series[date_str] = float(d) / float(p) * 100.0
    if series:
        _shiller_dividend_yield_cache = series
    return series


def fetch_shiller_price_series() -> Dict[str, float]:
    """The S&P composite's monthly average price, P, from the same workbook,
    {month: price}."""
    global _shiller_price_cache
    if _shiller_price_cache is not None:
        return _shiller_price_cache
    df = _fetch_shiller_frame()
    series: Dict[str, float] = {}
    if df is not None:
        for _, row in df.iterrows():
            date_str = _parse_shiller_date(float(row["Date"]))
            p = row.get("P")
            if date_str is not None and p is not None and pd.notna(p) and p > 0:
                series[date_str] = float(p)
    if series:
        _shiller_price_cache = series
    return series


# Shiller computes his earnings "from the S&P four-quarter totals for the
# quarter since 1926, with linear interpolation to monthly figures"; before
# 1926 they are annual figures (Cowles), interpolated.
_SHILLER_QUARTERLY_EARNINGS_FROM = "1926-01-01"


def fetch_shiller_quarterly_earnings_series() -> Dict[str, float]:
    """S&P's four-quarter total of as-reported earnings per share at the end
    of each calendar quarter, {the quarter's last month: E}, from the same
    workbook. Only the quarter's own month is a total S&P reported: the
    workbook's E for the months between is a straight line toward the NEXT
    quarter's total (January 2021 holds 105.49, a third of the way from
    December 2020's 94.13 to March 2021's 128.20), a figure nobody had in
    January. Those months are left out, as is everything before 1926."""
    global _shiller_quarterly_earnings_cache
    if _shiller_quarterly_earnings_cache is not None:
        return _shiller_quarterly_earnings_cache
    df = _fetch_shiller_frame()
    series: Dict[str, float] = {}
    if df is not None:
        for _, row in df.iterrows():
            date_str = _parse_shiller_date(float(row["Date"]))
            e = row.get("E")
            if (date_str is not None and date_str >= _SHILLER_QUARTERLY_EARNINGS_FROM
                    and int(date_str[5:7]) % 3 == 0 and e is not None and pd.notna(e)):
                series[date_str] = float(e)
    if series:
        _shiller_quarterly_earnings_cache = series
    return series


def _months_apart(a: str, b: str) -> int:
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


# ENGINEERING JUDGMENT (not a course rule): the course names no length for
# "der vergangenen X Jahre"; the whole record is used, and fewer than ten
# years of it is not called a historical average.
_MIN_INDEX_RETURN_MONTHS = 120


def get_point_in_time_index_average_return(as_of_date: str) -> Optional[Dict[str, Any]]:
    """The S&P composite's historical average annual total return, as Homm's
    CAPM appendix defines the market's side of the risk premium: "Die
    Marktrisikoprämie ergibt sich aus dem historischen durchschnittlichen
    Anlageerfolg eines Indexes (zum Beispiel DAX oder S&P 500) abzüglich der
    Verzinsung einer risikofreien Anlage (zum Beispiel Staatsanleihe)"
    (course-pdf-11, S6.1); his section 2 reads the average from "der
    täglichen beziehungsweise monatlichen Rendite der vergangenen X Jahre".

    {"annual_return": the arithmetic mean of the monthly total returns x 12,
    "months", "first", "through"} over every month of Shiller's record whose
    period had ended on as_of_date (the same knowability rule as the CAPE), or
    None when the workbook is unavailable or holds under ten years. The
    S&P 500 is the market here because every beta in this engine is measured
    against it (compute_point_in_time_beta regresses on SPY)."""
    series = fetch_shiller_total_return_series()
    months = _elapsed_observation_dates(series, as_of_date)
    if len(months) < _MIN_INDEX_RETURN_MONTHS:
        return None
    mean_monthly = sum(series[m] for m in months) / len(months)
    return {"annual_return": mean_monthly * 12.0, "months": len(months), "first": months[0], "through": months[-1]}


def get_point_in_time_cape(as_of_date: str, max_real_staleness_days: int = 45) -> Tuple[Optional[float], str]:
    """
    Real Shiller CAPE knowable on as_of_date. Each monthly row is built on that
    month's AVERAGE price, so it obeys the same period-has-elapsed rule as the
    FRED series (see "WHEN IS AN OBSERVATION KNOWABLE?"); the row dated
    as_of_date's own month used to be read, a month of look-ahead.

    The source lags live by design -- forward-carrying the last real value is
    standard practice for a slow-moving valuation metric, but it's honestly
    tagged STALE_CARRIED_FORWARD once more than `max_real_staleness_days` have
    passed since the observation's period ENDED, never silently presented as
    fresh, and UNAVAILABLE (not a fabricated number) if there's no real value
    at all (e.g. as_of_date predates 1871).
    """
    series = fetch_shiller_cape_series()
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None, PROVENANCE_UNAVAILABLE
    latest, period_end = obs
    staleness_days = _staleness_days(as_of_date, period_end)
    provenance = PROVENANCE_REAL if staleness_days <= max_real_staleness_days else PROVENANCE_STALE_CARRIED_FORWARD
    return round(series[latest], 2), provenance


# ---------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 5 (Key Bandranges & Mean Reversion) rebuild
# (course-pdf-34.pdf S4.1). Course rule (verbatim, per the Fix-Design spec):
# "Delete the per-stock P/B branch entirely (it doesn't belong in this
# factor). Rebuild as a market-wide composite -- real Shiller CAPE (already
# fetched, currently unused), Q-Ratio, Buffett-Ratio, Fed funds vs. its own
# band -- each as a z-score vs. its own historical mean, per the course's
# own +/-1-standard-deviation methodology." "Corrected finding #4": "Course's
# Factor 5 is a market-wide, company-independent valuation-band score
# (Shiller CAPE, Q-Ratio, Buffett-Ratio, dividend yield -- identical for
# every ticker on a date, by design). Per-company P/B lives in Factor 11."
#
# This module sources the four real, point-in-time inputs and their real
# z-scores. The combination logic (a market stretched rich reads as weak, his
# mean-reversion rule, course-pdf-34.pdf S4.1.5 p.13) lives in
# evaluate_factor_5_bandranges (src/workflows/macro/) -- kept separate the
# same way macro_regime.py sources F1-F4's real inputs but macro.py owns
# every factor's actual scoring.
#
# Q-RATIO (Tobin's Q approximation): real market value of nonfinational
# corporate equities (FRED NCBEILQ027S) divided by real net worth at
# Fed Flow-of-Funds current-cost/replacement value (FRED TABSNNCB -
# TLBSNNCB) -- the standard Smithers & Co / Advisor-Perspectives Q-Ratio
# replication methodology, built entirely from real, freely-available FRED
# Financial Accounts of the United States (Z1) series (verified live: Q ~=
# 1.8 as of 2026-Q1, consistent with widely-reported "Q-Ratio near all-time
# highs" commentary for this period -- not an implausible order of
# magnitude).
#
# BUFFETT-RATIO (US stock-market value to GDP). Since 2026-10-25 built from the
# Fed's Financial Accounts, like the Q-Ratio: the market value of nonfinancial
# corporate equities (NCBEILQ027S) as a percent of nominal GDP (GDP), each as
# published on the date and each converted by the units of its own vintage
# (alfred, "THE UNITS OF A VINTAGE"). Until then it was the World Bank/OECD
# Global Financial Development series DDDM01USA156NWDB, annual and frozen at
# 2020: on 2021-02-11 it had been published through 2017 (ALFRED), and for
# any date after 2022 it could only be carried forward. The Fed's series is
# quarterly and about ten weeks behind its quarter. It covers nonfinancial
# corporations' equities only; the figure says so, and its own history
# (quarterly from 1947) is what its z-score is measured against.
MIN_ZSCORE_OBSERVATIONS = 10  # ENGINEERING JUDGMENT CALL, not a course number: the course's own spec text names the "z-score vs. historical mean" methodology but gives no minimum sample size. A z-score computed from a handful of points is not a real statistic -- this floor is deliberately lower than F4's MIN_BETA_OBSERVATIONS=24 (a regression beta needs more data to be non-noisy than a plain mean/std do), but still refuses to fabricate false precision: even the sparsest of the four real series here (the annual Buffett-Ratio print, ~46 real observations by its last real 2020 print) clears this floor by ~4x.
BUFFETT_RATIO_MAX_STALENESS_DAYS = 180  # ENGINEERING JUDGMENT CALL: quarterly since 2026-10-25 (Z1 equities / GDP) -- the Q-Ratio's own window of two quarterly publication cycles; it was 730 days, two annual cycles, for the annual World Bank series it replaced.
# RULE-1/RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding, round 2):
# the round-1 fix gave Shiller CAPE (45-day) and the Buffett-Ratio (730-day)
# real staleness thresholds so their z-score provenance mirrors the raw
# value's genuine REAL/STALE_CARRIED_FORWARD tag instead of being inferred
# from "is it non-None". Q-Ratio and Fed-funds were left with ZERO staleness
# concept at all -- get_point_in_time_q_ratio/get_point_in_time_fed_funds_zscore
# would silently keep reporting a value's presence as "REAL" forever even if
# the underlying real FRED series stopped updating, exactly the failure mode
# that already happened to the Buffett-Ratio's own World Bank/OECD source
# (frozen since 2020). Both now get their own real staleness thresholds,
# mirroring the same "N real publication cycles before flagging carried-
# forward" judgment call used for CAPE/Buffett-Ratio above, scaled to each
# series' own real publication cadence:
Q_RATIO_MAX_STALENESS_DAYS = 180  # ENGINEERING JUDGMENT CALL: NCBEILQ027S/TABSNNCB/TLBSNNCB (FRED Financial Accounts of the United States, Z1) are QUARTERLY series with a real ~10-12 week publication lag -- 2 real quarterly publication cycles (~91 days each) is the judgment call used here, the same "2 cycles" convention as BUFFETT_RATIO_MAX_STALENESS_DAYS above, scaled down from an annual to a quarterly cadence rather than reusing either existing constant verbatim.
FED_FUNDS_MAX_STALENESS_DAYS = 45  # ENGINEERING JUDGMENT CALL: FEDFUNDS is a MONTHLY FRED series -- the same real publication cadence as the Shiller CAPE input above -- so this reuses CAPE's own 45-day monthly-series threshold rather than inventing a different number for a series with the same real cadence.

_q_ratio_series_cache: Optional[Dict[str, float]] = None
# The Buffett-Ratio and the corporate profit share are each one series over
# another (_ratio_series), built per date from the two as read for it.


def _real_point_in_time_zscore(series: Dict[str, float], as_of_date: str, current_value: Optional[float]) -> Optional[float]:
    """
    Real z-score of `current_value` against the real historical mean/std of
    `series`, computed ONLY from real observations on/before as_of_date (the
    same point-in-time, no-look-ahead discipline as every other real series
    in this module -- a 2021 backtest date must not see 2025's real prints
    baked into "its own historical mean"). Returns None (never a fabricated
    0.0) when current_value is None, fewer than MIN_ZSCORE_OBSERVATIONS real
    eligible observations exist, or the eligible history has ~zero real
    variance (can't divide -- a genuinely flat series).

    "On/before" means knowable: the history obeys the same period-has-elapsed
    rule as the current value, so the mean/std never include the not-yet-ended
    period the current value itself is barred from.
    """
    if current_value is None:
        return None
    eligible = [series[d] for d in _elapsed_observation_dates(series, as_of_date)]
    if len(eligible) < MIN_ZSCORE_OBSERVATIONS:
        return None
    s = pd.Series(eligible, dtype=float)
    std = s.std()
    if std is None or pd.isna(std) or std < 1e-9:
        return None
    return round(float((current_value - s.mean()) / std), 4)


def get_point_in_time_shiller_cape_zscore(as_of_date: str) -> Tuple[Optional[float], str]:
    """
    Real z-score of the real point-in-time Shiller CAPE vs its own real
    1871-present historical mean/std (point-in-time filtered, no
    look-ahead), paired with the underlying raw CAPE print's OWN real
    provenance (REAL / STALE_CARRIED_FORWARD / UNAVAILABLE from
    `get_point_in_time_cape`). RULE-4 FIX (Fix-Design Phase 3, Factor 5
    reviewer finding): a z-score computed off a stale carried-forward raw
    value is itself stale, not fresh -- the z-score's provenance must
    mirror the raw value's provenance, never be inferred independently
    from "is the z-score non-None" (that conflated "computable" with
    "current" and silently blended multi-year-stale prints into F5 while
    labeling them REAL).
    """
    cape_val, cape_prov = get_point_in_time_cape(as_of_date)
    z = _real_point_in_time_zscore(fetch_shiller_cape_series(), as_of_date, cape_val)
    if z is None:
        return None, PROVENANCE_UNAVAILABLE
    return z, cape_prov


# THE S&P 500 DIVIDEND YIELD (SOURCING_PLAN.md 1.5, 2026-10-12). Homm's
# own band for this step, read in his economic-analysis chapter (course-
# pdf-28.pdf pp.37-38): the index's yield against its mean and its first
# standard deviations. Two of his rules are carried here:
# - THE DIRECTION. A low yield is a rich market. In 2021/22 "the dividend
#   yield fell to its lowest level since the dot-com bubble ... which amounts
#   to a not inconsiderable height to fall" (p.38, translated).
# - THE WINDOW. The yield fell from 3-5 % in 1970-1990 to 1-2 % as the market
#   moved from high-paying industrial and pharmaceutical companies to
#   technology, so "to assess current levels we must leave out the period up to
#   the mid-1990s" and take "the last 30 years" (p.38, translated). Applied
#   point-in-time: the 30 years before the analysis date.
SP500_DIVIDEND_YIELD_WINDOW_YEARS = 30
SP500_DIVIDEND_YIELD_MAX_STALENESS_DAYS = 45  # monthly, like the CAPE from the same workbook


def get_point_in_time_sp500_dividend_yield(
        as_of_date: str, max_real_staleness_days: int = SP500_DIVIDEND_YIELD_MAX_STALENESS_DAYS
) -> Tuple[Optional[float], str]:
    """The S&P composite's dividend yield (percent) knowable on as_of_date,
    by the same period-has-elapsed and staleness rules as the CAPE."""
    series = fetch_shiller_dividend_yield_series()
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None, PROVENANCE_UNAVAILABLE
    latest, period_end = obs
    provenance = (PROVENANCE_REAL if _staleness_days(as_of_date, period_end) <= max_real_staleness_days
                  else PROVENANCE_STALE_CARRIED_FORWARD)
    return round(series[latest], 3), provenance


def get_point_in_time_sp500_dividend_yield_zscore(as_of_date: str) -> Tuple[Optional[float], str]:
    """Its z-score against the 30 years before as_of_date (Homm's window),
    carrying the yield's own provenance as the CAPE z-score does."""
    value, prov = get_point_in_time_sp500_dividend_yield(as_of_date)
    year = int(as_of_date[:4]) - SP500_DIVIDEND_YIELD_WINDOW_YEARS
    start = f"{year:04d}{as_of_date[4:10]}"
    window = {d: v for d, v in fetch_shiller_dividend_yield_series().items() if d >= start}
    z = _real_point_in_time_zscore(window, as_of_date, value)
    if z is None:
        return None, PROVENANCE_UNAVAILABLE
    return z, prov


# THE S&P 500 TRAILING P/E (2026-10-12): the index's price over its last four
# quarters of as-reported earnings, both from the workbook the CAPE and the
# dividend yield come from (it was UNAVAILABLE for want of a source; before
# that, a static 24.5 for every date). The price is the latest month whose
# period had ended, as for the CAPE. The earnings are the latest quarter's
# four-quarter total that was public on the date (see
# fetch_shiller_quarterly_earnings_series for why only a quarter's own month).
# WHEN A QUARTER WAS PUBLIC -- ENGINEERING JUDGMENT, no source dates it: 90
# days after it ended. A large filer's quarter is due within 40 days (10-Q)
# and its year within 60 (10-K); S&P sums them once the last is in, and the
# workbook does not say when that was. 90 days is the 10-K deadline and a
# month to compile: later than the market knew the total, never earlier.
# The workbook is today's file, so a total S&P revised after the date is read
# as revised -- as for the CAPE and the dividend yield beside it.
SP500_EARNINGS_PUBLICATION_LAG_DAYS = 90
SP500_PE_MAX_STALENESS_DAYS = 45  # the price is monthly, like the CAPE


def _quarter_public_on(quarter_month: str) -> str:
    """The day the quarter ending in `quarter_month` (YYYY-MM-01) is taken as
    public: its last day plus SP500_EARNINGS_PUBLICATION_LAG_DAYS."""
    y, m = int(quarter_month[:4]), int(quarter_month[5:7])
    last_day = datetime(y + m // 12, m % 12 + 1, 1) - timedelta(days=1)
    return (last_day + timedelta(days=SP500_EARNINGS_PUBLICATION_LAG_DAYS)).strftime("%Y-%m-%d")


def _latest_public_quarter(as_of_date: str) -> str:
    """The last month of the latest calendar quarter public on as_of_date."""
    y, m = int(as_of_date[:4]), int(as_of_date[5:7])
    while True:
        if m % 3 == 0 and _quarter_public_on(f"{y:04d}-{m:02d}-01") <= as_of_date:
            return f"{y:04d}-{m:02d}-01"
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)


def _month_name(month: str) -> str:
    return datetime.strptime(month, "%Y-%m-%d").strftime("%B %Y")


def get_point_in_time_sp500_trailing_pe(
        as_of_date: str, max_real_staleness_days: int = SP500_PE_MAX_STALENESS_DAYS
) -> Tuple[Optional[float], str, Optional[str]]:
    """(P/E, provenance, basis) of the S&P composite knowable on as_of_date.

    STALE_CARRIED_FORWARD when the price's period ended more than
    `max_real_staleness_days` before the date, or when the workbook lacks a
    quarter that was public by then and an older one is read; UNAVAILABLE
    (None) with no price or no public quarter, or when the earnings total is
    not positive -- a P/E on a loss is not a multiple. The basis says which
    month's price and which quarters' earnings the ratio sets against each
    other."""
    prices = fetch_shiller_price_series()
    obs = _latest_elapsed_observation(prices, as_of_date)
    earnings = fetch_shiller_quarterly_earnings_series()
    public = [q for q in earnings if _quarter_public_on(q) <= as_of_date]
    if obs is None or not public:
        return None, PROVENANCE_UNAVAILABLE, None
    price_month, price_period_end = obs
    quarter = max(public)
    if earnings[quarter] <= 0:
        return None, PROVENANCE_UNAVAILABLE, None
    current = (_staleness_days(as_of_date, price_period_end) <= max_real_staleness_days
               and quarter == _latest_public_quarter(as_of_date))
    basis = (f"trailing: the S&P composite's {_month_name(price_month)} average price over its as-reported "
             f"earnings for the four quarters to {_month_name(quarter)} (Shiller's workbook)")
    return (round(prices[price_month] / earnings[quarter], 2),
            PROVENANCE_REAL if current else PROVENANCE_STALE_CARRIED_FORWARD, basis)


def get_point_in_time_fed_funds_zscore(as_of_date: str, max_real_staleness_days: int = FED_FUNDS_MAX_STALENESS_DAYS,
                                       country: Optional[str] = "US") -> Tuple[Optional[float], str]:
    """
    Real z-score of the real point-in-time Fed funds rate vs its own real
    1954-present historical mean/std (point-in-time filtered, no
    look-ahead) -- the course's own literal "Fed funds vs. its own band"
    input. RULE-1/RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer
    finding, round 2): this now honestly tags the z-score
    STALE_CARRIED_FORWARD once the underlying raw FEDFUNDS print is staler
    than max_real_staleness_days (mirrors get_point_in_time_cape's own
    monthly-series staleness tagging), instead of the prior version which
    had zero staleness concept at all and would always report REAL
    whenever a z-score was computable -- the exact "provenance inferred
    from non-None-ness" bug class already fixed for CAPE/Buffett-Ratio.
    """
    # The z-score of the policy rate Factor 5 prints beside it: the listing
    # country's own (2026-11-14). It read FEDFUNDS for every country, so a German
    # listing's ECB deposit rate of -0.40% stood beside the US rate's z-score.
    sid = series_id_for("fed_funds_rate", country)
    if not sid:
        return None, PROVENANCE_UNAVAILABLE
    series = fred_series_as_of(sid, as_of_date)
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None, PROVENANCE_UNAVAILABLE
    latest, period_end = obs
    current = series[latest]
    staleness_days = _staleness_days(as_of_date, period_end)
    raw_provenance = PROVENANCE_REAL if staleness_days <= max_real_staleness_days else PROVENANCE_STALE_CARRIED_FORWARD
    z = _real_point_in_time_zscore(series, as_of_date, current)
    if z is None:
        return None, PROVENANCE_UNAVAILABLE
    return z, raw_provenance


def _q_ratio_join(equity: Dict[str, float], assets: Dict[str, float],
                  liabilities: Dict[str, float]) -> Dict[str, float]:
    series: Dict[str, float] = {}
    for d in sorted(set(equity) & set(assets) & set(liabilities)):
        net_worth = assets[d] - liabilities[d]
        if net_worth > 0:
            series[d] = round(equity[d] / net_worth, 4)
    return series


_Q_RATIO_IDS = ("corp_equities_value", "nonfin_corp_total_assets", "nonfin_corp_total_liabilities")


def build_q_ratio_series(as_of_date: Optional[str] = None) -> Dict[str, float]:
    """
    Real full-history Q-Ratio series, computed at every real date where all
    three underlying real FRED Financial Accounts series have a real
    observation (inner join -- never interpolated for a date any one of the
    three lacks real coverage).

    Given as_of_date, from the three as published on that day (ALFRED) when
    all three are -- an alfred.PublishedSeries itself -- else from today's
    file, all three alike. Today's join is cached once per process.
    """
    global _q_ratio_series_cache
    if as_of_date:
        parts = [fred_series_as_of(FRED_SERIES_IDS[k], as_of_date) for k in _Q_RATIO_IDS]
        if all(isinstance(p, alfred.PublishedSeries) for p in parts):
            # Each vintage in its own units (alfred, "THE UNITS OF A VINTAGE"):
            # converted to millions of dollars before one is set against the others.
            scales = [alfred.money_scale_as_of(FRED_SERIES_IDS[k], as_of_date) for k in _Q_RATIO_IDS]
            known = [sc for sc in scales if sc is not None]
            if len(known) < len(scales):
                return alfred.PublishedSeries({}, as_of_date[:10])   # units unknown: no ratio, not a guessed one
            scaled = [{d: v * sc for d, v in part.items()} for part, sc in zip(parts, known)]
            return alfred.PublishedSeries(_q_ratio_join(*scaled), as_of_date[:10])
    if _q_ratio_series_cache is not None:
        return _q_ratio_series_cache
    series = _q_ratio_join(*(fetch_fred_full_series(FRED_SERIES_IDS[k]) for k in _Q_RATIO_IDS))
    # An empty join means an input failed to load (fetch_fred_full_series
    # returns {} without caching on failure); memoising it would make the
    # Q-Ratio UNAVAILABLE for the rest of the process instead of retrying.
    if series:
        _q_ratio_series_cache = series
    return series


def get_point_in_time_q_ratio(as_of_date: str, max_real_staleness_days: int = Q_RATIO_MAX_STALENESS_DAYS) -> Tuple[Optional[float], str]:
    """
    Real Tobin's Q-Ratio approximation on/before as_of_date -- see the
    module comment block above for the full real-data citation.
    UNAVAILABLE (never fabricated) if no real aligned observation exists
    yet. RULE-1/RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding,
    round 2): now honestly tagged STALE_CARRIED_FORWARD once staler than
    max_real_staleness_days -- mirrors get_point_in_time_cape/
    get_point_in_time_buffett_ratio's own staleness-tagging. The prior
    version had zero staleness concept at all and would silently keep
    reporting a value's presence as REAL forever even if the underlying
    real FRED Financial Accounts (Z1) series stopped updating -- exactly
    the failure mode that already happened to the Buffett-Ratio's own
    World Bank/OECD source (frozen since 2020, see
    get_point_in_time_buffett_ratio's docstring).
    """
    series = build_q_ratio_series(as_of_date)
    # Z1 levels are END-of-quarter values stamped with the quarter's first
    # day, so the row dated inside as_of_date's own quarter is not knowable
    # yet -- the period-has-elapsed rule applies. Staleness runs from the end
    # of the observation's quarter.
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None, PROVENANCE_UNAVAILABLE
    latest, period_end = obs
    staleness_days = _staleness_days(as_of_date, period_end)
    provenance = PROVENANCE_REAL if staleness_days <= max_real_staleness_days else PROVENANCE_STALE_CARRIED_FORWARD
    return series[latest], provenance


def get_point_in_time_q_ratio_zscore(as_of_date: str) -> Tuple[Optional[float], str]:
    """
    Real z-score of the real point-in-time Q-Ratio vs its own real
    1945-present historical mean/std (point-in-time filtered, no
    look-ahead), paired with the underlying raw Q-Ratio's OWN real
    provenance (REAL / STALE_CARRIED_FORWARD / UNAVAILABLE from
    get_point_in_time_q_ratio). RULE-1/RULE-4 FIX (Fix-Design Phase 3,
    Factor 5 reviewer finding, round 2): mirrors
    get_point_in_time_shiller_cape_zscore/get_point_in_time_buffett_ratio_
    zscore's own provenance-mirroring fix -- never independently inferred
    from "is the z-score non-None".
    """
    val, prov = get_point_in_time_q_ratio(as_of_date)
    z = _real_point_in_time_zscore(build_q_ratio_series(as_of_date), as_of_date, val)
    if z is None:
        return None, PROVENANCE_UNAVAILABLE
    return z, prov


# The units of today's files of the series a ratio here divides, for a read
# without FRED_API_KEY, which cannot ask FRED for them: read from FRED's own
# metadata on 2026-10-25 ("Millions of U.S. Dollars", "Billions of Dollars").
# A key, when there is one, asks instead (alfred.money_scale_as_of).
_TODAY_FILE_MILLIONS_PER_UNIT: Dict[str, float] = {"NCBEILQ027S": 1.0, "GDP": 1e3, "CP": 1e3}


def _money_scale(series_id: str, as_of_date: str, published: bool) -> Optional[float]:
    """Millions of dollars per unit of the series as read for as_of_date: its
    vintage's units when it was read as published, else today's file's."""
    if published:
        return alfred.money_scale_as_of(series_id, as_of_date[:10])
    today = alfred.money_scale_as_of(series_id, datetime.today().strftime("%Y-%m-%d"))
    return today if today is not None else _TODAY_FILE_MILLIONS_PER_UNIT.get(series_id)


def _ratio_series(numerator_id: str, denominator_id: str, as_of_date: str, factor: float = 100.0) -> Dict[str, float]:
    """{date: numerator / denominator * factor} where both have an observation,
    both read for as_of_date and each converted to millions of dollars by its
    own units first. As published (an alfred.PublishedSeries) when ALFRED had
    the day's vintage of both; else both from today's files, never one of each
    -- a revised figure is not set against an unrevised one. Empty when either
    cannot be read or its units are unknown: no ratio, not a guessed one."""
    num, den = fred_series_as_of(numerator_id, as_of_date), fred_series_as_of(denominator_id, as_of_date)
    published = isinstance(num, alfred.PublishedSeries) and isinstance(den, alfred.PublishedSeries)
    if not published:
        num, den = fetch_fred_full_series(numerator_id), fetch_fred_full_series(denominator_id)
    s_num = _money_scale(numerator_id, as_of_date, published)
    s_den = _money_scale(denominator_id, as_of_date, published)
    if not num or not den or s_num is None or s_den is None:
        return alfred.PublishedSeries({}, as_of_date[:10]) if published else {}
    ratio = {d: round(num[d] * s_num / (den[d] * s_den) * factor, 2)
             for d in sorted(set(num) & set(den)) if den[d] > 0}
    return alfred.PublishedSeries(ratio, as_of_date[:10]) if published else ratio


def build_buffett_ratio_series(as_of_date: str) -> Dict[str, float]:
    """{quarter: US nonfinancial corporate equities at market value (Z1,
    NCBEILQ027S) as a percent of nominal GDP (GDP)}, as read for as_of_date."""
    return _ratio_series(FRED_SERIES_IDS["corp_equities_value"], FRED_SERIES_IDS["nominal_gdp"], as_of_date)


def get_point_in_time_buffett_ratio(as_of_date: str, max_real_staleness_days: int = BUFFETT_RATIO_MAX_STALENESS_DAYS) -> Tuple[Optional[float], str]:
    """
    The US Buffett-Ratio on as_of_date: the market value of nonfinancial
    corporate equities as a percent of nominal GDP, the latest quarter both
    had been published for (see BUFFETT-RATIO above). Tagged
    STALE_CARRIED_FORWARD once staler than max_real_staleness_days, never
    presented as fresh; UNAVAILABLE (not a fabricated number) when it cannot
    be built.
    """
    series = build_buffett_ratio_series(as_of_date)
    # Z1 levels are end-of-quarter values stamped with the quarter's first day,
    # GDP the quarter's flow at an annual rate stamped the same way: the
    # period-has-elapsed rule applies, and staleness runs from the quarter's end.
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None, PROVENANCE_UNAVAILABLE
    latest, period_end = obs
    staleness_days = _staleness_days(as_of_date, period_end)
    provenance = PROVENANCE_REAL if staleness_days <= max_real_staleness_days else PROVENANCE_STALE_CARRIED_FORWARD
    return round(series[latest], 2), provenance


def get_point_in_time_buffett_ratio_zscore(as_of_date: str) -> Tuple[Optional[float], str]:
    """
    z-score of the point-in-time Buffett-Ratio against its own history as
    known on the date (no look-ahead), with the raw value's own provenance
    (REAL / STALE_CARRIED_FORWARD / UNAVAILABLE), never inferred from whether
    a z-score could be computed.
    """
    val, prov = get_point_in_time_buffett_ratio(as_of_date)
    z = _real_point_in_time_zscore(build_buffett_ratio_series(as_of_date), as_of_date, val)
    if z is None:
        return None, PROVENANCE_UNAVAILABLE
    return z, prov


@dataclass
class MacroRegimeSnapshot:
    as_of_date: str
    # None when the inputs could not establish a regime -- see
    # classify_macro_regime. `rationale` then names the missing input.
    regime: Optional[str]
    rationale: str
    vix_index: Optional[float]
    cpi_yoy_pct: Optional[float]
    yield_spread_10y_2y: Optional[float]
    fed_funds_rate: Optional[float]
    recession_indicator: Optional[float]
    shiller_cape_pe: Optional[float]
    cape_provenance: str


def _nber_dating_note(as_of_date: str) -> str:
    """What NBER had dated by as_of_date, read from USREC as published that
    day: the contraction's first month, and that its end was not yet dated.
    NBER names a turning point months after it -- the trough of April 2020 was
    announced on 2021-07-19 -- so as published on 2021-02-11 USREC was still 1:
    no trough had been dated. Today's file holds the turning points dated
    since, which is look-ahead; the note is written only from a vintage."""
    series = fred_series_as_of("USREC", as_of_date)
    if not isinstance(series, alfred.PublishedSeries):
        return ""
    dates = sorted(d for d in series if d <= as_of_date[:10])
    if not dates or series[dates[-1]] < 1.0:
        return ""
    start = dates[-1]
    for d in reversed(dates):
        if series[d] < 1.0:
            break
        start = d
    return (f"; as published on the analysis date, NBER had dated this contraction from {start[:7]} and had not "
            f"dated its end -- it names turning points months after them, so this says no trough had been "
            f"dated yet, not by itself that output was still falling")


def get_point_in_time_recession_probability_observation(
        as_of_date: str, country: Optional[str]) -> Optional[Tuple[str, float]]:
    """(month, percent) of the latest Chauvet-Piger smoothed recession
    probability (FRED RECPROUSM156N) published by as_of_date, or None. US only,
    as get_point_in_time_recession_probability."""
    if (country or "").upper() != "US":
        return None
    obs = get_point_in_time_fred_observation(FRED_SERIES_IDS["recession_probability"], as_of_date)
    return (obs[0][:7], obs[1]) if obs is not None else None


# THE CREDIT CYCLE (2026-10-15). Homm's Factor 1 asks "What phase is the credit
# cycle in?" and no series in this engine answered it. Three US series, each
# read as published on the date (fred_series_as_of): the Fed's Senior Loan
# Officer Survey -- net share of banks tightening standards on C&I loans to
# large and middle-market firms (DRTSCILM, quarterly); Moody's Baa yield less
# the 10-year Treasury (BAA10Y, daily); and the Chicago Fed National Financial
# Conditions Index (NFCI, weekly; above zero tighter than average).
_CREDIT_SERIES = ("DRTSCILM", "BAA10Y", "NFCI")


def credit_cycle_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(one line on the credit cycle as published on the date, provenance);
    (None, reason) where it cannot be read. US series only."""
    if (country or "").upper() != "US":
        return None, "UNAVAILABLE_NON_US_ECONOMY"
    parts = []
    hist = get_point_in_time_fred_history("DRTSCILM", as_of_date)
    if hist:
        dates = sorted(hist)
        now = f"banks net tightening C&I lending standards {hist[dates[-1]]:+.1f}% in the survey for {dates[-1][:7]}"
        if len(dates) > 1:
            now += f" (previous survey, {dates[-2][:7]}: {hist[dates[-2]]:+.1f}%)"
        parts.append(now + " [DRTSCILM]")
    spread = get_point_in_time_fred_observation("BAA10Y", as_of_date)
    if spread is not None:
        year_ago = get_point_in_time_fred_observation(
            "BAA10Y", (datetime.strptime(as_of_date[:10], "%Y-%m-%d") - timedelta(days=365)).strftime("%Y-%m-%d"))
        text = f"Baa corporate yield less the 10-year Treasury {spread[1]:.2f}pp on {spread[0]}"
        if year_ago is not None:
            text += f" (a year earlier, {year_ago[0]}: {year_ago[1]:.2f}pp)"
        parts.append(text + " [BAA10Y]")
    nfci = get_point_in_time_fred_observation("NFCI", as_of_date)
    if nfci is not None:
        parts.append(f"Chicago Fed financial conditions index {nfci[1]:+.2f} for the week of {nfci[0]} "
                     f"(above zero tighter than average, below zero looser) [NFCI]")
    if not parts:
        return None, PROVENANCE_UNAVAILABLE
    return "; ".join(parts), PROVENANCE_REAL


# THE FEDERAL DEFICIT (2026-10-15). Factor 9 reads the government's part in
# the market; the engine gave it the debt ratio and no deficit, so the fiscal
# stance -- how much the state was spending beyond its revenue as of the date
# -- went unread. US series, each as published on the date: the Monthly
# Treasury Statement's surplus or deficit (MTSDS133FMS, millions USD), nominal
# GDP (GDP, billions USD, seasonally adjusted annual rate) and the fiscal-year
# deficit as a share of GDP (FYFSGDA188S).
def fiscal_deficit_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(one line on the US federal deficit as published on the date,
    provenance); (None, reason) where it cannot be read."""
    if (country or "").upper() != "US":
        return None, "UNAVAILABLE_NON_US_ECONOMY"
    parts = []
    mts = get_point_in_time_fred_history("MTSDS133FMS", as_of_date)
    months = sorted(mts)
    if len(months) >= 12:
        last12 = sum(mts[m] for m in months[-12:]) / 1000.0
        text = f"federal surplus (+) or deficit (-) over the 12 months to {months[-1][:7]}: {last12:+,.1f}bn USD"
        gdp = get_point_in_time_fred_observation("GDP", as_of_date)
        if gdp is not None and gdp[1] > 0:
            text += f" = {last12 / gdp[1] * 100:+.1f}% of GDP ({gdp[0][:7]} quarter, annual rate)"
        if len(months) >= 24:
            prior12 = sum(mts[m] for m in months[-24:-12]) / 1000.0
            text += f"; the 12 months before: {prior12:+,.1f}bn USD"
        parts.append(text + " [MTSDS133FMS, GDP]")
    fy = get_point_in_time_fred_observation("FYFSGDA188S", as_of_date)
    if fy is not None:
        parts.append(f"fiscal year {fy[0][:4]}: {fy[1]:+.1f}% of GDP [FYFSGDA188S]")
    if not parts:
        return None, PROVENANCE_UNAVAILABLE
    return "; ".join(parts), PROVENANCE_REAL


# THE STATE'S FINANCES, COUNTRY BY COUNTRY (2026-11-01). Most of Factor 9's
# measurable questions are fiscal (course-pdf-34.pdf S4.1.9 pp.15-16): "Nimmt die
# Regierung eines Landes vermehrt Kredite auf und verdrängt private Kredite?",
# "Wie viel Prozent des BIPs (oder der Staatseinnahmen) beträgt die Verschuldung
# des Staates?", "Wie hoch ist die Staatsquote des fokussierten Marktes?", "Erhöht
# der Staat die Steuern ...?", "Wirken sich Subventionen positiv auf eine Branche
# aus?". The step had the World Bank's central-government debt, which is empty for
# Germany, France and Japan, and a deficit for the US alone. The IMF's
# general-government series sit on FRED under one code pattern per country, and
# ALFRED holds them as published. The World Bank's government-finance series have
# no vintages, so a year counts as known from July 1 of the year after it (the rule
# of military_expenditure_fact), and the line says the values are today's file.
IMF_GOVERNMENT_SERIES = (("general government gross debt", "GGGDTA{cc}A188N", "% of GDP"),
                         ("general government net lending (+) or borrowing (-)", "GGNLBA{cc}A188N", "% of GDP"))
WORLD_BANK_GOVERNMENT_SERIES = (("central government expense", "GC.XPN.TOTL.GD.ZS", "% of GDP"),
                                ("general government final consumption", "NE.CON.GOVT.ZS", "% of GDP"),
                                ("central government tax revenue", "GC.TAX.TOTL.GD.ZS", "% of GDP"),
                                ("subsidies and other transfers", "GC.XPN.TRFT.ZS", "% of central government expense"),
                                ("bank credit to the private sector", "FD.AST.PRVT.GD.ZS", "% of GDP"))
IMF_PATH_YEARS = 6
WORLD_BANK_PATH_YEARS = 3
# The years stop well before the date: early in a year the IMF's last full year is
# more than a year old, so a sudden rise in the debt does not show. The BIS's credit
# statistics sit on FRED under one code pattern per economy, quarterly and with vintages: credit to
# the general government, at market value and so on another basis than the IMF's debt,
# and to the private sector and to households, which answer "verdrängt private
# Kredite" beside the state's own line. His theory compares the states ("Schauen wir
# uns nun die heutige Staatsverschuldung verschiedener Nationalstaaten an",
# course-pdf-28.pdf pp.47-48, naming Japan, Italy, France, Spain, the US and Germany),
# so those and the euro area stand beside the listing's country. Probed 2026-11-01 as
# published on the cases' dates for US, DE, CA, SE, FR, JP, GB, IT, CH, AU and XM;
# China, India and Brazil have private credit but no government line. The IMF's
# Staatsquote and revenue are not on FRED, and its DataMapper refuses automated access
# (403), so his "Staatsquote" and debt against revenue have only the World Bank's
# central-government figures.
BIS_CREDIT_SERIES = (("credit to the general government, at market value", "Q{cc}GAM770A"),
                     ("credit to the private non-financial sector", "Q{cc}PAM770A"),
                     ("credit to households", "Q{cc}HAM770A"))
BIS_OTHER_STATES = (("US", "the US"), ("JP", "Japan"), ("DE", "Germany"), ("FR", "France"), ("IT", "Italy"),
                    ("ES", "Spain"), ("XM", "the euro area"))
BIS_COMPARISON_QUARTERS = 40    # ten years back from the newest quarter (engineering judgment)
WORLD_BANK_PRIVATE_CREDIT = "FD.AST.PRVT.GD.ZS"


def _year_path(values: List[Tuple[int, float]]) -> str:
    return ", ".join(f"{y} {v:.1f}" for y, v in values)


def _published_note(as_of_date: str, ids: List[str]) -> str:
    basis = fred_series_basis(as_of_date)
    todays = [s for s in ids if s in basis and basis[s] != ALFRED_BASIS]
    return "as published on the date" if not todays else f"as published on the date, except today's file for {', '.join(todays)}"


def _bis_credit_blocks(as_of_date: str, cc: str) -> Tuple[List[str], bool]:
    """(the country's credit as quarterly paths and the other states' debt beside
    it, whether the private sector's line was read)."""
    day = datetime.strptime(as_of_date[:10], "%Y-%m-%d")
    parts, ids = [], []
    for name, pattern in BIS_CREDIT_SERIES:
        sid = pattern.format(cc=cc)
        steps = _quarterly_steps(get_point_in_time_fred_history(sid, as_of_date))
        if steps:
            parts.append(f"{name} (% of GDP): " + ", ".join(f"{d[:7]} {v:.1f}" for d, v in steps))
            ids.append(sid)
    others, other_ids = [], []
    for code, name in BIS_OTHER_STATES:
        sid = BIS_CREDIT_SERIES[0][1].format(cc=code)
        steps = [] if code == cc else _quarterly_steps(get_point_in_time_fred_history(sid, as_of_date),
                                                       points=BIS_COMPARISON_QUARTERS + 1)
        if not steps:
            continue
        line = f"{name} {steps[-1][0][:7]} {steps[-1][1]:.1f} (against {steps[0][0][:7]} {steps[0][1]:.1f})"
        lending_id = IMF_GOVERNMENT_SERIES[1][1].format(cc=code)
        lending = sorted((int(d[:4]), v) for d, v in fred_series_as_of(lending_id, as_of_date).items() if int(d[:4]) < day.year)
        if lending:
            line += f", net lending {lending[-1][0]} {lending[-1][1]:.1f}"
            other_ids.append(lending_id)
        others.append(line)
        other_ids.append(sid)
    blocks = []
    if parts:
        blocks.append(f"BIS, quarterly, {_published_note(as_of_date, ids)}: {'; '.join(parts)} [{', '.join(ids)}]")
    if others:
        blocks.append(f"Other states, {_published_note(as_of_date, other_ids)}: credit to the general government "
                      f"(% of GDP, BIS), newest quarter against ten years before it, and the last year's net lending "
                      f"(% of GDP, IMF): {'; '.join(others)}")
    return blocks, BIS_CREDIT_SERIES[1][1].format(cc=cc) in ids


# Factor 10's second question, "wie wirtschaftlich effizient agiert die führende
# Regierung einer Region?" (course-pdf-34 S4.1.10 p.16), and the over-regulation
# his text names beside it (p.17): the World Bank's Worldwide Governance
# Indicators of government effectiveness and regulatory quality, each an estimate
# on a scale of about -2.5 to +2.5 (HOMM_GOVERNMENT_EFFECTIVENESS, 2026-11-25; off
# until measured on the cases and companies outside them, Rule 5 check 8).
GOVERNMENT_EFFECTIVENESS_ENV = "HOMM_GOVERNMENT_EFFECTIVENESS"
WGI_SOURCE = 3
WGI_SERIES = (("government effectiveness", "GOV_WGI_GE.EST"), ("regulatory quality", "GOV_WGI_RQ.EST"))
# ENGINEERING JUDGMENT (conservative, not a release calendar): the indicators'
# yearly update comes out in the autumn of the next year, so a year counts from
# the end of October of the year after. That can withhold a figure already out;
# it cannot hand over one that was not. The World Bank serves today's file, which
# revises past years with every update; the line says so.
WGI_LAG_DAYS = 304


def government_effectiveness_enabled() -> bool:
    return os.environ.get(GOVERNMENT_EFFECTIVENESS_ENV, "0").strip().lower() in ("1", "true", "on", "yes")


def government_effectiveness_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(the two indicators for `country`, each over its last three years published
    by the date, provenance); (None, UNAVAILABLE) with neither."""
    cc = (country or "").upper()
    if not cc:
        return None, PROVENANCE_UNAVAILABLE
    read_as_of = (datetime.strptime(as_of_date[:10], "%Y-%m-%d") - timedelta(days=WGI_LAG_DAYS)).strftime("%Y-%m-%d")
    parts, found = [], False
    for name, code in WGI_SERIES:
        series = fetch_world_bank_full_series(code, cc, source=WGI_SOURCE)
        years = recent_elapsed_world_bank_years(series, read_as_of) if series else []
        if not years:
            parts.append(f"{name} [{code}] UNAVAILABLE")
            continue
        found = True
        parts.append(f"{name} [{code}] " + ", ".join(f"{y}: {series[str(y)]:+.2f}" for y in sorted(years[:3])))
    if not found:
        return None, PROVENANCE_UNAVAILABLE
    return (f"World Bank Worldwide Governance Indicators for {cc} (estimates, about -2.5 to +2.5; the years "
            f"published by the date, read from today's file, which revises past years): " + "; ".join(parts),
            "REAL")


def government_finance_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(the state's finances in the listing's country as known on the date, each
    figure's path over the last years, provenance); (None, UNAVAILABLE) with no
    figure at all."""
    cc = (country or "").upper()
    if not cc:
        return None, PROVENANCE_UNAVAILABLE
    day = datetime.strptime(as_of_date[:10], "%Y-%m-%d")
    imf_parts, imf_ids, imf_missing, all_published = [], [], [], True
    for name, pattern, unit in IMF_GOVERNMENT_SERIES:
        sid = pattern.format(cc=cc)
        series = fred_series_as_of(sid, as_of_date)
        known = sorted((int(d[:4]), v) for d, v in series.items() if int(d[:4]) < day.year)
        if known:
            imf_parts.append(f"{name} ({unit}): {_year_path(known[-IMF_PATH_YEARS:])}")
            imf_ids.append(sid)
            all_published = all_published and isinstance(series, alfred.PublishedSeries)
        else:
            # Said, not dropped (2026-11-14): Sweden's debt and deficit came back
            # empty and the line read as if the IMF had nothing to say.
            imf_missing.append(f"{name} [{sid}]")
    wb_parts, wb_ids = [], []
    last_known = day.year - 1 if (day.month, day.day) >= (7, 1) else day.year - 2
    bis_blocks, bis_private = _bis_credit_blocks(as_of_date, cc)
    for name, code, unit in WORLD_BANK_GOVERNMENT_SERIES:
        if code == WORLD_BANK_PRIVATE_CREDIT and bis_private:
            continue
        series = fetch_world_bank_full_series(code, cc)
        known = sorted((int(y), v) for y, v in series.items() if y.isdigit() and int(y) <= last_known)
        if known and day.year - known[-1][0] <= MAX_WORLD_BANK_AGE_YEARS:
            wb_parts.append(f"{name} ({unit}): {_year_path(known[-WORLD_BANK_PATH_YEARS:])}")
            wb_ids.append(code)
    blocks = []
    if imf_parts:
        basis = "as published on the date" if all_published else "today's files, period-end rule"
        blocks.append(f"IMF, {basis}: {'; '.join(imf_parts)} [{', '.join(imf_ids)}]")
    blocks.extend(bis_blocks)
    if wb_parts:
        blocks.append("World Bank, today's file, a year counted as known from July 1 of the year after it: "
                      f"{'; '.join(wb_parts)} [{', '.join(wb_ids)}]")
    if not blocks:
        return None, PROVENANCE_UNAVAILABLE
    if imf_missing:
        blocks.insert(1 if imf_parts else 0,
                      f"IMF, no year before the date's year read for {cc}: {'; '.join(imf_missing)} (UNAVAILABLE)")
    return ". ".join(blocks), PROVENANCE_REAL


# HIS LEADING INDICATORS, AS PATHS (2026-11-01). Factor 1 asks "Deuten Indikatoren
# auf einen Wechsel des Zyklusabschnitts hin (kurz-, mittel- oder langfristig)?"
# (course-pdf-34.pdf S4.1.1) and Factor 7 "Wie interpretiere ich die
# Marktindikatoren?" (S4.1.7). His economic chapter names the early ones: money
# velocity, the yield curve ("der wohl wichtigste und treffsicherste Indikator"),
# consumer sentiment, and new orders and housing starts (course-pdf-28.pdf S5.1
# pp.24-28). The engine showed the spread as one number. A turn is a path, so each
# indicator is read at quarterly steps over two years. Outside the US the country's
# own series stand in where FRED has them (10y less 3m for the curve, its survey,
# its orders or production), and the US lines stand beside them, labelled: his market
# is the S&P 500 in every Factor 7, and his theory reads these indicators on the US.
US_LEADING_INDICATORS = (("the yield curve, 10y less 2y (percentage points)", "T10Y2Y"),
                         ("M2 money velocity", "M2V"),
                         ("consumer sentiment, University of Michigan", "UMCSENT"),
                         ("new orders, nondefense capital goods excluding aircraft (USD m)", "NEWORDER"),
                         ("housing starts (thousands, annual rate)", "HOUST"),
                         ("the inventory-to-sales ratio, total business", "ISRATIO"))
COUNTRY_LEADING_INDICATORS = (("consumer confidence survey", "consumer_sentiment"),
                              ("manufacturing orders or production series", "manufacturers_new_orders"),
                              ("business confidence survey", "business_confidence"))
INDICATOR_PATH_POINTS = 9   # the latest reading and eight quarters back from it


def _quarterly_steps(history: Dict[str, float], points: int = INDICATOR_PATH_POINTS) -> List[Tuple[str, float]]:
    """The newest observation and the last one at or before each 3-month step back
    from it, oldest first; a step the series does not reach is left out."""
    days = sorted(history)
    if not days:
        return []
    newest = datetime.strptime(days[-1][:10], "%Y-%m-%d")
    steps: List[Tuple[str, float]] = []
    for k in range(points):
        months = newest.year * 12 + (newest.month - 1) - 3 * k
        target = f"{months // 12:04d}-{months % 12 + 1:02d}-{min(newest.day, 28):02d}" if k else days[-1]
        i = bisect_right(days, target)
        if i and (not steps or days[i - 1] != steps[-1][0]):
            steps.append((days[i - 1], history[days[i - 1]]))
    return list(reversed(steps))


def _indicator_path(name: str, history: Dict[str, float]) -> Optional[str]:
    steps = _quarterly_steps(history)
    if not steps:
        return None
    return f"{name}: " + ", ".join(f"{d[:7]} {v:,.2f}" if abs(v) < 1000 else f"{d[:7]} {v:,.0f}" for d, v in steps)


def leading_indicators_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(his leading indicators for the listing's country, each a two-year path as
    known on the date, provenance); (None, UNAVAILABLE) with no series."""
    cc = (country or "").upper()
    if not cc:
        return None, PROVENANCE_UNAVAILABLE
    parts, ids = [], []
    if cc != "US":
        long_id, short_id = series_id_for("treasury_10y_yield", cc), FRED_SERIES_IDS_BY_COUNTRY.get(cc, {}).get("short_rate_3m")
        if long_id and short_id:
            long_h, short_h = (get_point_in_time_fred_history(s, as_of_date) for s in (long_id, short_id))
            curve = {d: long_h[d] - short_h[d] for d in long_h if d in short_h}
            part = _indicator_path(f"the yield curve of {cc}, 10y less 3m (percentage points)", curve)
            if part:
                parts.append(part)
                ids.extend([long_id, short_id])
        for name, field_name in COUNTRY_LEADING_INDICATORS:
            sid = FRED_SERIES_IDS_BY_COUNTRY.get(cc, {}).get(field_name)
            part = _indicator_path(f"{name} of {cc}", get_point_in_time_fred_history(sid, as_of_date)) if sid else None
            if part:
                parts.append(part)
                ids.append(sid)
    for name, sid in US_LEADING_INDICATORS:
        part = _indicator_path(name if cc == "US" else f"the US, {name}", get_point_in_time_fred_history(sid, as_of_date))
        if part:
            parts.append(part)
            ids.append(sid)
    if not parts:
        return None, PROVENANCE_UNAVAILABLE
    return f"{'; '.join(parts)} ({_published_note(as_of_date, ids)}) [{', '.join(ids)}]", PROVENANCE_REAL


# HOW FAR THE MARKET FELL FROM SIMILAR VALUATIONS (2026-11-01). Factor 7 asks
# "Besteht das Risiko einer Korrektur oder gar eines Crashs? Wenn ja, wie hoch ist
# der mögliche Drawdown?" (course-pdf-34.pdf S4.1.7), and nothing measured it.
# ENGINEERING JUDGMENT, not his rule, and labelled so in the line: the S&P composite's
# monthly averages from Shiller's workbook; for every month with its CAPE z-score
# computed from the history up to that month, the lowest average in the following
# 12 months against that month's. The months near today's z-score are set beside all
# months. Only months whose 12 months had passed by the date count. The window and
# the band are this engine's choice, and no figure of his is read off a case.
DRAWDOWN_HORIZON_MONTHS = 12
DRAWDOWN_ZSCORE_BAND = 0.5
DRAWDOWN_MIN_HISTORY_MONTHS = 240


def _quartiles_of_loss(losses: List[Tuple[float, str]]) -> str:
    ordered = sorted(v for v, _ in losses)
    worst = min(losses)
    return (f"a median {abs(ordered[len(ordered) // 2]) * 100:.0f}% below the starting level, one time in four at least "
            f"{abs(ordered[len(ordered) // 4]) * 100:.0f}% below, at worst {abs(worst[0]) * 100:.0f}% (from {worst[1][:7]})")


def market_drawdown_history_fact(as_of_date: str) -> Tuple[Optional[str], str]:
    """(how far the US market fell within a year from valuations like the date's,
    provenance); (None, UNAVAILABLE) when the series or the z-score cannot be read."""
    z_now, prov = get_point_in_time_shiller_cape_zscore(as_of_date)
    prices, cape = fetch_shiller_price_series(), fetch_shiller_cape_series()
    if z_now is None or prov != PROVENANCE_REAL or not prices or not cape:
        return None, PROVENANCE_UNAVAILABLE
    knowable = set(_elapsed_observation_dates(prices, as_of_date))
    months = sorted(m for m in cape if m in prices and m in knowable)
    all_losses: List[Tuple[float, str]] = []
    near: List[Tuple[float, str]] = []
    total, squares = 0.0, 0.0
    for i, m in enumerate(months):
        total += cape[m]
        squares += cape[m] ** 2
        n = i + 1
        if n < DRAWDOWN_MIN_HISTORY_MONTHS or i + DRAWDOWN_HORIZON_MONTHS >= len(months):
            continue
        variance = squares / n - (total / n) ** 2
        if variance <= 0:
            continue
        z = (cape[m] - total / n) / math.sqrt(variance)
        ahead = [prices[x] for x in months[i + 1:i + 1 + DRAWDOWN_HORIZON_MONTHS]]
        loss = (min(min(ahead) / prices[m] - 1.0, 0.0), m)
        all_losses.append(loss)
        if abs(z - z_now) <= DRAWDOWN_ZSCORE_BAND:
            near.append(loss)
    if not all_losses:
        return None, PROVENANCE_UNAVAILABLE
    text = f"S&P composite, Shiller's monthly averages, CAPE z-score on the date {z_now:+.2f}. "
    if near:
        text += (f"In the {DRAWDOWN_HORIZON_MONTHS} months after the {len(near)} months with a z-score within "
                 f"{DRAWDOWN_ZSCORE_BAND} of that, the lowest average stood {_quartiles_of_loss(near)}. ")
    else:
        text += f"No earlier month had a z-score within {DRAWDOWN_ZSCORE_BAND} of that. "
    text += (f"After all {len(all_losses)} months since {all_losses[0][1][:4]}: {_quartiles_of_loss(all_losses)}. "
             f"Engineering judgment, not his rule; a US market measure, and monthly averages understate the lows.")
    return text, PROVENANCE_REAL


def _quarter_label(d: str) -> str:
    return f"{d[:4]}-Q{(int(d[5:7]) - 1) // 3 + 1}"


# CORPORATE PROFIT MARGINS (2026-10-25). His Factor 1 question "Wie entwickeln
# sich die Profitmargen der Unternehmen?" (course-pdf-34.pdf S4.1.1) had no
# input: `corporate_profits_after_tax` (CP) sat in FRED_SERIES_IDS unread. The
# economy-wide answer, as published on the date: US corporate profits after
# tax (NIPA, CP) as a share of nominal GDP (GDP), both quarterly at an annual
# rate -- the latest quarter, a year before, and the range of the five years
# to it. US series only.
def corporate_profit_share_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(one line on US corporate profits as a share of GDP as published on the
    date, provenance); (None, reason) where it cannot be read."""
    if (country or "").upper() != "US":
        return None, "UNAVAILABLE_NON_US_ECONOMY"
    series = _ratio_series(FRED_SERIES_IDS["corporate_profits_after_tax"], FRED_SERIES_IDS["nominal_gdp"], as_of_date)
    obs = _latest_elapsed_observation(series, as_of_date)
    if obs is None:
        return None, PROVENANCE_UNAVAILABLE
    latest = obs[0]
    text = f"US corporate profits after tax {series[latest]:.1f}% of GDP in {_quarter_label(latest)}"
    year_ago = f"{int(latest[:4]) - 1}{latest[4:]}"
    window = [v for d, v in series.items() if f"{int(latest[:4]) - 5}{latest[4:]}" < d <= latest]
    details = []
    if year_ago in series:
        details.append(f"a year earlier {series[year_ago]:.1f}%")
    if len(window) >= 8:
        details.append(f"over the five years to it {min(window):.1f}% to {max(window):.1f}%")
    if details:
        text += f" ({'; '.join(details)})"
    basis = "as published on the date" if isinstance(series, alfred.PublishedSeries) else "today's files, period-end rule"
    return f"{text}, {basis} [CP / GDP]", PROVENANCE_REAL


# THE CENTRAL BANK'S OWN PROJECTIONS (2026-10-25). His Factor 1 question "Wie
# verhalten sich die Zentralbanken bezüglich der Leitzinsentscheidungen und
# Geldmenge?" (course-pdf-34.pdf S4.1.1) was answered from the rates the Fed
# had set; what it said it expected went unread. The FOMC's Summary of
# Economic Projections, medians, as published on the date -- from ALFRED only,
# since today's file holds every later meeting's projections: real GDP growth,
# the unemployment rate, PCE inflation and the federal funds rate for the
# current year and the two after it, and the longer run. US only.
FOMC_PROJECTION_SERIES = (("real GDP growth", "GDPC1MD"), ("unemployment rate", "UNRATEMD"),
                          ("PCE inflation", "PCECTPIMD"), ("federal funds rate", "FEDTARMD"))


def central_bank_projections_fact(as_of_date: str, country: Optional[str]) -> Tuple[Optional[str], str]:
    """(one line on the FOMC's median projections as published on the date,
    provenance); (None, reason) where they cannot be read."""
    if (country or "").upper() != "US":
        return None, "UNAVAILABLE_NON_US_ECONOMY"
    year = as_of_date[:4]
    parts, release = [], None
    for label, sid in FOMC_PROJECTION_SERIES:
        proj = alfred.projection_as_of(sid, as_of_date) or {}
        ahead = [(d[:4], v) for d, v in sorted(proj.items()) if d[:4] >= year][:3]
        longer = alfred.projection_as_of(sid + "LR", as_of_date) or {}
        longer_last = max(longer) if longer else None
        if longer_last and (release is None or longer_last > release):
            release = longer_last
        if not ahead and not longer_last:
            continue
        text = f"{label} " + ", ".join(f"{y} {v:g}%" for y, v in ahead)
        if longer_last:
            text += ("" if not ahead else ",") + f" longer run {longer[longer_last]:g}%"
        parts.append(text)
    if not parts:
        return None, PROVENANCE_UNAVAILABLE
    return ("the FOMC's median projections (Summary of Economic Projections"
            + (f" of {release}" if release else "") + ", as published on the date): " + "; ".join(parts)
            + " [GDPC1MD, UNRATEMD, PCECTPIMD, FEDTARMD and their longer-run series]"), PROVENANCE_REAL


# MILITARY EXPENDITURE (2026-10-15), the demand of the defence industry. Homm
# reads it worldwide -- "the global trend points toward rising military
# spending", with China's and Russia's expansion behind it -- and the engine had
# only US federal defence outlays. SIPRI's figures, as the World Bank carries
# them (MS.MIL.XPND.CD, current USD). SIPRI publishes a year at the end of the
# following April and the World Bank carries it from mid-year, so a year counts
# as known from July 1 of the year after it. The values are the World Bank's
# current file, and SIPRI revises earlier years: the line says so.
_MILEX_ECONOMIES = (("WLD", "world"), ("USA", "the US"), ("CHN", "China"), ("RUS", "Russia"))


def military_expenditure_fact(as_of_date: str) -> Tuple[Optional[str], str]:
    """(world, US, Chinese and Russian military expenditure in the latest year
    known on the date, with its growth, provenance); (None, UNAVAILABLE)."""
    day = datetime.strptime(as_of_date[:10], "%Y-%m-%d")
    last = day.year - 1 if (day.month, day.day) >= (7, 1) else day.year - 2
    parts = []
    for code, name in _MILEX_ECONOMIES:
        series = fetch_world_bank_full_series("MS.MIL.XPND.CD", code)
        value = series.get(str(last))
        if not value:
            continue
        text = f"{name} {value / 1e9:,.0f}bn USD in {last}"
        growth = []
        prev = series.get(str(last - 1))
        if prev:
            growth.append(f"{(value / prev - 1) * 100:+.1f}% on {last - 1}")
        five = series.get(str(last - 5))
        if five:
            growth.append(f"{((value / five) ** 0.2 - 1) * 100:+.1f}% a year since {last - 5}")
        parts.append(text + (f" ({', '.join(growth)})" if growth else ""))
    if not parts:
        return None, PROVENANCE_UNAVAILABLE
    return ("military expenditure in current USD (SIPRI, via the World Bank; the latest year SIPRI had "
            "published by the date, values from today's file, which SIPRI revises): " + "; ".join(parts)), \
        PROVENANCE_REAL


def _recession_read(as_of_date: str, country: Optional[str], rec_series: Optional[str],
                    recession_flag: Optional[float]) -> Tuple[Optional[bool], str]:
    """(is the economy in recession on as_of_date -- None when it cannot be
    read, what was read).

    THE US READS THE REAL-TIME PROBABILITY, NOT NBER'S DATING (2026-10-15).
    NBER names a turning point months after it: the 2020 trough was announced
    on 2021-07-19, so read as published (ALFRED) USREC stayed 1 through the
    recovery, and every analysis dated in between was classified RECESSION --
    Lockheed's 2021-02-11 among them, where the smoothed probability published
    that day read 0.3% for 2020-12. The Chauvet-Piger probability is the
    posterior of a two-state dynamic-factor Markov-switching model over four
    monthly coincident series (payroll employment, industrial production, real
    personal income ex transfers, real manufacturing and trade sales; FRED's
    series notes): the economy is called in recession when that state is the
    likelier of the two, >= 50%. Measured as published: 87% for 2008-06 and 100%
    for 2020-04 (recession); 0.8% for 2009-08, a year before NBER dated that
    trough. NBER's flag stays in the text when it is set, as what the dating
    had and had not announced. Without the probability the flag is used, and
    the text says so. Other countries have no such probability and read their
    own indicator (series_id_for("recession_indicator")).
    """
    obs = get_point_in_time_recession_probability_observation(as_of_date, country) if rec_series == "USREC" else None
    if obs is not None:
        month, pct = obs
        text = f"real-time recession probability {pct:.1f}% for {month} as published (Chauvet-Piger, FRED RECPROUSM156N)"
        if recession_flag is not None and recession_flag >= 1.0:
            text += _nber_dating_note(as_of_date)
        return pct >= 50.0, text
    if recession_flag is None:
        return None, ""
    # NAME THE SERIES AND SAY WHAT IT MEASURES. This string used to read
    # "NBER-dated recession indicator (FRED USREC) active" for every country.
    # For Germany the flag actually comes from DEUREC, which is "OECD based
    # Recession Indicators ... from the Period following the Peak through the
    # Trough" -- a turning-point signal, not a dated contraction, and on a
    # different (discontinued) basis. A live run read the US label off German
    # data and reasoned about NBER dating-committee lag for an indicator that
    # has no dating committee, concluding "late recession, stabilising" where
    # the signal says "past the peak, rolling over" -- the opposite direction
    # of travel.
    what = ("NBER-dated business-cycle contraction"
            if rec_series == "USREC" else
            "OECD peak-to-trough turning-point indicator (past the cycle "
            "peak and declining -- NOT a dated contraction)")
    active = recession_flag >= 1.0
    text = f"{what} (FRED {rec_series}) {'active' if active else 'not active'}"
    if active and rec_series == "USREC":
        text += _nber_dating_note(as_of_date) + "; the real-time recession probability was unavailable"
    return active, text


def classify_macro_regime(as_of_date: str, country: Optional[str]) -> MacroRegimeSnapshot:
    """
    Real threshold-based regime classification from the real series above.
    Thresholds (VIX>=30 crisis, CPI YoY>4% elevated, CAPE>=32 richly valued)
    are standard, widely-cited market reference points, not literal course
    numbers -- flagged the same way the plan flags every other engineering
    default in this codebase. Verified against known historical inflection
    points in tests/test_macro_regime.py (2020-03 COVID crash -> CRISIS,
    2022 hiking-cycle CPI spike -> STAGFLATION/RECESSION-leaning).

    NO DEFAULT REGIME. The tests run in priority order (CRISIS, RECESSION,
    STAGFLATION, BOOM, then EXPANSION), and a regime is named only when every
    higher-priority test was actually MEASURED and ruled out. The final branch
    used to read "No crisis/recession/stagflation/boom trigger; default
    expansion regime" -- which is also what an all-None read produced, so a
    provider outage was reported as a measured EXPANSION. The BOOM test
    likewise treated a missing VIX as low volatility. When an input a test
    needs is missing, `regime` is None and the rationale names the missing
    input and any evidence that was measured.

    `country` is required (it used to default to "US"): the economy being
    classified. None/"" is an UNKNOWN economy, not the US.
    """
    # VIX and CAPE stay global on purpose: they describe the market a position
    # is hedged against, not the company's home economy (see COUNTRY_SCOPED_FIELDS).
    vix = get_point_in_time_vix(as_of_date)
    cpi_yoy = get_point_in_time_cpi_yoy(as_of_date, country)
    spread = _term_spread(as_of_date, country)
    _ff = series_id_for("fed_funds_rate", country)
    fed_funds = get_point_in_time_fred_value(_ff, as_of_date) if _ff else None
    _rec = series_id_for("recession_indicator", country)
    recession_flag = get_point_in_time_fred_value(_rec, as_of_date) if _rec else None
    in_recession, recession_text = _recession_read(as_of_date, country, _rec, recession_flag)
    cape, cape_prov = get_point_in_time_cape(as_of_date)
    gdp_yoy = _real_gdp_growth_pct(as_of_date, country)
    gdp_quarter = _real_gdp_quarter_change_pct(as_of_date, country)
    stagnating = _stagnating(gdp_yoy, gdp_quarter)
    gdp_text = (f"real GDP {_signed_pct(gdp_quarter)} on the quarter before and {_signed_pct(gdp_yoy)} on the "
                f"year, as published")

    def _undetermined(missing: str, blocked_test: str) -> Tuple[None, str]:
        seen = [f"{name}={val}" for name, val in (
            ("US_VIX", vix), ("recession_indicator", recession_flag), ("CPI_YoY", cpi_yoy),
            ("term_spread", spread), ("US_CAPE", cape),
        ) if val is not None]
        return None, (f"UNAVAILABLE: {missing} unavailable for {country or 'an unknown country'} on "
                      f"{as_of_date}, so {blocked_test} cannot be ruled out and no regime is named. "
                      f"Measured: {', '.join(seen) if seen else 'nothing'}.")

    regime: Optional[str]
    if vix is not None and vix >= 30.0:
        regime, rationale = REGIME_CRISIS, f"US VIX={vix:.1f} >= 30 crisis threshold"
    elif vix is None:
        regime, rationale = _undetermined("VIX", "the CRISIS test (VIX >= 30)")
    elif in_recession is None:
        regime, rationale = _undetermined(
            f"the recession indicator ({_rec or 'no series for this country'})", "the RECESSION test")
    elif in_recession:
        regime, rationale = REGIME_RECESSION, recession_text[0].upper() + recession_text[1:]
    elif cpi_yoy is None:
        regime, rationale = _undetermined("CPI YoY", "the STAGFLATION test (CPI YoY > 4%)")
    elif cpi_yoy > 4.0 and stagnating is None:
        regime, rationale = _undetermined(
            "real GDP growth", "the STAGFLATION test (CPI YoY > 4% in a stagnating economy)")
    elif cpi_yoy > 4.0 and stagnating:
        # Both of his legs (course-pdf-28 p.13): a stagnating economy and high
        # inflation. Until 2026-11-14 CPI alone named it, whatever growth did.
        # The spread only chooses the wording; it never decides the regime.
        regime, rationale = REGIME_STAGFLATION, (
            (f"Inverted yield curve ({spread:+.2f}) + " if spread is not None and spread < 0 else "")
            + f"elevated CPI YoY ({cpi_yoy:+.1f}%) in a stagnating economy ({gdp_text})")
    elif cape is None:
        regime, rationale = _undetermined("Shiller CAPE", "the BOOM test (CAPE >= 32 with VIX < 18)")
    elif cape >= 32.0 and vix < 18.0:
        regime, rationale = REGIME_BOOM, f"Richly valued (US CAPE={cape:.1f}) with low volatility (US VIX={vix})"
    else:
        regime, rationale = REGIME_EXPANSION, (
            f"No crisis/recession/stagflation/boom trigger on a complete read "
            f"(US VIX={vix}, {recession_text}, CPI YoY={cpi_yoy}, US CAPE={cape})")
    if regime in (REGIME_BOOM, REGIME_EXPANSION) and cpi_yoy is not None and cpi_yoy > 4.0:
        # High inflation in a growing economy is no stagflation; it is named.
        rationale += f"; CPI YoY {cpi_yoy:+.1f}% is high, but the economy is growing ({gdp_text}), so no stagflation"
    if regime in (REGIME_STAGFLATION, REGIME_BOOM) and recession_text:
        rationale += f"; {recession_text}"

    return MacroRegimeSnapshot(
        as_of_date=as_of_date,
        regime=regime,
        rationale=rationale,
        vix_index=vix,
        cpi_yoy_pct=cpi_yoy,
        yield_spread_10y_2y=spread,
        fed_funds_rate=fed_funds,
        recession_indicator=recession_flag,
        shiller_cape_pe=cape,
        cape_provenance=cape_prov,
    )


HOME_COUNTRY_ENV = "HOMM_HOME_COUNTRY"


def home_country_enabled() -> bool:
    """Factors 1, 8 and 9 read the issuer's home country beside the listing's
    where they differ (user decision 2026-11-14, "both"); =0 turns it off."""
    return os.environ.get(HOME_COUNTRY_ENV, "1").strip().lower() not in ("0", "false", "off", "no")


def home_country_facts(as_of_date: str, home: str, listing: Optional[str], basis: str) -> Dict[str, str]:
    """Factor 1, 8 and 9's readings of the issuer's home country, each one line
    keyed by its step: the cycle phase and the central bank (Factor 1, with the
    leading indicators), prices, wages and the central bank (Factor 8), the
    state's finances (Factor 9) -- each read for `home` by the same functions
    that read the listing's country. Kept out of the dossier's series count, like
    the switched facts (_switched_step_facts)."""
    head = (f"HOME_COUNTRY[{home}] (the issuer's home country, from {basis}; the other macro lines of this "
            f"step read the listing's country, {listing or 'UNAVAILABLE'})")
    return _economy_lines(as_of_date, home, head, ("Factor 1", "Factor 8", "Factor 9"))


def _economy_lines(as_of_date: str, country: str, head: str, steps: Tuple[str, ...]) -> Dict[str, str]:
    """One economy's readings for the steps named, each line opened by `head`."""
    token = _snapshot_basis.set(None)
    try:
        regime = classify_macro_regime(as_of_date, country)
        gdp_year, gdp_quarter = _real_gdp_growth_pct(as_of_date, country), _real_gdp_quarter_change_pct(as_of_date, country)
        _ur = series_id_for("unemployment_rate", country)
        unemployment = get_point_in_time_fred_value(_ur, as_of_date) if _ur else None
        monetary = format_monetary_cycle_position(get_monetary_cycle_position(as_of_date, country))
        leading, _ = leading_indicators_fact(as_of_date, country)
        government, _ = government_finance_fact(as_of_date, country) if "Factor 9" in steps else (None, None)
        cpi = get_point_in_time_cpi_yoy(as_of_date, country)
        wages = get_point_in_time_eci_yoy(as_of_date, country)
    finally:
        _snapshot_basis.reset(token)
    phase = (f"real GDP {_signed_pct(gdp_quarter)} on the quarter before and {_signed_pct(gdp_year)} on the year; "
             f"unemployment {f'{unemployment:.1f}%' if unemployment is not None else 'UNAVAILABLE'}; "
             f"cycle phase {regime.regime or 'UNAVAILABLE'} ({regime.rationale})")
    lines = {
        "Factor 1": (f"{head}: {phase}; {monetary}; "
                     + (f"leading indicators: {leading}" if leading else "leading indicators UNAVAILABLE")),
        "Factor 8": f"{head}: CPI {_signed_pct(cpi)} YoY; wages {_signed_pct(wages)} YoY; {monetary}",
        "Factor 9": f"{head}: " + (government or "the state's finances UNAVAILABLE for this country"),
    }
    return {k: v for k, v in lines.items() if k in steps}


# The US economy beside a listing outside it (HOMM_US_AS_GLOBAL, 2026-11-25; off
# until measured on the cases and companies outside them, Rule 5 check 8). His
# questions ask about the global economy as well as the region's: "Wie entwickelt
# sich die Arbeitslosenquote sowohl in der regionalen als auch globalen
# Weltwirtschaft?" (Factor 1, course-pdf-34 S4.1.1 p.9) and Factor 8's whole
# subject, the "globaler Trend" (S4.1.8 p.14). Reading the US economy for the
# global one is ENGINEERING JUDGMENT, not his rule: it is the largest economy and
# issues the currency most of the world's trade and debt are written in, and it
# is the economy this engine reads completely, every series as published.
US_AS_GLOBAL_ENV = "HOMM_US_AS_GLOBAL"


def us_as_global_enabled() -> bool:
    return os.environ.get(US_AS_GLOBAL_ENV, "0").strip().lower() in ("1", "true", "on", "yes")


# THE DEMAND THE STEP FETCHES (2026-11-25; off until measured). Factor 2's demand
# driver and Factor 6's world demand are chosen in code, by the industry's name: a
# company whose industry reads "defense", "aerospace & defense" or "military"
# gets US defence outlays (FDEFX) and world military expenditure (SIPRI); every
# other company gets its sector's series. A hand-made selection by industry
# (Rule 5), which one held-out case's industry happens to fit. With this switch
# no industry word chooses a series: that company takes its sector's series like
# any other, and Factors 2 and 6 get the date-locked tools
# (router.step_tools.enabled_for) to fetch the demand of the customers their
# questions name -- his Factor 2 asks who the customers are and how large the
# addressable market is (course-pdf-34 S4.1.2, p.10).
DEMAND_FROM_TOOLS_ENV = "HOMM_DEMAND_FROM_TOOLS"


def demand_from_tools_enabled() -> bool:
    return os.environ.get(DEMAND_FROM_TOOLS_ENV, "0").strip().lower() in ("1", "true", "on", "yes")


def global_reference_facts(as_of_date: str, listing: Optional[str], home: Optional[str]) -> Dict[str, str]:
    """Factor 1 and 8's readings of the US economy for a listing whose country,
    and whose issuer's home country, are both outside the US; {} otherwise (the
    US is then already read)."""
    if not listing or "US" in (listing.upper(), (home or "").upper()):
        return {}
    head = (f"GLOBAL_REFERENCE[US] (the US economy beside the listing's region, for his questions on the global "
            f"economy -- course-pdf-34 S4.1.1 and S4.1.8; the US standing for it is engineering judgment, not his "
            f"rule; the other macro lines of this step read {listing})")
    return _economy_lines(as_of_date, "US", head, ("Factor 1", "Factor 8"))


def _switched_step_facts(as_of_date: str, country: Optional[str]) -> Tuple[Tuple[Optional[str], str], ...]:
    """The facts one step reads behind its own switch. Each states its own basis in
    its line, so its series stay out of the dossier's count of series read: that line
    is in every step's prompt, and the count would change every step's prompt and
    cached answer, with the switches off too. The run manifest still lists them
    (fred_series_basis)."""
    token = _snapshot_basis.set(None)
    try:
        return (government_finance_fact(as_of_date, country), leading_indicators_fact(as_of_date, country),
                market_drawdown_history_fact(as_of_date))
    finally:
        _snapshot_basis.reset(token)


def build_real_macro_snapshot(as_of_date: str, country: Optional[str]) -> Dict[str, Any]:
    """The snapshot below, with "fred_series_basis": {series id: where it was
    read from} for every FRED series it read (fred_series_as_of)."""
    token = _snapshot_basis.set({})
    try:
        snapshot = _build_real_macro_snapshot(as_of_date, country)
        snapshot["fred_series_basis"] = dict(sorted((_snapshot_basis.get() or {}).items()))
        return snapshot
    finally:
        _snapshot_basis.reset(token)


def _build_real_macro_snapshot(as_of_date: str, country: Optional[str]) -> Dict[str, Any]:
    """
    Assemble every real, point-in-time macro field this codebase can source
    for free, keyed to match `MacroEconomicData`'s field names directly.
    Each field degrades independently and honestly (a missing GDP print
    doesn't null out a present CPI print): a field that could not be measured
    is None here, and `data_fetcher.py::fetch_macro_data` reports it
    UNAVAILABLE. `regime` is None when the regime was not determinable (see
    classify_macro_regime).

    `country` is the ISO-2 economy of the company being scored; None/"" is an
    unknown economy, whose country-scoped fields are all None.
    """
    snap = classify_macro_regime(as_of_date, country)
    gdp = _real_gdp_growth_pct(as_of_date, country)
    m2_yoy = get_point_in_time_m2_yoy(as_of_date, country)
    commodity_yoy = get_point_in_time_commodity_yoy(as_of_date)
    recession_prob = get_point_in_time_recession_probability(as_of_date, country)
    business_inventory_yoy = get_point_in_time_business_inventory_yoy(as_of_date, country)
    consumer_sentiment = get_point_in_time_consumer_sentiment(as_of_date, country)
    # Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild --
    # real, point-in-time sector demand-driver series (see the four
    # `get_point_in_time_*` docstrings above for real sourcing detail).
    population_growth = get_point_in_time_population_growth(as_of_date, country)
    elderly_population_growth_yoy = get_point_in_time_elderly_population_growth_yoy(as_of_date, country)
    # Internet penetration is the World aggregate for every company by design
    # (see its docstring); the other three follow the company's economy.
    internet_penetration_yoy_pp = get_point_in_time_internet_penetration_yoy_pp(as_of_date)
    defense_spending_yoy = get_point_in_time_defense_spending_yoy(as_of_date, country)
    # Fix-Design Phase 3, Factor 5 (Key Bandranges & Mean Reversion) rebuild
    # -- real market-wide valuation-composite inputs + their real z-scores
    # (see the module comment block above get_point_in_time_q_ratio for the
    # full course citation and real-data sourcing detail). Deliberately
    # company-independent: none of these calls take a ticker/market argument.
    shiller_cape_zscore, shiller_cape_zscore_prov = get_point_in_time_shiller_cape_zscore(as_of_date)
    sp500_dividend_yield, _ = get_point_in_time_sp500_dividend_yield(as_of_date)
    sp500_dividend_yield_zscore, sp500_dividend_yield_zscore_prov = \
        get_point_in_time_sp500_dividend_yield_zscore(as_of_date)
    sp500_pe, sp500_pe_prov, sp500_pe_basis = get_point_in_time_sp500_trailing_pe(as_of_date)
    credit_fact, credit_prov = credit_cycle_fact(as_of_date, country)
    fiscal_fact, fiscal_prov = fiscal_deficit_fact(as_of_date, country)
    (government_fact, government_prov), (leading_fact, leading_prov), (drawdown_fact, drawdown_prov) = \
        _switched_step_facts(as_of_date, country)
    profit_fact, profit_prov = corporate_profit_share_fact(as_of_date, country)
    projections_fact, projections_prov = central_bank_projections_fact(as_of_date, country)
    # RULE-1/RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding,
    # round 2): fed_funds_zscore/q_ratio/q_ratio_zscore now return
    # (value, provenance) tuples too, mirroring shiller_cape_zscore/
    # buffett_ratio's own real staleness-aware provenance -- see the
    # get_point_in_time_fed_funds_zscore/get_point_in_time_q_ratio*
    # docstrings above for the full citation.
    fed_funds_zscore, fed_funds_zscore_prov = get_point_in_time_fed_funds_zscore(as_of_date, country=country)
    q_ratio, q_ratio_prov = get_point_in_time_q_ratio(as_of_date)
    q_ratio_zscore, q_ratio_zscore_prov = get_point_in_time_q_ratio_zscore(as_of_date)
    buffett_ratio_pct, buffett_ratio_prov = get_point_in_time_buffett_ratio(as_of_date)
    buffett_ratio_zscore, buffett_ratio_zscore_prov = get_point_in_time_buffett_ratio_zscore(as_of_date)
    # Fix-Design Phase 3, Factor 8 (Global Cost Trends) rebuild -- real
    # "labour" and "financing" cost-trend drivers (see the two
    # `get_point_in_time_*` docstrings above for full course citation and
    # real-data sourcing detail). `commodity_yoy` above (already fetched for
    # the pre-existing `commodity_index_yoy` field) is F8's real "materials"
    # term -- see this round's own report for why it was NOT actually wired
    # to any factor before this rebuild (the spec's "mis-wired to Factor 6"
    # note was stale post-F6-rebuild).
    # The wage index of the snapshot's own country, like every level series.
    eci_series_id = series_id_for("employment_cost_index", country)
    sentiment_series_id = series_id_for("consumer_sentiment", country)
    eci_yoy = get_point_in_time_eci_yoy(as_of_date, country)
    # Same country as the snapshot's own `fed_funds_rate` level above.
    fed_funds_series_id = series_id_for("fed_funds_rate", country)
    fed_funds_change_yoy = get_point_in_time_fed_funds_change_yoy(as_of_date, country)
    # Fix-Design Phase 3, Factor 10 (Ideology & Leadership / ESG) rebuild --
    # real carbon-price and green-subsidy-proxy trend series (see the two
    # `get_point_in_time_*` docstrings above for full real-data citation and
    # the honest-proxy/substitution disclosures). Deliberately
    # company-independent, same as Factor 5's real valuation-composite
    # inputs above: identical for every ticker scored on the same
    # as_of_date. Factor 10's per-company differentiation comes from the
    # separate hand-built industry exposure-tier lookup in macro.py.
    carbon_price_yoy_pct, carbon_price_prov = get_point_in_time_carbon_price_yoy(as_of_date)
    green_subsidy_proxy_yoy = get_point_in_time_green_subsidy_proxy_yoy(as_of_date)

    return {
        "gdp_growth_rate": gdp,
        "fed_funds_rate": snap.fed_funds_rate,
        "cpi_inflation_rate": snap.cpi_yoy_pct,
        "yield_spread_10y_2y": snap.yield_spread_10y_2y,
        "m2_money_supply_yoy": m2_yoy,
        "vix_index": snap.vix_index,
        "shiller_cape_pe": snap.shiller_cape_pe,
        "sp500_pe_ratio": sp500_pe,
        "sp500_pe_ratio_provenance": sp500_pe_prov,
        "sp500_pe_basis": sp500_pe_basis,
        "credit_cycle_fact": credit_fact,
        "credit_cycle_provenance": credit_prov,
        "fiscal_deficit_fact": fiscal_fact,
        "fiscal_deficit_provenance": fiscal_prov,
        "government_finance_fact": government_fact,
        "government_finance_provenance": government_prov,
        "leading_indicators_fact": leading_fact,
        "leading_indicators_provenance": leading_prov,
        "market_drawdown_history_fact": drawdown_fact,
        "market_drawdown_history_provenance": drawdown_prov,
        "corporate_profit_fact": profit_fact,
        "corporate_profit_provenance": profit_prov,
        "central_bank_projections_fact": projections_fact,
        "central_bank_projections_provenance": projections_prov,
        "commodity_index_yoy": commodity_yoy,
        "recession_probability": recession_prob,
        "regime": snap.regime,
        "regime_rationale": snap.rationale,
        "cape_provenance": snap.cape_provenance,
        # Fix-Design Phase 3, Factor 1 rebuild -- real, previously-absent series:
        "business_inventory_yoy": business_inventory_yoy,
        "consumer_sentiment_index": consumer_sentiment,
        # Fix-Design Phase 3, Factor 2 rebuild -- real, previously-absent
        # sector demand-driver series (population_growth_rate replaces the
        # old non-point-in-time World Bank call, see RULE-6 comment above):
        "population_growth_rate": population_growth,
        "elderly_population_growth_yoy": elderly_population_growth_yoy,
        "internet_penetration_yoy_pp": internet_penetration_yoy_pp,
        "defense_spending_yoy": defense_spending_yoy,
        # Fix-Design Phase 3, Factor 8 (Global Cost Trends) rebuild -- real,
        # previously-absent labour/financing cost-trend series:
        "eci_yoy": eci_yoy,
        "eci_series_id": eci_series_id,
        "consumer_sentiment_series_id": sentiment_series_id,
        "fed_funds_change_yoy": fed_funds_change_yoy,
        "fed_funds_series_id": fed_funds_series_id,
        # Fix-Design Phase 3, Factor 5 rebuild -- real market-wide valuation
        # composite inputs + z-scores (see comment block above):
        "shiller_cape_zscore": shiller_cape_zscore,
        # RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding): the
        # z-score's own provenance, mirroring the underlying raw CAPE
        # print's real provenance -- see get_point_in_time_shiller_cape_zscore.
        "shiller_cape_zscore_provenance": shiller_cape_zscore_prov,
        "sp500_dividend_yield_pct": sp500_dividend_yield,
        "sp500_dividend_yield_zscore": sp500_dividend_yield_zscore,
        "sp500_dividend_yield_zscore_provenance": sp500_dividend_yield_zscore_prov,
        "fed_funds_zscore": fed_funds_zscore,
        # RULE-1/RULE-4 FIX (round 2): fed-funds z-score's own real
        # provenance (REAL / STALE_CARRIED_FORWARD / UNAVAILABLE), mirroring
        # the underlying raw FEDFUNDS print's real staleness -- see
        # get_point_in_time_fed_funds_zscore.
        "fed_funds_zscore_provenance": fed_funds_zscore_prov,
        "q_ratio": q_ratio,
        # RULE-1/RULE-4 FIX (round 2): the real Q-Ratio's own provenance --
        # see get_point_in_time_q_ratio.
        "q_ratio_provenance": q_ratio_prov,
        "q_ratio_zscore": q_ratio_zscore,
        # RULE-1/RULE-4 FIX (round 2): the Q-Ratio z-score's own real
        # provenance, mirroring the underlying raw Q-Ratio's real staleness
        # -- see get_point_in_time_q_ratio_zscore.
        "q_ratio_zscore_provenance": q_ratio_zscore_prov,
        "buffett_ratio_pct": buffett_ratio_pct,
        "buffett_ratio_provenance": buffett_ratio_prov,
        "buffett_ratio_zscore": buffett_ratio_zscore,
        # RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding): same
        # provenance-mirroring fix as shiller_cape_zscore_provenance above,
        # for the Buffett-Ratio z-score -- see
        # get_point_in_time_buffett_ratio_zscore.
        "buffett_ratio_zscore_provenance": buffett_ratio_zscore_prov,
        # Fix-Design Phase 3, Factor 10 rebuild -- real carbon-price and
        # green-subsidy-proxy YoY trend series (see comment block above):
        "carbon_price_yoy_pct": carbon_price_yoy_pct,
        "carbon_price_provenance": carbon_price_prov,
        "green_subsidy_proxy_yoy": green_subsidy_proxy_yoy,
        # green_subsidy_proxy_yoy has no independently-sourced staleness/
        # source-failure signal beyond "is it None" (same as eci_yoy/
        # fed_funds_change_yoy above, a real FRED YoY computation with no
        # separate raw-value provenance leg) -- provenance is set directly
        # in data_fetcher.py's fetch_macro_data from "is this non-None",
        # the same pattern already used for eci_yoy/fed_funds_change_yoy.
    }


# ---------------------------------------------------------------------------
# DIRECTION OF TRAVEL
#
# Factor 1 measured the cycle phase. His question asks where it is heading:
# "Deuten Indikatoren auf einen Wechsel der Zyklusphase hin (kurz-, mittel-
# oder langfristig)?" (course-pdf-34.pdf S4.1.1 p.9), and nothing in the engine
# measured that. His band's "empfehlen wir, die Punkte nicht vorausschauend zu
# vergeben" is about awarding points, and the engine awards none. This function
# reports the trajectory; it does not score it. (Rule 5, 2026-10-18: this note
# used to justify it by what he did in the six held-out cases, over his text.)
# ---------------------------------------------------------------------------

def get_regime_trajectory(as_of_date: str, country: Optional[str], lookbacks_months: tuple = (3, 6)) -> Dict[str, Any]:
    """Where the cycle is, where it was, and which way the leading indicators point.

    Every value is the real point-in-time observation on/before its own anchor
    date, so the six-month-ago read is what was knowable six months before
    `as_of_date` -- not a revision published since. An indicator with no real
    coverage at an anchor is omitted, never interpolated.

    The regime reads and the four indicator directions follow `country`, the
    company's own economy, through the same series map as the snapshot
    (series_id_for / _term_spread). An indicator with no national series is
    reported unavailable; the US series never stands in for it (it used to be
    the US trajectory for every company).

    `regime_changed_in_window` is None (not False) when the current regime or
    every earlier one is undetermined: "no change" cannot be claimed off a
    missing read.
    """
    if not lookbacks_months:
        raise ValueError("get_regime_trajectory: lookbacks_months is empty; there is no window to read")
    now = classify_macro_regime(as_of_date, country)
    history: Dict[str, Optional[str]] = {}
    for months in lookbacks_months:
        anchors = _month_end_anchors(as_of_date, months)
        if not anchors:
            history[f"{months}m_ago"] = None
            continue
        try:
            history[f"{months}m_ago"] = classify_macro_regime(anchors[0], country).regime
        except Exception:              # a genuinely uncovered earlier date
            history[f"{months}m_ago"] = None

    earlier = [v for v in history.values() if v is not None]
    changed: Optional[bool] = (
        None if now.regime is None or not earlier else any(v != now.regime for v in earlier)
    )

    # Direction over the window, for the indicators Homm's own questions name.
    window = max(lookbacks_months)
    directions: Dict[str, Dict[str, Any]] = {}
    def _series_reader(field: str):
        sid = series_id_for(field, country)
        return (lambda anchor: get_point_in_time_fred_value(sid, anchor)) if sid else None

    for label, reader, higher_is_better in (
        ("unemployment", _series_reader("unemployment_rate"), False),
        ("new_orders", _series_reader("manufacturers_new_orders"), True),
        ("consumer_sentiment", _series_reader("consumer_sentiment"), True),
        ("yield_curve_term_spread", (lambda anchor: _term_spread(anchor, country)) if country else None, True),
    ):
        if reader is None:
            directions[label] = {"available": False}
            continue
        levels: Dict[str, float] = {}
        months_before: Dict[str, int] = {}
        # The trend as read on the date: one vintage, the analysis date's (the
        # regime N months ago, above, is what was knowable then -- its own).
        # The newest reading is the date's own, the one every other line of the
        # dossier reads; the month-end anchors before the date used until
        # 2026-11-12 left the latest published month out (on 2009-03-09,
        # February's sentiment, published on 2009-02-27) and called a five-month
        # change six.
        with _vintage_of(as_of_date):
            for k, anchor in _trailing_month_anchors(as_of_date, window):
                v = reader(anchor)
                if v is not None:
                    levels[anchor] = v
                    months_before[anchor] = k
        dates = sorted(levels)
        if len(dates) < 2:
            directions[label] = {"available": False}
            continue
        first, last = levels[dates[0]], levels[dates[-1]]
        change = round(last - first, 3)
        high_at, low_at = max(dates, key=lambda d: levels[d]), min(dates, key=lambda d: levels[d])
        directions[label] = {
            "available": True,
            "from": round(first, 3),
            "to": round(last, 3),
            "change": change,
            # Where the window's high and low fell (2026-11-14): the two ends alone
            # read "improving" across a peak inside the window, and the check held
            # Factor 1 to that word when it read the fall from the peak.
            "high": round(levels[high_at], 3), "high_at": high_at,
            "low": round(levels[low_at], 3), "low_at": low_at,
            "turned": high_at not in (dates[0], dates[-1]) or low_at not in (dates[0], dates[-1]),
            # the months between the two readings' anchors, not the count of readings
            "months": months_before[dates[0]] - months_before[dates[-1]],
            # "improving" is stated relative to the economy, not to any position
            # -- whether that helps a given thesis is the factor's judgment.
            # None for an exactly unchanged reading, which used to print as
            # "deteriorating".
            "improving": None if change == 0 else ((change > 0) if higher_is_better else (change < 0)),
        }

    return {
        "country": country,
        "regime_now": now.regime,
        "regime_rationale": now.rationale,
        "regime_history": history,
        "regime_changed_in_window": changed,
        "indicator_directions": directions,
        "window_months": window,
    }


def format_regime_trajectory(traj: Dict[str, Any]) -> str:
    """One line the model can read, or an honest statement that it is unavailable."""
    if not traj:
        return "REGIME_TRAJECTORY: UNAVAILABLE"
    hist = ", ".join(f"{k.replace('_', ' ')}: {v or 'UNAVAILABLE'}" for k, v in traj["regime_history"].items())
    moves = []
    for label, d in traj["indicator_directions"].items():
        if not d.get("available"):
            moves.append(f"{label} UNAVAILABLE")
        else:
            how = "flat" if d["improving"] is None else ("improving" if d["improving"] else "deteriorating")
            turn = (f"; within the window high {d['high']} as read on {d['high_at']}, low {d['low']} as read on "
                    f"{d['low_at']}" if d.get("turned") else "")
            moves.append(f"{label} {d['from']} -> {d['to']} ({d['change']:+.3g} over {d['months']}m, end against "
                         f"start {how}{turn})")
    now = traj["regime_now"] or f"UNAVAILABLE ({traj.get('regime_rationale')})"
    changed = traj["regime_changed_in_window"]
    economy = traj.get("country") or "UNAVAILABLE"
    return (f"REGIME_NOW ({economy} series): {now} | EARLIER: {hist} | "
            f"CHANGED_IN_WINDOW: {'UNAVAILABLE' if changed is None else changed} | "
            f"LEADING_INDICATOR_DIRECTION ({economy} series) over {traj['window_months']}m: " + "; ".join(moves))


# ---------------------------------------------------------------------------
# IS THE END MARKET STILL GROWING, OR SATURATING?
#
# Factor 2 reads one demand-driver value: the 65+ cohort's growth for
# healthcare, population growth for consumer, defense outlays for defense,
# internet penetration for tech. A single reading cannot say whether that
# market is opening or closing. His section asks how much growth potential is
# left and notes that saturated markets rarely pay a very high return
# (course-pdf-34.pdf S4.1.2 p.10). (Rule 5, 2026-10-18: this note used to cite
# two held-out cases' scores and sentences.)
#
# The same driver measured at earlier dates answers the first of those. Each
# reading uses the existing point-in-time accessors, so every value is what was
# knowable at its own date.
# ---------------------------------------------------------------------------

def _shift_years(as_of_date: str, years: int) -> str:
    d = datetime.strptime(as_of_date, "%Y-%m-%d")
    try:
        return d.replace(year=d.year - years).strftime("%Y-%m-%d")
    except ValueError:                     # 29 Feb
        return d.replace(year=d.year - years, day=28).strftime("%Y-%m-%d")


def get_demand_driver_trend(driver_key: str, as_of_date: str, country: Optional[str],
                            lookbacks_years: tuple = (3, 5), secular_years: tuple = (10, 20)) -> Dict[str, Any]:
    """The same demand driver, measured now and at earlier dates.

    Returns the readings plus a direction. "Decelerating" is the saturation
    signal: an end market whose driver is growing more slowly than it was is
    closing, whatever the latest absolute number looks like.

    And the SECULAR trend (2026-10-07): the mean of the driver read once a
    year over the last 10 and 20 years. Homm's last two questions for Factor 2
    are whether the industry rides a secular trend and what its average annual
    growth rate is ("Surft die Branche auf einem säkularen Trend? Wie hoch ist
    die durchschnittliche jährliche Wachstumsrate?", course-pdf-34 S4.1.2); a
    three- and five-year comparison answers neither. A window with any year
    unmeasured has no mean.

    The readers follow `country` (the 65+ cohort and population from the
    World Bank for that country; FDEFX only for the US); internet penetration
    is the World aggregate for every company by design. They used to be the
    US series for every company.
    """
    readers = {
        "healthcare": lambda d: get_point_in_time_elderly_population_growth_yoy(d, country),
        "consumer": lambda d: get_point_in_time_population_growth(d, country),
        "other": lambda d: get_point_in_time_population_growth(d, country),
        "tech": get_point_in_time_internet_penetration_yoy_pp,
        "defense": lambda d: get_point_in_time_defense_spending_yoy(d, country),
    }
    reader = readers.get(driver_key)
    if reader is None:
        return {"available": False, "reason": f"no real driver series for bucket {driver_key!r}"}

    def _read(date_str):
        try:
            return reader(date_str)
        except Exception:
            return None

    now = _read(as_of_date)
    if now is None:
        return {"available": False, "reason": f"no real {driver_key} driver observation on/before {as_of_date}"}

    history = {}
    for years in lookbacks_years:
        v = _read(_shift_years(as_of_date, years))
        history[f"{years}y_ago"] = round(v, 3) if v is not None else None

    yearly = [now] + [_read(_shift_years(as_of_date, k)) for k in range(1, max(secular_years, default=0))]
    secular = {f"{n}y_mean": (round(sum(yearly[:n]) / n, 3) if all(v is not None for v in yearly[:n]) else None)
               for n in secular_years}

    earlier = [v for v in history.values() if v is not None]
    if not earlier:
        return {"available": True, "now": round(now, 3), "history": history, "secular": secular,
                "direction": "UNKNOWN",
                "note": "no earlier real observation, so acceleration is not readable"}

    oldest = earlier[-1]
    change = now - oldest
    # ENGINEERING JUDGMENT, not course-cited: a tenth of a point either way is
    # noise on these series, so only a larger move is called a direction.
    if abs(change) < 0.1:
        direction = "FLAT"
    else:
        direction = "ACCELERATING" if change > 0 else "DECELERATING"
    return {"available": True, "now": round(now, 3), "history": history, "secular": secular,
            "change": round(change, 3), "direction": direction}


def format_demand_driver_trend(driver_key: str, trend: Dict[str, Any]) -> str:
    if not trend.get("available"):
        return f"END_MARKET_TREND: UNAVAILABLE -- {trend.get('reason', 'no real series')}. A data gap, not a finding."
    hist = ", ".join(f"{k}: {v if v is not None else 'UNAVAILABLE'}" for k, v in trend["history"].items())
    secular = trend.get("secular") or {}
    secular_note = (" SECULAR_TREND (the same driver read once a year, each reading point-in-time): mean "
                    + ", ".join(f"{v if v is not None else 'UNAVAILABLE'} over the last {k.split('y')[0]} years"
                                for k, v in secular.items()) + "."
                    if secular else "")
    if trend.get("direction") == "UNKNOWN":
        return f"END_MARKET_TREND: {trend['now']} now; {trend['note']}.{secular_note}"
    # Says what the reading is evidence of, and stops. The second sentence used
    # to quote one case study's own score and verbatim wording as the reason a
    # deceleration matters -- handed to every Factor 2 run, that case's
    # included. How Homm weighs a saturating market is the method rubric's job
    # (course-pdf-34 S4.1.2; course-pdf-32 on growth stocks), not this line's.
    return (f"END_MARKET_TREND [{trend['direction']}]: the {driver_key} demand driver reads {trend['now']} now "
            f"against {hist} ({trend['change']:+.3g} over the window). A DECELERATING driver is evidence that "
            f"the end market is saturating; an ACCELERATING one, that it is still opening.{secular_note}")


# ---------------------------------------------------------------------------
# HOW MUCH ROOM IS LEFT
#
# Factor 8 measures input costs. His question also asks whether they lead to a
# "virtuosen (positiv), vitiösen (negativ) oder einem neutralen globalen Trend"
# (course-pdf-34.pdf S4.1.8 p.14): how much room the central banks still have,
# and whether the virtuous cycle is ending. (Rule 5, 2026-10-18: this note used
# to quote three held-out cases' scores and sentences.)
#
# The concept is policy room, and it is measurable: a policy rate near zero
# cannot be cut, inflation above target blocks easing, and a money supply already
# contracting says the easing has stopped. The chapter that teaches this is
# course-pdf-28 section 7, "Weitere Konzepte", which is where he sets out the
# vicious and virtuous cycles.
#
# The LABEL is an engineering judgment; the three components are real.
# ---------------------------------------------------------------------------

def get_monetary_cycle_position(as_of_date: str, country: Optional[str]) -> Dict[str, Any]:
    """Policy room: the rate level, inflation, and whether money is still expanding.

    Follows `country`, the company's own economy (policy rate, CPI and M2 via
    series_id_for; for DE the ECB deposit rate and German CPI, and no M2 --
    euro-area M2 is discontinued -- so M2 is missing there). It used to read
    the US series (FEDFUNDS, CPIAUCSL, M2SL) for every company.

    A position is named only when the readings that could change it were
    measured. With an input missing, fewer than two constraints found does not
    prove there are fewer than two, and a missing M2 cannot say whether money
    is expanding -- so the position is UNKNOWN and the missing inputs are
    listed. It used to fall through to NEUTRAL ("no binding constraint on
    further easing"), reporting an absence of evidence as a finding.
    """
    _policy = series_id_for("fed_funds_rate", country)
    fed = get_point_in_time_fred_value(_policy, as_of_date) if _policy else None
    cpi_yoy = get_point_in_time_cpi_yoy(as_of_date, country)
    m2_yoy = get_point_in_time_m2_yoy(as_of_date, country)
    # Reported beside the rate, not folded into the label (2026-10-06): a
    # policy rate at its floor read as "almost no room" while the Fed's balance
    # sheet was 78% larger than a year before -- the easing had moved to asset
    # purchases, which the course teaches as a central-bank instrument.
    assets_yoy = get_point_in_time_central_bank_assets_yoy(as_of_date, country)
    assets_3m = get_point_in_time_central_bank_assets_3m(as_of_date, country)

    if fed is None and cpi_yoy is None and m2_yoy is None:
        return {"available": False, "reason": f"no real policy series on/before {as_of_date}"}
    missing = [name for name, val in (("policy rate", fed), ("CPI", cpi_yoy), ("M2", m2_yoy)) if val is None]

    # ENGINEERING JUDGMENT, not course-cited: room to CUT is what he is really
    # asking about. A rate under 1% has almost none; inflation over 4% blocks
    # easing whatever the rate is; a contracting money supply says the support
    # has already been withdrawn.
    constraints = []
    if fed is not None and fed < 1.0:
        constraints.append(f"policy rate {fed:.2f}% leaves almost no room to cut")
    if cpi_yoy is not None and cpi_yoy > 4.0:
        constraints.append(f"CPI {cpi_yoy:+.1f}% YoY blocks easing")
    if m2_yoy is not None and m2_yoy < 0.0:
        constraints.append(f"money supply contracting ({m2_yoy:+.1f}% YoY) -- support already withdrawn")

    if len(constraints) >= 2:
        # Two measured constraints settle it whatever the missing input says.
        position = "VICIOUS_OR_TURNING"
    elif missing or m2_yoy is None:
        position = "UNKNOWN"
    else:
        expanding = m2_yoy > 5.0
        if constraints and expanding:
            position = "LATE_VIRTUOUS"
        elif constraints:
            position = "CONSTRAINED"
        elif expanding:
            position = "VIRTUOUS"
        else:
            position = "NEUTRAL"

    return {
        "available": True,
        "country": country,
        "position": position,
        "fed_funds_pct": round(fed, 2) if fed is not None else None,
        "cpi_yoy_pct": round(cpi_yoy, 2) if cpi_yoy is not None else None,
        "m2_yoy_pct": round(m2_yoy, 2) if m2_yoy is not None else None,
        "central_bank_assets_yoy_pct": round(assets_yoy, 2) if assets_yoy is not None else None,
        "central_bank_assets_3m_pct": assets_3m,
        "constraints": constraints,
        "missing": missing,
    }


def format_monetary_cycle_position(pos: Dict[str, Any]) -> str:
    if not pos.get("available"):
        return f"MONETARY_CYCLE_POSITION: UNAVAILABLE -- {pos.get('reason', 'no real series')}. A data gap, not a finding."
    parts = [
        f"policy rate {pos['fed_funds_pct']}%" if pos["fed_funds_pct"] is not None else "policy rate UNAVAILABLE",
        f"CPI {pos['cpi_yoy_pct']:+}% YoY" if pos["cpi_yoy_pct"] is not None else "CPI UNAVAILABLE",
        # Money supply, not "M2": a euro country's series is the euro area's M3.
        f"money supply {pos['m2_yoy_pct']:+}% YoY" if pos["m2_yoy_pct"] is not None else "money supply UNAVAILABLE",
    ]
    missing = pos.get("missing") or []
    if pos["constraints"]:
        room = "; ".join(pos["constraints"])
        if missing and pos["position"] == "UNKNOWN":
            room += f" (not a complete read: {', '.join(missing)} UNAVAILABLE)"
    elif missing:
        room = f"UNAVAILABLE -- {', '.join(missing)} not measured, so the absence of a constraint is not established"
    else:
        room = "no binding constraint on further easing"
    assets = pos.get("central_bank_assets_yoy_pct")
    if assets is None:
        room += "; central-bank balance sheet UNAVAILABLE, so asset purchases are not assessed"
    else:
        # What the balance sheet did, over the year and the latest three months,
        # and no verdict (2026-11-14): "easing through asset purchases continues"
        # whenever the year was up called last year's purchases this year's.
        recent = pos.get("central_bank_assets_3m_pct")
        if recent is None:
            room += (f"; central-bank total assets {assets:+}% YoY (the latest three months UNAVAILABLE, so "
                     f"whether it is still growing is not established)")
        else:
            room += f"; central-bank total assets {assets:+}% YoY and {recent:+}% over the latest three months"
    return (f"MONETARY_CYCLE_POSITION ({pos.get('country') or 'UNAVAILABLE'} series) [{pos['position']}] (engineering label; the readings are real): "
            + ", ".join(parts) + f". ROOM LEFT: {room}.")
