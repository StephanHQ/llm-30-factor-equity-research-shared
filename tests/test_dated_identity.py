"""The company as it was on the analysis date (2026-11-25, src/dal/dated_identity.py).

The provider's profile -- name, sector, industry -- is today's. The two-reader
evaluation of 2026-11-24 found an analysis dated 2018 printed under the company's
2025 name and symbol, and classified by its 2025 business. Nothing a step reads
may say what happened after the date."""
import pytest

from src.dal import dated_identity as di
from src.dal import listings
from src.dal.listings import parse_listing
from src.dal.models import TickerMarketData
from src.router.masking import MASK_NAME, MASK_TICKER, Mask

META_SUB = {"name": "Meta Platforms, Inc.", "sic": "7370", "sicDescription": "Services-Computer Programming",
            "formerNames": [{"name": "Facebook Inc", "from": "2005-05-06T04:00:00.000Z",
                             "to": "2021-10-27T04:00:00.000Z"}]}


def test_a_listing_s_symbols_are_read_as_its_exchange_changed_them():
    assert [s for s, _ in listings.symbol_history("VRV.DE")] == ["BCK", "M8G", "VRV"]
    assert [s for s, _ in listings.symbol_history("BCK:XETR")] == ["BCK", "M8G", "VRV"]
    assert [s for s, _ in listings.symbol_history("LMT")] == ["LMT"]
    assert listings.symbol_on_date("VRV.DE", "2018-06-09") == "BCK"
    assert listings.symbol_on_date("VRV.DE", "2021-09-17") == "M8G"
    assert listings.symbol_on_date("VRV.DE", "2026-01-01") == "VRV"
    assert listings.symbol_on_date("SAX.DE", "2019-05-28") == "SAX"


def test_the_mask_hides_every_symbol_and_writes_back_the_one_of_the_date():
    mask = Mask("blockescence plc", "VRV.DE", ["Verve Group SE"], as_of_date="2018-06-09")
    shown = mask.apply("blockescence plc (BCK) is Verve Group SE today, VRV.DE, once M8G.DE.")
    for leaked in ("blockescence", "BCK", "Verve", "VRV", "M8G"):
        assert leaked not in shown, leaked
    assert mask.restore(f"{MASK_NAME} grew; {MASK_TICKER} fell") == "blockescence grew; BCK fell"
    # Without a date the symbol given is written back, as before.
    assert Mask("Lockheed Martin Corporation", "LMT").restore(MASK_TICKER) == "LMT"
    # No name of the date: the report names the company by its symbol of the date.
    assert Mask(None, "VRV.DE", ["Verve Group SE"], as_of_date="2021-09-17").restore(MASK_NAME) == "M8G"


def test_an_sec_filer_is_named_as_sec_records_its_name_on_the_date():
    lst = parse_listing("META:XNAS")
    name, basis = di.name_on_date(lst, "Meta Platforms, Inc.", "2021-02-11", META_SUB)
    assert name == "Facebook Inc" and basis == "SEC's record of the filer's names and the dates each was used"
    name, basis = di.name_on_date(lst, "Meta Platforms, Inc.", "2022-06-01", META_SUB)
    assert name == "Meta Platforms, Inc." and basis.startswith(di.PROFILE_TODAY)


def test_a_listing_outside_sec_takes_the_name_its_symbol_change_records():
    name, basis = di.name_on_date(parse_listing("BCK:XETR"), "Verve Group SE", "2018-06-09", {})
    assert name == "blockescence plc" and "Verve" not in basis and "2019" not in basis
    # A later change that records no name: no name of the date, and nothing after it said.
    name, basis = di.name_on_date(parse_listing("M8G:XETR"), "Verve Group SE", "2021-09-17", {})
    assert name is None and basis == "UNAVAILABLE: no dated record of its name on the date is read"
    name, _ = di.name_on_date(parse_listing("SAX:XETR"), "Ströer SE & Co. KGaA", "2019-05-28", {})
    assert name == "Ströer SE & Co. KGaA"


