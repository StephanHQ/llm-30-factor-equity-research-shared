"""The two valuation inputs that misled the Lockheed analysis (2026-10-07).

1. The peer median P/E came from a hand-typed sector list -- for Lockheed,
   Honeywell, GE, Caterpillar, Union Pacific and Raytheon -- and since three of
   them had no P/E on the day, from a machinery maker and a railroad (29.6x,
   where the defense primes traded near 15x). Two causes: the sector list
   where an industry list exists, and a P/E history that dropped every day
   whose earnings were filed before ANY later split, so GE's and Honeywell's
   later spin-offs (which Yahoo records as splits) erased their history.

2. The DCF discounted at a cost of equity built on a fixed 5% equity risk
   premium -- 5.66% for Lockheed in February 2021, beside a 1.16% ten-year
   yield -- and valued the company at nearly three times its price. Homm's
   CAPM appendix measures the premium instead: the index's historical
   average return less the risk-free yield (course-pdf-11 S6.1).
"""
import pandas as pd
import pytest

from src.dal import data_fetcher as df_mod
from src.dal import fundamentals_history as fh
from src.dal import industry_momentum
from src.dal import macro_regime as mr


# ---------------------------------------------------------------------------
# The market risk premium, measured as Homm defines it
# ---------------------------------------------------------------------------
_INDEX = {"annual_return": 0.0982, "months": 1800, "first": "1871-02-01", "through": "2021-01-01"}


@pytest.fixture
def _feb_2021(monkeypatch):
    monkeypatch.setattr(fh, "get_point_in_time_risk_free_rate", lambda as_of_date: 0.0116)
    monkeypatch.setattr(mr, "get_point_in_time_index_average_return", lambda as_of_date: dict(_INDEX))


def test_the_cost_of_equity_rests_on_the_index_history_not_on_a_fixed_premium(_feb_2021):
    d = fh.estimate_point_in_time_wacc_detail(beta=0.90, total_debt=12.169e9, market_cap=94.62e9,
                                              as_of_date="2021-02-11", interest_expense=0.5915e9, tax_rate=0.164)
    assert d is not None
    assert d["market_risk_premium"] == pytest.approx(0.0982 - 0.0116)
    assert d["cost_of_equity"] == pytest.approx(0.0116 + 0.90 * (0.0982 - 0.0116))
    e_w = 94.62 / (94.62 + 12.169)
    assert d["wacc_pct"] == pytest.approx(round((e_w * d["cost_of_equity"]
                                                 + (1 - e_w) * (0.5915 / 12.169) * (1 - 0.164)) * 100, 2))
    assert 8.0 < d["wacc_pct"] < 8.8, "a fixed 5% premium put it at 5.46%"
    assert "course-pdf-11 S6.1" in d["basis"] and "1871-02 to 2021-01" in d["basis"]
    assert fh.estimate_point_in_time_wacc(beta=0.90, total_debt=12.169e9, market_cap=94.62e9,
                                          as_of_date="2021-02-11", interest_expense=0.5915e9,
                                          tax_rate=0.164) == d["wacc_pct"]


def test_the_required_return_is_never_below_the_ten_year_yield(_feb_2021):
    """His floor (course-pdf-11 S2): at least the yield of ten-year Treasuries."""
    d = fh.estimate_point_in_time_wacc_detail(beta=-0.4, total_debt=0.0, market_cap=None, as_of_date="2021-02-11")
    assert d is not None and d["cost_of_equity"] == 0.0116 and "floored at the 10-year yield" in d["basis"]


def test_no_index_history_means_no_wacc(monkeypatch):
    monkeypatch.setattr(fh, "get_point_in_time_risk_free_rate", lambda as_of_date: 0.0116)
    monkeypatch.setattr(mr, "get_point_in_time_index_average_return", lambda as_of_date: None)
    assert fh.estimate_point_in_time_wacc(beta=1.0, total_debt=0.0, market_cap=None, as_of_date="2021-02-11") is None


