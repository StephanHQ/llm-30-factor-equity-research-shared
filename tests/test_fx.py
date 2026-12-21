"""
Currency: FX rates (src/dal/fx.py), the statement conversion into the
listing's trading currency (fundamentals_history.convert_statement_currency),
and the checks that keep a price and a statement amount in one currency.

Live against FRED H.10 and SEC EDGAR, like the rest of the suite: the point is
that the rates and filings are real.
"""
import pytest

from src.dal import fx
from src.dal import fundamentals_history as fh
from src.dal.models import FinancialStatementData


@pytest.mark.live
def test_rates_are_real_h10_observations_and_cross_through_usd():
    cad_usd = fx.rate("CAD", "USD", "2019-12-02")
    assert 0.74 < cad_usd < 0.77          # USD/CAD traded ~1.33 then
    assert fx.rate("USD", "USD", "2019-12-02") == 1.0
    assert fx.rate("USD", "CAD", "2019-12-02") == pytest.approx(1 / cad_usd)
    # A cross rate is the ratio of the two USD rates on the same day.
    eur_sek = fx.rate("EUR", "SEK", "2021-09-17")
    assert eur_sek == pytest.approx(fx.rate("EUR", "USD", "2021-09-17") / fx.rate("SEK", "USD", "2021-09-17"))
    # Pence are exactly a hundredth of a pound.
    assert fx.rate("GBX", "USD", "2021-09-17") == pytest.approx(fx.rate("GBP", "USD", "2021-09-17") / 100.0)


@pytest.mark.live
def test_no_rate_is_invented():
    assert fx.rate("XYZ", "USD", "2019-12-02") is None      # not an H.10 currency
    assert fx.rate("CAD", "USD", "1950-01-03") is None      # before the series starts
    assert fx.rate(None, "USD", "2019-12-02") is None
    assert fx.convert(100.0, "CAD", "XYZ", "2019-12-02") is None


@pytest.mark.live
def test_a_weekend_takes_the_last_business_day_rate():
    assert fx.rate("CAD", "USD", "2019-12-01") == fx.rate("CAD", "USD", "2019-11-29")   # Sunday -> Friday


@pytest.mark.live
def test_a_period_average_lies_inside_the_daily_range():
    avg = fx.average_rate("CAD", "USD", "2018-01-01", "2018-12-31")
    assert 0.73 < avg < 0.82
    assert fx.average_rate("CAD", "USD", "2018-12-31", "2018-01-01") is None   # reversed period


def _cad_snapshot(**overrides) -> FinancialStatementData:
    base = dict(
        total_revenue=1000.0, operating_income=100.0, ebit=100.0, ebitda=150.0, free_cash_flow=80.0,
        total_assets=5000.0, total_debt=1000.0, total_debt_provenance="SEC_EDGAR_XBRL",
        cash_and_equivalents=200.0, cash_and_equivalents_provenance="SEC_EDGAR_XBRL",
        operating_margin_pct=10.0, debt_to_equity_ratio=0.4,
        reporting_currency="CAD", amounts_currency="CAD",
        fiscal_period_start="2018-01-01", fiscal_period_end="2018-12-31",
        balance_sheet_dates={"total_assets": "2018-12-31", "total_debt": "2018-12-31",
                             "cash_and_equivalents": "2018-12-31"},
    )
    base.update(overrides)
    return FinancialStatementData(**base)


@pytest.mark.live
def test_flows_convert_at_the_period_average_and_balances_at_their_own_date():
    fin = _cad_snapshot()
    out = fh.convert_statement_currency(fin, "USD")
    avg = fx.average_rate("CAD", "USD", "2018-01-01", "2018-12-31")
    end = fx.rate("CAD", "USD", "2018-12-31")
    assert out.total_revenue == pytest.approx(1000.0 * avg)
    assert out.ebitda == pytest.approx(150.0 * avg)
    assert out.total_assets == pytest.approx(5000.0 * end)
    assert out.total_debt == pytest.approx(1000.0 * end)
    # Ratios were computed from the filed amounts and do not move.
    assert out.operating_margin_pct == 10.0 and out.debt_to_equity_ratio == 0.4
    assert out.amounts_currency == "USD" and out.reporting_currency == "CAD"
    assert out.currency_conversion_provenance == fh.CONVERSION_FRED_H10
    assert fin.total_revenue == 1000.0, "the input snapshot is not modified"


def test_same_currency_is_left_alone():
    out = fh.convert_statement_currency(_cad_snapshot(), "CAD")
    assert out.total_revenue == 1000.0
    assert out.currency_conversion_provenance == fh.CONVERSION_SAME_CURRENCY


@pytest.mark.live
def test_an_amount_that_cannot_be_converted_is_dropped_never_carried_across():
    # Cash has no period-end date: it cannot be converted, so it is None --
    # never left standing in CAD beside USD amounts.
    fin = _cad_snapshot(balance_sheet_dates={"total_assets": "2018-12-31", "total_debt": "2018-12-31"})
    out = fh.convert_statement_currency(fin, "USD")
    assert out.cash_and_equivalents is None
    assert out.cash_and_equivalents_provenance == fh.PROVENANCE_UNAVAILABLE
    assert out.total_debt is not None
    assert out.currency_conversion_provenance == fh.CONVERSION_NO_RATE

    # No stated reporting currency: nothing can be converted.
    out = fh.convert_statement_currency(_cad_snapshot(reporting_currency=None, amounts_currency=None), "USD")
    assert all(getattr(out, f) is None for f in ("total_revenue", "total_assets", "total_debt"))
    # A target currency with no rate: likewise.
    out = fh.convert_statement_currency(_cad_snapshot(), "XYZ")
    assert out.total_revenue is None and out.total_assets is None


