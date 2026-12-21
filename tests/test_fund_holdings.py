"""HOMM_ETF_BY_HOLDINGS (2026-10-19): the fund a company's industry is read
through, chosen from the funds' own holdings as SEC Form N-PORT had made them
public on the date (src/dal/fund_holdings.py), in place of the hand-made
industry table. Off by default until measured (Rule 5)."""

import zipfile

import pytest

from src.dal import data_fetcher as dfm
from src.dal import fund_flows, fund_holdings as fh
from src.dal.models import TickerMarketData
from src.workflows.macro import evaluate_factor_3_money_flows, evaluate_factor_4_correlations
from tests.measured_fixtures import measured_macro, measured_market
from tests.measuring_router import MeasuringRouter, _StubDossier

DATE = "2021-02-11"
COMPANY, MEMBER_A, MEMBER_B, OTHER, FOREIGN = "111111111", "222222222", "333333333", "999999999", "G44444444"

# accession: (series id, series name, filed, form, report date, net assets)
_FILINGS = {
    "A1": ("S1", "Industry Fund", "25-NOV-2020", "NPORT-P", "30-SEP-2020", "1000"),
    "A1L": ("S1", "Industry Fund", "20-FEB-2021", "NPORT-P", "31-DEC-2020", "1000"),     # after the date
    "A2": ("S2", "Broad Fund", "01-DEC-2020", "NPORT-P", "31-OCT-2020", "5000"),
    "A3": ("S3", "Leveraged Fund", "28-DEC-2020", "NPORT-P", "31-OCT-2020", "100"),
    "A4": ("S4", "Mutual Fund", "28-DEC-2020", "NPORT-P", "31-OCT-2020", "100"),
    "A5": ("S5", "Sector Fund", "19-NOV-2020", "NPORT-P", "30-SEP-2020", "9000"),
    "A6": ("S6", "Amended Fund", "10-DEC-2020", "NPORT-P", "31-OCT-2020", "300"),
    "A6A": ("S6", "Amended Fund", "15-JAN-2021", "NPORT-P/A", "31-OCT-2020", "300"),     # replaces A6
    "A7O": ("S7", "Older Period Fund", "25-AUG-2020", "NPORT-P", "30-JUN-2020", "200"),
    "A7": ("S7", "Older Period Fund", "25-NOV-2020", "NPORT-P", "30-SEP-2020", "200"),
}
# accession: [(issuer, cusip, ticker, percentage, asset category, payoff)]
_HOLDINGS = {
    "A1": [("Example Widgets Corp", COMPANY, "EXW US", "10", "EC", "Long"),
           ("Member A Inc", MEMBER_A, "MEMA", "40", "EC", "Long"),
           ("Member B Co", MEMBER_B, "", "30", "EC", "Long"),
           ("Other Co", OTHER, "", "19.8", "EC", "Long")],
    "A1L": [("Other Co", OTHER, "", "99.9", "EC", "Long")],
    "A2": [("EXAMPLE WIDGETS CORPORATION", COMPANY, "", "1", "EC", "Long"),
           ("Member A Inc", MEMBER_A, "MEMA", "2", "EC", "Long"),
           ("Member B Co", MEMBER_B, "MEMB", "1", "EC", "Long"),
           ("Other Co", OTHER, "", "95.5", "EC", "Long"),
           ("Some Bond", "888888888", "", "0.4", "DBT", "Long")],
    "A3": [("Example Widgets Corp", COMPANY, "EXW", "20", "EC", "Long"),
           ("Member A Inc", MEMBER_A, "MEMA", "30", "EC", "Long"),
           ("Member B Co", MEMBER_B, "MEMB", "25", "EC", "Long"),
           ("Total return swap", "", "", "1.5", "DE", "N/A")],
    "A4": [("Example Widgets Corp", COMPANY, "EXW", "5", "EC", "Long"),
           ("Member A Inc", MEMBER_A, "MEMA", "50", "EC", "Long"),
           ("Member B Co", MEMBER_B, "MEMB", "44", "EC", "Long")],
    "A5": [("Member A Inc", MEMBER_A, "MEMA", "5", "EC", "Long"),
           ("Member B Co", MEMBER_B, "MEMB", "5", "EC", "Long"),
           ("Other Co", OTHER, "", "89.9", "EC", "Long")],
    "A6": [("Example Widgets Corp", COMPANY, "EXW", "5", "EC", "Long"),
           ("Member A Inc", MEMBER_A, "MEMA", "80", "EC", "Long"),
           ("Other Co", OTHER, "", "14.9", "EC", "Long")],
    "A6A": [("Example Widgets Corp", COMPANY, "EXW", "5", "EC", "Long"),
            ("Member A Inc", MEMBER_A, "MEMA", "10", "EC", "Long"),
            ("Other Co", OTHER, "", "84.9", "EC", "Long")],
    "A7O": [("Example Widgets Corp", COMPANY, "EXW", "1", "EC", "Long"),
            ("Member A Inc", MEMBER_A, "MEMA", "95", "EC", "Long"),
            ("Other Co", OTHER, "", "3.9", "EC", "Long")],
    "A7": [("Example Widgets Corp", COMPANY, "EXW", "1", "EC", "Long"),
           ("Member A Inc", MEMBER_A, "MEMA", "3", "EC", "Long"),
           ("A foreign company", FOREIGN, "MEMA", "1", "EC", "Long"),   # the same local ticker, held once
           ("Other Co", OTHER, "", "94.9", "EC", "Long")],
}
_ETFS = {"S1": "INDY", "S2": "BRD", "S3": "LEV", "S5": "SECT", "S6": "AMND", "S7": "OLDP"}   # S4: a mutual fund


