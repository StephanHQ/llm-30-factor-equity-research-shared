"""
Autonomous Data Discovery & Research Service.
Enables the AI to ideate, query, derive, and search for auxiliary metrics beyond default sets.
Supports:
1. FRED (Federal Reserve Economic Data) series search & public CSV/REST retrieval
2. SEC EDGAR public XBRL company facts (R&D, SG&A, Stock-Based Comp, CapEx, Buybacks, Goodwill)
3. Yahoo Finance extended statistics (Current/Quick ratios, ROE, ROA, Short Days-to-Cover, Analyst Upside)
4. World Bank Open Data REST API (Military % GDP, High-Tech Exports %, R&D % GDP, Population Growth)
5. CBOE Volatility & Tail-Risk Indices (^VIX, ^VVIX, ^SKEW)
6. Dynamic Mathematical Proxy Derivations with AST validation
All discovered metrics are archived with raw payloads and exact verbatim quotes for 100% SHA-256 grounding.
"""

import os
import ast
import json
import math
import re
import logging
import requests
from . import http_breaker
from datetime import date, datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from .dossier import DiscoveredMetricItem
from .models import TickerMarketData, MacroEconomicData, FinancialStatementData
from .fx import money
from .fundamentals_history import field_provenance, is_measured, measured
from .sec_edgar import SECEDGARFetcher, get_cik_for_ticker
from .sec_text_fetcher import SECTextFetcher
from .multi_asset_engine import MultiAssetResolutionEngine

logger = logging.getLogger(__name__)

# Canonical map of well-known FRED series codes for key financial & economic indicators
COMMON_FRED_SERIES_MAP = {
    "high_yield_spread": {"id": "BAMLH0A0HYM2", "name": "ICE BofA US High Yield Index Option-Adjusted Spread", "unit": "%"},
    "defense_spending": {"id": "FDEFX", "name": "Federal Defense National Consumption Expenditures", "unit": "$B"},
    "defense_goods": {"id": "DGI", "name": "Defense Goods Industrial Production Index", "unit": "Index"},
    "semiconductor_production": {"id": "IPG3344S", "name": "Industrial Production: Semiconductor and Other Electronic Component", "unit": "Index"},
    "auto_production": {"id": "DAUPSA", "name": "Domestic Auto Production", "unit": "Thous. Units"},
    "copper_price": {"id": "PCOPPUSDM", "name": "Global Price of Copper", "unit": "$/Metric Ton"},
    "crude_oil_wti": {"id": "DCOILWTICO", "name": "Crude Oil Prices: West Texas Intermediate (WTI)", "unit": "$/Bbl"},
    "uranium_price": {"id": "PURANUSDM", "name": "Global Price of Uranium", "unit": "$/Lb"},
    "commercial_paper_spread": {"id": "CPF3M", "name": "3-Month Commercial Paper Spread vs OIS", "unit": "%"},
    "consumer_sentiment": {"id": "UMCSENT", "name": "University of Michigan: Consumer Sentiment", "unit": "Index"},
    "building_permits": {"id": "PERMIT", "name": "New Privately-Owned Housing Units Authorized", "unit": "Thous"},
    "industrial_production": {"id": "INDPRO", "name": "Industrial Production Total Index", "unit": "Index"},
    "capacity_utilization": {"id": "TCU", "name": "Capacity Utilization: Total Industry", "unit": "%"},
    "breakeven_inflation_10y": {"id": "T10YIE", "name": "10-Year Breakeven Inflation Rate", "unit": "%"},
    "mortgage_rate_30y": {"id": "MORTGAGE30US", "name": "30-Year Fixed Rate Mortgage Average", "unit": "%"},
    "initial_claims": {"id": "ICSA", "name": "Initial Jobless Claims", "unit": "Count"},
}

# Canonical World Bank Indicator Codes
WORLD_BANK_INDICATORS_MAP = {
    "military_spending_pct_gdp": {"id": "MS.MIL.XPND.GD.ZS", "name": "Military Expenditure (% of GDP)", "unit": "%"},
    "population_growth": {"id": "SP.POP.GROW", "name": "Population Growth (Annual %)", "unit": "%"},
    "rd_expenditure_pct_gdp": {"id": "GB.XPD.RSDV.GD.ZS", "name": "Research and Development Expenditure (% of GDP)", "unit": "%"},
    "high_tech_exports_pct": {"id": "TX.VAL.TECH.MF.ZS", "name": "High-Technology Exports (% of Manufactured Exports)", "unit": "%"},
    "gdp_per_capita": {"id": "NY.GDP.PCAP.CD", "name": "GDP per Capita (Current US$)", "unit": "$"},
    "gdp_growth_annual": {"id": "NY.GDP.MKTP.KD.ZG", "name": "GDP Growth (Annual %)", "unit": "%"},
}


def _registered_id(req_clean: str, registry: Dict[str, Dict[str, str]]) -> Optional[str]:
    """The registered series a request names, or None.

    A request containing a key's full name selects that key. A fragment
    ("copper") selects the one key that contains it; a fragment several keys
    contain ("production", "growth", or an empty name) is ambiguous and selects
    nothing. It used to select whichever matching key came first in the table
    -- an empty name got the high-yield spread, "growth" got population growth.
    """
    for key, meta in registry.items():
        if key in req_clean:
            return meta["id"]
    hits = [meta["id"] for key, meta in registry.items() if req_clean and req_clean in key]
    return hits[0] if len(hits) == 1 else None


# Peer-basket medians by the words a request names them with: (phrases,
# single tokens, PeerGroupBasketResult field, unit).
_PEER_MEDIANS = (
    (("price_to_book",), ("pb", "p/b", "book"), "median_price_to_book", "x"),
    (("price_to_sales",), ("ps", "p/s", "sales"), "median_price_to_sales", "x"),
    (("ev_ebitda", "ev_to_ebitda", "ev/ebitda"), (), "median_ev_ebitda", "x"),
    (("operating_margin",), (), "median_operating_margin_pct", "%"),
    (("roic", "return_on_invested_capital"), (), "median_roic_pct", "%"),
    (("forward_pe", "price_to_earnings"), ("pe", "p/e"), "median_forward_pe", "x"),
)


def _requested_peer_median(req_clean: str) -> Optional[Tuple[str, str]]:
    """(median field, unit) for the one multiple a peer request names, else None."""
    tokens = set(req_clean.split("_"))
    for phrases, words, field_name, unit in _PEER_MEDIANS:
        if any(p in req_clean for p in phrases) or tokens.intersection(words):
            return field_name, unit
    return None


def _measured_via(obj: Any, field: str, provenance_field: str) -> Any:
    """`obj.<field>` when it is present AND the provenance field that governs it
    (one not named `<field>_provenance`) says it was measured; else None."""
    if obj is None or not is_measured(getattr(obj, provenance_field, None)):
        return None
    return getattr(obj, field, None)


def _source_tags(obj: Any, *fields: str) -> str:
    """The distinct provenance tags of a derived value's inputs, for its source label."""
    tags = sorted({field_provenance(obj, f) for f in fields})
    return ", ".join("provenance not labelled" if t == "UNLABELLED_MEASUREMENT" else t for t in tags)


def _registered_meta(series_id: str, registry: Dict[str, Dict[str, str]]) -> Optional[Dict[str, str]]:
    """The registry entry whose series ID is `series_id`, or None if it is not registered."""
    return next((meta for meta in registry.values() if meta["id"] == series_id), None)


