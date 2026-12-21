"""HOMM_CURRENCY_MOMENTUM (2026-10-18): his Factor 6 category "Währung"
(course-pdf-34 S4.1.6 p.13), measured as the BIS broad effective exchange rate of
the company's reporting currency, as published. Off by default until measured
(Rule 5)."""

import pytest

from src.dal import macro_regime as mr
from src.dal.models import FinancialStatementData
from src.workflows.macro import evaluate_factor_6_industry_success
from tests.measured_fixtures import measured_macro, measured_market
from tests.measuring_router import MeasuringRouter, _StubDossier


def test_the_reading_is_the_latest_month_against_a_year_earlier(monkeypatch):
    monkeypatch.setattr(mr, "get_point_in_time_fred_history",
                        lambda sid, d: {"2019-11-01": 80.0, "2019-12-01": 84.0, "2020-11-01": 90.0, "2020-12-01": 88.2})
    m = mr.effective_exchange_rate_momentum("cad", "2021-02-11")
    assert m["series"] == "NBCABIS" and m["now_date"] == "2020-12-01" and m["prior_date"] == "2019-12-01"
    assert m["change_pct"] == 5.0
    assert "+5.00%" in mr.format_effective_exchange_rate_momentum("CAD", m) and "stronger" in mr.format_effective_exchange_rate_momentum("CAD", m)


def test_an_unmapped_or_missing_currency_is_a_named_gap():
    assert "UNAVAILABLE" in mr.format_effective_exchange_rate_momentum("XYZ", mr.effective_exchange_rate_momentum("XYZ", "2021-02-11"))
    assert "UNAVAILABLE" in mr.format_effective_exchange_rate_momentum(None, mr.effective_exchange_rate_momentum(None, "2021-02-11"))


# Live: with an analysis date Factor 6 also reads its peers' revenue from SEC, which these
# tests do not check and the offline tier refuses (www.sec.gov).
def _told(monkeypatch, value):
    if value is None:
        monkeypatch.delenv("HOMM_CURRENCY_MOMENTUM", raising=False)
    else:
        monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", value)
    monkeypatch.setattr(mr, "get_point_in_time_fred_history",
                        lambda sid, d: {"2019-12-01": 100.0, "2020-12-01": 97.0})
    router = MeasuringRouter()
    dossier = _StubDossier()
    dossier.analysis_date = "2021-02-11"
    evaluate_factor_6_industry_success(measured_market(ticker="XYZ", sector="Industrials"), measured_macro(),
                                       financials=FinancialStatementData(ticker="XYZ", reporting_currency="EUR"),
                                       router=router, dossier=dossier)
    return router.measured


@pytest.mark.live
def test_on_by_default_since_measured_and_zero_asks_the_old_way(monkeypatch):
    """On by default since 2026-10-23 (user decision after phase 4)."""
    assert "CURRENCY EVIDENCE" in _told(monkeypatch, None)
    assert "CURRENCY EVIDENCE" not in _told(monkeypatch, "0")


@pytest.mark.live
def test_on_the_step_reads_its_reporting_currency(monkeypatch):
    told = _told(monkeypatch, "1")
    assert "CURRENCY EVIDENCE" in told and "NBXMBIS" in told and "-3.00%" in told and "weaker" in told


@pytest.mark.live
def test_the_canadian_dollar_reads_as_published_on_a_case_date():
    m = mr.effective_exchange_rate_momentum("CAD", "2019-12-01")
    assert m["series"] == "NBCABIS" and m["now_date"] <= "2019-11-01" and isinstance(m["change_pct"], float)


@pytest.mark.live
def test_with_no_statement_at_the_date_the_currency_yahoo_states_is_read(monkeypatch):
    """A filer with no statement read at the date has no reporting currency on
    its record; the switch then reads the currency Yahoo states it reports in,
    and says so (2026-10-19: three of six cases read UNAVAILABLE before)."""
    import src.dal.fundamentals_history as fh
    monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", "1")
    monkeypatch.setattr(mr, "get_point_in_time_fred_history", lambda sid, d: {"2019-12-01": 100.0, "2020-12-01": 97.0})
    monkeypatch.setattr(fh, "stated_financial_currency", lambda ticker: "EUR")
    router = MeasuringRouter()
    dossier = _StubDossier()
    dossier.analysis_date = "2021-02-11"
    evaluate_factor_6_industry_success(measured_market(ticker="XYZ.DE", sector="Industrials"), measured_macro(),
                                       financials=FinancialStatementData(ticker="XYZ.DE"), router=router, dossier=dossier)
    told = router.measured
    assert "NBXMBIS" in told and "the currency Yahoo states the company reports in" in told


@pytest.mark.live
def test_a_currency_neither_record_states_is_a_named_gap(monkeypatch):
    import src.dal.fundamentals_history as fh
    monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", "1")
    monkeypatch.setattr(fh, "stated_financial_currency", lambda ticker: None)
    router = MeasuringRouter()
    dossier = _StubDossier()
    dossier.analysis_date = "2021-02-11"
    evaluate_factor_6_industry_success(measured_market(ticker="XYZ.DE", sector="Industrials"), measured_macro(),
                                       financials=FinancialStatementData(ticker="XYZ.DE"), router=router, dossier=dossier)
    assert "CURRENCY_MOMENTUM: UNAVAILABLE" in router.measured
