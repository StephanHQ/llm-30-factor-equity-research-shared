"""
Real target-price and CRV resolution -- the single source of truth for
"target price" and "chance-risk-ratio" (CRV) across the whole pipeline
(archetype classification, Factor 15, Point 21's CRV gate).

Fix-Design Phase 2 ("Valuation spine"): previously up to four independent
CRV values could exist for the same ticker/date, because target price was
computed differently (or fabricated as a fixed percentage of current price)
at each site (src/workflows/step1_classifier.py, src/workflows/verification/
Point 21, src/workflows/verification/step_21_crv.py Factor 15's own local flat-growth DCF, and
the backtest's ATR-gated CRV, removed with the backtest on 2026-10-15). This module
is the one real computation the analysis-time sites (classifier, Factor 15,
Point 21) now all call, collapsing three of those four into one.

Target-price precedence (course-cited, course-pdf-33.pdf p.24:
"Verschiedene Varianten bestehen zur Setzung von Kurszielen. Eine davon ist
die Bewertung uber Discounted-Cash-Flow-Modelle... oder eine
Peergroup-Analyse."), mirroring the course's own stated order of reliability:
  1. DCF -- real FCFF schedule (dcf_engine.dcf_forecast_years() years) from
     real financials: measured revenue,
     share count, WACC, total debt and cash, each checked by its provenance.
  2. Historical P/E band -- real trailing EPS x this ticker's own real
     5-year median P/E.
  3. Peer multiple -- real trailing EPS x the real same-sector peer median P/E.
  4. Unavailable -- disqualify (return None) rather than guess.

There used to be a step 0, "SOTP", that read SOTPEngine.CASE_STUDY_SOTP_PROFILES
-- hand-typed segment revenues and peer multiples for three case-study
tickers. It was a memorised valuation of the held-out cases, so it is gone. So
is the share-count fallback that re-derived shares as market_cap / price (which
returned exactly 1e8 whenever the market cap had been built as price * 1e8) or
as revenue * 1.5 / price.
"""

import logging
from typing import Optional, Tuple

from pydantic import BaseModel

logger = logging.getLogger(__name__)

from ..dal.models import TickerMarketData, FinancialStatementData
from .dcf_engine import DCFEngine, DCFValuationResult
from .sotp_engine import SOTPValuationResult

_NOT_MEASURED = (None, "", "UNAVAILABLE", "COURSE_CASE_STUDY_FIXTURE", "STALE_CARRIED_FORWARD")  # a fixture tag is not a measurement (same set as src/workflows/_step_kit.NOT_MEASURED)


class TargetPriceResult(BaseModel):
    target_price: float
    source: str  # "DCF" | "HISTORICAL_PE_BAND" | "PEER_MULTIPLE"
    dcf_result: Optional[DCFValuationResult] = None
    # Kept for schema compatibility with stored results; nothing sets it since
    # the hand-typed SOTP profiles were removed.
    sotp_result: Optional[SOTPValuationResult] = None


class CRVResult(BaseModel):
    """The single real CRV computation -- target price, stop price, and the
    resulting ratio -- consumed by the archetype classifier, Factor 15, and
    verification Point 21 alike, so they can no longer numerically diverge."""
    target_price: float
    target_source: str
    stop_price: float
    stop_source: str  # "ATR" (a CRV is only built on a real ATR stop)
    crv_ratio: float
    target_price_result: Optional[TargetPriceResult] = None


def _measured_shares_outstanding(market: TickerMarketData) -> Optional[float]:
    """The real share count on this record's price basis, or None.

    Never re-derived. The old helper fell back to market_cap / current_price --
    which handed back exactly 100,000,000 whenever the market cap had itself
    been built as price * 1e8 -- and then to revenue * 1.5 / price.
    """
    if getattr(market, "shares_outstanding_provenance", "UNAVAILABLE") in _NOT_MEASURED:
        return None
    shares = market.shares_outstanding
    return shares if shares and shares > 0 else None


def _measured_price(market: TickerMarketData) -> Optional[float]:
    if getattr(market, "market_data_provenance", "UNAVAILABLE") in _NOT_MEASURED:
        return None
    return market.current_price if market.current_price and market.current_price > 0 else None


