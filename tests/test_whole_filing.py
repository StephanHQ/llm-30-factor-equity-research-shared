"""No step reads a cut filing (user decision 2026-10-12: "I don't want to cap
characters because info is lost then").

Every step used to get the front of four parsed sections -- Items 1 and 1A cut
to 15,000 characters, Item 7 to 20,000, Item 15 to 10,000 -- and the forensic
auditor the first 40,000 characters of the filing. The dossier now prints the
whole filing, the auditor reads all of it, and the prompt reaches the CLI on
stdin, since a whole filing is more than an argument list may carry.
"""
import json
import subprocess
from typing import Any, cast

import pytest

from src.dal.dossier import CompanyContextDossier
from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
from src.dal.sec_text_fetcher import SECFilingSections
from src.router.llm_router import _grounded_quote

LATE = "We completed the sale of our remaining interest in the joint venture in the fourth quarter."


def _filing(n_chars: int = 250_000) -> SECFilingSections:
    body = ("Item 1. Business. We make aircraft. " + "A sentence about operations. " * (n_chars // 29))[:n_chars]
    return SECFilingSections(ticker="XYZ", form_type="10-K", filed_date="2021-01-28", period_end="2020-12-31",
                             item_1_business="Item 1. Business. We make aircraft.", full_text=body + " " + LATE,
                             filing_provenance="SEC_EDGAR_FILING_TEXT")


def test_the_dossier_prints_the_whole_filing_once():
    sec = _filing()
    text = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None, analysis_date="2021-02-11",
        market=TickerMarketData(ticker="XYZ"), macro=MacroEconomicData(),
        financials=FinancialStatementData(ticker="XYZ"), sec_filing_sections=sec).format_dossier_text()
    assert sec.full_text in text and LATE in text, "250,000 characters in, and still there"
    assert f"uncut -- {len(sec.full_text):,} characters" in text
    assert "[Item 1: Business]" not in text, "the parsed parts are in the whole text; not printed twice"


def test_a_quote_from_deep_in_the_filing_is_a_citation():
    quote, doc = _grounded_quote(LATE, "", _filing().quotable_documents())
    assert quote == LATE and doc is not None and doc.section == "Filing text"


def test_the_prompt_reaches_the_cli_on_stdin(monkeypatch):
    from src.router import cli_client

    seen: dict = {}

    def fake_run(cmd, **kw):
        seen["cmd"], seen["input"] = cmd, kw.get("input")
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"is_error": False, "result": "{}"}), stderr="")

    monkeypatch.setattr(cli_client.subprocess, "run", fake_run)
    big = "x" * 2_000_000          # twice macOS's 1 MB ARG_MAX
    cli_client._run_cli(big, "You answer in JSON.", 1, None, None)
    assert seen["input"] == big and big not in seen["cmd"]


def test_a_foreign_report_is_kept_whole():
    from src.dal import foreign_filing_fetcher as fff

    text = "Zusammengefasster Lagebericht. " + "Ein Satz über das Geschäft. " * 9000 + LATE
    sections = fff._parse_report_sections(text, "SAX.DE", "TEST")
    assert LATE in sections.full_text and len(sections.full_text) > 200_000


def test_the_forensic_auditor_reads_the_whole_filing():
    from src.router.forensic_auditor import ForensicAuditorAgent
    from src.router.llm_router import LLMRouter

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

    sec_text = _filing(120_000).full_text
    ForensicAuditorAgent(cast(LLMRouter, cast(Any, _Router()))).audit_company(
        "XYZ", TickerMarketData(ticker="XYZ"), FinancialStatementData(ticker="XYZ"), sec_text=sec_text,
        as_of_date="2021-02-11")
    assert prompts and LATE in prompts[0], "it read the first 40,000 characters"


@pytest.mark.live
def test_the_sec_fetch_keeps_the_whole_filing():
    from src.dal.sec_text_fetcher import SECTextFetcher

    lmt = SECTextFetcher().fetch_structured_filing_sections("LMT", as_of_date="2021-02-11")
    # Measured 2026-10-12: 496,662 characters -- the 548,953 of the raw text less
    # about 52,000 of hidden inline-XBRL facts, which no longer open the text.
    assert len(lmt.full_text) > 450_000, len(lmt.full_text)
    assert "UNITED STATES SECURITIES AND EXCHANGE COMMISSION" in lmt.full_text[:300]
    assert len(lmt.item_7_mda) > 100_000, "Item 7 whole; it was cut to 20,000"
