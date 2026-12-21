"""
Optionalitaet's position-size ceiling (src/schemas/categories.py,
src/screening/category_classifier.py), and that no category carries a holding
period: the ones it carried until 2026-10-18 were the case studies' (Rule 5).

The category exit triggers these tests also covered went with the backtest
on 2026-10-15 (user decision: the engine is the analysis alone).
"""

import pytest

from src.dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData

# Hand-built fixtures stand for MEASURED data: every value a test supplies is
# labelled with a real source (tests/measured_fixtures.py), since no consumer
# reads an unlabelled number any more. A test that checks an untrusted or
# missing provenance still passes that provenance explicitly and keeps it.
from tests.measured_fixtures import (  # noqa: E402
    measured_market as TickerMarketData,
    measured_fin as FinancialStatementData,
    measured_macro as MacroEconomicData,
)
from src.screening.category_classifier import CategoryClassifier


def _wertzerstoerer_fixture():
    market = TickerMarketData(ticker="BAD", company_name="Value Destroyer Corp", sector="Industrials", current_price=15.0)
    fin = FinancialStatementData(
        ticker="BAD", total_revenue=2e9, operating_income=20e6, ebit=20e6, total_debt=1.8e9,
        debt_to_equity_ratio=3.5, roic_pct=1.2, wacc_pct=7.5,
        # Fix-Design Phase 6 (open_total_liabilities_gap.md partial-degrade
        # refinement, adversarial-review follow-up): _match_wertzerstoerer's
        # ROIC-WACC spread criterion now gates on roic_pct_provenance -- this
        # fixture's roic_pct=1.2 is real, intentional test data, so both
        # provenance fields must be explicitly marked real, mirroring
        # test_category_classifier_wertzerstoerer_short's identical fix in
        # tests/test_screening_categories.py.
        roic_pct_provenance="SEC_EDGAR_XBRL",
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
    )
    return market, fin


def _betting_on_zero_fixture():
    market = TickerMarketData(ticker="FRAUD", company_name="Manipulator SA", sector="Consumer", current_price=25.0, market_cap=500e6)
    fin = FinancialStatementData(
        ticker="FRAUD", total_revenue=300e6, total_assets=400e6, total_liabilities=380e6, total_debt=350e6,
        working_capital=-50e6, retained_earnings=-120e6, operating_income=-40e6, beneish_m_score=-1.20,
    )
    return market, fin


def _valuation_bubble_fixture():
    # Fix-Design Phase 4, Item 3: VALUATION_BUBBLE now requires (not just
    # scores) a real premium vs. the direct peer group -- ev_to_ebitda=65.0
    # against a real (SEC_EDGAR_XBRL-provenance) peer_median_ev_ebitda=18.0
    # is a genuine, extreme ~261% premium, not an isolated multiple -- and a
    # concrete catalyst, satisfied here by the same real growth-deceleration
    # + heavy-SBC-dilution signal this fixture already carried (no archetype
    # supplied, so the honest fallback-proxy catalyst gate applies -- see
    # CategoryClassifier._match_valuation_bubble's docstring).
    market = TickerMarketData(
        ticker="BUB", company_name="Bubble SaaS Corp", sector="Technology", current_price=240.0,
        market_cap=25e9, price_to_sales=28.0, ev_to_ebitda=65.0,
        peer_median_ev_ebitda=18.0, peer_median_ev_ebitda_provenance="SEC_EDGAR_XBRL",
    )
    fin = FinancialStatementData(
        ticker="BUB", total_revenue=900e6, operating_income=40e6, forward_eps_growth_3yr=0.08,
        # Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md
        # adversarial-review follow-up): real, intentional test data --
        # without this, the 8.0% growth-deceleration signal this fixture's
        # own docstring cites is silently gated to unavailable, leaving
        # only the (still-passing) SBC-dilution signal to satisfy the
        # criterion, which is not what the docstring claims is being tested.
        forward_eps_growth_3yr_provenance="SEC_EDGAR_XBRL",
        non_gaap_addbacks_pct=30.0, stock_based_compensation=180e6, roic_pct=3.0, wacc_pct=8.0,
    )
    return market, fin


