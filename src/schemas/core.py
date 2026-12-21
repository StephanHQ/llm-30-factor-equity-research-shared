"""
Core Pydantic schemas for Florian Homm's 30-Factor Model Agentic System.
Strictly types grounding evidence, citations, dates, numbers, calculations, premises, and analytical thoughts.
"""

from typing import List, Literal, Optional, Dict, Any
from pydantic import BaseModel, Field, model_validator
import hashlib


# The fixed word lists the schemas below take, named once so the functions
# that pass them on can be typed against the same list (pyright, 2026-10-05).
SourceType = Literal[
    "SEC_10K",
    "SEC_10Q",
    "SEC_8K",
    "SEC_FORM4",
    "MATERIAL_CONTRACT",
    "SHORT_SELLER_REPORT",
    "FRED_SERIES",
    "YAHOO_FINANCE",
    "WORLD_BANK",
    "STATISTA",
    "SIPRI",
    "ANNUAL_REPORT",
    "REGULATORY_FILING",
    "OTHER",
]

PremiseCategory = Literal[
    "MACRO_TAILWIND",
    "MOAT_STRENGTH",
    "SOLVENCY_RISK",
    "VALUATION_MISMATCH",
    "FORENSIC_FLAG",
    "MANAGEMENT_INTEGRITY",
    "CATALYST_EVENT",
    "QUALITY_FACTOR",
    "GENERAL",
]

Quarter = Literal["Q1", "Q2", "Q3", "Q4", "N/A"]

# Whether a step could be answered at all (user decision 2026-09-27 (b)),
# stated by the model on its conclusion; INCOMPLETE is the engine's own.
# src/router/homm_method takes its value tuple from it. The grades and verdicts
# that stood beside it were removed on 2026-10-15 (user decision: the engine is
# the analysis alone, compared with Homm's own analysis by its content).
Evaluability = Literal["EVALUATED", "NOT_COMPUTABLE", "NOT_EVALUABLE"]
StepState = Literal["EVALUATED", "NOT_COMPUTABLE", "NOT_EVALUABLE", "INCOMPLETE"]


class EvidenceCitationObject(BaseModel):
    """Encapsulates every primary cited fact cryptographically with SHA-256 hash."""
    citation_id: str = Field(default="", description="Unique citation ID e.g. CITE-XYZ-10K-2021-P42")
    source_type: SourceType = Field(default="OTHER", description="Source document authority type")
    source_name: str = Field(default="", description="Exact source document name or series ID")
    source_doc: str = Field(default="", description="Alias for source_name")
    section_or_item: Optional[str] = Field(default="", description="Section, Item, or exhibit name e.g. Item 1 Business")
    page_or_coordinate: str = Field(default="", description="Page number, Item, or time-series timestamp")
    exact_verbatim_quote: str = Field(default="", description="100% verbatim quote from source document")
    exact_quote_1_1: str = Field(default="", description="Alias for exact_verbatim_quote")
    sha256_hash: str = Field(
        default="", min_length=0, max_length=64, description="SHA-256 hex string hash of verbatim quote"
    )
    verification_hash: str = Field(
        default="", min_length=0, max_length=64, description="Alias for sha256_hash"
    )
    quote_char_start: int = Field(default=0, ge=0, description="Character offset start position")
    quote_char_end: int = Field(default=0, ge=0, description="Character offset end position")
    source_url: Optional[str] = Field(
        default=None, description="Direct clickable HTTP/HTTPS link to source website or SEC EDGAR filing"
    )

    @model_validator(mode="before")
    @classmethod
    def sync_aliases_before(cls, data: Any) -> Any:
        if isinstance(data, dict):
            # Sync exact quote
            if "exact_quote_1_1" in data and not data.get("exact_verbatim_quote"):
                data["exact_verbatim_quote"] = data["exact_quote_1_1"]
            elif "exact_verbatim_quote" in data and not data.get("exact_quote_1_1"):
                data["exact_quote_1_1"] = data["exact_verbatim_quote"]

            # Sync source name
            if "source_doc" in data and not data.get("source_name"):
                data["source_name"] = data["source_doc"]
            elif "source_name" in data and not data.get("source_doc"):
                data["source_doc"] = data["source_name"]

            # Sync verification hash
            if "verification_hash" in data and not data.get("sha256_hash"):
                data["sha256_hash"] = data["verification_hash"]
            elif "sha256_hash" in data and not data.get("verification_hash"):
                data["verification_hash"] = data["sha256_hash"]
        return data

    def model_post_init(self, __context) -> None:
        """Ensure SHA-256 hash is computed if not explicitly provided."""
        if not self.exact_verbatim_quote and self.exact_quote_1_1:
            self.exact_verbatim_quote = self.exact_quote_1_1
        if not self.exact_quote_1_1 and self.exact_verbatim_quote:
            self.exact_quote_1_1 = self.exact_verbatim_quote

        if not self.source_name and self.source_doc:
            self.source_name = self.source_doc
        if not self.source_doc and self.source_name:
            self.source_doc = self.source_name

        if not self.sha256_hash and self.exact_verbatim_quote:
            self.sha256_hash = hashlib.sha256(self.exact_verbatim_quote.encode("utf-8")).hexdigest()
        if not self.verification_hash and self.sha256_hash:
            self.verification_hash = self.sha256_hash

        if self.quote_char_end == 0 and self.exact_verbatim_quote:
            self.quote_char_end = self.quote_char_start + len(self.exact_verbatim_quote)


