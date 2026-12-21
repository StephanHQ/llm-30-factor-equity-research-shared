"""The SEC contact is configuration, never code (2026-10-06).

SEC's fair-access policy asks every client to name a reachable contact in its
User-Agent. Every request used to carry a made-up admin@hommanalyst.org, and
the foreign-filing fetcher sent the owner's address to investor-relations
sites. The contact now comes from AI_STOCK_ANALYST_SEC_CONTACT (.env, or a
repository variable in CI), goes to SEC only, and without it no SEC request
is made.
"""
import re
from pathlib import Path

import pytest

from src.dal.sec_edgar import SEC_CONTACT_ENV, SECContactMissing, sec_headers

ROOT = Path(__file__).resolve().parents[1]


def test_the_header_names_the_configured_contact(monkeypatch):
    monkeypatch.setenv(SEC_CONTACT_ENV, "someone@example.invalid")
    assert sec_headers() == {"User-Agent": "AI_Stock_Analyst someone@example.invalid"}


@pytest.mark.parametrize("value", ["", "   ", "not-an-address"])
def test_without_a_contact_no_header_is_built(monkeypatch, value):
    monkeypatch.setenv(SEC_CONTACT_ENV, value)
    with pytest.raises(SECContactMissing, match=SEC_CONTACT_ENV):
        sec_headers()


def test_an_analysis_of_an_sec_listing_refuses_to_start_without_a_contact(monkeypatch):
    """Before any data is fetched: thirty model-authored steps over hollow
    SEC inputs would cost a full run and look like a finding."""
    from src.pipeline import Homm30FactorPipeline
    from tests.measuring_router import PipelineRouter
    monkeypatch.setenv(SEC_CONTACT_ENV, "")
    with pytest.raises(SECContactMissing):
        Homm30FactorPipeline(router=PipelineRouter()).analyze_ticker(
            "LMT:XNYS", as_of_date="2021-02-11", auto_export=False)


def test_no_user_agent_in_the_code_carries_an_address():
    """Neither a made-up contact nor a real one may be written into a header."""
    offenders = []
    for path in sorted((ROOT / "src").rglob("*.py")) + sorted((ROOT / "scripts").glob("*.py")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"""["']User-Agent["']\s*:\s*f?["'][^"']*@""", line):
                offenders.append(f"{path.relative_to(ROOT)}:{n}")
    assert offenders == []


def test_no_request_goes_out_under_a_browser_it_is_not():
    """Providers are asked under this project's name (2026-10-06): the Yahoo
    chart fetcher used to draw a browser User-Agent at random from four per
    request, and the CAPE download sent a bare "Mozilla/5.0". The honest
    "Mozilla/5.0 (compatible; <name>)" form names the client and is allowed."""
    browser = re.compile(r"Mozilla/5\.0 \((?:Macintosh|Windows|X11|Linux|iPhone|iPad)|[\"']Mozilla/5\.0[\"']")
    offenders = []
    for path in sorted((ROOT / "src").rglob("*.py")) + sorted((ROOT / "scripts").glob("*.py")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if browser.search(line):
                offenders.append(f"{path.relative_to(ROOT)}:{n}")
    assert offenders == []
