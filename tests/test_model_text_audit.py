"""The audit of 2026-11-25, kept as tests (Rules 2 and 5).

The two-reader evaluation of 2026-11-24 found three held-out-case readings in
the model's text; the audit of every step file after it found seven more. Every
name, score and quotation scan had passed them, because none named a case: they
were a case's reading or conduct credited to Homm ("the comparison Homm himself
makes", "Homm records this himself"), and selections by a case's industry words
("uranium", "f35"). Three checks keep what the audit found from coming back:

1. A sentence of the model's text that names Homm cites his method or theory --
   a course PDF other than the six cases, or one of his sections -- or it was
   read and listed in tests/data/reviewed_model_text.json.
2. No line of src/ cites a held-out case (course-pdf-36 to 41), comments and
   docstrings included, except a comment that records a removal, a step file's
   table of where each case covers the step, or a listed exception.
3. The six case industries' words stay where they were reviewed, file by file.

What no check can see is a case's sentence reworded without a name, a credit to
Homm or an industry word -- the Factor 4 line was one. For that,
scripts/audit_model_text.py --since <rev> lists the model's text added since a
revision, for a reader to set beside the case sections before each evaluation
run (CLAUDE.md, Rule 5).
"""
import json

from tests.model_text import (
    CASE_CITATION,
    CASE_INDUSTRY_WORDS,
    ROOT,
    case_citation_lines,
    case_industry_word_counts,
    cites_method_or_theory,
    homm_sentences,
    model_text,
)

REVIEWED_FILE = ROOT / "tests" / "data" / "reviewed_model_text.json"
REVIEWED = json.loads(REVIEWED_FILE.read_text(encoding="utf-8"))
HOW = ("Read it against his method and theory (course-pdf-34, the theory chapters) and the six held-out cases "
       "(course-pdf-36 to 41). A case's reading, conduct, industry or answer stated as a rule or credited to Homm "
       "comes out of the code. Only what holds for every company is added to " + REVIEWED_FILE.name + ".")


def test_every_credit_to_homm_in_the_models_text_cites_his_method_or_theory():
    found = list(homm_sentences())
    case = [f"{p}:{n}: {s}" for p, n, s in found if CASE_CITATION.search(s)]
    assert not case, "The model's text credits Homm with a held-out case:\n" + "\n".join(case)
    reviewed = set(REVIEWED["homm_sentences"])
    new = [f"{p}:{n}: {s}" for p, n, s in found if not cites_method_or_theory(s) and s not in reviewed]
    assert not new, ("A sentence of the model's text names Homm without citing his method or theory:\n"
                     + "\n".join(new) + "\n" + HOW)
    gone = reviewed - {s for _, _, s in found}
    assert not gone, ("Reviewed sentences no longer in the code -- take them out of " + REVIEWED_FILE.name
                      + ":\n" + "\n".join(sorted(gone)))


def test_src_cites_no_held_out_case_but_to_record_a_removal():
    listed = {(e["path"], e["line"]) for e in REVIEWED["case_citation_exceptions"]}
    found = list(case_citation_lines())
    bad = [f"{p}:{n}: {line}" for p, n, line, allowed in found if not allowed and (p, line) not in listed]
    assert not bad, ("src/ cites a held-out case study as a source, outside a comment recording what was "
                     "removed and when:\n" + "\n".join(bad) + "\n" + HOW)
    stale = listed - {(p, line) for p, _n, line, allowed in found if not allowed}
    assert not stale, f"Listed exceptions no longer in the code -- take them out: {sorted(stale)}"


def test_the_case_industries_words_stay_where_they_were_reviewed():
    counts, reviewed = case_industry_word_counts(), REVIEWED["case_industry_words"]
    changed = sorted(p for p in set(counts) | set(reviewed) if counts.get(p, 0) != reviewed.get(p, 0))
    lines = [f"{p}:{n}: {' '.join(t.split())[:160]}"
             for p, n, t in model_text(with_report=True) if p in changed and CASE_INDUSTRY_WORDS.search(t)]
    assert not changed, (
        "The words of the six case industries changed in "
        + ", ".join(f"{p} ({reviewed.get(p, 0)} -> {counts.get(p, 0)})" for p in changed)
        + ":\n" + "\n".join(lines) + "\nWhere a count rose, read the new text: a selection by a case's industry "
        "(Rule 5, check 5) or a case's wording comes out. Then set the count in " + REVIEWED_FILE.name
        + " -- also where it fell, so that the next addition is seen.")
