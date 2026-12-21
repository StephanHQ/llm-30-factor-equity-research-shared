"""Three hand-made selections by industry, each behind a switch (2026-11-25, off
until measured).

The audit after the two-reader evaluation of 2026-11-24 found six selections
made by an industry's name rather than a rule (Rule 5, check 5); one held-out
case's industry fits each. These switches take out the three that shape a normal
run:
  * HOMM_DEMAND_FROM_TOOLS: no industry word chooses Factor 2's demand driver or
    Factor 6's world demand; Factors 2 and 6 get the date-locked tools instead.
  * HOMM_FILING_TEXT_BY_REQUEST: a request for a filing figure is matched by its
    own words, not by a five-row vocabulary three of whose rows are one case's.
  * HOMM_REGULATION_FROM_FILING: Factor 9 gives no industry keyword tier and reads
    the state's part in the market from the company's own filing.
The fixtures are synthetic: no case company's name, filing or figure."""
from src.dal.autonomous_discovery import AutonomousDataDiscoveryService, _request_words
from src.dal.models import MacroEconomicData, TickerMarketData
from src.router import step_tools
from src.workflows.macro.step_02_demographics import _classify_sector_demand_driver
from src.workflows.macro.step_09_government import FILING_REGULATION_NOTE, evaluate_factor_9_government
from tests.measuring_router import MeasuringRouter, _StubDossier


def test_no_industry_word_chooses_the_demand_series_under_the_switch(monkeypatch):
    for env in ("HOMM_DEMAND_FROM_TOOLS", "HOMM_INDUSTRY_EVIDENCE", "HOMM_STEP_TOOLS"):
        monkeypatch.delenv(env, raising=False)
    assert _classify_sector_demand_driver("Industrials", "Aerospace & Defense") == "defense"
    assert not step_tools.enabled_for("Factor 2") and not step_tools.enabled_for("Factor 6")

    monkeypatch.setenv("HOMM_DEMAND_FROM_TOOLS", "1")
    # The company takes its sector's driver like any other company of its sector.
    assert _classify_sector_demand_driver("Industrials", "Aerospace & Defense") == "other"
    assert _classify_sector_demand_driver("Healthcare", "Medical Devices") == "healthcare"
    assert _classify_sector_demand_driver(None, "Aerospace & Defense") == "unknown"
    # What the code no longer hands Factors 2 and 6, they can fetch -- and only they.
    assert step_tools.enabled_for("Factor 2") and step_tools.enabled_for("Factor 6")
    assert not step_tools.enabled_for("Factor 3")
    assert step_tools.enabled_for("Factor 15")  # the default tool step keeps its tools


class _Sections:
    item_1_business = ("We sell through distributors. Our largest customer accounted for 31% of net sales "
                       "in 2020.")
    item_1a_risk_factors = ("Third-party co-packers produced 64% of our volume in 2020. We rely on a small "
                            "number of suppliers.")
    item_7_mda = "Warehouse capacity utilization reached 87% in the fourth quarter."


class _Fetcher:
    def fetch_structured_filing_sections(self, ticker, as_of_date=None):
        return _Sections()


def _service() -> AutonomousDataDiscoveryService:
    service = AutonomousDataDiscoveryService(as_of_date="2021-03-01")
    service.sec_text_fetcher = _Fetcher()  # type: ignore[assignment]
    return service


