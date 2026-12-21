"""
Tests for src/workflows/verification/ -- Points 21 to 30, which are NOT SCORED.

WHY THESE ASSERT ON MEASUREMENTS AND NOT ON SCORES
Homm poses these ten as questions and assigns no number to any of them, in any
of the six case studies. Section 4.3 of the scoring model states each question
and stops -- it carries no scoring band, where every one of Factors 1-20 does.
Scoring them 0-10 was this engine's own addition, and the number had no
calibration behind it from either source. From 2026-09-27 these steps returned a
verdict on the thesis in words -- SUPPORTS / QUALIFIES / CHALLENGES /
INSUFFICIENT_EVIDENCE -- and since 2026-10-15 nothing at all (user decision: the
engine is the analysis alone): the premises and the conclusion carry the
argument.

That removes the thing the previous version of this file asserted on. Every test
here used to pin an exact numeric score produced by a deterministic scorer, and
the degradation tests pinned strings that the same scorer wrote into
`calibration_defense`. Both are gone: the scorer was deleted when the model
became the only scoring path, which is why all 22 of those tests were failing
before this change.

What survives, and is what actually matters, is the MEASUREMENT: given these
inputs, does the step compute the right thing and hand it to the model honestly
-- degrading to UNAVAILABLE rather than fabricating, and never presenting the
ticker or the sector name as a finding. `_StubRouter` captures exactly what the
step passed to the model, so that is what these tests inspect. It drives the
dossier branch, which is the branch the pipeline actually takes.
"""

import pytest

from src.dal.models import TickerMarketData, FinancialStatementData
# Hand-built fixtures stand for MEASURED data (see tests/measured_fixtures.py);
# a test that checks an unmeasured input passes that provenance explicitly.
from tests.measured_fixtures import (  # noqa: E402
    measured_market as TickerMarketData,
    measured_fin as FinancialStatementData,
)
from src.schemas.core import StructuredPremise, StepConclusion
from src.schemas.factor import MacroClusterContext, MicroClusterContext
from src.schemas.archetype import ArchetypeProfile
from src.workflows.verification import (
    evaluate_point_22_win_probability,
    evaluate_point_23_greenblatt,
    evaluate_point_24_time_horizon,
    evaluate_point_25_paradox_setup,
    evaluate_point_27_cognitive_bias,
    evaluate_point_28_active_share,
    evaluate_point_26_consensus_skew,
    evaluate_point_29_legal_info_edge,
    evaluate_point_30_portfolio_covariance,
)


class _StubDossier:
    company_name = "Test Corp"
    ticker = "TEST"
    analysis_date = "2021-02-11"

    def format_dossier_text(self, focus_category=None, top_down=False, valuation=True, thesis=True, filing=True):
        return "STUB DOSSIER"


class _StubRouter:
    """Records what the step measured, and answers with a fixed analysis.

    The point of the stub is the recording, not the answer: `self.measured` is
    the exact `computed_inputs` block the step built, which is the only thing
    about an unscored step that this engine controls. What the model then makes
    of it is the model's business, and is not what a unit test can pin.
    """

    def __init__(self):
        self.measured = ""
        self.calls = 0

    def is_llm_available(self):
        return True

    def _answer(self):
        return {
            # Three, because every one of these steps grounds three premises.
            "structured_premises": [
                StructuredPremise(
                    premise_id=f"P{i}",
                    premise_category="GENERAL",
                    empirical_fact=f"stub fact {i}",
                    economic_mechanism="stub mechanism",
                    decision_implication="stub implication",
                )
                for i in (1, 2, 3)
            ],
            "conclusion": StepConclusion(evaluability="EVALUATED", summary="stub defense"),
        }

    def evaluate_factor_unconstrained(self, **kw):
        self.calls += 1
        self.measured = kw.get("custom_rubric") or ""
        return self._answer()

    def evaluate_factor_structured(self, **kw):
        self.calls += 1
        self.measured = kw.get("data_context") or ""
        return self._answer()


