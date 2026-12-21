"""A neutral Step 1 class carries no thesis direction (2026-11-14).

Step 1's NEUTRAL_MARKET_PERFORMER answered the yes/no direction field all the
same, and its "not long" was read by every later step as a short thesis: on the
2026-11-13 run three of the six cases (Oatly, Stroeer, blockescence) had Factors
4, 7, 15, 17 and 18 and the carry-forward weigh evidence for or against a short
the classifier never proposed."""
from src.dal.models import FinancialStatementData, TickerMarketData
from src.router import carry_forward
from src.schemas.archetype import CompanyArchetypeProfile, thesis_direction_label
from src.workflows import step1_classifier


class _Router:
    def __init__(self, archetype: str, is_long):
        self.answer = {"archetype": archetype, "is_long_candidate": is_long,
                       "corporate_lifecycle_phase": "PHASE_3_CASH_COW",
                       "capital_allocation_regime": "DIVIDEND_BUYBACK",                        "dominant_catalyst": "c", "primary_kill_factor": "k", "discovered_catalysts": ["c"],
                       "discovered_kill_factors": ["k"], "thesis_narrative_summary": "s"}

    def is_llm_available(self):
        return True

    def classify_archetype_and_catalysts(self, market, fin, anonymize=False, as_of_date=None):
        return dict(self.answer)


def _profile(monkeypatch, archetype: str, is_long):
    class _Target:
        target_price, source, dcf_result = 120.0, "DCF", None
    monkeypatch.setattr(step1_classifier, "resolve_target_price", lambda *a: _Target())
    monkeypatch.setattr(step1_classifier, "dcf_unavailable_reason", lambda *a: "no free cash flow")
    monkeypatch.setattr(step1_classifier, "resolve_crv", lambda *a: None)
    market = TickerMarketData(ticker="X", current_price=100.0, market_data_provenance="SEC_EDGAR_PRICE")
    return step1_classifier.run_step1_classifier(market, FinancialStatementData(ticker="X"),
                                                 router=_Router(archetype, is_long),  # type: ignore[arg-type]
                                                 as_of_date="2021-08-21")


def test_a_neutral_class_carries_no_direction_and_no_stop(monkeypatch):
    p = _profile(monkeypatch, "NEUTRAL_MARKET_PERFORMER", False)
    assert p.is_long_candidate is None
    assert p.target_price == 120.0 and p.stop_loss_price is None and p.crv_ratio is None
    assert thesis_direction_label(p).startswith("NONE (Step 1 classified the company NEUTRAL_MARKET_PERFORMER")


def test_a_directed_class_keeps_its_direction(monkeypatch):
    assert _profile(monkeypatch, "WERTZERSTOERER", None).is_long_candidate is False
    assert _profile(monkeypatch, "ROHSTOFFE_EDELMETALLE", True).is_long_candidate is True


def test_his_category_decides_the_direction_not_the_yes_no_field_beside_it(monkeypatch):
    """His chapter divides his categories into long and short (course-pdf-32 S3,
    S4): a turnaround is a long thesis whatever the model's yes/no field says, a
    value destroyer a short one (2026-11-25)."""
    assert _profile(monkeypatch, "TURNAROUND", False).is_long_candidate is True
    assert _profile(monkeypatch, "WERTZERSTOERER", True).is_long_candidate is False


def test_the_label_names_each_case():
    def ap(arch, d):
        return CompanyArchetypeProfile(ticker="X", archetype=arch, is_long_candidate=d)
    assert thesis_direction_label(None) == "UNAVAILABLE (no Step 1 classification)"
    assert thesis_direction_label(ap("ROHSTOFFE_EDELMETALLE", True)) == "LONG"
    assert thesis_direction_label(ap("VALUATION", False)) == "SHORT"
    assert "carries no thesis direction" in thesis_direction_label(ap("NEUTRAL_MARKET_PERFORMER", None))


def test_the_carried_target_gets_no_crv_without_a_direction(monkeypatch):
    ap = CompanyArchetypeProfile(ticker="X", archetype="NEUTRAL_MARKET_PERFORMER", is_long_candidate=None,
                                 stop_loss_price=None)
    monkeypatch.setattr(carry_forward, "valuation",
                        lambda t, d: {"price": 100.0, "value_per_share": 90.0, "assumptions": {}})
    monkeypatch.setattr(carry_forward, "valuation_line", lambda v: "scenario")
    out = carry_forward.thesis_with_valuation(ap, "X", "2021-08-21")
    assert out.crv_ratio is None and out.target_price == 90.0
