"""The independent check of a factor's analysis (2026-10-06).

On the 2026-10-06 Lockheed run most of the factors that diverged from Homm
traced to an input read wrongly: guidance for the business-segment margin
(about 11.0%) set against the consolidated margin (13.2%) and read as a
2.2-point fall. These tests drive the real router with a scripted CLI -- the
check is part of LLMRouter, and a test double that skipped it would prove
nothing about it (memory: the test double outranked the real router once).

The check asks two questions, FIGURES and CONTRADICTION. A third, RULE, checked
a graded run's grade against Homm's grading until the grading was removed
(2026-10-15).
"""
import re

from src.router import step_check
from src.router.llm_router import LLMRouter
from src.schemas.core import StepConclusion, StrictThoughtsObject
from src.schemas.factor import FactorEvaluationObject, check_note
from src.schemas.report import run_coverage

DOSSIER = ("Profitability (consolidated, GAAP): Operating Margin: 13.2%. "
           "Item 7: We expect a business segment operating margin of about 11.0% in 2021. "
           "Order backlog: USD 147.1bn (remaining performance obligations at 2020-12-31).")
MEASURED = "OPERATING_MARGIN (consolidated, GAAP): 13.2%"


def _premise(fact):
    return {"empirical_fact": fact, "economic_mechanism": "pricing follows cost", "decision_implication": "hold size",
            "source_quote": ""}


FIRST = {
    "structured_premises": [
        _premise("A backlog of USD 147.1bn covers more than two years of sales."),
        _premise("Operating margin fell from 13.2% to 11.0%, a 2.2-point squeeze."),
        _premise("Cost-plus contracts pass most input costs through."),
    ],
    "evaluability": "EVALUATED", "evaluability_reason": "",
    "data_wanted": [{"data": "2020 business-segment operating margin",
                     "question": "Ist das Unternehmen vom Margin Squeeze betroffen?", "status": "MISSING"}],
    "conclusion": {"summary": "Margins are being squeezed."},
}
FINDING = {"question": "FIGURES", "where": "P2", "answer_says": "fell from 13.2% to 11.0%",
           "inputs_say": "business segment operating margin of about 11.0% in 2021",
           "problem": "Sets 2021 guidance for the business-segment margin against the 2020 consolidated margin."}
CORRECTED = {
    **FIRST,
    "structured_premises": [
        FIRST["structured_premises"][0],
        _premise("Guidance puts the 2021 business segment operating margin at about 11.0%; the dossier gives "
                 "no 2020 segment margin, so no fall can be measured."),
        FIRST["structured_premises"][2],
    ],
    "conclusion": {"summary": "No squeeze can be measured on a like-for-like basis."},
    "check_responses": [{"finding": 1, "corrected": True, "note": "dropped the cross-basis comparison"}],
}
DEFENDED = {**FIRST, "check_responses": [{"finding": 1, "corrected": False,
                                          "note": "both figures are operating margins"}]}


def _kind(prompt: str) -> str:
    if "WHAT AN INDEPENDENT CHECK FOUND IN IT" in prompt:
        return "redo"
    return "check" if prompt.startswith("You are checking one step") else "step"


def _router(monkeypatch, tmp_path, script):
    r = LLMRouter()
    r.check_steps = True
    monkeypatch.setattr(r, "is_llm_available", lambda: True)
    monkeypatch.setattr(r.step_cache, "dir", tmp_path)
    monkeypatch.setattr(r.step_cache, "enabled", True)
    calls = []

    def _call(prompt, *a, **k):
        kind = _kind(prompt)
        calls.append((kind, prompt, k))
        return script[kind].pop(0) if script.get(kind) else None
    monkeypatch.setattr(r, "_call_cli", _call)
    return r, calls


def _ask(r, factor_id="Factor 20"):
    return r.evaluate_universal_dossier_factor(
        factor_id=factor_id, factor_name="Margin squeeze", company_name="Co", ticker="TCK", dossier_text=DOSSIER,
        premise_ids=["P58", "P59", "P60"], default_datasets=["S1"], custom_rubric=MEASURED,
        as_of_date="2021-02-11")


