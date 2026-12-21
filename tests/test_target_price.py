"""
Tests for src/analytics/target_price.py -- the real target-price and CRV
resolver built for Fix-Design Phase 2 ("Valuation spine").

The final test in this file (test_all_three_crv_sites_agree) is the exact
gate the Fix Design document specifies for this phase: "assert all three CRV
computations are numerically identical for a given ticker/date -- the single
test that would have caught the original defect." Before this phase, up to
four independent CRV values could exist for the same ticker/date (a fixed
3.75/3.0 percentage formula in step1_classifier.py, a separate abs()-based
recomputation in verification.py's Point 21, Factor 15's own disconnected
local flat-growth DCF, and the real ATR-gated backtest CRV used only during
simulation). This test proves the three analysis-time sites now collapse to
one real computation.
"""

import pytest

from src.dal.data_fetcher import DataFetcher
from src.analytics.target_price import resolve_target_price, resolve_crv
from src.workflows.step1_classifier import run_step1_classifier
from src.workflows.verification import evaluate_point_21_crv


@pytest.fixture(scope="module")
def fetcher():
    return DataFetcher(use_cache=False)


@pytest.mark.live
def test_resolve_target_price_never_uses_the_deleted_case_study_sotp_table(fetcher):
    """LMT gets no memorised SOTP target -- it resolves like any other ticker.

    This used to assert that LMT's target came from CASE_STUDY_SOTP_PROFILES, a
    hand-written segment table for three case-study tickers, labelled
    "SOTP_CASE_STUDY_FIXTURE" (LMT's Factor 15 once scored 8 against Homm's 8
    entirely on it). The table is deleted (2026-09-26) and SOTPEngine values
    only real reported segments, which no fetcher supplies for LMT. So the
    target is either a measured one (DCF, own-history P/E band, peer multiple)
    or None -- never the fixture.
    """
    market = fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    result = resolve_target_price("LMT", "2021-02-11", market, fin)
    if result is not None:
        assert result.source != "SOTP_CASE_STUDY_FIXTURE"
        assert result.sotp_result is None
        assert result.target_price > 0


def test_resolve_target_price_does_not_rederive_shares_or_use_schema_defaults():
    """No measured share count -> no DCF; an unmeasured median/peer P/E is not
    a multiple to price off. The old resolver re-derived shares as
    market_cap / price (exactly 1e8 when the cap had been built as price * 1e8)
    or revenue * 1.5 / price, and used WACC `or 7.5`."""
    from src.dal.models import TickerMarketData, FinancialStatementData
    market = TickerMarketData(ticker="X", current_price=50.0, market_data_provenance="YAHOO_PRICE_HISTORY",
                              market_cap=5e9, trailing_pe=20.0)  # a cap with no share count behind it
    fin = FinancialStatementData(total_revenue=1e9, operating_margin_pct=10.0, gross_margin_pct=40.0,
                                 fundamentals_data_provenance="SEC_EDGAR_XBRL")
    assert resolve_target_price("X", "2021-06-15", market, fin) is None
    # A real median P/E behind its provenance does price the band.
    market.historical_5y_median_pe = 25.0
    market.valuation_history_provenance = "SEC_EDGAR_XBRL"
    res = resolve_target_price("X", "2021-06-15", market, fin)
    assert res is not None and res.source == "HISTORICAL_PE_BAND" and res.target_price == 62.5
    # No measured price -> no target at all.
    market.market_data_provenance = "UNAVAILABLE"
    assert resolve_target_price("X", "2021-06-15", market, fin) is None


def test_the_dcf_reason_names_the_first_missing_input_before_the_currency():
    """Statements that were not read have no currency to compare. The reason Factor 15
    is given used to be "the statements are not in the price's currency" for them, a
    mismatch nobody had measured; and a currency not recorded is not one that differs."""
    from src.analytics.target_price import currency_mismatch_reason, dcf_unavailable_reason
    from src.dal.models import TickerMarketData, FinancialStatementData
    market = TickerMarketData(ticker="X", current_price=50.0, market_data_provenance="YAHOO_PRICE_HISTORY",
                              shares_outstanding=1e8, shares_outstanding_provenance="SEC_EDGAR_XBRL",
                              trading_currency="EUR")
    unread = FinancialStatementData()
    assert unread.amounts_currency is None
    assert dcf_unavailable_reason("X", "2020-06-30", market, unread) == (
        "the company's statements were not measured at the date")
    no_wacc = FinancialStatementData(total_revenue=1e9, fundamentals_data_provenance="YFINANCE_FALLBACK")
    assert dcf_unavailable_reason("X", "2020-06-30", market, no_wacc).startswith("no WACC")
    assert currency_mismatch_reason(no_wacc, market) == (
        "the statements' currency was not recorded, so their amounts cannot be set against the price")
    no_wacc.amounts_currency = "JPY"
    assert currency_mismatch_reason(no_wacc, market) == "the statements are in JPY, the price in EUR"
    no_wacc.amounts_currency = "EUR"
    assert currency_mismatch_reason(no_wacc, market) == ""


