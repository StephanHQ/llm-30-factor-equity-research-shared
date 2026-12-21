"""
Point-in-time fundamentals and historical valuation-multiple data, built from
real sources only: SEC EDGAR XBRL filings, real daily price history (already
solid via GLOBAL_DIRECT_FETCHER), and — as an explicitly lower-confidence
fallback for non-US filers SEC EDGAR doesn't cover — yfinance's historical
annual financials.

This module exists to replace the fabricated point-in-time fundamentals in
`data_fetcher.py` (see `fetch_market_data`/`fetch_financial_statements`,
`as_of_date` branches), which previously returned identical hardcoded
constants (trailing_pe=18.0, forward_pe=16.5, price_to_book=2.2, beta=1.0,
rev_est = current_price * 5e7, ...) for every non-preset ticker regardless of
its actual fundamentals — silently defeating the entire 30-factor scoring
and category-classification system for ~94% of any real backtest universe.

Design principle: never fabricate. If real data genuinely isn't available
(no XBRL coverage and no usable yfinance history), return None / a provenance
tag of "UNAVAILABLE" rather than a plausible-looking made-up number. Callers
must treat "UNAVAILABLE" as an honest data gap, not silently proceed as if
the numbers were real.
"""

import logging
import math
from datetime import datetime, timedelta
from statistics import median
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import requests
from . import http_breaker

from .models import FinancialStatementData
from .sec_edgar import SECEDGARFetcher
from .frames import cell as _cell, period_end as _period_end, statement as _statement, ymd as _ymd
from . import sec_form4

logger = logging.getLogger(__name__)

PROVENANCE_SEC_XBRL = "SEC_EDGAR_XBRL"
PROVENANCE_YFINANCE_FALLBACK = "YFINANCE_FALLBACK"
PROVENANCE_UNAVAILABLE = "UNAVAILABLE"
# A dated share count from yfinance's shares-outstanding history
# (Ticker.get_shares_full): the median of the observations in the
# _SHARES_HISTORY_WINDOW_DAYS up to as_of_date. Used for filers with no SEC
# XBRL count (e.g. SAX.DE). The window is a staleness limit / spike filter
# (engineering judgment), not a measurement.
PROVENANCE_YFINANCE_SHARES_HISTORY = "YFINANCE_SHARES_HISTORY"
_SHARES_HISTORY_WINDOW_DAYS = 45
# Fix-Design Phase 6 (open_total_liabilities_gap.md): distinct from the plain
# PROVENANCE_YFINANCE_FALLBACK above, which means "the ENTIRE snapshot came
# from the yfinance-only fetch path." This value means "the primary XBRL
# path succeeded for every other field, and only total_liabilities itself
# was cross-sourced from yfinance's balance sheet" -- kept separate so a
# consumer can tell this single field is not point-in-time-safe the same way
# the rest of an XBRL-sourced snapshot is (yfinance's balance sheet is a
# recent-filings snapshot, not a strict as-of-date lookup).
PROVENANCE_YFINANCE_CROSS_SOURCE = "YFINANCE_FALLBACK_CROSS_SOURCE"
# Fix-Design Phase 6 (open_negative_equity_debt_ratio_gap.md): distinct from
# every other provenance value here -- this does NOT mean "no real data" the
# way PROVENANCE_UNAVAILABLE does. It means the opposite: real, confirmed
# data showing this filer's total_liabilities genuinely exceed total_assets
# (negative real equity, e.g. CVNA circa 2022 during its refinancing
# distress). debt_to_equity_ratio has no honest numeric representation of
# "leverage" against a non-positive equity base (dividing by a near-zero or
# negative denominator manufactures either a nonsensical enormous "ratio" --
# the original bug, literally the raw debt figure -- or a semantically
# backwards NEGATIVE ratio that a naive `> threshold` consumer would misread
# as LOW leverage, the opposite of the truth). Consumers that want to detect
# extreme distress should check for this value explicitly, not assume
# "not UNAVAILABLE" means "trust the numeric ratio."
PROVENANCE_NEGATIVE_EQUITY = "NEGATIVE_EQUITY_REAL"

# FETCHED LIVE IS NOT THE SAME AS VALID ONLY TODAY (SOURCING_PLAN.md 1.6,
# 2026-10-12). One tag, "YFINANCE_LIVE", used to mark both a 1-year return read
# from price history up to the analysis date -- valid for that date -- and
# yfinance's live quote fields, which exist for today only. Three tags now:
#
# - YAHOO_PRICE_HISTORY: computed from Yahoo's daily history up to the
#   analysis date. Point-in-time; as good on a dated run as on a live one.
# - YAHOO_PROFILE_TODAY: yfinance's CURRENT profile (sector, industry), used
#   on every run because no dated profile exists. Today's classification
#   standing in for the as-of one, and labelled as such.
# - TODAY_ONLY_*: a value that exists for today only -- the live quote, the
#   analysts' current consensus, today's short interest. A dated run that meets
#   one has read the future; assert_no_today_only raises.
PROVENANCE_YAHOO_PRICE_HISTORY = "YAHOO_PRICE_HISTORY"
PROVENANCE_YAHOO_PROFILE_TODAY = "YAHOO_PROFILE_TODAY"
TODAY_ONLY_PREFIX = "TODAY_ONLY_"
PROVENANCE_TODAY_ONLY_QUOTE = "TODAY_ONLY_YFINANCE_QUOTE"
PROVENANCE_TODAY_ONLY_FORWARD_CONSENSUS = "TODAY_ONLY_YFINANCE_FORWARD_CONSENSUS"


class TodayOnlyInDatedRun(RuntimeError):
    """A dated analysis received a value that exists for today only. A
    programming error, never a data gap: the dated path must not read it."""


def is_today_only(provenance: Optional[str]) -> bool:
    return bool(provenance) and str(provenance).startswith(TODAY_ONLY_PREFIX)


def assert_no_today_only(as_of_date: Optional[str], **records: Any) -> None:
    """Raise when a dated run (`as_of_date` set) carries a TODAY_ONLY_* tag in
    any `*_provenance` field of the named records; a live run may."""
    if not as_of_date:
        return
    found = []
    for name, record in records.items():
        if record is None:
            continue
        fields = getattr(type(record), "model_fields", None) or vars(record)
        for field in fields:
            if field.endswith("_provenance") and is_today_only(getattr(record, field, None)):
                found.append(f"{name}.{field}={getattr(record, field)}")
    if found:
        raise TodayOnlyInDatedRun(f"analysis dated {as_of_date} received values that exist for today only: "
                                  + ", ".join(found))

# Rank order for _combine_provenance below: strongest real source first.
_PROVENANCE_RANK = {PROVENANCE_SEC_XBRL: 0, PROVENANCE_YFINANCE_FALLBACK: 0, PROVENANCE_YFINANCE_CROSS_SOURCE: 1, PROVENANCE_UNAVAILABLE: 2}


def _combine_provenance(*provenances: str) -> str:
    """
    Fix-Design Phase 6 (open_ev_debt_cash_zero_vs_none_gap.md): a derived
    field (e.g. roic_pct, debt_to_equity_ratio) that numerically depends on
    SEVERAL independently-provenanced inputs (e.g. total_liabilities AND
    total_debt AND cash_and_equivalents) is only as trustworthy as its
    weakest real input. Returns UNAVAILABLE if any input is UNAVAILABLE
    (the derived value can't be honestly computed at all); otherwise returns
    the least-authoritative real source actually used (SEC_EDGAR_XBRL if
    every input came from the primary XBRL fetch; YFINANCE_FALLBACK_CROSS_
    SOURCE if any single input had to be cross-sourced, since that one
    non-point-in-time input taints the whole derived figure the same way).
    """
    if any(p == PROVENANCE_UNAVAILABLE for p in provenances):
        return PROVENANCE_UNAVAILABLE
    return max(provenances, key=lambda p: _PROVENANCE_RANK.get(p, 2))


# ---------------------------------------------------------------------------
# "Was this input measured?" -- one answer for every consumer
#
# Every numeric field on FinancialStatementData / TickerMarketData is
# Optional and None when not measured (no numeric pydantic defaults). Some
# fields also carry a dedicated `<field>_provenance`; when one exists it must
# say the value is real too. `measured` is the single accessor the screening
# and backtest code reads inputs through: it returns the value, or None.
# ---------------------------------------------------------------------------

def is_measured(provenance: Optional[str]) -> bool:
    """True for any real source tag; False for UNAVAILABLE / None / empty and
    for the retired case-study fixture tag (a typed-in figure, not a reading)."""
    return provenance not in (None, "", PROVENANCE_UNAVAILABLE, "COURSE_CASE_STUDY_FIXTURE", "STALE_CARRIED_FORWARD")


def _has_model_field(obj: Any, name: str) -> bool:
    model_fields = getattr(type(obj), "model_fields", None)
    return (name in model_fields) if isinstance(model_fields, dict) else hasattr(obj, name)


def field_provenance(obj: Any, field: str) -> str:
    """Provenance of `obj.<field>`: its dedicated `<field>_provenance` when the
    model defines one; otherwise UNAVAILABLE when the value is None and
    "UNLABELLED_MEASUREMENT" when it is present (a model with no numeric
    defaults only holds a number that some fetch path put there)."""
    if obj is None:
        return PROVENANCE_UNAVAILABLE
    dedicated = f"{field}_provenance"
    if _has_model_field(obj, dedicated):
        prov = getattr(obj, dedicated, None) or PROVENANCE_UNAVAILABLE
        if getattr(obj, field, None) is None:
            return PROVENANCE_UNAVAILABLE
        return prov
    return PROVENANCE_UNAVAILABLE if getattr(obj, field, None) is None else "UNLABELLED_MEASUREMENT"


def measured(obj: Any, field: str) -> Any:
    """`obj.<field>` when it was measured (see field_provenance), else None."""
    if not is_measured(field_provenance(obj, field)):
        return None
    return getattr(obj, field, None)


def _current_balance_sheet_fields(cur_assets: Optional[float], cur_liab: Optional[float], source: str) -> Dict[str, Any]:
    """Working capital and current ratio from real current assets / current
    liabilities; both None (provenance UNAVAILABLE) when either line is
    untagged. The current ratio is None when current liabilities are zero,
    where it is undefined. Working capital used to be invented as 15% of
    total assets when either line was missing."""
    out: Dict[str, Any] = {
        "working_capital": None,
        "current_ratio": None,
        "current_ratio_provenance": PROVENANCE_UNAVAILABLE,
    }
    if cur_assets is None or cur_liab is None:
        return out
    out["working_capital"] = cur_assets - cur_liab
    if cur_liab > 0:
        out["current_ratio"] = round(cur_assets / cur_liab, 4)
        out["current_ratio_provenance"] = source
    return out


def _ten_year_median(series: Dict[str, float]) -> Optional[float]:
    """The median of a margin history's last ten fiscal years (2026-11-13). The
    field and the dossier call it the 10-year median; it was the median of
    every year filed, fourteen for a filer whose facts begin in 2007."""
    values = [v for _, v in sorted(series.items())][-10:]
    return round(median(values), 2) if values else None


def median_span(series: Optional[Dict[str, float]]) -> str:
    """The fiscal years `_ten_year_median` covers -- the last ten of the history,
    named by the years they end in -- for the line that prints the median
    (2026-11-14: it said "10Y" however few years the history held)."""
    years = sorted(series or {})[-10:]
    if not years:
        return "no history"
    n = len(years)
    return f"FY{years[0][:4]}-FY{years[-1][:4]}, {n} fiscal year{'s' if n != 1 else ''}"


def _history_reaching(series: Dict[str, float], fiscal_end: Optional[str]) -> Dict[str, float]:
    """A margin history counts only when it reaches the statement's own fiscal
    year (2026-11-13). A filer that stopped tagging a line years before -- J&J's
    operating income ends with FY2014 -- would otherwise give those old years'
    median as the company's own history, beside this year's statement and its
    peers' current margins."""
    return series if fiscal_end and fiscal_end in series else {}


def _derived_statement_fields(
    *,
    source: str,
    rev: float,
    assets: float,
    op_inc: Optional[float],
    net_inc: Optional[float],
    op_cf: Optional[float],
    gross_profit: Optional[float],
    capex: Optional[float],
    depreciation_amortization: Optional[float],
    income_tax: Optional[float],
    liab: Optional[float],
    liab_provenance: str,
    total_debt: Optional[float],
    debt_provenance: str,
    cash: Optional[float],
    cash_provenance: str,
    cur_assets: Optional[float],
    cur_liab: Optional[float],
) -> Dict[str, Any]:
    """Every ratio and derived line both snapshot builders compute, from
    measured inputs only. A result whose inputs are not all measured is None
    with UNAVAILABLE provenance -- there are no floors, no stand-in rates and
    no sentinels. Before 2026-09-26 this logic (duplicated in both builders)
    floored equity and invested capital at 1.0, taxed operating income at a
    fixed 21%, fell back to invested capital for CFROI, wrote 1.0 for a
    debt-free cash-to-debt ratio and 10.0 for a negative-equity D/E.

    Operating income can be None (2026-11-13: a filer that states no
    operating-income line keeps its statement); the operating margin, EBITDA
    and ROIC are then None, every other field as before."""
    out: Dict[str, Any] = {}
    out.update(_current_balance_sheet_fields(cur_assets, cur_liab, source))

    out["operating_margin_pct"] = round((op_inc / rev) * 100.0, 2) if op_inc is not None else None
    out["gross_margin_pct"] = round((gross_profit / rev) * 100.0, 2) if gross_profit is not None else None
    out["asset_turnover"] = round(rev / assets, 4)
    out["free_cash_flow"] = (op_cf - capex) if (op_cf is not None and capex is not None) else None
    out["ebitda"] = ((op_inc + depreciation_amortization)
                     if op_inc is not None and depreciation_amortization is not None else None)
    out["sloan_accrual_ratio"] = round((net_inc - op_cf) / assets, 4) if (net_inc is not None and op_cf is not None) else None

    # Equity, leverage. A non-positive real equity has no D/E ratio: the value
    # is None and the provenance says NEGATIVE_EQUITY_REAL, which is the
    # signal consumers read (the old 10.0 sentinel is gone).
    equity = (assets - liab) if liab is not None else None
    if equity is None or total_debt is None:
        out["debt_to_equity_ratio"] = None
        out["debt_to_equity_ratio_provenance"] = PROVENANCE_UNAVAILABLE
    elif equity <= 0:
        out["debt_to_equity_ratio"] = None
        out["debt_to_equity_ratio_provenance"] = PROVENANCE_NEGATIVE_EQUITY
    else:
        out["debt_to_equity_ratio"] = round(total_debt / equity, 2)
        out["debt_to_equity_ratio_provenance"] = _combine_provenance(liab_provenance, debt_provenance)

    # Cash / debt: undefined (None) for a company with no debt.
    if total_debt is not None and cash is not None and total_debt > 0:
        out["cash_to_debt_ratio"] = round(cash / total_debt, 2)
        out["cash_to_debt_ratio_provenance"] = _combine_provenance(debt_provenance, cash_provenance)
    else:
        out["cash_to_debt_ratio"] = None
        out["cash_to_debt_ratio_provenance"] = PROVENANCE_UNAVAILABLE

    # ROIC = NOPAT / invested capital, NOPAT = operating income - reported
    # income tax expense (the filed tax line, not an assumed rate), invested
    # capital = debt + equity - cash. None when any input is unmeasured or
    # invested capital is not positive (the ratio has no meaning there).
    invested_capital = (total_debt + equity - cash) if (total_debt is not None and equity is not None and cash is not None) else None
    if invested_capital is not None and invested_capital > 0 and income_tax is not None and op_inc is not None:
        out["roic_pct"] = round(((op_inc - income_tax) / invested_capital) * 100.0, 2)
        out["roic_pct_provenance"] = _combine_provenance(liab_provenance, debt_provenance, cash_provenance)
    else:
        out["roic_pct"] = None
        out["roic_pct_provenance"] = PROVENANCE_UNAVAILABLE

    # CFROI (course-pdf-30.pdf p.62): operating cash flow / (total assets -
    # current liabilities). No substitute denominator.
    if op_cf is not None and cur_liab is not None and assets - cur_liab > 0:
        out["cfroi_pct"] = round((op_cf / (assets - cur_liab)) * 100.0, 2)
        out["cfroi_pct_provenance"] = source
    else:
        out["cfroi_pct"] = None
        out["cfroi_pct_provenance"] = PROVENANCE_UNAVAILABLE
    return out


# The CAPM's market risk premium is MEASURED (2026-10-07), as Homm's CAPM
# appendix defines it: the index's historical average return minus the
# risk-free yield (course-pdf-11 S6.1; macro_regime.get_point_in_time_index_
# average_return). It was a fixed 5% -- "a methodological choice with no
# direct measurement in any source this codebase has" -- which, beside a 1.16%
# ten-year yield, put Lockheed's cost of equity at 5.66% in February 2021 and
# its DCF value at nearly three times the price.
# There is deliberately no fallback risk-free rate and no assumed tax rate.
# A fixed 4% used to stand in for DGS10 whenever the FRED fetch failed, and a
# fixed 21% tax rate was applied to every filer at every date (the post-2018
# US statutory rate, wrong before 2018 and outside the US). The rate is now
# None when FRED fails, NOPAT subtracts the filed income tax expense, and the
# WACC tax shield uses the filer's measured effective tax rate.

_FRED_SERIES_CACHE: Dict[str, Dict[str, float]] = {}


# ---------------------------------------------------------------------------
# Risk-free rate (FRED DGS10, full history fetched once per process)
# ---------------------------------------------------------------------------

def _fetch_fred_csv_series(series_id: str) -> Dict[str, float]:
    """
    Fetch a FRED series' full history via the free, keyless fredgraph.csv
    endpoint. Cached in-process for the life of the run (small series,
    ~2-15k rows of daily/monthly data).
    """
    if series_id in _FRED_SERIES_CACHE:
        return _FRED_SERIES_CACHE[series_id]

    series: Dict[str, float] = {}
    try:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
        res = http_breaker.get(url, timeout=8)
        if res.status_code == 200:
            lines = res.text.strip().splitlines()
            for line in lines[1:]:  # skip header row "DATE,<series_id>"
                parts = line.split(",")
                if len(parts) != 2:
                    continue
                date_str, val_str = parts
                if val_str in (".", "", "NA"):
                    continue
                try:
                    series[date_str] = float(val_str)
                except ValueError:
                    continue
    except Exception as e:
        logger.warning(f"FRED CSV fetch failed for {series_id}: {e}")

    _FRED_SERIES_CACHE[series_id] = series
    return series


def get_point_in_time_risk_free_rate(as_of_date: str) -> Optional[float]:
    """
    Real 10-Year US Treasury yield (FRED DGS10) as of a historical date,
    backward-filled to the most recent prior trading day, as a fraction
    (0.0116 == 1.16%). None when the FRED fetch fails, the date cannot be
    parsed, or no observation exists on or before it -- never a stand-in
    rate. Callers must treat None as "no WACC can be built", not as zero.
    """
    series = _fetch_fred_csv_series("DGS10")
    if not series:
        return None

    try:
        target = datetime.strptime(as_of_date, "%Y-%m-%d").date()
    except Exception:
        return None

    best_date, best_val = None, None
    for date_str, val in series.items():
        try:
            d = datetime.strptime(date_str, "%Y-%m-%d").date()
        except Exception:
            continue
        if d <= target and (best_date is None or d > best_date):
            best_date, best_val = d, val

    if best_val is None:
        return None
    return round(best_val / 100.0, 4)


# ---------------------------------------------------------------------------
# Point-in-time beta (real OLS regression vs SPY, no new data source needed —
# reuses the already-solid GLOBAL_DIRECT_FETCHER daily price cache)
# ---------------------------------------------------------------------------

# A one-year daily beta needs about a year of prices (2026-11-13): it was
# computed from 30 days on, and Oatly's at 2021-08-21, three months after its
# listing, read -0.38.
_DAILY_BETA_MIN_RETURNS = 200


def compute_point_in_time_beta(ticker: str, as_of_date: str, lookback_days: int = 252) -> Optional[float]:
    """OLS slope of daily log-returns vs SPY over the trailing `lookback_days`
    trading days, from at least _DAILY_BETA_MIN_RETURNS of them."""
    return _daily_beta(ticker, "SPY", as_of_date, lookback_days)[0]


def _daily_beta(ticker: str, benchmark: str, as_of_date: str, lookback_days: int = 252) -> Tuple[Optional[float], int]:
    """(OLS slope of daily log-returns against `benchmark` over the trailing
    `lookback_days` trading days, the number of returns it rests on); the
    slope is None below _DAILY_BETA_MIN_RETURNS."""
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    start_dt = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=int(lookback_days * 1.6) + 10)).strftime("%Y-%m-%d")
    tkr_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, start_dt, as_of_date)
    spy_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(benchmark, start_dt, as_of_date)
    if tkr_hist is None or spy_hist is None or tkr_hist.empty or spy_hist.empty:
        return None, 0

    tkr_close = tkr_hist["Close"].iloc[-(lookback_days + 1):]
    spy_close = spy_hist["Close"].iloc[-(lookback_days + 1):]
    joined = tkr_close.to_frame("t").join(spy_close.to_frame("s"), how="inner")
    if len(joined) < 30:
        return None, len(joined)

    tkr_ret = (joined["t"] / joined["t"].shift(1)).apply(lambda x: math.log(x) if x and x > 0 else None).dropna()
    spy_ret = (joined["s"] / joined["s"].shift(1)).apply(lambda x: math.log(x) if x and x > 0 else None).dropna()
    aligned = tkr_ret.to_frame("t").join(spy_ret.to_frame("s"), how="inner").dropna()
    if len(aligned) < _DAILY_BETA_MIN_RETURNS:
        return None, len(aligned)

    spy_var = aligned["s"].var()
    if not spy_var or spy_var <= 0:
        return None, len(aligned)
    cov = aligned["t"].cov(aligned["s"])
    beta = cov / spy_var
    if not math.isfinite(beta):
        return None, len(aligned)
    return round(float(beta), 3), len(aligned)


def compute_point_in_time_weekly_beta(ticker: str, as_of_date: str, years: int = 2) -> Optional[float]:
    """OLS slope of weekly log-returns vs SPY over the trailing `years`, for a measure
    that compares across exchanges. A daily beta between markets that close hours apart
    is understated (one European sector fund against SPY: 0.15 daily, 0.55 weekly). Two
    years of weeks is engineering judgment; fewer than 52 reads None."""
    return _weekly_beta(ticker, "SPY", as_of_date, years)[0]


def _weekly_beta(ticker: str, benchmark: str, as_of_date: str, years: int = 2) -> Tuple[Optional[float], int]:
    """(OLS slope of weekly log-returns against `benchmark` over the trailing
    `years`, the number of weeks it rests on); the slope is None below 52."""
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    start = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=int(365.25 * years) + 10)).strftime("%Y-%m-%d")
    fund = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, start, as_of_date)
    spy = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(benchmark, start, as_of_date)
    if fund is None or spy is None or fund.empty or spy.empty:
        return None, 0

    def weekly_returns(hist: pd.DataFrame) -> pd.Series:
        close = hist["Close"].copy()
        close.index = pd.to_datetime(close.index, utc=True).tz_localize(None).normalize()
        weekly = close.resample("W-FRI").last().dropna()
        return (weekly / weekly.shift(1)).apply(lambda x: math.log(x) if x and x > 0 else None).dropna()

    aligned = pd.concat([weekly_returns(fund), weekly_returns(spy)], axis=1, join="inner").dropna()
    if len(aligned) < 52:
        return None, len(aligned)
    spy_var = aligned.iloc[:, 1].var()
    if not spy_var or spy_var <= 0:
        return None, len(aligned)
    beta = aligned.iloc[:, 0].cov(aligned.iloc[:, 1]) / spy_var
    return (round(float(beta), 3) if math.isfinite(beta) else None), len(aligned)


# How a listing's beta is measured (2026-11-13; on by default since the same
# day's reading, reports/measure_2026-11-13/READING.md, user decision). Off:
# one year of daily returns against SPY for every listing, as before. On
# (HOMM_BETA_BASIS=1): against the listing's home index, his rule -- "Die
# Beta-Kennzahl bezieht sich immer auf einen Vergleichsindex und auf einen
# bestimmten Zeitraum ... Am sinnvollsten ist es, wenn Sie das Beta einer Aktie
# auf einen Index beziehen, in dem die Aktie tatsächlich gelistet ist"
# (course-pdf-16 p.14) -- over the same one year of daily returns. He names the
# index, not the window. A daily beta against SPY understates a listing whose
# index closes hours away (Stroeer's at 2019-05-28: 0.50 against SPY, 0.96
# against the DAX); against its own index the daily window is sound. Two years
# of weekly returns, tried first, held the March 2020 crash at every mid-2021
# date and doubled a utility's beta (CNP: 1.55 for 0.75; READING 2026-11-13).
# US listings are unchanged: their home index is SPY.
BETA_BASIS_ENV = "HOMM_BETA_BASIS"
PROVENANCE_BETA_HOME_INDEX = "OLS_VS_HOME_INDEX_DAILY"


def beta_against_home_index() -> bool:
    """On by default since 2026-11-13 (user decision after the reading,
    reports/measure_2026-11-13/READING.md); HOMM_BETA_BASIS=0 measures every
    listing against SPY as before."""
    import os
    return (os.environ.get(BETA_BASIS_ENV) or "1").strip().lower() not in {"0", "false", "off", "no"}



def market_fall_to_date_fact(symbol: str, name: str, as_of_date: str) -> Optional[str]:
    """The index's level on the date, how far below its 52-week and five-year
    closing highs it stands, and its change over one, three and six months --
    closes on or before the date only (2026-11-13, Factor 7 behind
    HOMM_MARKET_DRAWDOWN). None when the history does not reach the date."""
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER
    day = datetime.strptime(as_of_date, "%Y-%m-%d")
    start = (day - timedelta(days=int(365.25 * 5) + 10)).strftime("%Y-%m-%d")
    hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(symbol, start, as_of_date)
    if hist is None or hist.empty:
        return None
    close = hist["Close"].copy()
    close.index = pd.to_datetime(close.index, utc=True).tz_localize(None).normalize()
    close = close[close.index <= pd.Timestamp(day)].dropna()
    if close.empty or (pd.Timestamp(day) - close.index[-1]).days > 7:
        return None
    level, level_day = float(close.iloc[-1]), close.index[-1]

    def _high(days: int) -> Tuple[float, str]:
        window = close[close.index >= pd.Timestamp(day) - pd.Timedelta(days=days)]
        at = int(window.to_numpy().argmax())
        return float(window.iloc[at]), window.index[at].strftime("%Y-%m-%d")

    def _change(months: int) -> Optional[float]:
        back = close[close.index <= pd.Timestamp(day) - pd.DateOffset(months=months)]
        return None if back.empty else (level / float(back.iloc[-1]) - 1.0) * 100.0

    h1, h1_day = _high(365)
    h5, h5_day = _high(int(365.25 * 5))
    changes = ", ".join(f"{words} {c:+.1f}%" for words, c in (("one month", _change(1)), ("three months", _change(3)),
                                                             ("six months", _change(6))) if c is not None)
    return (f"the {name} ({symbol}) closed at {level:,.2f} on {level_day.strftime('%Y-%m-%d')}: "
            f"{(level / h1 - 1.0) * 100.0:+.1f}% from its 52-week closing high of {h1:,.2f} ({h1_day}), "
            f"{(level / h5 - 1.0) * 100.0:+.1f}% from its five-year closing high of {h5:,.2f} ({h5_day})"
            + (f"; change over {changes}" if changes else ""))