# ---------------------------------------------------------------------------
# What a missing WACC or DCF lacked, and the tax rate after a loss (2026-10-16)
# ---------------------------------------------------------------------------
def test_a_missing_wacc_input_is_named_and_a_statutory_tax_rate_is_named_in_the_basis(_feb_2021):
    base = dict(beta=0.9, total_debt=1e9, market_cap=9e9, as_of_date="2021-02-11", interest_expense=4e7,
                tax_rate=0.269)
    for missing, said in (("beta", "no beta was measured"), ("total_debt", "total debt was not measured"),
                          ("market_cap", "no market value of equity"),
                          ("interest_expense", "no interest expense was measured (the cost of debt)"),
                          ("tax_rate", "no tax rate was measured for its tax shield")):
        detail, why = fh.wacc_detail_or_reason(**{**base, missing: None})
        assert detail is None and said in why, missing
    detail, why = fh.wacc_detail_or_reason(**base)
    assert detail is not None and why == "" and "less tax at 26.9%; weights" in detail["basis"]
    detail, _ = fh.wacc_detail_or_reason(**base, tax_basis="the statutory rate its tax note states")
    assert detail is not None and "less tax at 26.9% (the statutory rate its tax note states); weights" in detail["basis"]
    assert fh.estimate_point_in_time_wacc_detail(**base) == fh.wacc_detail_or_reason(**base)[0]


class _TaxNote:
    """A filer whose tax note tags only the statutory rate."""
    def __init__(self, fact):
        self.fact = fact

    def __call__(self):
        return self

    def find_annual_fact(self, ticker, concepts, as_of_year=None, required_end_date=None, as_of_date=None):
        if self.fact and set(concepts) & {"EffectiveIncomeTaxRateReconciliationAtFederalStatutoryIncomeTaxRate",
                                          "ApplicableTaxRate"}:
            return {**self.fact, "end": required_end_date}
        return None


def test_the_tax_rate_is_the_effective_one_else_the_statutory_rate_its_tax_note_states(monkeypatch):
    """His tc is the corporate tax rate; the annual report's notes give it
    (course-pdf-11 p.9). After a tax recovery or a loss the effective rate
    is no rate at all, and the filer got no WACC and no DCF."""
    monkeypatch.setattr(fh, "_effective_tax_rate_or_reason", lambda t, d: (0.164, "", "2020-12-31"))
    assert fh.compute_point_in_time_tax_rate("XYZ", "2021-02-11") == (0.164, "")
    monkeypatch.setattr(fh, "_effective_tax_rate_or_reason", lambda t, d: (None, "a net tax benefit", "2018-12-31"))
    monkeypatch.setattr(fh, "SECEDGARFetcher", _TaxNote({"val": 0.269, "_concept": "ApplicableTaxRate",
                                                         "form": "40-F", "filed": "2019-03-29"}))
    rate, basis = fh.compute_point_in_time_tax_rate("XYZ", "2019-12-01")
    assert rate == 0.269
    assert basis == ("the statutory rate its tax note states for the fiscal year to 2018-12-31 (ApplicableTaxRate, "
                     "40-F filed 2019-03-29); no effective rate for that year: a net tax benefit")
    monkeypatch.setattr(fh, "SECEDGARFetcher", _TaxNote(None))
    rate, basis = fh.compute_point_in_time_tax_rate("XYZ", "2019-12-01")
    assert rate is None and "no statutory rate is tagged" in basis and "(a net tax benefit)" in basis
    monkeypatch.setattr(fh, "_effective_tax_rate_or_reason", lambda t, d: (None, "no fiscal year's revenue", None))
    assert fh.compute_point_in_time_tax_rate("XYZ", "2019-12-01") == (None, "no tax rate: no fiscal year's revenue")


