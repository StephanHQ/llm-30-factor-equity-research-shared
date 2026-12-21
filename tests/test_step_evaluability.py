"""
Every step ends in one of four states (user decision 2026-09-27 (b)):

- EVALUATED: the evidence answers it.
- NOT_COMPUTABLE: the company's own figures make the step's measure impossible
  (a PEG with no positive earnings). A finding about the company.
- NOT_EVALUABLE: this engine's sources lack what the step turns on. A gap in the
  sources, not a finding, listed in the run's coverage report.
- INCOMPLETE: the model could not author the step after one step-level retry,
  and the run is INCOMPLETE.

Before this, a model that could not author one step took the whole company
down, and a step with nothing to go on had no way to say so except in prose.
No state carries a grade (user decision 2026-10-15: the engine is the analysis
alone).
"""
import pytest

from src.router import homm_method as hm
from src.router.prompts import build_factor_prompt, build_unconstrained_factor_prompt
from src.schemas.core import StepConclusion, StrictThoughtsObject, StructuredPremise
from src.schemas.factor import FactorEvaluationObject, outcome_label
from src.schemas.report import Homm30FactorReport
from src.workflows.errors import QualitativeLayerFailed
from src.workflows.measured import unavailable_inputs

STEPS = [f"Factor {n}" for n in range(1, 21)] + [f"Point {n}" for n in range(21, 31)]


def _step(step_id, evaluability=None, reason="", gaps=(), conclusion=True):
    c = None
    if conclusion and evaluability not in (None, "INCOMPLETE"):
        c = StepConclusion(evaluability=evaluability, evaluability_reason=reason,
                           unavailable_inputs=list(gaps), summary="s")
    f = FactorEvaluationObject(
        factor_id=step_id, factor_name=f"name {step_id}",
        analytical_reasoning=StrictThoughtsObject(structured_premises=[]),
        conclusion=c,
        evaluability="INCOMPLETE" if evaluability == "INCOMPLETE" else None,
        evaluability_reason=reason if evaluability == "INCOMPLETE" else "",
    )
    return f


def test_the_schema_and_the_method_name_the_same_three_model_states():
    from typing import get_args
    assert get_args(StepConclusion.model_fields["evaluability"].annotation) == hm.EVALUABILITY_VALUES


# ---------------------------------------------------------------------------
# Every prompt asks for the state
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("step_id", STEPS)
def test_every_prompt_asks_whether_the_step_could_be_answered(step_id):
    for prompt in (
        build_unconstrained_factor_prompt(step_id, "Name", "Co", "TCK", "dossier", custom_rubric="measured: 1"),
        build_factor_prompt(step_id, "Name", "context", custom_rubric="measured: 1"),
    ):
        assert '"evaluability": one of "EVALUATED" | "NOT_COMPUTABLE" | "NOT_EVALUABLE"' in prompt
        assert '"evaluability_reason"' in prompt
        # A figure the engine could not measure is a gap in its sources, never
        # a finding about the company.
        assert "never makes a step NOT_COMPUTABLE" in prompt


# ---------------------------------------------------------------------------
# The router: parse the state, and never cache an answer it cannot use
# ---------------------------------------------------------------------------

def _answer(**kw):
    ans = {
        "structured_premises": [
            {"empirical_fact": f"fact {i}", "economic_mechanism": "m", "decision_implication": "d"}
            for i in range(3)],
        "evaluability": "EVALUATED",
        "evaluability_reason": "",
        "conclusion": {"summary": "s"},
    }
    ans.update(kw)
    return ans


def test_the_router_reads_the_state():
    from src.router.llm_router import _parse_conclusion
    c = _parse_conclusion(_answer(), ["P1"], ["S1"], None)
    assert c is not None and c.evaluability == "EVALUATED" and c.evaluability_reason == ""
    c = _parse_conclusion(_answer(evaluability="not_computable", evaluability_reason="no earnings"),
                          ["P1"], ["S1"], None)
    assert c is not None and c.evaluability == "NOT_COMPUTABLE" and c.evaluability_reason == "no earnings"
    c = _parse_conclusion(_answer(evaluability="NOT_EVALUABLE", evaluability_reason="no peer multiples"),
                          ["P1"], ["S1"], None)
    assert c is not None and c.evaluability_reason == "no peer multiples"


