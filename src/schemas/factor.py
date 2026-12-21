"""
Factor evaluation schema and context objects for Florian Homm's 30 Factors.
Embraces deeply nested evidence citations, AST-verified calculations, and structured premises.
"""

from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field
from .core import (
    StepState,
    EvidenceCitationObject,
    GroundingObject,
    StrictDateObject,
    StrictCalculationObject,
    StructuredPremise,
    StepCheck,
    StepConclusion,
    StrictThoughtsObject,
)


FactorCategory = Literal["PART_1_MACRO", "PART_2_MICRO", "PART_3_VERIFICATION"]


class FactorEvaluationObject(BaseModel):
    """One of Homm's 30 steps: its evidence, premises and conclusion."""
    factor_id: str = Field(
        description="Exact Homm Factor ID: 'Factor 1' through 'Factor 20', or 'Point 21' through 'Point 30'"
    )
    factor_name: str = Field(description="Official Homm factor title (e.g. Peergroup Bewertung)")
    factor_category: FactorCategory = Field(
        default="PART_1_MACRO", description="Category grouping in Homm 30-factor framework"
    )
    # The analysis date the step's inputs are point-in-time to; None when the
    # step was run without one (it used to be a literal 2026-08-13 in every step).
    data_date: Optional[StrictDateObject] = None
    grounding_evidence: List[EvidenceCitationObject] = Field(
        default_factory=list, description="Verbatim quotes and SHA-256 cryptographic citations"
    )
    calculated_metrics: List[StrictCalculationObject] = Field(
        default_factory=list, description="AST-verified formula calculations and operands"
    )
    structured_premises: List[StructuredPremise] = Field(
        default_factory=list, description="Structured logical argument nodes"
    )
    # What the step concludes (StepConclusion), in prose. It replaced the
    # numeric calibration defense on 2026-09-27; the grade or verdict in words
    # that a graded run added went on 2026-10-15 (the engine is the analysis
    # alone).
    conclusion: Optional[StepConclusion] = Field(
        default=None, description="The step's conclusion"
    )
    analytical_reasoning: StrictThoughtsObject
    # The one red flag the course names: a Beneish M-Score in the manipulator
    # zone under Factor 19 (course weight 200%, the only non-1.0 weight in its
    # material). A finding of the step, printed beside it.
    is_red_flag_triggered: bool = Field(
        default=False, description="True when Factor 19's Beneish M-Score is in the manipulation zone"
    )
    # Whether the step could be answered (user decision 2026-09-27 (b)): the
    # model's own EVALUATED / NOT_COMPUTABLE / NOT_EVALUABLE, lifted off the
    # conclusion, or INCOMPLETE when the model could not author the step after
    # one step-level retry (src/workflows/_step_kit.attempt_step) -- in which
    # case there is no conclusion and the run is INCOMPLETE. None only on a
    # step built without a conclusion by hand.
    evaluability: Optional[StepState] = Field(
        default=None, description="EVALUATED, NOT_COMPUTABLE, NOT_EVALUABLE or INCOMPLETE")
    evaluability_reason: str = Field(default="", description="Why the step was not EVALUATED")
    unavailable_inputs: List[str] = Field(
        default_factory=list, description="Measured inputs the step was given as UNAVAILABLE, verbatim")
    associated_chart_ids: List[str] = Field(
        default_factory=list, description="IDs of charts generated for this factor"
    )

    def model_post_init(self, __context: Any) -> None:
        """Lift whether the step could be answered off the conclusion, where
        the qualitative layer returns it, so every consumer reads it from the
        step itself."""
        if self.conclusion is None:
            return
        if self.evaluability is None:
            self.evaluability = self.conclusion.evaluability
            self.evaluability_reason = self.evaluability_reason or self.conclusion.evaluability_reason
            self.unavailable_inputs = self.unavailable_inputs or list(self.conclusion.unavailable_inputs)


def outcome_label(f: FactorEvaluationObject) -> str:
    """How a step ended, in the words every report prints: EVALUATED, NOT
    COMPUTABLE, NOT EVALUABLE or INCOMPLETE. One function so the markdown
    report, the CLI, the PDF and the workbook cannot disagree."""
    return f.evaluability.replace("_", " ") if f.evaluability else "NOT RECORDED"


