"""
Comprehensive Test Suite for Deep Filing & Contract Ingestion,
Unconstrained Causal Reasoning Architecture, and 100% Cryptographic Grounding.
"""

import pytest
from src.dal.sec_text_fetcher import SECTextFetcher, SECFilingSections
from src.dal.autonomous_discovery import AutonomousDataDiscoveryService
from src.dal.data_fetcher import DataFetcher
from src.dal.dossier import CompanyContextDossier
from src.schemas.core import (
    EvidenceCitationObject,
    StructuredPremise,
    StrictCalculationObject,
    StrictNumberObject,
)
from src.schemas.factor import FactorEvaluationObject
from src.pipeline import Homm30FactorPipeline
from src.integrity.validator import IntegrityValidator


@pytest.mark.live
def test_sec_text_fetcher_prefers_real_edgar_text_over_the_corpus():
    """PRECEDENCE FLIPPED (2026-09-01).

    CASE_STUDY_SEC_CORPORA used to be consulted FIRST, so for every calibration
    ticker the real EDGAR fetcher never ran and the reasoning layer read a
    hand-written ~800-character paraphrase while reporting it as the filing.
    Measured on Lockheed: the dossier carried 5,055 characters of summary where
    the real FY2020 10-K yields 60,000 characters of Item 1/1A/7/15 text.

    Real filing text now wins, and since 2026-09-26 there is no corpus behind it.
    """
    fetcher = SECTextFetcher()
    lmt = fetcher.fetch_structured_filing_sections("LMT", as_of_date="2021-02-11")
    assert len(lmt.item_1_business) > 2000, "should be real filing text, not the paraphrase"
    assert lmt.item_1_business.lower().lstrip().startswith("item 1"), lmt.item_1_business[:120]
    # The paraphrase's tell-tale em-dash heading must be gone.
    assert "Item 1. Business — " not in lmt.item_1_business
    assert lmt.filing_provenance == "SEC_EDGAR_FILING_TEXT"


def test_sec_text_fetcher_returns_honest_empty_sections_when_edgar_is_unavailable(monkeypatch):
    """With no real filing there is nothing to read, for every ticker alike.

    This used to pin the fallback that stood behind a failed fetch: for the six
    course case studies, hand-written paraphrases of their filings with typed-in
    figures (CASE_STUDY_SEC_CORPORA, deleted 2026-09-26); for any other ticker,
    one-line placeholder "sections". The guarantee kept from it is that a failed
    fetch still returns a usable SECFilingSections rather than raising or
    returning None. What it now pins is that the structure is empty and labelled
    UNAVAILABLE, and that a case-study ticker gets exactly what an arbitrary one
    gets -- no text keyed to who the company is.
    """
    fetcher = SECTextFetcher()
    monkeypatch.setattr(fetcher, "_fetch_live_sec_text", lambda ticker, as_of_date=None: None)

    def _shape(sections):
        return sections.model_dump(exclude={"ticker"})

    baseline = fetcher.fetch_structured_filing_sections("ZZZZ", as_of_date="2021-02-11")
    assert isinstance(baseline, SECFilingSections)
    assert baseline.filing_provenance == "UNAVAILABLE"
    for text in (baseline.item_1_business, baseline.item_1a_risk_factors, baseline.item_7_mda,
                 baseline.item_15_material_contracts, baseline.full_text):
        assert text == ""
    assert baseline.current_reports == [] and baseline.form_4_insider_activity == []
    assert baseline.fiscal_year is None, "a filing that was not found has no fiscal year"

    for ticker, date in (("OTLY", "2021-08-21"), ("LMT", "2021-02-11"), ("CCJ", "2019-12-01"),
                         ("SAX.DE", "2019-05-28"), ("ATEC", "2021-10-20"), ("M8G.DE", "2021-09-17")):
        sections = fetcher.fetch_structured_filing_sections(ticker, as_of_date=date)
        assert sections.ticker == ticker
        assert _shape(sections) == _shape(baseline), f"{ticker} got ticker-specific content"
    # No date at all is no different.
    assert _shape(fetcher.fetch_structured_filing_sections("OTLY")) == _shape(baseline)


def test_sec_text_parser_never_returns_raw_header_junk():
    """A failed parse must yield an EMPTY section, not the head of the raw file.

    The `raw_text[:8000]` fallback returned a 20-F's XBRL header -- " 20-F
    0001843586 FY false true 0.05 ... ifrs-full:IssuedCapitalMember" -- as the
    business description. Being 8000 characters long, it passed the caller's
    length check and beat the corpus.
    """
    fetcher = SECTextFetcher()
    parsed = fetcher._parse_sec_items("no item headings anywhere in this text at all", "TEST")
    assert parsed.item_1_business == ""


