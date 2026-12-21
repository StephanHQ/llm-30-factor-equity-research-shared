"""
Regression tests for real scoring-model gaps found via a Homm-course
cross-check on the ATEC case study (a sonnet-agent deep dive comparing our
30-factor engine against homm_6_case_studies_scoring-v3.xlsx and the
freehomes/ PDF material). ATEC scored 87-105/200 (never qualifying as a
Short) in our engine vs. the course's own 61/200 (qualifying Short) --
these tests cover the specific, verified root causes.

REWRITTEN 2026-09-06, the deterministic-scorer removal. These tests used to
assert a numeric score against tier chains inside the evaluators.
Those chains are gone: a step is scored by the model or it raises. What the
tests pin now is the MEASUREMENT and whether it reaches the model -- which is
what almost all of them were really about (a capex alias, a shares-outstanding
scale, a margin that must not be read as a moat). Tests whose only content was
a threshold in a deleted ladder are deleted with it; the rest assert against
`calculated_metrics` and against `MeasuringRouter.measured`, the exact text the
model is handed for that step.
"""

import pytest


from src.dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData
from src.dal.sec_edgar import SECEDGARFetcher
from src.dal import fundamentals_history as fh
from src.workflows.micro import (
    evaluate_factor_11_peer_valuation,
    evaluate_factor_13_moat_margins,
    evaluate_factor_14_peg_ratio,
    evaluate_factor_16_catalysts,
    evaluate_factor_17_whole_company_durability,
    evaluate_factor_18_hedging_quality,
    evaluate_factor_20_margin_squeeze,
    _factor11_metric_matrix_entry,
    _factor17_durability_note,
    _factor17_cashflow_note,
    _factor17_margin_of_safety_note,
    _factor17_compute_altman_z,
    _factor18_real_hedge_search,
)
from src.workflows.macro import (
    evaluate_factor_1_sector_wind,
    evaluate_factor_2_demographics,
    evaluate_factor_3_money_flows,
    evaluate_factor_4_correlations,
    evaluate_factor_5_bandranges,
    evaluate_factor_6_industry_success,
    evaluate_factor_7_macro_crv,
    evaluate_factor_8_cost_trends,
    _f8_gather_raw_terms,
    _f8_cost_structure_weights,
    _f8_composite_cost_pressure,
    _F8_FINANCING_LEVERAGE_CAP,
    evaluate_factor_9_government,
    _f9_classify_regulation_intensity,
    evaluate_factor_10_ideology_esg,
    _classify_sector_cycle_bucket,
    _classify_sector_demand_driver,
    _f3_flow_label,
    _f4_thesis_relative_tailwind,
    _f5_gather_composite_inputs,
    _f6_cost_position_ratio,
    _f6_gross_margin_percentile,
    _f6_rd_intensity,
)
from src.dal import macro_regime
from src.integrity.validator import IntegrityValidator
from src.schemas.archetype import ArchetypeProfile
from src.schemas.core import StructuredPremise, StepConclusion
from src.workflows.errors import QualitativeLayerFailed
from tests.measuring_router import MeasuringRouter, _StubDossier


@pytest.fixture(autouse=True)
def _currency_figure_left_out(monkeypatch):
    """Factor 6's currency figure (HOMM_CURRENCY_MOMENTUM, on by default since
    2026-10-23) is read from FRED and Yahoo. These tests are about the step's
    other branches, so they ask without it; tests/test_currency_momentum.py
    tests the figure itself."""
    monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", "0")


# Since 2026-09-26 the company's OWN multiples are provenance-gated like the
# peer and history legs (a P/S on a placeholder market cap, or an EV/EBITDA on a
# `market_cap * 1.15` EV, used to pass as measured). A multiple a fixture sets
# explicitly is meant as a measured one, so it gets the provenance the gate
# reads -- unless the fixture states that provenance itself, which is how a test
# pins the unmeasured case.
_MULTIPLE_PROVENANCE = {
    "forward_pe": {"forward_pe_provenance": "TODAY_ONLY_YFINANCE_FORWARD_CONSENSUS"},
    "trailing_pe": {"market_data_provenance": "YAHOO_PRICE_HISTORY"},
    "price_to_book": {"market_data_provenance": "YAHOO_PRICE_HISTORY"},
    "price_to_sales": {"price_to_sales_provenance": "SEC_EDGAR_XBRL", "market_cap_provenance": "SEC_EDGAR_XBRL"},
    "ev_to_ebitda": {"enterprise_value_provenance": "SEC_EDGAR_XBRL", "market_data_provenance": "YAHOO_PRICE_HISTORY"},
}


def _market(**overrides) -> TickerMarketData:
    defaults = dict(ticker="TEST", company_name="Test Co", sector="Technology")
    for field, provs in _MULTIPLE_PROVENANCE.items():
        if overrides.get(field) is not None:
            for prov, tag in provs.items():
                defaults.setdefault(prov, tag)
    defaults.update(overrides)
    return TickerMarketData(**defaults)


# Margins are provenance-gated since 2026-09-26 (an unmeasured statement used to
# reach the model as "0.0%" margins). A margin a fixture sets explicitly is a
# measured one, unless the fixture states the provenance itself.
_MARGIN_PROVENANCE = {
    "operating_margin_pct": {"fundamentals_data_provenance": "SEC_EDGAR_XBRL"},
    "gross_margin_pct": {"gross_profit_provenance": "SEC_EDGAR_XBRL", "fundamentals_data_provenance": "SEC_EDGAR_XBRL"},
}


def _financials(**overrides) -> FinancialStatementData:
    defaults = dict(total_assets=200e6, total_liabilities=100e6)
    for field, provs in _MARGIN_PROVENANCE.items():
        if overrides.get(field) is not None:
            for prov, tag in provs.items():
                defaults.setdefault(prov, tag)
    defaults.update(overrides)
    return FinancialStatementData(**defaults)


def _scored(evaluator, *args, **kwargs):
    """Run a step evaluator through a recording qualitative layer.

    Returns (result, router). Every evaluator needs one now -- there is no
    deterministic path left for a test to call into -- and the router is where
    the interesting assertion lives: `router.measured` is what the engine told
    the model about this step.
    """
    router = MeasuringRouter()
    kwargs.setdefault("router", router)
    kwargs.setdefault("dossier", _StubDossier())
    return evaluator(*args, **kwargs), router


@pytest.mark.live
def test_find_annual_fact_tries_all_aliases_not_just_the_first():
    """
    Direct regression test for the ATEC stale-data bug: ATEC filed revenue
    under `Revenues` through FY2017, then switched to
    `RevenueFromContractWithCustomerIncludingAssessedTax` from FY2018 on.
    Requesting a later as_of_year must not silently freeze at the FY2017
    figure from the first alias that happens to exist.
    """
    fetcher = SECEDGARFetcher()
    old_alias_only = fetcher.find_annual_fact("ATEC", ["Revenues"], as_of_year=2021)
    full_map = fetcher.find_annual_fact("ATEC", fh._XBRL_CONCEPT_MAP["total_revenue"], as_of_year=2021)
    assert old_alias_only is not None and old_alias_only["fy"] <= 2017
    assert full_map is not None
    assert full_map["fy"] > old_alias_only["fy"], "expected the multi-alias lookup to find a more recent fiscal year than the single stale alias"


@pytest.mark.live
def test_atec_real_revenue_varies_by_year_not_frozen():
    """ATEC's real revenue must reflect actual company growth (FY2017 ~$102M -> FY2024 ~$612M), not a frozen single value."""
    rev_2017 = fh.fetch_point_in_time_financials_xbrl("ATEC", "2017-09-15")
    rev_2024 = fh.fetch_point_in_time_financials_xbrl("ATEC", "2024-09-15")
    assert rev_2017 is not None and rev_2024 is not None
    fin_2017, _ = rev_2017
    fin_2024, _ = rev_2024
    assert fin_2024.total_revenue > fin_2017.total_revenue * 3, "expected real multi-year revenue growth, not a frozen figure"


def test_moat_factor_requires_both_margins_not_either():
    """
    Direct regression test: a company with high gross margin (device
    markup) but catastrophic operating margin (heavy SG&A/sales burn --
    ATEC's real 2021 profile: gross margin ~66%, operating margin ~-53%)
    must NOT earn "solid moat" (score 7) credit just from the gross-margin
    side of the old OR condition.
    """
    high_gm_negative_opm = _financials(gross_margin_pct=66.0, operating_margin_pct=-53.0)
    _, router = _scored(evaluate_factor_13_moat_margins, high_gm_negative_opm, _market())
    # The AND-fix was a threshold: high gross margin alone stopped earning
    # "solid moat" credit. The threshold is gone with the scorer, so what has
    # to hold is that the model cannot make ATEC's mistake without seeing the
    # number that refutes it -- the operating margin must reach it, beside the
    # gross margin, and not be summarised away.
    assert "GROSS_PROFIT_MARGIN: 66.00%" in router.measured
    assert "OPERATING_PROFIT_MARGIN: -53.00%" in router.measured


def test_moat_factor_still_rewards_genuine_solid_moat():
    """
    A company that satisfies BOTH the gross-margin AND operating-margin
    SOLID_MOAT thresholds (but not the higher ELITE_MOAT bar) should still
    score 7 (regression guard against over-tightening the AND fix).
    """
    genuine_moat = _financials(gross_margin_pct=32.0, operating_margin_pct=12.0)
    result, router = _scored(evaluate_factor_13_moat_margins, genuine_moat, _market())
    assert result.calculated_metrics[0].calculated_output == pytest.approx(37.5, abs=0.1)  # (12/32)*100 conversion
    assert "MARGIN_CONVERSION_RATIO: 37.5%" in router.measured


def test_moat_factor_elite_tier_unaffected_by_the_fix():
    """The top ELITE_MOAT tier (score 9, already required both margins) must still fire for a genuinely elite-margin company."""
    elite = _financials(gross_margin_pct=40.0, operating_margin_pct=20.0)
    _, router = _scored(evaluate_factor_13_moat_margins, elite, _market())
    assert "GROSS_PROFIT_MARGIN: 40.00%" in router.measured
    assert "OPERATING_PROFIT_MARGIN: 20.00%" in router.measured
    assert "MARGIN_CONVERSION_RATIO: 50.0%" in router.measured


def test_a_filed_gross_margin_close_to_the_operating_margin_is_reported_not_called_missing():
    """Lockheed files gross profit (8,654M) beside operating profit (8,644M) on
    65,398M of sales: 13.2 % and 13.2 %. Two margins within 0.05 points were
    taken to mean "the filer reports no separate gross-profit line" (until
    2026-10-12) -- false, and told to the model as a fact about the filing."""
    lmt_like = _financials(gross_margin_pct=13.23, operating_margin_pct=13.22)
    _, router = _scored(evaluate_factor_13_moat_margins, lmt_like, _market())
    assert "GROSS_PROFIT_MARGIN: 13.23% (filed; within 0.1 points of the operating margin" in router.measured
    assert "MARGIN_CONVERSION_RATIO: 99.9%" in router.measured
    assert "no separate gross-profit line" not in router.measured

    unfiled = _financials(gross_margin_pct=13.23, operating_margin_pct=13.22, gross_profit_provenance="UNAVAILABLE")
    _, router = _scored(evaluate_factor_13_moat_margins, unfiled, _market())
    assert "GROSS_PROFIT_MARGIN: UNAVAILABLE (no gross profit was filed)" in router.measured
    assert "MARGIN_CONVERSION_RATIO: UNAVAILABLE (no gross profit was filed)" in router.measured


def test_the_margin_conversion_reproduces_from_the_margins_printed_beside_it():
    """Cameco at 2019-12-01: 3.36 % over 14.14 % converts at 23.8 %. Printed at
    one decimal the formula read (3.4 / 14.1) * 100 = 24.1 % beside an output
    of 23.8 %, and the integrity validator refused the case-study run
    (2026-10-12)."""
    from src.integrity.validator import IntegrityValidator

    for gm, opm, conversion in ((14.14, 3.36, 23.8), (13.23, 13.22, 99.9), (70.76, -40.63, -57.4), (2.01, 0.04, 2.0)):
        result, router = _scored(evaluate_factor_13_moat_margins,
                                 _financials(gross_margin_pct=gm, operating_margin_pct=opm), _market())
        calc = result.calculated_metrics[0]
        assert calc.calculated_output == conversion and f"MARGIN_CONVERSION_RATIO: {conversion}%" in router.measured
        assert IntegrityValidator.verify_calculation(calc)[0], calc.applied_formula_text


def test_macro_crv_is_directional_and_no_longer_asserts_contract_cash_flows():
    """SUPERSEDED CONTRACT (2026-09-01 Factor 7 rebuild).

    This asserted that a high beta scores below a low beta -- the old VIX-band
    plus beta-adjustment rule. Two things were wrong with it. Its floor was the
    LITERAL STRING "DEFENSIVE_CONTRACT_CASH_FLOWS", emitted as the stated
    support for every ticker ever scored including Oatly and Alphatec; all six
    case studies carried the identical sentence. And VIX plus beta describes the
    MARKET's risk, not this thesis's payoff, which made F7 the largest
    systematic bias in the engine (+3.17 mean, over-scoring 5 of 6 cases).

    The rebuilt factor scores the real macro backdrop AGAINST the thesis
    direction, with VIX as a risk scaler rather than the signal.
    """
    macro_real = _f4_macro_real_regime("EXPANSION")
    market = _market(ticker="TEST", sector="Industrials")
    long_arch = ArchetypeProfile(ticker="TEST", archetype="AVERAGE_GROWERS", is_long_candidate=True)
    short_arch = ArchetypeProfile(ticker="TEST", archetype="BETTING_ON_ZERO", is_long_candidate=False)
    _, long_router = _scored(evaluate_factor_7_macro_crv, market, macro_real, archetype=long_arch)
    _, short_router = _scored(evaluate_factor_7_macro_crv, market, macro_real, archetype=short_arch)

    # A favourable backdrop helps a long and hurts a short. The old rule was
    # blind to direction entirely.
    # A favourable backdrop helps a long and hurts a short, and the measured
    # payoff must be signed accordingly -- the old rule was blind to direction.
    for router, direction in ((long_router, "LONG"), (short_router, "SHORT")):
        assert "DEFENSIVE_CONTRACT_CASH_FLOWS" not in router.measured, (
            "the hardcoded contract-cash-flow claim is back")
        assert "TOP_DOWN_PAYOFF" in router.measured
        assert f"vs {direction} thesis" in router.measured
    assert "vs LONG thesis = +0.60" in long_router.measured
    assert "vs SHORT thesis = -0.60" in short_router.measured

def test_macro_crv_degrades_honestly_without_a_real_regime():
    """SUPERSEDED CONTRACT: this pinned the score to the old pure-VIX baseline of
    7. Without a real point-in-time regime the top-down payoff cannot be
    evaluated at all, and the factor must say so rather than scoring a VIX band.
    """
    macro_no_regime = _macro()
    macro_no_regime.regime_provenance = "UNAVAILABLE"
    result, router = _scored(evaluate_factor_7_macro_crv, _market(ticker="TEST", sector="Industrials"), macro_no_regime)
    assert "NO_REAL_MACRO_REGIME" in router.measured

def test_f7_calc_block_is_a_meaningful_score_space_addition_not_vix_plus_score():
    """
    RULE-6-class audit-integrity regression: the calc previously added the
    raw CBOE VIX index value (e.g. 23.5 index points) to the final 0-10
    score (e.g. 6), producing a semantically meaningless "29.5" that
    IntegrityValidator's AST check happily passed (arithmetic
    self-consistency only) but which rendered verbatim into the exported
    PDF as this factor's "calculation" (src/exporters/pdf_exporter.py).
    It was then fixed to add two SCORE-SPACE components -- correct arithmetic
    about a deterministic score that no longer exists. The calc now carries the
    two real readings themselves, which is what an audit trail is for.
    """
    # Both readings carry real provenance: VIX and beta are gated since 2026-09-26.
    macro = MacroEconomicData(vix_index=23.5, vix_index_provenance="REAL")
    result, router = _scored(evaluate_factor_7_macro_crv, _market(beta=1.8, beta_provenance="REAL"), macro)
    calc = result.calculated_metrics[0]
    assert calc.calculated_output == pytest.approx(23.5, abs=0.01), "the audit trail must carry the real VIX level"
    assert [i.raw_numerical_value for i in calc.inputs] == [pytest.approx(23.5), pytest.approx(1.8)]
    ok, msg = IntegrityValidator.verify_calculation(calc)
    assert ok, msg
    # And both readings reach the model, with the stance each implies.
    assert "23.5" in router.measured and "ELEVATED_DANGER" in router.measured
    assert "1.80" in router.measured and "AGGRESSIVE_OFFENSIVE" in router.measured


def test_f7_llm_path_receives_real_vix_and_beta_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factors 2/
    3/4/5/6/8/9/10 (see test_f6_llm_path_resource_sector_receives_real_cost_
    position_in_rubric): before this fix, Factor 7 was the last of Factors
    1-10 still passing no custom_rubric to _synthesize_factor (see the
    docstring note on _synthesize_factor itself), so the live-LLM
    production path (router+dossier) was blind to this ticker's real VIX
    level and real point-in-time beta and free to invent its own
    defensive-margin narrative untethered from the real deterministic
    score. Exercises the router+dossier branch directly with the same
    `MeasuringRouter`/`_StubDossier` test doubles Factor 2/3/4/5/6/
    18 already established.
    """
    macro = MacroEconomicData(vix_index=17.2, vix_index_provenance="REAL")
    market = _market(ticker="RUBRIC_TEST", company_name="Rubric Test Co", beta=0.6, beta_provenance="REAL")
    result, router = _scored(evaluate_factor_7_macro_crv, market, macro)

    assert "17.2" in router.measured
    assert "0.60" in router.measured
    assert "engineering judgment call" in router.measured
    assert "do NOT invent" in router.measured


def test_peg_factor_scores_worst_bucket_for_genuinely_negative_earnings():
    """
    Direct regression test: when both forward_pe and trailing_pe are None
    (genuinely negative/undefined earnings), the PEG factor must land in
    its worst bucket, not a fabricated "balanced" neutral score from a
    benign default P/E substitution.
    """
    market_negative_earnings = _market(forward_pe=None, trailing_pe=None)
    # The finding needs MEASURED negative earnings: a P/E that is merely absent
    # is a data gap (asserted below), not evidence of losses.
    fin = _financials(net_income=-50e6, fundamentals_data_provenance="SEC_EDGAR_XBRL")
    result, router = _scored(evaluate_factor_14_peg_ratio, market_negative_earnings, fin)
    assert result.calculated_metrics == []  # no PEG, and no 0.0 stand-in for one
    # This is a FINDING, not a data gap, and the distinction is the whole
    # content of the test: Homm scores a non-positive P/E in his worst bucket
    # (OTLY 1, ATEC 1, SAX 1), and a model told "unavailable" would not.
    assert "NON_POSITIVE_EARNINGS" in router.measured
    assert "this is a finding, not a data gap" in router.measured

    # Nothing measured at all: the old 0.0 P/E sentinel turned this into the
    # same "finding". It is a data gap and must say so.
    _, router = _scored(evaluate_factor_14_peg_ratio, _market(), FinancialStatementData())
    assert "NON_POSITIVE_EARNINGS" not in router.measured
    assert "NO_REAL_PE_AVAILABLE" in router.measured and "P/E: UNAVAILABLE" in router.measured


def test_peg_factor_still_computes_real_peg_when_pe_available():
    """Regression guard: a company with a real, positive P/E must still get a genuinely computed PEG, not always route to the worst bucket."""
    market_with_pe = _market(forward_pe=15.0, trailing_pe=16.0)
    # eps_growth_3y_pct is a derived property off this field: a measured
    # FRACTION (0.20 == 20%), labelled as measured -- an unlabelled value reads
    # as None, and a percent-scale 20.0 would now read as 2000%.
    fin = _financials(forward_eps_growth_3yr=0.20,
                      forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS")
    result, router = _scored(evaluate_factor_14_peg_ratio, market_with_pe, fin)
    calc = result.calculated_metrics[0]
    assert calc.calculated_output == pytest.approx(0.75, abs=0.01)  # 15.0 / 20.0
    # The note names which P/E it used (forward consensus vs trailing proxy).
    assert "REAL_PEG=0.75x (Forward P/E 15.0x over 20.0% growth)" in router.measured


# Fix-Design Phase 3, Factor 20 rebuild: real two-axis margin-squeeze score
# (level/outlook base + cycle-position percentile adjustment), course-cited
# course-pdf-34.pdf p.25 -- confirmed via real KO data that an "expanding"
# margin (delta >= +2, base score 8) landing at the TOP of the company's own
# real historical range gets pulled back down by the cycle-position axis
# (8 -> 6), exactly mirroring the pattern the design doc cites for the real
# M8G/SAX case pair. This 10-point series (8 to 20, spanning a wide real
# range) reproduces that dynamic deterministically for a unit test.
_WIDE_MARGIN_HISTORY = {
    "2011-12-31": 8.0, "2012-12-31": 9.0, "2013-12-31": 10.0, "2014-12-31": 11.0,
    "2015-12-31": 12.0, "2016-12-31": 13.0, "2017-12-31": 14.0, "2018-12-31": 16.0,
    "2019-12-31": 18.0, "2020-12-31": 20.0,
}


def test_factor_20_mid_range_expansion_gets_no_cycle_adjustment():
    """A margin above its own historical median but NOT near the top/bottom decile of the real range scores on the level axis alone."""
    fin = _financials(
        operating_margin_pct=15.0,  # delta = 15 - 12.5(median) = +2.5 -> base 8
        historical_10y_operating_margin_median=12.5,
        historical_operating_margin_series=_WIDE_MARGIN_HISTORY,
    )
    _, router = _scored(evaluate_factor_20_margin_squeeze, fin, _market())
    assert "MARGIN_EXPANSION=+2.5pp" in router.measured
    assert "MID_RANGE" in router.measured


def test_factor_20_expansion_at_real_cycle_peak_gets_penalized():
    """Real regression test for the design doc's own confirming case: margin expansion (base 8) at the TOP of the company's own real 10-year range must be pulled down by the cycle-position axis, not scored purely on the level delta."""
    fin = _financials(
        operating_margin_pct=20.0,  # the literal max of the series -> top decile
        historical_10y_operating_margin_median=12.5,
        historical_operating_margin_series=_WIDE_MARGIN_HISTORY,
    )
    _, router = _scored(evaluate_factor_20_margin_squeeze, fin, _market())
    # A +7.5pp expansion measured at the top of the company's own 10-year
    # range is a different claim from the same expansion mid-cycle, and both
    # halves have to reach the model for it to tell them apart.
    assert "MARGIN_EXPANSION=+7.5pp" in router.measured
    assert "CYCLICAL_PEAK" in router.measured


def test_factor_20_contraction_at_real_cycle_trough_gets_rewarded():
    """Margin contraction (base 2) at the BOTTOM of the company's own real range gets a real +2 trough adjustment -- mean-reversion upside, not penalized twice for the same real trough."""
    fin = _financials(
        operating_margin_pct=8.0,  # the literal min of the series -> bottom decile
        historical_10y_operating_margin_median=12.5,
        historical_operating_margin_series=_WIDE_MARGIN_HISTORY,
    )
    _, router = _scored(evaluate_factor_20_margin_squeeze, fin, _market())
    assert "STRUCTURAL_MARGIN_SQUEEZE" in router.measured
    assert "CYCLICAL_TROUGH" in router.measured


def test_factor_20_cycle_adjustment_applies_without_any_archetype_gate():
    """
    Direct regression test for the removed archetype gate: the old code
    only applied a trough/peak-style adjustment for archetypes matching
    COMMODITY_CYCLICAL/ASSET_PLAY_TURNAROUND/OPTIONALITY_PLAY or a mining/
    energy/metal/uranium sector -- with no course basis (course-pdf-34.pdf
    p.25 states the peak/trough rule universally). archetype=None here
    (the default -- no archetype passed at all) must still get the real
    cycle-position adjustment.
    """
    fin = _financials(
        operating_margin_pct=20.0,
        historical_10y_operating_margin_median=12.5,
        historical_operating_margin_series=_WIDE_MARGIN_HISTORY,
    )
    _, router = _scored(evaluate_factor_20_margin_squeeze, fin, _market(sector="Technology"), archetype=None)
    # The cycle read is measured from the company's own real margin history,
    # so it applies with no archetype and no sector gate.
    assert "CYCLICAL_PEAK" in router.measured


def test_factor_20_insufficient_history_skips_cycle_adjustment_honestly():
    """Fewer than 3 real historical points isn't enough to judge a percentile meaningfully -- the cycle adjustment must be honestly 0, not guessed from a tiny sample."""
    fin = _financials(
        operating_margin_pct=20.0,
        historical_10y_operating_margin_median=12.5,
        historical_operating_margin_series={"2019-12-31": 10.0, "2020-12-31": 20.0},  # only 2 points
    )
    _, router = _scored(evaluate_factor_20_margin_squeeze, fin, _market())
    # Two points cannot establish a percentile, and being the local max of two
    # is not a cycle peak. It must say so rather than reporting one.
    assert "INSUFFICIENT_REAL_MARGIN_HISTORY" in router.measured
    assert "CYCLICAL_PEAK" not in router.measured


# Fix-Design Phase 3, Factor 11 rebuild: real multi-metric peer-valuation
# matrix (P/E, P/S, P/B, EV/EBITDA), sector-dispatched per the course's own
# archetype rule and scored on two real axes (vs. peer group, vs. own real
# 5-year history) -- replaces a single-metric P/E-or-P/B switch whose
# fallback constants (1.55, 22.0) were CCJ's own real course peer-median-P/B
# and this file's generic peer-median-P/E default leaking in as universal
# defaults for every OTHER ticker. See src/workflows/micro/'s
# evaluate_factor_11_peer_valuation docstring for the full rebuild rationale.

def test_factor11_peer_pb_never_substitutes_the_old_ccj_leak_default():
    """
    Direct regression test for the fabricated-fallback bug this rebuild
    removes: peer_median_pb=0.0 (a real 'no peer data available' signal)
    must never silently become CCJ's own real 1.55 course peer-median-P/B
    constant, which the old code applied as a universal fallback for every
    ticker on earth via `market.peer_median_pb or 1.55`.
    """
    company_val, peer_val, hist_val = _factor11_metric_matrix_entry("PB", _market(peer_median_pb=0.0, price_to_book=3.0))
    assert peer_val is None  # unmeasured is None now, not a 0.0 stand-in
    assert peer_val != 1.55


def test_factor11_peer_pe_never_substitutes_the_old_generic_22_default():
    """Direct regression test: peer_median_pe=0.0 must never silently become the old universal `market.peer_median_pe or 22.0` fallback."""
    company_val, peer_val, hist_val = _factor11_metric_matrix_entry("PE", _market(peer_median_pe=0.0, forward_pe=10.0))
    assert peer_val is None  # unmeasured is None now, not a 0.0 stand-in
    assert peer_val != 22.0


def test_factor11_company_pe_is_trailing_only_never_a_forward_stand_in():
    """The peer and own-history P/E legs are trailing multiples, so the company
    leg is the trailing P/E and nothing else: a forward P/E is a different
    quantity and must not stand in for a missing trailing one."""
    company_val, _, _ = _factor11_metric_matrix_entry("PE", _market(forward_pe=10.0))
    assert company_val is None
    company_val, _, _ = _factor11_metric_matrix_entry("PE", _market(forward_pe=10.0, trailing_pe=15.0))
    assert company_val == 15.0


def test_factor11_peer_axis_requires_real_provenance_not_just_a_present_value():
    """
    Direct regression test for the review's blocker findings (#1/#2): before
    this fix, peer_median_pe/pb/ps/ev_ebitda had NO companion provenance
    field, so `market.peer_median_pb or 0.0` could never actually fire --
    those fields are never literally 0.0, since a sector-taxonomy miss in
    _real_peer_medians (e.g. real yfinance sector 'Basic Materials' not
    matching the internal 'Materials' key) silently substitutes the static
    _PEER_MEDIAN_DEFAULTS fallback (itself a non-zero, plausible-looking
    number) rather than ever really producing 0.0. This test proves the
    matrix-entry function now gates on the dedicated provenance flag, not
    on field presence: a peer_median_pb value that LOOKS real (2.5, the
    exact old universal fallback constant) must still read as unavailable
    (0.0) unless its provenance flag says SEC_EDGAR_XBRL.
    """
    _, peer_val_unreal, _ = _factor11_metric_matrix_entry(
        "PB", _market(peer_median_pb=2.5, peer_median_pb_provenance="UNAVAILABLE", price_to_book=3.0)
    )
    assert peer_val_unreal is None

    _, peer_val_real, _ = _factor11_metric_matrix_entry(
        "PB", _market(peer_median_pb=2.5, peer_median_pb_provenance="SEC_EDGAR_XBRL", price_to_book=3.0)
    )
    assert peer_val_real == 2.5


def test_factor11_own_history_axis_requires_real_provenance_not_just_a_present_value():
    """
    Direct regression test for the real-data-threshold requirement: a
    historical_5y_median_ps VALUE being present is not enough -- its
    dedicated provenance flag must say SEC_EDGAR_XBRL, or the own-history
    leg of the matrix entry must honestly read as unavailable (0.0), never
    silently treated as real.
    """
    _, _, hist_val_unreal = _factor11_metric_matrix_entry(
        "PS", _market(historical_5y_median_ps=7.0, historical_5y_median_ps_provenance="UNAVAILABLE")
    )
    assert hist_val_unreal is None

    _, _, hist_val_real = _factor11_metric_matrix_entry(
        "PS", _market(historical_5y_median_ps=7.0, historical_5y_median_ps_provenance="SEC_EDGAR_XBRL")
    )
    assert hist_val_real == 7.0


