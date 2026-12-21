"""Factor 20's competitor margins and Factor 18's counter-positions, both read
from the peers found at the date (2026-10-16).

Homm asks of Factor 20 "Does the company show better margins than the
competition?" (course-pdf-34.pdf S4.2.10 p.24) and of Factor 18 whether the
position can be hedged "with a closely correlated counter-position in a
comparable company or an index" (S4.2.8 p.23). Until 2026-10-16 the first step
saw the company's own margins only, and the second searched the hand-made
sector lists only.
"""
import pytest

from src.dal import data_fetcher as df
from src.dal import fundamentals_history as fh
from src.dal.models import FinancialStatementData, TickerMarketData
from tests.measuring_router import MeasuringRouter, _StubDossier


# ---------------------------------------------------------------------------
# Factor 20: the competition's margins
# ---------------------------------------------------------------------------

def test_a_peer_margin_counts_only_for_a_fiscal_year_matching_the_companys(monkeypatch):
    series = {
        "OWN": {"2019-12-31": 12.0, "2020-12-31": 13.2},
        "SAME": {"2020-12-31": 11.1},
        "SEPT": {"2020-09-30": 9.0},
        "OLD": {"2018-06-29": 18.2},
        "NONE": {},
    }
    monkeypatch.setattr(fh, "compute_operating_margin_history_series", lambda t, d: series[t])
    rows, provenance = df._peer_operating_margins("OWN", ["SAME", "SEPT", "OLD", "NONE", "OWN"], "2021-02-11")
    by = {r["ticker"]: r for r in rows}
    assert by["OWN"] == {"ticker": "OWN", "role": "company", "fy_end": "2020-12-31", "margin_pct": 13.2,
                         "reason": ""}
    assert [r["ticker"] for r in rows].count("OWN") == 1, "the company is not its own peer"
    assert by["SAME"]["margin_pct"] == 11.1 and by["SEPT"]["margin_pct"] == 9.0
    assert by["OLD"]["margin_pct"] is None and "more than six months" in by["OLD"]["reason"]
    assert by["OLD"]["fy_end"] == "2018-06-29"
    assert by["NONE"]["margin_pct"] is None and "no annual operating income" in by["NONE"]["reason"]
    assert provenance == fh.PROVENANCE_SEC_XBRL


def test_peer_margins_are_unavailable_without_the_companys_own_or_a_matching_peer(monkeypatch):
    monkeypatch.setattr(fh, "compute_operating_margin_history_series", lambda t, d: {})
    assert df._peer_operating_margins("OWN", ["A"], "2021-02-11") == ([], fh.PROVENANCE_UNAVAILABLE)
    series = {"OWN": {"2020-12-31": 13.2}, "A": {"2017-12-31": 5.0}}
    monkeypatch.setattr(fh, "compute_operating_margin_history_series", lambda t, d: series[t])
    rows, provenance = df._peer_operating_margins("OWN", ["A"], "2021-02-11")
    assert provenance == fh.PROVENANCE_UNAVAILABLE and rows[1]["margin_pct"] is None


def test_a_fiscal_year_ending_after_the_date_is_never_read(monkeypatch):
    series = {"OWN": {"2020-12-31": 13.2, "2021-12-31": 99.0}, "A": {"2020-12-31": 8.0, "2021-12-31": 99.0}}
    monkeypatch.setattr(fh, "compute_operating_margin_history_series", lambda t, d: series[t])
    rows, _ = df._peer_operating_margins("OWN", ["A"], "2021-02-11")
    assert [r["margin_pct"] for r in rows] == [13.2, 8.0]


def _factor20_told(market):
    from src.workflows.micro import evaluate_factor_20_margin_squeeze
    router = MeasuringRouter()
    evaluate_factor_20_margin_squeeze(FinancialStatementData(), market, router=router, dossier=_StubDossier())
    return router.measured


def test_factor20_is_told_the_competitions_margins_beside_its_own():
    market = TickerMarketData(ticker="XYZ", company_name="XYZ Corp", peer_operating_margins=[
        {"ticker": "XYZ", "role": "company", "fy_end": "2020-12-31", "margin_pct": 13.2, "reason": ""},
        {"ticker": "AAA", "role": "peer", "fy_end": "2020-12-31", "margin_pct": 11.1, "reason": ""},
        {"ticker": "BBB", "role": "peer", "fy_end": "2020-12-31", "margin_pct": 8.5, "reason": ""},
        {"ticker": "CCC", "role": "peer", "fy_end": None, "margin_pct": None,
         "reason": "no annual operating income and revenue in its SEC filings by the date"},
    ], peer_operating_margins_provenance=fh.PROVENANCE_SEC_XBRL)
    told = _factor20_told(market)
    assert "PEER_OPERATING_MARGINS (consolidated GAAP operating income over revenue" in told
    assert "company XYZ 13.2% (FY to 2020-12-31)" in told
    assert "peers AAA 11.1% (FY to 2020-12-31); BBB 8.5% (FY to 2020-12-31); peer median 9.8% of 2" in told
    assert "not compared: CCC (no annual operating income" in told


