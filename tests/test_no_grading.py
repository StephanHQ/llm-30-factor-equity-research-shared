"""
No grading (user decision 2026-10-15): the engine is the analysis alone,
compared with Homm's own analysis by its content.

A step carries no grade and no verdict, a run no overall verdict, and no prompt
the engine sends -- a step's analysis, its independent check, the step asked
again on the check's findings -- carries the vocabulary. Until 2026-10-15 a
graded run read each finished analysis beside Homm's grading in a call of its
own (HIGH / NEUTRAL / LOW for Factors 1-20, a verdict for Points 21-30) and
ended in LONG / SHORT / NO_POSITION; before 2026-09-27 a step was a 0-10 score.
"""
import re

import pytest

from src.router.prompts import build_factor_prompt, build_unconstrained_factor_prompt

STEPS = [f"Factor {n}" for n in range(1, 21)] + [f"Point {n}" for n in range(21, 31)]

# Every word that belongs to rating: the vocabularies, their German source
# words, and the old numeric language.
RATING_TALK = re.compile(
    # "re-rating" / "de-rating" is valuation language (a multiple expanding or
    # contracting), not a rating of the step.
    r"(?<![Rr]e-)(?<![Dd]e-)\b(score[sd]?|scoring|rating|rated|grade[sd]?|grading|verdict|calibrat\w*|punktzahl\w*|"
    r"punktevergabe|punkte)\b|\b(HIGH|NEUTRAL|LOW|SUPPORTS|QUALIFIES|CHALLENGES|INSUFFICIENT_EVIDENCE)\b|"
    r"/10\b|0-10|0 to 10",
    re.IGNORECASE,
)
# Metric names that contain "score" but are measurements, not ratings.
_METRIC_NAMES = re.compile(r"(Altman Z|Beneish M|Piotroski F|z)-?\s?scores?", re.IGNORECASE)


def _prompts(step_id: str):
    return (
        build_unconstrained_factor_prompt(step_id, "Name", "Co", "TCK", "dossier text", custom_rubric="measured: 1"),
        build_factor_prompt(step_id, "Name", "context", custom_rubric="measured: 1"),
    )


def _rating_words(text: str):
    text = _METRIC_NAMES.sub("", text)
    # The grades and verdicts count as the upper-case tokens they are; "high"
    # and "low" in prose are not rating words.
    hits = set()
    for m in RATING_TALK.finditer(text):
        tok = m.group(0)
        if tok.lower() in ("high", "neutral", "low") and not tok.isupper():
            continue
        hits.add(tok)
    return hits


@pytest.mark.parametrize("step_id", STEPS)
def test_no_analysis_prompt_carries_any_rating_language(step_id):
    for prompt in _prompts(step_id):
        assert not _rating_words(prompt), f"{step_id}: {_rating_words(prompt)}"


def test_the_router_reads_no_grade_from_an_answer():
    """A grade or verdict the model writes unasked is not read: the conclusion
    keeps the analysis's own summary and nothing else."""
    from src.router.llm_router import _parse_conclusion
    ans = {"rating": "high", "verdict": "SUPPORTS", "evaluability": "EVALUATED",
           "conclusion": {"summary": "s", "why_not_higher": "a", "why_not_lower": "b"}}
    c = _parse_conclusion(ans, ["P1"], ["S1"], None)
    assert c is not None and c.summary == "s"
    assert not {"rating", "why_not_higher", "why_not_lower"} & set(c.model_dump())
    # No summary is no conclusion, whatever word came with it.
    assert _parse_conclusion({**ans, "conclusion": {"why_not_higher": "a"}}, ["P1"], ["S1"], None) is None


