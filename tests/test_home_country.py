"""The issuer's home country beside the listing's (2026-11-14, user decision
"both"): Cameco, a Canadian company on the NYSE, and Oatly, a Swedish one on
Nasdaq, were read through the US economy alone in Factors 1, 8 and 9."""
import pytest

from src.dal import home_country as hc
from src.dal import macro_regime as mr
from src.dal.data_fetcher import DataFetcher
from src.dal.models import MacroEconomicData, TickerMarketData
from src.workflows._step_kit import home_country_lines

HEADER = """<SEC-HEADER>0001009001-19-000045.hdr.sgml : 20191101
<FILER>
<COMPANY-DATA>
<CONFORMED-NAME>CAMECO CORP
<CIK>0001009001
<STATE-OF-INCORPORATION>Z4
</COMPANY-DATA>
<BUSINESS-ADDRESS>
<STREET1>2121 11TH STREET WEST
<CITY>SASKATOON
<STATE>A9
<ZIP>S7M 1J3
</BUSINESS-ADDRESS>
<MAIL-ADDRESS>
<STATE>A9
</MAIL-ADDRESS>
</FILER>
"""


def test_secs_codes_are_read_as_its_own_table_writes_them():
    """SEC writes US states by their postal codes -- "CA" is California, "DE"
    Delaware -- Canadian provinces A0-B0, and countries by its own codes."""
    assert hc.country_of_edgar_code("A9") == "CA" and hc.country_of_edgar_code("Z4") == "CA"
    assert hc.country_of_edgar_code("CA") == "US" and hc.country_of_edgar_code("DE") == "US"
    assert hc.country_of_edgar_code("2M") == "DE" and hc.country_of_edgar_code("Q8") == "NO"
    assert hc.country_of_edgar_code("V7") == "SE" and hc.country_of_edgar_code("E9") is None
    assert hc.business_address_code(HEADER) == "A9"


def test_the_home_country_is_read_beside_the_listings_where_they_differ(monkeypatch):
    monkeypatch.delenv(mr.HOME_COUNTRY_ENV, raising=False)
    monkeypatch.setattr(hc, "home_country_at", lambda t, d: ("CA", "the business address on its 6-K"))
    monkeypatch.setattr(mr, "home_country_facts",
                        lambda d, home, listing, basis: {"Factor 9": f"HOME_COUNTRY[{home}] vs {listing}"})
    macro = MacroEconomicData()
    out = DataFetcher.with_home_country(DataFetcher.__new__(DataFetcher), macro,
                                        TickerMarketData(ticker="CCJ", listing_country="US"), "2019-12-01")
    assert out.home_country == "CA" and home_country_lines(out, "Factor 9") == ["HOME_COUNTRY[CA] vs US"]
    assert home_country_lines(out, "Factor 1") == []
    same = DataFetcher.with_home_country(DataFetcher.__new__(DataFetcher), macro,
                                         TickerMarketData(ticker="X", listing_country="CA"), "2019-12-01")
    assert same.home_country == "CA" and same.home_country_facts == {}
    monkeypatch.setenv(mr.HOME_COUNTRY_ENV, "0")
    off = DataFetcher.with_home_country(DataFetcher.__new__(DataFetcher), macro,
                                        TickerMarketData(ticker="CCJ", listing_country="US"), "2019-12-01")
    assert off is macro


@pytest.mark.live
def test_the_home_country_is_the_address_on_the_issuers_own_filing_by_the_date():
    assert hc.home_country_at("CCJ", "2019-12-01")[0] == "CA"
    assert hc.home_country_at("OTLY", "2021-08-21")[0] == "SE"
    assert hc.home_country_at("ATEC", "2021-10-20")[0] == "US", "SEC code CA is California"
    country, why = hc.home_country_at("SAX.DE", "2019-05-28")
    assert country is None and "files nothing with SEC" in why


@pytest.mark.live
def test_factor_9_reads_canadas_finances_for_cameco():
    facts = mr.home_country_facts("2019-12-01", "CA", "US", "its 6-K")
    assert facts["Factor 9"].startswith("HOME_COUNTRY[CA]") and "GGGDTACAA188N" in facts["Factor 9"]
    assert "cycle phase EXPANSION" in facts["Factor 1"]


@pytest.mark.live
def test_the_home_country_line_gives_its_growth_and_unemployment():
    facts = mr.home_country_facts("2021-08-21", "SE", "US", "its 6-K")
    assert "real GDP " in facts["Factor 1"] and "on the year; unemployment " in facts["Factor 1"]
    assert "US VIX=" in facts["Factor 1"], "the US market's readings are named as such"


def test_the_us_economy_is_read_as_the_global_reference_only_when_switched_on(monkeypatch):
    """HOMM_US_AS_GLOBAL (2026-11-25, off until measured): Factors 1 and 8 read the
    US economy beside a listing whose country and issuer's home country are both
    outside it -- his questions ask about the global economy too (course-pdf-34
    S4.1.1, S4.1.8); the US standing for it is engineering judgment."""
    monkeypatch.setattr(hc, "home_country_at", lambda t, d: (None, "files nothing with SEC"))
    monkeypatch.setattr(mr, "_economy_lines",
                        lambda d, country, head, steps: {s: f"{head[:22]} for {s}" for s in steps})
    market = TickerMarketData(ticker="SAX.DE", listing_country="DE")
    fetcher = DataFetcher.__new__(DataFetcher)
    monkeypatch.delenv(mr.US_AS_GLOBAL_ENV, raising=False)
    off = fetcher.with_home_country(MacroEconomicData(), market, "2019-05-28")
    assert off.global_reference_facts == {} and home_country_lines(off, "Factor 1") == []
    monkeypatch.setenv(mr.US_AS_GLOBAL_ENV, "1")
    on = fetcher.with_home_country(MacroEconomicData(), market, "2019-05-28")
    assert home_country_lines(on, "Factor 1") == ["GLOBAL_REFERENCE[US] ( for Factor 1"]
    assert home_country_lines(on, "Factor 8") == ["GLOBAL_REFERENCE[US] ( for Factor 8"]
    assert home_country_lines(on, "Factor 9") == [], "the state's finances stay the listing's"
    # A US listing, or a US issuer listed abroad, already reads the US.
    assert mr.global_reference_facts("2019-05-28", "US", None) == {}
    assert mr.global_reference_facts("2019-05-28", "DE", "US") == {}


@pytest.mark.live
def test_the_global_reference_reads_the_us_economy_as_published():
    facts = mr.global_reference_facts("2019-05-28", "DE", None)
    assert set(facts) == {"Factor 1", "Factor 8"}
    assert facts["Factor 1"].startswith("GLOBAL_REFERENCE[US]") and "cycle phase " in facts["Factor 1"]
    assert "CPI " in facts["Factor 8"] and "wages " in facts["Factor 8"]
