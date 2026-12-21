"""SYMBOL:MIC listings: the pipeline is told where a security trades, never guesses."""
import re
from typing import cast

import pytest

from src.dal.listings import (EXCHANGES, SYMBOL_CHANGES, Listing, ListingError, check_symbol_date,
                              parse_listing, same_security_symbols)


@pytest.mark.parametrize("raw, symbol, mic, yahoo, country, currency, sec", [
    ("LMT:XNYS", "LMT", "XNYS", "LMT", "US", "USD", "LMT"),
    ("CCJ:XNYS", "CCJ", "XNYS", "CCJ", "US", "USD", "CCJ"),
    ("OTLY:XNAS", "OTLY", "XNAS", "OTLY", "US", "USD", "OTLY"),
    ("ATEC:XNAS", "ATEC", "XNAS", "ATEC", "US", "USD", "ATEC"),
    ("SAX:XETR", "SAX", "XETR", "SAX.DE", "DE", "EUR", None),
    ("M8G:XETR", "M8G", "XETR", "VRV.DE", "DE", "EUR", None),   # traded as VRV since 2025-05-12
    ("CCO:XTSE", "CCO", "XTSE", "CCO.TO", "CA", "CAD", None),
    ("brk-b:xnys", "BRK-B", "XNYS", "BRK-B", "US", "USD", "BRK-B"),
])
def test_every_attribute_is_read_from_the_exchange_row(raw, symbol, mic, yahoo, country, currency, sec):
    listing = parse_listing(raw)
    assert (listing.symbol, listing.mic) == (symbol, mic)
    assert listing.id == f"{symbol}:{mic}"
    assert listing.yahoo_symbol == yahoo
    assert listing.country == country
    assert listing.currency == currency
    assert listing.sec_symbol == sec


@pytest.mark.parametrize("raw", [
    "LMT",            # bare symbol: the exchange is not guessed
    "SAX.DE",         # a provider symbol is not a listing
    "SAX.DE:XETR",    # nor may a provider suffix ride along
    "LMT:NYSE",       # an exchange name is not a MIC
    ":XNYS",
    "LMT:XNYS:X",
    "",
    None,
])
def test_anything_that_is_not_symbol_colon_known_mic_is_rejected(raw):
    with pytest.raises(ListingError):
        parse_listing(raw)


def test_a_foreign_listing_is_never_sec_covered_even_if_its_root_is_a_us_ticker():
    # "SAX" is also a US exchange ticker; the Xetra listing must never be looked up at SEC.
    assert parse_listing("SAX:XETR").sec_symbol is None


def test_london_is_quoted_in_pence():
    assert EXCHANGES["XLON"].currency == "GBX"


def test_listing_passes_through_unchanged():
    listing = Listing("LMT", "XNYS")
    assert parse_listing(listing) is listing


def test_a_changed_symbol_keeps_its_name_and_reads_prices_under_the_new_one():
    """Yahoo answers M8G.DE with "Quote not found" and files the whole history
    under VRV.DE (2026-10-08): the case had no price, sector or industry."""
    m8g = parse_listing("M8G:XETR")
    assert m8g.id == "M8G:XETR" and m8g.symbol == "M8G"
    assert m8g.current_symbol == "VRV" and m8g.yahoo_symbol == "VRV.DE"
    assert m8g.currency == "EUR" and m8g.sec_symbol is None
    assert parse_listing("SAX:XETR").current_symbol == "SAX", "no change, no new symbol"


def test_the_old_symbol_names_the_listing_only_before_the_change():
    m8g = parse_listing("M8G:XETR")
    check_symbol_date(m8g, "2021-09-17")   # a date under M8G
    check_symbol_date(m8g, "2025-05-11")   # the last day under M8G
    for day in ("2025-05-12", "2026-10-12"):
        with pytest.raises(ListingError, match="VRV:XETR"):
            check_symbol_date(m8g, day)
    check_symbol_date(parse_listing("LMT:XNYS"), "2026-10-12")