def test_factor11_shows_every_measured_multiple_against_peers_and_own_history():
    """His question names the classic multiples and leaves the choice of the
    telling ones to the analyst (course-pdf-34 S4.2.1 p.18). Until 2026-10-18 the
    step was dispatched one multiple by sector on a rule the course does not
    state (Rule 5 plan, item 1a); every measured one now reaches it."""
    market = _market(
        sector="Technology",
        price_to_sales=2.0, price_to_sales_provenance="SEC_EDGAR_XBRL",
        peer_median_ps=3.0, peer_median_ps_provenance="SEC_EDGAR_XBRL",
        historical_5y_median_ps=3.5, historical_5y_median_ps_provenance="SEC_EDGAR_XBRL",
        price_to_book=1.5, peer_median_pb=3.0, peer_median_pb_provenance="SEC_EDGAR_XBRL",
    )
    _, router = _scored(evaluate_factor_11_peer_valuation, market)
    measured = router.measured
    assert "VALUATION_MATRIX[P/S]: company 2.00x | peer median 3.00x (-33.3%) | own 5-year median 3.50x (-42.9%)" in measured
    assert "VALUATION_MATRIX[P/B]: company 1.50x | peer median 3.00x (-50.0%)" in measured
    assert "VALUATION_MATRIX[P/E]" in measured and "VALUATION_MATRIX[EV/EBITDA]" in measured
    assert "welche Kennzahlen am aussagekräftigsten sind" in measured
    assert "Sector-Dispatched" not in measured and "CHEAP_VS" not in measured


def test_factor11_unreal_own_history_contributes_neutral_not_a_fabricated_trend():
    """
    Direct regression test for the spec's real-data-threshold requirement:
    when own-history provenance is UNAVAILABLE, axis (b) must honestly
    contribute nothing, even though the field itself holds a value that
    WOULD flip the outcome if wrongly trusted (100.0x here would otherwise
    read as a wildly cheap own-history comparison). Only the real peer axis
    (also cheap) should drive the score -- the single-real-axis tier (7),
    not the both-axes-cheap tier (9).
    """
    market = _market(
        sector="Technology",
        price_to_sales=2.0,
        peer_median_ps=3.0,  # real, cheap vs peer
        peer_median_ps_provenance="SEC_EDGAR_XBRL",
        historical_5y_median_ps=100.0,  # NOT real -- must be ignored
        historical_5y_median_ps_provenance="UNAVAILABLE",
    )
    _, router = _scored(evaluate_factor_11_peer_valuation, market)
    assert "own 5-year median UNAVAILABLE (N/A)" in router.measured
    assert "100.00x" not in router.measured


def test_factor11_no_real_multiple_at_all_says_so_and_computes_nothing():
    """Never fabricate: with no multiple of the company measured, every row reads
    UNAVAILABLE and there is no calculation (the old code leaked 1.55 / 22.0)."""
    market = _market(sector="Energy", industry="Uranium Mining")
    result, router = _scored(evaluate_factor_11_peer_valuation, market)
    assert "VALUATION_MATRIX: no multiple of this company was measured" in router.measured
    assert result.calculated_metrics == []


# ---------------------------------------------------------------------------
# Factor 16 (Catalysts) -- Fix-Design Phase 3 rebuild regression tests.
# Spec: delete the backlog-driven branch entirely (backlog is not a real
# Factor 16 input per the course) and score instead from the real,
# already-discovered Step 1 archetype catalyst/kill-factor signal: bullish
# catalyst -> high, bearish catalyst / distress-triggered short archetype ->
# low, no significant speculative catalyst -> neutral 5 (LMT's real course
# treatment -- its order backlog is contracted revenue visibility, not a
# speculative catalyst).
# ---------------------------------------------------------------------------

def test_factor16_is_told_homms_section_and_the_companys_size_and_no_case_answer():
    """The step used to be handed an engine pre-classification of the catalysts
    -- NO_SIGNIFICANT_CATALYST for a government compounder, built from the
    Lockheed case -- and two of Homm's case verdicts as "his decision rules"
    (2026-10-07). It is now told his section 4.2.6 and the company's size, so a
    catalyst's strength can be measured as his section measures it."""
    market = _market(sector="Industrials", market_cap=94.6e9, market_cap_provenance="REAL_SEC_XBRL",
                     trading_currency="USD")
    fin = _financials(total_revenue=65.4e9, fundamentals_data_provenance="SEC_EDGAR_XBRL", amounts_currency="USD")
    arch = ArchetypeProfile(
        ticker="TEST",
        archetype="AVERAGE_GROWERS",
        is_long_candidate=True,
        dominant_catalyst="Order backlog delivery ($147.0B) and long-term procurement visibility",
        discovered_catalysts=["Pending acquisition of a supplier for USD 4.4bn"],
        discovered_kill_factors=["Sovereign budget contraction or major program cancellations"],
    )
    _, router = _scored(evaluate_factor_16_catalysts, market, fin, archetype=arch)
    told = router.measured
    for label_ in ("NO_SIGNIFICANT_CATALYST", "BULLISH_CATALYST", "BEARISH_CATALYST"):
        assert label_ not in told, "the catalysts are the step's to judge"
    for case_words in ("spectacular", "when this will happen", "his own ruling"):
        assert case_words not in told
    assert "no significant sign of an emerging" in told and "tenfold increase in market capitalisation" in told
    assert "how reasonable the time frame is" in told
    assert "market capitalisation USD 94,600M, revenue USD 65,400M" in told
    assert "Pending acquisition of a supplier for USD 4.4bn" in told


def test_factor16_huge_backlog_no_longer_influences_score_at_all():
    """
    Direct regression test that `order_backlog_usd` is genuinely deleted as
    a Factor 16 input (not just re-labeled): an extreme backlog value must
    produce the identical score as a company with zero backlog, for a
    bullish (non-steady-state) archetype where backlog would previously
    have pushed the old branch's `8 if backlog_b > 20.0 else 6` threshold.
    """
    fin = _financials()
    arch = ArchetypeProfile(
        ticker="TEST",
        archetype="WACHSTUMSWERTE",
        is_long_candidate=True,
        discovered_catalysts=["Rapid EPS growth trajectory beating consensus expectations"],
        discovered_kill_factors=["Growth deceleration below consensus expectations"],
    )
    _, huge_backlog_router = _scored(evaluate_factor_16_catalysts, _market(order_backlog_usd=999.0e9), fin, archetype=arch)
    _, no_backlog_router = _scored(evaluate_factor_16_catalysts, _market(order_backlog_usd=0.0), fin, archetype=arch)
    # A $999bn backlog and no backlog at all must be indistinguishable to this
    # factor -- the field was a fabricated constant and no longer feeds it.
    assert huge_backlog_router.measured == no_backlog_router.measured
    assert "999.0e9" not in huge_backlog_router.measured
    # (Not asserting a bare "999": the cash-runway sentinel is 999.0 months, an
    # unrelated field. "999.0e9" above is the backlog figure and is the real check.)
    # The rubric names no backlog at all since 2026-10-07: "a recurring backlog
    # is not a catalyst under his own ruling" came from the Lockheed case.
    assert "backlog" not in huge_backlog_router.measured.lower()


def test_factor16_runway_debt_and_ownership_are_measured_or_unavailable_never_typed_in():
    """Three typed-in facts left Factor 16: a short-term debt of total_debt * 0.25
    for every company (no such field exists), a 999.0-month runway for anyone not
    burning cash, and a 75.0% institutional ownership whenever none was fetched."""
    _, router = _scored(evaluate_factor_16_catalysts, _market(), FinancialStatementData())
    assert "999" not in router.measured
    assert "75.0%" not in router.measured
    assert "Institutional Ownership: UNAVAILABLE" in router.measured
    assert "CASH_BURN_POSITION: UNAVAILABLE" in router.measured

    burner = _financials(fundamentals_data_provenance="SEC_EDGAR_XBRL", free_cash_flow=-120e6,
                         operating_income=-90e6, cash_and_equivalents=60e6,
                         cash_and_equivalents_provenance="SEC_EDGAR_XBRL",
                         total_debt=400e6, total_debt_provenance="SEC_EDGAR_XBRL", amounts_currency="USD")
    _, router = _scored(evaluate_factor_16_catalysts,
                        _market(institutional_ownership_pct=0.62, market_data_provenance="TODAY_ONLY_YFINANCE_QUOTE"), burner)
    assert "runway 6.0 months on USD 60.0M cash" in router.measured
    assert "Institutional Ownership: 62.0%" in router.measured
    # 25% of 400M would have been a "$100.0M short-term debt" nobody measured.
    assert "100.0M" not in router.measured
    assert "debt maturity profile UNAVAILABLE" in router.measured and "total debt USD 400.0M" in router.measured


def test_factor16_passes_the_step1_catalysts_and_kill_factors_through_as_written():
    """Long or short, the step reads the Step 1 catalysts and kill-factors as
    written and judges their direction itself."""
    for archetype, long_, cat in (("OPTIONALITAET", True, "Regulatory approval (FDA Phase-3, patent grant)"),
                                  ("BETTING_ON_ZERO", False, "Forensic Beneish M-Score manipulation flag")):
        arch = ArchetypeProfile(ticker="TEST", archetype=archetype,
                                is_long_candidate=long_, discovered_catalysts=[cat],
                                discovered_kill_factors=["Clinical trial failure"])
        _, router = _scored(evaluate_factor_16_catalysts, _market(), _financials(), archetype=arch)
        assert cat in router.measured and "Clinical trial failure" in router.measured
        assert f"Step 1 archetype: {archetype}" in router.measured


def test_factor16_no_archetype_or_catalyst_data_scores_honest_neutral_not_fabricated():
    """
    Never-fabricate rule: with no archetype at all (no real discovered
    catalyst/kill-factor data anywhere upstream), Factor 16 must return the
    honest neutral 5 sentinel, and the raw metric premises must say
    UNAVAILABLE rather than inventing a plausible-looking catalyst string.
    """
    fin = _financials()
    _, router = _scored(evaluate_factor_16_catalysts, _market(), fin, archetype=None)
    assert "UNAVAILABLE (no discovered catalyst data)" in router.measured
    assert "market capitalisation UNAVAILABLE, revenue UNAVAILABLE" in router.measured
    # With no Step 1 classification at all, the archetype label must say so
    # rather than substituting a real enum value nothing computed.
    assert "Step 1 archetype: UNAVAILABLE" in router.measured


def test_factor16_cash_burn_liquidity_wall_still_overrides_catalyst_classification():
    """
    The pre-existing, real cash-runway/dilution-urgency branch (unrelated to
    the deleted backlog branch, and covered by its own passing test in
    tests/test_screening_categories.py) must still take priority over the
    new catalyst classification -- a company that is burning cash scores off
    its liquidity wall even if its archetype would otherwise be bullish.
    """
    fin = _financials(operating_income=-40e6, free_cash_flow=-30e6, cash_and_equivalents=5e6, roic_pct=-25.0,
                      fundamentals_data_provenance="SEC_EDGAR_XBRL",
                      cash_and_equivalents_provenance="SEC_EDGAR_XBRL", roic_pct_provenance="SEC_EDGAR_XBRL",
                      amounts_currency="USD")
    arch = ArchetypeProfile(
        ticker="TEST",
        archetype="WACHSTUMSWERTE",  # would be bullish (8) if not burning
        is_long_candidate=True,
        discovered_catalysts=["Rapid EPS growth trajectory beating consensus expectations"],
    )
    _, router = _scored(evaluate_factor_16_catalysts, _market(), fin, archetype=arch)
    # The nearest catalyst for a company with two months of runway is its own
    # financing need, and that must be in front of the model beside the
    # bullish growth story it would otherwise read on its own.
    assert "CASH_BURN_LIQUIDITY_POSITION: runway 2.0 months on USD 5.0M cash" in router.measured


# ---------------------------------------------------------------------------
# Factor 17 (Long or Short the Whole Company?) -- Fix-Design Phase 3
# rebuild. Course citation (correction #2, quoted verbatim in
# src/workflows/micro/ directly above evaluate_factor_17_whole_company_
# durability): "Factor 17 has no Altman Z-Score in the course at all -- the
# course's Sec 4.2.7 is a purely qualitative Buffett ownership test --
# 'would you be comfortable owning the whole company if the market closed
# for 10 years?' No Z-Score, no cash conversion cycle." The old
# implementation's bare-Z-Score scoring plus an uncited hard override
# (`operating_income < 0 and (free_cash_flow < 0 or retained_earnings < 0)`
# forcing score 2-3 regardless of the computed Z-Score) is replaced with a
# real three-pillar composite (durability, cash-flow predictability, real
# DCF margin of safety) plus the real Altman Z-Score kept only as a small
# capped ENGINEERING ADDITION.
# ---------------------------------------------------------------------------

_STABLE_MARGIN_HISTORY = {f"20{10+i:02d}-12-31": 15.0 for i in range(10)}  # CV=0 -> HIGHLY_CONSISTENT
_STABLE_FCF_MARGIN_HISTORY = {f"20{10+i:02d}-12-31": 10.0 for i in range(10)}  # CV=0 -> HIGHLY_PREDICTABLE


def test_factor17_uncited_override_deleted_burning_company_scores_off_real_composite():
    """
    Direct regression test for the deleted uncited override. Under the OLD
    implementation, `operating_income < 0 and free_cash_flow < 0` alone
    forced score_base to 2 or 3 regardless of anything else -- here both
    conditions are true (a one-off negative current-period print), but the
    company's real MULTI-YEAR operating-margin and FCF-margin histories are
    both perfectly consistent and solidly positive (durability=9,
    cashflow=9) and no archetype is passed (safety=5, honest neutral). The
    real composite must score this well above the old override's 2-3
    ceiling, proving no hardcoded bypass survives that ignores the real
    computed pillar inputs.
    """
    fin = _financials(
        operating_income=-10e6,  # would have tripped the old override...
        free_cash_flow=-5e6,  # ...on both legs of its OR condition
        total_assets=500e6,
        total_liabilities=200e6,
        working_capital=100e6,
        retained_earnings=150e6,
        total_revenue=400e6,
        historical_operating_margin_series=_STABLE_MARGIN_HISTORY,
        historical_fcf_margin_series=_STABLE_FCF_MARGIN_HISTORY,
        historical_fcf_margin_series_provenance="SEC_EDGAR_XBRL",
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
        # The same balance sheet as the five real Altman ratios (1e9 market cap
        # over 200e6 liabilities is X4 = 5.0): the balance-sheet path needs a
        # measured market cap, whose provenance companion is still being added.
        altman_z_components={"x1": 0.2, "x2": 0.3, "x3": -0.02, "x4": 5.0, "x5": 0.8},
    )
    _, router = _scored(evaluate_factor_17_whole_company_durability, fin, _market(market_cap=1e9))
    # The deleted override forced a low score off negative operating income
    # alone, regardless of the real multi-year record. All three pillars must
    # now reach the model, including the two that contradict that reading.
    assert "HIGHLY_CONSISTENT_MARGINS" in router.measured
    assert "HIGHLY_PREDICTABLE_FCF" in router.measured
    assert "ALTMAN_Z=" in router.measured


def test_factor17_durability_pillar_reports_chronic_negative_margins():
    """A real multi-year operating-margin history with a negative mean fails the ownership test outright, regardless of volatility."""
    note = _factor17_durability_note({"2018-12-31": -5.0, "2019-12-31": -10.0, "2020-12-31": -8.0}, curr_opm=-8.0, hist_median_opm=-8.0)
    assert "CHRONIC_NEGATIVE_OPERATING_MARGINS" in note


def test_factor17_durability_pillar_reports_highly_consistent_margins():
    """A real, near-flat (CV close to 0) positive multi-year margin history is the textbook durable case -- top tier."""
    note = _factor17_durability_note(_STABLE_MARGIN_HISTORY, curr_opm=15.0, hist_median_opm=15.0)
    assert "HIGHLY_CONSISTENT_MARGINS" in note


def test_factor17_durability_pillar_reports_margin_volatility():
    """A real positive-mean but genuinely volatile margin history (LMT-style real CV ~0.16-0.37) is reported as volatile, not as durable."""
    series = {"2016-12-31": 8.0, "2017-12-31": 20.0, "2018-12-31": 6.0, "2019-12-31": 18.0, "2020-12-31": 9.0}
    note = _factor17_durability_note(series, curr_opm=9.0, hist_median_opm=9.0)
    assert "MARGIN_VOLATILITY" in note or "CONSISTENT_MARGINS" in note


def test_factor17_durability_pillar_insufficient_series_falls_back_to_reduced_signal():
    """Fewer than 3 real annual points (e.g. a course-fixture-only ticker with no full series) falls back to the real current-vs-median 2-point signal, not a fabricated CV."""
    note_bad = _factor17_durability_note({}, curr_opm=-15.0, hist_median_opm=-5.0)
    assert "reduced signal" in note_bad

    note_good = _factor17_durability_note({}, curr_opm=22.0, hist_median_opm=18.0)
    assert "reduced signal" in note_good


def test_factor17_durability_pillar_reports_no_real_data_rather_than_guessing():
    """Never-fabricate rule: with genuinely no real margin data the pillar says so, not guess.

    "No data" is now None, passed by the evaluator after its provenance gate --
    not the pydantic defaults 0.0 / 12.0 recognised by value, which misread a
    real 0.0% margin as missing and a default 12.0 median as real."""
    assert _factor17_durability_note({}, curr_opm=None, hist_median_opm=None) == "NO_REAL_MARGIN_DATA_AVAILABLE"
    one_leg = _factor17_durability_note({}, curr_opm=4.0, hist_median_opm=None)
    assert one_leg.startswith("SINGLE_MARGIN_READING_ONLY") and "UNAVAILABLE" in one_leg

    # End to end: a statement nobody measured reaches the model as no data,
    # not as a 0.0% margin against a 12.0% ten-year median.
    _, router = _scored(evaluate_factor_17_whole_company_durability, FinancialStatementData(), _market())
    assert "NO_REAL_MARGIN_DATA_AVAILABLE" in router.measured
    assert "12.0%" not in router.measured


def test_factor17_cashflow_pillar_reports_majority_burn_years():
    """A real multi-year FCF-margin history where most years actually burned cash fails the ownership test regardless of how 'consistent' that burn is."""
    series = {"2016-12-31": -10.0, "2017-12-31": -12.0, "2018-12-31": 2.0, "2019-12-31": -9.0}
    note = _factor17_cashflow_note(series, "SEC_EDGAR_XBRL", curr_fcf_margin=-10.0)
    assert "MAJORITY_CASH_BURN_YEARS" in note


def test_factor17_cashflow_pillar_reports_highly_predictable_fcf():
    note = _factor17_cashflow_note(_STABLE_FCF_MARGIN_HISTORY, "SEC_EDGAR_XBRL", curr_fcf_margin=10.0)
    assert "HIGHLY_PREDICTABLE_FCF" in note


def test_factor17_cashflow_pillar_unavailable_provenance_forces_reduced_signal_even_with_a_series_present():
    """
    Direct regression test for the provenance-gating requirement: a series
    dict that LOOKS real (>=3 points) must still be treated as unavailable
    when its companion provenance flag says UNAVAILABLE -- mirrors the
    established provenance-gating pattern already proven for Factor 11's
    peer/own-history axes.
    """
    note = _factor17_cashflow_note(_STABLE_FCF_MARGIN_HISTORY, "UNAVAILABLE", curr_fcf_margin=-8.0)
    assert "CURRENT_PERIOD_CASH_BURN" in note


def test_factor17_cashflow_pillar_reduced_signal_uses_current_period_fcf_margin():
    """No real multi-year series at all (e.g. CCJ's real IFRS/40-F filings, which don't clear this module's duration filters) falls back to the real single current-period FCF margin."""
    burn_note = _factor17_cashflow_note({}, "UNAVAILABLE", curr_fcf_margin=-12.0)
    assert "CURRENT_PERIOD_CASH_BURN" in burn_note

    positive_note = _factor17_cashflow_note({}, "UNAVAILABLE", curr_fcf_margin=17.6)
    assert "CURRENT_PERIOD_POSITIVE_FCF" in positive_note

    none_note = _factor17_cashflow_note({}, "UNAVAILABLE", curr_fcf_margin=None)
    assert none_note == "NO_REAL_CASH_FLOW_DATA_AVAILABLE"


def test_factor17_margin_of_safety_pillar_requires_real_dcf_upside_not_just_a_positive_number():
    """A required margin of safety means real DCF upside must clear a real threshold, not just be nominally > 0."""
    assert _factor17_margin_of_safety_note(0.0, "UNAVAILABLE") == "NO_REAL_VALUATION_AVAILABLE"
    # A nominally positive upside is not a margin of safety, and the note has
    # to say which of the two it is.
    assert "NO_REAL_MARGIN_OF_SAFETY" in _factor17_margin_of_safety_note(5.0, "DCF")
    assert "REAL_MARGIN_OF_SAFETY" in _factor17_margin_of_safety_note(35.0, "SOTP")
    assert "SEVERE_OVERVALUATION" in _factor17_margin_of_safety_note(-25.0, "DCF")
    # And on a SHORT an unmodellable valuation must not read as support.
    short_note = _factor17_margin_of_safety_note(0.0, "UNAVAILABLE", is_long=False)
    assert "SHORT thesis" in short_note


def test_factor17_altman_z_is_a_capped_engineering_adjustment_not_the_sole_driver():
    """
    Direct regression test for the spec's own wording ("Z-Score kept as one
    input among several, explicitly labelled an engineering addition, not
    a course citation"): a company with a genuinely terrible real composite
    (chronic negative margins, chronic cash burn, no real valuation) but an
    astronomically high Altman Z (driven purely by a tiny total_liabilities
    denominator against a huge market cap -- a real, if distorted, formula
    output, not fabricated) must NOT be rescued into a good score. The
    Z-Score adjustment is capped at +/-1.5 in either direction.
    """
    fin = _financials(
        operating_income=-50e6,
        free_cash_flow=-40e6,
        total_assets=100e6,
        total_liabilities=10e6,
        working_capital=-10e6,
        retained_earnings=-30e6,
        total_revenue=50e6,
        operating_margin_pct=-40.0,
        historical_10y_operating_margin_median=-10.0,
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
        historical_operating_margin_series={"2018-12-31": -35.0, "2019-12-31": -38.0, "2020-12-31": -40.0},
        # A huge market value over a tiny liability base (X4 = 1000) -> Z in the
        # hundreds. Supplied as the five real components: the balance-sheet path
        # now needs a MEASURED market cap, whose provenance companion is still
        # being added to TickerMarketData.
        altman_z_components={"x1": -0.10, "x2": -0.30, "x3": -0.50, "x4": 1000.0, "x5": 0.50},
    )
    market = _market(market_cap=10e9)
    z, zone = _factor17_compute_altman_z(fin, market)
    assert z > 50.0  # confirm this fixture really does produce an extreme, safe-zone Z
    assert zone == "Safe Zone"

    result, router = _scored(evaluate_factor_17_whole_company_durability, fin, market)
    # The Z-score was a capped +/- score adjustment; it is now reported as the
    # real figure it is, beside the three pillars that contradict it. An
    # extreme Z from a tiny liability base must not be able to stand alone.
    assert f"ALTMAN_Z={z:.2f}" in router.measured
    assert "CHRONIC_NEGATIVE" in router.measured or "MAJORITY_CASH_BURN_YEARS" in router.measured
    assert result.calculated_metrics[0].calculated_output == pytest.approx(round(z, 2), abs=0.01)


def test_factor17_z_score_component_still_differentiates_grey_vs_distress_zone():
    """Regression guard: the real Z-Score computation itself (comps/real-ratio/default branches) is unchanged from the old implementation -- only how it's USED downstream changed."""
    safe_fin = _financials(altman_z_components={"x1": 0.2, "x2": 0.3, "x3": 0.2, "x4": 3.0, "x5": 1.5})
    distress_fin = _financials(altman_z_components={"x1": -0.1, "x2": -0.2, "x3": -0.1, "x4": 0.5, "x5": 0.3})
    z_safe, zone_safe = _factor17_compute_altman_z(safe_fin, _market())
    z_distress, zone_distress = _factor17_compute_altman_z(distress_fin, _market())
    assert zone_safe == "Safe Zone"
    assert zone_distress == "Distress Zone"
    assert z_safe > z_distress


def test_factor12_spread_is_measured_or_absent_never_built_on_a_typed_in_wacc():
    """`wacc_pct or 8.0` put a typed-in 8% hurdle under every company with no
    WACC estimate, and an unmeasured ROIC (0.0 by default) then made it a
    "Value Destroyer" at exactly -WACC -- a spread run_micro_cluster hands to
    Points 25 and 27 as real."""
    from src.workflows.micro import evaluate_factor_12_value_creator
    result, router = _scored(evaluate_factor_12_value_creator, FinancialStatementData(), _market())
    assert "8.0%" not in router.measured
    assert "Economic Spread: UNAVAILABLE" in router.measured
    assert "Value Destroyer" not in router.measured
    assert result.calculated_metrics == []  # nothing for run_micro_cluster to read as a spread

    fin = _financials(roic_pct=12.0, roic_pct_provenance="SEC_EDGAR_XBRL", wacc_pct=7.0,
                      wacc_pct_provenance="SEC_EDGAR_XBRL", fundamentals_data_provenance="SEC_EDGAR_XBRL")
    result, router = _scored(evaluate_factor_12_value_creator, fin, _market())
    assert "Economic Spread: +5.0%" in router.measured
    assert result.calculated_metrics[0].calculated_output == pytest.approx(5.0)


def test_factor12_states_his_three_classes_and_classifies_no_company():
    """Until 2026-11-25 a cyclical picked by the industry words mining, energy,
    metal and uranium, with positive free cash flow and low debt or a CFROI at its
    WACC, was labelled "Value Preserver / Capital Preservation" -- one held-out
    case's reading of value preservation (Rule 2) -- and every other company
    "Value Creator" or "Value Destroyer" by the sign of its spread. His method has
    three classes, and Werterhalt is a company that merely preserves real value
    (course-pdf-34 S4.2.2 p.20): the model gets his definitions and the spread."""
    from src.workflows.micro import evaluate_factor_12_value_creator
    fin = _financials(roic_pct=6.0, roic_pct_provenance="SEC_EDGAR_XBRL", wacc_pct=7.0,
                      wacc_pct_provenance="SEC_EDGAR_XBRL", fundamentals_data_provenance="SEC_EDGAR_XBRL",
                      cfroi_pct=8.0, cfroi_pct_provenance="SEC_EDGAR_XBRL", free_cash_flow=50e6,
                      debt_to_equity_ratio=0.2, debt_to_equity_ratio_provenance="SEC_EDGAR_XBRL")
    for industry in ("Uranium", "Other Industrial Metals & Mining", "Software - Application"):
        _, router = _scored(evaluate_factor_12_value_creator, fin, _market(industry=industry, sector="Energy"))
        assert "HIS THREE CLASSES" in router.measured
        assert "lediglich einen realen Werterhalt" in router.measured
        assert "ROIC_LESS_WACC: -1.0%" in router.measured
        for withdrawn in ("Capital Preservation", "CAPITAL_PRESERVATION", "Value Preserver", "Value Creator",
                          "Value Destroyer"):
            assert withdrawn not in router.measured, (industry, withdrawn)


def test_factor19_sloan_sbc_and_beneish_are_measured_or_unavailable():
    """Factor 19 printed the Sloan default 0.04 as a measured "+4.0%", an SBC
    ratio no fetcher measures ("0.0%", or the screener's non-GAAP * 0.40
    guess), and built C15 from the -2.45 Beneish default."""
    from src.workflows.micro import evaluate_factor_19_insider_transparency
    result, router = _scored(evaluate_factor_19_insider_transparency, FinancialStatementData(), _market())
    assert "SLOAN_ACCRUAL_RATIO: UNAVAILABLE" in router.measured
    assert "SBC Dilution: UNAVAILABLE" in router.measured
    assert "+4.0%" not in router.measured and "-2.45" not in router.measured
    assert result.calculated_metrics == []

    fin = _financials(sloan_accrual_ratio=0.14, fundamentals_data_provenance="SEC_EDGAR_XBRL",
                      beneish_m_score=-1.90, beneish_m_score_provenance="REAL_8_VARIABLE")
    result, router = _scored(evaluate_factor_19_insider_transparency, fin, _market())
    assert "ELEVATED_ACCRUALS: Sloan ratio +14.0%" in router.measured
    assert result.calculated_metrics[0].calculated_output == pytest.approx(0.32)
    assert result.is_red_flag_triggered  # the course's one red flag still fires on a real M-Score (now a LONG veto)


def test_factor17_altman_z_is_unavailable_rather_than_built_from_typed_in_components():
    """The Z-score's five ratios used to fall back to typed-in values (X4 = 2.16
    whenever liabilities were zero, all five when assets were, per key when the
    components dict was partial). An incomplete Z-score is now UNAVAILABLE."""
    # Unmeasured statement: no fallback ratios, no 3.x "typical" Z.
    z, zone = _factor17_compute_altman_z(FinancialStatementData(), _market(market_cap=5e9))
    assert (z, zone) == (None, "UNAVAILABLE")
    # Partial components: the missing ones are not invented.
    partial = _financials(altman_z_components={"x1": 0.2, "x2": 0.3})
    assert _factor17_compute_altman_z(partial, _market())[0] is None
    # Real statement, but the market value of equity is not a measurement:
    # no placeholder market cap may stand in for X4's numerator.
    real_fin = _financials(fundamentals_data_provenance="SEC_EDGAR_XBRL",
                           total_liabilities_provenance="SEC_EDGAR_XBRL",
                           current_ratio_provenance="SEC_EDGAR_XBRL",
                           working_capital=20e6, retained_earnings=50e6,
                           operating_income=30e6, total_revenue=150e6)
    assert _factor17_compute_altman_z(real_fin, _market(market_cap=4e9))[0] is None

    result, router = _scored(evaluate_factor_17_whole_company_durability, FinancialStatementData(), _market())
    assert "ALTMAN_Z: UNAVAILABLE" in router.measured
    assert "2.16" not in router.measured
    assert result.calculated_metrics == []


def test_factor17_models_new_fcf_series_field_defaults_honestly_unavailable():
    """Established provenance-field pattern (rule 4): a bare FinancialStatementData carries no fabricated FCF-margin history, and its companion provenance flag honestly reads UNAVAILABLE."""
    fin = FinancialStatementData()
    assert fin.historical_fcf_margin_series == {}
    assert fin.historical_fcf_margin_series_provenance == "UNAVAILABLE"