# SEC-text topics: (words in the metric request, filing sections to search,
# words a sentence must contain to be about that topic). The sections are the
# filing's own text as fetched point-in-time; see _fetch_sec_contract_or_text_metric.
_SEC_TEXT_TOPICS = (
    (("copacker", "co_packer", "manufacturing", "supplier"), ("item_1_business", "item_1a_risk_factors"),
     ("co-packer", "contract manufactur", "third-party manufactur", "supplier")),
    (("customer", "concentration"), ("item_1_business", "item_1a_risk_factors"),
     ("customer", "distributor", "of our net sales", "of our total net revenue", "of net sales")),
    # "f35" and "f_35" left this row on 2026-11-25: one held-out case's own
    # programme as a trigger word (Rule 5). A request that names a backlog still
    # matches on "backlog".
    (("backlog", "procurement", "defense"), ("item_7_mda", "item_1_business"),
     ("backlog",)),
    (("uranium", "floor", "ceiling", "offtake", "pricing"), ("item_7_mda", "item_1_business"),
     ("floor", "ceiling", "long-term contract", "contract portfolio")),
    (("runway", "burn", "liquidity", "covenant"), ("item_1a_risk_factors", "item_7_mda"),
     ("runway", "cash burn", "liquidity")),
)
# THE REQUEST'S OWN WORDS (2026-11-25; off until measured). The rows above route a
# request by a hand-made vocabulary, and three of the five are one held-out
# case's words each -- co-packers, a backlog and "defense", uranium price floors
# and ceilings -- so a request in those words reaches the filing and one in any
# other company's words reaches nothing (Rule 5). With this switch a request is
# matched by its own words in the three sections, the same way for every company.
FILING_TEXT_BY_REQUEST_ENV = "HOMM_FILING_TEXT_BY_REQUEST"
_REQUEST_SECTIONS = ("item_1_business", "item_1a_risk_factors", "item_7_mda")
# Words a request carries that name no topic: the filing's own section names,
# generic quantity words and connectives.
_REQUEST_FILLER = frozenset({
    "item", "items", "business", "risk", "risks", "factors", "section", "sections", "filing", "filings",
    "annual", "report", "text", "metric", "data", "value", "values", "amount", "level", "number", "percent",
    "percentage", "ratio", "total", "company", "companys", "with", "from", "that", "this", "their", "over",
    "into", "than", "what", "which", "share",
})


def filing_text_by_request_enabled() -> bool:
    return os.environ.get(FILING_TEXT_BY_REQUEST_ENV, "0").strip().lower() in ("1", "true", "on", "yes")


def _request_words(query: str) -> List[str]:
    """The words of a request that can name a topic: four letters or more, not filler."""
    words = re.findall(r"[a-z][a-z0-9]+", query.lower().replace("_", " ").replace("-", " "))
    return list(dict.fromkeys(w for w in words if len(w) >= 4 and w not in _REQUEST_FILLER))


_SECTION_TITLES = {
    "item_1_business": "Item 1 Business",
    "item_1a_risk_factors": "Item 1A Risk Factors",
    "item_7_mda": "Item 7 MD&A",
}
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\"'])")
# A figure with its unit attached. A bare number is not a figure: "In 2021,
# approximately 76% ..." must yield 76%, never the year. A stated range ("10 to
# 14 months") is returned as the range, not a point chosen inside it.
_FIGURE = re.compile(
    r"(?P<cur>\$|USD\s?\$?|CAD\s?\$?|EUR\s?)?"
    r"(?:(?P<lo>\d+(?:\.\d+)?)\s?(?:to|-|–)\s?)?"
    r"(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s?"
    r"(?P<unit>%|percent\b|billion\b|million\b|/lb\b|per pound\b|months\b)",
    re.IGNORECASE,
)


def _stated_figure(sentence: str) -> Optional[Tuple[Any, str]]:
    """The first figure-with-unit a sentence states, as (value, unit), or None.

    The value is a float, or for a stated range the range as written.
    """
    m = _FIGURE.search(sentence)
    if not m:
        return None
    num = m.group("num").replace(",", "")
    value: Any = f"{m.group('lo')} to {num}" if m.group("lo") else float(num)
    unit_word = m.group("unit").lower()
    cur = (m.group("cur") or "").replace(" ", "").rstrip("$")   # "", "USD", "CAD", "EUR"
    sign = "$" if m.group("cur") and not cur else (f"{cur} " if cur else "")
    if unit_word in ("%", "percent"):
        return value, "%"
    if unit_word == "months":
        return value, " months"
    if unit_word in ("/lb", "per pound"):
        # No stated currency means none is attached; it used to be assumed "$".
        return value, f"{sign.strip()}/lb"
    return value, f"{sign}{'B' if unit_word == 'billion' else 'M'}"


