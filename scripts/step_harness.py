#!/usr/bin/env python3
"""
scripts/step_harness.py -- per-step A/B harness for the 30-factor engine.

WHY THIS EXISTS
Every prior calibration run in this project compared TOTALS. That is what let
compensating errors read as calibration: an audit of all 180 step-cases found
only 15 of 120 scored cells agreeing with Homm on both the number and the
reasoning, while 70 landed the right number by measuring something he never
asked about. A harness that diffs scores alone would have missed all 70.

So this records, for every step, its BASIS -- its conclusion and the empirical
facts its premises rest on. A rebuild is judged on whether the basis moved toward
Homm's driver. There is no grade to compare (user decision 2026-10-15: the engine
is the analysis alone, compared with Homm's own by its content --
scripts/compare_step_reasoning.py sets a step beside his section).

USAGE
  # capture a variant
  PYTHONPATH=. .venv/bin/python scripts/step_harness.py capture --variant baseline

  # compare two captured variants, step by step
  PYTHONPATH=. .venv/bin/python scripts/step_harness.py diff baseline after

  # the reasoning-depth proxies of a capture
  PYTHONPATH=. .venv/bin/python scripts/step_harness.py quality baseline

Captures land in reports/harness/<variant>.json and are plain JSON on purpose --
they are meant to be diffed, committed alongside a change, and read by a human.
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config_env  # noqa: F401  -- load .env regardless of entry point
from src.logging_setup import configure_logging  # noqa: E402
from src.pipeline import Homm30FactorPipeline

ROOT = Path(__file__).resolve().parent.parent
CASES_FILE = ROOT / "tests" / "data" / "homm_case_studies.json"
OUT_DIR = ROOT / "reports" / "harness"

# Fingerprints of the deterministic fallback's own generated prose. A step whose
# premises carry one of these was NOT authored by the model, whatever the run's
# configuration claimed -- this is how a silently-degraded run is detected.
DETERMINISTIC_TEMPLATES = (
    "directly governs baseline cyclical operating capacity",
    "provides empirical validation of operational momentum",
    "acts as an operational or valuation friction against unconstrained multiple expansion",
)

# Markers that a step ran on a degraded / absent / fixture-only input rather than
# a real measurement. Kept here rather than inferred, so the count is auditable.
DEGRADED_MARKERS = re.compile(
    r"UNAVAILABLE|EQUAL_SPLIT|NO_REAL|INSUFFICIENT|FIXTURE|unavailable|fallback",
)


def _case_list():
    gt = json.loads(CASES_FILE.read_text())
    return gt["cases"]


# ---------------------------------------------------------------------------
# QUALITY METRICS
#
# MAE tracked whether the SCORE was near Homm's (until the scores went, 2026-09-27).
# Nothing tracked whether the REASONING was, and the two diverged badly: an audit of all 180 step-cases found
# only 15 of 120 agreeing on both, while 70 landed the right number from the
# wrong measurement. These four are the deterministic proxies for depth --
# computable without re-running an adversarial adjudication, and each pinned to
# a specific defect measured on the real engine:
#
#   template_ratio     90 premises collapsed into 34 mechanism skeletons, the
#                      most common used 10 times in one report. A premise whose
#                      sentence is chosen by slot position says nothing about
#                      the company.
#   circular_ratio     70% of decision implications restated the score they were
#                      meant to justify ("Anchors the fundamental factor rating
#                      floor at MODERATE_MOAT: OPERATING_MARGIN=13.2%").
#   grounded_ratio     0 of 90 evidence citations quoted a real document. Every
#                      "verbatim quote" was the engine's own generated metric
#                      string, attributed to a filing it never opened.
#   llm_authored       the deterministic fallback IS the templated path, so the
#                      share of steps the model actually authored is the ceiling
#                      on how much of the above can improve.
# ---------------------------------------------------------------------------

_NUM = re.compile(r"[-+]?\d*\.?\d+")
_CAPS = re.compile(r"\b[A-Z][A-Z0-9_]{3,}\b")
_PARENS = re.compile(r"\([^)]*\)")
# An implication is circular when it talks about the step's own grade instead of
# the decision -- in the old numeric words or the new ones.
_CIRCULAR = re.compile(r"\bscore\b|\bcalibrat|\brating\b|/10\b|\bgrade[sd]?\b|\bverdict\b|"
                       r"\b(?-i:HIGH|NEUTRAL|LOW)\b", re.I)


def _skeleton(s: str) -> str:
    """Sentence with its injected metric name and values removed.

    Two premises that differ only in which metric was substituted into the same
    template collapse to the same skeleton -- which is the point: that is
    mail-merge, not analysis.
    """
    s = _PARENS.sub("()", s or "")
    s = _CAPS.sub("X", s)
    s = _NUM.sub("N", s)
    return re.sub(r"\s+", " ", s).strip()


def _quality_metrics(factors) -> dict:
    mechs, impls, cites = [], [], []
    for f in factors:
        for pr in (f.structured_premises or []):
            mechs.append(pr.economic_mechanism or "")
            impls.append(pr.decision_implication or "")
        cites.extend(f.grounding_evidence or [])

    n_m, n_i, n_c = len(mechs), len(impls), len(cites)
    skeletons = {_skeleton(m) for m in mechs if m.strip()}
    # An implication is circular only when it mentions the score AND says nothing
    # else. Refined 2026-09-01: the first version flagged any score mention,
    # which marked "51% forward P/E discount ... supports Long conviction at
    # $339.14 toward a $634.58 target" as circular -- that is a real
    # recommendation that happens to reference the band. What is actually
    # wrong is a restatement with no independent content, e.g. "Anchors the
    # fundamental factor rating floor at MODERATE_MOAT: OPERATING_MARGIN=13.2%".
    def _is_circular(s: str) -> bool:
        if not _CIRCULAR.search(s or ""):
            return False
        # Strip the score-talk and see whether anything of substance remains.
        residue = _CIRCULAR.sub(" ", s or "")
        residue = re.sub(r"[^A-Za-z ]", " ", residue)
        return len(residue.split()) < 8
    circular = sum(1 for i in impls if _is_circular(i))
    # A citation is GROUNDED only if it carries a locator into a real document
    # (a URL, or a page/section reference). A hash over the engine's own string
    # proves nothing about a filing.
    grounded = sum(
        1 for g in cites
        if (getattr(g, "source_url", None) or "").strip()
        or (getattr(g, "page_or_coordinate", "") or "").strip()
    )
    return {
        "premises": n_m,
        "distinct_mechanism_skeletons": len(skeletons),
        # 1.0 = every premise has its own sentence; 0.05 = 90 premises, ~5 templates.
        "template_ratio": round(len(skeletons) / n_m, 3) if n_m else None,
        "circular_implication_ratio": round(circular / n_i, 3) if n_i else None,
        "citations": n_c,
        "grounded_citation_ratio": round(grounded / n_c, 3) if n_c else None,
    }


def _step_record(f):
    c = f.conclusion
    summary = (c.summary if c else "") or ""
    facts = [(p.empirical_fact or "") for p in (f.structured_premises or [])]
    mechanisms = " ".join((p.economic_mechanism or "") for p in (f.structured_premises or []))
    basis_blob = " | ".join([summary] + facts)
    return {
        "id": int(f.factor_id.split()[1]),
        "name": f.factor_name,
        # Whether the step could be answered (2026-09-28).
        "evaluability": f.evaluability,
        "evaluability_reason": f.evaluability_reason,
        "unavailable_inputs": list(f.unavailable_inputs),
        "summary": summary,
        "facts": facts,
        # What the step says it lacked (2026-10-07): the data, which of Homm's
        # questions it would answer, MISSING or UNAVAILABLE.
        "data_wanted": [d.model_dump() for d in c.data_wanted] if c is not None else [],
        # The independent check of the analysis (src/router/step_check.py):
        # PASSED / RESOLVED / FLAGGED / NOT_CHECKED with its findings, or None
        # (not checked).
        "check": c.check.model_dump() if c is not None and c.check is not None else None,
        # Kept as a tripwire, not a measurement. The deterministic scorer that
        # produced these signatures -- a "METRIC_FLOOR: " prefix on the
        # calibration floor, the three fixed premise templates -- was deleted on
        # 2026-09-06, so every step in a completed run is model-authored by
        # construction and this should now read "llm" every time. If it ever
        # reads "deterministic" again, something has grown a second path.
        # An INCOMPLETE step was not authored at all: counted as "llm", a run
        # that hit the account's usage limit after two steps printed
        # llm_authored=20/20 (2026-10-07).
        "authored_by": ("none" if f.evaluability == "INCOMPLETE"
                        else "deterministic" if any(tpl in mechanisms for tpl in DETERMINISTIC_TEMPLATES)
                        else "llm"),
        "degraded": bool(DEGRADED_MARKERS.search(basis_blob)),
        "n_calcs": len(f.calculated_metrics or []),
        "n_evidence": len(f.grounding_evidence or []),
    }


def capture(variant: str, only: str | None, include_points: bool = False):
    cases = _case_list()
    if only:
        keep = {k.strip().upper() for k in only.split(",")}
        cases = {k: v for k, v in cases.items() if k in keep}
        if not cases:
            raise SystemExit(f"--only matched no cases. Known: {sorted(_case_list())}")

    pipeline = Homm30FactorPipeline()
    out = {"variant": variant, "cases": {}}
    for key, meta in cases.items():
        t0 = time.time()
        print(f"=== {key} ({meta['ticker']} @ {meta['as_of_date']})", flush=True)
        try:
            rep = pipeline.analyze_ticker(
                meta["listing"], as_of_date=meta["as_of_date"],
                auto_export=False, skip_charts=True, include_points=include_points,
            )
        except Exception as exc:  # a failed case must not lose the ones already captured
            print(f"    ERROR: {type(exc).__name__}: {exc}", flush=True)
            out["cases"][key] = {"error": f"{type(exc).__name__}: {exc}", "elapsed": round(time.time() - t0, 1)}
            _write(variant, out)
            continue

        steps = [_step_record(f) for f in list(rep.macro_factors) + list(rep.micro_factors)]
        points = [_step_record(f) for f in rep.verification_points]
        llm_n = sum(1 for s in steps if s["authored_by"] == "llm")
        quality = _quality_metrics(list(rep.macro_factors) + list(rep.micro_factors) + list(rep.verification_points))
        out["cases"][key] = {
            "ticker": meta["ticker"], "as_of_date": meta["as_of_date"],
            "run_status": rep.run_status,
            "incomplete_reasons": list(rep.incomplete_reasons),
            "steps": steps, "points": points,
            "llm_authored_factors": llm_n,
            # Homm's method covers 30 steps, not 20: points 21-30 carry his
            # falsification
            # and edge questions, which is exactly the part a deterministic
            # fallback cannot write. Counted separately so "the whole method is
            # LLM-authored" is a claim that can be checked rather than assumed.
            "llm_authored_points": sum(1 for s in points if s["authored_by"] == "llm"),
            "quality": quality,
            "degraded_cells": sum(1 for s in steps if s["degraded"]),
            "elapsed": round(time.time() - t0, 1),
        }
        # Cache hits are the reproducibility signal, not a performance note: two
        # runs of identical code moved 14 of 30 steps (total 123 -> 122) purely
        # because their prompts missed the cache and the model resampled. A run
        # that reports misses is a run whose steps are not reproducible.
        cs = getattr(pipeline.router, "step_cache", None)
        cache_note = f" cache={cs.hits}h/{cs.misses}m" if cs is not None else ""
        pts_note = f"+{out['cases'][key]['llm_authored_points']}/10" if points else " (points not run)"
        print(f"    run={out['cases'][key]['run_status']} "
              f"llm_authored={llm_n}/20{pts_note} "
              f"degraded={out['cases'][key]['degraded_cells']}/20 "
              f"| tmpl={quality['template_ratio']} circ={quality['circular_implication_ratio']} "
              f"grounded={quality['grounded_citation_ratio']}{cache_note} "
              f"({time.time() - t0:.0f}s)", flush=True)
        _write(variant, out)

    _write(variant, out)
    print(f"\nwrote {OUT_DIR / (variant + '.json')}")
    return out


def _write(variant, out):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"{variant}.json").write_text(json.dumps(out, indent=1) + "\n")


def _load(variant):
    p = OUT_DIR / f"{variant}.json"
    if not p.exists():
        raise SystemExit(f"no capture at {p}. Run: step_harness.py capture --variant {variant}")
    return json.loads(p.read_text())


def _basis_changed(a, b):
    """Did the step's stated reasoning change -- its conclusion or its facts?"""
    return (a["summary"], tuple(a["facts"])) != (b["summary"], tuple(b["facts"]))