# The perpetual growth rate of the terminal value, and the rate the
# explicit-period revenue growth fades to. Homm's rule for it: a company that
# can pass inflation into its prices grows at the inflation rate, "2 %, das
# ist das Ziel der Zentralbanken", and "Grundsätzlich gilt, dass die
# Wachstumsrate durch das BIP- beziehungsweise das Marktwachstum gedeckelt
# ist" (course-pdf-11 S2). A property of the method, not a stand-in for data.
DCF_TERMINAL_GROWTH_PCT = 2.0


def same_currency(fin: FinancialStatementData, market: TickerMarketData) -> bool:
    """True when the statement amounts and the share price are in one stated
    currency. A DCF value per share, an EV or a burn-to-market-cap ratio sets
    one against the other; data_fetcher converts the statements into the
    listing's trading currency, and anything that did not come through there
    (or could not be converted) is not compared with a price."""
    return fin.amounts_currency is not None and fin.amounts_currency == getattr(market, "trading_currency", None)


def currency_mismatch_reason(fin: FinancialStatementData, market: TickerMarketData) -> str:
    """Why the statement amounts cannot be set against the price ("" when they
    can). A currency nobody recorded is not a currency that differs: the two
    used to share one sentence, "the statements are not in the price's
    currency", which stated a mismatch that had not been measured."""
    if same_currency(fin, market):
        return ""
    if fin.amounts_currency is None:
        return "the statements' currency was not recorded, so their amounts cannot be set against the price"
    trading = getattr(market, "trading_currency", None)
    return (f"the statements are in {fin.amounts_currency}, the price in {trading}" if trading
            else f"the statements are in {fin.amounts_currency}; the price's currency was not recorded")


def dcf_operating_inputs(ticker: str, as_of_date: str, fin: FinancialStatementData) -> Optional[dict]:
    """The company-specific DCF inputs (dcf_operating_inputs_or_reason), or None."""
    return dcf_operating_inputs_or_reason(ticker, as_of_date, fin)[0]