def _data_set(tmp_path):
    """A quarter's data set in SEC's layout (tab-separated, its column names)."""
    sub = ["ACCESSION_NUMBER\tFILING_DATE\tFILE_NUM\tSUB_TYPE\tREPORT_ENDING_PERIOD\tREPORT_DATE\tIS_LAST_FILING"]
    info = ["ACCESSION_NUMBER\tSERIES_NAME\tSERIES_ID\tSERIES_LEI\tTOTAL_ASSETS\tNET_ASSETS"]
    hold = ["ACCESSION_NUMBER\tHOLDING_ID\tISSUER_NAME\tISSUER_LEI\tISSUER_TITLE\tISSUER_CUSIP\tBALANCE\tPERCENTAGE"
            "\tPAYOFF_PROFILE\tASSET_CAT\tDERIVATIVE_CAT"]
    ids = ["HOLDING_ID\tIDENTIFIERS_ID\tIDENTIFIER_ISIN\tIDENTIFIER_TICKER\tOTHER_IDENTIFIER\tOTHER_IDENTIFIER_DESC"]
    hid = 0
    for acc, (sid, name, filed, form, period, na) in _FILINGS.items():
        sub.append(f"{acc}\t{filed}\t811-1\t{form}\t31-DEC-2021\t{period}\tN")
        info.append(f"{acc}\t{name}\t{sid}\t\t{na}\t{na}")
        for issuer, cusip, ticker, pct, cat, payoff in _HOLDINGS[acc]:
            hid += 1
            hold.append(f"{acc}\t{hid}\t{issuer}\t\t\t{cusip}\t1\t{pct}\t{payoff}\t{cat}\t{'SWP' if cat == 'DE' else ''}")
            if ticker:
                ids.append(f"{hid}\t{hid + 1000}\t\t{ticker}\t\t")
    path = tmp_path / "2021q1_nport.zip"
    with zipfile.ZipFile(path, "w") as zf:
        for name, rows in (("SUBMISSION", sub), ("FUND_REPORTED_INFO", info), ("FUND_REPORTED_HOLDING", hold),
                           ("IDENTIFIERS", ids)):
            zf.writestr(f"{name}.tsv", "\n".join(rows) + "\n")
    funds, holdings = str(tmp_path / "f.parquet"), str(tmp_path / "h.parquet")
    fh.build_tables(str(path), funds, holdings)
    return funds, holdings


@pytest.fixture
def data_set(tmp_path, monkeypatch):
    tables = _data_set(tmp_path)
    monkeypatch.setattr(fh, "_sets_for", lambda day: ([tables], [(2020, 4), (2021, 1)]))
    monkeypatch.setattr(fund_flows, "exchange_traded_symbols", lambda: dict(_ETFS))
    return tables


