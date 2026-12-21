"""The PDF and Excel exports print an unmeasured value as UNAVAILABLE -- never as
a number, a placeholder or a hand-written claim.

Found 2026-09-26. Among what the exports used to print: a CRV of "3.0 : 1"
(exactly the hurdle) and "$0.00" target/stop with no archetype profile; the
classifier's placeholder target = stop = price and CRV 1.0 as if measured; an
enterprise value assembled from debt and cash with the missing market cap read as
0; "$0.00 / share (+0.0%)" for a DCF that had no share count; "100% VERIFIED" on
every cover whatever the audit check found; "[AST-Verified]" on every
calculation; a "SHA-256 hash" per dataset computed from the dataset's own name;
every unidentified citation credited to the audited 10-K [S1]; and prose
asserting the company "is an established operating enterprise" when no profile
existed. These tests render reports offline (no pdflatex, no network).
"""
import hashlib
import os

import openpyxl
import pytest

from src.analytics.dcf_engine import DCFValuationResult
from src.schemas.archetype import CompanyArchetypeProfile
from src.schemas.report import Homm30FactorReport
from src.exporters.excel_exporter import ExcelReportExporter
from src.exporters.pdf_exporter import LaTeXPDFExporter, get_dataset_tag_for_source

RATIONALE = "No per-share value: the share count was unavailable."


def _report(**kw):
    base = dict(ticker="TEST", company_name="Test Co", sector="General", analysis_date="2021-02-11",
                listing_id="TEST:XNYS", trading_currency="USD", run_status="COMPLETE",
                macro_factors=[], micro_factors=[], verification_points=[])
    base.update(kw)
    return Homm30FactorReport(**base)


def _tex(report, artifact_dir=None):
    return LaTeXPDFExporter(pdflatex_cmd="pdflatex").generate_latex_source(report, artifact_dir=artifact_dir)


def _dcf(per_share: bool):
    """A DCF result as the engine returns it with / without a share count."""
    return DCFValuationResult.model_construct(
        ticker="TEST", valuation_date="2021-02-11", currency="USD" if per_share else None,
        current_share_price=50.0, shares_outstanding=1e8 if per_share else None,
        wacc_pct=7.5, terminal_growth_pct=2.0, projections_10y=[],
        cumulative_pv_explicit_fcf=1000.0, terminal_year_fcf=100.0, terminal_value=2000.0,
        pv_terminal_value=900.0, enterprise_value=1900.0, total_debt=100.0, cash_and_equivalents=50.0,
        net_debt=50.0, implied_equity_value=1850.0,
        implied_fair_value_per_share=18.5 if per_share else None,
        upside_downside_pct=-63.0 if per_share else None,
        conservative_macro_target_price=None, macro_discount_pct=None,
        macro_discount_rationale=RATIONALE if not per_share else "No conservative target: Factors 8 and 9 were not scored.",
        sensitivity_wacc_steps=[7.0, 8.0] if per_share else [],
        sensitivity_growth_steps=[1.5, 2.5] if per_share else [],
        sensitivity_fair_values=[[20.0, 60.0], [15.0, 55.0]] if per_share else [],
        model_assumptions_summary="assumptions")


def test_a_report_with_nothing_measured_prints_absence_not_numbers():
    tex = _tex(_report(audit_trace_valid=False))
    for fabricated in ("$0.00", "3.0 : 1", "None", "100\\% VERIFIED", "established operating enterprise",
                       "zero computational errors", "Bloomberg"):
        assert fabricated not in tex, fabricated
    assert "Audit Trace Check:} \\textcolor{CrimsonRed}{\\textbf{FAILED}}" in tex
    assert "Share Price: \\textbf{UNAVAILABLE}" in tex


def test_a_placeholder_target_is_not_printed_as_a_crv():
    ap = CompanyArchetypeProfile(archetype="NEUTRAL_MARKET_PERFORMER", is_long_candidate=True, ticker="TEST", target_price=50.0, stop_loss_price=50.0, crv_ratio=1.0,
                                 target_price_source="UNAVAILABLE")
    tex = _tex(_report(archetype_profile=ap, current_share_price=50.0))
    assert "1.0 : 1" not in tex and "USD~50.00}} & \\Large \\textbf{USD~50.00" not in tex
    assert "Target source: UNAVAILABLE" in tex

    wb = openpyxl.load_workbook(ExcelReportExporter(output_dir=os.environ.get("TMPDIR", "/tmp")).export_report(
        _report(archetype_profile=ap), filename="absence_crv.xlsx"))
    crv = {r[0].value: r[1].value for r in wb["Executive Summary"].iter_rows()}
    assert crv["Risk-Reward Ratio (CRV):"] == "UNAVAILABLE"