def compute_listing_beta(ticker: str, as_of_date: str, country: Optional[str]) -> Tuple[Optional[float], str, str]:
    """(beta, provenance, basis) of a listing at the date under
    HOMM_BETA_BASIS. Off, the basis is "" and the beta the daily one against
    SPY; on, the basis names the index and the weeks, or why there is none."""
    if not beta_against_home_index():
        beta = compute_point_in_time_beta(ticker, as_of_date)
        return beta, ("OLS_VS_SPY_DAILY" if beta is not None else PROVENANCE_UNAVAILABLE), ""
    from .listings import HOME_INDEX_BY_COUNTRY
    home = HOME_INDEX_BY_COUNTRY.get(country or "")
    if home is None:
        return None, PROVENANCE_UNAVAILABLE, f"no home index is known for a listing in {country or 'an unknown country'}"
    symbol, name = home
    if symbol == "SPY":
        # A US listing's home index is the benchmark the beta always had: the
        # beta, its provenance and its line are the ones read without the
        # switch, so turning it on changes listings elsewhere only.
        beta = compute_point_in_time_beta(ticker, as_of_date)
        return beta, ("OLS_VS_SPY_DAILY" if beta is not None else PROVENANCE_UNAVAILABLE), ""
    beta, returns = _daily_beta(ticker, symbol, as_of_date)
    if beta is None:
        return None, PROVENANCE_UNAVAILABLE, (f"{returns} daily returns against the {name} by the date, too short a "
                                              f"history for a beta ({_DAILY_BETA_MIN_RETURNS} at least)")
    return beta, PROVENANCE_BETA_HOME_INDEX, (f"against the {name} ({symbol}), from {returns} daily returns over the "
                                              f"year to the date")


def estimate_point_in_time_wacc(
    beta: Optional[float],
    total_debt: Optional[float],
    market_cap: Optional[float],
    as_of_date: str,
    interest_expense: Optional[float] = None,
    tax_rate: Optional[float] = None,
) -> Optional[float]:
    """The WACC in percent (estimate_point_in_time_wacc_detail), or None."""
    detail = estimate_point_in_time_wacc_detail(beta, total_debt, market_cap, as_of_date, interest_expense, tax_rate)
    return detail["wacc_pct"] if detail is not None else None


def estimate_point_in_time_wacc_detail(
    beta: Optional[float],
    total_debt: Optional[float],
    market_cap: Optional[float],
    as_of_date: str,
    interest_expense: Optional[float] = None,
    tax_rate: Optional[float] = None,
    tax_basis: str = "",
) -> Optional[Dict[str, Any]]:
    """The WACC's components and basis line (wacc_detail_or_reason), or None."""
    return wacc_detail_or_reason(beta, total_debt, market_cap, as_of_date, interest_expense, tax_rate,
                                 tax_basis)[0]


def wacc_detail_or_reason(
    beta: Optional[float],
    total_debt: Optional[float],
    market_cap: Optional[float],
    as_of_date: str,
    interest_expense: Optional[float] = None,
    tax_rate: Optional[float] = None,
    tax_basis: str = "",
    beta_basis: str = "",
) -> Tuple[Optional[Dict[str, Any]], str]:
    """
    CAPM-based point-in-time WACC, with every component and a one-line
    "basis" saying how it was built:
      market_risk_premium = index_average_return - risk_free_rate
      cost_of_equity = max(risk_free_rate + beta * market_risk_premium, risk_free_rate)
      cost_of_debt   = interest_expense / total_debt
      wacc = E/(E+D)*cost_of_equity + D/(E+D)*cost_of_debt*(1-tax_rate)

    The premium is Homm's (course-pdf-11 S6.1): "Die Marktrisikoprämie ergibt
    sich aus dem historischen durchschnittlichen Anlageerfolg eines Indexes
    ... abzüglich der Verzinsung einer risikofreien Anlage", the risk-free
    rate being "die Verzinsung einer langjährigen sicheren Staatsanleihe".
    The floor is his too (S2): "Die geforderte Rendite sollte mindestens der
    Verzinsung von weitgehend risikolosen Staatsanleihen entsprechen, wie
    beispielsweise der Verzinsung von zehnjährigen US-Staatsanleihen".

    Returns None -- never a stand-in figure -- when any input the formula
    actually needs was not measured (None is "not measured" for every
    optional argument; nothing here has a default value standing in for data):
      - the risk-free rate (FRED DGS10 fetch failed or no observation);
      - beta (the real OLS beta);
      - total_debt (a measured 0.0 means an all-equity company, for which
        the debt leg, and so interest expense and the tax rate, drop out);
      - for a company WITH debt: a positive equity weight (market_cap), a
        positive interest expense (cost of debt) and the filer's tax rate
        (compute_point_in_time_tax_rate; `tax_basis` names it in the basis
        line when it is not the effective rate).

    Returned as (detail, "") or (None, the input that was missing) --
    every None used to be silent, so a report could say only "WACC
    UNAVAILABLE" (2026-10-16).

    History: the interest-expense leg used to fall back to "risk-free + 200bp"
    whenever interest expense was missing, the measured cost of debt was
    capped at 20%, and the tax shield used a fixed 21% for every filer.
    """
    if beta is None:
        return None, "no beta was measured from the price history to the date"
    if total_debt is None:
        return None, "total debt was not measured"
    rf = get_point_in_time_risk_free_rate(as_of_date)
    if rf is None:
        return None, "the 10-year Treasury yield was not available at the date"
    from . import macro_regime
    index = macro_regime.get_point_in_time_index_average_return(as_of_date)
    if index is None:
        return None, "the S&P composite's average total return (the market risk premium) was not available"
    mrp = index["annual_return"] - rf
    cost_of_equity = max(rf + beta * mrp, rf)
    equity_basis = (f"cost of equity {cost_of_equity * 100:.2f}% = 10-year Treasury {rf * 100:.2f}% + beta "
                    f"{beta:.2f}{f' ({beta_basis})' if beta_basis else ''} x market risk premium {mrp * 100:.2f}% "
                    f"(the S&P composite's average total "
                    f"return {index['annual_return'] * 100:.2f}% a year, {index['first'][:7]} to "
                    f"{index['through'][:7]}, less the 10-year yield; course-pdf-11 S6.1)"
                    + (", floored at the 10-year yield (S2)" if cost_of_equity == rf and beta * mrp < 0 else ""))
    detail: Dict[str, Any] = {"risk_free_rate": rf, "index_average_return": index["annual_return"],
                              "market_risk_premium": mrp, "beta": beta, "cost_of_equity": cost_of_equity}

    if total_debt < 0:
        return None, "total debt was measured below zero"
    if total_debt == 0:
        return {**detail, "wacc_pct": round(cost_of_equity * 100.0, 2),
                "basis": f"WACC = {equity_basis}; no debt"}, ""

    if market_cap is None or market_cap <= 0:
        return None, "no market value of equity was measured (price x a share count on the same basis)"
    if interest_expense is None or interest_expense <= 0:
        return None, "the company has debt but no interest expense was measured (the cost of debt)"
    if tax_rate is None:
        return None, (f"the company has debt but no tax rate was measured for its tax shield"
                      + (f" ({tax_basis})" if tax_basis else ""))
    cost_of_debt = interest_expense / total_debt

    total_cap = market_cap + total_debt
    e_w, d_w = market_cap / total_cap, total_debt / total_cap
    wacc = e_w * cost_of_equity + d_w * cost_of_debt * (1.0 - tax_rate)
    tax_note = f" ({tax_basis})" if tax_basis else ""
    return {**detail, "cost_of_debt": cost_of_debt, "equity_weight": e_w, "wacc_pct": round(wacc * 100.0, 2),
            "basis": (f"WACC {wacc * 100:.2f}%: {equity_basis}; cost of debt {cost_of_debt * 100:.2f}% "
                      f"(interest expense over debt) less tax at {tax_rate * 100:.1f}%{tax_note}; weights at "
                      f"market value, equity {e_w * 100:.1f}% / debt {d_w * 100:.1f}%")}, ""


def _effective_tax_rate_or_reason(ticker: str, as_of_date: str) -> Tuple[Optional[float], str, Optional[str]]:
    """(rate, why it is None, the fiscal-year end it was read for).

    The filer's measured effective tax rate (income tax expense / pretax
    income, as a fraction) for its latest fiscal year filed by as_of_date,
    both lines anchored to that year's revenue period-end date. Built for the
    WACC tax shield (estimate_point_in_time_wacc's `tax_rate`).

    None when either line is untagged, when pretax income is not positive
    (a loss-maker has no effective rate), or when the ratio falls outside
    [0, 1] (a net tax benefit or a charge above pretax income is not a rate
    the tax-shield formula can use). ENGINEERING JUDGMENT: that [0, 1]
    validity domain; outside it the answer is "not computable", never a
    substituted rate.
    """
    fetcher = SECEDGARFetcher()
    as_of_year = int(as_of_date[:4])
    revenue_fact = _annual_revenue_fact(fetcher, ticker, as_of_year, as_of_date)
    if revenue_fact is None:
        return None, "no fiscal year's revenue was filed by the date to anchor it to", None
    end = revenue_fact.get("end")
    tax = fetcher.find_annual_fact(ticker, _XBRL_CONCEPT_MAP["income_tax_expense"], as_of_year, required_end_date=end, as_of_date=as_of_date)
    pretax = fetcher.find_annual_fact(ticker, _XBRL_CONCEPT_MAP["pretax_income"], as_of_year, required_end_date=end, as_of_date=as_of_date)
    if tax is None or pretax is None:
        return None, "its income tax or pre-tax income is not tagged for that year", end
    pretax_val = float(pretax["val"])
    if pretax_val <= 0:
        return None, "a pre-tax loss", end
    rate = float(tax["val"]) / pretax_val
    if rate < 0.0:
        return None, "a net tax benefit", end
    if rate > 1.0:
        return None, "tax above pre-tax income", end
    return round(rate, 4), "", end


# The rate a tax note's reconciliation starts from: the US federal statutory
# rate (us-gaap) or the applicable rate (IFRS, IAS 12.81(c)).
_STATUTORY_TAX_RATE_TAGS = ["EffectiveIncomeTaxRateReconciliationAtFederalStatutoryIncomeTaxRate",
                            "ApplicableTaxRate"]
# The same reconciliation's first line as an amount: the tax pre-tax income
# would bear at that rate (us-gaap; IFRS, IAS 12.81(c)).
_STATUTORY_TAX_AMOUNT_TAGS = ["IncomeTaxReconciliationIncomeTaxExpenseBenefitAtFederalStatutoryIncomeTaxRate",
                              "TaxExpenseIncomeAtApplicableTaxRate"]


def compute_point_in_time_tax_rate(ticker: str, as_of_date: str) -> Tuple[Optional[float], str]:
    """The tax rate for the WACC's tax shield and the DCF's operating tax,
    with how it was read: (rate, basis).

    His theory defines the rate as the corporate tax rate and says where to
    find it: "tc : Unternehmenssteuerrate in %" ... "Allerdings steht in den
    Fussnoten des Geschaeftsberichts in der Regel eine Angabe zur
    (durchschnittlichen) Steuerrate" (course-pdf-11.pdf p.9). The effective
    rate (tax expense over pre-tax income) is that average rate, and is used
    wherever it can be read; the basis is then "" (the texts already call it
    the tax rate). It cannot be read where the filer tags no pre-tax income
    or tax line for the year under a standard name, and after a pre-tax loss
    or a net tax benefit it is not a rate at all -- of the six case studies, one filer's latest tax line was a
    recovery and another's years were losses -- and until 2026-10-16 such
    filers got no WACC and no DCF. The tax note
    still states the corporate rate its reconciliation starts from; that
    filed rate is used then, for the same fiscal year, and the basis says so.
    (None, why) when neither is filed by the date.
    """
    rate, why, end = _effective_tax_rate_or_reason(ticker, as_of_date)
    if rate is not None:
        return rate, ""
    if end is None:
        return None, f"no tax rate: {why}"
    fetcher = SECEDGARFetcher()
    stat = fetcher.find_annual_fact(ticker, _STATUTORY_TAX_RATE_TAGS, int(as_of_date[:4]), required_end_date=end,
                                    as_of_date=as_of_date)
    try:
        stat_val = float(stat["val"]) if stat is not None else None
    except (TypeError, ValueError):
        stat_val = None
    # A reconciliation that starts from a pre-tax loss may state the rate as a
    # benefit (-0.21): the same rate, signed (2026-11-13).
    if stat_val is not None and -1.0 < stat_val < 0.0:
        stat_val = -stat_val
    if stat is not None and stat_val is not None and 0.0 < stat_val < 1.0:
        return round(stat_val, 4), (f"the statutory rate its tax note states for the fiscal year to {end} "
                                    f"({stat.get('_concept')}, {stat.get('form')} filed {stat.get('filed')}); no "
                                    f"effective rate for that year: {why}")
    # Where the note states the tax at the statutory rate as an amount only
    # (2026-11-13; Duke, Chevron and AT&T at 2021-06-30), the rate is that
    # amount over the same year's pre-tax income -- the line the
    # reconciliation applies it to; the signs cancel after a loss.
    amount = fetcher.find_annual_fact(ticker, _STATUTORY_TAX_AMOUNT_TAGS, int(as_of_date[:4]), required_end_date=end,
                                      as_of_date=as_of_date)
    pretax = fetcher.find_annual_fact(ticker, _XBRL_CONCEPT_MAP["pretax_income"], int(as_of_date[:4]),
                                      required_end_date=end, as_of_date=as_of_date)
    try:
        implied = float(amount["val"]) / float(pretax["val"]) if amount is not None and pretax is not None else None
    except (TypeError, ValueError, ZeroDivisionError):
        implied = None
    if amount is not None and implied is not None and 0.0 < implied < 1.0:
        return round(implied, 4), (f"the statutory rate its tax note applies for the fiscal year to {end}: its tax "
                                   f"at that rate over its pre-tax income ({amount.get('_concept')}, "
                                   f"{amount.get('form')} filed {amount.get('filed')}); no effective rate for that "
                                   f"year: {why}")
    return None, (f"no tax rate: no effective rate for the fiscal year to {end} ({why}) and no "
                  f"statutory rate is tagged in its tax note by the date")


# ---------------------------------------------------------------------------
# Point-in-time financial statement snapshot from real SEC EDGAR XBRL data
# ---------------------------------------------------------------------------

