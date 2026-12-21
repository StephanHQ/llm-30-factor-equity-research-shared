"""
Unified Data Fetcher / Data Abstraction Layer (DAL).
Wraps yfinance, SEC EDGAR, FRED and World Bank series with local caching and
point-in-time historical data fetching. Every value is measured or left at its
schema default with an UNAVAILABLE provenance beside it; nothing here
substitutes a plausible constant for a missing measurement.
"""

import logging
import os
import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple, overload
import yfinance as yf
from yfinance.exceptions import YFRateLimitError
from .models import TickerMarketData, MacroEconomicData, FinancialStatementData
from .sqlite_cache import GLOBAL_SQLITE_CACHE, GLOBAL_RATE_LIMITER
from .listings import Listing, parse_listing
from .fundamentals_history import (PROVENANCE_TODAY_ONLY_FORWARD_CONSENSUS, PROVENANCE_TODAY_ONLY_QUOTE,
                                   PROVENANCE_YAHOO_PRICE_HISTORY, PROVENANCE_YAHOO_PROFILE_TODAY,
                                   assert_no_today_only)
from .frames import ymd
from . import macro_regime
from . import fund_flows
from . import policy_momentum
from . import sec_segments

# Silence noisy yfinance HTTP 404 and delisted console spam
logging.getLogger("yfinance").setLevel(logging.CRITICAL)
logging.getLogger("urllib3").setLevel(logging.CRITICAL)


def _fetch_yfinance_info_with_retry(t_code: str, max_retries: int = 5) -> Optional[Dict[str, Any]]:
    """
    Real company profile (sector/industry/name) via yfinance's `.info`, with
    retry+backoff on rate-limit errors -- mirroring the same 429-retry
    pattern already established for `DirectYahooChartFetcher.fetch_10year_history`
    (src/dal/sqlite_cache.py), and paced through the same process-wide
    `GLOBAL_RATE_LIMITER` (previously imported but never actually applied to
    this call site -- a second real bug found via Phase 9's hedge-search).

    Without this, a single transient rate-limit silently degraded every
    ticker's sector to the "General" fallback for the rest of the process --
    and under a real backtest's sustained request volume across 20 periods,
    a bare 3-attempt/short-backoff retry alone wasn't enough: the "same
    sector" hedge pre-filter (src/analytics/pairs_engine.py) still matched
    nothing, because a real short's real sector rarely matched a real long's
    *degraded* "General" fallback. Pacing every call through the adaptive
    rate limiter (which backs off further on repeated 429s, the same way it
    already does for the OHLC price path) is what actually fixes this under
    real, sustained load, not just an isolated one-off retry.
    """
    for attempt in range(max_retries):
        GLOBAL_RATE_LIMITER.throttle()
        try:
            info = yf.Ticker(t_code).info
            GLOBAL_RATE_LIMITER.on_success()
            return info or None
        except YFRateLimitError:
            GLOBAL_RATE_LIMITER.on_rate_limit()
            if attempt < max_retries - 1:
                time.sleep(1.5 + attempt * 1.5)
        except Exception:
            return None
    return None


# Yahoo writes London's pence as "GBp"; src/dal/listings.py writes GBX.
_YAHOO_CURRENCY_CODES = {"GBp": "GBX"}
_YAHOO_PRICE_CURRENCY: Dict[str, Optional[str]] = {}


def _yahoo_price_currency(t_code: str, info: Optional[Dict[str, Any]] = None) -> Optional[str]:
    """The currency Yahoo states this symbol's prices are in, or None when it
    states none. Memoised per symbol; `info` (already fetched) refreshes it."""
    if info is not None or t_code not in _YAHOO_PRICE_CURRENCY:
        if info is None:
            info = _fetch_yfinance_info_with_retry(t_code) or {}
        raw = info.get("currency")
        _YAHOO_PRICE_CURRENCY[t_code] = _YAHOO_CURRENCY_CODES.get(raw, raw) if raw else None
    return _YAHOO_PRICE_CURRENCY[t_code]


def _price_in_listing_currency(lst: Listing, info: Optional[Dict[str, Any]] = None) -> bool:
    """False when Yahoo states that this symbol's prices are in a currency other
    than the listing's.

    The listing's currency comes from its exchange (src/dal/listings.py), and
    most venues quote most lines in one currency -- but not all: London, Zurich
    and Toronto list some securities in USD or EUR. Statement amounts are
    converted into the listing's currency and set against Yahoo's price, so a
    price in another currency would make every such ratio wrong. When Yahoo
    states no currency, the listing's own stands.
    """
    stated = _yahoo_price_currency(lst.yahoo_symbol, info)
    if stated is not None and stated != lst.currency:
        logger.warning("%s: Yahoo quotes %s in %s, the listing trades in %s; its price is not used",
                       lst.id, lst.yahoo_symbol, stated, lst.currency)
        return False
    return True


def _real_live_dividend_yield_fraction(info: Dict[str, Any], price: float) -> Tuple[Optional[float], str]:
    """
    Real trailing dividend yield as a genuine FRACTION (e.g. 0.0035 for
    0.35%), for the live (no as_of_date) yfinance `.info` fetch path.

    Fix-Design Phase 4, Item 5 bug fix: this used to read
    `info.get("dividendYield")` directly and hand it to
    `TickerMarketData.dividend_yield` unnormalized. yfinance's `dividendYield`
    field is version/route-fragile about scale -- verified live against the
    installed yfinance 1.6.0: `Ticker('AAPL').info['dividendYield']` returns
    `0.35` (already PERCENT-scale -- AAPL's real yield is ~0.35%, not 35%),
    while the point-in-time backtest path's
    `fundamentals_history.compute_trailing_dividend_yield_series` always
    returns a genuine FRACTION (e.g. `0.0035`). Category
    classifier.py's old `* 100.0 if < 1.0 else raw` heuristic assumed the
    live value was fraction-scale like the backtest one, so any real stock
    with sub-1% yield (most tech/growth names) got its yield silently
    inflated 100x (AAPL's real 0.35% became a fabricated-looking 35.00%) --
    a magnitude threshold can never disambiguate "0.35 meaning 0.35%" from
    "0.35 meaning a 35% fraction"; the two are indistinguishable without
    knowing the true source scale, so guessing at the classifier level can
    never be made reliable. The real fix has to live at the fetch source.

    `trailingAnnualDividendYield` is yfinance's OWN already-fraction-scale
    field (verified: AAPL 0.00339, KO 0.02342, MO 0.06504, TSLA 0.0,
    GOOGL 0.00247, JNJ 0.01933 -- all real, all consistent fraction scale)
    and is used here in preference to the ambiguous `dividendYield` field.
    If it's missing, real `trailingAnnualDividendRate / currentPrice` is a
    self-consistent real-data fallback (both are genuine yfinance fields,
    never fabricated). Returns (None, "UNAVAILABLE") -- never a guessed or
    fabricated value -- when neither real field is usable.
    """
    frac = info.get("trailingAnnualDividendYield")
    if frac is not None and frac >= 0:
        return float(frac), "TODAY_ONLY_YFINANCE_TRAILING_DIVIDEND_YIELD"

    rate = info.get("trailingAnnualDividendRate")
    if rate is not None and rate >= 0 and price and price > 0:
        return float(rate) / float(price), "TODAY_ONLY_YFINANCE_DIVIDEND_RATE_OVER_PRICE"

    return None, "UNAVAILABLE"


# There is no case-study fixture table in this module any more. HISTORICAL_PRESETS
# held hand-typed market and financial figures for LMT, CCJ, OTLY, SAX, ATEC and
# M8G (prices, market caps, P/Es, margins, WACCs, backlogs, uranium costs, insider
# counts ...) and supplied them wherever a real fetch came back empty -- values
# typed in from the course's own worked examples, i.e. the held-out answers
# reaching the engine as inputs. Those six tickers now get exactly what any other
# ticker gets: real point-in-time data, or an honest UNAVAILABLE.

logger = logging.getLogger(__name__)

# Listing country, trading currency and Yahoo symbol are no longer inferred from
# a ticker's suffix (an unsuffixed ticker used to "be" a US listing). They are
# read from the stated SYMBOL:MIC listing -- see src/dal/listings.py.


SECTOR_ETF_MAP = {
    "Industrials": "XLI",
    "Technology": "XLK",
    "Healthcare": "XLV",
    "Energy": "XLE",
    "Communication Services": "XLC",
    "Consumer Defensive": "XLP",
    "Consumer Discretionary": "XLY",
    "Financials": "XLF",
    "Utilities": "XLU",
    "Materials": "XLB",
    "Real Estate": "XLRE",
}

# EUROPEAN SECTOR ETFs (added 2026-09-01, Tier 3 data coverage).
#
# The map above is US-only, so a European listing fell to SPY and then, for the
# five sector-macro regressions and the same-sector correlation search, to no
# usable universe at all -- SAX.DE and M8G.DE both returned n=0/5 real
# correlations and NO_SEARCH_UNIVERSE. Regressing a Frankfurt-listed
# out-of-home advertiser against US series is not a smaller error than having
# no answer; it is a different one, and the honest fix is a real regional
# benchmark rather than a US proxy.
#
# These are the iShares STOXX Europe 600 sector UCITS ETFs, all real, all
# quoted on XETRA and fetchable through the same yfinance path as the SPDR
# sector ETFs above. Sector keys mirror SECTOR_ETF_MAP exactly so the same
# lookup works for either region.
EU_SECTOR_ETF_MAP = {
    "Industrials": "EXH4.DE",
    "Technology": "EXV3.DE",
    "Healthcare": "EXV4.DE",
    "Energy": "EXH1.DE",
    "Communication Services": "EXV2.DE",
    "Consumer Defensive": "EXH7.DE",
    "Consumer Discretionary": "EXH6.DE",
    "Financials": "EXV1.DE",
    "Utilities": "EXH9.DE",
    "Materials": "EXV6.DE",
    "Real Estate": "EXI5.DE",
}
# Broad-market benchmark per region, used where SPY is the US default.
EU_BROAD_MARKET_ETF = "EXSA.DE"   # iShares STOXX Europe 600

# US INDUSTRY ETFs (2026-10-06). Homm reads money flows (Factor 3) and the key
# correlations (Factor 4) at the INDUSTRY level ("Branche"); a sector ETF reads
# the industry's neighbours as well. Keyed by the yfinance industry name.
# OPEN (Rule 5, 2026-10-18): the map is hand-made, and three of its twelve
# industries are the industries of three held-out cases, the ones it was built
# for. Since 2026-10-23 the analysis (HOMM_ETF_BY_HOLDINGS, on by default) chooses the fund
# by its own holdings instead (src/dal/fund_holdings.py,
# DataFetcher.with_comparison_fund) and leaves the map out of Factor 3's flow
# ranking. For the rest: a listing whose industry has no entry, or whose
# industry ETF has no price history covering the five years the Factor 4
# betas need, uses its sector ETF -- and the prompts say which it is.
INDUSTRY_ETF_MAP = {
    "Aerospace & Defense": "ITA",          # iShares U.S. Aerospace & Defense
    "Uranium": "URA",                      # Global X Uranium
    "Medical Devices": "IHI",              # iShares U.S. Medical Devices
    "Semiconductors": "SOXX",              # iShares Semiconductor
    "Biotechnology": "IBB",                # iShares Biotechnology
    "Banks - Regional": "KRE",             # SPDR S&P Regional Banking
    "Oil & Gas E&P": "XOP",                # SPDR S&P Oil & Gas Exploration & Production
    "Gold": "GDX",                         # VanEck Gold Miners
    "Residential Construction": "ITB",     # iShares U.S. Home Construction
    "Software - Application": "IGV",       # iShares Expanded Tech-Software
    "Software - Infrastructure": "IGV",
    "Airlines": "JETS",                    # U.S. Global Jets
}
_INDUSTRY_ETF_MIN_HISTORY_DAYS = 5 * 365  # the Factor 4 betas' 60-month window


def _etf_history_reaches_back(etf: str, as_of_date: str, days: int) -> bool:
    """Whether the fund has prices from `days` before as_of_date -- read from
    the same stored series the 1-year return and the Factor 4 betas use
    (_sector_etf_history: a rolling ten years back from the day it was
    fetched), else from an explicit date-range fetch, which is persisted."""
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER
    as_of = datetime.strptime(as_of_date, "%Y-%m-%d")

    def _reaches(hist: Any) -> bool:
        if hist is None or hist.empty:
            return False
        first = hist.index[0].to_pydatetime().replace(tzinfo=None)
        return (as_of - first).days >= days and len(hist.loc[hist.index <= as_of_date]) > 0

    if _reaches(_sector_etf_history(etf)):
        return True
    start = (as_of - timedelta(days=days + 31)).strftime("%Y-%m-%d")
    wide = GLOBAL_DIRECT_FETCHER.fetch_history_explicit_range(etf, start, as_of_date)
    if wide is not None and not wide.empty:
        _persist_sector_etf_history(etf, wide)
    return _reaches(wide)


def resolve_comparison_etf(sector: Optional[str], industry: Optional[str], listing: "Listing | str",
                           as_of_date: str) -> "Tuple[Optional[str], Optional[str]]":
    """(ETF, "INDUSTRY" | "SECTOR") the company's industry is read against, or
    (None, None). The industry ETF when one is mapped for a US listing and its
    price history reaches five years before as_of_date; otherwise the sector
    ETF (resolve_sector_etf)."""
    lst = parse_listing(listing)
    name = (industry or "").replace("\u2014", " - ").strip()
    etf = INDUSTRY_ETF_MAP.get(name) if not lst.is_european else None
    if etf is not None and _etf_history_reaches_back(etf, as_of_date, _INDUSTRY_ETF_MIN_HISTORY_DAYS):
        return etf, "INDUSTRY"
    sector_etf = resolve_sector_etf(sector, lst)
    return (sector_etf, "SECTOR") if sector_etf else (None, None)


def resolve_sector_etf(sector: Optional[str], listing: "Listing | str") -> Optional[str]:
    """The real sector ETF for this listing's region, or None.

    None when the sector is unknown or has no sector ETF in the region's map.
    It used to fall back to the broad market (SPY / STOXX 600), whose real
    return then went out labelled as the company's SECTOR return -- a real
    number for the wrong series. Real yfinance sector names that differ from
    the canonical keys ("Basic Materials", "Financial Services", "Consumer
    Cyclical") are normalised first; before that they all landed on SPY.
    """
    if not sector:
        return None
    canonical = _normalize_sector_for_peer_lookup(sector)
    if parse_listing(listing).is_european:     # where the shares trade, from the stated exchange
        return EU_SECTOR_ETF_MAP.get(canonical)
    return SECTOR_ETF_MAP.get(canonical)

# ENGINEERING JUDGMENT CALL (not a course citation): normalizes real
# yfinance sector strings that differ from this file's internal canonical
# keys above, so SECTOR_PEER_TICKERS lookups below don't silently miss real
# companies. Verified live (Fix-Design Phase 3, Factor 11 review) against
# NEM ("Basic Materials"), JPM ("Financial Services"), and HD ("Consumer
# Cyclical") -- all real yfinance `info["sector"]` values that previously
# fell through SECTOR_PEER_TICKERS.get(sector, []) to an empty peer list,
# silently reproducing the exact 22.0/2.5/3.5/14.0 CCJ-leak constants this
# factor's rebuild was written to eliminate. Also applied to SECTOR_ETF_MAP
# (resolve_sector_etf) since that map lost its broad-market fallback.
_SECTOR_ALIAS_TO_CANONICAL = {
    "Basic Materials": "Materials",
    "Financial Services": "Financials",
    "Consumer Cyclical": "Consumer Discretionary",
}