@pytest.mark.live
def test_resolve_target_price_falls_through_to_dcf_for_non_preset_tickers(fetcher):
    """AAPL has no SOTP preset -- must fall through to a real DCF, not a fake single-segment SOTP."""
    market = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    fin = fetcher.fetch_financial_statements("AAPL:XNAS", as_of_date="2021-06-15")
    result = resolve_target_price("AAPL", "2021-06-15", market, fin)
    assert result is not None
    assert result.source == "DCF"
    assert result.dcf_result is not None


@pytest.mark.live
def test_resolve_target_price_two_different_tickers_get_different_targets(fetcher):
    """Direct regression test against the original sin this phase fixes: target price must be a real, differentiated number, not a fixed percentage of current price identical in shape for every ticker."""
    market_a = fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    fin_a = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    market_b = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    fin_b = fetcher.fetch_financial_statements("AAPL:XNAS", as_of_date="2021-06-15")
    result_a = resolve_target_price("LMT", "2021-02-11", market_a, fin_a)
    result_b = resolve_target_price("AAPL", "2021-06-15", market_b, fin_b)
    assert result_a is not None and result_b is not None
    # Old behavior: target was always exactly current_price * 1.45 for any LONG.
    assert round(result_a.target_price / market_a.current_price, 4) != 1.45
    assert round(result_b.target_price / market_b.current_price, 4) != 1.45


@pytest.mark.live
def test_resolve_crv_direction_aware_reward_clamping(fetcher):
    """When the real target sits below current price for a LONG, reward must clamp to a small floor (near-zero CRV) rather than reporting a nonsensical positive upside via abs()."""
    from src.analytics.target_price import compute_crv_ratio
    # The clamping itself, on the one shared formula: target below price for a
    # LONG -> reward floored, CRV near zero (and the mirror case for a SHORT).
    assert compute_crv_ratio(10.0, 9.0, 8.0, "LONG") < 0.1
    assert compute_crv_ratio(10.0, 11.0, 12.0, "SHORT") < 0.1
    # End to end on CCJ: since 2026-09-26 a CRV exists only when every input
    # is measured (CCJ, an IFRS filer, may lack e.g. a gross-profit tag or a
    # quarterly EPS series), so None is an honest outcome here, not a failure.
    market = fetcher.fetch_market_data("CCJ:XNYS", as_of_date="2021-08-11")
    fin = fetcher.fetch_financial_statements("CCJ:XNYS", as_of_date="2021-08-11")
    result = resolve_crv("CCJ", "2021-08-11", market, fin, "LONG")
    if result is not None and result.target_price < market.current_price:
        assert result.crv_ratio < 0.1


@pytest.mark.live
def test_all_three_crv_sites_agree(fetcher):
    """
    THE Fix-Design Phase 2 gate: resolve_crv's own crv_ratio,
    run_step1_classifier's resulting archetype.crv_ratio, and
    evaluate_point_21_crv's calculated_output must be numerically identical
    for the same real ticker/date -- proving the three analysis-time CRV
    sites are now one real computation, not three independently-fabricated
    or independently-recomputed ones.
    """
    ticker, as_of_date = "LMT:XNYS", "2021-02-11"
    market = fetcher.fetch_market_data(ticker, as_of_date=as_of_date)
    fin = fetcher.fetch_financial_statements(ticker, as_of_date=as_of_date)

    direct = resolve_crv(ticker, as_of_date, market, fin, "LONG")
    assert direct is not None

    archetype = run_step1_classifier(market, fin, as_of_date=as_of_date)
    assert archetype.crv_ratio == direct.crv_ratio

    # Point 21 is authored by the qualitative layer; the double stands in for
    # it (the CRV arithmetic compared here is the engine's own, not the model's).
    from tests.measuring_router import MeasuringRouter
    point21 = evaluate_point_21_crv(market, fin, archetype=archetype, router=MeasuringRouter())
    point21_crv = point21.calculated_metrics[0].calculated_output
    assert point21_crv == archetype.crv_ratio
    assert point21_crv == direct.crv_ratio