# XBRL concept candidates, in priority order, for each field we need.
_XBRL_CONCEPT_MAP: Dict[str, List[str]] = {
    "total_revenue": [
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "SalesRevenueNet",
        "SalesRevenueGoodsNet",  # pre-2018 tag used by consumer-goods filers (e.g. KO/Coca-Cola FY2012-2017) -- distinct from SalesRevenueNet, verified against live SEC EDGAR data
        "Revenue",  # bare IFRS tag used by foreign private issuers (e.g. CCJ/Cameco) -- absent from the map meant every IFRS filer using this tag fell straight to the yfinance fallback
    ],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss", "ProfitLossFromOperatingActivities"],
    # Fix-Design Phase 3, Factor 6 (Industry Success Factors) rebuild's
    # real R&D-intensity barrier-to-entry proxy -- genuinely missing from
    # this map before (research_and_development on FinancialStatementData
    # existed but no fetch path ever populated it, see the field's own
    # comment in src/dal/models.py). ResearchAndDevelopmentExpense is the
    # standard US-GAAP tag; the "ExcludingAcquiredInProcessCost" variant is
    # used by some filers (biotech/pharma acquirers) that break out
    # in-process R&D charges separately.
    "research_and_development": ["ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    # Fix-Design Phase 6 (open_capex_xbrl_alias_gap.md): live-verified against
    # SEC EDGAR that some filers (e.g. LMT) stop tagging capex under
    # PaymentsToAcquirePropertyPlantAndEquipment after their FY2012 10-K and
    # switch to PaymentsToAcquireProductiveAssets starting with the FY2013
    # 10-K (which restates FY2011-2013), continuing through present filings.
    # Without this alias, capex silently resolved to 0.0 (via the `or 0.0`
    # fallback below) for every post-switch as_of_date, making
    # free_cash_flow == operating_cash_flow (overstated ~18% for LMT FY2015).
    # Both consumers of this map entry already merge across every alias, so
    # adding the alias here is sufficient -- no other code change needed. The
    # two consumers pick differently on an overlap year, though: find_annual_fact
    # (point-in-time path) compares fiscal years and ties go to the first-listed
    # alias; _merged_annual_xbrl_series (historical-series/Factor 17 path) has
    # no as-of-cutoff concept at all -- it just takes the first alias in list
    # order that has a fact for a given period-end date. Both correctly keep
    # picking the pre-2013 PaymentsToAcquirePropertyPlantAndEquipment tag for
    # pre-switch years since it's listed first, only falling through to
    # PaymentsToAcquireProductiveAssets once the older tag has no more facts at
    # all. Adversarial review (2026-08-21) found this shared "first-alias-wins
    # on overlap" tie-break can pick a materially different value for a filer
    # that reports both tags with genuinely different real numbers for the same
    # year (confirmed live for GE, driven by a 2023-24 spinoff restatement) --
    # not a bug in this fix (neither alias is ever double-counted, and it
    # doesn't misfire for LMT), but see open_capex_xbrl_tag_overlap_risk_gap.md
    # for the residual risk this leaves for other filers, tracked separately.
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsForCapitalImprovements", "PaymentsToAcquireProductiveAssets"],
    "total_assets": ["Assets"],
    "total_liabilities": ["Liabilities"],
    "total_debt_lt": ["LongTermDebtNoncurrent", "LongTermDebt"],
    "total_debt_st": ["ShortTermBorrowings", "DebtCurrent", "LongTermDebtCurrent"],
    # The closing balance of the cash-flow statement, including restricted
    # cash, is where several filers moved their cash (3M, P&G, Intel by 2021);
    # after the balance-sheet tag, so a filer's own unrestricted figure wins
    # on its date (2026-10-17).
    "cash_and_equivalents": ["CashAndCashEquivalentsAtCarryingValue",
                             "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
                             "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsIncludingDisposalGroupAndDiscontinuedOperations"],
    # Securities a filer holds beside its cash (2026-10-17): net debt is debt
    # less both, and operating working capital excludes both.
    "short_term_investments": ["ShortTermInvestments", "MarketableSecuritiesCurrent",
                               "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "AvailableForSaleSecuritiesCurrent"],
    "cash_and_short_term_investments": ["CashCashEquivalentsAndShortTermInvestments"],
    # The rest of the bridge from enterprise value to equity (2026-11-13; the
    # model fields' comment says why each belongs there). A total before its
    # components: at one date the earlier tag in the list wins.
    "noncurrent_marketable_securities": ["MarketableSecuritiesNoncurrent",
                                         "AvailableForSaleSecuritiesDebtSecuritiesNoncurrent",
                                         "HeldToMaturitySecuritiesNoncurrent", "AvailableForSaleSecuritiesNoncurrent"],
    "preferred_stock": ["PreferredStockValue", "PreferredStockValueOutstanding"],
    "noncontrolling_interest": ["MinorityInterest"],
    "retained_earnings": ["RetainedEarningsAccumulatedDeficit"],
    # InterestAndDebtExpense (interest plus debt-cost amortization) is the
    # income-statement line of filers that tag no InterestExpense -- Boeing and
    # Northrop Grumman at 2021-02-11 (2026-10-16); last, so it never displaces
    # a filer's own InterestExpense.
    "interest_expense": ["InterestExpense", "InterestExpenseDebt", "InterestAndDebtExpense"],
    # Income tax expense and pretax income (added 2026-09-26, live-verified on
    # LMT, AAPL, KO, WMT, GM, NVDA, ATEC for us-gaap; the IFRS names are in
    # _IFRS_CONCEPT_ALIASES below, verified on CCJ and OTLY). They replace a
    # fixed 21% tax rate in NOPAT and in the WACC tax shield.
    "income_tax_expense": ["IncomeTaxExpenseBenefit"],
    "pretax_income": [
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
    ],
    "current_assets": ["AssetsCurrent"],
    "current_liabilities": ["LiabilitiesCurrent"],
    # Fix-Design Phase 6 (open_shares_outstanding_xbrl_scale_gap.md): the first
    # two are real instant/point-in-time share-count concepts and stay tried
    # first. The last two are real FLOW/weighted-average concepts (not
    # instant), added as a fallback tier for filers where neither instant
    # concept has a plausible fact for the requested period -- see
    # fetch_point_in_time_shares_outstanding's plausibility cross-check below,
    # which is what makes it safe to add a less-precise concept type here
    # without silently accepting a wrong-scale value from it either.
    "shares_outstanding": [
        "CommonStockSharesOutstanding",
        "EntityCommonStockSharesOutstanding",
        "WeightedAverageNumberOfShareOutstandingBasicAndDiluted",
        "WeightedAverageNumberOfSharesOutstandingBasic",
    ],
    # Fix-Design Phase 6 (open_dividend_coverage_data_gaps.md): this concept
    # was already defined here but never actually wired into either real
    # fetch path -- total_dividends_paid stayed a dead 0.0 field. MLP/
    # partnership alias added alongside the existing corporate-dividend
    # ones (verified live against EPD's real SEC EDGAR company facts JSON).
    # ADVERSARIAL-REVIEW FINDING: "PartnersCapitalAccountDistributions" was
    # originally also added here as a second MLP alias, and -- when that
    # first version competed on find_annual_fact's normal cross-alias
    # recency tie-break -- caused a live-reproduced 53.6% overstatement for
    # PAA's real FY2016 distributions (the wrong, broader concept won over
    # the correct narrower one once a later filing restated it). Demoting
    # it to a true "last resort" (tried only when this whole list has zero
    # candidates) fixed PAA, but STILL produced a confirmed wrong value for
    # a second real ticker: Sunoco LP's (SUN) real FY2018 period has no
    # DistributionMadeToLimitedPartnerCashDistributionsPaid fact at all
    # before fy=2019 (filed 2020-02-21), so the last-resort path fired --
    # and PartnersCapitalAccountDistributions reports a real but
    # wrong-scope $2,000,000 for that filer/period (SUN's own real
    # distributions were ~$383M, confirmed via a later filing's restated
    # DistributionMadeToLimitedPartnerCashDistributionsPaid fact for the
    # identical period) -- a ~190x understatement, presented with the same
    # fully-trusted SEC_EDGAR_XBRL provenance as a correct figure.
    # Live-verified that EPD (the course's own case-study ticker this alias
    # was originally added for) resolves correctly via
    # DistributionMadeToLimitedPartnerCashDistributionsPaid ALONE at both
    # of its real course-cited dates (2020-04-01, 2022-05-15) -- the
    # PartnersCapitalAccountDistributions alias was never actually needed
    # for EPD's own real goal, only for hypothetical other MLP coverage
    # this fix never confirmed a genuine need for. Given a confirmed real
    # harm (twice, in two different roles) and no confirmed real benefit,
    # it's excluded entirely rather than kept even as a last resort.
    "dividends_paid": [
        "PaymentsOfDividends", "PaymentsOfDividendsCommonStock",
        "DistributionMadeToLimitedPartnerCashDistributionsPaid",
    ],
    # Beneish M-Score inputs (Fix-Design Phase 3, Factor 19) not otherwise needed elsewhere.
    "receivables": ["AccountsReceivableNetCurrent", "ReceivablesNetCurrent"],
    "ppe": ["PropertyPlantAndEquipmentNet"],
    "depreciation_amortization": ["DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet", "DepreciationAndAmortization"],
    # The part of D&A that writes off acquired intangibles (2026-10-17): capex
    # never replaces it, so the DCF's terminal year matches capex against D&A
    # less this (Amgen at 2021-02-11: 2,800m of its 3,601m).
    "amortization_of_intangibles": ["AmortizationOfIntangibleAssets"],
    # Depreciation of tangible assets alone (2026-11-13): with the amortization
    # of intangibles it makes D&A for a year that has no combined tag.
    "depreciation": ["Depreciation"],
    "sga_expense": ["SellingGeneralAndAdministrativeExpense"],
    # Fix-Design Phase 4, Item 8: ASSET_PLAY hidden-asset sub-tests 3 and 4
    # of 5 (course-pdf-32.pdf S3.7 -- see FinancialStatementData's own
    # docstrings on these two fields in src/dal/models.py for the full
    # citation). Both tags verified live against real SEC EDGAR company-facts
    # data before use (never guessed) -- EquityMethodInvestments confirmed
    # populated for GM/F/CVX/KO/GE/T; RealEstateInvestmentPropertyNet
    # confirmed populated for O/SPG/PLD (REITs). RealEstateInvestmentPropertyAtCost
    # is a real secondary alias (gross, pre-depreciation) used as a fallback
    # for filers that tag the gross figure instead of net.
    "equity_method_investments": ["EquityMethodInvestments"],
    "real_estate_investment_property_net": ["RealEstateInvestmentPropertyNet", "RealEstateInvestmentPropertyAtCost"],
}

# ---------------------------------------------------------------------------
# IFRS TAXONOMY ALIASES (added 2026-09-01)
#
# Of this project's six calibration cases, TWO file under IFRS and carry no
# us-gaap facts whatsoever: CCJ (40-F) and OTLY (20-F). Verified directly
# against their live SEC company-facts endpoints -- 250 and 228 `ifrs-full`
# concepts respectively, and ZERO us-gaap ones. Every lookup in the map above
# therefore missed for both filers, which is why their Beneish M-Score sat on
# the -2.45 UNAVAILABLE sentinel, their cost structure fell back to
# EQUAL_SPLIT, and Factor 11 could not reach EV/EBITDA for a mining producer.
# The data was never absent; the map spoke only one taxonomy.
#
# No plumbing change is needed: sec_edgar.py::extract_xbrl_concept_series
# already merges the `ifrs-full` taxonomy into the dict it searches. Only the
# concept NAMES were missing, so these are appended to the existing us-gaap
# lists -- us-gaap names stay FIRST, preserving the established first-alias-wins
# tie-break for the domestic filers that are the common case.
#
# Every name below was confirmed present on CCJ and/or OTLY before being added,
# never guessed (the same live-verification rule the capex and equity-method
# aliases above were added under).
# ---------------------------------------------------------------------------
_IFRS_CONCEPT_ALIASES: Dict[str, List[str]] = {
    # One case study's 40-F tags its CAD 391M of short-term deposits at
    # 2018-12-31 under this element (2026-10-17).
    "short_term_investments": ["ShorttermDepositsNotClassifiedAsCashEquivalents"],
    "total_revenue": ["Revenue", "RevenueFromContractsWithCustomers"],
    "cost_of_revenue": ["CostOfSales"],
    "gross_profit": ["GrossProfit"],
    "operating_income": ["ProfitLossFromOperatingActivities"],
    "net_income": ["ProfitLoss", "ProfitLossAttributableToOwnersOfParent"],
    "total_assets": ["Assets"],
    "total_liabilities": ["Liabilities"],
    "current_assets": ["CurrentAssets"],
    "current_liabilities": ["CurrentLiabilities"],
    "cash_and_equivalents": ["CashAndCashEquivalents"],
    "retained_earnings": ["RetainedEarnings"],
    "interest_expense": ["FinanceCosts"],
    "income_tax_expense": ["IncomeTaxExpenseContinuingOperations"],
    "pretax_income": ["ProfitLossBeforeTax"],
    "receivables": ["CurrentTradeReceivables", "TradeAndOtherCurrentReceivables"],
    "ppe": ["PropertyPlantAndEquipment"],
    "depreciation_amortization": ["DepreciationAndAmortisationExpense"],
    "sga_expense": ["AdministrativeExpense"],
    "operating_cash_flow": ["CashFlowsFromUsedInOperatingActivities"],
    "research_and_development": ["ResearchAndDevelopmentExpense"],
    "capex": ["PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"],
    "shares_outstanding": ["NumberOfSharesOutstanding", "WeightedAverageShares"],
    # Debt. Without these, total_debt stays 0.0/UNAVAILABLE for an IFRS filer,
    # which makes ev_provenance_real False, which makes ev_to_ebitda None, which
    # makes Factor 11 fall back from its sector-preferred EV/EBITDA to P/S. That
    # chain is why CCJ -- a mining producer at a cyclical trough -- was priced as
    # a +20.7% premium to peers on P/S where Homm reads a discount and scores 7
    # against the engine's 4.
    "total_debt_lt": ["NoncurrentPortionOfNoncurrentBorrowings", "Borrowings", "LongtermBorrowings"],
    "total_debt_st": ["CurrentPortionOfLongtermBorrowings", "ShorttermBorrowings", "CurrentBorrowings"],
    "dividends_paid": ["DividendsPaidClassifiedAsFinancingActivities", "DividendsPaid"],
    # CCJ tags no bare `Liabilities` at all -- only CurrentLiabilities and
    # NoncurrentLiabilities. Those two are summed by
    # _ifrs_derived_total_liabilities_series below rather than being listed
    # here, since neither alone is the total.
    "current_liabilities_ifrs_only": ["CurrentLiabilities"],
    "noncurrent_liabilities_ifrs_only": ["NoncurrentLiabilities"],
    "equity_ifrs_only": ["Equity", "EquityAttributableToOwnersOfParent"],
    "noncontrolling_interest": ["NoncontrollingInterests"],
}

# `cost_of_revenue` had NO entry in the us-gaap map at all, which blocked the
# Beneish GMI term and Factor 8's real cost-structure split for EVERY filer,
# domestic ones included. Added here alongside the IFRS work since both feed
# the same consumers.
_XBRL_CONCEPT_MAP.setdefault("cost_of_revenue", [])
for _c in ("CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold",
           "CostOfServices", "CostOfRevenueFromContractWithCustomerExcludingAssessedTax"):
    if _c not in _XBRL_CONCEPT_MAP["cost_of_revenue"]:
        _XBRL_CONCEPT_MAP["cost_of_revenue"].append(_c)

for _key, _concepts in _IFRS_CONCEPT_ALIASES.items():
    _existing = _XBRL_CONCEPT_MAP.setdefault(_key, [])
    for _c in _concepts:
        if _c not in _existing:
            _existing.append(_c)


# Duration ("flow") concepts — revenue, operating income, net income,
# operating cash flow, capex, interest expense, dividends paid — MUST all be
# pulled from the same period length, or ratios built from them (margins,
# ROIC) become nonsensical (e.g. a quarterly revenue denominator paired with
# an annual operating-income numerator can produce an operating margin over
# 100%). `annual_only=True` (SECEDGARFetcher.extract_xbrl_concept) restricts
# these to genuine full-fiscal-year figures via fp=="FY" + real ~365-day
# span — not just `form`, which SEC XBRL data shows is not a reliable proxy
# for duration on its own. Balance-sheet ("stock") concepts — assets,
# liabilities, debt, cash, retained earnings, shares outstanding — are
# point-in-time snapshots with no such risk and use the freshest available
# filing.


def _extract_point_in_time_value(
    fetcher: SECEDGARFetcher, ticker: str, concepts: List[str], as_of_year: int, annual_only: bool = False,
    as_of_date: Optional[str] = None,
) -> Optional[float]:
    for concept in concepts:
        res = fetcher.extract_xbrl_concept(ticker, concept, as_of_year=as_of_year, as_of_date=as_of_date, annual_only=annual_only)
        if res is not None:
            return res[0]
    return None


def _point_in_time_total_debt(fetcher: SECEDGARFetcher, ticker: str, as_of_year: int, as_of_date: str,
                              currency: Optional[str]) -> Tuple[Optional[float], Optional[str], str]:
    """(total debt, its balance-sheet date, how it was composed) or (None, None, why):
    _point_in_time_debt_parts without the current part."""
    return _point_in_time_debt_parts(fetcher, ticker, as_of_year, as_of_date, currency)[:3]


# Debt tags beyond the plain family (2026-11-13), each read at the debt's one
# date and combined by its taxonomy definition (reports/plan_2026-11-13_open_
# fixes.md, item 2a; reports/measure_2026-11-11/PLAN_data_fixes.md).
# ShortTermBorrowings is "debt having initial terms less than one year"; a
# filer that tags no such total but its parts -- commercial paper, other
# short-term borrowings, bank and non-bank loans -- has their sum.
_SHORT_TERM_DEBT_PARTS = {"CommercialPaper": "commercial paper",
                          "OtherShortTermBorrowings": "other short-term borrowings",
                          "ShortTermBankLoansAndNotesPayable": "short-term bank loans",
                          "ShortTermNonBankLoansAndNotesPayable": "short-term non-bank loans"}
# Parts of the long-term debt due within a year that are not its total
# (LongTermDebtCurrent): tagged without the total they show the maturities
# exist, not how much they are.
_CURRENT_MATURITY_PARTS = ["OtherLongTermDebtCurrent", "SecuredDebtCurrent", "UnsecuredDebtCurrent",
                           "ConvertibleNotesPayableCurrent", "ConvertibleDebtCurrent", "LongTermNotesPayableCurrent"]
# The maturity table's principal due in the next fiscal year: at a fiscal
# year's end, the maturities due within a year (principal, not carrying
# value). Read from annual reports only -- in a quarter it is the next fiscal
# year, not the next twelve months.
_MATURITY_YEAR_ONE = "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths"
# A filer's own line for debt and finance-lease obligations together:
# noncurrent, current, and including current maturities.
_DEBT_AND_LEASE = ["LongTermDebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsCurrent",
                   "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities"]
# Finance-lease liabilities tagged apart (ASC 842; capital leases before it).
_FINANCE_LEASE_NONCURRENT = ["FinanceLeaseLiabilityNoncurrent", "CapitalLeaseObligationsNoncurrent"]
_FINANCE_LEASE_CURRENT = ["FinanceLeaseLiabilityCurrent", "CapitalLeaseObligationsCurrent"]
# All long-term debt including current maturities, plus short-term debt.
_DEBT_COMBINED = "DebtLongtermAndShorttermCombinedAmount"
# IFRS (ifrs-full): the current total of borrowings, and lease liabilities (IFRS 16
# puts every lessee lease on the balance sheet; option B counts them as debt).
_IFRS_CURRENT_BORROWINGS_TOTAL = "CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings"
_IFRS_LEASES = ["LeaseLiabilities", "NoncurrentLeaseLiabilities", "CurrentLeaseLiabilities"]
_DEBT_TAGS = list(dict.fromkeys(
    _XBRL_CONCEPT_MAP["total_debt_lt"] + _XBRL_CONCEPT_MAP["total_debt_st"] + list(_SHORT_TERM_DEBT_PARTS)
    + _CURRENT_MATURITY_PARTS + _DEBT_AND_LEASE + _FINANCE_LEASE_NONCURRENT + _FINANCE_LEASE_CURRENT
    + [_DEBT_COMBINED, _IFRS_CURRENT_BORROWINGS_TOTAL] + _IFRS_LEASES))
# The tags that date a debt figure: a long-term total of some family.
_DEBT_LONG_TAGS = {c.lower() for c in _XBRL_CONCEPT_MAP["total_debt_lt"] + _DEBT_AND_LEASE + [_DEBT_COMBINED]}


def _compose_debt(at: Dict[str, float], day: str) -> Tuple[Optional[float], str, Optional[float]]:
    """(total debt, how it was composed, the part due within a year) or (None,
    why, None), from a filer's debt tags at one balance-sheet date `day`
    ({lowercased tag: value}), each combined by what it is.

    Finance leases count as debt (user decision 2026-11-13, option B of
    PLAN_data_fixes.md section 3): they bear interest -- the gearing counts
    "nur zinstragende Verbindlichkeiten" (course-pdf-11 p.19) -- and the free
    cash flow never deducts their payments. Operating leases do not: their
    cost is inside operating income.

    1. The plain family. LongTermDebtNoncurrent + DebtCurrent (all current
       debt, current finance leases included); or + the current maturities
       (LongTermDebtCurrent, else LongTermDebt less its noncurrent part) and
       the short-term borrowings outside them (ShortTermBorrowings, else its
       tagged parts -- only beside the noncurrent figure, which cannot hold
       them; LongTermDebt can). Maturities not tagged as a total are not zero: at a
       fiscal year's end the maturity table's year-one principal is used where
       the short-term line is too small to hold it; a part of them tagged
       without the total, where the short-term line cannot hold that part,
       leaves the total unknown. A short-term line at least as large as the
       evidence of maturities is read as holding them (some filers tag their
       one current-debt line as ShortTermBorrowings -- the total only: commercial
       paper or a bank loan holds no maturities). LongTermDebt includes
       its current maturities, so only borrowings outside it are added.
       Finance leases tagged apart are added where no debt-and-lease line of
       the date holds them (DebtCurrent already holds the current ones).
    2. The filer's own debt-and-lease line, where the plain family does not
       compose: noncurrent + DebtCurrent, or + its current part and a
       short-term total. Its parts are not added: a filer that keeps debt and
       leases in one line may keep its commercial paper there too.
    3. The filer's own total of long-term and short-term debt
       (DebtLongtermAndShorttermCombinedAmount), its current part DebtCurrent.
    4. IFRS: one long-term and one current borrowings tag.

    Untouched by any of these and so still wrong or unknown (2026-11-13):
    maturities tagged only per segment outside a fiscal year's end, short-term
    loans tagged under a long-term element (NotesAndLoansPayable is defined as
    long-term), and lines a filer tags under its own extension elements --
    those need the face of the balance sheet (the plan's item 2b)."""
    def g(tag: str) -> Optional[float]:
        return at.get(tag.lower())

    n, t = g("LongTermDebtNoncurrent"), g("LongTermDebt")
    c_all, c_mat = g("DebtCurrent"), g("LongTermDebtCurrent")
    stb = g("ShortTermBorrowings")
    st_parts = [(words, g(tag)) for tag, words in _SHORT_TERM_DEBT_PARTS.items() if g(tag) is not None]
    short: Optional[float]
    if stb is not None:
        short, short_words = stb, "short-term borrowings"
    elif st_parts:
        short, short_words = sum(v for _, v in st_parts if v is not None), " and ".join(w for w, _ in st_parts)
    else:
        short, short_words = None, ""
    lease_line = any(g(c) is not None for c in _DEBT_AND_LEASE)
    fl_n = None if lease_line else next((g(c) for c in _FINANCE_LEASE_NONCURRENT if g(c) is not None), None)
    fl_c = None if lease_line else next((g(c) for c in _FINANCE_LEASE_CURRENT if g(c) is not None), None)

    def _with_leases(total: float, current: Optional[float], basis: str,
                     current_held: bool) -> Tuple[Optional[float], str, Optional[float]]:
        add_c = 0.0 if current_held else (fl_c or 0.0)
        words = [w for w, v in (("finance leases (noncurrent)", fl_n),
                                ("finance leases (current)", None if current_held else fl_c)) if v]
        return (total + (fl_n or 0.0) + add_c, basis + "".join(f" + {w}" for w in words),
                None if current is None else current + add_c)

    # 1. The plain family.
    def _plain() -> Tuple[Optional[float], str, Optional[float]]:
        if n is not None:
            if c_all is not None:
                return _with_leases(n + c_all, c_all, "long-term debt (noncurrent) + all current debt", True)
            mat: Optional[float] = None
            mat_words = ""
            if c_mat is not None:
                mat, mat_words = c_mat, "current maturities"
            elif t is not None and t >= n:
                mat, mat_words = t - n, "current maturities (long-term debt less its noncurrent part)"
            if mat is None:
                year_one = g(_MATURITY_YEAR_ONE)
                parts = [(c, g(c)) for c in _CURRENT_MATURITY_PARTS if g(c)]
                part_sum = sum(v for _, v in parts if v is not None)
                evidence = max(year_one or 0.0, part_sum)
                # Only a ShortTermBorrowings total can be a filer's one
                # current-debt line; its parts (commercial paper, bank loans)
                # are instruments that hold no maturities of long-term debt.
                if stb is not None and evidence <= stb:
                    return _with_leases(n + stb, stb, "long-term debt (noncurrent) + short-term borrowings as tagged "
                                        "(no current maturities tagged apart)", False)
                if year_one is not None and (short is None or year_one > short):
                    mat, mat_words = year_one, "the principal due within the year (its maturity table)"
                elif parts:
                    return None, (f"at {day} the part of its long-term debt due within a year is tagged only in part "
                                  f"({', '.join(c for c, _ in parts)}), not as a total"), None
                else:
                    return None, f"no current debt is tagged at {day}, beside its long-term debt", None
            current = mat + (short or 0.0)
            return _with_leases(n + current, current, f"long-term debt (noncurrent) + {mat_words}"
                                + (f" + {short_words}" if short is not None else ""), False)
        if t is not None:
            if c_all is not None and c_mat is not None:
                return _with_leases(t + c_all - c_mat, c_all, "long-term debt incl. current maturities + the rest of "
                                    "current debt", True)
            if c_all is not None:
                return None, (f"at {day} it tags long-term debt including current maturities and all current "
                              f"debt, but not the maturities themselves: the sum would count them twice"), None
            # Only a ShortTermBorrowings total is added to LongTermDebt: the
            # long-term total may hold commercial paper classified as long-term
            # (its definition says so, and one filer's does), so the parts of
            # short-term borrowings are not added beside it.
            if stb is not None:
                return _with_leases(t + stb, (c_mat + stb) if c_mat is not None else None,
                                    "long-term debt incl. current maturities + short-term borrowings", False)
            if c_mat is not None:
                return _with_leases(t, c_mat, "long-term debt incl. its current maturities", False)
            return None, f"no current debt is tagged at {day}, beside its long-term debt", None
        return None, "", None

    total, how, current = _plain()
    if total is not None:
        return total, how, current
    plain_why = how
    # 2. The filer's own debt-and-lease line.
    ln, lc, lt = (g(c) for c in _DEBT_AND_LEASE)
    if ln is not None:
        if c_all is not None:
            return ln + c_all, "long-term debt and finance leases (noncurrent) + all current debt", c_all
        current_part = lc if lc is not None else ((lt - ln) if lt is not None and lt >= ln else None)
        if current_part is not None:
            current = current_part + (stb or 0.0)
            return (ln + current, "long-term debt and finance leases (noncurrent) + their current part"
                    + (" + short-term borrowings" if stb is not None else ""), current)
        # No current part of the line tagged: a short-term line at least as
        # large as the evidence of maturities holds them (the plain family's
        # reading; a filer tagging LongTermDebtCurrent 0 beside it says so).
        evidence = max(c_mat or 0.0, g(_MATURITY_YEAR_ONE) or 0.0)
        if stb is not None and evidence <= stb and (c_mat is not None or g(_MATURITY_YEAR_ONE) is not None):
            return (ln + stb, "long-term debt and finance leases (noncurrent) + short-term borrowings as tagged "
                    "(no current part tagged apart)", stb)
    if lt is not None:
        return (lt + (stb or 0.0), "long-term debt and finance leases incl. current maturities"
                + (" + short-term borrowings" if stb is not None else ""),
                (lc + (stb or 0.0)) if lc is not None else None)
    # 3. The filer's own total of long-term and short-term debt.
    combined = g(_DEBT_COMBINED)
    if combined is not None:
        return combined, "its total of long-term debt incl. current maturities and short-term debt", c_all
    # 4. IFRS, each tag by its definition (2026-11-13). The first long-term and
    # the first current tag used to be added, so Borrowings -- the total,
    # current and non-current -- plus the current portion counted the current
    # portion twice (Suncor, Canadian Natural, Novo Nordisk, AstraZeneca at 2021).
    # Lease liabilities are added where the borrowings' own parts add up to the
    # total, which shows the leases lie outside it; a filer whose total holds
    # its leases (Suncor's holds the non-current ones) keeps its total.
    total_b = g("Borrowings")
    noncurrent_b = g("NoncurrentPortionOfNoncurrentBorrowings")
    noncurrent_b = noncurrent_b if noncurrent_b is not None else g("LongtermBorrowings")
    cp_b, st_b = g("CurrentPortionOfLongtermBorrowings"), g("ShorttermBorrowings")
    current_parts = [v for v in (cp_b, st_b) if v is not None]
    current_b = g(_IFRS_CURRENT_BORROWINGS_TOTAL)
    if current_b is None:
        current_b = sum(current_parts) if current_parts else g("CurrentBorrowings")
    lease, lease_n, lease_c = g("LeaseLiabilities"), g("NoncurrentLeaseLiabilities"), g("CurrentLeaseLiabilities")
    if lease is None and lease_n is not None and lease_c is not None:
        lease = lease_n + lease_c
    if total_b is not None:
        parts = [v for v in (noncurrent_b, cp_b, st_b) if v is not None]
        if any(v > total_b * 1.005 for v in parts):
            return None, f"at {day} its borrowings tags do not add up (a part above the total)", None
        if noncurrent_b is not None and (current_b is None or current_b > (total_b - noncurrent_b) * 1.005 + 1.0):
            # The current part is the total less the non-current one, by
            # definition, where the current tags claim more (one filer tags the
            # same figure as its current portion and as its short-term debt).
            current_b = total_b - noncurrent_b if total_b >= noncurrent_b else None
        add_lease = lease is not None and bool(parts) and abs(sum(parts) - total_b) <= 0.005 * total_b
        if current_b is None or not add_lease:
            current = current_b
        else:  # the leases' current part is part of the current debt, where it is tagged
            current = current_b + lease_c if lease_c is not None else None
        return (total_b + (lease if add_lease and lease is not None else 0.0),
                "its borrowings, current and non-current" + (" + lease liabilities" if add_lease else
                (" (lease liabilities tagged, not shown to lie outside them)" if lease is not None else "")),
                current)
    if noncurrent_b is not None and current_b is not None:
        return (noncurrent_b + current_b, "long-term borrowings + current borrowings"
                + (" (lease liabilities tagged, not shown to lie outside them)" if lease is not None else ""), current_b)
    if plain_why:
        return None, plain_why, None
    if ln is not None:
        return None, f"no current part is tagged at {day}, beside its long-term debt and finance leases", None
    return None, f"no current borrowings are tagged at {day}, beside its long-term borrowings", None


def _point_in_time_debt_parts(fetcher: SECEDGARFetcher, ticker: str, as_of_year: int, as_of_date: str,
                              currency: Optional[str]
                              ) -> Tuple[Optional[float], Optional[str], str, Optional[float]]:
    """(total debt, its balance-sheet date, how it was composed, the part due
    within a year) or (None, None, why, None). The current part is None where
    the tags do not separate it (LongTermDebt + ShortTermBorrowings: the
    maturities inside LongTermDebt are not stated).

    Every part is read at ONE date -- the latest the filer tags a long-term
    debt figure of any family by as_of_date (plain, debt-and-lease, or its
    combined total) -- and the parts are combined by what each tag is
    (_compose_debt). Measured on five filers at 2021-02-11, noncurrent +
    current equals their own LongTermDebt to the million.

    Until 2026-10-16 each part was the FIRST tag in a list that had any fact,
    however old, and the two had only to share a date: a short-term tag last
    filed in 2017-2019 left Microsoft, Northrop Grumman, Intel, Amgen and
    NextEra with no total debt at 2021-02-11, and Home Depot's 2011 tags --
    both equally stale -- gave its 2021 WACC a 2011 debt. A date more than
    _PER_SHARE_MAX_STALENESS_DAYS before as_of_date is not read either. Until
    2026-11-13 a current part not tagged beside a tagged one was read as zero
    (Caterpillar's USD 9.1bn of maturities, CenterPoint's), commercial paper
    tagged apart was left out (Apple's USD 5bn), and a filer that tags debt
    and finance leases in one line, or only its combined total, had none.
    """
    latest: Dict[str, Tuple[float, str]] = {}

    def _read(concept: str, **kw: Any) -> Optional[Tuple[float, str]]:
        res = fetcher.extract_xbrl_concept(ticker, concept, as_of_year=as_of_year, as_of_date=as_of_date,
                                           with_fact=True, **kw)
        if res is None or res[0] is None:
            return None
        end, unit = res[2].get("end"), res[2].get("unit")
        if not end or (currency is not None and unit != currency):
            return None
        return float(res[0]), end

    for concept in _DEBT_TAGS:
        hit = _read(concept)
        if hit is not None:
            latest[concept.lower()] = hit
    year_one = _read(_MATURITY_YEAR_ONE, forms=["10-K"])
    if year_one is not None:
        latest[_MATURITY_YEAR_ONE.lower()] = year_one
    long_dates = sorted({end for c, (_, end) in latest.items() if c in _DEBT_LONG_TAGS}, reverse=True)
    if not long_dates:
        return None, None, "no long-term debt figure is tagged by the date", None
    if _days_between(long_dates[0], as_of_date) > _PER_SHARE_MAX_STALENESS_DAYS:
        return None, None, f"its latest long-term debt figure is dated {long_dates[0]}, too old for the date", None
    # The latest date whose tags add up: a filer's quarterly report may carry a
    # long-term figure without the parts that complete it, which its previous
    # balance-sheet date had (2026-11-13). The reason given is the latest date's.
    first_why = ""
    for day in long_dates:
        if _days_between(day, as_of_date) > _PER_SHARE_MAX_STALENESS_DAYS:
            break
        total, how, current = _compose_debt({c: v for c, (v, end) in latest.items() if end == day}, day)
        if total is not None:
            return total, day, how, current
        first_why = first_why or how
    return None, None, first_why, None


def _composed_debt_series(fetcher: SECEDGARFetcher, ticker: str, forms: List[str], as_of_date: Optional[str],
                          unit: Optional[str]) -> Dict[str, float]:
    """{balance-sheet date: total debt} at every date a long-term debt figure
    is tagged in `forms` filed by as_of_date, each composed from that date's
    debt tags by _compose_debt -- the snapshot's rules, so a history and the
    snapshot it is set beside measure the same thing. A date whose tags do not
    compose is left out, never filled."""
    by_date: Dict[str, Dict[str, float]] = {}
    for concept in _DEBT_TAGS:
        series = fetcher.extract_xbrl_concept_series(ticker, concept, forms=forms, as_of_date=as_of_date, unit=unit)
        for d, v in series.items():
            by_date.setdefault(d, {})[concept.lower()] = v
    for d, v in fetcher.extract_xbrl_concept_series(ticker, _MATURITY_YEAR_ONE, forms=["10-K"], as_of_date=as_of_date,
                                                    unit=unit).items():
        by_date.setdefault(d, {})[_MATURITY_YEAR_ONE.lower()] = v
    out: Dict[str, float] = {}
    for d, at in sorted(by_date.items()):
        if not any(c in _DEBT_LONG_TAGS for c in at):
            continue
        total, _, _ = _compose_debt(at, d)
        if total is not None:
            out[d] = total
    return out

def _extract_point_in_time_fact(
    fetcher: SECEDGARFetcher, ticker: str, concepts: List[str], as_of_year: int, annual_only: bool = False,
    as_of_date: Optional[str] = None, currency: Optional[str] = None,
) -> Optional[Tuple[float, Optional[str], Optional[str]]]:
    """(value, period end, unit) of the concept whose latest fact is the most
    recent -- ties to the earlier concept in the list -- or None.

    With `currency`, a concept whose fact is in another unit is skipped: it
    cannot be added to or compared with the snapshot's other amounts. With
    `as_of_date`, a fact ending more than _PER_SHARE_MAX_STALENESS_DAYS before
    it is not read: a balance that old is not the balance at the date.

    Until 2026-10-17 the FIRST concept with any fact won, however old: a cash
    tag last filed for 2017-03-31 (3M), 2018-12-31 (one case study) or 2019-09-30 (P&G)
    was read as their cash at 2021, beside the tag they had moved to.
    """
    best: Optional[Tuple[str, int, float, Optional[str]]] = None
    for order, concept in enumerate(concepts):
        res = fetcher.extract_xbrl_concept(ticker, concept, as_of_year=as_of_year, as_of_date=as_of_date,
                                           annual_only=annual_only, with_fact=True)
        if res is None:
            continue
        end, unit = res[2].get("end"), res[2].get("unit")
        if currency is not None and unit != currency:
            continue
        if as_of_date and end and _days_between(end, as_of_date) > _PER_SHARE_MAX_STALENESS_DAYS:
            continue
        if best is None or (end or "") > best[0]:
            best = (end or "", order, res[0], unit)
    if best is None:
        return None
    return best[2], best[0] or None, best[3]


def _currency_code(unit: Optional[str]) -> Optional[str]:
    """An XBRL monetary unit is an ISO 4217 code ("USD", "CAD"); anything else
    ("USD/shares", "shares", "pure") is not a currency."""
    return unit if isinstance(unit, str) and len(unit) == 3 and unit.isalpha() and unit.isupper() else None


def is_live_date(as_of_date: Optional[str]) -> bool:
    """True when as_of_date means "now": None, or today or later.

    yfinance's financial STATEMENTS carry a fiscal-period end but no filing
    date, and hold the latest (possibly restated) figures. For an analysis dated
    today that is the current record; for a historical date it can be a report
    published after the analysis date. User decision 2026-09-27: statements from
    yfinance are used for live runs only. Dated yfinance series -- prices,
    splits, the dated share-count history -- carry their own dates and are
    unaffected.
    """
    return as_of_date is None or as_of_date[:10] >= datetime.now().strftime("%Y-%m-%d")


def _yfinance_financial_currency(ticker: str) -> Optional[str]:
    """The currency yfinance states its statements are in (info
    "financialCurrency"), or None. Not the trading currency: CCJ trades in USD
    and reports in CAD, SHEL.L trades in pence and reports in USD."""
    from .data_fetcher import _fetch_yfinance_info_with_retry
    info = _fetch_yfinance_info_with_retry(ticker) or {}
    return _currency_code(info.get("financialCurrency"))


def stated_financial_currency(ticker: str) -> Optional[str]:
    """The currency Yahoo states a company reports in (today's statement, which
    a company rarely changes), or None -- for a reader that needs the
    reporting currency where no statement was read at the date."""
    return _yfinance_financial_currency(ticker)


def _yfinance_balance_sheet_rows(ticker: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """
    The cross-source for SEC filers whose XBRL leaves total liabilities, total
    debt or cash untagged (real gaps: WMT, CCJ, AAL, AAON, ABBV for
    liabilities; CCJ's IFRS 40-F for debt and cash). Reads yfinance's latest
    annual balance sheet on or before as_of_date:

        {"date": column date, "currency": stated statement currency,
         "liab": ..., "debt": ..., "cash": ...}   (each row None if absent)

    or None when there is no balance sheet or it states no currency -- an
    amount whose currency is unknown cannot be combined with filed ones.
    Live runs only (is_live_date): yfinance statements carry no filing date.
    Callers tag what they use PROVENANCE_YFINANCE_CROSS_SOURCE and use it only
    when "currency" is the filer's own reporting currency.
    """
    if not is_live_date(as_of_date):
        return None  # undated statements: live runs only (is_live_date)
    try:
        import yfinance as yf
        balance = _statement(yf.Ticker(ticker).get_balance_sheet(freq="yearly"))
    except Exception as e:
        logger.debug(f"yfinance cross-source balance sheet fetch failed for {ticker}: {e}")
        return None
    if balance is None:
        return None

    target_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    dated = [(pe, c) for c in balance.columns if (pe := _period_end(c)) is not None and pe <= target_dt]
    if not dated:
        return None
    period_end, col = max(dated, key=lambda pc: pc[0])
    currency = _yfinance_financial_currency(ticker)
    if currency is None:
        return None

    def _lookup(names):
        for name in names:
            v = _cell(balance, name, col)
            if v is not None:
                return v
        return None

    return {
        "date": period_end.strftime("%Y-%m-%d"),
        "currency": currency,
        "liab": _lookup(("Total Liabilities Net Minority Interest", "Total Liab", "TotalLiabilitiesNetMinorityInterest")),
        "debt": _lookup(("Total Debt", "TotalDebt")),
        "cash": _lookup(("Cash And Cash Equivalents", "CashAndCashEquivalents")),
    }


def _fetch_point_in_time_financials_xbrl_detailed(
    ticker: str, as_of_date: str,
) -> Optional[Tuple[FinancialStatementData, str, Dict[str, str]]]:
    """
    Build a real point-in-time FinancialStatementData snapshot from SEC EDGAR
    XBRL filings, returned with its per-field provenance dict (see
    `field_provs` below). Returns None if the company has no XBRL coverage at all
    (most non-US filers) or insufficient data to compute the core fields —
    the caller should fall back to `fetch_point_in_time_financials_yfinance`
    rather than treat None as "zero revenue."

    Every extraction below is filtered on real SEC filing date, not just
    fiscal year covered -- a fact whose period ended before `as_of_date` can
    still have been FILED after it (a 10-K is typically filed 1-3 months
    after fiscal year end), which fiscal-year-only filtering cannot detect.
    Real look-ahead-bias fix (course-pdf-18.pdf p.15: limits should update
    only after figures are actually published).
    """
    fetcher = SECEDGARFetcher()
    as_of_year = int(as_of_date[:4])

    # Anchor every income-statement line to the SAME fiscal-year end date as
    # revenue — extracting each concept independently (even with
    # annual_only=True) doesn't guarantee they all landed on the identical
    # fiscal year, and mixing e.g. FY2020 revenue with FY2019 operating
    # income silently produces a wrong-but-plausible-looking margin.
    revenue_fact = _annual_revenue_fact(fetcher, ticker, as_of_year, as_of_date)
    if revenue_fact is None or revenue_fact.get("val") is None or revenue_fact["val"] <= 0:
        return None  # No usable annual revenue figure — treat as no XBRL coverage for this ticker/date
    rev = float(revenue_fact["val"])
    rev_end_date = revenue_fact.get("end")
    # The filer's reporting currency is the unit its revenue was filed in
    # (Cameco's 40-F: CAD). Every other amount must be in the same unit to be
    # added to, or divided by, revenue; one filed in another unit is None.
    reporting_currency = _currency_code(revenue_fact.get("_unit"))
    if reporting_currency is None:
        return None  # revenue not stated in a currency: no usable snapshot

    def _anchored(concept_key: str) -> Optional[float]:
        fact = fetcher.find_annual_fact(
            ticker, _XBRL_CONCEPT_MAP[concept_key], as_of_year, required_end_date=rev_end_date, as_of_date=as_of_date,
        )
        return float(fact["val"]) if fact and fact.get("_unit") == reporting_currency else None

    gross_profit = _anchored("gross_profit")
    op_inc = _anchored("operating_income")
    # Every line below is None when this filer did not tag it for this fiscal
    # year, and stays None into the snapshot (the model has no numeric
    # defaults). Nothing is derived from another line as a stand-in: net
    # income used to be 70% of operating income, operating cash flow equal to
    # it, capex / D&A / retained earnings 0.0, working capital 15% of assets.
    net_inc = _anchored("net_income")
    op_cf = _anchored("operating_cash_flow")
    capex = _anchored("capex")
    interest_exp = _anchored("interest_expense")
    income_tax = _anchored("income_tax_expense")
    depreciation_amortization = _anchored("depreciation_amortization")
    amortization_of_intangibles = _anchored("amortization_of_intangibles")
    # A year with no combined D&A tag (2026-11-13: Microsoft's cash-flow line
    # is its own extension, which company facts omit; Intel tags the parts):
    # depreciation plus the amortization of intangibles, both tagged for the
    # same fiscal year. Never depreciation alone, which leaves the
    # amortization out; never another line on top.
    ebitda_basis = ""
    if depreciation_amortization is None:
        depreciation = _anchored("depreciation")
        if depreciation is not None and amortization_of_intangibles is not None:
            depreciation_amortization = depreciation + amortization_of_intangibles
            ebitda_basis = ("operating income plus depreciation and the amortization of intangibles, tagged apart "
                            "(no combined D&A line for the year)")
    # Fix-Design Phase 3, Factor 6 rebuild: real R&D spend, anchored to the
    # same fiscal-year end-date as every other income-statement line above.
    research_and_development = _anchored("research_and_development")
    # Fix-Design Phase 6 (open_dividend_coverage_data_gaps.md): real total
    # dividends/distributions paid, anchored to the same fiscal-year end-date.
    # See dividends_paid's own comment above for why PartnersCapitalAccount
    # Distributions is deliberately excluded entirely.
    total_dividends_paid = _anchored("dividends_paid")

    # Balance-sheet amounts are instants, each from the latest filing on or
    # before as_of_date that tags it -- not necessarily the same filing. Each
    # one's own period end is kept (balance_dates) so it can be converted at
    # its own date's rate; a sum of two amounts carries a date only when both
    # share it.
    balance_dates: Dict[str, str] = {}

    def _balance(key: str, concepts: List[str]) -> Optional[float]:
        fact = _extract_point_in_time_fact(fetcher, ticker, concepts, as_of_year, as_of_date=as_of_date,
                                           currency=reporting_currency)
        if fact is None:
            return None
        if fact[1]:
            balance_dates[key] = fact[1]
        return fact[0]

    # A total counts only when its parts are of one balance-sheet date (user
    # decision 2026-09-27). A filer that stops tagging one part leaves that
    # part's latest value in an OLDER filing -- CCJ at 2021-08-11: long-term
    # debt at 2020-12-31, short-term debt last tagged at 2019-12-31 -- and a
    # sum across the two describes no real balance sheet. Such a total is not
    # evaluable (the same standing as a stale carried-forward value), never
    # assembled across dates.
    def _one_date(*keys: str) -> Optional[str]:
        dates = {balance_dates.get(k) for k in keys}
        return dates.pop() if len(dates) == 1 and None not in dates else None

    assets = _balance("total_assets", _XBRL_CONCEPT_MAP["total_assets"])
    liab = _balance("total_liabilities", _XBRL_CONCEPT_MAP["total_liabilities"])
    cash_raw = _balance("cash_and_equivalents", _XBRL_CONCEPT_MAP["cash_and_equivalents"])
    retained = _balance("retained_earnings", _XBRL_CONCEPT_MAP["retained_earnings"])
    cur_assets = _balance("cur_assets", _XBRL_CONCEPT_MAP["current_assets"])
    cur_liab = _balance("cur_liab", _XBRL_CONCEPT_MAP["current_liabilities"])
    # Net PP&E, for Greenblatt's capital employed (net working capital + net
    # fixed assets).
    net_ppe = _balance("net_fixed_assets", _XBRL_CONCEPT_MAP["ppe"])
    # Fix-Design Phase 4, Item 8: ASSET_PLAY hidden-asset sub-tests 3/4 of 5
    # (see _XBRL_CONCEPT_MAP's own comment above for the citation).
    equity_method_investments = _balance("equity_method_investments", _XBRL_CONCEPT_MAP["equity_method_investments"])
    real_estate = _balance("real_estate_investment_property_net", _XBRL_CONCEPT_MAP["real_estate_investment_property_net"])

    if assets is None or assets <= 0:
        return None  # Can't compute margins/ROIC/Altman-Z without a real balance sheet
    # A filer that tags no operating income for this fiscal year keeps its
    # statement (2026-11-13). Until then the whole snapshot was dropped, so a
    # filer whose income statement goes from costs straight to pre-tax income
    # (among large US filers: J&J, Nike, Pfizer, Merck, Honeywell, the banks)
    # had no revenue, balance sheet or cash flow at any date. Operating
    # income, EBIT, EBITDA, the operating margin and ROIC are None with this
    # reason; nothing stands in for them (pre-tax income plus interest is a
    # different quantity).
    op_inc_basis = ("" if op_inc is not None else
                    f"no operating-income figure is tagged for the fiscal year ending {rev_end_date}")

    # yfinance's latest balance sheet, read at most once and only when an XBRL
    # line is missing -- and used only when it states the filer's own
    # reporting currency.
    _cross: Dict[str, Any] = {}

    def _cross_row(row: str) -> Optional[float]:
        if "rows" not in _cross:
            rows = _yfinance_balance_sheet_rows(ticker, as_of_date)
            _cross["rows"] = rows if rows and rows.get("currency") == reporting_currency else None
        rows = _cross["rows"]
        if rows is None or rows.get(row) is None:
            return None
        return rows[row]

    def _cross_date() -> Optional[str]:
        return (_cross.get("rows") or {}).get("date")

    # Total liabilities: the bare tag, else a real XBRL identity, else the
    # labelled yfinance cross-source, else None.
    if liab is not None:
        total_liabilities_provenance = PROVENANCE_SEC_XBRL
    else:
        # IFRS filers routinely report CurrentLiabilities and
        # NoncurrentLiabilities but no bare total (CCJ confirmed): a real
        # XBRL-sourced sum. ATEC (us-gaap) tags StockholdersEquity but no
        # liabilities concept at all: assets - equity is the same identity.
        _cur = _balance("liab_current", ["CurrentLiabilities", "LiabilitiesCurrent"])
        _non = _balance("liab_noncurrent", ["NoncurrentLiabilities", "LiabilitiesNoncurrent"])
        _equity_xbrl = _balance(
            "equity",
            ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
             "Equity", "EquityAttributableToOwnersOfParent"])
        if _cur is not None and _non is not None and (d := _one_date("liab_current", "liab_noncurrent")):
            liab = _cur + _non
            total_liabilities_provenance = PROVENANCE_SEC_XBRL
            balance_dates["total_liabilities"] = d
        elif _equity_xbrl is not None and assets > _equity_xbrl and (d := _one_date("total_assets", "equity")):
            liab = assets - _equity_xbrl
            total_liabilities_provenance = PROVENANCE_SEC_XBRL
            balance_dates["total_liabilities"] = d
        else:
            liab = _cross_row("liab")
            total_liabilities_provenance = PROVENANCE_YFINANCE_CROSS_SOURCE if liab is not None else PROVENANCE_UNAVAILABLE
            balance_dates.pop("total_liabilities", None)
            if liab is not None and (d := _cross_date()):
                balance_dates["total_liabilities"] = d

    # Total debt = long-term + short-term components, both tagged, of one
    # date (_point_in_time_total_debt). A missing component is not read as
    # zero (it used to be); the labelled yfinance "Total Debt" cross-source is
    # tried instead, else None. Cash likewise.
    total_debt, debt_day, _, current_debt = _point_in_time_debt_parts(fetcher, ticker, as_of_year, as_of_date,
                                                                      reporting_currency)
    if total_debt is not None and debt_day:
        total_debt_provenance = PROVENANCE_SEC_XBRL
        balance_dates["total_debt"] = debt_day
    else:
        total_debt = _cross_row("debt")
        total_debt_provenance = PROVENANCE_YFINANCE_CROSS_SOURCE if total_debt is not None else PROVENANCE_UNAVAILABLE
        if total_debt is not None and (d := _cross_date()):
            balance_dates["total_debt"] = d
    if cash_raw is not None:
        cash = cash_raw
        cash_provenance = PROVENANCE_SEC_XBRL
    else:
        cash = _cross_row("cash")
        cash_provenance = PROVENANCE_YFINANCE_CROSS_SOURCE if cash is not None else PROVENANCE_UNAVAILABLE
        if cash is not None and (d := _cross_date()):
            balance_dates["cash_and_equivalents"] = d

    # Short-term investments, at the cash's own date (2026-10-17): the filer's
    # own tag, else its combined cash-and-investments figure less its cash.
    # None tagged at that date stays None (not measured); the DCF's bridge then
    # deducts cash alone, as it always did, and says so.
    sti: Optional[float] = None
    cash_day = balance_dates.get("cash_and_equivalents") if cash_provenance == PROVENANCE_SEC_XBRL else None
    if cash_raw is not None and cash_day:
        sti_fact = _extract_point_in_time_fact(fetcher, ticker, _XBRL_CONCEPT_MAP["short_term_investments"],
                                               as_of_year, as_of_date=as_of_date, currency=reporting_currency)
        combined = _extract_point_in_time_fact(fetcher, ticker, _XBRL_CONCEPT_MAP["cash_and_short_term_investments"],
                                               as_of_year, as_of_date=as_of_date, currency=reporting_currency)
        if sti_fact is not None and sti_fact[1] == cash_day:
            sti = sti_fact[0]
        elif combined is not None and combined[1] == cash_day and combined[0] >= cash_raw:
            sti = combined[0] - cash_raw
        if sti is not None:
            balance_dates["short_term_investments"] = cash_day

    # The rest of the bridge from enterprise value to equity (2026-11-13), each
    # at its own latest date; the DCF counts one only at the date of the
    # balance sheet it bridges (target_price.dcf_operating_inputs_or_reason).
    noncurrent_securities = _balance("noncurrent_marketable_securities",
                                     _XBRL_CONCEPT_MAP["noncurrent_marketable_securities"])
    preferred = _balance("preferred_stock", _XBRL_CONCEPT_MAP["preferred_stock"])
    minority = _balance("noncontrolling_interest", _XBRL_CONCEPT_MAP["noncontrolling_interest"])

    # Operating working capital (2026-10-17): current assets less cash and
    # short-term investments, less current liabilities other than debt due
    # within a year -- all of one balance-sheet date. The DCF used current
    # assets less current liabilities, cash and current debt included, so a
    # cash-rich filer's "working capital" ran at 55% of revenue and a shrinking
    # revenue released it as cash flow.
    op_wc: Optional[float] = None
    op_wc_basis = ""
    wc_day = _one_date("cur_assets", "cur_liab")
    if cur_assets is None or cur_liab is None or wc_day is None:
        op_wc_basis = "current assets and current liabilities are not of one balance-sheet date"
    elif cash_day != wc_day:
        op_wc_basis = f"its cash is not tagged at {wc_day}, the date of its current assets"
    elif current_debt is None or debt_day != wc_day:
        op_wc_basis = f"the part of its debt due within a year is not stated at {wc_day}"
    else:
        assert cash_raw is not None
        op_wc = (cur_assets - cash_raw - (sti or 0.0)) - (cur_liab - current_debt)
        balance_dates["operating_working_capital"] = wc_day
        op_wc_basis = (f"current assets less cash" + (" and short-term investments" if sti is not None else "")
                       + f", less current liabilities other than {current_debt / 1e6:,.0f}m of debt due within a "
                       f"year, at {wc_day}" + ("" if sti is not None else
                                                 " (no short-term investments are tagged at that date)"))

    derived = _derived_statement_fields(
        source=PROVENANCE_SEC_XBRL, rev=rev, assets=assets, op_inc=op_inc, net_inc=net_inc, op_cf=op_cf,
        gross_profit=gross_profit, capex=capex, depreciation_amortization=depreciation_amortization,
        income_tax=income_tax, liab=liab, liab_provenance=total_liabilities_provenance,
        total_debt=total_debt, debt_provenance=total_debt_provenance, cash=cash, cash_provenance=cash_provenance,
        cur_assets=cur_assets, cur_liab=cur_liab,
    )
    # Working capital and the current ratio are the same rule's pair: current
    # assets and current liabilities of one date, or neither is evaluable.
    if derived.get("working_capital") is not None:
        if d := _one_date("cur_assets", "cur_liab"):
            balance_dates["working_capital"] = d
        else:
            derived.update(working_capital=None, current_ratio=None,
                           current_ratio_provenance=PROVENANCE_UNAVAILABLE)

    # Real historical operating margin series (Fix-Design Phase 3, Factor 20).
    # Point-in-time filtered: only fiscal years whose data is visible as of
    # as_of_date, and only a history that reaches this statement's fiscal year.
    margin_series_full = compute_operating_margin_history_series(ticker, as_of_date)
    margin_series = _history_reaching({d: v for d, v in margin_series_full.items() if d <= as_of_date},
                                      rev_end_date)
    hist_opm_median = _ten_year_median(margin_series)

    # Real historical FCF-margin series (Fix-Design Phase 3, Factor 17).
    fcf_margin_series_full = compute_fcf_margin_history_series(ticker, as_of_date)
    fcf_margin_series = {d: v for d, v in fcf_margin_series_full.items() if d <= as_of_date}

    # Real historical gross-margin series (Fix-Design Phase 3, Factor 6) and
    # its median. historical_10y_gross_margin_median was never populated by
    # any real fetch path before 2026-09-26 (every snapshot carried a flat
    # 35.0 into the Piotroski gross-margin signal).
    gross_margin_series_full = compute_gross_margin_history_series(ticker, as_of_date)
    gross_margin_series = {d: v for d, v in gross_margin_series_full.items() if d <= as_of_date}
    hist_gm_median = _ten_year_median(gross_margin_series)

    # Real historical total-debt series (Fix-Design Phase 4, Item 6).
    debt_series_full = compute_total_debt_history_series(ticker, as_of_date)
    debt_series = {d: v for d, v in debt_series_full.items() if d <= as_of_date}

    # Real Beneish M-Score (Fix-Design Phase 3, Factor 19); None when it
    # cannot be computed.
    beneish_result = compute_beneish_m_score(ticker, as_of_date)

    # Real YoY revenue growth (Fix-Design Phase 4, Item 4).
    revenue_growth_yoy = compute_point_in_time_revenue_growth(ticker, as_of_date)

    # Real trailing 3-year EPS CAGR, an honestly-labelled PROXY for forward
    # consensus growth (open_forward_growth_peg_point_in_time_gap.md), with the
    # EPS it is measured from and any base-year outlier.
    eps_detail = trailing_eps_growth_detail(ticker, as_of_date)
    eps_growth_3yr_proxy = eps_detail["cagr"] if eps_detail is not None else None

    # Real, point-in-time SEC Form 4 insider activity; None when this ticker
    # has no SEC CIK.
    insider_activity = sec_form4.compute_point_in_time_insider_activity(ticker, as_of_date)

    def _prov(value: Any) -> str:
        return PROVENANCE_SEC_XBRL if value is not None else PROVENANCE_UNAVAILABLE

    # Per-field provenance of the lines that can be untagged inside an
    # otherwise real snapshot. Returned alongside the snapshot so
    # fetch_point_in_time_market_supplement can read it.
    field_provs = {
        "ebitda_provenance": _prov(derived["ebitda"]),
        "free_cash_flow_provenance": _prov(derived["free_cash_flow"]),
    }

    fin_data = FinancialStatementData(
        total_revenue=rev,
        gross_profit=gross_profit,
        gross_profit_provenance=_prov(gross_profit),
        operating_income=op_inc,
        operating_income_basis=op_inc_basis,
        ebit=op_inc,
        ebitda_basis=ebitda_basis,
        net_income=net_inc,
        operating_cash_flow=op_cf,
        total_assets=assets,
        total_liabilities=liab,
        total_liabilities_provenance=total_liabilities_provenance,
        total_debt=total_debt,
        total_debt_provenance=total_debt_provenance,
        cash_and_equivalents=cash,
        cash_and_equivalents_provenance=cash_provenance,
        short_term_investments=sti,
        short_term_investments_provenance=_prov(sti),
        operating_working_capital=op_wc,
        operating_working_capital_provenance=_prov(op_wc),
        operating_working_capital_basis=op_wc_basis,
        noncurrent_marketable_securities=noncurrent_securities,
        noncurrent_marketable_securities_provenance=_prov(noncurrent_securities),
        preferred_stock=preferred,
        preferred_stock_provenance=_prov(preferred),
        noncontrolling_interest=minority,
        noncontrolling_interest_provenance=_prov(minority),
        capital_expenditures=capex,
        amortization_of_intangibles=amortization_of_intangibles,
        amortization_of_intangibles_provenance=_prov(amortization_of_intangibles),
        interest_expense=interest_exp,
        interest_expense_provenance=_prov(interest_exp),
        retained_earnings=retained,
        net_fixed_assets=net_ppe,
        net_fixed_assets_provenance=_prov(net_ppe),
        research_and_development=research_and_development,
        research_and_development_provenance=_prov(research_and_development),
        total_dividends_paid=total_dividends_paid,
        total_dividends_paid_provenance=_prov(total_dividends_paid),
        equity_method_investments=equity_method_investments,
        equity_method_investments_provenance=_prov(equity_method_investments),
        real_estate_investment_property_net=real_estate,
        real_estate_investment_property_net_provenance=_prov(real_estate),
        historical_10y_operating_margin_median=hist_opm_median,
        historical_10y_gross_margin_median=hist_gm_median,
        historical_operating_margin_series=margin_series,
        historical_fcf_margin_series=fcf_margin_series,
        historical_fcf_margin_series_provenance=PROVENANCE_SEC_XBRL if fcf_margin_series else PROVENANCE_UNAVAILABLE,
        historical_gross_margin_series=gross_margin_series,
        historical_gross_margin_series_provenance=PROVENANCE_SEC_XBRL if gross_margin_series else PROVENANCE_UNAVAILABLE,
        historical_total_debt_series=debt_series,
        historical_total_debt_series_provenance=PROVENANCE_SEC_XBRL if debt_series else PROVENANCE_UNAVAILABLE,
        beneish_m_score=beneish_result[0] if beneish_result else None,
        beneish_m_score_provenance=beneish_result[1] if beneish_result else PROVENANCE_UNAVAILABLE,
        revenue_growth_yoy_pct=revenue_growth_yoy,
        revenue_growth_yoy_pct_provenance=_prov(revenue_growth_yoy),
        forward_eps_growth_3yr=eps_growth_3yr_proxy,
        forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS" if eps_growth_3yr_proxy is not None else PROVENANCE_UNAVAILABLE,
        annual_eps_history=eps_detail["series"] if eps_detail is not None else {},
        eps_growth_3yr_base_note=eps_detail["base_note"] if eps_detail is not None else None,
        insider_net_shares_bought_sold=insider_activity["net_shares_bought_sold"] if insider_activity is not None else None,
        form4_filings_count_last_12m=insider_activity["filings_count_12m"] if insider_activity is not None else None,
        insider_activity_provenance=sec_form4.PROVENANCE_SEC_FORM4 if insider_activity is not None else PROVENANCE_UNAVAILABLE,
        **derived,
    )
    fin_data.fundamentals_data_provenance = PROVENANCE_SEC_XBRL
    fin_data.reporting_currency = fin_data.amounts_currency = reporting_currency
    fin_data.fiscal_period_start = revenue_fact.get("start")
    fin_data.fiscal_period_end = rev_end_date
    fin_data.balance_sheet_dates = {k: v for k, v in balance_dates.items() if k in _BALANCE_AMOUNT_FIELDS}
    return fin_data, PROVENANCE_SEC_XBRL, field_provs


def fetch_point_in_time_financials_xbrl(ticker: str, as_of_date: str) -> Optional[Tuple[FinancialStatementData, str]]:
    """
    Real point-in-time FinancialStatementData from SEC EDGAR XBRL, or None
    when the filer has no usable coverage at this date (the caller falls back
    to yfinance, then UNAVAILABLE). See _fetch_point_in_time_financials_xbrl_
    detailed for the extraction itself.
    """
    result = _fetch_point_in_time_financials_xbrl_detailed(ticker, as_of_date)
    if result is None:
        return None
    return result[0], result[1]


def fetch_point_in_time_financials_yfinance(ticker: str, as_of_date: str) -> Optional[Tuple[FinancialStatementData, str]]:
    """
    Fallback for tickers with no (or insufficient) SEC EDGAR XBRL coverage —
    typically non-US filers. Uses yfinance's historical annual financial
    statements, picking the most recent fiscal year ending on/before
    as_of_date. Explicitly lower-confidence than the XBRL path: yfinance's
    historical fundamentals are known to have gaps and can diverge from
    as-originally-filed figures, and rarely extend beyond ~4-5 years back.
    """
    if not is_live_date(as_of_date):
        return None  # undated statements: live runs only (is_live_date)
    try:
        import yfinance as yf
        tk = yf.Ticker(ticker)
        income = _statement(tk.get_income_stmt(freq="yearly"))
        balance = _statement(tk.get_balance_sheet(freq="yearly"))
        cashflow = _statement(tk.get_cash_flow(freq="yearly"))
    except Exception as e:
        logger.debug(f"yfinance historical financials fetch failed for {ticker}: {e}")
        return None

    if income is None or balance is None:
        return None

    target_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    dated = [(pe, c) for c in income.columns if (pe := _period_end(c)) is not None and pe <= target_dt]
    if not dated:
        return None
    period_end, col = max(dated, key=lambda pc: pc[0])

    def _row(df, *names):
        for n in names:
            if df is not None and col in df.columns:
                v = _cell(df, n, col)
                if v is not None:
                    return v
        return None

    rev = _row(income, "Total Revenue", "TotalRevenue")
    if rev is None or rev <= 0:
        return None

    # Every line is None when yfinance does not carry its row and stays None
    # into the snapshot. They used to be invented: operating income 0.0, net
    # income 70% of operating income, operating cash flow equal to it,
    # retained earnings 25% of assets, working capital 15% of assets, capex
    # and D&A 0.0. Operating income is no longer required (2026-11-13, the
    # XBRL path's rule): without it the statement is kept and the lines built
    # on it are None, with the reason.
    op_inc = _row(income, "Operating Income", "OperatingIncome")
    op_inc_basis = ("" if op_inc is not None else
                    f"yfinance's statement has no operating-income row for the fiscal year ending "
                    f"{period_end.strftime('%Y-%m-%d')}")
    assets = _row(balance, "Total Assets", "TotalAssets")
    if assets is None or assets <= 0:
        return None

    net_inc = _row(income, "Net Income", "NetIncome")
    op_cf = _row(cashflow, "Operating Cash Flow", "TotalCashFromOperatingActivities")
    gross_profit = _row(income, "Gross Profit", "GrossProfit")
    interest_exp = _row(income, "Interest Expense", "InterestExpense")
    # "Tax Provision" live-verified on SAX.DE 2026-09-26. yfinance's own
    # "TaxRateForCalcs" row is deliberately NOT used (it can be a default).
    income_tax = _row(income, "Tax Provision", "TaxProvision")
    research_and_development = _row(income, "Research And Development", "ResearchAndDevelopment")
    liab = _row(balance, "Total Liabilities Net Minority Interest", "Total Liab", "TotalLiabilitiesNetMinorityInterest")
    debt = _row(balance, "Total Debt", "TotalDebt")
    cash = _row(balance, "Cash And Cash Equivalents", "CashAndCashEquivalents")
    retained = _row(balance, "Retained Earnings", "RetainedEarnings")
    # Claims ahead of common equity (2026-11-13, the XBRL path's bridge items;
    # yfinance names no separate non-current marketable securities row).
    preferred = _row(balance, "Preferred Stock", "PreferredStock")
    minority = _row(balance, "Minority Interest", "MinorityInterest")
    cur_assets = _row(balance, "Current Assets", "TotalCurrentAssets")
    cur_liab = _row(balance, "Current Liabilities", "TotalCurrentLiabilities")
    capex_raw = _row(cashflow, "Capital Expenditure", "CapitalExpenditures")
    capex = abs(capex_raw) if capex_raw is not None else None
    depreciation_amortization = _row(cashflow, "Depreciation And Amortization", "DepreciationAndAmortization", "DepreciationAmortizationDepletionAndAccretion")
    # Fix-Design Phase 6 (open_dividend_coverage_data_gaps.md): yfinance
    # normalizes MLP distributions under the same row names as corporate
    # dividends (verified live against EPD). Outflows are reported negative.
    total_dividends_paid_raw = _row(cashflow, "Cash Dividends Paid", "CashDividendsPaid", "Common Stock Dividend Paid", "CommonStockDividendPaid")
    total_dividends_paid = abs(total_dividends_paid_raw) if total_dividends_paid_raw is not None else None

    def _prov(value: Any) -> str:
        return PROVENANCE_YFINANCE_FALLBACK if value is not None else PROVENANCE_UNAVAILABLE

    # Real YoY revenue growth (Fix-Design Phase 4, Item 4) -- the SECOND most
    # recent usable annual column against the latest.
    def _row_at(df, target_col, *names):
        for n in names:
            if df is not None and target_col in df.columns:
                v = _cell(df, n, target_col)
                if v is not None:
                    return v
        return None

    revenue_growth_yoy = None
    sorted_usable_cols = [c for _, c in sorted(dated, key=lambda pc: pc[0])]
    if len(sorted_usable_cols) >= 2:
        prior_col = sorted_usable_cols[-2]
        prior_rev = _row_at(income, prior_col, "Total Revenue", "TotalRevenue")
        if prior_rev and prior_rev > 0:
            revenue_growth_yoy = round((rev - prior_rev) / prior_rev * 100.0, 2)
    # Real trailing 3-year EPS CAGR proxy and SEC Form 4 activity -- the same
    # standalone SEC lookups as the XBRL path (independent of why this ticker
    # landed on the yfinance path).
    eps_detail = trailing_eps_growth_detail(ticker, as_of_date)
    eps_growth_3yr_proxy = eps_detail["cagr"] if eps_detail is not None else None
    insider_activity = sec_form4.compute_point_in_time_insider_activity(ticker, as_of_date)

    derived = _derived_statement_fields(
        source=PROVENANCE_YFINANCE_FALLBACK, rev=rev, assets=assets, op_inc=op_inc, net_inc=net_inc, op_cf=op_cf,
        gross_profit=gross_profit, capex=capex, depreciation_amortization=depreciation_amortization,
        income_tax=income_tax, liab=liab, liab_provenance=_prov(liab),
        total_debt=debt, debt_provenance=_prov(debt), cash=cash, cash_provenance=_prov(cash),
        cur_assets=cur_assets, cur_liab=cur_liab,
    )

    # Real historical series -- yfinance fallback, same point-in-time filter,
    # and the operating margin's only where it reaches the statement's year.
    margin_series = _history_reaching(
        {d: v for d, v in compute_operating_margin_history_series_yfinance(ticker).items() if d <= as_of_date},
        period_end.strftime("%Y-%m-%d"))
    hist_opm_median = _ten_year_median(margin_series)
    fcf_margin_series = {d: v for d, v in compute_fcf_margin_history_series_yfinance(ticker).items() if d <= as_of_date}
    gross_margin_series = {d: v for d, v in compute_gross_margin_history_series_yfinance(ticker).items() if d <= as_of_date}
    hist_gm_median = _ten_year_median(gross_margin_series)
    debt_series = {d: v for d, v in compute_total_debt_history_series_yfinance(ticker).items() if d <= as_of_date}

    fin_data = FinancialStatementData(
        total_revenue=rev,
        gross_profit=gross_profit,
        gross_profit_provenance=_prov(gross_profit),
        operating_income=op_inc,
        operating_income_basis=op_inc_basis,
        ebit=op_inc,
        net_income=net_inc,
        operating_cash_flow=op_cf,
        total_assets=assets,
        total_liabilities=liab,
        total_liabilities_provenance=_prov(liab),
        total_debt=debt,
        total_debt_provenance=_prov(debt),
        cash_and_equivalents=cash,
        cash_and_equivalents_provenance=_prov(cash),
        preferred_stock=preferred,
        preferred_stock_provenance=_prov(preferred),
        noncontrolling_interest=minority,
        noncontrolling_interest_provenance=_prov(minority),
        capital_expenditures=capex,
        interest_expense=interest_exp,
        interest_expense_provenance=_prov(interest_exp),
        retained_earnings=retained,
        research_and_development=research_and_development,
        research_and_development_provenance=_prov(research_and_development),
        total_dividends_paid=total_dividends_paid,
        total_dividends_paid_provenance=_prov(total_dividends_paid),
        historical_10y_operating_margin_median=hist_opm_median,
        historical_10y_gross_margin_median=hist_gm_median,
        historical_operating_margin_series=margin_series,
        historical_fcf_margin_series=fcf_margin_series,
        historical_fcf_margin_series_provenance=PROVENANCE_YFINANCE_FALLBACK if fcf_margin_series else PROVENANCE_UNAVAILABLE,
        historical_gross_margin_series=gross_margin_series,
        historical_gross_margin_series_provenance=PROVENANCE_YFINANCE_FALLBACK if gross_margin_series else PROVENANCE_UNAVAILABLE,
        historical_total_debt_series=debt_series,
        historical_total_debt_series_provenance=PROVENANCE_YFINANCE_FALLBACK if debt_series else PROVENANCE_UNAVAILABLE,
        revenue_growth_yoy_pct=revenue_growth_yoy,
        revenue_growth_yoy_pct_provenance=_prov(revenue_growth_yoy),
        forward_eps_growth_3yr=eps_growth_3yr_proxy,
        forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS" if eps_growth_3yr_proxy is not None else PROVENANCE_UNAVAILABLE,
        annual_eps_history=eps_detail["series"] if eps_detail is not None else {},
        eps_growth_3yr_base_note=eps_detail["base_note"] if eps_detail is not None else None,
        insider_net_shares_bought_sold=insider_activity["net_shares_bought_sold"] if insider_activity is not None else None,
        form4_filings_count_last_12m=insider_activity["filings_count_12m"] if insider_activity is not None else None,
        insider_activity_provenance=sec_form4.PROVENANCE_SEC_FORM4 if insider_activity is not None else PROVENANCE_UNAVAILABLE,
        **derived,
    )
    fin_data.fundamentals_data_provenance = PROVENANCE_YFINANCE_FALLBACK
    # yfinance states the statements' currency separately from the trading
    # currency (None when it does not: the amounts then cannot be converted).
    # A yearly column is a fiscal year: twelve months ending on its date.
    fin_data.reporting_currency = fin_data.amounts_currency = _yfinance_financial_currency(ticker)
    try:
        year_earlier = period_end.replace(year=period_end.year - 1)
    except ValueError:  # 29 February
        year_earlier = period_end.replace(year=period_end.year - 1, day=28)
    end_str = period_end.strftime("%Y-%m-%d")
    fin_data.fiscal_period_start = (year_earlier + timedelta(days=1)).strftime("%Y-%m-%d")
    fin_data.fiscal_period_end = end_str
    fin_data.balance_sheet_dates = {f: end_str for f in _BALANCE_AMOUNT_FIELDS
                                    if getattr(fin_data, f) is not None}
    return fin_data, PROVENANCE_YFINANCE_FALLBACK


def fetch_point_in_time_financials(ticker: str, as_of_date: str) -> Tuple[FinancialStatementData, str]:
    """
    The real-data chain: SEC EDGAR XBRL -> yfinance statements (live runs only,
    see is_live_date) -> UNAVAILABLE (never a fabricated number). For a
    historical date a company SEC does not cover therefore has no statement
    data from this chain.
    Returns (data, provenance) where provenance is one of
    SEC_EDGAR_XBRL / YFINANCE_FALLBACK / UNAVAILABLE.
    """
    try:
        xbrl_result = fetch_point_in_time_financials_xbrl(ticker, as_of_date)
        if xbrl_result is not None:
            return xbrl_result
    except Exception as e:
        logger.debug(f"XBRL point-in-time fetch failed for {ticker}: {e}")

    try:
        yf_result = fetch_point_in_time_financials_yfinance(ticker, as_of_date)
        if yf_result is not None:
            return yf_result
    except Exception as e:
        logger.debug(f"yfinance fallback fetch failed for {ticker}: {e}")

    empty = FinancialStatementData()
    empty.fundamentals_data_provenance = PROVENANCE_UNAVAILABLE
    return empty, PROVENANCE_UNAVAILABLE


# The snapshot's absolute amounts, by kind. A flow covers the fiscal period
# (fiscal_period_start..fiscal_period_end) and converts at that period's average
# rate; a balance-sheet amount is an instant and converts at its own date's
# rate (balance_sheet_dates). Everything else in the snapshot is a ratio, a
# count or a series and is left in the reporting currency.
_FLOW_AMOUNT_FIELDS = (
    "total_revenue", "gross_profit", "operating_income", "ebit", "ebitda", "net_income",
    "operating_cash_flow", "free_cash_flow", "capital_expenditures", "research_and_development",
    "stock_based_compensation", "interest_expense", "total_dividends_paid", "amortization_of_intangibles",
)
_BALANCE_AMOUNT_FIELDS = (
    "total_assets", "total_liabilities", "total_debt", "cash_and_equivalents", "retained_earnings",
    "working_capital", "net_fixed_assets", "off_balance_sheet_debt", "equity_method_investments",
    "real_estate_investment_property_net", "short_term_investments", "operating_working_capital",
    "noncurrent_marketable_securities", "preferred_stock", "noncontrolling_interest",
)
CONVERSION_SAME_CURRENCY = "SAME_CURRENCY"
CONVERSION_FRED_H10 = "FRED_H10_DAILY"
CONVERSION_NO_RATE = "AMOUNTS_DROPPED_NO_RATE"  # a status, not a source: never passes is_measured-style checks by accident


def convert_statement_currency(fin: FinancialStatementData, to_currency: Optional[str]) -> FinancialStatementData:
    """A copy of `fin` whose absolute amounts are in `to_currency`.

    Why (2026-09-27): statement amounts are in the filer's reporting currency
    and share prices in the listing's trading currency. Market cap / revenue,
    EV / EBITDA, a WACC's debt and equity weights, a DCF value per share against
    the price -- each used to divide one currency by another as if they were
    the same. Cameco's CAD revenue was divided by its USD market cap.

    Flows convert at the fiscal period's average daily rate, balance-sheet
    amounts at the rate on their own period end (src/dal/fx.py, Federal Reserve
    H.10). An amount with no rate, no stated currency or no date becomes None
    with an UNAVAILABLE provenance: it is never carried across in the wrong
    currency. Ratios are not touched -- they were computed from the filed
    amounts and are the same in any currency.

    This is the current-rate translation method (IAS 21): a ratio a consumer
    later forms from two CONVERTED amounts of different kinds -- working
    capital over revenue, say -- is the translated statements' ratio, which
    differs from the filed one by the rate's move between the period average
    and the period end (for Cameco's FY2018, 0.7722 vs 0.7329 USD per CAD).
    """
    out = fin.model_copy(deep=True)
    fields = [f for f in _FLOW_AMOUNT_FIELDS + _BALANCE_AMOUNT_FIELDS if getattr(out, f) is not None]
    if not fields:
        return out  # an UNAVAILABLE snapshot: nothing to convert
    source = out.amounts_currency
    if source is not None and source == to_currency:
        out.currency_conversion_provenance = CONVERSION_SAME_CURRENCY
        return out

    from . import fx
    flow_rate = (fx.average_rate(source, to_currency, out.fiscal_period_start, out.fiscal_period_end)
                 if source and to_currency and out.fiscal_period_start and out.fiscal_period_end else None)
    def _rate_on(on: Optional[str]) -> Optional[float]:
        return fx.rate(source, to_currency, on) if (source and to_currency and on) else None

    dropped = False
    for f in fields:
        new: Optional[float] = None
        if f in _FLOW_AMOUNT_FIELDS:
            new = getattr(out, f) * flow_rate if flow_rate is not None else None
        elif f in out.balance_sheet_dates:
            r = _rate_on(out.balance_sheet_dates[f])
            new = getattr(out, f) * r if r is not None else None
        if new is None:
            setattr(out, f, None)
            if f"{f}_provenance" in type(out).model_fields:
                setattr(out, f"{f}_provenance", PROVENANCE_UNAVAILABLE)
            dropped = True
        else:
            setattr(out, f, new)
    out.amounts_currency = to_currency
    out.currency_conversion_provenance = CONVERSION_NO_RATE if dropped else CONVERSION_FRED_H10
    return out


# ---------------------------------------------------------------------------
# Historical valuation-multiple time series (trailing P/E, dividend yield)
# ---------------------------------------------------------------------------

# Point-in-time construction of the daily valuation-multiple series below
# (2026-09-26). Each trading day's multiple uses only the per-share facts FILED
# on or before that day (as that day's latest filing stated them). The series
# used to use every fact whose PERIOD had ended by the day -- a quarter's EPS
# about 40 days before it was filed -- and the latest restated values.
#
# Split basis: the price history is split-adjusted as of whenever it was
# cached, while each fact is as filed. A day is dropped whenever any split is
# dated after the earliest filing it uses (the two could sit on different
# bases), and the whole series is empty when the split history itself could
# not be read. No split-ratio adjustment is attempted, for the reason given
# at data_fetcher._gate_share_count.
#
# Currency (2026-10-06): SEC covers US exchanges only (src/dal/listings.py),
# and every one of them quotes in US dollars, so each close these series divide
# is a USD close. A filer reporting in another currency (Cameco's 40-F: CAD)
# keeps its figures as filed; the day's close is converted into that currency
# at the day's Federal Reserve H.10 rate (src/dal/fx.py) -- the one market
# quantity, at a rate known that day. These series used to accept USD facts
# only, so a CAD filer had no P/E, P/B, dividend yield, P/S or EV/EBITDA at all
# (before that, its CAD figures were divided into the USD price).
_SEC_PRICE_CURRENCY = "USD"


def _filed_unit(fetcher: SECEDGARFetcher, ticker: str, concepts: List[str], per_share: bool) -> Optional[str]:
    """The unit a filer reported the first of `concepts` it tagged in a currency:
    USD ("USD" / "USD/shares") when it filed one, else its own currency's, the
    unit with the most facts -- "CAD/shares" for Cameco. None when it filed none.

    Chosen from every fact on file, so a filer that changed its reporting
    currency is read in USD if it ever filed USD; dates before that then have
    no figure (a gap, never a mix of currencies)."""
    suffix = "/shares" if per_share else ""
    for concept in concepts:
        filed = [u for u in fetcher.concept_unit_names(ticker, concept)
                 if u.endswith(suffix) and _currency_code(u[:len(u) - len(suffix)])]
        if filed:
            usd = _SEC_PRICE_CURRENCY + suffix
            return usd if usd in filed else filed[0]
    return None


def _close_rate(currency: str, day: str) -> Optional[float]:
    """Units of `currency` per US dollar on `day` (1.0 for USD), or None: a
    USD close times this is the close in the filer's own currency."""
    from . import fx
    return fx.rate(_SEC_PRICE_CURRENCY, currency, day)


# ENGINEERING JUDGMENT (staleness / continuity limits, not measurements):
_PRIOR_QUARTER_TOLERANCE_DAYS = 20  # a quarter-end "one year earlier" (52/53-week fiscal calendars drift a few days)
# Newest period end used, relative to the day: an annual-only (40-F / 20-F)
# filer's figure stays current until its next annual report is due -- a year
# plus a ~90-day filing deadline -- so older than ~15 months means the filer
# stopped reporting in XBRL, not that a report is merely due.
_PER_SHARE_MAX_STALENESS_DAYS = 456


def _split_dates_or_none(ticker: str) -> Optional[List[str]]:
    from .data_fetcher import _split_dates
    return _split_dates(ticker)


def _split_history_or_none(ticker: str) -> Optional[List[Tuple[str, float]]]:
    from .data_fetcher import _split_history
    return _split_history(ticker)


def _split_factor(splits: List[Tuple[str, float]], after: str, upto: str) -> float:
    """The product of the ratios of the splits dated after `after` and on
    or before `upto`: what a per-share figure filed on `after` must be divided
    by (and a share count multiplied by) to sit on the basis of a price
    history adjusted up to `upto`."""
    factor = 1.0
    for day, ratio in splits:
        if after < day <= upto:
            factor *= ratio
    return factor


# THE PRICE BASIS (2026-10-07). A price history is split-adjusted as of the
# day it was fetched, and that is the last day it holds: the price store keeps
# one ten-year fetch per ticker and never re-adjusts it (sqlite_cache.
# get_or_fetch_history), and a live fetch ends today. A figure filed earlier
# is on the share basis of its filing day. So each filed per-share figure is
# divided by every split between its filing and that last day -- which gives
# each day's P/E and P/B as the market saw them, a split or spin-off later
# notwithstanding. Until 2026-10-07 every day whose figures were filed before
# ANY recorded split was dropped instead, splits years after that day
# included: Honeywell's and GE's later spin-offs, which Yahoo records as
# splits, left Honeywell with no P/E history at all and GE with none before
# 2025, and a sector peer median of five companies rested on two.
def _per_share_on_price_basis(facts: List[Tuple[str, str, float]], splits: List[Tuple[str, float]],
                              basis: str) -> List[Tuple[str, str, float]]:
    return [(end, filed, value / _split_factor(splits, filed, basis)) for end, filed, value in facts]


def price_basis_date(ticker: str, day: str) -> str:
    """The day the prices serving `day` are split-adjusted to (THE PRICE
    BASIS above): the price store's last day for the ticker when it holds
    `day`, else today -- a price the store does not hold is fetched live,
    adjusted to today."""
    from .sqlite_cache import GLOBAL_DUCKDB_CACHE
    stored = GLOBAL_DUCKDB_CACHE.price_date_range(ticker)
    if stored is not None and stored[0] <= day <= stored[1]:
        return stored[1]
    return datetime.now().strftime("%Y-%m-%d")


def share_basis_note(market: Any) -> Optional[str]:
    """The line that says which share basis a dated price is on (2026-10-25),
    or None when no split came after the date and the line would say nothing.

    A split after the analysis date puts every price of the history on a basis
    the documents of the date do not share: the dossier printed "Current Price:
    USD 312.60" for Oatly at 2021-08-21, beside a prospectus pricing its IPO at
    USD 17, and four steps reconciled the factor of 20 themselves."""
    basis = getattr(market, "price_basis_date", None)
    price = getattr(market, "current_price", None)
    if basis is None or price is None:
        return None
    factor = getattr(market, "price_split_factor_after_date", None)
    if factor is None:
        return (f"SHARE BASIS: UNAVAILABLE -- the prices are split-adjusted to {basis}; whether a split came "
                f"after the analysis date could not be read")
    if abs(factor - 1.0) < 1e-12:
        return None
    from .fx import money
    ccy = getattr(market, "trading_currency", None)
    splits = "; ".join(f"{d}: {r:g} new shares per old" for d, r in getattr(market, "price_splits_after_date", []))
    lo, hi = getattr(market, "fifty_two_week_low", None), getattr(market, "fifty_two_week_high", None)
    own_range = (f", its 52-week range {money(lo * factor, ccy, '.2f')} - {money(hi * factor, ccy, '.2f')}"
                 if lo and hi else "")
    return (f"SHARE BASIS: these prices are on the share basis of {basis}, after the split(s) Yahoo records since "
            f"the analysis date ({splits}; a factor of {factor:g}). On the date's own basis the price was "
            f"{money(price * factor, ccy, '.2f')}{own_range}. Per-share figures in the documents of the date are "
            f"on that own basis; the engine's per-share ratios and market value use the adjusted one.")


def _days_between(a: str, b: str) -> int:
    return (datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days


def _facts_known_by_day(facts: List[Tuple[str, str, float]], days: List[str]):
    """Yield (day, {period_end: (filed, value)}) for ascending `days`, where the
    mapping holds, for every period end, its latest filing on or before the day."""
    ordered = sorted(facts, key=lambda f: f[1])
    known: Dict[str, Tuple[str, float]] = {}
    i = 0
    for day in days:
        while i < len(ordered) and ordered[i][1] <= day:
            end, filed, val = ordered[i]
            if end not in known or filed >= known[end][0]:
                known[end] = (filed, val)
            i += 1
        yield day, known


def _ttm_from_known(annual: Dict[str, Tuple[str, float]], quarterly: Dict[str, Tuple[str, float]],
                    day: str) -> Optional[Tuple[float, str, str]]:
    """(trailing-twelve-month value, newest period end used, earliest filing
    used) from the facts known on `day`, or None.

    TTM = the latest fiscal-year figure + the quarters reported since that
    fiscal year end - the same quarters one year earlier. A 10-K rarely tags a
    standalone Q4 figure, so four "latest quarters" are not four consecutive
    quarters; this is the standard construction from what is filed. Any
    missing prior-year quarter makes it None.
    """
    if not annual:
        return None
    fy_end = max(annual)
    fy_filed, fy_val = annual[fy_end]
    total, used_filed, newest = fy_val, [fy_filed], fy_end
    for q_end in sorted(e for e in quarterly if e > fy_end):
        q_filed, q_val = quarterly[q_end]
        prior = [e for e in quarterly
                 if abs(_days_between(e, q_end) - 365) <= _PRIOR_QUARTER_TOLERANCE_DAYS]
        if len(prior) != 1:
            return None
        p_filed, p_val = quarterly[prior[0]]
        total += q_val - p_val
        used_filed += [q_filed, p_filed]
        newest = q_end
    if _days_between(newest, day) > _PER_SHARE_MAX_STALENESS_DAYS:
        return None
    return total, newest, min(used_filed)


def compute_trailing_pe_series(ticker: str) -> Dict[str, float]:
    """
    Real trailing-P/E-over-time series: each real daily close divided by the
    trailing-twelve-month EPS built from the EPS facts filed on or before that
    day (_ttm_from_known; see the point-in-time note above), each brought onto
    the price history's split basis (see THE PRICE BASIS above). Returns
    {date: trailing_pe}; a day with no complete TTM, a stale newest period or
    a non-positive TTM EPS is left out.
    Empty dict if no usable EPS series or split history exists (e.g. non-US
    filer with no XBRL coverage) -- callers must treat an empty result as
    "unavailable".
    """
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    fetcher = SECEDGARFetcher()
    annual_forms = ["10-K", "40-F", "20-F"]
    annual_facts: List[Tuple[str, str, float]] = []
    concept, unit = None, None
    # US-GAAP names first, then the IFRS ones (IFRS filers such as CCJ tag
    # "...EarningsLossPerShare"), each in the unit the filer reported it in.
    for concept in ("EarningsPerShareDiluted", "EarningsPerShareBasic",
                    "DilutedEarningsLossPerShare", "BasicEarningsLossPerShare"):
        unit = _filed_unit(fetcher, ticker, [concept], per_share=True)
        if unit is None:
            continue
        annual_facts = fetcher.extract_xbrl_concept_facts(ticker, concept, forms=annual_forms, full_year_only=True,
                                                          unit=unit)
        if annual_facts:
            break
    if not annual_facts or concept is None or unit is None:
        return {}
    eps_currency = unit.split("/")[0]
    quarterly_facts = fetcher.extract_xbrl_concept_facts(ticker, concept, forms=["10-Q", "10-K"], single_quarter_only=True,
                                                         unit=unit)
    splits = _split_history_or_none(ticker)
    if splits is None:
        return {}

    first_filed = min(filed for _, filed, _ in annual_facts)
    price_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, first_filed, datetime.now().strftime("%Y-%m-%d"))
    if price_hist is None or price_hist.empty:
        return {}
    closes = {_ymd(idx): float(c) for idx, c in price_hist["Close"].items()}
    days = sorted(closes)
    annual_facts = _per_share_on_price_basis(annual_facts, splits, days[-1])
    quarterly_facts = _per_share_on_price_basis(quarterly_facts, splits, days[-1])

    result: Dict[str, float] = {}
    for (day, annual_known), (_, q_known) in zip(_facts_known_by_day(annual_facts, days),
                                                 _facts_known_by_day(quarterly_facts, days)):
        ttm = _ttm_from_known(annual_known, q_known, day)
        if ttm is None:
            continue
        ttm_eps = ttm[0]
        rate = _close_rate(eps_currency, day)
        if ttm_eps > 0 and rate is not None:
            result[day] = round(closes[day] * rate / ttm_eps, 2)
    return result


def compute_trailing_pb_series(ticker: str) -> Dict[str, float]:
    """
    Real trailing-P/B-over-time series: for each real daily close, divided by
    the book value per share of the latest balance sheet whose equity AND
    share-count facts were both filed on or before that day (real total
    stockholders' equity over the real shares outstanding as of that same
    balance-sheet date, or the latest earlier count). Same point-in-time and
    split rules as compute_trailing_pe_series.

    Uses `StockholdersEquity` directly (the standard, near-universally
    tagged concept for book value) rather than deriving it as
    Assets-Liabilities -- verified against real filings that many companies
    (e.g. KO) never tag a standalone `Liabilities` fact at all (only
    sub-components like LiabilitiesCurrent), while StockholdersEquity is
    reliably present. Shares outstanding tries both the us-gaap concept and
    the DEI cover-page concept, since filers are inconsistent about which
    one they tag (also verified against real KO filings, which only use the
    DEI variant).

    Fix-Design Phase 1 (A5): replaces the previous flat
    `historical_5y_median_pb=2.1` constant used for every ticker on every
    date -- real regression test in tests/test_fundamentals_history.py.
    """
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    fetcher = SECEDGARFetcher()
    # Book value in the currency the filer reported it in; the close is
    # converted into it (see "Currency" above). IFRS filers tag book value
    # under "Equity", not the US-GAAP "StockholdersEquity" -- verified
    # against live SEC EDGAR data.
    equity_facts: List[Tuple[str, str, float]] = []
    equity_currency: Optional[str] = None
    for concept, forms in (("StockholdersEquity", ["10-Q", "10-K"]), ("Equity", ["10-Q", "10-K", "40-F", "20-F"])):
        equity_currency = _filed_unit(fetcher, ticker, [concept], per_share=False)
        if equity_currency is None:
            continue
        equity_facts = fetcher.extract_xbrl_concept_facts(ticker, concept, forms=forms, unit=equity_currency)
        if equity_facts:
            break
    share_facts = fetcher.extract_xbrl_concept_facts(ticker, "CommonStockSharesOutstanding", forms=["10-Q", "10-K"], unit="shares")
    if not share_facts:
        share_facts = fetcher.extract_xbrl_concept_facts(ticker, "EntityCommonStockSharesOutstanding", forms=["10-Q", "10-K", "40-F", "20-F"], unit="shares")
    if not equity_facts or not share_facts or equity_currency is None:
        return {}
    splits = _split_history_or_none(ticker)
    if splits is None:
        return {}

    first_filed = min(filed for _, filed, _ in equity_facts)
    price_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, first_filed, datetime.now().strftime("%Y-%m-%d"))
    if price_hist is None or price_hist.empty:
        return {}
    closes = {_ymd(idx): float(c) for idx, c in price_hist["Close"].items()}
    days = sorted(closes)

    result: Dict[str, float] = {}
    for (day, eq_known), (_, sh_known) in zip(_facts_known_by_day(equity_facts, days),
                                              _facts_known_by_day(share_facts, days)):
        if not eq_known or not sh_known:
            continue
        bs_end = max(eq_known)
        if _days_between(bs_end, day) > _PER_SHARE_MAX_STALENESS_DAYS:
            continue
        share_ends = [e for e in sh_known if e <= bs_end]
        if not share_ends:
            continue
        sh_end = max(share_ends)
        eq_filed, equity = eq_known[bs_end]
        sh_filed, shares = sh_known[sh_end]
        if shares <= 0:
            continue
        # The share count onto the price history's split basis (see THE
        # PRICE BASIS); equity is an amount and needs none.
        shares = shares * _split_factor(splits, sh_filed, days[-1])
        bvps = equity / shares
        rate = _close_rate(equity_currency, day)
        if bvps > 0 and rate is not None:
            result[day] = round(closes[day] * rate / bvps, 2)
    return result


# ---------------------------------------------------------------------------
# Real annual P/S and EV/EBITDA history (Fix-Design Phase 3, Factor 11 --
# Peer Group Valuation rebuild). Unlike compute_trailing_pe_series/
# _pb_series above (a full DAILY series, needed because those already fed a
# >=20-point median-window check), these are ANNUAL (one point per real
# fiscal year) -- Factor 11's own-history axis only needs a handful of real
# snapshots to judge a percentile/median trend, matching Factor 20's own
# real annual-cadence precedent (historical_operating_margin_series) rather
# than duplicating a full daily curve for two more metrics.
# ---------------------------------------------------------------------------

def _merged_annual_facts(fetcher: SECEDGARFetcher, ticker: str, concept_keys: List[str],
                         as_of_date: str) -> Dict[str, Tuple[str, float]]:
    """{fiscal year end: (filed, value)} -- what _merged_annual_xbrl_series
    returns, with the filing each value comes from: per year the last filing
    on or before as_of_date, of the first concept that has one. A value's
    filing date is its share basis (see THE PRICE BASIS)."""
    merged: Dict[str, Tuple[str, float]] = {}
    for concept in concept_keys:
        latest: Dict[str, Tuple[str, float]] = {}
        for end_date, filed, val in fetcher.extract_xbrl_concept_facts(
                ticker, concept, forms=["10-K", "40-F", "20-F"], full_year_only=True):
            if end_date > as_of_date or filed > as_of_date:
                continue
            if end_date not in latest or filed >= latest[end_date][0]:
                latest[end_date] = (filed, val)
        for end_date, fact in latest.items():
            if end_date not in merged:
                merged[end_date] = fact
    return merged


def _merged_annual_xbrl_series(fetcher: SECEDGARFetcher, ticker: str, concept_keys: List[str], as_of_date: Optional[str],
                               unit: Optional[str] = None) -> Dict[str, float]:
    """
    Merge a duration ("flow") XBRL concept's real annual full-fiscal-year
    facts across every real tag alias a filer might use for the same
    concept (e.g. a revenue-recognition tag change around 2018) -- the same
    alias-merge + full_year_only duration-filter reasoning already
    established locally inside compute_operating_margin_history_series and
    compute_beneish_m_score's `_flow_series`, factored out here so the new
    P/S and EV/EBITDA series below don't duplicate it a third time.

    ADVERSARIAL-REVIEW-STYLE FINDING (found 2026-08-21 while building
    compute_point_in_time_trailing_eps_growth_3yr, open_forward_growth_peg_
    point_in_time_gap.md): `extract_xbrl_concept_series` already supports
    real, correct `filed <= as_of_date` point-in-time filtering (see its
    own docstring), but this function never passed `as_of_date` through to
    it -- meaning a caller's own later `{d: v for d, v in series.items() if
    d <= as_of_date}` filter (end-date only) could still pick up a fact
    that was genuinely RESTATED/re-filed AFTER the real as_of_date being
    queried (e.g. a stock-split-adjusted comparative EPS figure filed in a
    LATER 10-K's comparative table), a real look-ahead-bias risk for any
    caller of this shared helper. `as_of_date` is now an optional
    parameter, passed straight through to the real, already-correct
    `extract_xbrl_concept_series` filtering -- default `None` (unchanged
    behavior) preserves every EXISTING caller's current behavior exactly,
    so this is a pure opt-in fix, not a silent behavior change to
    already-shipped callers. KNOWN, DELIBERATELY DEFERRED FOLLOW-UP: only
    the new EPS-growth caller opts in for now -- the other existing callers
    (revenue-growth, EBITDA, P/S, Beneish M-Score's revenue/OCF/capex
    series) share this SAME latent risk but were NOT re-audited/updated as
    part of this item, since doing so touches several already-shipped
    Fix-Design features each needing their own re-verification -- see
    open_merged_annual_series_lookahead_gap.md.
    """
    merged: Dict[str, float] = {}
    for concept in concept_keys:
        series = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-K", "40-F", "20-F"], full_year_only=True,
                                                     as_of_date=as_of_date, unit=unit)
        for date, val in series.items():
            if date not in merged:
                merged[date] = val
    return merged