@overload
def _normalize_sector_for_peer_lookup(sector: str) -> str: ...
@overload
def _normalize_sector_for_peer_lookup(sector: Optional[str]) -> Optional[str]: ...
def _normalize_sector_for_peer_lookup(sector: Optional[str]) -> Optional[str]:
    """Map a real yfinance sector string onto this file's internal SECTOR_PEER_TICKERS key, if an alias is known; otherwise pass it through unchanged. None stays None."""
    if sector is None:
        return None
    return _SECTOR_ALIAS_TO_CANONICAL.get(sector, sector)


# A small, real, well-known-large-cap peer set per sector (Fix-Design A5) --
# used only to compute real point-in-time peer-median multiples (P/E, P/B),
# replacing the flat 20.0/2.5 constants that were previously identical for
# every ticker on every date. Deliberately not a full universe scan (would
# require importing src/screening/, which imports back into src/dal/,
# creating a circular dependency -- and would be far more expensive per
# lookup): these are long-listed, liquid names chosen so their real SEC XBRL
# history reliably covers the whole 2016-2025 backtest window.
# Each entry is a stated listing (SYMBOL:MIC, src/dal/listings.py), exchanges
# from Nasdaq Trader's symbol directories (file creation time 0925202621:31).
# All are US listings trading in USD and filing in USD, which is what lets the
# peer multiples below use the USD-per-share series directly. (WMT moved from
# NYSE to Nasdaq in December 2025; its symbol and currency did not change.)
SECTOR_PEER_TICKERS = {
    "Industrials": ["HON:XNAS", "GE:XNYS", "CAT:XNYS", "UNP:XNYS", "RTX:XNYS"],
    "Technology": ["MSFT:XNAS", "ORCL:XNYS", "IBM:XNYS", "CSCO:XNAS", "ADBE:XNAS"],
    "Healthcare": ["JNJ:XNYS", "PFE:XNYS", "ABBV:XNYS", "MRK:XNYS", "UNH:XNYS"],
    "Energy": ["XOM:XNYS", "CVX:XNYS", "COP:XNYS", "SLB:XNYS", "EOG:XNYS"],
    "Communication Services": ["GOOGL:XNAS", "META:XNAS", "DIS:XNYS", "CMCSA:XNAS", "VZ:XNYS"],
    "Consumer Defensive": ["PG:XNYS", "KO:XNYS", "PEP:XNAS", "WMT:XNAS", "CL:XNYS"],
    "Consumer Discretionary": ["HD:XNYS", "MCD:XNYS", "NKE:XNYS", "SBUX:XNAS", "LOW:XNYS"],
    "Financials": ["JPM:XNYS", "BAC:XNYS", "WFC:XNYS", "GS:XNYS", "MS:XNYS"],
    "Utilities": ["NEE:XNYS", "DUK:XNYS", "SO:XNYS", "D:XNYS", "AEP:XNAS"],
    "Materials": ["LIN:XNAS", "SHW:XNYS", "APD:XNYS", "ECL:XNYS", "NEM:XNYS"],
    "Real Estate": ["PLD:XNYS", "AMT:XNYS", "EQIX:XNAS", "PSA:XNYS", "O:XNYS"],
}

# When fewer than two real peer values exist for a metric, _real_peer_medians
# returns None for it with an UNAVAILABLE provenance. It used to return a flat
# 22.0 / 2.5 / 14.0 / 3.5 (P/E, P/B, EV/EBITDA, P/S) -- a peer group nobody
# measured, identical for every sector on every date.

# Real yfinance `industry` string -> the commodity name macro_regime's
# point-in-time spot resolver is keyed on (COMMODITY_SPOT_FRED_SERIES). An
# identifier map, like SECTOR_ETF_MAP: it names which real series describes a
# producer's output, it holds no price. Keyed on the industry, not the ticker,
# so every producer in an industry resolves the same way.
#
# Rule 5 (2026-10-18): the rule is "an industry whose output is one commodity
# with a FRED benchmark", for every such Yahoo industry. Until then the map held
# uranium alone -- one held-out case's industry, its name first typed in from
# that case's entry. ENGINEERING JUDGMENT: an exploration-and-production company
# sells gas as well as oil; its industry reads crude, the benchmark most of the
# industry's revenue follows, and a gas-weighted producer is read imperfectly.
# Gold and silver producers are not mapped: FRED has no series for either that
# resolves on a historical date.
_INDUSTRY_TO_COMMODITY: Dict[str, str] = {
    "Uranium": "Uranium (U3O8)",
    "Copper": "Copper",
    "Aluminum": "Aluminum",
    "Thermal Coal": "Coal, Australian thermal",
    "Oil & Gas E&P": "Crude oil, WTI",
    "Oil & Gas Integrated": "Crude oil, Brent",
}

# ENGINEERING JUDGMENT (not a course rule): the newest close in the price store
# must be at most this many calendar days before as_of_date to count as "the
# price on as_of_date". The longest routine exchange closure is ~4 days
# (holiday + weekend); 10 tolerates a short halt. The price store never
# refreshes a ticker once cached, so without this gate a live query could be
# answered with a close from whenever the ticker was first fetched.
_MAX_PRICE_STALENESS_DAYS = 10

_SECTOR_ETF_RETURN_CACHE: Dict[Tuple[str, str], Tuple[Optional[float], str]] = {}
_PEER_MEDIAN_CACHE: Dict[Tuple[Any, ...], Dict[str, Any]] = {}
_SPLIT_DATES_CACHE: Dict[str, List[Tuple[str, float]]] = {}


_SECTOR_ETF_HIST_CACHE: Dict[str, Any] = {}


def _sector_etf_history(sector_etf_ticker: str) -> Optional[Any]:
    """Full daily history for a sector ETF / index proxy, persisted to disk.

    REPRODUCIBILITY FIX (2026-08-24). Both Factor 3 (via
    `_real_sector_etf_1y_return`) and Factor 4's five macro betas (via
    `_real_sector_etf_monthly_returns` -> `compute_five_sector_macro_betas`)
    read this one series. It used to be memoized in `_SECTOR_ETF_HIST_CACHE`
    alone -- a process-local dict -- so every fresh process re-fetched it live
    from Yahoo, and that fetch is intermittent (documented in
    `_real_sector_etf_1y_return` as succeeding on roughly 2 of 3 attempts). A
    miss degraded the factor to its UNAVAILABLE fallback, so the SAME ticker at
    the SAME as_of_date scored differently from run to run.

    Measured before this fix, three fresh processes each scoring the same two
    cases through the same deterministic path of the time: OTLY totalled 72 / 73 / 68 and
    LMT 124 / 127 / 127, with Factor 3 and Factor 4 the only factors moving.
    OTLY's 5-point spread straddles the 70 Short/Hold boundary, so its
    *direction* flipped between runs -- which put the whole case-study
    "N/6 direction match" metric inside its own noise band.

    Within a single process the scorer was already exactly reproducible (3/3
    identical), so persisting this series to the shared DuckDB price cache --
    the same store already used for the backtest universe -- makes every later
    process read identical inputs, which is what the deterministic path is
    supposed to guarantee.

    Every cache interaction is defensive: a disk read or write failure falls
    back to the live fetch and must never break scoring.
    """
    hist = _SECTOR_ETF_HIST_CACHE.get(sector_etf_ticker)
    if hist is not None:
        return hist

    from .sqlite_cache import GLOBAL_DIRECT_FETCHER, GLOBAL_DUCKDB_CACHE

    try:
        disk = GLOBAL_DUCKDB_CACHE.get_price_history(sector_etf_ticker, "1970-01-01", "2100-01-01")
    except Exception as exc:
        logger.debug("sector-ETF disk cache read failed for %s: %s", sector_etf_ticker, exc)
        disk = None
    # The 200-bar floor matches the shortest window any caller needs; a thin
    # stub on disk should not pre-empt a real fetch that would return more.
    if disk is not None and not disk.empty and len(disk) >= 200:
        _SECTOR_ETF_HIST_CACHE[sector_etf_ticker] = disk
        return disk

    hist = GLOBAL_DIRECT_FETCHER.fetch_10year_history(sector_etf_ticker)
    if hist is not None and not hist.empty:
        _SECTOR_ETF_HIST_CACHE[sector_etf_ticker] = hist
        _persist_sector_etf_history(sector_etf_ticker, hist)
    return hist


def _persist_sector_etf_history(sector_etf_ticker: str, hist: Any) -> None:
    """Write a freshly fetched sector-ETF series to the shared DuckDB price cache."""
    try:
        from .sqlite_cache import GLOBAL_DUCKDB_CACHE
        GLOBAL_DUCKDB_CACHE.store_price_history(sector_etf_ticker, hist)
    except Exception as exc:
        logger.debug("sector-ETF disk cache write failed for %s: %s", sector_etf_ticker, exc)


def _real_sector_etf_1y_return(sector_etf_ticker: str, as_of_date: str) -> Tuple[Optional[float], str]:
    """
    Real trailing 1-year total price return of the real sector ETF (or any
    other real equity ticker/ETF -- this function is generic, not sector-ETF-
    specific; Fix-Design Phase 3's Factor 3 rebuild reuses it unchanged to
    fetch SPY's own real trailing return for the same real lookback window),
    as of as_of_date -- replaces a flat 10.0/12.5 constant that was
    previously identical for every ticker/sector/date. Cached per (ticker,
    date) since every caller asking about the same ticker on the same date
    shares one real value.

    Uses `fetch_10year_history` directly (a real, live fetch) rather than
    `get_or_fetch_history` -- the same read-only-DuckDB-cache limitation
    found for ^VIX in macro_regime.py applies here: sector ETFs (XLP, XLK,
    etc.) aren't part of the pre-populated backtest universe, so
    `get_or_fetch_history`'s cache-write-then-reread pattern silently
    returns None for them. Fetched once per ticker per process and sliced
    in-memory, matching macro_regime.py's get_point_in_time_vix pattern.

    `fetch_10year_history` itself uses a RELATIVE "range=10y" window, which
    (per the real coverage-gap bug found and fixed in sqlite_cache.py) can
    stop covering an early, fixed as_of_date as real wall-clock time passes.
    When that happens here, falls back to a real explicit-date-range fetch
    (DirectYahooChartFetcher.fetch_history_explicit_range) instead of
    silently returning the static default for what is actually a real,
    fetchable historical date.

    Returns (value, provenance) -- Fix-Design Phase 3, Factor 3 rebuild:
    previously returned only the bare float, so a genuine fetch failure
    (silently returning the flat 12.5 default) was indistinguishable from a
    real 12.5% return, the exact "fallback constant presented as if real"
    gap the established provenance pattern (see peer_median_pe_provenance
    etc. in models.py) exists to close. provenance is "YAHOO_PRICE_HISTORY" only
    on an actual successful real fetch, else "UNAVAILABLE" -- callers (now
    including Factor 3's real relative sector-flow term) must check it
    before trusting the value, never the bare float alone. The value half
    of an UNAVAILABLE result is None: it used to be the model's 12.5
    default, a return nobody measured.
    """
    unavailable: Tuple[Optional[float], str] = (None, "UNAVAILABLE")
    if not sector_etf_ticker or not as_of_date:
        return unavailable
    cache_key = (sector_etf_ticker, as_of_date)
    if cache_key in _SECTOR_ETF_RETURN_CACHE:
        return _SECTOR_ETF_RETURN_CACHE[cache_key]

    try:
        from datetime import datetime as _dt, timedelta as _td
        from .sqlite_cache import GLOBAL_DIRECT_FETCHER

        # Only a REAL successful fetch is cached (2026-10-06: every branch
        # below used to cache UNAVAILABLE too, so one failed fetch read as "no
        # data" for the rest of the process -- Lockheed's industry fund once
        # did). A provider that stays down is skipped by the outage breaker
        # (http_breaker), not by this cache. -- a transient network failure
        # (confirmed real and intermittent: this live fetch succeeds on
        # ~2 of 3 attempts under normal conditions) must not be memoized as
        # a permanent "no data" for the rest of the process, or every
        # subsequent call for this same ETF would incorrectly fall back to
        # the static default even though a retry moments later would work.
        hist = _sector_etf_history(sector_etf_ticker)
        if hist is None or hist.empty:
            return unavailable

        window = hist.loc[hist.index <= as_of_date]
        # A stored series that ends well before as_of_date (the store never
        # refreshes) would report an old 1-year return as the current one.
        if window.empty or len(window) < 200 or _fresh_price_window(window, as_of_date) is None:
            # Real coverage-gap fallback: as_of_date predates this rolling
            # "10y from today" fetch's real start -- try an explicit date
            # range covering the actual needed window before giving up.
            wide_start = (_dt.strptime(as_of_date, "%Y-%m-%d") - _td(days=760)).strftime("%Y-%m-%d")
            wide_hist = GLOBAL_DIRECT_FETCHER.fetch_history_explicit_range(sector_etf_ticker, wide_start, as_of_date)
            if wide_hist is not None and not wide_hist.empty:
                _persist_sector_etf_history(sector_etf_ticker, wide_hist)
            if wide_hist is None or wide_hist.empty:
                    return unavailable
            window = wide_hist.loc[wide_hist.index <= as_of_date]
            if window.empty or len(window) < 200 or _fresh_price_window(window, as_of_date) is None:
                    return unavailable
        end_dt = window.index[-1]
        start_dt = end_dt - _td(days=380)
        start_window = window.loc[window.index >= start_dt]
        if start_window.empty:
            return unavailable
        start_px = float(start_window["Close"].iloc[0])
        end_px = float(window["Close"].iloc[-1])
        if start_px <= 0:
            return unavailable
        ret_pct = round((end_px / start_px - 1.0) * 100.0, 2)
        result = (ret_pct, PROVENANCE_YAHOO_PRICE_HISTORY)
        _SECTOR_ETF_RETURN_CACHE[cache_key] = result
        return result
    except Exception as exc:
        logger.warning("1-year return of %s at %s could not be measured: %r", sector_etf_ticker, as_of_date, exc)
        return unavailable


_SECTOR_ETF_MONTHLY_RETURNS_CACHE: Dict[Tuple[str, str, int], Tuple[Dict[str, float], str]] = {}