def test_no_schema_carries_a_grade_or_a_verdict():
    from src.schemas.core import StepConclusion
    from src.schemas.factor import FactorEvaluationObject, MacroClusterContext
    from src.schemas.manifest import RunManifest
    from src.schemas.report import Homm30FactorReport, RunCoverage
    assert not {"rating", "why_not_higher", "why_not_lower", "grade_rule", "grade_reason",
                "grade_check"} & set(StepConclusion.model_fields)
    assert not {"rating", "verdict"} & set(FactorEvaluationObject.model_fields)
    assert "sector_wind_rating" not in MacroClusterContext.model_fields
    assert "overall_verdict" not in Homm30FactorReport.model_fields
    assert not {"grade_checks", "grade_flagged_steps"} & set(RunCoverage.model_fields)
    assert not {"ratings_enabled", "overall_verdict"} & set(RunManifest.model_fields)


@pytest.mark.parametrize("step_id", [f"Factor {n}" for n in range(1, 21)])
def test_the_independent_check_carries_no_rating_language(step_id):
    """The check of a step's analysis (src/router/step_check.py) and the step
    asked again on its findings are prompts too: they ask two questions and
    name no rating."""
    from src.router.prompts import build_step_check_prompt, build_step_redo_prompt, step_inputs
    from src.schemas.core import StepCheckFinding
    finding = StepCheckFinding(question="FIGURES", where="P1", answer_says="11.0%", inputs_say="",
                               problem="The figure is not in the inputs.")
    inputs = step_inputs(step_id, "Name", "Co", "TCK", "dossier text", custom_rubric="measured: 1")
    check = build_step_check_prompt(inputs, "2021-02-11", "P1\n  Fact: x 11.0%\nState: EVALUATED", ["P1: 11.0%"], 3)
    # A word the model wrote unasked in its first answer is not shown back to it.
    redo = build_step_redo_prompt(_prompts(step_id)[0], {"structured_premises": [], "rating": "LOW",
                                                         "evaluability": "EVALUATED"}, [finding])
    for prompt in (check, redo):
        assert not _rating_words(prompt), f"{step_id}: {_rating_words(prompt)}"
    assert "RULE" not in check and "FIGURES" in check and "CONTRADICTION" in check


# Grade-mapping language: a step telling the analysis how Homm grades, or
# what a finding "reads" as. Measurement labels (a regulation intensity of
# HIGH, a policy-exposure tier) and words like "low-cost" are not it.
_GRADE_MAPPING = re.compile(
    r"\bhis grad(?:e|ing)\b|\bhe grades\b|not grade\b|\bPunktzahl|\bPunktevergabe|\bgrades? (?:high|low|neutral)\b"
    r"|\b(?:high|low|neutral) grade\b|\breads? (?:rather |relatively )?(?:high|low|neutral|strong|weak)\b"
    r"|\b(?:above|below) neutral\b|\bthe grade\b",
    re.IGNORECASE)


def _prompt_strings(path):
    """Every string constant a module's code uses, its docstrings left out:
    what the step can send to the model."""
    import ast
    tree = ast.parse(open(path, encoding="utf-8").read())
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                docs.add(id(first.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs:
            yield node.lineno, node.value


def test_no_step_writes_how_homm_grades_into_its_analysis():
    """Each step's own rubric text is written in its step file, and twelve of
    them -- Factors 1, 2, 3, 6, 8, 9, 13, 14, 16, 17, 18, 19 -- once told the
    analysis how he grades ("HIS GRADING: high where insiders hold significant
    stakes ..."), so the ungraded Lockheed run of 2026-10-07 wrote "Factor 13
    scores NEUTRAL"."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "src" / "workflows"
    files = sorted(root.glob("macro/step_*.py")) + sorted(root.glob("micro/step_*.py")) \
        + sorted(root.glob("verification/step_*.py")) + [root / "_step_kit.py", root / "measured.py"]
    found = [f"{f.name}:{line}: {m.group(0)!r}" for f in files for line, s in _prompt_strings(f)
             for m in [_GRADE_MAPPING.search(s)] if m]
    assert not found, "\n".join(found)
