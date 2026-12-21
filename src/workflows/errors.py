"""Errors shared by the three scoring clusters.

Lives in its own module because macro.py, micro.py and verification.py import
from one another; hanging a shared exception off any one of them is a cycle.
"""

class QualitativeLayerFailed(RuntimeError):
    """An LLM run could not author a step, and silently scoring it deterministically
    would hide that.

    2026-09-06: the qualitative layer is the ONLY scoring path for a real run.
    Before this, a step whose LLM call failed fell through to the deterministic
    scorer and was reported beside twenty-nine LLM-authored ones with nothing in
    the score to distinguish them -- measured once on OTLY Point 26, which came
    back deterministic inside an otherwise fully authored run. A run that cannot
    author a step now fails loudly instead.

    The deterministic scorers remain, reachable only with `router=None`. They are
    the offline/test path: roughly two hundred regression tests in
    tests/test_factor_scoring_fixes.py drive them directly to pin measurement
    fixes, and they are what those tests assert against. They are not a fallback
    for a live run any more.
    """