def _run(evaluator, *args, **kwargs):
    """Drive one point through the stub and return (result, what it measured)."""
    router = _StubRouter()
    result = evaluator(*args, router=router, dossier=_StubDossier(), **kwargs)
    assert router.calls == 1, "the step must reach the model exactly once"
    return result, router.measured


def _market(**overrides):
    defaults = dict(ticker="TEST", company_name="Test Corp", sector="Technology",
                    industry="Software", beta=1.0)
    defaults.update(overrides)
    return TickerMarketData(**defaults)


def _fin(**overrides):
    defaults = dict(ticker="TEST", fiscal_year=2021)
    defaults.update(overrides)
    return FinancialStatementData(**defaults)


def _archetype(**overrides):
    defaults = dict(
        ticker="TEST",
        archetype="NEUTRAL_MARKET_PERFORMER",
        is_long_candidate=True,
        dominant_catalyst="No real discovered catalyst",
    )
    defaults.update(overrides)
    return ArchetypeProfile(**defaults)


# ---------------------------------------------------------------------------
# THE SHAPE: no score, no word
# ---------------------------------------------------------------------------

ALL_POINTS = [
    (evaluate_point_24_time_horizon, (_market(),), {}),
    (evaluate_point_25_paradox_setup, (_market(),), {}),
    (evaluate_point_28_active_share, (_market(),), {}),
    (evaluate_point_30_portfolio_covariance, (_market(),), {}),
]


@pytest.mark.parametrize("evaluator,args,kwargs", ALL_POINTS)
def test_a_verification_point_carries_its_conclusion_and_no_word(evaluator, args, kwargs):
    """Points 21-30 are not graded: Homm poses them as questions and grades none
    of them. A point carries its premises and its conclusion -- no number, and
    since 2026-10-15 no verdict in words either."""
    result, _ = _run(evaluator, *args, **kwargs)
    assert result.conclusion is not None and result.conclusion.summary == "stub defense"
    for gone in ("final_score", "raw_score", "weighted_score", "rating", "verdict"):
        assert not hasattr(result, gone), gone


def test_no_router_fails_loudly():
    from src.workflows.errors import QualitativeLayerFailed

    with pytest.raises(QualitativeLayerFailed):
        evaluate_point_24_time_horizon(_market(), router=None, dossier=_StubDossier())


# ---------------------------------------------------------------------------
# POINT 23 -- Greenblatt
# ---------------------------------------------------------------------------

def test_point23_capital_employed_includes_net_fixed_assets():
    """Greenblatt's capital employed is net working capital PLUS net fixed assets.

    `net_fixed_assets` was declared on the model and assigned by nothing, so it
    held its 0.0 default for every company and the denominator was working
    capital alone -- overstating return on capital for every filer with real
    PP&E. Lockheed at 2021-02-11 went from EBIT/5.45B to EBIT/(5.45B + 7.21B).
    """
    fin = _fin(operating_income=1000.0, working_capital=400.0, net_fixed_assets=600.0,
               net_fixed_assets_provenance="SEC_EDGAR_XBRL")
    market = _market(enterprise_value=5000.0)
    _, measured = _run(evaluate_point_23_greenblatt, fin, market)
    # 1000 / (400 + 600) = 100.0%, not 1000/400 = 250.0%
    assert "100.0%" in measured, "ROC must divide by working capital PLUS net fixed assets"
    assert "250.0%" not in measured


def test_point23_says_so_when_net_fixed_assets_are_unavailable():
    """A missing PP&E figure must not silently read as a real zero, which would
    shrink the denominator and inflate return on capital."""
    fin = _fin(operating_income=1000.0, working_capital=400.0, net_fixed_assets=0.0,
               net_fixed_assets_provenance="UNAVAILABLE")
    _, measured = _run(evaluate_point_23_greenblatt, fin, _market(enterprise_value=5000.0))
    assert "UNAVAILABLE" in measured.upper()