def test_a_symbol_names_the_listing_only_from_its_first_day():
    """M8G:XETR at 2018-06-09 named a symbol the exchange gave the company a year
    later (2026-10-25): Homm's case date is under BCK. A changed symbol is read
    under its newest one, through every change."""
    bck = parse_listing("BCK:XETR")
    assert bck.current_symbol == "VRV" and bck.yahoo_symbol == "VRV.DE"
    check_symbol_date(bck, "2018-06-09")                     # the case's own date
    with pytest.raises(ListingError, match="name it M8G:XETR"):
        check_symbol_date(bck, "2019-06-17")
    with pytest.raises(ListingError, match="name it BCK:XETR"):
        check_symbol_date(parse_listing("M8G:XETR"), "2018-06-09")
    with pytest.raises(ListingError, match="name it M8G:XETR"):
        check_symbol_date(parse_listing("VRV:XETR"), "2021-09-17")
    check_symbol_date(parse_listing("VRV:XETR"), "2025-05-12")


def test_a_security_is_the_same_under_its_old_and_new_provider_symbols():
    assert same_security_symbols("VRV.DE") == {"VRV.DE", "M8G.DE", "BCK.DE"}
    assert same_security_symbols("m8g.de") == {"VRV.DE", "M8G.DE", "BCK.DE"}
    assert same_security_symbols("SAX.DE") == {"SAX.DE"}


@pytest.mark.parametrize("old", sorted(SYMBOL_CHANGES))
def test_every_symbol_change_is_a_dated_and_sourced_listing(old):
    change = SYMBOL_CHANGES[old]
    listing = parse_listing(old)
    assert listing.id == old
    assert parse_listing(f"{change.new_symbol}:{listing.mic}").symbol == change.new_symbol
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", change.effective)
    assert change.source.strip()


def test_the_pipeline_refuses_the_old_symbol_after_the_change_before_fetching_anything():
    from src.dal.chart_plotter import ChartPlotterService
    from src.dal.data_fetcher import DataFetcher
    from src.pipeline import Homm30FactorPipeline
    from src.router.llm_router import LLMRouter

    class _Router:
        def is_llm_available(self):
            return True

    class _NoFetch:
        def __getattr__(self, name):
            raise AssertionError(f"{name} was called for a refused listing")

    pipeline = Homm30FactorPipeline(data_fetcher=cast(DataFetcher, _NoFetch()), router=cast(LLMRouter, _Router()),
                                    chart_plotter=cast(ChartPlotterService, _NoFetch()))
    with pytest.raises(ListingError, match="VRV:XETR"):
        pipeline.analyze_ticker("M8G:XETR", as_of_date="2025-06-02")


@pytest.mark.live
def test_m8g_is_priced_at_its_case_date_under_the_new_symbol():
    from src.dal.data_fetcher import DataFetcher

    m = DataFetcher(use_cache=False).fetch_market_data("M8G:XETR", as_of_date="2021-09-17")
    assert m.current_price is not None and abs(m.current_price - 5.605) < 0.01, m.current_price
    assert m.company_name, "the market profile was found"
    # The profile is of the company the listing became after its 2025 change of
    # symbol, so its sector and industry are withheld for the date
    # (2026-11-25, src/dal/dated_identity.py) -- not read as the 2021 company's.
    assert m.sector is None and m.industry is None and m.sector_industry_provenance == "UNAVAILABLE"


@pytest.mark.live
def test_blockescence_is_priced_at_homms_entry_date():
    """The case's own date (course-pdf-41: 'am 09.06.2018 zu einem Kurs von 1,47 USD'),
    a Saturday: the price is Friday's close, in euros, under VRV.DE."""
    from src.dal.data_fetcher import DataFetcher

    m = DataFetcher(use_cache=False).fetch_market_data("BCK:XETR", as_of_date="2018-06-09")
    assert m.trading_currency == "EUR"
    assert m.current_price is not None and 0.5 < m.current_price < 3.0
