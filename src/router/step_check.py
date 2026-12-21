"""
src/router/step_check.py -- the independent check of a step's analysis (2026-10-06).

WHY IT EXISTS
On the 2026-10-06 Lockheed run most of the factors that diverged from Homm
traced to an input read wrongly rather than a wrong input: a business-segment
margin guidance set against the consolidated margin and read as a 2.2-point
fall (Factors 11, 14, 15 and 20 built on it), and the policy rate taken for
all the room central banks had left (Factor 8). Each was checkable against
what the step itself had been given. So every factor's analysis is now read
once more, by a call that did not write it.

WHAT IT ASKS -- two narrow questions, and nothing else
  FIGURES        is every figure the answer states in its inputs, or derived
                 from them correctly, and does every comparison set like
                 against like -- the same basis, period and currency?
  CONTRADICTION  does any premise contradict what the inputs say, in figures
                 or in words, without saying so?
The check is given the step's inputs first and its answer second, and nothing
else: not Homm's case studies (the held-out set, rule 2 in CLAUDE.md), not what
it remembers about the company, not what came after the analysis date. (A third
question, RULE, checked a graded step's grade against Homm's grading; it went
with the grading on 2026-10-15.)

WHAT A FINDING DOES
It goes back to the step, which answers once more with the findings in front
of it -- correcting what the inputs bear out, saying why where it holds a
finding wrong -- and that answer is checked again, from scratch. What the
second check still finds is FLAGGED in the report; nothing is hidden and
nothing is overruled.

THE ENGINE'S OWN PART (cheap, deterministic)
- Before the check, it lists every figure in the answer it cannot find, to
  the answer's own rounding, anywhere in the inputs. Most such figures are
  derivations -- a difference, a ratio -- so the list is a hint to the check,
  never a finding by itself.
- Every finding must quote the answer and, unless the problem is a figure
  missing from the inputs, the inputs -- verbatim. A quote that does not occur
  drops the finding, so the check can no more invent a problem than the step
  may invent a number; and a figure the check calls missing is dropped when
  the engine finds it in the inputs.
"""

import os
import re
from bisect import bisect_left
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple

from ..schemas.core import CheckQuestion, StepCheckFinding

# Factors 1-20. Points 21-30, which Homm poses as questions about the thesis,
# are not checked, which holds the check to about twenty calls a run.
CHECKED_STEPS = frozenset(f"Factor {n}" for n in range(1, 21))

CHECK_QUESTIONS: Tuple[CheckQuestion, ...] = ("FIGURES", "CONTRADICTION")


def checks_enabled() -> bool:
    """HOMM_STEP_CHECK=0 turns the check off for a run (default on)."""
    return os.environ.get("HOMM_STEP_CHECK", "1").strip().lower() not in ("0", "false", "off", "no")


# ---------------------------------------------------------------------------
# The answer as the check reads it
# ---------------------------------------------------------------------------
def answer_claims(answer: Dict[str, Any]) -> List[Tuple[str, str]]:
    """(where, text) for each part of a parsed answer that states something
    of its own: each premise by position, then the conclusion. A premise's
    dossier quote is left out -- it was verified to occur when the answer was
    parsed (llm_router._verified_quote)."""
    claims = []
    for i, p in enumerate(answer.get("structured_premises") or [], 1):
        claims.append((f"P{i}", " ".join(t for t in (p.empirical_fact, p.economic_mechanism,
                                                     p.decision_implication) if t)))
    c = answer["conclusion"]
    claims.append(("conclusion", " ".join(t for t in (c.evaluability_reason, c.summary) if t)))
    return claims


