"""Rule 6 (2026-10-25): a factor gets the evidence its question needs. The
tools a step can call -- FRED's catalogue as of the date, any series as
published, any security's prices to the date -- and the default inputs added
for Factor 1 (corporate profit margins, the central bank's own projections) and
Factor 5 (the Buffett-Ratio from the Fed's equities over GDP).

Offline: the tool list, the server's tool listing over MCP, the formatting, the
US-only rule. Live (`live`): what each reader returns at the case dates."""
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.dal import macro_regime as mr
from src.router import step_tools

ROOT = Path(__file__).resolve().parents[1]


def test_every_tool_offered_has_an_implementation_and_the_note_names_it():
    names = [t["name"] for t in step_tools.TOOLS]
    assert {"fred_search", "market_prices"} <= set(names)
    assert set(names) == set(step_tools._IMPL), "a tool offered without an implementation, or the reverse"
    for name in names:
        assert name in step_tools.TOOLS_NOTE
    for tool in step_tools.TOOLS:
        assert tool["inputSchema"]["required"], tool["name"]
        assert "analysis date" in tool["description"], f"{tool['name']} must say it answers as of the date"


def test_the_server_lists_every_tool_over_mcp():
    """The server as the CLI starts it: initialize and tools/list need no network."""
    proc = subprocess.Popen([sys.executable, "-m", "src.router.step_tools", "--as-of", "2019-05-28",
                             "--log", "/dev/null"], cwd=ROOT, text=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None and proc.stdout is not None
    try:
        for msg_id, method in ((1, "initialize"), (2, "tools/list")):
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": {}}) + "\n")
            proc.stdin.flush()
            reply = json.loads(proc.stdout.readline())
            assert reply["id"] == msg_id and "result" in reply
        listed = {t["name"] for t in reply["result"]["tools"]}
        assert listed == set(step_tools.TOOL_NAMES)
    finally:
        proc.stdin.close()
        proc.wait(timeout=30)


def test_prices_are_written_readably_at_any_size():
    assert step_tools._px(12027.4) == "12,027"
    assert step_tools._px(98.191) == "98.19"
    assert step_tools._px(0.012345) == "0.01235"


def test_a_quarter_is_named_by_its_months():
    assert mr._quarter_label("2020-07-01") == "2020-Q3"
    assert mr._quarter_label("2021-01-01") == "2021-Q1"


@pytest.mark.parametrize("fact", [mr.corporate_profit_share_fact, mr.central_bank_projections_fact])
def test_factor_1s_us_facts_are_unavailable_for_another_economy_not_the_us_figure(fact):
    assert fact("2019-05-28", "DE") == (None, "UNAVAILABLE_NON_US_ECONOMY")
    assert fact("2019-05-28", None) == (None, "UNAVAILABLE_NON_US_ECONOMY")


def test_the_factors_run_by_default_and_the_points_on_demand():
    """User decision 2026-11-01: a run is Factors 1-20; Points 21-30 only when
    asked for (--points, include_points), and the report says which ran."""
    from src.pipeline import Homm30FactorPipeline
    from src.schemas import report as rp
    params = inspect.signature(Homm30FactorPipeline.analyze_ticker).parameters
    assert params["include_points"].default is False and "factors_only" not in params
    # Bundles written before the field existed ran all thirty steps.
    assert rp.Homm30FactorReport.model_fields["steps_run"].default == "Factors 1-20 and Points 21-30"
    assert "were not run" in rp.STEPS_RUN_FACTORS and "--points" in rp.STEPS_RUN_FACTORS
    out = subprocess.run([sys.executable, "main.py", "--help"], cwd=ROOT, capture_output=True, text=True).stdout
    assert "--points" in out and "--factors-only" not in out
    # The flag that asked for the factors alone until then still parses, never with --points.
    both = subprocess.run([sys.executable, "main.py", "LMT:XNYS", "--factors-only", "--points"], cwd=ROOT,
                          capture_output=True, text=True)
    assert both.returncode == 2 and "not allowed with" in both.stderr
    # The six-case harness captures the same default.
    harness = subprocess.run([sys.executable, "scripts/step_harness.py", "capture", "--help"], cwd=ROOT,
                             capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(ROOT)})
    assert "--points" in harness.stdout


