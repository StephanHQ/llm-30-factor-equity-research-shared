"""
Unit and Integration Tests for Masterclass Financial Modeling & Valuation Engines.
Tests:
1. 10-Year Discounted Cash Flow (DCF / FCFF) Schedule & Sensitivity Matrix.
2. Granular Sum-of-the-Parts (SOTP) Segment Valuation.
3. 10-Competitor Multi-Ratio Benchmarking Matrix.
4. Joel Greenblatt Magic Formula Screening Table.
5. Cash Burn & Dilution Runway Engine.
6. Commodity Mineral Reserve Net Asset Value (NAV) Engine.
"""

import pytest
from src.analytics.dcf_engine import DCFEngine, DCFValuationResult
from src.analytics.sotp_engine import SOTPEngine, SOTPValuationResult
from src.analytics.peer_matrix_engine import PeerMatrixEngine, PeerBenchmarkingMatrix
from src.analytics.conditional_models import (
    GreenblattScreenEngine,
    GreenblattScreenResult,
    CashBurnEngine,
    CashBurnRunwayResult,
    CommodityNAVEngine,
    CommodityReserveNAVResult,
)


def test_dcf_engine_10y_schedule_lmt():
    """Test 10-year DCF schedule generation and sensitivity grid for Lockheed Martin."""
    res = DCFEngine.build_10y_schedule(
        ticker="LMT",
        current_price=340.43,
        shares_outstanding=280000000.0,
        base_revenue=65400000000.0,
        base_ebit_margin_pct=13.5,
        base_gross_margin_pct=32.0,
        initial_revenue_growth_pct=5.5,
        terminal_revenue_growth_pct=2.5,
        wacc_pct=5.5,
        terminal_growth_pct=2.0,
        # Test inputs: every one is a required argument with no default now.
        effective_tax_rate_pct=21.0,
        capex_to_revenue_pct=3.5,
        da_to_revenue_pct=3.2,
        nwc_change_to_revenue_pct=0.5,
        total_debt=12500000000.0,
        cash_and_equivalents=3200000000.0,
        valuation_date="2021-02-11",
    )
    assert res is not None

    assert len(res.projections_10y) == 10
    assert res.projections_10y[0].year_index == 1
    assert res.projections_10y[-1].year_index == 10
    assert res.cumulative_pv_explicit_fcf > 0
    assert res.terminal_value > 0
    assert res.implied_fair_value_per_share > 340.43  # Confirmed upside
    assert len(res.sensitivity_wacc_steps) == 5
    assert len(res.sensitivity_growth_steps) == 5
    assert len(res.sensitivity_fair_values) == 5


def test_sotp_engine_values_supplied_segments_and_nothing_else():
    """SOTP is a sum over REAL reported segments, or nothing.

    This used to assert Lockheed's four segments and a ~550 USD fair value, both
    from a hand-written case-study segment table (deleted 2026-09-26). Kept: a
    multi-segment schedule is valued and aggregated correctly. Pinned now: with
    no segments supplied there is no SOTP -- for LMT exactly as for any ticker --
    and a segment valued on EV/EBITDA must carry its own EBITDA.
    """
    balance = dict(current_price=340.43, shares_outstanding=280000000.0,
                   total_debt=12500000000.0, cash_and_equivalents=3200000000.0,
                   total_revenue=65400000000.0, total_operating_income=8600000000.0,
                   valuation_date="2021-02-11")
    assert SOTPEngine.evaluate_sotp(ticker="LMT", **balance) is None
    assert SOTPEngine.evaluate_sotp(ticker="ZZZZ", **balance) is None

    # Segment figures are in millions (test data, not any company's).
    segments = [
        {"segment_name": "Alpha", "revenue": 40000.0, "operating_margin_pct": 12.0,
         "valuation_metric_type": "EV_EBITDA", "assigned_peer_multiple": 11.0, "ebitda": 6000.0},
        {"segment_name": "Beta", "revenue": 25000.0, "operating_margin_pct": 10.0,
         "valuation_metric_type": "EV_EBIT", "assigned_peer_multiple": 14.0},
    ]
    res = SOTPEngine.evaluate_sotp(ticker="ZZZZ", custom_segments=segments, **balance)
    assert res is not None
    assert [s.segment_name for s in res.segments] == ["Alpha", "Beta"]
    # 6000 x 11 + (25000 x 10%) x 14 = 66000 + 35000
    assert res.total_segment_enterprise_value == 101000.0
    assert res.net_debt == 9300.0  # (12.5bn - 3.2bn) in millions
    assert res.implied_sotp_fair_value_per_share == round((101000.0 - 9300.0) * 1e6 / 280000000.0, 2)
    assert res.segment_provenance.startswith("Reported")

    no_ebitda = [dict(segments[0]), segments[1]]
    del no_ebitda[0]["ebitda"]
    assert SOTPEngine.evaluate_sotp(ticker="ZZZZ", custom_segments=no_ebitda, **balance) is None, \
        "EV/EBITDA on a segment with no EBITDA would need an invented one"


