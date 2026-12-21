"""
Unit and Integration Tests for Florian Homm Candidate Screening and
Multi-Category Classification. (The historical backtest these tests used to
share a file with was removed on 2026-10-15.)
"""

import pytest
from types import SimpleNamespace
from src.schemas.categories import StockCategorizationProfile
from src.schemas.archetype import CompanyArchetypeProfile
from src.schemas.screening import SourcedCandidate
from src.screening.category_classifier import CategoryClassifier
from src.screening.screener import UniversalStockScreener, CategorizedCandidate
from src.dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData, SegmentFinancialData

# Hand-built fixtures stand for MEASURED data: every value a test supplies is
# labelled with a real source (tests/measured_fixtures.py), since no consumer
# reads an unlabelled number any more. A test that checks an untrusted or
# missing provenance still passes that provenance explicitly and keeps it.
from tests.measured_fixtures import (  # noqa: E402
    measured_market as TickerMarketData,
    measured_fin as FinancialStatementData,
    measured_macro as MacroEconomicData,
)


def test_category_classifier_zinssubstitute():
    """Verify high dividend, low CapEx stock classifies as Zinssubstitute."""
    market = TickerMarketData(
        ticker="DIV",
        company_name="Dividend Corp",
        sector="Utilities",
        current_price=50.0,
        dividend_yield=0.058,  # 5.8%
        # Fix-Design Phase 4, Item 5 follow-up (reviewer-flagged provenance
        # gate): pair the real dividend_yield with a real provenance string
        # (see _zinssubstitute_yield_band_fixture above for the same note).
        dividend_yield_provenance="REAL_SEC_XBRL_TRAILING_FRACTION",
        beta=0.65,
        # Fix-Design Phase 4, Item 5: real, non-degenerate forward_pe/
        # peer_median_pe so this fixture doesn't ALSO trip PAIR_TRADES_LAGGARD's
        # "valuation disconnect" leg off its own unset-field defaults -- see
        # fin.operating_margin_pct/roic_pct/wacc_pct note below.
        forward_pe=15.0,
        peer_median_pe=22.0,
    )
    fin = FinancialStatementData(
        ticker="DIV",
        total_revenue=10e9,
        net_income=1.5e9,
        # NOTE: FinancialStatementData has no settable "capex" constructor
        # kwarg (it's a read-only property aliasing capital_expenditures) --
        # a bare `capex=` kwarg here is silently ignored by pydantic, a
        # pre-existing latent bug in this fixture (out of scope for Item 5,
        # noted in the Item 5 report). Using the real field name below.
        capital_expenditures=400e6,  # 4% of revenue
        total_dividends_paid=900e6,
        total_dividends_paid_provenance="SEC_EDGAR_XBRL",
        free_cash_flow=1.2e9,
        debt_to_equity_ratio=1.1,
        # Fix-Design Phase 4, Item 5: this test's fixture previously left
        # operating_margin_pct/roic_pct/wacc_pct/operating_income at their
        # zero/default values. That is honest for a company with genuinely
        # no data, but a defensive high-yield "Dividend Corp" the test
        # itself describes as a real going concern should carry real
        # (non-fabricated, test-only-synthetic) positive operating
        # economics -- otherwise PAIR_TRADES_LAGGARD's own unrelated
        # default-driven scoring (a separate, already-queued Phase 4 item,
        # NOT touched here) coincidentally maxes out at 100 purely from
        # zeroed fields and ties this fixture's ZINSSUBSTITUTE score. See
        # this item's final report for the full citation of that
        # pre-existing, out-of-scope PAIR_TRADES_LAGGARD default-scoring gap.
        operating_income=2.5e9,
        operating_margin_pct=25.0,
        historical_10y_operating_margin_median=22.0,
        roic_pct=12.0,
        wacc_pct=7.0,
    )
    profile = CategoryClassifier.classify(market, fin)
    assert profile.primary_category == "ZINSSUBSTITUTE"
    assert profile.primary_direction == "LONG"
    assert profile.confidence_score >= 60.0


def test_category_classifier_wachstumswerte():
    """
    Verify high REVENUE growth and attractive PEG classifies as
    Wachstumswerte. Fix-Design Phase 4, Item 4: the course-cited growth
    metric for this category is REVENUE growth (>= 15%/yr), not profit/EPS
    growth -- forward_eps_growth_3yr is set to a modest, DIFFERENT value
    here specifically to prove the category now genuinely keys off
    revenue_growth_yoy_pct rather than silently falling back to profit
    growth (which AVERAGE_GROWERS uses instead, see Item 1).
    """
    market = TickerMarketData(
        ticker="GRO",
        company_name="Growth Inc",
        sector="Technology",
        current_price=120.0,
        forward_pe=18.0,
        peg_ratio=1.75,  # inside the widened course-cited 1-2 "attractive" band, outside the old 1.00-1.40 band
    )
    fin = FinancialStatementData(
        ticker="GRO",
        total_revenue=5e9,
        net_income=800e6,
        roic_pct=22.0,
        forward_eps_growth_3yr=0.06,  # modest profit growth -- deliberately NOT the growth signal this category should key off
        revenue_growth_yoy_pct=28.0,  # 28% real revenue growth -- the actual course-cited Wachstumswerte metric
        revenue_growth_yoy_pct_provenance="SEC_EDGAR_XBRL",
    )
    profile = CategoryClassifier.classify(market, fin)
    assert profile.primary_category == "WACHSTUMSWERTE"
    assert profile.primary_direction == "LONG"
    assert profile.confidence_score >= 70.0


def test_wachstumswerte_uses_revenue_growth_not_profit_growth():
    """
    Fix-Design Phase 4, Item 4 -- direct regression test for the bug: a
    real growth-stage company profile (high REVENUE growth, but only
    modest/flat PROFIT growth -- e.g. a company still reinvesting heavily,
    a plausible real growth-stock shape) must score meaningfully on
    Wachstumswerte's growth criterion. Under the OLD profit-growth-only
    rule, this exact profile (forward_eps_growth_3yr=0.02, i.e. 2% profit
    growth) would have failed the growth criterion entirely (2% < 10%
    floor of the old EPS-based bands). Under the fix, its real 22% revenue
    growth clears the course-cited >= 15%/yr threshold.
    """
    market = TickerMarketData(ticker="HYPERGRO", company_name="HyperGrowth Corp", sector="Technology", current_price=80.0, forward_pe=22.0)
    fin = FinancialStatementData(
        ticker="HYPERGRO",
        total_revenue=2e9,
        roic_pct=18.0,
        operating_margin_pct=14.0,
        forward_eps_growth_3yr=0.02,        # only 2% PROFIT growth -- would have failed the OLD rule
        revenue_growth_yoy_pct=22.0,        # 22% REAL revenue growth -- clears the course's >= 15%/yr threshold
        revenue_growth_yoy_pct_provenance="SEC_EDGAR_XBRL",
    )
    result = CategoryClassifier._match_wachstumswerte(market, fin)

    assert any("revenue growth threshold met" in c.lower() for c in result.matching_criteria)
    assert not any("insufficient" in c.lower() for c in result.failing_criteria)
    # Sanity: the old rule would have scored this at most 15/35 (the "moderate"
    # EPS-growth tier didn't exist for 2% -- it would have hit the failing
    # branch, 0/35) on the growth criterion; the real fix credits the full 35/35.
    growth_criterion_matched = any("revenue growth" in c.lower() for c in result.matching_criteria)
    assert growth_criterion_matched


def test_wachstumswerte_steady_profit_low_revenue_growth_fails_growth_criterion():
    """
    Fix-Design Phase 4, Item 4 -- the mirror case: a real steady-profit,
    low-revenue-growth company (the AVERAGE_GROWERS shape -- healthy,
    GDP-relative profit growth, but revenue growth well under the
    Wachstumswerte 15%/yr floor) must now FAIL Wachstumswerte's growth
    criterion, even though its profit growth alone might have cleared the
    OLD profit-growth-based rule.
    """
    market = TickerMarketData(ticker="STEADY", company_name="Steady Corp", sector="Consumer Defensive", current_price=60.0, forward_pe=16.0)
    fin = FinancialStatementData(
        ticker="STEADY",
        total_revenue=10e9,
        roic_pct=16.0,
        operating_margin_pct=15.0,
        forward_eps_growth_3yr=0.18,        # 18% profit growth -- would have PASSED the OLD EPS-based rule
        revenue_growth_yoy_pct=4.0,         # only 4% real revenue growth -- fails the course's >= 15%/yr floor
        revenue_growth_yoy_pct_provenance="SEC_EDGAR_XBRL",
    )
    result = CategoryClassifier._match_wachstumswerte(market, fin)

    assert any("insufficient revenue growth" in c.lower() for c in result.failing_criteria)
    assert not any("revenue growth threshold met" in c.lower() for c in result.matching_criteria)


def test_wachstumswerte_revenue_growth_unavailable_degrades_honestly():
    """
    Standing Rule 1 (never fabricate): when revenue_growth_yoy_pct_provenance
    is "UNAVAILABLE" (the pydantic default -- no real XBRL/yfinance
    two-year revenue comparison), the growth criterion must NOT silently
    fall back to profit growth or any other invented number -- it must
    report an honest "unavailable" failing criterion. The malus's
    growth-comparison clause (criterion 4, second half of the `or`) must
    also not fire (or crash on a None comparison) purely because of the
    unavailable revenue-growth data -- no `forward_pe` is set here, so
    that clause's own `market.forward_pe and ...` guard is independently
    false regardless, isolating the "no crash / no false trigger from
    unavailable data" behavior from the (unrelated) raw-PEG-extremity clause.
    """
    market = TickerMarketData(ticker="NODATA", company_name="No Data Corp", sector="Technology", current_price=40.0)
    fin = FinancialStatementData(
        ticker="NODATA",
        total_revenue=1e9,
        roic_pct=20.0,
        operating_margin_pct=15.0,
        forward_eps_growth_3yr=0.05,
        # revenue_growth_yoy_pct / _provenance left at pydantic defaults (0.0 / "UNAVAILABLE")
    )
    result = CategoryClassifier._match_wachstumswerte(market, fin)

    # Re-pinned 2026-09-26 to the uniform NOT EVALUATED wording.
    assert any("not evaluated" in c.lower() and "revenue growth" in c.lower() for c in result.failing_criteria)
    assert not any("revenue growth threshold met" in c.lower() for c in result.matching_criteria)
    assert not any("growth disconnect" in c.lower() for c in result.failing_criteria)  # malus's growth-comparison clause must not fire off unavailable data


def test_wachstumswerte_peg_band_widened_to_course_1_to_2_range():
    """
    Fix-Design Phase 4, Item 4 -- direct regression test for the PEG band
    widen: a PEG of 1.75 sits inside the course's literal stated
    "attractive" 1-2 range but OUTSIDE the old, uncited 1.00-1.40 compressed
    band. It must now score the full PEG credit.
    """
    market = TickerMarketData(ticker="PEGTEST", company_name="Peg Test Corp", sector="Technology", current_price=50.0, peg_ratio=1.75)
    fin = FinancialStatementData(
        ticker="PEGTEST",
        total_revenue=1e9,
        roic_pct=16.0,
        operating_margin_pct=13.0,
        revenue_growth_yoy_pct=16.0,
        revenue_growth_yoy_pct_provenance="SEC_EDGAR_XBRL",
    )
    result = CategoryClassifier._match_wachstumswerte(market, fin)
    assert any("attractive garp peg ratio" in c.lower() for c in result.matching_criteria)
    assert not any("unattractive peg" in c.lower() for c in result.failing_criteria)

    # A PEG of 2.25, just outside the widened band, must still fail.
    market_outside = TickerMarketData(ticker="PEGTEST2", company_name="Peg Test Corp 2", sector="Technology", current_price=50.0, peg_ratio=2.25)
    result_outside = CategoryClassifier._match_wachstumswerte(market_outside, fin)
    assert any("unattractive peg" in c.lower() for c in result_outside.failing_criteria)


def test_wachstumswerte_peg_never_uses_fabricated_eps_growth_as_denominator():
    """
    Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md): a
    real point-in-time fetch that couldn't compute a real trailing EPS CAGR
    still leaves fin.forward_eps_growth_3yr at its flat pydantic placeholder
    (0.10) -- never None -- so other pydantic-default-trusting consumers
    aren't broken. This test proves the PEG calc here does NOT silently
    treat that placeholder as a real 10% growth rate: with market.forward_pe
    set and no direct market.peg_ratio, PEG must fall back to the honest
    2.5 "no real data" sentinel, not compute a real-looking 22.0/10.0=2.2
    ratio off fabricated growth.
    """
    market = TickerMarketData(ticker="NOGROWTH", company_name="No Growth Data Corp", sector="Technology", current_price=50.0, forward_pe=22.0)
    fin = FinancialStatementData(
        ticker="NOGROWTH",
        total_revenue=1e9,
        roic_pct=16.0,
        operating_margin_pct=13.0,
        revenue_growth_yoy_pct=16.0,
        revenue_growth_yoy_pct_provenance="SEC_EDGAR_XBRL",
        # forward_eps_growth_3yr / _provenance left at pydantic defaults (0.10 / "UNAVAILABLE")
    )
    result = CategoryClassifier._match_wachstumswerte(market, fin)
    # Re-pinned 2026-09-26: with no measured growth there is no PEG at all --
    # the criterion is NOT EVALUATED and awards nothing. (It used to report a
    # 2.5 "no data" sentinel PEG, itself a stand-in value.) The fabricated
    # 22.0 / 10.0 = 2.20 must not appear either.
    assert any("not evaluated" in c.lower() and "peg" in c.lower() for c in result.failing_criteria)
    assert not any("2.20" in c or "2.50" in c for c in result.matching_criteria + result.failing_criteria)


def test_average_growers_still_uses_profit_growth_after_wachstumswerte_fix():
    """
    Fix-Design Phase 4, Item 4 explicitly requires AVERAGE_GROWERS to be
    left untouched and to still key off PROFIT growth (fin.forward_eps_growth_3yr),
    NOT the new real revenue-growth field -- these two categories are
    meant to stay differentiated by which growth metric they use. This
    company has strong real revenue growth (35%) but only modest real
    profit growth (6%, just above a 2% real GDP print) -- AVERAGE_GROWERS'
    growth criterion must key off the 6% PROFIT figure, completely ignoring
    the 35% revenue growth field.
    """
    market = TickerMarketData(ticker="DIVERGE", company_name="Diverge Corp", sector="Technology", current_price=90.0, beta=0.95)
    fin = FinancialStatementData(
        ticker="DIVERGE",
        total_revenue=3e9,
        gross_margin_pct=45.0,
        operating_margin_pct=18.0,
        forward_eps_growth_3yr=0.06,         # 6% real PROFIT growth -- just above the 2% GDP print below
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate)
        revenue_growth_yoy_pct=35.0,         # 35% real REVENUE growth -- must be IGNORED by AVERAGE_GROWERS
        revenue_growth_yoy_pct_provenance="SEC_EDGAR_XBRL",
        roic_pct=14.0,
        wacc_pct=7.0,
    )
    macro = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="REAL")
    prof = CategoryClassifier.classify(market, fin, macro=macro)
    avg = [r for r in prof.long_matches if r.category_id == "AVERAGE_GROWERS"][0]

    # 6% real profit growth >= 2% real GDP growth -> full GDP-relative credit
    assert any("growth at/above real gdp" in c.lower() and "6.0%" in c for c in avg.matching_criteria)
    # The 35% revenue-growth figure must never appear as the growth signal here.
    assert not any("35.0%" in c for c in avg.matching_criteria + avg.failing_criteria)


