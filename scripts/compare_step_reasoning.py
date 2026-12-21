#!/usr/bin/env python3
"""Put Homm's own analysis of a step next to the engine's, and print no score.

WHY THIS EXISTS, AND WHY IT REFUSES TO SHOW A NUMBER
This is how the engine is measured (user decision 2026-10-15: compare the
content of the result with Homm's content, without his grading): does the
engine reason the way Homm reasons, from the kind of evidence he uses, to the
depth he goes to? When there were scores, an audit of all 180 step-cases found
70 of 120 scored cells landing his number from a different measurement
entirely, so agreement on a digit was not evidence of anything -- and a number
at the top of the output is what you end up optimising.

This tool therefore prints neither the engine's score nor Homm's, and redacts
the number out of his own "Punktevergabe" paragraph so that his REASONING for
the score survives while the answer does not. Read the two columns and judge.

USAGE
  PYTHONPATH=. python scripts/compare_step_reasoning.py --step "Factor 6" \
      --variant f6_politik2 [--case LMT] [--full]

Under his text it lists his figures in that section -- the rendered pages of
his charts and tables, which the text holds only as captions. Open them before
judging: in Factors 1-15 his argument often sits in one (2026-11-01).

The counts at the bottom of each case are deliberately crude and labelled as
such. They exist to catch the two differences that kept showing up by hand --
the engine citing only the filing of the company it is analysing, and the engine
elaborating where Homm concludes -- not to become a new number to optimise.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASE_TEXT = ROOT / "reports" / "homm_case_text"
HARNESS = ROOT / "reports" / "harness"

CASES = ("LMT", "CCJ", "M8G", "SAX", "OTLY", "ATEC")


def section_for(step_id: str) -> str:
    """'Factor 6' -> '3.6'. Macro is 3.x in every case study, micro 4.x,
    verification 5.x -- the numbering is stable across the six even though the
    page it lands on is not."""
    n = int(step_id.split()[1])
    if n <= 10:
        return f"3.{n}"
    if n <= 20:
        return f"4.{n - 10}"
    return f"5.{n - 20}"


# A heading in the table of contents has its dot leader and page number on the
# same line or the next two ("... oder Gegenwind?. ..8"); the section itself
# does not. Until 2026-10-19 the first line opening a section was taken, and in
# 114 of the 180 (case, section) pairs that line was the contents entry: "his
# section" was a heading and a page number.
_CONTENTS_LEADER = re.compile(r"(?:\.\s?){2,}\s*\d+\b")


def _in_contents(lines: list, i: int) -> bool:
    return any(_CONTENTS_LEADER.search(x) for x in lines[i:i + 3])


def _heading(lines: list, major: int, minor: int, after: int):
    """The first line from `after` on that opens section major.minor and is not
    a contents entry: at the start of a line, else anywhere in it -- the
    two-column extraction sets some headings beside the other column's text."""
    for pat in (re.compile(rf"^\s*{major}\.{minor}\."), re.compile(rf"(?<!\d){major}\.{minor}\.\s")):
        for i in range(after, len(lines)):
            if pat.search(lines[i]) and not _in_contents(lines, i):
                return i
    return None


def homm_section(case: str, section: str) -> str:
    """Homm's own text for this section, from the pdftotext extraction.

    The PDFs are two-column, so the text between one heading and the next is not
    in reading order and carries running headers. Both are left in rather than
    "cleaned": a silent repair here would be indistinguishable from a bad
    extraction, and the point of this tool is to read what he actually wrote.
    """
    path = CASE_TEXT / f"{case}.txt"
    if not path.exists():
        return f"[no extraction at {path} -- run scripts/extract_homm_case_text.py]"
    return section_text(path.read_text(errors="replace").splitlines(), case, section)