def test_a_filing_request_is_read_in_its_own_words_under_the_switch(monkeypatch):
    monkeypatch.delenv("HOMM_FILING_TEXT_BY_REQUEST", raising=False)
    service = _service()
    # The vocabulary routes a co-packer request and nothing outside its rows.
    assert service._fetch_sec_contract_or_text_metric("co_packer_share", "XYZ")[0] == 64
    assert service._fetch_sec_contract_or_text_metric("warehouse_capacity_utilization", "XYZ") is None

    monkeypatch.setenv("HOMM_FILING_TEXT_BY_REQUEST", "1")
    hit = service._fetch_sec_contract_or_text_metric("warehouse_capacity_utilization", "XYZ")
    assert hit is not None and hit[0] == 87 and "87%" in hit[1] and "Item 7" in hit[4]
    largest = service._fetch_sec_contract_or_text_metric("largest_customer_net_sales", "XYZ")
    assert largest is not None and largest[0] == 31 and "Item 1 " in largest[4]
    # A co-packer request is read like any other: by its words, not by a row.
    assert service._fetch_sec_contract_or_text_metric("third_party_packers_volume", "XYZ")[0] == 64
    # Every word must be in the sentence: "packers" and "production" are not both in any.
    assert service._fetch_sec_contract_or_text_metric("co_packer_production", "XYZ") is None
    # One word names no topic precisely enough (it drew wrong figures on real filings).
    assert service._fetch_sec_contract_or_text_metric("number_of_customers", "XYZ") is None
    # No sentence carries the request's words and a figure: the filing does not state it.
    assert service._fetch_sec_contract_or_text_metric("hedging_policy_notional", "XYZ") is None
    # The filing's own section names and quantity words name no topic.
    assert _request_words("item_1a_risk_factors percent of total") == []


def _factor9_input(monkeypatch, **env) -> str:
    for key in ("HOMM_REGULATION_FROM_FILING", "HOMM_GOVERNMENT_FINANCE", "HOMM_TOP_DOWN_FILING"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    market = TickerMarketData(ticker="XYZ", company_name="Xyz Corp", sector="Industrials",
                              industry="Aerospace & Defense", listing_country="US")
    router = MeasuringRouter()
    evaluate_factor_9_government(market, MacroEconomicData(), router=router, dossier=_StubDossier())
    return router.measured


def test_factor9_gives_no_industry_tier_and_points_to_the_filing_under_the_switch(monkeypatch):
    default = _factor9_input(monkeypatch)
    assert "REGULATION_INTENSITY_CLASSIFICATION" in default and FILING_REGULATION_NOTE not in default

    for env in ({"HOMM_REGULATION_FROM_FILING": "1"},
                {"HOMM_REGULATION_FROM_FILING": "1", "HOMM_GOVERNMENT_FINANCE": "0"}):
        switched = _factor9_input(monkeypatch, **env)
        assert "REGULATION_INTENSITY_CLASSIFICATION" not in switched, env
        assert FILING_REGULATION_NOTE in switched, env
        # His question stays as it was.
        assert "How heavily is the government involved in the market" in switched, env
    # A step not shown the filing is not pointed to it.
    withheld = _factor9_input(monkeypatch, HOMM_REGULATION_FROM_FILING="1", HOMM_TOP_DOWN_FILING="0")
    assert "REGULATION_INTENSITY_CLASSIFICATION" not in withheld and FILING_REGULATION_NOTE not in withheld


def test_the_data_layer_reads_world_military_spending_by_no_industry_word_under_the_switch(monkeypatch):
    """Factor 2 and Factor 6 print world military expenditure only where the data
    layer read it, for an industry named defence; under the switch it reads it
    for no industry. The filing's own evidence of a government customer (Factor 6,
    policy_momentum) is read either way."""
    from src.dal import data_fetcher, macro_regime, policy_momentum
    monkeypatch.setattr(policy_momentum, "resolve_policy_momentum", lambda *a: {"provenance": "TEST"})
    monkeypatch.setattr(policy_momentum, "format_policy_fact", lambda pm: "policy evidence")
    monkeypatch.setattr(macro_regime, "military_expenditure_fact", lambda d: ("world military expenditure", "REAL"))
    market = TickerMarketData(ticker="XYZ", sector="Industrials", industry="Aerospace & Defense")
    fetcher = data_fetcher.DataFetcher.__new__(data_fetcher.DataFetcher)
    monkeypatch.delenv("HOMM_DEMAND_FROM_TOOLS", raising=False)
    read = fetcher.with_policy_exposure(market, "XYZ:XETR", "2021-01-04")
    assert read.military_expenditure_provenance == "REAL" and read.policy_momentum_fact == "policy evidence"
    monkeypatch.setenv("HOMM_DEMAND_FROM_TOOLS", "1")
    read = fetcher.with_policy_exposure(market, "XYZ:XETR", "2021-01-04")
    assert read.military_expenditure_provenance != "REAL" and read.policy_momentum_fact == "policy evidence"
