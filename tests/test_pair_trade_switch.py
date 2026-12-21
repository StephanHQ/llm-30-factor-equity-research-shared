"""HOMM_PAIR_TRADE_RULE (src/workflows/micro/step_18_hedging_quality.py,
2026-10-18): Factor 18 is told his pair trade's two functions (course-pdf-31
p.9) and shown the peers' operating margins as filed. Off by default until
measured (Rule 5)."""

import re

from src.dal.models import FinancialStatementData, TickerMarketData
from src.workflows.micro import evaluate_factor_18_hedging_quality
from src.workflows.micro.step_18_hedging_quality import PAIR_TRADE_NOTE, PAIR_TRADE_RULE_ENV
from tests.measuring_router import MeasuringRouter, _StubDossier

CASES = r"Lockheed|Cameco|Oatly|Alphatec|Str[oö]er|Ansell|\bLMT\b|\bCCJ\b|\bOTLY\b|\bATEC\b|\bSAX\b|\bM8G\b"


def _told(monkeypatch, value):
    if value is None:
        monkeypatch.delenv(PAIR_TRADE_RULE_ENV, raising=False)
    else:
        monkeypatch.setenv(PAIR_TRADE_RULE_ENV, value)
    market = TickerMarketData(
        ticker="ZZZNOHIST", company_name="Z Corp", sector="Industrials",
        discovered_peer_listings=["AAA:XNYS", "BBB:XNYS"], sector_etf_ticker="ITA", sector_etf_scope="INDUSTRY",
        peer_operating_margins=[
            {"ticker": "ZZZNOHIST", "role": "company", "fy_end": "2020-12-31", "margin_pct": 12.0, "reason": ""},
            {"ticker": "AAA", "role": "peer", "fy_end": "2020-12-31", "margin_pct": 4.5, "reason": ""},
            {"ticker": "BBB", "role": "peer", "fy_end": None, "margin_pct": None, "reason": "no fiscal year within six months"}],
        peer_operating_margins_provenance="SEC_XBRL")
    router = MeasuringRouter()
    evaluate_factor_18_hedging_quality(market, FinancialStatementData(), router=router, dossier=_StubDossier(),
                                       as_of_date="2021-02-11")
    return router.measured


def test_on_by_default_since_measured_and_zero_asks_the_old_way(monkeypatch):
    """On by default since 2026-10-23 (phase 4: four cases toward Homm, none
    away; both functions applied correctly outside the cases)."""
    assert "HIS PAIR TRADE" in _told(monkeypatch, None)
    told = _told(monkeypatch, "0")
    assert "HIS PAIR TRADE" not in told and "PEER_OPERATING_MARGINS" not in told


def test_on_the_step_gets_both_functions_and_the_peers_margins(monkeypatch):
    told = _told(monkeypatch, "1")
    assert "zwei Funktionen" in told and "gleichen Branche" in told
    assert "the company 12.0% (FY to 2020-12-31); AAA 4.5% (FY to 2020-12-31)" in told
    assert "BBB not compared (no fiscal year within six months)" in told


def test_the_note_is_his_theory_and_no_case():
    assert not re.search(CASES, PAIR_TRADE_NOTE)
    assert "qualitativ" not in PAIR_TRADE_NOTE.lower() and "worse" not in PAIR_TRADE_NOTE.lower(), \
        "a case's phrase for the short is not the theory's wording"