def test_enterprise_value_needs_a_real_market_cap():
    # The pipeline can hand over EV = debt - cash when the market cap is missing.
    tex = _tex(_report(market_cap=None, enterprise_value=5e8, total_debt=6e8, cash_and_equivalents=1e8,
                       annual_ebitda=1e8))
    assert "Enterprise Value [S3]: \\textbf{UNAVAILABLE}" in tex
    assert "EV / EBITDA Multiple [S1,S3]: \\textbf{UNAVAILABLE}" in tex


@pytest.mark.parametrize("per_share", [False, True])
def test_dcf_fair_value_prints_only_when_computed(tmp_path, per_share):
    from src.schemas.core import StrictDateObject, StrictThoughtsObject
    from src.schemas.factor import FactorEvaluationObject
    f15 = FactorEvaluationObject(
        factor_id="Factor 15", factor_name="DCF",
        data_date=StrictDateObject(iso_timestamp="2021-02-11T00:00:00Z", year=2021),
        analytical_reasoning=StrictThoughtsObject(structured_premises=["p"], observed_tensions_or_biases=["None"],
                                                  inference_rule_applied="not_assessed"))
    report = _report(micro_factors=[f15], dcf_valuation_result=_dcf(per_share))
    tex = _tex(report)
    xl = openpyxl.load_workbook(ExcelReportExporter(output_dir=str(tmp_path)).export_report(report))
    xl_text = "\n".join(str(c.value) for row in xl["DCF Model"].iter_rows() for c in row if c.value is not None)
    if per_share:
        assert "Unconstrained DCF Fair Value: USD~18.50 / share" in tex
        assert "Sensitivity Grid (WACC vs." in tex and "not computed --" not in tex.split("[T3]")[1][:40]
        assert "USD 18.50 per share (Upside: -63.0%)" in xl_text
    else:
        assert "DCF Fair Value per share: not computed} -- " + RATIONALE in tex
        assert "[T3] DCF Valuation Sensitivity Grid:} not computed -- " + RATIONALE in tex
        assert "/ share" not in tex.split("[T2]")[1].split("[T3]")[0].replace("per share", "")
        assert "Not computed -- " + RATIONALE in xl_text
        assert "DCF Valuation Sensitivity Matrix: not computed" in xl_text
        # A DCF whose currency was not stated says so, rather than "$".
        assert "Currency: UNAVAILABLE" in xl_text
    assert "None" not in xl_text


def test_dataset_hashes_are_of_real_files_or_absent(tmp_path):
    assert "No data payload files were exported" in _tex(_report(), artifact_dir=str(tmp_path / "missing"))
    (tmp_path / "market_data.json").write_bytes(b'{"ticker": "TEST"}')
    tex = _tex(_report(), artifact_dir=str(tmp_path))
    digest = hashlib.sha256(b'{"ticker": "TEST"}').hexdigest()
    assert digest[:32] in tex and digest[32:] in tex
    # The old per-dataset "hash" was sha256 of this label string.
    label_hash = hashlib.sha256(b"S1:TEST:2021-02-11:sec_10k.json").hexdigest()
    assert label_hash[:16] not in tex


def test_an_unidentified_citation_gets_no_dataset_tag():
    assert get_dataset_tag_for_source("", "") is None
    assert get_dataset_tag_for_source("an internal memo", "nothing identifiable") is None
    assert get_dataset_tag_for_source("SEC EDGAR 10-K", "") == "S1"


def test_a_chart_that_was_not_drawn_is_named_and_not_linked():
    from src.schemas.core import StrictDateObject, StrictThoughtsObject
    from src.schemas.factor import FactorEvaluationObject
    f12 = FactorEvaluationObject(
        factor_id="Factor 12", factor_name="ROIC",
        data_date=StrictDateObject(iso_timestamp="2021-02-11T00:00:00Z", year=2021),
        analytical_reasoning=StrictThoughtsObject(structured_premises=["roic vs wacc"],
                                                  observed_tensions_or_biases=["None"],
                                                  inference_rule_applied="not_assessed"))
    tex = _tex(_report(micro_factors=[f12], generated_chart_paths={"TEST_roic_wacc_spread": ""}))
    assert "Chart not drawn -- Historical Value Creation" in tex
    assert "[CH2]" not in tex and "includegraphics" not in tex
