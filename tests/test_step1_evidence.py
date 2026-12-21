"""Step 1's evidence behind HOMM_STEP1_EVIDENCE (2026-11-25, "figures" until measured).

Step 1 classified on the measured figures alone while the thirty steps read the
whole filing, so where the data layer measured nothing it saw nothing. Two arms
put the same question with more evidence: "filing" shows the dossier's own
document, "tools" lets the step fetch through the date-locked tools, that
document bound to them. The fixtures are synthetic: no case company's name,
filing or figure."""
import pytest

from src.dal.dossier import CompanyContextDossier
from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
from src.dal.sec_text_fetcher import FILING_TEXT_BEGIN, SECFilingSections
from src.router import step_tools
from src.router.llm_router import LLMRouter, _relocate_filing
from src.router.llm_steps import LLMStepCache
from src.router.masking import MASK_NAME
from src.router.prompts import (STEP1_NO_FILING_NOTE, STEP1_TOOLS_NOTE, build_archetype_prompt,
                                build_unconstrained_factor_prompt, step1_evidence)
from src.workflows import step1_classifier
from src.workflows.step1_classifier import FILING_NOT_READ, Step1Filing, read_filing_for_step1

AS_OF = "2021-03-01"
ANSWER = {"archetype": "AVERAGE_GROWERS", "corporate_lifecycle_phase": "PHASE_3_CASH_COW",
          "capital_allocation_regime": "REINVESTMENT_INTERNAL", "is_long_candidate": True,
          "discovered_catalysts": ["c"], "discovered_kill_factors": ["k"], "thesis_narrative_summary": "t"}


def _market() -> TickerMarketData:
    return TickerMarketData(ticker="XYZ", company_name="Xyzzy Widgets", company_name_provider="Xyzzy Widgets Group",
                            sector="Industrials", industry="Machinery", listing_country="US")


def _sections(**kw) -> SECFilingSections:
    base = dict(ticker="XYZ", company_name="Xyzzy Widgets", form_type="10-K", period_end="2020-12-31",
                filed_date="2021-01-28", filing_provenance="SEC_EDGAR_FILING_TEXT",
                item_1_business="Xyzzy Widgets makes widgets for factories.",
                item_7_mda="Revenue rose to 120 million in 2020.",
                full_text="Xyzzy Widgets makes widgets for factories. Revenue rose to 120 million in 2020.",
                issuer_names=["XYZZY WIDGETS INC", "Old Gizmo Corp"])
    base.update(kw)
    return SECFilingSections(**base)


class _Router(LLMRouter):
    """The real router up to the CLI call, which it records."""

    def __init__(self):
        super().__init__()
        self.step_cache = LLMStepCache(enabled=False)
        self.sent = []
        self.bound_during_call = None

    def is_llm_available(self) -> bool:
        return True

    def _call_cli(self, prompt, system_message="", tier="", resume_session_id=None, tools=None):
        self.sent.append({"prompt": prompt, "system": system_message, "tools": tools})
        if tools is not None:
            as_of, step, ticker = tools
            self.bound_during_call = (step_tools.target_bound(step, as_of, ticker),
                                      step_tools.filing_bound(step, as_of, ticker), step_tools.session(*tools))
        return dict(ANSWER)


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch, tmp_path):
    for env in ("HOMM_STEP1_EVIDENCE", "HOMM_STEP_TOOLS"):
        monkeypatch.delenv(env, raising=False)
    monkeypatch.setenv("AI_STOCK_ANALYST_CLI_CWD", str(tmp_path))


def _classify(router, **kw):
    fin = FinancialStatementData(ticker="XYZ")
    return router.classify_archetype_and_catalysts(_market(), fin, anonymize=True, as_of_date=AS_OF, **kw)


def test_step1_sees_its_figures_alone_unless_the_switch_says_otherwise():
    router = _Router()
    _classify(router, filing=_sections(), former_names=["Old Gizmo Corp"])
    sent = router.sent[-1]
    # The default prompt is byte for byte what it was: the filing passed in is not shown.
    assert sent["prompt"] == build_archetype_prompt(_market(), FinancialStatementData(ticker="XYZ"),
                                                    anonymize=True, as_of_date=AS_OF)
    assert sent["tools"] is None and not step_tools.enabled_for("Step 1")