# ---------------------------------------------------------------------------
# Live: each reader at the case dates (measured 2026-10-25)
# ---------------------------------------------------------------------------
@pytest.mark.live
def test_the_catalogue_search_sees_only_what_was_published_by_the_date():
    text = step_tools._fred_search("2019-05-28", "Germany harmonized unemployment rate")
    line = next(l for l in text.split("\n") if l.startswith("LRHUTTTTDEM156S:"))
    assert line.endswith("1991-01-01..2019-03-01"), "March 2019 was the latest month published by 2019-05-28"


@pytest.mark.live
def test_a_projection_keeps_the_years_it_projects():
    text = step_tools._fred_series("2021-02-11", "GDPC1MD")
    assert "2021-01-01: 4.2" in text
    ahead = text.split("dated after the analysis date")[1]
    assert "2022-01-01: 3.2" in ahead and "2023-01-01: 2.4" in ahead, "the December 2020 projections"


@pytest.mark.live
def test_prices_run_to_the_date_and_a_short_store_window_is_filled():
    text = step_tools._market_prices("2019-05-28", "^GDAXI", "^STOXX50E")
    assert "on 2019-05-28" in text
    assert "3 years n/a" not in text, "the store's ten-year window began after 2016: a dated live fetch fills it"
    assert "against ^STOXX50E over 1 year" in text and "correlation +0.9" in text
    assert "UNAVAILABLE" in step_tools._market_prices("2019-05-28", "NOSUCHTICKERXYZ")


@pytest.mark.live
def test_corporate_profits_as_a_share_of_gdp_as_published():
    fact, prov = mr.corporate_profit_share_fact("2021-02-11", "US")
    assert prov == mr.PROVENANCE_REAL
    assert fact is not None and "10.0% of GDP in 2020-Q3" in fact and "as published on the date" in fact


@pytest.mark.live
def test_the_fomc_projections_are_those_published_by_the_date():
    fact, prov = mr.central_bank_projections_fact("2021-02-11", "US")
    assert prov == mr.PROVENANCE_REAL and fact is not None
    assert "of 2020-12-16" in fact and "real GDP growth 2021 4.2%" in fact
    earlier, _ = mr.central_bank_projections_fact("2019-12-01", "US")
    assert earlier is not None and "of 2019-09-18" in earlier, "December 2019's came out on the 11th, after the date"


# ---------------------------------------------------------------------------
# Every country of the exchange table by the same codes (2026-10-25)
# ---------------------------------------------------------------------------
def test_every_country_of_the_exchange_table_is_read_by_the_same_rule():
    from src.dal.listings import EXCHANGES
    countries = {e.country for e in EXCHANGES.values()} - {"US"}
    euro = {e.country for e in EXCHANGES.values() if e.currency == "EUR"}
    covered = set(mr.FRED_SERIES_IDS_BY_COUNTRY)
    assert countries - covered <= {"HK", "SG"}, "only the two FRED carries nothing for are absent"
    for c, ids in mr.FRED_SERIES_IDS_BY_COUNTRY.items():
        for field, sid in ids.items():
            assert c in sid or sid in {"ECBDFR", "ECBASSETSW", "MABMM301EZM189S", "IR3TIB01EZM156N"} \
                or any(sid.startswith(iso3) for iso3 in ("AUT", "AUS", "BEL", "BRA", "CAN", "CHE", "DEU", "DNK",
                                                        "ESP", "FIN", "FRA", "GBR", "IND", "ITA", "JPN", "KOR",
                                                        "NLD", "NOR", "PRT", "SWE")), (c, field, sid)
        if c in euro:
            assert ids.get("fed_funds_rate") == "ECBDFR" and ids.get("central_bank_assets") == "ECBASSETSW", c
    assert all(f in mr.COUNTRY_SCOPED_FIELDS or f in ("short_rate_3m", "business_confidence")
               for ids in mr.FRED_SERIES_IDS_BY_COUNTRY.values() for f in ids)


