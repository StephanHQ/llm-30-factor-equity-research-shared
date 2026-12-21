"""Print two captured variants of one step side by side for one case: the
step's state, the independent check, every premise's fact and mechanism, and
where each citation points. For a with/without measurement.

usage: pair.py VARIANT_A VARIANT_B CASE
       e.g. pair.py factor6_filing_ccj factor6_nofiling_ccj CCJ
Reads <reports>/harness/<variant>.json (reports = AI_STOCK_ANALYST_REPORTS_DIR
or reports/), as written by scripts/run_step.py and step_harness.py capture.
"""
import json
import os
import sys
import textwrap

W = 160


def show(variant: str, case: str) -> None:
    path = os.path.join(os.environ.get("AI_STOCK_ANALYST_REPORTS_DIR") or "reports", "harness", f"{variant}.json")
    try:
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)["cases"][case]
    except (OSError, KeyError, ValueError) as exc:
        print(f"##### {variant}: not available ({exc!r})\n")
        return
    check = rec.get("check") or {}
    timing = rec.get("timing") or {}
    print(f"##### {variant}  {rec.get('step_id')}  {rec.get('evaluability')}  check={check.get('status')}  "
          f"cache={rec.get('cache')}  step={timing.get('step')}s")
    if rec.get("evaluability_reason"):
        print(textwrap.fill("WHY: " + rec["evaluability_reason"], W))
    print(textwrap.fill("SUMMARY: " + (rec.get("summary") or ""), W))
    for f in check.get("first_findings") or []:
        print(textwrap.fill(f"  CHECK {f.get('question')} {f.get('where')}: {f.get('problem')}", W,
                            subsequent_indent="    "))
    for p in rec.get("premises") or []:
        print(f"-- {p.get('premise_id')} [{p.get('category')}]")
        print(textwrap.fill("   FACT: " + (p.get("empirical_fact") or ""), W, subsequent_indent="     "))
        print(textwrap.fill("   MECH: " + (p.get("economic_mechanism") or ""), W, subsequent_indent="     "))
    cites = rec.get("citations") or []
    quoted = sum(1 for c in cites if (c.get("exact_verbatim_quote") or "").strip())
    print(f"   CITATIONS ({len(cites)}, {quoted} with a verbatim quote): "
          + " | ".join(c.get("source_document", "") for c in cites))
    print()


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    a, b, case = sys.argv[1:]
    show(a, case)
    show(b, case)
    return 0


if __name__ == "__main__":
    sys.exit(main())
