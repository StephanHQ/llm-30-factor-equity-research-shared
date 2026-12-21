"""The check's second request and the CLI's retry (2026-11-14).

On the 2026-11-14 Stroeer run, Factor 15's second request carried the first
answer whole -- every fetch with its result and each document's full text --
about 2.64M characters, and the model refused it four times: the first answer
stood with three of the check's findings in it. The first answer itself had been
asked twice, because one sentence before its JSON was taken for a truncated
capture, and both attempts' fetches stayed on the answer kept."""
import json

from src.router import step_tools
from src.router.cli_client import _holds_json_object
from src.router.prompts import build_step_redo_prompt


class _Finding:
    where, question, answer_says, inputs_say, problem = "P1", "FIGURES", "EUR 79m", "", "counted twice"


def test_the_second_request_lists_the_fetches_without_their_results():
    big = "FILING TEXT " * 20000
    first = {"structured_premises": [{"empirical_fact": "f"}], "conclusion": {"summary": "s"},
             "_tool_calls": [
                 {"tool": "annual_report_section", "arguments": {"company": "LAMR", "section": "Item 7"},
                  "result": big, "document": {"text": big}},
                 {"tool": "annual_report_section", "arguments": {"company": "LAMR", "section": "Item 7"},
                  "result": "Already fetched", "repeat": True},
                 {"tool": "market_prices", "arguments": {"symbol": "SPY"}, "result": "x", "error": True}]}
    prompt = build_step_redo_prompt("STEP PROMPT", first, [_Finding()])
    assert "FILING TEXT" not in prompt and "_tool_calls" not in prompt
    assert "- annual_report_section(company=LAMR, section=Item 7)\n" in prompt
    assert prompt.count("annual_report_section(") == 1 and "- market_prices(symbol=SPY) [failed]" in prompt
    assert len(prompt) < 5000
    assert "fetched with the tools" not in build_step_redo_prompt("STEP PROMPT", {"conclusion": {}}, [_Finding()])


def test_a_json_answer_after_a_sentence_is_an_answer():
    assert _holds_json_object('Here is the answer.\n{"structured_premises": [], "conclusion": {"summary": "s"}}')
    assert not _holds_json_object('"summary": "s"}')            # a capture cut before its opening brace
    assert not _holds_json_object("no answer at all")
    assert not _holds_json_object('The list: [1, 2] and {"open": ')


def test_the_calls_kept_are_the_last_attempts(tmp_path):
    log = tmp_path / "calls.jsonl"
    rows = [{"event": step_tools.SERVER_START}, {"tool": "fred_series", "arguments": {"series_id": "A"}},
            {"event": step_tools.SERVER_START}, {"tool": "fred_series", "arguments": {"series_id": "B"}}]
    log.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert [c["arguments"]["series_id"] for c in step_tools.read_calls(str(log))] == ["B"]
    log.write_text(json.dumps({"tool": "fred_series", "arguments": {"series_id": "C"}}) + "\n")
    assert len(step_tools.read_calls(str(log))) == 1, "a log written before the start line still reads"