def test_peer_matrix_engine_uses_only_supplied_peers():
    """Peer medians come from real peer rows the caller supplies, or not at all.

    This used to assert Lockheed's six hand-written peers and their median
    (a case-study table, deleted 2026-09-26); any other ticker got invented
    "PEER-1"/"PEER-2" rows. Kept: the target row carries exactly the multiples
    passed in, and supplied peers produce a median and a discount. Pinned now:
    with no peers there are no peer rows, no medians and no discount, and the
    target row is not padded with values nobody measured.
    """
    kwargs = dict(sector="Industrials", industry="Aerospace & Defense", current_forward_pe=14.0, current_trailing_pe=14.0,
                  current_pb=15.7, current_ps=1.5, current_ev_ebitda=10.3,
                  valuation_date="2021-02-11")
    matrix: PeerBenchmarkingMatrix = PeerMatrixEngine.build_peer_matrix(
        target_ticker="LMT", target_company_name="Lockheed Martin Corp", **kwargs)

    assert [p.ticker for p in matrix.peers] == ["LMT"]
    target_row = matrix.peers[0]
    assert target_row.is_target_company and target_row.forward_pe == 14.0
    assert target_row.ev_to_ebitda == 10.3
    for unmeasured in ("ev_to_sales", "price_to_fcf", "operating_margin_pct", "roic_pct"):
        assert getattr(target_row, unmeasured) is None, unmeasured
    assert matrix.median_trailing_pe is None and matrix.target_pe_discount_pct is None
    assert matrix.peer_set_provenance == "UNAVAILABLE"
    assert "UNAVAILABLE" in matrix.matrix_summary

    other = PeerMatrixEngine.build_peer_matrix(
        target_ticker="ZZZZ", target_company_name="Lockheed Martin Corp", **kwargs)
    assert other.model_dump(exclude={"target_ticker", "peers", "matrix_summary"}) == \
        matrix.model_dump(exclude={"target_ticker", "peers", "matrix_summary"})
    assert [p.model_dump(exclude={"ticker"}) for p in other.peers] == \
        [p.model_dump(exclude={"ticker"}) for p in matrix.peers]

    # Test data, not any company's multiples.
    supplied = PeerMatrixEngine.build_peer_matrix(
        target_ticker="LMT", target_company_name="Lockheed Martin Corp",
        peer_rows=[{"ticker": "P1", "company_name": "Peer One", "trailing_pe": 20.0},
                   {"ticker": "P2", "company_name": "Peer Two", "trailing_pe": 16.0},
                   {"ticker": "LMT", "company_name": "duplicate of the target", "trailing_pe": 99.0}],
        peer_set_provenance="TEST_SUPPLIED", **kwargs)
    assert [p.ticker for p in supplied.peers] == ["LMT", "P1", "P2"]
    assert supplied.median_trailing_pe == 18.0, "the median is over the peers, never the target"
    # Compared on the trailing P/E, the multiple the peers are measured on (2026-10-18).
    assert supplied.target_pe_discount_pct == round((14.0 - 18.0) / 18.0 * 100.0, 1)
    assert supplied.peer_set_provenance == "TEST_SUPPLIED"

    # Peer rows without a stated source are not used.
    unsourced = PeerMatrixEngine.build_peer_matrix(
        target_ticker="LMT", target_company_name="Lockheed Martin Corp",
        peer_rows=[{"ticker": "P1", "company_name": "Peer One", "trailing_pe": 20.0}], **kwargs)
    assert len(unsourced.peers) == 1 and unsourced.median_trailing_pe is None


