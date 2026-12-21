"""The company masked in what the model is shown (src/router/masking.py, 2026-10-07).

Until 2026-10-07 an anonymised run masked Step 1, discovery and the overall
verdict's header, and none of the thirty steps; where a step was masked at all
it was the exact full name only. These tests drive the real router with a
scripted CLI, as the check's own tests do.
"""
import re
from pathlib import Path

import pytest

from src.dal.models import FinancialStatementData, TickerMarketData
from src.router.forensic_auditor import ForensicAuditorAgent
from src.router.llm_router import LLMRouter
from src.router.masking import MASK_NAME, MASK_TICKER, Mask

LMT = Mask("Lockheed Martin Corporation", "LMT")
FILING = ("Lockheed Martin Corporation is a global security and aerospace company. We were formed in 1995 by "
          "combining the businesses of Lockheed Corporation and Martin Marietta Corporation. LOCKHEED MARTIN's "
          "backlog was USD 147.1bn. Our website is www.lockheedmartin.com. Lockheed's F-35 program grew. "
          "Shares trade as LMT (LMT:XNYS).")


def _named(text: str) -> list:
    return re.findall(r"(?i)lockheed|\bLMT\b", text)


# ---------------------------------------------------------------------------
# The mask itself
# ---------------------------------------------------------------------------
def test_every_name_the_company_goes_by_is_masked_and_nothing_else():
    masked = LMT.apply(FILING)
    assert _named(masked) == []
    assert "Martin Marietta Corporation" in masked, "another company's name is not this one's"
    assert "F-35" in masked, "a product is not a name; masking cannot hide it (see the module docstring)"
    assert masked.count(MASK_TICKER) == 2 and "www.Target Enterprise.com" in masked


def test_words_that_only_look_like_the_company_are_left_alone():
    target = Mask("Target Corporation", "TGT")
    assert target.apply("Our target price; Target stores; TGT.") == f"Our target price; {MASK_NAME} stores; {MASK_TICKER}."
    allstate = Mask("Allstate Corp", "ALL")
    assert allstate.apply("ALL of us, all risks, ALL:XNYS") == f"ALL of us, all risks, {MASK_TICKER}"
    toyota = Mask("Toyota Motor Corporation", "7203.T")
    assert toyota.apply("7203 units; 7203.T") == f"7203 units; {MASK_TICKER}"


def test_both_spellings_and_the_names_of_its_day_are_masked():
    stroeer = Mask("Ströer SE & Co. KGaA", "SAX.DE")
    assert stroeer.apply("Ströer, Stroeer, Stroer, STRÖER, ir.stroeer.com, SAX:XETR").count(MASK_NAME) == 5
    verve = Mask("Verve Group SE", "M8G:XETR", former_names=["Media and Games Invest SE"])
    assert verve.apply("Media and Games Invest SE (MGI) grew; MGI's games") == \
        f"{MASK_NAME} ({MASK_NAME}) grew; {MASK_NAME}'s games"


def test_what_the_model_wrote_gets_the_names_back_and_quotes_lead_to_the_filing():
    masked = LMT.apply(FILING)
    assert LMT.restore(f"{MASK_NAME}'s backlog ({MASK_TICKER})") == "Lockheed Martin's backlog (LMT)"
    quote = "Target Enterprise is a global security and aerospace company. ... Target Enterprise's backlog was"
    assert all(span.strip() in masked for span in quote.split("..."))
    assert LMT.restore_quote(quote, FILING) == ("Lockheed Martin Corporation is a global security and aerospace "
                                                "company. ... LOCKHEED MARTIN's backlog was")
    assert LMT.restore_quote("Target Enterprise wrote this nowhere", FILING) == "Lockheed Martin wrote this nowhere"


# ---------------------------------------------------------------------------
# The router: the step and its check read the masked inputs, the report the named
# ---------------------------------------------------------------------------
def _premise(fact, quote=""):
    return {"empirical_fact": fact, "economic_mechanism": "m", "decision_implication": "d", "source_quote": quote}