# ---------------------------------------------------------------------------
# The engine's own part
# ---------------------------------------------------------------------------
def test_a_figure_is_found_to_its_rounding_and_in_other_units():
    inputs = ("Operating margin: 13.22%. Backlog: 147,100,000,000. Margin as a fraction: 0.109. "
              "Revenue USD 65,398M. Factor 13 reads 2020-12-31.")
    claims = [("P1", "Margin of 13.2% and a backlog of USD 147.1bn; segment margin 10.9%, 2.3 points lower, "
                     "on revenue of USD 65.4bn; margin fell 17.5% over five years since 2016 -- three premises, "
                     "Factor 13, 2020-12-31.")]
    assert step_check.unmatched_figures(claims, inputs) == ["P1: 2.3", "P1: 17.5%"]


def test_a_figure_a_comma_decimal_text_writes_is_found():
    """A German annual report writes "18,5 Prozent" and "1.234,5 Mio. EUR";
    the answer, in English, writes 18.5% and EUR 1,234.5m (2026-11-14: the
    check read "18,5" as 18 and listed the answer's correct figures as found
    in no input). "2,500" stays English thousands."""
    inputs = ("Der Umsatz stieg um 18,5 Prozent auf 1.234,5 Mio. EUR; 2.345 Mitarbeiter. "
              "Plakatflächen: 2,500 in total.")
    claims = [("P1", "Revenue rose 18.5% to EUR 1,234.5m, or EUR 1.2345bn, with 2,345 employees and 2,500 "
                     "billboards."),
              ("P2", "A margin of 2.5% is not in the inputs.")]
    assert step_check.unmatched_figures(claims, inputs) == ["P2: 2.5%"]


def test_a_quote_ending_inside_its_marks_counts_without_the_closing_period():
    """A quote of a sentence's first half, closed with a period inside the
    marks, is the document's words; so is one opened or closed with an
    ellipsis (2026-11-14: a 40-F sentence was marked unsourced)."""
    text = "Today s uranium prices are not high enough to incent new mine production and not high enough to keep"
    assert step_check.occurs("not high enough to incent new mine production.", text)
    assert step_check.occurs("... not high enough to incent new mine production ...", text)
    assert step_check.unmatched_quotes(
        [("P4", 'The company says it is "not high enough to incent new mine production."')], text) == []
    assert not step_check.occurs("not high enough to incent new mine development.", text)


def test_a_quote_counts_across_a_word_the_text_extraction_split():
    """A PDF's text can read "ei nen" where the page says "einen"; a quote
    that writes the word whole has the same characters in the same order."""
    assert step_check.occurs("einen Margin Squeeze", "kein Unternehmen am Markt ei nen Margin Squeeze ausloesen")
    assert not step_check.occurs("einen Margin Druck", "kein Unternehmen am Markt ei nen Margin Squeeze")


def test_a_finding_stands_only_when_its_quotes_occur():
    answer = "P2\n  Fact: Operating margin fell from 13.2% to 11.0%, a 2.2-point squeeze.\nState: EVALUATED"
    inputs = "Operating Margin: 13.2%. We expect a business segment operating margin of about 11.0% in 2021."

    def one(**over):
        parsed = step_check.parse_findings({"findings": [{**FINDING, **over}]}, answer, inputs, 3)
        assert parsed is not None
        return parsed[0]

    assert one() and one()[0].where == "P2"
    assert one(answer_says="fell from 14.0% to 11.0%") == [], "the answer never said it"
    assert one(inputs_say="a segment margin of 12%") == [], "the inputs never said it"
    assert one(inputs_say="", answer_says="13.2%") == [], "13.2% is in the inputs, so it is not missing"
    assert one(inputs_say="", answer_says="2.2-point squeeze")[0].question == "FIGURES"
    assert one(question="CONTRADICTION", inputs_say="") == [], "only a figure may be missing from the inputs"
    assert one(where="P7") == [] and one(question="TONE") == []
    assert one(question="RULE", inputs_say="We expect a business segment") == [], \
        "RULE went with the grading: there is no grade to test against a rule"
    assert step_check.parse_findings({"answer": "ok"}, answer, inputs, 3) is None, "not a check at all"