def test_point23_reports_a_rank_not_only_an_absolute():
    """The Magic Formula IS a rank -- two rankings summed, lowest best. An
    absolute cannot reproduce it, and Homm performs it against a small peer
    table (his Lockheed case ranks six companies from Gurufocus)."""
    fin = _fin(operating_income=8644e6, working_capital=5445e6, net_fixed_assets=7210e6,
               net_fixed_assets_provenance="SEC_EDGAR_XBRL")
    market = _market(ticker="LMT", company_name="Lockheed Martin", sector="Industrials",
                     enterprise_value=1.1e11)
    router = _StubRouter()
    dossier = _StubDossier()
    dossier.analysis_date = "2021-02-11"
    evaluate_point_23_greenblatt(fin, market, router=router, dossier=dossier)
    assert "GREENBLATT_PEER_RANK" in router.measured
    assert "combined rank" in router.measured or "UNAVAILABLE" in router.measured


def test_point23_ranks_against_the_peers_found_at_the_date_never_the_sector_list(monkeypatch):
    """Rule 5 plan, item 1b (2026-10-18): the rank used the sector's hand-made
    list even where the analysis had found the company's own peers."""
    from src.dal import screener_engine
    seen = {}

    def fake_rank(listing, peers, as_of, **kw):
        seen["peers"] = list(peers)
        return {"available": False, "reason": "test"}
    monkeypatch.setattr(screener_engine, "compute_greenblatt_peer_rank", fake_rank)
    fin = _fin(operating_income=1e9, working_capital=1e9, net_fixed_assets=1e9,
               net_fixed_assets_provenance="SEC_EDGAR_XBRL")
    found = _market(ticker="XYZ", sector="Industrials", enterprise_value=1e10, listing_id="XYZ:XNYS",
                    discovered_peer_listings=["AAA:XNYS", "BBB:XNYS", "CCC:XNYS"])
    router, dossier = _StubRouter(), _StubDossier()
    dossier.analysis_date = "2021-02-11"
    evaluate_point_23_greenblatt(fin, found, router=router, dossier=dossier)
    assert seen["peers"] == ["AAA:XNYS", "BBB:XNYS", "CCC:XNYS"]
    none_found = _market(ticker="XYZ", sector="Industrials", enterprise_value=1e10, listing_id="XYZ:XNYS")
    router = _StubRouter()
    seen.clear()
    evaluate_point_23_greenblatt(fin, none_found, router=router, dossier=dossier)
    assert "peers" not in seen, "no peers found: no rank, and no sector list in their place"
    assert "no peers were found at the date" in router.measured


@pytest.mark.live
def test_point23_refuses_a_rank_against_too_few_real_peers():
    """Being '1 of 2' is not a screening result. A thin table must report no
    rank rather than one nobody could act on."""
    from src.dal.screener_engine import compute_greenblatt_peer_rank, format_greenblatt_peer_rank

    res = compute_greenblatt_peer_rank("LMT:XNYS", ["NOSUCHTICKERXYZ:XNYS"], "2021-02-11", min_table_size=5)
    assert res["available"] is False
    assert "UNAVAILABLE" in format_greenblatt_peer_rank(res)


# ---------------------------------------------------------------------------
# POINT 24 -- Investment Horizon
# ---------------------------------------------------------------------------

def test_point24_degrades_honestly_without_a_real_catalyst():
    _, measured = _run(evaluate_point_24_time_horizon, _market(), archetype=None)
    assert "UNAVAILABLE" in measured.upper() or "NO REAL" in measured.upper()
    assert "iPhone" not in measured, "no leaked fixture data"