# Backwards compatibility alias for GroundingObject
GroundingObject = EvidenceCitationObject


class StrictDateObject(BaseModel):
    """Strict ISO timestamp and structured date fields."""
    iso_timestamp: str = Field(description="ISO 8601 UTC timestamp format (YYYY-MM-DDTHH:MM:SSZ)")
    year: int = Field(ge=1900, le=2100)
    # None when not given (they used to default to "N/A" and January).
    quarter: Optional[Quarter] = Field(default=None)
    month: Optional[int] = Field(default=None, ge=1, le=12)


class StrictNumberObject(BaseModel):
    """Strict numerical representation with explicit unit type."""
    raw_numerical_value: float = Field(description="Exact decimal or integer numerical value")
    unit: Literal[
        "multiple_x",
        "multiplier",
        "percentage",
        "basis_points",
        "usd",
        "usd_per_share",
        "usd_billions",
        "eur",
        "cad",
        # An amount, or an amount per share, in the currency its
        # raw_text_representation names ("CAD 70.2M", "USD 9.25") -- for
        # company figures, whose currency is the listing's or the filer's,
        # not a fixed one.
        "money",
        "money_per_share",
        "ratio",
        "score_0_10",
        "score",
        "index_points",
        "days",
        "count",
    ] = Field(description="Strict metric unit type")
    raw_text_representation: str = Field(default="", description="Verbatim string representation from source")

    def model_post_init(self, __context) -> None:
        if not self.raw_text_representation:
            self.raw_text_representation = str(self.raw_numerical_value)


class StrictCalculationObject(BaseModel):
    """Deterministic calculation object with AST mathematical expression and operands."""
    calculation_id: str = Field(default="", description="Unique calculation ID e.g. CALC-ROIC-WACC-SPREAD")
    metric_name: str = Field(default="", description="Name of the calculated metric")
    formula_latex: str = Field(default="", description="LaTeX representation of formula")
    ast_expression: str = Field(default="", description="Python AST evaluatable arithmetic expression")
    calculation_type: Literal[
        "division",
        "multiplication",
        "subtraction",
        "addition",
        "weighted_average",
        "dcf_discounting",
        "z_score",
        "m_score",
        "percentage_change",
        "custom_formula",
    ] = Field(default="custom_formula", description="Specific algebraic operation type")
    input_values: Dict[str, float] = Field(default_factory=dict, description="Named numerical variable values")
    inputs: List[StrictNumberObject] = Field(default_factory=list, description="Ordered list of numerical inputs")
    applied_formula_text: str = Field(default="", description="Standard mathematical formula expression string")
    # No 0.0 default (2026-09-26): a calculation with no stated result is None,
    # not a computed zero. Either name may carry it; post-init mirrors it.
    computed_result: Optional[float] = Field(default=None, description="Deterministic result of formula execution")
    calculated_output: Optional[float] = Field(default=None, description="Compatibility alias for computed_result")
    is_ast_verified: bool = Field(default=True, description="True if verified via Python AST evaluation")

    def model_post_init(self, __context) -> None:
        if self.calculated_output is None:
            self.calculated_output = self.computed_result
        elif self.computed_result is None:
            self.computed_result = self.calculated_output
        if not self.ast_expression and self.applied_formula_text:
            self.ast_expression = self.applied_formula_text
        if not self.applied_formula_text and self.ast_expression:
            self.applied_formula_text = self.ast_expression