def test_every_non_us_real_gdp_series_is_differenced_as_a_level():
    for c, ids in mr.FRED_SERIES_IDS_BY_COUNTRY.items():
        if "real_gdp_growth" in ids:
            assert c in mr.LEVEL_GDP_COUNTRIES, c
            assert ids["real_gdp_growth"].startswith(("CLVMNACSCAB1GQ", "NGDPRSAXDC")), "a level series"


def test_an_economy_without_a_series_reads_unavailable_not_the_us_one():
    assert mr.series_id_for("fed_funds_rate", "SE") is None
    assert mr.series_id_for("unemployment_rate", "HK") is None
    assert mr.series_id_for("unemployment_rate", "SE") == "LRHUTTTTSEM156S"


def test_oecd_confidence_is_read_against_its_own_average_not_the_us_bands():
    from src.dal.models import MacroEconomicData
    from src.workflows.macro import step_01_sector_wind as s1
    src_text = inspect.getsource(s1.evaluate_factor_1_sector_wind)
    assert "long-run" in src_text and "average of 100" in src_text
    assert MacroEconomicData.model_fields["consumer_sentiment_series_id"].default is None


def test_factor_8_names_any_countrys_oecd_wage_series():
    from types import SimpleNamespace
    from src.workflows.macro.step_08_cost_trends import _f8_labour_label
    assert _f8_labour_label(SimpleNamespace(eci_series_id="LCEAMN01ATQ661S")).endswith(
        "OECD hourly earnings in manufacturing, AT")
    assert _f8_labour_label(SimpleNamespace(eci_series_id="SWEHOUREAQISMEI")).endswith(
        "OECD hourly earnings in manufacturing, SWE")
    assert "Germany" in _f8_labour_label(SimpleNamespace(eci_series_id="DEUHOUREAQISMEI"))


# ---------------------------------------------------------------------------
# The turn limit (measured 2026-10-25: a step with no prepared inputs used all
# 16 rounds fetching and wrote no answer, and the client ran it again)
# ---------------------------------------------------------------------------
def test_the_turn_limit_is_not_retried_but_resumed_for_the_answer():
    from src.router import cli_client, llm_router
    assert cli_client.is_max_turns("['Reached maximum number of turns (16)']")
    assert not cli_client.is_max_turns("rate limit exceeded")
    err = cli_client.ClaudeCLIMaxTurns("claude CLI error: max turns", session_id="abc")
    assert isinstance(err, cli_client.ClaudeCLIError) and err.session_id == "abc"
    assert "ClaudeCLIMaxTurns" in inspect.getsource(llm_router.LLMRouter)
    assert "Do not call any more tools" in step_tools.ANSWER_NOW_NOTE


def test_the_tool_note_states_the_budget():
    assert f"at most {step_tools.MAX_TURNS - 2} rounds" in step_tools.TOOLS_NOTE
    assert "keep the last round for your answer" in step_tools.TOOLS_NOTE


@pytest.mark.live
def test_the_search_never_lists_a_series_created_after_the_date():
    """Today's catalogue holds series created later and back-filled to 1945 (the
    Fed's COVID-19 facility holdings): their titles name the future. The search
    reads the catalogue of the day alone; a series FRED keeps without vintages
    (the ECB's deposit rate) is read by its id instead."""
    covid = step_tools._fred_search("2019-05-28", "COVID-19")
    assert "no series in the catalogue of that day" in covid and "fred_series reads one by its id" in covid
    assert "ECBDFR" not in step_tools._fred_search("2019-05-28", "ECB deposit facility rate")
    by_id = step_tools._fred_series("2019-05-28", "ECBDFR")
    assert "period-end rule" in by_id and "2019-05-" in by_id