# ---------------------------------------------------------------------------
# The router: check, ask again, check again
# ---------------------------------------------------------------------------
def test_a_misread_input_is_corrected_on_a_second_answer_and_checked_again(monkeypatch, tmp_path):
    r, calls = _router(monkeypatch, tmp_path, {
        "step": [dict(FIRST)], "check": [{"findings": [FINDING]}, {"findings": []}], "redo": [dict(CORRECTED)]})
    res = _ask(r)
    assert [c[0] for c in calls] == ["step", "check", "redo", "check"]
    check = res["conclusion"].check
    assert check.status == "RESOLVED" and "rating" not in res
    assert "no fall can be measured" in res["structured_premises"][1].empirical_fact
    assert res["conclusion"].summary == "No squeeze can be measured on a like-for-like basis."
    assert check.first_findings[0].step_response == "corrected: dropped the cross-basis comparison"

    first_check = calls[1][1]
    assert first_check.index("=== THE DOSSIER ===") < first_check.index("=== THE STEP'S ANSWER ===")
    assert "Operating margin fell from 13.2% to 11.0%" in first_check and "- P2: 2.2" in first_check
    assert not re.search(r"lockheed|cameco|oatly|str(ö|oe)er|alphatec|blockescence|\b(LMT|CCJ|OTLY|SAX|ATEC|M8G)\b",
                         first_check, re.IGNORECASE)
    assert all(not c[2].get("resume_session_id") for c in calls if c[0] != "step"), \
        "the check and the redo never continue a session the step wrote in"
    assert "RULE --" not in first_check, "an analysis carries no grade, so the check asks nothing about one"
    redo = calls[2][1]
    assert redo.startswith(calls[0][1]) and FINDING["problem"] in redo and "a 2.2-point squeeze" in redo

    # A rerun replays the step, the check, the redo and the recheck from disk.
    again, more = _router(monkeypatch, tmp_path, {})
    assert _ask(again)["conclusion"].check == check and more == []


def test_a_finding_the_step_disputes_is_flagged_in_the_report(monkeypatch, tmp_path):
    from src.pipeline import _conclusion_lines
    r, calls = _router(monkeypatch, tmp_path, {
        "step": [dict(FIRST)], "check": [{"findings": [FINDING]}, {"findings": [FINDING]}], "redo": [DEFENDED]})
    res = _ask(r)
    check = res["conclusion"].check
    assert check.status == "FLAGGED" and check.findings[0].where == "P2"
    assert "a 2.2-point squeeze" in res["structured_premises"][1].empirical_fact, "the first answer is kept"
    assert check.first_findings[0].step_response.startswith("not corrected: both figures")

    f = FactorEvaluationObject(factor_id="Factor 20", factor_name="Margin squeeze", conclusion=res["conclusion"],
                               analytical_reasoning=StrictThoughtsObject(structured_premises=["p"]),
                               structured_premises=res["structured_premises"])
    lines = "\n".join(_conclusion_lines(f))
    # The finding names the premise as the report prints it: premises are numbered by
    # their place in the answer, as the check counts them (2026-11-14; the step's
    # fixed IDs took the first three, and a fourth and fifth repeated P4 and P5).
    assert "Independent check of the analysis -- FLAGGED" in lines and "[P2, FIGURES]" in lines
    assert "premise 2 of the first answer" in lines and "the step: not corrected" in lines
    assert FINDING["problem"] in lines
    assert check_note(f).startswith("Independent check FLAGGED")
    cov = run_coverage([f])
    assert cov.checks == {"FLAGGED": 1} and cov.flagged_steps == ["Factor 20"]


def test_a_second_answer_that_does_not_parse_is_asked_for_once_more(monkeypatch, tmp_path):
    """On the 2026-10-06 Lockheed run one unusable second answer left Factor 2
    FLAGGED on the answer its check had found wrong. The second answer is now
    asked for twice before the first is kept."""
    unusable = {"structured_premises": [], "evaluability": "EVALUATED"}
    r, calls = _router(monkeypatch, tmp_path, {
        "step": [dict(FIRST)], "check": [{"findings": [FINDING]}, {"findings": []}],
        "redo": [unusable, dict(CORRECTED)]})
    res = _ask(r)
    assert [c[0] for c in calls] == ["step", "check", "redo", "redo", "check"]
    assert res["conclusion"].check.status == "RESOLVED"
    assert "no fall can be measured" in res["structured_premises"][1].empirical_fact

    r, calls = _router(monkeypatch, tmp_path / "twice", {
        "step": [dict(FIRST)], "check": [{"findings": [FINDING]}], "redo": [unusable, None]})
    res = _ask(r)
    assert [c[0] for c in calls] == ["step", "check", "redo", "redo"]
    assert res["conclusion"].check.status == "FLAGGED"
    assert "a 2.2-point squeeze" in res["structured_premises"][1].empirical_fact, "the first answer is kept"