def section_span(lines: list, section: str):
    """(start, end, capped): the lines of section `section` ("3.6"), or None.
    The next heading ends it -- the next section, or the next part's first;
    without one, 120 lines are taken and `capped` says so."""
    major, minor = (int(x) for x in section.split("."))
    start = _heading(lines, major, minor, 0)
    if start is None:
        return None
    end = _heading(lines, major, minor + 1, start + 1)
    if end is None:
        end = _heading(lines, major + 1, 1, start + 1)
    if end is None:
        return start, min(start + 120, len(lines)), True
    return start, end, False


def section_text(lines: list, case: str, section: str) -> str:
    """The text of section `section` ("3.6") among `lines`, his score redacted."""
    span = section_span(lines, section)
    if span is None:
        return f"[section {section} not found in {case}.txt]"
    start, end, capped = span
    truncated_note = ""
    if capped:
        truncated_note = (
            f"\n\n[!! the heading after section {section} was not found in "
            f"{case}.txt -- this excerpt is capped at 120 lines and may run past "
            f"the end of section {section}. Read it as an excerpt, not as his "
            f"complete section.]")
    body = "\n".join(lines[start:end])
    body = re.sub(r"HOMM\. CASE STUDY [A-ZÖÄÜa-z\-\. ]+\n?", "", body)
    # Redact his score, keep his argument for it.
    body = re.sub(r"(Punktzahl von)\s*\d+", r"\1 [redacted]", body)
    body = re.sub(r"\b(\d+)\s*(?=für angemessen)", "[redacted] ", body)
    return body.strip() + truncated_note


def line_pages(text: str) -> list:
    """The PDF page of each line of `text.splitlines()`: pdftotext ends every
    page with a form feed, which splitlines also breaks on."""
    pages, page = [], 1
    for line in text.splitlines(keepends=True):
        pages.append(page)
        if line.endswith("\f"):
            page += 1
    return pages


def homm_figures(case: str, section: str) -> str:
    """His figures in this section, as rendered by scripts/extract_homm_case_text.py."""
    path = CASE_TEXT / f"{case}.txt"
    index = CASE_TEXT / f"{case}_figures.json"
    if not path.exists() or not index.exists():
        return f"  [no page images at {index} -- run scripts/extract_homm_case_text.py]"
    return figures_block(path.read_text(errors="replace"), json.loads(index.read_text()), case, section)


def figures_block(text: str, index: dict, case: str, section: str) -> str:
    """The figure pages from the section's first page to its last, each with its
    image and captions. A page the next section starts on belongs to both."""
    lines = text.splitlines()
    span = section_span(lines, section)
    if span is None:
        return f"  [section {section} not found in {case}.txt]"
    start, end, _ = span
    pages = line_pages(text)
    first, last = pages[start], pages[max(start, end - 1)]
    where = (f"page {first}" if first == last else f"pages {first}-{last}") + f" of {index['pdf']}"
    rows = []
    for page in range(first, last + 1):
        fig = index["pages"].get(str(page))
        if fig:
            rows.append(f"  p.{page:<3} {CASE_TEXT / fig['image']}"
                        + "".join(f"\n         {c}" for c in fig["captions"]))
    if not rows:
        return f"  none on {where}"
    return f"  {where} -- open them; the text above holds only their captions\n" + "\n".join(rows)


def engine_case(variant: str, case: str) -> dict:
    path = HARNESS / f"{variant}.json"
    if not path.exists():
        sys.exit(f"no harness output at {path}")
    return (json.load(open(path, encoding="utf-8")).get("cases") or {}).get(case) or {}