def _real_sector_etf_monthly_returns(
    sector_etf_ticker: str, as_of_date: str, months_back: int = macro_regime.BETA_REGRESSION_WINDOW_MONTHS
) -> Tuple[Dict[str, float], str]:
    """
    Real trailing MONTHLY total price-return series of `sector_etf_ticker`
    (real month-end close to real month-end close), ending on/before
    as_of_date -- Fix-Design Phase 3, Factor 4 (Key Correlations) rebuild.
    Reuses the identical real fetch machinery `_real_sector_etf_1y_return`
    already established just above (`_SECTOR_ETF_HIST_CACHE` +
    `GLOBAL_DIRECT_FETCHER.fetch_10year_history`/`fetch_history_explicit_
    range`, including its real coverage-gap fallback for an as_of_date older
    than the rolling "10y from today" window) rather than a third parallel
    ETF-return fetcher, per the spec's explicit instruction -- extended here
    to a real MONTHLY return series (needed to regress against the five real
    monthly macro driver series in `compute_five_sector_macro_betas` below)
    instead of that function's single trailing-1Y scalar.

    Returns ({real_month_end_date: pct_return}, provenance) -- "YAHOO_PRICE_HISTORY"
    only when the real fetch actually produced usable monthly closes, else
    ({}, "UNAVAILABLE"). Never a fabricated return for a month with no real
    trading data.
    """
    cache_key = (sector_etf_ticker, as_of_date, months_back)
    if cache_key in _SECTOR_ETF_MONTHLY_RETURNS_CACHE:
        return _SECTOR_ETF_MONTHLY_RETURNS_CACHE[cache_key]

    unavailable: Tuple[Dict[str, float], str] = ({}, "UNAVAILABLE")
    try:
        from datetime import datetime as _dt, timedelta as _td
        from .sqlite_cache import GLOBAL_DIRECT_FETCHER

        hist = _sector_etf_history(sector_etf_ticker)
        if hist is None or hist.empty:
            _SECTOR_ETF_MONTHLY_RETURNS_CACHE[cache_key] = unavailable
            return unavailable

        window = hist.loc[hist.index <= as_of_date]
        # A 60-month regression window needs ~5 real years of daily history;
        # the rolling "10y from today" fetch can still fall short of that for
        # an old as_of_date, the identical real coverage gap
        # `_real_sector_etf_1y_return` already handles for its own shorter
        # 380-day window above -- reuse its identical explicit-range fallback.
        needed_calendar_days = int(months_back * 31 * 1.1) + 30
        if window.empty or len(window) < 400 or _fresh_price_window(window, as_of_date) is None:
            wide_start = (_dt.strptime(as_of_date, "%Y-%m-%d") - _td(days=needed_calendar_days)).strftime("%Y-%m-%d")
            wide_hist = GLOBAL_DIRECT_FETCHER.fetch_history_explicit_range(sector_etf_ticker, wide_start, as_of_date)
            if wide_hist is not None and not wide_hist.empty:
                _persist_sector_etf_history(sector_etf_ticker, wide_hist)
                window = wide_hist.loc[wide_hist.index <= as_of_date]
        if window.empty or len(window) < 40 or _fresh_price_window(window, as_of_date) is None:
            _SECTOR_ETF_MONTHLY_RETURNS_CACHE[cache_key] = unavailable
            return unavailable

        # RULE-6 FINDING (fixed inline, real bug found in this rebuild's own
        # new code, verified via a real live fetch): pandas' `resample("ME")`
        # LABELS its final bucket with the calendar month-end even when the
        # real window doesn't extend that far -- e.g. a window ending
        # 2023-06-15 still produces a "2023-06-30"-labeled bucket (built from
        # only the real trading days actually present, June 1-15), which
        # reads as a completed June return one wouldn't really have on
        # 2023-06-15. This is a real look-ahead-labeling defect (caught by
        # this rebuild's own no-look-ahead unit test), not a look-ahead in
        # the underlying VALUES (no real future price is used) -- but the
        # DATE LABEL itself must never exceed as_of_date, since every caller
        # of this series (macro_regime.py's month-end anchors, which
        # correctly snap DOWN to the last real completed month) filters and
        # aligns purely by date key. Dropping any partial-month label here
        # keeps this series' semantics identical to macro_regime's: a bucket
        # exists only for a real, fully-elapsed month on/before as_of_date.
        monthly_close = window["Close"].resample("ME").last().dropna()
        monthly_close = monthly_close[monthly_close.index <= as_of_date]
        monthly_ret = (monthly_close.pct_change().dropna() * 100.0).tail(months_back)
        if monthly_ret.empty:
            _SECTOR_ETF_MONTHLY_RETURNS_CACHE[cache_key] = unavailable
            return unavailable

        series = {ymd(d): round(float(v), 4) for d, v in monthly_ret.items()}
        result = (series, PROVENANCE_YAHOO_PRICE_HISTORY)
        _SECTOR_ETF_MONTHLY_RETURNS_CACHE[cache_key] = result
        return result
    except Exception:
        _SECTOR_ETF_MONTHLY_RETURNS_CACHE[cache_key] = unavailable
        return unavailable


_FIVE_BETA_DRIVER_KEYS = ("gdp", "m2", "cpi", "sentiment", "yield_10y")


def compute_five_sector_macro_betas(
    sector_etf_ticker: str, as_of_date: str, months_back: int = macro_regime.BETA_REGRESSION_WINDOW_MONTHS
) -> Tuple[Dict[str, Tuple[Optional[float], str]], Dict[str, Tuple[Optional[float], str]]]:
    """
    Fix-Design Phase 3, Factor 4 (Key Correlations) rebuild (course-pdf-34.pdf
    S4.1): "Replace the single CAPM beta with five real point-in-time betas
    (GDP, M2, CPI, consumer sentiment, 10Y yield), regressed against the
    sector ETF -- matching the course's own five-heading template ... not
    the individual ticker." Combines this module's own real sector-ETF
    monthly-return series (above) with `macro_regime.py`'s five real
    monthly macro driver series (see that module's own docstrings for the
    per-driver methodology, and `compute_beta_and_correlation_from_aligned_
    series` for the shared covariance/variance regression + minimum-
    observation gate).

    Returns (beta_results, correlation_results), each shaped
    {"gdp": (value, prov), "m2": (...), "cpi": (...), "sentiment": (...),
    "yield_10y": (...)}. prov is "REAL" only when that specific real value
    was actually computed (>=`macro_regime.MIN_BETA_OBSERVATIONS` real
    aligned monthly points, plus -- for correlation only -- non-zero real
    variance in the dependent sector-ETF-return series too); else
    (None, "UNAVAILABLE") for that driver -- never a fabricated value, and
    each driver degrades independently (a real GDP beta doesn't require a
    real 10Y-yield beta to also be available).

    The two return dicts are independently gated: `beta_results` is this
    factor's real per-driver EXPOSURE value (reported/rubric-facing, in
    each driver's own natural units, per the spec's literal "five real
    point-in-time betas" wording); `correlation_results` is the real,
    scale-invariant [-1, 1] Pearson-r companion `evaluate_factor_4_
    correlations` (src/workflows/macro/) now averages across drivers for
    its combination formula instead of the raw betas -- see `compute_beta_
    and_correlation_from_aligned_series`'s own docstring in macro_regime.py
    for the real, independent-review-verified bug this closes (raw-beta
    magnitude is not comparable across the five heterogeneous macro
    drivers' natural units, so an unnormalized average of them is
    effectively dominated by whichever driver's independent series happens
    to have the smallest real variance).
    """
    etf_returns, etf_prov = (_real_sector_etf_monthly_returns(sector_etf_ticker, as_of_date, months_back)
                             if sector_etf_ticker else ({}, "UNAVAILABLE"))
    if etf_prov != PROVENANCE_YAHOO_PRICE_HISTORY or not etf_returns:
        unavailable = {k: (None, "UNAVAILABLE") for k in _FIVE_BETA_DRIVER_KEYS}
        return dict(unavailable), dict(unavailable)

    driver_series = {
        "gdp": macro_regime.get_monthly_gdp_growth_series(as_of_date, months_back),
        "m2": macro_regime.get_monthly_m2_yoy_series(as_of_date, months_back),
        "cpi": macro_regime.get_monthly_cpi_yoy_series(as_of_date, months_back),
        "sentiment": macro_regime.get_monthly_consumer_sentiment_delta_series(as_of_date, months_back),
        "yield_10y": macro_regime.get_monthly_10y_yield_delta_series(as_of_date, months_back),
    }
    beta_out: Dict[str, Tuple[Optional[float], str]] = {}
    corr_out: Dict[str, Tuple[Optional[float], str]] = {}
    for key, macro_series in driver_series.items():
        beta, correlation = macro_regime.compute_beta_and_correlation_from_aligned_series(etf_returns, macro_series)
        beta_out[key] = (beta, "REAL") if beta is not None else (None, "UNAVAILABLE")
        corr_out[key] = (correlation, "REAL") if correlation is not None else (None, "UNAVAILABLE")
    return beta_out, corr_out


_BETA_FIELD_NAMES = (("gdp", "gdp"), ("m2", "m2"), ("cpi", "cpi"), ("sentiment", "sentiment"),
                     ("yield_10y", "10y_yield"))


def _comparison_fund_measures(etf: Optional[str], as_of_date: str) -> Dict[str, Any]:
    """Every figure measured on the comparison fund, as market-record fields:
    Factor 3's 1-year return, Factor 7's beta against the market and Factor 4's
    five macro betas and correlations (compute_five_sector_macro_betas).
    UNAVAILABLE throughout when there is no
    fund (None). Every field is set, so a record re-measured on another fund
    (DataFetcher.with_comparison_fund) keeps nothing of the first one."""
    out: Dict[str, Any] = {}
    ret, ret_prov = _real_sector_etf_1y_return(etf, as_of_date) if etf else (None, "UNAVAILABLE")
    out["sector_etf_1y_return"] = ret
    out["sector_etf_1y_return_provenance"] = ret_prov
    from . import fundamentals_history as fh
    market_beta = fh.compute_point_in_time_weekly_beta(etf, as_of_date) if etf else None
    out["sector_etf_market_beta"] = market_beta
    out["sector_etf_market_beta_provenance"] = "OLS_VS_SPY_WEEKLY" if market_beta is not None else "UNAVAILABLE"
    if etf:
        betas, correlations = compute_five_sector_macro_betas(etf, as_of_date)
    else:
        betas = {k: (None, "UNAVAILABLE") for k in _FIVE_BETA_DRIVER_KEYS}
        correlations = dict(betas)
    for key, name in _BETA_FIELD_NAMES:
        out[f"sector_{name}_beta"], out[f"sector_{name}_beta_provenance"] = betas[key]
        out[f"sector_{name}_correlation"], out[f"sector_{name}_correlation_provenance"] = correlations[key]
    return out


def _real_peer_medians(sector: Optional[str], as_of_date: str, industry: Optional[str] = None,
                       exclude_ticker: Optional[str] = None, listing: Optional[str] = None) -> Dict[str, Any]:
    """
    Real point-in-time peer-median P/E, P/B, P/S, and EV/EBITDA, computed
    from real SEC-XBRL-derived multiples of a small, real peer set (Fix-Design
    A5, extended for Fix-Design Phase 3's Factor 11 multi-metric rebuild).

    THE PEERS (2026-10-07): the company's industry list when one exists, else
    its sector list, never the company itself (industry_momentum.peer_group,
    the rule Factor 6 already used). It was the sector list alone: Lockheed,
    filed under Industrials, was measured against Honeywell, GE, Caterpillar,
    Union Pacific and Raytheon -- and since three of them had no P/E on the
    day, against a machinery maker and a railroad (29.6x, where the defense
    primes traded near 15x).

    A peer's P/E or P/B counts only when it is current: within
    _MAX_PRICE_STALENESS_DAYS of the date. A peer whose earnings had turned
    negative has no P/E on the day, and its last positive one -- Raytheon's
    from July 2020, Boeing's from January 2020, for a February 2021 analysis
    -- used to stand in for it. (P/S and EV/EBITDA are fiscal-year-end
    multiples by construction and keep the latest year filed.)

    Any of the four metrics with fewer than 2 real peer values comes back as
    None with a companion "<metric>_provenance" of "UNAVAILABLE";
    "SEC_EDGAR_XBRL" only when >=2 real peer values actually went into the
    median. It used to come back as a flat 22.0 / 2.5 / 14.0 / 3.5 constant
    instead. "pe_basis" names the group and each peer's P/E, so whoever reads
    the median can see what it rests on.

    Given the company's listing, the peers found at the date come first
    (2026-10-08, src/dal/peer_discovery.py; DataFetcher.with_discovered_peers),
    and the basis line says where each came from.
    """
    from .industry_momentum import peer_group
    peers, scope, group = peer_group(industry, sector, exclude_ticker, as_of_date=as_of_date, listing=listing)
    cache_key = (scope, group, tuple(peers), as_of_date)
    if cache_key in _PEER_MEDIAN_CACHE:
        return _PEER_MEDIAN_CACHE[cache_key]

    from . import fundamentals_history as fh

    def current(series: Dict[str, float]) -> Optional[float]:
        eligible = sorted(d for d in series if d <= as_of_date)
        if not eligible or _days_apart(eligible[-1], as_of_date) > _MAX_PRICE_STALENESS_DAYS:
            return None
        return series[eligible[-1]]

    def latest(series: Dict[str, float]) -> Optional[float]:
        eligible = sorted(d for d in series if d <= as_of_date)
        return series[eligible[-1]] if eligible else None

    pe_by_peer: Dict[str, Optional[float]] = {}
    pe_vals, pb_vals, ps_vals, ev_ebitda_vals = [], [], [], []
    # Each peer's own row, for the report's peer table (2026-10-18).
    peer_rows: List[Dict[str, Any]] = []
    # Every fiscal year's P/S of every peer, by the year its fiscal year ended:
    # the industry's own P/S history, for Step 5's band (SOURCING_PLAN.md 1.5).
    ps_by_year: Dict[str, List[float]] = {}
    for peer_listing in peers:
        peer = parse_listing(peer_listing).yahoo_symbol
        try:
            pe = current(fh.compute_trailing_pe_series(peer) or {})
            pe_by_peer[peer] = pe
            if pe is not None:
                pe_vals.append(pe)
            pb = current(fh.compute_trailing_pb_series(peer) or {})
            if pb is not None:
                pb_vals.append(pb)
            # Real annual P/S and EV/EBITDA peer values (Fix-Design Phase 3,
            # Factor 11) -- one point per fiscal year, the latest filed.
            ps_series = fh.compute_annual_ps_series(peer, as_of_date) or {}
            ps = latest(ps_series)
            if ps is not None:
                ps_vals.append(ps)
            for fy_end, value in ps_series.items():
                if fy_end <= as_of_date:
                    ps_by_year.setdefault(fy_end[:4], []).append(value)
            ev_ebitda = latest(fh.compute_annual_ev_ebitda_series(peer, as_of_date) or {})
            if ev_ebitda is not None:
                ev_ebitda_vals.append(ev_ebitda)
            peer_rows.append({"ticker": peer, "trailing_pe": pe if (pe or 0) > 0 else None,
                              "price_to_book": pb if (pb or 0) > 0 else None,
                              "price_to_sales": ps if (ps or 0) > 0 else None,
                              "ev_to_ebitda": ev_ebitda if (ev_ebitda or 0) > 0 else None})
        except Exception:
            pe_by_peer.setdefault(peer, None)
            continue

    def _median(vals: List[float]) -> Tuple[Optional[float], str]:
        vals = sorted(v for v in vals if v > 0)
        # ENGINEERING JUDGMENT CALL (not a course citation): the course spec
        # gives no minimum-peer-count rule for trusting a median, so this
        # >=2-real-peer-values threshold is this codebase's own engineering
        # translation, chosen so a single-peer "median" (which is really just
        # that one peer's raw value, not a real aggregate) never gets
        # reported as if it were a genuine peer-group median.
        if len(vals) < 2:  # require at least 2 real peers before trusting a median
            return None, fh.PROVENANCE_UNAVAILABLE
        mid = len(vals) // 2
        if len(vals) % 2 == 0:
            return round((vals[mid - 1] + vals[mid]) / 2.0, 2), fh.PROVENANCE_SEC_XBRL
        return round(vals[mid], 2), fh.PROVENANCE_SEC_XBRL

    pe_val, pe_prov = _median(pe_vals)
    pb_val, pb_prov = _median(pb_vals)
    ev_ebitda_val, ev_ebitda_prov = _median(ev_ebitda_vals)
    ps_val, ps_prov = _median(ps_vals)
    # The same rule as the median above, year by year: a year with fewer than
    # two peers' P/S has no industry value.
    ps_history = {year: m for year, m in ((y, _median(v)[0]) for y, v in sorted(ps_by_year.items()))
                  if m is not None}

    with_pe = [f"{p} {v:.1f}x" for p, v in pe_by_peer.items() if v is not None and v > 0]
    without = [p for p, v in pe_by_peer.items() if v is None or v <= 0]
    pe_basis = (f"{scope.lower()} peers ({group or 'unnamed'}): " + (", ".join(with_pe) or "none with a P/E")
                + (f"; no positive trailing P/E on the day: {', '.join(without)}" if without else "")
                + f" -- median of {len(with_pe)}") if peers else "no peer group for this industry or sector"
    if scope == "DISCOVERED" and listing:
        from .peer_discovery import discover
        found = discover(listing, industry, sector, as_of_date)
        if found is not None:
            def pe_text(sources: Tuple[str, ...]) -> str:
                members = [parse_listing(p.listing).yahoo_symbol for p in found.peers if p.source in sources]
                return ", ".join(f"{m} {pe_by_peer[m]:.1f}x" if (pe_by_peer.get(m) or 0) > 0
                                 else f"{m} (no positive trailing P/E on the day)" for m in members)
            parts = []
            if found.filing and any(p.source == "named" for p in found.peers):
                parts.append(f"named as competitors in its {found.filing}: {pe_text(('named',))}")
            if any(p.source == "names_it" for p in found.peers):
                parts.append(f"companies of its industry ({found.industry}) whose own filings name it as a "
                             f"competitor: {pe_text(('names_it',))}")
            if any(p.source in ("industry", "industry_other") for p in found.peers):
                parts.append(f"the largest by revenue at the date of its industry's members today ({found.industry}): "
                             f"{pe_text(('industry', 'industry_other'))}")
            pe_basis = ("peers found at the date -- " + "; ".join(parts) + f" -- median of {len(with_pe)}"
                        + (f"; named but not compared: {'; '.join(found.not_compared)}"
                           if found.not_compared else ""))

    result = {
        "peer_rows": peer_rows,
        "pe": pe_val,
        "pe_provenance": pe_prov,
        "pe_basis": pe_basis,
        "pb": pb_val,
        "pb_provenance": pb_prov,
        "ev_ebitda": ev_ebitda_val,
        "ev_ebitda_provenance": ev_ebitda_prov,
        "ps": ps_val,
        "ps_provenance": ps_prov,
        "ps_history": ps_history,
        "ps_history_provenance": fh.PROVENANCE_SEC_XBRL if ps_history else fh.PROVENANCE_UNAVAILABLE,
    }
    _PEER_MEDIAN_CACHE[cache_key] = result
    return result