def test_an_answer_the_check_passes_is_kept_as_it_is(monkeypatch, tmp_path):
    r, calls = _router(monkeypatch, tmp_path, {"step": [dict(FIRST)], "check": [{"findings": []}]})
    res = _ask(r)
    assert [c[0] for c in calls] == ["step", "check"] and "rating" not in res
    assert res["conclusion"].check.status == "PASSED" and res["conclusion"].check.unmatched_figures == ["P2: 2.2"]


def test_a_finding_whose_quotes_are_invented_changes_nothing(monkeypatch, tmp_path):
    invented = {**FINDING, "inputs_say": "segment margin was 12.4% in 2020"}
    r, calls = _router(monkeypatch, tmp_path, {"step": [dict(FIRST)], "check": [{"findings": [invented]}]})
    check = _ask(r)["conclusion"].check
    assert check.status == "PASSED" and check.discarded_findings == 1
    assert [c[0] for c in calls] == ["step", "check"]


def test_a_check_that_cannot_be_had_leaves_the_answer_standing_and_says_so(monkeypatch, tmp_path):
    r, calls = _router(monkeypatch, tmp_path, {"step": [dict(FIRST)], "check": [None]})
    res = _ask(r)
    assert res["conclusion"].summary == "Margins are being squeezed." and res["conclusion"].check.status == "NOT_CHECKED"
    assert not list(tmp_path.glob("*check*.json")), "a failed check is not cached"


def test_only_factors_1_to_20_are_checked_and_the_switch_turns_it_off(monkeypatch, tmp_path):
    point = {**FIRST, "conclusion": {"summary": "s"}}
    r, calls = _router(monkeypatch, tmp_path, {"step": [point]})
    assert _ask(r, "Point 22")["conclusion"].check is None and len(calls) == 1
    r, calls = _router(monkeypatch, tmp_path / "off", {"step": [dict(FIRST)]})
    r.check_steps = False
    assert _ask(r)["conclusion"].check is None and len(calls) == 1
    monkeypatch.setenv("HOMM_STEP_CHECK", "0")
    assert step_check.checks_enabled() is False
    monkeypatch.setenv("HOMM_STEP_CHECK", "1")
    assert step_check.checks_enabled() is True


# ---------------------------------------------------------------------------
# What the step says it lacked (2026-10-07)
# ---------------------------------------------------------------------------
def test_the_data_a_step_lacked_is_read_shown_and_collected(monkeypatch, tmp_path):
    from src.pipeline import _conclusion_lines, _coverage_lines
    wanted = [FIRST["data_wanted"][0], {"data": "  ", "status": "UNAVAILABLE"},
              {"data": "Order intake by quarter", "status": "unavailable"}]
    r, _ = _router(monkeypatch, tmp_path, {"step": [{**FIRST, "data_wanted": wanted}], "check": [{"findings": []}]})
    c = _ask(r)["conclusion"]
    assert [(d.data, d.status) for d in c.data_wanted] == [
        ("2020 business-segment operating margin", "MISSING"), ("Order intake by quarter", "UNAVAILABLE")], \
        "an item without the data it names is left out, not guessed at"
    f = FactorEvaluationObject(factor_id="Factor 20", factor_name="Margin squeeze", conclusion=c,
                               analytical_reasoning=StrictThoughtsObject(structured_premises=["p"]))
    assert any("Data the step says it lacked" in x and "Order intake by quarter [UNAVAILABLE]" in x
               for x in _conclusion_lines(f))

    class _Report:
        coverage, run_manifest, run_status, incomplete_reasons = run_coverage([f]), None, "COMPLETE", []
    table = "\n".join(_coverage_lines(_Report()))
    assert "| Factor 20 | 2020 business-segment operating margin | Ist das Unternehmen vom Margin Squeeze " \
           "betroffen? | MISSING |" in table