def diff(va: str, vb: str):
    A, B = _load(va), _load(vb)
    print(f"{va}  ->  {vb}\n")
    for key in [k for k in A["cases"] if k in B["cases"]]:
        a, b = A["cases"][key], B["cases"][key]
        if "error" in a or "error" in b:
            print(f"{key}: SKIPPED (error in a capture)\n")
            continue
        print(f"{key}: run {a['run_status']} -> {b['run_status']}")
        sa = {s["id"]: s for s in a["steps"] + a["points"]}
        sb = {s["id"]: s for s in b["steps"] + b["points"]}
        moved = 0
        for i in sorted(sa):
            if i not in sb:
                continue
            x, y = sa[i], sb[i]
            dstate = x["evaluability"] != y["evaluability"]
            dbasis = _basis_changed(x, y)
            if not dstate and not dbasis:
                continue
            moved += 1
            tag = "F" if i <= 20 else "P"
            mark = []
            if dstate:
                mark.append(f"{x['evaluability']} -> {y['evaluability']}")
            if dbasis:
                mark.append("BASIS CHANGED")
            if x["authored_by"] != y["authored_by"]:
                mark.append(f"{x['authored_by']}->{y['authored_by']}")
            if x["degraded"] != y["degraded"]:
                mark.append("degraded" if y["degraded"] else "no longer degraded")
            print(f"   {tag}{i:<3} {x['name'][:34]:<36} {' · '.join(mark)}")
            if dbasis:
                print(f"        was: {x['summary'][:96]}")
                print(f"        now: {y['summary'][:96]}")
        if not moved:
            print("   (no step changed)")
        print()