def test_a_long_section_is_paged_never_cut():
    text = "".join(f"Paragraph {i}. " + "x" * 900 + "\n\n" for i in range(300))     # about 270,000 characters
    parts = step_tools._parts(text)
    assert len(parts) > 1 and "".join(parts) == text, "the parts rejoin to the whole text"
    assert all(len(p) <= step_tools.PART_CHARS for p in parts)
    assert all(p.endswith("\n") for p in parts[:-1]), "each part ends at a paragraph break"
    assert step_tools._parts("short") == ["short"]


def test_every_answer_fits_one_result_and_its_parts_rejoin():
    """The CLI withholds a result above its token limit (21 withheld in the
    isolated tests, 2026-10-25): every answer is one result of at most
    PART_CHARS, a longer one served in parts under its source line."""
    assert step_tools.PART_CHARS * 0.625 <= step_tools.RESULT_TOKEN_LIMIT
    body = "".join(f"Note {i}: revenue {i * 1234:,} USD m.\n" for i in range(6000))   # about 190,000 characters
    answer = "LMT (LMT) 10-K filed 2021-01-28, Item 7: MD&A:\n" + body
    first = step_tools.page("annual_report_section", answer)
    n = int(first.split("\n", 1)[0].split(" of ")[1].split(";")[0])
    pages = [step_tools.page("annual_report_section", answer, k) for k in range(1, n + 1)]
    assert n > 1 and pages[0] == first
    assert all(len(p) <= step_tools.PART_CHARS for p in pages)
    assert all(p.startswith(f"LMT (LMT) 10-K filed 2021-01-28, Item 7: MD&A, part {k} of {n}")
               for k, p in enumerate(pages, 1))
    assert "".join(p.split("\n", 1)[1] for p in pages) == body, "paged, never cut"
    assert "part=2 continues it" in pages[0] and "the last part" in pages[-1]
    assert step_tools.page("fred_series", "FRED X: 1, 2, 3") == "FRED X: 1, 2, 3", "a short answer is whole"
    assert step_tools.page("x", answer, "two") == first and step_tools.page("x", answer, 99) == pages[-1]
    no_breaks = "y" * 100_000
    assert all(len(step_tools.page("x", no_breaks, k)) <= step_tools.PART_CHARS for k in (1, 2, 3))
    prose = "".join(f"Sentence {i} of the filing runs on without a line break. " for i in range(3000))
    pieces = step_tools._parts(prose)
    assert "".join(pieces) == prose and all(p.endswith(". ") for p in pieces[:-1]), "split at a sentence's end"
    for tool in step_tools.TOOLS + [step_tools.EARLIER_TOOL]:
        if tool["name"] in ("annual_report_section", "earlier_step"):
            assert tool["inputSchema"]["properties"]["part"] == step_tools.PART_PROPERTY


def test_the_server_serves_a_long_answer_in_parts_and_fetches_it_once(tmp_path):
    """Over MCP, as the CLI starts the server: an earlier step longer than one
    result (no network) comes in parts; another part fetches nothing again, the
    same part again is a repeat."""
    long_text = "Factor 14 -- Wettbewerb\n" + "".join(f"Premise {i}: " + "z" * 300 + "\n" for i in range(400))
    earlier = tmp_path / "earlier.json"
    earlier.write_text(json.dumps({"Factor 14": {"text": long_text, "documents": []}}), encoding="utf-8")
    log = tmp_path / "calls.jsonl"
    proc = subprocess.Popen([sys.executable, "-m", "src.router.step_tools", "--as-of", "2021-02-11", "--log",
                             str(log), "--no-fetch", "--earlier", str(earlier)], cwd=ROOT, text=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None and proc.stdout is not None

    def ask(msg_id, method, params):
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params}) + "\n")
        proc.stdin.flush()
        return json.loads(proc.stdout.readline())["result"]

    try:
        ask(1, "initialize", {})
        listed = {t["name"]: t for t in ask(2, "tools/list", {})["tools"]}
        assert set(listed) == {"earlier_step"} and "part" in listed["earlier_step"]["inputSchema"]["properties"]
        texts = []
        for msg_id, part in ((3, None), (4, 2), (5, 2), (6, 3)):
            args = {"step": "Factor 14"} | ({"part": part} if part else {})
            texts.append(ask(msg_id, "tools/call", {"name": "earlier_step", "arguments": args})["content"][0]["text"])
    finally:
        proc.stdin.close()
        proc.wait(timeout=30)
    assert texts[0].startswith("Factor 14 -- Wettbewerb, part 1 of 4; part=2 continues it:")
    assert texts[1].startswith("Factor 14 -- Wettbewerb, part 2 of 4")
    assert texts[2].startswith("Already fetched earlier in this step")
    assert all(len(t) <= step_tools.PART_CHARS for t in texts)
    calls = step_tools.read_calls(str(log))
    assert [c["repeat"] for c in calls] == [False, False, True, False]
    assert [c["arguments"].get("part") for c in calls] == [None, 2, 2, 3]