@pytest.mark.parametrize("bad", [
    {"evaluability": None},
    {"evaluability": "PARTLY"},
    {"evaluability": "NOT_EVALUABLE", "evaluability_reason": ""},
    {"evaluability": "NOT_COMPUTABLE", "evaluability_reason": "  "},
    {"conclusion": {"summary": ""}},
])
def test_an_answer_without_a_usable_state_or_conclusion_is_no_answer(bad):
    from src.router.llm_router import _parse_conclusion
    ans = _answer(**bad)
    if bad.get("evaluability") is None and "evaluability" in bad:
        ans.pop("evaluability")
    assert _parse_conclusion(ans, ["P1"], ["S1"], None) is None


def _router(monkeypatch, answers, cached=None):
    from src.router.llm_router import LLMRouter
    r = LLMRouter()
    r.check_steps = False   # one stored answer, counted calls: the check has its own tests
    store, calls = {}, []
    if cached is not None:
        store["k"] = cached
    monkeypatch.setattr(r, "is_llm_available", lambda: True)
    monkeypatch.setattr(r.step_cache, "get", lambda *a, **k: store.get("k"))
    monkeypatch.setattr(r.step_cache, "put", lambda *a, **k: store.__setitem__("k", a[-1]))

    def _call(*a, **k):
        calls.append(1)
        return answers.pop(0) if answers else None
    monkeypatch.setattr(r, "_call_cli", _call)
    return r, store, calls


def _ask(r):
    return r.evaluate_universal_dossier_factor(
        factor_id="Factor 6", factor_name="x", company_name="Co", ticker="TCK", dossier_text="dossier",
        premise_ids=["P1", "P2", "P3"], default_datasets=["S1"], as_of_date="2021-02-11")


def test_an_unusable_answer_is_not_cached_so_a_retry_asks_again(monkeypatch):
    r, store, calls = _router(monkeypatch, [_answer(evaluability="MAYBE"), _answer()])
    assert _ask(r) is None and "k" not in store, "an unusable answer must not be cached"
    res = _ask(r)
    assert res is not None and res["conclusion"].evaluability == "EVALUATED"
    assert store["k"]["evaluability"] == "EVALUATED" and len(calls) == 2


def test_a_cached_unusable_answer_is_asked_again_rather_than_replayed(monkeypatch):
    r, store, calls = _router(monkeypatch, [_answer()], cached=_answer(evaluability="MAYBE"))
    res = _ask(r)
    assert res is not None and res["conclusion"].evaluability == "EVALUATED" and len(calls) == 1


# ---------------------------------------------------------------------------
# The step: what it could not measure, and the state lifted onto it
# ---------------------------------------------------------------------------

def test_unavailable_inputs_are_the_measured_lines_the_model_saw_as_unavailable():
    got = unavailable_inputs(
        ["PE_MULTIPLE (Trailing P/E): UNAVAILABLE",
         "EPS_GROWTH_CAGR_3Y: 12.0%",
         "BUSINESS_INVENTORY_YOY: DATA_UNAVAILABLE | CONSUMER_SENTIMENT: 64.2"],
        custom_rubric="Measured cycle phase: EXPANSION\nFED_FUNDS: UNAVAILABLE (no print)")
    assert got == ["PE_MULTIPLE (Trailing P/E): UNAVAILABLE", "BUSINESS_INVENTORY_YOY: DATA_UNAVAILABLE",
                   "FED_FUNDS: UNAVAILABLE (no print)"]
    assert unavailable_inputs([], None) == []


class _Router:
    def __init__(self, evaluability="EVALUATED", reason=""):
        self.evaluability, self.reason = evaluability, reason

    def is_llm_available(self):
        return True

    def evaluate_factor_structured(self, **kw):
        return {
            "structured_premises": [StructuredPremise(premise_id=f"P{i}", premise_category="GENERAL",
                                                      empirical_fact="f", economic_mechanism="m",
                                                      decision_implication="d") for i in range(3)],
            "conclusion": StepConclusion(evaluability=self.evaluability, evaluability_reason=self.reason,
                                         summary="s"),
        }


