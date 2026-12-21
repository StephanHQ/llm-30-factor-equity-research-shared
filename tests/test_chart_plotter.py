"""
Unit tests for ChartPlotterService.

Until 2026-09-26 every chart drew a typed-in series when its input was missing
(a "FRED" macro history, an "SEC EDGAR" ROIC/WACC history, one case study's four
segments) and the insider chart drew invented trades for every ticker without
reading its input. The old test here asserted exactly that: a chart file for
every call made with no data at all. These tests pin the replacement contract:
real observations on or before the as-of date, gaps for missing points, and no
chart -- an empty path -- when there is nothing real to draw.
"""

import math
import os

import matplotlib
import pytest

from src.dal.chart_plotter import ChartPlotterService, _point_in_time


def _svg_text(pdf_path: str) -> str:
    with open(pdf_path.replace(".pdf", ".svg"), encoding="utf-8") as f:
        return f.read()


def test_no_data_draws_no_chart_and_invents_nothing(tmp_path):
    plotter = ChartPlotterService(output_dir=str(tmp_path))
    paths = [
        plotter.plot_macro_rates_and_yield_curve("TEST"),
        plotter.plot_roic_wacc_spread_history("TEST"),
        plotter.plot_dividend_buyback_ramp("TEST"),
        plotter.plot_sotp_segment_breakdown("TEST", segments=[]),
        plotter.plot_insider_transactions("TEST"),
    ]
    assert paths == [""] * 5
    assert os.listdir(tmp_path) == []
    assert len(plotter.skipped_charts) == 5


def test_point_in_time_filter_keeps_only_what_existed_on_the_date():
    cutoff = "2021-02-11"
    kept = _point_in_time({
        "2020": 1.0, "2021": 2.0,               # a year is complete only after it ends
        "2021-01": 3.0, "2021-02": 4.0,         # so is a month
        "2021-02-11": 5.0, "2021-02-12": 6.0,   # a dated observation up to the day itself
        "2019-12-31": float("nan"), "2018-12-31": "7.0", "later": 8.0,
    }, cutoff)
    assert kept == {"2020": 1.0, "2021-01": 3.0, "2021-02-11": 5.0}


def test_macro_chart_draws_real_points_and_names_missing_series(tmp_path):
    plotter = ChartPlotterService(output_dir=str(tmp_path))
    spread = {"2019-06-28": 0.1, "2019-12-31": 0.3, "2020-06-30": 0.5,
              "2020-12-31": 0.8, "2021-06-30": 1.2}  # the last is after the as-of date
    with matplotlib.rc_context({"svg.fonttype": "none"}):
        path = plotter.plot_macro_rates_and_yield_curve("TEST", historical_spread=spread,
                                                        as_of_date="2021-02-11")
    assert path and os.path.exists(path)
    svg = _svg_text(path)
    assert "2021-06-30" not in svg
    assert "CPI Inflation" not in svg and "Fed Funds Rate" not in svg
    assert "not available: CPI, Fed Funds" in svg

    # Three real points are not a history: no chart, and the file from the
    # run above is removed rather than left to stand in for this one.
    short = {k: spread[k] for k in list(spread)[:3]}
    assert plotter.plot_macro_rates_and_yield_curve("TEST", historical_spread=short,
                                                    as_of_date="2021-02-11") == ""
    assert not os.path.exists(path)
    assert not os.path.exists(path.replace(".pdf", ".svg"))


def test_roic_chart_without_wacc_draws_no_spread(tmp_path):
    plotter = ChartPlotterService(output_dir=str(tmp_path))
    with matplotlib.rc_context({"svg.fonttype": "none"}):
        path = plotter.plot_roic_wacc_spread_history(
            "TEST", historical_roic={"2017": 9.0, "2018": 10.0, "2019": 11.0, "2020": 12.0},
            as_of_date="2020-06-30")
    svg = _svg_text(path)
    assert "WACC not available" in svg
    assert "Spread (ROIC - WACC)" not in svg
    assert ">2020<" not in svg  # FY2020 was not complete on 2020-06-30


def test_sotp_chart_skips_the_unset_zero_default(tmp_path):
    plotter = ChartPlotterService(output_dir=str(tmp_path))
    unvalued = [{"segment_name": "A", "segment_equity_value_usd": 0.0},
                {"segment_name": "B", "segment_equity_value_usd": None}]
    assert plotter.plot_sotp_segment_breakdown("TEST", segments=unvalued) == ""

    with matplotlib.rc_context({"svg.fonttype": "none"}):
        path = plotter.plot_sotp_segment_breakdown(
            "TEST", segments=unvalued + [{"segment_name": "C", "segment_equity_value_usd": 2.5e9}])
    svg = _svg_text(path)
    assert "2.5B" in svg and ">C<" in svg
    assert ">A<" not in svg and ">B<" not in svg


def test_insider_chart_reads_the_real_transactions(tmp_path):
    plotter = ChartPlotterService(output_dir=str(tmp_path))
    txs = [
        {"filing_date": "2020-05-04", "transaction_type": "BUY", "total_value_usd": 150_000.0},
        {"filing_date": "2020-11-20", "transaction_type": "SELL", "total_value_usd": 90_000.0},
        {"filing_date": "2020-11-21", "transaction_type": "SELL", "total_value_usd": 0.0},  # no price
        {"filing_date": "2021-03-01", "transaction_type": "BUY", "total_value_usd": 1e6},  # after as-of
    ]
    with matplotlib.rc_context({"svg.fonttype": "none"}):
        path = plotter.plot_insider_transactions("TEST", insider_data=txs, as_of_date="2021-02-11")
    svg = _svg_text(path)
    assert "2020-Q2" in svg and "2020-Q4" in svg
    assert "2021-Q1" not in svg and "2020-Q3" not in svg
    assert "1 unpriced transactions not shown" in svg

    assert plotter.plot_insider_transactions("TEST", insider_data=txs[3:], as_of_date="2021-02-11") == ""
    assert not os.path.exists(path)


def test_no_as_of_date_substitutes_no_date(tmp_path):
    """A live run gives no as-of date. No date (such as today's) is put in its
    place: every well-formed supplied observation is plotted."""
    plotter = ChartPlotterService(output_dir=str(tmp_path))
    assert _point_in_time({"2099": 1.0, "2099-12-31": 2.0, "junk": 3.0}, None) == {
        "2099": 1.0, "2099-12-31": 2.0}
    with matplotlib.rc_context({"svg.fonttype": "none"}):
        path = plotter.plot_insider_transactions(
            "TEST", insider_data=[{"filing_date": "2099-01-05", "transaction_type": "SELL",
                                   "total_value_usd": 5_000.0}])
    assert "2099-Q1" in _svg_text(path)
    assert plotter.plot_roic_wacc_spread_history("TEST") == ""
    assert "no as-of date" in plotter.skipped_charts["TEST_roic_wacc_spread"]