def test_point24_is_handed_no_category_window_and_asks_his_question():
    """Rule 5 plan, item 1c (2026-10-18): the category windows were the case
    studies' holding periods; the course gives each category a buy and a close
    condition, not a duration. The time the thesis needs comes from the thesis."""
    fin = _fin(total_revenue=65e9, operating_income=8.6e9)
    _, measured = _run(
        evaluate_point_24_time_horizon, _market(),
        archetype=_archetype(dominant_catalyst="FDA approval decision Q3"),
        financials=fin, as_of_date="2021-02-11",
    )
    assert "HOLDING WINDOW: none is given" in measured
    assert "CATEGORY HOLDING WINDOW" not in measured and " days (~" not in measured
    assert "the period in which the catalyst arrives" in measured


def test_point24_passes_the_real_catalyst_and_the_real_recession_risk():
    macro = MacroClusterContext(recession_risk_score=0.12)
    _, measured = _run(
        evaluate_point_24_time_horizon, _market(),
        macro_context=macro, archetype=_archetype(dominant_catalyst="FDA approval decision Q3"),
    )
    assert "FDA approval decision Q3" in measured
    assert "12%" in measured or "0.12" in measured


# ---------------------------------------------------------------------------
# POINT 25 -- Paradox Setup
# ---------------------------------------------------------------------------

def test_point25_degrades_honestly_without_real_short_interest():
    _, measured = _run(evaluate_point_25_paradox_setup, _market(short_percent_of_float=None))
    assert "UNAVAILABLE" in measured.upper()


def test_point25_passes_the_real_short_interest_through():
    _, measured = _run(evaluate_point_25_paradox_setup, _market(short_percent_of_float=18.0))
    assert "18.0" in measured


# ---------------------------------------------------------------------------
# POINT 26 -- what the price already assumes
# ---------------------------------------------------------------------------

# The DCF has no defaults for these any more; test inputs, passed explicitly.
_POINT26_MODEL_INPUTS = dict(
    base_gross_margin_pct=30.0, terminal_revenue_growth_pct=2.5, wacc_pct=7.5,
    terminal_growth_pct=2.0, effective_tax_rate_pct=21.0, capex_to_revenue_pct=3.5,
    da_to_revenue_pct=3.2, nwc_change_to_revenue_pct=0.5,
)


def test_point26_solves_for_the_growth_the_price_already_assumes():
    """Realised momentum is what the company has DONE. Homm asks what the market
    has already PAID for. A reverse DCF answers it directly: the growth rate at
    which the model prints the traded price is what is priced in."""
    from src.analytics.dcf_engine import solve_implied_revenue_growth

    res = solve_implied_revenue_growth(
        ticker="LMT", current_price=321.0, shares_outstanding=279e6,
        base_revenue=65398e6, base_ebit_margin_pct=13.2,
        total_debt=12000e6, cash_and_equivalents=3160e6,
        **_POINT26_MODEL_INPUTS,
    )
    assert res and res["solved"], "a profitable large cap must be solvable"
    assert -30.0 <= res["implied_revenue_growth_pct"] <= 60.0
    assert abs(res["fair_value_at_solution"] - 321.0) < 1.0, "the solution must reproduce the price"


def test_point26_reports_an_unreachable_price_as_a_finding_not_a_gap():
    """A price no growth rate can justify is being held up by something the model
    does not contain -- that is a finding about the price, not missing data."""
    from src.analytics.dcf_engine import solve_implied_revenue_growth

    res = solve_implied_revenue_growth(
        ticker="LOSS", current_price=20.0, shares_outstanding=592e6,
        base_revenue=421e6, base_ebit_margin_pct=-14.0,
        total_debt=200e6, cash_and_equivalents=100e6,
        **_POINT26_MODEL_INPUTS,
    )
    assert res is not None and res["solved"] is False
    assert "no revenue growth between" in res["reason"]


