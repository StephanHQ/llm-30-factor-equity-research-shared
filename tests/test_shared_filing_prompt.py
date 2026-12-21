"""The company's filing as a system prompt every call shares (SOURCING_PLAN.md 1.4).

Measured 2026-10-12 on Lockheed's whole 10-K (about 159,000 tokens): with the
filing inside each step's user message the prompt cache reused nothing, $1.00
a call; sent as a system prompt identical for every call about the company,
the next call read it back from cache for $0.08. The dossier and the forensic
auditor put the filing between two markers, and LLMRouter._call_cli lifts the
block into the system prompt; everything else still sees it in the prompt.
"""
import json
import subprocess
from pathlib import Path

import pytest

from src.dal.sec_text_fetcher import FILING_TEXT_BEGIN, FILING_TEXT_END
from src.router import llm_router
from src.router.llm_router import FILING_IN_SYSTEM_NOTE, SHARED_SYSTEM_PREAMBLE, LLMRouter, _relocate_filing

FILING = "ITEM 1. Business. We make aircraft. " * 40


def _prompt(question: str) -> str:
    return (f"=== DOSSIER ===\n[The filing's full text, uncut]{FILING_TEXT_BEGIN}{FILING}{FILING_TEXT_END}"
            f"\n=== QUESTION ===\n{question}")


def test_the_filing_moves_to_the_system_prompt_and_the_system_message_into_the_prompt():
    user, system = _relocate_filing(_prompt("Q1"), "You output JSON.")
    assert system == SHARED_SYSTEM_PREAMBLE + FILING_TEXT_BEGIN + FILING + FILING_TEXT_END
    assert FILING not in user and FILING_IN_SYSTEM_NOTE in user
    assert user.startswith("You output JSON.\n\n") and user.endswith("=== QUESTION ===\nQ1")


def test_two_calls_about_one_company_send_the_same_system_prompt():
    _, s1 = _relocate_filing(_prompt("Q1"), "You output JSON.")
    _, s2 = _relocate_filing(_prompt("Q2"), "You grade a step.")
    assert s1 == s2, "the cache is keyed on the system prompt: any difference and nothing is reused"


def test_a_prompt_without_a_filing_is_sent_as_it_was():
    assert _relocate_filing("no filing here", "sys") == ("no filing here", "sys")


def test_a_resumed_call_leaves_the_filing_out_of_the_message():
    user, system = _relocate_filing(_prompt("Q1"), None)
    assert system is None and FILING not in user and FILING_IN_SYSTEM_NOTE in user


def test_the_router_sends_the_relocated_prompt(monkeypatch):
    sent = {}

    def fake_complete(prompt, system_prompt, *a, **k):
        sent["prompt"], sent["system"] = prompt, system_prompt
        return '{"ok": true}', {"cli_cost": 0.08, "cache_read_tokens": 159185, "cache_write_tokens": 146}, "sid"

    router = LLMRouter()
    monkeypatch.setattr(router, "is_llm_available", lambda: True)
    monkeypatch.setattr(llm_router, "cli_complete", fake_complete)
    assert router._call_cli(_prompt("Q1"), "You output JSON.") == {"ok": True}
    assert FILING in sent["system"] and FILING not in sent["prompt"]
    summary = router.run_summary()
    assert (summary["cache_read_tokens"], summary["cache_write_tokens"]) == (159185, 146)
    assert summary["estimated_cost_usd"] == 0.08, "the CLI's own cost, cache priced in"


def test_a_long_system_prompt_goes_to_the_cli_as_a_file(monkeypatch, tmp_path):
    from src.router import cli_client

    seen = {}

    def fake_run(cmd, **kw):
        seen["cmd"] = cmd
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"is_error": False, "result": "{}"}), stderr="")

    monkeypatch.setattr(cli_client.subprocess, "run", fake_run)
    monkeypatch.setattr(cli_client, "_cli_cwd", lambda: str(tmp_path))
    long_system = "x" * 200_000
    cli_client._run_cli("question", long_system, 1, None, None)
    flag = seen["cmd"].index("--system-prompt-file")
    assert Path(seen["cmd"][flag + 1]).read_text() == long_system and long_system not in seen["cmd"]
    cli_client._run_cli("question", "short", 1, None, None)
    assert "--system-prompt" in seen["cmd"] and "short" in seen["cmd"]


def test_the_dossier_and_the_auditor_mark_the_same_filing():
    from typing import Any, cast

    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
    from src.dal.sec_text_fetcher import SECFilingSections
    from src.router.forensic_auditor import ForensicAuditorAgent

    sec = SECFilingSections(ticker="XYZ", form_type="10-K", filed_date="2021-01-28", full_text=FILING)
    dossier = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None, analysis_date="2021-02-11",
        market=TickerMarketData(ticker="XYZ"), macro=MacroEconomicData(),
        financials=FinancialStatementData(ticker="XYZ"), sec_filing_sections=sec).format_dossier_text()
    prompts = []

    class _Cache:
        def get(self, *a, **k):
            return None

        def put(self, *a, **k):
            pass

    class _Router:
        TIER_DEFAULT, TIER_CHEAP, cache_hits, step_cache = "default", "cheap", 0, _Cache()

        def is_llm_available(self):
            return True

        def _log_step(self, *a, **k):
            pass

        def _call_cli(self, prompt, *a, **k):
            prompts.append(prompt)
            return None

    ForensicAuditorAgent(cast(Any, _Router())).audit_company(
        "XYZ", TickerMarketData(ticker="XYZ"), FinancialStatementData(ticker="XYZ"), sec_text=FILING,
        as_of_date="2021-02-11")
    _, from_dossier = _relocate_filing(dossier, "a")
    _, from_auditor = _relocate_filing(prompts[0], "b")
    assert from_dossier is not None and from_dossier == from_auditor, "one cached system prompt for both"


@pytest.mark.live
def test_the_second_call_reads_the_filing_from_cache():
    """Two calls through the router itself, the same marked filing, different
    questions: the second must read the filing back from the prompt cache."""
    import uuid

    filing = f"[cache test {uuid.uuid4().hex}] " + ("ITEM 7. Management's discussion of the year. " * 1500)
    router = LLMRouter()
    for q in ("Return exactly {\"word\": \"one\"}", "Return exactly {\"word\": \"two\"}"):
        prompt = f"[The filing's full text]{FILING_TEXT_BEGIN}{filing}{FILING_TEXT_END}\n{q}"
        assert router._call_cli(prompt, "You output JSON.", tier=LLMRouter.TIER_CHEAP) is not None
    assert router.cache_read_tokens > 10_000, router.run_summary()