def test_greenblatt_screen_engine_ranks_only_against_supplied_peers():
    """The company's own Greenblatt measures are computed; a RANK needs real peers.

    This used to assert Lockheed ranked in the top two of a hand-written peer
    table (deleted 2026-09-26); any other ticker was ranked against invented
    "PEER-1"/"Sector Peer A" rows, and missing inputs became 5.0 / 15.0, or
    8.2 / 24.5 when out of range. Kept: earnings yield and return on capital are
    computed from the inputs, and a supplied peer table is ranked. Pinned now:
    no peers means no rank and no pass/fail, and a missing input is None.
    """
    res: GreenblattScreenResult = GreenblattScreenEngine.evaluate_greenblatt_screen(
        target_ticker="LMT",
        target_company_name="Lockheed Martin Corp",
        ebit=8600000000.0,
        enterprise_value=105000000000.0,
        working_capital=4200000000.0,
        net_fixed_assets=6800000000.0,
    )
    assert res.target_earnings_yield_pct == round(8.6 / 105.0 * 100.0, 1)
    assert res.target_return_on_capital_pct == round(8.6 / (4.2 + 6.8) * 100.0, 1)
    assert res.screening_rows == [] and res.total_peers_screened == 0
    assert res.target_combined_rank is None and res.is_magic_formula_pass is None
    assert res.peer_set_provenance == "UNAVAILABLE"
    assert "UNAVAILABLE" in res.summary_verdict

    missing = GreenblattScreenEngine.evaluate_greenblatt_screen(
        target_ticker="ZZZZ", target_company_name="Z", ebit=8600000000.0,
        enterprise_value=0.0, working_capital=None, net_fixed_assets=6800000000.0)
    assert missing.target_earnings_yield_pct is None
    assert missing.target_return_on_capital_pct is None

    # Test data, not any company's figures.
    ranked = GreenblattScreenEngine.evaluate_greenblatt_screen(
        target_ticker="LMT", target_company_name="Lockheed Martin Corp",
        ebit=8600000000.0, enterprise_value=105000000000.0,
        working_capital=4200000000.0, net_fixed_assets=6800000000.0,
        peer_rows=[{"ticker": "P1", "company_name": "Peer One", "earnings_yield_pct": 4.0, "roc_pct": 20.0},
                   {"ticker": "P2", "company_name": "Peer Two", "earnings_yield_pct": 3.0,
                    "return_on_capital_pct": 12.0}],
        peer_set_provenance="TEST_SUPPLIED")
    assert ranked.total_peers_screened == 3
    assert ranked.target_combined_rank == 1 and ranked.is_magic_formula_pass is True
    assert [r.ticker for r in ranked.screening_rows] == ["LMT", "P1", "P2"]

    too_small = GreenblattScreenEngine.evaluate_greenblatt_screen(
        target_ticker="LMT", target_company_name="Lockheed Martin Corp",
        ebit=8600000000.0, enterprise_value=105000000000.0,
        working_capital=4200000000.0, net_fixed_assets=6800000000.0,
        peer_rows=[{"ticker": "P1", "earnings_yield_pct": 4.0, "roc_pct": 20.0}],
        peer_set_provenance="TEST_SUPPLIED")
    assert too_small.target_combined_rank is None, "1 of 2 is not a screening result"


def test_cash_burn_engine_distressed_short():
    """Test cash burn runway and dilution calculation for distressed short candidates."""
    res = CashBurnEngine.evaluate_runway(
        ticker="OTLY",
        cash_and_equivalents=120000000.0,
        annual_operating_cash_flow=-160000000.0,
        annual_capex=80000000.0,
        market_cap=1200000000.0,
    )
    assert res is not None

    assert res.annual_fcf_burn == 240000000.0
    assert res.cash_runway_months == 6.0  # 120 / 240 * 12 = 6 months
    assert res.is_liquidity_distressed is True
    assert res.projected_dilution_pct == 30.0  # (2 x 240 - 120) / 1200

    # Not burning cash: no finite runway is None, never the old 999.0 sentinel.
    positive = CashBurnEngine.evaluate_runway(
        ticker="X", cash_and_equivalents=120e6, annual_operating_cash_flow=200e6,
        annual_capex=80e6, market_cap=1.2e9)
    assert positive.cash_runway_months is None and positive.is_liquidity_distressed is False
    # A missing input, or a market cap that leaves dilution undefined, is no
    # result -- dilution used to read 0.0% whenever the market cap was 0.
    for missing in ({"cash_and_equivalents": None}, {"annual_capex": None},
                    {"market_cap": None}, {"market_cap": 0.0}):
        kwargs = dict(ticker="X", cash_and_equivalents=120e6, annual_operating_cash_flow=-160e6,
                      annual_capex=80e6, market_cap=1.2e9)
        kwargs.update(missing)
        assert CashBurnEngine.evaluate_runway(**kwargs) is None, missing