# REVENUE (2026-10-07). One filing can report several revenue aliases for the
# same fiscal year, and they need not be the same figure. General Mills files
# its net sales (USD 18.1bn for FY2021) as RevenueFromContractWithCustomer-
# ExcludingAssessedTax and, beside it in the same 10-K since FY2019, a USD
# 2.2bn "Revenues"; Conagra, Campbell, L3Harris and Procter & Gamble did the
# same in earlier years. "First alias wins" took the part for the whole --
# General Mills at 17.5x sales, where it traded near 2x. A total is never
# smaller than a part of it, so of the aliases one filing reports for a year
# the largest is the revenue, with one exception: the excise-inclusive alias
# counts only when the filing reports no other. Philip Morris files 28.7bn of
# net revenue beside 76.0bn including excise taxes (2020); Alphatec files its
# only revenue figure under that alias. Aliases from different filings are not
# compared: the latest filing reporting the year stands, as a restatement does
# for any other fact.
_REVENUE_INCLUDING_TAX = "RevenueFromContractWithCustomerIncludingAssessedTax"


def _revenue_of_filing(values: Dict[str, float]) -> float:
    """The revenue among one filing's aliases for one year ({alias: value})."""
    net = [v for concept, v in values.items() if concept != _REVENUE_INCLUDING_TAX]
    return max(net) if net else values[_REVENUE_INCLUDING_TAX]