def test_the_tables_keep_long_common_stock_with_name_and_ticker_as_compared(tmp_path):
    import duckdb
    funds, holdings = _data_set(tmp_path)
    rows = duckdb.sql(f"select * from read_parquet('{holdings}') where acc = 'A2' order by pct").fetchall()
    assert [r[2] for r in rows] == [MEMBER_B, COMPANY, MEMBER_A, OTHER]          # the bond is not kept
    assert {r[1] for r in rows if r[2] == COMPANY} == {"example widgets"}
    keys = {r[0] for r in duckdb.sql(f"select ticker from read_parquet('{holdings}') where acc = 'A1'").fetchall()}
    assert "EXW" in keys                                                           # "EXW US" -> "EXW"
    forms = dict(duckdb.sql(f"select acc, sub_type from read_parquet('{funds}')").fetchall())
    assert forms["A6A"] == "NPORT-P/A" and len(forms) == len(_FILINGS)


def test_the_fund_most_invested_in_the_industry_holding_the_company_is_chosen(data_set):
    r = fh.rank("Example Widgets Corporation", "EXW", ["MEMA", "MEMB", "EXW"], "SECT", DATE)
    assert r.provenance == fh.PROV_REAL
    assert [c.ticker for c in r.funds] == ["INDY"]
    best = r.funds[0]
    assert best.industry_pct == pytest.approx(70.0) and best.company_pct == pytest.approx(10.0)
    assert best.filed == "2020-11-25" and best.members_held == 2      # its filing after the date is not read
    assert r.sector is not None and r.sector.industry_pct == pytest.approx(10.0)
    # holding the company: INDY, BRD, AMND and OLDP; the leveraged fund (75% in
    # stocks) and the mutual fund (no exchange-traded class) are no candidates
    assert r.holders == 4 and r.members_found == 2


def test_an_amendment_replaces_its_original_and_the_latest_period_is_read(data_set):
    r = fh.rank("Example Widgets Corporation", "EXW", ["MEMA", "MEMB"], None, DATE)
    shares = {c.ticker: round(c.industry_pct, 1) for c in r.funds}
    assert shares["AMND"] == 10.0          # the amended report, not the 80% of the original
    assert shares["OLDP"] == 3.0           # its September report, not June's 95%; the foreign MEMA line is not a member
    assert "LEV" not in shares and list(shares)[0] == "INDY"


def test_no_fund_beating_the_sector_etf_keeps_the_sector_etf(data_set):
    # Read against INDY as the sector ETF: none of the other three holders
    # holds more of the industry (Member B) than its 30%.
    r = fh.rank("Example Widgets Corporation", "EXW", ["MEMB"], "INDY", DATE)
    assert r.funds == [] and r.sector is not None and r.sector.industry_pct == pytest.approx(30.0)
    line = fh.describe(None, r, "Widgets", "INDY")
    assert line.startswith("INDY (the sector ETF): none of the 3 exchange-traded funds holding the company")


def test_a_company_renamed_since_is_found_by_its_ticker(data_set):
    r = fh.rank("Wholly Different Name Inc", "EXW", ["MEMA", "MEMB"], "SECT", DATE)
    assert [c.ticker for c in r.funds] == ["INDY"]


def test_a_company_no_fund_holds_is_a_named_gap(data_set):
    r = fh.rank("Nobody Holds Me Inc", "NOPE", ["MEMA"], "SECT", DATE)
    assert r.provenance == fh.PROV_NOT_HELD and r.funds == []
    assert "no fund held the company's shares" in fh.describe(None, r, "Widgets", "SECT")


def test_the_description_names_the_measure_the_rivals_and_the_filings(data_set):
    r = fh.rank("Example Widgets Corporation", "EXW", ["MEMA", "MEMB"], "SECT", DATE)
    line = fh.describe(r.funds[0], r, "Widgets", "SECT")
    assert line.startswith("INDY (Industry Fund): 70.0% of its net assets in 2 of the 2 companies Yahoo files "
                           "under its industry, Widgets, that funds held, beside 10.00% in the company")
    assert "the N-PORTs filed in 2020 Q4 and 2021 Q1, to 2021-02-11" in line
    assert "the sector ETF SECT holds 10.0% in them" in line and "next: " not in line