def test_a_bounded_section_is_cut_to_its_cap_by_default_and_whole_on_request():
    """SECTION_CAPS keeps the front of each section that ends at a heading
    (scripts/measure_filing_truncation.py measures what that drops); caps={}
    returns the whole section."""
    from src.dal.sec_text_fetcher import SECTION_CAPS
    body = "Item 1. Business " + "word " * 6000
    text = body + "Item 1A. Risk Factors " + "risk " * 100 + "Item 2. Properties none"
    fetcher = SECTextFetcher()
    assert len(fetcher._parse_sec_items(text, "TEST").item_1_business) == SECTION_CAPS["item_1"]
    assert fetcher._parse_sec_items(text, "TEST", caps={}).item_1_business == body

def test_autonomous_discovery_sec_contract_clauses(monkeypatch):
    """A figure the filing states is extracted together with the sentence that
    states it -- and with no filing text there is no figure.

    This used to force the hand-written case-study corpus and assert the
    co-packer ratio it paraphrased; that corpus is deleted (2026-09-26). The
    extraction guarantee is kept with filing text supplied by the test itself,
    and the other half now pinned is that a failed fetch yields nothing from the
    SEC-text provider, for a case-study ticker as for any other.
    """
    discovery = AutonomousDataDiscoveryService(fetcher=DataFetcher())

    monkeypatch.setattr(SECTextFetcher, "_fetch_live_sec_text",
                        lambda self, ticker, as_of_date=None: None)
    assert discovery._fetch_sec_contract_or_text_metric("copacker", "OTLY") is None

    sentence = ("In 2023, approximately 61% of our total production volume was processed "
                "through third-party co-packers.")
    filed = SECFilingSections(
        ticker="TEST",
        item_1_business=("Item 1. Business. We operate a hybrid manufacturing model. "
                         + sentence + " We also operate two facilities of our own."),
        filing_provenance="SEC_EDGAR_FILING_TEXT",
    )
    monkeypatch.setattr(discovery.sec_text_fetcher, "fetch_structured_filing_sections",
                        lambda ticker, as_of_date=None, **kw: filed)

    item_copacker = discovery.fetch_or_derive_metric(
        requested_name="Co-Packer Manufacturing Volume Ratio",
        category="INDUSTRY",
        ticker="TEST",
        provider="SEC_TEXT",
        provider_identifier="copacker",
    )
    assert item_copacker is not None
    assert item_copacker.raw_value == 61.0
    assert item_copacker.exact_citation_quote == sentence
    assert len(IntegrityValidator.compute_sha256(item_copacker.exact_citation_quote)) == 64

def test_structured_premise_3_tier_causal_chain():
    p = StructuredPremise(
        premise_id="PREM-OTLY-COPACKER",
        premise_category="MOAT_STRENGTH",
        empirical_fact="76% of total production volume was processed through third-party co-packers.",
        economic_mechanism="Co-packer contracts pass through surging energy and packaging inflation, compressing gross margin below 20% breakeven threshold.",
        decision_implication="Destroys competitive moat and operating leverage; mandates Short position rating.",
        is_emergent_insight=True,
        citation_ids=["DS-1", "CITE-OTLY-10K-ITEM1"],
        calculation_ids=["C10"],
    )

    assert p.empirical_fact == p.core_assertion
    assert p.decision_implication == p.claimed_implication
    assert p.is_emergent_insight is True
    assert len(p.citation_ids) == 2
    assert "[Fact]:" in p.format_causal_narrative()
    assert "[Mechanism]:" in p.format_causal_narrative()
    assert "[Implication]:" in p.format_causal_narrative()


def test_structured_premise_backward_compatibility():
    # Legacy initialization using core_assertion / claimed_implication
    legacy_p = StructuredPremise(
        premise_id="PREM-LEGACY-01",
        core_assertion="High backlog provides multi-year revenue visibility.",
        claimed_implication="Supports investment-grade long position.",
    )
    assert legacy_p.empirical_fact == "High backlog provides multi-year revenue visibility."
    assert legacy_p.decision_implication == "Supports investment-grade long position."


