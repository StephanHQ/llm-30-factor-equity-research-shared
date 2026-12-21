"""What this analysis has concluded so far, carried to the steps after it
(2026-10-17; on by default since 2026-10-18, HOMM_CARRY_FORWARD=0 turns it
off).

WHY
Until now no step saw what an earlier step concluded. Every step analysed the
same dossier from the start: the company steps were handed the macro block's
recession probability and nothing it argued, and the verification points
examined the Step 1 thesis -- written before any factor ran, its target the
engine's measured DCF -- rather than the thesis the twenty factors built.
Measured on the 2026-10-17 runs of two cases: in one, the macro steps aligned
with Homm's reading (none opposite) while six of its ten points reached the
opposite answer, five of them on that pre-analysis target; in the other,
Factor 17 and Point 21 used a DCF Factor 15 had just rejected.

HIS METHOD (course-pdf-34.pdf)
- Part 3 is "10 Faktor-Verifizierung", ending in "Positionsempfehlung nach
  Verifizierung" (p.8): the points verify "meine These", the thesis Parts 1
  and 2 built.
- "Der Total-Return-Ansatz versucht, sowohl den Bottom-up- (firmenspezifische
  Faktoren) sowie den Top-down-Ansatz (makrooekonomische Faktoren) zu
  kombinieren" (S4.1.7, p.14).
- Point 27 is there "um noch einmal zu reflektieren, ob vergebene Punkte sowie
  vorherige Verifizierungspunkte rational vergeben und beantwortet wurden"
  (S4.3.7, p.29).

WHAT A STEP IS SHOWN, IN HIS ORDER
- Factors 11-20: the bottom lines of Factors 1-10 (top-down feeds bottom-up).
- Points 21-30: the bottom lines of Factors 1-20, the thesis as the factors
  left it; Point 27 also those of the points before it.
- Every step from Factor 11 on: the `earlier_step` tool (router/step_tools.py),
  which returns any step that ran before it in full -- its premises, figures,
  calculations, the measured inputs it was given, the data it lacked, the
  independent check's findings and its own tool calls with their results.
- Factor 17 and Points 21-30: the valuation target becomes Factor 15's central
  scenario where Factor 15 named one -- the engine's DCF schedule on the
  assumptions that step set, labelled a scenario, the measured DCF beside it.

Off, nothing here changes a prompt or a step: every function returns its
input unchanged or an empty block, so the cached answers of runs made before
2026-10-18 replay byte for byte.

ON BY DEFAULT since it was measured on both cases (2026-10-18, Lockheed and
Cameco, full runs with Factor 15's DCF tool, LENS_PLAN.md section 15): each
run then holds one valuation instead of two, the points name the factors they
build on, and Point 27 reviews the earlier answers. The central scenario that
becomes the points' target exists only where Factor 15 runs with its DCF tool
(HOMM_STEP_TOOLS, which names Factor 15 by default); without it the target stays
the measured DCF.
"""

import os
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "HOMM_CARRY_FORWARD"

MACRO_STEPS = tuple(f"Factor {i}" for i in range(1, 11))
MICRO_STEPS = tuple(f"Factor {i}" for i in range(11, 21))
POINT_STEPS = tuple(f"Point {i}" for i in range(21, 31))
METHOD_ORDER = MACRO_STEPS + MICRO_STEPS + POINT_STEPS

# Factor 15's chosen scenario, once the engine has recomputed it, is the
# target's source in the thesis the later steps read.
VALUATION_SOURCE = "FACTOR15_SCENARIO"


def enabled() -> bool:
    return (os.environ.get(ENV) or "1").strip().lower() not in {"0", "false", "off", "no"}


def _key(ticker: Optional[str], as_of: Optional[str]) -> Tuple[str, str]:
    return (ticker or "").strip().upper(), (as_of or "").strip()


class _Run:
    def __init__(self) -> None:
        self.evaluations: Dict[str, Any] = {}      # step -> FactorEvaluationObject, in run order
        self.inputs: Dict[str, str] = {}           # step -> the measured inputs it was given
        self.tool_calls: Dict[str, List[Dict[str, Any]]] = {}
        self.valuation: Optional[Dict[str, Any]] = None


_RUNS: Dict[Tuple[str, str], _Run] = {}


def begin(ticker: Optional[str], as_of: Optional[str]) -> None:
    """Start an analysis: nothing concluded yet."""
    _RUNS[_key(ticker, as_of)] = _Run()


