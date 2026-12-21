"""The step's own tools (src/router/step_tools.py, 2026-10-15): evidence a step
asks for, fetched only as of the analysis date, behind HOMM_STEP_TOOLS."""
import io
from pathlib import Path
import json
import sys

import pytest

from src.router import step_tools as st


def test_factor_15_has_its_tools_by_default_and_0_turns_every_tool_off(monkeypatch):
    monkeypatch.delenv(st.ENV, raising=False)
    assert st.enabled_for("Factor 15") and not st.enabled_for("Factor 6")
    for off in ("0", "none", "off", ""):
        monkeypatch.setenv(st.ENV, off)
        assert not st.enabled_for("Factor 15"), repr(off)


def test_the_switch_names_steps_or_all(monkeypatch):
    monkeypatch.setenv(st.ENV, "0")
    assert not st.enabled_for("Factor 6")
    monkeypatch.setenv(st.ENV, "Factor 6, factor 13")
    assert st.enabled_for("Factor 6") and st.enabled_for("Factor 13") and not st.enabled_for("Factor 1")
    monkeypatch.setenv(st.ENV, "all")
    assert st.enabled_for("Point 27")


def test_no_tool_takes_a_date():
    """The date is the server's, set when the engine starts it; a model cannot ask past it."""
    for tool in st.TOOLS:
        props = tool["inputSchema"]["properties"]
        assert not any("date" in name or name in ("as_of", "year", "since", "until") for name in props), tool["name"]


def test_the_server_answers_mcp_and_logs_every_call_whole(monkeypatch, tmp_path):
    log = tmp_path / "calls.jsonl"
    monkeypatch.setitem(st._IMPL, "fred_series", lambda as_of, a: f"FRED {a['series_id']} as of {as_of}: 1.0")
    requests = [
        {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "fred_series", "arguments": {"series_id": "FDEFX"}}},
        {"jsonrpc": "2.0", "id": 3, "method": "resources/list"},
    ]
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(json.dumps(r) + "\n" for r in requests)))
    monkeypatch.setattr(sys, "stdout", out)
    st.serve("2021-02-11", str(log))
    replies = {r["id"]: r for r in (json.loads(x) for x in out.getvalue().splitlines())}
    assert set(replies) == {0, 1, 2, 3}, "a notification is never answered"
    assert replies[0]["result"]["protocolVersion"] == "2025-06-18"
    assert [t["name"] for t in replies[1]["result"]["tools"]] == st.TOOL_NAMES
    assert replies[2]["result"]["content"][0]["text"] == "FRED FDEFX as of 2021-02-11: 1.0"
    assert replies[3]["error"]["code"] == -32601
    calls = st.read_calls(str(log))
    assert calls[0]["tool"] == "fred_series" and calls[0]["result"] == "FRED FDEFX as of 2021-02-11: 1.0"
    assert "FETCHED BY THE STEP'S OWN TOOLS" in st.fetched_text(calls)


def test_a_fetch_repeated_within_a_step_is_answered_from_the_first(monkeypatch, tmp_path):
    asked = []
    monkeypatch.setitem(st._IMPL, "fred_series", lambda as_of, a: asked.append(a) or f"FRED {a['series_id']}: 1.0")
    call = {"name": "fred_series", "arguments": {"series_id": "M2SL"}}
    requests = [{"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": call} for i in (1, 2)]
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(json.dumps(r) + "\n" for r in requests)))
    monkeypatch.setattr(sys, "stdout", out)
    st.serve("2021-02-11", str(tmp_path / "calls.jsonl"))
    replies = [json.loads(x) for x in out.getvalue().splitlines()]
    assert replies[0]["result"]["content"][0]["text"] == "FRED M2SL: 1.0"
    assert replies[1]["result"]["content"][0]["text"].startswith("Already fetched earlier in this step: fred_series")
    assert len(asked) == 1
    assert [c["repeat"] for c in st.read_calls(str(tmp_path / "calls.jsonl"))] == [False, True]