def _merged_annual_revenue_series(fetcher: SECEDGARFetcher, ticker: str, as_of_date: Optional[str],
                                  unit: Optional[str] = None) -> Dict[str, float]:
    """{fiscal year end: revenue} from the latest annual filing on or before
    as_of_date (None: any) that reports the year, under the rule above."""
    by_end: Dict[str, Dict[str, Tuple[str, float]]] = {}
    for concept in _XBRL_CONCEPT_MAP["total_revenue"]:
        for end, filed, val in fetcher.extract_xbrl_concept_facts(
                ticker, concept, forms=["10-K", "40-F", "20-F"], full_year_only=True, unit=unit):
            if as_of_date and (end > as_of_date or filed > as_of_date):
                continue
            seen = by_end.setdefault(end, {}).get(concept)
            if seen is None or filed >= seen[0]:
                by_end[end][concept] = (filed, val)
    series: Dict[str, float] = {}
    for end, facts in by_end.items():
        filed = max(f for f, _ in facts.values())
        series[end] = _revenue_of_filing({c: v for c, (f, v) in facts.items() if f == filed})
    return series


def _annual_revenue_fact(fetcher: SECEDGARFetcher, ticker: str, as_of_year: int,
                         as_of_date: Optional[str]) -> Optional[Dict[str, Any]]:
    """find_annual_fact for revenue, under the rule above: the latest fiscal
    year's fact, valued from every alias its filing reports for that year."""
    aliases = _XBRL_CONCEPT_MAP["total_revenue"]
    best = fetcher.find_annual_fact(ticker, aliases, as_of_year, as_of_date=as_of_date)
    if best is None:
        return None
    same_filing: Dict[str, Dict[str, Any]] = {}
    for concept in aliases:
        fact = fetcher.find_annual_fact(ticker, [concept], as_of_year, required_end_date=best.get("end"),
                                        as_of_date=as_of_date)
        if fact is not None and fact.get("accn") == best.get("accn") and fact.get("val") is not None:
            same_filing[concept] = fact
    if not same_filing:
        return best
    revenue = _revenue_of_filing({c: float(f["val"]) for c, f in same_filing.items()})
    return next(f for f in same_filing.values() if float(f["val"]) == revenue)