def test_a_misspelt_arm_fails_rather_than_run_as_the_default(monkeypatch):
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "filng")
    with pytest.raises(ValueError, match="HOMM_STEP1_EVIDENCE"):
        step1_evidence()


def test_the_filing_arm_shows_the_dossiers_document_and_shares_the_steps_system_prompt(monkeypatch):
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "filing")
    market, sections = _market(), _sections()
    former = ["XYZZY WIDGETS INC", "Old Gizmo Corp", "Xyzzy Widgets Group"]
    router = _Router()
    _classify(router, filing=sections, former_names=former)
    prompt = router.sent[-1]["prompt"]
    assert FILING_TEXT_BEGIN in prompt and "Revenue rose to 120 million in 2020." in prompt
    assert "10-K, for the period ending 2020-12-31, filed 2021-01-28 (32 days before the analysis date)" in prompt
    # Masked as the dossier is: the company's names, present, former and today's, are not shown.
    assert MASK_NAME in prompt and "Xyzzy" not in prompt and "Gizmo" not in prompt
    assert router.sent[-1]["tools"] is None

    # The same system prompt as a step reading the dossier built from this filing:
    # one cached prefix for Step 1 and the thirty steps.
    dossier = CompanyContextDossier.build_from_dal(
        market=market, financials=FinancialStatementData(ticker="XYZ"), macro=MacroEconomicData(),
        analysis_date=AS_OF, anonymize=True, filing_read=True, sec_filing_sections=sections)
    assert dossier.former_names == former
    step_prompt = build_unconstrained_factor_prompt(
        factor_id="Factor 11", factor_name="Factor 11", company_name=market.company_name or "", ticker="XYZ",
        dossier_text=dossier.format_dossier_text(), anonymize=True, former_names=dossier.former_names)
    step1_system = _relocate_filing(prompt, "system")[1]
    assert step1_system is not None and step1_system == _relocate_filing(step_prompt, "system")[1]


def test_the_filing_arm_says_so_when_no_filing_was_found(monkeypatch):
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "filing")
    router = _Router()
    _classify(router, filing=None, former_names=[])
    assert router.sent[-1]["prompt"].endswith(STEP1_NO_FILING_NOTE)
    assert FILING_TEXT_BEGIN not in router.sent[-1]["prompt"]


def test_the_tools_arm_offers_the_tools_with_the_company_and_its_own_filing_bound(monkeypatch):
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "tools")
    router = _Router()
    _classify(router, filing=_sections(), former_names=["Old Gizmo Corp"])
    sent = router.sent[-1]
    assert sent["tools"] == (AS_OF, "Step 1", "XYZ")
    assert sent["prompt"].endswith(STEP1_TOOLS_NOTE + step_tools.TARGET_NOTE)
    assert FILING_TEXT_BEGIN not in sent["prompt"]
    assert router.bound_during_call is not None
    target, filing, (config, _log, allowed) = router.bound_during_call
    assert target and filing
    assert "mcp__engine__annual_report_section" in allowed
    text = open(config, encoding="utf-8").read()
    assert "--filing" in text and "--target" in text and "--no-fetch" not in text
    # Withdrawn after the call.
    assert not step_tools.target_bound("Step 1", AS_OF, "XYZ")
    assert not step_tools.filing_bound("Step 1", AS_OF, "XYZ")


def test_step1_has_tools_only_under_its_own_switch(monkeypatch):
    monkeypatch.setenv("HOMM_STEP_TOOLS", "all")
    assert step_tools.enabled_for("Factor 3") and not step_tools.enabled_for("Step 1")
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "filing")
    assert not step_tools.enabled_for("Step 1")
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "tools")
    monkeypatch.setenv("HOMM_STEP_TOOLS", "0")
    assert step_tools.enabled_for("Step 1") and not step_tools.enabled_for("Factor 15")