def test_the_tool_says_whether_no_report_was_filed_or_a_section_was_not_found(monkeypatch):
    from src.dal import sec_text_fetcher as stf
    args = {"company": "XYZ", "section": "business"}
    monkeypatch.setattr(stf.SECTextFetcher, "latest_filing", lambda self, t, d=None: None)
    text, failed, meta = st.call_tool("2021-02-11", "annual_report_section", args)
    assert "no annual report or prospectus filed on or before 2021-02-11" in text and meta is None
    filing = {"form": "10-K", "filed": "2021-01-28", "accession": "a", "text": "The whole filing. " * 40, "url": "u"}
    monkeypatch.setattr(stf.SECTextFetcher, "latest_filing", lambda self, t, d=None: filing)
    monkeypatch.setattr(stf.SECTextFetcher, "fetch_structured_filing_sections",
                        lambda self, t, as_of_year=None, as_of_date=None: stf.SECFilingSections(ticker=t))
    text, failed, meta = st.call_tool("2021-02-11", "annual_report_section", {**args, "section": "risk_factors"})
    assert text == ("XYZ (XYZ) 10-K filed 2021-01-28 was read, but its Item 1A: Risk Factors could not be "
                    "located in the text (section full returns the whole filing)") and meta is None
    text, failed, meta = st.call_tool("2021-02-11", "annual_report_section", {**args, "section": "full"})
    assert meta is not None and meta["section"] == "Filing text" and meta["text"] == filing["text"]
    assert meta["source_type"] == "SEC_10K" and meta["document"] == "XYZ (XYZ) 10-K filed 2021-01-28"


def test_a_failed_tool_is_an_answer_not_a_guess(monkeypatch):
    def boom(as_of, a):
        raise RuntimeError("provider down")
    monkeypatch.setitem(st._IMPL, "fund_flow", boom)
    text, failed, meta = st.call_tool("2021-02-11", "fund_flow", {"fund": "ITA"})
    assert failed and "provider down" in text and meta is None
    text, failed, _ = st.call_tool("2021-02-11", "no_such_tool", {})
    assert failed and "unknown tool" in text


def test_a_fetched_filing_section_is_a_document_a_quote_can_come_from():
    meta = {"text": "Boeing, General Dynamics and Lockheed Martin are some of our primary competitors.",
            "document": "NORTHROP GRUMMAN CORP (NOC) 10-K filed 2021-01-28", "section": "Item 1: Business",
            "source_type": "SEC_10K", "source_url": None}
    calls = [{"tool": "annual_report_section", "result": "...", "document": meta},
             {"tool": "annual_report_section", "result": "...", "document": meta},       # fetched twice
             {"tool": "fred_series", "result": "FRED FDEFX ...", "document": None}]
    docs = st.documents(calls)
    assert len(docs) == 1, "one document, however often it was fetched; a series is not a document"
    assert docs[0].document == "NORTHROP GRUMMAN CORP (NOC) 10-K filed 2021-01-28"
    assert docs[0].section == "Fetched by the step: Item 1: Business"
    from src.router.llm_router import _grounded_quote
    quote, doc = _grounded_quote("General Dynamics and Lockheed Martin are some of our primary competitors",
                                 "", docs)
    assert quote and doc is docs[0]


def test_the_note_names_no_company_and_no_case():
    lowered = st.TOOLS_NOTE.lower()
    for name in ("lockheed", "cameco", "oatly", "stroeer", "alphatec", "lmt", "ccj", "uranium", "defen"):
        assert name not in lowered