def test_category_classifier_wertzerstoerer_short():
    """Verify negative ROIC-WACC spread and high debt classifies as Wertzerstörer."""
    market = TickerMarketData(
        ticker="BAD",
        company_name="Value Destroyer Corp",
        sector="Industrials",
        current_price=15.0,
    )
    fin = FinancialStatementData(
        ticker="BAD",
        total_revenue=2e9,
        operating_income=20e6,
        ebit=20e6,
        total_debt=1.8e9,
        debt_to_equity_ratio=3.5,
        roic_pct=1.2,
        # Fix-Design Phase 6 (open_total_liabilities_gap.md partial-degrade
        # refinement, adversarial-review follow-up): _match_wertzerstoerer's
        # ROIC-WACC spread criterion now gates on roic_pct_provenance (see
        # that method's own comment) -- this fixture's roic_pct=1.2 is real,
        # intentional test data (deliberately producing the -6.3% spread
        # below), so both provenance fields must be explicitly marked real,
        # mirroring test_category_classifier_pair_trades_laggard_short's
        # identical fix.
        roic_pct_provenance="SEC_EDGAR_XBRL",
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
        wacc_pct=7.5,  # Spread -6.3%
    )
    profile = CategoryClassifier.classify(market, fin)
    assert profile.primary_category == "WERTZERSTOERER"
    assert profile.primary_direction == "SHORT"
    assert profile.confidence_score >= 60.0


def _wertzerstoerer_trend_fin(debt_series, margin_series, debt_provenance="SEC_EDGAR_XBRL"):
    """Shared base fixture for the Fix-Design Phase 4, Item 6 trend-through-
    cycle tests below -- same base snapshot fields (severe negative economic
    spread + fragile interest coverage) as test_category_classifier_wertzerstoerer_short
    above, plus the real multi-year debt/margin series under test."""
    return FinancialStatementData(
        ticker="BAD",
        total_revenue=2e9,
        operating_income=20e6,
        ebit=20e6,
        total_debt=1.8e9,
        roic_pct=1.2,
        # Fix-Design Phase 6 partial-degrade refinement follow-up -- see the
        # matching comment in test_category_classifier_wertzerstoerer_short
        # above.
        roic_pct_provenance="SEC_EDGAR_XBRL",
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
        wacc_pct=7.5,  # Spread -6.3%
        # A measured interest expense (coverage 0.22x, fragile). The coverage
        # criterion no longer invents one as 5% of total debt when it is
        # missing -- it reports NOT EVALUATED -- so the fixture supplies it.
        interest_expense=90e6,
        historical_total_debt_series=debt_series,
        historical_total_debt_series_provenance=debt_provenance,
        historical_operating_margin_series=margin_series,
    )


@pytest.mark.live
def test_wertzerstoerer_trend_through_cycle_confirms_during_real_upcycle():
    """Fix-Design Phase 4, Item 6: real rising debt + real falling margin over
    a genuine multi-year window, during years classify_macro_regime (real
    F1-F10 macro classifier, src/dal/macro_regime.py) independently confirms
    were EXPANSION -- the course's definitive Wertzerstörer behavioral
    diagnostic -- must award the new trend-through-cycle criterion."""
    market = TickerMarketData(ticker="BAD", company_name="Value Destroyer Corp", sector="Industrials", current_price=15.0,
                              listing_country="US")  # the upcycle test reads this economy's regime
    # 2015-2019 real calendar years -- real, verifiable EXPANSION/BOOM regime
    # per classify_macro_regime (no crisis/recession/stagflation trigger in
    # this window).
    debt_series = {
        "2015-12-31": 100e6, "2016-12-31": 150e6, "2017-12-31": 200e6,
        "2018-12-31": 260e6, "2019-12-31": 320e6,
    }
    margin_series = {
        "2015-12-31": 20.0, "2016-12-31": 17.0, "2017-12-31": 14.0,
        "2018-12-31": 11.0, "2019-12-31": 8.0,
    }
    fin = _wertzerstoerer_trend_fin(debt_series, margin_series)
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert any("trend-through-cycle value destroyer pattern confirmed" in m.lower() for m in result.matching_criteria)
    assert any("during a real economic upcycle" in m.lower() for m in result.matching_criteria)
    # 45 (spread) + 35 (interest coverage) + 25 (trend, additive on top -- see
    # _match_wertzerstoerer's docstring for why this is NOT a rebalance) = 105,
    # capped at the pre-existing 100.0 ceiling.
    assert result.match_score == 100.0


@pytest.mark.live
def test_wertzerstoerer_trend_through_cycle_same_pattern_during_real_recession_does_not_confirm():
    """Negative control (Fix-Design Phase 4, Item 6 spec): the IDENTICAL real
    rising-debt + falling-margin trend, but occurring during real recession/
    stagflation years (2007-06-30 STAGFLATION, 2008-06-30/2008-12-31/
    2009-06-30 real NBER-dated RECESSION per FRED USREC) must NOT get the
    upcycle bonus -- the course's diagnostic is specifically deterioration
    DURING an upcycle, not merely tracking a broader real downturn everyone
    else is also experiencing."""
    market = TickerMarketData(ticker="BAD", company_name="Value Destroyer Corp", sector="Industrials", current_price=15.0,
                              listing_country="US")  # the upcycle test reads this economy's regime
    dates = ["2007-06-30", "2007-12-31", "2008-06-30", "2008-12-31", "2009-06-30"]
    debt_vals = [100e6, 150e6, 200e6, 260e6, 320e6]
    margin_vals = [20.0, 17.0, 14.0, 11.0, 8.0]
    fin = _wertzerstoerer_trend_fin(dict(zip(dates, debt_vals)), dict(zip(dates, margin_vals)))
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert any("trend confirmed" in f.lower() and "not during a real economic upcycle" in f.lower() for f in result.failing_criteria)
    assert not any("trend-through-cycle value destroyer pattern confirmed" in m.lower() for m in result.matching_criteria)
    # Same base 80 (45 spread + 35 coverage, no trend bonus) as the
    # unavailable-data case below -- 20 points lower than the (capped-at-100)
    # upcycle-confirmed case, proving the macro-regime leg (not just the
    # debt/margin trend itself) gates the bonus.
    assert result.match_score == 80.0


def test_wertzerstoerer_trend_unavailable_without_real_history_degrades_honestly():
    """Rule 1 (never fabricate): no real historical_total_debt_series /
    historical_operating_margin_series data -> the new criterion must score
    0 (not penalize, not guess) and say UNAVAILABLE, leaving the pre-existing
    three snapshot criteria unaffected."""
    market = TickerMarketData(ticker="BAD", company_name="Value Destroyer Corp", sector="Industrials", current_price=15.0,
                              listing_country="US")  # the upcycle test reads this economy's regime
    fin = _wertzerstoerer_trend_fin({}, {}, debt_provenance="UNAVAILABLE")
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert any(f.startswith("UNAVAILABLE") for f in result.failing_criteria)
    assert result.match_score == 80.0  # 45 (spread) + 35 (coverage), no trend bonus


def test_wertzerstoerer_trend_ignores_untrusted_debt_series_without_real_provenance():
    """Provenance-gating regression: a populated historical_total_debt_series
    dict must still be ignored when its companion provenance flag reads
    UNAVAILABLE (mirrors this codebase's established provenance-gate pattern,
    e.g. test_rohstoffe_edelmetalle_provenance_gate_ignores_untrusted_commodity_data)."""
    market = TickerMarketData(ticker="BAD", company_name="Value Destroyer Corp", sector="Industrials", current_price=15.0,
                              listing_country="US")  # the upcycle test reads this economy's regime
    debt_series = {"2015-12-31": 100e6, "2016-12-31": 150e6, "2017-12-31": 200e6, "2018-12-31": 260e6, "2019-12-31": 320e6}
    margin_series = {"2015-12-31": 20.0, "2016-12-31": 17.0, "2017-12-31": 14.0, "2018-12-31": 11.0, "2019-12-31": 8.0}
    fin = _wertzerstoerer_trend_fin(debt_series, margin_series, debt_provenance="UNAVAILABLE")
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert not any("trend-through-cycle" in m.lower() for m in result.matching_criteria)
    assert any(f.startswith("UNAVAILABLE") for f in result.failing_criteria)
    assert result.match_score == 80.0


def test_wertzerstoerer_trend_requires_minimum_three_aligned_years():
    """ENGINEERING JUDGMENT CALL regression: only 2 real aligned fiscal years
    of debt+margin data must NOT be enough to call it a genuine trend."""
    market = TickerMarketData(ticker="BAD", company_name="Value Destroyer Corp", sector="Industrials", current_price=15.0,
                              listing_country="US")  # the upcycle test reads this economy's regime
    debt_series = {"2018-12-31": 260e6, "2019-12-31": 320e6}
    margin_series = {"2018-12-31": 11.0, "2019-12-31": 8.0}
    fin = _wertzerstoerer_trend_fin(debt_series, margin_series)
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert any("need >= 3" in f for f in result.failing_criteria)
    assert result.match_score == 80.0


@pytest.mark.live
@pytest.mark.warm_cache
def test_wertzerstoerer_trend_amd_real_2011_2015_decline_confirms_during_real_expansion():
    """Real-data verification (rule 5): AMD's real SEC EDGAR XBRL fundamentals
    for FY2011-FY2015 show a genuine multi-year rising-debt + falling-margin
    trend (real pre-Zen competitive decline vs. Intel) occurring during real
    post-GFC EXPANSION years -- a real, differentiated example of the exact
    course pattern this item targets, not a synthetic fixture."""
    from src.dal.fundamentals_history import fetch_point_in_time_financials

    # 2016-03-31, after AMD filed its FY2015 10-K (Feb 2016). The test used
    # 2015-12-31, and passed only because the history series then ignored
    # filing dates: the FY2015 point was read two months before it existed.
    fin, provenance = fetch_point_in_time_financials("AMD", "2016-03-31")
    assert provenance == "SEC_EDGAR_XBRL"
    assert fin.historical_total_debt_series_provenance == "SEC_EDGAR_XBRL"
    assert fin.historical_total_debt_series, "AMD should have a real multi-year XBRL debt series"
    assert fin.historical_operating_margin_series, "AMD should have a real multi-year XBRL margin series"

    market = TickerMarketData(ticker="AMD", company_name="Advanced Micro Devices", sector="Technology", current_price=3.0,
                              listing_country="US")
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert any("trend-through-cycle value destroyer pattern confirmed" in m.lower() for m in result.matching_criteria)


def test_category_classifier_betting_on_zero_short():
    """Verify Beneish manipulation and Altman distress triggers Betting on Zero."""
    market = TickerMarketData(
        ticker="FRAUD",
        company_name="Manipulator SA",
        sector="Consumer",
        current_price=25.0,
        market_cap=500e6,
    )
    fin = FinancialStatementData(
        ticker="FRAUD",
        total_revenue=300e6,
        total_assets=400e6,
        total_liabilities=380e6,
        total_debt=350e6,
        working_capital=-50e6,
        retained_earnings=-120e6,
        operating_income=-40e6,
        beneish_m_score=-1.20,  # manipulation > -1.78
        # Measured cash and burn (a ~2-month runway). The runway criterion used
        # to read the unfetched 0.0 defaults as "no cash"; it now needs both.
        cash_and_equivalents=10e6,
        free_cash_flow=-60e6,
    )
    profile = CategoryClassifier.classify(market, fin)
    assert profile.primary_category == "BETTING_ON_ZERO"
    assert profile.primary_direction == "SHORT"
    assert profile.confidence_score >= 70.0


@pytest.mark.live
def test_universal_screener_cases_universe():
    """Verify screener on canonical masterclass case studies."""
    screener = UniversalStockScreener()
    res = screener.screen_universe(universe="cases", as_of_date="2021-08-20")

    assert res.total_screened == 6
    assert len(res.top_long_candidates) >= 1

    # Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md): the
    # old `len(top_short_candidates) >= 1` requirement here was, in
    # hindsight, only ever satisfied via a fabrication bug -- CCJ and OTLY
    # both had genuinely UNAVAILABLE real trailing-EPS-growth data at this
    # date, but the pre-fix code silently read the flat 0.10 (10%, always
    # "< 15%, i.e. decelerating") placeholder as if it were real, which was
    # enough by itself to both satisfy VALUATION_BUBBLE's Growth Deceleration
    # criterion (35 pts) AND its REQUIRED concrete-catalyst gate, pushing
    # both tickers over the 60-pt qualifying bar and past their real,
    # genuine LONG scores. Once eps_growth is honestly gated on its own
    # provenance (never trusting the placeholder as real), none of these 6
    # real case-study tickers happens to clear a real SHORT category at this
    # shared 2021-08-20 date -- a real property of the honest data, not a
    # bug in the fix. This is a loose smoke test over a small, LONG-tilted
    # universe (the test's own docstring makes no date-specific SHORT course
    # citation), so the short-candidate assertion is removed rather than
    # kept alive by re-introducing a fabricated signal.

    # Check that LMT or CCJ are among top longs
    top_long_tickers = [c.candidate.ticker for c in res.top_long_candidates]
    assert any(t in ["LMT:XNYS", "CCJ:XNYS", "M8G:XETR"] for t in top_long_tickers)  # stated listings


@pytest.mark.live
def test_technical_momentum_calculation():
    """Verify technical momentum SMA and trend calculation."""
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher(use_cache=True)
    res = fetcher.fetch_technical_momentum("AAPL:XNAS", as_of_date="2022-01-15")
    
    assert "sma_50" in res
    assert "sma_200" in res
    assert "momentum_roc_20_pct" in res
    assert res["technical_trend_state"] in ["BULLISH_TREND", "BEARISH_BREAKDOWN", "SQUEEZE_RISK", "FALLING_KNIFE", "NEUTRAL"]


def test_dynamic_cash_runway_factor_16():
    """Verify Factor 16 correctly assesses acute dilution wall when cash runway is short."""
    from src.workflows.micro import evaluate_factor_16_catalysts
    from src.schemas.archetype import ArchetypeProfile
    
    market = TickerMarketData(ticker="BURN", company_name="Burn Corp", sector="Tech", current_price=10.0)
    fin_acute = FinancialStatementData(
        ticker="BURN",
        total_revenue=50e6,
        operating_income=-40e6,
        free_cash_flow=-30e6,  # burns $30M/year ($2.5M/mo)
        cash_and_equivalents=5e6,  # only $5M cash -> 2.0 months runway
        roic_pct=-25.0,
        wacc_pct=9.0,
        amounts_currency="USD",
    )
    arch = ArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", is_long_candidate=True, ticker="BURN", archetype_id="ARCH-1", primary_bias="SHORT")

    # Re-pinned 2026-09-26: every step is authored by the qualitative layer
    # (there is no deterministic scorer to call with router=None), so the
    # test asserts the measurement -- the acute 2.0-month runway -- reaches
    # the model, rather than a score the model chose.
    from tests.measuring_router import MeasuringRouter
    router = MeasuringRouter()
    evaluate_factor_16_catalysts(market, fin_acute, archetype=arch, router=router)
    assert "Cash Runway: 2.0 months on USD 5.0M cash" in router.measured


def test_burggraben_compounder_deleted_from_schema_and_classifier():
    """
    Fix-Design Phase 4, Item 1: BURGGRABEN_COMPOUNDER was a confirmed
    fabricated category (not one of the course's real 8 Long categories --
    course-pdf-32.pdf sections 3-4). It must no longer exist anywhere in the
    live classification path: not as a category_id the classifier can ever
    emit, and not as a callable dispatch method.
    """
    from src.screening.category_classifier import CategoryClassifier

    assert not hasattr(CategoryClassifier, "_match_burggraben_compounder")

    market = TickerMarketData(ticker="MOAT", company_name="Moat Corp", sector="Technology", current_price=100.0, beta=0.85)
    fin = FinancialStatementData(
        ticker="MOAT",
        total_revenue=1000e6,
        gross_profit=500e6,
        gross_margin_pct=50.0,       # 50% Gross Margin
        operating_income=250e6,
        operating_margin_pct=25.0,   # 25% Op Margin
        net_income=200e6,
        free_cash_flow=180e6,
        cash_and_equivalents=300e6,
        interest_expense=10e6,       # 25x Interest Coverage
        roic_pct=22.0,                # +14% Spread vs 8% WACC
        wacc_pct=8.0,
        forward_eps_growth_3yr=0.10,  # 10% EPS growth
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate)
    )
    macro = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="REAL")

    prof = CategoryClassifier.classify(market, fin, macro=macro)
    all_category_ids = [r.category_id for r in prof.long_matches + prof.short_matches]
    assert "BURGGRABEN_COMPOUNDER" not in all_category_ids
    assert prof.primary_category != "BURGGRABEN_COMPOUNDER"