def test_commodity_nav_engine_ccj():
    """Test mineral reserve net asset value model for Cameco."""
    res = CommodityNAVEngine.evaluate_reserve_nav(
        ticker="CCJ",
        commodity_name="Uranium (U3O8)",
        reserves_volume=429000000.0,
        reserves_unit="lbs",
        current_spot_price=32.50,
        incentive_price=65.00,
        production_cost=25.00,
        shares_outstanding=397000000.0,
        net_debt=500000000.0,
        discount_rate_pct=8.0,
        mine_life_years=20.0,
    )
    assert res is not None

    assert res.total_inground_gross_value_incentive == 429000000.0 * 65.00
    # Explicit discounting replaced a fixed 30% "haircut": (429M / 20) lbs a
    # year x (65 - 25) $/lb, as a 20-year annuity at 8%, less net debt.
    annuity = (1.0 - 1.08 ** -20.0) / 0.08
    expected = round((429000000.0 / 20.0 * 40.0 * annuity - 500000000.0) / 397000000.0, 2)
    assert res.net_asset_value_per_share == expected
    # No discount rate or mine life (or no net debt) -> no NAV, not a default.
    assert CommodityNAVEngine.evaluate_reserve_nav(
        ticker="CCJ", commodity_name="Uranium (U3O8)", reserves_volume=429000000.0,
        reserves_unit="lbs", current_spot_price=32.50, incentive_price=65.00,
        production_cost=25.00, shares_outstanding=397000000.0, net_debt=500000000.0) is None


def test_dcf_dynamic_macro_haircut():
    """Test dynamic macro risk penalty and conservative tactical price target."""
    res = DCFEngine.build_10y_schedule(
        ticker="LMT",
        current_price=340.43,
        shares_outstanding=280000000.0,
        base_revenue=65400000000.0,
        base_ebit_margin_pct=13.5,
        base_gross_margin_pct=38.0,
        # Test inputs, passed explicitly: the engine has no defaults for them.
        initial_revenue_growth_pct=6.0,
        terminal_revenue_growth_pct=2.5,
        wacc_pct=7.5,
        terminal_growth_pct=2.0,
        effective_tax_rate_pct=21.0,
        capex_to_revenue_pct=3.5,
        da_to_revenue_pct=3.2,
        nwc_change_to_revenue_pct=0.5,
        total_debt=0.0,
        cash_and_equivalents=0.0,
        factor_8_cost_score=5.0,
        factor_9_gov_score=5.0,
        valuation_date="2021-02-11",
    )
    assert res is not None

    assert res.implied_fair_value_per_share > 500.0
    assert res.macro_discount_pct > 0.0  # Dynamic macro haircut applied
    assert res.conservative_macro_target_price < res.implied_fair_value_per_share
    assert res.conservative_macro_target_price > 340.43


# Complete set of test inputs for the honest-degradation tests below (test
# data, not any company's). Amounts in raw units.
_DCF_TEST_INPUTS = dict(
    ticker="ZZZZ", current_price=50.0, shares_outstanding=100e6,
    base_revenue=2000e6, base_ebit_margin_pct=12.0, base_gross_margin_pct=40.0,
    initial_revenue_growth_pct=5.0, terminal_revenue_growth_pct=2.0,
    wacc_pct=8.0, terminal_growth_pct=2.0, effective_tax_rate_pct=25.0,
    capex_to_revenue_pct=4.0, da_to_revenue_pct=3.0, nwc_change_to_revenue_pct=10.0,
    total_debt=500e6, cash_and_equivalents=200e6, valuation_date="2020-06-30",
)

_DCF_OPERATING_INPUTS = [
    "base_revenue", "base_ebit_margin_pct", "base_gross_margin_pct",
    "initial_revenue_growth_pct", "terminal_revenue_growth_pct", "wacc_pct",
    "effective_tax_rate_pct", "capex_to_revenue_pct", "da_to_revenue_pct",
    "nwc_change_to_revenue_pct",
]


@pytest.mark.parametrize("name", _DCF_OPERATING_INPUTS)
def test_dcf_has_no_default_for_any_company_input(name):
    """These used to default to 30.0 / 6.0 / 2.5 / 7.5 / 21.0 / 3.5 / 3.2 / 0.5
    (and debt/cash to 0.0), so every caller's schedule was built on the same
    typed-in company. Omitting one is now an error; passing None is no DCF."""
    kwargs = {k: v for k, v in _DCF_TEST_INPUTS.items() if k != name}
    with pytest.raises(TypeError):
        DCFEngine.build_10y_schedule(**kwargs)
    if name != "base_gross_margin_pct":  # display only: test_dcf_without_a_gross_margin_...
        assert DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, name: None}) is None