# ---------------------------------------------------------------------------
# The DCF tool (2026-10-17): the engine's schedule on the step's own assumptions
# ---------------------------------------------------------------------------
_BASE = {"price": 50.0, "shares": 100e6, "currency": "USD", "valuation_date": "2020-06-30", "forecast_years": 5,
         "inputs": dict(base_revenue=2000e6, base_ebit_margin_pct=12.0, base_gross_margin_pct=40.0,
                        initial_revenue_growth_pct=5.0, initial_growth_basis="compound revenue growth over 3 years",
                        terminal_revenue_growth_pct=2.0, wacc_pct=8.0, terminal_growth_pct=2.0,
                        effective_tax_rate_pct=25.0, tax_basis=None, capex_to_revenue_pct=4.0, da_to_revenue_pct=3.0,
                        nwc_change_to_revenue_pct=10.0, terminal_capex_floor_pct=3.0,
                        terminal_capex_floor_basis="its D&A in full", total_debt=500e6,
                        cash_and_equivalents=200e6, bridge_basis="debt USD 500m less cash USD 200m")}


def test_the_dcf_tool_is_the_engines_schedule_and_names_what_the_call_set():
    from src.analytics.dcf_engine import DCFEngine
    measured = DCFEngine.build_10y_schedule("THE COMPANY", current_price=50.0, shares_outstanding=100e6,
                                            valuation_date="2020-06-30", currency="USD", forecast_years=5,
                                            **_BASE["inputs"])
    assert measured is not None and measured.implied_fair_value_per_share is not None
    as_is = st._dcf_valuation(_BASE, {"label": "as measured"})
    assert f"Value per share USD {measured.implied_fair_value_per_share:.2f} against the price USD 50.00" in as_is
    assert "a scenario, not a measurement" in as_is and "Set in this call: nothing" in as_is
    guided = st._dcf_valuation(_BASE, {"label": "guidance", "revenue_growth_pct_by_year": [4, 4, 3, 3, 2],
                                       "operating_margin_pct": 10.0, "wacc_pct": 9.0,
                                       "net_debt_adjustment": 150.0, "net_debt_adjustment_reason": "unfunded pension"})
    assert "revenue_growth_pct_by_year 4, 4, 3, 3, 2" in guided and "operating_margin_pct 10" in guided
    assert "net debt + 150m (unfunded pension)" in guided
    assert "revenue growth by year 4.0%, 4.0%, 3.0%, 3.0%, 2.0%" in guided
    assert "DCF Model for THE COMPANY" in guided, "the tool never prints the company's name or ticker"


def test_the_dcf_tool_refuses_what_is_not_a_usable_assumption():
    for bad in ({"label": "x", "wacc_pct": 1.5},                                  # not above terminal growth
                {"label": "x", "revenue_growth_pct_by_year": [4, 4]},             # not one per year
                {"label": "x", "tax_rate_pct": 140},                              # not a rate
                {"label": "x", "net_debt_adjustment": 100.0}):                    # no reason given
        with pytest.raises(ValueError):
            st._dcf_valuation(_BASE, bad)
    text, failed, _ = st.call_tool("2020-06-30", "dcf_valuation", {"label": "x", "tax_rate_pct": 140}, _BASE)
    assert failed and "outside" in text


def test_the_dcf_tool_is_offered_only_to_a_step_that_bound_its_company(monkeypatch, tmp_path):
    monkeypatch.setenv("AI_STOCK_ANALYST_CLI_CWD", str(tmp_path))
    config, _, allowed = st.session("2020-06-30", "Factor 15", "XYZ")
    assert "mcp__engine__dcf_valuation" not in allowed and "--valuation" not in Path(config).read_text()
    st.bind_valuation("Factor 15", "2020-06-30", "XYZ", _BASE)
    try:
        assert st.valuation_bound("Factor 15", "2020-06-30", "xyz") and not st.valuation_bound("Factor 17", "2020-06-30", "XYZ")
        config, log, allowed = st.session("2020-06-30", "Factor 15", "XYZ")
        assert "mcp__engine__dcf_valuation" in allowed
        args = json.loads(Path(config).read_text())["mcpServers"]["engine"]["args"]
        valuation = args[args.index("--valuation") + 1]
        assert json.loads(Path(valuation).read_text()) == _BASE
    finally:
        st.bind_valuation("Factor 15", "2020-06-30", "XYZ", None)
    assert not st.valuation_bound("Factor 15", "2020-06-30", "XYZ")
    # The server lists it, and answers it, only with a valuation.
    requests = [{"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                 "params": {"name": "dcf_valuation", "arguments": {"label": "as measured"}}}]
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(json.dumps(r) + "\n" for r in requests)))
    monkeypatch.setattr(sys, "stdout", out)
    st.serve("2020-06-30", str(tmp_path / "calls.jsonl"), valuation)
    replies = {r["id"]: r for r in (json.loads(x) for x in out.getvalue().splitlines())}
    assert [t["name"] for t in replies[1]["result"]["tools"]] == st.TOOL_NAMES + ["dcf_valuation"]
    assert replies[2]["result"]["content"][0]["text"].startswith('DCF SCENARIO "as measured"')


