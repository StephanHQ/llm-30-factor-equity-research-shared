"""
Unit tests for core, factor, archetype, and screening Pydantic schemas.
"""

import pytest
from pydantic import ValidationError
from src.schemas.core import (
    EvidenceCitationObject,
    GroundingObject,
    StrictDateObject,
    StrictNumberObject,
    StrictCalculationObject,
    StructuredPremise,
    StrictThoughtsObject,
)
from src.schemas.archetype import CompanyArchetypeProfile, ChartRequirementManifest
from src.schemas.screening import SourcedCandidate, SourcedCandidateList
from src.schemas.factor import FactorEvaluationObject, ForensicAuditObject
from src.schemas.report import Homm30FactorReport
from src.integrity.validator import IntegrityValidator


def test_evidence_citation_object_valid():
    quote = "Audited GAAP Return on Invested Capital (ROIC) is 14.50%."
    q_hash = IntegrityValidator.compute_sha256(quote)
    citation = EvidenceCitationObject(
        citation_id="CITE-LMT-10K-2021",
        source_type="SEC_10K",
        source_name="lmt_10k_2021.pdf",
        page_or_coordinate="Page 42",
        exact_verbatim_quote=quote,
        sha256_hash=q_hash,
    )
    assert citation.citation_id == "CITE-LMT-10K-2021"
    assert citation.source_type == "SEC_10K"
    assert len(citation.sha256_hash) == 64
    assert citation.sha256_hash == q_hash


def test_strict_calculation_ast_metadata():
    calc = StrictCalculationObject(
        calculation_id="CALC-ROIC-SPREAD",
        metric_name="ROIC-WACC Spread",
        formula_latex=r"\text{Spread} = \text{ROIC} - \text{WACC}",
        ast_expression="roic - wacc",
        input_values={"roic": 14.5, "wacc": 7.5},
        computed_result=7.0,
        is_ast_verified=True,
    )
    assert calc.computed_result == 7.0
    assert calc.ast_expression == "roic - wacc"


def test_structured_premise():
    premise = StructuredPremise(
        premise_id="PREM-01",
        premise_category="MACRO_TAILWIND",
        core_assertion="Defense backlog expansion provides 3-year revenue visibility.",
        citation_ids=["CITE-LMT-10K-2021"],
        calculation_ids=["CALC-ROIC-SPREAD"],
    )
    assert premise.premise_category == "MACRO_TAILWIND"
    assert len(premise.citation_ids) == 1


def test_archetype_profile_and_manifest():
    profile = CompanyArchetypeProfile(
        ticker="LMT",
        company_name="Lockheed Martin Corp.",
        sector="Industrials",
        industry="Aerospace & Defense",
        archetype="AVERAGE_GROWERS",
        corporate_lifecycle_phase="PHASE_3_CASH_COW",
        is_long_candidate=True,
        has_multiple_operating_segments=True,
        segment_names=["Aeronautics", "Missiles & Fire", "Rotary & Mission", "Space"],
        capital_allocation_regime="DIVIDEND_BUYBACK",
        primary_kill_factor="Defense budget cut",
        dominant_catalyst="Global defense modernization cycle",
        crv_ratio=3.8,
    )
    assert profile.archetype == "AVERAGE_GROWERS"
    assert profile.corporate_lifecycle_phase == "PHASE_3_CASH_COW"
    assert profile.has_multiple_operating_segments is True

    manifest = ChartRequirementManifest(
        manifest_id="MANIFEST-LMT-2026",
        ticker_ref="LMT",
        archetype_ref="AVERAGE_GROWERS",
        universal_macro_series=["T10Y2Y", "FEDFUNDS"],
    )
    assert manifest.manifest_id == "MANIFEST-LMT-2026"
    assert len(manifest.universal_macro_series) == 2


def test_a_step_carries_its_conclusion_and_its_state_and_no_grade():
    """No numbers since 2026-09-27, no grade or verdict since 2026-10-15: a
    step carries the conclusion the qualitative layer wrote, and its state is
    read off it."""
    from src.schemas.core import StepConclusion
    thoughts = StrictThoughtsObject(
        structured_premises=["Premise 1: Value Creation test."],
        observed_tensions_or_biases=["None"],
        inference_rule_applied="quality_moat_premium",
    )
    factor = FactorEvaluationObject(
        factor_id="Factor 12",
        factor_name="Value Creator vs. Destroyer",
        data_date=StrictDateObject(iso_timestamp="2026-08-14T00:00:00Z", year=2026, quarter="Q3", month=8),
        analytical_reasoning=thoughts,
        conclusion=StepConclusion(evaluability="NOT_COMPUTABLE", evaluability_reason="r", summary="z"),
    )
    assert factor.evaluability == "NOT_COMPUTABLE" and factor.evaluability_reason == "r"
    for gone in ("final_score", "raw_score", "final_weight", "weighted_score", "weight_percent", "rating", "verdict"):
        assert gone not in FactorEvaluationObject.model_fields, gone


def test_the_total_and_the_overall_verdict_are_gone():
    for gone in ("normalized_total_score", "macro_subtotal", "micro_subtotal", "decision", "overall_verdict"):
        assert gone not in Homm30FactorReport.model_fields, gone


def test_archetype_profile_carries_no_stand_in_values():
    """The classification itself is required, and every figure Step 1 did not
    measure is None -- the schema used to default to a 3.0 CRV (a value that
    clears Homm's hurdle), 0.0 prices, "Unknown"/"General" identity text and a
    PHASE_3_CASH_COW / DIVIDEND_BUYBACK classification nobody made."""
    import pydantic
    with pytest.raises(pydantic.ValidationError):
        CompanyArchetypeProfile(ticker="X", is_long_candidate=True)  # no archetype / pattern
    p = CompanyArchetypeProfile(ticker="X", archetype="AVERAGE_GROWERS", is_long_candidate=True)
    assert p.crv_ratio is None and p.target_price is None and p.stop_loss_price is None
    assert p.current_price is None and p.company_name is None and p.sector is None
    assert p.corporate_lifecycle_phase is None and p.capital_allocation_regime is None
    assert p.target_price_source == "UNAVAILABLE" and p.stop_source == "UNAVAILABLE"


def test_a_factor_without_a_conclusion_records_no_state():
    thoughts = StrictThoughtsObject(structured_premises=["p"])
    f = FactorEvaluationObject(
        factor_id="Factor 3", factor_name="Money Flows", analytical_reasoning=thoughts)
    assert f.conclusion is None and f.evaluability is None
    assert f.data_date is None
    assert thoughts.observed_tensions_or_biases == ["Not_Assessed"]
