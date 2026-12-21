"""HOMM_SCENARIO_RANGE (src/router/carry_forward.py, src/router/llm_router.py,
2026-10-18): the points are shown every scenario Factor 15 ran with its DCF tool,
each recomputed by the engine, beside the central one. Off by default until
measured (Rule 5)."""

from types import SimpleNamespace

from src.router import carry_forward as cf
from src.router import step_tools
from src.router.llm_router import LLMRouter

BASE = {"label": "c", "value_per_share": 4.74, "price": 9.25, "currency": "USD", "upside_pct": -48.8,
        "set_in_call": "margin 12%", "measured_basis": "DCF 3.77"}


def test_without_scenarios_the_line_is_as_before():
    line = cf.valuation_line(dict(BASE))
    assert "Every scenario" not in line and "central scenario \"c\"" in line


def test_with_scenarios_the_points_see_the_range():
    v = dict(BASE, scenarios=[{"label": "no restart", "value_per_share": 2.60, "upside_pct": -71.9},
                              {"label": "c", "value_per_share": 4.74, "upside_pct": -48.8}])
    line = cf.valuation_line(v)
    assert "\"no restart\" USD 2.60 (-71.9%)" in line and "a range of USD 2.60 to USD 4.74" in line


def test_every_scenario_is_the_engines_recomputation_of_each_labels_last_run(monkeypatch):
    def fake(base, args):
        value = {"low": 2.0, "high": 6.0}[args["label"]] + args.get("bump", 0.0)
        return SimpleNamespace(implied_fair_value_per_share=value, upside_downside_pct=value - 9.0), [], {}, args["label"]
    monkeypatch.setattr(step_tools, "dcf_scenario", fake)
    calls = [{"tool": step_tools.DCF_TOOL["name"], "arguments": {"label": "high"}},
             {"tool": step_tools.DCF_TOOL["name"], "arguments": {"label": "low"}},
             {"tool": step_tools.DCF_TOOL["name"], "arguments": {"label": "high", "bump": 1.0}},   # re-run
             {"tool": step_tools.DCF_TOOL["name"], "arguments": {"label": "broken"}, "error": "bad"},
             {"tool": "fred_series", "arguments": {"series_id": "X"}}]
    out = LLMRouter._every_scenario({}, {"_tool_calls": calls})
    assert [(s["label"], s["value_per_share"]) for s in out] == [("low", 2.0), ("high", 7.0)]


def test_the_switch_is_off_by_default(monkeypatch):
    monkeypatch.delenv(cf.SCENARIO_RANGE_ENV, raising=False)
    assert not cf.scenario_range_enabled()
    monkeypatch.setenv(cf.SCENARIO_RANGE_ENV, "1")
    assert cf.scenario_range_enabled()