def test_the_quarters_read_are_the_dates_and_the_one_before(monkeypatch):
    asked = []

    def tables(q):
        asked.append(q)
        return None if q == (2020, 4) else ("f", "h")

    monkeypatch.setattr(fh, "quarter_tables", tables)
    assert fh._sets_for("2021-02-11")[1] == [(2020, 3), (2021, 1)]        # the quarter before is not out: one more
    assert asked == [(2021, 1), (2020, 4), (2020, 3)]
    asked.clear()
    assert fh._sets_for("2019-12-01")[1] == [(2019, 4)] and asked == [(2019, 4)]   # the data sets begin in 2019 Q4


def test_a_quarter_before_the_data_sets_is_not_asked_for():
    assert fh.quarter_tables((2019, 3)) is None


def test_an_exchange_traded_class_has_a_symbol_of_at_most_four_letters(monkeypatch):
    monkeypatch.setattr(fund_flows, "_fund_tickers", lambda: {
        "ITA": (1, "S1"), "VDE": (2, "S2"), "VENAX": (2, "S2"), "FSDAX": (3, "S3"), "XLI": (4, "S4")})
    assert fund_flows.exchange_traded_symbols() == {"S1": "ITA", "S2": "VDE", "S4": "XLI"}


# -- the data layer --------------------------------------------------------
def _market(**kw) -> TickerMarketData:
    base = dict(ticker="EXW", listing_id="EXW:XNYS", company_name="Example Widgets Corporation",
                sector="Industrials", industry="Widgets", sector_industry_provenance="YAHOO",
                sector_etf_ticker="MAPD", sector_etf_scope="INDUSTRY", sector_etf_1y_return=5.0,
                sector_etf_1y_return_provenance="YAHOO_PRICE_HISTORY")
    base.update(kw)
    return TickerMarketData(**base)


def test_zero_turns_it_off_and_the_record_is_unchanged(monkeypatch):
    monkeypatch.setenv(fh.ENV, "0")
    assert not fh.enabled()
    monkeypatch.delenv(fh.ENV, raising=False)
    assert fh.enabled(), "on by default since 2026-10-23"
    monkeypatch.setenv(fh.ENV, "0")
    m = _market()
    assert dfm.DataFetcher().with_comparison_fund(m, "EXW:XNYS", DATE) is m


def test_on_a_european_listing_keeps_its_regions_sector_fund(monkeypatch):
    monkeypatch.setenv(fh.ENV, "1")
    m = _market(ticker="EXW.DE", listing_id="EXW:XETR")
    assert dfm.DataFetcher().with_comparison_fund(m, "EXW:XETR", DATE) is m


def _on(monkeypatch, ranking):
    monkeypatch.setenv(fh.ENV, "1")
    monkeypatch.setattr("src.dal.peer_discovery.industry_members", lambda industry: ["MEMA", "MEMB"])
    monkeypatch.setattr(fh, "rank", lambda *a: ranking)
    monkeypatch.setattr(dfm, "_etf_history_reaches_back", lambda etf, d, days: etf != "YOUNG")
    measured = []
    monkeypatch.setattr(dfm, "_comparison_fund_measures",
                        lambda etf, d: measured.append(etf) or {"sector_etf_1y_return": 7.5,
                                                                "sector_etf_1y_return_provenance": "MEASURED"})
    return dfm.DataFetcher().with_comparison_fund(_market(), "EXW:XNYS", DATE), measured


def _choice(ticker, pct):
    return fh.FundChoice(ticker, f"{ticker} Fund", "2020-11-25", "2020-09-30", 1e9, pct, 1.0, 3, False)