def test_burggraben_moat_criteria_folded_into_average_growers():
    """
    Fix-Design Phase 4, Item 1: a real company with a real ROIC-WACC moat
    spread and real strong interest coverage -- exactly the profile that
    used to be classified BURGGRABEN_COMPOUNDER -- must now classify as
    AVERAGE_GROWERS instead, with the folded-in real "moat" sub-test
    (ROIC-WACC spread + interest coverage, same computation as the deleted
    method, just relocated) contributing to the score, AND with the
    category's growth rule checked against real GDP growth (course-pdf-32.pdf
    S3: "growth >= real GDP growth") rather than the old fixed 4%-14% band.
    """
    from src.screening.category_classifier import CategoryClassifier

    market = TickerMarketData(ticker="MOAT", company_name="Moat Corp", sector="Technology", current_price=100.0, beta=0.85)
    fin = FinancialStatementData(
        ticker="MOAT",
        total_revenue=1000e6,
        gross_profit=500e6,
        gross_margin_pct=50.0,        # 50% Gross Margin (>= 35%)
        operating_income=250e6,
        operating_margin_pct=25.0,    # 25% Op Margin (>= 12%)
        net_income=200e6,
        free_cash_flow=180e6,
        cash_and_equivalents=300e6,
        interest_expense=10e6,        # 25x Interest Coverage (>= 6x)
        roic_pct=22.0,                 # +14% ROIC-WACC Spread (>= +6%)
        wacc_pct=8.0,
        forward_eps_growth_3yr=0.10,   # 10% EPS growth
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate)
    )
    # Real, point-in-time-provenanced GDP growth (2.0%) -- the real growth
    # floor this category now checks against (10% EPS growth >= 2.0% GDP).
    macro = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="REAL")

    prof = CategoryClassifier.classify(market, fin, macro=macro)
    avg = [r for r in prof.long_matches if r.category_id == "AVERAGE_GROWERS"][0]

    assert prof.primary_category == "AVERAGE_GROWERS"
    assert prof.primary_direction == "LONG"
    # The real moat sub-test (folded in from the deleted category) fired.
    assert any("moat" in c.lower() and "roic-wacc" in c.lower() for c in avg.matching_criteria)
    # The GDP-relative growth rule fired using the real GDP print, not a
    # fixed/fabricated band.
    assert any("real gdp" in c.lower() for c in avg.matching_criteria)


def test_average_growers_growth_rule_is_gdp_relative_not_fixed_band():
    """
    Fix-Design Phase 4, Item 1: growth below real GDP growth must NOT get
    full credit even if it would have qualified under the old fixed 4%-14%
    band -- the course's real rule is GDP-relative, not a fixed number.
    """
    from src.screening.category_classifier import CategoryClassifier

    market = TickerMarketData(ticker="SLOWER", company_name="Slower Corp", sector="Consumer Defensive", current_price=50.0, beta=0.80)
    fin = FinancialStatementData(
        ticker="SLOWER",
        total_revenue=1000e6,
        gross_margin_pct=40.0,
        operating_margin_pct=15.0,
        forward_eps_growth_3yr=0.05,  # 5.0% EPS growth -- inside the OLD fixed 4-14% band
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate)
        roic_pct=10.0,
        wacc_pct=8.0,   # only +2% spread -- not a strong moat
    )
    # Real GDP growth (7.0%) is HIGHER than this company's 5.0% growth --
    # under the course's real rule this company is growing slower than the
    # economy, so it should NOT get full GDP-relative growth credit, even
    # though 5.0% sits comfortably inside the old fixed 4-14% band.
    macro_high_gdp = MacroEconomicData(gdp_growth_rate=7.0, gdp_growth_rate_provenance="REAL")
    prof_high_gdp = CategoryClassifier.classify(market, fin, macro=macro_high_gdp)
    avg_high_gdp = [r for r in prof_high_gdp.long_matches if r.category_id == "AVERAGE_GROWERS"][0]
    assert not any("growth at/above real gdp" in c.lower() for c in avg_high_gdp.matching_criteria)
    assert any("sub-gdp" in c.lower() for c in avg_high_gdp.matching_criteria)

    # Same company, LOWER real GDP growth (2.0%) -- now 5.0% growth genuinely
    # clears the real GDP floor and gets full GDP-relative credit.
    macro_low_gdp = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="REAL")
    prof_low_gdp = CategoryClassifier.classify(market, fin, macro=macro_low_gdp)
    avg_low_gdp = [r for r in prof_low_gdp.long_matches if r.category_id == "AVERAGE_GROWERS"][0]
    assert any("growth at/above real gdp" in c.lower() for c in avg_low_gdp.matching_criteria)
    assert avg_low_gdp.match_score > avg_high_gdp.match_score


def test_average_growers_gdp_unavailable_degrades_honestly():
    """
    Fix-Design Phase 4, Item 1 / standing Rule 1 (never fabricate): when no
    real point-in-time GDP print is available (no macro passed, or macro's
    gdp_growth_rate_provenance != "REAL"), the growth sub-test must degrade
    to an honest neutral partial credit -- never silently compare against
    the model's static 2.0 fallback as if it were a real GDP print.
    """
    from src.screening.category_classifier import CategoryClassifier

    market = TickerMarketData(ticker="STABLE2", company_name="Stable Corp 2", sector="Consumer Defensive", current_price=60.0, beta=0.80)
    fin = FinancialStatementData(
        ticker="STABLE2",
        total_revenue=1000e6,
        gross_margin_pct=40.0,
        operating_margin_pct=15.0,
        forward_eps_growth_3yr=0.08,
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate) -- this test needs real EPS growth data available so the GDP-unavailable fallback band logic (not the newer EPS-unavailable gate) is what's under test
        roic_pct=10.0,
        wacc_pct=8.0,
    )

    # No macro at all.
    prof_no_macro = CategoryClassifier.classify(market, fin)
    avg_no_macro = [r for r in prof_no_macro.long_matches if r.category_id == "AVERAGE_GROWERS"][0]
    assert any("unavailable" in c.lower() for c in avg_no_macro.matching_criteria)
    assert not any("real gdp" in c.lower() for c in avg_no_macro.matching_criteria)

    # macro present but gdp_growth_rate_provenance is UNAVAILABLE (the
    # honest degraded state -- e.g. a real FRED fetch failure) -- must NOT
    # trust the model's static 2.0 fallback value as if it were real.
    macro_unavailable = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="UNAVAILABLE")
    prof_unavailable = CategoryClassifier.classify(market, fin, macro=macro_unavailable)
    avg_unavailable = [r for r in prof_unavailable.long_matches if r.category_id == "AVERAGE_GROWERS"][0]
    assert any("unavailable" in c.lower() for c in avg_unavailable.matching_criteria)
    assert avg_unavailable.match_score == pytest.approx(avg_no_macro.match_score)


def test_average_growers_eps_growth_unavailable_never_fabricates_gdp_relative_credit():
    """
    Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md): direct
    regression for the bug this item's category_classifier.py gating fix
    eliminates. fin.forward_eps_growth_3yr's honest "no real data" state is a
    flat 0.10 (10%) placeholder, not None -- before this fix, a genuinely
    real GDP print (2.0%) would have let a company with ZERO real growth
    data silently clear the GDP-relative growth criterion (10% >= 2%,
    scoring the full 25 pts) purely because the placeholder always looks
    like real, healthy growth. Must now honestly report the growth data
    itself as unavailable instead, regardless of a real GDP print being on
    hand.
    """
    market = TickerMarketData(ticker="NOEPS", company_name="No EPS Data Corp", sector="Consumer Defensive", current_price=60.0, beta=0.80)
    fin = FinancialStatementData(
        ticker="NOEPS",
        total_revenue=1000e6,
        gross_margin_pct=40.0,
        operating_margin_pct=15.0,
        roic_pct=10.0,
        wacc_pct=8.0,
        # forward_eps_growth_3yr / _provenance left at pydantic defaults (0.10 / "UNAVAILABLE")
    )
    macro = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="REAL")
    result = CategoryClassifier._match_average_growers(market, fin, macro=macro)
    # Re-pinned 2026-09-26 to the uniform NOT EVALUATED wording.
    assert any("not evaluated" in c.lower() and "growth" in c.lower() for c in result.failing_criteria)
    assert not any("growth at/above real gdp" in c.lower() for c in result.matching_criteria)
    assert not any("10.0%" in c for c in result.matching_criteria + result.failing_criteria)


def test_category_classifier_average_growers():
    """Verify steady 8% EPS growth (>= real GDP growth) and strong gross margin/moat classifies as Average Growers."""
    market = TickerMarketData(
        ticker="STABLE",
        company_name="Stable Consumer Corp",
        sector="Consumer Defensive",
        current_price=75.0,
        beta=0.75,
    )
    fin = FinancialStatementData(
        ticker="STABLE",
        total_revenue=20e9,
        gross_margin_pct=42.0,
        operating_margin_pct=16.0,
        forward_eps_growth_3yr=0.08,  # 8.0% steady EPS growth
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate)
        roic_pct=14.0,
        wacc_pct=6.5,
    )
    # Fix-Design Phase 4, Item 1: real point-in-time GDP print so the
    # course-cited "growth >= real GDP growth" rule is exercised directly
    # (this company's real 8.0% EPS growth genuinely clears a real ~2%
    # GDP print), matching how the real production caller
    # (src/screening/screener.py) always supplies real macro data.
    macro = MacroEconomicData(gdp_growth_rate=2.0, gdp_growth_rate_provenance="REAL")
    prof = CategoryClassifier.classify(market, fin, macro=macro)
    assert prof.primary_category == "AVERAGE_GROWERS"
    assert prof.primary_direction == "LONG"
    assert prof.confidence_score >= 80.0


def test_category_classifier_optionalitaet():
    """Verify high R&D, binary patent/trial catalysts, and low D/E classifies as Optionalität."""
    market = TickerMarketData(
        ticker="BIORX",
        company_name="BioRx Therapeutics",
        sector="Healthcare",
        current_price=30.0,
        market_cap=1.5e9,
    )
    fin = FinancialStatementData(
        ticker="BIORX",
        total_revenue=100e6,
        research_and_development=35e6,  # 35% R&D intensity
        cash_and_equivalents=400e6,      # 26.6% cash to Mcap
        debt_to_equity_ratio=0.15,       # Fortress low leverage
        clinical_trials_count=4,         # 4 active clinical trials
        patent_citations_count=30,
        roic_pct=0.0,
        wacc_pct=8.0,
    )
    prof = CategoryClassifier.classify(market, fin)
    assert prof.primary_category == "OPTIONALITAET"
    assert prof.primary_direction == "LONG"
    assert prof.confidence_score >= 80.0


def test_category_classifier_typische_zykliker():
    """Verify deep P/B trough + low leverage in cyclical sector matches Typische Zykliker.

    Fix-Design Phase 4, Item 2: Typische Zykliker no longer carries a
    commodity spot-vs-cash-cost criterion (that real signal moved to
    ROHSTOFFE_EDELMETALLE with the course's correct >=20%-below-cost
    direction -- see CategoryClassifier._match_rohstoffe_edelmetalle). This
    fixture intentionally carries no commodity_spot_price/commodity_cash_cost
    at all, to prove Typische Zykliker's own real criteria (sector, P/B,
    leverage) are sufficient on their own without commodity data. Max
    achievable score for this category post-fix is 70 (20 sector + 40 P/B +
    10 leverage), so the confidence assertion is calibrated to 70, not the
    previous (commodity-inflated) 80.
    """
    market = TickerMarketData(
        ticker="STEEL",
        company_name="Trough Steel SA",
        sector="Materials",
        current_price=22.0,
        price_to_book=0.75,              # Deep book value trough
    )
    fin = FinancialStatementData(
        ticker="STEEL",
        total_revenue=8e9,
        operating_income=120e6,
        debt_to_equity_ratio=0.85,
        historical_10y_operating_margin_median=12.0,
        operating_margin_pct=8.0,  # below historical median (trough), but not distressed enough to also read as a structural Pair-Trades-Laggard short
        roic_pct=5.5,
        wacc_pct=7.0,
    )
    prof = CategoryClassifier.classify(market, fin)
    assert prof.primary_category == "TYPISCHE_ZYKLIKER"
    assert prof.primary_direction == "LONG"
    assert prof.confidence_score >= 70.0


def test_category_classifier_turnaround():
    """Verify Piotroski F-Score >= 7/9 and positive CFO inflection matches Turnaround."""
    market = TickerMarketData(
        ticker="TURN",
        company_name="Turnaround Dynamics",
        sector="Industrials",
        current_price=18.0,
    )
    fin = FinancialStatementData(
        ticker="TURN",
        total_revenue=3e9,
        total_assets=2.5e9,
        total_liabilities=1.5e9,
        operating_cash_flow=180e6,       # Positive CFO inflection
        operating_income=90e6,
        net_income=40e6,
        current_ratio=1.4,
        debt_to_equity_ratio=1.5,
        roic_pct=6.0,
        wacc_pct=7.0,
    )
    prof = CategoryClassifier.classify(market, fin)
    assert prof.primary_category == "TURNAROUND"
    assert prof.primary_direction == "LONG"
    assert prof.confidence_score >= 70.0


def test_category_classifier_asset_play():
    """Verify P/B <= 0.80 and cash >= 25% of market cap matches Asset Play."""
    market = TickerMarketData(
        ticker="NAV",
        company_name="Deep Asset Holding",
        sector="Financials",
        current_price=40.0,
        market_cap=400e6,
        price_to_book=0.65,              # Deep discount to book
    )
    fin = FinancialStatementData(
        ticker="NAV",
        total_revenue=200e6,
        total_assets=900e6,
        total_liabilities=280e6,
        cash_and_equivalents=150e6,      # 37.5% cash backing
        working_capital=180e6,
        roic_pct=5.0,
        wacc_pct=6.0,
    )
    prof = CategoryClassifier.classify(market, fin)
    assert prof.primary_category == "ASSET_PLAY"
    assert prof.primary_direction == "LONG"
    assert prof.confidence_score >= 80.0