def render_answer(answer: Dict[str, Any]) -> str:
    """A step's parsed answer as the check reads it: the premises by position
    (P1..Pn), then its state and its conclusion."""
    lines = []
    for i, p in enumerate(answer.get("structured_premises") or [], 1):
        lines.append(f"P{i}")
        lines.append(f"  Fact: {p.empirical_fact}")
        if p.economic_mechanism:
            lines.append(f"  Mechanism: {p.economic_mechanism}")
        if p.decision_implication:
            lines.append(f"  Implication: {p.decision_implication}")
        if p.source_quote:
            section = f" ({p.source_section})" if p.source_section else ""
            lines.append(f"  Quoted from the dossier{section}: \"{p.source_quote}\"")
    c = answer["conclusion"]
    lines.append(f"State: {c.evaluability}" + (f" -- {c.evaluability_reason}" if c.evaluability_reason else ""))
    if c.summary:
        lines.append(f"Conclusion: {c.summary}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Figures: the engine's own check
# ---------------------------------------------------------------------------
# A figure as written: digits (thousands commas allowed), decimals, a unit.
# The sign is left out on purpose -- "fell 15.35%" and "-15.35%" are the same
# figure, and whether the answer has the direction right is the check's
# CONTRADICTION question, not arithmetic.
_FIGURE = re.compile(
    r"(?<![\w.,/])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?"
    r"(?:\s?(%|pp\b|bps\b|percentage points?\b|basis points?\b|bn\b|billion\b|b\b|mn\b|million\b|m\b|k\b|x\b|×))?",
    re.IGNORECASE)
# Numbers that are not figures: dates, and the labels of steps, items,
# premises, datasets and periods.
_NOT_FIGURES = re.compile(
    r"\b\d{4}-\d{2}-\d{2}\b"
    r"|\b(?:Factor|Point|Faktor|Punkt|Step|Schritt|Item|Note|Page|FY|CY|S|P|Q|H)\s?\d+[A-Z]?\b",
    re.IGNORECASE)
_SCALE = {"bn": 1e9, "billion": 1e9, "b": 1e9, "mn": 1e6, "million": 1e6, "m": 1e6, "k": 1e3}


class _Figure(NamedTuple):
    text: str
    value: float
    tolerance: float     # half a unit in the last digit shown
    unit: str


def _figures(text: str) -> List[_Figure]:
    out = []
    for m in _FIGURE.finditer(_NOT_FIGURES.sub(" ", text or "")):
        whole, frac, unit = m.group(1), m.group(2) or "", (m.group(3) or "").lower()
        decimals = len(frac) - 1 if frac else 0
        out.append(_Figure(m.group(0).strip(), float(whole.replace(",", "") + frac),
                           0.5 * 10 ** -decimals, unit))
    return out


# A figure as a German, French, Swedish ... text writes it: a decimal comma
# ("18,5 Prozent") and dots or spaces between thousands ("1.234,5 Mio. EUR").
# Read on the inputs' side only (2026-11-14): the answers are written in
# English, and a filing in a comma-decimal language gave "18" for "18,5", so
# the answer's correct "18.5%" was listed as a figure found in no input (205 of
# 312 such figures in one German company's run). A comma followed by exactly
# three digits is a thousands separator in English and is left to _FIGURE,
# unless dots before it make the text's convention plain ("1.234,567").
_CONTINENTAL = re.compile(
    r"(?<![\w.,/])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?![\d])"
    r"(?:\s?(%|prozentpunkte\b|prozent\b|procent\b|pour cent\b|mio\b\.?|millionen\b|mln\b|miljoner\b"
    r"|mrd\b\.?|milliarden\b|miljarder\b|tsd\b\.?|tausend\b))?",
    re.IGNORECASE)
_CONTINENTAL_UNIT = {"%": "%", "prozent": "%", "procent": "%", "pour cent": "%", "prozentpunkte": "pp",
                     "mio": "m", "millionen": "m", "mln": "m", "miljoner": "m",
                     "mrd": "bn", "milliarden": "bn", "miljarder": "bn", "tsd": "k", "tausend": "k"}


def _continental_figures(text: str) -> List[_Figure]:
    out = []
    for m in _CONTINENTAL.finditer(_NOT_FIGURES.sub(" ", text or "")):
        whole, frac = m.group(1), m.group(2) or ""
        dotted = "." in whole
        if not frac and not dotted:
            continue                       # a plain integer: _FIGURE reads it
        if frac and len(frac) == 3 and not dotted:
            continue                       # "2,500": English thousands
        unit = _CONTINENTAL_UNIT.get((m.group(3) or "").lower().rstrip("."), "")
        value = float(whole.replace(".", "") + ("." + frac if frac else ""))
        out.append(_Figure(m.group(0).strip(), value, 0.5 * 10 ** -len(frac), unit))
    return out


def _readings(f: _Figure) -> List[Tuple[float, float]]:
    """(value, tolerance) for each way the figure may be written elsewhere:
    as shown, in units (147.1bn = 147,100,000,000), and a percentage as a
    fraction (13.2% = 0.132)."""
    out = [(f.value, f.tolerance)]
    if f.unit in _SCALE:
        out.append((f.value * _SCALE[f.unit], f.tolerance * _SCALE[f.unit]))
    elif f.unit == "%":
        out.append((f.value / 100, f.tolerance / 100))
    return out


def _counts_as_figure(f: _Figure) -> bool:
    """A bare year or a bare small count (three premises, a five-year plan) is
    not a figure the answer could have invented."""
    if f.unit or "." in f.text:
        return True
    return not (f.value <= 10 or (1900 <= f.value <= 2100))


def unmatched_figures(claims: Sequence[Tuple[str, str]], inputs_text: str) -> List[str]:
    """'where: figure' for each figure in the claims the engine cannot find,
    to the figure's own rounding, anywhere in the inputs."""
    pool = sorted({abs(v) for f in _figures(inputs_text) + _continental_figures(inputs_text)
                   for v, _ in _readings(f)})
    out: List[str] = []
    for where, text in claims:
        for f in _figures(text):
            if not _counts_as_figure(f):
                continue
            if not any(_in_pool(pool, abs(v), tol) for v, tol in _readings(f)):
                item = f"{where}: {f.text}"
                if item not in out:
                    out.append(item)
    return out


def _in_pool(pool: List[float], value: float, tolerance: float) -> bool:
    eps = 1e-9 * max(1.0, value)
    i = bisect_left(pool, value - tolerance - eps)
    return i < len(pool) and pool[i] <= value + tolerance + eps


# ---------------------------------------------------------------------------
# Findings: kept only when their quotes occur
# ---------------------------------------------------------------------------
_PUNCT = str.maketrans({"−": "-", "–": "-", "—": "-", "“": '"', "”": '"',
                        "„": '"', "‘": "'", "’": "'", " ": " "})
_ELLIPSIS = re.compile(r"\s*(?:\.\.\.|…)\s*")
_EDGE_ELLIPSIS = re.compile(r"^(?:\.\.\.|…)\s*|\s*(?:\.\.\.|…)$")
_MIN_ELIDED_SPAN = 12


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").translate(_PUNCT)).strip()


def _tight(text: str) -> str:
    return re.sub(r"\s+", "", text)


def occurs(quote: str, text: str, min_len: int = 4) -> bool:
    """Whether a quote occurs in the text, as written (whitespace, dashes and
    typographic quotes aside). An elided quote counts when every span of it,
    long enough to be a real locator, occurs.

    Spacing aside means a word the text's extraction split counts too: a PDF's
    text can read "vergebe ne" where the page says "vergebene", and a quote that
    writes the word whole has the same characters in the same order."""
    # The marks around the quote, an ellipsis at either end, and the sentence's
    # closing punctuation set inside the marks are not the document's words: a
    # quote of a sentence's first half ending "production." had its period
    # matched against "production and ..." and was marked unsourced (2026-11-14).
    q = _EDGE_ELLIPSIS.sub("", _norm(quote).strip(" \"'")).strip(" \"'").rstrip(".,;:!? ")
    if len(q) < min_len:
        return False
    hay = _norm(text)
    tight = _tight(hay)

    def found(span: str) -> bool:
        return span in hay or _tight(span) in tight

    if found(q):
        return True
    spans = [s.strip(" \"'") for s in _ELLIPSIS.split(q)]
    spans = [s for s in spans if s]
    return len(spans) >= 2 and all(len(s) >= _MIN_ELIDED_SPAN and found(s) for s in spans)


# ---------------------------------------------------------------------------
# Quoted passages: the engine's own check (2026-11-13)
# ---------------------------------------------------------------------------
# Words the answer puts in double quotation marks, five or more of them, are
# presented as a document's own words, and must occur in the text the step was
# given or fetched. A step that fetched a long filing in parts quoted parts it
# never fetched (the industry-evidence measurement, 2026-11-12): the check
# caught it, but the quote stayed in the answer as filing text.
_QUOTED = re.compile(r'["\u201c\u201e]([^"\u201c\u201d\u201e]+)["\u201d\u201c]')
# Single marks too (2026-11-14): every quotation in three runs of that day was set
# in single marks, so the test above read none of them. A mark is an opening one
# where no letter stands before it and a closing one where no letter follows, so
# an apostrophe ("the company's", "the companies' margins") is neither; one inside
# the passage ("the company's margins") is kept.
_SINGLE_QUOTED = re.compile(r"(?<![\w'])'(\S(?:[^'\n]|'(?=\w))*?\S)'(?![\w'])")
# A passage the answer marks as its own translation is not presented as the
# document's words (the step prompt asks for the mark).
_TRANSLATED = re.compile(r"\s*[(\[]\s*(?:my\s+|own\s+)?translat", re.IGNORECASE)
_MIN_QUOTE_WORDS = 5
QUOTE_MARK = " [this quoted passage occurs in no text the step was given or fetched]"


def _unmatched_quote_spans(claims: Sequence[Tuple[str, str]], inputs_text: str) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    for where, text in claims:
        text = (text or "").replace("\u2018", "'").replace("\u2019", "'")
        for m in [*_QUOTED.finditer(text), *_SINGLE_QUOTED.finditer(text)]:
            quote = m.group(1).strip()
            if len(quote.split()) < _MIN_QUOTE_WORDS or _TRANSLATED.match(text, m.end()) or occurs(quote, inputs_text):
                continue
            if (where, quote) not in out:
                out.append((where, quote))
    return out


def unmatched_quotes(claims: Sequence[Tuple[str, str]], inputs_text: str) -> List[str]:
    """'where: "passage"' for each passage of five or more words the claims put
    in double quotation marks that occurs nowhere in the inputs (whitespace,
    dashes and typographic quotes aside)."""
    return [f'{where}: "{quote}"' for where, quote in _unmatched_quote_spans(claims, inputs_text)]


def _quote_of(item: str) -> str:
    return item.split(": ", 1)[1][1:-1] if ": " in item else item


def _names_unmatched_quote(answer_says: str, quotes: Sequence[str]) -> bool:
    said = _norm(answer_says).strip(" \"'")
    return bool(said) and any(_norm(_quote_of(q)) in said or (len(said) >= 12 and said in _norm(_quote_of(q)))
                              for q in quotes)


def mark_unmatched_quotes(answer: Dict[str, Any], quotes: Sequence[str]) -> Dict[str, Any]:
    """The answer with each passage of `quotes` (unmatched_quotes' items)
    marked where it stands, so a reader sees it was not found in what the step
    read; the answer is otherwise unchanged."""
    if not quotes:
        return answer
    passages = [_quote_of(q) for q in quotes]

    def mark(text: Optional[str]) -> Optional[str]:
        if not text:
            return text
        for passage in passages:
            for opener, closer in (('"', '"'), ("\u201c", "\u201d"), ("\u201e", "\u201c"), ("'", "'"),
                                   ("\u2018", "\u2019")):
                needle = f"{opener}{passage}{closer}"
                if needle in text and needle + QUOTE_MARK not in text:
                    text = text.replace(needle, needle + QUOTE_MARK)
        return text

    premises = [p.model_copy(update={"empirical_fact": mark(p.empirical_fact),
                                     "economic_mechanism": mark(p.economic_mechanism),
                                     "decision_implication": mark(p.decision_implication)})
                for p in answer.get("structured_premises") or []]
    c = answer["conclusion"]
    conclusion = c.model_copy(update={"summary": mark(c.summary), "evaluability_reason": mark(c.evaluability_reason)})
    return {**answer, "structured_premises": premises, "conclusion": conclusion}


_PREMISE = re.compile(r"^\s*(?:P|premise\s*)(\d+)\s*$", re.IGNORECASE)


def _where(value: Any, n_premises: int) -> Optional[str]:
    s = str(value or "").strip()
    if s.lower() in ("conclusion", "summary", "grade", "state"):
        return "conclusion"
    m = _PREMISE.match(s)
    if m and 1 <= int(m.group(1)) <= n_premises:
        return f"P{int(m.group(1))}"
    return None


def _question(value: Any) -> Optional[CheckQuestion]:
    s = str(value or "").strip().upper()
    for q in CHECK_QUESTIONS:
        if s == q or s == str(CHECK_QUESTIONS.index(q) + 1):
            return q
    return None


def _finding(item: Any, answer_text: str, inputs_text: str, n_premises: int,
             quotes: Sequence[str] = ()) -> Optional[StepCheckFinding]:
    if not isinstance(item, dict):
        return None
    question = _question(item.get("question"))
    where = _where(item.get("where"), n_premises)
    answer_says = str(item.get("answer_says") or "").strip()
    inputs_say = str(item.get("inputs_say") or "").strip()
    problem = str(item.get("problem") or "").strip()
    if question is None or where is None or not problem:
        return None
    if not occurs(answer_says, answer_text, min_len=2):
        return None
    if inputs_say:
        if not occurs(inputs_say, inputs_text):
            return None
    elif not ((question == "FIGURES" and unmatched_figures([(where, answer_says)], inputs_text))
              or _names_unmatched_quote(answer_says, quotes)):
        # Only a figure or a quoted passage may be missing from the inputs --
        # and only when the engine found it missing.
        return None
    return StepCheckFinding(question=question, where=where, answer_says=answer_says,
                            inputs_say=inputs_say, problem=problem)


def parse_findings(raw: Any, answer_text: str, inputs_text: str,
                   n_premises: int, quotes: Sequence[str] = ()) -> Optional[Tuple[List[StepCheckFinding], int]]:
    """(the findings whose quotes occur, how many were dropped), or None when
    the reply is not a check at all -- no list of findings."""
    if not isinstance(raw, dict) or not isinstance(raw.get("findings"), list):
        return None
    kept: List[StepCheckFinding] = []
    dropped = 0
    for item in raw["findings"]:
        finding = _finding(item, answer_text, inputs_text, n_premises, quotes)
        if finding is None:
            dropped += 1
        elif finding not in kept:
            kept.append(finding)
    return kept, dropped


def with_responses(findings: Sequence[StepCheckFinding], raw_redo: Any) -> List[StepCheckFinding]:
    """The first check's findings, each with what the step said to it when it
    answered again ("check_responses" in that answer; nothing when it gave
    none)."""
    said: Dict[int, str] = {}
    responses = raw_redo.get("check_responses") if isinstance(raw_redo, dict) else None
    for r in responses if isinstance(responses, list) else []:
        if not isinstance(r, dict):
            continue
        number = r.get("finding")
        if isinstance(number, bool) or not isinstance(number, (int, str)):
            continue
        try:
            n = int(number)
        except ValueError:
            continue
        note = str(r.get("note") or "").strip()
        corrected = r.get("corrected")
        head = "corrected" if corrected is True else "not corrected" if corrected is False else ""
        said[n] = f"{head}: {note}" if head and note else (head or note)
    return [f.model_copy(update={"step_response": said.get(i, "")}) for i, f in enumerate(findings, 1)]