def test_on_the_fund_chosen_is_measured_again(monkeypatch):
    ranking = fh.Ranking([_choice("YOUNG", 80.0), _choice("INDY", 70.0)], None, 5, 9, "the N-PORTs filed", fh.PROV_REAL)
    m, measured = _on(monkeypatch, ranking)
    assert (m.sector_etf_ticker, m.sector_etf_scope) == ("INDY", "INDUSTRY")   # the fund without five years skipped
    assert measured == ["INDY"] and m.sector_etf_1y_return == 7.5
    assert m.comparison_fund_provenance == fh.PROV_REAL and m.comparison_fund_basis.startswith("INDY (INDY Fund)")


def test_on_with_no_fund_beating_it_the_sector_etf_is_read(monkeypatch):
    ranking = fh.Ranking([], None, 5, 9, "the N-PORTs filed", fh.PROV_REAL)
    m, measured = _on(monkeypatch, ranking)
    assert (m.sector_etf_ticker, m.sector_etf_scope) == ("XLI", "SECTOR") and measured == ["XLI"]
    assert m.comparison_fund_provenance == fh.PROV_SECTOR and m.comparison_fund_basis.startswith("XLI (the sector ETF)")


# -- what Factors 3 and 4 are told -----------------------------------------
def _told(monkeypatch, step, switch, basis):
    if switch:
        monkeypatch.setenv(fh.ENV, "1")
    else:
        monkeypatch.setenv(fh.ENV, "0")
    router = MeasuringRouter()
    market = measured_market(ticker="XYZ", sector="Industrials", sector_etf_ticker="INDY", sector_etf_scope="INDUSTRY",
                             comparison_fund_basis=basis)
    step(market, measured_macro(), router=router, dossier=_StubDossier(analysis_date=DATE))
    return router.measured


@pytest.mark.parametrize("step", [evaluate_factor_3_money_flows, evaluate_factor_4_correlations])
def test_off_the_steps_are_asked_as_before(monkeypatch, step):
    told = _told(monkeypatch, step, False, None)
    assert "COMPARISON_FUND" not in told
    if step is evaluate_factor_3_money_flows:
        assert "rank among the sector and industry ETFs this engine maps" in told


@pytest.mark.parametrize("step", [evaluate_factor_3_money_flows, evaluate_factor_4_correlations])
def test_on_the_steps_are_told_how_the_fund_was_chosen(monkeypatch, step):
    told = _told(monkeypatch, step, True, "INDY (Industry Fund): 70.0% of its net assets in 2 of the 2 companies")
    assert "COMPARISON_FUND (chosen from the funds' holdings): INDY (Industry Fund): 70.0%" in told
    if step is evaluate_factor_3_money_flows:
        assert "rank among the US sector ETFs" in told and "this engine maps" not in told


# -- the filings themselves -------------------------------------------------
@pytest.mark.live
def test_on_a_case_date_the_rule_reads_the_public_filings():
    from src.dal.peer_discovery import industry_members
    r = fh.rank("Lockheed Martin Corporation", "LMT", industry_members("Aerospace & Defense"), "XLI", "2021-02-11")
    assert r.provenance == fh.PROV_REAL and r.funds and r.funds[0].ticker == "ITA"
    assert all(c.filed <= "2021-02-11" for c in r.funds)
    assert "DFEN" not in {c.ticker for c in r.funds}         # a 3x fund: about 75% of its net assets in stocks
    assert r.sector is not None and r.sector.ticker == "XLI" and r.funds[0].industry_pct > r.sector.industry_pct


@pytest.mark.live
def test_on_the_data_layer_measures_the_chosen_fund(monkeypatch):
    monkeypatch.setenv(fh.ENV, "1")
    f = dfm.DataFetcher()
    m = f.fetch_market_data("ATEC:XNAS", as_of_date="2021-10-20")
    chosen = f.with_comparison_fund(m, "ATEC:XNAS", "2021-10-20")
    assert chosen.comparison_fund_provenance in (fh.PROV_REAL, fh.PROV_SECTOR)
    assert chosen.comparison_fund_basis and chosen.comparison_fund_basis.startswith(chosen.sector_etf_ticker or "")
    if chosen.sector_etf_ticker != m.sector_etf_ticker:
        assert chosen.sector_etf_1y_return_provenance == "YAHOO_PRICE_HISTORY"
        assert chosen.sector_etf_1y_return != m.sector_etf_1y_return
