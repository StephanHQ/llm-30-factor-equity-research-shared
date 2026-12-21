"""Fund flows from SEC Form N-PORT, read as public on the analysis date
(src/dal/fund_flows.py, 2026-10-15). Factor 3 used to read an industry ETF's
price return against the market's as its flow."""
import datetime
import re

import pytest

from src.dal import fund_flows as ff

_NPORT = """<edgarSubmission xmlns="http://www.sec.gov/edgar/nport">
 <headerData><seriesClassInfo><seriesId>S000009423</seriesId></seriesClassInfo></headerData>
 <formData><genInfo><seriesName>iShares U.S. Aerospace &amp; Defense ETF</seriesName>
 <repPdEnd>2021-03-31</repPdEnd><repPdDate>2020-09-30</repPdDate></genInfo>
 <fundInfo><totAssets>2872328752.09</totAssets><netAssets>2589575695.56</netAssets>
 <returnInfo/>
 <mon1Flow redemption="154008369.21" reinvestment="0.00" sales="0.00"/>
 <mon2Flow redemption="116746504.44" reinvestment="0.00" sales="17210754.48"/>
 <mon3Flow redemption="137658986.14" reinvestment="0.00" sales="23957727.40"/>
 </fundInfo></formData></edgarSubmission>"""


def test_an_nport_is_read_for_its_three_months_of_flows():
    p = ff.parse_nport(_NPORT)
    assert p is not None and p["series_id"] == "S000009423" and p["period_end"] == "2020-09-30"
    assert p["series_name"] == "iShares U.S. Aerospace & Defense ETF"
    assert p["months"][1] == [17210754.48, 0.0, 116746504.44]
    assert ff.parse_nport(_NPORT.replace("<mon3Flow", "<other")) is None, "no third month, no quarter"
    assert ff.parse_nport(_NPORT.replace("2589575695.56", "")) is None, "no net assets, nothing to scale by"


def _fake_funds(monkeypatch, quarters):
    """quarters: {ticker: (period_end, net_assets, [(sales, reinvestment, redemption) x3]) or None}."""
    series = {t: (1, f"S{i:09d}") for i, t in enumerate(quarters)}
    monkeypatch.setattr(ff, "fund_series", lambda t: series.get(t.upper()))
    monkeypatch.setattr(ff, "_filings_before", lambda sid, d: [("2020-11-25", f"idx/{sid}")])

    def flows(index_url):
        t = next(k for k, v in series.items() if v[1] == index_url.split("/")[-1])
        q = quarters[t]
        if q is None:
            return None
        return {"series_id": series[t][1], "series_name": f"{t} fund", "period_end": q[0],
                "net_assets": q[1], "months": [list(m) for m in q[2]]}
    monkeypatch.setattr(ff, "_filing_flows", flows)


def test_net_flow_is_sales_plus_reinvestment_less_redemptions_scaled_by_net_assets(monkeypatch):
    _fake_funds(monkeypatch, {"ITA": ("2020-09-30", 2.0e9, [(0, 0, 100e6), (20e6, 0, 120e6), (25e6, 5e6, 130e6)])})
    flow, prov = ff.fund_flow_on("ITA", "2021-02-11")
    assert prov == ff.PROV_REAL and flow is not None
    assert flow.monthly_net == [-100e6, -100e6, -100e6] and flow.quarter_net == -300e6
    assert flow.quarter_pct == pytest.approx(-15.0)
    text = ff.describe(flow)
    assert "net flow -300.0M USD over the quarter to 2020-09-30 (-15.0% of its net assets" in text
    assert "SEC Form N-PORT filed 2020-11-25, the latest public by the date" in text