STEP = {
    "structured_premises": [
        _premise("Target Enterprise's backlog of USD 147.1bn covers two years of sales.",
                 "Target Enterprise is a global security and aerospace company."),
        _premise("TARGET_EQUITY trades on one exchange.", "Shares trade as TARGET_EQUITY (TARGET_EQUITY)."),
        # A model that recognises the company writes its ticker itself.
        _premise("LMT's F-35 program grew."),
    ],
    "evaluability": "EVALUATED", "evaluability_reason": "",
    "conclusion": {"summary": "Target Enterprise compounds."},
}
FINDING = {"question": "CONTRADICTION", "where": "P1", "answer_says": "covers two years of sales",
           "inputs_say": "Target Enterprise's backlog was USD 147.1bn", "problem": "Target Enterprise gives no sales."}
SELF_NAMED = {"question": "CONTRADICTION", "where": "P3", "answer_says": "TARGET_EQUITY's F-35 program grew",
              "inputs_say": "Target Enterprise's F-35 program grew", "problem": "Says nothing the inputs do not."}


def _router(monkeypatch, tmp_path, script):
    r = LLMRouter()
    r.check_steps = True
    monkeypatch.setattr(r, "is_llm_available", lambda: True)
    monkeypatch.setattr(r.step_cache, "dir", tmp_path)
    prompts = []

    def _call(prompt, *a, **k):
        kind = ("regrade" if "A FIRST GRADE OF THIS STEP, AND WHAT A CHECK OF IT FOUND" in prompt
                else "grade" if prompt.startswith("You are grading one step")
                else "grade_check" if prompt.startswith("You are checking how one step")
                else "redo" if "WHAT AN INDEPENDENT CHECK FOUND IN IT" in prompt
                else "check" if prompt.startswith("You are checking one step") else "step")
        prompts.append(prompt)
        return script[kind].pop(0) if script.get(kind) else None
    monkeypatch.setattr(r, "_call_cli", _call)
    return r, prompts


def test_a_masked_step_and_its_check_never_read_the_name_and_its_answer_comes_back_named(monkeypatch, tmp_path):
    r, prompts = _router(monkeypatch, tmp_path, {
        "step": [dict(STEP)], "check": [{"findings": [FINDING, SELF_NAMED]}, {"findings": []}],
        "redo": [dict(STEP)]})
    res = r.evaluate_universal_dossier_factor(
        factor_id="Factor 13", factor_name="Moat", company_name="Lockheed Martin Corporation", ticker="LMT",
        dossier_text=FILING, premise_ids=["P1", "P2", "P3"], default_datasets=["S1"],
        custom_rubric="- TARGET_TICKER: LMT\n- Lockheed's operating margin: 13.2%", anonymize=True,
        as_of_date="2021-02-11")
    assert len(prompts) == 4 and all(_named(p) == [] for p in prompts), \
        "step, check, redo and recheck are masked -- the answer too, where the model wrote the ticker itself"
    p1, p2, _ = res["structured_premises"]
    assert p1.empirical_fact.startswith("Lockheed Martin's backlog")
    assert p1.source_quote == "Lockheed Martin Corporation is a global security and aerospace company.", \
        "verified against what the step read, then mapped back to the filing's own words"
    assert p2.source_quote == "Shares trade as LMT (LMT:XNYS)."
    conclusion = res["conclusion"]
    assert conclusion.summary == "Lockheed Martin compounds." and conclusion.check.status == "RESOLVED"
    found, self_named = conclusion.check.first_findings
    assert found.inputs_say == "LOCKHEED MARTIN's backlog was USD 147.1bn" and "Lockheed Martin gives" in found.problem
    assert self_named.answer_says == "LMT's F-35 program grew", "the answer's own words, as the report shows them"