def _fake_claude(tmp_path, envelope: dict) -> Path:
    """A `claude` on PATH that records its environment and invocations and
    prints `envelope`: the CLI client's own subprocess path, no model."""
    exe = tmp_path / "claude"
    exe.write_text("#!/bin/sh\ncat > /dev/null\n"
                   f"echo \"$MAX_MCP_OUTPUT_TOKENS\" >> {tmp_path / 'limits.txt'}\n"
                   f"cat {tmp_path / 'envelope.json'}\n", encoding="utf-8")
    exe.chmod(0o755)
    (tmp_path / "envelope.json").write_text(json.dumps(envelope), encoding="utf-8")
    return tmp_path / "limits.txt"


def test_a_call_with_tools_pins_the_result_limit_the_tools_page_to(tmp_path, monkeypatch):
    from src.router import cli_client
    limits = _fake_claude(tmp_path, {"result": '{"ok": true}', "session_id": "s1", "usage": {}})
    monkeypatch.delenv("MAX_MCP_OUTPUT_TOKENS", raising=False)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setenv("AI_STOCK_ANALYST_CLI_CWD", str(tmp_path / "cwd"))
    tools = cli_client.StepToolsConfig("cfg.json", ["mcp__engine__fred_series"], 16, 60,
                                       step_tools.RESULT_TOKEN_LIMIT)
    raw, _, _ = cli_client.cli_complete("q", "s", "opus", 0.0, 0.0, tools=tools)
    cli_client.cli_complete("q", "s", "opus", 0.0, 0.0)
    assert raw == '{"ok": true}'
    assert limits.read_text().split("\n")[:2] == [str(step_tools.RESULT_TOKEN_LIMIT), ""], \
        "pinned for a call with tools, left alone for one without"


def test_the_turn_limit_is_raised_at_once_with_its_session_and_cost(tmp_path, monkeypatch):
    from src.router import cli_client
    limits = _fake_claude(tmp_path, {"is_error": True, "result": "Reached maximum number of turns (16)",
                                     "session_id": "s2", "total_cost_usd": 0.42,
                                     "usage": {"input_tokens": 1, "output_tokens": 2,
                                               "cache_creation_input_tokens": 3, "cache_read_input_tokens": 4}})
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setenv("AI_STOCK_ANALYST_CLI_CWD", str(tmp_path / "cwd"))
    tools = cli_client.StepToolsConfig("cfg.json", ["mcp__engine__fred_series"], 16, 60,
                                       step_tools.RESULT_TOKEN_LIMIT)
    with pytest.raises(cli_client.ClaudeCLIMaxTurns) as raised:
        cli_client.cli_complete("q", "s", "opus", 0.0, 0.0, tools=tools)
    assert raised.value.session_id == "s2" and raised.value.usage is not None
    assert raised.value.usage["cli_cost"] == 0.42
    assert len(limits.read_text().split()) == 1, "run once: a rerun repeats every fetch"