def _run(ticker: Optional[str], as_of: Optional[str]) -> _Run:
    return _RUNS.setdefault(_key(ticker, as_of), _Run())


def note_inputs(ticker: Optional[str], as_of: Optional[str], step_id: str, computed_inputs: str) -> None:
    if enabled():
        _run(ticker, as_of).inputs[step_id] = computed_inputs


def note_tool_calls(ticker: Optional[str], as_of: Optional[str], step_id: str,
                    calls: Optional[Sequence[Dict[str, Any]]]) -> None:
    if enabled() and calls:
        _run(ticker, as_of).tool_calls[step_id] = list(calls)


def record(ticker: Optional[str], as_of: Optional[str], evaluation: Any) -> None:
    """A finished step (answered or INCOMPLETE), for the steps after it."""
    if enabled() and evaluation is not None:
        _run(ticker, as_of).evaluations[evaluation.factor_id] = evaluation


# ----------------------------------------------------------------------------
# What a step is shown
# ----------------------------------------------------------------------------

def shown_steps(step_id: str) -> Tuple[str, ...]:
    """The earlier steps whose bottom lines go into this step's prompt."""
    if step_id in MICRO_STEPS:
        return MACRO_STEPS
    if step_id == "Point 27":
        return MACRO_STEPS + MICRO_STEPS + POINT_STEPS[:POINT_STEPS.index("Point 27")]
    if step_id in POINT_STEPS:
        return MACRO_STEPS + MICRO_STEPS
    return ()


def earlier_steps(step_id: str) -> Tuple[str, ...]:
    """Every step before this one in his order -- what the tool can return."""
    if step_id not in METHOD_ORDER or step_id in MACRO_STEPS:
        return ()
    return METHOD_ORDER[:METHOD_ORDER.index(step_id)]


def _state(ev: Any) -> str:
    c = getattr(ev, "conclusion", None)
    if c is None:
        return getattr(ev, "evaluability", None) or "INCOMPLETE"
    state = getattr(c, "evaluability", "") or "EVALUATED"
    check = getattr(c, "check", None)
    return f"{state}; independent check: {check.status}" if check is not None else state


_BLOCK_HEAD = {
    "micro": ("=== EARLIER STEPS OF THIS ANALYSIS: THE TOP-DOWN FACTORS ===\n"
              "Factors 1-10 of this analysis have answered the economy, the market and the industry; their bottom "
              "lines follow, each in its step's own words (an analysis, not a measurement). His method combines "
              "the top-down with the bottom-up reading (course-pdf-34 S4.1.7). Where your question turns on one "
              "of them, build on it, and where your evidence reads differently, say so and why."),
    "points": ("=== EARLIER STEPS OF THIS ANALYSIS: THE THESIS AS FACTORS 1-20 LEFT IT ===\n"
               "The verification points verify the investment thesis the twenty factors built (course-pdf-34, "
               "Part 3). Their bottom lines follow, each in its step's own words (an analysis, not a "
               "measurement). Verify that thesis: where your question turns on one of them, take it as the "
               "thesis's claim and test it; where your evidence reads differently, say so and why."),
    "point27": ("=== EARLIER STEPS OF THIS ANALYSIS: EVERY ANSWER BEFORE THIS POINT ===\n"
                "This point reflects once more whether the earlier steps and the verification points before it "
                "were answered rationally (course-pdf-34 S4.3.7). Their bottom lines follow, each in its step's "
                "own words."),
}
_TOOL_HINT = ("The earlier_step tool returns any of them in full: its premises, figures, calculations, the "
              "measured inputs it was given, the data it lacked, the independent check's findings and the tools "
              "it used.")


def block(step_id: str, ticker: Optional[str], as_of: Optional[str]) -> str:
    """The earlier bottom lines this step is shown, or "" (switch off, or none yet)."""
    if not enabled():
        return ""
    shown = shown_steps(step_id)
    run = _run(ticker, as_of)
    present = [s for s in shown if s in run.evaluations]
    if not present:
        return ""
    head = _BLOCK_HEAD["point27" if step_id == "Point 27" else "micro" if step_id in MICRO_STEPS else "points"]
    parts = [head, _TOOL_HINT]
    for sid in present:
        ev = run.evaluations[sid]
        summary = (getattr(getattr(ev, "conclusion", None), "summary", "") or "").strip()
        parts.append(f"--- {sid} -- {getattr(ev, 'factor_name', '')} [{_state(ev)}]\n"
                     + (summary or "(no conclusion: the step was not answered)"))
    if step_id in POINT_STEPS and run.valuation is not None:
        parts.append("--- The valuation target these points use\n" + valuation_line(run.valuation))
    return "\n\n" + "\n\n".join(parts)