def dcf_operating_inputs_or_reason(ticker: str, as_of_date: str,
                                   fin: FinancialStatementData) -> Tuple[Optional[dict], str]:
    """The company-specific DCF inputs, each MEASURED from its own filings, or
    (None, the first one that is not) -- the reason was not kept until
    2026-10-16, so no report could say why a company had no DCF.

    DCFEngine takes no defaults for these any more (it used to default to
    6.0% growth, 21% tax, 3.5% capex, 3.2% D&A and 0.5% NWC for every
    company). Here each comes from the filer's own point-in-time data:
      * base revenue, EBIT margin (cycle-normalized, see below), gross margin;
      * initial revenue growth = the compound growth over the last three
        fiscal years filed (fundamentals_history.compute_point_in_time_
        revenue_cagr, engineering judgment under his "konservativ und
        vorsichtig", course-pdf-11 p.10; fading -- it was the latest single
        year's growth);
      * tax rate = the filer's effective rate, or after a loss or a net tax
        benefit the statutory rate its tax note states
        (fundamentals_history.compute_point_in_time_tax_rate, course-pdf-11
        p.9), named in the schedule's summary when it is the latter;
      * gross margin where measured -- display only (2026-10-16): it never
        gated a cash flow, but did gate the whole DCF;
      * capex / revenue, D&A / revenue (EBITDA - EBIT) and operating working
        capital / revenue from the same filed statements -- current assets
        less cash and short-term investments, less current liabilities other
        than debt due within a year (2026-10-17; it was current assets less
        current liabilities, cash and current debt included);
      * cash net of debt in the bridge includes short-term investments where
        the filer tags them at its cash's date (2026-10-17), and non-current
        marketable securities, preferred stock and noncontrolling interests
        where it tags them at the bridge's date (2026-11-13; Apple's USD
        134.5bn of long-dated securities were left out);
      * WACC, total debt and cash, each behind its provenance.
    """
    if fin.fundamentals_data_provenance in _NOT_MEASURED:
        return None, "the company's statements were not measured at the date"
    rev = fin.total_revenue
    if rev is None or rev <= 0:
        return None, "no positive revenue was measured"
    if getattr(fin, "wacc_pct_provenance", "UNAVAILABLE") in _NOT_MEASURED or fin.wacc_pct is None:
        why = getattr(fin, "wacc_unavailable_reason", "")
        return None, "no WACC" + (f": {why}" if why else "")
    if fin.total_debt_provenance in _NOT_MEASURED or fin.total_debt is None:
        return None, "total debt was not measured"
    if fin.cash_and_equivalents_provenance in _NOT_MEASURED or fin.cash_and_equivalents is None:
        return None, "cash was not measured"
    op_wc = (fin.operating_working_capital
             if getattr(fin, "operating_working_capital_provenance", "UNAVAILABLE") not in _NOT_MEASURED else None)
    if op_wc is None:
        why = getattr(fin, "operating_working_capital_basis", "")
        return None, "operating working capital was not measured" + (f": {why}" if why else "")
    missing = [n for n, v in (("capital expenditure", fin.capital_expenditures), ("EBITDA", fin.ebitda),
                              ("EBIT", fin.ebit)) if v is None]
    if missing:
        why = getattr(fin, "operating_income_basis", "") if fin.ebit is None else ""
        return None, (" and ".join(missing) + (" was" if len(missing) == 1 else " were") + " not measured"
                      + (f" ({why})" if why else ""))
    assert fin.ebitda is not None and fin.ebit is not None and fin.capital_expenditures is not None
    if fin.ebitda < fin.ebit:
        return None, "EBITDA was measured below EBIT (no positive D&A to project)"
    ebit_margin = _cycle_normalized_ebit_margin(fin)
    if ebit_margin is None:
        return None, "no operating margin was measured"
    from ..dal import fundamentals_history as fh
    tax, tax_basis = fh.compute_point_in_time_tax_rate(ticker, as_of_date)
    if tax is None:
        return None, tax_basis or "no tax rate"
    growth = fh.compute_point_in_time_revenue_cagr(ticker, as_of_date)
    if growth is None:
        return None, (f"no compound revenue growth over the last {fh.DCF_GROWTH_YEARS} fiscal years could be "
                      f"measured")
    gross = fin.gross_margin_pct if fin.gross_profit_provenance not in _NOT_MEASURED else None
    # The terminal year's capex floor: depreciation, i.e. D&A less the
    # amortization of acquired intangibles where the filer tags it.
    amort = (fin.amortization_of_intangibles
             if getattr(fin, "amortization_of_intangibles_provenance", "UNAVAILABLE") not in _NOT_MEASURED else None)
    d_and_a = fin.ebitda - fin.ebit
    floor, floor_basis = ((max(0.0, d_and_a - amort) / rev * 100.0, "its D&A less the amortization of acquired "
                           "intangibles, which no capex replaces") if amort is not None
                          else (d_and_a / rev * 100.0, "its D&A in full (no amortization of intangibles is tagged)"))
    claims, liquid, bridge = dcf_bridge(fin)
    return {
        "base_revenue": rev,
        "base_ebit_margin_pct": ebit_margin,
        "base_gross_margin_pct": gross,
        "initial_revenue_growth_pct": growth,
        "initial_growth_basis": f"compound revenue growth over the last {fh.DCF_GROWTH_YEARS} filed fiscal years",
        "terminal_revenue_growth_pct": DCF_TERMINAL_GROWTH_PCT,
        "wacc_pct": fin.wacc_pct,
        "terminal_growth_pct": DCF_TERMINAL_GROWTH_PCT,
        "effective_tax_rate_pct": tax * 100.0,
        "tax_basis": tax_basis or None,
        "capex_to_revenue_pct": abs(fin.capital_expenditures) / rev * 100.0,
        "da_to_revenue_pct": (fin.ebitda - fin.ebit) / rev * 100.0,
        "nwc_change_to_revenue_pct": op_wc / rev * 100.0,
        "terminal_capex_floor_pct": floor,
        "terminal_capex_floor_basis": floor_basis,
        "total_debt": claims,
        "cash_and_equivalents": liquid,
        "bridge_basis": bridge,
    }, ""


