"""The S&P 500's trailing P/E, from Shiller's workbook (2026-10-12).

The field was UNAVAILABLE for want of a source (and before that a static 24.5
for every date). Shiller's workbook, which the CAPE and the dividend yield
already come from, holds the index's monthly price and S&P's four-quarter
earnings totals. Two rules keep it point-in-time: the earnings are read only
at a quarter's own month -- the months between are a straight line toward the
NEXT quarter's total -- and only once the quarter is taken as public, 90 days
after it ended (an engineering judgment, stated in macro_regime).
"""
import math

import pandas as pd
import pytest

from src.dal import macro_regime as mr
from src.dal.models import MacroEconomicData

# The workbook's own figures, September 2020 to June 2021 (P: the month's
# average price; E: S&P's four-quarter total at Sep, Dec, Mar and Jun, the
# straight line between them otherwise).
ROWS = [(2020, 9, 3365.52, 98.22), (2020, 10, 3418.70, 96.86), (2020, 11, 3548.99, 95.49),
        (2020, 12, 3695.31, 94.13), (2021, 1, 3793.75, 105.49), (2021, 2, 3883.43, 116.84),
        (2021, 3, 3910.51, 128.20), (2021, 4, 4141.18, 138.39), (2021, 5, 4167.85, 148.57),
        (2021, 6, 4238.49, 158.76)]
JANUARY_PRICE, SEPTEMBER_EARNINGS = 3793.75, 98.22


def _workbook(monkeypatch, rows=ROWS, extra=()):
    """Serve `rows` as Shiller's Data sheet (Date as YYYY.MM, the way Yale writes it)."""
    frame = pd.DataFrame([{"Date": y + m / 100, "P": p, "E": e} for y, m, p, e in [*extra, *rows]])
    monkeypatch.setattr(mr, "_fetch_shiller_frame", lambda: frame)
    monkeypatch.setattr(mr, "_shiller_price_cache", None)
    monkeypatch.setattr(mr, "_shiller_quarterly_earnings_cache", None)


def test_the_earnings_are_only_a_quarters_own_total(monkeypatch):
    _workbook(monkeypatch, extra=[(1925, 12, 12.0, 1.0)])
    assert mr.fetch_shiller_quarterly_earnings_series() == {
        "2020-09-01": 98.22, "2020-12-01": 94.13, "2021-03-01": 128.20, "2021-06-01": 158.76}, \
        "no interpolated month, and nothing before 1926 (annual figures, interpolated)"


def test_on_the_lockheed_date_the_ratio_reads_januarys_price_over_the_quarters_to_september(monkeypatch):
    # On 2021-02-11 January's period has ended (February's row exists); the quarter
    # to December is taken as public only on 2021-03-31, and January's own E
    # (105.49) already leans on the quarter to March.
    _workbook(monkeypatch)
    pe, prov, basis = mr.get_point_in_time_sp500_trailing_pe("2021-02-11")
    assert pe == round(JANUARY_PRICE / SEPTEMBER_EARNINGS, 2) and prov == mr.PROVENANCE_REAL
    assert basis == ("trailing: the S&P composite's January 2021 average price over its as-reported earnings "
                     "for the four quarters to September 2020 (Shiller's workbook)")


def test_a_quarter_is_read_from_the_day_it_is_taken_as_public(monkeypatch):
    _workbook(monkeypatch)
    assert mr._quarter_public_on("2020-12-01") == "2021-03-31"
    assert mr._quarter_public_on("2020-09-01") == "2020-12-29"
    assert "September 2020" in mr.get_point_in_time_sp500_trailing_pe("2021-03-30")[2]
    pe, prov, basis = mr.get_point_in_time_sp500_trailing_pe("2021-03-31")
    assert "December 2020" in basis and pe == round(3883.43 / 94.13, 2) and prov == mr.PROVENANCE_REAL


def test_a_public_quarter_the_workbook_lacks_makes_the_ratio_stale(monkeypatch):
    without_december = [(y, m, p, float("nan") if (y, m) == (2020, 12) else e) for y, m, p, e in ROWS]
    _workbook(monkeypatch, rows=without_december)
    pe, prov, basis = mr.get_point_in_time_sp500_trailing_pe("2021-04-15")
    assert prov == mr.PROVENANCE_STALE_CARRIED_FORWARD and "September 2020" in basis and pe is not None