def test_a_redemption_is_money_going_out_whatever_sign_the_filer_gives_it(monkeypatch):
    """Item B.6 asks for totals. Global X, U.S. Global and (in 2019) VanEck
    enter redemptions as negative numbers; until 2026-10-16 those counted as
    money coming in (URA's August 2019: -4.35M redeemed read as +4.35M)."""
    assert ff.month_net_flow(0.0, 0.0, -4.35e6) == ff.month_net_flow(0.0, 0.0, 4.35e6) == -4.35e6
    assert ff.month_net_flow(10e6, 1e6, -4e6) == 7e6
    _fake_funds(monkeypatch, {"URA": ("2019-10-31", 187.6e6, [(0, 0, -4.35e6), (0, 0, 0), (0, 0, -7.41e6)])})
    flow, prov = ff.fund_flow_on("URA", "2020-01-10")
    assert prov == ff.PROV_REAL and flow is not None
    assert flow.monthly_net == [-4.35e6, 0.0, -7.41e6] and flow.quarter_net < 0


def test_a_negative_amount_sold_leaves_the_quarter_unread_and_no_older_one_stands_in(monkeypatch):
    assert ff.month_net_flow(-16.87e6, 0.0, -2.68e6) is None
    assert ff.month_net_flow(1e6, -1.0, 0.0) is None
    _fake_funds(monkeypatch, {"URA": ("2020-04-30", 145.8e6, [(0, 0, -1.75e6), (0, 0, -12.45e6),
                                                              (-16.87e6, 0, -2.68e6)])})
    assert ff.fund_flow_on("URA", "2020-06-30") == (None, ff.PROV_NEGATIVE_SALES)


def test_a_fund_is_ranked_among_the_others_by_flow_intensity(monkeypatch):
    _fake_funds(monkeypatch, {
        "ITA": ("2020-09-30", 1e9, [(0, 0, 50e6)] * 3),        # -15%
        "XLI": ("2020-09-30", 1e9, [(60e6, 0, 0)] * 3),        # +18%
        "XLK": ("2020-09-30", 1e9, [(0, 0, 0)] * 3),           # 0%
        "EXH4.DE": None,                                        # no N-PORT read
    })
    rank, ranked = ff.flow_rank("ITA", ["XLI", "XLK", "EXH4.DE"], "2021-02-11")
    assert [f.ticker for f in ranked] == ["XLI", "XLK", "ITA"] and rank == 3


def _feed(dates):
    return "<feed>" + "".join(f"<entry><filing-date>{d}</filing-date><filing-href>idx/{d}</filing-href></entry>"
                              for d in dates) + "</feed>"


def test_the_series_list_is_read_whole_once_and_the_date_applied_here(monkeypatch, tmp_path):
    """EDGAR's own date filter answers a repeated query for a series from an
    earlier answer, whatever date is asked (2026-10-15), so the series' whole
    list is read, page by page, and the date applied here."""
    pages = {0: ["2021-02-26", "2020-11-25"], 2: ["2020-08-27"]}
    asked = []

    def get(url):
        assert "dateb" not in url
        start = int(re.search(r"start=(\d+)", url).group(1))
        asked.append(start)
        return _feed(pages.get(start, []))
    monkeypatch.setattr(ff, "_cache_dir", lambda: str(tmp_path))
    monkeypatch.setattr(ff._FEED_LIMITER, "wait", lambda: None)
    monkeypatch.setattr(ff, "_FEED_PAGE", 2)
    monkeypatch.setattr(ff, "_get", get)
    monkeypatch.setattr(ff, "date", type("_Today", (), {"today": staticmethod(lambda: datetime.date(2026, 10, 15))}))
    assert ff._filings_before("S1", "2021-02-11") == [("2020-11-25", "idx/2020-11-25"), ("2020-08-27", "idx/2020-08-27")]
    assert asked == [0, 2]
    assert ff._filings_before("S1", "2020-09-30") == [("2020-08-27", "idx/2020-08-27")]
    assert asked == [0, 2], "a list read on 2026-10-15 holds every filing before it"
    ff._filings_before("S1", "2026-10-15")
    assert asked == [0, 2, 0, 2], "for the day it was read, or later, it is read again"