def test_the_profile_of_the_company_a_listing_became_is_not_its_industry_on_the_date():
    keep, line = di.industry_on_date(parse_listing("BCK:XETR"), "2018-06-09", {})
    assert keep is False
    assert line == "UNAVAILABLE for the date: no dated classification of the company is read"
    keep, line = di.industry_on_date(parse_listing("SAX:XETR"), "2019-05-28", {})
    assert keep is True and line == di.PROFILE_TODAY
    # The date decides, not whether the symbol given is the newest one.
    assert di.industry_on_date(parse_listing("VRV:XETR"), "2018-06-09", {})[0] is False
    assert di.industry_on_date(parse_listing("VRV:XETR"), "2025-06-01", {})[0] is True


def test_an_sec_filer_s_industry_code_of_the_date_stands_beside_the_profile(monkeypatch):
    import src.dal.peer_discovery as pd
    import src.dal.sec_edgar as se
    monkeypatch.setattr(se, "get_cik_for_ticker", lambda t: "1326801")
    monkeypatch.setattr(pd, "sic_at", lambda cik, d: "7370")
    keep, line = di.industry_on_date(parse_listing("META:XNAS"), "2021-02-11", META_SUB)
    assert keep is True
    assert line.endswith("SEC industry code on its latest annual report filed by the date: 7370 "
                         "(Services-Computer Programming)")
    # Another code on the date than today: the code alone, and nothing about the change.
    monkeypatch.setattr(pd, "sic_at", lambda cik, d: "7372")
    _, line = di.industry_on_date(parse_listing("META:XNAS"), "2021-02-11", META_SUB)
    assert line.endswith("filed by the date: 7372") and "7370" not in line and "today" in line


def test_the_market_record_carries_the_company_of_the_date(monkeypatch):
    monkeypatch.setattr(di, "_submissions", lambda listing: {})
    market = TickerMarketData(ticker="VRV.DE", company_name="Verve Group SE", sector="Technology",
                              industry="Software - Application", sector_industry_provenance="YAHOO_PROFILE_TODAY")
    dated = di.identity_of_the_date(market, parse_listing("BCK:XETR"), "2018-06-09")
    assert dated.company_name == "blockescence plc" and dated.company_name_provider == "Verve Group SE"
    assert dated.sector is None and dated.industry is None and dated.sector_industry_provenance == "UNAVAILABLE"
    same = di.identity_of_the_date(market.model_copy(update={"ticker": "SAX.DE", "company_name": "Ströer"}),
                                   parse_listing("SAX:XETR"), "2019-05-28")
    assert same.company_name == "Ströer" and same.company_name_provider is None
    assert same.industry == "Software - Application" and same.sector_industry_basis == di.PROFILE_TODAY


def test_the_dossier_says_what_the_name_and_the_industry_are():
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import FinancialStatementData, MacroEconomicData
    market = TickerMarketData(ticker="VRV.DE", company_name="blockescence plc", company_name_provider="Verve Group SE",
                              company_name_basis="the name it traded under on the date, from the issuer's own release",
                              sector_industry_basis="UNAVAILABLE for the date: no dated classification of the "
                                                    "company is read")
    dossier = CompanyContextDossier(ticker="VRV.DE", company_name="blockescence plc", sector=None, industry=None,
                                    analysis_date="2018-06-09", market=market, macro=MacroEconomicData(),
                                    financials=FinancialStatementData())
    text = dossier.format_dossier_text()
    assert "Name basis: the name it traded under on the date, from the issuer's own release" in text
    assert "Sector and industry basis: UNAVAILABLE for the date" in text
    assert "Verve" not in text


@pytest.mark.live
def test_sec_dates_the_names_of_a_renamed_filer():
    name, _ = di.name_on_date(parse_listing("META:XNAS"), "Meta Platforms, Inc.", "2021-02-11")
    assert name == "Facebook Inc"
