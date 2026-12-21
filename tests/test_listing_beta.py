"""The listing's beta (2026-11-13): a minimum history for the daily beta, and
HOMM_BETA_BASIS -- against the listing's home index, his rule (course-pdf-16
p.14), over the same year of daily returns."""

import pytest

from src.dal import fundamentals_history as fh
from src.dal.listings import EXCHANGES, HOME_INDEX_BY_COUNTRY


def test_every_listing_country_has_a_home_index_but_norway():
    """No Oslo index has a price history at Yahoo; every other country of the
    exchange table names one."""
    assert {e.country for e in EXCHANGES.values()} - set(HOME_INDEX_BY_COUNTRY) == {"NO"}


def test_the_switch_is_on_unless_turned_off(monkeypatch):
    """On by default since 2026-11-13 (user decision after the reading)."""
    monkeypatch.delenv(fh.BETA_BASIS_ENV, raising=False)
    assert fh.beta_against_home_index()
    monkeypatch.setenv(fh.BETA_BASIS_ENV, "0")
    assert not fh.beta_against_home_index()
    monkeypatch.setenv(fh.BETA_BASIS_ENV, "1")
    assert fh.beta_against_home_index()


def test_a_country_without_a_home_index_has_no_home_index_beta(monkeypatch):
    monkeypatch.setenv(fh.BETA_BASIS_ENV, "1")
    beta, provenance, basis = fh.compute_listing_beta("EQNR.OL", "2021-06-30", "NO")
    assert beta is None and provenance == fh.PROVENANCE_UNAVAILABLE and "no home index" in basis


@pytest.mark.live
@pytest.mark.warm_cache
def test_a_one_year_beta_needs_about_a_year_of_prices(monkeypatch):
    """Oatly's daily beta at 2021-08-21 rested on three months of trading and
    read -0.38; Lockheed's rests on a full year, as before."""
    monkeypatch.setenv(fh.BETA_BASIS_ENV, "0")
    assert fh.compute_point_in_time_beta("OTLY", "2021-08-21") is None
    assert fh.compute_listing_beta("LMT", "2021-02-11", "US") == (0.897, "OLS_VS_SPY_DAILY", "")


@pytest.mark.live
@pytest.mark.warm_cache
def test_the_home_index_beta(monkeypatch):
    """Under the switch Stroeer's beta is measured against the DAX (0.965 over the
    year's daily returns, 0.50 against SPY); a US listing reads exactly what it
    reads without the switch, Oatly's three months no beta at all."""
    monkeypatch.setenv(fh.BETA_BASIS_ENV, "1")
    beta, provenance, basis = fh.compute_listing_beta("SAX.DE", "2019-05-28", "DE")
    assert beta == pytest.approx(0.965, abs=0.005) and provenance == fh.PROVENANCE_BETA_HOME_INDEX
    assert "against the DAX (^GDAXI)" in basis and "daily returns over the year" in basis
    assert fh.compute_listing_beta("LMT", "2021-02-11", "US") == (0.897, "OLS_VS_SPY_DAILY", ""), \
        "a US listing reads exactly what it reads without the switch"
    assert fh.compute_listing_beta("OTLY", "2021-08-21", "US") == (None, fh.PROVENANCE_UNAVAILABLE, ""), \
        "three months of a US listing: no beta, as without the switch"


@pytest.mark.live
@pytest.mark.warm_cache
def test_the_markets_fall_to_the_date():
    """At the 2020 low the S&P 500 (SPY) stood 34.1% below its February high."""
    fact = fh.market_fall_to_date_fact("SPY", "S&P 500", "2020-03-23")
    assert fact is not None and "closed at 222.95 on 2020-03-23" in fact
    assert "-34.1% from its 52-week closing high of 338.34 (2020-02-19)" in fact