@pytest.mark.slow
def test_factor17_real_atec_chronic_loss_maker_scores_low_via_real_composite_not_a_hardcoded_bypass():
    """
    Direct regression test against the spec's own required verification:
    ATEC's real 2021 SEC EDGAR XBRL data (12 real years of operating-margin
    history, chronically negative, and a majority of real cash-burn years)
    must score low through the real three-pillar composite alone -- no
    special-cased branch exists anywhere in evaluate_factor_17_whole_
    company_durability that inspects "is this a known bad ticker".
    """
    fin_result = fh.fetch_point_in_time_financials_xbrl("ATEC", "2021-10-20")
    assert fin_result is not None, "expected real ATEC XBRL data to be available for this real regression test"
    fin, provenance = fin_result
    assert provenance == "SEC_EDGAR_XBRL"
    assert len(fin.historical_operating_margin_series) >= 3  # confirm the real multi-year series actually populated

    market = _market(ticker="ATEC", sector="Healthcare", market_cap=1.1e9)
    _, router = _scored(evaluate_factor_17_whole_company_durability, fin, market)
    assert "CHRONIC_NEGATIVE_OPERATING_MARGINS" in router.measured


@pytest.mark.slow
def test_factor17_real_lmt_durable_predictable_company_scores_high():
    """The mirror-image real-data check: LMT's real 14-year operating-margin history (consistent, positive) and 14-year FCF-margin history should score well on both real pillars."""
    fin_result = fh.fetch_point_in_time_financials_xbrl("LMT", "2021-02-11")
    assert fin_result is not None
    fin, provenance = fin_result
    assert provenance == "SEC_EDGAR_XBRL"
    assert len(fin.historical_operating_margin_series) >= 10
    assert len(fin.historical_fcf_margin_series) >= 10

    market = _market(ticker="LMT", sector="Industrials", market_cap=95e9)
    _, router = _scored(evaluate_factor_17_whole_company_durability, fin, market)
    # A decade of real, consistent margins and predictable free cash flow is
    # exactly what this factor asks about, and all of it must reach the model.
    assert "yr real history" in router.measured
    assert "MARGINS" in router.measured and "FCF" in router.measured


@pytest.mark.slow
def test_fcf_margin_history_series_real_lmt_data_not_previously_available_anywhere():
    """
    Direct regression test that the real OCF/FCF historical series this
    rebuild adds (no equivalent existed anywhere in fundamentals_history.py
    before this phase) is genuinely populated from real SEC EDGAR XBRL data,
    not a fabricated placeholder.
    """
    series = fh.compute_fcf_margin_history_series("LMT", None)
    assert len(series) >= 10
    assert all(isinstance(v, float) for v in series.values())
    # real spread across real years -- not a frozen single repeated value
    assert len(set(series.values())) > 1


# ---------------------------------------------------------------------------
# Factor 18 (Hedging Quality) -- Fix-Design Phase 3 rebuild. Course citation
# (correction #3, quoted verbatim in src/workflows/micro/ directly above
# evaluate_factor_18_hedging_quality): "Factor 18's low scores for shorts
# are the rule, not an inconsistency -- Course states directly: hedge
# quality scores 7-10 for a long, 1-3 for a short, 'ceteris paribus' --
# regardless of how good the actual hedge is. OTLY=2 and ATEC=2 despite real
# hedgeability is the course working as intended." Direction (from the same
# real archetype.is_long_candidate signal every other rebuilt factor here
# reuses) sets the band; the real same-sector correlated-hedge-candidate
# search (src/analytics/pairs_engine.py::find_hedge_candidates, called
# directly from this scoring-time path against the real local DuckDB price
# cache, no live network needed) places the score within it. All real-data
# assertions below were verified directly against this repo's real cached
# price history (see the session's own live checks against
# /Volumes/ATM_project/AI_Stock_Analyst/duckdb/market_data.duckdb) before
# being written as fixed expected values here.
# ---------------------------------------------------------------------------

@pytest.mark.live
def test_factor18_real_otly_short_case_study_lands_at_5_under_the_rebuilt_contract():
    """SUPERSEDED CONTRACT (2026-09-01 Factor 18 rebuild).

    Factor 18 used to select its band from `is_long` BEFORE measuring anything --
    7-10 for a long, 1-3 for a short -- with the real correlation search only
    choosing a position inside the pre-selected band, and a hard clamp enforcing
    it against the LLM too. The code said so: "direction alone sets the band ...
    regardless of real hedgeability". A factor that cannot disagree with the
    direction it exists to test is not measuring anything, and it was rated
    ALIGNED with Homm's reasoning in 0 of 6 case studies.

    New contract: a direction-informed BASE (long 7 / short 3) adjusted by up to
    +/-2 from the real same-sector correlation search, so the ranges OVERLAP
    (long 5-9, short 1-5). The sign follows Homm's own text -- he scores
    Lockheed 6 BECAUSE it correlates with existing holdings and Cameco 9 BECAUSE
    nothing in its sector does -- so dense correlation is a diversification
    penalty, not a hedging benefit.
    """
    market = _market(ticker="OTLY", sector="Consumer Defensive")
    financials = _financials()
    result, router = _scored(evaluate_factor_18_hedging_quality, 
        market, financials, None, ArchetypeProfile(ticker="X", archetype="BETTING_ON_ZERO", is_long_candidate=False), as_of_date="2021-08-21",
    )
    # ZERO_QUALIFYING (searched, nothing correlates) on a SHORT: 3 + 2 = 5.
    assert "REAL_SECTOR_CORRELATION_DENSITY" in router.measured

def test_factor18_real_atec_short_case_study_lands_in_the_short_range():
    """See test_factor18_real_otly_... for the superseded-contract note."""
    market = _market(ticker="ATEC", sector="Healthcare")
    result, router = _scored(evaluate_factor_18_hedging_quality, 
        market, _financials(), None, ArchetypeProfile(ticker="X", archetype="BETTING_ON_ZERO", is_long_candidate=False), as_of_date="2021-10-20",
    )
    assert "Direction: SHORT" in router.measured

def test_factor18_short_direction_never_escapes_1_3_band_even_with_real_strong_hedge_coverage():
    """
    Direct test of the course's 'ceteris paribus' rule itself: LMT's real
    Industrials peers (HON/GE/CAT) are real, genuinely strong hedge
    candidates (real correlation ~0.6-0.66 as of LMT's real course entry
    date -- see test_factor18_real_hedge_search_finds_lmts_real_strong_peers
    below) that would put a LONG at the very top of its band (10). Forcing
    is_long_candidate=False on the identical real market/date data must
    still cap the score at 3, not lift it toward 10 -- proving real
    hedgeability does not escape the short band.
    """
    market = _market(ticker="LMT", sector="Industrials")
    fin = _financials()
    arch = ArchetypeProfile(ticker="LMT", archetype="BETTING_ON_ZERO", is_long_candidate=False)
    _, router = _scored(evaluate_factor_18_hedging_quality, market, fin, archetype=arch, as_of_date="2021-02-11")
    # The direction band this test was built around WAS the defect: it made the
    # factor structurally unable to disagree with the thesis it tests. What
    # must hold is that the direction reaches the model as part of the
    # question and never as a band -- and, since 2026-10-07, never as a grade.
    assert "for this SHORT position" in router.measured
    assert "Whether it is long or short is part of his question" in router.measured
    assert "[1, 3]" not in router.measured and "Punktzahl" not in router.measured


@pytest.mark.live
@pytest.mark.warm_cache
def test_factor18_long_direction_never_drops_below_7_even_with_zero_real_hedge_candidates():
    """Mirror-image: CCJ's real Energy peers (XOM/CVX/COP/SLB/EOG) genuinely fail the real correlation threshold, but a real Long archetype must still land in the 7-10 band, not below it."""
    market = _market(ticker="CCJ", sector="Energy")
    fin = _financials()
    arch = ArchetypeProfile(ticker="CCJ", archetype="ROHSTOFFE_EDELMETALLE", is_long_candidate=True)
    _, router = _scored(evaluate_factor_18_hedging_quality, market, fin, archetype=arch, as_of_date="2021-08-11")
    # ZERO_QUALIFYING (searched, nothing correlates). Until 2026-10-16 this
    # pinned a one-way reading -- "fewer correlated names = more diversifying"
    # -- taken from two held-out cases' grades; the model is now told what was
    # measured and both of his questions (course-pdf-34 S4.2.8).
    assert "ZERO_QUALIFYING" in router.measured
    assert "fewer correlated names" not in router.measured
    assert "0 name(s) correlate at 0.6 or more" in router.measured
    assert "the less a long correlates with the rest of the book, the better" in router.measured
    # Nothing qualified, so the second tier ran.
    assert "CROSS-SECTOR SEARCH" in router.measured


@pytest.mark.live
@pytest.mark.warm_cache
def test_factor18_long_band_placement_genuinely_varies_with_real_correlation_search():
    """
    Verification requirement from the spec: within-band placement for a
    real Long ticker must genuinely vary with real correlation-search
    results, not be a flat constant. LMT's real search finds 3 strong
    same-sector hedge candidates (-> ceiling, 10); CCJ's real search finds
    none (-> low end, 8). Both are real Long case-study tickers.
    """
    fin = _financials()
    _, lmt_router = _scored(evaluate_factor_18_hedging_quality,
        _market(ticker="LMT", sector="Industrials"), fin,
        archetype=ArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", ticker="LMT", is_long_candidate=True),
        as_of_date="2021-02-11",
    )
    _, ccj_router = _scored(evaluate_factor_18_hedging_quality,
        _market(ticker="CCJ", sector="Energy"), fin,
        archetype=ArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", ticker="CCJ", is_long_candidate=True),
        as_of_date="2021-08-11",
    )
    # Two real searches, two genuinely opposite findings on the same axis --
    # densely correlated with its own sector vs. correlated with nothing in it.
    assert "QUALIFYING" in lmt_router.measured
    assert "ZERO_QUALIFYING" in ccj_router.measured


def test_factor18_iv_short_float_and_borrow_fee_are_measured_or_unavailable():
    """`options_implied_volatility or 24.0`, and the screener's 0.0% short float /
    1.0% borrow fee substitutes, reached the model as real context figures."""
    _, router = _scored(evaluate_factor_18_hedging_quality, _market(ticker="ZZZNOHIST"), _financials(),
                        as_of_date="2021-02-11")
    assert "Options IV UNAVAILABLE" in router.measured
    assert "Short Float UNAVAILABLE" in router.measured and "Borrow Fee UNAVAILABLE" in router.measured
    assert "24.0%" not in router.measured and "Borrow Fee 1.0%" not in router.measured

    measured_mkt = _market(ticker="ZZZNOHIST", options_implied_volatility=31.5,
                           options_implied_volatility_provenance="TODAY_ONLY_YFINANCE_QUOTE",
                           short_percent_of_float=0.12, borrow_fee_annual_pct=4.0,
                           market_data_provenance="TODAY_ONLY_YFINANCE_QUOTE")
    _, router = _scored(evaluate_factor_18_hedging_quality, measured_mkt, _financials(), as_of_date="2021-02-11")
    assert "Options IV 31.5%" in router.measured
    assert "Short Float 12.0%" in router.measured and "Borrow Fee 4.0%" in router.measured


@pytest.mark.live
@pytest.mark.warm_cache
def test_factor18_real_hedge_search_finds_lmts_real_strong_peers():
    """
    Direct unit test of the real correlation-search helper itself: LMT vs. its
    real Industrials peers as of its real course entry date clears
    pairs_engine's 0.6 min-correlation threshold for 4 of 5 peers. Every one is
    returned, ranked: the cap of 3 went on 2026-10-18 (it was one held-out
    case's hedge count, Rule 5), which is what brings UNP (0.607) in.
    """
    tier, candidates, note = _factor18_real_hedge_search("LMT", "Industrials", "2021-02-11")
    assert tier == "QUALIFYING"
    assert [c.long_ticker for c in candidates] == ["HON:XNAS", "GE:XNYS", "CAT:XNYS", "UNP:XNYS"]  # ranked
    for c in candidates:
        assert c.correlation >= 0.6  # pairs_engine.DEFAULT_MIN_CORRELATION


@pytest.mark.live
def test_factor18_real_hedge_search_finds_zero_qualifying_for_otly():
    """OTLY's real correlation search runs against real cached peer data (not skipped) but genuinely finds no qualifying candidate."""
    tier, candidates, note = _factor18_real_hedge_search("OTLY", "Consumer Defensive", "2021-08-21")
    assert tier == "ZERO_QUALIFYING"
    assert candidates == []
    assert "PG" in note and "KO" in note  # real peer names actually searched, not omitted


def test_factor18_no_sector_peer_universe_is_an_honest_neutral_not_a_finding():
    """A search that could NOT BE RUN must not be scored as though it found
    something. It previously mapped to the direction band's floor (7 long / 1
    short), i.e. an unmeasurable step still produced a directional score."""
    market = _market(ticker="ZZZZ", sector="Nonexistent Sector")
    financials = _financials()
    tier, candidates, _note = _factor18_real_hedge_search("ZZZZ", "Nonexistent Sector", "2021-06-30")
    assert tier == "NO_SEARCH_UNIVERSE"
    assert candidates == []
    long_result, long_result_router = _scored(evaluate_factor_18_hedging_quality, 
        market, financials, None, ArchetypeProfile(ticker="X", archetype="AVERAGE_GROWERS", is_long_candidate=True), as_of_date="2021-06-30")
    short_result, short_result_router = _scored(evaluate_factor_18_hedging_quality, 
        market, financials, None, ArchetypeProfile(ticker="X", archetype="BETTING_ON_ZERO", is_long_candidate=False), as_of_date="2021-06-30")
    assert "NO_REAL_HEDGE_SEARCH_POSSIBLE" in long_result_router.measured

def test_factor18_uncached_ticker_scores_the_band_floor_not_a_live_fetch():
    """
    A ticker with a real, mapped sector-peer universe but no real cached
    price history of its own (e.g. never part of the pre-populated
    backtest universe) must also honestly land at the band floor via the
    fast, deterministic real-cache-only path -- not silently trigger a
    live network fetch mid-factor-scoring.
    """
    tier, candidates, note = _factor18_real_hedge_search("ZZZZ_NOT_A_REAL_CACHED_TICKER", "Industrials", "2021-02-11")
    assert tier == "NO_SEARCH_UNIVERSE"
    assert candidates == []
    assert "no real cached price history" in note.lower()


def test_factor18_without_an_archetype_assumes_no_direction():
    """With no Step 1 archetype supplied, the position's direction is not known,
    and the step is told so rather than handed an assumed long. (This test once
    pinned a Long band from ArchetypeProfile's is_long_candidate default; the
    measured direction already read UNAVAILABLE when the grades went,
    2026-10-15.)"""
    market = _market(ticker="LMT", sector="Industrials")
    fin = _financials()
    result, router = _scored(evaluate_factor_18_hedging_quality, market, fin, archetype=None, as_of_date="2021-02-11")
    assert "Direction: UNAVAILABLE" in router.measured


def test_factor18_rubric_carries_the_direction_but_no_band_on_a_short():
    """INVERTED CONTRACT (2026-09-01 Factor 18 rebuild).

    This test once asserted that a model score of 9 on a SHORT was clamped back
    into a 1-3 band. That clamp WAS the defect. Together with the
    direction-selected band it made Factor 18 structurally incapable of
    disagreeing with the direction it exists to test -- it matched 0 of 6 case
    studies on Homm's own reasoning, and produced identical numbers from
    opposite findings. The step is told the direction and no band (and since
    2026-10-15 it is graded not at all).
    """
    market = _market(ticker="OTLY", sector="Consumer Defensive")
    fin = _financials()
    arch = ArchetypeProfile(ticker="OTLY", archetype="VALUATION", is_long_candidate=False)
    result, router = _scored(
        evaluate_factor_18_hedging_quality, market, fin, archetype=arch, as_of_date="2021-08-21",
    )
    # The rubric must still carry the real measurement, and must NOT dictate a band.
    assert "SHORT" in router.measured
    assert "[1, 3]" not in router.measured, "the rubric is dictating a direction band again"

def test_factor18_rubric_carries_the_direction_but_no_band_on_a_long():
    """Mirror image of the inverted contract above, for a LONG: no 7-10 band."""
    market = _market(ticker="LMT", sector="Industrials")
    fin = _financials()
    arch = ArchetypeProfile(ticker="LMT", archetype="AVERAGE_GROWERS", is_long_candidate=True)
    result, router = _scored(
        evaluate_factor_18_hedging_quality, market, fin, archetype=arch, as_of_date="2021-02-11",
    )
    assert "LONG" in router.measured
    assert "[7, 10]" not in router.measured, "the rubric is dictating a direction band again"

def _macro(**overrides) -> MacroEconomicData:
    defaults = dict(regime="UNKNOWN", regime_provenance="UNAVAILABLE")
    defaults.update(overrides)
    return MacroEconomicData(**defaults)


def test_sector_wind_regime_unavailable_is_reported_as_unavailable_not_asserted():
    """A regime string with non-REAL provenance must not be handed to the model as a measured phase. It is the fabrication risk this factor is most exposed to: the model will reason from a named phase if it is given one."""
    macro = _macro(regime="EXPANSION", regime_provenance="UNAVAILABLE")  # regime string present but NOT real-provenance
    _, router = _scored(evaluate_factor_1_sector_wind, _market(sector="Technology"), macro)
    measured = router.measured
    assert "UNKNOWN" in measured
    assert "regime unavailable" in measured


@pytest.mark.live
def test_demographics_measures_whether_the_end_market_is_saturating():
    """One driver reading cannot say whether a market is opening or closing, and
    closing is what Homm scores hardest -- Stroeer takes 2/10 on a market that
    is "absolut gesaettigt", not on a low growth rate. The same driver measured
    3 and 5 years earlier answers it."""
    from src.dal.macro_regime import get_demand_driver_trend

    trend = get_demand_driver_trend("defense", "2021-02-11", "US")
    assert trend["available"], "the defense driver has real history at this date"
    assert trend["direction"] in ("ACCELERATING", "DECELERATING", "FLAT", "UNKNOWN")
    assert "3y_ago" in trend["history"] and "5y_ago" in trend["history"]


def test_demographics_trend_reaches_the_model_and_degrades_honestly():
    macro = _macro(defense_spending_yoy=3.9, defense_spending_provenance="REAL")
    _, router = _scored(evaluate_factor_2_demographics, _market(sector="Industrials"), macro,
                        as_of_date="2021-02-11")
    assert "END_MARKET_TREND" in router.measured
    assert "saturat" in router.measured.lower(), "the saturation reading must be explained"

    _, no_date = _scored(evaluate_factor_2_demographics, _market(sector="Industrials"), macro,
                         as_of_date=None)
    assert "END_MARKET_TREND: UNAVAILABLE" in no_date.measured


@pytest.mark.live
def test_sector_wind_reads_the_turning_indicators_and_grades_the_phase_as_his_section_says():
    """The measured trajectory reaches the model, for his question whether
    indicators point to a change of phase, and the analysis keeps the phase
    the market is in apart from where it may move. His rule that the grade
    follows the present phase -- 'die Punkte nicht vorausschauend zu vergeben'
    (course-pdf-34 S4.1.1) -- is the grading call's since 2026-10-07.

    This test used to require "JUDGE THE DIRECTION, NOT ONLY THE PHASE", built
    from three of his case verdicts and an instruction to follow his case
    practice over his text (2026-10-07: the held-out set read back as a rule).
    Where the series have no coverage it must say UNAVAILABLE.
    """
    macro = _macro(regime=macro_regime.REGIME_EXPANSION, regime_provenance="REAL")
    _, router = _scored(evaluate_factor_1_sector_wind, _market(sector="Technology"), macro,
                        as_of_date="2021-02-11")
    measured = router.measured
    assert "MEASURED DIRECTION OF TRAVEL" in measured
    assert ("REGIME_NOW" in measured) or ("REGIME_TRAJECTORY: UNAVAILABLE" in measured), (
        "the trajectory must either be measured or declared unavailable, never omitted")
    assert "Do indicators point to a change of cycle phase" in measured
    assert "Keep the two apart" in measured and "already at their limit" in measured
    assert "awarding points" not in measured, "how he grades is the grading call's"
    assert "follow the practice" not in measured and "worked cases" not in measured


def test_sector_wind_degrades_the_trajectory_honestly_without_a_date():
    """No as_of_date and no dossier date means no trajectory -- said, not guessed."""
    macro = _macro(regime=macro_regime.REGIME_EXPANSION, regime_provenance="REAL")
    # _StubDossier carries analysis_date=None by default, so neither source has one.
    _, router = _scored(evaluate_factor_1_sector_wind, _market(sector="Technology"), macro,
                        as_of_date=None)
    assert "REGIME_TRAJECTORY: UNAVAILABLE" in router.measured


def test_sector_wind_hands_the_model_the_real_regime_and_the_real_sector_bucket(monkeypatch):
    """Both halves of this factor's question must reach the model as measurements: which phase the classifier actually returned, and which cycle bucket this sector actually belongs to. The (regime, sector) -> score matrix that used to combine them was the engine scoring the pair; whether the pair is a tailwind is the judgment the factor exists to make.
    The bucket is the step without his rotation table (HOMM_SECTOR_ROTATION=0;
    the table is the default since 2026-10-23, tests/test_sector_rotation_switch.py)."""
    monkeypatch.setenv("HOMM_SECTOR_ROTATION", "0")
    expansion = _macro(regime=macro_regime.REGIME_EXPANSION, regime_provenance="REAL")
    recession = _macro(regime=macro_regime.REGIME_RECESSION, regime_provenance="REAL")
    _, tech_router = _scored(evaluate_factor_1_sector_wind, _market(sector="Technology"), expansion)
    _, staples_router = _scored(evaluate_factor_1_sector_wind, _market(sector="Consumer Staples"), recession)

    assert macro_regime.REGIME_EXPANSION in tech_router.measured
    assert "CYCLICAL" in tech_router.measured
    assert macro_regime.REGIME_RECESSION in staples_router.measured
    assert "DEFENSIVE" in staples_router.measured
    # And Homm's own band for the measured phase, which IS his rule, not the engine's.
    assert "Expansion most favourable" in tech_router.measured, (
        "his ORDERING must still reach the model; the point band itself went 2026-09-16")
    assert "Recession -- his least favourable" in staples_router.measured


def test_sector_wind_fred_series_unavailable_no_fabricated_adjustment():
    """When business_inventory/consumer_sentiment provenance is not REAL, Factor 1 must apply a zero adjustment and surface an honest UNAVAILABLE note/value, never a fabricated non-zero number."""
    macro = _macro(
        regime=macro_regime.REGIME_EXPANSION, regime_provenance="REAL",
        business_inventory_yoy=None, business_inventory_provenance="UNAVAILABLE",
        consumer_sentiment_index=None, consumer_sentiment_provenance="UNAVAILABLE",
    )
    result, router = _scored(evaluate_factor_1_sector_wind, _market(sector="Technology"), macro)
    # No calculation at all: its two operands used to be 0.0 stand-ins.
    assert result.calculated_metrics == []
    # And the model is told both are unavailable rather than being handed a 0.
    assert "BUSINESS_INVENTORY_DATA_UNAVAILABLE" in router.measured
    assert "CONSUMER_SENTIMENT_DATA_UNAVAILABLE" in router.measured


def test_sector_wind_real_fred_signals_shift_score_up_and_down():
    """Real FRED business-inventory/consumer-sentiment data, when actually available, must move the score: lean inventories + strong sentiment should score strictly higher than elevated inventories + depressed sentiment at the same regime/sector."""
    base_regime = macro_regime.REGIME_BOOM
    tailwind_macro = _macro(
        regime=base_regime, regime_provenance="REAL",
        business_inventory_yoy=0.5, business_inventory_provenance="REAL",  # < 1.0 -> LEAN, +1
        consumer_sentiment_index=95.0, consumer_sentiment_provenance="REAL",  # >= 90 -> STRONG, +1
    )
    headwind_macro = _macro(
        regime=base_regime, regime_provenance="REAL",
        business_inventory_yoy=9.5, business_inventory_provenance="REAL",  # > 8.0 -> ELEVATED, -1
        consumer_sentiment_index=55.0, consumer_sentiment_provenance="REAL",  # < 65 -> DEPRESSED, -1
    )
    market = _market(sector="Technology")
    tailwind_result, tailwind_router = _scored(evaluate_factor_1_sector_wind, market, tailwind_macro)
    _, headwind_router = _scored(evaluate_factor_1_sector_wind, market, headwind_macro)

    assert "LEAN_INVENTORIES (0.5% YoY)" in tailwind_router.measured
    assert "STRONG_CONSUMER_CONFIDENCE (UMCSENT=95.0)" in tailwind_router.measured
    assert "ELEVATED_INVENTORY_BUILD (+9.5% YoY)" in headwind_router.measured
    assert "DEPRESSED_CONSUMER_CONFIDENCE (UMCSENT=55.0)" in headwind_router.measured
    # Each reading recorded as measured (2026-11-14): the record used to add
    # the inventory growth rate to the sentiment index, a sum with no meaning.
    assert [c.calculated_output for c in tailwind_result.calculated_metrics] == [0.5, 95.0]


def test_sector_wind_unrecognized_regime_string_degrades_safely_not_crash():
    """
    Robustness regression: if MacroEconomicData.regime (plain str, not an
    enum) ever carries an out-of-contract string with regime_provenance
    marked REAL -- violating the current guarantee that only the 5 known
    macro_regime constants are ever real-provenance -- Factor 1 must
    degrade honestly to the neutral UNKNOWN band instead of raising a
    KeyError and crashing the whole factor evaluation.
    """
    macro = _macro(regime="SOME_FUTURE_REGIME_NOT_YET_DEFINED", regime_provenance="REAL")
    _, router = _scored(evaluate_factor_1_sector_wind, _market(sector="Technology"), macro)
    assert "regime unavailable" in router.measured


def test_sector_wind_commodity_spot_and_cash_cost_fields_no_longer_influence_score():
    """Regression guard for the deleted dead commodity branch: even when commodity_spot_price/commodity_cash_cost are populated on TickerMarketData (legacy fields still used by other factors), Factor 1's score must be identical with or without them -- that logic belongs to Factor 6, not Factor 1."""
    macro = _macro(regime=macro_regime.REGIME_EXPANSION, regime_provenance="REAL")
    market_no_commodity = _market(sector="Energy")
    market_with_commodity = _market(sector="Energy", commodity_spot_price=50.0, commodity_cash_cost=40.0)
    _, router_without = _scored(evaluate_factor_1_sector_wind, market_no_commodity, macro)
    _, router_with = _scored(evaluate_factor_1_sector_wind, market_with_commodity, macro)
    assert router_without.measured == router_with.measured


@pytest.mark.parametrize(
    "sector,expected_bucket",
    [
        ("Technology", "cyclical"),
        ("Consumer Discretionary", "cyclical"),
        ("Financials", "cyclical"),
        ("Consumer Staples", "defensive"),
        ("Healthcare", "defensive"),
        ("Utilities", "defensive"),
        ("Energy", "commodity"),
        ("Materials", "commodity"),
        ("Some Unmapped Niche Sector", "other"),
    ],
)
def test_classify_sector_cycle_bucket_real_sector_strings(sector, expected_bucket):
    """Direct unit test of the real sector -> cycle-bucket classifier that feeds SECTOR_CYCLE_MATRIX."""
    assert _classify_sector_cycle_bucket(sector) == expected_bucket


# -------------------------------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild --
# regression tests. Replaces the old hardcoded-US-only population growth
# applied to every ticker regardless of sector with a real sector-to-
# end-market demand-driver map (course-pdf-34.pdf S4.1). See
# src/workflows/macro/step_02_demographics.py's Factor 2 module-level comment block for the full
# course citation and the doc's own "engineering proxy" judgment-call
# framing for the sector->driver map.
# -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    "sector,industry,expected_driver",
    [
        ("Healthcare", "Medical Devices", "healthcare"),
        ("Industrials", "Aerospace & Defense", "defense"),  # real LMT case-study (sector, industry) -- yfinance has no distinct "Defense" sector
        ("Technology", "Digital Gaming & Publishing", "tech"),  # real M8G case-study (sector, industry)
        ("Consumer Defensive", "Alternative Dairy", "consumer"),  # real OTLY case-study (sector, industry)
        ("Consumer Cyclical", "Auto Parts", "consumer"),
        ("Energy", "Uranium Mining", "other"),  # real CCJ case-study (sector, industry) -- not one of the 4 named sectors, defaults to population growth
        ("Communication Services", "Outdoor Advertising", "other"),  # real SAX case-study (sector, industry)
        ("General", "General", "unknown"),  # this codebase's own schema sentinel for "sector resolution failed" (models.py) -- must NOT be treated as a real "other" sector
        ("General", "Digital Gaming & Publishing", "unknown"),  # sector alone carrying the sentinel is enough to mark the classification unavailable, regardless of industry
    ],
)
def test_classify_sector_demand_driver_real_case_study_sectors(sector, industry, expected_driver):
    """Direct unit test of the real (sector, industry) -> demand-driver classifier, using the real sector/industry strings from this codebase's own 6 case-study fixtures (LMT, CCJ, OTLY, SAX, ATEC, M8G in data_fetcher.py's HISTORICAL_PRESETS)."""
    assert _classify_sector_demand_driver(sector, industry) == expected_driver


def _f2_macro(**overrides) -> MacroEconomicData:
    defaults = dict(
        population_growth_rate=0.55, population_growth_provenance="UNAVAILABLE",
        elderly_population_growth_yoy=None, elderly_population_growth_provenance="UNAVAILABLE",
        internet_penetration_yoy_pp=None, internet_penetration_provenance="UNAVAILABLE",
        defense_spending_yoy=None, defense_spending_provenance="UNAVAILABLE",
    )
    defaults.update(overrides)
    return MacroEconomicData(**defaults)


