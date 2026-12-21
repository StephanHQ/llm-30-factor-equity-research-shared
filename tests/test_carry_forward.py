"""What earlier steps concluded, carried to the steps after them
(src/router/carry_forward.py, HOMM_CARRY_FORWARD, 2026-10-17): the bottom lines
in the prompt, the earlier-step tool, and Factor 15's central scenario as the
target the later steps verify."""
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.router import carry_forward as cf
from src.router import step_tools as st

T, D = "XYZ", "2020-06-30"


def _finding(problem):
    return SimpleNamespace(where="P1", question="FIGURES", problem=problem, answer_says="said 5%",
                           inputs_say="the input says 4%", step_response="corrected to 4%")


def _step(sid, summary, check="PASSED"):
    return SimpleNamespace(
        factor_id=sid, factor_name=f"name of {sid}", evaluability="EVALUATED",
        conclusion=SimpleNamespace(
            summary=summary, evaluability="EVALUATED", evaluability_reason="",
            data_wanted=[SimpleNamespace(status="UNAVAILABLE", data="a peer table", question="Q1")],
            check=SimpleNamespace(status=check, reason="", first_findings=[_finding("a figure off")],
                                  findings=[])),
        structured_premises=[SimpleNamespace(premise_id="P1", empirical_fact=f"fact of {sid}",
                                             economic_mechanism="mechanism", decision_implication="implication",
                                             source_quote="a quoted line", source_section="Item 7",
                                             source_document="")],
        calculated_metrics=[SimpleNamespace(calculation_id="C1", applied_formula_text="4 / 2",
                                            calculated_output=2.0)])


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(cf.ENV, "1")
    cf.begin(T, D)
    yield
    cf.begin(T, D)


def _run_through(last_sid):
    for sid in cf.METHOD_ORDER:
        if sid == last_sid:
            break
        cf.note_inputs(T, D, sid, f"MEASURED INPUTS OF {sid}")
        cf.record(T, D, _step(sid, f"bottom line of {sid}"))


def test_on_by_default(monkeypatch):
    monkeypatch.delenv(cf.ENV, raising=False)
    assert cf.enabled()
    for off in ("0", "false", "off", "no"):
        monkeypatch.setenv(cf.ENV, off)
        assert not cf.enabled(), off


def test_off_nothing_is_kept_and_nothing_reaches_a_prompt(monkeypatch):
    monkeypatch.setenv(cf.ENV, "0")
    assert not cf.enabled()
    cf.begin(T, D)
    _run_through("Point 30")
    assert cf.block("Factor 11", T, D) == "" and cf.block("Point 21", T, D) == ""
    assert cf.tool_records("Point 21", T, D) == {}
    thesis = SimpleNamespace(target_price=10.0)
    assert cf.thesis_with_valuation(thesis, T, D) is thesis


def test_the_company_steps_see_the_top_down_bottom_lines_and_nothing_later(on):
    _run_through("Factor 13")
    text = cf.block("Factor 13", T, D)
    assert all(f"bottom line of Factor {i}\n" in text + "\n" for i in range(1, 11))
    assert "Factor 11" not in text and "Factor 12" not in text, "earlier company steps come through the tool"
    assert "S4.1.7" in text and "earlier_step" in text
    assert cf.block("Factor 5", T, D) == "", "a top-down step is shown nothing"


def test_the_points_see_the_thesis_as_the_factors_left_it_and_point_27_every_answer(on):
    _run_through("Point 27")
    p23 = cf.block("Point 23", T, D)
    assert "bottom line of Factor 20" in p23 and "bottom line of Point 21" not in p23
    p27 = cf.block("Point 27", T, D)
    assert "bottom line of Point 26" in p27 and "bottom line of Factor 1\n" in p27 + "\n"
    assert "S4.3.7" in p27 and "[EVALUATED; independent check: PASSED]" in p27