def _measured_statements(**over):
    from src.dal.models import FinancialStatementData
    m = "SEC_EDGAR_XBRL"
    kw = dict(fundamentals_data_provenance=m, total_revenue=1000e6, wacc_pct=8.0, wacc_pct_provenance="CAPM_MARKET_WEIGHTS",
              total_debt=200e6, total_debt_provenance=m, cash_and_equivalents=50e6, cash_and_equivalents_provenance=m,
              gross_margin_pct=None, gross_profit_provenance="UNAVAILABLE", working_capital=80e6,
              current_ratio_provenance=m, capital_expenditures=-30e6, ebitda=150e6, ebit=110e6,
              operating_margin_pct=11.0, operating_working_capital=60e6, operating_working_capital_provenance=m,
              amounts_currency="USD")
    kw.update(over)
    return FinancialStatementData(**kw)


def test_the_dcf_names_the_first_input_it_lacks_and_no_longer_needs_a_gross_margin(monkeypatch):
    from src.analytics import target_price as tp
    monkeypatch.setattr(fh, "compute_point_in_time_tax_rate", lambda t, d: (0.269, "the statutory rate its tax note states"))
    monkeypatch.setattr(fh, "compute_point_in_time_revenue_cagr", lambda t, d: -7.25)
    monkeypatch.setattr(tp, "_cycle_normalized_ebit_margin", lambda fin: 11.0)
    inputs, why = tp.dcf_operating_inputs_or_reason("XYZ", "2019-12-01", _measured_statements())
    assert why == "" and inputs is not None
    assert inputs["base_gross_margin_pct"] is None, "display only: it gated the whole DCF until 2026-10-16"
    assert inputs["effective_tax_rate_pct"] == pytest.approx(26.9)
    assert inputs["tax_basis"] == "the statutory rate its tax note states"
    for over, said in (
            (dict(wacc_pct=None, wacc_pct_provenance="UNAVAILABLE",
                  wacc_unavailable_reason="the company has debt but no tax rate was measured for its tax shield"),
             "no WACC: the company has debt but no tax rate was measured for its tax shield"),
            (dict(ebitda=None), "EBITDA was not measured"),
            (dict(ebitda=None, capital_expenditures=None), "capital expenditure and EBITDA were not measured"),
            (dict(ebitda=100e6), "EBITDA was measured below EBIT"),
            (dict(total_debt=None), "total debt was not measured")):
        inputs, why = tp.dcf_operating_inputs_or_reason("XYZ", "2019-12-01", _measured_statements(**over))
        assert inputs is None and why.startswith(said), (over, why)
    monkeypatch.setattr(fh, "compute_point_in_time_tax_rate", lambda t, d: (None, "no tax rate: a pre-tax loss"))
    assert tp.dcf_operating_inputs_or_reason("XYZ", "2019-12-01", _measured_statements()) == \
        (None, "no tax rate: a pre-tax loss")


def test_the_dcf_projects_operating_working_capital_and_nets_short_term_investments(monkeypatch):
    """Current assets less current liabilities kept cash and current debt in
    the DCF's working capital (2026-10-17); the bridge deducted cash alone."""
    from src.analytics import target_price as tp
    monkeypatch.setattr(fh, "compute_point_in_time_tax_rate", lambda t, d: (0.21, ""))
    monkeypatch.setattr(fh, "compute_point_in_time_revenue_cagr", lambda t, d: 3.0)
    monkeypatch.setattr(tp, "_cycle_normalized_ebit_margin", lambda fin: 11.0)
    inputs, _ = tp.dcf_operating_inputs_or_reason("XYZ", "2021-02-11", _measured_statements())
    assert inputs is not None
    assert inputs["nwc_change_to_revenue_pct"] == pytest.approx(6.0), "operating 60m, not the 80m of CA - CL"
    assert inputs["cash_and_equivalents"] == 50e6
    assert "(no short-term investments tagged at its date)" in inputs["bridge_basis"]
    # The terminal capex floor: all of D&A (EBITDA 150m - EBIT 110m) without a tagged amortization.
    assert inputs["terminal_capex_floor_pct"] == pytest.approx(4.0)
    assert inputs["terminal_capex_floor_basis"] == "its D&A in full (no amortization of intangibles is tagged)"
    amortizing = _measured_statements(amortization_of_intangibles=25e6,
                                      amortization_of_intangibles_provenance="SEC_EDGAR_XBRL")
    inputs, _ = tp.dcf_operating_inputs_or_reason("XYZ", "2021-02-11", amortizing)
    assert inputs is not None and inputs["terminal_capex_floor_pct"] == pytest.approx(1.5)
    with_sti = _measured_statements(short_term_investments=30e6, short_term_investments_provenance="SEC_EDGAR_XBRL")
    inputs, _ = tp.dcf_operating_inputs_or_reason("XYZ", "2021-02-11", with_sti)
    assert inputs is not None and inputs["cash_and_equivalents"] == 80e6
    assert inputs["bridge_basis"] == "debt USD 200m less cash USD 50m and short-term investments USD 30m"
    no_wc = _measured_statements(operating_working_capital=None, operating_working_capital_provenance="UNAVAILABLE",
                                 operating_working_capital_basis="the part of its debt due within a year is not stated at 2020-12-31")
    assert tp.dcf_operating_inputs_or_reason("XYZ", "2021-02-11", no_wc) == (
        None, "operating working capital was not measured: the part of its debt due within a year is not stated "
              "at 2020-12-31")