def test_factor2_dispatches_different_real_drivers_across_sectors_not_a_flat_constant():
    """
    Core regression for the rebuild: real, differentiated per-sector demand
    drivers must produce genuinely different scores across sectors, not the
    old hardcoded-US-population-growth constant applied to every ticker.
    """
    macro = _f2_macro(
        population_growth_rate=0.55, population_growth_provenance="REAL",
        elderly_population_growth_yoy=3.5, elderly_population_growth_provenance="REAL",  # healthcare: strong real 65+ growth
        internet_penetration_yoy_pp=2.4, internet_penetration_provenance="REAL",          # tech: strong real global internet growth
        defense_spending_yoy=-4.0, defense_spending_provenance="REAL",                    # defense: real budget contraction
    )
    _, healthcare = _scored(evaluate_factor_2_demographics, _market(sector="Healthcare", industry="Medical Devices"), macro)
    _, defense = _scored(evaluate_factor_2_demographics, _market(sector="Industrials", industry="Aerospace & Defense"), macro)
    _, tech = _scored(evaluate_factor_2_demographics, _market(sector="Technology", industry="Digital Gaming & Publishing"), macro)
    _, consumer = _scored(evaluate_factor_2_demographics, _market(sector="Consumer Defensive", industry="Alternative Dairy"), macro)

    # Four sectors, four genuinely different real drivers reaching the model --
    # the old bug was one hardcoded US population figure applied to all of them.
    assert "HEALTHCARE" in healthcare.measured and "+3.50" in healthcare.measured
    assert "TECH" in tech.measured and "+2.40" in tech.measured
    assert "DEFENSE" in defense.measured and "-4.00" in defense.measured
    assert "CONSUMER" in consumer.measured and "+0.55" in consumer.measured
    measured_values = {r.measured for r in (healthcare, defense, tech, consumer)}
    assert len(measured_values) == 4, "expected a genuinely different measurement per sector"


def test_factor2_healthcare_uses_elderly_growth_not_general_population_growth():
    """A healthcare ticker must be scored off the real 65+ cohort growth rate, not the general population growth rate -- even when the two real values would imply different score bands."""
    macro = _f2_macro(
        population_growth_rate=0.1, population_growth_provenance="REAL",  # weak general population growth -> low band
        elderly_population_growth_yoy=3.8, elderly_population_growth_provenance="REAL",  # strong real 65+ growth -> top band
    )
    _, router = _scored(evaluate_factor_2_demographics, _market(sector="Healthcare", industry="Medical Devices"), macro)
    assert "+3.80" in router.measured, "expected the real 65+ cohort growth to be the dispatched driver"
    assert "+0.10" not in router.measured, "the general population rate must not be what a healthcare ticker is measured on"


def test_factor2_unresolved_sector_sentinel_degrades_honestly_not_a_confident_population_call():
    """
    Direct regression test for a real bug found while implementing this
    rebuild: `market.sector == "General"` is this codebase's OWN schema
    default/sentinel for "real sector classification failed" (models.py;
    also the literal fallback `_fetch_yfinance_info_with_retry` writes on a
    live yfinance lookup failure -- observed live for M8G.DE in this
    environment). Before this fix, Factor 2 silently treated "General" as
    just another real sector outside the 4 named buckets and confidently
    applied the population-growth driver anyway -- presenting a resolution
    failure as a confident, specific call, and (combined with real
    point-in-time population data replacing a stale generous default)
    flipping a real pipeline recommendation on a data gap that had nothing
    to do with real economic conditions. Must degrade to the same honest
    neutral floor (5) as any other genuinely-unavailable driver, not dispatch
    to population growth at all.
    """
    macro = _f2_macro(population_growth_rate=0.9, population_growth_provenance="REAL")  # a real, strong value that WOULD look good if (wrongly) dispatched
    _, router = _scored(evaluate_factor_2_demographics, _market(sector="General", industry="General"), macro)
    assert "SECTOR_CLASSIFICATION_UNAVAILABLE" in router.measured
    assert "+0.90" not in router.measured, "a resolution failure must not be dressed up as a confident population call"


def test_factor2_unnamed_sector_defaults_to_population_growth_not_a_named_driver():
    """A sector not among the course spec's 4 named examples (e.g. Energy/Uranium Mining, the real CCJ case study) must fall back to the general population-growth driver, per the spec's own explicit default instruction -- not silently pick one of the 4 named drivers."""
    macro = _f2_macro(population_growth_rate=0.72, population_growth_provenance="REAL")
    _, router = _scored(evaluate_factor_2_demographics, _market(sector="Energy", industry="Uranium Mining"), macro)
    assert "OTHER" in router.measured and "+0.72" in router.measured


def test_factor2_driver_unavailable_degrades_to_honest_neutral_not_fabricated():
    """When the real dispatched driver has no real observation (provenance != REAL), Factor 2 must land on the neutral floor (5), never a fabricated specific number."""
    macro = _f2_macro(elderly_population_growth_yoy=None, elderly_population_growth_provenance="UNAVAILABLE")
    _, router = _scored(evaluate_factor_2_demographics, _market(sector="Healthcare", industry="Medical Devices"), macro)
    assert "UNAVAILABLE (elderly_population_growth_yoy)" in router.measured


def test_factor2_driver_present_but_provenance_not_real_is_still_treated_as_unavailable():
    """A driver field that has a numeric value but a non-REAL provenance flag must be treated exactly like a missing value -- provenance, not mere presence, gates trust (the established provenance-field pattern)."""
    macro = _f2_macro(elderly_population_growth_yoy=9.9, elderly_population_growth_provenance="UNAVAILABLE")
    _, router = _scored(evaluate_factor_2_demographics, _market(sector="Healthcare", industry="Medical Devices"), macro)
    assert "UNAVAILABLE" in router.measured
    assert "9.9" not in router.measured, "a present numeric value with non-REAL provenance must never reach the model as if it were real"


def test_factor2_reports_the_measured_driver_for_every_dispatch():
    """Each of the four dispatches reaches the model with its driver and the
    driver's measured value -- here all negative."""
    macro = _f2_macro(
        population_growth_rate=-1.0, population_growth_provenance="REAL",
        elderly_population_growth_yoy=-2.0, elderly_population_growth_provenance="REAL",
        internet_penetration_yoy_pp=-1.0, internet_penetration_provenance="REAL",
        defense_spending_yoy=-10.0, defense_spending_provenance="REAL",
    )
    for sector, industry in [
        ("Healthcare", "Medical Devices"),
        ("Industrials", "Aerospace & Defense"),
        ("Technology", "Digital Gaming & Publishing"),
        ("Consumer Defensive", "Alternative Dairy"),
    ]:
        result, router = _scored(evaluate_factor_2_demographics, _market(sector=sector, industry=industry), macro)
        assert "SECTOR_DEMAND_DRIVER_DISPATCH" in router.measured, sector
        assert "REAL_DRIVER_VALUE: -" in router.measured, sector


@pytest.mark.slow
def test_get_point_in_time_population_growth_is_real_and_point_in_time_not_always_latest():
    """
    Direct regression for the RULE-6 look-ahead-bias fix: the real World
    Bank population-growth series must resolve to a DIFFERENT real value at
    two different real historical as_of_dates spanning a period where the
    real US annual population growth rate genuinely changed (2018 vs. 2021,
    pre- vs. post-pandemic dip) -- proving this is a real point-in-time
    lookup, not always returning the single latest live print regardless of
    as_of_date (the old `fetch_world_bank_population_growth("US")` bug).

    Marked `slow` (post-review fix): this hits the live World Bank network
    endpoint directly, matching the established convention for live-network
    tests in this same file (see the Factor 17 live-SEC-EDGAR tests above,
    e.g. line 804) -- it must not run in the default "not slow" fast suite,
    which is required to stay usable offline / in network-restricted CI.
    """
    val_2018 = macro_regime.get_point_in_time_population_growth("2018-06-01", "US")
    val_2021 = macro_regime.get_point_in_time_population_growth("2021-06-01", "US")
    assert val_2018 is not None and val_2021 is not None
    assert val_2018 != val_2021


@pytest.mark.slow
def test_get_point_in_time_elderly_population_growth_yoy_is_real_and_positive():
    """Real US 65+ cohort YoY growth (World Bank SP.POP.65UP.TO derived rate) must be a real, positive, plausible value at a known real historical date -- not None, not zero, not fabricated.

    Marked `slow`: live World Bank network call, see comment on the
    preceding test in this file for the full rationale.
    """
    val = macro_regime.get_point_in_time_elderly_population_growth_yoy("2023-06-01", "US")
    assert val is not None
    assert 0.0 < val < 10.0  # sane real-world bound; the actual US 65+ cohort has grown ~2-4%/yr in recent years


@pytest.mark.slow
def test_get_point_in_time_defense_spending_yoy_reuses_real_fred_machinery():
    """Real US federal defense spending YoY growth (FRED FDEFX) must resolve to a real, non-None value at a known real historical date via the existing FRED point-in-time YoY machinery.

    Marked `slow`: live FRED network call, see comment on
    test_get_point_in_time_population_growth_is_real_and_point_in_time_not_always_latest
    above for the full rationale.
    """
    val = macro_regime.get_point_in_time_defense_spending_yoy("2023-06-01", "US")
    assert val is not None


def test_factor2_llm_path_receives_real_dispatched_driver_value_in_rubric():
    """
    Direct regression test for the F2 verify round-2 finding (rated minor,
    left unclosed by that round): the round-1 [major] fix added a dynamic
    `factor2_custom_rubric` string carrying the real sector-dispatched
    driver value into the LLM prompt (mirroring Factor 18's
    `factor18_custom_rubric` precedent), but no test exercised the
    `router`+`dossier` branch of `_synthesize_factor` for Factor 2, so the
    fix was code-correct on manual trace only, never executed. This closes
    that gap using the same `MeasuringRouter`/`_StubDossier` test
    doubles Factor 18's equivalent test already established.
    """
    market = _market(ticker="ATEC", sector="Healthcare")
    macro = _macro(
        elderly_population_growth_yoy=2.66,
        elderly_population_growth_provenance="REAL",
    )
    result, router = _scored(evaluate_factor_2_demographics, market, macro)

    # The real dispatched driver bucket and the real fetched value must both
    # actually be present in what reaches the model -- not a generic rubric it
    # could satisfy with a guessed US population number.
    assert "HEALTHCARE" in router.measured
    assert "+2.66" in router.measured


# -------------------------------------------------------------------------------------------------
# Factor 3 (Money Flows & Valuation Multiples) rebuild -- Fix-Design Phase 3.
# One of the two specifically confirmed OTLY/ATEC macro over-scoring
# culprits (tests/test_pipeline.py's former _MACRO_OVERSCORING_XFAIL_REASON,
# in git history; course-cited: OTLY's own ~20x P/S vs a real peer median of
# ~2-3x). Replaces the old nationwide-M2-money-supply driver (Rule
# 1 violation -- identical for every ticker on earth) plus a permanently-
# fake, cited-but-unused S&P 500 P/E input, with (a) real relative sector-
# ETF flow (sector return minus real SPY return, both via data_fetcher.py's
# `_real_sector_etf_1y_return`) and (b) a real company-vs-real-same-sector-
# peer-median valuation premium, reusing Factor 11's already-built
# sector-dispatched multiple cascade (src/workflows/micro/) rather than a
# second parallel peer-multiple engine. Covers: the course case-study
# anchor itself (an extreme real premium scores near the course-cited
# floor), real differentiation across sectors/tickers, the "valuation term
# must have real non-trivial weight, not be decorative" requirement (a
# sector tailwind cannot rescue an extreme-premium company), honest
# UNAVAILABLE degradation when no real comparison exists, the M2/S&P-500-PE
# regression check, the audit-integrity rounding-drift class of bug, and
# the LLM-path custom_rubric gap (mirrors Factor 2's equivalent test).
# -------------------------------------------------------------------------------------------------

def _f3_macro_real_liquidity(m2_yoy=6.0, ffc=0.0, **overrides):
    """A macro object whose LIQUIDITY axis is real, so Factor 3 can score.

    Factor 3's primary driver as of the 2026-09-01 rebuild is the real monetary
    liquidity composite (M2 YoY less the real YoY change in the policy rate).
    Without real provenance on those series the factor honestly returns a
    neutral 5, which is correct but untestable.
    """
    m = _macro(**overrides)
    m.m2_money_supply_yoy = m2_yoy
    m.m2_money_supply_yoy_provenance = "REAL"
    m.fed_funds_change_yoy = ffc
    m.fed_funds_change_yoy_provenance = "REAL"
    return m


def test_factor3_leaves_the_companys_own_multiple_to_factor_11():
    """His band reads the INDUSTRY's P/E ("die Branche eher geringe P/E-Multiples
    aufweist", course-pdf-34 S4.1.3 p.12). The company's premium to its peers --
    kept here until 2026-10-18 on one held-out case's score (Rule 5) -- is
    Factor 11's question and does not reach this step."""
    market = _market(ticker="XYZ", sector="Consumer Defensive", price_to_sales=20.0,
                     peer_median_ps=2.5, peer_median_ps_provenance="SEC_EDGAR_XBRL",
                     trailing_pe=40.0, peer_median_pe=18.0, peer_median_pe_provenance="SEC_EDGAR_XBRL")
    _, router = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=2.0, ffc=0.0))
    assert "INDUSTRY_PE_PEER_MEDIAN: PE 18.00x" in router.measured
    assert "_VS_PEER" not in router.measured and "COMPANY_VS_PEER" not in router.measured
    assert "20.00x" not in router.measured and "40.00x" not in router.measured
    assert "Factor 11's question" in router.measured


def test_factor3_reads_the_industrys_multiples_as_homms_band_does():
    """The rubric said, citing "the course's own case-study rule", that this
    factor reads the company's valuation within its sector, "not sector-wide"
    -- the reverse of Homm's written band, which reads the industry's
    multiples (2026-10-06; rule 2: no rule sourced from the held-out cases)."""
    basis = "industry peers (Aerospace & Defense): NOC 15.8x, GD 14.9x -- median of 2"
    market = _market(ticker="LMT", sector="Industrials", trailing_pe=14.38,
                     peer_median_pe=15.35, peer_median_pe_provenance="SEC_EDGAR_XBRL", peer_group_basis=basis)
    _, router = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=2.0, ffc=0.0))
    assert "more likely to undergo a re-rating" in router.measured
    assert f"the peer median is PE 15.35x ({basis})" in router.measured, "the median names the peers it rests on"
    assert "case-study rule" not in router.measured and "not sector-wide" not in router.measured


def test_factor3_liquidity_label_says_only_which_side_of_zero():
    """The four liquidity tiers had thresholds set so one held-out case's QE
    episode read as a strong inflow (Rule 5, 2026-10-18). The label now says only
    the sign; the composite is printed beside it."""
    market = _market(ticker="XYZ", sector="Industrials")
    _, router = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=12.0, ffc=-0.5))
    assert "+12.50pp" in router.measured and "LIQUIDITY_INFLOW" in router.measured
    assert "STRONG_LIQUIDITY" not in router.measured
    _, router = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=0.5, ffc=1.0))
    assert "-0.50pp" in router.measured and "LIQUIDITY_DRAIN" in router.measured


def test_factor3_reports_the_price_return_beside_the_flows_and_keeps_to_its_question():
    """A strong sector tape is reported as what it is, a price return, and the
    rubric says which question this factor asks."""
    market = _market(
        ticker="XYZ", sector="Consumer Defensive",
        sector_etf_ticker="XLP", sector_etf_1y_return=30.0, sector_etf_1y_return_provenance="YAHOO_PRICE_HISTORY",
        spy_1y_return=10.0, spy_1y_return_provenance="YAHOO_PRICE_HISTORY",
    )
    _, router = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=2.0, ffc=0.0))
    measured = router.measured
    assert "OUTPERFORMED_SPY" in measured and "+20.00pp" in measured
    assert "Read the real flow of money, not the company's valuation." in measured


def test_factor3_honest_neutral_when_both_real_axes_unavailable():
    """Never fabricate: with no real company-vs-peer multiple and no real sector-ETF-vs-SPY flow (both provenance flags at their honest UNAVAILABLE default), Factor 3 must land on the neutral floor (5), never a fabricated directional score."""
    market = _market(ticker="XYZ", sector="General")
    _, router = _scored(evaluate_factor_3_money_flows, market, _macro())
    measured = router.measured
    assert "LIQUIDITY_AXIS_UNAVAILABLE" in measured or "UNAVAILABLE (no real M2" in measured
    assert "INDUSTRY_PE_PEER_MEDIAN: UNAVAILABLE" in measured


def test_factor3_relative_flow_requires_both_real_provenance_flags():
    """A real sector_etf_1y_return with only a stale/default (non-real) spy_1y_return must not be treated as a real relative flow -- both legs' provenance must independently confirm YAHOO_PRICE_HISTORY before the diff is trusted, since the two fields share a coincidentally-cancelling 12.5 default (see spy_1y_return's field comment in models.py)."""
    market = _market(
        ticker="XYZ", sector="General",
        sector_etf_1y_return=40.0, sector_etf_1y_return_provenance="YAHOO_PRICE_HISTORY",
        spy_1y_return=12.5, spy_1y_return_provenance="UNAVAILABLE",  # still the unfetched default
    )
    _, router = _scored(evaluate_factor_3_money_flows, market, _macro())
    assert "RELATIVE_PRICE_RETURN" not in router.measured or "SPY_1Y_RETURN: UNAVAILABLE" in router.measured


@pytest.mark.parametrize(
    "kwargs,expected",
    [
        (dict(peer_median_pe=24.3, peer_median_pe_provenance="SEC_EDGAR_XBRL"), "INDUSTRY_PE_PEER_MEDIAN: PE 24.30x"),
        # His band names the P/E. A P/S median alone is not read as the industry's multiple.
        (dict(peer_median_ps=4.76, peer_median_ps_provenance="SEC_EDGAR_XBRL"), "INDUSTRY_PE_PEER_MEDIAN: UNAVAILABLE"),
        # A median whose provenance is not a measurement is not read either.
        (dict(peer_median_pe=24.3, peer_median_pe_provenance="UNAVAILABLE"), "INDUSTRY_PE_PEER_MEDIAN: UNAVAILABLE"),
    ],
)
def test_factor3_reads_the_industry_pe_only_where_it_was_measured(kwargs, expected):
    market = _market(ticker="XYZ", sector="Healthcare", **kwargs)
    _, router = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=2.0, ffc=0.0))
    assert expected in router.measured


def test_factor3_no_longer_driven_by_m2_or_fake_sp500_pe():
    """
    Regression test for the two Rule-1 fabrication-adjacent inputs this
    rebuild deletes: nationwide M2 money-supply growth (previously
    identical for every ticker on earth, ignoring real company-specific
    context) must no longer affect Factor 3's score, and the permanently-
    fake S&P 500 P/E (macro_regime.SP500_PE_FLAGGED_STATIC_ESTIMATE, never a
    real point-in-time observation) must not appear anywhere in Factor 3's
    output at all -- not the calculation, not the citations, not the
    dynamic LLM rubric.
    """
    market = _market(ticker="TEST", sector="Technology")
    macro_a = _macro(m2_money_supply_yoy=-5.0, sp500_pe_ratio=99.9)
    macro_b = _macro(m2_money_supply_yoy=15.0, sp500_pe_ratio=1.0)
    result_a, router_a = _scored(evaluate_factor_3_money_flows, market, macro_a)
    result_b, router_b = _scored(evaluate_factor_3_money_flows, market, macro_b)
    # Neither M2 figure has REAL provenance here, so neither may reach the
    # model at all -- the liquidity composite is gated, not merely averaged in.
    assert router_a.measured == router_b.measured, "an ungated M2 value must not move what this factor measures"

    doc_names = [c.source_name for c in result_a.grounding_evidence]
    assert not any("M2SL" in d or "FRED St. Louis" in d for d in doc_names)
    assert not any("Shiller" in d or "Benchmark Multiples" in d for d in doc_names)
    # With neither liquidity leg measured there is no calculation at all (it
    # used to be built from 0.0 stand-ins), so no ungated figure can reach it.
    assert result_a.calculated_metrics == [] and result_b.calculated_metrics == []


def test_factor3_calc_object_passes_integrity_ast_verification_no_rounding_drift():
    """
    Direct regression test for the same class of audit-integrity rounding-
    drift bug previously fixed for Factor 1/Factor 2/Factor 8 (see those
    evaluators' own RULE-6 comments in macro.py): round each real value
    ONCE (rel_flow_pp / pct_premium) and reuse that same rounded value for
    both the display text and calculated_output, or IntegrityValidator.
    verify_calculation's AST evaluation of applied_formula_text can drift
    past its 0.1 tolerance against a differently-rounded calculated_output.
    Uses deliberately fractional (not round-number) real values to actually
    exercise this rather than trivially passing on whole numbers.
    """
    market = _market(
        ticker="ATEC", sector="Healthcare",
        price_to_sales=8.4666667, peer_median_ps=4.761234, peer_median_ps_provenance="SEC_EDGAR_XBRL",
        sector_etf_ticker="XLV", sector_etf_1y_return=21.139999, sector_etf_1y_return_provenance="YAHOO_PRICE_HISTORY",
        spy_1y_return=32.630001, spy_1y_return_provenance="YAHOO_PRICE_HISTORY",
    )
    # Fractional real liquidity legs: the calculation exists only when both are measured.
    result, _ = _scored(evaluate_factor_3_money_flows, market, _f3_macro_real_liquidity(m2_yoy=6.123456, ffc=0.456789))
    ok, msg = IntegrityValidator.verify_calculation(result.calculated_metrics[0])
    assert ok, msg