def _latest_on_or_before(series: Dict[str, float], as_of: str) -> Optional[float]:
    """Point-in-time snapshot lookup: the most recent real value in a {date: value} series filed on or before `as_of`."""
    eligible = sorted(d for d in series if d <= as_of)
    return series[eligible[-1]] if eligible else None


def _latest_dated_on_or_before(series: Dict[str, float], as_of: str) -> Optional[Tuple[str, float]]:
    """(date, value) of the most recent entry dated on or before `as_of`."""
    eligible = sorted(d for d in series if d <= as_of)
    return (eligible[-1], series[eligible[-1]]) if eligible else None


def _share_count_at(series: Dict[str, float], day: str) -> Optional[Tuple[str, float]]:
    """(date, count) of the latest share count on or before `day`, or None when
    it is more than _PER_SHARE_MAX_STALENESS_DAYS older (2026-10-07). Centrus
    Energy's us-gaap count stops in 2013, and its fiscal-2018 market value was
    priced on that count -- put through the 2014 reorganisation that Yahoo
    records as a split, a P/S of 0.00."""
    dated = _latest_dated_on_or_before(series, day)
    if dated is None or _days_between(dated[0], day) > _PER_SHARE_MAX_STALENESS_DAYS:
        return None
    return dated


def _usd_share_count_series(fetcher: SECEDGARFetcher, ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """Shares outstanding by date, filed on or before as_of_date (us-gaap,
    else the DEI cover-page concept)."""
    series = fetcher.extract_xbrl_concept_series(ticker, "CommonStockSharesOutstanding", forms=["10-Q", "10-K"],
                                                 as_of_date=as_of_date, unit="shares")
    if not series:
        series = fetcher.extract_xbrl_concept_series(ticker, "EntityCommonStockSharesOutstanding",
                                                     forms=["10-Q", "10-K", "40-F", "20-F"],
                                                     as_of_date=as_of_date, unit="shares")
    return series


def share_count_change(ticker: str, as_of_date: str, years: int = 3) -> Optional[Dict[str, Any]]:
    """Shares outstanding at the latest filing on or before as_of_date against
    the latest filing at least `years` before it, and the change (2026-10-07,
    for Factor 14: a company buying back its shares grows its EPS faster than
    its earnings). A split between the two is taken out: the earlier count is
    put on the later one's basis ("then"; "then_as_filed" is the filed
    figure). None when the split history is missing, or either count is
    (none within _PER_SHARE_MAX_STALENESS_DAYS before its date)."""
    series = _usd_share_count_series(SECEDGARFetcher(), ticker, as_of_date)
    if not series:
        return None
    now = _share_count_at(series, as_of_date)
    cut = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=365 * years)).strftime("%Y-%m-%d")
    then = _share_count_at(series, cut)
    if now is None or then is None or then[1] <= 0:
        return None
    splits = _split_history_or_none(ticker)
    if splits is None:
        return None
    # The earlier count onto the later one's share basis: multiplied by every
    # split between them (until 2026-10-07 a split between them meant no
    # comparison at all).
    factor = _split_factor(splits, then[0], now[0])
    then_on_basis = then[1] * factor
    return {"now_date": now[0], "now": now[1], "then_date": then[0], "then": then_on_basis,
            "then_as_filed": then[1], "split_factor": factor,
            "change_pct": round((now[1] / then_on_basis - 1.0) * 100.0, 1)}


def _median_recent_annual_series(series: Dict[str, float], as_of_date: str, lookback_years: int = 5, min_points: int = 3) -> Optional[float]:
    """
    Median of a real ANNUAL (one-point-per-fiscal-year) series within the
    lookback window before as_of_date. Same windowing construction as
    get_historical_median_pe above, but calibrated for annual cadence:
    that function requires >=20 points because it works off a full daily
    trailing-price series, a bar an annual series (at most ~5-10 real
    points across a 5-year window) could never clear. Uses Factor 20's own
    real-data-threshold precedent (>=3 real points) instead -- an
    ENGINEERING JUDGMENT CALL translating that precedent to a different
    (annual, not daily) series shape, not itself a course citation.
    """
    if not series:
        return None
    target = datetime.strptime(as_of_date, "%Y-%m-%d")
    cutoff = (target - timedelta(days=365 * lookback_years)).strftime("%Y-%m-%d")
    window = sorted(v for d, v in series.items() if cutoff <= d <= as_of_date and v > 0)
    if len(window) < min_points:
        return None
    mid = len(window) // 2
    if len(window) % 2 == 0:
        return round((window[mid - 1] + window[mid]) / 2.0, 2)
    return round(window[mid], 2)


def compute_annual_revenue_growth_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year YoY revenue growth (%), keyed by the LATER fiscal
    year's real filed period-end date -- e.g. {"2023-12-31": 18.4, ...}
    means "revenue grew 18.4% in the fiscal year ending 2023-12-31 vs. the
    prior real fiscal year".

    Built for Fix-Design Phase 4, Item 4: the course (course-pdf-32.pdf S3)
    defines WACHSTUMSWERTE ("Wachstumswerte" / Growth Stocks) by REVENUE
    growth >= 15%/yr -- a genuinely different metric from AVERAGE_GROWERS'
    PROFIT growth (fin.forward_eps_growth_3yr, see
    CategoryClassifier._match_average_growers). Before this fix,
    _match_wachstumswerte reused the same profit-growth figure as
    AVERAGE_GROWERS, collapsing two course-differentiated categories onto
    one metric. See CategoryClassifier._match_wachstumswerte for the
    consumer.

    Reuses the same annual (10-K/40-F/20-F, full_year_only=True) revenue
    XBRL series construction already established for
    compute_annual_ps_series/compute_gross_margin_history_series above
    (`_merged_annual_xbrl_series`), so this works for both US-GAAP and
    IFRS foreign-private-issuer filers, unlike a quarterly-only signal
    (compute_quarterly_momentum_signal) which requires 5+ real standalone
    quarterly facts most 20-F/40-F-only annual filers never file at all.

    A non-positive prior-year revenue (a data artifact -- no real going
    concern reports zero or negative revenue) is skipped rather than
    producing a nonsensical or divide-by-zero growth figure. Returns {} if
    fewer than two real annual revenue facts exist (e.g. a company with
    only one year of XBRL coverage, or none at all) -- callers must treat
    an empty series as an honest data gap, never fabricate a growth rate.
    """
    fetcher = SECEDGARFetcher()
    rev_series = _merged_annual_revenue_series(fetcher, ticker, as_of_date)
    if len(rev_series) < 2:
        return {}

    sorted_dates = sorted(rev_series.keys())
    result: Dict[str, float] = {}
    for i in range(1, len(sorted_dates)):
        prior_date, cur_date = sorted_dates[i - 1], sorted_dates[i]
        prior_rev, cur_rev = rev_series[prior_date], rev_series[cur_date]
        if prior_rev <= 0:
            continue
        result[cur_date] = round((cur_rev - prior_rev) / prior_rev * 100.0, 2)
    return result


def compute_point_in_time_revenue_growth(ticker: str, as_of_date: str) -> Optional[float]:
    """
    Most recent real YoY revenue growth (%) known as of `as_of_date` -- the
    latest entry of compute_annual_revenue_growth_series filed on/before
    that date. None (never a fabricated 0.0 or default) when no real
    two-consecutive-fiscal-year revenue comparison is available as of that
    date (single-year-of-coverage filer, e.g. a recent IPO, or no XBRL
    coverage at all) -- callers must treat None as an honest data gap and
    gate on a companion provenance flag rather than trusting a silent 0.0.
    """
    series = compute_annual_revenue_growth_series(ticker, as_of_date)
    eligible = {d: v for d, v in series.items() if d <= as_of_date}
    if not eligible:
        return None
    return eligible[max(eligible.keys())]


# How many fiscal years of filed revenue the DCF's starting growth spans
# (engineering judgment: three, since one year can be a one-off).
DCF_GROWTH_YEARS = 3


def compute_point_in_time_revenue_cagr(ticker: str, as_of_date: str) -> Optional[float]:
    """Compound annual revenue growth (%) over the last DCF_GROWTH_YEARS
    fiscal years filed by `as_of_date` -- fewer when fewer are on file, at
    least one -- or None.

    The DCF's starting growth (2026-10-06); it was the latest single year's
    growth. His theory gives no formula for it: "Schaetzen Sie aber
    konservativ und vorsichtig" (course-pdf-11.pdf p.10), and the past is
    "nur bedingt ein guter Indikator fuer die Zukunft" (p.8). So the rate is
    ENGINEERING JUDGMENT: the filer's own recent growth, faded to the terminal
    rate over the explicit forecast (analytics/dcf_engine). Until 2026-10-16
    this docstring justified it with two sentences from one held-out case
    (its DCF assumptions), not his method. Both endpoints are in the filer's
    own unit, so the rate is currency-neutral; a latest year more than
    _PER_SHARE_MAX_STALENESS_DAYS before the date, or a non-positive endpoint,
    gives None."""
    fetcher = SECEDGARFetcher()
    series = _merged_annual_revenue_series(fetcher, ticker, as_of_date)
    dates = sorted(d for d in series if d <= as_of_date)
    if len(dates) < 2 or _days_between(dates[-1], as_of_date) > _PER_SHARE_MAX_STALENESS_DAYS:
        return None
    window = dates[-(DCF_GROWTH_YEARS + 1):]
    base, latest = window[0], window[-1]
    years = (datetime.strptime(latest, "%Y-%m-%d") - datetime.strptime(base, "%Y-%m-%d")).days / 365.25
    if years < 0.9 or series[base] <= 0 or series[latest] <= 0:
        return None
    return round(((series[latest] / series[base]) ** (1.0 / years) - 1.0) * 100.0, 2)


def compute_point_in_time_trailing_eps_growth_3yr(ticker: str, as_of_date: str) -> Optional[float]:
    """
    Real trailing 3-year EPS CAGR as of as_of_date -- Fix-Design Phase 6
    (open_forward_growth_peg_point_in_time_gap.md, user-decided design): a
    genuine, honestly-labeled PROXY for forward-looking analyst EPS growth
    consensus. A real forward estimate isn't available from any free data
    source this project uses (SEC XBRL is filed actuals, not forecasts;
    yfinance's forward-looking fields are always TODAY's consensus, not
    point-in-time historical) -- see forward_eps_growth_3yr_provenance's
    own docstring in models.py for the full rationale and the accepted
    approximation gap (recent historical growth, not analyst expectations).

    Uses real annual (10-K/40-F/20-F) EarningsPerShareDiluted/
    EarningsPerShareBasic XBRL facts, same alias-merge convention as
    compute_annual_revenue_growth_series (_merged_annual_xbrl_series),
    which also makes this work for IFRS foreign-private-issuer filers, not
    just US-GAAP quarterly reporters. Returns an ANNUALIZED rate (a CAGR,
    not a raw 3-year cumulative change) so it's directly comparable to an
    annual real GDP growth rate the way AVERAGE_GROWERS' criterion needs.

    None (never a fabricated 0.0) when fewer than two real EPS facts at
    least ~2 real years apart exist as of this date, or when either
    endpoint's real EPS is non-positive -- a CAGR of negative/zero earnings
    has no honest real-number meaning (e.g. a turnaround from -$1.00 to
    +$0.50 EPS isn't a "150% CAGR" in any real sense).
    """
    detail = trailing_eps_growth_detail(ticker, as_of_date)
    return detail["cagr"] if detail is not None else None


# ENGINEERING JUDGMENT (a threshold, not a measurement): a base year whose EPS
# is under half of BOTH neighbouring years', or over twice both, is an outlier.
_EPS_BASE_OUTLIER_RATIO = 2.0


def trailing_eps_growth_detail(ticker: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """What compute_point_in_time_trailing_eps_growth_3yr measures, and what it
    rests on: {"cagr", "base_date", "base_eps", "latest_date", "latest_eps",
    "series" (the annual EPS filed by as_of_date, last five fiscal years),
    "base_note" (None, or why the base year is an outlier)}. None when there
    is no rate to measure.

    Why the base note (2026-10-06): the rate compares two endpoints only.
    Lockheed's 2017 EPS (USD 6.75) carried a one-off tax-reform charge between
    17.07 (2016) and 17.59 (2018), so its 3-year rate to 2020 read 53% and its
    PEG 0.26; the prompt then called that number "forward" growth."""
    fetcher = SECEDGARFetcher()
    facts = _merged_annual_facts(fetcher, ticker, ["EarningsPerShareDiluted", "EarningsPerShareBasic"], as_of_date)
    splits = _split_history_or_none(ticker)
    if splits is None:
        return None
    # Every year's EPS onto the share basis of as_of_date: divided by each
    # split between its filing and that day. Until 2026-10-07 no rate was
    # formed across a split at all -- Apple's FY2017 EPS, filed before its
    # 2020 four-for-one split, against FY2020's after it read as -21% "growth"
    # -- so a company that ever split in the window had no growth rate.
    eligible = {d: val / _split_factor(splits, filed, as_of_date) for d, (filed, val) in facts.items()
                if d <= as_of_date}
    if len(eligible) < 2:
        return None

    sorted_dates = sorted(eligible.keys())
    latest_date = sorted_dates[-1]
    latest_eps = eligible[latest_date]
    latest_dt = datetime.strptime(latest_date, "%Y-%m-%d")

    target_dt = latest_dt - timedelta(days=365 * 3)
    candidates = [d for d in sorted_dates if d <= target_dt.strftime("%Y-%m-%d")]
    if not candidates:
        return None
    base_date = candidates[-1]
    base_eps = eligible[base_date]

    years_elapsed = (latest_dt - datetime.strptime(base_date, "%Y-%m-%d")).days / 365.25
    if years_elapsed < 2.0:
        return None
    if latest_eps <= 0 or base_eps <= 0:
        return None

    i = sorted_dates.index(base_date)
    neighbours = [(d, eligible[d]) for d in sorted_dates[max(0, i - 1):i + 2] if d != base_date]
    base_note = None
    if neighbours and all(v > 0 for _, v in neighbours):
        low = all(base_eps * _EPS_BASE_OUTLIER_RATIO < v for _, v in neighbours)
        high = all(base_eps > v * _EPS_BASE_OUTLIER_RATIO for _, v in neighbours)
        if low or high:
            around = ", ".join(f"{v:.2f} in {d[:4]}" for d, v in neighbours)
            base_note = (f"BASE_YEAR_OUTLIER: the {base_date[:4]} EPS ({base_eps:.2f}) this rate starts from is "
                         f"{'under half' if low else 'over twice'} the neighbouring years' ({around}), so the "
                         f"rate measures a one-off {'rebound' if low else 'fall'}, not growth")
    return {
        "cagr": round((latest_eps / base_eps) ** (1.0 / years_elapsed) - 1.0, 4),
        "base_date": base_date, "base_eps": base_eps, "latest_date": latest_date, "latest_eps": latest_eps,
        "series": {d: eligible[d] for d in sorted_dates[-5:]},
        "base_note": base_note,
    }


def compute_annual_ebitda_series(ticker: str, as_of_date: Optional[str], unit: Optional[str] = None) -> Dict[str, float]:
    """
    Real per-fiscal-year EBITDA (real operating income + real D&A
    add-back), keyed by real filed period-end date. Building block for
    compute_annual_ev_ebitda_series below, and for the company's own
    instant EV/EBITDA multiple (see fetch_point_in_time_market_supplement).

    See the BUG FIX comment in fetch_point_in_time_financials_xbrl for the
    related, previously-undocumented-as-still-open `ebitda == ebit` gap
    this rebuild found and fixed at both point-in-time financials call
    sites -- this function is the standalone real series version of the
    same real D&A add-back.
    """
    fetcher = SECEDGARFetcher()
    op_series = _merged_annual_xbrl_series(fetcher, ticker, _XBRL_CONCEPT_MAP["operating_income"], as_of_date, unit=unit)
    if not op_series:
        return {}
    da_series = _merged_annual_xbrl_series(fetcher, ticker, _XBRL_CONCEPT_MAP["depreciation_amortization"], as_of_date, unit=unit)
    # A year with no combined D&A tag: depreciation plus the amortization of
    # intangibles, both tagged for it (2026-11-13, the snapshot's rule).
    dep_series = _merged_annual_xbrl_series(fetcher, ticker, _XBRL_CONCEPT_MAP["depreciation"], as_of_date, unit=unit)
    amort_series = _merged_annual_xbrl_series(fetcher, ticker, _XBRL_CONCEPT_MAP["amortization_of_intangibles"],
                                              as_of_date, unit=unit) if dep_series else {}
    for end_date, dep in dep_series.items():
        if end_date not in da_series and end_date in amort_series:
            da_series[end_date] = dep + amort_series[end_date]

    result: Dict[str, float] = {}
    for end_date, op_inc in op_series.items():
        # A fiscal year with no real D&A fact is skipped. It used to add back
        # 0.0, which put EBIT into an "EBITDA" series and so an EV/EBIT
        # multiple into Factor 11's EV/EBITDA own-history median.
        da = da_series.get(end_date)
        if da is None:
            continue
        ebitda = op_inc + da
        if ebitda > 0:
            result[end_date] = ebitda
    return result


def compute_annual_ps_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year Price-to-Sales history: real annual revenue, real
    shares outstanding as of that filing, and the real closing price on/
    before that fiscal year end -> market_cap / revenue. Fix-Design Phase 3,
    Factor 11's real multi-metric matrix (tech archetype's primary metric).

    Point-in-time (2026-09-26): only facts filed on or before `as_of_date`
    (None = today). Each share count is brought onto the price history's
    split basis (see THE PRICE BASIS above; until 2026-10-07 a year was
    dropped whenever any split came after its count). Revenue stays in the
    currency it was filed in; the fiscal-year-end market cap is converted into
    it at that date's rate (see "Currency" above).
    """
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    fetcher = SECEDGARFetcher()
    currency = _filed_unit(fetcher, ticker, _XBRL_CONCEPT_MAP["total_revenue"], per_share=False)
    if currency is None:
        return {}
    rev_series = _merged_annual_revenue_series(fetcher, ticker, as_of_date, unit=currency)
    if not rev_series:
        return {}

    shares_series = _usd_share_count_series(fetcher, ticker, as_of_date)
    splits = _split_history_or_none(ticker)
    if not shares_series or splits is None:
        return {}

    sorted_rev_dates = sorted(rev_series.keys())
    price_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, sorted_rev_dates[0], datetime.now().strftime("%Y-%m-%d"))
    if price_hist is None or price_hist.empty:
        return {}
    price_map = {_ymd(dt_idx): float(c) for dt_idx, c in price_hist["Close"].items()}
    basis = max(price_map)

    result: Dict[str, float] = {}
    for end_date, rev in rev_series.items():
        if rev <= 0:
            continue
        dated_shares = _share_count_at(shares_series, end_date)
        if dated_shares is None or dated_shares[1] <= 0:
            continue
        shares_date, shares = dated_shares
        shares = shares * _split_factor(splits, shares_date, basis)
        price = _latest_on_or_before(price_map, end_date)
        rate = _close_rate(currency, end_date)
        if not price or price <= 0 or rate is None:
            continue
        result[end_date] = round((price * rate * shares) / rev, 2)
    return result