def render_engine(rec: dict, full: bool) -> str:
    if not rec:
        return "[this case is not in that variant's output]"
    out = []
    for p in rec.get("premises", []):
        fact = (p.get("empirical_fact") or "").strip()
        mech = (p.get("economic_mechanism") or "").strip()
        imp = (p.get("decision_implication") or "").strip()
        cut = None if full else 260
        out.append(f"FACT       {fact[:cut]}\n  MECHANISM  {mech[:cut]}\n"
                   f"  SO WHAT    {imp[:cut]}")
    # Captures from before 2026-09-27 carry floor/ceiling/defense_summary; newer
    # ones not_higher/not_lower/summary. Either is printed; no word is.
    if rec.get("not_higher") or rec.get("ceiling"):
        out.append("NOT HIGHER " + (rec.get("not_higher") or rec["ceiling"])[:None if full else 300])
    if rec.get("not_lower") or rec.get("floor"):
        out.append("NOT LOWER  " + (rec.get("not_lower") or rec["floor"])[:None if full else 300])
    if rec.get("summary") or rec.get("defense_summary"):
        out.append("SUMMARY    " + (rec.get("summary") or rec["defense_summary"])[:None if full else 400])
    return "\n\n  ".join(out)


def indicators(case: str, homm: str, rec: dict) -> str:
    """Crude, labelled, and not a scoreboard. See the module docstring."""
    homm_sources = sorted({s.strip() for s in re.findall(r"Quelle:\s*([^\n]{2,40})", homm)})
    cites = rec.get("citations") or []
    docs = sorted({(c.get("source_document") or "?")[:60] for c in cites})
    own_filing = sum(1 for d in docs if re.search(r"SEC|XBRL|10-K|20-F|40-F|Item ", d))
    engine_words = len((" ".join(
        (p.get("empirical_fact", "") + " " + p.get("economic_mechanism", "") + " "
         + p.get("decision_implication", "")) for p in rec.get("premises", []))
        + " " + (rec.get("summary") or rec.get("defense_summary") or "")).split())
    # Does either side say a category is EMPTY? Homm does this openly ("keine
    # technologischen Herausforderungen ..."); the engine elaborating where he
    # concludes was the clearest depth difference found by hand.
    empty_homm = bool(re.search(r"\bkeine?\b[^.]{0,60}(Faktoren|Effekte|Herausforderungen|Maßnahmen)", homm))
    blob = json.dumps(rec, ensure_ascii=False).lower()
    empty_eng = bool(re.search(r"unavailable|no mapped|not resolved|neutral on", blob))
    return (
        f"  words            Homm {len(homm.split()):>5}   engine {engine_words:>5}\n"
        f"  sources          Homm {len(homm_sources):>5}   engine {len(docs):>5} "
        f"({own_filing} of them the company's own filing)\n"
        f"  Homm's exhibits  {', '.join(homm_sources) or '-'}\n"
        f"  engine's docs    {', '.join(docs) or '-'}\n"
        f"  names a category as EMPTY   Homm {'yes' if empty_homm else 'no':>4}   "
        f"engine {'yes' if empty_eng else 'no':>4}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", default="Factor 6")
    ap.add_argument("--variant", required=True)
    ap.add_argument("--case", help="one of LMT CCJ M8G SAX OTLY ATEC; default all")
    ap.add_argument("--full", action="store_true", help="do not truncate either side")
    args = ap.parse_args()

    section = section_for(args.step)
    cases = [args.case.upper()] if args.case else list(CASES)
    print(f"\n{args.step} -- his section {section} of each case study, against "
          f"variant '{args.variant}'.\nNo score is printed on either side, by design.\n")

    for case in cases:
        homm = homm_section(case, section)
        rec = engine_case(args.variant, case)
        print("=" * 100)
        print(f"{case}   {rec.get('ticker', '')} @ {rec.get('as_of_date', '')}")
        print("=" * 100)
        print(f"\n--- HOMM, section {section} " + "-" * 62 + "\n")
        print(homm if args.full else homm[:4000])
        print(f"\n--- HIS FIGURES " + "-" * 71)
        print(homm_figures(case, section))
        print(f"\n--- ENGINE " + "-" * 76 + "\n  " + render_engine(rec, args.full))
        print(f"\n--- INDICATORS (crude, not a scoreboard) " + "-" * 46)
        print(indicators(case, homm, rec))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