def _pair_trades_laggard_fixture():
    # Fix-Design Phase 4, Item 7: this fixture previously used a fictional
    # ticker ("LAG", no real cached price history) and left
    # fundamentals_data_provenance/peer_median_pe_provenance unset. Both are
    # now required for a real PAIR_TRADES_LAGGARD match -- (a) the
    # provenance fields gate the fundamentals-based distress criteria (the
    # item's own default-scoring-bug fix), and (b) the ticker must have real
    # cached price history so a real same-sector paired LONG leg can
    # actually be found (the item's own real-second-leg fix). LMT/Industrials
    # as of its real course entry date (2021-02-11) is reused here -- same
    # fixture change, same rationale, as
    # tests/test_screening_categories.py::test_category_classifier_pair_trades_laggard_short.
    market = TickerMarketData(
        ticker="LMT", company_name="Lockheed Martin", sector="Industrials", current_price=350.0,
        forward_pe=22.0, peer_median_pe=15.0, peer_median_pe_provenance="SEC_EDGAR_XBRL",
    )
    fin = FinancialStatementData(
        ticker="LMT", total_revenue=65e9, operating_margin_pct=3.0, historical_10y_operating_margin_median=9.0,
        gross_margin_pct=18.0, historical_10y_gross_margin_median=25.0, roic_pct=2.5, wacc_pct=8.5, total_debt=1.2e9,
        operating_income=1.9e9, interest_expense=100e6, fundamentals_data_provenance="SEC_EDGAR_XBRL",
    )
    return market, fin


def _zinssubstitute_fixture():
    # Fix-Design Phase 4, Item 5: forward_pe/peer_median_pe and the real
    # operating-economics fields below are set to real, non-degenerate,
    # positive values (not left at PAIR_TRADES_LAGGARD's zero/default
    # fallbacks) so this fixture doesn't ALSO coincidentally max out the
    # unrelated, already-queued (out-of-scope) PAIR_TRADES_LAGGARD default-
    # scoring gap and tie ZINSSUBSTITUTE's real score -- see
    # tests/test_screening_categories.py::test_category_classifier_zinssubstitute
    # for the same fix and the full citation of that separate gap.
    market = TickerMarketData(
        ticker="DIV", company_name="Dividend Corp", sector="Utilities", current_price=50.0,
        dividend_yield=0.058,
        # Fix-Design Phase 4, Item 5 follow-up (reviewer-flagged provenance
        # gate): pair the real dividend_yield with a real provenance string.
        dividend_yield_provenance="REAL_SEC_XBRL_TRAILING_FRACTION",
        beta=0.65, forward_pe=15.0, peer_median_pe=22.0,
    )
    fin = FinancialStatementData(
        ticker="DIV", total_revenue=10e9, net_income=1.5e9, capital_expenditures=400e6,
        total_dividends_paid=900e6, total_dividends_paid_provenance="SEC_EDGAR_XBRL",
        free_cash_flow=1.2e9, debt_to_equity_ratio=1.1,
        operating_income=2.5e9, operating_margin_pct=25.0, historical_10y_operating_margin_median=22.0,
        roic_pct=12.0, wacc_pct=7.0,
    )
    return market, fin