def test_the_tool_reads_any_earlier_step_in_full_and_no_later_one(on):
    _run_through("Point 22")
    section = "ABC 10-K filed 2020-02-01, Item 7\n" + "the whole section " * 500
    cf.note_tool_calls(T, D, "Factor 15", [
        {"tool": "dcf_valuation", "arguments": {"label": "base"}, "result": "DCF SCENARIO \"base\" ..."},
        {"tool": "earlier_step", "arguments": {"step": "Factor 14"}, "result": "FACTOR 14 IN FULL " * 1000},
        {"tool": "annual_report_section", "arguments": {"company": "ABC", "section": "mdna"}, "result": section}])
    records = cf.tool_records("Point 22", T, D)
    assert list(records)[-1] == "Point 21" and "Point 22" not in records and "Factor 1" in records
    f15 = records["Factor 15"]["text"]
    for part in ("Conclusion: bottom line of Factor 15", "P1. Fact: fact of Factor 15", "\"a quoted line\"",
                 "C1: 4 / 2 = 2.0", "MEASURED INPUTS OF Factor 15", "[UNAVAILABLE] a peer table",
                 "First check found [P1, FIGURES]: a figure off", "the step: corrected to 4%",
                 "Its tool call dcf_valuation(label=base)", "DCF SCENARIO \"base\"",
                 "It read Factor 14 with earlier_step; read that step the same way.",
                 f"document 1: ABC 10-K filed 2020-02-01, Item 7 [{len(section):,} characters"):
        assert part in f15, part
    # What it read of another step is named, not repeated -- texts do not snowball.
    assert "FACTOR 14 IN FULL" not in f15 and "the whole section" not in f15
    assert records["Factor 15"]["documents"] == [section]
    assert cf.tool_records("Factor 4", T, D) == {}, "the top-down steps have nothing before them to read"


def test_a_step_is_named_as_the_model_would_name_it():
    assert cf.normalize_step("Factor 15") == "Factor 15" and cf.normalize_step("f15") == "Factor 15"
    assert cf.normalize_step(" point 27 ") == "Point 27" and cf.normalize_step("P21") == "Point 21"
    assert cf.normalize_step("Factor 31") is None and cf.normalize_step("Step 1") is None


def test_the_earlier_step_tool_answers_from_what_was_bound(monkeypatch, tmp_path):
    monkeypatch.setenv("AI_STOCK_ANALYST_CLI_CWD", str(tmp_path))
    monkeypatch.delenv(st.ENV, raising=False)
    records = {"Factor 15": {"text": "Factor 15 -- NPV\nConclusion: no margin of safety",
                             "documents": ["RIO 20-F, Item 5, whole"]}}
    st.bind_earlier("Point 21", D, T, records)
    try:
        config, _, allowed = st.session(D, "Point 21", T)
        assert allowed == ["mcp__engine__earlier_step"], "without HOMM_STEP_TOOLS no fetch tool comes with it"
        args = json.loads(Path(config).read_text())["mcpServers"]["engine"]["args"]
        assert "--no-fetch" in args
        earlier_path = args[args.index("--earlier") + 1]
        assert json.loads(Path(earlier_path).read_text()) == records
    finally:
        st.bind_earlier("Point 21", D, T, None)
    assert not st.earlier_bound("Point 21", D, T)
    text, failed, _ = st.call_tool(D, "earlier_step", {"step": "factor 15"}, earlier=records)
    assert not failed and text.endswith("no margin of safety")
    text, _, _ = st.call_tool(D, "earlier_step", {"step": "Point 25"}, earlier=records)
    assert "no step 'Point 25' before this one" in text and "Factor 15" in text
    text, _, _ = st.call_tool(D, "earlier_step", {"step": "Factor 15", "document": 1}, earlier=records)
    assert text.endswith("RIO 20-F, Item 5, whole") and text.startswith("Factor 15, document 1, as that step fetched it")
    text, _, _ = st.call_tool(D, "earlier_step", {"step": "Factor 15", "document": 2}, earlier=records)
    assert "fetched 1 document(s); there is no document 2" in text
    requests = [{"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                 "params": {"name": "earlier_step", "arguments": {"step": "Factor 15"}}}]
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(json.dumps(r) + "\n" for r in requests)))
    monkeypatch.setattr(sys, "stdout", out)
    st.serve(D, str(tmp_path / "calls.jsonl"), None, fetch=False, earlier_path=earlier_path)
    replies = {r["id"]: r for r in (json.loads(x) for x in out.getvalue().splitlines())}
    assert [t["name"] for t in replies[1]["result"]["tools"]] == ["earlier_step"]
    assert replies[2]["result"]["content"][0]["text"].endswith("no margin of safety")
    assert st.read_calls(str(tmp_path / "calls.jsonl"))[0]["tool"] == "earlier_step"