def test_factor20_says_so_when_no_competitor_margin_was_measured():
    told = _factor20_told(TickerMarketData(ticker="XYZ", company_name="XYZ Corp"))
    assert "PEER_OPERATING_MARGINS: UNAVAILABLE (no peers were found at the date" in told
    market = TickerMarketData(ticker="XYZ", company_name="XYZ Corp", peer_operating_margins=[
        {"ticker": "XYZ", "role": "company", "fy_end": "2020-12-31", "margin_pct": 13.2, "reason": ""},
        {"ticker": "OLD", "role": "peer", "fy_end": "2017-12-31", "margin_pct": None,
         "reason": "its latest fiscal year filed by the date ends 2017-12-31, more than six months from the "
                   "company's (2020-12-31)"},
    ])
    told = _factor20_told(market)
    assert "PEER_OPERATING_MARGINS: UNAVAILABLE -- no peer filed a comparable year" in told
    assert "17.0" not in told and "not compared: OLD" in told


@pytest.mark.live
def test_peer_margins_at_a_date_come_from_the_filings_of_that_date():
    """Consolidated GAAP operating margin, FY2020, as filed by 2021-02-11:
    Lockheed 8,644 / 65,398 = 13.2%; Northrop Grumman 11.1%."""
    rows, provenance = df._peer_operating_margins("LMT", ["NOC"], "2021-02-11")
    by = {r["ticker"]: r for r in rows}
    assert by["LMT"]["fy_end"] == "2020-12-31" and 13.0 <= by["LMT"]["margin_pct"] <= 13.5
    assert by["NOC"]["fy_end"] == "2020-12-31" and 10.5 <= by["NOC"]["margin_pct"] <= 11.6
    assert provenance == fh.PROVENANCE_SEC_XBRL


# ---------------------------------------------------------------------------
# Factor 18: a comparable company or an index
# ---------------------------------------------------------------------------

def test_factor18_searches_the_peers_found_at_the_date_and_says_when_it_cannot():
    from src.workflows.micro import evaluate_factor_18_hedging_quality
    market = TickerMarketData(ticker="ZZZNOHIST", company_name="Z Corp", sector="Industrials",
                              discovered_peer_listings=["AAA:XNYS", "BBB:XNYS"], sector_etf_ticker="ITA",
                              sector_etf_scope="INDUSTRY")
    router = MeasuringRouter()
    evaluate_factor_18_hedging_quality(market, FinancialStatementData(), router=router, dossier=_StubDossier(),
                                       as_of_date="2021-02-11")
    told = router.measured
    assert "PEER AND INDEX SEARCH" in told and "SAME-SECTOR SEARCH" not in told
    assert "NO_REAL_HEDGE_SEARCH_POSSIBLE" in told, "no cached price for the company is a gap, not a finding"
    # The second tier runs only when nothing qualified, and is no longer
    # introduced as Homm's own way of hedging (one held-out case's pair).
    assert "CROSS-SECTOR SEARCH" in told
    assert "Homm pairs a position" not in told and "DIFFERENT industry" not in told


@pytest.mark.live
@pytest.mark.warm_cache
def test_factor18_finds_the_competitors_and_the_industry_etf_that_move_with_the_stock():
    """At 2021-02-11 the defence primes and their industry ETF correlate with
    one another at 0.75-0.88; the search over the hand-made lists had proposed
    a soft-drinks maker instead."""
    from src.workflows.micro.step_18_hedging_quality import _factor18_peer_and_index_search
    tier, candidates, note = _factor18_peer_and_index_search(
        "LMT", ["NOC", "GD", "HII", "LHX"], [("ITA", "INDUSTRY"), ("XLI", "SECTOR")], "2021-02-11")
    found = {c["ticker"]: c["correlation"] for c in candidates}
    assert tier == "QUALIFYING"
    assert {"NOC", "GD", "HII", "LHX", "ITA", "XLI"} <= set(found)
    assert min(found.values()) >= 0.6
    assert "ITA (industry ETF)" in note and "XLI (sector ETF)" in note


@pytest.mark.live
@pytest.mark.warm_cache
def test_factor18_where_only_the_index_moves_with_the_stock():
    from src.workflows.micro.step_18_hedging_quality import _factor18_peer_and_index_search
    tier, candidates, note = _factor18_peer_and_index_search(
        "CCJ", ["URG", "UEC", "LEU"], [("URA", "INDUSTRY"), ("XLE", "SECTOR")], "2019-12-01")
    assert [c["ticker"] for c in candidates] == ["URA"]
    assert tier == "QUALIFYING" and "below it: " in note and "XLE (sector ETF)" in note