def full_text(ev: Any, inputs: str = "", calls: Optional[Sequence[Dict[str, Any]]] = None) -> str:
    """One earlier step in full, as the earlier_step tool returns it."""
    c = getattr(ev, "conclusion", None)
    lines = [f"{ev.factor_id} -- {getattr(ev, 'factor_name', '')}", f"State: {_state(ev)}"]
    why = getattr(c, "evaluability_reason", "") or getattr(ev, "evaluability_reason", "")
    if why:
        lines.append(f"Why: {why}")
    lines.append("Conclusion: " + ((getattr(c, "summary", "") or "").strip() or "(none)"))
    lines.append("Premises:")
    for p in getattr(ev, "structured_premises", None) or []:
        src = ""
        if getattr(p, "source_quote", ""):
            src = f" | Source: {getattr(p, 'source_section', '') or getattr(p, 'source_document', '')} " \
                  f"\"{p.source_quote}\""
        lines.append(f"  {p.premise_id}. Fact: {p.empirical_fact} | Mechanism: {p.economic_mechanism} | "
                     f"Implication: {p.decision_implication}{src}")
    calcs = getattr(ev, "calculated_metrics", None) or []
    if calcs:
        lines.append("Calculations:")
        for k in calcs:
            lines.append(f"  {k.calculation_id}: {k.applied_formula_text} = {k.calculated_output}")
    if inputs:
        lines.append("The measured inputs it was given:\n" + inputs)
    wanted = getattr(c, "data_wanted", None) or []
    if wanted:
        lines.append("Data it said it lacked:")
        lines.extend(f"  [{d.status}] {d.data}" + (f" (for: {d.question})" if d.question else "") for d in wanted)
    check = getattr(c, "check", None)
    if check is not None:
        lines.append(f"Independent check: {check.status}" + (f" -- {check.reason}" if check.reason else ""))
        for label, found in (("First check found", check.first_findings), ("Still found", check.findings)):
            for f in found:
                lines.append(f"  {label} [{f.where}, {f.question}]: {f.problem} (the answer said \"{f.answer_says}\""
                             + (f"; the inputs say \"{f.inputs_say}\"" if f.inputs_say else "") + ")"
                             + (f" -- the step: {f.step_response}" if f.step_response else ""))
    lines.extend(_tool_call_lines(ev.factor_id, calls))
    return "\n".join(lines)


# A step's own DCF scenarios are part of its analysis and short; they are shown
# whole. What it read of another step is named, not repeated -- the asking step
# reads that step itself -- and what it fetched is served on request: shown in
# full inside every later step's reading, one 2026-10-17 run's Factor 15 text
# had grown to 511,000 characters (it held Factor 14's, which held Factor
# 13's ...) and a check that read six of them overflowed the model's context.
_INLINE_TOOLS = {"dcf_valuation"}


def _tool_call_lines(step_id: str, calls: Optional[Sequence[Dict[str, Any]]]) -> List[str]:
    lines: List[str] = []
    n = 0
    for call in calls or []:
        tool = call.get("tool")
        arguments = call.get("arguments") or {}
        args = ", ".join(f"{k}={v}" for k, v in arguments.items())
        result = call.get("result", "") or ""
        if tool == "earlier_step":
            lines.append(f"It read {arguments.get('step')} with earlier_step"
                         + (f" (its document {arguments.get('document')})" if arguments.get("document") else "")
                         + "; read that step the same way.")
        elif tool in _INLINE_TOOLS:
            lines.append(f"Its tool call {tool}({args}):\n{result}")
        else:
            n += 1
            first = next((x for x in result.strip().splitlines() if x.strip()), "")
            lines.append(f"Its tool call {tool}({args}) -- document {n}: {first} [{len(result):,} characters; "
                         f"earlier_step with step \"{step_id}\" and document {n} returns it whole]")
    return lines


def fetched_documents(calls: Optional[Sequence[Dict[str, Any]]]) -> List[str]:
    """What a step fetched, in the numbering _tool_call_lines gives it."""
    return [call.get("result", "") or "" for call in calls or []
            if call.get("tool") != "earlier_step" and call.get("tool") not in _INLINE_TOOLS]