def test_a_failed_series_read_is_none_and_is_not_kept(monkeypatch, tmp_path):
    monkeypatch.setattr(ff, "_cache_dir", lambda: str(tmp_path))
    monkeypatch.setattr(ff._FEED_LIMITER, "wait", lambda: None)
    monkeypatch.setattr(ff, "_get", lambda url: None)
    assert ff._filings_before("S1", "2021-02-11") is None
    monkeypatch.setattr(ff, "_get", lambda url: "<html>Request Rate Threshold Exceeded</html>")
    assert ff._filings_before("S1", "2021-02-11") is None
    assert not list(tmp_path.iterdir())


def test_no_fund_no_filing_and_a_failed_read_say_which(monkeypatch):
    monkeypatch.setattr(ff, "fund_series", lambda t: None)
    assert ff.fund_flow_on("EXH4.DE", "2021-02-11") == (None, ff.PROV_NO_FUND)
    monkeypatch.setattr(ff, "fund_series", lambda t: (1, "S1"))
    monkeypatch.setattr(ff, "_filings_before", lambda sid, d: [])
    assert ff.fund_flow_on("URA", "2019-12-01") == (None, ff.PROV_NO_FILING)
    monkeypatch.setattr(ff, "_filings_before", lambda sid, d: None)
    assert ff.fund_flow_on("URA", "2019-12-01") == (None, ff.PROV_FETCH_FAILED)


def test_factor3_reads_the_fund_flows_and_calls_the_price_return_a_price_return():
    from src.workflows.macro import evaluate_factor_3_money_flows
    from tests.measured_fixtures import measured_market, measured_macro
    from tests.measuring_router import MeasuringRouter, _StubDossier
    market = measured_market(ticker="XYZ", sector="Industrials", sector_etf_ticker="ITA",
                             industry_fund_flow_fact="ITA (fund): net flow -367.2M USD over the quarter to 2020-09-30",
                             industry_fund_flow_provenance=ff.PROV_REAL)
    router = MeasuringRouter()
    evaluate_factor_3_money_flows(market, measured_macro(), router=router, dossier=_StubDossier())
    told = router.measured
    assert "INDUSTRY_FUND_FLOWS (SEC Form N-PORT): ITA (fund): net flow -367.2M USD" in told
    assert "is performance, not a flow" in told
    assert "no fund-flow series is wired into this engine" not in told and "RELATIVE_SECTOR_FLOW" not in told


@pytest.mark.live
def test_on_lockheeds_date_its_industry_fund_had_outflows_in_its_latest_public_quarter():
    """The N-PORT public on 2021-02-11 was filed 2020-11-25 for the quarter to
    2020-09-30: ITA's redemptions exceeded its sales in each of the three months."""
    flow, prov = ff.fund_flow_on("ITA", "2021-02-11")
    assert prov == ff.PROV_REAL and flow is not None
    assert flow.filed == "2020-11-25" and flow.period_end == "2020-09-30"
    assert all(m < 0 for m in flow.monthly_net) and flow.quarter_pct == pytest.approx(-14.2, abs=0.1)


@pytest.mark.live
def test_a_filer_that_signs_its_redemptions_is_read_as_outflows():
    """URA's N-PORT for the quarter to 2019-10-31 (filed 2019-12-26) enters
    redemptions of 4.35M and 7.41M as negative numbers. Global X's own fund
    page had 17,731,666 shares outstanding on 2019-08-21 and 17,181,666 on
    2019-11-01 (web.archive.org captures of globalxetfs.com/funds/ura/):
    money left the fund, which the reader used to show as an inflow."""
    flow, prov = ff.fund_flow_on("URA", "2020-01-10")
    assert prov == ff.PROV_REAL and flow is not None and flow.period_end == "2019-10-31"
    assert flow.monthly_net == pytest.approx([-4.35e6, 0.0, -7.41e6], abs=0.01e6)