def _synth(router, facts=("PE: UNAVAILABLE", "GROWTH: 5%")):
    from src.workflows._step_kit import synthesize_step
    return synthesize_step(factor_id="Factor 14", factor_name="PEG", data_context="ctx", premise_ids=["P1"],
                           default_datasets=["S1"], raw_metric_facts=list(facts), router=router)


def test_synthesis_records_the_gaps_and_the_state_on_the_conclusion():
    _, c = _synth(_Router())
    assert c.evaluability == "EVALUATED" and c.unavailable_inputs == ["PE: UNAVAILABLE"]
    _, c = _synth(_Router("NOT_COMPUTABLE", reason="no positive earnings"))
    assert c.evaluability == "NOT_COMPUTABLE" and c.evaluability_reason == "no positive earnings"
    _, c = _synth(_Router("NOT_EVALUABLE", reason="no P/E in any source"))
    assert c.evaluability == "NOT_EVALUABLE"
    with pytest.raises(QualitativeLayerFailed):
        _synth(_Router("NOT_EVALUABLE", reason=""))


def test_the_state_is_lifted_onto_the_step():
    f = _step("Factor 11", "NOT_EVALUABLE", reason="no peer multiples", gaps=["PEER_MEDIAN: UNAVAILABLE"])
    assert f.evaluability == "NOT_EVALUABLE"
    assert f.evaluability_reason == "no peer multiples" and f.unavailable_inputs == ["PEER_MEDIAN: UNAVAILABLE"]
    assert outcome_label(f) == "NOT EVALUABLE"
    assert outcome_label(_step("Factor 14", "NOT_COMPUTABLE", reason="r")) == "NOT COMPUTABLE"
    assert outcome_label(_step("Factor 1", "INCOMPLETE", reason="layer failed")) == "INCOMPLETE"
    assert outcome_label(_step("Factor 1", "EVALUATED")) == "EVALUATED"
    assert outcome_label(_step("Factor 1")) == "NOT RECORDED"


# ---------------------------------------------------------------------------
# One step-level retry, then INCOMPLETE -- never a crash, never a word
# ---------------------------------------------------------------------------

def test_a_step_that_fails_once_is_retried():
    from src.workflows._step_kit import attempt_step
    tries = []

    def evaluate():
        tries.append(1)
        if len(tries) == 1:
            raise QualitativeLayerFailed("transient")
        return _step("Factor 3", "EVALUATED")
    f = attempt_step("Factor 3", "Money Flows", "PART_1_MACRO", evaluate)
    assert len(tries) == 2 and f.evaluability == "EVALUATED"


def test_a_step_that_fails_twice_is_incomplete_not_raised():
    from src.workflows._step_kit import attempt_step
    tries = []

    def evaluate():
        tries.append(1)
        raise QualitativeLayerFailed(f"attempt {len(tries)} failed")
    f = attempt_step("Point 26", "Consensus Skew", "PART_3_VERIFICATION", evaluate, as_of_date="2021-02-11")
    assert len(tries) == 2
    assert f.evaluability == "INCOMPLETE"
    assert "attempt 2 failed" in f.evaluability_reason and f.conclusion is None
    assert f.factor_category == "PART_3_VERIFICATION" and f.data_date.iso_timestamp.startswith("2021-02-11")
    assert f.structured_premises == [] and f.calculated_metrics == []


def test_the_outage_breaker_stops_asking_after_three_steps_in_a_row_fail():
    """Operations, not method (user-approved 2026-09-28): an outage must not
    cost 30 steps x 2 attempts x up to ~6 minutes of rate-limit backoff."""
    from src.workflows._step_kit import OUTAGE_STEP_LIMIT, StepOutageBreaker, attempt_step
    assert OUTAGE_STEP_LIMIT == 3
    breaker, asked = StepOutageBreaker(), []

    def dead(sid):
        def evaluate():
            asked.append(sid)
            raise QualitativeLayerFailed("rate limited")
        return evaluate
    out = [attempt_step(f"Factor {n}", "n", "PART_1_MACRO", dead(f"Factor {n}"), breaker=breaker)
           for n in range(1, 6)]
    assert asked == ["Factor 1", "Factor 1", "Factor 2", "Factor 2", "Factor 3", "Factor 3"]
    assert all(f.evaluability == "INCOMPLETE" for f in out)
    assert out[3].evaluability_reason.startswith("not attempted: the qualitative layer failed on the 3 steps "
                                                 "before it (Factor 1, Factor 2, Factor 3)")