def test_dcf_without_a_gross_margin_values_the_company_the_same_and_leaves_its_display_rows_empty():
    """The gross margin only splits revenue into COGS, gross profit and SG&A
    for the schedule's display; no cash flow uses it. A filer that tags no
    gross profit (P&G, Caterpillar) used to get no DCF (2026-10-16)."""
    with_gm = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=5)
    without = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "base_gross_margin_pct": None}, forecast_years=5)
    assert with_gm is not None and without is not None
    assert without.enterprise_value == with_gm.enterprise_value
    assert without.implied_fair_value_per_share == with_gm.implied_fair_value_per_share
    assert [r.free_cash_flow_to_firm for r in without.projections_10y] == \
        [r.free_cash_flow_to_firm for r in with_gm.projections_10y]
    row = without.projections_10y[0]
    assert row.cogs is None and row.gross_profit is None and row.gross_margin_pct is None and row.sga is None
    assert "operating margin 12.0% held at its base (no gross margin measured; no cash flow uses it)" in \
        without.model_assumptions_summary
    assert "gross margin 40.0% and operating margin 12.0%, both held at their base" in with_gm.model_assumptions_summary


def test_the_terminal_year_reinvests_at_least_what_it_depreciates():
    """A perpetuity grows the last year's cash flow forever; a depreciation
    surplus over capex in it (a trough year's 15.7% against 2.6% for a miner
    with its largest mine idle) was capitalised for ever until 2026-10-17."""
    inputs = {**_DCF_TEST_INPUTS, "capex_to_revenue_pct": 2.0, "da_to_revenue_pct": 5.0}
    res = DCFEngine.build_10y_schedule(**inputs, forecast_years=5)
    last = res.projections_10y[-1]
    # Year 5's FCFF keeps the measured ratios; the terminal year replaces the
    # 3-point D&A surplus: 2,374.75m x 3% = 71.24m less.
    assert last.capex == pytest.approx(2374.75 * 0.02, abs=0.06) and last.depreciation_amortization > last.capex
    surplus = 2374.749 * 0.03
    assert res.terminal_year_fcf == pytest.approx((last.free_cash_flow_to_firm - surplus) * 1.02, abs=0.1)
    assert res.terminal_value == pytest.approx(res.terminal_year_fcf / 0.06, abs=0.1)
    assert "in the terminal year capex is raised to 5.0% of revenue, its D&A" in res.model_assumptions_summary
    # The grid's centre cell is the headline value under the same terminal year.
    assert res.sensitivity_fair_values[2][2] == res.implied_fair_value_per_share
    # The floor is depreciation where the caller measured it -- D&A less the
    # amortization of acquired intangibles, which no capex replaces.
    floored = DCFEngine.build_10y_schedule(**inputs, forecast_years=5, terminal_capex_floor_pct=3.0,
                                           terminal_capex_floor_basis="its D&A less the amortization of intangibles")
    assert floored.terminal_year_fcf == pytest.approx(
        (last.free_cash_flow_to_firm - 2374.749 * 0.01) * 1.02, abs=0.1)
    assert "capex is raised to 3.0% of revenue, its D&A less the amortization of intangibles" in \
        floored.model_assumptions_summary
    below = DCFEngine.build_10y_schedule(**inputs, forecast_years=5, terminal_capex_floor_pct=1.5)
    assert below.terminal_year_fcf == pytest.approx(last.free_cash_flow_to_firm * 1.02, abs=0.1)
    # Capex at or above D&A: the terminal year is the last year's, grown.
    plain = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=5)
    assert plain.terminal_year_fcf == pytest.approx(plain.projections_10y[-1].free_cash_flow_to_firm * 1.02, abs=0.1)
    assert "raised to its D&A" not in plain.model_assumptions_summary


def test_dcf_names_its_tax_basis_only_when_it_is_not_the_effective_rate():
    plain = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS)
    noted = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, tax_basis="the statutory rate its tax note states")
    assert ", tax 25.0%. " in plain.model_assumptions_summary
    assert ", tax 25.0% (the statutory rate its tax note states). " in noted.model_assumptions_summary
    assert noted.enterprise_value == plain.enterprise_value


def test_dcf_debt_cash_and_terminal_growth_are_required():
    for name in ("total_debt", "cash_and_equivalents", "terminal_growth_pct"):
        with pytest.raises(TypeError):
            DCFEngine.build_10y_schedule(**{k: v for k, v in _DCF_TEST_INPUTS.items() if k != name})
    with pytest.raises(ValueError):
        DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "terminal_growth_pct": None})