def test_point26_has_no_implied_growth_when_a_dcf_input_is_missing():
    """The solver used to lean on the DCF's defaults (7.5% WACC, 21% tax, 3.5%
    capex, ...) for every input its caller did not have. A missing input now
    means no answer, and an omitted one is an error rather than "unsolvable"."""
    from src.analytics.dcf_engine import solve_implied_revenue_growth

    base = dict(ticker="LMT", current_price=321.0, shares_outstanding=279e6,
                base_revenue=65398e6, base_ebit_margin_pct=13.2,
                total_debt=12000e6, cash_and_equivalents=3160e6, **_POINT26_MODEL_INPUTS)
    assert solve_implied_revenue_growth(**{**base, "effective_tax_rate_pct": None}) is None
    assert solve_implied_revenue_growth(**{**base, "shares_outstanding": None}) is None
    with pytest.raises(TypeError):
        solve_implied_revenue_growth(**{k: v for k, v in base.items() if k != "wacc_pct"})


@pytest.mark.live
def test_point26_inverts_the_dcf_for_a_real_company():
    """The step assembled seven of the DCF's arguments by hand. Once the DCF
    took no defaults for the rest (WACC, tax, capex, D&A, working capital, its
    currency) the call raised TypeError on every company, and Point 26 read
    "PRICED_IN_GROWTH: UNAVAILABLE (TypeError)" -- on the Lockheed run of
    2026-10-07 too. It now inverts the target price's own DCF, from the same
    measured inputs (target_price.dcf_operating_inputs)."""
    import re
    from src.dal.data_fetcher import DataFetcher
    fetcher = DataFetcher(use_cache=True)
    market = fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    _, measured = _run(evaluate_point_26_consensus_skew, fin, market, as_of_date="2021-02-11")
    assert "UNAVAILABLE (TypeError)" not in measured
    m = re.search(r"traded price of USD ([\d,.]+) is what this DCF prints at ([+-]\d+\.\d+)% revenue growth in "
                  r"the first year of its (\d+)-year forecast, fading to [+-]\d+\.\d+% by the last", measured)
    assert m, [line for line in measured.splitlines() if "PRICED_IN_GROWTH" in line]
    assert -30.0 <= float(m.group(2)) <= 60.0
    from src.analytics.dcf_engine import dcf_forecast_years
    assert int(m.group(3)) == dcf_forecast_years()


# ---------------------------------------------------------------------------
# POINT 27 -- Cognitive Bias Audit
# ---------------------------------------------------------------------------

def test_point27_degrades_honestly_without_archetype_or_micro_context():
    _, measured = _run(evaluate_point_27_cognitive_bias, _market(), archetype=None, micro_context=None)
    assert "UNAVAILABLE" in measured.upper()


def test_point27_names_the_contradiction_when_a_long_call_meets_a_value_destroyer():
    micro = MicroClusterContext(is_value_destroyer=True, roic_wacc_spread=-4.0)
    _, measured = _run(
        evaluate_point_27_cognitive_bias, _market(),
        micro_context=micro, archetype=_archetype(is_long_candidate=True),
    )
    assert "value-destroyer" in measured.lower()
    assert "FORENSIC_CONTRADICTIONS" in measured
    assert "none between" not in measured, "a real contradiction must be named, not reported as absent"


def test_point27_reads_a_real_m_score_not_a_factor_score_plus_a_sentinel():
    """The units bug: `beneish_m_score` once held `M-score + Factor 19's own score`,
    which always cleared -1.78 and made this point a deterministic 2-if-long."""
    micro = MicroClusterContext(is_value_destroyer=False, roic_wacc_spread=3.0, beneish_m_score=-1.20)
    _, measured = _run(
        evaluate_point_27_cognitive_bias, _market(),
        micro_context=micro, archetype=_archetype(is_long_candidate=True),
    )
    assert "-1.20" in measured, "the real M-score must reach the model verbatim"