def test_a_bound_filing_answers_for_the_company_and_only_for_it(monkeypatch):
    payload = step_tools.filing_payload(_sections(), "XYZ")
    assert payload is not None
    target = {"ticker": "XYZ", "company_name": "Xyzzy Widgets", "former_names": ["Old Gizmo Corp"]}
    text, failed, meta = step_tools.call_tool(AS_OF, "annual_report_section",
                                              {"company": "TARGET_EQUITY", "section": "business"},
                                              target=target, filing=payload)
    assert not failed and "Item 1: Business" in text and "makes widgets" in text
    assert "Xyzzy" not in text and MASK_NAME in text
    assert meta is not None and meta["section"] == "Item 1: Business"
    # Unmasked, by its ticker in any case.
    text, failed, _ = step_tools.call_tool(AS_OF, "annual_report_section", {"company": "xyz", "section": "full"},
                                           filing=payload)
    assert not failed and "Filing text" in text and "Revenue rose" in text
    # A section the document does not have says so; it is not a failure.
    text, failed, meta = step_tools.call_tool(AS_OF, "annual_report_section", {"company": "XYZ",
                                                                              "section": "risk_factors"},
                                              filing=payload)
    assert not failed and "could not be located" in text and meta is None
    # Any other company is read as before.
    monkeypatch.setitem(step_tools._IMPL, "annual_report_section", lambda as_of, a: f"read {a['company']}")
    text, failed, _ = step_tools.call_tool(AS_OF, "annual_report_section", {"company": "ABC", "section": "full"},
                                           filing=payload)
    assert text == "read ABC" and not failed
    assert step_tools.filing_payload(None, "XYZ") is None
    assert step_tools.filing_payload(_sections(full_text=""), "XYZ") is None


class _NoFetch:
    def fetch_structured_filing_sections(self, *a, **k):
        raise AssertionError("the filing was read again")


def test_the_filing_is_read_once_for_step1_and_the_dossier(monkeypatch):
    reads = []
    monkeypatch.setattr(step1_classifier, "company_filing", lambda m, d: reads.append((m.ticker, d)) or _sections())
    assert read_filing_for_step1(_market(), AS_OF) is FILING_NOT_READ and reads == []
    monkeypatch.setenv("HOMM_STEP1_EVIDENCE", "tools")
    got = read_filing_for_step1(_market(), AS_OF)
    assert reads == [("XYZ", AS_OF)] and got.read and got.sections is not None
    assert got.former_names == ["XYZZY WIDGETS INC", "Old Gizmo Corp", "Xyzzy Widgets Group"]
    # The dossier takes what was read -- nothing found included -- and reads nothing itself.
    dossier = CompanyContextDossier.build_from_dal(
        market=_market(), financials=FinancialStatementData(ticker="XYZ"), macro=MacroEconomicData(),
        analysis_date=AS_OF, sec_text_fetcher=_NoFetch(), filing_read=True,  # type: ignore[arg-type]
        sec_filing_sections=None)
    assert dossier.sec_filing_sections is None


class _KwargsRouter:
    def __init__(self):
        self.kwargs = None

    def is_llm_available(self):
        return True

    def classify_archetype_and_catalysts(self, market, fin, **kwargs):
        self.kwargs = kwargs
        return dict(ANSWER)


def test_step1_passes_the_filing_only_where_it_was_read():
    router = _KwargsRouter()
    fin = FinancialStatementData(ticker="XYZ")
    step1_classifier.run_step1_classifier(_market(), fin, router=router, anonymize=True,  # type: ignore[arg-type]
                                          as_of_date=AS_OF)
    assert router.kwargs == {"anonymize": True, "as_of_date": AS_OF}
    sections = _sections()
    step1_classifier.run_step1_classifier(_market(), fin, router=router, anonymize=True,  # type: ignore[arg-type]
                                          as_of_date=AS_OF, filing=Step1Filing(True, sections, ["Old Gizmo Corp"]))
    assert router.kwargs == {"anonymize": True, "as_of_date": AS_OF, "filing": sections,
                             "former_names": ["Old Gizmo Corp"]}