def test_evidence_citation_object_expanded_sources():
    quote = "Department of Defense F-35 Multi-Year Block Buy Contract Lot 12-14."
    q_hash = IntegrityValidator.compute_sha256(quote)
    cite = EvidenceCitationObject(
        citation_id="CITE-LMT-CONTRACT-01",
        source_type="MATERIAL_CONTRACT",
        source_name="SEC EDGAR Exhibit 10.1 (F-35 Procurement)",
        section_or_item="Item 15. Exhibits",
        exact_verbatim_quote=quote,
        sha256_hash=q_hash,
    )
    assert cite.source_type == "MATERIAL_CONTRACT"
    assert cite.section_or_item == "Item 15. Exhibits"
    assert cite.sha256_hash == q_hash


@pytest.mark.live
def test_pipeline_200_percent_red_flags_and_audit():
    """
    Factor 12 (Value Creator vs. Destroyer, ROIC-WACC spread) must score LOW
    for a real value-destroyer like Oatly, but at the NORMAL 100% weight, not
    an escalated 200%. This used to assert final_weight==200 -- a real audit
    of the course's own 6-case-study scoring workbook
    (homm_6_case_studies_scoring-v3.xlsx) found NO course basis for that
    escalation: OTLY's real Factor 12 is score=1, weight=1 (100%) in the
    workbook itself. The only real 200%-weight red flag anywhere in the
    course material is Factor 19 (Beneish accounting-manipulation/insider-
    selling, for Ströer specifically) -- see the matching fix in
    src/workflows/micro/step_12_value_creator.py's Factor 12 evaluator.

    This test intentionally does NOT assert the overall verdict
    for OTLY: that hits a separate, real, tracked pre-existing bug (macro
    factors over-scoring by ~30 points vs. the course's real values -- see
    the xfail on OTLY/ATEC in tests/test_pipeline.py::test_pipeline_all_6_case_studies
    for the full citation) that is out of scope here and belongs to
    Fix-Design Phase 3 (Factor corrections).
    """
    from tests.measuring_router import PipelineRouter

    pipeline = Homm30FactorPipeline(router=PipelineRouter())

    # Analyze Oatly (Value Destroyer & Solvency / Gross Margin compression)
    report_otly = pipeline.analyze_ticker("OTLY:XNAS", as_of_date="2021-08-21")

    # The assertion that survives: a negative ROIC-WACC spread is a real
    # finding that grades low, not a red flag that vetoes the whole position.
    # Only Factor 19's course-verified Beneish flag does that (2026-09-27:
    # a LONG veto rather than a 200% weight).
    f12 = next(f for f in report_otly.micro_factors if f.factor_id == "Factor 12")
    assert f12.is_red_flag_triggered is False

    # Validate 100% SHA-256 and AST integrity
    valid, errors = IntegrityValidator.validate_full_report(report_otly)
    assert valid is True, f"Report failed integrity verification: {errors}"


# ---------------------------------------------------------------------------
# A COMPANY BEFORE ITS FIRST ANNUAL REPORT
# ---------------------------------------------------------------------------

@pytest.mark.slow
def test_prospectus_is_used_when_no_annual_report_exists_yet():
    """Oatly at 2021-08-21 had filed no 10-K, 20-F or 40-F -- it IPO'd three
    months earlier. The fetcher looked only for annual forms, so it returned
    None and the step fell back to a 706-character hand-written fixture.

    What Oatly HAD filed by that date was a 424B4 prospectus, which carries the
    same material plus the market-opportunity figures an annual report usually
    omits -- and which are the figures Homm works from in that case study
    ("17 Milliarden USD" of milk-alternative retail value against the dairy
    market; the prospectus states $18bn per Euromonitor against ~$600bn).
    """
    from src.dal.sec_text_fetcher import SECTextFetcher

    sections = SECTextFetcher().fetch_structured_filing_sections("OTLY", as_of_date="2021-08-21")
    assert sections is not None
    business = sections.item_1_business or ""
    assert len(business) > 5000, "the prospectus must supply a real business section"
    # It must not claim to be something it is not.
    assert "IPO PROSPECTUS" in business
    assert "NOT an SEC Item 1" in business
    assert "billion" in business.lower(), "the market-opportunity figures must survive the parse"


@pytest.mark.slow
def test_a_filer_with_an_annual_report_is_unaffected_by_the_prospectus_fallback():
    """The prospectus is tried only after the annual forms, so a company with a
    real 10-K must still get the 10-K."""
    from src.dal.sec_text_fetcher import SECTextFetcher

    sections = SECTextFetcher().fetch_structured_filing_sections("LMT", as_of_date="2021-02-11")
    business = sections.item_1_business or ""
    assert len(business) > 5000
    assert "IPO PROSPECTUS" not in business, "LMT has a real 10-K and must not fall through"