def tool_records(step_id: str, ticker: Optional[str], as_of: Optional[str]) -> Dict[str, Dict[str, Any]]:
    """step -> {"text": it in full, "documents": what it fetched, whole}, for
    every step before this one that has run."""
    if not enabled():
        return {}
    run = _run(ticker, as_of)
    return {sid: {"text": full_text(run.evaluations[sid], run.inputs.get(sid, ""), run.tool_calls.get(sid)),
                  "documents": fetched_documents(run.tool_calls.get(sid))}
            for sid in earlier_steps(step_id) if sid in run.evaluations}


def normalize_step(name: str) -> Optional[str]:
    """'Factor 15', 'factor15', 'F15', 'P21' -> the step id; None if not one."""
    m = re.fullmatch(r"\s*(factor|point|f|p)\s*(\d{1,2})\s*", (name or "").lower())
    if not m:
        return None
    n = int(m.group(2))
    sid = f"Factor {n}" if m.group(1) in ("factor", "f") else f"Point {n}"
    return sid if sid in METHOD_ORDER else None


# ----------------------------------------------------------------------------
# Factor 15's valuation as the thesis target
# ----------------------------------------------------------------------------

def set_valuation(ticker: Optional[str], as_of: Optional[str], valuation: Optional[Dict[str, Any]]) -> None:
    if enabled():
        _run(ticker, as_of).valuation = valuation


def valuation(ticker: Optional[str], as_of: Optional[str]) -> Optional[Dict[str, Any]]:
    return _run(ticker, as_of).valuation if enabled() else None


# HOMM_SCENARIO_RANGE=1 (2026-10-18; off by default until measured, Rule 5):
# the points are shown every scenario Factor 15 ran with its DCF tool, each
# recomputed by the engine, beside the central one. Which scenario an answer
# calls central is a choice: repeated answers to the same prompt named
# different ones (measured 2026-10-18 on two cases, LENS_PLAN.md s.17), and the
# target the points verify moved with the choice while the range did not.
SCENARIO_RANGE_ENV = "HOMM_SCENARIO_RANGE"


def scenario_range_enabled() -> bool:
    return (os.environ.get(SCENARIO_RANGE_ENV) or "").strip().lower() in {"1", "true", "on", "yes"}


def valuation_line(v: Dict[str, Any]) -> str:
    from ..dal.fx import money
    ccy = v.get("currency")
    line = (f"Factor 15's central scenario \"{v['label']}\": {money(v['value_per_share'], ccy, '.2f')} a share "
            f"against the price {money(v['price'], ccy, '.2f')} ({v['upside_pct']:+.1f}%) -- the engine's DCF "
            f"schedule on the assumptions Factor 15 set ({v['set_in_call'] or 'none'}), a scenario on stated "
            f"assumptions, not a measurement. The measured DCF beside it: {v.get('measured_basis') or 'none'}.")
    scenarios = v.get("scenarios") or []
    if scenarios:
        values = [s["value_per_share"] for s in scenarios]
        line += (f" Every scenario Factor 15 ran, each recomputed by the engine: "
                 + "; ".join(f"\"{s['label']}\" {money(s['value_per_share'], ccy, '.2f')} ({s['upside_pct']:+.1f}%)"
                             for s in scenarios)
                 + f" -- a range of {money(min(values), ccy, '.2f')} to {money(max(values), ccy, '.2f')}. Weigh the "
                   f"thesis against the range, not only against the central choice.")
    return line


def thesis_with_valuation(archetype: Any, ticker: Optional[str], as_of: Optional[str]) -> Any:
    """The thesis with Factor 15's central scenario as its target, the stop
    kept and the CRV recomputed with the one formula -- or the thesis as it is
    (switch off, or no scenario named)."""
    v = valuation(ticker, as_of)
    if archetype is None or v is None:
        return archetype
    # The measured DCF's own line, from the thesis Step 1 wrote, beside it.
    v.setdefault("measured_basis", getattr(archetype, "target_price_basis", "") or "")
    from ..analytics.target_price import compute_crv_ratio
    stop = getattr(archetype, "stop_loss_price", None)
    is_long = getattr(archetype, "is_long_candidate", True)
    # A neutral class carries no direction and no stop (2026-11-14): no CRV.
    crv = (compute_crv_ratio(v["price"], stop, v["value_per_share"], "LONG" if is_long else "SHORT")
           if stop is not None and is_long is not None and v.get("price") else None)
    return archetype.model_copy(update={
        "target_price": v["value_per_share"],
        "target_price_source": VALUATION_SOURCE,
        "target_price_basis": valuation_line(v),
        "crv_ratio": crv,
    })