def quality(variant: str):
    """Report the four reasoning-depth proxies.

    They measure FORM, and form and judgment move independently: whether the
    reasoning is Homm's is read against his own sections
    (scripts/compare_step_reasoning.py).
    """
    V = _load(variant)
    print(f"variant: {variant}\n")
    print(f"{'case':<6}{'LLM-authored':>14}{'template':>10}{'circular':>10}{'grounded':>10}{'degraded':>10}")
    print(f"{'':6}{'factors+points':>14}{'ratio':>10}{'implic.':>10}{'cites':>10}{'cells':>10}")
    agg = {"template_ratio": [], "circular_implication_ratio": [], "grounded_citation_ratio": []}
    for key, c in V["cases"].items():
        if "error" in c:
            continue
        q = c.get("quality") or {}
        for k in agg:
            if q.get(k) is not None:
                agg[k].append(q[k])
        fmt = lambda v: f"{v:.2f}" if isinstance(v, (int, float)) else "-"
        # `llm_authored_points` is absent from captures taken before it was
        # added; show the factor count alone there rather than inventing a zero.
        pts = c.get("llm_authored_points")
        authored = f"{c['llm_authored_factors']}/20" + (f"+{pts}/10" if pts is not None else "")
        print(f"{key:<6}{authored:>14}"
              f"{fmt(q.get('template_ratio')):>10}{fmt(q.get('circular_implication_ratio')):>10}"
              f"{fmt(q.get('grounded_citation_ratio')):>10}{c['degraded_cells']:>7}/20")
    if agg["template_ratio"]:
        m = lambda k: sum(agg[k]) / len(agg[k])
        print(f"\n{'MEAN':<6}{'':>14}{m('template_ratio'):>10.2f}"
              f"{m('circular_implication_ratio'):>10.2f}{m('grounded_citation_ratio'):>10.2f}")
    print("\nHOW TO READ")
    print("  template ratio  distinct mechanism sentences / premises. 1.00 = every premise")
    print("                  reasons on its own terms. Low = mail-merge: the sentence is")
    print("                  picked by slot position and the metric name is injected.")
    print("  circular        share of decision implications that restate the grade they")
    print("                  exist to justify. Lower is better; 0.00 is the target.")
    print("  grounded        share of evidence citations carrying a real locator (URL or")
    print("                  page/section) into a document. A SHA-256 over the engine's own")
    print("                  generated string proves nothing about a filing.")
    print("  LLM-authored    the deterministic fallback IS the templated path, so this is")
    print("                  the ceiling on how far the three ratios above can move.")


def main():
    configure_logging()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("capture"); c.add_argument("--variant", required=True)
    c.add_argument("--only", default=None)
    # Factors 1-20 by default, like main.py; Points 21-30 on demand (2026-11-01).
    c.add_argument("--points", action="store_true", help="also capture Points 21-30")
    d = sub.add_parser("diff"); d.add_argument("a"); d.add_argument("b")
    q = sub.add_parser("quality"); q.add_argument("variant")
    a = ap.parse_args()
    if a.cmd == "capture":
        capture(a.variant, a.only, include_points=a.points)
    elif a.cmd == "diff":
        diff(a.a, a.b)
    else:
        quality(a.variant)


if __name__ == "__main__":
    main()
