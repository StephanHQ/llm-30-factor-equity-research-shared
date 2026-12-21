"""
Florian Homm Multi-Category Classification Engine.
Implements the 8 Long Categories and 4 Short Categories defined in Modul 07 (course-pdf-32.pdf)
and Modul 02 (course-pdf-21.pdf).
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from ..schemas.screening import BENEISH_MANIPULATION_THRESHOLD
from ..schemas.categories import (
    CategoryMatchResult,
    StockCategorizationProfile,
    CategoryDirection,
)
from ..dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData
from ..dal.screener_engine import ScreenerEngine
from ..dal.macro_regime import classify_macro_regime, REGIME_EXPANSION, REGIME_BOOM
from ..dal.fundamentals_history import measured, is_measured, PROVENANCE_NEGATIVE_EQUITY
from ..schemas.archetype import CompanyArchetypeProfile
# Fix-Design Phase 4, Item 7: real same-sector peer universe + real cached
# price-history lookup, the same two real data sources Factor 18's own
# established hedge-search precedent uses (_factor18_real_hedge_search in
# src/workflows/micro/). Safe as module-level imports -- src/dal never
# imports back from src/screening. The pairs engine is imported lazily,
# function-local, inside `_pair_trades_real_long_leg_search` below: it lived
# in src/backtest until 2026-10-15, whose package import closed a cycle back
# into this module (the backtest is gone; src/analytics/pairs_engine.py).
from ..dal.data_fetcher import SECTOR_PEER_TICKERS, _normalize_sector_for_peer_lookup
from ..dal.listings import yahoo_symbol_of
from ..dal.fx import money
from ..dal.sqlite_cache import GLOBAL_SQLITE_CACHE
# Fix-Design Phase 4, Item 8: ASSET_PLAY's real segment-SOTP hidden-asset
# sub-test reuses SOTPEngine as-is (unmodified, per this item's spec) --
# safe as a module-level import: src/analytics/sotp_engine.py has no
# dependency back on src/screening, so no circular-import risk.
from ..analytics.sotp_engine import SOTPEngine


# ---------------------------------------------------------------------------
# Measured-input helpers (no fallback values, user rule 2026-09-26)
#
# Every criterion reads its inputs through fundamentals_history.measured(),
# which returns None for anything not measured. A criterion whose input is
# None awards nothing and says so in failing_criteria ("NOT EVALUATED"); a
# red flag or malus fires only on a measurement. There are no stand-in
# values: the old `x or 1.0` betas, 1.0 debt-to-equity, 15.0x / 5.0x interest
# coverage, 5%-of-debt interest expense, 2.5 PEG, 2.0 P/B, 15.0 P/E, 999-month
# runway, EV/EBIT used as EV/EBITDA, and the substitute criteria that stood
# in for a missing course input (a 4-14% growth band when GDP was missing, a
# gross-margin test when commodity cost data was missing, criterion 2 reused
# as the catalyst gate when no archetype was supplied) are all gone.
# ---------------------------------------------------------------------------

def _pos(value: Optional[float]) -> Optional[float]:
    """A measured positive number (usable as a denominator), else None."""
    return value if (value is not None and value > 0) else None


def _fmt(value: Optional[float], spec: str = ".2f", suffix: str = "") -> str:
    return "UNAVAILABLE" if value is None else f"{value:{spec}}{suffix}"


def _not_evaluated(failing: List[str], criterion: str, **inputs: Any) -> None:
    missing = [k for k, v in inputs.items() if v is None]
    failing.append(f"NOT EVALUATED -- {criterion}: unmeasured input(s): {', '.join(missing) or 'n/a'} (no points awarded)")


def _any_true(*conds: Optional[bool]) -> Optional[bool]:
    """Three-valued OR: True if any leg is True, False only if every leg was
    evaluated and False, None when no leg is True and one could not be read."""
    if any(c is True for c in conds):
        return True
    if any(c is None for c in conds):
        return None
    return False


def _leverage(fin: FinancialStatementData) -> Tuple[str, Optional[float]]:
    """("MEASURED", D/E) | ("NEGATIVE_EQUITY", None) | ("UNAVAILABLE", None).
    NEGATIVE_EQUITY_REAL is real data with no ratio (non-positive equity): it
    fails every low-leverage test and passes every high-leverage test."""
    if getattr(fin, "debt_to_equity_ratio_provenance", None) == PROVENANCE_NEGATIVE_EQUITY:
        return "NEGATIVE_EQUITY", None
    de = measured(fin, "debt_to_equity_ratio")
    return ("UNAVAILABLE", None) if de is None else ("MEASURED", de)


def _de_at_most(fin: FinancialStatementData, limit: float) -> Optional[bool]:
    state, de = _leverage(fin)
    if state == "NEGATIVE_EQUITY":
        return False
    return None if de is None else de <= limit


def _de_label(fin: FinancialStatementData) -> str:
    state, de = _leverage(fin)
    return "negative equity (no ratio)" if state == "NEGATIVE_EQUITY" else _fmt(de)


def _ebit(fin: FinancialStatementData) -> Optional[float]:
    ebit = measured(fin, "ebit")
    return ebit if ebit is not None else measured(fin, "operating_income")


def _spread(fin: FinancialStatementData) -> Optional[float]:
    """ROIC - WACC, only when both were measured."""
    roic, wacc = measured(fin, "roic_pct"), measured(fin, "wacc_pct")
    return None if (roic is None or wacc is None) else roic - wacc


def _coverage_at_least(fin: FinancialStatementData, k: float) -> Optional[bool]:
    """EBIT >= k x interest expense -- the interest-coverage test written so it
    is defined for a measured zero interest expense too. None when either
    input is unmeasured."""
    ebit, interest = _ebit(fin), measured(fin, "interest_expense")
    if ebit is None or interest is None:
        return None
    return ebit >= k * interest


def _coverage_below(fin: FinancialStatementData, k: float) -> Optional[bool]:
    """EBIT < k x interest expense; False for a measured zero interest expense
    (there is no interest burden to fail to cover)."""
    ebit, interest = _ebit(fin), measured(fin, "interest_expense")
    if ebit is None or interest is None:
        return None
    if interest == 0:
        return False
    return ebit < k * interest


def _coverage_label(fin: FinancialStatementData) -> str:
    ebit, interest = _ebit(fin), measured(fin, "interest_expense")
    if ebit is None or interest is None:
        return "UNAVAILABLE"
    if interest == 0:
        return "no interest expense"
    return f"{ebit / interest:.1f}x"


def _ip_counts(market: TickerMarketData, fin: FinancialStatementData) -> Tuple[Optional[int], Optional[int]]:
    """(patent citations, clinical trials) when qualitative_ip_data_provenance
    says they were measured -- no source measures them today -- else (None, None)."""
    if not is_measured(getattr(fin, "qualitative_ip_data_provenance", None)):
        return None, None
    return fin.patent_citations_count, fin.clinical_trials_count


def _real_trailing_price_return(ticker: str, as_of_date: str, lookback_days: int) -> Optional[float]:
    """
    Real trailing total price return over `lookback_days` calendar days
    ending at `as_of_date`, from the same real cached price history
    (GLOBAL_SQLITE_CACHE.get_price_history) pairs_engine.py's own real
    correlation calc reads. Mirrors compute_price_correlation's own real
    window-construction conventions exactly (the same "* 1.6" calendar-day
    buffer for weekends/holidays, the same real minimum-sample-size floor)
    so both real series are built the same way. Returns None (never a
    fabricated return) when no real cached price history exists or the
    aligned real sample is too small to be meaningful.
    """
    end_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    start_dt = end_dt - timedelta(days=int(lookback_days * 1.6))
    hist = GLOBAL_SQLITE_CACHE.get_price_history(ticker, start_dt.strftime("%Y-%m-%d"), as_of_date)
    if hist is None or hist.empty:
        return None
    closes = hist["Close"].dropna()
    if len(closes) < 30:
        return None
    first, last = float(closes.iloc[0]), float(closes.iloc[-1])
    if first <= 0:
        return None
    return (last / first) - 1.0


def _asset_play_segment_sotp_signal(
    market: TickerMarketData, fin: FinancialStatementData
) -> Tuple[Optional[float], str]:
    """
    Real segment-SOTP hidden-asset signal for ASSET_PLAY (Fix-Design Phase 4,
    Item 8, hidden-asset type 1 of 5 -- see CategoryClassifier._match_asset_play's
    docstring for the full course citation), via SOTPEngine.evaluate_sotp.

    Needs >= 2 real reported segments in fin.operating_segments, each with a
    measured revenue, operating income, EBITDA and peer EV/EBITDA multiple,
    plus a measured price, share count, total debt and cash. KNOWN LIMITATION:
    no fetch path populates operating_segments today, so this is UNAVAILABLE
    for every ticker until an XBRL dimensional-segment parser exists. (The
    course-case segment table this used to fall back to has been removed
    from SOTPEngine: it was hand-written figures, not filings.)

    Returns (sotp_upside_pct, "REAL_FILED_SEGMENT_DATA") or (None, "UNAVAILABLE").
    """
    segments: List[Dict[str, Any]] = []
    for s in fin.operating_segments or []:
        rev, opi, ebitda, multiple = s.revenue_usd, s.operating_income_usd, s.ebitda_usd, s.peer_ev_ebitda_multiple
        if rev is None or rev <= 0 or opi is None or ebitda is None or multiple is None:
            return None, "UNAVAILABLE"
        # SOTPEngine works in millions for segment figures (see its UNITS note).
        segments.append({
            "segment_name": s.segment_name,
            "segment_description": s.segment_name,
            "revenue": rev / 1e6,
            "operating_margin_pct": round((opi / rev) * 100.0, 2),
            "ebitda": ebitda / 1e6,
            "valuation_metric_type": "EV_EBITDA",
            "assigned_peer_multiple": multiple,
        })
    if len(segments) < 2:
        return None, "UNAVAILABLE"

    result = SOTPEngine.evaluate_sotp(
        ticker=market.ticker,
        current_price=measured(market, "current_price"),
        shares_outstanding=measured(market, "shares_outstanding"),
        total_debt=measured(fin, "total_debt"),
        cash_and_equivalents=measured(fin, "cash_and_equivalents"),
        total_revenue=measured(fin, "total_revenue"),
        total_operating_income=measured(fin, "operating_income"),
        custom_segments=segments,
    )
    if result is None:
        return None, "UNAVAILABLE"
    return result.sotp_upside_downside_pct, "REAL_FILED_SEGMENT_DATA"


def _pair_trades_real_long_leg_search(ticker: str, sector: Optional[str], as_of_date: str) -> Tuple[Optional[str], Optional[float], str]:
    """
    Real same-sector paired-LONG-leg search for PAIR_TRADES_LAGGARD
    (Fix-Design Phase 4, Item 7). Follows Factor 18's established real
    correlation-search-at-scoring-time precedent exactly
    (_factor18_real_hedge_search in src/workflows/micro/): same real
    SECTOR_PEER_TICKERS peer universe, same real
    GLOBAL_SQLITE_CACHE.get_price_history cached lookup (no live-network
    dependency in the fast test path), same real
    pairs_engine.find_hedge_candidates / compute_price_correlation functions
    called as-is (never modified -- standing Rule 7).

    Course citation (course-pdf-32.pdf S3-4): a real pair trade requires TWO
    real legs -- a short in the sector laggard, and a long in a real,
    genuinely correlated, healthier same/adjacent-sector peer. A short
    scored in total isolation, with no real long leg ever identified, is not
    a real pair trade.

    ENGINEERING JUDGMENT CALL (labeled per standing Rule 3): "healthier
    peer" is not itself course-quantified, and this codebase has no
    per-peer real fundamentals fetch wired to this call site (that would
    require a live network/XBRL fetch PER candidate peer at classification
    time, which the item's own cached-only requirement rules out -- see
    Factor 18's identical real-cache-only design choice, same docstring
    rationale). Instead, "not itself a laggard" is approximated with a real,
    non-fabricated, PRICE-based comparative signal built from the exact same
    real cached price history already fetched for the correlation search: a
    candidate peer only qualifies as the real long leg if its own real
    trailing total price return (same real lookback window
    pairs_engine.DEFAULT_LOOKBACK_DAYS uses for correlation) is genuinely
    HIGHER than the short candidate's own real trailing return -- i.e. it
    has been the real, relatively stronger name within this specific
    correlated pair. This is the literal classic pairs-trading definition of
    which leg goes long vs. short within a correlated pair (relative
    strength, not absolute market direction), so it is a real, theoretically
    grounded signal, not an arbitrary stand-in -- but it is still a real
    ENGINEERING JUDGMENT CALL substitute for a full fundamentals-based
    distress re-screen of every peer, which is not wired here.

    Returns (long_leg_ticker, long_leg_correlation, note):
      - (None, None, note): no real qualifying long leg found -- either no
        real search could even be attempted (no real peer universe mapped,
        or no real cached price history for this ticker or its own trailing
        return), or real correlated peers were found but none genuinely
        outperformed the short candidate on real trailing price return.
      - (ticker, correlation, note): the real, highest-correlation candidate
        that also genuinely outperformed the short candidate's own real
        trailing price return -- the real identified long leg.
    """
    # Deferred import -- see the module-level import-block comment above for
    # why this cannot be a top-level import in this module.
    from ..analytics.pairs_engine import (
        find_hedge_candidates as _pe_find_hedge_candidates,
        DEFAULT_MIN_CORRELATION as _PE_MIN_CORRELATION,
        DEFAULT_MAX_HEDGE_LINKS as _PE_MAX_HEDGE_LINKS,
        DEFAULT_LOOKBACK_DAYS as _PE_LOOKBACK_DAYS,
    )

    normalized_sector = _normalize_sector_for_peer_lookup(sector)
    t_up = ticker.upper().strip()
    if not normalized_sector:
        return None, None, f"No sector resolved for {t_up} -- real paired-long-leg search could not be attempted."
    peers = [t for t in SECTOR_PEER_TICKERS.get(normalized_sector, []) if yahoo_symbol_of(t) != t_up]
    if not peers:
        return None, None, (
            f"No real sector-peer universe mapped for sector='{sector}' "
            f"(normalized='{normalized_sector}') -- real paired-long-leg search could not be attempted."
        )
    if not GLOBAL_SQLITE_CACHE.has_ticker_history(t_up):
        return None, None, f"No real cached price history for {t_up} -- real paired-long-leg search could not be attempted."

    short_trailing_return = _real_trailing_price_return(t_up, as_of_date, _PE_LOOKBACK_DAYS)
    if short_trailing_return is None:
        return None, None, (
            f"No real trailing price-return series for {t_up} itself as of {as_of_date} -- "
            f"cannot evaluate any peer's real relative strength against it."
        )

    long_pool = [{"ticker": t, "sector": normalized_sector} for t in peers]
    candidates = _pe_find_hedge_candidates(
        GLOBAL_SQLITE_CACHE.get_price_history,
        t_up,
        normalized_sector,
        long_pool,
        as_of_date,
        min_correlation=_PE_MIN_CORRELATION,
        max_links=_PE_MAX_HEDGE_LINKS,
    )
    if not candidates:
        return None, None, (
            f"Real correlation search ran against {len(peers)} real same-sector peer(s) "
            f"({', '.join(peers)}) as of {as_of_date} -- none cleared the real "
            f"{_PE_MIN_CORRELATION} minimum-correlation threshold, so no real second leg exists."
        )

    for cand in candidates:
        cand_return = _real_trailing_price_return(cand.long_ticker, as_of_date, _PE_LOOKBACK_DAYS)
        if cand_return is not None and cand_return > short_trailing_return:
            return cand.long_ticker, cand.correlation, (
                f"Real paired long leg identified: {cand.long_ticker} (real price correlation "
                f"{cand.correlation:.2f} >= {_PE_MIN_CORRELATION}; real trailing price return "
                f"{cand_return:+.1%} vs. {t_up}'s own real {short_trailing_return:+.1%} as of "
                f"{as_of_date} -- genuinely the relatively stronger name within this correlated "
                f"pair, the classic pairs-trading basis for the long leg)."
            )

    checked = ", ".join(c.long_ticker for c in candidates)
    return None, None, (
        f"Real correlation search found {len(candidates)} real same-sector correlated peer(s) "
        f"({checked}) as of {as_of_date}, but none genuinely outperformed {t_up}'s own real "
        f"trailing price return ({short_trailing_return:+.1%}) -- no real 'healthier' peer exists "
        f"to serve as the pair trade's long leg (ENGINEERING JUDGMENT CALL relative-strength gate, "
        f"see _pair_trades_real_long_leg_search's own docstring)."
    )


class CategoryClassifier:
    """
    Algorithmic classifier matching market and financial fundamental data
    against the 8 Long and 4 Short Florian Homm Investment Categories.
    """

    # No holding period per category (Rule 5 plan, item 1c, 2026-10-18). The
    # table that stood here, "course-verified" in its comment, came from the
    # case studies' holding periods: the course's category overview (course-pdf-32
    # S3.10) gives each category a buy and a close CONDITION, never a duration.

    @classmethod
    def classify(
        cls,
        market: TickerMarketData,
        fin: FinancialStatementData,
        macro: Optional[MacroEconomicData] = None,
        archetype: Optional[CompanyArchetypeProfile] = None,
        as_of_date: Optional[str] = None,
    ) -> StockCategorizationProfile:
        """Classify a company across all 8 Long and 4 Short categories.

        `archetype` (optional, Fix-Design Phase 4, Item 3): Step 1's real
        CompanyArchetypeProfile, when the caller already has one computed
        (e.g. the full Homm30FactorPipeline DAG). Threaded through to
        `_match_valuation_bubble`'s required real-catalyst gate (Item 3) and,
        as of Item 8, `_match_turnaround`'s 3 real qualitative checks -- see
        each method's docstring. The screener (src/screening/screener.py)
        runs no Step 1 and passes None; Point 24 passes the analysis' own
        Step 1 profile. Both consumers degrade honestly (never fabricate a
        signal) when it is None.

        `as_of_date` (optional, Fix-Design Phase 4, Item 7): the real
        point-in-time date to search for PAIR_TRADES_LAGGARD's real second
        (LONG) leg against (see _pair_trades_real_long_leg_search). Callers
        that already have a real as_of_date in scope (e.g.
        src/screening/screener.py's per-ticker screen date) should pass it
        through for a genuinely point-in-time-correct correlation search;
        defaults to "today" (matching Factor 18's own identical fallback,
        see evaluate_factor_18_hedging_quality) when the caller has none.
        """
        long_results: List[CategoryMatchResult] = [
            cls._match_zinssubstitute(market, fin),
            cls._match_wachstumswerte(market, fin),
            cls._match_average_growers(market, fin, macro),
            cls._match_optionalitaet(market, fin),
            cls._match_typische_zykliker(market, fin),
            cls._match_turnaround(market, fin, archetype),
            cls._match_asset_play(market, fin),
            cls._match_rohstoffe_edelmetalle(market, fin),
        ]

        short_results: List[CategoryMatchResult] = [
            cls._match_wertzerstoerer(market, fin),
            cls._match_pair_trades_laggard(market, fin, as_of_date),
            cls._match_betting_on_zero(market, fin),
            cls._match_valuation_bubble(market, fin, archetype),
        ]

        # Filter qualifying categories (threshold >= 60.0 score)
        qualifying_longs = [r for r in long_results if r.match_score >= 60.0]
        qualifying_shorts = [r for r in short_results if r.match_score >= 60.0]

        # Determine primary match
        best_long = max(long_results, key=lambda x: x.match_score)
        best_short = max(short_results, key=lambda x: x.match_score)

        if best_long.match_score >= best_short.match_score and best_long.match_score >= 50.0:
            primary_cat = best_long.category_id
            primary_dir: CategoryDirection = "LONG"
            best_long.is_primary_match = True
            conf = best_long.match_score
            rationale = f"Classified as Long {best_long.category_name} (Score: {best_long.match_score:.1f}/100). Key driver: {', '.join(best_long.matching_criteria[:2])}"
        elif best_short.match_score > best_long.match_score and best_short.match_score >= 50.0:
            primary_cat = best_short.category_id
            primary_dir = "SHORT"
            best_short.is_primary_match = True
            conf = best_short.match_score
            rationale = f"Classified as Short {best_short.category_name} (Score: {best_short.match_score:.1f}/100). Key vulnerability: {', '.join(best_short.matching_criteria[:2])}"
        else:
            primary_cat = "NEUTRAL_MARKET_PERFORMER"
            primary_dir = "NEUTRAL"
            conf = max(best_long.match_score, best_short.match_score)
            rationale = "Neutral balanced profile without extreme category skew."

        return StockCategorizationProfile(
            ticker=market.ticker,
            company_name=market.company_name,
            sector=market.sector,
            primary_category=primary_cat,
            primary_direction=primary_dir,
            confidence_score=round(conf, 1),
            long_matches=long_results,
            short_matches=short_results,
            qualifying_long_categories=[r.category_id for r in qualifying_longs],
            qualifying_short_categories=[r.category_id for r in qualifying_shorts],
            sourcing_rationale=rationale,
        )


    # -------------------------------------------------------------------------
    # LONG CATEGORIES (Modul 07 & Moat Compounders)
    # -------------------------------------------------------------------------

    @staticmethod
    def _match_zinssubstitute(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """1. Zinssubstitute (FCF Dividend Coverage >= 1.2x, CapEx <= 6%, Yield banded
        per course-pdf-32.pdf S3.1 -- see the Dividend Yield block below for the full
        citation -- Beta <= 0.85)."""
        matching = []
        failing = []
        score = 0.0

        # dividend_yield is a FRACTION everywhere in the DAL (0.05 == 5%);
        # measured() gates it on dividend_yield_provenance.
        div_yield_raw = measured(market, "dividend_yield")
        div_yield = div_yield_raw * 100.0 if div_yield_raw is not None else None
        revenue = _pos(measured(fin, "total_revenue"))
        capex = measured(fin, "capital_expenditures")
        capex_ratio = (capex / revenue) * 100.0 if (capex is not None and revenue is not None) else None
        divs_paid = measured(fin, "total_dividends_paid")
        fcf = measured(fin, "free_cash_flow")
        beta = measured(market, "beta")

        # 1. FCF Dividend Coverage (35 pts) - Critical Homm rule: dividend paid from cash flow, not debt!
        if divs_paid is None or fcf is None:
            _not_evaluated(failing, "FCF dividend coverage", total_dividends_paid=divs_paid, free_cash_flow=fcf)
        elif divs_paid == 0:
            failing.append("Company does not pay a regular dividend")
        else:
            fcf_div_coverage = fcf / divs_paid
            if fcf_div_coverage >= 1.20:
                score += 35.0
                matching.append(f"Strong FCF dividend coverage: {fcf_div_coverage:.2f}x (>= 1.20x)")
            elif fcf_div_coverage >= 1.00:
                score += 20.0
                matching.append(f"FCF covers dividend: {fcf_div_coverage:.2f}x")
            else:
                failing.append(f"Dividend not covered by FCF: coverage only {fcf_div_coverage:.2f}x")

        # 2. CapEx Reinvestment Intensity (25 pts)
        if capex_ratio is None:
            _not_evaluated(failing, "CapEx intensity", capital_expenditures=capex, total_revenue=revenue)
        elif capex_ratio <= 6.0:
            score += 25.0
            matching.append(f"Low CapEx intensity: {capex_ratio:.1f}% of revenue (<= 6.0%)")
        elif capex_ratio <= 10.0:
            score += 15.0
            matching.append(f"Moderate CapEx intensity: {capex_ratio:.1f}%")
        else:
            failing.append(f"High CapEx intensity: {capex_ratio:.1f}% of revenue (> 10%)")

        # 3. Dividend Yield (25 pts), course-pdf-32.pdf S3.1 ("Zinssubstitute"):
        # "Laut unserer Klassifikation gelten Zinssubstitute ab einer Rendite
        # von 5% p.a. als attraktiv" (>= 5% qualifying floor) and "Grundsaetzlich
        # sollte ueber einen Verkauf nachgedacht werden, wenn die Dividende ...
        # auf 3% bis 4% faellt" (3-4% is a SELL zone, never a buy signal). The
        # >= 8% top tier and the 4-5% marginal band are ENGINEERING JUDGMENT
        # (the course's EPD example: yield "weit ueber 10%" in the 2020 crash,
        # 6.8% in May 2022 still "attraktiv").
        if div_yield is None:
            _not_evaluated(failing, "Dividend yield", dividend_yield=div_yield)
        elif div_yield >= 8.0:
            score += 25.0
            matching.append(
                f"Exceptional bond-substitute yield: {div_yield:.2f}% (>= 8.0%, "
                f"deep-value/crisis-tier entry -- engineering-judgment top band; "
                f"course's own real EPD COVID-crash example saw yield rise to "
                f"'weit über 10%')"
            )
        elif div_yield >= 5.0:
            score += 20.0
            matching.append(f"Attractive dividend yield: {div_yield:.2f}% (>= 5.0% course-stated qualifying minimum)")
        elif div_yield >= 4.0:
            score += 8.0
            matching.append(f"Yield barely qualifies: {div_yield:.2f}% (4.0-5.0% marginal band)")
        elif div_yield >= 3.0:
            failing.append(
                f"Yield in course's explicit SELL-trigger zone: {div_yield:.2f}% "
                f"(3-4%; valuation has run up too far, no longer a real bond "
                f"substitute -- this is a disqualifying signal, not a buy signal)"
            )
        else:
            failing.append(
                f"Sub-3% dividend yield: {div_yield:.2f}% (below the course's "
                f"3-4% SELL-trigger floor -- yield has compressed even further, "
                f"not a bond substitute)"
            )

        # 4. Solvency & Defensive Beta (15 pts). The top tier needs a measured
        # D/E and beta; the second tier depends on beta alone.
        de_ok = _de_at_most(fin, 1.50)
        if beta is None:
            _not_evaluated(failing, "Defensive beta", beta=beta)
        elif de_ok is True and beta <= 0.85:
            score += 15.0
            matching.append(f"Defensive profile: Beta {beta:.2f} (<= 0.85), D/E {_de_label(fin)}")
        elif beta <= 0.95:
            score += 8.0
            matching.append(f"Low market beta: {beta:.2f}" + (" (D/E unmeasured -- top tier not evaluated)" if de_ok is None else ""))
        else:
            failing.append(f"High volatility/leverage for bond proxy: Beta {beta:.2f}, D/E {_de_label(fin)}")

        # 5. Dividend Trap Red-Flag Malus: unfunded dividend paid via debt --
        # fires only on a measured dividend and a measured non-positive FCF.
        if divs_paid is not None and divs_paid > 0 and fcf is not None and fcf <= 0:
            score = max(score - 50.0, 0.0)
            failing.append("CRITICAL RED FLAG: Unfunded Dividend Trap — company pays dividend with negative FCF!")

        return CategoryMatchResult(
            category_id="ZINSSUBSTITUTE",
            category_name="Zinssubstitute (Bond Proxy / High Yield & Sustainable FCF)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Interest rate cuts boosting relative appeal of high-yield defensive cash flows",
            recommended_kill_factor="FCF dividend coverage falling below 1.0x or unexpected dividend reduction",
        )

    @staticmethod
    def _match_wachstumswerte(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """
        2. Wachstumswerte / Growth Stocks (course-pdf-32.pdf S3: REVENUE
        growth >= 15%/yr, PEG in the "attractive" 1-2 range, ROIC >= 15%,
        expanding margins).

        Fix-Design Phase 4, Item 4: this category previously reused
        AVERAGE_GROWERS' profit-growth metric (fin.forward_eps_growth_3yr)
        for its own growth criterion -- the course explicitly differentiates
        the two Long categories by which growth metric they use:
        WACHSTUMSWERTE = revenue growth >= 15%/yr, AVERAGE_GROWERS = profit
        growth >= real GDP growth (see _match_average_growers, Item 1's
        fix). Criterion 1 below now uses the real
        fin.revenue_growth_yoy_pct figure (fundamentals_history.
        compute_point_in_time_revenue_growth), gated on its own
        revenue_growth_yoy_pct_provenance so a genuinely-unavailable
        revenue-growth comparison degrades honestly instead of silently
        reusing profit growth as a stand-in. The PEG "attractive" band
        (criterion 2) is also widened from a previous uncited 1.00/1.40
        two-tier split to the course's literal stated 1-2 range.
        """
        matching = []
        failing = []
        score = 0.0

        # EPS growth (a fraction; the trailing-CAGR proxy) is used ONLY as the
        # PEG ratio's growth denominator when market.peg_ratio is not
        # available -- PEG is defined on EPS growth whichever growth metric
        # this category itself tests (criterion 1 uses REVENUE growth).
        eps_growth_frac = measured(fin, "forward_eps_growth_3yr")
        eps_growth = eps_growth_frac * 100.0 if eps_growth_frac is not None else None
        roic = measured(fin, "roic_pct")
        op_margin = measured(fin, "operating_margin_pct")
        fwd_pe = measured(market, "forward_pe")
        peg = measured(market, "peg_ratio")
        if peg is None and fwd_pe is not None and eps_growth is not None and eps_growth > 0:
            peg = fwd_pe / eps_growth
        revenue_growth = measured(fin, "revenue_growth_yoy_pct")

        # 1. Real Revenue Growth vs. course-cited >= 15%/yr threshold (35 pts).
        # The mid-tier partial credit is an ENGINEERING JUDGMENT CALL.
        if revenue_growth is None:
            _not_evaluated(failing, "Revenue growth", revenue_growth_yoy_pct=revenue_growth)
        elif revenue_growth >= 15.0:
            score += 35.0
            matching.append(f"Course-cited Growth Stocks revenue growth threshold met: Revenue Growth {revenue_growth:.1f}% (>= 15%/yr)")
        elif revenue_growth >= 8.0:
            score += 15.0
            matching.append(f"Below-threshold but positive revenue growth (judgment-call partial credit): {revenue_growth:.1f}% (< 15%/yr)")
        else:
            failing.append(f"Insufficient revenue growth for Growth Stocks classification: {revenue_growth:.1f}% (< 15%/yr course threshold)")

        # 2. PEG Valuation (35 pts) -- the course's literally stated
        # "attractive" PEG band of 1-2 (course-pdf-32.pdf S3).
        if peg is None:
            _not_evaluated(failing, "PEG valuation", peg_ratio=peg)
        elif 0.0 < peg <= 2.00:
            score += 35.0
            matching.append(f"Attractive GARP PEG ratio within course-cited 1-2 band: {peg:.2f} (<= 2.00)")
        else:
            failing.append(f"Unattractive PEG ratio: {peg:.2f} (> 2.00 or negative)")

        # 3. High Reinvestment ROIC & Operating Margin (30 pts)
        if roic is None:
            _not_evaluated(failing, "ROIC / operating margin", roic_pct=roic)
        elif op_margin is not None and roic >= 15.0 and op_margin >= 12.0:
            score += 30.0
            matching.append(f"High-return capital reinvestment: ROIC {roic:.1f}% (>= 15%), Op Margin {op_margin:.1f}%")
        elif roic >= 10.0:
            score += 15.0
            matching.append(f"Solid ROIC: {roic:.1f}%" + (" (operating margin unmeasured -- top tier not evaluated)" if op_margin is None else ""))
        else:
            failing.append(f"Sub-target ROIC: {roic:.1f}% (< 10%)")

        # 4. Deceleration / Hype Trap Malus -- fires only on measured legs.
        hype = _any_true(
            None if peg is None else peg > 2.50,
            None if (fwd_pe is None or revenue_growth is None) else (fwd_pe > 50.0 and revenue_growth < 15.0),
        )
        if hype is True:
            score = max(score - 40.0, 0.0)
            failing.append(f"Growth Disconnect Warning: PEG {_fmt(peg)} / forward P/E {_fmt(fwd_pe, '.1f')} indicates extreme valuation disconnected from growth")

        return CategoryMatchResult(
            category_id="WACHSTUMSWERTE",
            category_name="Wachstumswerte (GARP — High Growth at a Reasonable Price)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Quarterly revenue and EPS beat accompanied by upward full-year guidance revision",
            recommended_kill_factor="Revenue growth deceleration below 10% or structural gross margin contraction",
        )

    @staticmethod
    def _match_average_growers(
        market: TickerMarketData,
        fin: FinancialStatementData,
        macro: Optional[MacroEconomicData] = None,
    ) -> CategoryMatchResult:
        """
        3. Average Growers (course-pdf-32.pdf S3: growth >= real GDP growth,
        strong economic moat, defensive) -- Gross Margin, Operating
        Profitability, Defensive Beta, plus a real Moat sub-test.

        Fix-Design Phase 4, Item 1: this category previously used a fixed,
        uncited 4%-14% growth band (no course source for that specific
        number). It's replaced below with the course's actual stated rule --
        growth at or above real GDP growth -- reusing Factor 2's real
        point-in-time FRED GDP infrastructure (src/dal/macro_regime.py) via
        `macro.gdp_growth_rate`, gated on `macro.gdp_growth_rate_provenance`
        so a genuinely-unavailable GDP print degrades honestly instead of
        silently trusting the model's static 2.0 fallback as if it were real
        (see MacroEconomicData.gdp_growth_rate_provenance's own docstring).
        When the real GDP print genuinely isn't available, the old 4%-14%
        band is reused as a labeled ENGINEERING JUDGMENT CALL fallback proxy
        (not itself course-cited) so degradation still respects the real EPS
        growth figure's own sign/magnitude rather than handing out flat
        credit to any company regardless of whether its earnings are
        growing or shrinking.

        The "Moat" sub-test below (ROIC-WACC spread + interest coverage) is
        the real signal folded in from the deleted, fabricated
        BURGGRABEN_COMPOUNDER category -- same computation, just relocated
        to feed this real course category instead of a made-up one.
        """
        matching = []
        failing = []
        score = 0.0

        eps_growth_frac = measured(fin, "forward_eps_growth_3yr")
        eps_growth = eps_growth_frac * 100.0 if eps_growth_frac is not None else None
        gross_margin = measured(fin, "gross_margin_pct")
        op_margin = measured(fin, "operating_margin_pct")
        beta = measured(market, "beta")
        gdp_growth = (
            macro.gdp_growth_rate
            if (macro is not None and getattr(macro, "gdp_growth_rate_provenance", "UNAVAILABLE") == "REAL")
            else None
        )

        # 1. GDP-Relative Growth (25 pts) -- course-cited rule: growth >= real
        # GDP growth (course-pdf-32.pdf S3). The positive-but-sub-GDP partial
        # credit is an ENGINEERING JUDGMENT CALL. Without a measured GDP print
        # the course rule cannot be applied and nothing is awarded (a fixed
        # 4-14% "steady compounder" band used to stand in for it).
        if eps_growth is None or gdp_growth is None:
            _not_evaluated(failing, "GDP-relative EPS growth", eps_growth=eps_growth, real_gdp_growth=gdp_growth)
        elif eps_growth >= gdp_growth:
            score += 25.0
            matching.append(f"Growth at/above real GDP: EPS Growth {eps_growth:.1f}% >= real GDP growth {gdp_growth:.1f}%")
        elif eps_growth >= 0.0:
            score += 12.0
            matching.append(f"Positive but sub-GDP growth (judgment-call partial credit): EPS Growth {eps_growth:.1f}% (< real GDP growth {gdp_growth:.1f}%)")
        else:
            failing.append(f"Shrinking earnings, below real GDP growth: EPS Growth {eps_growth:.1f}% (real GDP growth {gdp_growth:.1f}%)")

        # 2. Pricing Power & Healthy Margins (25 pts)
        if gross_margin is None:
            _not_evaluated(failing, "Gross margin", gross_margin_pct=gross_margin)
        elif gross_margin >= 35.0:
            score += 25.0
            matching.append(f"Strong gross margin pricing power: {gross_margin:.1f}% (>= 35%)")
        elif gross_margin >= 28.0:
            score += 12.0
            matching.append(f"Adequate gross margin: {gross_margin:.1f}%")
        else:
            failing.append(f"Sub-target gross margin: {gross_margin:.1f}% (< 28%)")

        # 3. Operating Profitability (20 pts)
        if op_margin is None:
            _not_evaluated(failing, "Operating margin", operating_margin_pct=op_margin)
        elif op_margin >= 12.0:
            score += 20.0
            matching.append(f"Robust operating margin: {op_margin:.1f}% (>= 12%)")
        elif op_margin >= 8.0:
            score += 10.0
            matching.append(f"Moderate operating margin: {op_margin:.1f}%")
        else:
            failing.append(f"Low operating margin: {op_margin:.1f}% (< 8%)")

        # 4. Low Market Beta & Defensiveness (15 pts)
        if beta is None:
            _not_evaluated(failing, "Market beta", beta=beta)
        elif beta <= 0.90:
            score += 15.0
            matching.append(f"Defensive low beta: {beta:.2f} (<= 0.90)")
        elif beta <= 1.05:
            score += 8.0
            matching.append(f"Market-neutral beta: {beta:.2f}")
        else:
            failing.append(f"High volatility for defensive stalwarts: Beta {beta:.2f}")

        # 5. Moat Sub-Test: Economic Spread (ROIC-WACC) & Interest Coverage
        # (15 pts), folded in from the deleted BURGGRABEN_COMPOUNDER category.
        spread = _spread(fin)
        cov6, cov3 = _coverage_at_least(fin, 6.0), _coverage_at_least(fin, 3.0)
        top = None if (spread is None or cov6 is None) else (spread >= 6.0 and cov6)
        partial = _any_true(None if spread is None else spread >= 2.0, cov3)
        moat_label = f"ROIC-WACC spread {_fmt(spread, '+.1f', '%')}, Interest Coverage {_coverage_label(fin)}"
        if top is True:
            score += 15.0
            matching.append(f"Real economic moat: {moat_label} (spread >= +6.0%, coverage >= 6x)")
        elif partial is True:
            score += 8.0
            matching.append(f"Partial moat: {moat_label}")
        elif partial is None:
            _not_evaluated(failing, "Economic moat (ROIC-WACC spread, interest coverage)", roic_wacc_spread=spread, interest_coverage=cov3)
        else:
            failing.append(f"No durable economic moat: {moat_label} (spread < +2.0%, coverage < 3x)")

        return CategoryMatchResult(
            category_id="AVERAGE_GROWERS",
            category_name="Average Growers (Defensive Stalwarts & Steady Cash Flow Compounders)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Steady multi-year EPS compounding at or above GDP growth, organic market-share gains, and share buybacks",
            recommended_kill_factor="Loss of consumer pricing power, erosion of the ROIC-WACC moat, or private-label disruption eroding gross margin",
        )

    @staticmethod
    def _match_optionalitaet(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """4. Optionalität (Asymmetric Upside 3:1-10:1, Low Debt D/E <= 0.50, Binary Catalysts).

        Fix-Design Phase 4, Item 9: adds a real, honest over-sizing WARNING
        SIGNAL (`CategoryMatchResult.optionalitaet_recommended_max_position_pct`
        / `optionalitaet_position_sizing_provenance`) per this item's spec --
        see that field's own docstring in src/schemas/categories.py for the
        full design-choice writeup (a recommended ceiling for a future
        PortfolioRiskBudget consumer, not a live "currently over-sized"
        alert, since no real position-size data reaches classify()).

        Course grounding (course-pdf-32.pdf): Optionalität positions are the
        course's own explicitly binary/catalyst-failure category -- literal
        quote: "Während Unternehmen wie Moderna und BioNTech, die eine
        Zulassung erhielten, große Kursgewinne erzielen konnten, mussten
        Firmen wie Valneva, welchen dies nicht gelang, große Kurseinbrüche
        erleiden" (companies whose catalyst failed suffered large price
        crashes) -- i.e. real, severe total-loss-adjacent downside risk on
        catalyst failure, unlike this codebase's other Long categories. The
        course's own real portfolio-construction numbers (same section as
        the "Total-Return-Portfolio" pie-chart figure, ~26%% aggregate
        Optionalität category weight as of June 2022): "Kernpositionen
        sollten einen Anteil von je mindestens 5% des Gesamtportfolios
        ausmachen, während andere Positionen eine kleinere Größe ausweisen
        können" (core positions >= 5% of total portfolio each; other
        positions should be smaller) and a target of "mindestens 20 bis
        maximal 50" total portfolio positions. The course gives NO literal
        single-position %% ceiling specific to Optionalität -- the 3.0%%
        upper bound used below is an ENGINEERING JUDGMENT CALL, deliberately
        set BELOW (not at) the course's own literal 5%% Kernposition floor:
        a binary, catalyst-failure-prone bet is explicitly not the kind of
        steady, well-understood conviction the course reserves Kernposition
        sizing for, however strong this category's own real match_score is.
        """
        matching = []
        failing = []
        score = 0.0

        lev_state, debt_to_equity = _leverage(fin)
        patents, trials = _ip_counts(market, fin)
        revenue = _pos(measured(fin, "total_revenue"))
        rd = measured(fin, "research_and_development")
        rd_ratio = (rd / revenue) * 100.0 if (rd is not None and revenue is not None) else None
        cash = measured(fin, "cash_and_equivalents")
        mcap = _pos(measured(market, "market_cap"))
        cash_to_mcap = (cash / mcap) * 100.0 if (cash is not None and mcap is not None) else None
        ocf = measured(fin, "operating_cash_flow")

        # 1. Zero/Low Debt Balance Sheet Fortress (35 pts) - Vital Homm rule: must not go bankrupt before catalyst!
        if lev_state == "NEGATIVE_EQUITY":
            failing.append("Excessive debt for optionality play: negative equity (liabilities exceed assets)")
        elif debt_to_equity is None:  # lev_state UNAVAILABLE
            _not_evaluated(failing, "Balance-sheet fortress (D/E)", debt_to_equity_ratio=None)
        elif debt_to_equity <= 0.50:
            score += 35.0
            matching.append(f"Fortress balance sheet / low leverage: D/E {debt_to_equity:.2f} (<= 0.50)")
        elif debt_to_equity <= 1.00:
            score += 20.0
            matching.append(f"Manageable leverage: D/E {debt_to_equity:.2f}")
        else:
            failing.append(f"Excessive debt for optionality play: D/E {debt_to_equity:.2f} (> 1.00)")

        # 2. Quantified Binary Catalyst Pipeline (35 pts) -- patent citations
        # and clinical trials have no measured source (qualitative_ip_data_
        # provenance), so this is not evaluated until one exists.
        if patents is None or trials is None:
            _not_evaluated(failing, "Patent / clinical-trial catalyst pipeline", patent_citations_count=patents, clinical_trials_count=trials)
        elif trials > 0 or patents >= 15:
            score += 35.0
            matching.append(f"Active innovation catalyst pipeline: {trials} clinical trials, {patents} patent citations")
        elif patents >= 5:
            score += 20.0
            matching.append(f"Moderate patent portfolio: {patents} patent citations")
        else:
            failing.append("Limited identifiable patent or regulatory clinical trial pipeline")

        # 3. High R&D Intensity & Cash Cushion (30 pts)
        strong = _any_true(None if rd_ratio is None else rd_ratio >= 8.0, None if cash_to_mcap is None else cash_to_mcap >= 15.0)
        cushion_label = f"R&D {_fmt(rd_ratio, '.1f', '%')} of sales, Cash pile {_fmt(cash_to_mcap, '.1f', '%')} of Mcap"
        if strong is True:
            score += 30.0
            matching.append(f"Strong innovation investment: {cushion_label}")
        elif rd_ratio is not None and rd_ratio >= 4.0:
            score += 15.0
            matching.append(f"Moderate R&D commitment: {rd_ratio:.1f}% of sales")
        elif strong is None or rd_ratio is None:
            _not_evaluated(failing, "R&D intensity / cash cushion", rd_ratio=rd_ratio, cash_to_mcap=cash_to_mcap)
        else:
            failing.append(f"Low R&D reinvestment: {cushion_label}")

        # 4. Solvency Distress / Dilution Malus -- fires only on measured
        # leverage (negative equity counts as above 1.5) and measured cash burn.
        high_leverage = True if lev_state == "NEGATIVE_EQUITY" else (None if debt_to_equity is None else debt_to_equity > 1.50)
        critical_bankruptcy_risk = bool(high_leverage is True and ocf is not None and ocf < 0)
        if critical_bankruptcy_risk:
            score = max(score - 50.0, 0.0)
            failing.append("CRITICAL RISK: High debt combined with cash burn threatens bankruptcy before catalyst arrives")

        final_score = min(score, 100.0)

        # 5. Fix-Design Phase 4, Item 9: over-sizing WARNING SIGNAL -- see the
        # docstring. Linear in final_score, ENGINEERING JUDGMENT bounds (a
        # position-sizing parameter, not a measurement): 0.5% at score=0 up
        # to 3.0% at score=100, halved when critical_bankruptcy_risk fired.
        recommended_max_position_pct = 0.5 + (final_score / 100.0) * 2.5
        if critical_bankruptcy_risk:
            recommended_max_position_pct *= 0.5
        recommended_max_position_pct = round(recommended_max_position_pct, 2)

        return CategoryMatchResult(
            category_id="OPTIONALITAET",
            category_name="Optionalität (Asymmetric Upside Catalyst Plays)",
            direction="LONG",
            match_score=final_score,
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Regulatory approval (FDA Phase-3, patent grant) or major commercial licensing agreement",
            recommended_kill_factor="Clinical trial failure or cash depletion forcing highly dilutive emergency financing",
            optionalitaet_recommended_max_position_pct=recommended_max_position_pct,
            optionalitaet_position_sizing_provenance="ENGINEERING_JUDGMENT_THRESHOLD",
        )

    @staticmethod
    def _match_typische_zykliker(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """5. Typische Zykliker (Cycle Trough, P/B <= 1.0, Low Leverage, Anti-Peak Filter).

        Fix-Design Phase 4, Item 2: this category previously carried its own
        "Commodity Spot Price near Cash Cost" criterion (spot/cash_cost
        ratio <= 1.10, i.e. spot up to 10% ABOVE cash cost still counted as
        "supply destruction"), which was itself directionally loose AND
        misplaced -- per the course's real category definitions
        (course-pdf-32.pdf S3-4), Typische Zykliker is the general
        "classic/industrial cyclical bought at a book-value trough" category
        (steel, autos, industrials, etc.), not the commodity/precious-metal
        producer category specifically; the real, correctly-scoped
        spot-vs-cash-cost supply-destruction signal belongs to
        ROHSTOFFE_EDELMETALLE (see _match_rohstoffe_edelmetalle below,
        rewritten in this same pass with the course's actual >=20%-below
        threshold). That commodity criterion has been removed from here
        without a fabricated replacement -- what remains below (cyclical
        sector + deep P/B trough + low leverage) are this category's own
        real, non-commodity-specific criteria. NOTE: removing that 40-pt
        criterion lowers this category's max achievable score from 100 to
        70 (20 sector + 40 P/B + 10 leverage) -- still comfortably above the
        60-pt qualifying bar via sector+P/B alone, so the category remains
        functional, but with less scoring margin than before. If the
        course's real Typische-Zykliker definition needs a genuine third
        pillar beyond P/B and leverage, that remains a real gap for a
        future item -- not fabricated here.

        Fix-Design Phase 4, Item 9: this category's own real P/B > 2.0 SELL
        rule (course-cited: "Liegt der Börsenwert jedoch mehr als 100% über
        dem Buchwert, ist eine Investition eher unattraktiv und ein Investor
        sollte über einen Verkauf der Aktie nachdenken", course-pdf-32.pdf,
        book-value section directly following this category's own section --
        market cap > 100% above book value == P/B > 2.0) is a sell rule for
        an open position, not a classification-time score criterion, so it
        is not scored here; it is stated in this method's
        recommended_kill_factor below. (The backtest applied it day by day
        until it was removed on 2026-10-15.)
        """
        matching = []
        failing = []
        score = 0.0

        cyclical_sectors = {"Energy", "Materials", "Industrials", "Consumer Discretionary"}
        sector = market.sector  # None when the sector was not resolved
        is_cyclical = (sector in cyclical_sectors) if sector is not None else None
        pb = measured(market, "price_to_book")
        pe = measured(market, "trailing_pe")
        op_margin = measured(fin, "operating_margin_pct")
        hist_margin = measured(fin, "historical_10y_operating_margin_median")

        # 1. Cyclical Sector Identification (20 pts)
        if is_cyclical is None:
            _not_evaluated(failing, "Cyclical sector", sector=None)
        elif is_cyclical:
            score += 20.0
            matching.append(f"Cyclical sector classification: {sector}")
        else:
            failing.append(f"Non-cyclical sector: {sector}")

        # 2. Deep Book Value Trough (40 pts) - Buy cyclicals at book value trough!
        if pb is None:
            _not_evaluated(failing, "Price-to-book trough", price_to_book=pb)
        elif pb <= 1.00:
            score += 40.0
            matching.append(f"Deep cyclical trough valuation: P/B {pb:.2f} (<= 1.00x)")
        elif pb <= 1.30:
            score += 25.0
            matching.append(f"Moderate Price-to-Book: P/B {pb:.2f} (<= 1.30x)")
        else:
            failing.append(f"Elevated Price-to-Book for cyclical trough: P/B {pb:.2f} (> 1.30x)")

        # 3. Balance Sheet Resilience to Survive a Cyclical Downturn (10 pts).
        low_leverage = _de_at_most(fin, 1.20)
        if low_leverage is None:
            _not_evaluated(failing, "Leverage (D/E)", debt_to_equity_ratio=None)
        elif low_leverage:
            score += 10.0
            matching.append(f"Low leverage to survive cyclical winter: D/E {_de_label(fin)}")
        else:
            failing.append(f"Elevated leverage for cyclical downturn survival: D/E {_de_label(fin)} (> 1.20)")

        # 4. Anti-Cyclical Peak Protection (Critical Homm Trap): buying
        # cyclicals when P/E looks cheap (< 7x) at peak earnings is suicidal.
        # Fires only when every leg was measured.
        if (is_cyclical and pe is not None and op_margin is not None and hist_margin is not None
                and pe < 7.0 and op_margin >= hist_margin * 1.5):
            score = max(score - 50.0, 0.0)
            failing.append(f"CRITICAL TRAP: Cyclical Peak Warning — low P/E ({pe:.1f}x) at peak margins is a Short, not a Long!")

        return CategoryMatchResult(
            category_id="TYPISCHE_ZYKLIKER",
            category_name="Typische Zykliker (Deep Cyclical at Cycle Trough)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Industry supply curtailments and commodity spot price inflection from cyclical trough",
            # Fix-Design Phase 4, Item 9: the course's P/B > 2.0 sell rule
            # (see this method's docstring) beside the solvency kill factor.
            recommended_kill_factor="Prolonged recessionary downturn impairing balance sheet solvency or dilutive recapitalization; OR real trailing P/B re-rating above 2.0x (thesis played out / cyclical trough no longer valid, course-cited sell rule)",
        )

    @staticmethod
    def _match_turnaround(
        market: TickerMarketData,
        fin: FinancialStatementData,
        archetype: Optional[CompanyArchetypeProfile] = None,
    ) -> CategoryMatchResult:
        """6. Turnaround (Piotroski F-Score >= 6/9, Positive CFO Inflection, Solvency Recovery,
        + 3 real course-cited qualitative checks).

        Fix-Design Phase 4, Item 8. The pre-existing numeric tests below
        (Piotroski/CFO/leverage, 100 pts total, unchanged) are untouched.
        Added on top: the course's real literal 3 qualitative "Turnaround"
        checks (course-pdf-32.pdf S3.6, verbatim German text lines ~735-746):

          "Zum einen ist dies die Kompetenz des Managements... Zudem sollten
          das Management und die Firma im Gesamten einen konkreten Plan
          vorlegen können, welcher klar kommuniziert, in welcher Weise das
          Unternehmen sich aus der Krise retten will. Das Unternehmen muss
          dazu bereit sein, schwere Entscheidungen ... zu treffen.
          Unprofitable Geschäftsbereiche sollten zudem abgestoßen werden."

        i.e. (1) management competence, (2) a concrete, clearly communicated
        restructuring/rescue plan, (3) willingness to make hard decisions --
        divesting unprofitable business units (the course's own ThyssenKrupp
        elevator-division sale example).

        These are inherently QUALITATIVE/NARRATIVE in the course text -- no
        XBRL numeric tag exists for "management competence." Per this item's
        spec, no numeric proxy is fabricated for something the course
        describes qualitatively; instead, this reuses the SAME real,
        already-computed Step 1 CompanyArchetypeProfile signals that Factor
        16 (src/workflows/micro/step_16_catalysts.py::evaluate_factor_16_catalysts) and
        _match_valuation_bubble already established as this codebase's real
        qualitative-signal pattern -- `archetype.discovered_catalysts` (3-5
        real company-specific forward-looking events Step 1 identified for
        THIS company) and `archetype.capital_allocation_regime` (a real,
        numerically-derived enum -- see run_step1_classifier: "DEBT_REDUCTION"
        is set when fin.debt_to_equity_ratio > 2.0, a genuine quantitative
        trigger, not free text). `archetype` is an OPTIONAL param (mirroring
        _match_valuation_bubble's own signature) -- the screener
        (src/screening/screener.py) runs no Step 1, so there this honestly
        degrades to UNAVAILABLE (0 pts, explicit
        failing_criteria entry -- never silently passed or failed) when no
        archetype is supplied.

        Mapping (each an ENGINEERING JUDGMENT CALL -- the course names no
        exact machine-checkable proxy for any of the 3, only the qualitative
        principle):
          1. Management competence -> `archetype.thesis_narrative_summary`
             being non-empty, i.e. Step 1 produced a real, company-specific
             narrative assessment for THIS ticker (as opposed to no real
             qualitative research existing at all for it). This is
             deliberately weak/indirect evidence of competence specifically
             -- flagged here as the closest real signal this codebase has,
             not a claim of a rigorous competence measurement.
          2. Concrete communicated restructuring plan ->
             `archetype.discovered_catalysts` being non-empty -- the same
             real forward-looking-event field Factor 16 and
             _match_valuation_bubble already treat as this codebase's
             canonical "real, company-specific forward catalyst" signal.
          3. Willingness to divest unprofitable units ->
             `archetype.capital_allocation_regime == "DEBT_REDUCTION"` -- a
             real structural proxy for "this company is prioritizing
             deleveraging/hard balance-sheet decisions over growth
             reinvestment," the closest real quantitatively-derived signal
             in this codebase for the course's qualitative "willingness to
             make hard decisions" criterion. Not a direct measurement of an
             actual divestiture (this codebase has no real M&A/divestiture
             feed), and is honestly documented as such.

        Weighted as a modest ADDITIVE bonus (7 pts each, 21 pts total) on
        top of the pre-existing 100-pt base -- kept small enough that the
        pre-existing test_category_classifier_turnaround fixture (which
        supplies no archetype) is unaffected, while still being large enough
        to flip a genuinely borderline case across the 60-pt qualifying bar
        (see tests/test_screening_categories.py's new differentiation
        test). The exact point weight is an ENGINEERING JUDGMENT CALL --
        the course gives no numeric weighting for these qualitative checks
        at all.

        Gated on the pre-existing "Turnaround Context Check" malus (below)
        NOT having fired: this bonus is only ever awarded to a company this
        method itself judges to be a real distressed-recovery situation, not
        to a pristine high-ROIC/high-margin company the malus explicitly
        disqualifies. This gate is load-bearing, not cosmetic -- merely
        applying the malus subtraction after the bonus additions is
        mathematically insufficient on its own (a+b-c == a-c+b whenever
        neither the score's 0-floor nor its 100-cap is crossed in between),
        so without the gate a disqualified company could still numerically
        clear the 60-pt qualifying bar via the qualitative bonus alone.
        """
        matching = []
        failing = []
        score = 0.0

        piotroski = ScreenerEngine.calculate_piotroski_f_score(market, fin)
        f_score = piotroski["piotroski_f_score"]
        f_ceiling = piotroski["piotroski_f_score_ceiling"]
        n_measured = piotroski["piotroski_signals_measured"]
        cfo = measured(fin, "operating_cash_flow")

        # 1. Piotroski F-Score Mathematical Recovery (40 pts). The score counts
        # measured signals only, so it is a lower bound; a "distressed" verdict
        # needs the score to stay below 5 even if every unmeasured signal passed.
        if f_score >= 7:
            score += 40.0
            matching.append(f"Strong operational recovery: Piotroski F-Score {f_score}/9 (>= 7; {n_measured}/9 signals measured)")
        elif f_score >= 5:
            score += 25.0
            matching.append(f"Intermediate turnaround signals: Piotroski F-Score {f_score}/9 ({n_measured}/9 signals measured)")
        elif f_ceiling < 5:
            failing.append(f"Distressed accounting signals: Piotroski F-Score {f_score}/9 (< 5; {n_measured}/9 signals measured)")
        else:
            failing.append(f"NOT EVALUATED -- Piotroski recovery: {f_score}/9 from only {n_measured}/9 measured signals "
                           f"(unmeasured: {', '.join(piotroski['piotroski_unmeasured_signals'])}; no points awarded)")

        # 2. Operating Cash Flow Inflection (30 pts)
        if cfo is None:
            _not_evaluated(failing, "Operating cash flow inflection", operating_cash_flow=cfo)
        elif cfo > 0:
            score += 30.0
            matching.append(f"Operating cash flow inflected positive: {money(cfo, fin.amounts_currency, '.1f', 'M')}")
        else:
            failing.append("Operating cash flow remains negative — turnaround unproven")

        # 3. Debt Restructuring Viability (30 pts)
        de2, de3, cov2 = _de_at_most(fin, 2.0), _de_at_most(fin, 3.0), _coverage_at_least(fin, 2.0)
        if de2 is True and cov2 is True:
            score += 30.0
            matching.append(f"Manageable debt burden: D/E {_de_label(fin)}, Interest Coverage {_coverage_label(fin)}")
        elif de3 is True:
            score += 15.0
            matching.append(f"Moderate leverage under turnaround plan: D/E {_de_label(fin)}"
                            + (" (interest coverage unmeasured -- top tier not evaluated)" if cov2 is None else ""))
        elif de3 is None:
            _not_evaluated(failing, "Debt restructuring viability (D/E)", debt_to_equity_ratio=None)
        else:
            failing.append(f"Excessive debt burden for turnaround: D/E {_de_label(fin)} (> 3.0)")

        # Turnaround Context Check condition, evaluated up front (Reviewer-
        # flagged major-bug fix, Fix-Design Phase 4, Item 8): a pristine
        # high-ROIC / high-margin company is not a turnaround. Computing
        # this BEFORE the qualitative bonus block below lets that block gate
        # on it -- pure reordering of the `score -= 40.0` subtraction alone
        # is NOT sufficient here (addition/subtraction of fixed amounts
        # commutes: `base + bonus - malus == base - malus + bonus` whenever
        # neither the 0-floor nor the 100-cap is hit in between, which was
        # verified to be the case in the reviewer's own repro -- both
        # orderings independently produce the same score=66). The real fix
        # is to make the malus condition an eligibility GATE on the new
        # Item 8 qualitative bonuses, not just a relocation of where the
        # flat subtraction happens, so a disqualified company can never earn
        # qualitative credit that arithmetically cancels the malus out.
        # Fires only when both legs were measured.
        _spread_val, _gm = _spread(fin), measured(fin, "gross_margin_pct")
        turnaround_context_malus_fires = bool(
            _spread_val is not None and _gm is not None and _spread_val >= 4.0 and _gm >= 30.0
        )

        # 4-6. Fix-Design Phase 4, Item 8: the course's 3 real literal
        # qualitative checks (see docstring above for the full citation and
        # mapping). Each is 7 pts, gated honestly on a real Step 1
        # `archetype` being supplied -- never fabricated when it isn't --
        # AND gated on the Turnaround Context Check malus above not having
        # fired: a company this file's own malus judges to be "already
        # high-margin/high-ROIC, not an operational turnaround situation"
        # cannot earn credit for qualitative turnaround-recovery signals
        # (management competence / restructuring plan / divestiture intent)
        # that are, by the malus's own finding, not actually applicable to
        # it.
        if archetype is not None and not turnaround_context_malus_fires:
            # 4. Management competence (weak/indirect proxy -- see docstring)
            if archetype.thesis_narrative_summary:
                score += 7.0
                matching.append(
                    f"Real Step 1 management/company-specific narrative assessment available "
                    f"(proxy for course's 'Kompetenz des Managements' check): "
                    f"\"{archetype.thesis_narrative_summary[:120]}...\""
                )
            else:
                failing.append("No real Step 1 narrative assessment available — management competence check UNAVAILABLE")

            # 5. Concrete, clearly communicated restructuring plan
            if archetype.discovered_catalysts:
                score += 7.0
                matching.append(
                    "Real, company-specific communicated catalysts found (course's 'konkreter Plan, "
                    "welcher klar kommuniziert' check): " + " | ".join(archetype.discovered_catalysts[:3])
                )
            else:
                failing.append("No real Step 1 discovered_catalysts — concrete communicated restructuring plan check UNAVAILABLE")

            # 6. Willingness to make hard decisions / divest unprofitable units
            if archetype.capital_allocation_regime == "DEBT_REDUCTION":
                score += 7.0
                matching.append(
                    f"Real capital-allocation regime signals deleveraging priority "
                    f"(D/E {_de_label(fin)}; proxy for course's 'bereit, schwere Entscheidungen zu "
                    f"treffen ... Unprofitable Geschäftsbereiche abgestoßen' check): capital_allocation_regime=DEBT_REDUCTION"
                )
            else:
                failing.append(
                    f"Capital-allocation regime ({archetype.capital_allocation_regime}) does not signal a real "
                    f"deleveraging/divestiture priority — willingness-to-divest check UNAVAILABLE/not met"
                )
        elif archetype is not None and turnaround_context_malus_fires:
            failing.append(
                "Turnaround Context Check malus fired (already high-margin/high-ROIC) — the 3 course "
                "qualitative checks (management competence, communicated restructuring plan, willingness "
                "to divest unprofitable units) do not apply to a non-distressed company and are not scored"
            )
        else:
            failing.append(
                "No Step 1 archetype supplied — all 3 course qualitative checks (management competence, "
                "communicated restructuring plan, willingness to divest unprofitable units) are UNAVAILABLE"
            )

        # 7. Turnaround Context Check malus application. Reviewer-flagged
        # major-bug fix (Fix-Design Phase 4, Item 8): this hard-disqualifying
        # subtraction is applied LAST, after every additive bonus (matching
        # this file's own established last-malus convention -- see
        # _match_zinssubstitute's Dividend Trap Red-Flag Malus, applied
        # immediately before its own return) -- kept here for defense in
        # depth / convention consistency, on top of the eligibility gate
        # above (which is the change that actually prevents the qualitative
        # bonus from arithmetically canceling this malus out). Previously
        # ran BEFORE the qualitative bonuses with no gate at all, letting up
        # to +21 pts of qualitative credit re-inflate a company this same
        # malus's own failing_criteria text says is disqualified (reviewer
        # reproduced score=66 >= the 60-pt qualifying bar despite a firing
        # malus -- a direct contradiction with the result's own
        # failing_criteria).
        if turnaround_context_malus_fires:
            score = max(score - 40.0, 0.0)
            failing.append("Company is already high-margin/high-ROIC — not an operational turnaround situation")

        return CategoryMatchResult(
            category_id="TURNAROUND",
            category_name="Turnaround (Operational & Balance Sheet Inflection)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Cost-reduction targets achieved, non-core division divestitures, and debt covenant easing",
            recommended_kill_factor="Relapse into negative operating cash flow or debt covenant breach",
        )

    @staticmethod
    def _match_asset_play(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """7. Asset Play (P/B <= 0.80, Cash >= 25% Mcap, Net Working Capital Positive,
        + real sub-tests for the other 4 of the course's 5 hidden-asset types).

        Fix-Design Phase 4, Item 8. The pre-existing 3 tests below (P/B
        discount, cash cushion, net working capital -- 100 pts total,
        unchanged) are untouched; the cash test is the course's hidden-asset
        type 2 of 5. Added on top: real sub-tests for the OTHER 4 course-
        literal hidden-asset types (course-pdf-32.pdf S3.7, verbatim German
        text lines ~787-809, "fünf Kategorien"):

          1. Diversified conglomerate / segment holdings ("verschiedene
             Segmente in verschiedenen Industrien... Konglomerate", the
             ThyssenKrupp elevator-division example) -> real segment-SOTP,
             see _asset_play_segment_sotp_signal above (reuses SOTPEngine
             as-is, per this item's spec -- never modified here).
          3. "Minority Holdings" (Beteiligungen) in other firms (the Fiat
             Chrysler/Ferrari example) -> real SEC EDGAR XBRL
             `EquityMethodInvestments` (fin.equity_method_investments,
             gated on fin.equity_method_investments_provenance).
          4. Real estate holdings unnoticed by the market (Walmart/McDonald's
             example) -> real SEC EDGAR XBRL `RealEstateInvestmentPropertyNet`
             (fin.real_estate_investment_property_net, gated on
             fin.real_estate_investment_property_net_provenance). KNOWN
             LIMITATION (see that field's own docstring in
             src/dal/models.py): this specific XBRL tag is predominantly
             filed by REITs, not general industrials like the course's own
             Walmart/McDonald's examples -- honestly UNAVAILABLE for those
             company types, not faked.
          5. Valuable patents (Intel's 200,000+ patents example) -> reuses
             the existing `patent_citations_count` field, the SAME real
             signal `_match_optionalitaet` already consumes for its own
             binary-catalyst test (see that method for the established
             `>= 15` "high" threshold this mirrors). KNOWN LIMITATION: no real
             fetch path populates this field for any ticker. It is None, gated on
             fin.qualitative_ip_data_provenance (UNAVAILABLE until a real
             source exists), so this sub-test reports NOT EVALUATED rather
             than scoring a count nobody measured.

        Each of the 4 new sub-tests is a modest ADDITIVE bonus (6 pts each,
        24 pts total) on top of the pre-existing 100-pt base -- kept small
        enough that the pre-existing test_category_classifier_asset_play
        fixture (which supplies none of the 4 new real fields) is
        unaffected (its base-3 score already reaches the 100-pt cap), while
        still large enough to flip a genuinely borderline case across the
        60-pt qualifying bar (see tests/test_screening_categories.py's new
        differentiation test). The exact point weight, and every per-
        sub-test qualifying threshold below, is an ENGINEERING JUDGMENT
        CALL -- the course states the 5 hidden-asset TYPES but no numeric
        weighting or exact qualifying threshold for any of them.
        """
        matching = []
        failing = []
        score = 0.0

        mcap = _pos(measured(market, "market_cap"))
        assets = measured(fin, "total_assets")
        liab = measured(fin, "total_liabilities")
        net_assets = (assets - liab) if (assets is not None and liab is not None) else None
        # P/B: the measured ratio, else market cap over measured book equity
        # (the same quantity by definition, never with a floored denominator).
        pb = measured(market, "price_to_book")
        if pb is None and mcap is not None and net_assets is not None and net_assets > 0:
            pb = mcap / net_assets
        cash = measured(fin, "cash_and_equivalents")
        cash_to_mcap = (cash / mcap) * 100.0 if (cash is not None and mcap is not None) else None
        working_capital = measured(fin, "working_capital")

        # 1. Tangible Book Value Discount (40 pts)
        if pb is None:
            _not_evaluated(failing, "Book-value discount (P/B)", price_to_book=pb)
        elif pb <= 0.80:
            score += 40.0
            matching.append(f"Deep discount to book value: P/B {pb:.2f} (<= 0.80x)")
        elif pb <= 1.00:
            score += 25.0
            matching.append(f"Trading at parity to book value: P/B {pb:.2f}")
        else:
            failing.append(f"No asset discount: P/B {pb:.2f} (> 1.00x)")

        # 2. Liquid Cash Cushion (35 pts) -- course hidden-asset type 2 of 5
        if cash_to_mcap is None:
            _not_evaluated(failing, "Cash cushion", cash_and_equivalents=cash, market_cap=mcap)
        elif cash_to_mcap >= 25.0:
            score += 35.0
            matching.append(f"Substantial cash backing: {cash_to_mcap:.1f}% of market cap (>= 25%)")
        elif cash_to_mcap >= 15.0:
            score += 20.0
            matching.append(f"Moderate cash pile: {cash_to_mcap:.1f}% of market cap")
        else:
            failing.append(f"Low cash buffer: {cash_to_mcap:.1f}% of market cap (< 15%)")

        # 3. Net Working Capital & Net Asset Solvency (25 pts)
        if working_capital is None or net_assets is None:
            _not_evaluated(failing, "Net working capital & net asset solvency", working_capital=working_capital, net_assets=net_assets)
        elif working_capital > 0 and net_assets > 0:
            score += 25.0
            matching.append(f"Positive Net Working Capital ({money(working_capital, fin.amounts_currency, '.1f', 'M')}) and Equity ({money(net_assets, fin.amounts_currency, '.1f', 'M')})")
        else:
            failing.append("Negative working capital or balance sheet insolvency")

        # 4. Segment SOTP hidden value (6 pts bonus) -- course hidden-asset type 1 of 5
        sotp_upside_pct, sotp_provenance = _asset_play_segment_sotp_signal(market, fin)
        if sotp_upside_pct is not None and sotp_upside_pct >= 20.0:
            score += 6.0
            matching.append(f"Real segment-SOTP hidden value: SOTP-implied upside {sotp_upside_pct:+.1f}% (>= 20%, source: {sotp_provenance})")
        elif sotp_upside_pct is not None:
            failing.append(f"Real segment-SOTP computed, but implied upside {sotp_upside_pct:+.1f}% (< 20%, source: {sotp_provenance})")
        else:
            failing.append("NOT EVALUATED -- segment-SOTP hidden asset: no real reported multi-segment data (no points awarded)")

        # 5. Minority equity holdings / "Beteiligungen" (6 pts bonus) -- course hidden-asset type 3 of 5
        equity_method = measured(fin, "equity_method_investments")
        if equity_method is None or mcap is None:
            _not_evaluated(failing, "Minority equity holdings", equity_method_investments=equity_method, market_cap=mcap)
        else:
            equity_method_pct_mcap = (equity_method / mcap) * 100.0
            if equity_method_pct_mcap >= 8.0:
                score += 6.0
                matching.append(f"Real minority equity holdings (Beteiligungen): {money(equity_method, fin.amounts_currency, '.1f', 'M')} ({equity_method_pct_mcap:.1f}% of market cap, >= 8%, real SEC EDGAR XBRL EquityMethodInvestments)")
            else:
                failing.append(f"Real minority equity holdings too small: {money(equity_method, fin.amounts_currency, '.1f', 'M')} ({equity_method_pct_mcap:.1f}% of market cap, < 8%)")

        # 6. Real estate holdings (6 pts bonus) -- course hidden-asset type 4 of 5
        real_estate = measured(fin, "real_estate_investment_property_net")
        if real_estate is None or mcap is None:
            _not_evaluated(failing, "Real estate holdings", real_estate_investment_property_net=real_estate, market_cap=mcap)
        else:
            real_estate_pct_mcap = (real_estate / mcap) * 100.0
            if real_estate_pct_mcap >= 15.0:
                score += 6.0
                matching.append(f"Real estate holdings unnoticed by market: {money(real_estate, fin.amounts_currency, '.1f', 'M')} ({real_estate_pct_mcap:.1f}% of market cap, >= 15%, real SEC EDGAR XBRL RealEstateInvestmentPropertyNet)")
            else:
                failing.append(f"Real estate holdings too small: {money(real_estate, fin.amounts_currency, '.1f', 'M')} ({real_estate_pct_mcap:.1f}% of market cap, < 15%)")

        # 7. Valuable patents (6 pts bonus) -- course hidden-asset type 5 of 5
        # (no measured source for patent counts exists today).
        patents, _trials = _ip_counts(market, fin)
        if patents is None:
            _not_evaluated(failing, "Valuable patent portfolio", patent_citations_count=patents)
        elif patents >= 15:
            score += 6.0
            matching.append(f"Valuable patent portfolio: {patents} patent citations (>= 15)")
        else:
            failing.append(f"No large valuable patent portfolio detected: {patents} patent citations (< 15)")

        return CategoryMatchResult(
            category_id="ASSET_PLAY",
            category_name="Asset Play (Undervalued Balance Sheet / SOTP NAV Discount)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Activist shareholder pressure, spin-off of undervalued subsidiaries, or real estate monetization",
            recommended_kill_factor="Value destruction through persistent operating cash burn or value-dilutive acquisitions",
            asset_play_sotp_upside_pct=sotp_upside_pct,
            asset_play_sotp_provenance=sotp_provenance,
        )

    @staticmethod
    def _match_rohstoffe_edelmetalle(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """8. Rohstoffe & Edelmetalle (Resource Producer, Spot >= 20% BELOW Cash Cost, CFO > 0).

        Fix-Design Phase 4, Item 2: the real commodity buy signal
        (course-pdf-32.pdf S3-4) is directional and specific -- buy when
        spot price is >= 20% BELOW the real production/cash cost. This is a
        supply-destruction signal: marginal producers are losing money on
        every unit produced, which forces real production curtailments and
        creates genuine economic pressure toward a price recovery. The
        previous version of this criterion did the opposite -- it scored
        HIGHEST when spot was comfortably ABOVE cash cost (rewarding
        current producer profitability/margin, not the trough-buy signal),
        i.e. inverted vs. the course. Fixed below: score rises as spot
        falls BELOW cash cost, using the same real
        market.commodity_spot_price / market.commodity_cash_cost fields and
        the market.commodity_cost_data_provenance gate Factor 6's macro
        rebuild already wired up (src/workflows/macro/) -- same real data
        path, not a new one; never trusts spot/cash_cost when their real
        provenance says UNAVAILABLE.
        """
        matching = []
        failing = []
        score = 0.0

        resource_words = ["mining", "oil", "gas", "gold", "uranium", "copper", "silver", "lithium"]
        if market.sector is None and market.industry is None:
            is_resource = None
        else:
            is_resource = market.sector in {"Energy", "Materials"} or any(w in (market.industry or "").lower() for w in resource_words)

        # 1. Natural Resource Producer Identification (30 pts)
        if is_resource is None:
            _not_evaluated(failing, "Natural resource producer", sector=None, industry=None)
        elif is_resource:
            score += 30.0
            matching.append(f"Natural resource producer: {market.sector} / {market.industry}")
        else:
            failing.append(f"Non-resource sector: {market.sector}")

        # 2. Genuine Supply Destruction: Spot Price >= 20% Below Real Cash
        # Cost of Production (40 pts) -- course-cited buy signal. The -20.0%
        # full-credit threshold is the literal course number; the "moderate
        # pressure" band is an ENGINEERING JUDGMENT partial-credit tier. Both
        # legs must be independently real (spot and cash cost have separate
        # provenance). No cash-cost source exists today, so this is not
        # evaluated; the gross-margin test that used to stand in for it (30
        # pts for a resource company with a >= 28% gross margin) is gone.
        spot = market.commodity_spot_price if is_measured(getattr(market, "commodity_spot_price_provenance", None)) else None
        cash_cost = market.commodity_cash_cost if is_measured(getattr(market, "commodity_cost_data_provenance", None)) else None
        if spot is None or cash_cost is None or cash_cost <= 0:
            _not_evaluated(failing, "Spot price vs cash cost (supply destruction)", commodity_spot_price=spot, commodity_cash_cost=cash_cost)
        else:
            margin_pct = ((spot - cash_cost) / cash_cost) * 100.0
            if margin_pct <= -20.0:
                score += 40.0
                matching.append(f"Genuine supply destruction (course-cited buy signal): Spot ${spot} is {abs(margin_pct):.1f}% below Cash Cost ${cash_cost} (>= 20% below — marginal producers underwater, forcing curtailments)")
            elif margin_pct < 0.0:
                score += 20.0
                matching.append(f"Moderate cost pressure (judgment-call partial credit): Spot ${spot} is {abs(margin_pct):.1f}% below Cash Cost ${cash_cost} (< 20% below threshold)")
            else:
                failing.append(f"No supply destruction — course rule requires spot >= 20% BELOW cash cost: Spot ${spot} vs Cash Cost ${cash_cost} ({margin_pct:+.1f}%)")

        # 3. Operational Cash Generation & Low Debt (30 pts)
        ocf = measured(fin, "operating_cash_flow")
        low_debt = _de_at_most(fin, 1.0)
        if ocf is None:
            _not_evaluated(failing, "Operating cash generation", operating_cash_flow=ocf)
        elif ocf > 0 and low_debt is True:
            score += 30.0
            matching.append(f"Positive operating cash flow ({money(ocf, fin.amounts_currency, '.1f', 'M')}) and low leverage (D/E {_de_label(fin)})")
        elif ocf > 0:
            score += 15.0
            matching.append(f"Positive operating cash flow: {money(ocf, fin.amounts_currency, '.1f', 'M')}" + (" (D/E unmeasured -- top tier not evaluated)" if low_debt is None else ""))
        else:
            failing.append("Negative operating cash flow from mining/extraction")

        return CategoryMatchResult(
            category_id="ROHSTOFFE_EDELMETALLE",
            category_name="Edelmetalle & Rohstoffe (Commodities & Precious Metals)",
            direction="LONG",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Structural commodity supply deficit, inflation hedging, and central bank physical buying",
            recommended_kill_factor="Collapsing commodity demand, major mine operational shutdown, or windfall profit taxation",
        )

    # -------------------------------------------------------------------------
    # 4 SHORT CATEGORIES (Modul 02 & Modul 07)
    # -------------------------------------------------------------------------

    @staticmethod
    def _match_wertzerstoerer(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """1. Wertzerstörer (Chronic Value Destroyer: ROIC < WACC Spread <= -4.0%,
        Debt Traps, Failing Coverage, real Trend-Through-Cycle behavioral pattern).

        Fix-Design Phase 4, Item 6: adds a real multi-year "trend-through-cycle"
        test alongside the pre-existing three point-in-time snapshot criteria.
        Course citation (course-pdf-32.pdf S3-4): the course's DEFINITIVE
        Wertzerstörer diagnostic is behavioral, not a single-point-in-time
        reading -- a company whose real debt is RISING while its real margins
        are FALLING, over multiple years, DURING a real economic upcycle
        (expansion/boom) is the genuine red flag. A company deteriorating
        during a real downturn is just following the broader economy (every
        peer is under pressure too); the same deterioration happening WHILE
        the economy/peers are typically doing well is what marks genuine
        value destruction / poor capital allocation. The three pre-existing
        snapshot criteria below (ROIC<WACC spread, interest coverage, D/E +
        SBC dilution) remain real, independently-valid Wertzerstörer signals
        in their own right (this category's own name literally cites
        ROIC<WACC) and are NOT removed -- this adds the course's own
        "definitive" behavioral diagnostic as a 4th criterion alongside them,
        rebalancing point weights (below) so the four still sum to 100.

        Real data sources (no fabrication, rule 1):
        - Real multi-year debt trend: `fin.historical_total_debt_series`
          (new, Fix-Design Phase 4 Item 6 -- see its own docstring on
          FinancialStatementData in src/dal/models.py), built by
          `compute_total_debt_history_series` in
          src/dal/fundamentals_history.py from real SEC EDGAR XBRL
          LongTermDebt*/ShortTermBorrowings* facts, gated on
          `historical_total_debt_series_provenance` before being trusted
          (never trusts an empty-dict-by-coincidence as if it were a real
          "flat debt" reading).
        - Real multi-year margin trend: `fin.historical_operating_margin_series`
          -- Factor 20's already-real series (Fix-Design Phase 3), reused
          as-is per this item's own instructions rather than building a
          second margin-history engine. This field has no separate
          "..._provenance" companion (pre-existing Factor-20 pattern,
          see micro.py's own consumption) -- an empty dict IS the honest
          "unavailable" sentinel here, exactly as Factor 20 already treats it.
        - Real macro-regime classification: `classify_macro_regime` (real,
          Fix-Design F1-F10 macro rebuild, src/dal/macro_regime.py), called
          once per real fiscal year-end date in the trend window to
          determine whether that specific year was a genuine upcycle
          (EXPANSION/BOOM) year -- not just the regime at a single "now"
          date, so a company's real deterioration is actually checked
          against the real regime prevailing in EACH of the years it
          happened, not just the most recent one.

        ENGINEERING JUDGMENT CALLS (rule 3 -- the course states the
        qualitative behavioral pattern but no exact numbers for any of
        these):
        - Trend window: the most recent 5 real fiscal years with BOTH a
          real debt figure AND a real margin figure for the same period
          end-date (aligned by shared annual filing date), minimum 3 such
          years required to call it a real "trend" rather than a 2-point
          noise read.
        - "Rising"/"falling" direction: net change from the first to the
          last year in the window in the expected direction, AND a genuine
          majority (> half) of the individual year-over-year steps agreeing
          with that direction -- so one anomalous single-year blip can't
          flip an otherwise flat or opposite-direction real series into a
          false "trend."
        - "During an upcycle": operationalized as a majority (> half) of
          the trend window's real fiscal years being independently
          classified EXPANSION or BOOM by `classify_macro_regime` -- the
          course does not specify how to aggregate a regime read across a
          multi-year window, so this uses the window's own real per-year
          majority rather than only the single most-recent year's regime
          (which could label a mostly-recessionary window "upcycle" purely
          because the LAST year happened to recover, or vice-versa).
        - This is implemented as ONE combined criterion worth 25 ADDITIONAL
          points, added on top of the three pre-existing criteria's own
          unchanged 45/35/20 weights (NOT rebalanced down to make room --
          see the review-fix note below for why) -- ALL THREE of
          debt-rising, margin-falling, and during-a-real-upcycle are
          jointly required for this criterion to award ANY of its 25
          points (mirrors how `_match_valuation_bubble`'s two REQUIRED
          gates are ANDed, not independently, additively scored) -- since
          the course frames this as ONE combined behavioral pattern, not
          three separately-creditable observations. Genuinely unavailable
          real data (no real debt series, no real margin series, too few
          aligned real years) scores 0 for this criterion without
          penalizing the other three -- honest degradation, never a
          fabricated read. The four criteria can now raw-sum to up to 125;
          `min(score, 100.0)` (unchanged, pre-existing) absorbs the
          overflow -- a case that already scores 100 from the three
          original snapshot criteria alone simply stays at 100 (the trend
          criterion has no further room to add), while a case with only
          partial-credit snapshot scores gets genuinely differentiated by
          real trend confirmation.

          REVIEW-FIX NOTE (found running this item's own test suite,
          fixed before completion, not left as a separate finding): an
          earlier version of this criterion rebalanced the three
          pre-existing weights DOWN (45/35/20 -> 35/25/15) to keep the
          four criteria summing to exactly 100. That silently regressed
          two real, passing tests
          (test_category_classifier_wertzerstoerer_short and
          test_four_short_categories_get_distinct_exit_trigger_types, the
          latter removed with the exit triggers on 2026-10-15):
          their fixtures supply only real snapshot data (no historical
          debt/margin series), so the rebalance dropped their achievable
          score from 100 to 75 -- which fell BELOW the already-known,
          deliberately-out-of-scope PAIR_TRADES_LAGGARD default-scoring
          gap (Item 7, see this session's off-limits list: zeroed/unset
          fields there score a perfect 100), flipping primary_category to
          PAIR_TRADES_LAGGARD for both fixtures. Reallocating points away
          from the three real, still-valid pre-existing criteria to fund a
          new criterion is exactly the kind of quiet regression this
          Fix-Design effort's own rule 6 requires catching -- fixed here
          by making the new criterion pure additive upside instead of a
          reallocation, which resolves the regression without touching
          `_match_pair_trades_laggard` (out of scope, Item 7's own fix).
        """
        matching = []
        failing = []
        score = 0.0

        # ROIC and WACC must both be measured for a spread (a 0.0 / 8.0 pair
        # of pydantic defaults once read as a -8 point value destroyer).
        spread = _spread(fin)
        sbc_data = ScreenerEngine.calculate_sbc_dilution_and_adjusted_fcf(fin)

        # 1. Chronic Negative Economic Spread (45 pts)
        if spread is None:
            _not_evaluated(failing, "ROIC-WACC spread", roic_pct=measured(fin, "roic_pct"), wacc_pct=measured(fin, "wacc_pct"))
        elif spread <= -4.0:
            score += 45.0
            matching.append(f"Severe negative economic spread: ROIC ({fin.roic_pct:.1f}%) vs WACC ({fin.wacc_pct:.1f}%) = {spread:.1f}%")
        elif spread < 0.0:
            score += 30.0
            matching.append(f"Negative ROIC-WACC spread: {spread:.1f}%")
        else:
            failing.append(f"Positive economic value creation: Spread {spread:.1f}%")

        # 2. Fragile Interest Coverage & Debt Burden (35 pts). Interest expense
        # used to be invented as 5% of total debt when it was missing.
        fragile, subpar = _coverage_below(fin, 1.5), _coverage_below(fin, 3.0)
        if fragile is None:
            _not_evaluated(failing, "Interest coverage", ebit=_ebit(fin), interest_expense=measured(fin, "interest_expense"))
        elif fragile:
            score += 35.0
            matching.append(f"Fragile interest coverage: {_coverage_label(fin)} (< 1.50x)")
        elif subpar:
            score += 20.0
            matching.append(f"Sub-par interest coverage: {_coverage_label(fin)}")
        else:
            failing.append(f"Comfortable interest coverage: {_coverage_label(fin)}")

        # 3. High Leverage & SBC Dilution (20 pts) -- negative equity counts as
        # high leverage; a flag fires only on a measurement.
        lev_state, de = _leverage(fin)
        high_leverage = True if lev_state == "NEGATIVE_EQUITY" else (None if de is None else de >= 2.0)
        sbc_heavy = True if sbc_data["is_sbc_dilution_heavy"] else (False if sbc_data["sbc_available"] else None)
        strain = _any_true(high_leverage, sbc_heavy)
        sbc_display = _fmt(sbc_data["sbc_to_revenue_pct"], ".1f", "%")
        if strain is True:
            score += 20.0
            matching.append(f"Balance sheet strain: D/E {_de_label(fin)}, SBC dilution {sbc_display}")
        elif strain is None:
            _not_evaluated(failing, "Leverage / SBC dilution strain", debt_to_equity_ratio=high_leverage, stock_based_compensation=sbc_heavy)

        # 4. Real Trend-Through-Cycle Behavioral Diagnostic (25 pts, NEW --
        # Fix-Design Phase 4, Item 6). See docstring above for the full
        # course citation and every engineering judgment call made below.
        def _real_trend_through_cycle_signal() -> "tuple[bool, str]":
            debt_provenance = getattr(fin, "historical_total_debt_series_provenance", "UNAVAILABLE")
            debt_series = fin.historical_total_debt_series if debt_provenance != "UNAVAILABLE" else {}
            # historical_operating_margin_series has no separate provenance
            # companion (pre-existing Factor 20 pattern) -- an empty dict is
            # itself the honest "unavailable" sentinel, same as micro.py's
            # own consumption of this field.
            margin_series = fin.historical_operating_margin_series or {}

            if not debt_series or not margin_series:
                return False, "UNAVAILABLE (no real multi-year debt and/or operating-margin history for this filer -- trend-through-cycle test skipped, not penalized)"

            common_years = sorted(set(debt_series.keys()) & set(margin_series.keys()))
            # ENGINEERING JUDGMENT CALL (see docstring): last 5 real aligned
            # fiscal years, minimum 3 required.
            trend_window_years = common_years[-5:]
            min_years = 3
            if len(trend_window_years) < min_years:
                return False, f"UNAVAILABLE (only {len(trend_window_years)} real fiscal year(s) with BOTH debt and margin data aligned by filing date; need >= {min_years} for a genuine multi-year trend)"

            debt_vals = [debt_series[y] for y in trend_window_years]
            margin_vals = [margin_series[y] for y in trend_window_years]
            debt_yoy_deltas = [debt_vals[i + 1] - debt_vals[i] for i in range(len(debt_vals) - 1)]
            margin_yoy_deltas = [margin_vals[i + 1] - margin_vals[i] for i in range(len(margin_vals) - 1)]

            # ENGINEERING JUDGMENT CALL (see docstring): real net first->last
            # direction AND a genuine majority of the individual real
            # year-over-year steps agreeing with that direction.
            debt_rising = (
                debt_vals[-1] > debt_vals[0]
                and sum(1 for d in debt_yoy_deltas if d > 0) > len(debt_yoy_deltas) / 2.0
            )
            margin_falling = (
                margin_vals[-1] < margin_vals[0]
                and sum(1 for d in margin_yoy_deltas if d < 0) > len(margin_yoy_deltas) / 2.0
            )

            window_label = f"{trend_window_years[0]}..{trend_window_years[-1]}"
            debt_change_label = (f"{money(debt_vals[0], fin.reporting_currency, ',.0f', 'M')} -> "
                                 f"{money(debt_vals[-1], fin.reporting_currency, ',.0f', 'M')}")  # the series stays in the reporting currency
            margin_change_label = f"{margin_vals[0]:.1f}% -> {margin_vals[-1]:.1f}%"

            if not (debt_rising and margin_falling):
                return False, (
                    f"No real rising-debt + falling-margin trend over {window_label}: "
                    f"total debt {debt_change_label}, operating margin {margin_change_label}"
                )

            # Real per-year macro-regime classification (only computed once
            # the real debt/margin trend gate above is already confirmed --
            # avoids needless real FRED/CAPE/VIX calls for filers that don't
            # even show the base rising-debt/falling-margin pattern).
            # ENGINEERING JUDGMENT CALL (see docstring): "during an upcycle"
            # = majority of the real window years independently classified
            # EXPANSION or BOOM.
            # The company's own economy (an unknown listing country classifies
            # nothing, so no year counts as an upcycle).
            regime_by_year = {y: classify_macro_regime(y, market.listing_country).regime for y in trend_window_years}
            upcycle_years = sum(1 for r in regime_by_year.values() if r in (REGIME_EXPANSION, REGIME_BOOM))
            regime_label = ", ".join(f"{y}:{r}" for y, r in regime_by_year.items())

            if upcycle_years > len(trend_window_years) / 2.0:
                return True, (
                    f"Real trend-through-cycle Value Destroyer pattern confirmed over {window_label}: "
                    f"total debt rose ({debt_change_label}) while operating margin fell ({margin_change_label}), "
                    f"during a real economic upcycle ({upcycle_years}/{len(trend_window_years)} yrs EXPANSION/BOOM: {regime_label})"
                )
            return False, (
                f"Real rising-debt + falling-margin trend confirmed over {window_label} "
                f"(debt {debt_change_label}, margin {margin_change_label}), but NOT during a real economic "
                f"upcycle ({upcycle_years}/{len(trend_window_years)} yrs EXPANSION/BOOM: {regime_label}) -- "
                f"the course's diagnostic requires deterioration during an upcycle, not merely tracking a "
                f"broader real downturn"
            )

        trend_confirmed, trend_label = _real_trend_through_cycle_signal()
        if trend_confirmed:
            score += 25.0
            matching.append(trend_label)
        else:
            failing.append(trend_label)

        return CategoryMatchResult(
            category_id="WERTZERSTOERER",
            category_name="Wertzerstörer (Chronic Value Destroyer / ROIC < WACC)",
            direction="SHORT",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Economic slowdown causing inability to service debt or rollover debt maturities",
            recommended_kill_factor="Successful capital injection or asset sale reducing debt below 1.5x",
        )

    @staticmethod
    def _match_betting_on_zero(market: TickerMarketData, fin: FinancialStatementData) -> CategoryMatchResult:
        """2. Betting on Zero (Cash Runway <= 6 mo, Altman Z < 1.10, Beneish M > -2.22, High Sloan Accruals)."""
        matching = []
        failing = []
        score = 0.0

        beneish = ScreenerEngine.calculate_beneish_m_score(fin)
        altman = ScreenerEngine.calculate_altman_z_score(market, fin)
        sloan = ScreenerEngine.calculate_sloan_accruals(fin)

        # Cash runway (months) = cash / monthly burn, burn = the larger of the
        # FCF and operating losses (pre-existing definition). Needs measured
        # cash, FCF and operating income. A company burning nothing has no
        # runway limit: that is reported as such, not as a 999-month runway.
        cash = measured(fin, "cash_and_equivalents")
        fcf = measured(fin, "free_cash_flow")
        op_inc = measured(fin, "operating_income")

        # 1. Acute Cash Runway & Insolvency Wall (40 pts)
        if cash is None or fcf is None or op_inc is None:
            _not_evaluated(failing, "Cash runway", cash_and_equivalents=cash, free_cash_flow=fcf, operating_income=op_inc)
        elif fcf >= 0 and op_inc >= 0:
            failing.append("No cash burn: free cash flow and operating income are both non-negative")
        else:
            burn = max(abs(fcf), abs(op_inc)) / 12.0
            runway = cash / burn
            if runway <= 6.0:
                score += 40.0
                matching.append(f"Acute liquidity wall: Cash Runway only {runway:.1f} months (<= 6 mo)")
            elif runway <= 12.0:
                score += 25.0
                matching.append(f"Tight cash runway: {runway:.1f} months (<= 12 mo)")
            else:
                failing.append(f"Adequate liquidity runway: {runway:.1f} months")

        # 2. Altman Z-Score Solvency Distress (35 pts)
        if altman["altman_z_score"] is None:
            _not_evaluated(failing, "Altman Z-Score", **{k: None for k in altman["altman_unmeasured"]})
        elif altman["altman_z_score"] < 1.10:
            score += 35.0
            matching.append(f"Severe insolvency distress: Altman Z = {altman['altman_z_score']:.2f} (< 1.10)")
        elif altman["altman_zone"] == "DISTRESS_ZONE":
            score += 25.0
            matching.append(f"Altman Z-Score distress zone: Z = {altman['altman_z_score']:.2f} (< 1.81)")
        else:
            failing.append(f"Safe Altman Z-Score: Z = {altman['altman_z_score']:.2f}")

        # 3. Beneish M-Score & Sloan Accruals Manipulation (25 pts) -- a flag
        # fires only on a measurement; "clean" needs both measured.
        if beneish["is_manipulation_suspect"]:
            score += 25.0
            matching.append(f"Beneish M-Score red flag: M = {beneish['beneish_m_score']:.2f} (> {BENEISH_MANIPULATION_THRESHOLD:.2f})")
        elif sloan["is_high_accrual_risk"]:
            score += 15.0
            matching.append(f"High accounting accruals risk: Sloan Ratio = {sloan['sloan_accrual_ratio']:.3f} (> 0.10)")
        elif beneish["beneish_available"] and sloan["sloan_available"]:
            failing.append("Clean accounting metrics without manipulation flags")
        else:
            _not_evaluated(failing, "Beneish / Sloan accounting quality",
                           beneish_m_score=beneish["beneish_m_score"], sloan_accrual_ratio=sloan["sloan_accrual_ratio"])

        return CategoryMatchResult(
            category_id="BETTING_ON_ZERO",
            category_name="Betting on Zero (Imminent Solvency Wall & Accounting Manipulation)",
            direction="SHORT",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Auditor resignation, regulatory investigation, debt covenant default, or emergency dilutive raise",
            recommended_kill_factor="Emergency government bailout, debt-for-equity recapitalization, or takeout offer",
        )

    @staticmethod
    def _match_valuation_bubble(
        market: TickerMarketData,
        fin: FinancialStatementData,
        archetype: Optional[CompanyArchetypeProfile] = None,
    ) -> CategoryMatchResult:
        """4. Valuation Bubble / "Bewertungsblase" (course-pdf-32.pdf S3-4).

        Fix-Design Phase 4, Item 3 rebuild. Two confirmed bugs fixed here:

        1. P/S threshold bug: this category's own doc-comment
        (src/schemas/categories.py's VALUATION_BUBBLE enum entry) already
        stated "P/S > 50", but the actual comparison logic below used
        `ps >= 25.0` -- a materially looser bar than the code's own stated
        rule. Fixed to the literal `ps > 50.0` (strictly greater than 50,
        per the doc-comment's own wording -- no more precise course number
        is available in this repo's course citations beyond that literal
        ">50").

        2. ev_ebitda=50.0 missing-data fallback bug (flagged, but correctly
        left out-of-scope, during Item 2's review): the old expression
        `market.ev_to_ebitda or (... if (...) > 0 else 50.0)` defaulted
        EV/EBITDA to a hardcoded 50.0x -- itself comfortably past the old
        35.0x "extreme" bar -- for ANY company with unavailable/non-positive
        EBIT data, silently granting full "extreme valuation" credit for a
        genuine data gap, not a real 50x+ valuation. Fixed below: EV/EBITDA
        is now `None` (honestly UNAVAILABLE) whenever it can't be computed
        from real data, and every comparison below checks
        `ev_ebitda_available` first -- never trusting a fabricated 50.0
        sentinel as if it were a real extreme signal (established
        provenance-gating pattern, see peer_median_ps_provenance etc. in
        src/dal/models.py).

        Course rule (verbatim spec): extreme multiples (P/S, EV/EBITDA)
        ALONE are not sufficient -- the course states TWO ADDITIONAL
        conditions are REQUIRED (not optional bonus points) to qualify as
        Valuation Bubble: (a) the valuation must be measured against real
        DIRECT COMPETITORS, not judged in isolation, and (b) there must be a
        CONCRETE CATALYST for the bubble to pop / re-rate downward. Both are
        implemented below as hard qualification gates -- mirroring this
        file's existing "critical malus" hard-gate shape used elsewhere
        (see _match_typische_zykliker's Anti-Cyclical Peak Protection and
        _match_turnaround's Turnaround Context Check: a large point
        deduction applied on top of the accumulated score, large enough to
        always push the result below the 60-pt qualifying bar) -- rather
        than folding them in as just more additive scoring criteria that a
        high-enough P/S alone could still outweigh.

        Gate (a) reuses Factor 11's real same-sector peer-median
        infrastructure as-is (market.peer_median_ps/ev_ebitda/pe +
        their companion "..._provenance" flags, populated by
        src/dal/data_fetcher.py's _real_peer_medians -- see
        src/workflows/micro/step_11_peer_valuation.py::evaluate_factor_11_peer_valuation for the
        original real computation this reuses) -- no second peer-comparison
        engine is built here. A real peer-relative premium is only trusted
        when its provenance flag reads "SEC_EDGAR_XBRL"; the >=20% "clearly
        more expensive than peers" premium threshold mirrors Factor 11's own
        +/-20% discount/premium band (ENGINEERING JUDGMENT CALL -- the
        course states the qualitative "vs. direct competitors" rule but no
        exact premium percentage, so this reuses this codebase's own
        existing numeric convention for "meaningfully expensive vs. peers"
        rather than inventing a new one).

        Gate (b) reuses Step 1's real archetype classification
        (src/workflows/step1_classifier.py's CompanyArchetypeProfile,
        already threaded through CategoryClassifier.classify as an optional
        `archetype` param) -- the same `discovered_catalysts` /
        `dominant_catalyst` / `discovered_kill_factors` / `primary_kill_factor`
        real fields Factor 16 already reuses for its own real catalyst signal
        (src/workflows/micro/step_16_catalysts.py::evaluate_factor_16_catalysts). This gate
        ALSO checks `archetype.is_long_candidate`, but NOT as a mirror of
        Factor 16's own use of that flag -- Factor 16 does the opposite of
        excluding: when `is_long_candidate=True` and real catalysts are
        present, Factor 16 read a Long candidate's discovered catalysts as
        the strongest possible signal (its "BULLISH_CATALYST" tier, an engine
        pre-classification removed 2026-10-07: the step now judges the
        catalysts itself), not a disqualified one.
        The direction check below is instead its OWN STANDALONE ENGINEERING
        JUDGMENT CALL (Item 3 review fix), specific to THIS gate's different
        semantics -- a REQUIRED "reason the bubble could pop" (bearish/
        downward) gate rather than Factor 16's direction-agnostic "is there a
        real catalyst signal at all" gate: `discovered_catalysts` is
        documented (src/schemas/archetype.py) as forward-looking POSITIVE
        catalysts (product ramps, contract wins, margin expansion), i.e.
        reasons the stock could re-rate UP -- it is only valid evidence for
        THIS bubble-pop gate when Step 1's own classification already
        flagged the company as NOT a long candidate (a bearish/distress-short
        archetype, where "catalyst" language is not being cited as a bull
        case). `discovered_kill_factors` / `primary_kill_factor` ("thesis
        invalidation / stop-loss conditions") is a real downside-risk signal
        regardless of direction -- a condition that would invalidate the
        company's own thesis is, by definition, a real re-rating catalyst --
        so it is always eligible. Without this check, a real
        WACHSTUMSWERTE (growth stock) Long candidate's own bullish growth story could be
        misread as the reason its "bubble" would pop, which is exactly
        backwards. When no archetype was supplied (true for every call from
        the screener, src/screening/screener.py, which runs no Step 1; Point
        24 passes the analysis' own), this honestly degrades to an ENGINEERING
        JUDGMENT CALL fallback proxy reusing this SAME method's own
        already-computed real growth-deceleration + SBC-dilution signal
        (criterion 2 below) as the concrete mechanism for a downward
        re-rating -- weaker than a real Step-1 catalyst and NOT itself
        course-cited, but still a real, non-fabricated company-specific
        signal, never a flat/guessed "catalyst present" default.

        KNOWN LIMITATION (explicitly flagged, Item 3 review): because that
        fallback proxy is IDENTICAL to criterion 2's own boolean
        (`growth_decelerating_with_dilution`), gate (b) currently provides
        ZERO additional independent constraining power beyond criterion 2 in
        the screener's call path -- src/screening/screener.py supplies no
        `archetype`, so there, whenever criterion 2 passes, gate (b)
        automatically passes too, and vice versa, and only gate (a) (peer
        premium) does independent required-gate work. The "two
        independently required conditions" framing from the course spec is
        realized only where a real Step 1 `archetype` is passed -- Point 24
        passes the analysis' own.
        """
        matching = []
        failing = []
        score = 0.0

        # P/S: measured, else measured market cap over measured revenue (the
        # same ratio by definition; the old version divided by max(revenue, 1)).
        mcap = _pos(measured(market, "market_cap"))
        revenue = _pos(measured(fin, "total_revenue"))
        ps = measured(market, "price_to_sales")
        if ps is None and mcap is not None and revenue is not None:
            ps = mcap / revenue
        # EV/EBITDA: measured, else measured EV over measured EBITDA. Never
        # EV/EBIT, which used to stand in for EV/EBITDA here (and never the
        # older hardcoded 50.0x "extreme valuation" sentinel).
        ev_ebitda = measured(market, "ev_to_ebitda")
        if ev_ebitda is None:
            ev = measured(market, "enterprise_value")
            ebitda = _pos(measured(fin, "ebitda"))
            ev_ebitda = (ev / ebitda) if (ev is not None and ebitda is not None) else None
        trailing_pe = measured(market, "trailing_pe")
        ev_ebitda_available = ev_ebitda is not None
        ev_ebitda_display = _fmt(ev_ebitda, ".1f", "x")
        ps_display = _fmt(ps, ".1f", "x")

        # EPS growth (trailing-CAGR proxy, gated on its provenance): an
        # unmeasured figure must never read as "below the 15% deceleration bar".
        eps_growth_frac = measured(fin, "forward_eps_growth_3yr")
        eps_growth = eps_growth_frac * 100.0 if eps_growth_frac is not None else None
        eps_growth_available = eps_growth is not None
        sbc_data = ScreenerEngine.calculate_sbc_dilution_and_adjusted_fcf(fin)
        squeeze_data = ScreenerEngine.calculate_short_squeeze_risk_and_borrow_cost(market)

        # 1. Extreme Multiples (40 pts): P/S > 50 (the literal bar the
        # category's own definition states), EV/EBITDA >= 35x or P/E >= 80x;
        # every leg on measured values only.
        extreme = _any_true(
            None if ps is None else ps > 50.0,
            None if ev_ebitda is None else ev_ebitda >= 35.0,
            None if trailing_pe is None else trailing_pe >= 80.0,
        )
        elevated = _any_true(None if ps is None else ps >= 15.0, None if ev_ebitda is None else ev_ebitda >= 22.0)
        if extreme is True:
            score += 40.0
            matching.append(f"Extreme bubble valuation: P/S {ps_display}, EV/EBITDA {ev_ebitda_display}")
        elif elevated is True:
            score += 25.0
            matching.append(f"Elevated valuation multiples: P/S {ps_display}, EV/EBITDA {ev_ebitda_display}")
        elif extreme is None or elevated is None:
            _not_evaluated(failing, "Valuation multiples", price_to_sales=ps, ev_to_ebitda=ev_ebitda, trailing_pe=trailing_pe)
        else:
            failing.append(f"Reasonable valuation multiples: P/S {ps_display}, EV/EBITDA {ev_ebitda_display}")

        # 2. Growth Deceleration & Non-GAAP SBC Distortion (35 pts)
        eps_growth_display = _fmt(eps_growth, ".1f", "%")
        sbc_display = _fmt(sbc_data["sbc_to_revenue_pct"], ".1f", "% of sales")
        growth_decelerating_with_dilution = _any_true(
            None if eps_growth is None else eps_growth < 15.0,
            True if sbc_data["is_sbc_dilution_heavy"] else (False if sbc_data["sbc_available"] else None),
        )
        if growth_decelerating_with_dilution is True:
            score += 35.0
            matching.append(f"Growth deceleration (EPS {eps_growth_display}) and heavy SBC dilution ({sbc_display})")
        elif growth_decelerating_with_dilution is None:
            _not_evaluated(failing, "Growth deceleration / SBC dilution", eps_growth=eps_growth, sbc_to_revenue_pct=sbc_data["sbc_to_revenue_pct"])
        else:
            failing.append(f"Robust EPS growth without heavy dilution: {eps_growth_display}")

        # 3. Technical Breakdown / Sentiment Exhaustion (25 pts)
        # Squeeze warning annotation. No points for "normal short interest"
        # when short interest was never measured (it used to earn +25 here
        # for every company with no short-interest data at all).
        if not squeeze_data.get("short_interest_available", False):
            failing.append("Short interest not evaluated -- no measured short float or days-to-cover")
        elif squeeze_data["is_short_squeeze_risk"]:
            sf = squeeze_data["short_percent_of_float"]
            failing.append(f"SQUEEZE ALERT: Short float {f'{sf:.1f}%' if sf is not None else 'UNAVAILABLE'} is elevated — wait for breakdown confirmation")
        else:
            score += 25.0
            matching.append("Normal short interest float — manageable short squeeze risk")

        # 4. REQUIRED GATE (a): Valuation vs. Real Direct Competitors --
        # course-cited required condition (see docstring). Reuses Factor
        # 11's real peer-median fields directly; never trusts a peer median
        # whose provenance isn't "SEC_EDGAR_XBRL" (that field's own
        # long-standing non-zero pydantic default would otherwise silently
        # masquerade as a real peer group -- see peer_median_ps_provenance's
        # docstring in src/dal/models.py).
        #
        # Item 3 review fix #1: this used to be an if/elif chain that
        # committed to whichever metric (P/S, then EV/EBITDA, then P/E) had
        # real peer data available FIRST, even when that metric showed no
        # premium (or a discount) while a DIFFERENT metric with real peer
        # data available showed a genuine large premium -- e.g. P/S 10x vs.
        # real peer median 12x (no premium) while EV/EBITDA 60x vs. real
        # peer median 15x (+300%, genuine premium on the very metric that
        # made the company look "extreme" in criterion 1) was never even
        # checked. Fixed: compute the real peer premium for EVERY metric
        # with genuine SEC_EDGAR_XBRL-provenance peer data available, and use
        # the metric showing the LARGEST real premium to decide the gate --
        # so a genuine premium on any real metric is never silently dropped
        # just because a different metric's peer data happened to be checked
        # first.
        def _real_peer_premium_pct(value: Optional[float], peer_median: Optional[float], peer_provenance: str) -> Optional[float]:
            if (value is not None and value > 0 and peer_provenance == "SEC_EDGAR_XBRL"
                    and peer_median is not None and peer_median > 0):
                return ((value - peer_median) / peer_median) * 100.0
            return None

        available_peer_comparisons = []  # list of (metric_label, value, peer_median, premium_pct)
        ps_premium_pct = _real_peer_premium_pct(ps, market.peer_median_ps, market.peer_median_ps_provenance)
        if ps_premium_pct is not None:
            available_peer_comparisons.append(("P/S", ps, market.peer_median_ps, ps_premium_pct))
        ev_premium_pct = _real_peer_premium_pct(ev_ebitda if ev_ebitda_available else None, market.peer_median_ev_ebitda, market.peer_median_ev_ebitda_provenance)
        if ev_premium_pct is not None:
            available_peer_comparisons.append(("EV/EBITDA", ev_ebitda, market.peer_median_ev_ebitda, ev_premium_pct))
        pe_premium_pct = _real_peer_premium_pct(trailing_pe, market.peer_median_pe, market.peer_median_pe_provenance)
        if pe_premium_pct is not None:
            available_peer_comparisons.append(("P/E", trailing_pe, market.peer_median_pe, pe_premium_pct))

        peer_premium_pct: Optional[float] = None
        peer_comparison_label = "UNAVAILABLE (no real same-sector peer-median data for this filer)"
        if available_peer_comparisons:
            best_metric, best_value, best_peer_median, peer_premium_pct = max(
                available_peer_comparisons, key=lambda comparison: comparison[3]
            )
            peer_comparison_label = f"{best_metric} {best_value:.1f}x vs. real peer-group median {best_metric} {best_peer_median:.1f}x ({peer_premium_pct:+.1f}%)"
            other_comparisons = [c for c in available_peer_comparisons if c[0] != best_metric]
            if other_comparisons:
                other_label = ", ".join(f"{m} {p:+.1f}%" for m, _v, _pm, p in other_comparisons)
                peer_comparison_label += f" [other real peer comparisons also available: {other_label}]"

        # ENGINEERING JUDGMENT CALL threshold -- see docstring for citation.
        has_real_peer_premium = peer_premium_pct is not None and peer_premium_pct >= 20.0

        # 5. REQUIRED GATE (b): Concrete Catalyst -- course-cited required
        # condition (see docstring).
        if archetype is not None:
            real_kill_factors = archetype.discovered_kill_factors if archetype.discovered_kill_factors else (
                [archetype.primary_kill_factor] if archetype.primary_kill_factor else []
            )
            # STANDALONE ENGINEERING JUDGMENT CALL direction check (Item 3
            # review fix) -- NOT a mirror of Factor 16's own is_long_candidate
            # handling (src/workflows/micro/step_16_catalysts.py::evaluate_factor_16_catalysts
            # in fact does the opposite: it reads a Long candidate's real
            # discovered_catalysts as evidence for the step, not excluded
            # evidence -- see docstring above for the full citation/rationale). A Long candidate's discovered_catalysts
            # are documented as POSITIVE forward events, not valid evidence
            # for THIS gate's bearish "bubble pop" question -- only its
            # discovered_kill_factors (real downside-risk / thesis-
            # invalidation conditions) qualify. A NOT-long-candidate
            # (bearish/distress-short) archetype's discovered_catalysts are
            # eligible too, since for that archetype "catalyst" language is
            # not being cited as a bull case.
            if archetype.is_long_candidate is not False:
                real_catalysts = real_kill_factors
            else:
                real_bull_catalysts = archetype.discovered_catalysts if archetype.discovered_catalysts else (
                    [archetype.dominant_catalyst] if archetype.dominant_catalyst else []
                )
                real_catalysts = real_kill_factors or real_bull_catalysts
            has_real_catalyst = bool(real_catalysts)
            catalyst_label = " | ".join(real_catalysts) if real_catalysts else "UNAVAILABLE (Step 1 archetype found no real bearish catalyst/kill-factor signal)"
        else:
            # No Step 1 archetype supplied: the required catalyst gate cannot
            # be evaluated, so it is not passed. (Criterion 2's own signal used
            # to be reused here as a stand-in catalyst.)
            has_real_catalyst = False
            catalyst_label = "NOT EVALUATED (no Step 1 archetype supplied, so no real catalyst/kill-factor signal to check)"

        if has_real_peer_premium and has_real_catalyst:
            matching.append(f"Required gate PASSED — valuation vs. direct competitors: {peer_comparison_label}")
            matching.append(f"Required gate PASSED — concrete catalyst: {catalyst_label}")
        else:
            # Hard disqualifying malus (see docstring for why this shape,
            # not just additive points, and why -60 always suffices: the
            # three legs above sum to at most 100, so 100-60=40 stays safely
            # below the 60-pt qualifying bar regardless of how extreme the
            # standalone valuation was).
            score = max(score - 60.0, 0.0)
            if not has_real_peer_premium:
                failing.append(f"Required gate FAILED — valuation vs. direct competitors: {peer_comparison_label} (course requires a real, meaningfully higher multiple than the direct peer group, not an isolated multiple)")
            if not has_real_catalyst:
                failing.append(f"Required gate FAILED — concrete catalyst: {catalyst_label} (course requires an identifiable, real reason the bubble could pop / re-rate downward)")

        return CategoryMatchResult(
            category_id="VALUATION_BUBBLE",
            category_name="Valuation Bubble (Grossly Overvalued Multiples with Growth Deceleration)",
            direction="SHORT",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Quarterly earnings miss or guidance cut triggering massive multiple re-rating to historical mean",
            recommended_kill_factor="Re-acceleration of hyper-growth or irrational short squeeze momentum",
        )

    @staticmethod
    def _match_pair_trades_laggard(
        market: TickerMarketData,
        fin: FinancialStatementData,
        as_of_date: Optional[str] = None,
    ) -> CategoryMatchResult:
        """4. Pair Trades Laggard (Gross/Op Margins below peer median, ROIC < WACC, Market Share Loss).

        Fix-Design Phase 4, Item 7: two real fixes, both scoped to this exact
        function per the item spec.

        (1) REAL SECOND LEG (course-pdf-32.pdf S3-4). The previous version of
        this function scored only the SHORT candidate in isolation -- no real
        LONG leg was ever identified or required, even though the category's
        own course definition is a real PAIR trade (a short in the sector
        laggard, hedged/paired against a real long in a healthier same-sector
        peer). Criterion 5 below now runs a real correlation search via
        `_pair_trades_real_long_leg_search` (module-level function above),
        following Factor 18's established real correlation-search-at-scoring-
        time precedent (`_factor18_real_hedge_search` in
        src/workflows/micro/) exactly -- same real SECTOR_PEER_TICKERS peer
        universe, same real GLOBAL_SQLITE_CACHE.get_price_history cached
        lookup, same real pairs_engine.find_hedge_candidates /
        compute_price_correlation functions reused as-is (never modified --
        standing Rule 7). Per the spec's explicit instruction, when no real
        qualifying long leg is found the match FAILS OUTRIGHT: match_score is
        forced to 0.0 regardless of the fundamentals-based distress score
        from criteria 1-4, not merely reduced by a few points.

        (2) DEFAULT-SCORING BUG (standing Rule 6's known, already-flagged
        lead -- surfaced as a real test regression during Items 5-6's own
        work, see this method's neighbor `_match_wertzerstoerer`'s docstring
        review-fix note for the concrete regression it caused there).
        operating_margin_pct/roic_pct/wacc_pct/operating_income have no
        dedicated per-field "..._provenance" companion in this codebase yet
        (models.py) -- they are only covered by the coarser
        `fin.fundamentals_data_provenance` flag, which IS reliably set
        "UNAVAILABLE" by every real fetch path whenever a FinancialStatementData
        object was never actually populated (see src/dal/fundamentals_history.py
        and src/dal/data_fetcher.py). forward_pe is already Optional[float]=None
        when genuinely unfetched (TickerMarketData); peer_median_pe has its own
        dedicated peer_median_pe_provenance. Previously, an entirely-default,
        never-fetched profile scored a perfect 100 purely from its own pydantic
        defaults: wacc_pct's non-zero 8.0 default combined with roic_pct's 0.0
        default produced spread=-8.0, misread as "chronic negative ROIC-WACC
        spread" (criterion 2's top tier); forward_pe's `or 15.0` fallback and
        peer_median_pe's default and operating_income's 0.0 default combined to
        misread as "unjustified peer pricing + weak coverage" (criterion 3's
        top tier) -- 40+35+25=100 from zero real data. Criteria 1-3 below are
        now each gated on the real provenance of the fields they consume and
        award ZERO points (never fabricated points either way -- an honest
        degrade, mirroring `_match_wachstumswerte`'s identical
        revenue_growth_available pattern) when genuinely unavailable, so an
        unfetched default profile can no longer reach 100 from defaults alone.
        Criterion 4 (beneish_m_score/working_capital/total_debt) and the
        interest_expense fallback inside criterion 3 are NOT touched here --
        none of those fields are among this item's six named default-scoring-
        bug fields, and gating them is out of this item's scope.
        """
        matching: List[str] = []
        failing: List[str] = []
        score = 0.0

        op_margin = measured(fin, "operating_margin_pct")
        hist_margin = measured(fin, "historical_10y_operating_margin_median")
        op_delta = (op_margin - hist_margin) if (op_margin is not None and hist_margin is not None) else None
        spread = _spread(fin)

        # 1. Inferior Operating Margins vs Peers (40 pts)
        inferior = _any_true(None if op_margin is None else op_margin < 6.0, None if op_delta is None else op_delta < -4.0)
        if inferior is True:
            score += 40.0
            matching.append(f"Inferior operating margin: {_fmt(op_margin, '.1f', '%')} (Delta to median: {_fmt(op_delta, '.1f', '%')})")
        elif op_margin is not None and op_margin < 10.0:
            score += 25.0
            matching.append(f"Sub-par operating margin: {op_margin:.1f}%")
        elif inferior is None or op_margin is None:
            _not_evaluated(failing, "Operating margin vs own history", operating_margin_pct=op_margin, historical_10y_operating_margin_median=hist_margin)
        else:
            failing.append(f"Healthy operating margin: {op_margin:.1f}%")

        # 2. Chronic Negative ROIC-WACC Spread (35 pts) -- both measured.
        if spread is None:
            _not_evaluated(failing, "ROIC-WACC spread", roic_pct=measured(fin, "roic_pct"), wacc_pct=measured(fin, "wacc_pct"))
        elif spread <= -2.0:
            score += 35.0
            matching.append(f"Inferior capital efficiency: ROIC-WACC Spread {spread:.1f}%")
        elif spread < 0.0:
            score += 20.0
            matching.append(f"Mild negative spread: {spread:.1f}%")
        else:
            failing.append(f"Positive economic spread: {spread:.1f}%")

        # 3. Valuation Disconnect / Weak Coverage (25 pts). The peer median P/E
        # must be real; interest expense is never invented (it used to be 5% of
        # total debt when missing).
        fwd_pe = measured(market, "forward_pe")
        peer_pe = market.peer_median_pe if is_measured(getattr(market, "peer_median_pe_provenance", None)) else None
        disconnect = _any_true(
            None if (fwd_pe is None or peer_pe is None) else fwd_pe >= peer_pe,
            _coverage_below(fin, 2.5),
        )
        if disconnect is True:
            score += 25.0
            matching.append(f"Unjustified peer pricing (P/E {_fmt(fwd_pe, '.1f')} vs Peer {_fmt(peer_pe, '.1f')}) or weak coverage ({_coverage_label(fin)})")
        elif disconnect is None:
            _not_evaluated(failing, "Valuation disconnect / weak coverage", forward_pe=fwd_pe, peer_median_pe=peer_pe,
                           interest_coverage=_coverage_below(fin, 2.5))
        else:
            failing.append(f"P/E appropriately discounted against peers ({fwd_pe:.1f} vs {peer_pe:.1f}), coverage {_coverage_label(fin)}")

        # 4. Solvency / Fraud Precedence: an acute solvency wall or accounting
        # fraud belongs to Betting on Zero. Fires only on measurements.
        beneish = measured(fin, "beneish_m_score")
        op_inc, wc, debt = measured(fin, "operating_income"), measured(fin, "working_capital"), measured(fin, "total_debt")
        precedence = _any_true(
            None if beneish is None else beneish > BENEISH_MANIPULATION_THRESHOLD,
            None if (op_inc is None or wc is None or debt is None) else (op_inc < 0 and wc < 0 and debt > 0),
        )
        if precedence is True:
            score = max(score - 30.0, 0.0)
            failing.append("Insolvency distress / fraud red flag — Betting on Zero has higher archetype precedence")

        # 5. REQUIRED real second (LONG) leg (fix #1 above). FAILS THE MATCH
        # OUTRIGHT (score forced to 0.0) when no real qualifying long leg is
        # found -- this is a hard, disqualifying gate on the classification
        # result itself, not a decorative note (per the spec's explicit
        # instruction).
        effective_as_of = as_of_date or datetime.now().strftime("%Y-%m-%d")
        long_leg_ticker, long_leg_corr, long_leg_note = _pair_trades_real_long_leg_search(
            market.ticker, market.sector, effective_as_of
        )
        if long_leg_ticker is None:
            failing.append(
                f"REQUIRED gate FAILED — no real second (LONG) leg identified; this SHORT-only "
                f"candidate does not qualify as a genuine pair trade: {long_leg_note}"
            )
            score = 0.0
            paired_long_ticker = None
            paired_long_ticker_correlation = None
            paired_long_ticker_provenance = (
                "NO_SEARCH_UNIVERSE" if "search could not be attempted" in long_leg_note else "ZERO_QUALIFYING"
            )
        else:
            matching.append(f"REQUIRED gate PASSED — real second (LONG) leg identified: {long_leg_note}")
            paired_long_ticker = long_leg_ticker
            paired_long_ticker_correlation = long_leg_corr
            paired_long_ticker_provenance = "REAL"

        return CategoryMatchResult(
            category_id="PAIR_TRADES_LAGGARD",
            category_name="Pair Trades (Sector Structural Laggard vs Industry Leaders)",
            direction="SHORT",
            match_score=min(score, 100.0),
            matching_criteria=matching,
            failing_criteria=failing,
            recommended_catalyst="Industry price war and product margin compression where dominant peer gains share",
            recommended_kill_factor="Transformational M&A acquisition or aggressive cost-cutting restructuring program",
            paired_long_ticker=paired_long_ticker,
            paired_long_ticker_correlation=paired_long_ticker_correlation,
            paired_long_ticker_provenance=paired_long_ticker_provenance,
        )