def test_an_authored_step_resets_the_outage_count():
    from src.workflows._step_kit import StepOutageBreaker, attempt_step
    breaker = StepOutageBreaker()

    def dead():
        raise QualitativeLayerFailed("x")
    attempt_step("Factor 1", "n", "PART_1_MACRO", dead, breaker=breaker)
    attempt_step("Factor 2", "n", "PART_1_MACRO", dead, breaker=breaker)
    attempt_step("Factor 3", "n", "PART_1_MACRO", lambda: _step("Factor 3", "EVALUATED"), breaker=breaker)
    attempt_step("Factor 4", "n", "PART_1_MACRO", dead, breaker=breaker)
    attempt_step("Factor 5", "n", "PART_1_MACRO", dead, breaker=breaker)
    assert not breaker.tripped and breaker.failed_in_a_row == ["Factor 4", "Factor 5"]


def test_a_programming_error_is_not_swallowed_as_incomplete():
    from src.workflows._step_kit import attempt_step

    def evaluate():
        raise ValueError("no analysis date")
    with pytest.raises(ValueError):
        attempt_step("Factor 18", "Hedging", "PART_2_MICRO", evaluate)


# ---------------------------------------------------------------------------
# The run: any INCOMPLETE step makes it INCOMPLETE
# ---------------------------------------------------------------------------

def _all_steps(**override):
    return [override[sid] if sid in override else _step(sid, "EVALUATED") for sid in STEPS]


def test_an_incomplete_step_makes_the_run_incomplete_and_names_it():
    from src.workflows.run_status import conclude_run
    steps = _all_steps(**{"Factor 7": _step("Factor 7", "INCOMPLETE", reason="layer failed twice")})
    res = conclude_run(steps)
    assert res.run_status == "INCOMPLETE"
    assert any("Factor 7" in x and "layer failed twice" in x for x in res.incomplete_reasons)


def test_a_run_whose_steps_all_finished_is_complete():
    from src.workflows.run_status import conclude_run
    steps = _all_steps(**{
        "Factor 11": _step("Factor 11", "NOT_EVALUABLE", reason="no peer multiples in any source"),
        "Factor 14": _step("Factor 14", "NOT_COMPUTABLE", reason="no positive earnings"),
    })
    res = conclude_run(steps)
    assert res.run_status == "COMPLETE" and res.incomplete_reasons == []


# ---------------------------------------------------------------------------
# The coverage report
# ---------------------------------------------------------------------------

def _report(steps, **kw):
    base = dict(ticker="TCK", analysis_date="2021-02-11", run_status="COMPLETE",
                macro_factors=[s for s in steps if s.factor_id.startswith("Factor") and int(s.factor_id.split()[1]) <= 10],
                micro_factors=[s for s in steps if s.factor_id.startswith("Factor") and int(s.factor_id.split()[1]) > 10],
                verification_points=[s for s in steps if s.factor_id.startswith("Point")])
    base.update(kw)
    return Homm30FactorReport(**base)


def test_the_run_status_is_stated_never_assumed():
    with pytest.raises(Exception):
        Homm30FactorReport(ticker="T", analysis_date="2021-02-11", macro_factors=[], micro_factors=[],
                           verification_points=[])