def test_a_price_long_out_of_date_makes_the_ratio_stale(monkeypatch):
    _workbook(monkeypatch)
    assert mr.get_point_in_time_sp500_trailing_pe("2022-06-30")[1] == mr.PROVENANCE_STALE_CARRIED_FORWARD


def test_earnings_at_or_below_zero_give_no_ratio(monkeypatch):
    _workbook(monkeypatch, rows=[(y, m, p, -5.0 if (y, m) == (2020, 9) else e) for y, m, p, e in ROWS])
    assert mr.get_point_in_time_sp500_trailing_pe("2021-02-11") == (None, mr.PROVENANCE_UNAVAILABLE, None)


def test_without_the_workbook_there_is_no_ratio(monkeypatch):
    monkeypatch.setattr(mr, "fetch_shiller_price_series", lambda: {})
    monkeypatch.setattr(mr, "fetch_shiller_quarterly_earnings_series", lambda: {})
    assert mr.get_point_in_time_sp500_trailing_pe("2021-02-11") == (None, mr.PROVENANCE_UNAVAILABLE, None)


def test_the_macro_record_carries_the_ratio_its_provenance_and_its_basis(monkeypatch):
    from src.dal import data_fetcher as dfm

    snapshot = {"sp500_pe_ratio": 38.63, "sp500_pe_ratio_provenance": mr.PROVENANCE_REAL, "sp500_pe_basis": "b"}
    monkeypatch.setattr(dfm, "_recent_world_bank_value", lambda *a, **k: None)
    monkeypatch.setattr(dfm.macro_regime, "build_real_macro_snapshot", lambda d, c: dict(snapshot))
    macro = dfm.DataFetcher(use_cache=False).fetch_macro_data(as_of_date="2021-02-11", country="US")
    assert (macro.sp500_pe_ratio, macro.sp500_pe_ratio_provenance, macro.sp500_pe_basis) == (38.63, "REAL", "b")

    snapshot.update(sp500_pe_ratio=None, sp500_pe_ratio_provenance=mr.PROVENANCE_UNAVAILABLE, sp500_pe_basis=None)
    macro = dfm.DataFetcher(use_cache=False).fetch_macro_data(as_of_date="2021-02-11", country="US")
    assert macro.sp500_pe_ratio is None and macro.sp500_pe_ratio_provenance == "UNAVAILABLE"
    assert macro.sp500_pe_basis is None


def test_the_dossier_prints_the_basis_beside_a_measured_ratio_only():
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import FinancialStatementData, TickerMarketData

    def dossier(prov):
        macro = MacroEconomicData(sp500_pe_ratio=38.63, sp500_pe_ratio_provenance=prov,
                                  sp500_pe_basis="trailing: the S&P composite's January 2021 average price")
        return CompanyContextDossier(ticker="X", company_name="X Corp", sector=None, industry=None,
                                     analysis_date="2021-02-11", market=TickerMarketData(ticker="X"), macro=macro,
                                     financials=FinancialStatementData(ticker="X"))

    real = dossier("REAL")
    assert "- S&P 500 Market P/E (US market): 38.6x (trailing: the S&P composite's January 2021" in real.format_dossier_text()
    assert "SP500_PE_RATIO: 38.6x (trailing: the S&P composite's January 2021 average price)" \
        in real.get_all_metric_facts()
    stale = dossier(mr.PROVENANCE_STALE_CARRIED_FORWARD)
    assert "- S&P 500 Market P/E (US market): UNAVAILABLE\n" in stale.format_dossier_text()
    assert "SP500_PE_RATIO: UNAVAILABLE" in stale.get_all_metric_facts()


@pytest.mark.live
def test_the_real_workbook_on_the_lockheed_date():
    """Measured 2026-10-12: January 2021's average 3,793.75 over the four quarters
    to September 2020, 98.22 -- 38.6x. COVID-year write-downs had cut the
    as-reported total from 139.47 (the four quarters to December 2019)."""
    pe, prov, basis = mr.get_point_in_time_sp500_trailing_pe("2021-02-11")
    assert prov == mr.PROVENANCE_REAL and pe is not None and math.isclose(pe, 38.6, abs_tol=0.1), (pe, basis)
    assert basis is not None and "January 2021" in basis and "September 2020" in basis
    assert mr.fetch_shiller_quarterly_earnings_series()["2019-12-01"] == pytest.approx(139.47)
