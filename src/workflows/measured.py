"""The measurements this engine computes, formatted for the model that scores them.

2026-09-06, the deterministic-scorer removal. `data_context` and
`raw_metric_facts` are built by every one of the thirty step evaluators and used
to carry that step's measured values. Until now they were read by exactly one
consumer -- the deterministic fallback scorer at the bottom of each
`_synthesize_*` helper -- and by `evaluate_factor_structured`, the no-dossier
branch. The dossier path the pipeline actually takes never saw them.

That is the generalisation of the Factor 1 finding of the same day: a
measurement that does not reach the model is not an input to the score, however
carefully it was computed. Factor 1 was fixed by hand-writing its measurements
into a `custom_rubric`; ten macro factors have one, one micro factor does, and
no verification point does. Rather than hand-write nineteen more, the strings
the evaluators already build are routed into the same `computed_inputs` slot of
the method rubric (src/router/prompts.py::build_unconstrained_factor_prompt).

A factor that also passes its own `custom_rubric` keeps it: the hand-written
block leads, because it carries framing the raw strings cannot (Homm's band for
a measured cycle phase, a sign convention, a named judgment call), and the raw
measurements follow it.
"""

import re
from typing import List, Optional


MEASURED_HEADER = "MEASURED BY THIS ENGINE (real values, computed point-in-time for this ticker and date)"


def format_measured_inputs(
    data_context: str,
    raw_metric_facts: List[str],
    custom_rubric: Optional[str] = None,
) -> Optional[str]:
    """Fold a step's measured values into one `computed_inputs` block.

    Returns None only when there is genuinely nothing measured to pass, which
    leaves the method rubric exactly as it was rather than handing the model an
    empty header and inviting it to fill the gap.
    """
    blocks: List[str] = []
    if custom_rubric and custom_rubric.strip():
        blocks.append(custom_rubric.strip())

    facts = [f.strip() for f in (raw_metric_facts or []) if f and f.strip()]
    ctx = (data_context or "").strip()
    if facts or ctx:
        measured = [MEASURED_HEADER + ":"]
        if ctx:
            measured.append(f"Context: {ctx}")
        for fact in facts:
            measured.append(f"- {fact}")
        measured.append(
            "These are measurements, not starting guesses. Where a value "
            "reads UNAVAILABLE or DATA_UNAVAILABLE the engine could not resolve it -- say so "
            "and reason without it; do NOT substitute a figure from memory. If the evidence "
            "genuinely contradicts a measured value, name the contradicting evidence openly "
            "rather than silently replacing the number."
        )
        blocks.append("\n".join(measured))

    return "\n\n".join(blocks) if blocks else None


# The two marks a measured input carries when the engine could not resolve it.
_GAP_MARK = re.compile(r"\b(?:DATA_)?UNAVAILABLE\b")


def unavailable_inputs(raw_metric_facts: List[str], custom_rubric: Optional[str] = None) -> List[str]:
    """The measured inputs a step showed the model as UNAVAILABLE, verbatim --
    the step's line in the run's coverage report (user decision 2026-09-27 (b)).

    Read from the same strings the model reads: every fact, and every line of
    a hand-written `custom_rubric`, split at " | " where one line joins several
    measurements, keeping each segment that carries an UNAVAILABLE mark. A
    segment is kept whole rather than cut to its label: "REAL_MACRO_REGIME:
    EXPANSION -- UNAVAILABLE" lacks only its rationale, and the label alone
    would claim the regime itself was missing.
    """
    lines = [str(f) for f in (raw_metric_facts or []) if f]
    if custom_rubric:
        lines += custom_rubric.splitlines()
    out: List[str] = []
    for line in lines:
        for seg in line.split(" | "):
            seg = seg.strip().lstrip("-\u2022 ").strip()
            if seg and _GAP_MARK.search(seg) and seg not in out:
                out.append(seg)
    return out
