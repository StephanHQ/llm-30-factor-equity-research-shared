"""
Homm 30-Factor Report schema: all 30 steps, the archetype, chart manifest,
forensic audit and audit-trace validity.

The report is the analysis alone (user decision 2026-10-15). There is no 0-200
total (removed 2026-09-27) and no overall verdict: the LONG / SHORT /
NO_POSITION a graded run wrote from the steps' grades went with the grades.
"""

from typing import List, Dict, Literal, Optional, Any
from pydantic import BaseModel, Field, PrivateAttr, computed_field
from .factor import FactorEvaluationObject, ForensicAuditObject, VerificationClusterContext
from .manifest import RunManifest
from .archetype import CompanyArchetypeProfile, ChartRequirementManifest
from src.analytics.dcf_engine import DCFValuationResult
from src.analytics.sotp_engine import SOTPValuationResult
from src.analytics.peer_matrix_engine import PeerBenchmarkingMatrix
from src.analytics.conditional_models import (
    GreenblattScreenResult,
    CashBurnRunwayResult,
    CommodityReserveNAVResult,
    RollUpMAArbitrageResult,
)


class StepCoverage(BaseModel):
    """One step the run could not answer in full: not EVALUATED, or evaluated
    with some measured input UNAVAILABLE."""
    step_id: str
    step_name: str
    evaluability: Optional[str] = Field(description="The step's state; None when it recorded none")
    reason: str = ""
    unavailable_inputs: List[str] = Field(default_factory=list)


class StepDataWanted(BaseModel):
    """One item of data a step says it lacked."""
    step_id: str
    data: str
    question: str = ""
    status: str = "MISSING"


class RunCoverage(BaseModel):
    """What the run could and could not measure (user decision 2026-09-27 (b)).

    Missing data no longer ends a run: it reaches a step as UNAVAILABLE, and the
    step says whether it could still be answered. This is that record, in one
    place: how many steps ended in each state, and every step that was not
    EVALUATED or was evaluated with inputs this engine could not measure.
    """
    evaluated: int
    not_computable: int
    not_evaluable: int
    incomplete: int
    # A step that recorded no state (built by hand, without a conclusion) is
    # counted as such, never as evaluated.
    unrecorded: int
    gaps: List[StepCoverage] = Field(default_factory=list)
    # The independent check of each factor's analysis (src/router/step_check.py):
    # steps per outcome -- PASSED, RESOLVED, FLAGGED, NOT_CHECKED -- and the
    # ones a second check still disputes. Empty when no step was checked.
    checks: Dict[str, int] = Field(default_factory=dict)
    flagged_steps: List[str] = Field(default_factory=list)
    # What the steps say they lacked (2026-10-07): the data layer's work list.
    data_wanted: List[StepDataWanted] = Field(default_factory=list)


def run_coverage(steps: List[FactorEvaluationObject]) -> RunCoverage:
    counts = {"EVALUATED": 0, "NOT_COMPUTABLE": 0, "NOT_EVALUABLE": 0, "INCOMPLETE": 0, None: 0}
    gaps = []
    checks: Dict[str, int] = {}
    flagged = []
    wanted: List[StepDataWanted] = []
    for f in steps:
        counts[f.evaluability] += 1
        if f.evaluability != "EVALUATED" or f.unavailable_inputs:
            gaps.append(StepCoverage(step_id=f.factor_id, step_name=f.factor_name, evaluability=f.evaluability,
                                     reason=f.evaluability_reason, unavailable_inputs=list(f.unavailable_inputs)))
        check = f.conclusion.check if f.conclusion is not None else None
        if check is not None:
            checks[check.status] = checks.get(check.status, 0) + 1
            if check.status == "FLAGGED":
                flagged.append(f.factor_id)
        for d in (f.conclusion.data_wanted if f.conclusion is not None else []):
            wanted.append(StepDataWanted(step_id=f.factor_id, data=d.data, question=d.question, status=d.status))
    return RunCoverage(evaluated=counts["EVALUATED"], not_computable=counts["NOT_COMPUTABLE"],
                       not_evaluable=counts["NOT_EVALUABLE"], incomplete=counts["INCOMPLETE"],
                       unrecorded=counts[None], gaps=gaps, checks=checks, flagged_steps=flagged,
                       data_wanted=wanted)


# Which steps a run ran (2026-11-01, user decision): Factors 1-20 by default,
# Points 21-30 only when asked for (--points). The field's own default below
# describes the bundles written before it existed, which all ran thirty steps.
STEPS_RUN_FACTORS = "Factors 1-20 (the default): Points 21-30 were not run -- they run on demand (--points)"
STEPS_RUN_ALL = "Factors 1-20 and Points 21-30 (asked for with --points)"