class StructuredPremise(BaseModel):
    """
    Unconstrained 3-tier causal premise: links verified empirical facts/contracts
    directly to economic transmission mechanisms and concrete investment decision impacts.
    """
    premise_id: str = Field(default="", description="Unique premise ID e.g. P1, P2, PREM-1")
    premise_category: PremiseCategory = Field(default="GENERAL", description="Premise domain classification")

    # 1. Tier 1: Empirical Fact (Verbatim data point, contract clause, or metric)
    empirical_fact: str = Field(
        default="",
        description="Verifiable quantified empirical fact or filing/contract clause (e.g. '76% volume through co-packers')."
    )

    # 2. Tier 2: Economic Transmission Mechanism
    economic_mechanism: str = Field(
        default="",
        description="Economic transmission mechanism to margins, unit economics, ROIC, or competitive moat."
    )

    # 3. Tier 3: Investment Decision Impact
    decision_implication: str = Field(
        default="",
        description=(
            "What this fact means for the POSITION: sizing, entry or exit level, price target, "
            "stop-loss, hedge, or what would invalidate the thesis. "
            "MUST NOT restate the step's conclusion as a grade ('anchors the rating floor at X', "
            "'mandates a neutral 5/10' were the grade written twice). Say what an "
            "investor should DO differently because this fact is true."
        ),
    )

    # Autonomous discovery beyond standard templates
    is_emergent_insight: bool = Field(
        default=False,
        description="True if the AI autonomously discovered a hidden non-linear connection or off-balance sheet anomaly."
    )

    # GROUNDING (added 2026-09-01). A premise may carry the verbatim sentence it
    # was drawn from, plus which dossier section that was. The router only fills
    # these after CHECKING the quote actually occurs in the dossier text handed
    # to the model -- an unverified quote is left empty rather than trusted.
    #
    # This exists because the previous citations were hashes over the engine's
    # own generated strings, attributed to filings nobody had opened: 0 of 90
    # carried a locator a reader could check.
    source_quote: str = Field(
        default="",
        description=(
            "VERBATIM sentence from the dossier that this premise rests on -- copied "
            "exactly, not paraphrased, so it can be located in the source document. "
            "Leave empty if the premise rests on a computed metric rather than "
            "document text."
        ),
    )
    source_section: str = Field(
        default="",
        description="Which dossier section the quote came from, e.g. 'Item 1A Risk Factors'.",
    )
    # WHICH DOCUMENT (SOURCING_PLAN.md 1.2, 2026-10-12). Filled by the router,
    # never by the model, from the document the quote was found in -- not the
    # engine's measurements, which a quote used to be matched against too.
    source_document: str = Field(default="", description="The document the verified quote is from, e.g. "
                                                          "'10-K filed 2021-01-28'")
    source_type: str = Field(default="", description="Its schemas.core.SourceType, e.g. SEC_10K or ANNUAL_REPORT")
    source_url: Optional[str] = Field(default=None, description="Where the document is")

    # Cryptographic, AST, Table, and Chart references
    citation_ids: List[str] = Field(
        default_factory=list,
        description="Referenced EvidenceCitationObject / Dataset IDs e.g. ['S1', 'S4', 'CITE-01']"
    )
    calculation_ids: List[str] = Field(
        default_factory=list,
        description="Referenced StrictCalculationObject IDs e.g. ['C1', 'CALC-ROIC-SPREAD']"
    )
    table_ids: List[str] = Field(
        default_factory=list,
        description="Referenced Institutional Financial Schedule / Table IDs e.g. ['T1', 'T2']"
    )
    chart_ids: List[str] = Field(
        default_factory=list,
        description="Referenced Vector Chart IDs e.g. ['CH1', 'CH2']"
    )

    # Backward compatibility aliases
    core_assertion: str = Field(default="", description="Backward compatibility alias for empirical_fact")
    claimed_implication: str = Field(default="", description="Backward compatibility alias for decision_implication")

    @model_validator(mode="before")
    @classmethod
    def sync_premise_fields_before(cls, data: Any) -> Any:
        if isinstance(data, dict):
            # Sync empirical_fact <-> core_assertion
            if data.get("core_assertion") and not data.get("empirical_fact"):
                data["empirical_fact"] = data["core_assertion"]
            elif data.get("empirical_fact") and not data.get("core_assertion"):
                data["core_assertion"] = data["empirical_fact"]

            # Sync decision_implication <-> claimed_implication
            if data.get("claimed_implication") and not data.get("decision_implication"):
                data["decision_implication"] = data["claimed_implication"]
            elif data.get("decision_implication") and not data.get("claimed_implication"):
                data["claimed_implication"] = data["decision_implication"]
        return data

    def model_post_init(self, __context: Any) -> None:
        if self.core_assertion and not self.empirical_fact:
            self.empirical_fact = self.core_assertion
        elif self.empirical_fact and not self.core_assertion:
            self.core_assertion = self.empirical_fact

        if self.claimed_implication and not self.decision_implication:
            self.decision_implication = self.claimed_implication
        elif self.decision_implication and not self.claimed_implication:
            self.claimed_implication = self.decision_implication

    def format_causal_narrative(self) -> str:
        """Format 3-tier causal chain as a complete institutional deductive narrative."""
        if self.economic_mechanism and self.decision_implication:
            return (
                f"[Fact]: {self.empirical_fact} | "
                f"[Mechanism]: {self.economic_mechanism} | "
                f"[Implication]: {self.decision_implication}"
            )
        elif self.decision_implication:
            return f"{self.empirical_fact} (Implication: {self.decision_implication})"
        return self.empirical_fact