def test_dcf_uses_the_inputs_it_is_given_unclamped():
    """The gross margin used to be floored at 5% and the schedule's year labels
    and tax/capex/D&A/NWC ratios came from defaults. Pinned: what goes in is
    what the schedule carries."""
    res = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "base_gross_margin_pct": 2.0})
    y1 = res.projections_10y[0]
    assert y1.calendar_year == 2020
    assert y1.gross_margin_pct == 2.0
    assert y1.effective_tax_rate_pct == 25.0
    assert y1.revenue == 2100.0  # 2000M x 1.05
    assert y1.capex == round(2100.0 * 0.04, 1)
    assert y1.depreciation_amortization == round(2100.0 * 0.03, 1)
    assert y1.working_capital_change == round(2100.0 * 0.10 * 0.05, 1)
    assert res.currency is None and "currency UNAVAILABLE" in res.model_assumptions_summary


def test_dcf_missing_bridge_inputs_leave_their_outputs_none():
    """No share count -> no per-share value; no debt or cash -> no net debt,
    equity or per-share value; no price -> no upside. Each used to print as
    0.0 (or, for debt and cash, silently default to 0.0)."""
    no_shares = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "shares_outstanding": None})
    assert no_shares.enterprise_value is not None and no_shares.implied_equity_value is not None
    assert no_shares.implied_fair_value_per_share is None and no_shares.upside_downside_pct is None
    assert no_shares.sensitivity_fair_values == [] and no_shares.conservative_macro_target_price is None
    assert "share count was UNAVAILABLE" in no_shares.macro_discount_rationale

    no_debt = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "total_debt": None})
    assert no_debt.enterprise_value is not None
    assert no_debt.net_debt is None and no_debt.implied_equity_value is None
    assert no_debt.implied_fair_value_per_share is None

    no_price = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "current_price": None})
    assert no_price.implied_fair_value_per_share is not None
    assert no_price.upside_downside_pct is None and no_price.current_share_price is None


def test_dcf_terminal_value_is_undefined_when_wacc_is_not_above_growth():
    """WACC used to be floored at 2% and terminal growth clipped to 0.5pp below
    it (while the summary printed the unclipped rate), so a perpetuity the
    formula cannot define still got a value."""
    res = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "wacc_pct": 1.5})
    assert res.terminal_value is None and res.enterprise_value is None
    assert res.implied_fair_value_per_share is None
    assert "terminal value is undefined" in res.macro_discount_rationale

    ok = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, "wacc_pct": 2.5})
    # Grid WACC steps 1.0..4.0 vs growth 1.5..2.5: undefined cells are None, not 0.0.
    assert ok.sensitivity_fair_values[0] == [None] * 5
    assert all(v is not None for v in ok.sensitivity_fair_values[-1])


# THE FORECAST HORIZON (2026-10-16). Homm's theory recommends "eine mittlere
# Frist (circa drei bis fuenf Jahre)" for the cash-flow forecast
# (course-pdf-11.pdf p.7); the schedule forecast ten years, fixed.

def _enterprise_value_by_hand(inputs, years):
    """The schedule's definition, written out once more: revenue compounds at a
    growth rate that falls in equal steps from the initial to the terminal
    revenue growth between year 1 and the last year; FCFF = EBIT x (1 - tax) +
    D&A - capex - NWC/revenue x revenue x growth; each year discounted from its
    middle, the Gordon terminal value from the end of the last year."""
    wacc, g = inputs["wacc_pct"] / 100, inputs["terminal_growth_pct"] / 100
    g0, g1 = inputs["initial_revenue_growth_pct"], inputs["terminal_revenue_growth_pct"]
    revenue, pv, fcff = inputs["base_revenue"] / 1e6, 0.0, 0.0
    for t in range(1, years + 1):
        growth = (g0 + (g1 - g0) * (t - 1) / (years - 1)) / 100
        revenue *= 1 + growth
        fcff = (revenue * inputs["base_ebit_margin_pct"] / 100 * (1 - inputs["effective_tax_rate_pct"] / 100)
                + revenue * (inputs["da_to_revenue_pct"] - inputs["capex_to_revenue_pct"]) / 100
                - revenue * inputs["nwc_change_to_revenue_pct"] / 100 * growth)
        pv += fcff / (1 + wacc) ** (t - 0.5)
    return pv + fcff * (1 + g) / (wacc - g) / (1 + wacc) ** years


def test_dcf_horizon_default_is_the_old_ten_year_schedule(monkeypatch):
    from src.analytics.dcf_engine import DEFAULT_FORECAST_YEARS
    monkeypatch.delenv("HOMM_DCF_FORECAST_YEARS", raising=False)
    res = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS)
    assert res.forecast_years == DEFAULT_FORECAST_YEARS == len(res.projections_10y)
    assert res == DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=DEFAULT_FORECAST_YEARS)
    if DEFAULT_FORECAST_YEARS == 10:
        # The text every step saw before the horizon became a parameter.
        assert res.model_assumptions_summary.startswith("10-Year DCF Model for ZZZZ: ")
        assert "Cumulative 10Y PV of FCFF = " in res.model_assumptions_summary