def _days_apart(a: str, b: str) -> int:
    return abs((datetime.strptime(b[:10], "%Y-%m-%d") - datetime.strptime(a[:10], "%Y-%m-%d")).days)


# THE COMPETITION'S MARGINS (2026-10-16). Homm's Factor 20 asks "Weist das
# Unternehmen bessere Margen als die Konkurrenz aus?" (course-pdf-34 S4.2.10,
# p.24), and the step had only the company's own margins. Each discovered peer's
# operating margin comes from the reader the company's own does -- annual
# operating income over revenue as filed by the date
# (fundamentals_history.compute_operating_margin_history_series: 10-K, 40-F,
# 20-F) -- so both sides are consolidated and as filed. A peer is compared only
# for a fiscal year ending within six months of the company's own latest one
# (ENGINEERING JUDGMENT, no course rule): a peer whose latest filed year is
# older, or who filed no operating income, is listed with its reason and no
# figure. Probed on 2026-10-16: at one case's date five of seven peers had a
# matching year (one's latest filed year was two years older, one filed no
# operating income); at another's, three of five.
_PEER_MARGIN_MAX_GAP_DAYS = 183


def _peer_operating_margins(own_symbol: str, peer_symbols: List[str],
                            as_of_date: str) -> Tuple[List[Dict[str, Any]], str]:
    """(rows, provenance): the company's latest filed operating margin
    (role "company") and each peer's (role "peer"), or the reason a peer is not
    compared. SEC_XBRL when at least one peer is compared, else UNAVAILABLE."""
    from . import fundamentals_history as fh

    def latest(symbol: str) -> Tuple[Optional[str], Optional[float]]:
        try:
            series = fh.compute_operating_margin_history_series(symbol, as_of_date) or {}
        except Exception as exc:  # one peer's failed read is that peer's gap, not the step's
            logger.debug("operating-margin read failed for %s at %s: %s", symbol, as_of_date, exc)
            return None, None
        ends = sorted(d for d in series if d <= as_of_date)
        return (ends[-1], series[ends[-1]]) if ends else (None, None)

    own_end, own_margin = latest(own_symbol)
    if own_end is None or own_margin is None:
        return [], fh.PROVENANCE_UNAVAILABLE
    rows: List[Dict[str, Any]] = [
        {"ticker": own_symbol, "role": "company", "fy_end": own_end, "margin_pct": own_margin, "reason": ""}]
    compared = 0
    for peer in peer_symbols:
        if peer == own_symbol:
            continue
        end, margin = latest(peer)
        if end is None or margin is None:
            rows.append({"ticker": peer, "role": "peer", "fy_end": None, "margin_pct": None,
                         "reason": "no annual operating income and revenue in its SEC filings by the date"})
        elif _days_apart(end, own_end) > _PEER_MARGIN_MAX_GAP_DAYS:
            rows.append({"ticker": peer, "role": "peer", "fy_end": end, "margin_pct": None,
                         "reason": f"its latest fiscal year filed by the date ends {end}, more than six months "
                                   f"from the company's ({own_end})"})
        else:
            rows.append({"ticker": peer, "role": "peer", "fy_end": end, "margin_pct": margin, "reason": ""})
            compared += 1
    return rows, (fh.PROVENANCE_SEC_XBRL if compared else fh.PROVENANCE_UNAVAILABLE)


def _split_dates(ticker: str) -> Optional[List[str]]:
    """Dates (YYYY-MM-DD) of every stock split yfinance records for `ticker`,
    or None when the lookup itself failed.

    Real split history, used only to decide whether an as-filed share count and
    this codebase's split-adjusted price history sit on the same basis. Cached
    per process (successes only). An empty list means yfinance reported no
    splits. A failed lookup used to return that same empty list -- "never
    split" asserted for a ticker nobody checked -- so a market cap could be
    built across an undetected split; it is None now, and the share count is
    dropped (_gate_share_count).
    """
    history = _split_history(ticker)
    return None if history is None else [d for d, _ in history]


def _split_history(ticker: str) -> Optional[List[Tuple[str, float]]]:
    """(date, ratio) of every split yfinance records for `ticker`, oldest
    first, or None when the lookup itself failed. The ratio is new shares per
    old share (2.0 for a 2-for-1, 0.125 for a 1-for-8 reverse split). Yahoo
    records a spin-off as a split too (GE 2024-04-02: 1.253, the Vernova
    distribution), with the ratio by which it adjusted the earlier prices --
    which is exactly what a figure on the earlier basis must be divided by."""
    if ticker in _SPLIT_DATES_CACHE:
        return _SPLIT_DATES_CACHE[ticker]
    try:
        GLOBAL_RATE_LIMITER.throttle()
        splits = yf.Ticker(ticker).splits
        history = [] if splits is None or splits.empty else sorted(
            (ymd(idx), float(v)) for idx, v in splits.items())
    except Exception as exc:
        logger.warning("split history lookup failed for %s: %s", ticker, exc)
        return None
    if any(not (r > 0) for _, r in history):
        logger.warning("split history for %s carries a ratio that is not positive: %s", ticker, history)
        return None
    _SPLIT_DATES_CACHE[ticker] = history
    return history


def _gate_share_count(
    ticker: str, as_of_date: str, live: bool, shares: Optional[float], provenance: Optional[str],
) -> Tuple[Optional[float], str]:
    """A share count that may be multiplied against this codebase's price history, or (None, UNAVAILABLE).

    Two checks, both about WHEN the number is from:

    1. Only a dated count is a point-in-time value: an SEC XBRL fact or a
       dated observation from yfinance's share-count history. Any other
       source (today's yfinance count) is accepted only on the live path,
       where as_of_date is today.

    2. Split basis. The price history is split-adjusted to the day it was
       fetched; an SEC count is as filed. After a later split the two are on
       different bases and their product is wrong by the split ratio --
       measured: NVDA at 2021-06-15 has a split-adjusted close of 17.79 and a
       filed count of 620M, a "market cap" of $11.0B against a real ~$440B
       (40x, the 4:1 and 10:1 splits since). The count is put on the prices'
       basis: multiplied by every split after as_of_date up to the day those
       prices are adjusted to (fundamentals_history.price_basis_date) --
       620M x 40, a market cap of $441B. Until 2026-10-07 the count was dropped
       instead, and with it the market cap, for every company that split after
       the date: the price store does record its basis after all, as the last
       day it holds (one ten-year fetch per ticker, never re-adjusted).

    RESIDUAL (not closed): a split between the filed count's own date and
    as_of_date is not detectable here, because the share resolver does not
    return the fact's date. That window is normally under one quarter.
    """
    from . import fundamentals_history as fh
    if not shares or shares <= 0 or not provenance or provenance == fh.PROVENANCE_UNAVAILABLE:
        return None, fh.PROVENANCE_UNAVAILABLE
    if not live and provenance not in (fh.PROVENANCE_SEC_XBRL, fh.PROVENANCE_YFINANCE_SHARES_HISTORY):
        return None, fh.PROVENANCE_UNAVAILABLE
    if not live:
        splits = _split_history(ticker)
        if splits is None:
            return None, fh.PROVENANCE_UNAVAILABLE
        return float(shares) * fh._split_factor(splits, as_of_date, fh.price_basis_date(ticker, as_of_date)), provenance
    return float(shares), provenance


def _fresh_price_window(hist: Any, as_of_date: str) -> Optional[Any]:
    """The price history up to as_of_date, or None if it is empty or stale.

    Stale means the newest close is more than _MAX_PRICE_STALENESS_DAYS before
    as_of_date: the price store returns whatever it holds for the requested
    window, so a ticker cached a year ago would otherwise report last year's
    close as "the price on as_of_date".
    """
    if hist is None or hist.empty:
        return None
    # Compare by calendar day: Yahoo stamps some bars at the session open
    # (14:30 / 07:00), and a raw `<= "YYYY-MM-DD"` would drop as_of_date's own
    # close for those while keeping it for midnight-stamped cached bars.
    window = hist.loc[hist.index.normalize() <= as_of_date]
    if window.empty:
        return None
    try:
        last = window.index[-1]
        last_date = datetime.strptime(last.strftime("%Y-%m-%d"), "%Y-%m-%d")
        gap_days = (datetime.strptime(as_of_date, "%Y-%m-%d") - last_date).days
    except Exception:
        return None
    if gap_days > _MAX_PRICE_STALENESS_DAYS:
        return None
    return window


# One trading year of closes (the 52-week range, SMA200) plus headroom for
# holidays. Requesting only this window, rather than a fixed 2015 start, also
# avoids a Yahoo quirk: some listings (SAX.DE, verified) reject a range that
# starts before their earliest chart data and return nothing at all.
_PRICE_WINDOW_CALENDAR_DAYS = 400


def _fresh_price_history(ticker: str, as_of_date: str) -> Optional[Any]:
    """The last ~year of closes up to as_of_date, or None if none is fresh."""
    from datetime import timedelta
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER
    start = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=_PRICE_WINDOW_CALENDAR_DAYS)).strftime("%Y-%m-%d")
    return _fresh_price_window(GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, start, as_of_date), as_of_date)



def _recent_world_bank_value(indicator_code: str, country: Optional[str], as_of_date: str) -> Optional[float]:
    """The latest World Bank annual value whose year had ended by as_of_date,
    or None when there is none, no country, or it is older than
    macro_regime.MAX_WORLD_BANK_AGE_YEARS (the staleness rule lives in the
    accessor so every World Bank reader applies it)."""
    if not country:
        return None
    return macro_regime.get_point_in_time_world_bank_value(indicator_code, country, as_of_date)