def test_the_dossier_says_why_there_is_no_wacc():
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import MacroEconomicData, TickerMarketData
    from src.dal.sec_text_fetcher import SECFilingSections
    fin = _measured_statements(wacc_pct=None, wacc_pct_provenance="UNAVAILABLE",
                               wacc_unavailable_reason="no beta was measured from the price history to the date")
    text = CompanyContextDossier(
        ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None, analysis_date="2021-01-04",
        market=TickerMarketData(ticker="XYZ", company_name="XYZ Corp"), macro=MacroEconomicData(), financials=fin,
        archetype=None, sec_filing_sections=SECFilingSections(ticker="XYZ")).format_dossier_text()
    assert "WACC basis: not computed: no beta was measured from the price history to the date" in text


def _shiller_frame(months: int, start_year: int = 2000) -> pd.DataFrame:
    rows = []
    price = 100.0
    for i in range(months):
        y, m = start_year + i // 12, i % 12 + 1
        rows.append({"Date": float(f"{y}.{m:02d}"), "P": price, "D": 12.0, "CAPE": 20.0})
        price *= 1.01
    return pd.DataFrame(rows)


def test_the_index_average_uses_only_months_that_had_ended(monkeypatch):
    """Each monthly price is that month's average, knowable once it ends --
    the CAPE's own rule."""
    monkeypatch.setattr(mr, "_shiller_return_cache", None)
    monkeypatch.setattr(mr, "_fetch_shiller_frame", lambda: _shiller_frame(140))
    series = mr.fetch_shiller_total_return_series()
    # price +1% a month, dividend 12/12 = 1.0 on a price near 100: ~2% a month
    first = series["2000-02-01"]
    assert first == pytest.approx((101.0 + 1.0) / 100.0 - 1.0)
    r = mr.get_point_in_time_index_average_return("2010-06-15")
    assert r is not None and r["through"] == "2010-05-01", "June 2010 had not ended on 2010-06-15"
    assert r["first"] == "2000-02-01" and r["months"] == 124
    assert r["annual_return"] == pytest.approx(
        sum(v for k, v in series.items() if k <= "2010-05-01") / 124 * 12)
    assert mr.get_point_in_time_index_average_return("2009-06-15") is None, "fewer than ten years is no history"


def test_a_failed_shiller_download_is_not_kept(monkeypatch):
    monkeypatch.setattr(mr, "_shiller_frame_cache", None)
    monkeypatch.setattr(mr, "_shiller_return_cache", None)

    def _raise(*a, **k):
        raise ConnectionError("simulated")
    monkeypatch.setattr(mr.http_breaker, "get", _raise)
    assert mr.fetch_shiller_total_return_series() == {}
    assert mr._shiller_frame_cache is None and mr._shiller_return_cache is None