def test_point27_never_treats_an_absent_counter_case_as_confirmation():
    """A thesis nothing argues against has not been tested. The step must say so
    rather than report a clean bill of health -- and since 2026-10-07 it builds
    the counter-case from the evidence, never from the factors' grades, so the
    point reads the same whether or not the run grades."""
    micro = MicroClusterContext(is_value_destroyer=False, roic_wacc_spread=6.0, beneish_m_score=-2.60)
    _, measured = _run(
        evaluate_point_27_cognitive_bias, _market(),
        micro_context=micro, archetype=_archetype(is_long_candidate=True),
    )
    assert "none between" in measured, "no forensic contradiction should be stated plainly"
    assert "COUNTER_CASE against the LONG thesis: build it from the dossier, and say plainly if it does " \
           "not hold" in measured
    assert "falsification, not confirmation" in measured


def test_point27_challenges_a_short_call_contradicted_by_a_positive_spread():
    micro = MicroClusterContext(is_value_destroyer=False, roic_wacc_spread=7.5, beneish_m_score=-2.80)
    _, measured = _run(
        evaluate_point_27_cognitive_bias, _market(),
        micro_context=micro, archetype=_archetype(is_long_candidate=False),
    )
    assert "bearish call vs real positive" in measured.lower()


# ---------------------------------------------------------------------------
# POINT 26 -- Consensus Skew
# ---------------------------------------------------------------------------

def test_point26_never_presents_the_sector_name_as_a_finding():
    """The fabrication pattern: `PRICED_IN_GROWTH_EXPECTATIONS: Technology`."""
    _, measured = _run(evaluate_point_26_consensus_skew, _fin(), _market(), as_of_date=None)
    assert "UNAVAILABLE" in measured.upper()
    for line in measured.splitlines():
        assert not line.strip().endswith(": Technology"), f"sector name presented as a fact: {line}"


# ---------------------------------------------------------------------------
# POINT 29 -- Legal Information Edge
# ---------------------------------------------------------------------------

def test_point29_degrades_honestly_without_real_ip_data():
    _, measured = _run(evaluate_point_29_legal_info_edge, _market(), None)
    assert "UNAVAILABLE" in measured.upper()


def test_point29_gates_on_its_own_provenance_not_the_blanket_fundamentals_flag():
    """Real financials must not license fabricated patent counts."""
    fin = _fin(
        fundamentals_data_provenance="SEC_EDGAR_XBRL",
        qualitative_ip_data_provenance="UNAVAILABLE",
        patent_citations_count=85,
    )
    _, measured = _run(evaluate_point_29_legal_info_edge, _market(), fin)
    assert "85" not in measured, "an ungated patent count leaked through"
    assert "UNAVAILABLE" in measured.upper()


def test_point29_uses_real_counts_when_its_own_provenance_is_real():
    fin = _fin(
        qualitative_ip_data_provenance="COURSE_CASE_STUDY_FIXTURE",
        patent_citations_count=85,
        clinical_trials_count=12,
    )
    _, measured = _run(evaluate_point_29_legal_info_edge, _market(), fin)
    assert "85" in measured


# ---------------------------------------------------------------------------
# POINT 22 -- Probability of Success
# ---------------------------------------------------------------------------

def test_point22_has_no_subtotal_to_read():
    """It scored thesis probability off micro_subtotal, so it could only ever
    confirm what the engine had already said. There is no subtotal any more
    (2026-09-27: words, not numbers), so the cluster contexts carry none."""
    assert "macro_subtotal" not in MacroClusterContext.model_fields
    assert "micro_subtotal" not in MicroClusterContext.model_fields


def test_point22_leads_with_the_payoff_and_demotes_coverage_to_a_qualifier():
    """Homm answers this by weighting a real payoff by explicit probabilities
    (his Oatly working: -30% x 60% against +10% x 40%). Evidence coverage is a
    confidence qualifier on that, not the probability itself."""
    _, measured = _run(evaluate_point_22_win_probability, _market())
    assert "THESIS_PAYOFF_IF_RIGHT" in measured
    assert "THESIS_PAYOFF_IF_WRONG" in measured
    assert "EVIDENCE_CONFIDENCE" in measured
    assert "NOT the probability itself" in measured, "coverage must be labelled a qualifier"
    assert "High Conviction" not in measured and "Moderate Conviction" not in measured


