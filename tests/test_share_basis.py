"""The share basis of a dated price (2026-10-25). A split after the analysis
date puts the whole price history on a later share basis than the documents of
the date: Oatly's close of 2021-08-20 reads USD 312.60 after its 1:20 reverse
split of 2025-02-18, beside a prospectus pricing the IPO at USD 17. The dossier
and Factor 15 say which basis the price is on, and say nothing when no split
followed the date."""
import pytest

from src.dal.dossier import CompanyContextDossier
from src.dal.fundamentals_history import share_basis_note
from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData

REVERSE_SPLIT = dict(price_splits_after_date=[("2025-02-18", 0.05)], price_split_factor_after_date=0.05)


def _market(**overrides) -> TickerMarketData:
    base = dict(ticker="OTLY", trading_currency="USD", current_price=312.60, fifty_two_week_low=297.40,
                fifty_two_week_high=580.00, market_data_provenance="YAHOO_PRICE_HISTORY",
                price_basis_date="2026-10-24")
    base.update(overrides)
    return TickerMarketData(**base)


def test_the_note_gives_the_price_on_the_dates_own_basis():
    note = share_basis_note(_market(**REVERSE_SPLIT))
    assert note is not None
    assert note.startswith("SHARE BASIS: these prices are on the share basis of 2026-10-24")
    assert "(2025-02-18: 0.05 new shares per old; a factor of 0.05)" in note
    assert "the price was USD 15.63, its 52-week range USD 14.87 - USD 29.00" in note


def test_no_split_after_the_date_says_nothing():
    assert share_basis_note(_market(price_split_factor_after_date=1.0)) is None
    assert share_basis_note(_market(price_basis_date=None, **REVERSE_SPLIT)) is None
    assert share_basis_note(_market(current_price=None, **REVERSE_SPLIT)) is None


def test_an_unread_split_history_says_so():
    note = share_basis_note(_market())          # the factor was not read
    assert note is not None and note.startswith("SHARE BASIS: UNAVAILABLE")


def _dossier_text(market: TickerMarketData) -> str:
    return CompanyContextDossier(ticker="OTLY", company_name="Oatly Group AB", sector=None, industry=None,
                                 analysis_date="2021-08-21", market=market, macro=MacroEconomicData(),
                                 financials=FinancialStatementData(ticker="OTLY")).format_dossier_text()


def test_the_dossier_prints_the_basis_beside_the_price_only_after_a_split():
    after = _dossier_text(_market(**REVERSE_SPLIT))
    price_line = next(line for line in after.splitlines() if line.startswith("- Current Price:"))
    following = after.splitlines()[after.splitlines().index(price_line) + 1]
    assert following.startswith("- SHARE BASIS: these prices are on the share basis of 2026-10-24")
    assert "SHARE BASIS" not in _dossier_text(_market(price_split_factor_after_date=1.0))


def test_factor_15_states_the_basis_of_its_market_price():
    from src.workflows.micro import evaluate_factor_15_dcf_npv
    from tests.test_factor_scoring_fixes import _financials, _scored
    _, router = _scored(evaluate_factor_15_dcf_npv, _financials(), _market(**REVERSE_SPLIT), archetype=None)
    assert ("MARKET_PRICE_AS_OF_DATE: USD 312.60 (share basis of 2026-10-24, after a later split; "
            "USD 15.63 on the date's own basis)") in router.measured
    _, router = _scored(evaluate_factor_15_dcf_npv, _financials(), _market(price_split_factor_after_date=1.0),
                        archetype=None)
    assert "MARKET_PRICE_AS_OF_DATE: USD 312.60" in router.measured     # no later split: the price alone
    assert "on the date's own basis" not in router.measured


@pytest.mark.live
def test_oatlys_2021_price_carries_its_later_reverse_split():
    from src.dal.data_fetcher import DataFetcher
    m = DataFetcher(use_cache=False).fetch_market_data("OTLY:XNAS", as_of_date="2021-08-21")
    assert m.price_split_factor_after_date == pytest.approx(0.05)
    assert m.price_splits_after_date == [("2025-02-18", 0.05)]
    assert m.current_price is not None and m.current_price * 0.05 == pytest.approx(15.63, abs=0.05)