def test_category_classifier_asset_play_hidden_asset_subtests():
    """Fix-Design Phase 4, Item 8: verify the 4 new real hidden-asset-type
    sub-tests (segment SOTP, minority equity holdings, real estate, patents)
    each provide real, differentiated, provenance-gated score contributions
    on top of the pre-existing 3 tests -- course-pdf-32.pdf S3.7's 5
    hidden-asset types.

    Uses a deliberately BORDERLINE base fixture (P/B parity tier + moderate
    cash tier + solvent NWC = 25+20+25 = 70 base pts, not the 100-pt cap)
    so each 6-pt bonus is directly observable in match_score, rather than
    being invisibly absorbed by the min(score, 100.0) cap.
    """
    def _borderline_market(**overrides):
        base = dict(
            ticker="HIDDEN",
            company_name="Hidden Value Holdings",
            sector="Industrials",
            current_price=50.0,
            market_cap=500e6,
            price_to_book=0.95,       # Trading-at-parity tier (25 pts, not the 40-pt deep-discount tier)
        )
        base.update(overrides)
        return TickerMarketData(**base)

    def _borderline_fin(**overrides):
        base = dict(
            ticker="HIDDEN",
            total_revenue=300e6,
            total_assets=700e6,
            total_liabilities=250e6,
            cash_and_equivalents=90e6,    # 18% of mcap -- moderate-cash tier (20 pts, not the 35-pt tier)
            working_capital=120e6,        # positive NWC + positive net assets (25 pts)
        )
        base.update(overrides)
        return FinancialStatementData(**base)

    # Baseline: none of the 4 new real fields set -> all 4 sub-tests
    # honestly degrade to UNAVAILABLE, zero bonus.
    market = _borderline_market()
    fin = _borderline_fin()
    baseline = CategoryClassifier._match_asset_play(market, fin)
    assert baseline.match_score == pytest.approx(70.0)
    assert baseline.asset_play_sotp_provenance == "UNAVAILABLE"
    assert baseline.asset_play_sotp_upside_pct is None
    # Re-pinned 2026-09-26 to the uniform NOT EVALUATED wording, which names
    # the unmeasured input.
    assert any("segment-SOTP" in f and "NOT EVALUATED" in f for f in baseline.failing_criteria)
    assert any("NOT EVALUATED" in f and "equity_method_investments" in f for f in baseline.failing_criteria)
    assert any("NOT EVALUATED" in f and "real_estate_investment_property_net" in f for f in baseline.failing_criteria)
    assert any("patent" in f.lower() for f in baseline.failing_criteria)

    # +1 real sub-test: minority equity holdings (Beteiligungen), real
    # provenance set -- must add exactly the 6-pt bonus.
    fin_equity = _borderline_fin(
        equity_method_investments=60e6,   # 12% of $500M market cap (>= 8% threshold)
        equity_method_investments_provenance="SEC_EDGAR_XBRL",
    )
    r_equity = CategoryClassifier._match_asset_play(market, fin_equity)
    assert r_equity.match_score == pytest.approx(76.0)
    assert any("Beteiligungen" in m for m in r_equity.matching_criteria)

    # Provenance gate: an equally large equity_method_investments value with
    # NO real provenance (still "UNAVAILABLE", the pydantic default) must
    # NEVER earn the bonus -- proves this isn't just "value > 0" but a real
    # provenance-gated check per Fix-Design Rule 4.
    fin_equity_unprovenanced = _borderline_fin(equity_method_investments=60e6,
                                               equity_method_investments_provenance="UNAVAILABLE")
    r_equity_unprov = CategoryClassifier._match_asset_play(market, fin_equity_unprovenanced)
    assert r_equity_unprov.match_score == pytest.approx(70.0)

    # +1 real sub-test: real estate holdings, real provenance set.
    fin_re = _borderline_fin(
        real_estate_investment_property_net=100e6,  # 20% of market cap (>= 15% threshold)
        real_estate_investment_property_net_provenance="SEC_EDGAR_XBRL",
    )
    r_re = CategoryClassifier._match_asset_play(market, fin_re)
    assert r_re.match_score == pytest.approx(76.0)
    assert any("Real estate holdings" in m for m in r_re.matching_criteria)

    # +1 real sub-test: valuable patents (reuses the existing real
    # patent_citations_count field/threshold _match_optionalitaet already established).
    fin_patents = _borderline_fin()
    market_patents = _borderline_market()
    fin_patents.patent_citations_count = 40  # >= 15 threshold
    fin_patents.qualitative_ip_data_provenance = "TEST_FIXTURE_MEASURED"  # the rule under test needs a measured count
    r_patents = CategoryClassifier._match_asset_play(market_patents, fin_patents)
    assert r_patents.match_score == pytest.approx(76.0)
    assert any("patent" in m.lower() for m in r_patents.matching_criteria)

    # A case-study ticker with no reported segments gets no segment SOTP.
    # This used to earn the bonus from SOTPEngine.CASE_STUDY_SOTP_PROFILES, a
    # hand-written segment table for LMT (deleted 2026-09-26); LMT is now
    # treated exactly like the baseline ticker above.
    market_lmt = _borderline_market(ticker="LMT", current_price=45.0, market_cap=500e6)
    fin_lmt = _borderline_fin(ticker="LMT")
    r_lmt = CategoryClassifier._match_asset_play(market_lmt, fin_lmt)
    assert r_lmt.match_score == pytest.approx(70.0)
    assert r_lmt.asset_play_sotp_provenance == "UNAVAILABLE"
    assert r_lmt.asset_play_sotp_upside_pct is None

    # +1 real sub-test: segment SOTP via real fin.operating_segments (>= 2
    # real segments) -- the reviewer-identified real, previously-unattempted
    # path (no CASE_STUDY_SOTP_PROFILES preset for this synthetic ticker).
    # Each segment carries its own EBITDA: an EV/EBITDA multiple needs one,
    # and SOTPEngine no longer invents it as EBIT x 1.35 (2026-09-26).
    real_segments = [
        SegmentFinancialData(segment_name="Segment A", revenue_usd=200e6, operating_income_usd=40e6,
                             ebitda_usd=50e6, peer_ev_ebitda_multiple=12.0),
        SegmentFinancialData(segment_name="Segment B", revenue_usd=150e6, operating_income_usd=30e6,
                             ebitda_usd=36e6, peer_ev_ebitda_multiple=10.0),
    ]
    # SOTP needs a measured share count and measured debt (a real zero here):
    # it no longer derives shares as market cap / price, nor reads unfetched
    # debt as 0.0.
    fin_real_segments = _borderline_fin(ticker="CONGLO", operating_segments=real_segments, total_debt=0.0)
    market_conglo = _borderline_market(ticker="CONGLO", current_price=20.0, market_cap=250e6,
                                       shares_outstanding=12.5e6)
    r_conglo = CategoryClassifier._match_asset_play(market_conglo, fin_real_segments)
    assert r_conglo.asset_play_sotp_provenance == "REAL_FILED_SEGMENT_DATA"
    # Reviewer-flagged blocker regression guard: real segment revenue_usd is
    # raw-dollar scale (e.g. 200e6), but SOTPEngine.evaluate_sotp expects
    # its custom_segments revenue in the same millions-scale convention its
    # own CASE_STUDY_SOTP_PROFILES fixtures use. A prior version of this
    # code path fed raw dollars straight through, which (for these
    # realistic $100M-$200M segment magnitudes) corrupted the engine's
    # is_in_millions auto-detection and net_debt/shares scaling, producing
    # a nonsensical sotp_upside_downside_pct in the tens of millions of
    # percent. Assert the real, sane computed value directly (not just
    # provenance) so this can never silently regress again.
    # EV = 50 x 12 + 36 x 10 = 960M; net debt = 0 - 90M cash -> equity 1,050M;
    # 12.5M shares (250M / 20.0) -> 84.00/share vs 20.00 = +320.0%. (It was
    # 357.2 while EBITDA was invented as EBIT x 1.35.)
    assert r_conglo.asset_play_sotp_upside_pct == pytest.approx(320.0, abs=0.1)

    # All 4 bonuses stacked -> full 24-pt bonus on top of the 70-pt base, capped
    # at 100. The segment-SOTP bonus comes from the real segments above; it used
    # to come from LMT's hand-written segment table.
    fin_all = _borderline_fin(
        ticker="CONGLO",
        operating_segments=real_segments,
        equity_method_investments=60e6,
        equity_method_investments_provenance="SEC_EDGAR_XBRL",
        real_estate_investment_property_net=100e6,
        real_estate_investment_property_net_provenance="SEC_EDGAR_XBRL",
        total_debt=0.0,
    )
    fin_all.patent_citations_count = 40
    fin_all.qualitative_ip_data_provenance = "TEST_FIXTURE_MEASURED"  # the rule under test needs a measured count
    market_all = _borderline_market(ticker="CONGLO", shares_outstanding=10e6)
    r_all = CategoryClassifier._match_asset_play(market_all, fin_all)
    assert r_all.match_score == pytest.approx(94.0)  # 70 base + 24 bonus, comfortably below the 100 cap


def test_category_classifier_turnaround_qualitative_checks():
    """Fix-Design Phase 4, Item 8: verify the 3 real course-cited Turnaround
    qualitative checks (management competence, concrete communicated
    restructuring plan, willingness to divest unprofitable units --
    course-pdf-32.pdf S3.6) each provide a real, honestly-gated bonus when a
    real Step 1 CompanyArchetypeProfile is supplied, and degrade to
    UNAVAILABLE (never fabricated) when none is.

    Uses a deliberately BORDERLINE base fixture (Piotroski intermediate tier
    + positive CFO + moderate leverage tier = 25+30+15 = 70 base pts) so the
    3 real 7-pt bonuses are directly observable.
    """
    market = TickerMarketData(ticker="TURNQ", company_name="Turnaround Qual Co", sector="Industrials", current_price=15.0)
    fin = FinancialStatementData(
        ticker="TURNQ",
        total_revenue=2e9,
        total_assets=2e9,
        total_liabilities=1.3e9,
        operating_cash_flow=50e6,          # positive CFO (30 pts)
        operating_income=60e6,
        net_income=10e6,
        debt_to_equity_ratio=2.5,          # moderate-leverage tier (15 pts, not the 30-pt tier)
        interest_expense=20e6,             # interest coverage 3.0x -- still fails the <= 2.0 D/E tier-1 gate
        roic_pct=4.0,
        wacc_pct=7.0,                      # spread -3.0%, well below the +4.0% "pristine company" malus gate
        gross_margin_pct=20.0,
        piotroski_signals={},
    )

    # No archetype supplied -> all 3 checks honestly UNAVAILABLE, zero bonus.
    baseline = CategoryClassifier._match_turnaround(market, fin, None)
    assert any("No Step 1 archetype supplied" in f for f in baseline.failing_criteria)

    # Real archetype, all 3 qualitative signals present -> full +21 bonus.
    archetype_full = CompanyArchetypeProfile(
        ticker="TURNQ",
        archetype="TURNAROUND",
        is_long_candidate=True,
        capital_allocation_regime="DEBT_REDUCTION",
        discovered_catalysts=[
            "Divestiture of underperforming legacy division within 12 months",
            "New CEO-led cost-restructuring program targeting $200M annual savings",
        ],
        thesis_narrative_summary="Turnaround Qual Co's new management team has committed to a concrete, publicly communicated restructuring plan centered on divesting unprofitable legacy operations.",
    )
    r_full = CategoryClassifier._match_turnaround(market, fin, archetype_full)
    assert r_full.match_score == pytest.approx(baseline.match_score + 21.0)
    assert sum(1 for m in r_full.matching_criteria if "course's" in m) == 3

    # Real archetype, but NONE of the 3 qualitative signals present (empty
    # narrative/catalysts, non-DEBT_REDUCTION regime) -> honestly zero bonus
    # even though an archetype object was supplied -- proves this isn't just
    # "archetype is not None", but real per-field gating.
    archetype_empty = CompanyArchetypeProfile(
        ticker="TURNQ",
        archetype="AVERAGE_GROWERS",
        is_long_candidate=True,
        capital_allocation_regime="REINVESTMENT_INTERNAL",
        discovered_catalysts=[],
        thesis_narrative_summary="",
    )
    r_empty = CategoryClassifier._match_turnaround(market, fin, archetype_empty)
    assert r_empty.match_score == pytest.approx(baseline.match_score)

    # Only the real structural capital_allocation_regime signal present
    # (DEBT_REDUCTION) -> exactly +7, not the full +21.
    archetype_debt_only = CompanyArchetypeProfile(
        ticker="TURNQ",
        archetype="TURNAROUND",
        is_long_candidate=True,
        capital_allocation_regime="DEBT_REDUCTION",
        discovered_catalysts=[],
        thesis_narrative_summary="",
    )
    r_debt_only = CategoryClassifier._match_turnaround(market, fin, archetype_debt_only)
    assert r_debt_only.match_score == pytest.approx(baseline.match_score + 7.0)


def test_category_classifier_turnaround_context_malus_overrides_qualitative_bonus():
    """Fix-Design Phase 4, Item 8, reviewer-flagged major-bug regression
    guard: the pre-existing "Turnaround Context Check" malus (a pristine
    high-ROIC/high-margin company is not a real operational turnaround --
    score -= 40, and a failing_criteria entry saying so) must have the FINAL
    say over match_score. It must never be arithmetically re-inflated back
    above the 60-pt qualifying bar by the new Item 8 qualitative bonuses,
    even when a real Step 1 archetype supplies all 3 qualitative signals.

    Reproduces the reviewer's exact concrete false positive: ROIC-WACC
    spread +4.0%, gross margin 35% (trips the malus), D/E 2.5 (moderate-
    leverage tier, +15 pts -- and independently satisfies Step1's real
    `debt_to_equity_ratio > 2.0` -> DEBT_REDUCTION regime trigger per
    src/workflows/step1_classifier.py), Piotroski F=8, positive CFO, plus a
    real CompanyArchetypeProfile with non-empty thesis_narrative_summary,
    non-empty discovered_catalysts, and capital_allocation_regime ==
    'DEBT_REDUCTION'. Pre-fix this returned match_score=66.0 (>= the 60-pt
    qualifying bar) while failing_criteria simultaneously said the company
    is disqualified -- a direct self-contradiction. Post-fix, the malus's
    disqualifying eligibility gate must keep the qualitative bonus from
    being awarded at all, and match_score must land below the qualifying
    bar.
    """
    market = TickerMarketData(ticker="PRISTINE", company_name="Pristine Corp", sector="Industrials", current_price=40.0)
    fin = FinancialStatementData(
        ticker="PRISTINE",
        total_revenue=2e9,
        total_assets=2e9,
        total_liabilities=1.3e9,
        operating_cash_flow=100e6,          # positive CFO (30 pts)
        operating_income=200e6,
        net_income=120e6,
        debt_to_equity_ratio=2.5,           # moderate-leverage tier (15 pts)
        interest_expense=20e6,
        roic_pct=11.0,
        wacc_pct=7.0,                       # spread +4.0% -- trips the malus gate
        gross_margin_pct=35.0,              # >= 30% -- trips the malus gate
        # current_ratio/asset_turnover/non_gaap_addbacks_pct/
        # historical_10y_gross_margin_median left at real model defaults
        # (1.5/1.0/0.0/35.0) -- combined with the fields set above, real
        # ScreenerEngine.calculate_piotroski_f_score computes F=7/9 for this
        # fixture (>= 7, +40 pts) without fabricating a signals dict.
    )
    archetype = CompanyArchetypeProfile(
        ticker="PRISTINE",
        archetype="TURNAROUND",
        is_long_candidate=True,
        capital_allocation_regime="DEBT_REDUCTION",
        discovered_catalysts=["Debt paydown program targeting investment-grade rating within 18 months"],
        thesis_narrative_summary="Management has a strong track record and has communicated a clear deleveraging plan.",
    )

    result = CategoryClassifier._match_turnaround(market, fin, archetype)

    # The malus must have fired and must be the deciding factor.
    assert any("not an operational turnaround situation" in f for f in result.failing_criteria)
    # No qualitative bonus point may have been awarded once the malus fired
    # -- this is what actually prevents the arithmetic re-inflation (a flat
    # -40 subtraction alone is not enough: addition/subtraction of fixed
    # amounts commutes, so merely reordering the subtraction after the
    # bonus produces the identical final number as before).
    assert not any("course's" in m for m in result.matching_criteria)
    # The overall result must be internally consistent: a company the malus
    # disqualifies must not clear the 60-pt qualifying bar.
    assert result.match_score < 60.0

    prof = CategoryClassifier.classify(market, fin, archetype=archetype)
    assert "TURNAROUND" not in prof.qualifying_long_categories


