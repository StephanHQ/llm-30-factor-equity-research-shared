"""Whether a run is complete: every step authored, or which were not.

A step the model could not author after its retry is INCOMPLETE (user decision
2026-09-27 (b)), and so is the run: the analysis that was written stands, and
the report names what is missing.

Until 2026-10-15 this module also wrote the overall verdict -- LONG / SHORT /
NO_POSITION -- from the steps' grades, with Factor 19's red flag ruling LONG
out. The grading was removed (user decision: the engine is the analysis alone,
compared with Homm's own analysis by its content), and the verdict with it.
"""
from typing import List, Literal, NamedTuple

from ..schemas.factor import FactorEvaluationObject


class RunConclusion(NamedTuple):
    run_status: Literal["COMPLETE", "INCOMPLETE"]
    incomplete_reasons: List[str]


def conclude_run(steps: List[FactorEvaluationObject]) -> RunConclusion:
    """COMPLETE when every step was authored; otherwise INCOMPLETE, with each
    step that was not and why."""
    incomplete = [f for f in steps if f.evaluability == "INCOMPLETE"]
    if incomplete:
        return RunConclusion("INCOMPLETE", [
            f"{f.factor_id} {f.factor_name}: {f.evaluability_reason}" for f in incomplete])
    return RunConclusion("COMPLETE", [])