def test_coverage_counts_every_state_and_lists_every_gap():
    steps = _all_steps(**{
        "Factor 2": _step("Factor 2", "EVALUATED", gaps=["WB_POPULATION: UNAVAILABLE"]),
        "Factor 11": _step("Factor 11", "NOT_EVALUABLE", reason="no peer multiples", gaps=["PEER: UNAVAILABLE"]),
        "Factor 14": _step("Factor 14", "NOT_COMPUTABLE", reason="no positive earnings"),
        "Point 26": _step("Point 26", "INCOMPLETE", reason="layer failed twice"),
    })
    cov = _report(steps, run_status="INCOMPLETE").coverage
    assert (cov.evaluated, cov.not_computable, cov.not_evaluable, cov.incomplete, cov.unrecorded) == (27, 1, 1, 1, 0)
    by_id = {g.step_id: g for g in cov.gaps}
    assert set(by_id) == {"Factor 2", "Factor 11", "Factor 14", "Point 26"}
    assert by_id["Factor 2"].evaluability == "EVALUATED" and by_id["Factor 2"].unavailable_inputs == ["WB_POPULATION: UNAVAILABLE"]
    assert by_id["Factor 11"].reason == "no peer multiples"
    assert by_id["Point 26"].evaluability == "INCOMPLETE"
    dumped = _report(steps, run_status="INCOMPLETE").model_dump()
    assert dumped["coverage"]["not_evaluable"] == 1, "the JSON export carries the coverage report"


def test_a_step_with_no_recorded_state_is_counted_as_unrecorded_not_as_evaluated():
    steps = _all_steps(**{"Factor 5": FactorEvaluationObject(
        factor_id="Factor 5", factor_name="n", analytical_reasoning=StrictThoughtsObject(structured_premises=[]))})
    cov = _report(steps).coverage
    assert cov.evaluated == 29 and cov.unrecorded == 1


# ---------------------------------------------------------------------------
# Every export names an incomplete run and each step's state
# ---------------------------------------------------------------------------

def _mixed_incomplete_report():
    steps = _all_steps(**{
        "Factor 11": _step("Factor 11", "NOT_EVALUABLE", reason="no peer multiples in any source",
                           gaps=["PEER_MEDIAN_EV_EBITDA: UNAVAILABLE"]),
        "Factor 14": _step("Factor 14", "NOT_COMPUTABLE", reason="no positive earnings"),
        "Point 26": _step("Point 26", "INCOMPLETE", reason="the qualitative layer could not author this step"),
    })
    return _report(steps, run_status="INCOMPLETE",
                   incomplete_reasons=["Point 26 name Point 26: the qualitative layer could not author this step"])


def test_the_pdf_source_names_the_incomplete_run_and_every_state(tmp_path):
    from src.exporters.pdf_exporter import LaTeXPDFExporter
    tex = LaTeXPDFExporter(pdflatex_cmd="pdflatex").generate_latex_source(_mixed_incomplete_report())
    assert "This run is incomplete." in tex and "OVERALL VERDICT" not in tex.upper()
    assert "Not evaluable -- a gap in this engine" in tex and "no peer multiples in any source" in tex
    assert "Not computable -- a finding about the company" in tex
    assert "Incomplete -- not authored" in tex
    assert "Coverage: What This Run Could and Could Not Measure" in tex
    assert "PEER\\_MEDIAN\\_EV\\_EBITDA: UNAVAILABLE" in tex


def test_the_workbook_names_the_incomplete_run_and_lists_the_gaps(tmp_path):
    import openpyxl
    from src.exporters.excel_exporter import ExcelReportExporter
    path = ExcelReportExporter(output_dir=str(tmp_path)).export_report(_mixed_incomplete_report(), filename="r.xlsx")
    wb = openpyxl.load_workbook(path)
    summary = wb["Executive Summary"]
    assert summary["A7"].value == "Run Status:" and summary["B7"].value.startswith("INCOMPLETE: Point 26")
    micro = {r[0].value: r[2].value for r in wb["Micro (11-20)"].iter_rows(min_row=2)}
    assert micro["Factor 11"] == "NOT EVALUABLE" and micro["Factor 14"] == "NOT COMPUTABLE"
    assert micro["Factor 12"] == "EVALUATED"
    rows = {r[0].value: (r[2].value, r[3].value) for r in wb["Coverage"].iter_rows(min_row=4)}
    assert rows["Factor 11"] == ("NOT EVALUABLE", "no peer multiples in any source")
    assert rows["Point 26"][0] == "INCOMPLETE"