# ---------------------------------------------------------------------------
# Quoted passages (2026-11-13)
# ---------------------------------------------------------------------------
def test_a_quoted_passage_must_occur_in_what_the_step_read():
    """A step that fetched a long filing in parts quoted parts it never fetched;
    a passage of five or more words in quotation marks must occur in the inputs
    (fetched text included). Short phrases and a passage the inputs hold are not
    listed; single marks count since 2026-11-14 (every quotation of three runs
    that day was in single marks), apostrophes do not, and a passage marked
    "(translated)" is the step's own rendering."""
    inputs = "Item 1A: Our contracts with the U.S. Government may be terminated at its convenience."
    claims = [("P1", 'The filing warns "Our contracts with the U.S. Government may be terminated" at will.'),
              ("P2", 'It also says “we expect margins to recover in the second half” and calls it "mixed".'),
              ("conclusion", "Management 'expects margins to recover over the next several quarters'."),
              ("P3", "The company's contracts and its customers' budgets: 'Unsere Verträge können gekündigt werden "
                     "jederzeit' (translated).")]
    assert step_check.unmatched_quotes(claims, inputs) == [
        'P2: "we expect margins to recover in the second half"',
        'conclusion: "expects margins to recover over the next several quarters"']


def test_an_unmatched_quote_is_marked_where_it_stands_and_may_be_a_finding():
    answer = {"structured_premises": [], "conclusion": StepConclusion(
        evaluability="EVALUATED", summary='Management said "margins will recover in the second half of the year".')}
    quotes = ['conclusion: "margins will recover in the second half of the year"']
    marked = step_check.mark_unmatched_quotes(answer, quotes)
    assert marked["conclusion"].summary == ('Management said "margins will recover in the second half of the year"'
                                            + step_check.QUOTE_MARK + ".")
    assert step_check.mark_unmatched_quotes(marked, quotes)["conclusion"].summary == marked["conclusion"].summary
    text = "Conclusion: Management said \"margins will recover in the second half of the year\"."
    finding = {"question": "CONTRADICTION", "where": "conclusion", "inputs_say": "",
               "answer_says": "margins will recover in the second half of the year",
               "problem": "Quoted as filing text; the filing part it would come from was never fetched."}
    kept = step_check.parse_findings({"findings": [finding]}, text, "nothing like it", 0, quotes)
    assert kept is not None and len(kept[0]) == 1
    assert step_check.parse_findings({"findings": [finding]}, text, "nothing like it", 0)[0] == [], \
        "without the engine's own finding a missing quote is not a finding"


def test_a_single_quoted_unmatched_passage_is_marked_too():
    answer = {"structured_premises": [], "conclusion": StepConclusion(
        evaluability="EVALUATED", summary="Management said \u2018margins will recover in the second half\u2019.")}
    quotes = step_check.unmatched_quotes([("conclusion", answer["conclusion"].summary)], "nothing like it")
    assert quotes == ['conclusion: "margins will recover in the second half"']
    marked = step_check.mark_unmatched_quotes(answer, quotes)["conclusion"].summary
    assert marked == "Management said \u2018margins will recover in the second half\u2019" + step_check.QUOTE_MARK + "."


def test_the_check_is_asked_as_before_when_no_passage_is_unmatched():
    from src.router.prompts import StepInputs, build_step_check_prompt
    inputs = StepInputs("the inputs", "Co", "TCK")
    plain = build_step_check_prompt(inputs, "2021-02-11", "the answer", ["P1: 2.2"], 3)
    assert build_step_check_prompt(inputs, "2021-02-11", "the answer", ["P1: 2.2"], 3, []) == plain
    with_quote = build_step_check_prompt(inputs, "2021-02-11", "the answer", ["P1: 2.2"], 3, ['P1: "a b c d e"'])
    assert "PASSAGES THE ANSWER QUOTES THAT THIS ENGINE COULD NOT FIND" in with_quote and '- P1: "a b c d e"' in with_quote