# ---------------------------------------------------------------------------
# Per-share figures on the price history's split basis
# ---------------------------------------------------------------------------
_GE = [("2021-08-02", 0.125), ("2023-01-04", 1.281), ("2024-04-02", 1.253)]


def test_a_filed_figure_is_divided_by_the_splits_between_its_filing_and_the_price_basis():
    assert fh._split_factor(_GE, "2021-02-01", "2026-10-01") == pytest.approx(0.125 * 1.281 * 1.253)
    assert fh._split_factor(_GE, "2023-06-01", "2026-10-01") == pytest.approx(1.253)
    assert fh._split_factor(_GE, "2021-02-01", "2022-01-01") == pytest.approx(0.125), \
        "a split after the price history was fetched is not in its prices"
    assert fh._per_share_on_price_basis([("2020-12-31", "2021-02-12", 0.65)], _GE, "2026-10-01") == \
        [("2020-12-31", "2021-02-12", pytest.approx(0.65 / (0.125 * 1.281 * 1.253)))]


def test_a_pe_before_a_later_split_is_the_pe_the_market_saw(monkeypatch):
    """EPS 4.00 filed before a 2-for-1 split; the stored close of 50.00 on
    2021-01-15 is the actual 100.00 halved by the split adjustment. The P/E
    that day was 25. It used to be dropped: the split came after the filing."""
    facts = {"facts": {"us-gaap": {"EarningsPerShareDiluted": {"units": {"USD/shares": [
        {"val": 4.0, "start": "2019-01-01", "end": "2019-12-31", "filed": "2020-02-01", "fp": "FY",
         "form": "10-K", "fy": 2019},
        {"val": 4.0, "start": "2020-01-01", "end": "2020-12-31", "filed": "2021-01-10", "fp": "FY",
         "form": "10-K", "fy": 2020}]}}}}}
    monkeypatch.setattr(fh.SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: facts)
    monkeypatch.setattr(fh, "_split_history_or_none", lambda ticker: [("2021-03-01", 2.0)])
    monkeypatch.setattr(fh, "_close_rate", lambda currency, day: 1.0)
    days = pd.to_datetime(["2021-01-15", "2021-06-30"])
    prices = pd.DataFrame({"Close": [50.0, 60.0]}, index=days)
    from src.dal import sqlite_cache
    monkeypatch.setattr(sqlite_cache.GLOBAL_DIRECT_FETCHER, "get_or_fetch_history", lambda *a, **k: prices)
    series = fh.compute_trailing_pe_series("T")
    assert series.get("2021-01-15") == pytest.approx(25.0)
    assert series.get("2021-06-30") == pytest.approx(30.0), "after the split: 60 / (4.00 / 2)"


# ---------------------------------------------------------------------------
# The peers
# ---------------------------------------------------------------------------
def test_without_a_listing_and_date_the_peers_are_the_sectors_and_never_the_company_itself():
    """No industry has a hand-made list any more (2026-10-08): the screener's
    path, which has no listing and date to find peers at, reads the sector's."""
    peers, scope, group = industry_momentum.peer_group("Aerospace & Defense", "Industrials", "UNP:XNYS")
    assert scope == "SECTOR" and group == "Industrials"
    assert "UNP:XNYS" not in peers, "a company is not its own peer"
    assert not hasattr(industry_momentum, "INDUSTRY_PEER_TICKERS")