def test_optionalitaet_recommended_max_position_pct_differentiates_strong_vs_weak():
    """
    Fix-Design Phase 4, Item 9: OPTIONALITAET's real over-sizing WARNING
    SIGNAL (CategoryMatchResult.optionalitaet_recommended_max_position_pct)
    must differentiate a strong, well-capitalized real catalyst play from a
    weak one carrying real elevated bankruptcy risk -- both from real
    inputs already computed by _match_optionalitaet (final match_score,
    debt_to_equity_ratio, operating_cash_flow), never fabricated.
    """
    strong_market = TickerMarketData(
        ticker="OPT1", company_name="Strong Optionality Corp", sector="Healthcare",
        current_price=15.0, market_cap=800e6,
    )
    strong_fin = FinancialStatementData(
        ticker="OPT1", debt_to_equity_ratio=0.2, clinical_trials_count=5, patent_citations_count=30,
        research_and_development=40e6, total_revenue=100e6, cash_and_equivalents=200e6, operating_cash_flow=10e6,
    )
    strong = CategoryClassifier._match_optionalitaet(strong_market, strong_fin)

    weak_market = TickerMarketData(
        ticker="OPT2", company_name="Weak Optionality Corp", sector="Healthcare",
        current_price=2.0, market_cap=50e6,
    )
    weak_fin = FinancialStatementData(
        ticker="OPT2", debt_to_equity_ratio=2.5, clinical_trials_count=0, patent_citations_count=0,
        research_and_development=1e6, total_revenue=20e6, cash_and_equivalents=2e6, operating_cash_flow=-5e6,
    )
    weak = CategoryClassifier._match_optionalitaet(weak_market, weak_fin)

    assert strong.optionalitaet_position_sizing_provenance == "ENGINEERING_JUDGMENT_THRESHOLD"
    assert weak.optionalitaet_position_sizing_provenance == "ENGINEERING_JUDGMENT_THRESHOLD"
    assert strong.optionalitaet_recommended_max_position_pct is not None
    assert weak.optionalitaet_recommended_max_position_pct is not None
    # Real differentiation: the weaker, critically-distressed candidate gets
    # a materially smaller recommended ceiling than the fortress-balance-
    # sheet, real-catalyst-pipeline candidate.
    assert strong.optionalitaet_recommended_max_position_pct > weak.optionalitaet_recommended_max_position_pct
    # Deliberately below the course's own literal 5% Kernposition floor
    # (course-pdf-32.pdf) even at a perfect match score -- see docstring.
    assert strong.optionalitaet_recommended_max_position_pct <= 3.0
    assert weak.optionalitaet_recommended_max_position_pct < 1.0


def test_optionalitaet_position_sizing_fields_default_unavailable_for_other_categories():
    """The new OPTIONALITAET-only fields must stay at their honest
    UNAVAILABLE/None defaults for every other category (established
    provenance-gated companion-field pattern, e.g. asset_play_sotp_provenance)."""
    market, fin = _zinssubstitute_fixture()
    result = CategoryClassifier._match_zinssubstitute(market, fin)
    assert result.optionalitaet_recommended_max_position_pct is None
    assert result.optionalitaet_position_sizing_provenance == "UNAVAILABLE"


def _optionalitaet_qualifying_fixture(ticker="OPTX", altman_z_override=None):
    """Real OPTIONALITAET-qualifying fundamentals (mirrors
    test_category_classifier_optionalitaet's own real fixture shape in
    tests/test_screening_categories.py: fortress balance sheet, D/E <=
    0.5; active clinical/patent catalyst pipeline; real R&D/cash cushion).

    `altman_z_override`, when given, forces the real Altman Z-Score via
    `altman_z_components` -- a real override path
    `FinancialStatementData.altman_z_score`'s own property already supports
    (see src/dal/models.py) -- rather than via the raw total_assets/
    working_capital/retained_earnings inputs the property would otherwise
    derive it from, so a fixture can move ONLY the real Altman signal
    without disturbing every other derived ratio (default total_assets=0.0
    makes the property fall back to a flat 3.7, i.e. no real distress
    signal, when not overridden).
    """
    market = TickerMarketData(
        ticker=ticker, company_name="Optionality Biotech", sector="Healthcare",
        industry="Biotechnology", current_price=20.0, market_cap=800e6,
    )
    fin_kwargs = dict(
        ticker=ticker, total_revenue=50e6, research_and_development=10e6,
        cash_and_equivalents=150e6, debt_to_equity_ratio=0.2,
        clinical_trials_count=5, patent_citations_count=20,
        roic_pct=8.0, wacc_pct=8.0, beneish_m_score=-2.5,
        # Step 1's offline classifier reads only measured inputs (2026-09-26).
        roic_pct_provenance="SEC_EDGAR_XBRL", wacc_pct_provenance="SEC_EDGAR_XBRL",
        fundamentals_data_provenance="SEC_EDGAR_XBRL", beneish_m_score_provenance="REAL_8_VARIABLE",
    )
    if altman_z_override is not None:
        fin_kwargs["altman_z_components"] = {"z_score": altman_z_override}
    fin = FinancialStatementData(**fin_kwargs)
    return market, fin


def test_no_category_carries_a_holding_period():
    """The course's category overview (course-pdf-32 S3.10) gives buy and close
    conditions, not durations; the day counts that stood in the classifier came
    from the case studies (Rule 5 plan, item 1c)."""
    from src.schemas.categories import StockCategorizationProfile
    assert "max_holding_days_category" not in StockCategorizationProfile.model_fields
    assert not hasattr(CategoryClassifier, "_HOLDING_DAYS")

