"""The report header shows the target the points verified (Rule 5 plan, item 1d,
2026-10-18). With carry-forward and Factor 15's DCF tool on, the points verify
Factor 15's central scenario; the header printed Step 1's measured-DCF target and
CRV, the opposite of every point beneath it."""

from src.pipeline import Homm30FactorPipeline
from src.schemas.archetype import CompanyArchetypeProfile
from src.schemas.report import Homm30FactorReport


def _report(verified):
    step1 = CompanyArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", is_long_candidate=True,
                                    ticker="TEST",
                                    target_price=495.53, stop_loss_price=305.23, crv_ratio=4.6,
                                    target_price_source="DCF", stop_source="ATR")
    vt = step1.model_copy(update={"target_price": 273.49, "crv_ratio": -1.9,
                                  "target_price_source": "FACTOR15_SCENARIO",
                                  "target_price_basis": "Factor 15's central scenario"}) if verified else None
    return Homm30FactorReport(ticker="TEST", company_name="Test Co", sector="General", analysis_date="2021-02-11",
                              listing_id="TEST:XNYS", trading_currency="USD", run_status="COMPLETE",
                              macro_factors=[], micro_factors=[], verification_points=[],
                              archetype_profile=step1, verified_thesis=vt)


def _header(report, tmp_path):
    pipeline = Homm30FactorPipeline.__new__(Homm30FactorPipeline)
    path = pipeline.export_markdown_report(report, output_path=str(tmp_path / "r.md"))
    return open(path, encoding="utf-8").read().split("## COVERAGE")[0]


def test_the_header_leads_with_the_target_the_points_verified(tmp_path):
    md = _header(_report(verified=True), tmp_path)
    first, second = md.index("the target the points verified"), md.index("Step 1's CRV, before the factors ran")
    assert first < second
    assert "273.49" in md and "FACTOR15_SCENARIO" in md and "495.53" in md


def test_without_a_scenario_the_header_is_step_1s_alone(tmp_path):
    md = _header(_report(verified=False), tmp_path)
    assert "- **Calculated CRV**: `4.6:1`" in md and "the target the points verified" not in md