def dcf_bridge(fin: FinancialStatementData) -> Tuple[float, float, str]:
    """(the claims the DCF's bridge deducts from enterprise value, the liquid
    assets it adds, the line naming each) -- for a statement whose debt and
    cash are measured (the caller checks them).

    Debt, then preferred stock and noncontrolling interests (2026-11-13);
    cash, short-term investments (2026-10-17) and non-current marketable
    securities (2026-11-13). Each later item counts only where it is tagged at
    the date of the balance sheet the bridge reads -- its operating working
    capital's, which the debt and the cash share; one tagged only at an earlier
    date is not on that balance sheet. Short-term investments keep their own
    rule: at the cash's date. A negative noncontrolling interest is no claim on
    the equity and is not deducted. Without any of the later items the line is
    the one before 2026-11-13, word for word."""
    assert fin.total_debt is not None and fin.cash_and_equivalents is not None
    from ..dal.fx import money
    ccy = fin.amounts_currency

    def _m(v: float) -> str:
        return f"{money(v / 1e6, ccy, ',.0f')}m"

    def _m_small(v: float) -> str:  # the later items: below USD 10m with a decimal, not "0m"
        return _m(v) if abs(v) >= 10e6 else f"{money(v / 1e6, ccy, ',.1f')}m"

    sti = (fin.short_term_investments
           if getattr(fin, "short_term_investments_provenance", "UNAVAILABLE") not in _NOT_MEASURED else None)
    dates = fin.balance_sheet_dates or {}
    day = dates.get("operating_working_capital")

    def _at_day(field: str) -> Optional[float]:
        value = getattr(fin, field, None)
        if value is None or getattr(fin, f"{field}_provenance", "UNAVAILABLE") in _NOT_MEASURED:
            return None
        return value if day and dates.get(field) == day else None

    securities = _at_day("noncurrent_marketable_securities")
    claims = [(name, v) for name, v in (("preferred stock", _at_day("preferred_stock")),
                                        ("minority interests", _at_day("noncontrolling_interest")))
              if v is not None and v > 0]
    line = (f"debt {_m(fin.total_debt)}" + "".join(f" plus {name} {_m_small(v)}" for name, v in claims)
            + f" less cash {_m(fin.cash_and_equivalents)}"
            + (f" and short-term investments {_m(sti)}" if sti is not None else
               " (no short-term investments tagged at its date)")
            + (f" and non-current marketable securities {_m_small(securities)}" if securities else ""))
    return (fin.total_debt + sum(v for _, v in claims),
            fin.cash_and_equivalents + (sti or 0.0) + (securities or 0.0), line)