@pytest.mark.parametrize("years", [3, 5, 10])
def test_dcf_horizon_sets_the_rows_the_fade_and_the_terminal_discounting(years):
    res = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=years)
    rows = res.projections_10y
    assert res.forecast_years == years and [r.year_index for r in rows] == list(range(1, years + 1))
    assert [r.calendar_year for r in rows] == list(range(2020, 2020 + years))
    # The fade reaches the terminal revenue growth in the last forecast year, whatever its length.
    assert rows[0].revenue_growth_pct == 5.0 and rows[-1].revenue_growth_pct == 2.0
    assert [r.discount_period for r in rows] == [t - 0.5 for t in range(1, years + 1)]
    assert res.pv_terminal_value == pytest.approx(res.terminal_value / 1.08 ** years, abs=0.01)
    assert res.enterprise_value == pytest.approx(_enterprise_value_by_hand(_DCF_TEST_INPUTS, years), abs=0.01)
    assert res.model_assumptions_summary.startswith(f"{years}-Year DCF Model for ZZZZ: ")
    assert f"Cumulative {years}Y PV of FCFF = " in res.model_assumptions_summary
    # The grid's centre cell is the headline value: both discount the terminal
    # value over the same horizon.
    assert res.sensitivity_fair_values[2][2] == res.implied_fair_value_per_share


def test_dcf_five_years_by_hand():
    """One schedule worked through as plain arithmetic, apart from the helper
    above. Growth 5.0, 4.25, 3.5, 2.75, 2.0%; revenue 2,100.00 / 2,189.25 /
    2,265.87 / 2,328.19 / 2,374.75m; FCFF = revenue x (12% x 0.75 + 3% - 4%)
    - revenue x 10% x growth = 157.50 / 165.84 / 173.34 / 179.85 / 185.23m."""
    res = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=5)
    assert [r.revenue for r in res.projections_10y] == pytest.approx(
        [2100.0, 2189.25, 2265.87, 2328.19, 2374.75], abs=0.06)
    assert [r.free_cash_flow_to_firm for r in res.projections_10y] == pytest.approx(
        [157.50, 165.84, 173.34, 179.85, 185.23], abs=0.06)
    # At 8% from mid-year: 151.55 + 147.76 + 143.00 + 137.38 + 131.01.
    assert res.cumulative_pv_explicit_fcf == pytest.approx(710.70, abs=0.01)
    # Terminal value 185.23 x 1.02 / 0.06 = 3,148.92m; over 1.08^5, 2,143.10m.
    assert res.terminal_value == pytest.approx(3148.92, abs=0.01)
    assert res.pv_terminal_value == pytest.approx(2143.10, abs=0.01)
    # Less net debt of 300m (500m debt, 200m cash), over 100m shares.
    assert res.implied_fair_value_per_share == pytest.approx(25.54, abs=0.01)


def test_dcf_horizon_switch_and_its_refusals(monkeypatch):
    from src.analytics.dcf_engine import dcf_forecast_years
    monkeypatch.setenv("HOMM_DCF_FORECAST_YEARS", "5")
    assert dcf_forecast_years() == 5
    assert DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS).forecast_years == 5
    # An explicit horizon outranks the switch.
    assert len(DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=7).projections_10y) == 7
    for bad in ("1", "0", "31", "five"):
        monkeypatch.setenv("HOMM_DCF_FORECAST_YEARS", bad)
        with pytest.raises(ValueError):
            DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS)
    monkeypatch.delenv("HOMM_DCF_FORECAST_YEARS")
    with pytest.raises(ValueError):
        DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=1)