def check_note(f: FactorEvaluationObject) -> str:
    """The independent check's outcome (src/router/step_check.py) in one line
    for the PDF and the workbook (the markdown report lists each finding):
    empty for a step whose check passed or did not run."""
    c = f.conclusion
    if c is None:
        return ""
    return _check_note(c.check, "Independent check", "answer")


def _check_note(chk: Optional[StepCheck], title: str, noun: str) -> str:
    if chk is None or chk.status == "PASSED":
        return ""
    if chk.status == "NOT_CHECKED":
        return f"{title} not completed: {chk.reason}."
    if chk.status == "RESOLVED":
        return (f"{title}: {len(chk.first_findings)} problem(s) found in the first {noun}; "
                f"resolved on a second {noun}.")
    return f"{title} FLAGGED, still disputed: " + " ".join(x.problem for x in chk.findings)


class MacroClusterContext(BaseModel):
    """Aggregated state from Step 4 Macro Cluster (Factors 1 to 10).

    No stand-in defaults (2026-09-26): a 0.0 subtotal, "neutral" rates,
    "moderate" inflation, a Factor 1 score of 5 and a 15% recession
    probability used to stand in for values nobody measured.
    """
    factor_evaluations: Dict[str, FactorEvaluationObject] = Field(default_factory=dict)
    rates_environment: Optional[str] = Field(default=None, description="Rates environment (e.g. rate_hikes, rate_cuts, neutral); UNAVAILABLE/None when fed funds not measured")
    inflation_trend: Optional[str] = Field(default=None, description="Inflation trend; UNAVAILABLE/None when CPI not measured")
    recession_risk_score: Optional[float] = Field(default=None, description="Measured macro recession probability; None when not measured")


class MicroClusterContext(BaseModel):
    """Aggregated state from Step 5 Micro Cluster (Factors 11 to 20)."""
    factor_evaluations: Dict[str, FactorEvaluationObject] = Field(default_factory=dict)
    dcf_intrinsic_value: Optional[float] = Field(default=None, description="Calculated DCF fair value per share")
    sotp_intrinsic_value: Optional[float] = Field(default=None, description="Calculated SOTP fair value per share")
    roic_wacc_spread: Optional[float] = Field(default=None, description="ROIC minus WACC percentage spread")
    altman_z_score: Optional[float] = Field(default=None, description="Altman Z-Score solvency metric")
    beneish_m_score: Optional[float] = Field(default=None, description="Beneish M-Score earnings manipulation metric")
    peg_ratio: Optional[float] = Field(default=None, description="PEG ratio")
    is_value_destroyer: Optional[bool] = Field(default=None, description="True if ROIC < WACC; None when the spread was not measured")


class ForensicAuditObject(BaseModel):
    """State from Step 6 Forensic Auditor Agent.

    Each figure is what the auditor produced, or None (the schema used to
    default to an M-Score of -2.5, a forensic score of 7 and "no manipulation").
    It carries no score since 2026-10-18 (rule 3: the engine grades nothing).
    """
    ticker: str
    beneish_m_score: Optional[float] = None
    m_score_variables: Dict[str, float] = Field(default_factory=dict)
    non_gaap_manipulation_detected: Optional[bool] = None
    distortion_discount_pct: Optional[float] = None
    audit_reasoning: List[str] = Field(default_factory=list)
    red_flags_summary: List[str] = Field(default_factory=list)


class VerificationClusterContext(BaseModel):
    """Aggregated state from Step 7 Verification Cluster (Points 21 to 30)."""
    verification_evaluations: Dict[str, FactorEvaluationObject] = Field(default_factory=dict)
    # No stand-in defaults: a verified CRV of 3.0 on a 0.0 target/stop, a
    # 12-month catalyst and a CONFIRMED_LONG status used to be the defaults.
    crv_verified: Optional[bool] = None
    calculated_crv: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss_price: Optional[float] = None
    catalyst_timeline_months: Optional[int] = None
    dominant_catalyst: Optional[str] = None