def compute_annual_ev_ebitda_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year EV/EBITDA history, same annual-cadence
    construction as compute_annual_ps_series above. EV = real market cap
    (real price x real shares outstanding) + real total debt (LT+ST) -
    real cash, all as of the same fiscal year end used for the real EBITDA
    figure (compute_annual_ebitda_series). Fix-Design Phase 3, Factor 11's
    real multi-metric matrix (producer/commodity archetype's primary
    metric).
    """
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    fetcher = SECEDGARFetcher()
    # Same point-in-time, currency and split rules as compute_annual_ps_series:
    # EBITDA, debt and cash in the filer's reporting currency (the unit its
    # revenue was filed in, as for its statements), the market cap converted.
    currency = _filed_unit(fetcher, ticker, _XBRL_CONCEPT_MAP["total_revenue"], per_share=False)
    if currency is None:
        return {}
    ebitda_series = compute_annual_ebitda_series(ticker, as_of_date, unit=currency)
    if not ebitda_series:
        return {}

    shares_series = _usd_share_count_series(fetcher, ticker, as_of_date)
    splits = _split_history_or_none(ticker)
    if not shares_series or splits is None:
        return {}

    def _snapshot_series(concept_keys: List[str]) -> Dict[str, float]:
        merged: Dict[str, float] = {}
        for concept in concept_keys:
            s = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-Q", "10-K", "40-F", "20-F"],
                                                    as_of_date=as_of_date, unit=currency)
            for d, v in s.items():
                if d not in merged:
                    merged[d] = v
        return merged

    # Total debt at each balance-sheet date, composed by the snapshot's rules
    # (_compose_debt, 2026-11-13); the long-term and short-term lists used to be
    # added blindly, each from its own latest date, so a filer tagging
    # LongTermDebt (which includes its current maturities) and
    # LongTermDebtCurrent counted the maturities twice.
    debt_series = _composed_debt_series(fetcher, ticker, ["10-Q", "10-K", "40-F", "20-F"], as_of_date, currency)
    cash_series = _snapshot_series(_XBRL_CONCEPT_MAP["cash_and_equivalents"])

    sorted_dates = sorted(ebitda_series.keys())
    price_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, sorted_dates[0], datetime.now().strftime("%Y-%m-%d"))
    if price_hist is None or price_hist.empty:
        return {}
    price_map = {_ymd(dt_idx): float(c) for dt_idx, c in price_hist["Close"].items()}
    basis = max(price_map)

    result: Dict[str, float] = {}
    for end_date, ebitda in ebitda_series.items():
        dated_shares = _share_count_at(shares_series, end_date)
        if dated_shares is None or dated_shares[1] <= 0:
            continue
        shares_date, shares = dated_shares
        shares = shares * _split_factor(splits, shares_date, basis)
        price = _latest_on_or_before(price_map, end_date)
        rate = _close_rate(currency, end_date)
        if not price or price <= 0 or rate is None:
            continue
        mcap = price * rate * shares
        debt = _latest_on_or_before(debt_series, end_date)
        cash = _latest_on_or_before(cash_series, end_date)
        # Same rule as the point-in-time total_debt construction: debt that
        # composes and cash must be tagged, or the year is skipped. Untagged
        # debt and cash used to enter as 0.0, making EV == market cap.
        if debt is None or cash is None:
            continue
        ev = mcap + debt - cash
        if ev > 0:
            result[end_date] = round(ev / ebitda, 2)
    return result


# Per-share dividend concepts, in order of preference. Filers switch between
# them (KO tagged ...Declared until 2018 and ...CashPaid since), so each is
# built separately and a day takes the first concept that yields a value.
# The IFRS one (ifrs-full) is how a 40-F / 20-F filer states it: Cameco, in
# CAD per share, from its 2025 filing on -- before that it filed only total
# dividends paid, so it has no per-share dividend on file for earlier dates.
_DPS_CONCEPTS = ("CommonStockDividendsPerShareDeclared",
                 "CommonStockDividendsPerShareCashPaid",
                 "DistributionMadeToLimitedPartnerDistributionsDeclaredPerUnit",
                 "DistributionMadeToMemberOrLimitedPartnerPerUnitAmount",
                 "DividendsPaidOrdinarySharesPerShare")


def compute_operating_margin_history_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year operating margin history, keyed by real filed
    period-end date -- e.g. {"2019-09-28": 24.6, ...}. Built for Fix-Design
    Phase 3's Factor 20 rebuild (real "level vs. own history" and "own-
    history cycle-position percentile" axes), and replaces a flat 12.0
    constant that NO real point-in-time fetch path (fetch_point_in_time_
    financials_xbrl/_yfinance below) ever actually overrides -- the pydantic
    model default was silently identical for every ticker on earth on the
    real backtest path.

    Uses annual (10-K) revenue and operating-income XBRL series with
    `full_year_only=True` (real ~12-month-duration facts only), paired by
    exact matching end-date. Real bug found and fixed building this
    function: a 10-K's XBRL can carry a same-`end`-date quarterly (Q4-only)
    fact from a "Selected Quarterly Financial Data" footnote table alongside
    the true annual figure -- without the duration filter, whichever fact
    happened to be iterated/filed last silently overwrote the correct
    annual value (verified against real AAPL data: produced an impossible
    >100% operating margin for FY2017/FY2018 before this fix). See
    `SECEDGARFetcher._is_genuine_full_year_fact` in sec_edgar.py.
    """
    fetcher = SECEDGARFetcher()

    def _merged_series(concept_keys: List[str]) -> Dict[str, float]:
        # Merge across every alias rather than stopping at the first
        # non-empty one -- companies commonly switch which XBRL tag they use
        # for the same underlying concept over their reporting history (e.g.
        # ASC 606 revenue-recognition tag changes around 2018), so a
        # "first alias wins" approach silently truncates a real 10-year
        # history down to whatever narrow window that one tag covers
        # (verified against real AAPL data: "Revenues" alone only covers
        # 2016-2018; the ASC-606-era tag covers the more recent years).
        merged: Dict[str, float] = {}
        for concept in concept_keys:
            series = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-K", "40-F", "20-F"], full_year_only=True, as_of_date=as_of_date)
            for date, val in series.items():
                if date not in merged:
                    merged[date] = val
        return merged

    rev_series = _merged_annual_revenue_series(fetcher, ticker, as_of_date)
    if not rev_series:
        return {}

    op_series = _merged_series(_XBRL_CONCEPT_MAP["operating_income"])
    if not op_series:
        return {}

    result: Dict[str, float] = {}
    for end_date, rev in rev_series.items():
        if rev <= 0:
            continue
        op_inc = op_series.get(end_date)
        if op_inc is None:
            continue
        result[end_date] = round((op_inc / rev) * 100.0, 2)
    return result


def compute_gross_margin_history_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year gross margin history, keyed by real filed
    period-end date -- e.g. {"2019-09-28": 38.2, ...}. Built for Fix-Design
    Phase 3's Factor 6 rebuild (real "gross-margin percentile within the
    company's own real historical range" barrier-to-entry proxy,
    course-pdf-34.pdf S4.1). Direct sibling of
    compute_operating_margin_history_series above -- same annual (10-K/
    40-F/20-F) full-year-only XBRL construction and same real bug it
    avoids (a same-`end`-date quarterly footnote fact silently overwriting
    the true annual figure without the duration filter), just gross_profit
    instead of operating_income as the numerator.
    """
    fetcher = SECEDGARFetcher()

    def _merged_series(concept_keys: List[str]) -> Dict[str, float]:
        merged: Dict[str, float] = {}
        for concept in concept_keys:
            series = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-K", "40-F", "20-F"], full_year_only=True, as_of_date=as_of_date)
            for date, val in series.items():
                if date not in merged:
                    merged[date] = val
        return merged

    rev_series = _merged_annual_revenue_series(fetcher, ticker, as_of_date)
    if not rev_series:
        return {}

    gp_series = _merged_series(_XBRL_CONCEPT_MAP["gross_profit"])
    if not gp_series:
        return {}

    result: Dict[str, float] = {}
    for end_date, rev in rev_series.items():
        if rev <= 0:
            continue
        gp = gp_series.get(end_date)
        if gp is None:
            continue
        result[end_date] = round((gp / rev) * 100.0, 2)
    return result


def compute_total_debt_history_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year total debt (LongTermDebt + ShortTermBorrowings,
    summed) history, keyed by real filed period-end date -- e.g.
    {"2019-09-28": 1.2e9, ...}. Built for Fix-Design Phase 4, Item 6's real
    WERTZERSTOERER "trend-through-cycle" behavioral diagnostic
    (course-pdf-32.pdf S3-4: the course's definitive Value-Destroyer signal
    is rising debt + falling margins DURING a real economic upcycle, not a
    single point-in-time debt-level snapshot). Direct sibling of
    compute_operating_margin_history_series/compute_gross_margin_history_series
    above, EXCEPT debt is a balance-sheet ("instant") concept, not an
    income-statement duration concept -- so unlike those two functions this
    deliberately does NOT pass full_year_only=True (that filter checks for a
    genuine ~365-day fact *span*, which an instant/point-in-time balance-sheet
    fact never has -- passing it here would silently return an empty series
    for every filer). Restricting to `forms=["10-K", "40-F", "20-F"]` still
    keeps this to one balance-sheet snapshot per real fiscal year (the annual
    report's own "as of" date), matching the annual cadence of the margin
    series above so the two can be aligned by shared fiscal-year end-date.

    Real total_debt_lt/total_debt_st alias merging follows the same
    established pattern as the point-in-time fetch paths above (see
    fetch_point_in_time_financials_xbrl) -- a year is included only when
    BOTH components have a real XBRL fact for that period end-date.
    """
    fetcher = SECEDGARFetcher()

    def _merged_series(concept_keys: List[str]) -> Dict[str, float]:
        merged: Dict[str, float] = {}
        for concept in concept_keys:
            series = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-K", "40-F", "20-F"], as_of_date=as_of_date)
            for date, val in series.items():
                if date not in merged:
                    merged[date] = val
        return merged

    # Each year's debt composed by the snapshot's rules (_compose_debt,
    # 2026-11-13). The first long-term and the first short-term tag of a year
    # used to be added: LongTermDebt (which includes its current maturities)
    # plus LongTermDebtCurrent counted the maturities twice, and
    # LongTermDebtNoncurrent plus ShortTermBorrowings left them out.
    return {d: round(v, 2) for d, v in
            _composed_debt_series(fetcher, ticker, ["10-K", "40-F", "20-F"], as_of_date, None).items()}


def compute_total_debt_history_series_yfinance(ticker: str) -> Dict[str, float]:
    """
    Fallback for tickers with no SEC XBRL coverage (non-US filers). Direct
    sibling of compute_operating_margin_history_series_yfinance /
    compute_gross_margin_history_series_yfinance above -- same yfinance
    annual balance-sheet source, real "Total Debt" row per fiscal year.
    Fix-Design Phase 4, Item 6.
    """
    try:
        import yfinance as yf
        balance = _statement(yf.Ticker(ticker).get_balance_sheet(freq="yearly"))
    except Exception:
        return {}
    if balance is None:
        return {}

    result: Dict[str, float] = {}
    for col in balance.columns:
        try:
            debt = _cell(balance, "TotalDebt", col)
            if debt is None:
                continue
            result[_ymd(col)] = round(debt, 2)
        except Exception:
            continue
    return result


def compute_fcf_margin_history_series(ticker: str, as_of_date: Optional[str]) -> Dict[str, float]:
    """
    Real per-fiscal-year free-cash-flow margin history
    ((OperatingCashFlow - Capex) / Revenue * 100), keyed by real filed
    period-end date. Built for Fix-Design Phase 3's Factor 17 rebuild --
    the course's qualitative "cash-flow predictability" pillar of the real
    Buffett ownership test (see evaluate_factor_17_whole_company_durability
    in src/workflows/micro/ for the full course citation). No prior real
    OCF/FCF historical series existed in this module before this function.

    Mirrors compute_operating_margin_history_series's construction exactly
    (same real annual duration-filtered XBRL series via
    `_merged_annual_xbrl_series`, same "% of revenue" normalization so a
    raw dollar FCF trend from a genuinely growing company doesn't read as
    "volatile" just because the dollar figures scale up over time).

    Requires a real OCF fact AND a real capex fact for the year; a year
    missing either is skipped, not zeroed. (Capex used to be a 0.0 add-back
    for an untagged year, which reported that year's operating cash flow as
    its free cash flow.)
    """
    fetcher = SECEDGARFetcher()
    rev_series = _merged_annual_revenue_series(fetcher, ticker, as_of_date)
    if not rev_series:
        return {}
    ocf_series = _merged_annual_xbrl_series(fetcher, ticker, _XBRL_CONCEPT_MAP["operating_cash_flow"], as_of_date)
    if not ocf_series:
        return {}
    capex_series = _merged_annual_xbrl_series(fetcher, ticker, _XBRL_CONCEPT_MAP["capex"], as_of_date)

    result: Dict[str, float] = {}
    for end_date, rev in rev_series.items():
        if rev <= 0:
            continue
        ocf = ocf_series.get(end_date)
        capex = capex_series.get(end_date)
        if ocf is None or capex is None:
            continue
        fcf = ocf - capex
        result[end_date] = round((fcf / rev) * 100.0, 2)
    return result


def compute_fcf_margin_history_series_yfinance(ticker: str) -> Dict[str, float]:
    """
    Fallback for tickers with no SEC XBRL coverage (non-US filers), same
    established fallback-chain pattern as
    compute_operating_margin_history_series_yfinance. Explicitly
    lower-confidence and shorter (typically ~4 years) than the real XBRL
    series above.
    """
    try:
        import yfinance as yf
        tk = yf.Ticker(ticker)
        income = _statement(tk.get_income_stmt(freq="yearly"))
        cashflow = _statement(tk.get_cash_flow(freq="yearly"))
    except Exception:
        return {}
    if income is None or cashflow is None:
        return {}

    result: Dict[str, float] = {}
    for col in income.columns:
        try:
            rev = _cell(income, "TotalRevenue", col)
            if rev is None or rev <= 0:
                continue
            if col not in cashflow.columns:
                continue
            # The first of the two OCF rows yfinance carries, as before: a
            # present-but-empty first row is not replaced by the second.
            ocf_row = next((r for r in ("Operating Cash Flow", "Total Cash From Operating Activities")
                            if r in cashflow.index), None)
            ocf = _cell(cashflow, ocf_row, col) if ocf_row is not None else None
            if ocf is None:
                continue
            # A year with no real capex row is skipped, same as the XBRL
            # series above -- never a 0.0 capex that reports OCF as FCF.
            capex_raw = _cell(cashflow, "Capital Expenditure", col)
            if capex_raw is None:
                continue
            fcf = ocf - abs(capex_raw)
            result[_ymd(col)] = round((fcf / rev) * 100.0, 2)
        except Exception:
            continue
    return result


def _ifrs_derived_total_liabilities_series(fetcher, ticker: str, as_of_date: str) -> Dict[str, float]:
    """Total liabilities per period for an IFRS filer that tags no bare `Liabilities`.

    CCJ is the confirmed case: its `ifrs-full` facts carry CurrentLiabilities and
    NoncurrentLiabilities but no total, so the Beneish LVGI term (and anything
    else needing a leverage ratio) had nothing to read. This sums the two real
    components per period end-date, and only for dates where BOTH are present --
    a partial sum would understate leverage, which is worse than declining to
    answer.

    Falls back to Assets - Equity when the split is unavailable but both of those
    are, which is the same identity from the other side of the balance sheet.
    Returns {} when neither route resolves, so the caller degrades honestly.
    """
    def _series(concepts):
        merged: Dict[str, float] = {}
        for c in concepts:
            try:
                s = fetcher.extract_xbrl_concept_series(ticker, c, forms=["10-K", "40-F", "20-F"], as_of_date=as_of_date)
            except Exception:
                continue
            for d, v in s.items():
                merged.setdefault(d, v)
        return {d: v for d, v in merged.items() if d <= as_of_date}

    cur = _series(["CurrentLiabilities", "LiabilitiesCurrent"])
    non = _series(["NoncurrentLiabilities", "LiabilitiesNoncurrent"])
    both = {d: cur[d] + non[d] for d in cur if d in non}
    if both:
        return both

    assets = _series(["Assets"])
    equity = _series(["Equity", "EquityAttributableToOwnersOfParent", "StockholdersEquity"])
    return {d: assets[d] - equity[d] for d in assets if d in equity}


def compute_beneish_m_score(ticker: str, as_of_date: str) -> Optional[Tuple[float, str]]:
    """
    Real 8-variable Beneish (1999) M-Score, built from two consecutive real
    annual XBRL periods, point-in-time filtered to as_of_date. Fix-Design
    Phase 3, Factor 19 -- replaces `beneish_m_score` staying at the pydantic
    model's neutral default (-2.45, comfortably inside the "transparent"
    bucket) for every ticker with no real computation ever run, which
    silently presented a "clean GAAP accounting" signal for ~99.9% of the
    universe. Returns (m_score, "REAL_8_VARIABLE"), or None (an honest data
    gap, never the neutral default presented as if computed) when fewer than
    two full years of every required concept -- SG&A included -- had been
    FILED by as_of_date for this filer.

    Standard academic formula, all 8 variables real:
      DSRI = (Receivables_t/Sales_t) / (Receivables_t-1/Sales_t-1)
      GMI  = GrossMargin_t-1 / GrossMargin_t
      AQI  = (1-(CurrentAssets_t+PPE_t)/Assets_t) / (1-(CurrentAssets_t-1+PPE_t-1)/Assets_t-1)
      SGI  = Sales_t / Sales_t-1
      DEPI = DepreciationRate_t-1 / DepreciationRate_t
      SGAI = (SGA_t/Sales_t) / (SGA_t-1/Sales_t-1)
      LVGI = Leverage_t / Leverage_t-1   (Leverage = TotalLiabilities/TotalAssets)
      TATA = (NetIncome_t - OperatingCashFlow_t) / Assets_t
      M = -4.84 + 0.92*DSRI + 0.528*GMI + 0.404*AQI + 0.892*SGI
              + 0.115*DEPI - 0.172*SGAI + 4.679*TATA - 0.327*LVGI
    """
    fetcher = SECEDGARFetcher()

    def _flow_series(concept_keys: List[str]) -> Dict[str, float]:
        # Duration/flow concepts (income statement, cash flow) -- real
        # ~12-month facts only, same duration-filter reasoning as
        # compute_operating_margin_history_series above.
        merged: Dict[str, float] = {}
        for concept in concept_keys:
            # Filed on or before as_of_date, not merely ended by it: a fiscal
            # year's figures are not knowable until its 10-K is filed.
            s = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-K", "40-F", "20-F"], full_year_only=True,
                                                    as_of_date=as_of_date)
            for d, v in s.items():
                if d not in merged:
                    merged[d] = v
        return merged

    def _instant_series(concept_keys: List[str]) -> Dict[str, float]:
        # Balance-sheet (instant/snapshot) concepts -- no duration to filter
        # on at all; applying full_year_only here would wrongly discard
        # every real fact (verified: AccountsReceivableNetCurrent/
        # PropertyPlantAndEquipmentNet returned zero years for real AAPL
        # data until this distinction was made).
        merged: Dict[str, float] = {}
        for concept in concept_keys:
            s = fetcher.extract_xbrl_concept_series(ticker, concept, forms=["10-K", "40-F", "20-F"],
                                                    as_of_date=as_of_date)
            for d, v in s.items():
                if d not in merged:
                    merged[d] = v
        return merged

    rev = _merged_annual_revenue_series(fetcher, ticker, as_of_date)
    gp = _flow_series(_XBRL_CONCEPT_MAP["gross_profit"])
    net_inc = _flow_series(_XBRL_CONCEPT_MAP["net_income"])
    op_cf = _flow_series(_XBRL_CONCEPT_MAP["operating_cash_flow"])
    dep = _flow_series(_XBRL_CONCEPT_MAP["depreciation_amortization"])
    sga = _flow_series(_XBRL_CONCEPT_MAP["sga_expense"])

    assets = _instant_series(_XBRL_CONCEPT_MAP["total_assets"])
    cur_assets = _instant_series(_XBRL_CONCEPT_MAP["current_assets"])
    liab = _instant_series(_XBRL_CONCEPT_MAP["total_liabilities"])
    if len(liab) < 2:
        # IFRS filers commonly tag no bare total-liabilities concept (CCJ
        # confirmed: CurrentLiabilities + NoncurrentLiabilities only). Without
        # this the LVGI term has nothing to read and the whole M-Score is
        # abandoned, which is how two of six calibration cases ended up on the
        # -2.45 UNAVAILABLE sentinel.
        derived = _ifrs_derived_total_liabilities_series(fetcher, ticker, as_of_date)
        for d, v in derived.items():
            liab.setdefault(d, v)
    receivables = _instant_series(_XBRL_CONCEPT_MAP["receivables"])
    ppe = _instant_series(_XBRL_CONCEPT_MAP["ppe"])

    # SG&A is required like every other input (2026-09-26). It used to be
    # optional, and a filer that tags no SG&A line (LMT) got a "7-variable"
    # score: the published 8-variable formula with the -0.172*SGAI term
    # dropped, which is the formula evaluated at SGAI = 0 (a neutral SGAI is
    # about 1), not a model Beneish published. Such a filer now has no score.
    common_dates = sorted(
        set(rev) & set(gp) & set(net_inc) & set(op_cf) & set(dep)
        & set(assets) & set(cur_assets) & set(liab) & set(receivables) & set(ppe) & set(sga)
    )
    if len(common_dates) < 2:
        return None

    t, t1 = common_dates[-1], common_dates[-2]  # most recent real period, prior real period

    if rev[t] <= 0 or rev[t1] <= 0 or assets[t] <= 0 or assets[t1] <= 0:
        return None

    dsri = (receivables[t] / rev[t]) / (receivables[t1] / rev[t1]) if receivables[t1] > 0 else None

    gm_t = gp[t] / rev[t]
    gm_t1 = gp[t1] / rev[t1]
    gmi = gm_t1 / gm_t if gm_t != 0 else None

    aqi_t = 1.0 - (cur_assets[t] + ppe[t]) / assets[t]
    aqi_t1 = 1.0 - (cur_assets[t1] + ppe[t1]) / assets[t1]
    aqi = aqi_t / aqi_t1 if aqi_t1 not in (None, 0) else None

    sgi = rev[t] / rev[t1]

    deprate_t = dep[t] / (dep[t] + ppe[t]) if (dep[t] + ppe[t]) > 0 else None
    deprate_t1 = dep[t1] / (dep[t1] + ppe[t1]) if (dep[t1] + ppe[t1]) > 0 else None
    depi = deprate_t1 / deprate_t if (deprate_t not in (None, 0) and deprate_t1 is not None) else None

    sgai_t = sga[t] / rev[t]
    sgai_t1 = sga[t1] / rev[t1]
    sgai = sgai_t / sgai_t1 if sgai_t1 != 0 else None

    lvg_t = liab[t] / assets[t]
    lvg_t1 = liab[t1] / assets[t1]
    lvgi = lvg_t / lvg_t1 if lvg_t1 != 0 else None

    tata = (net_inc[t] - op_cf[t]) / assets[t]

    if (dsri is None or gmi is None or aqi is None or sgi is None or depi is None
            or sgai is None or lvgi is None):
        return None

    m_score = (
        -4.84 + 0.92 * dsri + 0.528 * gmi + 0.404 * aqi + 0.892 * sgi
        + 0.115 * depi - 0.172 * sgai + 4.679 * tata - 0.327 * lvgi
    )
    return round(m_score, 2), "REAL_8_VARIABLE"


def compute_operating_margin_history_series_yfinance(ticker: str) -> Dict[str, float]:
    """
    Fallback for tickers with no SEC XBRL coverage (non-US filers -- e.g.
    M8G/SAX, confirmed 0 years from the XBRL path). yfinance's historical
    annual income statement, explicitly lower-confidence and shorter
    (typically ~4 years) than the real XBRL series -- matches this module's
    established fallback-chain pattern (see fetch_point_in_time_financials_yfinance).
    """
    try:
        import yfinance as yf
        income = _statement(yf.Ticker(ticker).get_income_stmt(freq="yearly"))
    except Exception:
        return {}
    if income is None:
        return {}

    result: Dict[str, float] = {}
    for col in income.columns:
        try:
            rev = _cell(income, "TotalRevenue", col)
            op_inc = _cell(income, "OperatingIncome", col)
            if rev is None or op_inc is None or rev <= 0:
                continue
            result[_ymd(col)] = round((op_inc / rev) * 100.0, 2)
        except Exception:
            continue
    return result