def test_rollup_ma_arbitrage_engine():
    """Test serial acquirer M&A multiple arbitrage and EBITDA accretion model."""
    from src.analytics.conditional_models import RollUpMAArbitrageEngine, RollUpMAArbitrageResult

    res = RollUpMAArbitrageEngine.evaluate_ma_arbitrage(
        ticker="M8G",
        company_name="Media and Games Invest",
        parent_ev_ebitda=12.0,
        target_acquisition_ev_ebitda=5.0,
        annual_reinvestment_budget_usd=100e6,
        base_ebitda_usd=50e6,
    )
    assert res is not None

    assert res.multiple_arbitrage_spread == 7.0  # 12.0 - 5.0
    assert res.ebitda_accretion_per_100m_deployed == 20.0  # 100 / 5.0
    assert res.instant_value_created_per_100m == 140.0  # (20 * 12) - 100
    assert res.post_deal_roi_on_capital_pct == 140.0  # 140%
    # 3 years x ($100M / 5.0x) against the supplied $50M base EBITDA.
    assert res.projected_3y_ebitda_expansion_pct == 120.0

    # The expansion used to be stated against a base EBITDA the engine invented
    # (2.5x the EBITDA acquired per year), and missing multiples defaulted to
    # 12.0x / 5.0x. Every input is now the caller's, or there is no result.
    assert RollUpMAArbitrageEngine.evaluate_ma_arbitrage(
        ticker="M8G", company_name="Media and Games Invest", parent_ev_ebitda=12.0,
        target_acquisition_ev_ebitda=5.0, annual_reinvestment_budget_usd=100e6) is None
    assert RollUpMAArbitrageEngine.evaluate_ma_arbitrage(
        ticker="M8G", company_name="Media and Games Invest") is None
    assert RollUpMAArbitrageEngine.evaluate_ma_arbitrage(
        ticker="M8G", company_name="Media and Games Invest", parent_ev_ebitda=0.0,
        target_acquisition_ev_ebitda=5.0, annual_reinvestment_budget_usd=100e6,
        base_ebitda_usd=50e6) is None


def test_a_small_company_is_valued_on_the_same_scale_as_a_large_one():
    """The DCF used to guess its input scale: amounts above 1e6 read as
    currency units, smaller ones as already in millions -- so a company with
    revenue under a million was valued a millionfold too high. Scaling every
    amount and the share count by the same factor must leave the per-share
    value where it was (2026-10-06)."""
    big = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS)
    k = 1e-5   # revenue 20,000, debt 5,000, cash 2,000, 1,000 shares
    small = DCFEngine.build_10y_schedule(**{**_DCF_TEST_INPUTS, **{
        f: _DCF_TEST_INPUTS[f] * k for f in ("base_revenue", "total_debt", "cash_and_equivalents",
                                               "shares_outstanding")}})
    assert big is not None and small is not None
    assert small.implied_fair_value_per_share == pytest.approx(big.implied_fair_value_per_share, rel=1e-3)


def test_every_dcf_amount_is_in_millions_and_says_so():
    res = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS)
    assert res is not None and res.amounts_scale == "millions"
    assert res.total_debt == 500.0 and res.cash_and_equivalents == 200.0, "debt and cash were in units beside them"
    assert res.net_debt == pytest.approx(res.total_debt - res.cash_and_equivalents)
    assert res.projections_10y[0].revenue == pytest.approx(2000.0 * 1.05, rel=1e-6)
    assert res.shares_outstanding == 100e6, "a count of shares"
    assert "m, PV of Terminal Value" in res.model_assumptions_summary


def test_conditional_models_import_on_their_own(tmp_path):
    """src/analytics/conditional_models imported src.dal at module level, and
    src.dal's package __init__ leads back to it through src/schemas/report.py:
    any entry point importing it first failed (2026-10-06)."""
    import os
    import subprocess
    import sys
    env = {**os.environ, "AI_STOCK_ANALYST_CACHE_DIR": str(tmp_path)}
    res = subprocess.run([sys.executable, "-c", "import src.analytics.conditional_models"],
                         capture_output=True, text=True, env=env, cwd=os.path.dirname(os.path.dirname(__file__)))
    assert res.returncode == 0, res.stderr[-600:]


def test_dcf_takes_a_growth_and_a_margin_path_year_by_year():
    """For a step's own scenario (router.step_tools.dcf_valuation, 2026-10-17)."""
    res = DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=3,
                                       revenue_growth_path=[10.0, 0.0, -5.0], ebit_margin_path=[12.0, 10.0, 8.0])
    rows = res.projections_10y
    assert [r.revenue_growth_pct for r in rows] == [10.0, 0.0, -5.0]
    assert [r.operating_margin_pct for r in rows] == [12.0, 10.0, 8.0]
    assert rows[0].revenue == 2200.0 and rows[1].revenue == 2200.0 and rows[2].revenue == 2090.0
    assert "revenue growth by year 10.0%, 0.0%, -5.0%" in res.model_assumptions_summary
    assert "operating margin by year 12.0%, 10.0%, 8.0%" in res.model_assumptions_summary
    with pytest.raises(ValueError):
        DCFEngine.build_10y_schedule(**_DCF_TEST_INPUTS, forecast_years=3, revenue_growth_path=[1.0, 2.0])