def _cycle_normalized_ebit_margin(fin: FinancialStatementData) -> Optional[float]:
    """Operating margin for the DCF base year, normalized when the company is
    demonstrably at a cyclical trough.

    ENGINEERING JUDGMENT, not a course rule. A DCF projects the base year
    forward for a decade; feeding it a trough margin extrapolates the trough
    forever, the standard failure mode of discounting a cyclical at the bottom.
    (Rule 5, 2026-10-18: this docstring used to reason from one held-out case's
    valuation and Homm's view of it.)

    The normalization is deliberately narrow, so it cannot quietly flatter a
    company that is simply deteriorating:
      * it only fires when the current margin sits in the BOTTOM DECILE of this
        company's OWN real operating-margin history (the same real series
        Factor 20's cycle percentile and Factor 14's trough cap already read),
      * it needs at least 5 real historical years, so a short series cannot
        manufacture a trough,
      * and it normalizes to the MEDIAN of that real history -- mid-cycle, not
        the peak.

    Everything else keeps the reported margin. A structurally declining company
    with no trough signature is unaffected, which is the point: this corrects a
    known modelling error, it does not decide that any given company recovers.
    """
    current = fin.operating_margin_pct
    series = getattr(fin, "historical_operating_margin_series", None) or {}
    if len(series) < 5 or current is None:
        return current

    values = sorted(series.values())
    percentile = sum(1 for v in values if v <= current) / len(values)
    if percentile > 0.10:
        return current

    median = values[len(values) // 2]
    # Never normalize DOWNWARD, and never rescue a company whose own history is
    # loss-making throughout -- in both cases the reported margin is the honest
    # base and the trough reading is not the reason the DCF is low.
    if median <= 0.0 or median <= current:
        return current
    return median


def _dcf_target(ticker: str, as_of_date: str, market: TickerMarketData,
                fin: FinancialStatementData) -> Tuple[Optional[DCFValuationResult], str]:
    """The DCF that sets the target -- one with a positive per-share value --
    or (None, why there is none)."""
    price = _measured_price(market)
    if price is None:
        return None, "no measured price"
    shares = _measured_shares_outstanding(market)
    if shares is None:
        return None, "no measured share count"
    # The inputs before the currency: statements that were not read have no
    # currency to compare, and the first input missing is the reason that is
    # true (it used to be the currency sentence for any company whose
    # statements were not read at all).
    dcf_inputs, why = dcf_operating_inputs_or_reason(ticker, as_of_date, fin)
    if dcf_inputs is None:
        return None, why
    mismatch = currency_mismatch_reason(fin, market)
    if mismatch:
        return None, mismatch
    dcf_res = DCFEngine.build_10y_schedule(
        ticker.upper(),
        current_price=price,
        shares_outstanding=shares,
        valuation_date=as_of_date,
        currency=fin.amounts_currency,
        **dcf_inputs,
    )
    if dcf_res is None:
        return None, "the schedule could not be built from its inputs"
    fv = dcf_res.implied_fair_value_per_share
    if fv is None:
        return None, f"no per-share value: {dcf_res.macro_discount_rationale}"
    if fv <= 0:
        return None, ("the DCF values the equity at nothing: its enterprise value does not exceed net debt "
                      f"({dcf_res.model_assumptions_summary})")
    return dcf_res, ""


def dcf_tool_base(ticker: str, as_of_date: str, market: TickerMarketData,
                  fin: FinancialStatementData) -> Optional[dict]:
    """The measured DCF base a step's own DCF tool works on
    (router.step_tools.dcf_valuation, 2026-10-17): the price, the share count,
    the currency and the schedule's measured inputs -- or None when the
    company has none of its own to vary. JSON-serialisable."""
    price = _measured_price(market)
    shares = _measured_shares_outstanding(market)
    if price is None or shares is None or not same_currency(fin, market):
        return None
    inputs, _ = dcf_operating_inputs_or_reason(ticker, as_of_date, fin)
    if inputs is None:
        return None
    from .dcf_engine import dcf_forecast_years
    return {"price": price, "shares": shares, "currency": fin.amounts_currency, "valuation_date": as_of_date,
            "forecast_years": dcf_forecast_years(), "inputs": inputs}


def dcf_unavailable_reason(ticker: str, as_of_date: str, market: TickerMarketData,
                           fin: FinancialStatementData) -> str:
    """Why no DCF set the target ("" when one does) -- for the step that asks
    what the DCF says (Factor 15), which until 2026-10-16 was told only that
    the target came from elsewhere."""
    return _dcf_target(ticker, as_of_date, market, fin)[1]


def resolve_target_price(
    ticker: str,
    as_of_date: str,
    market: TickerMarketData,
    fin: FinancialStatementData,
) -> Optional[TargetPriceResult]:
    """
    Real target price via the precedence chain documented at module level.
    Returns None (never a guess) when no real basis exists at all.
    """
    price = _measured_price(market)
    if price is None:
        return None

    # 1. DCF -- real FCFF schedule from measured inputs only
    # (dcf_operating_inputs). factor_8/9 scores are not passed: this resolver
    # runs before the macro cluster, and the engine applies no macro haircut
    # without real scores (that only ever affected the
    # conservative_macro_target_price display field, never
    # implied_fair_value_per_share, the value used here).
    dcf_res, _ = _dcf_target(ticker, as_of_date, market, fin)
    if dcf_res is not None and dcf_res.implied_fair_value_per_share is not None:
        return TargetPriceResult(target_price=dcf_res.implied_fair_value_per_share, source="DCF",
                                 dcf_result=dcf_res)

    # 2. Historical P/E band -- real trailing EPS x this ticker's own real
    # 5-year median P/E. The median P/E field keeps a 19.5 schema default when
    # the series is missing, so it is read only behind its provenance.
    trailing_eps = (
        price / market.trailing_pe
        if (market.trailing_pe and market.trailing_pe > 0)
        else None
    )
    hist_pe = (market.historical_5y_median_pe
               if getattr(market, "valuation_history_provenance", "UNAVAILABLE") not in _NOT_MEASURED
               else None)
    if trailing_eps and trailing_eps > 0 and hist_pe and hist_pe > 0:
        target = round(trailing_eps * hist_pe, 2)
        if target > 0:
            return TargetPriceResult(target_price=target, source="HISTORICAL_PE_BAND")

    # 3. Peer multiple -- real trailing EPS x the real same-sector peer median
    # P/E, behind its provenance for the same reason (schema default 22.0).
    peer_pe = (market.peer_median_pe
               if getattr(market, "peer_median_pe_provenance", "UNAVAILABLE") not in _NOT_MEASURED
               else None)
    if trailing_eps and trailing_eps > 0 and peer_pe and peer_pe > 0:
        target = round(trailing_eps * peer_pe, 2)
        if target > 0:
            return TargetPriceResult(target_price=target, source="PEER_MULTIPLE")

    # 4. Unavailable -- never fabricate a target.
    return None


def resolve_stop_price(
    ticker: str,
    as_of_date: str,
    current_price: float,
    direction: str,
    atr_multiplier: float = 3.0,
    floor_pct: float = 0.10,
) -> tuple:
    """
    Real volatility-relative stop price as of a specific analysis date --
    the same ATR methodology already used by the real backtest simulator
    (src/analytics/atr.py), reused
    here (not reimplemented) so the analysis-time CRV and the backtest's own
    CRV gate share one real stop-distance formula. `floor_pct` is the
    method's minimum stop distance applied ON TOP of a real ATR stop
    (compute_atr_stop), a design parameter of the stop rule.

    Returns (stop_price, "ATR"), or (None, "UNAVAILABLE") when no real ATR can
    be computed from the price history (e.g. a recent IPO). It used to return a
    flat 10%-of-price stop labelled "PCT_FLOOR" in that case -- a stop with no
    volatility measurement behind it.
    """
    from .atr import compute_atr, compute_atr_stop
    from ..dal.sqlite_cache import GLOBAL_DIRECT_FETCHER
    from datetime import datetime, timedelta

    if current_price is None or current_price <= 0:
        # No measured price, no stop. Raised rather than guessed: a stop
        # distance is a fraction of the price it protects.
        raise ValueError(f"{ticker}: resolve_stop_price needs a measured current price, got {current_price!r}")

    stop_distance = None
    try:
        start_str = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=120)).strftime("%Y-%m-%d")
        hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history(ticker, start_str, as_of_date)
        if hist is not None and not hist.empty:
            window = hist.loc[hist.index <= as_of_date]
            if not window.empty:
                as_of_idx = len(window) - 1
                atr = compute_atr(window, as_of_idx)
                if atr is not None:
                    stop_distance = compute_atr_stop(current_price, atr, atr_multiplier, floor_pct)
    except Exception as exc:
        logger.warning("ATR stop failed for %s at %s: %r", ticker, as_of_date, exc)

    if stop_distance is None:
        return None, "UNAVAILABLE"
    source = "ATR"
    if direction == "LONG":
        stop_price = round(max(0.01, current_price - stop_distance), 2)
    else:
        stop_price = round(current_price + stop_distance, 2)
    return stop_price, source