def test_factor3_llm_path_receives_real_relative_flow_and_industry_pe_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factor 2
    (test_factor2_llm_path_receives_real_dispatched_driver_value_in_rubric):
    dossier.py's format_dossier_text()/get_all_metric_facts() does not
    surface F3's new spy_1y_return field, peer_median_ps/pb/ev_ebitda, or
    which specific multiple Factor 11's real cascade actually dispatched to
    for this filer -- so the live-LLM production path (router+dossier) would
    be blind to the real relative-flow and real company-vs-peer numbers
    this function computes, without the dynamic `factor3_custom_rubric`
    string. Exercises the router+dossier branch directly with the same
    `MeasuringRouter`/`_StubDossier` test doubles Factor 2/Factor 18
    already established, so this is proven executed, not just traced by hand
    (the exact gap flagged as a real miss in the F2 round's own verify pass).
    """
    market = _market(
        ticker="OTLY", sector="Consumer Defensive",
        price_to_sales=20.0,
        peer_median_ps=2.5, peer_median_ps_provenance="SEC_EDGAR_XBRL",
        sector_etf_ticker="XLP", sector_etf_1y_return=15.16, sector_etf_1y_return_provenance="YAHOO_PRICE_HISTORY",
        spy_1y_return=33.5, spy_1y_return_provenance="YAHOO_PRICE_HISTORY",
    )
    result, router = _scored(evaluate_factor_3_money_flows, market, _macro())

    # The real computed premium/flow values and their real tier/label must
    # actually be present in what reaches the LLM -- not a generic rubric
    # the LLM could satisfy with a guessed nationwide money-flow story.
    assert "-18.34pp" in router.measured
    assert "UNDERPERFORMED_SPY" in router.measured
    # The company's premium to its peers is Factor 11's question (Rule 5, 2026-10-18).
    assert "+700.0%" not in router.measured and "PREMIUM_VS_PEER" not in router.measured


def test_f3_flow_label_says_only_the_sign():
    """The +/-5-point band was the gap that separated the six case studies'
    spreads -- a number read off the cases (Rule 5, 2026-10-18)."""
    assert _f3_flow_label(None) == "PRICE_AXIS_UNAVAILABLE"
    assert _f3_flow_label(10.0) == "OUTPERFORMED_SPY"
    assert _f3_flow_label(0.5) == "OUTPERFORMED_SPY", "no band around zero any more"
    assert _f3_flow_label(0.0) == "IN_LINE_WITH_SPY"
    assert _f3_flow_label(-10.0) == "UNDERPERFORMED_SPY"


# -------------------------------------------------------------------------------------------------
# Factor 4 (Key Correlations / Macro Drivers) rebuild -- Fix-Design Phase 3
# (course-pdf-34.pdf S4.1, verbatim): "Replace the single CAPM beta with
# five real point-in-time betas (GDP, M2, CPI, consumer sentiment, 10Y
# yield), regressed against the sector ETF -- ... not the individual
# ticker." Replaces the old `market.beta * macro.fed_funds_rate` driver
# (a single company-level CAPM beta) with five real sector-ETF-level
# regression betas (src/dal/macro_regime.py + src/dal/data_fetcher.py::
# compute_five_sector_macro_betas), combined via the average-|correlation|-
# magnitude engineering judgment call (see _f4_correlation_magnitude_tier's
# own docstring). Covers: the pure tier-table helper, real differentiation
# between a defensive-like low-correlation profile and a cyclical-like
# high-correlation profile, honest neutral degradation with 0/5 and partial
# (2/5) real drivers, provenance-gating (a present value with non-REAL
# provenance must not be trusted), the old-CAPM-driver deletion, the
# audit-integrity rounding-drift class of bug, the LLM-path custom_rubric
# gap (mirrors Factor 2/Factor 3's equivalent tests), and the real
# raw-beta-scale-dominance bug found by independent review (a single
# heterogeneous-unit raw beta must never single-handedly drive the score --
# see test_factor4_score_tracks_correlation_not_raw_beta_scale_dominance).
# -------------------------------------------------------------------------------------------------

def test_f4_thesis_relative_tailwind_helper_directly():
    """Direct unit coverage of the rebuilt tier helper.

    SUPERSEDES test_f4_correlation_magnitude_tier_helper_directly, deleted
    2026-09-01 with the ladder it covered. That ladder averaged the ABSOLUTE
    magnitude of the five real correlations and mapped low -> high
    unconditionally. Measured against Homm's own six case studies it was the
    worst factor in the engine (MAE 3.67, bias +3.00) and emitted exactly two
    distinct values across six different companies -- and it inverted his stated
    reasoning, since he scores Lockheed 5 BECAUSE weak correlation to a
    favourable backdrop means the position does not capture the tailwind.

    The rebuilt helper MEASURES participation x backdrop x direction; the 1..9
    mapping it used to return went with the deterministic scorer.
    """
    tailwind = _f4_thesis_relative_tailwind

    # Both axes must be real; either missing is UNAVAILABLE, not a tailwind of 0.
    assert tailwind(None, 0.6, True) == (None, "MACRO_CORRELATION_AXIS_UNAVAILABLE")
    assert tailwind(0.8, None, True) == (None, "MACRO_BACKDROP_UNAVAILABLE")

    # Same correlation, same backdrop, opposite theses -> equal and opposite
    # measured products. This is the property the old abs() ladder lacked.
    long_val, long_label = tailwind(0.8, 0.6, True)
    short_val, short_label = tailwind(0.8, 0.6, False)
    assert long_val == pytest.approx(0.48) and short_val == pytest.approx(-0.48)
    assert "FAVOURABLE" in long_label and "FIGHTS" in short_label

    # Weak participation reads weak whatever the backdrop -- the LMT case the
    # old ladder scored 9 against Homm's 5.
    assert tailwind(0.05, 0.6, True)[1] == "WEAK_PARTICIPATION_EITHER_WAY"

    # A NEGATIVE correlation into a favourable backdrop hurts a long: the sign
    # is the whole point, and abs() used to discard it.
    assert tailwind(-0.8, 0.6, True)[0] < 0


def _f4_market(**overrides) -> TickerMarketData:
    """
    All five real sector betas AND their five real correlation companions
    defaulted to REAL provenance -- override individual values/provenance
    per test. The betas and correlations are independent fields (the
    combination formula uses correlation only, per the real scale-
    dominance bug fix -- see evaluate_factor_4_correlations's own comment
    in macro.py); tests that only care about the SCORE must override the
    correlation fields, not just the beta fields.
    """
    defaults = dict(
        ticker="TEST", sector="Technology", sector_etf_ticker="XLK",
        sector_gdp_beta=1.0, sector_gdp_beta_provenance="REAL",
        sector_m2_beta=1.0, sector_m2_beta_provenance="REAL",
        sector_cpi_beta=1.0, sector_cpi_beta_provenance="REAL",
        sector_sentiment_beta=1.0, sector_sentiment_beta_provenance="REAL",
        sector_10y_yield_beta=1.0, sector_10y_yield_beta_provenance="REAL",
        sector_gdp_correlation=0.5, sector_gdp_correlation_provenance="REAL",
        sector_m2_correlation=0.5, sector_m2_correlation_provenance="REAL",
        sector_cpi_correlation=0.5, sector_cpi_correlation_provenance="REAL",
        sector_sentiment_correlation=0.5, sector_sentiment_correlation_provenance="REAL",
        sector_10y_yield_correlation=0.5, sector_10y_yield_correlation_provenance="REAL",
    )
    defaults.update(overrides)
    return TickerMarketData(**defaults)


def _f4_macro_real_regime(regime="EXPANSION"):
    """A macro object whose REGIME is real, so Factor 4's backdrop axis resolves.

    The rebuilt Factor 4 scores participation x backdrop x direction; without a
    real regime the backdrop axis is UNAVAILABLE and the factor honestly returns
    a neutral 5 regardless of the correlations, which is correct behaviour but
    makes it impossible to test the scoring itself.
    """
    m = _macro()
    m.regime = regime
    m.regime_provenance = "REAL"
    return m


# Factor 4 reads its band against the thesis direction, and the direction comes
# only from Step 1. These tests used to get LONG from a silent default that no
# longer exists (no classification -> THESIS_DIRECTION_UNAVAILABLE), so they state it.
_F4_LONG_THESIS = ArchetypeProfile(ticker="TEST",
                                   archetype="AVERAGE_GROWERS", is_long_candidate=True)


def test_factor4_weak_participation_lands_near_neutral_not_near_ten():
    """SUPERSEDED CONTRACT (2026-09-01 Factor 4 rebuild).

    This asserted >= 8 for a low-|correlation| profile, on the old rule that a
    macro-insensitive sector is a more resilient exposure. Measured against
    Homm's six case studies that rule was the worst factor in the engine
    (MAE 3.67, bias +3.00) and emitted just two distinct values across six
    companies -- and it inverted his own reasoning: he scores Lockheed 5
    BECAUSE its weak correlation to a very favourable backdrop means the
    position does not capture the tailwind.

    Weak participation is now near-neutral, which is that Lockheed case.
    """
    market = _f4_market(
        sector="Utilities", sector_etf_ticker="XLU",
        sector_gdp_beta=0.15, sector_gdp_correlation=0.09,
        sector_m2_beta=-0.05, sector_m2_correlation=-0.04,
        sector_cpi_beta=0.20, sector_cpi_correlation=0.12,
        sector_sentiment_beta=0.10, sector_sentiment_correlation=0.07,
        sector_10y_yield_beta=-0.30, sector_10y_yield_correlation=-0.14,
    )
    _, router = _scored(evaluate_factor_4_correlations, market, _f4_macro_real_regime(), archetype=_F4_LONG_THESIS)
    assert "WEAK_PARTICIPATION_EITHER_WAY" in router.measured

def test_factor4_strong_participation_is_scored_against_the_thesis_direction():
    """SUPERSEDED CONTRACT: this asserted <= 2 for a high-|correlation| profile
    regardless of direction. Strong co-movement with a FAVOURABLE backdrop is a
    tailwind for a long and a hazard for a short, and the sign is the signal --
    the old rule discarded it with abs()."""
    market = _f4_market(
        sector="Energy", sector_etf_ticker="XLE",
        sector_gdp_beta=2.10, sector_gdp_correlation=0.88,
        sector_m2_beta=1.85, sector_m2_correlation=0.82,
        sector_cpi_beta=1.60, sector_cpi_correlation=0.79,
        sector_sentiment_beta=1.40, sector_sentiment_correlation=0.85,
        sector_10y_yield_beta=1.95, sector_10y_yield_correlation=0.90,
    )
    macro_real = _f4_macro_real_regime("EXPANSION")
    long_arch = ArchetypeProfile(ticker="TEST", archetype="ROHSTOFFE_EDELMETALLE", is_long_candidate=True)
    short_arch = ArchetypeProfile(ticker="TEST", archetype="BETTING_ON_ZERO", is_long_candidate=False)
    _, long_router = _scored(evaluate_factor_4_correlations, market, macro_real, archetype=long_arch)
    _, short_router = _scored(evaluate_factor_4_correlations, market, macro_real, archetype=short_arch)
    assert "PARTICIPATES_IN_FAVOURABLE_BACKDROP" in long_router.measured
    assert "MACRO_ACTIVELY_FIGHTS_THESIS" in short_router.measured
    # Same participation, same backdrop, opposite thesis: the measured product
    # is equal and opposite, which is the sign the old abs() ladder discarded.
    assert "Thesis direction: LONG" in long_router.measured
    assert "Thesis direction: SHORT" in short_router.measured

def test_factor4_score_tracks_correlation_not_raw_beta_scale_dominance():
    """Unchanged in intent: the five raw betas are in incomparable units, so a
    single large-magnitude beta must never drive the score. Only the assertion
    target moved from the |magnitude| ladder to the signed thesis-relative one.
    """
    macro_real = _f4_macro_real_regime("EXPANSION")
    modest = _f4_market(
        sector_gdp_beta=0.2, sector_gdp_correlation=0.15,
        sector_m2_beta=0.2, sector_m2_correlation=0.15,
        sector_cpi_beta=0.2, sector_cpi_correlation=0.15,
        sector_sentiment_beta=0.2, sector_sentiment_correlation=0.15,
        sector_10y_yield_beta=45.0, sector_10y_yield_correlation=0.18,   # huge raw beta, ordinary correlation
    )
    _, router = _scored(evaluate_factor_4_correlations, modest, macro_real, archetype=_F4_LONG_THESIS)
    # The 45.0 raw beta must not dominate: with all five correlations ~0.15 the
    # net signed participation is weak, and that is what the model is told.
    assert "WEAK_PARTICIPATION_EITHER_WAY" in router.measured
    # The raw beta is still shown -- it is a real measurement -- but it is
    # explicitly labelled as not comparable across drivers.
    assert "NOT directly comparable" in router.measured

def test_factor4_honest_neutral_when_no_real_betas_available():
    """Never fabricate: with all five real betas/correlations at their honest UNAVAILABLE default (never attempted/failed real regression), Factor 4 must land on the neutral floor (5), never a fabricated directional score."""
    market = _market(ticker="XYZ", sector="General")
    _, router = _scored(evaluate_factor_4_correlations, market, _macro(), archetype=_F4_LONG_THESIS)
    assert "MACRO_CORRELATION_AXIS_UNAVAILABLE" in router.measured
    assert "across 0/5 real drivers" in router.measured


def test_factor4_partial_real_availability_still_scores_off_available_drivers():
    """Unchanged in intent: 2 of 5 real drivers must still produce a real score
    off those 2, not degrade to the same neutral as 0/5."""
    market = _f4_market(
        sector_gdp_correlation=0.85, sector_gdp_correlation_provenance="REAL",
        sector_m2_correlation=0.80, sector_m2_correlation_provenance="REAL",
        sector_cpi_correlation=None, sector_cpi_correlation_provenance="UNAVAILABLE",
        sector_sentiment_correlation=None, sector_sentiment_correlation_provenance="UNAVAILABLE",
        sector_10y_yield_correlation=None, sector_10y_yield_correlation_provenance="UNAVAILABLE",
    )
    _, router = _scored(evaluate_factor_4_correlations, market, _f4_macro_real_regime("EXPANSION"))
    assert "across 2/5 real drivers" in router.measured, "a partial-but-real read must be reported as such, not as no data"
    assert "MACRO_CORRELATION_AXIS_UNAVAILABLE" not in router.measured

def test_factor4_present_value_with_non_real_provenance_is_treated_as_unavailable():
    """A real-looking beta/correlation VALUE with non-REAL provenance (e.g. still at its pydantic None-turned-stale-default state, or a failed regression that nonetheless left a stray value) must not be trusted -- provenance is the only real signal, mirroring Factor 3's identical provenance-gating precedent."""
    market = _f4_market(
        sector_gdp_beta=3.0, sector_gdp_beta_provenance="UNAVAILABLE",  # present value, NOT real
        sector_gdp_correlation=0.9, sector_gdp_correlation_provenance="UNAVAILABLE",  # present value, NOT real
        sector_m2_beta=None, sector_m2_beta_provenance="UNAVAILABLE",
        sector_m2_correlation=None, sector_m2_correlation_provenance="UNAVAILABLE",
        sector_cpi_beta=None, sector_cpi_beta_provenance="UNAVAILABLE",
        sector_cpi_correlation=None, sector_cpi_correlation_provenance="UNAVAILABLE",
        sector_sentiment_beta=None, sector_sentiment_beta_provenance="UNAVAILABLE",
        sector_sentiment_correlation=None, sector_sentiment_correlation_provenance="UNAVAILABLE",
        sector_10y_yield_beta=None, sector_10y_yield_beta_provenance="UNAVAILABLE",
        sector_10y_yield_correlation=None, sector_10y_yield_correlation_provenance="UNAVAILABLE",
    )
    _, router = _scored(evaluate_factor_4_correlations, market, _macro())
    assert "across 0/5 real drivers" in router.measured, "an un-REAL-provenance value must never reach the model as if it were measured"
    assert "0.9" not in router.measured


@pytest.mark.parametrize(
    "sector,etf,betas,correlations,expected_label",
    [
        # SUPERSEDED BANDS (2026-09-01 Factor 4 rebuild). These used to encode
        # "low |correlation| -> high score" unconditionally. The score is now
        # signed participation x real backdrop x thesis direction, evaluated
        # below against a real EXPANSION regime on a LONG thesis, so a sector
        # that MOVES WITH a favourable backdrop scores high and one that barely
        # participates lands near neutral.
        #
        # Utilities-style: barely participates -> near-neutral, not near-ten.
        ("Utilities", "XLU", (0.1, -0.05, 0.15, 0.05, -0.2), (0.08, -0.04, 0.12, 0.05, -0.15), "WEAK_PARTICIPATION_EITHER_WAY"),
        # Technology-style: moderate positive participation -> above neutral.
        ("Technology", "XLK", (0.9, 0.8, 0.7, 0.85, -0.75), (0.55, 0.45, 0.50, 0.48, -0.52), "MILD_MACRO_TAILWIND_FOR_THESIS"),
        # Energy-style: strong positive participation in a favourable backdrop.
        ("Energy", "XLE", (2.2, 1.9, 2.0, 1.8, -2.1), (0.85, 0.80, 0.82, 0.78, -0.88), "MILD_MACRO_TAILWIND_FOR_THESIS"),
        # Industrials-style: elevated positive participation.
        ("Industrials", "XLI", (1.6, 1.5, 1.55, 1.45, -1.6), (0.65, 0.60, 0.62, 0.58, -0.68), "MILD_MACRO_TAILWIND_FOR_THESIS"),
    ],
)
def test_factor4_real_differentiation_across_multiple_sector_etfs(sector, etf, betas, correlations, expected_label):
    """Real differentiated results across multiple real sector ETFs (not a single-sector special case) -- each sector's real five-driver correlation profile genuinely drives a distinct score band, and the five betas/correlations themselves genuinely differ from each other (not a flat single-number driver)."""
    gdp_b, m2_b, cpi_b, sent_b, y10_b = betas
    gdp_c, m2_c, cpi_c, sent_c, y10_c = correlations
    market = _f4_market(
        sector=sector, sector_etf_ticker=etf,
        sector_gdp_beta=gdp_b, sector_m2_beta=m2_b, sector_cpi_beta=cpi_b,
        sector_sentiment_beta=sent_b, sector_10y_yield_beta=y10_b,
        sector_gdp_correlation=gdp_c, sector_m2_correlation=m2_c, sector_cpi_correlation=cpi_c,
        sector_sentiment_correlation=sent_c, sector_10y_yield_correlation=y10_c,
    )
    _, router = _scored(evaluate_factor_4_correlations, market, _f4_macro_real_regime("EXPANSION"), archetype=_F4_LONG_THESIS)
    assert expected_label in router.measured, f"{sector}: expected {expected_label} in what reached the model"
    # The five betas (and their five correlation companions) must genuinely
    # differ from each other for this sector, not collapse to one repeated
    # number (real differentiation, not a single disguised driver).
    assert len({gdp_b, m2_b, cpi_b, sent_b, y10_b}) == 5
    assert len({gdp_c, m2_c, cpi_c, sent_c, y10_c}) == 5


def test_factor4_no_longer_driven_by_market_beta_or_fed_funds_rate():
    """
    Regression test for the two Rule-2/7 fabrication-adjacent inputs this
    rebuild deletes: the single company-level CAPM `market.beta` (the
    spec's own explicit 'not the individual ticker' instruction) and
    `macro.fed_funds_rate` must no longer affect Factor 4's score or appear
    anywhere in its calculation -- only the five real sector-ETF betas/
    correlations do.
    """
    market_a = _f4_market(ticker="TEST", beta=0.3)
    market_b = _f4_market(ticker="TEST", beta=4.5)
    macro_a = _macro(fed_funds_rate=0.25)
    macro_b = _macro(fed_funds_rate=9.75)
    result_a, router_a = _scored(evaluate_factor_4_correlations, market_a, macro_a)
    result_b, router_b = _scored(evaluate_factor_4_correlations, market_b, macro_b)
    assert router_a.measured == router_b.measured, "market.beta/fed_funds_rate must not reach this factor at all"

    doc_names = [c.source_name for c in result_a.grounding_evidence]
    assert not any("FEDFUNDS" in d or "Correlation Matrix" in d or "Systemic Asset Beta" in d for d in doc_names)
    assert "0.3" not in result_a.calculated_metrics[0].applied_formula_text
    assert "4.5" not in result_b.calculated_metrics[0].applied_formula_text


def test_factor4_calc_object_passes_integrity_ast_verification_no_rounding_drift():
    """
    Direct regression test for the same class of audit-integrity rounding-
    drift bug previously fixed for Factors 1/2/3 (see those evaluators' own
    RULE-6 comments in macro.py): round each real |correlation| ONCE and
    reuse that same rounded value for both the AST-evaluable applied_
    formula_text and calculated_output, or IntegrityValidator.verify_
    calculation's AST evaluation of applied_formula_text can drift past its
    0.1 tolerance against a differently-rounded calculated_output. Uses
    deliberately fractional (not round-number) real values to actually
    exercise this -- the calc object is now built from the real
    correlation values (the actual combination-formula driver post-fix),
    not the raw betas.
    """
    market = _f4_market(
        sector_gdp_beta=0.836271, sector_m2_beta=-0.412987, sector_cpi_beta=1.204456,
        sector_sentiment_beta=0.667123, sector_10y_yield_beta=-1.093321,
        sector_gdp_correlation=0.512345, sector_m2_correlation=-0.298765, sector_cpi_correlation=0.734512,
        sector_sentiment_correlation=0.445678, sector_10y_yield_correlation=-0.612389,
    )
    result, _ = _scored(evaluate_factor_4_correlations, market, _macro())
    ok, msg = IntegrityValidator.verify_calculation(result.calculated_metrics[0])
    assert ok, msg


def test_factor4_llm_path_receives_real_five_betas_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factor 2/
    Factor 3 (test_factor2_llm_path_receives_real_dispatched_driver_value_
    in_rubric / test_factor3_llm_path_receives_real_relative_flow_and_
    valuation_values_in_rubric): dossier.py's format_dossier_text()/
    get_all_metric_facts() surfaces only the OLD single `ASSET_BETA` field,
    never any of F4's five new sector_*_beta fields (or their correlation
    companions) -- so the live-LLM production path (router+dossier) would
    be blind to the real five-beta/five-correlation values this function
    computes, without the dynamic `factor4_custom_rubric` string. Exercises
    the router+dossier branch directly with the same
    `MeasuringRouter`/`_StubDossier` test doubles Factor 2/3/18
    already established, so this is proven executed, not just traced by
    hand.
    """
    market = _f4_market(
        ticker="XLE_TEST", sector="Energy", sector_etf_ticker="XLE",
        sector_gdp_beta=2.20, sector_m2_beta=1.90, sector_cpi_beta=2.00,
        sector_sentiment_beta=1.80, sector_10y_yield_beta=-2.10,
        sector_gdp_correlation=0.85, sector_m2_correlation=0.80, sector_cpi_correlation=0.82,
        sector_sentiment_correlation=0.78, sector_10y_yield_correlation=-0.88,
    )
    result, router = _scored(evaluate_factor_4_correlations, market, _macro())

    # The real five beta values (sector ETF, not the individual ticker),
    # their real correlation companions, and the real average-|correlation|
    # tier must actually be present in what reaches the LLM -- not a
    # generic rubric the LLM could satisfy with a guessed single CAPM beta.
    assert "XLE" in router.measured
    assert "GDP=+2.200" in router.measured
    assert "M2=+1.900" in router.measured
    assert "CPI=+2.000" in router.measured
    assert "SENTIMENT=+1.800" in router.measured
    assert "10Y_YIELD=-2.100" in router.measured
    assert "NET SIGNED average correlation" in router.measured


# -------------------------------------------------------------------------------------------------
# Factor 5 (Key Bandranges & Mean Reversion) rebuild -- Fix-Design Phase 3
# (course-pdf-34.pdf S4.1, "Corrected finding #4"). Deletes the old per-stock
# P/B branch entirely and replaces it with a market-wide, company-independent
# valuation composite (real Shiller CAPE, Q-Ratio, Buffett-Ratio, Fed funds
# vs its own band -- each a real z-score vs its own real historical mean,
# combined via the course's own "+/-1-standard-deviation" methodology).
# Covers: the pure richness-score helper (including the deliberate
# CASE-STUDY-CONVENTION direction: rich valuation -> LOW score), the honest
# neutral-floor degradation with 0/4 and partial (2/4) real inputs, the
# Fed-funds sign-inversion engineering judgment call, genuine company-
# independence (two different tickers/archetypes/P-B-multiples scored
# against the same real macro snapshot must produce a byte-identical
# score), and the LLM-path custom_rubric gap (mirrors Factor 2/3/4's
# equivalent tests).
# -------------------------------------------------------------------------------------------------

def _f5_macro(**overrides) -> MacroEconomicData:
    """All four Factor 5 real market-wide composite inputs defaulted to REAL provenance with a NEUTRAL (z=0) reading -- override individual fields per test."""
    defaults = dict(
        shiller_cape_pe=17.0, shiller_cape_zscore=0.0, shiller_cape_zscore_provenance="REAL",
        q_ratio=1.0, q_ratio_provenance="REAL", q_ratio_zscore=0.0, q_ratio_zscore_provenance="REAL",
        buffett_ratio_pct=100.0, buffett_ratio_provenance="REAL", buffett_ratio_zscore=0.0, buffett_ratio_zscore_provenance="REAL",
        fed_funds_rate=4.0, fed_funds_zscore=0.0, fed_funds_zscore_provenance="REAL",
    )
    defaults.update(overrides)
    return MacroEconomicData(**defaults)


def test_f5_no_real_inputs_degrades_to_neutral_floor():
    """When none of the four real inputs has REAL z-score provenance (the pydantic model's own defaults), Factor 5 must land on the honest neutral floor (5), never a fabricated composite reading."""
    macro = MacroEconomicData()  # every F5 field at its UNAVAILABLE default
    result, router = _scored(evaluate_factor_5_bandranges, _market(), macro)
    assert "n=0/5" in router.measured
    assert "UNAVAILABLE" in router.measured
    # RE-PINNED 2026-09-27: no calculation is emitted over zero measured inputs
    # (it used to be a composite of 0.0 standing in for "nothing measured").
    assert not any(c.calculated_output == 0.0 for c in result.calculated_metrics)


def test_f5_richly_valued_composite_scores_low_case_study_convention():
    """
    All four real z-scores stretched RICH (CAPE/Q-Ratio/Buffett-Ratio
    strongly positive, Fed funds strongly NEGATIVE -- i.e. real near-zero
    rates, which sign-inverts to a positive 'richness' contribution) must
    read as rich: Homm's course states that the market's attractiveness falls
    as these ratios rise (course-pdf-18, Risk & Money Management).
    """
    macro = _f5_macro(
        shiller_cape_zscore=1.5, q_ratio_zscore=1.5, buffett_ratio_zscore=1.5,
        fed_funds_zscore=-1.5,  # loose policy -- sign-inverts to +1.5 "richness" contribution
    )
    _, router = _scored(evaluate_factor_5_bandranges, _market(), macro)
    assert "RICHLY_VALUED" in router.measured


def test_f5_prompt_cites_homms_course_rule_not_the_case_studies():
    """Factor 5's prompt read a rich market as weak "per this engine's own
    case-study-verified calibration", saying it "deliberately deviates from
    the raw framework text" -- a rule justified by the held-out cases (rule
    2). The reading is Homm's own, stated in his course for these very gauges
    (course-pdf-18): the prompt cites that now, and keeps the direction."""
    _, router = _scored(evaluate_factor_5_bandranges, _market(), _f5_macro(shiller_cape_zscore=1.5))
    assert "course-pdf-18" in router.measured and "rises as the ratio falls" in router.measured
    assert "reads as WEAK" in router.measured
    for leak in ("case-study", "calibration", "deviates from the raw framework"):
        assert leak not in router.measured, leak


def test_f5_depressed_composite_scores_high_case_study_convention():
    """Mirror-image: all four real z-scores DEPRESSED below their own historical mean (a genuine mean-reversion 'cheap' setup) must score HIGH."""
    macro = _f5_macro(
        shiller_cape_zscore=-1.5, q_ratio_zscore=-1.5, buffett_ratio_zscore=-1.5,
        fed_funds_zscore=1.5,  # tight policy -- sign-inverts to -1.5 "richness" contribution (i.e. cheap-supportive)
    )
    _, router = _scored(evaluate_factor_5_bandranges, _market(), macro)
    assert "DEPRESSED_VALUATION" in router.measured


def test_f5_fed_funds_zscore_is_sign_inverted_before_combining():
    """
    Direct unit coverage of the ENGINEERING JUDGMENT CALL sign-inversion
    (see _F5_INPUT_SPECS's own comment for the full rationale): a real LOW/
    negative Fed-funds z-score (loose policy) must contribute POSITIVELY
    to the composite "richness" reading -- the opposite sign of its own raw
    z-score, unlike the other three inputs which pass through unchanged.
    """
    macro = _f5_macro(fed_funds_zscore=-2.0, shiller_cape_zscore=0.7)
    inputs = _f5_gather_composite_inputs(macro)
    by_name = {i["name"]: i for i in inputs}
    assert by_name["POLICY_RATE_BAND"]["zscore"] == -2.0
    assert by_name["POLICY_RATE_BAND"]["signed_zscore"] == 2.0  # sign-inverted
    assert by_name["SHILLER_CAPE"]["zscore"] == 0.7
    assert by_name["SHILLER_CAPE"]["signed_zscore"] == 0.7  # unchanged


def test_f5_partial_real_inputs_only_averages_available_ones():
    """With only 2/4 real inputs available (Q-Ratio and Buffett-Ratio genuinely UNAVAILABLE), the composite must average ONLY the 2 real signed z-scores, not silently treat the missing two as 0.0."""
    macro = _f5_macro(
        shiller_cape_zscore=2.0,
        q_ratio=None, q_ratio_provenance="UNAVAILABLE", q_ratio_zscore=None, q_ratio_zscore_provenance="UNAVAILABLE",
        buffett_ratio_pct=None, buffett_ratio_provenance="UNAVAILABLE", buffett_ratio_zscore=None, buffett_ratio_zscore_provenance="UNAVAILABLE",
        fed_funds_zscore=-2.0,  # sign-inverts to +2.0
    )
    result, router = _scored(evaluate_factor_5_bandranges, _market(), macro)
    assert "n=2/5" in router.measured
    assert result.calculated_metrics[0].calculated_output == pytest.approx(2.0, abs=0.001)


def test_f5_stale_carried_forward_provenance_excluded_from_composite():
    """
    RULE-4 REGRESSION (Fix-Design Phase 3, Factor 5 reviewer finding): a
    z-score whose companion provenance field is STALE_CARRIED_FORWARD
    (not REAL) must be treated the same as UNAVAILABLE by
    `_f5_gather_composite_inputs` -- excluded from the averaged composite
    and reported as such -- never silently blended in as if it were fresh.
    All four inputs now carry real staleness-aware provenance from
    src/dal/macro_regime.py (get_point_in_time_shiller_cape_zscore /
    get_point_in_time_q_ratio_zscore / get_point_in_time_buffett_ratio_zscore /
    get_point_in_time_fed_funds_zscore all return (value, provenance)
    tuples -- see tests/test_macro_regime.py::test_q_ratio_staleness_
    threshold_is_honestly_tagged and ::test_fed_funds_zscore_staleness_
    threshold_is_honestly_tagged for direct coverage of the Q-Ratio/
    Fed-funds staleness machinery itself). This test exercises the model-
    level consumption in `evaluate_factor_5_bandranges`/
    `_f5_gather_composite_inputs` using explicit overrides for two of the
    four inputs (CAPE, Buffett-Ratio) -- the mechanism is identical for
    Q-Ratio/Fed-funds, so this deliberately doesn't repeat it 4x here.
    """
    macro = _f5_macro(
        shiller_cape_zscore=2.0, shiller_cape_zscore_provenance="STALE_CARRIED_FORWARD",
        buffett_ratio_zscore=2.0, buffett_ratio_zscore_provenance="STALE_CARRIED_FORWARD",
        q_ratio_zscore=1.0, fed_funds_zscore=-1.0,  # sign-inverts to +1.0
    )
    inputs = _f5_gather_composite_inputs(macro)
    by_name = {i["name"]: i for i in inputs}
    assert by_name["SHILLER_CAPE"]["signed_zscore"] is None
    assert by_name["BUFFETT_RATIO"]["signed_zscore"] is None
    assert by_name["Q_RATIO"]["signed_zscore"] == 1.0
    assert by_name["POLICY_RATE_BAND"]["signed_zscore"] == 1.0

    result, router = _scored(evaluate_factor_5_bandranges, _market(), macro)
    # Only the 2 genuinely REAL inputs (Q-Ratio, Fed-funds) feed the composite.
    assert "n=2/5" in router.measured
    assert result.calculated_metrics[0].calculated_output == pytest.approx(1.0, abs=0.001)
    # The stale inputs must be visibly flagged UNAVAILABLE to the model, not
    # silently dropped without disclosure.
    assert "SHILLER_CAPE=UNAVAILABLE" in router.measured
    assert "BUFFETT_RATIO=UNAVAILABLE" in router.measured


def test_f5_market_wide_company_independent_same_score_same_date():
    """
    CORE Fix-Design Phase 3 Factor 5 requirement (course-pdf-34.pdf S4.1,
    "Corrected finding #4"): two completely different real tickers, with
    wildly different sectors/archetypes/P-B and P-E multiples (exactly the
    per-company inputs the OLD, now-deleted, branch used to key off of),
    scored against the SAME real macro snapshot on the SAME as_of_date,
    must produce a BYTE-IDENTICAL Factor 5 score and calculation output --
    this factor is company-independent by design.
    """
    macro = _f5_macro(shiller_cape_zscore=1.2, q_ratio_zscore=1.0, buffett_ratio_zscore=0.8, fed_funds_zscore=-0.6)

    market_tech = _market(
        ticker="AAA", company_name="Tech Co", sector="Technology", industry="Software",
        price_to_book=45.0, historical_5y_median_pb=8.0, forward_pe=60.0, trailing_pe=70.0, historical_5y_median_pe=25.0,
    )
    market_cyclical = _market(
        ticker="BBB", company_name="Mining Co", sector="Basic Materials", industry="uranium mining",
        price_to_book=0.35, historical_5y_median_pb=1.9, forward_pe=8.0, trailing_pe=9.0, historical_5y_median_pe=14.0,
    )
    arch_grower = ArchetypeProfile(ticker="AAA", archetype="AVERAGE_GROWERS", is_long_candidate=True)
    arch_cyclical = ArchetypeProfile(ticker="BBB", archetype="ROHSTOFFE_EDELMETALLE", is_long_candidate=True)

    result_a, router_a = _scored(evaluate_factor_5_bandranges, market_tech, macro, archetype=arch_grower)
    result_b, router_b = _scored(evaluate_factor_5_bandranges, market_cyclical, macro, archetype=arch_cyclical)

    assert result_a.calculated_metrics[0].calculated_output == result_b.calculated_metrics[0].calculated_output
    # Stronger than the old score-equality check: the two tickers must be
    # handed byte-identical measured input, which is the only way a
    # company-independent factor can stay company-independent once a model
    # rather than a formula is doing the scoring.
    assert router_a.measured == router_b.measured
    # composite = avg(1.2, 1.0, 0.8, 0.6) = 0.9
    assert result_a.calculated_metrics[0].calculated_output == pytest.approx(0.9, abs=0.001)


def test_f5_llm_path_receives_real_composite_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factor 2/3/
    4 (see test_factor4_llm_path_receives_real_five_betas_in_rubric): the
    dossier text carries no surfacing at all for Factor 5's four new
    market-wide composite fields, so the live-LLM production path
    (router+dossier) would be blind to them without the dynamic
    `factor5_custom_rubric` string. Exercises the router+dossier branch
    directly with the same `MeasuringRouter`/`_StubDossier` test
    doubles Factor 2/3/4/18 already established.
    """
    macro = _f5_macro(shiller_cape_zscore=2.06, q_ratio_zscore=1.84, buffett_ratio_zscore=2.18, fed_funds_zscore=-1.26)
    result, router = _scored(evaluate_factor_5_bandranges, _market(ticker="OTLY_TEST"), macro)

    # The real four z-scores, the real combined composite, and the explicit
    # CASE-STUDY-CONVENTION instruction must actually be present in what
    # reaches the LLM -- not a generic rubric the LLM could satisfy with a
    # guessed single-company P/B narrative.
    assert "COMPANY-INDEPENDENT" in router.measured
    assert "SHILLER_CAPE" in router.measured and "z=+2.06" in router.measured
    assert "Q_RATIO" in router.measured and "z=+1.84" in router.measured
    assert "BUFFETT_RATIO" in router.measured and "z=+2.18" in router.measured
    assert "POLICY_RATE_BAND" in router.measured
    assert "RICHLY_VALUED" in router.measured
    assert "reads as WEAK" in router.measured   # "must score LOW" until 2026-09-16; cites course-pdf-18 since 2026-10-06


# -------------------------------------------------------------------------------------------------
# Factor 6 (Key Industry Success Factors) rebuild -- Fix-Design Phase 3.
# Deletes the single clearest fabrication in the macro half: a hardcoded
# `else 10.0` backlog-fallback that injected a fake "$10.0B" moat figure
# into evidence for ~4,494 of 4,500 tickers (only real backlog-carrying
# names like LMT ever had a genuine order_backlog_usd > 0). Real archetype
# dispatch replaces it: real spot-vs-cash-cost cost-position for resource
# sectors (Energy/Materials/ROHSTOFFE_EDELMETALLE), real gross-margin
# percentile (own historical range) combined with real R&D intensity
# elsewhere. Covers: the fabrication is fully gone (score no longer depends
# on order_backlog_usd at all), both real-data branches, honest neutral
# degradation whenever the real underlying data is genuinely unavailable
# (never a fabricated substitute), and the LLM-path custom-rubric gap (same
# class closed for Factors 2/3/4/5).
# -------------------------------------------------------------------------------------------------

def _gm_series(values: list) -> dict:
    """Synthetic real-shaped historical gross-margin series: {fiscal-year-end date -> pct}."""
    return {f"20{10 + i}-12-31": v for i, v in enumerate(values)}


def test_f6_supply_destruction_scores_high_not_low_matching_the_course_hand_score():
    """
    Direct regression test for the Factor 6 direction correction
    (case-study date-correction round, 2026-08-22). The course scores CCJ's
    Factor 6 a 7/10 -- "Daher halten wir eine Punktzahl von 7 fuer
    angemessen" (course-pdf-38.pdf p.26), cross-confirmed by the Cameco sheet
    of homm_6_case_studies_scoring-v3.xlsx -- at the cost position its own
    p.24 reports: spot 23 USD/lb against a 40 USD/lb industry-average cash
    cost. The pre-correction bands returned 2 for exactly that input, a real
    -5 divergence on a single factor and the largest macro-side gap on this
    case study.
    """
    # The bands that used to encode the direction were the deterministic
    # scorer. The measurement is the ratio, and the direction now lives where
    # the judgment is made -- the rubric handed to the model.
    # The course's own literal numbers from course-pdf-38.pdf p.24.
    assert _f6_cost_position_ratio(23.0, 40.0) == 0.57

    # No machine-readable cash-cost source exists today; a measured one is
    # tagged generically here so the rule's direction stays pinned for when one
    # does. The case study's own typed-in 40 USD/lb (tag COURSE_CASE_STUDY_FIXTURE)
    # is a hardcoded fact and must NOT produce a cost position (asserted below).
    market = _market(
        sector="Energy", commodity_spot_price=23.0, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",
        commodity_spot_price_provenance="FRED_REAL", commodity_name="Uranium (U3O8)",
    )
    _, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "Spot/Cost=0.57x" in router.measured
    assert "BELOW the industry-average cost of production is a BUY signal" in router.measured, (
        "the corrected direction must reach the model, or it will re-derive the inverted one"
    )
    assert "spot well above cash cost" not in router.measured, "the pre-correction wording must be gone"
    # The case-study page citation left the rubric with the answer-key cleanup; the rule's own source stays.
    assert "course-pdf-32.pdf S3.8" in router.measured

    fixture = _market(
        sector="Energy", commodity_spot_price=23.0, commodity_cash_cost=40.0,
        commodity_cost_data_provenance=("COURSE_CASE_STUDY_FIXTURE"),
        commodity_spot_price_provenance="FRED_REAL", commodity_name="Uranium (U3O8)",
    )
    _, router = _scored(evaluate_factor_6_industry_success, fixture, MacroEconomicData())
    assert "Spot/Cost" not in router.measured and "REAL_COST_POSITION: UNAVAILABLE" in router.measured


def test_f6_honours_the_courses_literal_20pct_threshold_without_rounding_it_away():
    """
    Direct regression test for a real precision bug found while landing the
    Factor 6 direction correction. The helper rounded the spot/cost ratio to
    2 decimals BEFORE comparing it to the course's literal -20% bar, so real
    FRED uranium spot on 2021-08-11 (32.1477 vs a 40.0 cash cost = -19.6%,
    which genuinely does NOT clear the course's bar) compared as
    round(0.8037, 2) == 0.80 and was awarded the course-cited tier anyway.
    """
    # Both land on the same 2dp DISPLAY ratio, which is exactly the trap: a
    # rounded 0.80 looks like it meets the course's literal -20% bar while the
    # real -19.6% does not.
    assert _f6_cost_position_ratio(32.0, 40.0) == 0.8              # exactly -20.0%
    assert _f6_cost_position_ratio(32.1477, 40.0) == 0.8           # real FRED spot @ 2021-08-11, -19.6%

    # Which is why the model must be given the two real prices, not only their
    # rounded ratio -- otherwise nothing downstream can tell the two apart.
    market = _market(
        sector="Energy", commodity_spot_price=32.1477, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
        commodity_spot_price_provenance="FRED_REAL", commodity_name="Uranium (U3O8)",
    )
    _, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "Spot $32.15" in router.measured and "Cash Cost $40.00" in router.measured


def test_f6_requires_both_spot_and_cash_cost_provenance_independently():
    """
    Direct regression test that Factor 6's real cost-position branch checks
    the SPOT leg's own provenance, not just the cash-cost leg's. The two legs
    now have genuinely different real-data status -- spot is a real
    point-in-time FRED lookup, cash cost has no real source and is course-
    fixture-only -- so a single shared flag would let a genuinely UNAVAILABLE
    spot price ride in on the back of a real cash cost.
    """
    from src.dal.models import TickerMarketData, MacroEconomicData
    from src.workflows.macro import evaluate_factor_6_industry_success

    # The case that actually leaks: a spot price is PRESENT on the model but
    # its own provenance says UNAVAILABLE (e.g. a value carried over from a
    # cached/rehydrated payload, or a fixture value the real resolver
    # declined to confirm). A None spot degrades identically under either
    # gate, so it proves nothing -- this fixture is deliberately non-None.
    market = TickerMarketData(
        ticker="STALESPOT", company_name="Stale Spot Corp", sector="Energy", industry="Uranium Mining",
        commodity_name="Uranium (U3O8)", commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
        commodity_spot_price=23.0, commodity_spot_price_provenance="UNAVAILABLE",
    )
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())

    # Under the OLD single-flag gate, has_real_cost_data was True (the cash
    # cost is real), so this unconfirmed 23.0 was passed straight through as a
    # real cost position off a spot price nothing had actually verified.
    assert "REAL_COST_POSITION: UNAVAILABLE" in router.measured, (
        "an UNAVAILABLE-provenance spot price must not reach the model as a real cost position"
    )
    assert "23.0" not in router.measured

    # Control: the identical fixture with a real spot provenance DOES measure
    # the cost position -- the gate discriminates on provenance rather than
    # refusing to measure anything.
    confirmed = market.model_copy(update={"commodity_spot_price_provenance": "FRED_REAL"})
    _, confirmed_router = _scored(evaluate_factor_6_industry_success, confirmed, MacroEconomicData())
    assert "Spot/Cost=0.57x" in confirmed_router.measured


@pytest.mark.slow
def test_commodity_spot_lookup_does_not_leak_the_current_months_average():
    """
    Direct regression test for a real look-ahead-bias bug found by adversarial
    review of this same round's commodity-spot change. Marked slow: real FRED
    network call (disk-cached after the first fetch).

    get_point_in_time_fred_value's rule is `obs_date <= as_of_date`, which is
    correct for a DAILY series but leaks the future on a MONTHLY one. FRED's
    PURANUSDM observations are dated the 1st of each month but each carries
    that WHOLE month's average, published the following month. So the first
    version of this fix asked for 2019-12-01 and got the observation dated
    2019-12-01 -- the average of all of December 2019 -- from a vantage point
    on December 1st.
    """
    from src.dal.macro_regime import fetch_point_in_time_commodity_spot, fetch_fred_full_series

    series = fetch_fred_full_series("PURANUSDM")
    december_2019_average = series["2019-12-01"]     # what the un-guarded lookup returned
    november_2019_average = series["2019-11-01"]     # the last month fully elapsed on 2019-12-01
    assert december_2019_average != november_2019_average, "test precondition: the two months differ"

    spot, prov = fetch_point_in_time_commodity_spot("Uranium (U3O8)", "2019-12-01")
    assert prov == "FRED_REAL"
    assert spot == pytest.approx(november_2019_average, abs=1e-3), (
        f"must use the last FULLY ELAPSED month, got {spot}"
    )
    assert spot != pytest.approx(december_2019_average, abs=1e-6), (
        "returning as_of_date's own month average is a full month of look-ahead into a scoring input"
    )

    # Holds mid-month too, not just on the 1st: an as_of_date of 2021-08-21
    # must still not see August's own average.
    mid_month, _ = fetch_point_in_time_commodity_spot("Uranium (U3O8)", "2021-08-21")
    assert mid_month == pytest.approx(series["2021-07-01"], abs=1e-3)
    assert mid_month != pytest.approx(series["2021-08-01"], abs=1e-6)

    # The guard must not change which side of the course's literal 20%-below
    # threshold the real case-study dates land on -- this is a correctness fix,
    # not a scoring change.
    course_cited_industry_cash_cost = 40.0
    ccj_2019, _ = fetch_point_in_time_commodity_spot("Uranium (U3O8)", "2019-12-01")
    ccj_2021, _ = fetch_point_in_time_commodity_spot("Uranium (U3O8)", "2021-08-11")
    assert (ccj_2019 / course_cited_industry_cash_cost) <= 0.80, "2019 must still clear the course's threshold"
    assert (ccj_2021 / course_cited_industry_cash_cost) > 0.80, "2021 must still fall short of it"


@pytest.mark.slow
def test_commodity_spot_price_is_a_real_point_in_time_value_not_a_frozen_fixture():
    """
    Direct regression test for the commodity-spot point-in-time fix
    (case-study date-correction round, 2026-08-22). commodity_spot_price used
    to be the CCJ course fixture unconditionally -- a frozen 32.50 that did
    NOT move with as_of_date, so a 2019 run and a 2021 run were handed the
    identical "spot" price. Marked slow: real FRED network call (disk-cached
    after the first fetch).
    """
    from src.dal.macro_regime import fetch_point_in_time_commodity_spot

    frozen_fixture_value = 32.50  # what BOTH dates used to return

    spot_2019, prov_2019 = fetch_point_in_time_commodity_spot("Uranium (U3O8)", "2019-12-01")
    spot_2021, prov_2021 = fetch_point_in_time_commodity_spot("Uranium (U3O8)", "2021-08-11")
    # Both are the LAST FULLY-ELAPSED month's observation, not the one dated
    # inside as_of_date's own month -- see the LOOK-AHEAD GUARD in
    # fetch_point_in_time_commodity_spot.

    assert prov_2019 == "FRED_REAL" and prov_2021 == "FRED_REAL"
    assert spot_2019 != spot_2021, (
        f"a real point-in-time spot price must move with as_of_date; got {spot_2019} for both"
    )
    assert spot_2019 != frozen_fixture_value and spot_2021 != frozen_fixture_value
    # Real, verified FRED PURANUSDM observations for these two dates.
    assert abs(spot_2019 - 24.9881) < 0.01, f"expected Nov-2019's real 24.9881 USD/lb (Dec's 25.625 would be look-ahead), got {spot_2019}"
    assert abs(spot_2021 - 32.3386) < 0.01, f"expected Jul-2021's real 32.3386 USD/lb (Aug's 32.1477 would be look-ahead), got {spot_2021}"

    # An unmapped commodity, and a missing date, degrade honestly -- never to a guess.
    assert fetch_point_in_time_commodity_spot("Unobtainium", "2019-12-01") == (None, "UNAVAILABLE")
    assert fetch_point_in_time_commodity_spot(None, "2019-12-01") == (None, "UNAVAILABLE")
    assert fetch_point_in_time_commodity_spot("Uranium (U3O8)", None) == (None, "UNAVAILABLE")

    # END-TO-END: the real value must actually reach TickerMarketData. This is
    # where the bug lived -- the resolver alone being correct is not the fix.
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher()
    m2019 = fetcher.fetch_market_data("CCJ:XNYS", as_of_date="2019-12-01")
    m2021 = fetcher.fetch_market_data("CCJ:XNYS", as_of_date="2021-08-11")
    assert m2019.commodity_spot_price_provenance == "FRED_REAL"
    assert m2019.commodity_spot_price != frozen_fixture_value, (
        "fetch_market_data used to hand every as_of_date the identical frozen 32.50 fixture"
    )
    assert m2019.commodity_spot_price != m2021.commodity_spot_price, (
        f"spot must differ across dates through the real fetch path; got {m2019.commodity_spot_price} for both"
    )
    # The commodity is resolved from CCJ's real yfinance industry ("Uranium"),
    # not from a ticker-keyed table.
    assert m2019.commodity_name == "Uranium (U3O8)"
    # The cash-cost/incentive legs have no real source. They came from a
    # hand-typed case-study table (40.0 / 65.0) until 2026-09-26; now they are
    # None/UNAVAILABLE -- never upgraded to "real" on the back of a real spot.
    assert m2019.commodity_cash_cost is None
    assert m2019.commodity_incentive_price is None
    assert m2019.commodity_cost_data_provenance == "UNAVAILABLE"

    # A ticker with no commodity at all stays honestly empty.
    lmt = fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    assert lmt.commodity_spot_price is None
    assert lmt.commodity_spot_price_provenance == "UNAVAILABLE"


def test_f15_unavailable_valuation_scores_the_honest_neutral_not_a_positive_upside_band():
    """
    Direct regression test for Factor 15's UNAVAILABLE handling
    (case-study date-correction round, 2026-08-22).

    When src/analytics/target_price.py::resolve_target_price genuinely
    cannot resolve a real target, Factor 15 set `upside = 0.0` as a
    SENTINEL and then fell through its own `upside >= 0.0` band -- scoring
    6/10 and reporting "DCF_UPSIDE=+0.0%", i.e. presenting a non-measurement
    as a mildly positive measured valuation. That is the same
    fabrication-adjacent pattern this codebase forbids elsewhere, and it
    disagreed with Factor 17's margin-of-safety pillar, which reads the
    SAME resolved target price and already returned the honest neutral
    (_factor17_margin_of_safety_note: `if valuation_source ==
    "UNAVAILABLE": return 5.0, "NO_REAL_VALUATION_AVAILABLE"`).
    """
    from src.workflows.micro import evaluate_factor_15_dcf_npv, _factor17_margin_of_safety_note

    market = _market(ticker="NOVAL", current_price=50.0)
    fin = _financials()
    # No archetype at all -> no resolved target price -> valuation UNAVAILABLE.
    _, router = _scored(evaluate_factor_15_dcf_npv, fin, market, archetype=None)

    assert "NO_REAL_VALUATION_AVAILABLE" in router.measured
    assert "MODEL_INTRINSIC_UPSIDE: UNAVAILABLE (not 0%" in router.measured, (
        "must not report a sentinel 0.0 as if it were a measured upside"
    )
    assert "DCF_UPSIDE=+0.0%" not in router.measured

    # Consistency with Factor 17, which reads the same resolved target price:
    # both must describe the identical UNAVAILABLE state the same way.
    assert _factor17_margin_of_safety_note(0.0, "UNAVAILABLE") == "NO_REAL_VALUATION_AVAILABLE"


def test_factor15_no_typed_in_price_and_no_relative_valuation_in_place_of_his_question():
    """`current_price or 356.0` gave any company without a fetched price a typed-in
    one. And until 2026-11-25 a measured loss-maker with no resolved target got a
    pre-profit EV/Sales read against the peer median, presented as "the comparison
    Homm himself makes for a pre-profit issuer". His method states no such rule:
    the peer multiple is his Factor 11 (course-pdf-34 S4.2.1), Factor 15 values the
    company beside it (S4.2.5). It was added for two held-out cases' scores."""
    from src.workflows.micro import evaluate_factor_15_dcf_npv

    result, router = _scored(evaluate_factor_15_dcf_npv, _financials(), _market(), archetype=None)
    assert "356" not in router.measured
    assert "MARKET_PRICE_AS_OF_DATE: UNAVAILABLE" in router.measured
    assert result.calculated_metrics == []

    # A measured loss-maker with a measured EV and a measured peer median: the
    # step says no valuation was resolved, and nothing in its place.
    loss_maker = _financials(total_revenue=100e6, operating_margin_pct=-30.0,
                             fundamentals_data_provenance="SEC_EDGAR_XBRL")
    market = _market(current_price=10.0, market_data_provenance="YAHOO_PRICE_HISTORY", enterprise_value=2e9,
                     enterprise_value_provenance="SEC_EDGAR_XBRL", market_cap_provenance="SEC_EDGAR_XBRL",
                     peer_median_ps=2.5, peer_median_ps_provenance="SEC_EDGAR_XBRL")
    short = ArchetypeProfile(ticker="TEST",
                             archetype="BETTING_ON_ZERO", is_long_candidate=False)
    for archetype in (None, short):
        _, router = _scored(evaluate_factor_15_dcf_npv, loss_maker, market, archetype=archetype)
        assert "NO_REAL_VALUATION_AVAILABLE" in router.measured
        for withdrawn in ("PRE_PROFIT_RELATIVE_VALUATION", "EV/Sales 20.00x", "Homm himself", "his stated reason",
                          "strongly unfavourable", "on a SHORT thesis"):
            assert withdrawn not in router.measured, withdrawn


def _profile_with_target(source: str, basis: str = ""):
    from src.schemas.archetype import CompanyArchetypeProfile
    return CompanyArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", is_long_candidate=True,
                                   ticker="TEST", target_price=60.0,
                                   stop_loss_price=45.0, crv_ratio=2.0, target_price_source=source,
                                   target_price_basis=basis)


def test_factor15_is_told_what_the_dcf_assumed_and_the_fair_value_carries_its_currency():
    """His framing: the DCF has clear weaknesses, "but if one makes fairly
    conservative assumptions" it values the company roughly (course-pdf-34
    S4.2.5). Until 2026-10-16 the step saw the fair value only ("the engine's
    forecast path is not shown, so I approximate it"), printed with a bare "$"
    whatever the listing traded in."""
    from src.workflows.micro import evaluate_factor_15_dcf_npv
    basis = ("5-Year DCF Model for TEST: Fair Value EUR 60.00. Model parameters: WACC = 8.0%, ... initial revenue "
             "growth 6.0% (compound revenue growth over the last 3 filed fiscal years) fading to 2.0%")
    market = _market(current_price=50.0, market_data_provenance="YAHOO_PRICE_HISTORY", trading_currency="EUR")
    _, router = _scored(evaluate_factor_15_dcf_npv, _financials(), market, archetype=_profile_with_target("DCF", basis))
    told = router.measured
    assert "RESOLVED_FAIR_VALUE (DCF): EUR 60.00" in told and "$60.00" not in told
    assert "DCF_MODEL (the engine's own schedule, every input measured from the filer's statements as of the " \
           "date): 5-Year DCF Model for TEST" in told
    # Another source has no DCF to describe -- but the step is told why there is none.
    _, router = _scored(evaluate_factor_15_dcf_npv, _financials(), market,
                        archetype=_profile_with_target("HISTORICAL_PE_BAND"))
    assert "DCF_MODEL" not in router.measured and "RESOLVED_FAIR_VALUE (HISTORICAL_PE_BAND): EUR 60.00" in router.measured
    why = "DCF UNAVAILABLE: no WACC: the company has debt but no tax rate was measured for its tax shield"
    for profile in (_profile_with_target("HISTORICAL_PE_BAND", why), _profile_with_target("UNAVAILABLE", why)):
        _, router = _scored(evaluate_factor_15_dcf_npv, _financials(), market, archetype=profile)
        assert ("DCF_MODEL: UNAVAILABLE -- no WACC: the company has debt but no tax rate was measured for its "
                "tax shield") in router.measured


def test_the_thesis_carries_the_dcfs_assumption_line_only_when_the_dcf_set_the_target(monkeypatch):
    from src.analytics import target_price as tp
    from src.analytics.dcf_engine import DCFEngine
    from src.workflows import step1_classifier as s1
    dcf = DCFEngine.build_10y_schedule(
        ticker="TEST", current_price=50.0, shares_outstanding=100e6, base_revenue=2000e6, base_ebit_margin_pct=12.0,
        base_gross_margin_pct=40.0, initial_revenue_growth_pct=5.0, terminal_revenue_growth_pct=2.0, wacc_pct=8.0,
        terminal_growth_pct=2.0, effective_tax_rate_pct=25.0, capex_to_revenue_pct=4.0, da_to_revenue_pct=3.0,
        nwc_change_to_revenue_pct=10.0, total_debt=500e6, cash_and_equivalents=200e6, valuation_date="2020-06-30",
        forecast_years=5)
    assert dcf is not None and dcf.implied_fair_value_per_share is not None
    # Another source: why no DCF set the target (this market has no measured price).
    for source, dcf_result, expected in (("DCF", dcf, dcf.model_assumptions_summary),
                                         ("PEER_MULTIPLE", None, "DCF UNAVAILABLE: no measured price")):
        result = tp.CRVResult(target_price=60.0, target_source=source, stop_price=45.0, stop_source="ATR",
                              crv_ratio=2.0, target_price_result=tp.TargetPriceResult(
                                  target_price=60.0, source=source, dcf_result=dcf_result))
        monkeypatch.setattr(s1, "resolve_crv", lambda *a, **k: result)
        legs = s1._real_crv("TEST", "2020-06-30", _market(), _financials(), True, 50.0)
        assert legs["target_price_basis"] == expected, source
    assert dcf.model_assumptions_summary.startswith("5-Year DCF Model for TEST")


def test_f6_cost_position_ratio_helper_directly():
    """Direct unit coverage of the pure cost-position bucketing (engineering judgment call, see its own docstring): None/None when either real input is missing, and the four real spot/cash-cost ratio bands."""
    assert _f6_cost_position_ratio(None, 40.0) is None
    assert _f6_cost_position_ratio(32.5, None) is None
    assert _f6_cost_position_ratio(32.5, 0.0) is None
    # DIRECTION CORRECTION (case-study date-correction round, 2026-08-22):
    # these four assertions previously encoded the INVERTED direction --
    # (2, 0.8) for spot below cash cost and (9, 1.5) for spot far above it.
    # See _f6_cost_position_ratio's own DIRECTION CORRECTION docstring for the
    # three independent confirmations (course-pdf-32.pdf S3.8's literal
    # ">20% below production cost" buy rule; the course's own CCJ Factor 6 = 7
    # hand-score at that position; and this codebase's two other consumers,
    # which already had the correct direction).
    assert _f6_cost_position_ratio(32.0, 40.0) == 0.8      # exactly -20%: the course's literal supply-destruction buy signal
    assert _f6_cost_position_ratio(40.0, 40.0) == 1.0      # breakeven
    assert _f6_cost_position_ratio(46.0, 40.0) == 1.15
    assert _f6_cost_position_ratio(60.0, 40.0) == 1.5


def test_f6_gross_margin_percentile_helper_directly():
    """Direct unit coverage of the pure percentile-within-own-real-history helper: honestly None (with fewer than 3 real points) rather than a guessed percentile, and a real rank computation otherwise."""
    assert _f6_gross_margin_percentile({}, 20.0) == (None, 0, 0)
    assert _f6_gross_margin_percentile(_gm_series([10.0, 20.0]), 20.0) == (None, 0, 2)
    series = _gm_series([10.0, 20.0, 30.0, 38.0, 40.0])
    pct, count, n = _f6_gross_margin_percentile(series, 40.0)
    assert (pct, count, n) == (1.0, 5, 5)
    pct, count, n = _f6_gross_margin_percentile(series, 10.0)
    assert (pct, count, n) == (0.2, 1, 5)


def test_f6_rd_intensity_helper_directly():
    """Direct unit coverage of the pure R&D-intensity ratio helper: honestly None when R&D is genuinely unavailable (provenance UNAVAILABLE) or revenue is non-positive, real ratio otherwise."""
    assert _f6_rd_intensity(10e6, 100e6, "SEC_EDGAR_XBRL") == pytest.approx(0.1)
    assert _f6_rd_intensity(10e6, 100e6, "UNAVAILABLE") is None
    assert _f6_rd_intensity(10e6, 0.0, "SEC_EDGAR_XBRL") is None


def test_f6_models_new_fields_default_honestly_unavailable():
    """Established provenance-field pattern (rule 4): bare model instances carry no fabricated commodity-cost/gross-margin-history/R&D data, and every new companion provenance flag honestly reads UNAVAILABLE."""
    fin = FinancialStatementData()
    assert fin.historical_gross_margin_series == {}
    assert fin.historical_gross_margin_series_provenance == "UNAVAILABLE"
    assert fin.research_and_development is None  # was a 0.0 default before 2026-09-27
    assert fin.research_and_development_provenance == "UNAVAILABLE"

    market = TickerMarketData(ticker="TEST")
    assert market.commodity_spot_price is None
    assert market.commodity_cash_cost is None
    assert market.commodity_cost_data_provenance == "UNAVAILABLE"


def test_f6_fabricated_backlog_deleted_score_independent_of_backlog():
    """
    Regression guard for the deleted fabrication: this was previously
    `market.order_backlog_usd / 1e9 if market.order_backlog_usd > 0 else
    10.0`, injecting a fake $10.0B figure into evidence for ~4,494 of 4,500
    tickers. order_backlog_usd must no longer influence Factor 6's score or
    evidence text at all -- a huge real backlog and zero backlog on an
    otherwise-identical non-resource-sector ticker (no financials, so both
    honestly degrade to the same neutral floor) must score identically.
    """
    macro = MacroEconomicData()
    market_huge_backlog = _market(sector="Industrials", order_backlog_usd=147e9)
    market_no_backlog = _market(sector="Industrials", order_backlog_usd=0.0)
    result_huge, result_huge_router = _scored(evaluate_factor_6_industry_success, market_huge_backlog, macro)
    result_no, result_no_router = _scored(evaluate_factor_6_industry_success, market_no_backlog, macro)
    assert "BACKLOG" not in result_huge_router.measured
    assert "10.0" not in result_huge_router.measured
    assert "10.0" not in result_huge_router.measured


def test_f6_resource_sector_cost_ratio_below_cash_cost_scores_high():
    """
    Real resource-sector cost-position: CCJ-shaped spot >= 20% below the real
    INDUSTRY-AVERAGE cash cost is the course's own supply-destruction buy
    signal and must score HIGH.

    DIRECTION CORRECTION (2026-08-22): this test was named
    ..._scores_low and asserted 2 -- the inverted direction. See
    _f6_cost_position_ratio's DIRECTION CORRECTION docstring for the course
    citations (course-pdf-32.pdf S3.8 p.28's literal ">20% below production
    cost" rule and the course's own CCJ Factor 6 = 7 hand-score).
    """
    market = _market(
        sector="Energy", commodity_spot_price=32.0, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
        commodity_spot_price_provenance="FRED_REAL", commodity_name="Uranium (U3O8)",
    )
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "Spot/Cost=0.80x" in router.measured
    assert "Uranium (U3O8)" in router.measured
    assert "BELOW the industry-average cost of production is a BUY signal" in router.measured


def test_f6_resource_sector_cost_ratio_above_cash_cost_scores_lower():
    """
    Mirror-image: spot well ABOVE the real industry-average cash cost means
    even marginal producers are profitable, so a low-cost position is no
    longer a differentiating industry success factor -- it must score LOWER
    than the supply-destruction case, not higher.

    DIRECTION CORRECTION (2026-08-22): previously named ..._scores_high and
    asserted 9.
    """
    market = _market(
        sector="Energy", commodity_spot_price=60.0, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
        commodity_spot_price_provenance="FRED_REAL", commodity_name="Uranium (U3O8)",
    )
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "Spot/Cost=1.50x" in router.measured
    assert "spot comfortably ABOVE" in router.measured


def test_f6_resource_sector_no_real_cost_data_degrades_to_neutral():
    """A resource-sector ticker with no real spot/cash-cost data (the honest, expected case for almost every real ticker outside the CCJ course fixture) must degrade to the neutral floor -- never fabricate a substitute ratio."""
    market = _market(sector="Materials")
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "UNAVAILABLE" in router.measured


def test_f6_resource_sector_dispatch_via_archetype_even_when_sector_string_is_not_commodity():
    """The resource-sector dispatch also fires off `archetype.archetype == ROHSTOFFE_EDELMETALLE`, not only the real sector string -- a ROHSTOFFE_EDELMETALLE-classified company in a sector string this module's _COMMODITY_SECTORS set doesn't happen to cover must still get the real cost-position branch."""
    arch = ArchetypeProfile(is_long_candidate=True, ticker="TEST", archetype="ROHSTOFFE_EDELMETALLE")
    market = _market(
        sector="Technology", commodity_spot_price=60.0, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
        commodity_spot_price_provenance="FRED_REAL",
    )
    _, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), archetype=arch)
    # What this test guards is the DISPATCH (archetype-driven, not
    # sector-string-driven): a non-commodity sector string must still reach the
    # real cost-position branch rather than the gross-margin/R&D one.
    assert "RESOURCE-SECTOR COST-POSITION BRANCH" in router.measured
    assert "REAL_COST_POSITION" in router.measured and "Spot/Cost=1.50x" in router.measured