class Homm30FactorReport(BaseModel):
    """The complete 30-step analysis of one listing at one date."""
    ticker: str
    # The stated listing the run was asked for, SYMBOL:MIC (src/dal/listings.py);
    # `ticker` is the provider symbol the data layer queried.
    listing_id: Optional[str] = None
    # The listing's trading currency. Prices, market values and -- converted by
    # the data layer -- statement amounts in this report are all in it.
    trading_currency: Optional[str] = None
    # Identity text as resolved; None when unresolved (e.g. a ticker no
    # provider identifies). Renderers print UNAVAILABLE.
    company_name: Optional[str] = None
    sector: Optional[str] = None
    analysis_date: str
    # Whether every step was authored. INCOMPLETE when the model could not
    # author one of them after a retry: the analysis that was written stands,
    # and the report names what is missing. Stated by the pipeline, never
    # defaulted.
    run_status: Literal["COMPLETE", "INCOMPLETE"]
    incomplete_reasons: List[str] = Field(default_factory=list, description="What could not be authored, and why")
    # What the run ran on (src/run_manifest.py). None only on a report built
    # outside the pipeline; the bundle's run_manifest.json adds file hashes.
    run_manifest: Optional[RunManifest] = None
    macro_factors: List[FactorEvaluationObject] = Field(description="Factors 1 through 10")
    micro_factors: List[FactorEvaluationObject] = Field(description="Factors 11 through 20")
    verification_points: List[FactorEvaluationObject] = Field(description="Points 21 through 30")
    # Which steps the run ran: Factors 1-20 alone (the default since
    # 2026-11-01), whose report has no points rather than stand-ins, or all 30.
    steps_run: str = Field(default="Factors 1-20 and Points 21-30", description="The steps this run ran")
    archetype_profile: Optional[CompanyArchetypeProfile] = None
    # The thesis the points verified, where it differs from Step 1's: Factor
    # 15's central scenario as the target (carry_forward.thesis_with_valuation).
    # None when the points verified Step 1's thesis itself. (2026-10-18: the
    # header printed Step 1's target while every point verified this one.)
    verified_thesis: Optional[CompanyArchetypeProfile] = None
    chart_manifest: Optional[ChartRequirementManifest] = None
    forensic_audit: Optional[ForensicAuditObject] = None
    verification_context: Optional[VerificationClusterContext] = None
    generated_chart_paths: Dict[str, str] = Field(default_factory=dict)
    critical_evidence_summary: List[str] = Field(default_factory=list)
    audit_trace_valid: bool = Field(default=True, description="True if all quotes and SHA-256 hashes passed verification")
    
    # Rich Institutional Financial Schedules (45-page Masterclass Dossier)
    dcf_valuation_result: Optional[DCFValuationResult] = Field(default=None, description="Full DCF schedule (forecast_years rows)")
    sotp_valuation_result: Optional[SOTPValuationResult] = Field(default=None, description="Granular SOTP division schedule")
    peer_benchmarking_matrix: Optional[PeerBenchmarkingMatrix] = Field(default=None, description="10-competitor multi-ratio comp table")
    greenblatt_screen_result: Optional[GreenblattScreenResult] = Field(default=None, description="Joel Greenblatt ROC/EY ranking")
    cash_burn_runway_result: Optional[CashBurnRunwayResult] = Field(default=None, description="Cash burn & dilution runway model")
    commodity_reserve_nav_result: Optional[CommodityReserveNAVResult] = Field(default=None, description="Mineral reserve NAV model")
    ma_arbitrage_result: Optional[RollUpMAArbitrageResult] = Field(default=None, description="Serial acquirer M&A multiple arbitrage model")

    # Company Profile & Financial Fundamentals for Chapter 2
    business_description: Optional[str] = Field(default=None, description="Executive business model and company overview")
    company_profile_provenance: Optional[str] = Field(
        default=None,
        description=(
            "Where the Chapter 2 profile came from: LLM-authored from the filing dossier "
            "(with a count of verified supporting quotes), a hand-written case-study "
            "fixture, metadata-derived, or unavailable. The financial aggregates beside it "
            "are always measured; this field exists so the descriptive half cannot be "
            "mistaken for the measured half."
        ),
    )
    annual_revenue: Optional[float] = Field(default=None, description="Latest fiscal year revenue, in the listing's trading currency")
    annual_ebitda: Optional[float] = Field(default=None, description="Latest fiscal year EBITDA, in the listing's trading currency")
    annual_net_income: Optional[float] = Field(default=None, description="Latest fiscal year net income, in the listing's trading currency")
    gross_margin_pct: Optional[float] = Field(default=None, description="Gross profit margin %")
    operating_margin_pct: Optional[float] = Field(default=None, description="Operating margin %")
    free_cash_flow: Optional[float] = Field(default=None, description="Annual free cash flow, in the listing's trading currency")
    cash_and_equivalents: Optional[float] = Field(default=None, description="Cash & equivalents balance, in the listing's trading currency")
    total_debt: Optional[float] = Field(default=None, description="Total debt, in the listing's trading currency")
    net_debt: Optional[float] = Field(default=None, description="Net debt, in the listing's trading currency")
    current_share_price: Optional[float] = Field(default=None, description="Point-in-time share price, in the listing's trading currency")
    market_cap: Optional[float] = Field(default=None, description="Market capitalization, in the listing's trading currency")
    enterprise_value: Optional[float] = Field(default=None, description="Enterprise value, in the listing's trading currency")
    customer_breakdown_note: Optional[str] = Field(default=None, description="Customer concentration and segments summary")
    geographic_breakdown_note: Optional[str] = Field(default=None, description="Geographic revenue distribution summary")

    # The raw inputs the report was built from, for the analysis bundle's
    # fetched_api_data/ (pipeline.export_analysis_bundle). Private: never
    # serialized with the report.
    _raw_market: Any = PrivateAttr(default=None)
    _raw_macro: Any = PrivateAttr(default=None)
    _raw_fin: Any = PrivateAttr(default=None)

    @computed_field  # derived from the steps, so it cannot disagree with them; in every JSON export
    @property
    def coverage(self) -> RunCoverage:
        return run_coverage(self.macro_factors + self.micro_factors + self.verification_points)

