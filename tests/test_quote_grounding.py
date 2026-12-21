"""A quote counts as a citation only where the filing text has it (SOURCING_PLAN.md 1.2).

Quotes used to be checked against the whole dossier -- this engine's own metric
lines and the archetype classifier's hypotheses included -- and every quoted
citation was typed SEC_10K and named after its premise slot. Now a quote must
be found in one of the documents the dossier prints, and the citation names,
types and links that document.
"""
from src.dal.sec_text_fetcher import SECFilingSections
from src.router.llm_router import LLMRouter
from src.schemas.core import StructuredPremise
from src.workflows._step_kit import citation_for_premise

FILING = SECFilingSections(
    ticker="LMT", form_type="10-K", filed_date="2021-01-28", period_end="2020-12-31",
    source_url="https://www.sec.gov/Archives/edgar/data/936468/000093646821000004/lmt-20201231.htm",
    item_1_business=("Item 1. Business. Lockheed Martin Corporation is a global security and aerospace company. "
                     "The F-35 program is our largest program, generating 28% of our total consolidated net sales."),
    item_1a_risk_factors=("Item 1A. Risk Factors. We depend heavily on contracts with the U.S. Government for a "
                          "substantial portion of our business."))
ENGINE_LINE = "OPERATING_MARGIN_POSITION: 13.2% now, at the 100th percentile of its own 5-year filed range"
DOSSIER = ("=== FINANCIAL STATEMENTS & FORENSIC METRICS ===\n" + ENGINE_LINE + "\n"
           "=== COMPANY FILING: SECTIONS & MATERIAL CONTRACTS (LMT) ===\n"
           "[Item 1: Business]\n" + FILING.item_1_business + "\n"
           "[Item 1A: Risk Factors]\n" + FILING.item_1a_risk_factors)
F35 = "The F-35 program is our largest program, generating 28% of our total consolidated net sales"


def _router(monkeypatch, *quotes):
    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "enabled", False)
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: {
        "structured_premises": [{"empirical_fact": f"fact {i}", "economic_mechanism": "m", "decision_implication": "d",
                                 "source_section": "Item 7", "source_quote": q} for i, q in enumerate(quotes)],
        "evaluability": "EVALUATED",
        "conclusion": {"summary": "s", "why_not_higher": "c", "why_not_lower": "f"},
    })
    return router


def _premises(router, documents, anonymize=False):
    res = router.evaluate_universal_dossier_factor(
        factor_id="Factor 13", factor_name="Moat", company_name="Lockheed Martin Corporation", ticker="LMT",
        dossier_text=DOSSIER, premise_ids=["P1", "P2", "P3"], default_datasets=["S1"], as_of_date="2021-02-11",
        anonymize=anonymize, documents=documents)
    return res["structured_premises"]


def test_a_quote_of_the_engines_own_line_is_not_a_citation(monkeypatch):
    router = _router(monkeypatch, F35, ENGINE_LINE, "")
    filed, engine, _ = _premises(router, FILING.quotable_documents())
    assert filed.source_quote.startswith("The F-35 program is our largest")
    assert (filed.source_document, filed.source_type) == ("10-K filed 2021-01-28", "SEC_10K")
    assert filed.source_url == FILING.source_url
    assert filed.source_section == "Item 1: Business", "the section it was found in, not the model's 'Item 7'"
    assert engine.source_quote == "" and engine.source_document == ""
    # Handed the dossier text alone -- the old behaviour, kept for direct callers -- the
    # engine's line still passed as a quote. That is what the documents are for.
    assert _premises(router, None)[1].source_quote == ENGINE_LINE


def test_an_anonymised_run_matches_masked_quotes_against_masked_documents(monkeypatch):
    router = _router(monkeypatch, "Target Enterprise is a global security and aerospace company.", F35, "")
    first, second, _ = _premises(router, FILING.quotable_documents(), anonymize=True)
    assert first.source_quote == "Lockheed Martin Corporation is a global security and aerospace company."
    assert first.source_document == "10-K filed 2021-01-28" and second.source_quote.startswith("The F-35")


def test_a_citation_names_types_and_links_the_document_its_quote_was_found_in():
    found = StructuredPremise(
        premise_id="P1", premise_category="GENERAL", empirical_fact="f", economic_mechanism="m",
        decision_implication="d", source_quote="We depend heavily on contracts with the U.S. Government",
        source_section="Item 1A: Risk Factors", source_document="10-K filed 2021-01-28", source_type="SEC_10K",
        source_url=FILING.source_url, citation_ids=["S1"], calculation_ids=[])
    cite = citation_for_premise("Slot label naming some other source", found)
    assert cite.source_doc == "10-K filed 2021-01-28, Item 1A: Risk Factors"
    assert cite.source_type == "SEC_10K" and cite.source_url == FILING.source_url

    unplaced = found.model_copy(update={"source_document": "", "source_type": "", "source_url": None})
    cite = citation_for_premise("Slot label", unplaced)
    assert cite.source_doc == "Slot label" and cite.source_type == "OTHER", "never SEC_10K by default"


def test_every_form_has_a_source_type_and_empty_sections_are_not_documents():
    def kind(form):
        return SECFilingSections(ticker="X", form_type=form).source_type()
    assert [kind(f) for f in ("10-K", "10-K/A", "40-F", "20-F", "424B4", "ANNUAL_REPORT", None)] == \
        ["SEC_10K", "SEC_10K", "REGULATORY_FILING", "REGULATORY_FILING", "REGULATORY_FILING", "ANNUAL_REPORT", "OTHER"]
    assert [d.section for d in FILING.quotable_documents()] == ["Item 1: Business", "Item 1A: Risk Factors"]


def test_the_company_profile_keeps_only_quotes_the_filing_has(monkeypatch):
    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(router.step_cache, "enabled", False)
    monkeypatch.setattr(router, "_call_cli", lambda *a, **k: {
        "business_description": "A defense contractor.", "customer_breakdown": "", "geographic_breakdown": "",
        "source_quotes": [F35, ENGINE_LINE]})
    prof = router.author_company_profile(
        company_name="Lockheed Martin Corporation", ticker="LMT", dossier_text=DOSSIER, financial_facts="",
        as_of_date="2021-02-11", documents=FILING.quotable_documents())
    assert prof is not None and prof["source_quotes"] == [F35]