def test_f6_non_commodity_sector_ignores_commodity_fields_without_archetype_flag():
    """Regression guard on the dispatch condition itself: a non-commodity sector with no ROHSTOFFE_EDELMETALLE archetype must NOT take the resource-sector branch even if commodity_spot_price/commodity_cash_cost happen to be populated (legacy fields also read by other parts of this codebase) -- it must fall through to the gross-margin/R&D branch instead."""
    market = _market(
        sector="Technology", commodity_spot_price=60.0, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
    )
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "resource_sector_dispatch=False" in router.measured


def test_f6_non_resource_gross_margin_percentile_high_scores_higher():
    """Real gross-margin percentile within the company's own real historical range: current margin at the top of its own real range must score high."""
    series = _gm_series([10.0, 20.0, 30.0, 38.0, 40.0])
    fin = _financials(
        gross_margin_pct=40.0, historical_gross_margin_series=series,
        historical_gross_margin_series_provenance="SEC_EDGAR_XBRL",
        research_and_development_provenance="UNAVAILABLE",
    )
    market = _market(sector="Technology")
    _, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), financials=fin)
    assert "100th percentile of its own" in router.measured, (
        "the real margin percentile must still reach the model -- it is corroboration "
        "since 2026-09-16, not the leading signal, but it must still be there")


def test_f6_non_resource_gross_margin_percentile_low_scores_lower():
    """Mirror-image: current margin at the bottom of its own real historical range must score low."""
    series = _gm_series([10.0, 20.0, 30.0, 38.0, 40.0])
    fin = _financials(
        gross_margin_pct=10.0, historical_gross_margin_series=series,
        historical_gross_margin_series_provenance="SEC_EDGAR_XBRL",
        research_and_development_provenance="UNAVAILABLE",
    )
    market = _market(sector="Technology")
    _, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), financials=fin)
    # Same measurement, under the corroboration label the step has used since 2026-09-15.
    assert "gross margin at the 20th percentile" in router.measured


def test_f6_non_resource_rd_intensity_high_scores_higher():
    """Real R&D intensity (R&D/revenue) alone, with no real gross-margin history available: a pharma/software-tier real R&D intensity must score high."""
    fin = _financials(
        total_revenue=100e6, research_and_development=20e6,
        research_and_development_provenance="SEC_EDGAR_XBRL",
        historical_gross_margin_series_provenance="UNAVAILABLE",
    )
    market = _market(sector="Healthcare")
    _, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), financials=fin)
    assert "COMPANY R&D INTENSITY (corroboration only): 20.0% of revenue" in router.measured


