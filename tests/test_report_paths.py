"""Reports are written where AI_STOCK_ANALYST_REPORTS_DIR says, and the suite
says a temporary directory (2026-10-07): a live run of it wrote its test
doubles' reports over reports/LMT_2021-02-11/, the bundle of a real analysis."""
import os
from pathlib import Path

from src.report_paths import reports_dir

ROOT = Path(__file__).resolve().parent.parent


def test_the_suite_writes_no_report_into_the_repositorys_reports():
    written = Path(reports_dir()).resolve()
    assert written.is_dir()
    assert not written.is_relative_to(ROOT), f"the suite writes reports under the repository: {written}"


def test_every_writer_defaults_to_the_reports_directory(monkeypatch, tmp_path):
    from src.dal.chart_plotter import ChartPlotterService
    from src.exporters.excel_exporter import ExcelReportExporter
    monkeypatch.setenv("AI_STOCK_ANALYST_REPORTS_DIR", str(tmp_path))
    assert ChartPlotterService().output_dir == os.path.join(str(tmp_path), "charts")
    assert ExcelReportExporter().output_dir == str(tmp_path)
    monkeypatch.delenv("AI_STOCK_ANALYST_REPORTS_DIR")
    assert reports_dir() == "reports", "outside the suite, reports/ under the working directory as before"