@pytest.mark.live
def test_a_uranium_miner_is_compared_with_uranium_companies_not_oil_majors():
    """Cameco was measured against Exxon, Chevron, ConocoPhillips,
    Schlumberger and EOG; a plant-based dairy maker against Procter & Gamble
    and Walmart; an out-of-home advertiser against Alphabet and Disney. The
    peers found at the date are the industry's, with no list typed for it."""
    for listing, day, industry, sector, peer, sector_peer in (
            ("CCJ:XNYS", "2019-12-01", "Uranium", "Energy", "UEC:XASE", "XOM:XNYS"),
            ("OTLY:XNAS", "2021-08-21", "Packaged Foods", "Consumer Defensive", "GIS:XNYS", "WMT:XNAS"),
            ("SAX:XETR", "2019-05-28", "Advertising Agencies", "Communication Services", "OMC:XNYS",
             "DIS:XNYS")):
        peers, scope, _ = industry_momentum.peer_group(industry, sector, listing.split(":")[0],
                                                       as_of_date=day, listing=listing)
        assert scope == "DISCOVERED", listing
        assert peer in peers and sector_peer not in peers, (listing, peers)


def test_no_held_out_case_company_is_anyones_peer():
    cases = {"LMT", "CCJ", "OTLY", "SAX", "ATEC", "M8G"}
    for sector, peers in df_mod.SECTOR_PEER_TICKERS.items():
        assert not cases & {p.split(":")[0] for p in peers}, sector


def test_a_peer_without_a_current_pe_is_left_out_and_the_basis_names_every_peer(monkeypatch):
    """Boeing's last positive P/E, from January 2020, used to count in a
    February 2021 median."""
    pe = {"NOC": {"2021-02-11": 15.8}, "GD": {"2021-02-10": 14.9}, "BA": {"2020-01-30": 49.8}}
    monkeypatch.setattr(fh, "compute_trailing_pe_series", lambda t: pe.get(t, {}))
    monkeypatch.setattr(fh, "compute_trailing_pb_series", lambda t: {})
    monkeypatch.setattr(fh, "compute_annual_ps_series", lambda t, d: {})
    monkeypatch.setattr(fh, "compute_annual_ev_ebitda_series", lambda t, d: {})
    monkeypatch.setattr(df_mod, "_PEER_MEDIAN_CACHE", {})
    monkeypatch.setattr(industry_momentum, "peer_group", lambda *a, **k: (
        ["NOC:XNYS", "GD:XNYS", "BA:XNYS"], "INDUSTRY", "Aerospace & Defense"))
    r = df_mod._real_peer_medians("Industrials", "2021-02-11", industry="Aerospace & Defense", exclude_ticker="LMT")
    assert r["pe"] == pytest.approx(15.35) and r["pe_provenance"] == fh.PROVENANCE_SEC_XBRL
    assert r["pe_basis"].startswith("industry peers (Aerospace & Defense): NOC 15.8x, GD 14.9x")
    assert "no positive trailing P/E on the day: BA" in r["pe_basis"] and r["pe_basis"].endswith("median of 2")


# ---------------------------------------------------------------------------
# The revenue and share count a multiple rests on
# ---------------------------------------------------------------------------
_EXCL = "RevenueFromContractWithCustomerExcludingAssessedTax"
_INCL = "RevenueFromContractWithCustomerIncludingAssessedTax"


def _filed_revenue(monkeypatch, *rows):
    """Company facts holding annual revenue as (concept, period end, filed,
    accession, value) rows; a fiscal year is the 364 days to its end."""
    from datetime import date, timedelta
    concepts: dict = {}
    for concept, end, filed, accn, val in rows:
        start = (date.fromisoformat(end) - timedelta(days=364)).isoformat()
        concepts.setdefault(concept, {"units": {"USD": []}})["units"]["USD"].append(
            {"val": val, "start": start, "end": end, "filed": filed, "accn": accn, "fp": "FY",
             "form": "10-K", "fy": int(filed[:4])})
    facts = {"facts": {"us-gaap": concepts}}
    monkeypatch.setattr(fh.SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: facts)
    return fh.SECEDGARFetcher()