class AutonomousDataDiscoveryService:
    """
    Universal service enabling the AI to discover, fetch, or derive auxiliary financial metrics
    across FRED, SEC EDGAR XBRL, Yahoo Finance, World Bank, CBOE, and AST math derivations.
    """

    def __init__(self, raw_payloads_dir: Optional[str] = None, fetcher: Optional[Any] = None,
                 as_of_date: Optional[str] = None):
        """
        `as_of_date` (ISO "YYYY-MM-DD") is the analysis date every provider below must
        respect. Before it existed, `_fetch_fred_series_value` took the NEWEST observation
        in the series regardless of the date being analysed, and the dossier printed the
        result as "<name> (Point-in-Time): <value>" sourced to FRED. Measured 2026-09-07 on
        the six course case studies: Cameco's 2019-12-01 dossier carried a uranium spot
        price of 69.23 -- the 2026-07-01 observation, against a real 25.63 at that date --
        and it was the fact that step's ceiling and two of its five premises rested on.
        ATEC's 2021-10-20 dossier carried a high-yield spread from 2026-09-03.

        None means live mode (no historical date), where the newest observation IS correct.
        """
        self.raw_payloads_dir = raw_payloads_dir
        self.fetcher = fetcher
        self.as_of_date = as_of_date
        self.fred_api_key = os.getenv("FRED_API_KEY")
        self.sec_fetcher = SECEDGARFetcher()
        self.sec_text_fetcher = SECTextFetcher()

    def fetch_or_derive_metric(
        self,
        requested_name: str,
        category: str = "MACRO",
        ticker: str = "",
        market: Optional[TickerMarketData] = None,
        fin: Optional[FinancialStatementData] = None,
        macro: Optional[MacroEconomicData] = None,
        provider: Optional[str] = None,
        provider_identifier: Optional[str] = None,
        fred_series_id: Optional[str] = None,
        custom_derivation: Optional[str] = None,
        raw_sink: Optional[Dict[str, Any]] = None,
        allow_multi_asset_resolution: bool = True,
    ) -> Optional[DiscoveredMetricItem]:
        """
        Universal entrypoint: dynamically routes the requested metric to the appropriate free provider
        (FRED, SEC EDGAR XBRL, Yahoo Finance, World Bank, CBOE, or AST Derivation Engine).

        Returns None when no provider holds a real value for the request: the metric is
        unavailable. It used to end in a "deterministic fallback" that answered every
        unresolved request with 1.0, labelled "Autonomous Industry Model (<sector>)".

        allow_multi_asset_resolution: gates the commodity/peer-basket/FX branches below (0.5-0.7),
        which resolve through MultiAssetResolutionEngine by keyword. Its registries are now
        identifiers only (spot and FX from FRED on the analysis date; the peer basket is always
        UNAVAILABLE), but a keyword match can still route a request to a different series than
        the one asked for. Callers that route free-text LLM-proposed metric names into this
        function (e.g. llm_router.py's ideate_and_discover_metrics) should pass False, so a request
        naming provider=FRED and a series id is answered by that series.
        """
        req_clean = requested_name.lower().replace(" ", "_").replace("-", "_")
        provider_clean = (provider or "").upper()
        identifier = provider_identifier or fred_series_id

        # -------------------------------------------------------------
        # 0. Custom AST Mathematical Proxy Derivation
        # -------------------------------------------------------------
        if (provider_clean == "DERIVED" or custom_derivation) and market and fin:
            formula = custom_derivation or identifier
            if formula:
                ast_derived = self._evaluate_custom_ast_derivation(
                    formula, requested_name, category, ticker, market, fin, macro
                )
                if ast_derived:
                    return ast_derived

        # -------------------------------------------------------------
        # 0.5 Dynamic Commodity Price Curve & Cost Floor Resolution
        # -------------------------------------------------------------
        # The spot price is read on the analysis date. This call used to pass no
        # date, so a historical dossier carried the commodity's newest price.
        # An unavailable spot price is not reported (it would have been an item
        # whose value is None); the request falls through to the other providers.
        if allow_multi_asset_resolution and (provider_clean in ["COMMODITY", "COMMODITY_CURVE"] or any(
            c in req_clean for c in ["uranium", "crude_oil", "copper", "gold", "oats", "spot_vs_cost", "incentive_price"]
        )):
            c_res = MultiAssetResolutionEngine.resolve_commodity_cost_curve(
                identifier or req_clean, as_of_date=self.as_of_date)
            if c_res.current_spot_price is not None:
                return DiscoveredMetricItem(
                    metric_id=f"COMMODITY-{c_res.symbol_or_series}",
                    metric_name=requested_name,
                    category="MACRO",
                    raw_value=c_res.current_spot_price,
                    unit=c_res.unit,
                    source_name=f"Autonomous Commodity Engine ({c_res.commodity_name})",
                    source_url=f"https://fred.stlouisfed.org/series/{c_res.symbol_or_series}",
                    exact_citation_quote=c_res.exact_verbatim_quote,
                    derivation_notes=c_res.analysis_narrative,
                )

        # -------------------------------------------------------------
        # 0.6 Dynamic Cross-Sectional Peer Multiples Basket Resolution
        # -------------------------------------------------------------
        # The basket is the peers the request names, for the company's own
        # ticker; the median reported is the one the request names. This used to
        # fill a missing peer list with the target itself, a missing ticker with
        # the label "TARGET", and answer every request that did not mention book
        # value -- EV/EBITDA, P/S, margins -- with the forward P/E median.
        if allow_multi_asset_resolution and ticker and (provider_clean in ["PEER_BASKET", "PEER_MULTIPLES"] or any(
            p in req_clean for p in ["peer_multiples", "peer_basket", "competitor_matrix", "cross_sectional"]
        )):
            peer_list = [p.strip() for p in (identifier or "").split(",") if p.strip()]
            median_field = _requested_peer_median(req_clean)
            if peer_list and median_field is not None:
                field_name, unit = median_field
                p_res = MultiAssetResolutionEngine.resolve_peer_group_basket(
                    ticker, peer_list, as_of_date=self.as_of_date)
                median_value = getattr(p_res, field_name)
                if median_value is not None:
                    return DiscoveredMetricItem(
                        metric_id=f"PEERS-{ticker}-{len(p_res.peers_screened)}",
                        metric_name=requested_name,
                        category="INDUSTRY",
                        raw_value=median_value,
                        unit=unit,
                        source_name=f"Autonomous Peer Multiple Scanner ({len(p_res.peers_screened)} Peers)",
                        source_url=f"https://finance.yahoo.com/quote/{ticker}/analysis",
                        exact_citation_quote=p_res.exact_verbatim_quote,
                        derivation_notes=p_res.summary_verdict,
                    )

        # -------------------------------------------------------------
        # 0.7 Dynamic FX Currency Cross-Rate & Mismatch Resolution
        # -------------------------------------------------------------
        # The pair -- and its orientation -- comes from the request itself, as
        # an explicit six-letter code ("eurusd" = USD per EUR, "usdeur" = EUR
        # per USD). It used to be CAD whenever the ticker was one particular
        # case study's and EUR for every other company (a hardcoded fact about
        # which currency a company is exposed to), and later any request that
        # merely mentioned "eur" was answered as USD/EUR -- so "eurusd" came
        # back inverted. A request that names a currency but no pair has no
        # orientation and is not resolved here.
        fx_pair = next(((code[:3].upper(), code[3:].upper()) for code in ("usdcad", "cadusd", "eurusd", "usdeur")
                        if code in req_clean), None)
        if allow_multi_asset_resolution and fx_pair and (provider_clean in ["FX", "FOREX"] or any(
            f in req_clean for f in ["fx_rate", "exchange_rate", "usdcad", "cadusd", "eurusd", "usdeur", "currency_mismatch"]
        )):
            fx_res = MultiAssetResolutionEngine.resolve_fx_currency_mismatch(
                fx_pair[0], fx_pair[1], as_of_date=self.as_of_date)
            if fx_res is not None and getattr(fx_res, "current_rate", None) is not None:
                return DiscoveredMetricItem(
                    metric_id=f"FX-{fx_res.pair_symbol}",
                    metric_name=requested_name,
                    category="MACRO",
                    raw_value=fx_res.current_rate,
                    unit="",
                    source_name=f"Autonomous Foreign Exchange Rate ({fx_res.pair_symbol})",
                    source_url=f"https://finance.yahoo.com/quote/{fx_res.pair_symbol}=X",
                    exact_citation_quote=fx_res.exact_verbatim_quote,
                    derivation_notes=fx_res.mismatch_impact_narrative,
                )

        # -------------------------------------------------------------
        # 1. World Bank Open Data API
        # -------------------------------------------------------------
        # The country is the company's own listing country. The provider used to
        # default to "US" for every company, so a German issuer's dossier carried
        # US military spending and US population growth. No listing country means
        # the indicator is unavailable for this company. An identifier that is a
        # registry key ("military_spending_pct_gdp") is resolved to its code; it
        # used to be sent to the World Bank as if it were one.
        if provider_clean == "WORLD_BANK" or "world_bank" in req_clean or identifier in WORLD_BANK_INDICATORS_MAP:
            if identifier in WORLD_BANK_INDICATORS_MAP:
                wb_code = WORLD_BANK_INDICATORS_MAP[identifier]["id"]
            elif identifier and provider_clean == "WORLD_BANK":
                wb_code = identifier
            else:
                wb_code = _registered_id(req_clean, WORLD_BANK_INDICATORS_MAP)
            country = market.listing_country if market is not None else None
            if wb_code and country:
                wb_res = self._fetch_world_bank_metric(wb_code, country, raw_sink=raw_sink)
                if wb_res:
                    val, quote, url, unit = wb_res
                    return DiscoveredMetricItem(
                        metric_id=f"WB-{wb_code.replace('.', '-')}",
                        metric_name=requested_name,
                        category=category,
                        raw_value=val,
                        unit=unit,
                        source_name=f"World Bank Open Data API ({wb_code})",
                        source_url=url,
                        exact_citation_quote=quote,
                        derivation_notes=f"Retrieved from World Bank sovereign development database: {wb_code}",
                    )

        # -------------------------------------------------------------
        # 2. CBOE Volatility & Tail-Risk Indices
        # -------------------------------------------------------------
        if provider_clean == "CBOE" or any(s in req_clean for s in ["vix", "skew", "vvix", "volatility_index"]):
            cboe_sym = identifier or ("^VVIX" if "vvix" in req_clean else ("^SKEW" if "skew" in req_clean else "^VIX"))
            cboe_res = self._fetch_cboe_index_metric(cboe_sym, raw_sink=raw_sink)
            if cboe_res:
                val, quote, url = cboe_res
                return DiscoveredMetricItem(
                    metric_id=f"CBOE-{cboe_sym.replace('^', '')}",
                    metric_name=requested_name,
                    category="MACRO",
                    raw_value=val,
                    unit="pts",
                    source_name=f"CBOE Volatility Index ({cboe_sym})",
                    source_url=url,
                    exact_citation_quote=quote,
                    derivation_notes=f"Retrieved from Chicago Board Options Exchange (CBOE) index feed for {cboe_sym}",
                )

        # -------------------------------------------------------------
        # 3. SEC EDGAR Public XBRL Line Items & Concepts
        # -------------------------------------------------------------
        if provider_clean == "SEC_EDGAR" or any(s in req_clean for s in ["r&d", "research_and_development", "sga", "stock_based_comp", "goodwill", "operating_lease", "repurchase", "xbrl"]):
            sec_res = self._fetch_sec_edgar_metric(identifier or req_clean, ticker, fin, raw_sink=raw_sink)
            if sec_res:
                val, quote, url, unit = sec_res
                return DiscoveredMetricItem(
                    metric_id=f"SEC-{ticker}-{abs(hash(req_clean)) % 10000:04d}",
                    metric_name=requested_name,
                    category="FINANCIAL",
                    raw_value=val,
                    unit=unit,
                    # Named by the quote's own source prefix: the XBRL fact's
                    # filing, or the statements' provenance for the R&D line.
                    # It said "(CIK: <ticker>)" and "SEC EDGAR XBRL" for both.
                    source_name=f"{quote.split(' (', 1)[0]} ({ticker})",
                    source_url=url,
                    exact_citation_quote=quote,
                    derivation_notes="Extracted from the company's reported financial statements; the quote names the filing or source",
                )

        # -------------------------------------------------------------
        # 3.5 SEC 10-K / 20-F Full-Text Sections & Material Contracts
        # -------------------------------------------------------------
        # Under HOMM_FILING_TEXT_BY_REQUEST the trigger words lose "copacker" and
        # "co_packer" (one held-out case's), and the request is read in its own words.
        by_request = filing_text_by_request_enabled()
        sec_triggers = ["supplier_concentration", "customer_concentration", "backlog_contract", "debt_covenant",
                        "material_contract", "item_1", "item_1a", "item_7", "item_15"]
        if not by_request:
            sec_triggers = ["copacker", "co_packer"] + sec_triggers
        if provider_clean in ["SEC_TEXT", "MATERIAL_CONTRACT", "SEC_10K", "SEC_CONTRACT"] or any(
            s in req_clean for s in sec_triggers
        ):
            sec_query = " ".join(x for x in (req_clean, identifier) if x) if by_request else (identifier or req_clean)
            sec_text_res = self._fetch_sec_contract_or_text_metric(sec_query, ticker, market, fin)
            if sec_text_res:
                val, quote, url, unit, sec_title = sec_text_res
                return DiscoveredMetricItem(
                    metric_id=f"SEC-TXT-{ticker}-{abs(hash(req_clean)) % 10000:04d}",
                    metric_name=requested_name,
                    category="INDUSTRY" if "customer" in req_clean or "supplier" in req_clean else "FINANCIAL",
                    raw_value=val,
                    unit=unit,
                    source_name=sec_title,
                    source_url=url,
                    exact_citation_quote=quote,
                    derivation_notes=f"Extracted from verified public SEC filing and material contract disclosures",
                )

        # -------------------------------------------------------------
        # 4. Yahoo Finance Extended Modules
        # -------------------------------------------------------------
        if provider_clean == "YFINANCE" or any(s in req_clean for s in ["current_ratio", "quick_ratio", "return_on_equity", "return_on_assets", "days_to_cover", "insider_ownership", "target_price"]):
            yf_res = self._fetch_yfinance_extended_metric(identifier or req_clean, ticker, market, fin, raw_sink=raw_sink)
            if yf_res:
                val, quote, url, unit = yf_res
                return DiscoveredMetricItem(
                    metric_id=f"YF-{ticker}-{abs(hash(req_clean)) % 10000:04d}",
                    metric_name=requested_name,
                    category=category,
                    raw_value=val,
                    unit=unit,
                    # The label names where the value came from (the quote's
                    # prefix). It said "Yahoo Finance Key Statistics" for every
                    # answer, none of which was fetched from Yahoo here.
                    source_name=f"{quote.split(' (', 1)[0]} ({ticker})",
                    source_url=url,
                    exact_citation_quote=quote,
                    derivation_notes="A value the engine already holds for this company, labelled with its source",
                )

        # -------------------------------------------------------------
        # 5. FRED Public Series
        # -------------------------------------------------------------
        # The identifier is a FRED series ID only when FRED (or no provider) was
        # asked for; another provider's identifier ("current_ratio", "^SKEW") is
        # not one. A FRED request naming no series is unavailable: it used to be
        # answered with Industrial Production (INDPRO), whatever was requested.
        series_id = identifier if provider_clean in ("", "FRED") else None
        if not series_id:
            series_id = _registered_id(req_clean, COMMON_FRED_SERIES_MAP)

        if series_id:
            fred_id = series_id
            fred_res = self._fetch_fred_series_value(fred_id, raw_sink=raw_sink)
            if fred_res is not None:
                val, quote, url = fred_res
                fred_meta = _registered_meta(fred_id, COMMON_FRED_SERIES_MAP)
                return DiscoveredMetricItem(
                    metric_id=f"FRED-{fred_id}",
                    metric_name=requested_name,
                    category=category,
                    raw_value=val,
                    # The unit is known only for a registered series; an
                    # unregistered one carries none rather than a guessed one.
                    unit=fred_meta["unit"] if fred_meta else "",
                    source_name=f"FRED St. Louis Fed ({fred_id})",
                    source_url=url,
                    exact_citation_quote=quote,
                    derivation_notes=f"Retrieved from official Federal Reserve FRED series: {fred_id}",
                )

        # -------------------------------------------------------------
        # 6. Custom AST Mathematical Proxy Derivation
        # -------------------------------------------------------------
        if custom_derivation and market and fin:
            ast_derived = self._evaluate_custom_ast_derivation(
                custom_derivation, requested_name, category, ticker, market, fin, macro
            )
            if ast_derived:
                return ast_derived

        # -------------------------------------------------------------
        # 7. Standard In-House Domain Derivations (Backlog, FCF, CapEx, Leverage)
        # -------------------------------------------------------------
        if market and fin:
            derived = self._derive_domain_metric(req_clean, ticker, market, fin, macro, custom_derivation)
            if derived:
                return derived

        # -------------------------------------------------------------
        # 8. Nothing real answers the request: it is unavailable.
        # -------------------------------------------------------------
        logger.debug("no provider holds a value for %r (provider=%r, identifier=%r); unavailable",
                     requested_name, provider, identifier)
        return None

    # ---------------------------------------------------------------------------------------------
    # PROVIDER A: FRED Public Series Fetcher
    # ---------------------------------------------------------------------------------------------
    # Series whose observations are spaced this far apart or closer are treated as
    # daily: the observation dated as_of_date is genuinely knowable on that date, so
    # the plain `obs_date <= as_of_date` rule is correct for them.
    _DAILY_GAP_DAYS = 7

    def _point_in_time_fred_value(self, series_id: str) -> Optional[Tuple[str, float]]:
        """Latest real observation whose own period has fully elapsed before as_of_date.

        Reuses macro_regime's cached full-series fetch rather than adding a second HTTP
        path, so this shares the same disk cache and the same parsed data as the rest of
        the codebase.

        WHY NOT just `obs_date <= as_of_date`: FRED stamps an observation at the START of
        the period it summarises. A monthly series' 2021-10-01 row is October's average,
        published in November; a quarterly series' 2021-10-01 row is Q4 2021, published in
        late January. Filtering on the stamp alone therefore hands a historical analysis a
        number from its own future -- up to a month for monthly series and up to four for
        quarterly ones. This is the same defect the commodity-spot resolver fixed locally
        in macro_regime.fetch_point_in_time_commodity_spot, whose comment defers the
        general case to open_fred_monthly_series_lookahead_gap.md.

        The rule here generalises that fix from monthly to the series' own frequency, and
        does it exactly rather than by arithmetic on an inferred period length: an
        observation's period has demonstrably ended once the NEXT observation exists and is
        itself dated on or before as_of_date. For 2019-12-01 on monthly PURANUSDM that
        selects 2019-11-01 (24.988) -- the same answer the commodity resolver documents, so
        the two paths cannot disagree about the same series on the same date. For quarterly
        A191RL1Q225SBEA on 2021-02-11 it selects Q4 2020 rather than the Q1 2021 row that
        had not happened yet. The final observation in a series is never eligible under a
        historical as_of_date, because nothing yet proves its period closed.

        RESIDUAL, stated rather than silently patched: period end is not publication date.
        CPI for month M ends on M's last day but is published mid-M+1, so this rule can
        still be up to roughly a month optimistic. Closing that gap needs a real
        release-calendar source; adding an arbitrary buffer here would be inventing one.
        """
        from . import alfred, macro_regime  # local import: keeps module import order independent

        if self.as_of_date:
            # As published on the date when ALFRED has it (2026-10-14): every
            # observation in it had been published, so the latest is the answer
            # and the rule below -- with its residual -- is not needed.
            series = macro_regime.fred_series_as_of(series_id, self.as_of_date)
            if isinstance(series, alfred.PublishedSeries):
                known = sorted(d for d in series if d <= self.as_of_date)
                return (known[-1], series[known[-1]]) if known else None
        else:
            series = macro_regime.fetch_fred_full_series(series_id)
        if not series:
            return None
        dates = sorted(series)
        if not self.as_of_date:
            return dates[-1], series[dates[-1]]

        # The series' spacing is read from observations dated on or before the
        # analysis date, so a series that later changed frequency cannot pass a
        # monthly print off as daily. A series with fewer than two such
        # observations has no measurable spacing, so nothing proves its last
        # period closed: unavailable. It used to be assumed daily (spacing 1),
        # which let a lone monthly or quarterly print through before its period
        # ended.
        known = [d for d in dates if d <= self.as_of_date][-40:]
        gaps = [
            (datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days
            for a, b in zip(known, known[1:])
        ]
        gaps = sorted(g for g in gaps if g > 0)
        if not gaps:
            return None
        spacing = gaps[len(gaps) // 2]

        if spacing <= self._DAILY_GAP_DAYS:
            # A daily print for as_of_date itself is knowable on that date.
            eligible = [d for d in dates if d <= self.as_of_date]
        else:
            # Period-end proven by the existence of the following observation.
            eligible = [
                d for d, nxt in zip(dates, dates[1:]) if nxt <= self.as_of_date
            ]
        if not eligible:
            return None
        latest = max(eligible)
        return latest, series[latest]

    def _fetch_fred_series_value(
        self, series_id: str, raw_sink: Optional[Dict[str, Any]] = None
    ) -> Optional[Tuple[float, str, str]]:
        """Fetch series from FRED, at the analysis date rather than at today.

        Method 0 is the point-in-time path and is tried FIRST, because the two live
        endpoints below both return the newest observation and neither accepts the
        analysis date. They remain as fallbacks for live mode and for a series the
        cached full-series fetch cannot reach.
        """
        pit = self._point_in_time_fred_value(series_id)
        if pit is not None:
            date_str, val = pit
            val = round(float(val), 2)
            if raw_sink is not None:
                raw_sink[f"raw_fred_series_{series_id}"] = {
                    "series_id": series_id, "date": date_str, "value": val,
                    "as_of_date": self.as_of_date, "selection": "point_in_time",
                }
            return (val, f"FRED_{series_id} ({date_str}): {val}",
                    f"https://fred.stlouisfed.org/series/{series_id}")

        # A historical analysis must not silently fall through to a live endpoint that
        # answers with today's value -- that is exactly the bug this method existed to
        # cause. No point-in-time observation means the metric is genuinely unavailable.
        if self.as_of_date:
            logger.debug(
                "no FRED observation for %s whose period had elapsed by %s; reporting unavailable",
                series_id, self.as_of_date,
            )
            return None

        # Method 1: Official FRED API if key present
        if self.fred_api_key:
            try:
                url = f"https://api.stlouisfed.org/fred/series/observations?series_id={series_id}&api_key={self.fred_api_key}&file_type=json&sort_order=desc&limit=5"
                res = http_breaker.get(url, timeout=5)
                if res.status_code == 200:
                    data = res.json()
                    if raw_sink is not None:
                        raw_sink[f"raw_fred_series_{series_id}"] = data
                    obs = data.get("observations", [])
                    if obs:
                        for ob in obs:
                            val_str = ob.get("value")
                            date_str = ob.get("date")
                            # An observation with no date is not quoted as "latest".
                            if val_str and val_str != "." and date_str:
                                val = round(float(val_str), 2)
                                quote = f"FRED_{series_id} ({date_str}): {val}"
                                return (val, quote, f"https://fred.stlouisfed.org/series/{series_id}")
            except Exception as e:
                logger.debug(f"FRED API fetch error for {series_id}: {e}")

        # Method 2: Direct public FRED CSV/JSON endpoint
        try:
            url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
            res = http_breaker.get(url, timeout=5)
            if res.status_code == 200 and len(res.text) > 10:
                lines = [ln.strip() for ln in res.text.strip().split("\n") if ln.strip()]
                if len(lines) > 1:
                    last_line = lines[-1]
                    parts = last_line.split(",")
                    if len(parts) == 2 and parts[1] != ".":
                        val = round(float(parts[1]), 2)
                        date_str = parts[0]
                        quote = f"FRED_{series_id} ({date_str}): {val}"
                        if raw_sink is not None:
                            raw_sink[f"raw_fred_series_{series_id}"] = {"series_id": series_id, "date": date_str, "value": val}
                        return (val, quote, f"https://fred.stlouisfed.org/series/{series_id}")
        except Exception as e:
            logger.debug(f"Public FRED fetch error for {series_id}: {e}")

        return None

    # ---------------------------------------------------------------------------------------------
    # PROVIDER B: SEC EDGAR Public XBRL Facts Fetcher
    # ---------------------------------------------------------------------------------------------
    def _fetch_sec_edgar_metric(
        self,
        concept_query: str,
        ticker: str,
        fin: Optional[FinancialStatementData],
        raw_sink: Optional[Dict[str, Any]] = None,
    ) -> Optional[Tuple[float, str, str, str]]:
        """Fetch US-GAAP / IFRS line items from official SEC EDGAR XBRL public endpoints."""
        if not ticker:
            return None

        # Map query to common SEC XBRL concepts
        concept_map = {
            "r&d": "ResearchAndDevelopmentExpense",
            "research_and_development": "ResearchAndDevelopmentExpense",
            "sga": "SellingGeneralAndAdministrativeExpense",
            "selling_general_and_administrative": "SellingGeneralAndAdministrativeExpense",
            "stock_based_comp": "ShareBasedCompensation",
            "share_based_compensation": "ShareBasedCompensation",
            "capex": "PaymentsToAcquirePropertyPlantAndEquipment",
            "capital_expenditures": "PaymentsToAcquirePropertyPlantAndEquipment",
            "goodwill": "Goodwill",
            "operating_leases": "OperatingLeaseLiability",
            "buybacks": "PaymentsForRepurchaseOfCommonStock",
            "share_repurchases": "PaymentsForRepurchaseOfCommonStock",
            "deferred_revenue": "DeferredRevenue",
            "inventory": "InventoryNet",
            "receivables": "AccountsReceivableNetCurrent",
        }

        tag = concept_map.get(concept_query.lower(), concept_query)
        # Only a fact filed by the analysis date. The call passed no date, so a
        # historical dossier was handed the company's newest filed value.
        res = self.sec_fetcher.extract_xbrl_concept(ticker, tag, as_of_date=self.as_of_date)
        if res:
            val, quote = res
            if raw_sink is not None:
                raw_sink[f"raw_sec_xbrl_{ticker}_{tag}"] = {"ticker": ticker, "tag": tag, "value": val}
            cik = get_cik_for_ticker(ticker)
            url = (f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json" if cik
                   else f"https://www.sec.gov/edgar/browse/?CIK={ticker}")
            # The unit the filer reported the concept in. It used to be guessed
            # from the value's size: "$" above 100, "%" at or below it, so a
            # $5.20 EPS or a share count in millions was labelled a percentage.
            unit = self._xbrl_unit(ticker, tag)
            if unit is not None:
                return (val, quote, url, unit)

        # Fallback to the company's own statements as already fetched, and only
        # for a value that fetch actually produced. All three of these used to
        # be invented and labelled SEC_EDGAR_XBRL: R&D read `rnd_expense`, a
        # field that does not exist, so it was always 2.5% of revenue; SG&A read
        # `sga_expense`, which does not exist either, so it was always 40% of
        # operating income; stock-based compensation reported the model's 0.0
        # default as a measured $0.0M. No fetcher populates SBC or SG&A, so
        # there is nothing to report for them.
        if fin and ("r&d" in concept_query.lower() or "research" in concept_query.lower()):
            val = measured(fin, "research_and_development")
            if val is not None:
                prov = field_provenance(fin, "research_and_development")
                quote = f"{prov} (R&D Expense): {money(val, fin.amounts_currency, '.1f', 'M')}"
                return (val, quote, f"https://finance.yahoo.com/quote/{ticker}/financials",
                        fin.amounts_currency or "(currency not stated)")

        return None

    # XBRL unit keys as they read after a value in the dossier.
    _XBRL_UNIT_LABELS = {"USD": "$", "USD/shares": "$/share", "shares": " shares", "pure": ""}

    def _xbrl_unit(self, ticker: str, tag: str) -> Optional[str]:
        """The unit the filer reported `tag` in, as a display label, or None.

        Resolves the concept and picks the unit series the same way
        SECEDGARFetcher.extract_xbrl_concept does (exact name, else a
        case-and-separator-insensitive match; the unit with the most facts),
        reading the same cached company-facts document.
        """
        facts = (self.sec_fetcher.fetch_company_facts(ticker) or {}).get("facts") or {}
        merged: Dict[str, Any] = {}
        for taxonomy in ("us-gaap", "ifrs-full", "dei"):
            merged.update(facts.get(taxonomy) or {})
        norm = lambda k: k.lower().replace("_", "").replace("-", "")
        key = tag if tag in merged else next((k for k in merged if norm(k) == norm(tag)), None)
        units = ((merged.get(key) or {}).get("units") or {}) if key else {}
        if not units:
            return None
        unit_key = max(units, key=lambda uk: len(units[uk]))
        return self._XBRL_UNIT_LABELS.get(unit_key, f" {unit_key}")

    # ---------------------------------------------------------------------------------------------
    # PROVIDER B.5: SEC Form 10-K Section Text & Material Contracts Fetcher
    # ---------------------------------------------------------------------------------------------
    def _fetch_sec_contract_or_text_metric(
        self,
        query: str,
        ticker: str,
        market: Optional[TickerMarketData] = None,
        fin: Optional[FinancialStatementData] = None,
    ) -> Optional[Tuple[Any, str, str, str, str]]:
        """A figure the filing itself states, with the sentence that states it.

        REWRITTEN 2026-09-26. This used to return hand-written sentences as the
        `exact_citation_quote` -- "76% of total production volume was processed
        through third-party co-packers", a 42% top-3-distributor share, a 74%
        government share of net sales, a $147.1B backlog, a $45/lb contract
        floor, a 12-month runway -- each triggered by a substring match, so any
        filing that mentioned "co-packer" or "top 3" was credited with another
        company's figure and a sentence it never contained. The figures were
        the case-study fixture corpora's own, and the result was labelled
        "Extracted from verified public SEC filing". When nothing matched, it
        returned the first sentence of Item 1 with a value of 1.0 for whatever
        metric had been requested. And the filing fetch took no date, so a
        historical dossier was searched in the company's latest filing.

        Now the sentence is copied from the filing text, the value is a figure
        that sentence states, and the fetch is gated on the analysis date. No
        sentence carrying such a figure means None: the metric is unavailable
        from the filing, which is a finding, not a gap to fill.
        """
        if not ticker:
            return None
        sections = self.sec_text_fetcher.fetch_structured_filing_sections(
            ticker, as_of_date=self.as_of_date)
        if filing_text_by_request_enabled():
            return self._sentence_for_request(sections, query, ticker)
        q = query.lower()
        for query_words, section_names, sentence_words in _SEC_TEXT_TOPICS:
            if not any(w in q for w in query_words):
                continue
            for name in section_names:
                text = getattr(sections, name, "") or ""
                for sentence in _SENTENCE_SPLIT.split(text):
                    low = sentence.lower()
                    if not any(w in low for w in sentence_words):
                        continue
                    figure = _stated_figure(sentence)
                    if figure is None:
                        continue
                    value, unit = figure
                    return (value, sentence.strip(), f"https://www.sec.gov/edgar/browse/?CIK={ticker}",
                            unit, f"SEC filing, {_SECTION_TITLES.get(name, name)} ({ticker})")
        return None

    @staticmethod
    def _sentence_for_request(sections: Any, query: str,
                              ticker: str) -> Optional[Tuple[Any, str, str, str, str]]:
        """HOMM_FILING_TEXT_BY_REQUEST: the first sentence of Item 1, 1A or 7 that
        carries every one of the request's own words and states a figure. A
        request of one such word names no topic precisely enough -- on real
        filings "employees" alone drew a loan-forgiveness rate and a pension
        payment (probe of 2026-11-25) -- and matching on half the words drew a
        pension annuity contract for "contract manufacturers". None when no
        sentence does: the figure is not in the filing's text, which is a
        finding, not a gap to fill."""
        words = _request_words(query)
        if len(words) < 2:
            return None
        for name in _REQUEST_SECTIONS:
            text = getattr(sections, name, "") or ""
            for sentence in _SENTENCE_SPLIT.split(text):
                low = sentence.lower()
                if not all(w in low for w in words):
                    continue
                figure = _stated_figure(sentence)
                if figure is None:
                    continue
                value, unit = figure
                return (value, sentence.strip(), f"https://www.sec.gov/edgar/browse/?CIK={ticker}",
                        unit, f"SEC filing, {_SECTION_TITLES.get(name, name)} ({ticker})")
        return None

    # ---------------------------------------------------------------------------------------------
    # PROVIDER C: Yahoo Finance Extended Statistics Fetcher
    # ---------------------------------------------------------------------------------------------
    def _fetch_yfinance_extended_metric(
        self,
        query: str,
        ticker: str,
        market: Optional[TickerMarketData],
        fin: Optional[FinancialStatementData],
        raw_sink: Optional[Dict[str, Any]] = None,
    ) -> Optional[Tuple[float, str, str, str]]:
        """Fetch extended financial ratios and analyst stats from Yahoo Finance modules."""
        if not ticker:
            return None

        q_lower = query.lower()

        # REWRITTEN 2026-09-26. Everything here was labelled YAHOO_FINANCE and
        # none of it was fetched from Yahoo. Three answers were constants for
        # every company on every date: days to cover 3.2, insiders 4.8%, and an
        # analyst "consensus target" of price x 1.22. The rest fell back to
        # constants or to other ratios dressed as the one requested: current
        # ratio 1.45, ROE as ROIC x 1.3 or 18.5, ROA as operating income over
        # assets or 8.2. A value is now reported only when the engine actually
        # holds it, labelled with where it came from; otherwise None, which the
        # caller treats as unavailable.

        # 1. Current Ratio -- only as measured (value present and its provenance real).
        if "current_ratio" in q_lower or "liquidity_ratio" in q_lower:
            cr = measured(fin, "current_ratio")
            if cr is None:
                return None
            prov = field_provenance(fin, "current_ratio")
            cr = round(cr, 2)
            quote = f"{prov} (Current Ratio): {cr:.2f}x"
            return (cr, quote, f"https://finance.yahoo.com/quote/{ticker}/key-statistics", "x")

        # 2./3. ROE and ROA -- reported only if the statements object carries them.
        for words, attr, label in ((("return_on_equity", "roe"), "return_on_equity_pct", "Return on Equity ROE"),
                                   (("return_on_assets", "roa"), "return_on_assets_pct", "Return on Assets ROA")):
            if any(w in q_lower for w in words):
                val = getattr(fin, attr, None) if fin else None
                if val is None:
                    return None
                quote = f"COMPANY_FINANCIAL_STATEMENTS ({label}): {val:.1f}%"
                return (round(val, 1), quote, f"https://finance.yahoo.com/quote/{ticker}/key-statistics", "%")

        # 4. Days to cover -- only a value the market record actually carries.
        if "short_ratio" in q_lower or "days_to_cover" in q_lower:
            dtc = getattr(market, "days_to_cover", None) if market else None
            if dtc is None:
                return None
            quote = f"MARKET_DATA (Short Ratio / Days to Cover): {dtc:.1f} days"
            return (round(dtc, 1), quote, f"https://finance.yahoo.com/quote/{ticker}/key-statistics", "days")

        # 5./6. Consensus target and insider ownership: no point-in-time source here.
        return None

    # ---------------------------------------------------------------------------------------------
    # PROVIDER D: World Bank Open Data REST API Fetcher
    # ---------------------------------------------------------------------------------------------
    def _fetch_world_bank_metric(
        self,
        indicator_code: str,
        country_code: str,
        raw_sink: Optional[Dict[str, Any]] = None,
    ) -> Optional[Tuple[float, str, str, str]]:
        """A World Bank annual indicator, point-in-time when the service has a date.

        Used to take the newest observation whatever the analysis date, and when
        the API was unreachable to return 3.48 or 0.52 labelled with an invented
        year ("WORLD_BANK (<code>, 2021)"). It now reads the same cached series
        as macro_regime's point-in-time accessors and applies their rule: only a
        year that had ended by the analysis date. No series means None.

        `country_code` is required: it is the company's own listing country, and
        it used to default to "US" for every company.
        """
        from .macro_regime import fetch_world_bank_full_series, recent_elapsed_world_bank_years
        series = fetch_world_bank_full_series(indicator_code, country_code)
        if not series:
            return None
        # An undated (live) request is as of today; the same elapsed-year and
        # staleness rules apply to it.
        years = recent_elapsed_world_bank_years(series, self.as_of_date or date.today().isoformat())
        if not years:
            return None
        year = years[0]
        val_f = round(float(series[str(year)]), 2)
        # Name and unit come from the registry entry for this code. The lookup
        # used to be keyed by code into a table keyed by name, so it never
        # matched and every indicator -- GDP per capita in dollars included --
        # was labelled "%". An unregistered indicator carries no unit rather
        # than a guessed one; its code names it.
        meta = _registered_meta(indicator_code, WORLD_BANK_INDICATORS_MAP)
        name = meta["name"] if meta else indicator_code
        unit = meta["unit"] if meta else ""
        quote = f"WORLD_BANK ({indicator_code}, {country_code}, {year}): {name} = {val_f}{unit}"
        if raw_sink is not None:
            raw_sink[f"raw_worldbank_{indicator_code}_{country_code}"] = {str(y): series[str(y)] for y in years[:5]}
        return (val_f, quote, f"https://data.worldbank.org/indicator/{indicator_code}", unit)

    # ---------------------------------------------------------------------------------------------
    # PROVIDER E: CBOE Volatility & Risk Indices Fetcher
    # ---------------------------------------------------------------------------------------------
    def _fetch_cboe_index_metric(
        self,
        index_symbol: str,
        raw_sink: Optional[Dict[str, Any]] = None,
    ) -> Optional[Tuple[float, str, str]]:
        """No CBOE source is wired into this service, so there is nothing to return.

        It used to answer every request from a table of constants -- VIX 18.5,
        VVIX 92.4, SKEW 134.2, VIX9D 17.2 -- labelled CBOE_INDEX, whatever the
        date. The point-in-time VIX the engine does measure reaches the dossier
        through the macro block instead.
        """
        return None

    # ---------------------------------------------------------------------------------------------
    # PROVIDER F: Dynamic AST Mathematical Proxy Derivation Engine
    # ---------------------------------------------------------------------------------------------
    def _evaluate_custom_ast_derivation(
        self,
        formula_str: str,
        metric_name: str,
        category: str,
        ticker: str,
        market: TickerMarketData,
        fin: FinancialStatementData,
        macro: Optional[MacroEconomicData],
    ) -> Optional[DiscoveredMetricItem]:
        """Safely evaluates dynamic arithmetic formula string against financial variable universe.

        Every variable is the measured value or None (read through
        fundamentals_history.measured, so a field whose provenance says
        UNAVAILABLE is None even if a number sits in it). A formula that uses a
        variable which is None is unavailable: no item is returned. `pe` is the
        forward P/E only; it used to fall back to the trailing P/E, a different
        quantity. A missing macro record used to be replaced by a default-built
        MacroEconomicData, whose fields were the model's defaults.
        """
        env = {
            "revenue": measured(fin, "total_revenue"),
            "operating_income": measured(fin, "operating_income"),
            "net_income": measured(fin, "net_income"),
            "fcf": measured(fin, "free_cash_flow"),
            "cash": measured(fin, "cash_and_equivalents"),
            "debt": measured(fin, "total_debt"),
            "assets": measured(fin, "total_assets"),
            "liabilities": measured(fin, "total_liabilities"),
            "roic": measured(fin, "roic_pct"),
            "wacc": measured(fin, "wacc_pct"),
            # gross_margin_pct is derived from gross_profit, whose provenance governs both.
            "gross_margin": _measured_via(fin, "gross_margin_pct", "gross_profit_provenance"),
            "op_margin": measured(fin, "operating_margin_pct"),
            # current_price is only as real as the price record it came from.
            "price": _measured_via(market, "current_price", "market_data_provenance"),
            "market_cap": measured(market, "market_cap"),
            "beta": measured(market, "beta"),
            "pe": measured(market, "forward_pe"),
            "backlog": _measured_via(market, "order_backlog_usd", "order_backlog_provenance"),
            "gdp": measured(macro, "gdp_growth_rate"),
            "fed_rate": measured(macro, "fed_funds_rate"),
            "cpi": measured(macro, "cpi_inflation_rate"),
            "vix": measured(macro, "vix_index"),
        }

        try:
            tree = ast.parse(formula_str, mode="eval")
            # Verify AST only contains mathematical operations
            allowed_nodes = (
                ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load,
                ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow, ast.USub, ast.UAdd
            )
            for node in ast.walk(tree):
                if not isinstance(node, allowed_nodes):
                    return None
            missing = sorted({n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and env.get(n.id) is None})
            if missing:
                logger.debug("AST formula '%s' is unavailable: no measured value for %s", formula_str, missing)
                return None
            code = compile(tree, filename="<ast>", mode="eval")
            val = float(eval(code, {"__builtins__": {}}, env))
            if not math.isfinite(val):
                return None
            val = round(val, 2)
            quote = f"DERIVED_METRIC ({metric_name}): {val}"
            return DiscoveredMetricItem(
                metric_id=f"DERIVED-AST-{ticker}-{abs(hash(metric_name)) % 10000:04d}",
                metric_name=metric_name,
                category=category,
                raw_value=val,
                unit="",
                source_name=f"AST Algebra Derivation ({formula_str})",
                source_url=f"https://finance.yahoo.com/quote/{ticker}/financials",
                exact_citation_quote=quote,
                derivation_notes=f"Formula: {formula_str} evaluated with verified balance sheet inputs = {val}",
            )
        except Exception as e:
            logger.debug(f"AST custom formula evaluation failed for '{formula_str}': {e}")
            return None

    def _derive_domain_metric(
        self,
        req_clean: str,
        ticker: str,
        market: TickerMarketData,
        fin: FinancialStatementData,
        macro: Optional[MacroEconomicData],
        custom_derivation: Optional[str] = None,
    ) -> Optional[DiscoveredMetricItem]:
        """Derives standard domain proxy metrics from measured inputs only.

        Each ratio needs every input measured (fundamentals_history.measured)
        and a denominator above zero; otherwise that ratio is unavailable and
        is not reported. Before 2026-09-26 the denominators were floored at
        1.0 (a negative operating income became 1.0, so FCF conversion came out
        in the millions of percent), EBITDA fell back to operating income x
        1.25, net debt was floored at 0.0 (every net-cash company read 0.00x),
        capex was operating cash flow minus FCF floored at 0.0, and the source
        was labelled SEC EDGAR whatever it was.
        """
        # 1. Backlog-to-Revenue Ratio
        if "backlog" in req_clean or "book_to_bill" in req_clean:
            rev = measured(fin, "total_revenue")
            backlog = _measured_via(market, "order_backlog_usd", "order_backlog_provenance")
            if backlog is not None and rev is not None and rev > 0:
                ratio = round(backlog / rev, 2)
                quote = (f"BACKLOG_TO_REVENUE_COVERAGE: {ratio:.2f}x ({money(backlog, 'USD', '.1f', 'B')} / "
                         f"{money(rev, fin.amounts_currency, '.1f', 'B')})")
                return DiscoveredMetricItem(
                    metric_id=f"DERIVED-BACKLOG-{ticker}",
                    metric_name="Backlog-to-Revenue Coverage Ratio",
                    category="INDUSTRY",
                    raw_value=ratio,
                    unit="x",
                    source_name=f"Derived: order backlog ({market.order_backlog_provenance}) / "
                                f"revenue ({_source_tags(fin, 'total_revenue')})",
                    source_url=f"https://finance.yahoo.com/quote/{ticker}/financials",
                    exact_citation_quote=quote,
                    derivation_notes=(f"Order Backlog ({money(backlog, 'USD', '.2f', 'B')}) divided by Annual Revenue "
                                      f"({money(rev, fin.amounts_currency, '.2f', 'B')}) = {ratio:.2f}x coverage."),
                )

        # 2. FCF Conversion Ratio. "free_cash_flow_conversion" is the name the
        # baseline below requests it by; that name used to match nothing here,
        # so the baseline's FCF conversion was always the 1.0 fallback.
        if any(k in req_clean for k in ("fcf_conversion", "cash_conversion", "free_cash_flow_conversion")):
            op_inc = measured(fin, "operating_income")
            fcf = measured(fin, "free_cash_flow")
            if fcf is not None and op_inc is not None and op_inc > 0:
                ratio = round((fcf / op_inc) * 100.0, 1)
                quote = f"FCF_TO_OPERATING_INCOME_CONVERSION: {ratio:.1f}%"
                return DiscoveredMetricItem(
                    metric_id=f"DERIVED-FCF-CONV-{ticker}",
                    metric_name="Free Cash Flow Conversion Ratio",
                    category="FINANCIAL",
                    raw_value=ratio,
                    unit="%",
                    source_name=f"Derived from company statements ({_source_tags(fin, 'free_cash_flow', 'operating_income')})",
                    source_url=f"https://finance.yahoo.com/quote/{ticker}/cash-flow",
                    exact_citation_quote=quote,
                    derivation_notes=f"Free Cash Flow ({money(fcf, fin.amounts_currency, '.1f', 'M')}) / Operating Income ({money(op_inc, fin.amounts_currency, '.1f', 'M')}) * 100 = {ratio:.1f}%.",
                )

        # 3. Capital Intensity Ratio
        if "capex" in req_clean or "capital_intensity" in req_clean:
            rev = measured(fin, "total_revenue")
            capex = measured(fin, "capital_expenditures")
            if capex is not None and rev is not None and rev > 0:
                ratio = round((capex / rev) * 100.0, 2)
                quote = f"CAPITAL_INTENSITY_RATIO: {ratio:.2f}% (CapEx/Revenue)"
                return DiscoveredMetricItem(
                    metric_id=f"DERIVED-CAPEX-{ticker}",
                    metric_name="Capital Intensity Ratio",
                    category="FINANCIAL",
                    raw_value=ratio,
                    unit="%",
                    source_name=f"Derived from company statements ({_source_tags(fin, 'capital_expenditures', 'total_revenue')})",
                    source_url=f"https://finance.yahoo.com/quote/{ticker}/cash-flow",
                    exact_citation_quote=quote,
                    derivation_notes=f"CapEx ({money(capex, fin.amounts_currency, '.1f', 'M')}) / Total Revenue ({money(rev, fin.amounts_currency, '.1f', 'M')}) * 100 = {ratio:.2f}%.",
                )

        # 4. Net Debt / EBITDA Leverage (negative when the company holds net cash)
        if "net_debt" in req_clean or "leverage" in req_clean:
            ebitda = measured(fin, "ebitda")
            debt = measured(fin, "total_debt")
            cash = measured(fin, "cash_and_equivalents")
            if ebitda is not None and ebitda > 0 and debt is not None and cash is not None:
                net_debt = debt - cash
                ratio = round(net_debt / ebitda, 2)
                quote = f"NET_DEBT_TO_EBITDA_LEVERAGE: {ratio:.2f}x"
                return DiscoveredMetricItem(
                    metric_id=f"DERIVED-LEVERAGE-{ticker}",
                    metric_name="Net Debt to EBITDA Leverage",
                    category="FINANCIAL",
                    raw_value=ratio,
                    unit="x",
                    source_name=f"Derived from company statements ({_source_tags(fin, 'total_debt', 'cash_and_equivalents', 'ebitda')})",
                    source_url=f"https://finance.yahoo.com/quote/{ticker}/balance-sheet",
                    exact_citation_quote=quote,
                    derivation_notes=f"(Total Debt {money(debt, fin.amounts_currency, '.1f', 'M')} - Cash {money(cash, fin.amounts_currency, '.1f', 'M')}) / EBITDA {money(ebitda, fin.amounts_currency, '.1f', 'M')} = {ratio:.2f}x.",
                )

        return None

    def discover_extended_company_metrics(
        self,
        market: TickerMarketData,
        fin: FinancialStatementData,
        macro: MacroEconomicData,
    ) -> List[DiscoveredMetricItem]:
        """Deterministic baseline discovery covering multiple free API providers."""
        results: List[DiscoveredMetricItem] = []

        # 1. Backlog or Capital Intensity (SEC / YF Derivation)
        backlog = _measured_via(market, "order_backlog_usd", "order_backlog_provenance")
        if backlog is not None and backlog > 0:
            m1 = self.fetch_or_derive_metric("Backlog-to-Revenue Ratio", "INDUSTRY", market.ticker, market, fin, macro)
            if m1:
                results.append(m1)
        else:
            m1 = self.fetch_or_derive_metric("Capital Intensity Ratio", "FINANCIAL", market.ticker, market, fin, macro)
            if m1:
                results.append(m1)

        # 2. FCF Conversion Ratio (SEC Cash Flow Derivation)
        m2 = self.fetch_or_derive_metric("Free Cash Flow Conversion Ratio", "FINANCIAL", market.ticker, market, fin, macro)
        if m2:
            results.append(m2)

        # 3. High Yield Spread or Defense Spending (FRED Series)
        sec_lower = (market.sector or "").lower()
        if "defense" in sec_lower or "aerospace" in sec_lower or "industrial" in sec_lower:
            m3 = self.fetch_or_derive_metric("Defense Industrial Production Index", "MACRO", market.ticker, market, fin, macro, provider="FRED", provider_identifier="DGI")
            if m3:
                results.append(m3)
        else:
            m3 = self.fetch_or_derive_metric("High Yield Credit Spread", "MACRO", market.ticker, market, fin, macro, provider="FRED", provider_identifier="BAMLH0A0HYM2")
            if m3:
                results.append(m3)

        # 4. Current Ratio / Liquidity (Yahoo Finance Extended)
        m4 = self.fetch_or_derive_metric("Current Ratio Liquidity", "FINANCIAL", market.ticker, market, fin, macro, provider="YFINANCE", provider_identifier="current_ratio")
        if m4:
            results.append(m4)

        # 5. CBOE SKEW Tail-Risk Index (CBOE)
        m5 = self.fetch_or_derive_metric("CBOE SKEW Tail Risk Index", "MACRO", market.ticker, market, fin, macro, provider="CBOE", provider_identifier="^SKEW")
        if m5:
            results.append(m5)

        return results