def test_the_dcf_note_names_no_company_and_no_case():
    lowered = st.VALUATION_NOTE.lower() + st.DCF_TOOL["description"].lower()
    for name in ("lockheed", "cameco", "oatly", "stroeer", "alphatec", "lmt", "ccj", "uranium", "defen"):
        assert name not in lowered


def test_factor15_binds_its_company_for_the_tool_only_while_its_own_call_runs(monkeypatch):
    """Bound with the switch on, withdrawn after; the step never names the company to the tool."""
    from src.analytics import target_price as tp
    from src.workflows.micro import step_15_dcf_npv as s15
    from src.workflows.micro import evaluate_factor_15_dcf_npv
    from tests.measuring_router import MeasuringRouter, _StubDossier
    from src.dal.models import FinancialStatementData, TickerMarketData
    seen = []
    monkeypatch.setattr(s15, "dcf_tool_base", lambda t, d, m, f: _BASE)
    real = s15.synthesize_step

    def spy(*a, **k):
        seen.append(st.valuation_bound("Factor 15", "2021-02-11", "XYZ"))
        return real(*a, **k)
    monkeypatch.setattr(s15, "synthesize_step", spy)
    dossier = _StubDossier()
    monkeypatch.setattr(dossier, "analysis_date", "2021-02-11", raising=False)
    monkeypatch.setattr(dossier, "ticker", "XYZ", raising=False)
    market = TickerMarketData(ticker="XYZ", company_name="XYZ Corp")
    monkeypatch.setenv(st.ENV, "Factor 15")
    evaluate_factor_15_dcf_npv(FinancialStatementData(), market, router=MeasuringRouter(), dossier=dossier)
    monkeypatch.setenv(st.ENV, "0")
    evaluate_factor_15_dcf_npv(FinancialStatementData(), market, router=MeasuringRouter(), dossier=dossier)
    monkeypatch.delenv(st.ENV)
    evaluate_factor_15_dcf_npv(FinancialStatementData(), market, router=MeasuringRouter(), dossier=dossier)
    assert seen == [True, False, True], "named, turned off, and unset (Factor 15 by default)"
    assert not st.valuation_bound("Factor 15", "2021-02-11", "XYZ")


@pytest.mark.live
def test_on_lockheeds_date_the_tools_see_only_what_was_published():
    text, failed, _ = st.call_tool("2021-02-11", "fred_series", {"series_id": "FDEFX"})
    assert not failed and "as published on the date (ALFRED)" in text
    assert text.rstrip().split("; ")[-1].startswith("2020-10-01"), "Q4 2020's advance estimate, of 2021-01-28"
    text, failed, _ = st.call_tool("2021-02-11", "world_bank", {"indicator": "MS.MIL.XPND.GD.ZS", "country": "WLD"})
    assert not failed and "2019:" in text and "2020:" not in text, "2020 was published in 2021, after July"
    text, failed, meta = st.call_tool("2021-02-11", "annual_report_section", {"company": "NOC", "section": "business"})
    assert not failed and meta is not None and meta["document"].endswith("10-K filed 2021-01-28")
    text, failed, _ = st.call_tool("2019-12-01", "company_financials", {"company": "CCJ"})
    assert not failed and "FY to 2018-12-31" in text and "FY to 2019" not in text and "CAD" in text