def test_with_the_fetch_tools_on_the_session_is_what_it_was(monkeypatch, tmp_path):
    monkeypatch.setenv("AI_STOCK_ANALYST_CLI_CWD", str(tmp_path))
    monkeypatch.setenv(st.ENV, "Factor 6")
    config, _, allowed = st.session(D, "Factor 6", T)
    assert allowed == [f"mcp__engine__{n}" for n in st.TOOL_NAMES]
    args = json.loads(Path(config).read_text())["mcpServers"]["engine"]["args"]
    assert "--no-fetch" not in args and "--earlier" not in args


_BASE = {"price": 50.0, "shares": 100e6, "currency": "USD", "valuation_date": D, "forecast_years": 5,
         "inputs": dict(base_revenue=2000e6, base_ebit_margin_pct=12.0, base_gross_margin_pct=40.0,
                        initial_revenue_growth_pct=5.0, initial_growth_basis="compound revenue growth over 3 years",
                        terminal_revenue_growth_pct=2.0, wacc_pct=8.0, terminal_growth_pct=2.0,
                        effective_tax_rate_pct=25.0, tax_basis=None, capex_to_revenue_pct=4.0, da_to_revenue_pct=3.0,
                        nwc_change_to_revenue_pct=10.0, terminal_capex_floor_pct=3.0,
                        terminal_capex_floor_basis="its D&A in full", total_debt=500e6,
                        cash_and_equivalents=200e6, bridge_basis="debt USD 500m less cash USD 200m")}


def test_factor15s_central_scenario_is_recomputed_by_the_engine_and_becomes_the_target(on):
    from src.router.llm_router import LLMRouter
    from src.schemas.archetype import CompanyArchetypeProfile
    args = {"label": "A: margin 10%", "operating_margin_pct": 10.0}
    expected, _, _, _ = st.dcf_scenario(_BASE, args)
    router = LLMRouter()
    st.bind_valuation("Factor 15", D, T, _BASE)
    try:
        router._record_central_scenario("Factor 15", T, D, {
            "central_scenario": "a: margin 10%",
            "_tool_calls": [{"tool": "dcf_valuation", "arguments": {"label": "B"}, "error": False},
                            {"tool": "dcf_valuation", "arguments": args, "error": False}]})
    finally:
        st.bind_valuation("Factor 15", D, T, None)
    v = cf.valuation(T, D)
    assert v is not None and v["value_per_share"] == expected.implied_fair_value_per_share
    assert v["set_in_call"] == "operating_margin_pct 10" and v["schedule"]["base_ebit_margin_pct"] == 10.0
    thesis = CompanyArchetypeProfile(ticker=T, archetype="AVERAGE_GROWERS", is_long_candidate=True,
                                     target_price=80.0,
                                     stop_loss_price=45.0, crv_ratio=6.0, target_price_source="DCF",
                                     target_price_basis="10-Year DCF Model: measured")
    after = cf.thesis_with_valuation(thesis, T, D)
    assert after.target_price == expected.implied_fair_value_per_share and after.stop_loss_price == 45.0
    assert after.target_price_source == cf.VALUATION_SOURCE
    assert after.crv_ratio == round((after.target_price - 50.0) / (50.0 - 45.0), 2)
    assert "a scenario on stated assumptions" in after.target_price_basis
    assert "The measured DCF beside it: 10-Year DCF Model: measured" in after.target_price_basis
    assert thesis.target_price == 80.0, "Step 1's thesis itself is left as it was"


