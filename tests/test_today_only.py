"""Fetched live is not the same as valid only today (SOURCING_PLAN.md 1.6).

"YFINANCE_LIVE" used to mark both a 1-year return read from price history up
to the analysis date and yfinance's live quote fields, which exist for today
only. The two now carry different tags, and a dated run that meets a
TODAY_ONLY_* value raises: that is a programming error, never a data gap.
"""
from typing import Any, cast

import pytest

from src.dal import fundamentals_history as fh
from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData


def test_a_today_only_value_in_a_dated_run_raises_and_names_the_field():
    market = TickerMarketData(ticker="X", short_percent_of_float=0.12,
                              market_data_provenance=fh.PROVENANCE_TODAY_ONLY_QUOTE)
    with pytest.raises(fh.TodayOnlyInDatedRun, match="market.market_data_provenance"):
        fh.assert_no_today_only("2021-02-11", market=market)
    fh.assert_no_today_only(None, market=market)  # a live run may read today's quote


def test_dated_tags_and_todays_profile_pass_the_guard():
    market = TickerMarketData(ticker="X", sector="Industrials",
                              sector_industry_provenance=fh.PROVENANCE_YAHOO_PROFILE_TODAY,
                              market_data_provenance=fh.PROVENANCE_YAHOO_PRICE_HISTORY,
                              sector_etf_1y_return_provenance=fh.PROVENANCE_YAHOO_PRICE_HISTORY)
    fh.assert_no_today_only("2021-02-11", market=market, macro=MacroEconomicData(),
                            financials=FinancialStatementData(ticker="X"), nothing=None)
    assert not fh.is_today_only(fh.PROVENANCE_YAHOO_PROFILE_TODAY)
    assert fh.is_today_only(fh.PROVENANCE_TODAY_ONLY_FORWARD_CONSENSUS)


def test_the_pipeline_refuses_a_dated_run_that_read_a_today_only_value():
    from src.dal.chart_plotter import ChartPlotterService
    from src.dal.data_fetcher import DataFetcher
    from src.pipeline import Homm30FactorPipeline
    from src.router.llm_router import LLMRouter

    class _Router:
        def is_llm_available(self):
            return True

        def run_summary(self):
            return {}

        def begin_run(self):
            pass

    class _Fetcher:
        def fetch_market_data(self, listing: Any, as_of_date: Any = None):
            return TickerMarketData(ticker="SAX.DE", listing_country="DE", forward_pe=14.0,
                                    forward_pe_provenance=fh.PROVENANCE_TODAY_ONLY_FORWARD_CONSENSUS)

        def with_discovered_peers(self, market, listing, as_of_date):
            return market

        def with_policy_exposure(self, market, listing, as_of_date):
            return market

        def with_comparison_fund(self, market, listing, as_of_date):
            return market

        def with_fund_flows(self, market, listing, as_of_date):
            return market

        def with_insider_register(self, market, listing, as_of_date):
            return market

        def with_home_country(self, macro, market, as_of_date):
            return macro

        def fetch_macro_data(self, as_of_date=None, country=None):
            return MacroEconomicData()

        def fetch_financial_statements(self, listing, as_of_date=None):
            return FinancialStatementData(ticker="SAX.DE")

    pipeline = Homm30FactorPipeline(data_fetcher=cast(DataFetcher, _Fetcher()), router=cast(LLMRouter, _Router()),
                                    chart_plotter=cast(ChartPlotterService, object()))
    with pytest.raises(fh.TodayOnlyInDatedRun, match="forward_pe_provenance"):
        pipeline.analyze_ticker("SAX:XETR", as_of_date="2019-05-28", auto_export=False, skip_charts=True)


@pytest.mark.live
def test_a_dated_market_record_carries_no_today_only_tag():
    from src.dal.data_fetcher import DataFetcher

    m = DataFetcher(use_cache=False).fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    provs = {k: getattr(m, k) for k in type(m).model_fields if k.endswith("_provenance")}
    assert not [k for k, v in provs.items() if fh.is_today_only(v)], provs
    assert m.sector_industry_provenance == fh.PROVENANCE_YAHOO_PROFILE_TODAY
    assert m.market_data_provenance == fh.PROVENANCE_YAHOO_PRICE_HISTORY
    assert m.sector_etf_1y_return_provenance == fh.PROVENANCE_YAHOO_PRICE_HISTORY