# The independent check of a step's analysis (src/router/step_check.py), added
# 2026-10-06. Its two questions:
#   FIGURES        every figure the answer states is in its inputs or correctly
#                  derived from them, and every comparison sets like against
#                  like (basis, period, currency);
#   CONTRADICTION  no premise contradicts what the inputs say, in figures or in
#                  words, without saying so.
# (A third, RULE -- does the grade follow from Homm's grading -- went with the
# grades on 2026-10-15.)
CheckQuestion = Literal["FIGURES", "CONTRADICTION"]
# PASSED       the check found nothing in the step's answer;
# RESOLVED     it found something, the step answered once more with the
#              findings before it, and a second check found nothing;
# FLAGGED      a second check still found something -- shown in the report;
# NOT_CHECKED  the check could not be completed (`reason` says why).
CheckStatus = Literal["PASSED", "RESOLVED", "FLAGGED", "NOT_CHECKED"]


class StepCheckFinding(BaseModel):
    """One problem the independent check found, tied to the answer's own words
    and to the inputs' -- both verified to occur before the finding is kept."""
    question: CheckQuestion
    where: str = Field(description="P1..Pn by position, or 'conclusion'")
    answer_says: str = Field(description="The answer's own words the finding is about, verbatim")
    inputs_say: str = Field(default="", description="The inputs' words that show the problem, verbatim; empty only for a figure the inputs do not contain")
    problem: str
    step_response: str = Field(default="", description="What the step said to the finding when it answered again")


class StepCheck(BaseModel):
    """What the independent check of one step found, and what came of it.
    Filled by the engine, never by the step's own answer."""
    status: CheckStatus
    first_findings: List[StepCheckFinding] = Field(default_factory=list, description="What the check found in the step's first answer")
    findings: List[StepCheckFinding] = Field(default_factory=list, description="FLAGGED: what a second check still found in the answer kept")
    reason: str = Field(default="", description="Why the check is NOT_CHECKED, or why a FLAGGED step kept its first answer")
    unmatched_figures: List[str] = Field(default_factory=list, description="Figures in the kept answer the engine could not find, to their rounding, in the inputs: derived figures among them, so a hint to the check, never a finding by itself")
    discarded_findings: int = Field(default=0, description="Findings whose quotes did not occur in the answer or the inputs, and were dropped")
    unmatched_quotes: List[str] = Field(default_factory=list, description="Passages the kept answer quotes that occur in no text the step was given or fetched (2026-11-13); each is marked where it stands in the answer")


class DataWanted(BaseModel):
    """Data a step says it lacked: what would most change its conclusion
    (2026-10-07). Collected across steps and runs, it is the data layer's
    work list."""
    data: str = Field(description="The specific series, document or figure, named so it could be fetched")
    question: str = Field(default="", description="Which of Homm's questions for the step it would answer")
    status: Literal["MISSING", "UNAVAILABLE"] = Field(
        default="MISSING",
        description="MISSING: nothing in the inputs stands for it; UNAVAILABLE: the inputs name it but read UNAVAILABLE")