def compute_crv_ratio(current_price: float, stop_price: float, target_price: float, direction: str) -> Optional[float]:
    """
    The single real chance-risk-ratio formula -- reward/risk given a current
    price, a stop price, and a target price. Factored out of `resolve_crv`
    (Fix-Design Phase 2) so it was one computation shared by the
    analysis-time CRV resolver below and the backtest's per-bar scale-out
    trigger, rather than a second, independently-drifting reimplementation of
    the same ratio. The backtest was removed on 2026-10-15.

    None when the stop is not on the loss side of the price (no risk, so no
    ratio). A target on the wrong side gives a negative ratio -- the reward
    is a loss -- rather than being floored: risk and reward both used to be
    floored at 0.01, which turned a stop at the price into a ratio in the
    hundreds and an adverse target into a small positive one.
    """
    if direction == "LONG":
        risk = current_price - stop_price
        reward = target_price - current_price
    else:
        risk = stop_price - current_price
        reward = current_price - target_price
    if risk <= 0:
        return None
    return round(reward / risk, 2)


def resolve_crv(
    ticker: str,
    as_of_date: str,
    market: TickerMarketData,
    fin: FinancialStatementData,
    direction: str,
) -> Optional[CRVResult]:
    """
    The single real CRV computation for a ticker/date/direction -- target
    price from resolve_target_price, stop price from resolve_stop_price,
    both genuinely independent real numbers. Returns None when no real
    target price exists (never fabricates one just to produce a ratio).
    """
    tp_result = resolve_target_price(ticker, as_of_date, market, fin)
    if tp_result is None:
        return None

    # No measured price, no stop and no ratio (resolve_stop_price requires one).
    current_price = _measured_price(market)
    if current_price is None:
        return None
    stop_price, stop_source = resolve_stop_price(ticker, as_of_date, current_price, direction)
    if stop_price is None:
        return None  # no real stop -> no ratio (never a flat-percentage stand-in)

    crv_ratio = compute_crv_ratio(current_price, stop_price, tp_result.target_price, direction)
    if crv_ratio is None:
        return None

    return CRVResult(
        target_price=tp_result.target_price,
        target_source=tp_result.source,
        stop_price=stop_price,
        stop_source=stop_source,
        crv_ratio=crv_ratio,
        target_price_result=tp_result,
    )