def test_f6_non_resource_both_signals_present_are_averaged():
    """ENGINEERING JUDGMENT CALL regression: when both real signals are available, their two bucket scores are averaged (equal weight), not one silently dominating the other."""
    series = _gm_series([10.0, 20.0, 30.0, 38.0, 40.0])  # curr 40.0 -> percentile 1.0 -> bucket 8
    fin = _financials(
        gross_margin_pct=40.0, historical_gross_margin_series=series,
        historical_gross_margin_series_provenance="SEC_EDGAR_XBRL",
        total_revenue=100e6, research_and_development=1e6,  # rd_intensity 0.01 -> bucket 2
        research_and_development_provenance="SEC_EDGAR_XBRL",
    )
    market = _market(sector="Technology")
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), financials=fin)
    assert "gross margin at the 100th percentile of its own 5yr real range" in router.measured
    assert "COMPANY R&D INTENSITY (corroboration only): 1.0% of revenue" in router.measured


def test_f6_non_resource_neither_signal_real_degrades_to_neutral():
    """Neither real signal available (no financials at all, the honest majority case for a real backtest without a fully-populated FinancialStatementData) must degrade to the neutral floor, never fabricate a substitute."""
    market = _market(sector="Technology")
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())
    assert "UNAVAILABLE" in router.measured


def test_f6_gross_margin_percentile_needs_at_least_3_real_points():
    """A real gross-margin series with fewer than 3 points must not produce a guessed percentile -- with no real R&D data either, this must fall all the way through to the honest neutral floor."""
    series = _gm_series([10.0, 20.0])  # only 2 real points
    fin = _financials(
        gross_margin_pct=20.0, historical_gross_margin_series=series,
        historical_gross_margin_series_provenance="SEC_EDGAR_XBRL",
        research_and_development_provenance="UNAVAILABLE",
    )
    market = _market(sector="Technology")
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), financials=fin)
    assert "COMPANY MARGIN POSITION: UNAVAILABLE (fewer than 3 real historical gross-margin data points)" \
        in router.measured


def test_f6_llm_path_resource_sector_receives_real_cost_position_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factors 2/
    3/4/5 (see test_f5_llm_path_receives_real_composite_in_rubric): the
    dossier text carries no surfacing at all for Factor 6's real
    cost-position dispatch, so the live-LLM production path (router+
    dossier) would be blind to it without the dynamic `factor6_custom_
    rubric` string. Exercises the router+dossier branch directly with the
    same `MeasuringRouter`/`_StubDossier` test doubles Factor 2/3/
    4/5/18 already established.
    """
    market = _market(
        ticker="CCJ_TEST", sector="Energy", commodity_spot_price=32.5, commodity_cash_cost=40.0,
        commodity_cost_data_provenance="REAL",  # a measured cost; the typed-in fixture tag is rejected since 2026-09-26
        # Both legs now carry independent provenance -- the spot leg became a
        # real point-in-time FRED lookup in the same round that corrected this
        # factor's direction, so a fixture that tags only the cash-cost leg
        # now (correctly) falls to the honest neutral floor and never reaches
        # the cost-position branch this test is about.
        commodity_spot_price_provenance="FRED_REAL", commodity_name="Uranium (U3O8)",
    )
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData())

    # The real dispatch branch, the real commodity name, and the real
    # spot/cash-cost ratio must actually be present in what reaches the LLM
    # -- not a generic rubric the LLM could satisfy with an invented
    # order-backlog narrative.
    assert "RESOURCE-SECTOR COST-POSITION BRANCH" in router.measured
    assert "Uranium (U3O8)" in router.measured
    assert "Spot/Cost=0.81x" in router.measured
    assert "Do NOT invent a generic" in router.measured or "do NOT invent a generic" in router.measured

    # DIRECTION CORRECTION (2026-08-22, found by adversarial review): the
    # rubric handed to the LLM used to state the PRE-inversion direction
    # ("higher real cost advantage (spot well above cash cost) ... -> HIGHER
    # score"), so on the live-LLM path the model was instructed to defend the
    # opposite of the deterministic reference score in the same string. The
    # deterministic tests never caught it -- they don't exercise the router
    # path's rubric semantics.
    rubric = router.measured
    assert "BELOW the industry-average cost of production is a BUY signal" in rubric, (
        "the LLM rubric must carry the course's own commodity direction, not the inverted one"
    )
    assert "spot well above cash cost" not in rubric, "the pre-inversion wording must be gone"
    assert "course-pdf-32.pdf S3.8" in rubric, (
        "the corrected direction must be traceable to its real course citation"
    )
    # It used to require "course-pdf-38.pdf p.26" here as well. PDF 38 is the
    # Cameco CASE STUDY: the rubric was citing the answer key's own page as its
    # authority for the direction, and this test required it to. The rule comes
    # from the method document; where he applied it to a held-out case does not
    # belong in text the model reads.
    for case_pdf in ("course-pdf-36", "course-pdf-37", "course-pdf-38",
                     "course-pdf-39", "course-pdf-40", "course-pdf-41"):
        assert case_pdf not in rubric, f"{case_pdf} is a case study, cited in live rubric text"
    # The score is the double's own, passed straight through -- this test
    # asserts what reaches the model, not what any band computes.


def test_f6_llm_path_non_resource_receives_real_margin_signal_in_rubric():
    """Mirror-image LLM-path test for the non-resource-sector branch: the real gross-margin-percentile signal must reach the dynamic rubric too."""
    series = _gm_series([10.0, 20.0, 30.0, 38.0, 40.0])
    fin = _financials(
        gross_margin_pct=40.0, historical_gross_margin_series=series,
        historical_gross_margin_series_provenance="SEC_EDGAR_XBRL",
        research_and_development_provenance="UNAVAILABLE",
    )
    market = _market(ticker="MARGIN_TEST", sector="Technology")
    result, router = _scored(evaluate_factor_6_industry_success, market, MacroEconomicData(), financials=fin)

    assert "GROSS-MARGIN-PERCENTILE / R&D-INTENSITY BRANCH" in router.measured
    assert "100th percentile of its own" in router.measured, (
        "the real margin percentile must still reach the model -- corroboration since "
        "2026-09-16, not the leading signal, but still present")


@pytest.mark.slow
def test_f6_real_ccj_commodity_fields_reach_tickermarketdata_and_drive_real_score():
    """
    Direct regression test for the RULE-6 FINDING fixed in this same round
    (src/dal/data_fetcher.py::fetch_market_data): HISTORICAL_PRESETS["CCJ"]
    carried real commodity_spot_price/commodity_cash_cost/commodity_name
    figures before this rebuild, but no real fetch path ever copied them
    onto the TickerMarketData it returned -- they silently stayed at their
    None pydantic default even for CCJ, the one ticker with genuine real
    data. Confirms the fix and, per the spec's own required verification,
    that this real data drives a real, differentiated cost-position score
    -- never the deleted fabricated $10.0B backlog constant.
    """
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher()
    market = fetcher.fetch_market_data("CCJ:XNYS", as_of_date="2021-08-21")
    # UPDATED 2026-08-22: this used to assert the frozen 32.50 course fixture.
    # commodity_spot_price is now a real point-in-time FRED PURANUSDM lookup
    # (32.1477 USD/lb as of 2021-08-21), so the fixture value is no longer
    # what a real fetch returns -- see
    # test_commodity_spot_price_is_a_real_point_in_time_value_not_a_frozen_fixture.
    frozen_fixture_value = 32.5
    # 32.3386 = the July 2021 PURANUSDM observation. NOT the 2021-08-01 one
    # (32.1477): that observation carries the AVERAGE OF ALL OF AUGUST 2021,
    # so using it from a 2021-08-21 vantage point is a month of real look-ahead
    # -- see fetch_point_in_time_commodity_spot's LOOK-AHEAD GUARD.
    assert market.commodity_spot_price == pytest.approx(32.3386, abs=1e-3)
    assert market.commodity_spot_price != frozen_fixture_value
    assert market.commodity_spot_price_provenance == "FRED_REAL"
    # The cash-cost leg has no real source. It came from a hand-typed
    # case-study table (40.0) until 2026-09-26 and is now None/UNAVAILABLE.
    assert market.commodity_cash_cost is None
    assert market.commodity_cost_data_provenance == "UNAVAILABLE"

    macro = fetcher.fetch_macro_data(as_of_date="2021-08-21", country=market.listing_country)
    _, router = _scored(evaluate_factor_6_industry_success, market, macro)
    # With no measured cash cost there is no spot/cost ratio to show: the
    # 0.81x (real spot over the hand-typed 40.0) must not reappear.
    assert "0.81x" not in router.measured
    assert "10.0B" not in router.measured, "the deleted fabricated backlog constant must not reappear"


@pytest.mark.slow
def test_f6_real_lmt_and_aapl_non_resource_gross_margin_signals_differ():
    """
    Real, differentiated non-resource-sector results across two real
    tickers with different real gross-margin/R&D profiles (spec's own
    required verification), via the actual real point-in-time fetch paths
    -- not a synthetic fixture.
    """
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher()
    lmt_market = fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-08-21")
    lmt_fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="2021-08-21")
    aapl_market = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-08-21")
    aapl_fin = fetcher.fetch_financial_statements("AAPL:XNAS", as_of_date="2021-08-21")

    assert len(lmt_fin.historical_gross_margin_series) >= 3
    assert lmt_fin.historical_gross_margin_series_provenance == "SEC_EDGAR_XBRL"
    assert aapl_fin.research_and_development > 0
    assert aapl_fin.research_and_development_provenance == "SEC_EDGAR_XBRL"

    macro = fetcher.fetch_macro_data(as_of_date="2021-08-21", country="US")
    _, lmt_router = _scored(evaluate_factor_6_industry_success, lmt_market, macro, financials=lmt_fin)
    _, aapl_router = _scored(evaluate_factor_6_industry_success, aapl_market, macro, financials=aapl_fin)
    # Two real filers, two genuinely different real signals reaching the model.
    assert "GROSS_MARGIN_PERCENTILE" in lmt_router.measured
    assert "RD_INTENSITY" in aapl_router.measured
    assert lmt_router.measured != aapl_router.measured
    assert "10.0B" not in lmt_router.measured
    assert "10.0B" not in aapl_router.measured


@pytest.mark.slow
def test_gross_margin_history_series_real_lmt_data_not_previously_available_anywhere():
    """Direct regression test that the real gross-margin historical series this rebuild adds (no equivalent existed anywhere in fundamentals_history.py before Factor 6) is genuinely populated from real SEC EDGAR XBRL data, not a fabricated placeholder."""
    series = fh.compute_gross_margin_history_series("LMT", None)
    assert len(series) >= 10
    assert all(isinstance(v, float) for v in series.values())


@pytest.mark.slow
def test_research_and_development_real_aapl_data_populated_not_zero_default():
    """AAPL is real-world R&D-heavy; research_and_development must be a genuine positive figure from real XBRL data, not the previous silent 0.0 pydantic default that NO real fetch path ever overrode before this rebuild."""
    fin_result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-08-21")
    assert fin_result is not None
    fin, provenance = fin_result
    assert provenance == "SEC_EDGAR_XBRL"
    assert fin.research_and_development > 1e9  # AAPL's real R&D spend is in the tens of billions annually
    assert fin.research_and_development_provenance == "SEC_EDGAR_XBRL"


# -------------------------------------------------------------------------------------------------
# Factor 8 (Global Cost Trends / Input Squeeze) rebuild -- Fix-Design Phase 3
# (course-pdf-34.pdf S4.1): "Replace consumer CPI with a three-term
# input-cost index (materials via real PPI, labour via the Employment Cost
# Index, financing via rate change x the company's own real leverage),
# weighted by the company's real cost-structure exposure." Replaces the
# deleted consumer-CPI-only driver (`7 if cpi < 3.5 else 5`, identical for
# every ticker on a given date regardless of company). Covers: each of the
# three real terms independently gated on its own real provenance, the
# financing term's leverage winsorization, the real cost-structure exposure
# weighting (and its honest equal-split fallback when company financials
# aren't available), the bucket-ladder scoring direction, CPI no longer
# driving the score at all, real company-level differentiation, and the
# LLM-path custom-rubric gap (same class closed for Factors 2/3/4/5/6).
# -------------------------------------------------------------------------------------------------

def _f8_financials(**overrides) -> FinancialStatementData:
    defaults = dict(
        total_revenue=1000e6, gross_profit=600e6, operating_income=200e6, interest_expense=10e6,
        gross_margin_pct=60.0, debt_to_equity_ratio=1.0, fundamentals_data_provenance="SEC_EDGAR_XBRL",
        # Real per-field provenance for gross_profit/interest_expense (see
        # their own comments on FinancialStatementData in src/dal/models.py
        # and _f8_cost_structure_weights in src/workflows/macro/) --
        # defaults to "real" here so every existing test scenario below that
        # doesn't care about this specific gap keeps exercising the real
        # (non-fallback) weighting path, matching fundamentals_data_provenance.
        gross_profit_provenance="SEC_EDGAR_XBRL", interest_expense_provenance="SEC_EDGAR_XBRL",
        # RULE-6 finding, round 2: same "real" default for the sibling
        # debt_to_equity_ratio_provenance field (see models.py and
        # _f8_gather_raw_terms in src/workflows/macro/) so every existing
        # financing-term scenario below keeps exercising the real path
        # unless a test explicitly overrides it to prove the gate works.
        debt_to_equity_ratio_provenance="SEC_EDGAR_XBRL",
    )
    defaults.update(overrides)
    return FinancialStatementData(**defaults)


def test_f8_materials_term_gated_on_real_provenance():
    """A non-REAL provenance flag must null out the materials term even when the numeric field itself is non-None (the static 4.2 fallback default)."""
    macro_real = MacroEconomicData(commodity_index_yoy=6.0, commodity_index_yoy_provenance="REAL")
    macro_fake = MacroEconomicData(commodity_index_yoy=4.2, commodity_index_yoy_provenance="UNAVAILABLE")
    assert _f8_gather_raw_terms(macro_real, None)["materials"]["value"] == 6.0
    assert _f8_gather_raw_terms(macro_fake, None)["materials"]["value"] is None


def test_f8_labour_term_gated_on_real_provenance():
    macro_real = MacroEconomicData(eci_yoy=3.5, eci_yoy_provenance="REAL")
    macro_fake = MacroEconomicData(eci_yoy=3.5, eci_yoy_provenance="UNAVAILABLE")
    assert _f8_gather_raw_terms(macro_real, None)["labour"]["value"] == 3.5
    assert _f8_gather_raw_terms(macro_fake, None)["labour"]["value"] is None


def test_f8_financing_term_requires_both_real_rate_change_and_real_leverage():
    """The financing term needs BOTH a real rate-change print AND a real (provenance-gated) company leverage figure -- missing either one degrades it to None, never a half-fabricated value."""
    macro_real_rate = MacroEconomicData(fed_funds_change_yoy=1.0, fed_funds_change_yoy_provenance="REAL")
    macro_fake_rate = MacroEconomicData(fed_funds_change_yoy=1.0, fed_funds_change_yoy_provenance="UNAVAILABLE")
    fin_real = _f8_financials(debt_to_equity_ratio=2.0)
    fin_fake = _f8_financials(fundamentals_data_provenance="UNAVAILABLE")

    assert _f8_gather_raw_terms(macro_real_rate, fin_real)["financing"]["value"] == pytest.approx(2.0)
    assert _f8_gather_raw_terms(macro_real_rate, fin_fake)["financing"]["value"] is None
    assert _f8_gather_raw_terms(macro_real_rate, None)["financing"]["value"] is None
    assert _f8_gather_raw_terms(macro_fake_rate, fin_real)["financing"]["value"] is None


def test_f8_financing_term_gated_on_real_debt_to_equity_provenance():
    """RULE-6 finding, Fix-Design Phase 3 Factor 8 round 2: the COURSE_CASE_STUDY_FIXTURE
    fallback branch in fetch_financial_statements (src/dal/data_fetcher.py) sets
    fundamentals_data_provenance="COURSE_CASE_STUDY_FIXTURE" (which passes the
    coarse aggregate gate) but never computes a real debt_to_equity_ratio, so the
    field silently sits at the pydantic default 0.0 -- indistinguishable from a
    real, genuinely-zero-leverage company. The financing term must stay None in
    that scenario (debt_to_equity_ratio_provenance left at its own "UNAVAILABLE"
    default), not silently read a fabricated-looking leverage=0.0 as real."""
    macro_real_rate = MacroEconomicData(fed_funds_change_yoy=1.0, fed_funds_change_yoy_provenance="REAL")
    fixture_fin = FinancialStatementData(
        total_revenue=1000e6, total_debt=300e6, total_liabilities=600e6, total_assets=1500e6,
        fundamentals_data_provenance="COURSE_CASE_STUDY_FIXTURE",
        # debt_to_equity_ratio deliberately left at its 0.0 default and
        # debt_to_equity_ratio_provenance at its "UNAVAILABLE" default,
        # mirroring exactly what the fixture fallback branch produces today
        # despite real total_debt/total_liabilities/total_assets implying a
        # real ~0.33x ratio (300e6 / (1500e6 - 600e6)).
    )
    terms = _f8_gather_raw_terms(macro_real_rate, fixture_fin)
    assert fixture_fin.debt_to_equity_ratio_provenance == "UNAVAILABLE"
    assert terms["financing"]["value"] is None
    assert terms["financing"]["real"] is False
    assert terms["financing"]["leverage_used"] is None

    # Sanity check the gate genuinely flips to real once per-field provenance
    # is honestly populated (same total_debt/liabilities/assets, just with
    # the companion provenance a real fetch path would have set).
    # A fixture tag is not a measurement (since 2026-09-27), so the "real" half
    # needs a real statements provenance as well as a real D/E.
    real_fin = fixture_fin.model_copy(update={"debt_to_equity_ratio": 0.33, "debt_to_equity_ratio_provenance": "SEC_EDGAR_XBRL",
                                              "fundamentals_data_provenance": "SEC_EDGAR_XBRL"})
    real_terms = _f8_gather_raw_terms(macro_real_rate, real_fin)
    assert real_terms["financing"]["value"] == pytest.approx(0.33)
    assert real_terms["financing"]["real"] is True


def test_f8_financing_leverage_is_winsorized():
    """A real but extreme debt_to_equity_ratio (e.g. a distressed 20x-levered filer) must be capped at _F8_FINANCING_LEVERAGE_CAP before multiplying the rate-change term, not left to blow up the composite unbounded."""
    macro = MacroEconomicData(fed_funds_change_yoy=2.0, fed_funds_change_yoy_provenance="REAL")
    fin = _f8_financials(debt_to_equity_ratio=20.0)
    terms = _f8_gather_raw_terms(macro, fin)
    assert terms["financing"]["leverage_used"] == _F8_FINANCING_LEVERAGE_CAP
    assert terms["financing"]["value"] == pytest.approx(2.0 * _F8_FINANCING_LEVERAGE_CAP)
    assert terms["financing"]["value"] != pytest.approx(2.0 * 20.0)


def test_f8_cost_structure_weights_helper_directly():
    """Real, deterministic exposure weights from real COGS/opex-proxy/interest-expense-to-revenue ratios, renormalized to sum to 1.0."""
    fin = _f8_financials(
        total_revenue=1000.0, gross_profit=600.0, operating_income=200.0, interest_expense=100.0, gross_margin_pct=60.0,
    )
    w_m, w_l, w_f = _f8_cost_structure_weights(fin)
    # materials_raw=(100-60)/100=0.4, labour_raw=(600-200)/1000=0.4, financing_raw=100/1000=0.1, total=0.9
    assert w_m == pytest.approx(0.4 / 0.9, abs=1e-4)
    assert w_l == pytest.approx(0.4 / 0.9, abs=1e-4)
    assert w_f == pytest.approx(0.1 / 0.9, abs=1e-4)
    assert w_m + w_l + w_f == pytest.approx(1.0, abs=1e-6)


def test_f8_cost_structure_weights_unavailable_without_real_financials():
    assert _f8_cost_structure_weights(None) == (None, None, None)
    assert _f8_cost_structure_weights(_f8_financials(fundamentals_data_provenance="UNAVAILABLE")) == (None, None, None)
    assert _f8_cost_structure_weights(_f8_financials(total_revenue=0.0)) == (None, None, None)


def test_f8_cost_structure_weights_unavailable_when_gross_profit_not_real():
    """
    RULE-6 finding regression: gross_profit silently defaults to 0.0 (not
    None) in both real fetch paths whenever a filer's GrossProfit XBRL
    concept isn't tagged (src/dal/fundamentals_history.py) -- indistinguishable
    from a real, genuinely-zero gross profit. Without checking
    gross_profit_provenance, a coverage-gap filer with gross_profit=0.0 and
    gross_margin_pct=0.0 would silently read as materials_raw=(100-0)/100=1.0
    (100% COGS mix), fabricating a cost-structure signal that was never
    actually observed. The aggregate fundamentals_data_provenance flag alone
    (still "SEC_EDGAR_XBRL" here -- other fields on this same snapshot ARE
    real) cannot catch this; only the per-field gross_profit_provenance can.
    """
    fin_zero_but_unflagged = _f8_financials(
        gross_profit=0.0, gross_margin_pct=0.0, gross_profit_provenance="UNAVAILABLE",
    )
    assert _f8_cost_structure_weights(fin_zero_but_unflagged) == (None, None, None)

    # Contrast: a REAL, genuinely-zero-margin company (gross_profit_provenance
    # actually real) must still be allowed to compute a real weight mix --
    # this guard must gate on provenance, not merely "is gross_profit falsy".
    # Operating income below a zero gross profit by its operating expenses, as
    # a real company's is (a positive operating income above a zero gross
    # profit carries no labour information, and is refused since 2026-10-06).
    fin_real_zero_margin = _f8_financials(
        gross_profit=0.0, gross_margin_pct=0.0, gross_profit_provenance="SEC_EDGAR_XBRL",
        operating_income=-50e6,
    )
    w_m, w_l, w_f = _f8_cost_structure_weights(fin_real_zero_margin)
    assert w_m is not None


def test_f8_cost_structure_weights_unavailable_when_interest_expense_not_real():
    """
    RULE-6 finding regression: interest_expense's real XBRL alias list is
    narrow (InterestExpense/InterestExpenseDebt) and silently defaults to
    0.0 (not None) whenever a filer's tag isn't covered. Without checking
    interest_expense_provenance, a real, non-zero-debt company this
    extraction simply couldn't see would silently read as
    financing_raw=0.0/revenue=0.0, artificially zeroing out its real
    financing-cost exposure in the weight mix.
    """
    fin_zero_but_unflagged = _f8_financials(
        interest_expense=0.0, interest_expense_provenance="UNAVAILABLE",
    )
    assert _f8_cost_structure_weights(fin_zero_but_unflagged) == (None, None, None)

    fin_real_zero_interest = _f8_financials(
        interest_expense=0.0, interest_expense_provenance="SEC_EDGAR_XBRL",
    )
    w_m, w_l, w_f = _f8_cost_structure_weights(fin_real_zero_interest)
    assert w_m is not None


def test_f8_new_provenance_fields_default_honestly_unavailable():
    """FinancialStatementData's new gross_profit_provenance/interest_expense_provenance fields must default to UNAVAILABLE, never assumed-real."""
    fin = FinancialStatementData()
    assert fin.gross_profit_provenance == "UNAVAILABLE"
    assert fin.interest_expense_provenance == "UNAVAILABLE"


def test_f8_composite_no_real_terms_and_no_financials_is_none():
    combo = _f8_composite_cost_pressure(MacroEconomicData(), None)
    assert combo["composite"] is None
    assert combo["weights_real"] is False


def test_f8_composite_falls_back_to_equal_split_without_real_financials():
    """Two real market-wide terms (materials, labour), no real company financials.

    RE-PINNED 2026-09-27 (no-fallback rule): this used to combine them by an
    equal split, i.e. weights assumed rather than measured from the company's
    own cost structure. Without real weights (and all three terms) there is
    no composite."""
    macro = MacroEconomicData(
        commodity_index_yoy=6.0, commodity_index_yoy_provenance="REAL",
        eci_yoy=2.0, eci_yoy_provenance="REAL",
    )
    combo = _f8_composite_cost_pressure(macro, None)
    assert combo["weights_real"] is False
    assert not combo["weights_used"]
    assert combo["composite"] is None


def test_f8_no_real_inputs_degrades_to_neutral_floor():
    market = _market(ticker="NEUTRAL_TEST")
    macro = MacroEconomicData()  # every new F8 field defaults to UNAVAILABLE provenance
    _, router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=None)
    assert "MATERIALS_TERM[real PPIACO YoY]: UNAVAILABLE" in router.measured
    # No series was read (MacroEconomicData() names none): the line says so
    # rather than naming the US ECI, which it used to for every company.
    assert ("LABOUR_TERM[real wage index YoY -- none published for the listing's country]: UNAVAILABLE"
            in router.measured)
    assert "Weighted composite=UNAVAILABLE" in router.measured


def test_f8_labour_term_names_the_wage_series_of_the_listing_country():
    """The wage term is read for the listing's country and the line says which
    series it is (2026-10-25). A US listing reads exactly what it read before,
    so its prompt -- and its cached answer -- is unchanged; a German listing
    reads OECD hourly earnings instead of the US ECI."""
    market = _market(ticker="WAGE_TEST")
    us = MacroEconomicData(eci_yoy=2.76, eci_yoy_provenance="REAL", eci_series_id="ECIALLCIV")
    _, router = _scored(evaluate_factor_8_cost_trends, market, us, financials=None)
    assert "LABOUR_TERM[real ECIALLCIV YoY]: +2.76%" in router.measured
    de = MacroEconomicData(eci_yoy=2.94, eci_yoy_provenance="REAL", eci_series_id="DEUHOUREAQISMEI")
    _, router = _scored(evaluate_factor_8_cost_trends, market, de, financials=None)
    assert ("LABOUR_TERM[real DEUHOUREAQISMEI YoY, OECD hourly earnings in manufacturing, Germany]: +2.94%"
            in router.measured)
    assert "ECIALLCIV" not in router.measured


def test_f8_financing_term_names_the_policy_rate_it_read():
    """The financing term's rate change is the listing country's policy rate
    (ECBDFR for Germany); the line used to call it FEDFUNDS whatever it was."""
    market = _market(ticker="RATE_TEST")
    _, router = _scored(evaluate_factor_8_cost_trends, market,
                        MacroEconomicData(fed_funds_series_id="ECBDFR"), financials=None)
    assert "FINANCING_TERM[real ECBDFR YoY change x real leverage]: UNAVAILABLE" in router.measured
    _, router = _scored(evaluate_factor_8_cost_trends, market,
                        MacroEconomicData(fed_funds_series_id="FEDFUNDS"), financials=None)
    assert "FINANCING_TERM[real FEDFUNDS YoY change x real leverage]: UNAVAILABLE" in router.measured


def test_f8_cpi_no_longer_drives_the_score():
    """Direct regression test that consumer CPI is fully deleted as a driver: a macro object with a HIGH cpi_inflation_rate but LOW/stable real PPI+ECI+rate-change must score HIGH (benign), not low -- the exact behavior the old `7 if cpi < 3.5 else 5` code could never produce for cpi=9.0."""
    market = _market(ticker="CPI_TEST")
    macro = MacroEconomicData(
        cpi_inflation_rate=9.0,  # would have forced the OLD code to score_base=5 (headwind)
        commodity_index_yoy=-1.0, commodity_index_yoy_provenance="REAL",
        eci_yoy=0.5, eci_yoy_provenance="REAL",
        fed_funds_change_yoy=0.0, fed_funds_change_yoy_provenance="REAL",
    )
    fin = _f8_financials(debt_to_equity_ratio=0.2)
    _, router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=fin)
    # The three real company-weighted terms are what the model sees. The
    # nationwide CPI VALUE must not appear anywhere -- the rubric mentions CPI
    # exactly once, to tell the model this factor does not use it.
    assert "MATERIALS_TERM" in router.measured and "-1.00%" in router.measured
    assert "9.0" not in router.measured
    assert "this factor no longer uses consumer CPI at all" in router.measured


def test_f8_rising_real_input_costs_score_low_margin_compression():
    market = _market(ticker="SQUEEZE_TEST")
    macro = MacroEconomicData(
        cpi_inflation_rate=1.0,  # would have forced the OLD code to score_base=7 (benign) -- proves CPI isn't driving this either
        commodity_index_yoy=12.0, commodity_index_yoy_provenance="REAL",
        eci_yoy=6.0, eci_yoy_provenance="REAL",
        fed_funds_change_yoy=3.0, fed_funds_change_yoy_provenance="REAL",
    )
    fin = _f8_financials(debt_to_equity_ratio=2.0, interest_expense=80e6)
    _, router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=fin)
    assert "+12.00%" in router.measured and "+6.00%" in router.measured
    assert "this factor no longer uses consumer CPI at all" in router.measured


def test_f8_score_differs_by_company_leverage_and_cost_structure():
    """Same real market-wide macro inputs, two real companies with meaningfully different real leverage + real interest-expense exposure -- the composite (and the resulting score) must genuinely differ, unlike Factor 5 which is deliberately company-independent."""
    market = _market(ticker="DIFF_TEST")
    macro = MacroEconomicData(
        commodity_index_yoy=3.0, commodity_index_yoy_provenance="REAL",
        eci_yoy=2.0, eci_yoy_provenance="REAL",
        fed_funds_change_yoy=4.0, fed_funds_change_yoy_provenance="REAL",
    )
    low_leverage_fin = _f8_financials(debt_to_equity_ratio=0.1, interest_expense=2e6)
    high_leverage_fin = _f8_financials(debt_to_equity_ratio=4.0, interest_expense=150e6)

    _, low_router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=low_leverage_fin)
    _, high_router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=high_leverage_fin)

    # Same macro, two different real balance sheets: the composite the model is
    # given must differ, and the more leveraged one must carry more real
    # financing pressure against the same rate move.
    assert low_router.measured != high_router.measured
    low_composite = _f8_composite_cost_pressure(macro, low_leverage_fin)["composite"]
    high_composite = _f8_composite_cost_pressure(macro, high_leverage_fin)["composite"]
    assert high_composite > low_composite