def compute_gross_margin_history_series_yfinance(ticker: str) -> Dict[str, float]:
    """
    Fallback for tickers with no SEC XBRL coverage (non-US filers). Direct
    sibling of compute_operating_margin_history_series_yfinance above --
    same yfinance annual income-statement source, just Gross Profit instead
    of Operating Income as the numerator. Fix-Design Phase 3, Factor 6
    rebuild.
    """
    try:
        import yfinance as yf
        income = _statement(yf.Ticker(ticker).get_income_stmt(freq="yearly"))
    except Exception:
        return {}
    if income is None:
        return {}

    result: Dict[str, float] = {}
    for col in income.columns:
        try:
            rev = _cell(income, "TotalRevenue", col)
            gp = _cell(income, "GrossProfit", col)
            if rev is None or gp is None or rev <= 0:
                continue
            result[_ymd(col)] = round((gp / rev) * 100.0, 2)
        except Exception:
            continue
    return result


_TTM_QUARTERS_MAX_SPAN_DAYS = 300  # four consecutive quarter-ends span ~273 days (engineering judgment)


def compute_trailing_dividend_yield_series(ticker: str) -> Dict[str, float]:
    """Trailing-twelve-month dividend per share / close, per trading day, from
    the dividend facts FILED on or before that day (same point-in-time, split
    and currency rules as compute_trailing_pe_series: a dividend declared in
    CAD is set against the day's close converted into CAD).

    The TTM is the latest fiscal-year figure plus the quarters since, less the
    same quarters a year earlier (_ttm_from_known); for a filer that tags no
    fiscal-year figure, four consecutive filed quarters. A day with neither is
    left out. It used to sum whatever quarters had a period end before the day
    -- a quarter ~40 days before it was filed, and one, two or three quarters
    when that was all there was -- and kept using a concept the filer had
    stopped tagging years earlier.
    """
    from .sqlite_cache import GLOBAL_DIRECT_FETCHER

    fetcher = SECEDGARFetcher()
    per_concept = []
    for concept in _DPS_CONCEPTS:
        unit = _filed_unit(fetcher, ticker, [concept], per_share=True)
        if unit is None:
            continue
        quarterly = fetcher.extract_xbrl_concept_facts(ticker, concept, forms=["10-Q", "10-K"],
                                                       single_quarter_only=True, unit=unit)
        annual = fetcher.extract_xbrl_concept_facts(ticker, concept, forms=["10-K", "40-F", "20-F"],
                                                    full_year_only=True, unit=unit)
        if quarterly or annual:
            per_concept.append((annual, quarterly, unit.split("/")[0]))
    if not per_concept:
        return {}
    splits = _split_dates_or_none(ticker)
    if splits is None:
        return {}

    first_filed = min(filed for a, q, _ in per_concept for _, filed, _ in a + q)
    price_hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, first_filed, datetime.now().strftime("%Y-%m-%d"))
    if price_hist is None or price_hist.empty:
        return {}
    closes = {_ymd(idx): float(c) for idx, c in price_hist["Close"].items()}
    days = sorted(closes)

    result: Dict[str, float] = {}
    for annual_facts, quarterly_facts, dps_currency in per_concept:
        for (day, annual_known), (_, q_known) in zip(_facts_known_by_day(annual_facts, days),
                                                     _facts_known_by_day(quarterly_facts, days)):
            if day in result:
                continue
            ttm = _ttm_from_known(annual_known, q_known, day)
            if ttm is None:
                ends = sorted(q_known)[-4:]
                if (len(ends) < 4 or _days_between(ends[0], ends[-1]) > _TTM_QUARTERS_MAX_SPAN_DAYS
                        or _days_between(ends[-1], day) > _PER_SHARE_MAX_STALENESS_DAYS):
                    continue
                ttm = (sum(q_known[e][1] for e in ends), ends[-1], min(q_known[e][0] for e in ends))
            ttm_dps, _newest, earliest_filed = ttm
            if any(sd > earliest_filed for sd in splits):
                continue
            rate = _close_rate(dps_currency, day)
            if rate is None:
                continue
            price = closes[day] * rate
            if price > 0 and ttm_dps >= 0:
                result[day] = round(ttm_dps / price, 4)
    return dict(sorted(result.items()))


def compute_quarterly_momentum_signal(ticker: str, as_of_date: str) -> Optional[Dict[str, float]]:
    """
    Real quarter-over-quarter revenue/EPS acceleration signal, built from
    genuine single-quarter XBRL facts (never restated/YTD-cumulative
    figures) that had actually been filed as of as_of_date -- see
    extract_xbrl_concept_series's filed-date check.

    Compares the most recent quarter's year-over-year growth to the PRIOR
    quarter's year-over-year growth (not simple sequential quarter-over-
    quarter, which is noisy for seasonal businesses), for both revenue and
    diluted/basic EPS. This is what "priced-in growth" / "earnings surprise
    potential" actually needs: is the growth trajectory accelerating or
    decelerating recently, not just its current level.

    Requires a genuine quarter ~350-380 days before both the most recent
    quarter and the one before it -- found by searching for the closest
    actual date match, NOT by assuming a fixed "4 positions back" offset.
    SEC filers routinely have gaps in their standalone quarterly facts (most
    notably: a fiscal Q4 is very often never filed as its own discrete
    quarterly fact at all -- it's embedded only in the annual 10-K total,
    confirmed directly against real AAPL data), so "4 positions back" is
    frequently NOT "1 year back" and would silently compare the wrong
    quarters. Returns None if the company doesn't have enough real
    quarterly history with a genuine year-ago match (e.g. foreign
    20-F/40-F-only filers, which report annually only, or pre-revenue
    companies) -- callers must treat None as an honest data gap, never
    fabricate a momentum figure.
    """
    fetcher = SECEDGARFetcher()

    revenue_series: Dict[str, float] = {}
    best_max_date = ""
    for concept in _XBRL_CONCEPT_MAP["total_revenue"]:
        s = fetcher.extract_xbrl_concept_series(ticker, concept, as_of_date=as_of_date, single_quarter_only=True)
        if s and max(s.keys()) > best_max_date:
            revenue_series = s
            best_max_date = max(s.keys())

    eps_series = fetcher.extract_xbrl_concept_series(ticker, "EarningsPerShareDiluted", as_of_date=as_of_date, single_quarter_only=True)
    if not eps_series:
        eps_series = fetcher.extract_xbrl_concept_series(ticker, "EarningsPerShareBasic", as_of_date=as_of_date, single_quarter_only=True)

    def _find_year_ago_match(sorted_desc: List[Tuple[str, float]], target_date: str) -> Optional[Tuple[str, float]]:
        """Closest entry whose end date is genuinely ~350-380 days before target_date, by real date math."""
        target_dt = datetime.strptime(target_date, "%Y-%m-%d")
        for d, v in sorted_desc:
            if d >= target_date:
                continue
            span = (target_dt - datetime.strptime(d, "%Y-%m-%d")).days
            if span in range(350, 381):
                return d, v
            if span > 380:
                break  # sorted descending -- past this point nothing closer will be found
        return None

    def _yoy_acceleration(series: Dict[str, float]) -> Optional[Tuple[float, float, float]]:
        if len(series) < 5:
            return None
        sorted_desc = sorted(series.items(), key=lambda kv: kv[0], reverse=True)
        d0, q0 = sorted_desc[0]
        d1, q1 = sorted_desc[1]
        match_now = _find_year_ago_match(sorted_desc, d0)
        match_prior = _find_year_ago_match(sorted_desc, d1)
        if match_now is None or match_prior is None:
            return None
        _, q4 = match_now
        _, q5 = match_prior
        if q4 == 0 or q5 == 0:
            return None
        yoy_now = (q0 - q4) / abs(q4) * 100.0
        yoy_prior = (q1 - q5) / abs(q5) * 100.0
        return round(yoy_now, 1), round(yoy_prior, 1), round(yoy_now - yoy_prior, 1)

    rev_result = _yoy_acceleration(revenue_series)
    eps_result = _yoy_acceleration(eps_series)
    if rev_result is None and eps_result is None:
        return None

    out: Dict[str, float] = {}
    if rev_result is not None:
        out["revenue_yoy_now_pct"], out["revenue_yoy_prior_pct"], out["revenue_acceleration_pct"] = rev_result
    if eps_result is not None:
        out["eps_yoy_now_pct"], out["eps_yoy_prior_pct"], out["eps_acceleration_pct"] = eps_result
    return out


def get_historical_median_pe(pe_series: Dict[str, float], as_of_date: str, lookback_years: int = 5) -> Optional[float]:
    """Median of a trailing-PE series over the N years prior to as_of_date — real 'own valuation range', not a hardcoded constant."""
    if not pe_series:
        return None
    target = datetime.strptime(as_of_date, "%Y-%m-%d")
    cutoff = (target - timedelta(days=365 * lookback_years)).strftime("%Y-%m-%d")
    window = sorted(v for d, v in pe_series.items() if cutoff <= d <= as_of_date and v > 0)
    if len(window) < 20:  # require a reasonably populated window before trusting the median
        return None
    mid = len(window) // 2
    if len(window) % 2 == 0:
        return round((window[mid - 1] + window[mid]) / 2.0, 2)
    return round(window[mid], 2)


# ---------------------------------------------------------------------------
# Point-in-time shares outstanding (needed for a real market cap instead of
# the "every company has exactly 100,000,000 shares" fabrication)
# ---------------------------------------------------------------------------

def fetch_point_in_time_shares_outstanding(ticker: str, as_of_date_or_year) -> Optional[Tuple[float, str]]:
    """
    Real point-in-time shares outstanding from SEC XBRL, or None. There is no
    fallback count: yfinance's CURRENT share count used to be returned
    (tagged YFINANCE_FALLBACK) whenever no XBRL fact passed, i.e. a figure
    from after as_of_date standing in for the historical one. yfinance's
    count is still used, but only as the plausibility reference below.

    Accepts either a real `as_of_date` string ("2016-03-15", preferred --
    filters by real SEC filing date, closing the same look-ahead gap fixed
    in fetch_point_in_time_financials_xbrl) or a legacy `as_of_year` int
    (coarser fiscal-year-covered filtering, for callers with no real date).

    Fix-Design Phase 6 (open_shares_outstanding_xbrl_scale_gap.md): a real,
    genuinely-filed SEC XBRL fact can still be the WRONG fact -- e.g. SPG's
    `CommonStockSharesOutstanding` has exactly one real fact (val=8000),
    almost certainly a subsidiary preferred/unit instrument mistagged under
    the common-stock element, not SPG's real ~330M common share count. Every
    XBRL candidate is now cross-checked against yfinance's current share
    count as a plausibility (order-of-magnitude) gate before being accepted --
    within 10x in either direction, chosen to comfortably pass real cases
    where the two sources legitimately differ (a company mid-buyback/
    secondary-offering, or a genuinely low-share-count issuer like BRK.A)
    while still rejecting an off-by-~40,000x mistagged fact like SPG's. This
    is NOT a live-data-only requirement -- when yfinance itself is
    unavailable, an XBRL candidate is still accepted as-is (matches the
    pre-fix behavior for that case) rather than being rejected for lack of a
    reference to check it against.
    """
    fetcher = SECEDGARFetcher()
    as_of_date = as_of_date_or_year if isinstance(as_of_date_or_year, str) else None
    as_of_year = int(as_of_date_or_year[:4]) if isinstance(as_of_date_or_year, str) else as_of_date_or_year

    # Fix-Design Phase 6 (open_otly_historical_preset_dead_code_gap.md
    # investigation): yfinance's `info["sharesOutstanding"]` is always
    # TODAY's current count, with no point-in-time awareness at all. When a
    # real stock split has occurred between as_of_date and today (confirmed
    # live: OTLY did a real 1-for-20 REVERSE split on 2025-02-18, so its
    # yfinance "current" share count is ~20x too FEW shares for a 2021
    # point-in-time request), this reference is not just imprecise -- it's
    # off by the split ratio, materially corrupting any market-cap-derived
    # figure that trusts it. Compounded by real dilution/buybacks in the
    # gap between as_of_date and today (which a naive inverse-split-ratio
    # back-adjustment can't cleanly separate out), so a "corrected" number
    # would still be an unverifiable guess, not real data -- ENGINEERING
    # JUDGMENT CALL (not course-specified): treat the yfinance reference as
    # completely unusable (neither for the plausibility gate below nor as
    # the final fallback value) whenever a split is detected, rather than
    # presenting a still-uncertain "corrected" number as if reliable. Only
    # checked for the real `as_of_date` string form -- the legacy
    # `as_of_year`-int calling convention has no reliable "as of" instant to
    # compare split dates against, so it keeps the pre-existing behavior.
    def _split_occurred_since(as_of: str) -> bool:
        try:
            import yfinance as yf
            splits = yf.Ticker(ticker).splits
            if splits is None or splits.empty:
                return False
            as_of_dt = datetime.strptime(as_of, "%Y-%m-%d")
            return any(idx.to_pydatetime().replace(tzinfo=None) > as_of_dt for idx in splits.index)
        except Exception:
            return False

    split_makes_yf_reference_unreliable = as_of_date is not None and _split_occurred_since(as_of_date)

    yf_reference: Any = "_NOT_FETCHED_YET"

    def _yfinance_reference_shares() -> Optional[float]:
        nonlocal yf_reference
        if split_makes_yf_reference_unreliable:
            return None
        if yf_reference == "_NOT_FETCHED_YET":
            yf_reference = None
            try:
                import yfinance as yf
                info = yf.Ticker(ticker).info or {}
                shares = info.get("sharesOutstanding")
                if shares:
                    yf_reference = float(shares)
            except Exception:
                pass
        return yf_reference

    for concept in _XBRL_CONCEPT_MAP["shares_outstanding"]:
        # max_fact_age_years=3: shares outstanding is required on every real
        # 10-K/10-Q, so an actively-reporting annual filer's worst-case gap
        # (as-of date sits the day before a new annual report drops) is a
        # calendar-year difference of 2 -- 3 leaves a full year of margin for
        # a delayed filing without weakening the actual catch (a filer that
        # quietly stopped tagging a concept, e.g. BRK.A's dei concept, dead
        # since 2011, is off by over a decade either way). Without this
        # staleness gate, that one remaining real-but-ancient fact can pass
        # the order-of-magnitude plausibility check below purely by
        # coincidence and get stamped as if it were a fresh point-in-time SEC
        # fact -- adversarial-review finding, open_shares_outstanding_xbrl_
        # scale_gap.md (bound widened from an initial 2 to 3 per a second
        # independent adversarial pass, which live-verified 2 already had
        # zero margin for real annual filers like CCJ/OTLY).
        res = fetcher.extract_xbrl_concept(
            ticker, concept, as_of_year=as_of_year, as_of_date=as_of_date, max_fact_age_years=3,
        )
        if res is None or res[0] <= 0:
            continue
        candidate = res[0]
        ref = _yfinance_reference_shares()
        if ref is None or ref <= 0 or (0.1 <= candidate / ref <= 10.0):
            return candidate, PROVENANCE_SEC_XBRL
        # else: real fact, implausible order-of-magnitude vs a real reference
        # -- keep trying the remaining aliases rather than accepting it.

    # No SEC XBRL count: a dated observation from yfinance's share-count
    # history, never today's count.
    if as_of_date is not None:
        dated = _dated_yfinance_share_count(ticker, as_of_date)
        if dated is not None:
            return dated, PROVENANCE_YFINANCE_SHARES_HISTORY
    return None


_SHARES_HISTORY_CACHE: Dict[str, Any] = {}


def _dated_yfinance_share_count(ticker: str, as_of_date: str) -> Optional[float]:
    """Median of yfinance's dated shares-outstanding observations in the
    _SHARES_HISTORY_WINDOW_DAYS up to and including as_of_date, or None.

    The median over a short trailing window rather than the single latest
    observation because that series carries occasional one-day spikes; the
    window also bounds staleness. Nothing after as_of_date is read.
    """
    if ticker not in _SHARES_HISTORY_CACHE:
        series = None
        try:
            import yfinance as yf
            raw = yf.Ticker(ticker).get_shares_full(start="2000-01-01", end=None)
            if raw is not None and len(raw) > 0:
                # The calendar date of each observation in its own timezone
                # (what tz_localize(None) kept), never converted to UTC.
                series = sorted(((_ymd(i), float(v)) for i, v in zip(raw.index, raw.values)
                                 if v is not None and float(v) > 0), key=lambda kv: kv[0])
        except Exception as exc:  # network / provider failure -> not measured
            logger.warning("yfinance share-count history unavailable for %s: %s", ticker, exc)
        _SHARES_HISTORY_CACHE[ticker] = series
    series = _SHARES_HISTORY_CACHE[ticker]
    if not series:
        return None
    start = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=_SHARES_HISTORY_WINDOW_DAYS)).strftime("%Y-%m-%d")
    window = [v for d, v in series if start < d <= as_of_date]
    if not window:
        return None
    return float(median(window))


PROVENANCE_REMAINING_PERFORMANCE_OBLIGATION = "SEC_XBRL_REMAINING_PERFORMANCE_OBLIGATION"
_RPO_CONCEPT = "RevenueRemainingPerformanceObligation"


def fetch_point_in_time_order_backlog(ticker: str, as_of_date: str,
                                      trading_currency: Optional[str]) -> Optional[Tuple[float, str, str]]:
    """(contract backlog in the trading currency, its period end, its filing
    date), or None.

    The backlog SEC filers report under ASC 606 as remaining performance
    obligations: revenue under contract not yet earned. Lockheed's USD 147.1bn
    at 2020-12-31 is exactly the backlog its 10-K states. Until 2026-10-06 no
    source filled `order_backlog_usd` for any company.

    The latest period end filed on or before as_of_date, as that filing
    stated it. None when the filer tags no such fact (not every business has a
    contract backlog -- absent is never zero), when the newest one is older
    than an overdue annual report (_PER_SHARE_MAX_STALENESS_DAYS), when one
    filing states two different values for the same date, or when a filer
    reporting in another currency has no rate at the period end (a balance at
    a date converts at that date's rate)."""
    fetcher = SECEDGARFetcher()
    unit = _filed_unit(fetcher, ticker, [_RPO_CONCEPT], per_share=False)
    if unit is None:
        return None
    facts = [(end, filed, val) for end, filed, val in
             fetcher.extract_xbrl_concept_facts(ticker, _RPO_CONCEPT, unit=unit) if filed <= as_of_date]
    if not facts:
        return None
    end = max(e for e, _, _ in facts)
    filed = max(fl for e, fl, _ in facts if e == end)
    values = {v for e, fl, v in facts if e == end and fl == filed}
    if len(values) != 1 or _days_between(end, as_of_date) > _PER_SHARE_MAX_STALENESS_DAYS:
        return None
    value: Optional[float] = values.pop()
    if trading_currency and unit != trading_currency:
        from . import fx
        value = fx.convert(value, unit, trading_currency, end)
        if value is None:
            return None
    return value, end, filed


def fetch_point_in_time_market_supplement(ticker: str, as_of_date: str,
                                          trading_currency: Optional[str],
                                          listing_country: Optional[str] = None) -> Dict[str, Any]:
    """
    Bundle of real point-in-time market-data fields data_fetcher.py needs to
    replace its fabricated as_of_date branch: shares outstanding (for a real
    market cap), beta (real OLS vs SPY), and historical trailing-P/E median
    (the real "own valuation range" the course's Average Growers/Cyclicals
    exit rules require, rather than a flat 18.0/19.5 constant for every
    ticker). Every field carries its own honest provenance; fields that
    can't be sourced from real data are simply absent from the returned dict
    (never filled with a plausible-looking guess) — callers must treat an
    absent key as UNAVAILABLE, not substitute a default of their own.

    `trading_currency` is the listing's (src/dal/listings.py). The statement
    amounts returned for P/S and EV (revenue, debt, cash, EBITDA) are
    converted into it (convert_statement_currency) -- they are divided by a
    market cap in that currency -- and are absent when they cannot be.
    """
    out: Dict[str, Any] = {}
    as_of_year = int(as_of_date[:4])

    shares_res = fetch_point_in_time_shares_outstanding(ticker, as_of_date)
    if shares_res is not None:
        out["shares_outstanding"], out["shares_outstanding_provenance"] = shares_res

    # Fix-Design Phase 6 (open_insider_form4_data_gap.md): real, point-in-time
    # SEC Form 4 insider activity for the market-side (TickerMarketData)
    # fields -- in-process-memoized in sec_form4.py, so this is a cache hit
    # when fetch_point_in_time_financials_xbrl below has already computed
    # the same (ticker, as_of_date) pair, not a second real fetch.
    insider_activity = sec_form4.compute_point_in_time_insider_activity(ticker, as_of_date)
    if insider_activity is not None:
        out["insider_buying_3m_usd"] = insider_activity["buying_3m_usd"]
        out["insider_selling_3m_usd"] = insider_activity["selling_3m_usd"]
        out["insider_activity_provenance"] = sec_form4.PROVENANCE_SEC_FORM4
        out["insider_transactions"] = insider_activity["transactions"]

    # The listing's beta (compute_listing_beta: against SPY daily, or under
    # HOMM_BETA_BASIS against its home index weekly, with how it was read).
    beta_val, beta_prov, beta_basis = compute_listing_beta(ticker, as_of_date, listing_country)
    if beta_val is not None:
        out["beta"] = beta_val
        out["beta_provenance"] = beta_prov
    if beta_basis:
        out["beta_basis"] = beta_basis

    backlog = fetch_point_in_time_order_backlog(ticker, as_of_date, trading_currency)
    if backlog is not None:
        out["order_backlog"], out["order_backlog_period_end"], _filed = backlog
        out["order_backlog_provenance"] = PROVENANCE_REMAINING_PERFORMANCE_OBLIGATION

    pe_series = compute_trailing_pe_series(ticker)
    if pe_series:
        median_pe = get_historical_median_pe(pe_series, as_of_date)
        if median_pe is not None:
            out["historical_5y_median_pe"] = median_pe
            out["trailing_pe_series"] = pe_series
            out["valuation_history_provenance"] = PROVENANCE_SEC_XBRL

    # Real P/B history (Fix-Design A5) -- same construction as the P/E
    # series above, replaces the previous flat historical_5y_median_pb=2.1
    # constant. The instant price_to_book is the latest point on/before
    # as_of_date; callers needing the median for a valuation-band check use
    # `trailing_pb_series` + get_historical_median_pe (generic despite the
    # name -- it just medians a {date: value} series).
    pb_series = compute_trailing_pb_series(ticker)
    if pb_series:
        sorted_pb = sorted(pb_series.items())
        as_of_pb = [v for d, v in sorted_pb if d <= as_of_date]
        if as_of_pb:
            out["price_to_book"] = as_of_pb[-1]
        median_pb = get_historical_median_pe(pb_series, as_of_date)
        if median_pb is not None:
            out["historical_5y_median_pb"] = median_pb
            out["historical_5y_median_pb_provenance"] = PROVENANCE_SEC_XBRL
            out["trailing_pb_series"] = pb_series

    # Real annual P/S and EV/EBITDA own-history (Fix-Design Phase 3, Factor
    # 11's real multi-metric matrix) -- see compute_annual_ps_series /
    # compute_annual_ev_ebitda_series / _median_recent_annual_series above
    # for the real per-year construction and the >=3-real-point threshold
    # (Factor 20's own precedent) each median already enforces.
    ps_series = compute_annual_ps_series(ticker, as_of_date)
    if ps_series:
        median_ps = _median_recent_annual_series(ps_series, as_of_date)
        if median_ps is not None:
            out["historical_5y_median_ps"] = median_ps
            out["historical_5y_median_ps_provenance"] = PROVENANCE_SEC_XBRL

    ev_ebitda_series = compute_annual_ev_ebitda_series(ticker, as_of_date)
    if ev_ebitda_series:
        median_ev_ebitda = _median_recent_annual_series(ev_ebitda_series, as_of_date)
        if median_ev_ebitda is not None:
            out["historical_5y_median_ev_ebitda"] = median_ev_ebitda
            out["historical_5y_median_ev_ebitda_provenance"] = PROVENANCE_SEC_XBRL

    div_series = compute_trailing_dividend_yield_series(ticker)
    if div_series:
        sorted_div = sorted(div_series.items())
        as_of_vals = [v for d, v in sorted_div if d <= as_of_date]
        if as_of_vals:
            out["dividend_yield"] = as_of_vals[-1]

    # Raw real financials for P/S and EV (Fix-Design A5) -- computed here by
    # the caller (data_fetcher.py) once it has a real market_cap, since P/S
    # and EV both need market_cap which itself depends on this function's
    # own shares_outstanding output (mcap = price * shares_out).
    fin_result = _fetch_point_in_time_financials_xbrl_detailed(ticker, as_of_date)
    if fin_result is not None:
        fin_data, fin_provenance, fin_field_provs = fin_result
        fin_data = convert_statement_currency(fin_data, trading_currency)
        out["statement_amounts_currency"] = fin_data.amounts_currency
        if fin_data.total_revenue is not None and fin_data.total_revenue > 0:
            out["total_revenue"] = fin_data.total_revenue
        # Fix-Design Phase 6 (open_ev_debt_cash_zero_vs_none_gap.md): this
        # function's own docstring promises fields absent from the dict when
        # not real -- total_debt/cash_and_equivalents used to be set
        # unconditionally (fin_data.total_debt is ALWAYS a non-None float,
        # 0.0 when genuinely unavailable), so data_fetcher.py's own
        # `real_debt is not None and real_cash is not None` EV gate was
        # always true regardless of whether the underlying figures were
        # real, silently understating EV for coverage-gap filers like CCJ.
        # Gate on the real per-field provenance instead.
        if fin_data.total_debt is not None and fin_data.total_debt_provenance != PROVENANCE_UNAVAILABLE:
            out["total_debt"] = fin_data.total_debt
            out["total_debt_provenance"] = fin_data.total_debt_provenance
        if fin_data.cash_and_equivalents is not None and fin_data.cash_and_equivalents_provenance != PROVENANCE_UNAVAILABLE:
            out["cash_and_equivalents"] = fin_data.cash_and_equivalents
            out["cash_and_equivalents_provenance"] = fin_data.cash_and_equivalents_provenance
        out["fundamentals_provenance"] = fin_provenance
        # Real instant EBITDA (Fix-Design Phase 3, Factor 11) -- now genuinely
        # computed (real operating income + real D&A add-back) since the
        # `ebitda == ebit` bug fix in fetch_point_in_time_financials_xbrl
        # above; used by the caller (data_fetcher.py) to derive a real
        # ev_to_ebitda = ev_calc / ebitda_ttm, mirroring how ps_val is
        # derived from total_revenue just above. Only when D&A itself was
        # tagged: an untagged D&A leaves ebitda == operating income, and
        # dividing EV by that would report an EV/EBIT multiple as EV/EBITDA.
        if fin_data.ebitda is not None and fin_data.ebitda > 0 and is_measured(fin_field_provs.get("ebitda_provenance")):
            out["ebitda_ttm"] = fin_data.ebitda
            out["ebitda_provenance"] = fin_provenance

    return out