def test_category_classifier_rohstoffe_edelmetalle():
    """Verify mining/commodity producer with spot >= 20% BELOW cash cost matches Rohstoffe & Edelmetalle.

    Fix-Design Phase 4, Item 2: this used to test a spot price +77% ABOVE
    cash cost (rewarding producer profitability) as the "buy signal", which
    was the inverted bug itself -- the course's real rule
    (course-pdf-32.pdf S3-4) is the opposite: buy when spot is >= 20% BELOW
    cash cost (genuine supply destruction). Fixture corrected to spot
    ~26% below cash cost, with the real commodity_cost_data_provenance flag
    the fix now gates on.
    """
    market = TickerMarketData(
        ticker="GOLD",
        company_name="Barrick Gold Royalty",
        sector="Materials",
        industry="Gold Mining",
        current_price=28.0,
        commodity_spot_price=1000.0,
        commodity_cash_cost=1350.0,      # Spot ~25.9% BELOW cash cost -- genuine supply destruction
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    fin = FinancialStatementData(
        ticker="GOLD",
        total_revenue=12e9,
        operating_cash_flow=3.5e9,
        gross_margin_pct=38.0,
        debt_to_equity_ratio=0.35,
        roic_pct=12.5,
        wacc_pct=7.0,
    )
    prof = CategoryClassifier.classify(market, fin)
    assert prof.primary_category == "ROHSTOFFE_EDELMETALLE"
    assert prof.primary_direction == "LONG"
    assert prof.confidence_score >= 80.0


# -----------------------------------------------------------------------
# Fix-Design Phase 4, Item 2: regression tests for the inverted commodity
# buy-signal fix. Course citation (course-pdf-32.pdf S3-4): buy when real
# spot price is >= 20% BELOW real production/cash cost (supply
# destruction -- marginal producers underwater, forced curtailments,
# real economic pressure toward a price recovery).
# -----------------------------------------------------------------------

def _resource_producer_fin(**overrides):
    defaults = dict(
        ticker="RES",
        total_revenue=5e9,
        operating_cash_flow=800e6,
        gross_margin_pct=22.0,
        debt_to_equity_ratio=0.60,
        roic_pct=6.0,
        wacc_pct=7.0,
    )
    defaults.update(overrides)
    return FinancialStatementData(**defaults)


def test_rohstoffe_edelmetalle_spot_below_cost_gives_full_buy_signal_credit():
    """Spot >= 20% below real cash cost must fire the full course-cited supply-destruction buy signal (40 pts)."""
    market = TickerMarketData(
        ticker="RES", sector="Energy", industry="Mining", current_price=10.0,
        commodity_spot_price=32.0, commodity_cash_cost=40.0,  # -20.0% exactly at the course threshold
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    result = CategoryClassifier._match_rohstoffe_edelmetalle(market, _resource_producer_fin())
    assert any("supply destruction" in m.lower() for m in result.matching_criteria)
    assert not any("negative commodity" in f.lower() or "superior commodity" in f.lower() for f in result.failing_criteria + result.matching_criteria)


def test_rohstoffe_edelmetalle_spot_above_cost_no_longer_gives_buy_signal():
    """The old bug: spot well ABOVE cash cost used to score the highest ("Superior commodity margin").
    After the fix, spot above cost must NOT produce any buy-signal credit --
    it is the opposite of the course's supply-destruction rule.
    """
    market = TickerMarketData(
        ticker="RES", sector="Energy", industry="Mining", current_price=10.0,
        commodity_spot_price=2400.0, commodity_cash_cost=1350.0,  # spot +77.8% ABOVE cash cost
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    result = CategoryClassifier._match_rohstoffe_edelmetalle(market, _resource_producer_fin())
    assert not any("supply destruction" in m.lower() for m in result.matching_criteria)
    assert any("no supply destruction" in f.lower() for f in result.failing_criteria)
    # The old inverted wording must be gone entirely.
    assert not any("superior commodity margin" in m.lower() for m in result.matching_criteria)


def test_rohstoffe_edelmetalle_moderate_below_cost_partial_credit_direction():
    """Spot below cost but short of the 20% course threshold gets partial (not zero, not full) credit --
    proving the scoring is monotonic in the correct direction (deeper below cost = more credit, not less).
    """
    market_shallow = TickerMarketData(
        ticker="RES", sector="Energy", industry="Mining", current_price=10.0,
        commodity_spot_price=38.0, commodity_cash_cost=40.0,  # -5.0%, below cost but far from -20%
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    market_deep = TickerMarketData(
        ticker="RES", sector="Energy", industry="Mining", current_price=10.0,
        commodity_spot_price=30.0, commodity_cash_cost=40.0,  # -25.0%, clears the -20% threshold
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    result_shallow = CategoryClassifier._match_rohstoffe_edelmetalle(market_shallow, _resource_producer_fin())
    result_deep = CategoryClassifier._match_rohstoffe_edelmetalle(market_deep, _resource_producer_fin())
    assert result_deep.match_score > result_shallow.match_score
    assert any("moderate cost pressure" in m.lower() for m in result_shallow.matching_criteria)
    assert any("genuine supply destruction" in m.lower() for m in result_deep.matching_criteria)


def test_rohstoffe_edelmetalle_provenance_gate_ignores_untrusted_commodity_data():
    """commodity_spot_price/commodity_cash_cost must NOT be trusted when
    commodity_cost_data_provenance is the default "UNAVAILABLE" -- even
    though the raw numbers would clear the >=20%-below threshold, the real
    course signal must not fire on unprovenanced data (Rule 4: consuming
    code must check provenance before trusting the value).
    """
    market = TickerMarketData(
        ticker="RES", sector="Energy", industry="Mining", current_price=10.0,
        commodity_spot_price=30.0, commodity_cash_cost=40.0,  # -25% -- would clear the threshold if trusted
        # Both legs explicitly UNAVAILABLE (the measured-fixture factory would
        # otherwise label them).
        commodity_cost_data_provenance="UNAVAILABLE",
        commodity_spot_price_provenance="UNAVAILABLE",
    )
    result = CategoryClassifier._match_rohstoffe_edelmetalle(market, _resource_producer_fin(gross_margin_pct=30.0))
    assert not any("genuine supply destruction" in m.lower() for m in result.matching_criteria)
    # Re-pinned 2026-09-26: no gross-margin proxy stands in for the rule any
    # more; the criterion is NOT EVALUATED and awards nothing.
    assert any("not evaluated" in f.lower() and "cash cost" in f.lower() for f in result.failing_criteria)


def test_rohstoffe_edelmetalle_gate_checks_the_spot_leg_provenance_independently():
    """
    Direct regression test for the second half of the provenance gate
    (2026-08-22). The sibling test above covers a fully-unprovenanced
    fixture; this covers the case that actually leaks -- a REAL cash cost
    alongside a spot price that is present but whose own provenance says
    UNAVAILABLE.

    The two legs no longer share one flag: commodity_spot_price became a real
    point-in-time FRED lookup with its own commodity_spot_price_provenance,
    while commodity_cash_cost has no real source anywhere and stays
    course-fixture only. Under the old single-flag gate, an unconfirmed spot
    rode in on the back of a real cash cost and was awarded the full
    course-cited supply-destruction credit. The identical leak was found and
    fixed in Factor 6's own gate (src/workflows/macro/step_06_industry_success.py) in the same round.
    """
    market = TickerMarketData(
        ticker="RES", sector="Energy", industry="Mining", current_price=10.0,
        commodity_spot_price=30.0, commodity_cash_cost=40.0,  # -25%: would clear the threshold if trusted
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",   # cash-cost leg IS measured
        commodity_spot_price_provenance="UNAVAILABLE",            # spot leg is NOT
    )
    result = CategoryClassifier._match_rohstoffe_edelmetalle(market, _resource_producer_fin(gross_margin_pct=30.0))
    assert not any("genuine supply destruction" in m.lower() for m in result.matching_criteria), (
        "an UNAVAILABLE-provenance spot price must not earn the course-cited buy signal"
    )
    assert any("not evaluated" in f.lower() and "cash cost" in f.lower() for f in result.failing_criteria), \
        "expected the criterion to be NOT EVALUATED"

    # Control: the identical fixture with a confirmed spot DOES fire the real
    # signal -- so the gate discriminates on provenance rather than just
    # refusing to score.
    confirmed = market.model_copy(update={"commodity_spot_price_provenance": "FRED_REAL"})
    confirmed_result = CategoryClassifier._match_rohstoffe_edelmetalle(confirmed, _resource_producer_fin(gross_margin_pct=30.0))
    assert any("genuine supply destruction" in m.lower() for m in confirmed_result.matching_criteria)
    assert confirmed_result.match_score > result.match_score


def test_typische_zykliker_no_longer_depends_on_commodity_data():
    """Fix-Design Phase 4, Item 2: Typische Zykliker's score must be
    identical regardless of commodity_spot_price/commodity_cash_cost -- that
    real signal has been relocated to ROHSTOFFE_EDELMETALLE. This is a
    regression guard against the misplaced-category bug reappearing.
    """
    fin = FinancialStatementData(
        ticker="CYC", total_revenue=6e9, operating_income=200e6,
        debt_to_equity_ratio=0.90, historical_10y_operating_margin_median=11.0,
        operating_margin_pct=4.0, roic_pct=4.0, wacc_pct=7.5,
    )
    market_no_commodity = TickerMarketData(
        ticker="CYC", sector="Materials", current_price=15.0, price_to_book=0.85,
    )
    market_with_commodity = TickerMarketData(
        ticker="CYC", sector="Materials", current_price=15.0, price_to_book=0.85,
        commodity_spot_price=30.0, commodity_cash_cost=40.0,  # -25% -- would have fired the old misplaced rule
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    result_no_commodity = CategoryClassifier._match_typische_zykliker(market_no_commodity, fin)
    result_with_commodity = CategoryClassifier._match_typische_zykliker(market_with_commodity, fin)
    assert result_no_commodity.match_score == result_with_commodity.match_score
    assert not any("commodity" in m.lower() for m in result_no_commodity.matching_criteria + result_with_commodity.matching_criteria)


def test_ccj_real_fixture_rohstoffe_edelmetalle_direction_corrected():
    """A spot 18.75% below cash cost (32.50 vs 40.0 -- test data; the engine
    itself has no cash-cost source and no case-study table any more) sits
    just short of the course's literal 20% full-credit threshold, so it
    exercises the "moderate cost pressure" partial-credit tier, not the old
    inverted "positive margin" bug and not a full-credit result either.
    """
    market = TickerMarketData(
        ticker="CCJ", sector="Energy", industry="Uranium Mining", current_price=12.06,
        commodity_spot_price=32.50, commodity_cash_cost=40.0, commodity_name="Uranium (U3O8)",
        # Both legs labelled as measurements: a COURSE_CASE_STUDY_FIXTURE tag
        # is not a measurement any more (2026-09-26), and this test exercises
        # the spot-vs-cost rule, not the provenance gate.
        commodity_cost_data_provenance="TEST_FIXTURE_MEASURED",
        commodity_spot_price_provenance="FRED_REAL",
    )
    fin = _resource_producer_fin(ticker="CCJ", operating_cash_flow=-78.7e6, gross_margin_pct=5.91)
    result = CategoryClassifier._match_rohstoffe_edelmetalle(market, fin)
    assert any("moderate cost pressure" in m.lower() and "18.8%" in m for m in result.matching_criteria)
    assert not any("negative commodity cash margin" in f.lower() for f in result.failing_criteria)  # old inverted wording gone


def test_category_classifier_valuation_bubble_short():
    """Fix-Design Phase 4, Item 3: VALUATION_BUBBLE now requires an extreme
    multiple (P/S > 50 or EV/EBITDA >= 35) AND a real premium vs. the direct
    peer group AND a concrete catalyst -- all three genuinely present here
    (P/S 28x doesn't clear the new >50 bar alone, but EV/EBITDA 65.0x does;
    a real SEC_EDGAR_XBRL-provenance peer_median_ev_ebitda=18.0 gives a
    genuine ~261% premium; growth deceleration + heavy SBC dilution is the
    fallback-proxy catalyst since no Step 1 archetype is supplied) -- still
    classifies as Valuation Bubble Short."""
    market = TickerMarketData(
        ticker="BUB",
        company_name="Bubble SaaS Corp",
        sector="Technology",
        current_price=240.0,
        market_cap=25e9,
        price_to_sales=28.0,             # 28x Sales
        ev_to_ebitda=65.0,
        peer_median_ev_ebitda=18.0,      # real peer-group median (required gate)
        peer_median_ev_ebitda_provenance="SEC_EDGAR_XBRL",
        short_percent_of_float=0.05,     # measured, normal short interest
    )
    fin = FinancialStatementData(
        ticker="BUB",
        total_revenue=900e6,
        operating_income=40e6,
        forward_eps_growth_3yr=0.08,     # Deceleration to 8%
        non_gaap_addbacks_pct=30.0,      # 30% non-GAAP dilution
        stock_based_compensation=180e6,  # 20% of revenue
        roic_pct=3.0,
        wacc_pct=8.0,
    )
    # The required catalyst gate reads Step 1's archetype (a real downside
    # kill factor here). The growth/SBC signal no longer stands in for a
    # catalyst when no archetype is supplied.
    from src.schemas.archetype import CompanyArchetypeProfile
    bubble_archetype = CompanyArchetypeProfile(
        ticker="BUB", archetype="VALUATION", is_long_candidate=False,
        discovered_kill_factors=["Growth deceleration forces a multiple re-rating"],
    )
    prof = CategoryClassifier.classify(market, fin, archetype=bubble_archetype)
    assert prof.primary_category == "VALUATION_BUBBLE"
    assert prof.primary_direction == "SHORT"
    assert prof.confidence_score >= 80.0


def test_valuation_bubble_ps_threshold_raised_above_50():
    """Fix-Design Phase 4, Item 3, bug fix 1: the old logic used P/S >= 25.0
    for full "extreme valuation" credit, contradicting its own doc-comment's
    stated ">50" bar. A P/S of 28x (old threshold-clearing, new
    threshold-missing) with NO other extreme multiple must now fall into the
    lower "elevated" partial-credit tier, not the "extreme" full-credit one.
    """
    market = TickerMarketData(
        ticker="MID", company_name="Mid Premium Corp", sector="Technology", current_price=80.0,
        market_cap=5e9, price_to_sales=28.0,  # clears old >=25 bar, misses new >50 bar
    )
    fin = FinancialStatementData(ticker="MID", total_revenue=500e6, operating_income=20e6, forward_eps_growth_3yr=0.20)
    result = CategoryClassifier._match_valuation_bubble(market, fin)
    assert not any("extreme bubble valuation" in m.lower() for m in result.matching_criteria)
    assert any("elevated valuation multiples" in m.lower() for m in result.matching_criteria)


def test_valuation_bubble_ps_above_50_clears_extreme_tier():
    """Companion positive case: P/S > 50 (the new literal bar) does clear
    the "extreme" tier."""
    market = TickerMarketData(
        ticker="XPS", company_name="Extreme PS Corp", sector="Technology", current_price=80.0,
        market_cap=5e9, price_to_sales=55.0,
    )
    fin = FinancialStatementData(ticker="XPS", total_revenue=500e6, operating_income=20e6, forward_eps_growth_3yr=0.20)
    result = CategoryClassifier._match_valuation_bubble(market, fin)
    assert any("extreme bubble valuation" in m.lower() for m in result.matching_criteria)


def test_valuation_bubble_ev_ebitda_missing_data_never_fabricates_50():
    """Fix-Design Phase 4, Item 3, bug fix 2 (flagged during Item 2's review,
    fixed here): a company with genuinely unavailable EV/EBITDA data (no
    ev_to_ebitda AND no positive EBIT/operating income to derive it from)
    must NOT silently get treated as if it has an extreme 50.0x valuation.
    Real P/S is also modest, so nothing here should read as an extreme or
    even elevated multiple.
    """
    market = TickerMarketData(
        ticker="GAP", company_name="Coverage Gap Corp", sector="Technology", current_price=20.0,
        market_cap=1e9, price_to_sales=3.0,  # modest, real
        # ev_to_ebitda intentionally left unset (None)
    )
    fin = FinancialStatementData(
        ticker="GAP", total_revenue=350e6, operating_income=-10e6, ebit=0.0,  # non-positive -- can't derive EV/EBITDA
        forward_eps_growth_3yr=0.20,
    )
    result = CategoryClassifier._match_valuation_bubble(market, fin)
    assert not any("extreme bubble valuation" in m.lower() for m in result.matching_criteria)
    assert not any("elevated valuation multiples" in m.lower() for m in result.matching_criteria)
    # The multiples criterion is NOT EVALUATED and names the unmeasured input.
    assert any("not evaluated" in f.lower() and "ev_to_ebitda" in f.lower() for f in result.failing_criteria)


def test_valuation_bubble_eps_growth_unavailable_never_fabricates_deceleration_signal():
    """
    Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md): direct
    regression for a real bug live-caught while wiring this item -- CCJ and
    OTLY (2 of the course's own 6 case-study tickers) previously cleared
    VALUATION_BUBBLE's REQUIRED 60-pt qualifying bar purely because fin.
    forward_eps_growth_3yr's honest "no real data" placeholder (0.10, i.e.
    10%) is always < the 15.0% deceleration bar, fabricating BOTH the
    Growth Deceleration criterion (35 pts) AND the fallback-proxy concrete-
    catalyst REQUIRED gate from a company with zero real growth data. No
    SBC dilution here either, so the independent SBC-only path can't mask
    the bug.
    """
    market = TickerMarketData(
        ticker="NOEPSBUB", company_name="No EPS Data Bubble Corp", sector="Technology", current_price=300.0,
        market_cap=30e9, price_to_sales=60.0,  # clears the extreme >50 P/S bar on its own
        peer_median_ps=12.0, peer_median_ps_provenance="SEC_EDGAR_XBRL",  # real peer gate satisfied (60x vs 12x)
    )
    fin = FinancialStatementData(
        ticker="NOEPSBUB", total_revenue=500e6, operating_income=30e6,
        stock_based_compensation=5e6,  # 1% of revenue -- not SBC-dilution-heavy
        # forward_eps_growth_3yr / _provenance left at pydantic defaults (0.10 / "UNAVAILABLE")
    )
    result = CategoryClassifier._match_valuation_bubble(market, fin)
    assert result.match_score < 60.0, "must NOT clear the required-gates bar purely off the fabricated 10% placeholder"
    assert not any("growth deceleration" in m.lower() for m in result.matching_criteria)
    assert any("robust eps growth without heavy dilution" in f.lower() or "unavailable" in f.lower()
               or "not evaluated" in f.lower() for f in result.failing_criteria)


def _extreme_bubble_market_fin():
    """Shared real-extreme-multiple base fixture for the required-gate tests below."""
    market = TickerMarketData(
        ticker="GATE", company_name="Gate Test Corp", sector="Technology", current_price=300.0,
        market_cap=30e9, price_to_sales=60.0,  # clears the new >50 extreme bar on its own
        # A measured, normal short interest (5% of float). The short-interest
        # leg earns nothing when short interest was never measured (it used
        # to award +25 "normal short interest" to every company).
        short_percent_of_float=0.05,
    )
    fin = FinancialStatementData(
        ticker="GATE", total_revenue=500e6, operating_income=30e6,
        forward_eps_growth_3yr=0.35,  # robust, NOT decelerating -- no fallback-proxy catalyst
        # Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md
        # adversarial-review follow-up): real, intentional test data -- the
        # comment above and every test using this fixture assumes real 35%
        # growth is being COMPARED against the 15% threshold and found
        # robust, not that growth data is unavailable (both currently
        # produce the same False outcome, but only one is what the tests
        # actually claim to be testing).
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",
        stock_based_compensation=5e6,  # 1% of revenue -- not SBC-dilution-heavy
    )
    return market, fin


def test_valuation_bubble_fails_without_required_peer_premium_gate():
    """Fix-Design Phase 4, Item 3: an extreme, isolated P/S (60x) with NO
    real peer-group data available must NOT qualify as Valuation Bubble --
    the course requires a real premium vs. direct competitors, not a
    standalone multiple. (Catalyst gate is irrelevant here since the peer
    gate alone already disqualifies.)
    """
    market, fin = _extreme_bubble_market_fin()
    result = CategoryClassifier._match_valuation_bubble(market, fin)
    assert result.match_score < 60.0
    assert any("required gate failed" in f.lower() and "direct competitors" in f.lower() for f in result.failing_criteria)


def test_valuation_bubble_fails_without_required_catalyst_gate():
    """Fix-Design Phase 4, Item 3: an extreme P/S (60x) WITH a real peer
    premium but NO concrete catalyst (robust, non-decelerating growth; no
    SBC dilution; no Step 1 archetype) must NOT qualify as Valuation Bubble.
    """
    market, fin = _extreme_bubble_market_fin()
    market.peer_median_ps = 12.0
    market.peer_median_ps_provenance = "SEC_EDGAR_XBRL"  # real peer gate satisfied (60x vs 12x = +400%)
    result = CategoryClassifier._match_valuation_bubble(market, fin)
    assert result.match_score < 60.0
    assert any("required gate failed" in f.lower() and "concrete catalyst" in f.lower() for f in result.failing_criteria)


def test_valuation_bubble_qualifies_with_both_required_gates_real():
    """Positive case: extreme P/S (60x) + real peer premium (60x vs 12x
    real peer median) + a concrete catalyst (growth deceleration + heavy
    SBC dilution) together clear the 60-pt qualifying bar, confirming the
    gates are genuinely REQUIRED (not just optional extra credit) -- a
    company clears the bar only once BOTH real conditions are met, not from
    the extreme P/S alone (see the two failing-gate tests above using the
    exact same P/S=60x base).
    """
    market, fin = _extreme_bubble_market_fin()
    market.peer_median_ps = 12.0
    market.peer_median_ps_provenance = "SEC_EDGAR_XBRL"
    fin.forward_eps_growth_3yr = 0.05  # decelerating
    fin.forward_eps_growth_3yr_provenance = "SEC_EDGAR_XBRL"  # real, intentional test data (Fix-Design Phase 6 gate)
    # The required catalyst gate reads Step 1's archetype (a real downside
    # kill factor here). The growth/SBC signal no longer stands in for a
    # catalyst when no archetype is supplied.
    from src.schemas.archetype import CompanyArchetypeProfile
    bubble_archetype = CompanyArchetypeProfile(
        ticker="GATE", archetype="VALUATION", is_long_candidate=False,
        discovered_kill_factors=["Growth deceleration forces a multiple re-rating"],
    )
    result = CategoryClassifier._match_valuation_bubble(market, fin, bubble_archetype)
    assert result.match_score >= 60.0
    assert any("required gate passed" in m.lower() and "direct competitors" in m.lower() for m in result.matching_criteria)
    assert any("required gate passed" in m.lower() and "concrete catalyst" in m.lower() for m in result.matching_criteria)


def test_valuation_bubble_reuses_step1_archetype_catalyst_when_supplied():
    """Fix-Design Phase 4, Item 3: when a real Step 1 CompanyArchetypeProfile
    IS supplied (the same discovered_catalysts/dominant_catalyst fields
    Factor 16 already reuses -- src/workflows/micro/step_16_catalysts.py::
    evaluate_factor_16_catalysts), the concrete-catalyst gate must use that
    real signal directly rather than falling back to the growth/SBC proxy --
    even when growth is robust (no fallback-proxy signal available).
    """
    from src.schemas.archetype import CompanyArchetypeProfile

    market, fin = _extreme_bubble_market_fin()
    market.peer_median_ps = 12.0
    market.peer_median_ps_provenance = "SEC_EDGAR_XBRL"
    # fin.forward_eps_growth_3yr stays robust (0.35) and SBC stays light --
    # the fallback proxy alone would FAIL the catalyst gate.
    archetype = CompanyArchetypeProfile(
        ticker="GATE",
        archetype="VALUATION",
        is_long_candidate=False,
        discovered_catalysts=["Lock-up expiration forcing insider selling pressure", "Guidance cut expected next quarter"],
    )
    result_no_archetype = CategoryClassifier._match_valuation_bubble(market, fin)
    result_with_archetype = CategoryClassifier._match_valuation_bubble(market, fin, archetype)
    assert result_no_archetype.match_score < 60.0  # fallback proxy alone doesn't clear the gate
    assert result_with_archetype.match_score >= 60.0
    assert any("lock-up expiration" in m.lower() for m in result_with_archetype.matching_criteria)


def test_valuation_bubble_rejects_bullish_long_candidate_catalysts():
    """Fix-Design Phase 4, Item 3 review fix: a real Step 1 archetype that is
    a LONG candidate (is_long_candidate=True, the pydantic default too) with
    genuinely bullish discovered_catalysts (product launch, market expansion)
    must NOT satisfy the REQUIRED concrete-catalyst gate -- those catalysts
    are documented (src/schemas/archetype.py) as forward-looking POSITIVE
    events, i.e. reasons the stock could re-rate UP, not a reason a bubble
    would pop. This is a standalone engineering judgment call specific to
    this gate's own bearish "bubble pop" semantics -- NOT a mirror of Factor
    16's own is_long_candidate handling (src/workflows/micro/step_16_catalysts.py::
    evaluate_factor_16_catalysts), which reads a Long candidate's real
    discovered_catalysts as evidence for the step rather than excluding them;
    Factor 16's direction-agnostic "is there a
    real catalyst signal at all" question differs from this gate's specific
    "is there a real reason the bubble could pop" question. Without this
    check, a company's own bullish growth story could be cited as the reason
    its "bubble" would burst, which is exactly backwards. Growth stays robust and
    non-decelerating and SBC stays light, so the growth/SBC fallback proxy
    would also fail on its own -- confirming the gate genuinely fails, not
    just falls through to the fallback.
    """
    from src.schemas.archetype import CompanyArchetypeProfile

    market, fin = _extreme_bubble_market_fin()
    market.peer_median_ps = 12.0
    market.peer_median_ps_provenance = "SEC_EDGAR_XBRL"  # real peer gate satisfied
    # fin.forward_eps_growth_3yr stays robust (0.35) and SBC stays light --
    # the fallback proxy would fail too, but a real archetype is supplied so
    # the fallback proxy is not even consulted.
    archetype = CompanyArchetypeProfile(
        ticker="GATE",
        archetype="WACHSTUMSWERTE",
        is_long_candidate=True,
        discovered_catalysts=[
            "New flagship product launch expected to drive 40 percent revenue growth",
            "EU market expansion",
        ],
    )
    result = CategoryClassifier._match_valuation_bubble(market, fin, archetype)
    assert result.match_score < 60.0
    assert any("required gate failed" in f.lower() and "concrete catalyst" in f.lower() for f in result.failing_criteria)
    assert not any("required gate passed" in m.lower() and "concrete catalyst" in m.lower() for m in result.matching_criteria)


def test_valuation_bubble_accepts_long_candidate_kill_factors_as_catalyst():
    """Companion positive case: the SAME long-candidate archetype DOES
    satisfy the required catalyst gate when a real discovered_kill_factors
    signal is present (a genuine thesis-invalidation / downside-risk
    condition), even though its discovered_catalysts are purely bullish and
    must be ignored per the direction check above.
    """
    from src.schemas.archetype import CompanyArchetypeProfile

    market, fin = _extreme_bubble_market_fin()
    market.peer_median_ps = 12.0
    market.peer_median_ps_provenance = "SEC_EDGAR_XBRL"
    archetype = CompanyArchetypeProfile(
        ticker="GATE",
        archetype="WACHSTUMSWERTE",
        is_long_candidate=True,
        discovered_catalysts=["New flagship product launch expected to drive 40 percent revenue growth"],
        discovered_kill_factors=["Key customer concentration risk: top client is 45% of revenue and contract is up for renewal"],
    )
    result = CategoryClassifier._match_valuation_bubble(market, fin, archetype)
    assert result.match_score >= 60.0
    assert any("required gate passed" in m.lower() and "concrete catalyst" in m.lower() for m in result.matching_criteria)
    assert any("key customer concentration" in m.lower() for m in result.matching_criteria)


def test_valuation_bubble_peer_gate_checks_all_metrics_not_just_first_available():
    """Fix-Design Phase 4, Item 3 review fix #1: the required peer-premium
    gate (a) must check EVERY real peer-comparable metric with genuine
    SEC_EDGAR_XBRL-provenance peer data available, and use the metric
    showing the LARGEST real premium -- not just whichever metric's peer
    data happened to be checked first in a fixed if/elif chain.

    Concretely: P/S is 10x vs. a real peer median of 12x (-16.7%, NO
    premium -- would fail the gate if checked alone), but EV/EBITDA is 60x
    vs. a real peer median of 15x (+300%, a genuine large premium on the
    very metric that made this company look "extreme" in criterion 1). Both
    peer medians carry real SEC_EDGAR_XBRL provenance. The old if/elif chain
    checked P/S first, found its (no-premium) precondition satisfied, and
    committed to it -- never even looking at the genuinely premium-showing
    EV/EBITDA comparison, incorrectly failing the gate. The fixed logic must
    consider all available real comparisons and pass on the EV/EBITDA
    premium.
    """
    market = TickerMarketData(
        ticker="MULTI", company_name="Multi Metric Corp", sector="Technology", current_price=200.0,
        market_cap=20e9, price_to_sales=10.0,  # NOT extreme alone, and shows NO peer premium
        ev_to_ebitda=60.0,  # clears the extreme bar (>=35) on its own
        peer_median_ps=12.0, peer_median_ps_provenance="SEC_EDGAR_XBRL",       # real, but P/S shows a discount
        peer_median_ev_ebitda=15.0, peer_median_ev_ebitda_provenance="SEC_EDGAR_XBRL",  # real, genuine +300% premium
        short_percent_of_float=0.05,  # measured, normal short interest
    )
    fin = FinancialStatementData(
        ticker="MULTI", total_revenue=2e9, operating_income=100e6,
        forward_eps_growth_3yr=0.05,  # decelerating
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",  # real, intentional test data (Fix-Design Phase 6 gate)
    )
    # The required catalyst gate reads Step 1's archetype (a real downside
    # kill factor here). The growth/SBC signal no longer stands in for a
    # catalyst when no archetype is supplied.
    from src.schemas.archetype import CompanyArchetypeProfile
    bubble_archetype = CompanyArchetypeProfile(
        ticker="MULTI", archetype="VALUATION", is_long_candidate=False,
        discovered_kill_factors=["Growth deceleration forces a multiple re-rating"],
    )
    result = CategoryClassifier._match_valuation_bubble(market, fin, bubble_archetype)
    assert result.match_score >= 60.0
    assert any(
        "required gate passed" in m.lower() and "direct competitors" in m.lower() and "ev/ebitda" in m.lower() and "+300" in m
        for m in result.matching_criteria
    )
    assert not any("required gate failed" in f.lower() and "direct competitors" in f.lower() for f in result.failing_criteria)


@pytest.mark.live
def test_category_classifier_pair_trades_laggard_short():
    """
    Verify severely compressed margins and negative spread, PLUS a real
    identified second (LONG) leg, classifies as Pair Trades Laggard.

    Fix-Design Phase 4, Item 7: this fixture previously used a fictional
    ticker ("LAG", no real cached price history) and left
    fundamentals_data_provenance/peer_median_pe_provenance unset. Both are
    now required for a real PAIR_TRADES_LAGGARD match: (a) the provenance
    fields gate the fundamentals-based distress criteria (the item's own
    default-scoring-bug fix -- see _match_pair_trades_laggard's docstring),
    and (b) the ticker must have real cached price history so a real
    same-sector paired LONG leg can actually be searched for and found (the
    item's own real-second-leg fix). LMT/Industrials as of its real course
    entry date (2021-02-11) is reused here specifically because it is
    already an established real fixture elsewhere in this codebase with a
    verified real qualifying peer, HON (see
    tests/test_factor_scoring_fixes.py::test_factor18_real_hedge_search_finds_lmts_real_strong_peers).
    The distress financials themselves remain the same explicit,
    test-only-synthetic values as before (never fabricated as if fetched --
    just a constructed distress profile), following the same
    "..._provenance" companion convention already established for e.g.
    test_category_classifier_wachstumswerte's revenue_growth_yoy_pct_provenance.
    """
    market = TickerMarketData(
        ticker="LMT",
        company_name="Lockheed Martin",
        sector="Industrials",
        current_price=350.0,
        forward_pe=22.0,
        peer_median_pe=15.0,             # Overpriced vs peers
        peer_median_pe_provenance="SEC_EDGAR_XBRL",
    )
    fin = FinancialStatementData(
        ticker="LMT",
        total_revenue=65e9,
        operating_margin_pct=3.0,        # Thin 3% margin
        historical_10y_operating_margin_median=9.0,
        gross_margin_pct=18.0,
        historical_10y_gross_margin_median=25.0,
        roic_pct=2.5,
        # Fix-Design Phase 6 (open_total_liabilities_gap.md partial-degrade
        # refinement): roic_pct now has its own dedicated
        # "..._provenance" companion field (see models.py); this fixture's
        # roic_pct=2.5 represents real, intentional test data (deliberately
        # producing the -6% spread below), so it must be explicitly marked
        # real -- otherwise it defaults to "UNAVAILABLE" and the new
        # roic_available gate in _match_pair_trades_laggard correctly (but
        # unintentionally, for this fixture) zeroes out the ROIC-WACC
        # spread criterion.
        roic_pct_provenance="SEC_EDGAR_XBRL",
        wacc_pct=8.5,                    # -6% Spread
        total_debt=1.2e9,
        operating_income=1.9e9,
        interest_expense=100e6,
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
    )
    prof = CategoryClassifier.classify(market, fin, as_of_date="2021-02-11")
    assert prof.primary_category == "PAIR_TRADES_LAGGARD"
    assert prof.primary_direction == "SHORT"
    assert prof.confidence_score >= 80.0

    pt_result = next(r for r in prof.short_matches if r.category_id == "PAIR_TRADES_LAGGARD")
    assert pt_result.paired_long_ticker == "HON:XNAS"
    assert pt_result.paired_long_ticker_provenance == "REAL"
    assert pt_result.paired_long_ticker_correlation is not None and pt_result.paired_long_ticker_correlation >= 0.6


@pytest.mark.live
def test_pair_trades_laggard_real_long_leg_search_finds_lmts_real_healthier_peer():
    """
    Fix-Design Phase 4, Item 7: direct unit test of the new real
    paired-long-leg search helper. LMT vs. its real Industrials peers as of
    its real course entry date (2021-02-11) genuinely clears pairs_engine's
    real 0.6 min-correlation threshold against HON, GE, and CAT (see
    test_factor18_real_hedge_search_finds_lmts_real_strong_peers), and HON
    is the highest-correlation candidate that ALSO genuinely outperformed
    LMT's own real trailing price return over the same window (LMT -17.9%
    vs. HON +13.9%) -- so HON is the real identified long leg, a real,
    verifiable finding, not a fabricated one.
    """
    from src.screening.category_classifier import _pair_trades_real_long_leg_search

    ticker, correlation, note = _pair_trades_real_long_leg_search("LMT", "Industrials", "2021-02-11")
    assert ticker == "HON:XNAS"
    assert correlation is not None and correlation >= 0.6
    assert "HON" in note and "LMT" in note


@pytest.mark.live
def test_pair_trades_laggard_fails_outright_when_correlated_peers_are_not_healthier():
    """
    Fix-Design Phase 4, Item 7 -- CRITICAL spec requirement: when real
    same-sector correlated peers exist but NONE of them genuinely
    outperformed the short candidate's own real trailing price return (i.e.
    no real "healthier" peer to serve as the long leg), the match must FAIL
    OUTRIGHT (match_score forced to 0.0), not merely score lower -- even
    when the fundamentals-based distress criteria (1-4) would otherwise
    score very high.

    CAT/Industrials as of 2021-02-11 is a real, verified case of this: its
    real same-sector peers HON/UNP/GE all clear the real correlation
    threshold, but CAT's own real trailing price return (+33.7%) genuinely
    exceeds every one of them, so none qualifies as a real healthier peer.
    """
    market = TickerMarketData(
        ticker="CAT", company_name="Caterpillar", sector="Industrials",
        current_price=180.0, forward_pe=22.0, peer_median_pe=15.0,
        peer_median_pe_provenance="SEC_EDGAR_XBRL",
    )
    fin = FinancialStatementData(
        ticker="CAT", total_revenue=50e9,
        operating_margin_pct=3.0, historical_10y_operating_margin_median=9.0,
        roic_pct=2.5, wacc_pct=8.5, total_debt=1.2e9,
        operating_income=1.5e9, interest_expense=100e6,
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
    )
    result = CategoryClassifier._match_pair_trades_laggard(market, fin, as_of_date="2021-02-11")

    assert result.match_score == 0.0
    assert result.paired_long_ticker is None
    assert result.paired_long_ticker_provenance == "ZERO_QUALIFYING"
    # The distress criteria genuinely fired internally (real, non-fabricated
    # inputs) -- proving the 0.0 comes from the required-gate override, not
    # from the fundamentals also happening to look healthy.
    assert any("Inferior operating margin" in c for c in result.matching_criteria)
    assert any("REQUIRED gate FAILED" in f for f in result.failing_criteria)


def test_pair_trades_laggard_fails_outright_with_no_real_peer_universe():
    """
    Fix-Design Phase 4, Item 7: a sector with no real peer universe mapped
    in SECTOR_PEER_TICKERS cannot support a real long-leg search at all --
    must FAIL OUTRIGHT (never a fabricated pairing), mirroring Factor 18's
    identical NO_SEARCH_UNIVERSE precedent.
    """
    market = TickerMarketData(
        ticker="SOMETICKER", sector="Nonexistent Sector Nobody Maps",
        forward_pe=22.0, peer_median_pe=15.0, peer_median_pe_provenance="SEC_EDGAR_XBRL",
    )
    fin = FinancialStatementData(
        operating_margin_pct=3.0, historical_10y_operating_margin_median=9.0,
        roic_pct=2.5, wacc_pct=8.5, total_debt=1.2e9,
        operating_income=1.5e9, interest_expense=100e6,
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
    )
    result = CategoryClassifier._match_pair_trades_laggard(market, fin, as_of_date="2021-02-11")

    assert result.match_score == 0.0
    assert result.paired_long_ticker is None
    assert result.paired_long_ticker_provenance == "NO_SEARCH_UNIVERSE"


@pytest.mark.live
def test_pair_trades_laggard_zeroed_defaults_no_longer_score_a_perfect_100():
    """
    Fix-Design Phase 4, Item 7 -- direct regression test for the standing
    known-lead bug (surfaced during Items 5-6): a completely unfetched,
    all-pydantic-defaults FinancialStatementData/TickerMarketData pair
    (fundamentals_data_provenance/peer_median_pe_provenance both left at
    their "UNAVAILABLE" defaults) must NOT score a perfect 100 purely from
    zero/unset defaults -- wacc_pct's own non-zero 8.0 default combined with
    roic_pct's 0.0 default previously fabricated a -8.0 "chronic negative
    spread" reading, and the old `market.forward_pe or 15.0` /
    `peer_median_pe or 20.0` fallbacks combined with operating_income's 0.0
    default previously fabricated a "weak coverage" reading, summing to a
    fabricated 100 -- even before the real-second-leg requirement is
    considered at all. Uses LMT/Industrials (a ticker/sector/date combo with
    a real qualifying long leg, see the sibling test above) specifically to
    prove the 0.0 score here comes from the provenance-gating fix itself,
    not merely from the separate required-long-leg gate also failing.
    """
    market = TickerMarketData(ticker="LMT", sector="Industrials")  # forward_pe=None, peer_median_pe_provenance="UNAVAILABLE" (defaults)
    fin = FinancialStatementData()  # fundamentals_data_provenance="UNAVAILABLE" (default) -- nothing real ever fetched
    result = CategoryClassifier._match_pair_trades_laggard(market, fin, as_of_date="2021-02-11")

    assert result.match_score == 0.0
    assert result.match_score != 100.0
    # The real long leg (HON) IS found here (LMT has real cached price
    # history and a real qualifying peer) -- isolating that the 0.0 truly
    # comes from the fundamentals-provenance gate, since the required-leg
    # gate independently passed.
    assert result.paired_long_ticker == "HON:XNAS"
    # Every unmeasured criterion is reported NOT EVALUATED (re-pinned
    # 2026-09-26 from the older "unavailable" wording).
    assert any("not evaluated" in f.lower() for f in result.failing_criteria)


def test_sbc_dilution_and_adjusted_fcf():
    """Verify ScreenerEngine correctly computes SBC dilution and flags adjusted FCF deficits."""
    from src.dal.screener_engine import ScreenerEngine
    
    fin = FinancialStatementData(
        ticker="TECH",
        total_revenue=1000e6,
        free_cash_flow=80e6,             # Looks positive
        stock_based_compensation=120e6,  # SBC exceeds FCF
    )
    res = ScreenerEngine.calculate_sbc_dilution_and_adjusted_fcf(fin)
    assert res["sbc_adjusted_fcf_usd"] == -40e6
    assert res["is_sbc_dilution_heavy"] is True
    assert res["sbc_to_revenue_pct"] == 12.0


def test_short_squeeze_risk_and_borrow_cost():
    """Verify ScreenerEngine flags squeeze risks and high borrow fees."""
    from src.dal.screener_engine import ScreenerEngine
    
    market_squeeze = TickerMarketData(
        ticker="SQZ",
        short_percent_of_float=28.5,     # > 20%
        days_to_cover=9.2,               # > 8d
        borrow_fee_annual_pct=22.0,      # > 15%
    )
    res = ScreenerEngine.calculate_short_squeeze_risk_and_borrow_cost(market_squeeze)
    assert res["is_short_squeeze_risk"] is True
    assert res["is_expensive_borrow"] is True


def test_insider_activity_sentiment():
    """Verify ScreenerEngine evaluates executive cluster buying vs insider dumping.

    Re-pinned 2026-09-26: cluster buying is read off the measured trailing
    3-month dollar aggregate. A trailing-12-month transaction LIST is not a
    3-month figure and is no longer summed into one, so a list alone (with a
    share-count net below the share threshold) flags nothing.
    """
    from src.dal.screener_engine import ScreenerEngine
    from src.dal.models import InsiderTransactionData

    # Cluster Buying case: a measured $500k of buying in the last 3 months.
    market_buy = TickerMarketData(ticker="INS", insider_buying_3m_usd=500_000.0, insider_selling_3m_usd=0.0)
    fin_buy = FinancialStatementData(ticker="INS", insider_net_shares_bought_sold=10000)
    res_buy = ScreenerEngine.calculate_insider_activity_sentiment(market_buy, fin_buy)
    assert res_buy["insider_cluster_buying"] is True
    assert res_buy["insider_dumping"] is False

    # The same $500k as a 12-month transaction list only: no 3-month figure.
    market_list_only = TickerMarketData(
        ticker="INS",
        insider_transactions=[
            InsiderTransactionData(
                filing_date="2026-08-01", insider_name="CEO Smith", relation="CEO", transaction_type="BUY",
                shares_count=10000, price_per_share=50.0, total_value_usd=500000.0,
            )
        ],
    )
    res_list = ScreenerEngine.calculate_insider_activity_sentiment(market_list_only, fin_buy)
    assert res_list["insider_buying_3m_usd"] is None
    assert res_list["insider_cluster_buying"] is False


def test_insider_sentiment_does_not_double_count_aggregate_and_transaction_list():
    """
    Fix-Design Phase 6 (open_insider_form4_data_gap.md) regression: the
    real SEC Form 4 fetch path now populates BOTH market.insider_buying_3m_usd/
    insider_selling_3m_usd (a real trailing-3mo aggregate) AND market.
    insider_transactions (a real trailing-12mo detail list) from the SAME
    underlying data -- previously insider_transactions was always empty
    for every real ticker, so summing both was dead/inert code; it must
    not silently double-count now that both are genuinely populated
    together.
    """
    from src.dal.screener_engine import ScreenerEngine
    from src.dal.models import InsiderTransactionData

    market = TickerMarketData(
        ticker="DBL",
        insider_buying_3m_usd=500000.0,  # the real aggregate figure
        insider_selling_3m_usd=0.0,
        insider_activity_provenance="SEC_EDGAR_FORM4",
        insider_transactions=[
            # The SAME underlying transaction the aggregate above was
            # computed from -- must not be added a second time.
            InsiderTransactionData(
                filing_date="2026-08-01", insider_name="CEO Smith", relation="CEO",
                transaction_type="BUY", shares_count=10000, price_per_share=50.0, total_value_usd=500000.0,
            )
        ],
    )
    fin = FinancialStatementData(ticker="DBL", insider_net_shares_bought_sold=10000, insider_activity_provenance="SEC_EDGAR_FORM4")
    result = ScreenerEngine.calculate_insider_activity_sentiment(market, fin)
    assert result["insider_buying_3m_usd"] == 500000.0, "must not double-count to 1,000,000"
    assert result["insider_activity_available"] is True


def test_insider_sentiment_real_confirmed_quiet_3mo_never_overwritten_by_stale_transaction():
    """
    Adversarial-review finding (open_insider_form4_data_gap.md): an earlier
    version of the double-count fix gated the transaction-list fallback on
    `buy_usd == 0.0 and sell_usd == 0.0` -- but 0.0 is ALSO the real,
    honest trailing-3mo value for an ordinary filer that transacted 4-12
    months ago but not in the real trailing 3 months. That gate let the
    real, confirmed-quiet 0.0 be silently overwritten by an unfiltered sum
    of the full 12-month list, misrepresenting a 9-month-old sale as a real
    trailing-3mo dumping signal. Real fetch data always sets provenance
    alongside the aggregate fields, so this exact real shape (real
    provenance + honest 0.0 + a real but out-of-window transaction) must
    now correctly stay at 0.0, not the stale $2.5M figure.
    """
    from src.dal.screener_engine import ScreenerEngine
    from src.dal.models import InsiderTransactionData

    market = TickerMarketData(
        ticker="STALE",
        insider_buying_3m_usd=0.0,  # real, confirmed: no buying in the real trailing 3mo
        insider_selling_3m_usd=0.0,  # real, confirmed: no selling in the real trailing 3mo either
        insider_activity_provenance="SEC_EDGAR_FORM4",  # real fetch succeeded -- these zeros are confirmed, not "never checked"
        insider_transactions=[
            # A REAL transaction, but from 9 months ago -- correctly
            # excluded from the real trailing-3mo aggregate above, but
            # still present in the real trailing-12mo detail list.
            InsiderTransactionData(
                filing_date="2020-09-01", insider_name="CFO Jones", relation="CFO",
                transaction_type="SELL", shares_count=50000, price_per_share=50.0, total_value_usd=2_500_000.0,
            )
        ],
    )
    fin = FinancialStatementData(ticker="STALE", insider_net_shares_bought_sold=-50000, insider_activity_provenance="SEC_EDGAR_FORM4")
    result = ScreenerEngine.calculate_insider_activity_sentiment(market, fin)
    assert result["insider_selling_3m_usd"] == 0.0, "the real, confirmed-quiet trailing-3mo figure must not be overwritten by a stale 9-month-old transaction"
    assert result["insider_dumping"] is False


def test_dividend_trap_malus():
    """Verify Zinssubstitute applies -50 pt penalty to unfunded debt-financed dividends."""
    from src.screening.category_classifier import CategoryClassifier
    
    market = TickerMarketData(
        ticker="TRAP",
        dividend_yield=0.075,            # 7.5% deceptive yield
        beta=0.70,
    )
    fin_trap = FinancialStatementData(
        ticker="TRAP",
        total_revenue=2e9,
        free_cash_flow=-50e6,            # Negative FCF!
        total_dividends_paid=100e6,      # Paying dividends from debt
        total_dividends_paid_provenance="SEC_EDGAR_XBRL",
        capex=50e6,
    )
    match = CategoryClassifier._match_zinssubstitute(market, fin_trap)
    assert any("CRITICAL RED FLAG: Unfunded Dividend Trap" in f for f in match.failing_criteria)
    assert match.match_score < 50.0


def _zinssubstitute_yield_band_fixture(div_yield_pct: float):
    """
    Fix-Design Phase 4, Item 5 regression fixture: holds FCF-dividend
    coverage (1.33x), CapEx intensity (4.0% of revenue), and defensive
    beta/leverage all fixed at real qualifying levels (contributing a fixed
    75 pts: 35 + 25 + 15) so only the Dividend Yield component (0-25 pts)
    varies across the five real course-cited yield bands (course-pdf-32.pdf
    S3.1, "Zinssubstitute").
    """
    market = TickerMarketData(
        ticker="DIV", company_name="Dividend Corp", sector="Utilities",
        current_price=50.0, dividend_yield=div_yield_pct / 100.0, beta=0.65,
        # Fix-Design Phase 4, Item 5 follow-up (reviewer-flagged provenance
        # gate): real fixtures pair dividend_yield with a real provenance
        # string, matching how data_fetcher.py's actual fetch paths always
        # produce them together -- never a real value with a None/missing
        # provenance, which is the genuinely-unavailable case tested
        # separately below.
        dividend_yield_provenance="REAL_SEC_XBRL_TRAILING_FRACTION",
    )
    fin = FinancialStatementData(
        ticker="DIV", total_revenue=10e9, net_income=1.5e9,
        capital_expenditures=400e6,  # 4.0% of revenue -> passes <= 6.0% tier
        total_dividends_paid=900e6, total_dividends_paid_provenance="SEC_EDGAR_XBRL",  # 1.333x coverage -> passes >= 1.20x tier
        free_cash_flow=1.2e9,
        debt_to_equity_ratio=1.1,
    )
    return market, fin


def test_zinssubstitute_yield_band_8pct_and_above_scores_full():
    """>= 8.0%: real crisis/deep-value tier -- full 25 pts, matches (not fails)."""
    from src.screening.category_classifier import CategoryClassifier
    market, fin = _zinssubstitute_yield_band_fixture(10.0)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert match.match_score == pytest.approx(100.0)  # 35 + 25 + 25 + 15
    assert any("Exceptional bond-substitute yield" in m for m in match.matching_criteria)
    assert not any("yield" in f.lower() for f in match.failing_criteria)


def test_zinssubstitute_yield_band_5_to_8pct_scores_well_but_less_than_top_tier():
    """>= 5.0% (course-stated qualifying minimum), < 8.0%: scores well (20 pts), less than the >=8% tier."""
    from src.screening.category_classifier import CategoryClassifier
    market, fin = _zinssubstitute_yield_band_fixture(6.0)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert match.match_score == pytest.approx(95.0)  # 35 + 25 + 20 + 15
    assert any("Attractive dividend yield" in m for m in match.matching_criteria)
    assert not any("yield" in f.lower() for f in match.failing_criteria)


def test_zinssubstitute_yield_band_4_to_5pct_barely_qualifies():
    """4-5%: 'barely qualifies' per spec -- low marginal credit (8 pts), well below the 5%+ tiers."""
    from src.screening.category_classifier import CategoryClassifier
    market, fin = _zinssubstitute_yield_band_fixture(4.5)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert match.match_score == pytest.approx(83.0)  # 35 + 25 + 8 + 15
    assert any("barely qualifies" in m for m in match.matching_criteria)


def test_zinssubstitute_yield_band_3_to_4pct_is_sell_trigger_not_entry_signal():
    """
    REGRESSION for the actual bug this item fixes: a 3-4% yield is the
    course's explicit SELL trigger (course-pdf-32.pdf S3.1: "...wenn die
    Dividende ... auf 3% bis 4% fällt"), not a qualifying entry signal. The
    yield component must contribute ZERO points and must NOT appear in
    matching_criteria at all -- previously this band (>=3.5%) scored +15 as
    a false "Solid dividend yield" entry signal.
    """
    from src.screening.category_classifier import CategoryClassifier
    market, fin = _zinssubstitute_yield_band_fixture(3.5)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert match.match_score == pytest.approx(75.0)  # 35 + 25 + 0 + 15 -- yield contributes nothing
    assert not any("yield" in m.lower() for m in match.matching_criteria)
    assert any("SELL-trigger zone" in f for f in match.failing_criteria)


def test_zinssubstitute_yield_band_below_3pct_fails():
    """Below 3%: fails, per spec's own 'below fails' wording -- also zero credit."""
    from src.screening.category_classifier import CategoryClassifier
    market, fin = _zinssubstitute_yield_band_fixture(2.0)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert match.match_score == pytest.approx(75.0)  # 35 + 25 + 0 + 15
    assert not any("yield" in m.lower() for m in match.matching_criteria)
    assert any("Sub-3% dividend yield" in f for f in match.failing_criteria)


def test_zinssubstitute_real_sub_1pct_yield_never_scored_as_35pct():
    """
    Regression for a reviewer-found live-data bug in this item's own fix:
    real, genuine sub-1% dividend_yield FRACTIONS (e.g. AAPL's real live
    ~0.35% yield, stored as the genuine fraction 0.0035) must NOT be
    misread as a huge percent. The classifier's dividend_yield input is
    ALWAYS a fraction by DAL convention (src/dal/models.py's
    TickerMarketData.dividend_yield_provenance) -- there is no longer any
    "< 1.0 means fraction, >= 1.0 means already percent" magnitude
    guessing at this call site (see _match_zinssubstitute's div_yield
    comment for why that heuristic was unfixable in principle). Before the
    real fix (normalizing at the data_fetcher.py fetch source instead of
    guessing here), the live (no as_of_date) fetch path fed this exact
    shape of value (yfinance 1.6.0's raw `dividendYield` field for AAPL is
    the bare float 0.35, i.e. ALREADY percent-scale) straight into
    dividend_yield, and the old classifier-side heuristic misread it as a
    35.00% yield, wrongly awarding the >=8% top tier (+25 pts).
    """
    from src.screening.category_classifier import CategoryClassifier
    market, fin = _zinssubstitute_yield_band_fixture(0.35)  # -> dividend_yield=0.0035 (real fraction)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    # Real ~0.35% yield is well below the 3% floor -- must fail, not score
    # the fabricated-looking 35% top tier.
    assert match.match_score == pytest.approx(75.0)  # 35 + 25 + 0 + 15, yield contributes nothing
    assert not any("yield" in m.lower() for m in match.matching_criteria)
    assert any("Sub-3% dividend yield" in f for f in match.failing_criteria)
    assert not any("Exceptional bond-substitute yield" in m for m in match.matching_criteria)


def test_zinssubstitute_unavailable_dividend_yield_never_fabricated_as_zero():
    """
    Regression for a reviewer-found follow-up bug in this item's own fix:
    a genuinely UNAVAILABLE dividend-yield fetch (dividend_yield=None,
    dividend_yield_provenance=None/"UNAVAILABLE") must NOT be silently
    treated as a verified real 0.00% non-payer. Before this fix, the
    dividend-yield leg never checked market.dividend_yield_provenance
    (unlike every sibling category this same Fix-Design effort rebuilt in
    this file, e.g. _match_wachstumswerte's revenue_growth_available gate),
    so an UNAVAILABLE fetch collapsed to the same 0.0 used for a real
    non-payer and got reported in failing_criteria as a fabricated specific
    measurement ("Sub-3% dividend yield: 0.00%") -- a direct violation of
    standing rules 1 (never fabricate) and 4 (check provenance before
    trusting a real-computed value).
    """
    from src.screening.category_classifier import CategoryClassifier

    market = TickerMarketData(
        ticker="DIV", company_name="Dividend Corp", sector="Utilities",
        current_price=50.0, dividend_yield=None, beta=0.65,
        # No dividend_yield_provenance set -- genuinely unavailable, distinct
        # from a real verified 0.0-fraction non-payer.
    )
    fin = FinancialStatementData(
        ticker="DIV", total_revenue=10e9, net_income=1.5e9,
        capital_expenditures=400e6, total_dividends_paid=900e6,
        total_dividends_paid_provenance="SEC_EDGAR_XBRL",
        free_cash_flow=1.2e9, debt_to_equity_ratio=1.1,
    )
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert match.match_score == pytest.approx(75.0)  # 35 + 25 + 0 + 15, yield leg contributes nothing
    assert not any("yield" in m.lower() for m in match.matching_criteria)
    # Honest NOT EVALUATED message, never a fabricated "Sub-3% dividend
    # yield: 0.00%" measurement-style message (the pre-fix behavior).
    assert any("not evaluated" in f.lower() and "yield" in f.lower() for f in match.failing_criteria)
    assert not any("Sub-3% dividend yield: 0.00%" in f for f in match.failing_criteria)
    assert not any(f.startswith("Sub-3%") for f in match.failing_criteria)


def test_real_live_dividend_yield_fraction_normalizes_percent_scale_yfinance_field():
    """
    Fix-Design Phase 4, Item 5 live-data bug fix: data_fetcher.py's
    `_real_live_dividend_yield_fraction` must read yfinance's own
    fraction-scale `trailingAnnualDividendYield` field (never the
    ambiguous, version-fragile `dividendYield` field) so the live fetch
    path always hands CategoryClassifier a genuine fraction, matching the
    as_of_date/backtest path's `compute_trailing_dividend_yield_series`
    convention. Uses real, live-verified yfinance 1.6.0 response shapes
    (AAPL/KO/MO/TSLA `.info` field values captured directly from the live
    API) as the fixture -- not invented numbers.
    """
    from src.dal.data_fetcher import _real_live_dividend_yield_fraction

    # Real AAPL-shaped info: dividendYield=0.35 (percent-scale, ambiguous/
    # buggy if used raw) vs. trailingAnnualDividendYield=0.00339 (real
    # fraction) -- must prefer the real fraction field.
    aapl_info = {"dividendYield": 0.35, "trailingAnnualDividendYield": 0.00339, "currentPrice": 316.08}
    val, prov = _real_live_dividend_yield_fraction(aapl_info, 316.08)
    assert val == pytest.approx(0.00339)
    assert prov == "TODAY_ONLY_YFINANCE_TRAILING_DIVIDEND_YIELD"

    # Real TSLA-shaped info: genuine 0.0 (non-payer) must NOT be treated as unavailable.
    tsla_info = {"dividendYield": None, "trailingAnnualDividendYield": 0.0, "currentPrice": 430.0}
    val, prov = _real_live_dividend_yield_fraction(tsla_info, 430.0)
    assert val == pytest.approx(0.0)
    assert prov == "TODAY_ONLY_YFINANCE_TRAILING_DIVIDEND_YIELD"

    # No trailingAnnualDividendYield at all: falls back to real rate/price, still a genuine fraction.
    fallback_info = {"trailingAnnualDividendRate": 1.05, "currentPrice": 300.0}
    val, prov = _real_live_dividend_yield_fraction(fallback_info, 300.0)
    assert val == pytest.approx(1.05 / 300.0)
    assert prov == "TODAY_ONLY_YFINANCE_DIVIDEND_RATE_OVER_PRICE"

    # Neither real field usable: honest UNAVAILABLE, never a fabricated fraction.
    val, prov = _real_live_dividend_yield_fraction({}, 100.0)
    assert val is None
    assert prov == "UNAVAILABLE"


def _dividend_yield_scale_fixture(dividend_yield_fraction: float, **overrides):
    """
    Fix-Design Phase 6 (open_dividend_yield_scale_inconsistency_gap.md)
    regression fixture: a real dividend payer with enough other real fields
    set to reach step1_classifier.py's dividend-yield checks without an
    earlier branch intercepting first (real FCF>0, real non-STARS EPS
    growth, real non-declining financials, real historical_shares_outstanding
    for the capital-regime check).
    """
    from src.dal.models import TickerMarketData, FinancialStatementData
    market = TickerMarketData(
        ticker="DIVCO", company_name="Dividend Co", sector="Utilities",
        current_price=50.0, dividend_yield=dividend_yield_fraction,
        dividend_yield_provenance="REAL_SEC_XBRL_TRAILING_FRACTION",
        historical_shares_outstanding={"2020-12-31": 100e6, "2021-12-31": 98e6},
    )
    fin = FinancialStatementData(
        ticker="DIVCO", total_revenue=10e9, operating_income=1.5e9, operating_cash_flow=1.8e9,
        free_cash_flow=1.2e9, forward_eps_growth_3yr=0.05,
        forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS", operating_margin_pct=15.0,
        historical_10y_operating_margin_median=10.0, debt_to_equity_ratio=1.0,
        non_gaap_addbacks_pct=2.0, sloan_accrual_ratio=0.02, roic_pct=12.0, wacc_pct=7.0,
        # Step 1's offline classifier reads only measured inputs (2026-09-26).
        fundamentals_data_provenance="SEC_EDGAR_XBRL", roic_pct_provenance="SEC_EDGAR_XBRL",
        wacc_pct_provenance="SEC_EDGAR_XBRL", debt_to_equity_ratio_provenance="SEC_EDGAR_XBRL",
    )
    for k, v in overrides.items():
        if hasattr(market, k):
            setattr(market, k, v)
        else:
            setattr(fin, k, v)
    return market, fin


def test_step1_classifier_cash_cow_fires_for_real_fraction_scale_dividend_yield():
    """
    Regression for open_dividend_yield_scale_inconsistency_gap.md: dividend_yield
    is always a real fraction (e.g. 0.02 == 2%), so comparing it against the
    literal 1.0 threshold made PHASE_3_CASH_COW unreachable via this branch for
    any real payer -- 0.02 > 1.0 is always False.

    Uses financials that would otherwise qualify for PHASE_4_AVERAGE
    (eps_growth_3y_pct <= 4.0, operating_margin_pct below its 10y median) --
    PHASE_3_CASH_COW is ALSO this function's bare final-else fallback, so a
    fixture that doesn't independently qualify for a distinct phase would
    land on CASH_COW either way regardless of whether the dividend-yield
    branch itself works, making the assertion vacuous. Forcing a real
    PHASE_4_AVERAGE-qualifying baseline means the dividend branch, checked
    earlier in the if/elif chain, must genuinely intercept before AVERAGE is
    ever reached for this test to mean anything.
    """
    from src.workflows.step1_classifier import run_step1_classifier
    market, fin = _dividend_yield_scale_fixture(
        0.02,  # 2%, real fraction
        forward_eps_growth_3yr=0.02, operating_margin_pct=5.0, historical_10y_operating_margin_median=10.0,
        # eps_growth_3y_pct is None unless the growth figure is labelled measured.
        forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS",
    )
    profile = run_step1_classifier(market, fin, router=None)
    assert profile.corporate_lifecycle_phase == "PHASE_3_CASH_COW", (
        "a real 2% yield with real positive FCF must intercept via the dividend-yield branch "
        "before falling through to PHASE_4_AVERAGE"
    )


def test_step1_classifier_dividend_yield_below_threshold_does_not_fire_cash_cow():
    """
    Non-regression: a real but sub-1% yield must NOT trigger the dividend-driven
    CASH_COW branch. Uses financials that qualify for PHASE_4_AVERAGE instead
    (eps_growth_3y_pct <= 4.0, operating_margin_pct below its 10y median) so a
    low yield is genuinely distinguishable from the bare `else` fallback,
    which also resolves to PHASE_3_CASH_COW and would otherwise make this
    test pass vacuously regardless of the dividend-yield branch's own logic.
    """
    from src.workflows.step1_classifier import run_step1_classifier
    market, fin = _dividend_yield_scale_fixture(
        0.005,  # 0.5%, real fraction
        forward_eps_growth_3yr=0.02,  # eps_growth_3y_pct is a derived property, not settable directly
        forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS",
        operating_margin_pct=5.0, historical_10y_operating_margin_median=10.0,
    )
    profile = run_step1_classifier(market, fin, router=None)
    assert profile.corporate_lifecycle_phase == "PHASE_4_AVERAGE", (
        "a sub-1% real yield must fall through to PHASE_4_AVERAGE, not be intercepted by the dividend-yield branch"
    )


def test_step1_classifier_dividend_buyback_regime_fires_for_real_fraction_scale_dividend_yield():
    """
    Regression for open_dividend_yield_scale_inconsistency_gap.md: same
    fraction-vs-percent bug in the capital-allocation-regime check
    (threshold 1.5). A real 2% yielder with real historical_shares_outstanding
    and no competing DILUTIVE_CAPITAL_RAISE/DEBT_REDUCTION signal must now
    correctly classify as DIVIDEND_BUYBACK.
    """
    from src.workflows.step1_classifier import run_step1_classifier
    market, fin = _dividend_yield_scale_fixture(0.02)
    profile = run_step1_classifier(market, fin, router=None)
    assert profile.capital_allocation_regime == "DIVIDEND_BUYBACK"


def test_step1_classifier_dividend_yield_below_threshold_does_not_fire_dividend_buyback():
    """Non-regression: a real but sub-1.5% yield must NOT trigger DIVIDEND_BUYBACK via this branch."""
    from src.workflows.step1_classifier import run_step1_classifier
    market, fin = _dividend_yield_scale_fixture(0.01)  # 1.0%, real fraction
    profile = run_step1_classifier(market, fin, router=None)
    assert profile.capital_allocation_regime != "DIVIDEND_BUYBACK"