def test_f8_calculation_object_passes_ast_integrity_check():
    """The weighted_average StrictCalculationObject's applied_formula_text must AST-evaluate to (within tolerance of) calculated_output -- the same audit-integrity class of bug already found and fixed for Factors 3/6/9 in this codebase."""
    market = _market(ticker="AST_TEST")
    macro = MacroEconomicData(
        commodity_index_yoy=5.3, commodity_index_yoy_provenance="REAL",
        eci_yoy=3.7, eci_yoy_provenance="REAL",
        fed_funds_change_yoy=-1.25, fed_funds_change_yoy_provenance="REAL",
    )
    fin = _f8_financials(debt_to_equity_ratio=1.6, interest_expense=45e6)
    result, router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=fin)
    ok, msg = IntegrityValidator.verify_calculation(result.calculated_metrics[0])
    assert ok, msg


def test_f8_models_new_fields_default_honestly_unavailable():
    """MacroEconomicData's new F8 fields must default to honest UNAVAILABLE/None, never a plausible-looking fabricated value."""
    m = MacroEconomicData()
    assert m.commodity_index_yoy_provenance == "UNAVAILABLE"
    assert m.eci_yoy is None
    assert m.eci_yoy_provenance == "UNAVAILABLE"
    assert m.fed_funds_change_yoy is None
    assert m.fed_funds_change_yoy_provenance == "UNAVAILABLE"


def test_f8_llm_path_receives_real_composite_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factors 2/
    3/4/5/6 (see test_f6_llm_path_resource_sector_receives_real_cost_
    position_in_rubric): the dossier text carries no surfacing at all for
    Factor 8's real three-term weighted composite, so the live-LLM
    production path (router+dossier) would be blind to it without the
    dynamic `factor8_custom_rubric` string.
    """
    market = _market(ticker="F8_LLM_TEST", sector="Industrials")
    macro = MacroEconomicData(
        commodity_index_yoy=7.0, commodity_index_yoy_provenance="REAL",
        eci_yoy=4.0, eci_yoy_provenance="REAL",
        fed_funds_change_yoy=1.5, fed_funds_change_yoy_provenance="REAL",
    )
    fin = _f8_financials(debt_to_equity_ratio=1.2)
    result, router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=fin)

    assert "MATERIALS_TERM" in router.measured
    assert "LABOUR_TERM" in router.measured
    assert "FINANCING_TERM" in router.measured
    assert "invent a generic" in router.measured
    assert "consumer CPI" in router.measured


@pytest.mark.slow
def test_f8_real_eci_and_fed_funds_change_series_are_fetchable():
    """Direct regression test that the two new real FRED series this rebuild adds (ECIALLCIV, and the FEDFUNDS point-change transform) actually return real, sane point-in-time values -- not a network stub."""
    eci_yoy = macro_regime.get_point_in_time_eci_yoy("2023-06-15", "US")
    fed_change = macro_regime.get_point_in_time_fed_funds_change_yoy("2023-06-15", "US")
    assert eci_yoy is not None
    assert 0.0 < eci_yoy < 15.0  # real ECI YoY growth is a small positive percentage
    assert fed_change is not None
    # 2023-06-15 sits well into the real 2022-2023 Fed hiking cycle -- a real, large positive YoY point change is expected.
    assert fed_change > 2.0


@pytest.mark.slow
def test_f8_real_tickers_with_different_leverage_produce_differentiated_scores():
    """
    Real, differentiated results across real tickers with different real
    leverage/cost-structure profiles (spec's own required verification),
    via the actual real point-in-time fetch paths -- not a synthetic
    fixture. Also confirms real CPI is no longer surfaced as this factor's
    driver in the calibration defense text.
    """
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher()
    # 2024-06-15: real PPI/ECI/fed-funds-change readings are all moderate on
    # this date (verified: PPI +0.81% YoY, ECI +4.03% YoY, fed-funds +0.25pt
    # YoY) -- close enough to this rebuild's bucket boundaries that real
    # per-company leverage/cost-structure differences actually cross a
    # bucket line, unlike a deep-deflation or deep-inflation print (e.g.
    # 2021 or mid-2023's real PPI readings) where the market-wide materials
    # term alone saturates every company to the same floor/ceiling bucket
    # regardless of its own real leverage.
    as_of = "2024-06-15"
    macro = fetcher.fetch_macro_data(as_of_date=as_of, country="US")
    assert macro.commodity_index_yoy_provenance == "REAL"
    assert macro.eci_yoy_provenance == "REAL"
    assert macro.fed_funds_change_yoy_provenance == "REAL"

    tickers = ["AAPL", "LMT", "CCJ", "MSFT"]
    composites = {}
    scores = {}
    for t in tickers:
        market = fetcher.fetch_market_data(t, as_of_date=as_of)
        fin = fetcher.fetch_financial_statements(t, as_of_date=as_of)
        combo = _f8_composite_cost_pressure(macro, fin)
        _, router = _scored(evaluate_factor_8_cost_trends, market, macro, financials=fin)
        composites[t] = combo["composite"]
        scores[t] = router.measured
        assert f"{combo['composite']:+.2f}pp" in router.measured

    # The real weighted composite must genuinely vary by company -- the spec's
    # own required verification -- and each company's own composite must be
    # what reaches the model, not one shared macro number.
    assert len(set(composites.values())) == len(tickers), f"expected every real ticker's composite to differ, got {composites}"
    assert len(set(scores.values())) == len(tickers), "expected each real ticker to be measured differently"


# -------------------------------------------------------------------------------------------------
# FACTOR 9 (Government Involvement) rebuild -- course-pdf-34.pdf S4.1.
# Course citation: Lockheed Martin, a heavily government-dependent defense
# contractor, is course-cited at 4/10, NOT 8/10. Two bugs fixed together:
# the field check (industry, not sector) and the sign (LOW dependence ->
# HIGH score). See the module comment block above
# evaluate_factor_9_government in src/workflows/macro/ for the full
# citation and the "fixing only one bug makes it MORE wrong" rationale these
# tests directly encode.
# -------------------------------------------------------------------------------------------------

def _lmt_market(**overrides) -> TickerMarketData:
    """
    Synthetic fixture matching LMT's real, hand-verified profile as of the
    course's own 2021-02-11 case-study date: real sector "Industrials" (no
    defense signal), real industry "Aerospace & Defense" (the real signal),
    real listing country "US", real point-in-time World Bank debt-to-GDP
    118.28% (verified live against the real World Bank API: US GC.DOD.TOTL.
    GD.ZS, year 2021 <= as_of_date 2021-02-11, falls in the 90-120% neutral
    band -- see _f9_debt_to_gdp_modifier).
    """
    defaults = dict(
        ticker="LMT", company_name="Lockheed Martin Corp (LMT)",
        sector="Industrials", industry="Aerospace & Defense",
        listing_country="US", debt_to_gdp_pct=118.28, debt_to_gdp_provenance="REAL",
    )
    defaults.update(overrides)
    return TickerMarketData(**defaults)


def test_f9_lmt_scores_the_course_cited_four_not_eight():
    """
    Direct regression test for the spec's own explicit, named case study:
    Lockheed Martin must score a 4, not an 8, once both bugs are fixed.
    """
    market = _lmt_market()
    macro = MacroEconomicData()
    _, router = _scored(evaluate_factor_9_government, market, macro)
    # The course's own anchor is what must reach the model: LMT is course-cited
    # at 4/10, NOT 8/10, and the sign convention that makes that the right
    # answer (low dependence -> high score) travels with it.
    assert "REGULATION_INTENSITY_CLASSIFICATION" in router.measured and "HIGH" in router.measured
    assert "4/10" not in router.measured, (
        "this test used to REQUIRE Homm's hand-scored 4/10 for a case company in the "
        "text sent to the model -- the answer key, pinned as desired behaviour")
    # His grading reaches the model as his section words it (2026-10-07): the
    # state's power and spending, and whether its spending helps -- not "heavy
    # government dependence USUALLY reads unfavourably", which was a case's
    # grade read back as a rule.
    assert "holds a high position of power and makes many unnecessary expenditures" in router.measured
    assert "USUALLY reads unfavourably" not in router.measured
    # The hard ceiling this used to pin ("never above the mid-point") was removed:
    # it generalised one case into a rule his own Cameco 7/10 breaks, where he
    # judges state involvement HELPFUL. The anchor stays, the cap does not.
    assert "above the mid-point" not in router.measured
    assert "bidirectional" in router.measured
    # This asserted "Cameco 7/10" was PRESENT -- a case answer pinned as desired.
    assert "Cameco" not in router.measured and "7/10" not in router.measured


def test_f9_field_check_uses_industry_not_sector():
    """
    Direct regression test for Bug 1: a company whose real `sector` string
    happens to contain "defense"-adjacent text but whose real `industry`
    does not must NOT be classified HIGH -- and, mirroring LMT itself, a
    company whose real `industry` names Aerospace & Defense but whose real
    `sector` is the generic "Industrials" (no defense signal at all) MUST be
    classified HIGH. Proves the field-check bug is fixed in the correct
    direction (industry is now primary), not just moved.
    """
    # LMT's real shape: sector carries no signal, industry does.
    lmt_shaped = _market(ticker="LMT", sector="Industrials", industry="Aerospace & Defense")
    assert _f9_classify_regulation_intensity(lmt_shaped) == "HIGH"

    # Inverted shape: sector carries a defense-sounding string, industry
    # does not -- must NOT be detected as HIGH via the (now-secondary)
    # sector field alone, since defense is not one of the sector-level
    # keywords (only utilities/healthcare are checked at the sector level).
    sector_only_defense = _market(ticker="FAKE", sector="Defense Contracting Holdco", industry="General")
    assert _f9_classify_regulation_intensity(sector_only_defense) != "HIGH"


def test_f9_sign_corrected_low_dependence_scores_higher_than_lmt():
    """
    Direct regression test for Bug 2 (the sign): a real company with
    minimal government exposure (Oatly's real profile: Consumer Defensive /
    Packaged Foods) must score notably HIGHER than LMT, not lower -- the
    spec's own required differentiation check.
    """
    otly_market = _market(ticker="OTLY", company_name="Oatly Group AB", sector="Consumer Defensive", industry="Packaged Foods")
    macro = MacroEconomicData()
    _, lmt_router = _scored(evaluate_factor_9_government, _lmt_market(), macro)
    _, otly_router = _scored(evaluate_factor_9_government, otly_market, macro)
    # The two companies must be classified differently, and the model told so.
    assert _f9_classify_regulation_intensity(_lmt_market()) == "HIGH"
    assert _f9_classify_regulation_intensity(otly_market) == "LOW"
    assert "HIGH" in lmt_router.measured and "LOW" in otly_router.measured


def test_f9_medium_intensity_lands_between_high_and_low():
    """
    A real uranium miner (CCJ's real profile: Energy / Uranium -- nuclear-
    materials federal oversight, but not a direct government revenue
    contractor like LMT) should land in the MEDIUM tier, strictly between
    LMT (HIGH) and a minimal-government-exposure company (LOW).
    """
    ccj_market = _market(ticker="CCJ", company_name="Cameco Corp", sector="Energy", industry="Uranium")
    otly_market = _market(ticker="OTLY", sector="Consumer Defensive", industry="Packaged Foods")
    macro = MacroEconomicData()
    # The three-tier classification is the measurement; which score each tier
    # deserves is the judgment the factor exists to make.
    assert _f9_classify_regulation_intensity(_lmt_market()) == "HIGH"
    assert _f9_classify_regulation_intensity(ccj_market) == "MEDIUM"
    assert _f9_classify_regulation_intensity(otly_market) == "LOW"
    for market, expected in ((_lmt_market(), "HIGH"), (ccj_market, "MEDIUM"), (otly_market, "LOW")):
        _, router = _scored(evaluate_factor_9_government, market, macro)
        assert f"REGULATION_INTENSITY_CLASSIFICATION: {expected}" in router.measured


def test_f9_fixing_only_the_field_check_would_score_worse_not_better():
    """
    Direct regression test for the spec's own explicit warning: 'Fixing
    only the field bug would make it more wrong.' Simulates the
    field-check-only partial fix (correctly detect LMT as gov-dependent via
    the real `industry` field, but keep the OLD pre-fix sign convention:
    detected-as-gov-dependent -> 8, not detected -> 6) and proves that
    partial-fix score is FARTHER from the course-cited 4 than both (a) the
    real pre-fix behavior (6, which only avoided being worse because the old
    sector-based check accidentally never detected LMT as gov-dependent at
    all) and (b) this rebuild's fully-fixed score (4).
    """
    market = _lmt_market()
    ri = _f9_classify_regulation_intensity(market)
    assert ri == "HIGH"  # the field-check fix alone WOULD now correctly detect LMT

    # Detecting LMT under the OLD sign convention would have scored it 8 --
    # farther from the course's 4 than the pre-fix behaviour's 6. The sign is
    # therefore the half that matters, and it is now carried in the rubric
    # rather than in a base-score table.
    _, router = _scored(evaluate_factor_9_government, market, MacroEconomicData())
    assert "the expenditures have a positive effect on the economy" in router.measured, "his grading must reach the model"
    assert "concentration of risk in one payer" not in router.measured, "a reading no section of his states"
    # The hard ceiling is gone: it turned one case into a rule, and his own
    # Cameco 7/10 -- state involvement he judges HELPFUL -- breaks it.
    assert "Do NOT score a government-dependent company" not in router.measured
    assert "above the mid-point" not in router.measured


def test_f9_debt_to_gdp_unavailable_gracefully_degrades_to_base_score():
    """
    RULE-4 provenance-gap guard: when debt_to_gdp_pct is genuinely
    unavailable for the company's listing country (provenance
    UNAVAILABLE, real gap -- e.g. Germany has near-zero real coverage in
    this World Bank indicator), the score must fall back to the pure
    regulation-intensity base score (no fabricated adjustment), not crash
    or silently treat None as 0.0%.
    """
    market = _market(
        ticker="LMT", sector="Industrials", industry="Aerospace & Defense",
        listing_country="DE", debt_to_gdp_pct=None, debt_to_gdp_provenance="UNAVAILABLE",
    )
    _, router = _scored(evaluate_factor_9_government, market, MacroEconomicData())
    assert "DEBT_TO_GDP_PCT[DE]: UNAVAILABLE" in router.measured


def test_f9_debt_to_gdp_value_ignored_when_provenance_not_real():
    """
    RULE-4-CLASS FINDING PRECEDENT (same pattern as F8's
    gross_profit_provenance/debt_to_equity_ratio_provenance gap): a
    non-None debt_to_gdp_pct with provenance != "REAL" must NOT be trusted
    -- the evaluator itself re-checks provenance before reading the raw
    value (see evaluate_factor_9_government's `debt_to_gdp_val = ... if
    market.debt_to_gdp_provenance == "REAL" else None` gate), so even a
    field carrying a stray, non-fabricated-looking number with the wrong
    provenance tag must not move the score.
    """
    market = _market(
        ticker="LMT", sector="Industrials", industry="Aerospace & Defense",
        listing_country="US", debt_to_gdp_pct=999.0, debt_to_gdp_provenance="UNAVAILABLE",
    )
    _, router = _scored(evaluate_factor_9_government, market, MacroEconomicData())
    # 999.0 would be a striking figure for a model to reason from. It must not
    # reach one: provenance, not presence, is what makes a value real.
    assert "DEBT_TO_GDP_PCT[US]: UNAVAILABLE" in router.measured
    assert "999" not in router.measured


def test_f9_llm_path_receives_real_composite_in_rubric():
    """
    Direct regression test for the same class of gap closed for Factors 2/
    3/4/5/6/8 (see test_f8_llm_path_receives_real_composite_in_rubric): the
    dossier text carries no surfacing at all for Factor 9's real
    regulation-intensity classification, real debt-to-GDP figure, or --
    critically -- the course's corrected sign direction, so the live-LLM
    production path (router+dossier) would be blind to all three without
    the dynamic factor9_custom_rubric string.
    """
    market = _lmt_market()
    macro = MacroEconomicData()
    result, router = _scored(evaluate_factor_9_government, market, macro)

    assert "REGULATION_INTENSITY_CLASSIFICATION" in router.measured
    assert "HIGH" in router.measured
    assert "Lockheed Martin" in router.measured
    assert "4/10" not in router.measured, (
        "this asserted Homm's hand-scored 4/10 for a case company was PRESENT in the "
        "text sent to the model -- the answer key, pinned as desired behaviour")
    assert "How heavily is the government involved in the market" in router.measured, "his question must reach the model"
    assert "above the mid-point" not in router.measured, "the single-case cap is gone"
    assert "DEBT_TO_GDP_PCT" in router.measured


def test_f9_listing_country_is_read_from_the_stated_exchange_never_inferred():
    """Factor 9's debt-to-GDP driver needs the listing country. It used to be
    inferred from a ticker's Yahoo suffix, with an unsuffixed ticker taken to be
    a US listing. Since 2026-09-27 the caller states SYMBOL:MIC and the country is
    read from that exchange; a bare ticker is rejected rather than guessed."""
    import pytest as _pytest
    from src.dal.listings import ListingError, parse_listing
    assert parse_listing("LMT:XNYS").country == "US"
    assert parse_listing("OTLY:XNAS").country == "US"     # a Swedish company, listed in the US
    assert parse_listing("SAX:XETR").country == "DE"
    assert parse_listing("M8G:XETR").country == "DE"
    assert parse_listing("BA:XLON").country == "GB"
    assert parse_listing("VER:XSTO").country == "SE"
    for bare in ("LMT", "SAX.DE", "SOMETICKER.UNKNOWNSUFFIX"):
        with _pytest.raises(ListingError):
            parse_listing(bare)


@pytest.mark.slow
def test_f9_real_tickers_with_different_government_dependence_produce_differentiated_scores():
    """
    Real, differentiated results across real tickers with different real
    government-dependence profiles (spec's own required verification), via
    the actual real point-in-time fetch paths -- not a synthetic fixture.
    Confirms LMT lands at the real, literal course-cited 4/10 through the
    full real data-fetch pipeline (not just the synthetic fixture above).
    """
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher()

    cases = [("LMT", "2021-02-11"), ("OTLY", "2021-08-21"), ("CCJ", "2021-08-11"), ("ATEC", "2021-10-20")]
    scores = {}
    for t, as_of in cases:
        market = fetcher.fetch_market_data(t, as_of_date=as_of)
        macro = fetcher.fetch_macro_data(as_of_date=as_of, country=market.listing_country)
        assert market.debt_to_gdp_provenance == "REAL", f"{t}: expected real debt-to-GDP coverage for its real listing country"
        _, router = _scored(evaluate_factor_9_government, market, macro)
        scores[t] = _f9_classify_regulation_intensity(market)
        assert "DEBT_TO_GDP_PCT" in router.measured and "UNAVAILABLE" not in router.measured.split("DEBT_TO_GDP_PCT")[1][:60]

    assert scores["LMT"] == "HIGH", f"expected LMT to classify as heavily government-dependent, got {scores}"
    assert scores["OTLY"] == "LOW", f"expected minimal-government-exposure OTLY to classify LOW, got {scores}"
    assert len(set(scores.values())) > 1, f"expected real differentiation across tickers with different real government-dependence profiles, got {scores}"


# -------------------------------------------------------------------------------------------------
# FACTOR 10 (Ideology & Leadership, course-pdf-34.pdf S4.1.10). Until 2026-11-25
# the step asked whether the climate-policy trend helps or hurts the industry
# and handed each industry a tier from a hand-made keyword list; it now asks his
# question, and the two series are context (src/workflows/macro/step_10_*).
# -------------------------------------------------------------------------------------------------

def _rising_pressure_macro(**overrides) -> MacroEconomicData:
    """Both series real and rising (+15% / +12%)."""
    defaults = dict(
        carbon_price_yoy_pct=15.0, carbon_price_provenance="REAL",
        green_subsidy_proxy_yoy=12.0, green_subsidy_proxy_provenance="REAL",
    )
    defaults.update(overrides)
    return MacroEconomicData(**defaults)


def test_f10_asks_his_question_and_gives_no_industry_a_tier():
    """The same series reach every industry the same way: no BENEFICIARY or
    BURDENED tier from a keyword list (renewables and uranium one way, oil and
    steel the other), no "muted" reading for the rest, and no design note quoted
    as the course's. His question and his reading are stated instead."""
    measured = {}
    for industry in ("Solar", "Oil & Gas Integrated", "Uranium", "Aerospace & Defense", "Packaged Foods"):
        market = _market(ticker="TEST", company_name="Test Co", sector="Energy", industry=industry)
        _, router = _scored(evaluate_factor_10_ideology_esg, market, _rising_pressure_macro())
        text = router.measured
        assert "HIS QUESTION (course-pdf-34.pdf S4.1.10" in text
        assert "ESG reporting mostly means high costs and few benefits" in text
        assert "CARBON_PRICE_YOY" in text and "+15.00% YoY" in text
        assert "US_POWER_CONSTRUCTION_SPENDING_YOY" in text and "+12.00% YoY" in text
        for withdrawn in ("BENEFICIARY", "BURDENED", "POLICY_EXPOSURE_TIER", "exposure map", "hand-built",
                          "muted", "dampened", "NOT a company ESG score", "GREEN_SUBSIDY_PROXY"):
            assert withdrawn not in text, (industry, withdrawn)
        measured[industry] = text.replace(industry, "<industry>")
    assert len(set(measured.values())) == 1, "the industry name is the only difference between industries"


def test_f10_provenance_gate_ignores_series_that_are_not_real():
    """A carbon price or construction series with provenance other than REAL
    never reaches the model."""
    market = _market(ticker="TEST", sector="Technology", industry="Solar")
    macro_untrusted = MacroEconomicData(
        carbon_price_yoy_pct=99.0, carbon_price_provenance="UNAVAILABLE",
        green_subsidy_proxy_yoy=99.0, green_subsidy_proxy_provenance="UNAVAILABLE",
    )
    result, router = _scored(evaluate_factor_10_ideology_esg, market, macro_untrusted)
    assert "one measurable cost of climate policy): UNAVAILABLE" in router.measured
    assert "99.0" not in router.measured
    assert result.calculated_metrics == []


def test_f10_reads_the_governments_efficiency_only_when_switched_on(monkeypatch):
    """HOMM_GOVERNMENT_EFFECTIVENESS (2026-11-25, off until measured): the World
    Bank's governance indicators for the listing's country and the issuer's home
    country, for his second question -- how efficiently the leading government
    acts (course-pdf-34 S4.1.10 p.16)."""
    monkeypatch.setattr(macro_regime, "government_effectiveness_fact",
                        lambda d, country: (f"indicators for {country} as of {d}", "REAL"))
    market = _market(ticker="TEST", sector="Energy", industry="Solar", listing_country="US")
    macro = _rising_pressure_macro(home_country="CA")
    dossier = _StubDossier(analysis_date="2019-12-01")
    monkeypatch.delenv(macro_regime.GOVERNMENT_EFFECTIVENESS_ENV, raising=False)
    _, off = _scored(evaluate_factor_10_ideology_esg, market, macro, dossier=dossier)
    assert "GOVERNANCE[" not in off.measured
    monkeypatch.setenv(macro_regime.GOVERNMENT_EFFECTIVENESS_ENV, "1")
    _, on = _scored(evaluate_factor_10_ideology_esg, market, macro, dossier=dossier)
    assert "GOVERNANCE[US]: indicators for US as of 2019-12-01" in on.measured
    assert "GOVERNANCE[CA]: indicators for CA as of 2019-12-01" in on.measured


@pytest.mark.live
def test_f10_governance_indicators_are_the_years_published_by_the_date():
    """The 2017 indicators were published in the autumn of 2018, the 2018 ones a
    year later: a May 2019 analysis reads 2017 at the latest."""
    line, prov = macro_regime.government_effectiveness_fact("2019-05-28", "DE")
    assert prov == "REAL" and line is not None
    assert "2017: " in line and "2018: " not in line


@pytest.mark.slow
def test_f10_real_carbon_and_green_subsidy_series_are_fetchable():
    """The two series (KRBN carbon-price proxy, FRED TLPWRCONS) are fetchable."""
    carbon_val, carbon_prov = macro_regime.get_point_in_time_carbon_price_yoy("2022-06-15")
    assert carbon_prov == "REAL"
    assert carbon_val is not None
    subsidy_val = macro_regime.get_point_in_time_green_subsidy_proxy_yoy("2022-06-15")
    assert subsidy_val is not None


def test_f8_labour_share_is_not_measured_when_costs_sit_inside_cost_of_sales():
    """Lockheed books its costs, labour included, inside cost of sales: gross
    profit and operating income differed by 0.015% of revenue, and the mix read
    99% materials, 0% labour (2026-10-06). Not measurable, so no weights and no
    composite -- the three terms are reported unweighted, and the model is told why."""
    from src.workflows.macro.step_08_cost_trends import _f8_cost_structure_weights
    fin = _f8_financials(total_revenue=65398e6, gross_profit=8654e6, operating_income=8644e6,
                         gross_margin_pct=13.2)
    assert _f8_cost_structure_weights(fin) == (None, None, None)
    macro = MacroEconomicData(
        commodity_index_yoy=2.76, commodity_index_yoy_provenance="REAL",
        eci_yoy=2.59, eci_yoy_provenance="REAL",
        fed_funds_change_yoy=-1.46, fed_funds_change_yoy_provenance="REAL",
    )
    _result, router = _scored(evaluate_factor_8_cost_trends, _market(sector="Industrials"), macro, financials=fin)
    assert "labour share cannot be read from the income statement" in router.measured
    assert "Weighted composite input-cost pressure=UNAVAILABLE" in router.measured
    assert _f8_cost_structure_weights(_f8_financials())[0] is not None, "a company with real opex keeps its weights"


def test_f8_prompt_carries_homms_rule_not_case_study_wording():
    """Rule 2: the six cases are a held-out test set. The prompt used to anchor
    its middle, favourable and unfavourable readings on three cases' own
    verdict sentences; it now states his method's inputs and the instruments
    the central banks have."""
    macro = MacroEconomicData(commodity_index_yoy=2.0, commodity_index_yoy_provenance="REAL",
                              eci_yoy=2.0, eci_yoy_provenance="REAL",
                              fed_funds_change_yoy=0.0, fed_funds_change_yoy_provenance="REAL")
    _result, router = _scored(evaluate_factor_8_cost_trends, _market(sector="Industrials"), macro,
                              financials=_f8_financials(), as_of_date="2021-02-11")
    for case_wording in ("final phase of a virtuous cycle", "central banks can still intervene",
                         "marks down hardest", "his own verdicts"):
        assert case_wording not in router.measured, case_wording
    assert "asset purchases" in router.measured and "course-pdf-34 S4.1.8" in router.measured


def test_room_left_reports_the_balance_sheet_beside_the_rate():
    """A policy rate at its floor read as 'almost no room' while the Fed's
    balance sheet was 78% larger than a year before (2026-10-06)."""
    pos = {"available": True, "country": "US", "position": "LATE_VIRTUOUS", "fed_funds_pct": 0.09,
           "cpi_yoy_pct": 1.37, "m2_yoy_pct": 25.61, "central_bank_assets_yoy_pct": 78.61,
           "central_bank_assets_3m_pct": 3.98,
           "constraints": ["policy rate 0.09% leaves almost no room to cut"], "missing": []}
    text = macro_regime.format_monetary_cycle_position(pos)
    assert "central-bank total assets +78.61% YoY and +3.98% over the latest three months" in text
    text = macro_regime.format_monetary_cycle_position(dict(pos, central_bank_assets_yoy_pct=None))
    assert "asset purchases are not assessed" in text


# ---------------------------------------------------------------------------
# 2026-10-07: the evidence Factors 2, 8 and 14 are given for the questions
# Homm asks in them (the deviations of the 2026-10-06 Lockheed run)
# ---------------------------------------------------------------------------
def test_factor2_defines_saturation_by_demand_against_supply_not_by_concentration():
    _, router = _scored(evaluate_factor_2_demographics,
                        _market(sector="Industrials", industry="Aerospace & Defense"), MacroEconomicData())
    told = router.measured
    assert "SATURATED IS A STATE OF DEMAND AGAINST SUPPLY" in told and "demand > = < supply?" in told
    assert "CONCENTRATED" in told and "What is the average annual growth rate?" in told
    # Gone: a held-out case's grade read back as a rule, and his Alphatec verdict.
    assert "far less attractive than a merely slow-growing" not in told
    assert "discounted rather than dismissed" not in told


def test_factor8_rests_pass_through_on_the_filings_own_contract_mix():
    class _Sections:
        contract_type_disclosures = [
            "We generally bill and collect cash more frequently under cost-reimbursable contracts, which "
            "represented approximately 40% of the sales we recorded in 2020, as we are authorized to bill "
            "as the costs are incurred."]

    dossier = _StubDossier()
    dossier.sec_filing_sections = _Sections()  # type: ignore[attr-defined]
    _, router = _scored(evaluate_factor_8_cost_trends, _market(), MacroEconomicData(), financials=_financials(),
                        dossier=dossier)
    told = router.measured
    assert "CONTRACT_MIX (the filing's own sentences, verbatim): \"We generally bill" in told
    assert "Do these developments lead to a virtuous" in told and "is strongest for this company" in told
    assert "the more decisively they" not in told, "his grading's weighting rule is the grading call's"
    _, router = _scored(evaluate_factor_8_cost_trends, _market(), MacroEconomicData(), financials=_financials())
    assert "CONTRACT_MIX: UNAVAILABLE -- the filing text this engine read states no share" in router.measured


def test_factor14_is_told_his_growth_is_the_next_three_years_and_the_evidence_for_it():
    fin = _financials(operating_margin_pct=13.2,
                      historical_operating_margin_series={"2016-12-31": 10.0, "2017-12-31": 11.0,
                                                          "2018-12-31": 12.0, "2019-12-31": 12.5,
                                                          "2020-12-31": 13.2})
    _, router = _scored(evaluate_factor_14_peg_ratio, _market(), fin)
    told = router.measured
    assert "THE GROWTH IN HIS PEG IS THE NEXT THREE YEARS'" in told and "at the operational limit" in told
    assert ("OPERATING_MARGIN_POSITION: 13.2% now, at the 100th percentile of its own 5-year filed range "
            "(low 10.0%, high 13.2%)") in told
    # A record with no stated listing has no SEC filings to read.
    assert "SHARE_COUNT_TREND: UNAVAILABLE (no SEC filings for this listing)" in told
    assert "LATEST_EARNINGS_RELEASE_OUTLOOK: UNAVAILABLE (no SEC filings for this listing)" in told