def test_a_part_filed_beside_the_total_is_not_the_revenue(monkeypatch):
    """General Mills' FY2021 10-K files its net sales, USD 18.1bn, beside a
    USD 2.2bn "Revenues"; the first alias in the list used to win."""
    f = _filed_revenue(monkeypatch, ("Revenues", "2021-05-30", "2021-06-30", "A", 2189.2e6),
                       (_EXCL, "2021-05-30", "2021-06-30", "A", 18127.0e6))
    assert fh._merged_annual_revenue_series(f, "T", "2021-08-21") == {"2021-05-30": 18127.0e6}
    fact = fh._annual_revenue_fact(f, "T", 2021, "2021-08-21")
    assert fact is not None and fact["val"] == 18127.0e6 and fact["end"] == "2021-05-30"


def test_revenue_including_excise_tax_counts_only_when_nothing_else_is_filed(monkeypatch):
    """Philip Morris files 28.7bn of net revenue beside 76.0bn including excise
    taxes; a company filing only the inclusive alias has that as its revenue."""
    f = _filed_revenue(monkeypatch, (_EXCL, "2020-12-31", "2021-02-09", "A", 28694.0e6),
                       (_INCL, "2020-12-31", "2021-02-09", "A", 76047.0e6))
    assert fh._merged_annual_revenue_series(f, "T", "2021-08-21") == {"2020-12-31": 28694.0e6}
    assert fh._annual_revenue_fact(f, "T", 2021, "2021-08-21")["val"] == 28694.0e6
    f = _filed_revenue(monkeypatch, (_INCL, "2020-12-31", "2021-02-25", "A", 144.9e6))
    assert fh._merged_annual_revenue_series(f, "T", "2021-08-21") == {"2020-12-31": 144.9e6}


def test_a_later_filing_supersedes_another_aliass_earlier_one(monkeypatch):
    """Aliases from different filings are not compared: a restatement (here
    the full-retrospective adoption of a new revenue standard) stands, but
    only from the day it was filed."""
    f = _filed_revenue(monkeypatch, (_EXCL, "2017-12-31", "2018-02-08", "A", 51048.0e6),
                       ("Revenues", "2017-12-31", "2019-02-08", "B", 49960.0e6))
    assert fh._merged_annual_revenue_series(f, "T", "2019-03-01") == {"2017-12-31": 49960.0e6}
    assert fh._merged_annual_revenue_series(f, "T", "2018-06-01") == {"2017-12-31": 51048.0e6}


def test_a_share_count_years_old_does_not_price_a_later_year():
    """Centrus' us-gaap share count stops in 2013; its FY2018 market value was
    priced on it, a P/S of 0.00."""
    counts = {"2013-12-31": 4.985e6, "2018-10-31": 9.4e6}
    assert fh._share_count_at({"2013-12-31": 4.985e6}, "2018-12-31") is None
    assert fh._share_count_at(counts, "2018-12-31") == ("2018-10-31", 9.4e6)
    assert fh._share_count_at({"2017-12-31": 9.1e6}, "2018-12-31") == ("2017-12-31", 9.1e6), \
        "an annual filer's count from the year before is current"


@pytest.mark.live
def test_general_mills_is_valued_on_its_net_sales_and_centrus_on_no_stale_count():
    from src.dal.sec_edgar import SECEDGARFetcher
    series = fh._merged_annual_revenue_series(SECEDGARFetcher(), "GIS", "2021-08-21")
    assert series["2021-05-30"] == pytest.approx(18127.0e6), "the 2.2bn Revenues alias is not its revenue"
    assert 1.5 < fh.compute_annual_ps_series("GIS", "2021-08-21")["2021-05-30"] < 3.0, "it read 17.51"
    assert fh.compute_annual_revenue_growth_series("GIS", "2021-08-21")["2021-05-30"] == pytest.approx(2.84, abs=0.01)
    assert "2018-12-31" not in fh.compute_annual_ps_series("LEU", "2019-12-01"), "it read 0.00"