@pytest.mark.live
def test_a_total_needs_its_parts_from_one_balance_sheet_date():
    """User decision 2026-09-27. CCJ at 2021-08-11: long-term debt from the
    FY2020 40-F (2020-12-31), short-term debt last tagged in FY2019's
    (2019-12-31). A sum across the two describes no real balance sheet, so
    total debt is not evaluable -- the parts are not assembled across dates."""
    fin = fh._fetch_point_in_time_financials_xbrl_detailed("CCJ", "2021-08-11")[0]
    assert fin.total_debt is None and fin.total_debt_provenance == fh.PROVENANCE_UNAVAILABLE
    assert "total_debt" not in fin.balance_sheet_dates
    assert fin.cash_and_equivalents is not None       # a single-fact line is unaffected
    # At the case date every part is from the same 2018-12-31 balance sheet.
    fin = fh._fetch_point_in_time_financials_xbrl_detailed("CCJ", "2019-12-01")[0]
    assert fin.total_debt is not None and fin.balance_sheet_dates["total_debt"] == "2018-12-31"


def test_an_empty_snapshot_passes_through():
    out = fh.convert_statement_currency(FinancialStatementData(), "USD")
    assert out.total_revenue is None
    assert out.currency_conversion_provenance == "UNAVAILABLE"


@pytest.mark.live
def test_ccj_statements_state_cad_and_reach_the_pipeline_in_usd():
    """Cameco files its 40-F in CAD and trades on NYSE in USD. The snapshot
    records both, and every amount the pipeline sees is in USD."""
    native, _ = fh.fetch_point_in_time_financials("CCJ", "2019-12-01")
    assert native.reporting_currency == "CAD" and native.amounts_currency == "CAD"
    assert (native.fiscal_period_start, native.fiscal_period_end) == ("2018-01-01", "2018-12-31")
    assert native.balance_sheet_dates.get("total_assets") == "2018-12-31"

    from src.dal.data_fetcher import DataFetcher
    fin = DataFetcher(use_cache=False).fetch_financial_statements("CCJ:XNYS", "2019-12-01")
    assert fin.amounts_currency == "USD" and fin.reporting_currency == "CAD"
    avg = fx.average_rate("CAD", "USD", "2018-01-01", "2018-12-31")
    assert fin.total_revenue == pytest.approx(native.total_revenue * avg)
    assert fin.operating_margin_pct == native.operating_margin_pct


@pytest.mark.live
def test_ccj_price_to_sales_divides_usd_by_usd():
    """The bug this layer fixes: CCJ's USD market cap used to be divided by
    its CAD revenue (P/S 1.75 at 2019-12-01, about 23% too low)."""
    from src.dal.data_fetcher import DataFetcher
    m = DataFetcher(use_cache=False).fetch_market_data("CCJ:XNYS", as_of_date="2019-12-01")
    supp = fh.fetch_point_in_time_market_supplement("CCJ", "2019-12-01", "USD")
    assert supp["statement_amounts_currency"] == "USD"
    assert m.price_to_sales == pytest.approx(round(m.market_cap / supp["total_revenue"], 2))
    native, _ = fh.fetch_point_in_time_financials("CCJ", "2019-12-01")
    assert m.price_to_sales != pytest.approx(round(m.market_cap / native.total_revenue, 2), abs=0.05)


@pytest.mark.live
def test_a_line_filed_in_another_unit_than_revenue_is_not_used(monkeypatch):
    real = fh.SECEDGARFetcher.find_annual_fact

    def _fake(self, ticker, concepts, as_of_year, required_end_date=None, as_of_date=None):
        fact = real(self, ticker, concepts, as_of_year, required_end_date=required_end_date, as_of_date=as_of_date)
        if fact is not None and concepts == fh._XBRL_CONCEPT_MAP["gross_profit"]:
            fact = {**fact, "_unit": "EUR"}
        return fact

    monkeypatch.setattr(fh.SECEDGARFetcher, "find_annual_fact", _fake)
    res = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert res is not None
    fin, _ = res
    assert fin.reporting_currency == "USD"
    assert fin.gross_profit is None and fin.gross_profit_provenance == fh.PROVENANCE_UNAVAILABLE


def test_a_price_quoted_in_another_currency_than_the_listing_is_refused(monkeypatch):
    from src.dal import data_fetcher as df
    from src.dal.listings import parse_listing
    monkeypatch.setitem(df._YAHOO_PRICE_CURRENCY, "LMT", "EUR")
    assert df._price_in_listing_currency(parse_listing("LMT:XNYS")) is False
    monkeypatch.setitem(df._YAHOO_PRICE_CURRENCY, "LMT", "USD")
    assert df._price_in_listing_currency(parse_listing("LMT:XNYS")) is True
    # Yahoo writes pence "GBp"; the listing table writes GBX.
    assert df._yahoo_price_currency("SHEL.L", {"currency": "GBp"}) == "GBX"
    assert df._price_in_listing_currency(parse_listing("SHEL:XLON"), {"currency": "GBp"}) is True
    # No stated currency: the listing's own stands.
    assert df._price_in_listing_currency(parse_listing("SHEL:XLON"), {}) is True