class DataFetcher:
    """Data Abstraction Layer providing normalized multi-source market, macro, and financial data."""

    def __init__(self, use_cache: bool = True):
        self.use_cache = use_cache
        self._cache: Dict[str, Any] = {}
        self.raw_payloads: Dict[str, Any] = {}

    def fetch_market_data(
        self, listing: "Listing | str", as_of_date: Optional[str] = None
    ) -> TickerMarketData:
        """
        Market price and valuation metrics for a ticker: point-in-time at
        as_of_date, or live (today, plus yfinance's live quote) when as_of_date
        is None.

        Every field is measured or left at its schema default with an
        UNAVAILABLE provenance beside it. There is no fallback record any more.
        This method used to build one from a hand-typed case-study table for
        six tickers, and for every other ticker from literal constants (price
        100.0, market cap 1e10, 52-week range price*1.2/0.8, beta 1.0, forward
        P/E 18.0, peer P/E 22.0, sector-ETF return 14.5, implied volatility
        25.0 ...). A dated request whose price history came up empty also used
        to fall through to the live branch and take TODAY's yfinance numbers
        for a historical date; it now stays point-in-time and simply has no
        price.
        """
        # The listing is stated, never inferred: SYMBOL:MIC (src/dal/listings.py).
        lst = parse_listing(listing)
        t_code = lst.yahoo_symbol
        cache_key = f"market_{lst.id}_{as_of_date or 'latest'}"
        if self.use_cache and cache_key in self._cache:
            return self._cache[cache_key]

        # 0. In-process record cache (GLOBAL_SQLITE_CACHE is process-local).
        cached_dict = GLOBAL_SQLITE_CACHE.get_market_info(t_code, as_of_date)
        if cached_dict:
            try:
                market_data = TickerMarketData(**cached_dict)
                if self.use_cache:
                    self._cache[cache_key] = market_data
                return market_data
            except Exception:
                pass

        try:
            market_data = self._build_market_record(lst, as_of_date)
        except Exception as exc:
            # Logged, not swallowed: a broad handler here once hid an
            # UnboundLocalError behind a plausible fallback record for every
            # live call. The record returned instead carries no market numbers.
            logger.warning("fetch_market_data(%s, %s) failed; returning an unresolved record: %r",
                           t_code, as_of_date, exc)
            market_data = self._unresolved_market_record(lst, as_of_date)

        # Outside the handler above, which would turn it into an unresolved
        # record: a dated record carrying a today-only value is a programming
        # error (fundamentals_history.assert_no_today_only).
        assert_no_today_only(as_of_date, market=market_data)
        self.raw_payloads["raw_yfinance_market_payload"] = market_data.model_dump()
        # Never memoise a record in which nothing real resolved -- no identity
        # and no price -- so a transient yfinance failure is retried on the next
        # call instead of pinning an empty record for the rest of the process
        # (the backtest calls this repeatedly across many periods). Same
        # never-cache-a-failure discipline as macro_regime.fetch_fred_full_series.
        if (market_data.sector_industry_provenance != "UNAVAILABLE"
                or market_data.market_data_provenance != "UNAVAILABLE"):
            GLOBAL_SQLITE_CACHE.store_market_info(t_code, as_of_date, market_data.model_dump())
        if self.use_cache:
            self._cache[cache_key] = market_data
        return market_data

    def _unresolved_market_record(self, lst: "Listing", as_of_date: Optional[str]) -> TickerMarketData:
        """The record for a ticker where the market fetch itself raised.

        Carries only what does not depend on that fetch: the listing (symbol,
        exchange, country and trading currency, all stated) and that country's real
        point-in-time debt-to-GDP. Every market field stays at its default with
        UNAVAILABLE provenance.
        """
        t_code = lst.yahoo_symbol
        listing_country = lst.country
        debt_to_gdp_val = None
        if listing_country:
            try:
                debt_to_gdp_val = _recent_world_bank_value(
                    macro_regime.WORLD_BANK_INDICATOR_IDS["debt_to_gdp"], listing_country,
                    as_of_date or datetime.now().strftime("%Y-%m-%d"))
            except Exception as exc:
                logger.warning("debt-to-GDP lookup failed for %s: %r", listing_country, exc)
        return TickerMarketData(
            ticker=t_code,
            listing_id=lst.id, mic=lst.mic, trading_currency=lst.currency,
            listing_country=listing_country,
            debt_to_gdp_pct=debt_to_gdp_val,
            debt_to_gdp_provenance="REAL" if debt_to_gdp_val is not None else "UNAVAILABLE",
        )

    def _build_market_record(self, lst: "Listing", as_of_date: Optional[str]) -> TickerMarketData:
        """One construction path for both modes.

        Point-in-time (as_of_date given): price history, SEC XBRL supplement,
        peer medians, sector-ETF regressions, all bounded by as_of_date.

        Live (as_of_date None): the same computations at today's date, then the
        fields only a live quote can supply are taken from yfinance `.info`
        (current price, market cap, forward-P/E consensus, short interest ...)
        -- each only when yfinance actually returns it.

        `fields` collects measured values only; anything absent stays None on
        the model, and the provenance next to it says UNAVAILABLE.
        """
        from . import fundamentals_history as fh

        t_code = lst.yahoo_symbol
        live = as_of_date is None
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        unavailable = fh.PROVENANCE_UNAVAILABLE
        fields: Dict[str, Any] = {}

        # --- Identity ----------------------------------------------------
        # yfinance's CURRENT profile. Sector/industry change slowly, so today's
        # classification stands in for the as-of one; the provenance says where
        # it came from. A name without a sector does not count as a resolved
        # sector. None for anything yfinance did not return (these used to fall
        # back to the ticker string and a "General" sector/industry sentinel).
        info = _fetch_yfinance_info_with_retry(t_code) or {}
        company_name = info.get("longName") or info.get("shortName") or None
        website = info.get("website") or None
        sector = info.get("sector") or None
        industry = info.get("industry") or None
        # Not where the listing's symbol has changed since the date and SEC does
        # not cover it (2026-11-25): the profile then describes the company it
        # became, and nothing dated says what it was (src/dal/dated_identity.py).
        # Withheld here, before the sector fund, its betas and the commodity are
        # chosen from it.
        from .dated_identity import industry_on_date
        if as_of_date and not lst.sec_symbol and not industry_on_date(lst, as_of_date)[0]:
            sector = industry = None
        sector_industry_prov = PROVENANCE_YAHOO_PROFILE_TODAY if sector else "UNAVAILABLE"
        if info:
            self.raw_payloads[f"raw_yfinance_info_{t_code}"] = info

        # --- Price record ------------------------------------------------
        # Only a price in the listing's own currency: every ratio below sets it
        # against statement amounts converted into that currency.
        price_in_currency = _price_in_listing_currency(lst, info)  # already fetched; {} when it failed
        window = _fresh_price_history(t_code, asof) if price_in_currency else None
        price: Optional[float] = None
        price_prov = unavailable
        if window is not None:
            price = float(window["Close"].iloc[-1])
            tail = window.iloc[-252:]
            fields["current_price"] = round(price, 2)
            fields["fifty_two_week_high"] = round(float(tail["High"].max()), 2)
            fields["fifty_two_week_low"] = round(float(tail["Low"].min()), 2)
            price_prov = "YAHOO_PRICE_HISTORY"
            if not live:
                # Which share basis the price is on (models.TickerMarketData.
                # price_basis_date): the splits after the date, up to the day
                # the history is adjusted to.
                basis_day = fh.price_basis_date(t_code, asof)
                split_hist = fh._split_history_or_none(t_code)
                fields["price_basis_date"] = basis_day
                if split_hist is not None:
                    fields["price_splits_after_date"] = [(d, r) for d, r in split_hist if asof < d <= basis_day]
                    fields["price_split_factor_after_date"] = fh._split_factor(split_hist, asof, basis_day)

        try:
            supplement = fh.fetch_point_in_time_market_supplement(t_code, asof, lst.currency, lst.country)
        except Exception as exc:
            # Degrade the filing-derived fields only; identity and price above
            # are real and stay.
            logger.warning("market supplement failed for %s at %s: %r", t_code, asof, exc)
            supplement = {}

        # --- Shares and market cap ---------------------------------------
        shares_out, shares_prov = _gate_share_count(
            t_code, asof, live,
            supplement.get("shares_outstanding"), supplement.get("shares_outstanding_provenance"))
        mcap: Optional[float] = None
        mcap_prov = unavailable
        if shares_out is not None:
            fields["shares_outstanding"] = shares_out
        if price is not None and shares_out is not None:
            mcap = price * shares_out
            mcap_prov = shares_prov

        # --- Beta, own-history multiples, dividend -----------------------
        beta_val = supplement.get("beta")
        beta_prov = supplement.get("beta_provenance", "OLS_VS_SPY_DAILY") if beta_val is not None else unavailable
        if beta_val is not None:
            fields["beta"] = beta_val
        if supplement.get("beta_basis"):
            fields["beta_basis"] = supplement["beta_basis"]
        if supplement.get("historical_5y_median_pe") is not None:
            fields["historical_5y_median_pe"] = supplement["historical_5y_median_pe"]
        if supplement.get("historical_5y_median_pb") is not None:
            fields["historical_5y_median_pb"] = supplement["historical_5y_median_pb"]
        div_yield = supplement.get("dividend_yield")
        # Fix-Design Phase 4, Item 5: a genuine FRACTION (0.05 == 5%) when
        # compute_trailing_dividend_yield_series found real filed dividends.
        div_yield_prov = "REAL_SEC_XBRL_TRAILING_FRACTION" if div_yield is not None else "UNAVAILABLE"

        # Trailing P/E as of this date: price / TTM EPS from the same series
        # historical_5y_median_pe is built from.
        # Both need a fresh price: with no close near as_of_date, the latest
        # series point could be months old.
        trailing_pe_val = None
        pe_series = supplement.get("trailing_pe_series") or {}
        if pe_series and window is not None:
            pe_dates = sorted(d for d in pe_series if d <= asof)
            if pe_dates and (datetime.strptime(asof, "%Y-%m-%d")
                             - datetime.strptime(pe_dates[-1], "%Y-%m-%d")).days <= _MAX_PRICE_STALENESS_DAYS:
                trailing_pe_val = pe_series[pe_dates[-1]]
        # No point-in-time analyst-consensus P/E exists in any free source, so
        # the trailing P/E stands in, labelled as a proxy
        # (open_forward_growth_peg_point_in_time_gap.md).
        forward_pe_val = trailing_pe_val
        forward_pe_prov = "TRAILING_PROXY_NOT_FORWARD_CONSENSUS" if forward_pe_val is not None else "UNAVAILABLE"

        # --- Sector context ----------------------------------------------
        sec_etf, etf_scope = resolve_comparison_etf(sector, industry, lst, asof)
        peer_medians = _real_peer_medians(sector, asof, industry=industry, exclude_ticker=t_code)
        for key, field_name in (("pe", "peer_median_pe"), ("pb", "peer_median_pb"),
                                ("ev_ebitda", "peer_median_ev_ebitda"), ("ps", "peer_median_ps")):
            if peer_medians.get(key) is not None:
                fields[field_name] = peer_medians[key]
        fields["peer_group_basis"] = peer_medians.get("pe_basis") or ""
        fields["industry_ps_history"] = peer_medians.get("ps_history") or {}
        fields["industry_ps_history_provenance"] = peer_medians.get("ps_history_provenance", unavailable)

        # Real point-in-time SEC Form 4 insider activity; the 0.0 defaults are
        # paired with an UNAVAILABLE provenance when there is none.
        fields["insider_buying_3m_usd"] = supplement.get("insider_buying_3m_usd")
        fields["insider_selling_3m_usd"] = supplement.get("insider_selling_3m_usd")
        insider_activity_prov = supplement.get("insider_activity_provenance", unavailable)
        # An empty list with an UNAVAILABLE provenance means "not fetched".
        fields["insider_transactions"] = supplement.get("insider_transactions") or []

        # Factor 9: the listing's country (from the stated exchange) + that
        # country's real point-in-time World Bank debt-to-GDP.
        listing_country = lst.country
        debt_to_gdp_val = _recent_world_bank_value(
            macro_regime.WORLD_BANK_INDICATOR_IDS["debt_to_gdp"], listing_country, asof)
        debt_to_gdp_prov = "REAL" if debt_to_gdp_val is not None else "UNAVAILABLE"

        # Factor 6's `Politik` category is resolved for an analysis only
        # (DataFetcher.with_policy_exposure): it reads the company's annual
        # report, which the screener and the backtest's re-checks, run over
        # hundreds of companies, are kept from.

        # Factor 3: real sector-ETF and SPY trailing returns over the same window.
        # With no resolved (or no mapped) sector there is no sector ETF, so the
        # sector legs stay UNAVAILABLE; resolve_sector_etf used to hand back the
        # broad market here and its return went out as the sector's.
        # Factor 4: five real betas/correlations of the sector ETF against FRED
        # macro series (see compute_five_sector_macro_betas).
        sector_resolved = sector_industry_prov != "UNAVAILABLE" and sec_etf is not None
        fields.update(_comparison_fund_measures(sec_etf if sector_resolved else None, asof))
        spy_ret_val, spy_ret_prov = _real_sector_etf_1y_return("SPY", asof)
        if spy_ret_val is not None:
            fields["spy_1y_return"] = spy_ret_val

        # --- Multiples that need the market cap ---------------------------
        fields["price_to_book"] = supplement.get("price_to_book") if window is not None else None
        hist_median_pb_prov = supplement.get("historical_5y_median_pb_provenance", unavailable)
        real_revenue = supplement.get("total_revenue")
        real_debt = supplement.get("total_debt")
        real_cash = supplement.get("cash_and_equivalents")
        fund_prov = supplement.get("fundamentals_provenance", unavailable)

        ps_val = round(mcap / real_revenue, 2) if (mcap is not None and real_revenue and real_revenue > 0) else None
        ps_prov = fund_prov if ps_val is not None else unavailable

        # EV only from a real market cap and a real balance sheet. It used to
        # be market_cap * 1.15 when debt or cash was missing.
        ev_val: Optional[float] = None
        ev_prov = unavailable
        if mcap is not None and real_debt is not None and real_cash is not None:
            ev_val = mcap + real_debt - real_cash
            ev_prov = fund_prov
        real_ebitda = supplement.get("ebitda_ttm")
        ev_to_ebitda_val = round(ev_val / real_ebitda, 2) if (ev_val is not None and real_ebitda and real_ebitda > 0) else None

        # --- Commodity spot ----------------------------------------------
        # Resolved from a real point-in-time FRED series keyed by the company's
        # real industry. Cash cost and incentive price have no machine-readable
        # source anywhere in this codebase and stay None/UNAVAILABLE.
        commodity_nm = _INDUSTRY_TO_COMMODITY.get(industry) if (sector_industry_prov != "UNAVAILABLE" and industry) else None
        spot_val, spot_prov = macro_regime.fetch_point_in_time_commodity_spot(commodity_nm, asof)

        # --- Live overlay -------------------------------------------------
        # Only on the live path, and only fields yfinance actually returned.
        if live and info and price_in_currency:
            q_price = info.get("currentPrice") or info.get("regularMarketPrice")
            if q_price and float(q_price) > 0:
                price = float(q_price)
                price_prov = PROVENANCE_TODAY_ONLY_QUOTE
                fields["current_price"] = round(price, 2)
                if info.get("fiftyTwoWeekHigh"):
                    fields["fifty_two_week_high"] = float(info["fiftyTwoWeekHigh"])
                if info.get("fiftyTwoWeekLow"):
                    fields["fifty_two_week_low"] = float(info["fiftyTwoWeekLow"])
            if info.get("sharesOutstanding"):
                fields["shares_outstanding"] = float(info["sharesOutstanding"])
                shares_prov = PROVENANCE_TODAY_ONLY_QUOTE
            if info.get("marketCap"):
                mcap = float(info["marketCap"])
                mcap_prov = PROVENANCE_TODAY_ONLY_QUOTE
            if info.get("enterpriseValue") is not None:
                ev_val = float(info["enterpriseValue"])
                ev_prov = PROVENANCE_TODAY_ONLY_QUOTE
            elif mcap_prov == PROVENANCE_TODAY_ONLY_QUOTE:
                # Live market cap over the latest filed balance sheet; never
                # over a debt or cash figure nobody measured.
                if real_debt is not None and real_cash is not None:
                    ev_val = mcap + real_debt - real_cash
                    ev_prov = fund_prov
                else:
                    ev_val, ev_prov = None, unavailable
            if info.get("trailingPE") is not None:
                trailing_pe_val = info["trailingPE"]
            if info.get("forwardPE") is not None:
                # yfinance's current analyst consensus -- a real forward P/E,
                # which only exists for today.
                forward_pe_val = info["forwardPE"]
                forward_pe_prov = PROVENANCE_TODAY_ONLY_FORWARD_CONSENSUS
            if info.get("priceToBook") is not None:
                fields["price_to_book"] = info["priceToBook"]
            if info.get("priceToSalesTrailing12Months") is not None:
                ps_val = info["priceToSalesTrailing12Months"]
                ps_prov = PROVENANCE_TODAY_ONLY_QUOTE
            if info.get("enterpriseToEbitda") is not None:
                ev_to_ebitda_val = info["enterpriseToEbitda"]
            if info.get("beta") is not None:
                fields["beta"] = float(info["beta"])
                beta_prov = PROVENANCE_TODAY_ONLY_QUOTE
            if info.get("pegRatio") is not None:
                fields["peg_ratio"] = info["pegRatio"]
            if info.get("shortPercentOfFloat") is not None:
                fields["short_percent_of_float"] = info["shortPercentOfFloat"]
            if info.get("heldPercentInstitutions") is not None:
                fields["institutional_ownership_pct"] = info["heldPercentInstitutions"]
            if div_yield is None and price is not None:
                div_yield, div_yield_prov = _real_live_dividend_yield_fraction(info, price)
            # The fields above with no provenance of their own are governed by
            # market_data_provenance, and every one is today's: say so even when
            # the quote carried no price and the close came from history.
            if any(info.get(k) is not None for k in ("trailingPE", "priceToBook", "enterpriseToEbitda",
                                                      "pegRatio", "shortPercentOfFloat",
                                                      "heldPercentInstitutions")):
                price_prov = PROVENANCE_TODAY_ONLY_QUOTE

        if mcap is not None:
            fields["market_cap"] = mcap
        if ev_val is not None:
            fields["enterprise_value"] = ev_val

        return TickerMarketData(
            ticker=t_code,
            listing_id=lst.id, mic=lst.mic, trading_currency=lst.currency,
            company_name=company_name,
            website=website,
            sector=sector,
            industry=industry,
            sector_industry_provenance=sector_industry_prov,
            market_data_provenance=price_prov,
            market_cap_provenance=mcap_prov,
            shares_outstanding_provenance=shares_prov,
            enterprise_value_provenance=ev_prov,
            beta_provenance=beta_prov,
            trailing_pe=trailing_pe_val,
            forward_pe=forward_pe_val,
            forward_pe_provenance=forward_pe_prov,
            price_to_sales=ps_val,
            price_to_sales_provenance=ps_prov,
            ev_to_ebitda=ev_to_ebitda_val,
            dividend_yield=div_yield,
            dividend_yield_provenance=div_yield_prov,
            order_backlog_usd=supplement.get("order_backlog"),
            order_backlog_period_end=supplement.get("order_backlog_period_end"),
            order_backlog_provenance=supplement.get("order_backlog_provenance", unavailable),
            insider_activity_provenance=insider_activity_prov,
            sector_etf_ticker=sec_etf,
            sector_etf_scope=etf_scope,
            spy_1y_return_provenance=spy_ret_prov,
            peer_median_pe_provenance=peer_medians["pe_provenance"],
            peer_median_pb_provenance=peer_medians["pb_provenance"],
            peer_median_ev_ebitda_provenance=peer_medians["ev_ebitda_provenance"],
            peer_median_ps_provenance=peer_medians["ps_provenance"],
            historical_5y_median_pb_provenance=hist_median_pb_prov,
            historical_5y_median_ps=supplement.get("historical_5y_median_ps"),
            historical_5y_median_ps_provenance=supplement.get("historical_5y_median_ps_provenance", unavailable),
            historical_5y_median_ev_ebitda=supplement.get("historical_5y_median_ev_ebitda"),
            historical_5y_median_ev_ebitda_provenance=supplement.get("historical_5y_median_ev_ebitda_provenance", unavailable),
            valuation_history_provenance=supplement.get("valuation_history_provenance", unavailable),
            listing_country=listing_country,
            debt_to_gdp_pct=debt_to_gdp_val,
            debt_to_gdp_provenance=debt_to_gdp_prov,
            commodity_name=commodity_nm,
            commodity_spot_price=spot_val,
            commodity_spot_price_provenance=spot_prov,
            **fields,
        )

    def fetch_technical_momentum(
        self, listing: "Listing | str", as_of_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Moving averages (SMA50, SMA200), 20-day rate of change and a technical
        trend state, as of a historical date (or today).

        Returns only what the real price history supports. A key is absent when
        its value could not be computed, and "technical_momentum_provenance"
        says whether any of it is real. This used to return current_price =
        sma_50 = sma_200 = 100.0 and a NEUTRAL trend when history was missing,
        substitute SMA50 for SMA200 on short histories, and average whatever
        bars existed as an "SMA50" -- numbers that describe no real price.
        """
        lst = parse_listing(listing)
        t_code = lst.yahoo_symbol
        cache_key = f"tech_momentum_{lst.id}_{as_of_date or 'latest'}"
        if self.use_cache and cache_key in self._cache:
            return self._cache[cache_key]

        res: Dict[str, Any] = {
            "technical_trend_state": "UNAVAILABLE",
            "technical_momentum_provenance": "UNAVAILABLE",
        }
        try:
            end_dt = as_of_date or datetime.now().strftime("%Y-%m-%d")
            window = _fresh_price_history(t_code, end_dt)
            closes = window["Close"] if window is not None else None

            if closes is not None and len(closes) >= 21:
                cur_p = float(closes.iloc[-1])
                p_prev20 = float(closes.iloc[-20])
                res["current_price"] = round(cur_p, 2)
                res["technical_momentum_provenance"] = "YAHOO_PRICE_HISTORY"
                roc_20 = float((cur_p - p_prev20) / p_prev20 * 100.0) if p_prev20 > 0 else None
                if roc_20 is not None:
                    res["momentum_roc_20_pct"] = round(roc_20, 2)
                sma_50 = float(closes.iloc[-50:].mean()) if len(closes) >= 50 else None
                sma_200 = float(closes.iloc[-200:].mean()) if len(closes) >= 200 else None
                if sma_50 is not None:
                    res["sma_50"] = round(sma_50, 2)
                    res["dist_to_sma50_pct"] = round(((cur_p - sma_50) / sma_50) * 100.0, 2) if sma_50 > 0 else None
                if sma_200 is not None:
                    res["sma_200"] = round(sma_200, 2)

                # Classify only on the averages that exist. ENGINEERING
                # JUDGMENT thresholds (12%-over-SMA50 squeeze, 25%-under-SMA200
                # free fall), unchanged from the original classifier.
                if sma_50 is not None and roc_20 is not None:
                    if cur_p > (sma_50 * 1.12) and roc_20 > 12.0:
                        trend_state = "SQUEEZE_RISK"  # Vertical parabolic squeeze
                    elif cur_p < sma_50 and roc_20 < 0.0:
                        trend_state = "BEARISH_BREAKDOWN"  # Downward trend breakdown
                    elif sma_200 is not None and cur_p < (sma_200 * 0.75) and roc_20 < -20.0:
                        trend_state = "FALLING_KNIFE"  # Free fall
                    elif cur_p > sma_50 and roc_20 > 0.0:
                        trend_state = "BULLISH_TREND"
                    else:
                        trend_state = "NEUTRAL"
                    res["technical_trend_state"] = trend_state
        except Exception as exc:
            logger.debug("technical momentum failed for %s at %s: %s", t_code, as_of_date, exc)

        res = {k: v for k, v in res.items() if v is not None}
        if self.use_cache:
            self._cache[cache_key] = res
        return res

    def with_home_country(self, macro: MacroEconomicData, market: TickerMarketData,
                          as_of_date: Optional[str]) -> MacroEconomicData:
        """The macro snapshot with the issuer's home country, and Factor 1, 8 and 9's
        readings of it where it differs from the listing's (HOMM_HOME_COUNTRY, on
        by default; user decision 2026-11-14). The home country is the business
        address on the issuer's own latest SEC filing by the date
        (src/dal/home_country.py); an issuer filing nothing with SEC has none here.
        With HOMM_US_AS_GLOBAL=1 (2026-11-25, off until measured) also Factor 1 and
        8's readings of the US economy, as the global reference, for a listing whose
        country and issuer's home country are both outside the US."""
        if not as_of_date:
            return macro
        listing = (market.listing_country or "").upper()
        update: Dict[str, Any] = {}
        home: Optional[str] = None
        if macro_regime.home_country_enabled():
            from .home_country import home_country_at
            home, basis = home_country_at(market.ticker, as_of_date)
            update.update({"home_country": home, "home_country_basis": basis})
            if home and home != listing:
                update["home_country_facts"] = macro_regime.home_country_facts(as_of_date, home, listing, basis)
        # The US economy as the global reference for a listing outside it
        # (HOMM_US_AS_GLOBAL, 2026-11-25, off until measured): Factors 1 and 8.
        if macro_regime.us_as_global_enabled():
            update["global_reference_facts"] = macro_regime.global_reference_facts(as_of_date, listing, home)
        return macro.model_copy(update=update) if update else macro

    def fetch_macro_data(self, as_of_date: Optional[str] = None,
                         *, country: Optional[str]) -> MacroEconomicData:
        """
        Fetch macroeconomic environment indicators from real FRED series, VIX,
        Yale/Shiller CAPE, and World Bank -- real point-in-time data, not the
        old hardcoded year-substring buckets (every date containing "2021" or
        "2022" used to get an identical vix_index=22.0/cpi=7.0/etc. regardless
        of the actual date). See `src/dal/macro_regime.py` for the real
        per-field sourcing and honest per-field degradation.

        `country` is the ISO-2 economy the snapshot describes, and is required
        (it used to default to "US"): callers scoring a company pass its
        listing country. country=None means the economy is unknown: every
        field is then None/UNAVAILABLE.
        """
        # Keyed by country too: a German company and a US company analysed on the
        # same date get different macro snapshots, and sharing one cache entry
        # would hand whichever ran first to both.
        macro_country = country.upper() if country else None
        cache_key = f"macro_{as_of_date or 'latest'}_{macro_country or 'UNKNOWN_COUNTRY'}"
        if self.use_cache and cache_key in self._cache:
            return self._cache[cache_key]

        # Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild --
        # RULE-6 FINDING, fixed inline: `population_growth_rate` used to come
        # from a since-deleted `fetch_world_bank_population_growth("US")`, which
        # took no as_of_date and always returned the single latest World Bank
        # print -- a real look-ahead-bias bug (a 2018 backtest point got
        # 2026's live population-growth figure) with no companion provenance
        # flag to signal a fetch failure. Now resolved point-in-time via the
        # same real World-Bank-series-with-history machinery added for F2's
        # other three demand-driver fields (src/dal/macro_regime.py). Falls
        # back to today's real date (a genuine "latest real observation",
        # not a fabricated one) only when the caller supplies no as_of_date.
        # The series is the snapshot country's own (it was always the US's,
        # whatever economy the company is in).
        pop_growth_asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        pop_growth_val = None
        if macro_country:
            try:
                pop_growth_val = _recent_world_bank_value(
                    macro_regime.WORLD_BANK_INDICATOR_IDS["population_growth"], macro_country, pop_growth_asof)
            except Exception as e:
                logging.getLogger(__name__).warning(f"Real point-in-time population growth fetch failed for {macro_country} {pop_growth_asof}: {e}")

        # Government spending as a share of GDP: the listing country's real
        # World Bank GC.XPN.TOTL.GD.ZS print whose year had ended by the
        # analysis date. It used to be the single latest US print whatever the
        # date or the company's country, and a literal 38.5 when the request
        # failed.
        gov_exp_val = None
        if macro_country:
            try:
                gov_exp_val = _recent_world_bank_value("GC.XPN.TOTL.GD.ZS", macro_country, pop_growth_asof)
            except Exception as e:
                logging.getLogger(__name__).warning(f"Real point-in-time government expenditure fetch failed for {macro_country} {pop_growth_asof}: {e}")

        real_fields: Dict[str, Any] = {}
        degraded_fields = []
        # A live request (no as_of_date) goes through the same point-in-time
        # snapshot at today's date. It used to skip the snapshot entirely, so
        # every live macro field was its schema default (GDP 2.0, fed funds
        # 5.25, VIX 18.5, CAPE 32.0 ...) presented as the current environment.
        if macro_country:
            try:
                real_fields = macro_regime.build_real_macro_snapshot(pop_growth_asof, macro_country)
            except Exception as e:
                logging.getLogger(__name__).warning(f"Real macro snapshot failed for {pop_growth_asof}: {e}")
                real_fields = {}
        else:
            logging.getLogger(__name__).warning("fetch_macro_data: no country given; every macro field is UNAVAILABLE")

        # Measured snapshot values only. A field the snapshot could not fill is
        # left out, so the model keeps its schema placeholder and the field's
        # provenance says UNAVAILABLE; it is never copied in as if measured.
        measured: Dict[str, Any] = {}
        for _name in ("gdp_growth_rate", "fed_funds_rate", "cpi_inflation_rate", "yield_spread_10y_2y",
                      "m2_money_supply_yoy", "vix_index", "shiller_cape_pe", "commodity_index_yoy",
                      "recession_probability"):
            if real_fields.get(_name) is None:
                degraded_fields.append(_name)
            else:
                measured[_name] = real_fields[_name]
        # The S&P 500's trailing P/E (macro_regime.get_point_in_time_sp500_
        # trailing_pe), with the provenance and basis the snapshot gives it.
        sp500_pe_prov_val = real_fields.get("sp500_pe_ratio_provenance") or "UNAVAILABLE"
        if sp500_pe_prov_val != "UNAVAILABLE" and real_fields.get("sp500_pe_ratio") is not None:
            measured["sp500_pe_ratio"] = real_fields["sp500_pe_ratio"]
            measured["sp500_pe_basis"] = real_fields.get("sp500_pe_basis")
        else:
            sp500_pe_prov_val = "UNAVAILABLE"
            degraded_fields.append("sp500_pe_ratio")
        if real_fields.get("credit_cycle_provenance"):
            measured["credit_cycle_provenance"] = real_fields["credit_cycle_provenance"]
        if real_fields.get("credit_cycle_fact"):
            measured["credit_cycle_fact"] = real_fields["credit_cycle_fact"]
        if real_fields.get("fiscal_deficit_provenance"):
            measured["fiscal_deficit_provenance"] = real_fields["fiscal_deficit_provenance"]
        if real_fields.get("fiscal_deficit_fact"):
            measured["fiscal_deficit_fact"] = real_fields["fiscal_deficit_fact"]
        for fact in ("corporate_profit", "central_bank_projections", "government_finance", "leading_indicators",
                     "market_drawdown_history"):
            if real_fields.get(f"{fact}_provenance"):
                measured[f"{fact}_provenance"] = real_fields[f"{fact}_provenance"]
            if real_fields.get(f"{fact}_fact"):
                measured[f"{fact}_fact"] = real_fields[f"{fact}_fact"]
        if pop_growth_val is not None:
            measured["population_growth_rate"] = pop_growth_val
        if gov_exp_val is not None:
            measured["gov_expenditure_pct_gdp"] = gov_exp_val
        else:
            degraded_fields.append("gov_expenditure_pct_gdp")
        cape_prov_val = (real_fields.get("cape_provenance") or "UNAVAILABLE") if "shiller_cape_pe" in measured else "UNAVAILABLE"

        # Fix-Design Phase 3, Factor 1 rebuild: regime + the two new FRED
        # series each get an explicit companion provenance flag (the
        # established pattern -- see peer_median_pe_provenance etc. in
        # models.py) rather than a schema placeholder,
        # since Factor 1 must be able to tell "real REGIME/series" apart
        # from "genuinely unavailable" without inspecting raw_payloads.
        regime_val = real_fields.get("regime")
        biz_inv_val = real_fields.get("business_inventory_yoy")
        sentiment_val = real_fields.get("consumer_sentiment_index")
        if regime_val is None:
            degraded_fields.append("regime")
        if biz_inv_val is None:
            degraded_fields.append("business_inventory_yoy")
        if sentiment_val is None:
            degraded_fields.append("consumer_sentiment_index")


        # Fix-Design Phase 3, Factor 2 rebuild: real sector demand-driver
        # series, same explicit-provenance treatment as Factor 1's fields
        # above, since Factor 2 must be able to tell "real series" apart from
        # "genuinely unavailable" per-driver, not just get a neutral guess.
        # `pop_growth_val` was already resolved point-in-time above rather than
        # through `real_fields`.
        elderly_growth_val = real_fields.get("elderly_population_growth_yoy")
        internet_pen_val = real_fields.get("internet_penetration_yoy_pp")
        defense_spend_val = real_fields.get("defense_spending_yoy")
        if pop_growth_val is None:
            degraded_fields.append("population_growth_rate")
        if elderly_growth_val is None:
            degraded_fields.append("elderly_population_growth_yoy")
        if internet_pen_val is None:
            degraded_fields.append("internet_penetration_yoy_pp")
        if defense_spend_val is None:
            degraded_fields.append("defense_spending_yoy")

        # Fix-Design Phase 3, Factor 5 (Key Bandranges & Mean Reversion)
        # rebuild -- real, market-wide valuation-composite inputs + their
        # real z-scores (see src/dal/macro_regime.py's Factor 5 comment
        # block for the full course citation and real-data sourcing detail).
        # Same explicit-provenance treatment as Factor 1/2's fields above.
        cape_zscore_val = real_fields.get("shiller_cape_zscore")
        # RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding): the
        # z-score's provenance must mirror the underlying raw value's own
        # real provenance (REAL vs STALE_CARRIED_FORWARD vs UNAVAILABLE),
        # sourced from macro_regime.build_real_macro_snapshot -- NOT
        # inferred independently from "is the z-score non-None". The prior
        # version always reported "REAL" whenever a z-score was computable,
        # which silently mislabeled multi-year-stale CAPE/Buffett-Ratio
        # prints as fresh for any current-dated pipeline run.
        cape_zscore_prov_val = real_fields.get("shiller_cape_zscore_provenance") or "UNAVAILABLE"
        fed_funds_zscore_val = real_fields.get("fed_funds_zscore")
        # RULE-1/RULE-4 FIX (Fix-Design Phase 3, Factor 5 reviewer finding,
        # round 2): fed_funds_zscore/q_ratio/q_ratio_zscore now carry their
        # own real staleness-aware provenance from macro_regime.py (mirrors
        # cape_zscore_prov_val/buffett_ratio_prov_val above), instead of
        # being inferred purely from "is the value non-None" below -- the
        # exact bug class this round's own CAPE/Buffett-Ratio fix closed,
        # left open here in round 1 (undisclosed reviewer finding).
        fed_funds_zscore_prov_val = real_fields.get("fed_funds_zscore_provenance") or "UNAVAILABLE"
        q_ratio_val = real_fields.get("q_ratio")
        q_ratio_prov_val = real_fields.get("q_ratio_provenance") or "UNAVAILABLE"
        q_ratio_zscore_val = real_fields.get("q_ratio_zscore")
        q_ratio_zscore_prov_val = real_fields.get("q_ratio_zscore_provenance") or "UNAVAILABLE"
        buffett_ratio_val = real_fields.get("buffett_ratio_pct")
        buffett_ratio_prov_val = real_fields.get("buffett_ratio_provenance") or "UNAVAILABLE"
        buffett_ratio_zscore_val = real_fields.get("buffett_ratio_zscore")
        buffett_ratio_zscore_prov_val = real_fields.get("buffett_ratio_zscore_provenance") or "UNAVAILABLE"
        div_yield_val = real_fields.get("sp500_dividend_yield_pct")
        div_yield_z_val = real_fields.get("sp500_dividend_yield_zscore")
        div_yield_z_prov_val = real_fields.get("sp500_dividend_yield_zscore_provenance") or "UNAVAILABLE"
        if cape_zscore_val is None:
            degraded_fields.append("shiller_cape_zscore")
        if fed_funds_zscore_val is None:
            degraded_fields.append("fed_funds_zscore")
        if q_ratio_val is None:
            degraded_fields.append("q_ratio")
        if buffett_ratio_val is None:
            degraded_fields.append("buffett_ratio_pct")

        # Fix-Design Phase 3, Factor 8 (Global Cost Trends) rebuild -- real
        # labour/financing cost-trend series + the pre-existing
        # commodity_index_yoy field's first-ever companion provenance flag
        # (see MacroEconomicData.commodity_index_yoy_provenance's own
        # docstring for why this field needed one only now). The provenance
        # reflects whether the real FRED PPIACO fetch actually succeeded
        # (degraded_fields already records it above when it did not).
        eci_yoy_val = real_fields.get("eci_yoy")
        fed_funds_change_yoy_val = real_fields.get("fed_funds_change_yoy")
        if eci_yoy_val is None:
            degraded_fields.append("eci_yoy")
        if fed_funds_change_yoy_val is None:
            degraded_fields.append("fed_funds_change_yoy")

        # Fix-Design Phase 3, Factor 10 (Ideology & Leadership / ESG)
        # rebuild -- real carbon-price and green-subsidy-proxy YoY trend
        # series (see src/dal/macro_regime.py's Factor 10 comment block for
        # the full real-data citation and honest-proxy disclosures).
        # carbon_price_yoy_pct carries its own real provenance (REAL vs
        # UNAVAILABLE, mirroring shiller_cape_zscore_provenance's own
        # pattern above -- KRBN's real live-fetch can genuinely fail or lack
        # a real observation before as_of_date); green_subsidy_proxy_yoy has
        # no separately-sourced raw-value provenance leg (same as eci_yoy/
        # fed_funds_change_yoy above), so provenance is set directly from
        # "is this non-None".
        carbon_price_yoy_val = real_fields.get("carbon_price_yoy_pct")
        carbon_price_prov_val = real_fields.get("carbon_price_provenance") or "UNAVAILABLE"
        green_subsidy_proxy_yoy_val = real_fields.get("green_subsidy_proxy_yoy")
        if carbon_price_yoy_val is None:
            degraded_fields.append("carbon_price_yoy_pct")
        if green_subsidy_proxy_yoy_val is None:
            degraded_fields.append("green_subsidy_proxy_yoy")

        def _real(name: str) -> str:
            return "REAL" if name in measured else "UNAVAILABLE"

        macro = MacroEconomicData(
            **measured,
            gdp_growth_rate_provenance=_real("gdp_growth_rate"),
            fed_funds_rate_provenance=_real("fed_funds_rate"),
            cpi_inflation_rate_provenance=_real("cpi_inflation_rate"),
            yield_spread_10y_2y_provenance=_real("yield_spread_10y_2y"),
            m2_money_supply_yoy_provenance=_real("m2_money_supply_yoy"),
            vix_index_provenance=_real("vix_index"),
            shiller_cape_pe_provenance=cape_prov_val,
            sp500_pe_ratio_provenance=sp500_pe_prov_val,
            fred_series_basis=real_fields.get("fred_series_basis") or {},
            population_growth_provenance=_real("population_growth_rate"),
            gov_expenditure_provenance=_real("gov_expenditure_pct_gdp"),
            commodity_index_yoy_provenance=_real("commodity_index_yoy"),
            recession_probability_provenance=_real("recession_probability"),
            eci_yoy=eci_yoy_val,
            eci_yoy_provenance="REAL" if eci_yoy_val is not None else "UNAVAILABLE",
            eci_series_id=real_fields.get("eci_series_id"),
            consumer_sentiment_series_id=real_fields.get("consumer_sentiment_series_id"),
            fed_funds_series_id=real_fields.get("fed_funds_series_id"),
            fed_funds_change_yoy=fed_funds_change_yoy_val,
            fed_funds_change_yoy_provenance="REAL" if fed_funds_change_yoy_val is not None else "UNAVAILABLE",
            regime=regime_val,
            regime_provenance="REAL" if regime_val else "UNAVAILABLE",
            regime_rationale=real_fields.get("regime_rationale"),
            business_inventory_yoy=biz_inv_val,
            business_inventory_provenance="REAL" if biz_inv_val is not None else "UNAVAILABLE",
            consumer_sentiment_index=sentiment_val,
            consumer_sentiment_provenance="REAL" if sentiment_val is not None else "UNAVAILABLE",
            elderly_population_growth_yoy=elderly_growth_val,
            elderly_population_growth_provenance="REAL" if elderly_growth_val is not None else "UNAVAILABLE",
            internet_penetration_yoy_pp=internet_pen_val,
            internet_penetration_provenance="REAL" if internet_pen_val is not None else "UNAVAILABLE",
            defense_spending_yoy=defense_spend_val,
            defense_spending_provenance="REAL" if defense_spend_val is not None else "UNAVAILABLE",
            shiller_cape_zscore=cape_zscore_val,
            shiller_cape_zscore_provenance=cape_zscore_prov_val,
            q_ratio=q_ratio_val,
            q_ratio_provenance=q_ratio_prov_val,
            q_ratio_zscore=q_ratio_zscore_val,
            q_ratio_zscore_provenance=q_ratio_zscore_prov_val,
            buffett_ratio_pct=buffett_ratio_val,
            buffett_ratio_provenance=buffett_ratio_prov_val,
            buffett_ratio_zscore=buffett_ratio_zscore_val,
            buffett_ratio_zscore_provenance=buffett_ratio_zscore_prov_val,
            sp500_dividend_yield_pct=div_yield_val,
            sp500_dividend_yield_zscore=div_yield_z_val,
            sp500_dividend_yield_zscore_provenance=div_yield_z_prov_val,
            fed_funds_zscore=fed_funds_zscore_val,
            fed_funds_zscore_provenance=fed_funds_zscore_prov_val,
            carbon_price_yoy_pct=carbon_price_yoy_val,
            carbon_price_provenance=carbon_price_prov_val,
            green_subsidy_proxy_yoy=green_subsidy_proxy_yoy_val,
            green_subsidy_proxy_provenance="REAL" if green_subsidy_proxy_yoy_val is not None else "UNAVAILABLE",
        )

        self.raw_payloads["raw_fred_macro_payload"] = macro.model_dump()
        self.raw_payloads["raw_macro_regime"] = {
            "as_of_date": as_of_date,
            "regime": real_fields.get("regime"),
            "regime_rationale": real_fields.get("regime_rationale"),
            "cape_provenance": real_fields.get("cape_provenance"),
            # Fields the snapshot could not fill. The numeric field keeps the
            # model's schema placeholder and its provenance says UNAVAILABLE.
            "degraded_to_static_default_fields": degraded_fields,
        }
        self.raw_payloads["raw_world_bank_demographics"] = {
            "population_growth_country": macro_country,
            "population_growth_rate_pct": pop_growth_val,
            "population_growth_provenance": "REAL" if pop_growth_val is not None else "UNAVAILABLE",
            "gov_expenditure_country": macro_country,
            "gov_expenditure_pct_gdp": gov_exp_val,
            "gov_expenditure_provenance": "REAL" if gov_exp_val is not None else "UNAVAILABLE",
            "indicator_source": "World Bank Open Data API (SP.POP.GROW & GC.XPN.TOTL.GD.ZS)",
        }
        # Fix-Design Phase 3, Factor 2 rebuild -- real sector demand-driver
        # sourcing, surfaced for audit/citation purposes alongside the macro
        # regime payload above.
        self.raw_payloads["raw_factor2_demand_drivers"] = {
            "as_of_date": pop_growth_asof,
            "elderly_population_growth_yoy_pct": elderly_growth_val,
            "elderly_population_growth_provenance": "REAL" if elderly_growth_val is not None else "UNAVAILABLE",
            "internet_penetration_yoy_pp": internet_pen_val,
            "internet_penetration_provenance": "REAL" if internet_pen_val is not None else "UNAVAILABLE",
            "defense_spending_yoy_pct": defense_spend_val,
            "defense_spending_provenance": "REAL" if defense_spend_val is not None else "UNAVAILABLE",
            "indicator_source": "World Bank Open Data API (SP.POP.65UP.TO, IT.NET.USER.ZS) + FRED (FDEFX)",
        }
        if self.use_cache:
            self._cache[cache_key] = macro
        return macro

    def with_discovered_peers(self, market: TickerMarketData, listing: "Listing | str",
                              as_of_date: Optional[str]) -> TickerMarketData:
        """The market record with its peer medians taken over the peers found
        at the date (src/dal/peer_discovery.py): the competitors the company's
        own filing names, then its industry. For an analysis: discovery reads
        the company's filing and its candidates' filed statements, which the
        screener and the backtest's re-checks, run over hundreds of companies,
        are kept from -- fetch_market_data keeps the hand-made lists. Returned
        unchanged when too few peers are found or the sector is unknown."""
        from .peer_discovery import discover
        lst = parse_listing(listing)
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        found = discover(lst.id, market.industry, market.sector, asof) if market.sector else None
        if found is None:
            return market
        medians = _real_peer_medians(market.sector, asof, industry=market.industry,
                                     exclude_ticker=lst.yahoo_symbol, listing=lst.id)
        update: Dict[str, Any] = {"peer_group_basis": medians.get("pe_basis") or ""}
        update["discovered_peer_listings"] = [p.listing for p in found.peers]
        margins, margins_provenance = _peer_operating_margins(
            lst.yahoo_symbol, [parse_listing(p.listing).yahoo_symbol for p in found.peers], asof)
        update["peer_operating_margins"] = margins
        update["peer_operating_margins_provenance"] = margins_provenance
        for key, field_name in (("pe", "peer_median_pe"), ("pb", "peer_median_pb"),
                                ("ev_ebitda", "peer_median_ev_ebitda"), ("ps", "peer_median_ps")):
            update[field_name] = medians.get(key)
            update[f"{field_name}_provenance"] = medians[f"{key}_provenance"]
        rows = [r for r in (medians.get("peer_rows") or [])
                if any(r.get(k) is not None for k in ("trailing_pe", "price_to_book", "price_to_sales", "ev_to_ebitda"))]
        update["peer_rows"] = rows
        update["peer_rows_provenance"] = "SEC_EDGAR_XBRL (peers found at the date)" if rows else "UNAVAILABLE"
        update["industry_ps_history"] = medians.get("ps_history") or {}
        update["industry_ps_history_provenance"] = medians.get("ps_history_provenance", "UNAVAILABLE")
        return market.model_copy(update=update)

    def with_policy_exposure(self, market: TickerMarketData, listing: "Listing | str",
                             as_of_date: Optional[str]) -> TickerMarketData:
        """The market record with Factor 6's `Politik` evidence: the rulemaking
        of the federal regulators the company's own annual report names, the
        federal government as a customer where its filing says it is a major
        one, US political control at the date, and -- for a paying agency with
        a long-run series -- its spending under each past president
        (src/dal/policy_momentum.py, src/dal/federal_exposure.py). For an
        analysis: it reads the company's filing, which fetch_market_data, run
        by the screener over hundreds of companies, does not."""
        lst = parse_listing(listing)
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        pm = policy_momentum.resolve_policy_momentum(lst.sec_symbol, lst.country, asof)
        fact, prov = policy_momentum.format_policy_fact(pm), pm["provenance"]
        if lst.country == "US":
            pc = policy_momentum.us_political_control(asof)
            fact = fact + " || " + policy_momentum.format_political_control(pc)
            if pc.get("provenance") == policy_momentum.PROV_CONTROL:
                prov = f"{prov}+POLITICAL_CONTROL"
            # What the paying agency's spending did under each past president --
            # the record that makes party control mean something.
            payer = ((pm.get("government") or {}).get("payer") or {})
            sba_fact = policy_momentum.format_spending_by_administration(
                policy_momentum.spending_by_administration(payer.get("toptier_code"), asof))
            if sba_fact:
                fact = f"{fact} || {sba_fact}"
                prov = f"{prov}+SPENDING_RECORD"
        update = {
            "policy_momentum_fact": fact,
            "policy_momentum_provenance": prov,
            "policy_rule_change_pct": pm.get("rule_change_pct"),
            "policy_agency_budget_yoy_pct": (pm.get("budget") or {}).get("yoy_pct"),
        }
        # A defence company's market is military budgets worldwide (2026-10-15):
        # the same industry test Factor 2's demand driver uses -- and, like it, off
        # under HOMM_DEMAND_FROM_TOOLS (2026-11-25), where no industry word
        # chooses a series and Factors 2 and 6 fetch their customers' demand.
        if (not macro_regime.demand_from_tools_enabled()
                and any(kw in (market.industry or "").lower() for kw in ("defense", "military"))):
            milex, milex_prov = macro_regime.military_expenditure_fact(asof)
            update.update(military_expenditure_fact=milex, military_expenditure_provenance=milex_prov)
        return market.model_copy(update=update)

    def with_insider_register(self, market: TickerMarketData, listing: "Listing | str",
                              as_of_date: Optional[str]) -> TickerMarketData:
        """The market record with the insider register for the listing's country,
        outside SEC Form 4 (src/dal/insider_registers.py: Finansinspektionen for
        Sweden, BaFin for Germany, SEDI for Canada -- the last refuses automated
        access). For an analysis; on by default since 2026-10-23 (phase 4),
        HOMM_INSIDER_REGISTERS=0 leaves it out; a listing in a country without a
        register is left as it is."""
        from . import insider_registers
        if not (os.environ.get("HOMM_INSIDER_REGISTERS") or "1").strip().lower() not in {"0", "false", "off", "no"}:
            return market
        lst = parse_listing(listing)
        if insider_registers.register_for(lst.country) is None:
            return market
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        # The provider's name, as before 2026-11-25 (src/dal/dated_identity.py): whether
        # the name of the date reads the registers better is not measured.
        fact, prov = insider_registers.register_fact(market.company_name_provider or market.company_name,
                                                     lst.country, asof)
        return market.model_copy(update={"insider_register_fact": fact, "insider_register_provenance": prov})

    def with_comparison_fund(self, market: TickerMarketData, listing: "Listing | str",
                             as_of_date: Optional[str]) -> TickerMarketData:
        """The market record with the fund its industry is read through chosen
        from the funds' own holdings, as SEC Form N-PORT had made them public
        on the date (src/dal/fund_holdings.py), in place of the hand-made
        industry table, and every figure measured on the fund -- its 1-year
        return and its five macro betas -- measured again on the fund chosen.
        The sector ETF where no exchange-traded fund holding the company is
        more invested in its industry. On by default since 2026-10-23
        (HOMM_ETF_BY_HOLDINGS=0 returns the record unchanged); unchanged too for a European
        listing (a UCITS fund files no N-PORT; its region's sector fund
        stays), and where the company's sector and industry are unknown. For
        an analysis: it reads two quarters of SEC's N-PORT data sets, which
        fetch_market_data, run by the screener, does not."""
        from . import fund_holdings
        from .peer_discovery import industry_members
        if not fund_holdings.enabled():
            return market
        lst = parse_listing(listing)
        if lst.is_european or market.sector_industry_provenance == "UNAVAILABLE":
            return market
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        sector_etf = resolve_sector_etf(market.sector, lst)
        members = industry_members(market.industry) if market.industry else []
        # The provider's name, as before 2026-11-25 (see with_insider_register).
        ranking = fund_holdings.rank(market.company_name_provider or market.company_name, lst.symbol, members,
                                     sector_etf, asof)
        # The Factor 4 betas need five years of the fund's prices, as the
        # industry table's funds did (resolve_comparison_etf).
        choice = next((c for c in ranking.funds
                       if _etf_history_reaches_back(c.ticker, asof, _INDUSTRY_ETF_MIN_HISTORY_DAYS)), None)
        if choice is not None:
            etf, scope, prov = choice.ticker, "INDUSTRY", ranking.provenance
        else:
            etf, scope = sector_etf, ("SECTOR" if sector_etf else None)
            prov = fund_holdings.PROV_SECTOR if ranking.provenance == fund_holdings.PROV_REAL else ranking.provenance
        update: Dict[str, Any] = {
            "sector_etf_ticker": etf, "sector_etf_scope": scope,
            "comparison_fund_basis": fund_holdings.describe(choice, ranking, market.industry, sector_etf),
            "comparison_fund_provenance": prov}
        if etf != market.sector_etf_ticker:
            update.update(_comparison_fund_measures(etf, asof))
        return market.model_copy(update=update)

    def with_fund_flows(self, market: TickerMarketData, listing: "Listing | str",
                        as_of_date: Optional[str]) -> TickerMarketData:
        """The market record with Factor 3's flow evidence: the money that
        entered or left the comparison ETF (sector_etf_ticker) over its latest
        quarter public on the date, and the fund's rank among the sector and
        industry ETFs this engine maps, from SEC Form N-PORT
        (src/dal/fund_flows.py). For an analysis: it reads up to two dozen
        funds' filings, which fetch_market_data, run by the screener over
        hundreds of companies, does not."""
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        etf = market.sector_etf_ticker
        if not etf:
            return market.model_copy(update={
                "industry_fund_flow_fact": "UNAVAILABLE -- no sector or industry ETF is mapped for this listing",
                "industry_fund_flow_provenance": fund_flows.PROV_NO_FUND})
        flow, prov = fund_flows.fund_flow_on(etf, asof)
        if flow is None:
            why = {fund_flows.PROV_NO_FUND: f"SEC knows no US-registered fund under {etf} (a European UCITS fund or "
                                            f"a unit investment trust files no N-PORT)",
                   fund_flows.PROV_NO_FILING: f"no N-PORT of {etf} was public by {asof} (public N-PORT filings "
                                              f"begin in 2019)",
                   fund_flows.PROV_NEGATIVE_SALES: f"{etf}'s latest N-PORT public by {asof} reports a negative "
                                                   f"amount of shares sold, which the form defines as a total",
                   }.get(prov, f"EDGAR could not be read for {etf}")
            return market.model_copy(update={"industry_fund_flow_fact": f"UNAVAILABLE -- {why}",
                                             "industry_fund_flow_provenance": prov})
        # With the fund chosen by holdings (HOMM_ETF_BY_HOLDINGS, on by default) the ranking
        # leaves out the hand-made industry table too: the fund is ranked
        # among the eleven US sector ETFs.
        from . import fund_holdings
        by_holdings = fund_holdings.enabled()
        universe = sorted(set(SECTOR_ETF_MAP.values()) | (set() if by_holdings else set(INDUSTRY_ETF_MAP.values())))
        rank, ranked = fund_flows.flow_rank(etf, universe, asof)
        fact = fund_flows.describe(flow)
        if rank is not None and by_holdings:
            fact += (f". Rank {rank} of {len(ranked)} by the quarter's flow as a share of net assets, among this "
                     f"fund and the US sector ETFs, each on its own latest public quarter: "
                     + ", ".join(f"{f.ticker} {f.quarter_pct:+.1f}%" for f in ranked))
        elif rank is not None:
            fact += (f". Rank {rank} of {len(ranked)} sector and industry ETFs by the quarter's flow as a share of "
                     f"net assets, each on its own latest public quarter: "
                     + ", ".join(f"{f.ticker} {f.quarter_pct:+.1f}%" for f in ranked))
        return market.model_copy(update={"industry_fund_flow_fact": fact,
                                         "industry_fund_flow_pct": round(flow.quarter_pct, 2),
                                         "industry_fund_flow_provenance": prov})

    def fetch_financial_statements(
        self, listing: "Listing | str", as_of_date: Optional[str] = None
    ) -> FinancialStatementData:
        """
        Financial statement metrics and forensic indicators, point-in-time at
        as_of_date, or as of today when as_of_date is None.

        One path for both modes: fundamentals_history.fetch_point_in_time_financials
        (SEC EDGAR XBRL, then yfinance's historical statements, then an honest
        UNAVAILABLE snapshot), plus a WACC estimated only from real inputs.

        What this replaces. The dated path fell back to a hand-typed case-study
        table and invented whatever that table lacked (net income = operating
        income * 0.7, total debt = liabilities * 0.5, cash = assets * 0.1,
        EBITDA = EBIT * 1.25 ...). The live path was a second, separate
        extractor that read fiscal year 2024 whatever today was and filled every
        gap with a constant or a ratio of another guess -- revenue 65e9,
        liabilities = assets * 0.5, debt/equity 2.60 for negative equity, a 15%
        forward growth rate, WACC 8.0/7.5 -- and, if yfinance raised, returned
        an entire literal company (revenue 67e9, assets 55e9, ROIC 15.0 ...).
        """
        lst = parse_listing(listing)
        t_code = lst.yahoo_symbol
        cache_key = f"fin_{lst.id}_{as_of_date or 'latest'}"
        if self.use_cache and cache_key in self._cache:
            return self._cache[cache_key]

        # 0. In-process record cache (GLOBAL_SQLITE_CACHE is process-local).
        cached_fin = GLOBAL_SQLITE_CACHE.get_financials(t_code, as_of_date)
        if cached_fin:
            try:
                fin_data = FinancialStatementData(**cached_fin)
                if self.use_cache:
                    self._cache[cache_key] = fin_data
                return fin_data
            except Exception:
                pass

        from . import fundamentals_history as fh
        live = as_of_date is None
        asof = as_of_date or datetime.now().strftime("%Y-%m-%d")
        try:
            fin_data, provenance = fh.fetch_point_in_time_financials(t_code, asof)
        except Exception as exc:
            logger.warning("fetch_financial_statements(%s, %s) failed; returning an UNAVAILABLE snapshot: %r",
                           t_code, as_of_date, exc)
            fin_data, provenance = FinancialStatementData(), fh.PROVENANCE_UNAVAILABLE
            fin_data.fundamentals_data_provenance = fh.PROVENANCE_UNAVAILABLE
        # The statements are in the filer's reporting currency; everything
        # downstream (WACC below, EV, the DCF, the target price) sets these
        # amounts against a price in the listing's trading currency.
        fin_data = fh.convert_statement_currency(fin_data, lst.currency)

        try:
            wacc_val, wacc_prov, wacc_text = self._point_in_time_wacc(lst, asof, live, fin_data)
        except Exception as exc:
            logger.warning("WACC estimate failed for %s at %s: %r", t_code, asof, exc)
            wacc_val, wacc_prov, wacc_text = None, fh.PROVENANCE_UNAVAILABLE, f"the estimate failed ({type(exc).__name__})"
        fin_data.wacc_pct = wacc_val
        fin_data.wacc_pct_provenance = wacc_prov if wacc_val is not None else fh.PROVENANCE_UNAVAILABLE
        fin_data.wacc_basis = wacc_text if wacc_val is not None else ""
        fin_data.wacc_unavailable_reason = "" if wacc_val is not None else wacc_text

        # The business segments, from the annual report's own XBRL; amounts
        # stay in the filer's reporting currency, and say which it is.
        segments = None
        if lst.sec_symbol is not None:
            try:
                segments = sec_segments.segment_results(lst.sec_symbol, asof)
            except Exception as exc:
                logger.warning("segment results failed for %s at %s: %r", lst.id, asof, exc)
        if segments is not None:
            total = segments["years"][segments["fiscal_year_end"]]["segment_operating_profit"]
            fin_data.segment_operating_profit = total
            fin_data.segment_operating_profit_provenance = (sec_segments.PROV_FILED if total is not None
                                                            else fh.PROVENANCE_UNAVAILABLE)
            fin_data.segment_results_basis = sec_segments.segment_results_text(segments)

        self.raw_payloads["raw_sec_edgar_financials"] = fin_data.model_dump()
        # Never memoise an UNAVAILABLE snapshot process-wide: it may be a
        # transient SEC/yfinance failure, and the next call should retry.
        if provenance != fh.PROVENANCE_UNAVAILABLE:
            GLOBAL_SQLITE_CACHE.store_financials(t_code, as_of_date, fin_data.model_dump())
        if self.use_cache:
            self._cache[cache_key] = fin_data
        return fin_data

    def _point_in_time_wacc(
        self, lst: Listing, as_of_date: str, live: bool, fin: FinancialStatementData,
    ) -> Tuple[Optional[float], str, str]:
        """CAPM WACC from real inputs only, with the line saying how it was
        built, or (None, UNAVAILABLE, the input that was missing) -- the reason
        was "" until 2026-10-16, so a report could not say why.

        Needs a real point-in-time beta, a real total debt and a real market
        equity weight -- price x a share count on the same split basis
        (_gate_share_count) -- plus, for a company
        with debt, a measured interest expense and the filer's measured
        effective tax rate. The estimator (fundamentals_history.
        estimate_point_in_time_wacc_detail) returns None itself when any of
        those, the risk-free rate or the index's historical return is missing.
        It has no fixed input since 2026-10-07: the market risk premium, a flat
        5% until then, is measured as Homm defines it (course-pdf-11 S6.1).

        It used to run on a literal beta of 1.0 whenever the regression failed,
        on total debt 0.0 when debt was unknown, and on total assets as the
        equity weight when liabilities were unknown (assets - 0.0). Book
        equity no longer stands in for a missing market equity weight either
        (2026-09-26): WACC is market-weighted, and a book weight is a
        different quantity.
        """
        from . import fundamentals_history as fh
        unavailable = fh.PROVENANCE_UNAVAILABLE
        t_code = lst.yahoo_symbol
        if fin.fundamentals_data_provenance == unavailable:
            return None, unavailable, "the company's statements were not measured at the date"
        if fin.total_debt_provenance == unavailable:
            return None, unavailable, "total debt was not measured"
        beta_val, _beta_prov, beta_basis = fh.compute_listing_beta(t_code, as_of_date, lst.country)
        if beta_val is None:
            return None, unavailable, ("no beta was measured from the price history to the date"
                                       + (f" ({beta_basis})" if beta_basis else ""))

        equity_weight: Optional[float] = None
        wacc_prov = unavailable
        shares_res = fh.fetch_point_in_time_shares_outstanding(t_code, as_of_date)
        shares, _ = _gate_share_count(t_code, as_of_date, live, *(shares_res or (None, None)))
        # The debt weight is in the listing's currency (convert_statement_
        # currency), so the equity weight must be too.
        if shares is not None and _price_in_listing_currency(lst):
            window = _fresh_price_history(t_code, as_of_date)
            if window is not None:
                equity_weight = float(window["Close"].iloc[-1]) * shares
                wacc_prov = "CAPM_MARKET_WEIGHTS"
        if fin.total_debt is None:
            return None, unavailable, "total debt was not measured"
        if equity_weight is None:
            why = ("no share count on the price's basis" if shares is None
                   else "the price is not in the listing's currency" if not _price_in_listing_currency(lst)
                   else "no price history up to the date")
            return None, unavailable, f"no market value of equity ({why})"
        # With debt outstanding the cost-of-debt leg needs a measured interest
        # expense and a tax rate; nothing stands in for either. The rate is
        # the effective one, or after a loss or a tax benefit the statutory
        # rate the tax note states (compute_point_in_time_tax_rate).
        interest = fin.interest_expense if fin.interest_expense_provenance != unavailable else None
        tax_rate, tax_basis = (fh.compute_point_in_time_tax_rate(t_code, as_of_date) if fin.total_debt > 0
                               else (None, ""))

        detail, why = fh.wacc_detail_or_reason(
            beta=beta_val,
            total_debt=fin.total_debt,
            market_cap=equity_weight,
            as_of_date=as_of_date,
            interest_expense=interest,
            tax_rate=tax_rate,
            tax_basis=tax_basis,
            beta_basis=beta_basis,
        )
        if detail is None:
            return None, unavailable, why
        return detail["wacc_pct"], wacc_prov, detail["basis"]