@pytest.mark.live
def test_the_held_out_cases_industries_have_peers_of_their_own():
    """Found at the date, as an analysis finds them (the listing given). The
    industry lists this test was written against went in 63dcd87; without a
    listing the peers are the sector's -- for Cameco, the oil majors."""
    def medians(sector, date, industry, listing):
        return df_mod._real_peer_medians(sector, date, industry=industry, exclude_ticker=listing, listing=listing)

    uranium = medians("Energy", "2019-12-01", "Uranium", "CCJ:XNYS")
    assert uranium["pe_basis"].startswith("peers found at the date -- the largest by revenue at the date of its "
                                          "industry's members today (Uranium)")
    assert "XOM" not in uranium["pe_basis"] and "CVX" not in uranium["pe_basis"]
    assert uranium["pe"] is None, "no uranium company had a positive P/E that day; the oil majors did"
    assert uranium["pb"] is not None and 1.0 < uranium["pb"] < 5.0
    foods = medians("Consumer Defensive", "2021-08-21", "Packaged Foods", "OTLY:XNAS")
    assert "named as competitors in its 424B4 filed 2021-05-21: PEP" in foods["pe_basis"]
    assert "WMT" not in foods["pe_basis"]
    assert foods["pe"] is not None and 12.0 < foods["pe"] < 30.0
    assert foods["ps"] is not None and foods["ps"] < 3.0
    ads = medians("Communication Services", "2019-05-28", "Advertising Agencies", "SAX:XETR")
    assert "(Advertising Agencies): OMC" in ads["pe_basis"] and "DIS" not in ads["pe_basis"]
    assert ads["pe"] is not None and 10.0 < ads["pe"] < 30.0


# ---------------------------------------------------------------------------
# Live: Lockheed at Homm's entry date
# ---------------------------------------------------------------------------
@pytest.mark.live
def test_lockheed_is_valued_against_defense_peers_at_a_measured_cost_of_capital():
    from src.analytics.target_price import resolve_target_price
    f = df_mod.DataFetcher(use_cache=True)
    # The analysis's own path: since 2026-10-08 fetch_market_data alone compares
    # with the sector's list (the screener's path), and an analysis finds its
    # industry's peers at the date (with_discovered_peers).
    market = f.with_discovered_peers(f.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11"),
                                     "LMT:XNYS", "2021-02-11")
    fin = f.fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    assert market.peer_group_basis.startswith("peers found at the date -- companies of its industry "
                                              "(Aerospace & Defense)")
    assert "NOC" in market.peer_group_basis and "LMT" not in market.peer_group_basis
    assert market.peer_median_pe is not None and 10.0 < market.peer_median_pe < 25.0, \
        "the sector list's two-company median was 29.6x"
    assert fin.wacc_pct is not None and 7.0 < fin.wacc_pct < 10.0, "a fixed 5% premium put it at 5.46%"
    assert "course-pdf-11 S6.1" in fin.wacc_basis
    target = resolve_target_price("LMT", "2021-02-11", market, fin)
    assert target is not None and target.target_price < 700.0, "it was USD 974.66 on the fixed premium"


@pytest.mark.live
def test_a_later_spin_off_no_longer_erases_a_pe_history():
    """GE's and Honeywell's spin-offs, recorded by Yahoo as splits, left GE
    with no P/E before 2025 and Honeywell with none at all."""
    for ticker in ("GE", "HON"):
        series = fh.compute_trailing_pe_series(ticker)
        near = [d for d in series if "2021-01-01" <= d <= "2021-02-11"]
        assert near, f"{ticker} has a P/E history in early 2021"


@pytest.mark.live
def test_the_peer_medians_carry_each_peers_own_row_for_the_report_table():
    """2026-10-18: the report's peer matrix had no peer rows ('no real peer set was
    supplied'); each peer found at the date now carries its own measured row."""
    r = df_mod._real_peer_medians("Industrials", "2021-02-11", industry="Aerospace & Defense",
                                  exclude_ticker="LMT", listing="LMT:XNYS")
    rows = {row["ticker"]: row for row in r["peer_rows"]}
    assert "NOC" in rows and rows["NOC"]["trailing_pe"] is not None
    assert all(set(row) == {"ticker", "trailing_pe", "price_to_book", "price_to_sales", "ev_to_ebitda"}
               for row in rows.values())