def test_an_unmasked_step_reads_the_name_as_before(monkeypatch, tmp_path):
    r, prompts = _router(monkeypatch, tmp_path, {"step": [dict(STEP)], "check": [{"findings": []}]})
    r.evaluate_universal_dossier_factor(
        factor_id="Factor 13", factor_name="Moat", company_name="Lockheed Martin Corporation", ticker="LMT",
        dossier_text=FILING, premise_ids=["P1", "P2", "P3"], default_datasets=["S1"], as_of_date="2021-02-11")
    assert "Lockheed Martin Corporation (LMT)" in prompts[0]


def test_every_one_of_the_thirty_steps_is_masked_through_the_dossier(monkeypatch):
    """All thirty author through synthesize_step with the run's dossier, and
    synthesize_step takes the flag from the dossier."""
    root = Path(__file__).resolve().parent.parent / "src" / "workflows"
    steps = sorted(root.glob("macro/step_*.py")) + sorted(root.glob("micro/step_*.py")) \
        + sorted(root.glob("verification/step_*.py"))
    assert len(steps) == 30
    for f in steps:
        src = f.read_text()
        assert re.search(r"synthesize_(step|verdict)\(", src) and "dossier=dossier" in src, f.name

    from src.workflows import _step_kit
    seen = {}

    class _Router:
        def is_llm_available(self):
            return True

        def evaluate_factor_unconstrained(self, **kw):
            seen.update(kw)
            return None

    class _Dossier:
        company_name, ticker, analysis_date = "Lockheed Martin Corporation", "LMT", "2021-02-11"
        anonymize, former_names = True, ["Lockheed Corporation"]

        def format_dossier_text(self, top_down=False, valuation=True, thesis=True, filing=True):
            return FILING

    with pytest.raises(Exception):
        _step_kit.synthesize_step("Factor 13", "Moat", "", ["P1"], ["S1"], [], router=_Router(), dossier=_Dossier())
    assert seen["anonymize"] is True and seen["former_names"] == ("Lockheed Corporation",)


def test_the_profile_and_the_forensic_audit_are_masked_too(monkeypatch, tmp_path):
    r, prompts = _router(monkeypatch, tmp_path, {})
    monkeypatch.setattr(r, "_call_cli", lambda prompt, *a, **k: prompts.append(prompt) or {
        "business_description": "Target Enterprise builds aircraft.", "customer_breakdown": "",
        "geographic_breakdown": "", "source_quotes": ["Target Enterprise is a global security and aerospace company."]})
    prof = r.author_company_profile("Lockheed Martin Corporation", "LMT", FILING, "Revenue: 65398000000",
                                    as_of_date="2021-02-11", anonymize=True)
    assert _named(prompts[-1]) == [] and prof is not None
    assert prof["business_description"] == "Lockheed Martin builds aircraft."
    assert prof["source_quotes"] == ["Lockheed Martin Corporation is a global security and aerospace company."]

    answers = [{"non_gaap_manipulation_detected": False,
                "accounting_red_flags": ["TARGET_EQUITY's pension"], "audit_reasoning": []}]
    monkeypatch.setattr(r, "_call_cli", lambda prompt, *a, **k: prompts.append(prompt) or (
        answers.pop(0) if answers else None))
    market = TickerMarketData(ticker="LMT", company_name="Lockheed Martin Corporation")
    agent = ForensicAuditorAgent(r)
    first = agent.audit_company("LMT", market, FinancialStatementData(), sec_text=FILING,
                                as_of_date="2021-02-11", anonymize=True)
    assert _named(prompts[-1]) == [] and first["accounting_red_flags"] == ["LMT's pension"]
    again = agent.audit_company("LMT", market, FinancialStatementData(), sec_text=FILING,
                                as_of_date="2021-02-11", anonymize=True)
    assert again["accounting_red_flags"] == ["LMT's pension"], "the second run reads the cache, not a new answer"