class StepConclusion(BaseModel):
    """What one step's analysis concludes, in prose: `summary`.

    No grade and no verdict (user decision 2026-10-15: the engine is the
    analysis alone). Until then a graded run put Homm's grade in words (HIGH /
    NEUTRAL / LOW) on Factors 1-20 and a verdict on the thesis on Points 21-30,
    each in a call of its own after the analysis; before 2026-09-27 the step was
    a 0-10 score (CalibrationDefenseObject, "calibrated at exactly N/10").
    """
    # Whether the step could be answered at all (user decision 2026-09-27 (b)),
    # stated by the model beside its conclusion and never assumed:
    #   EVALUATED       the evidence answers it;
    #   NOT_COMPUTABLE  the company's own figures make the step's measure
    #                   impossible (a PEG with no positive earnings) -- a finding
    #                   about the company;
    #   NOT_EVALUABLE   this engine's sources lack what the step turns on -- a
    #                   gap in the sources, not a finding.
    # A fourth state, INCOMPLETE (the model could not author the step at all),
    # has no conclusion to carry it and lives on FactorEvaluationObject only.
    # The values are src/router/homm_method.EVALUABILITY_VALUES.
    evaluability: Evaluability = Field(
        description="EVALUATED, NOT_COMPUTABLE (the company's own figures make the measure impossible) or NOT_EVALUABLE (this engine's sources lack the inputs)")
    evaluability_reason: str = Field(default="", description="The company fact or the missing evidence; empty when EVALUATED")
    # Filled by the engine, not the model: the measured-input lines the step
    # showed the model as UNAVAILABLE (src/workflows/measured.unavailable_inputs).
    unavailable_inputs: List[str] = Field(default_factory=list, description="Measured inputs the step was given as UNAVAILABLE, verbatim")
    summary: str = Field(default="", description="The step's conclusion in prose")
    referenced_premise_ids: List[str] = Field(default_factory=list, description="Referenced premise IDs e.g. ['P1', 'P2']")
    referenced_dataset_tags: List[str] = Field(default_factory=list, description="Referenced dataset tags e.g. ['S1', 'S4']")
    referenced_calculation_ids: List[str] = Field(default_factory=list, description="Referenced calculation IDs e.g. ['C1']")
    # Filled by the engine: the independent check of this answer against its
    # inputs (Factors 1-20; None when the step was not checked).
    check: Optional[StepCheck] = Field(default=None, description="The independent check of this answer against its inputs; None when not checked")
    # What the step says it lacked (2026-10-07).
    data_wanted: List[DataWanted] = Field(default_factory=list, description="Data that would most change this conclusion and that the step did not have")


class StrictThoughtsObject(BaseModel):
    """Restricted analytical reasoning detailing premises, biases, and inference rules."""
    structured_premises: List[str] = Field(
        description="Strict list of atomic logical premises. Adjectives, fluff, or speculation are forbidden."
    )
    observed_tensions_or_biases: List[
        Literal[
            "Hindsight_Bias",
            "Sunk_Cost_Fallacy",
            "Value_Trap",
            "Growth_Trap",
            "Confirmation_Bias",
            "None",
            # "None" means checked and none found. On an unscored run the
            # bias flags that were inferred FROM the score cannot be evaluated
            # at all, and saying "None" there would assert a clean check that
            # never happened.
            "Not_Assessed",
        ]
    ] = Field(default_factory=lambda: ["Not_Assessed"], description="Checked cognitive biases or market-specific risks; Not_Assessed unless a check actually ran (\"None\" asserts a clean check, so it is never the default)")
    inference_rule_applied: Literal[
        "mean_reversion",
        "secular_growth_multiplication",
        "margin_compression_risk",
        "solvency_distress_discount",
        "quality_moat_premium",
        "asymmetric_crv_validation",
        # Same reason: two steps picked between a distress discount and a moat
        # premium by thresholding their own score. With no score there is no
        # basis for either, and the default asserts the premium.
        "not_assessed",
    ] = Field(default="quality_moat_premium", description="Core analytical inference model applied; not_assessed when the run is unscored")