def test_a_label_the_step_never_ran_leaves_the_measured_target(on):
    from src.router.llm_router import LLMRouter
    st.bind_valuation("Factor 15", D, T, _BASE)
    try:
        LLMRouter()._record_central_scenario("Factor 15", T, D, {
            "central_scenario": "C", "_tool_calls": [{"tool": "dcf_valuation", "arguments": {"label": "A"}}]})
    finally:
        st.bind_valuation("Factor 15", D, T, None)
    assert cf.valuation(T, D) is None


def test_the_notes_name_no_company_and_no_case():
    text = (st.EARLIER_NOTE + st.CENTRAL_NOTE + st.EARLIER_TOOL["description"]
            + "".join(cf._BLOCK_HEAD.values()) + cf._TOOL_HINT).lower()
    for name in ("lockheed", "cameco", "oatly", "stroeer", "alphatec", "lmt", "ccj", "uranium", "defen", "m8g"):
        assert name not in text


def _dossier(archetype=None):
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
    market = TickerMarketData(ticker=T, company_name="XYZ Corp", current_price=10.0)
    return CompanyContextDossier(ticker=T, company_name="XYZ Corp", sector="Technology", industry="Software",
                                 analysis_date=D, market=market, macro=MacroEconomicData(),
                                 financials=FinancialStatementData(), archetype=archetype)


class _CapturingRouter:
    """Takes the dossier text a step would send, then declines to answer."""
    def __init__(self):
        self.sent = None

    def is_llm_available(self):
        return True

    def evaluate_factor_unconstrained(self, **kw):
        self.sent = kw["dossier_text"]
        return None


def _sent(step_id, dossier):
    from src.workflows._step_kit import synthesize_step
    from src.workflows.errors import QualitativeLayerFailed
    router = _CapturingRouter()
    with pytest.raises(QualitativeLayerFailed):
        synthesize_step(step_id, "a step", "context", ["P1", "P2", "P3"], ["S1"] * 3, ["FACT: 1"],
                        router=router, dossier=dossier)  # type: ignore[arg-type]
    return router.sent


def test_off_a_steps_dossier_text_is_byte_for_byte_what_it_was(monkeypatch):
    from src.workflows._step_kit import THESIS_STEPS, VALUATION_STEPS
    monkeypatch.setenv(cf.ENV, "0")
    cf.begin(T, D)
    _run_through("Point 30")
    dossier = _dossier()
    for sid in ("Factor 11", "Factor 17", "Point 21", "Point 27"):
        assert _sent(sid, dossier) == dossier.format_dossier_text(
            valuation=sid in VALUATION_STEPS, thesis=sid in THESIS_STEPS), sid


def test_on_the_block_follows_the_dossier_text(on):
    _run_through("Factor 11")
    dossier = _dossier()
    sent = _sent("Factor 11", dossier)
    assert sent.startswith(dossier.format_dossier_text(valuation=False, thesis=False))
    assert sent.endswith(cf.block("Factor 11", T, D)) and "bottom line of Factor 10" in sent


def test_the_dossier_says_where_a_scenario_target_comes_from():
    from src.schemas.archetype import CompanyArchetypeProfile
    step1 = CompanyArchetypeProfile(ticker=T, archetype="AVERAGE_GROWERS", is_long_candidate=True,
                                    target_price=15.0,
                                    stop_loss_price=9.0, crv_ratio=5.0, target_price_source="DCF",
                                    target_price_basis="10-Year DCF Model: measured")
    assert "Target basis:" not in _dossier(step1).format_dossier_text()
    scenario = step1.model_copy(update={"target_price": 12.0, "target_price_source": cf.VALUATION_SOURCE,
                                        "target_price_basis": "Factor 15's central scenario \"A\": ..."})
    text = _dossier(scenario).format_dossier_text()
    assert "Target Source: FACTOR15_SCENARIO" in text and "Target basis: Factor 15's central scenario" in text