def test_points_22_and_27_hand_over_no_grade():
    """An analysis is written with no grade in view (user rule 2026-10-07), and
    since 2026-10-15 there are none. Point 22 used to hand over how the factors'
    grades leaned, and Point 27 every factor graded against the thesis as its
    counter-case."""
    from src.schemas.factor import FactorEvaluationObject
    from src.schemas.core import StrictThoughtsObject
    factors = {f"Factor {i}": FactorEvaluationObject(
        factor_id=f"Factor {i}", factor_name=f"f{i}",
        conclusion=StepConclusion(evaluability="EVALUATED", summary="s"),
        analytical_reasoning=StrictThoughtsObject(structured_premises=["p"])) for i in range(1, 4)}
    macro = MacroClusterContext(factor_evaluations=factors)
    micro = MicroClusterContext(is_value_destroyer=False, roic_wacc_spread=6.0, beneish_m_score=-2.60)
    for evaluator in (evaluate_point_22_win_probability, evaluate_point_27_cognitive_bias):
        measured = _run(evaluator, _market(), macro_context=macro, micro_context=micro,
                        archetype=_archetype(is_long_candidate=True))[1]
        assert "graded" not in measured.lower(), evaluator.__name__


# ---------------------------------------------------------------------------
# POINTS 28 & 30 -- the shared beta read
# ---------------------------------------------------------------------------

def test_point28_and_30_measure_the_real_beta_and_never_the_ticker():
    for evaluator in (evaluate_point_28_active_share, evaluate_point_30_portfolio_covariance):
        _, measured = _run(evaluator, _market(beta=0.62, beta_provenance="REAL"))
        assert "0.62" in measured, f"{evaluator.__name__} did not pass the real beta"
        for line in measured.splitlines():
            assert not line.strip().endswith(": TEST"), f"ticker presented as a fact: {line}"
            assert not line.strip().endswith(": Technology"), f"sector presented as a fact: {line}"


def test_point28_distinguishes_index_like_from_distinctive_behaviour():
    _, near_index = _run(evaluate_point_28_active_share, _market(beta=1.0, beta_provenance="REAL"))
    _, defensive = _run(evaluate_point_28_active_share, _market(beta=0.55, beta_provenance="REAL"))
    assert near_index != defensive, "beta must change what the model is told"


# ---------------------------------------------------------------------------
# The provenance wiring these points depend on (unchanged by the unscoring)
# ---------------------------------------------------------------------------

@pytest.mark.live
def test_qualitative_ip_data_is_unavailable_with_no_real_coverage():
    """UPDATED 2026-09-26: LMT's hand-typed patent/clinical-trial counts (85/0)
    came from a case-study table that has been removed. With no real
    coverage at all, the counts are None and their provenance UNAVAILABLE."""
    from src.dal.data_fetcher import DataFetcher

    fetcher = DataFetcher(use_cache=False)
    fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="1980-01-01")
    assert fin.fundamentals_data_provenance == "UNAVAILABLE"
    assert fin.qualitative_ip_data_provenance == "UNAVAILABLE"
    assert fin.patent_citations_count is None and fin.clinical_trials_count is None


@pytest.mark.live
def test_qualitative_ip_data_not_backfilled_onto_real_financials():
    """LMT at a date where real XBRL data succeeds. The 'enrichment' branch
    that backfilled hand-typed patent counts onto real financials is gone:
    real fundamentals, and the qualitative IP fields honestly UNAVAILABLE --
    the blanket fundamentals provenance must not vouch for them."""
    from src.dal.data_fetcher import DataFetcher

    fetcher = DataFetcher(use_cache=False)
    fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    assert fin.fundamentals_data_provenance == "SEC_EDGAR_XBRL", "test precondition: real financials succeeded"
    assert fin.qualitative_ip_data_provenance == "UNAVAILABLE"
    assert fin.patent_citations_count is None
