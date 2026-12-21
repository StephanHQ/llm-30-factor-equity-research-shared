"""His leading indicators as paths, a measured drawdown history, and both sides of the catalyst (2026-11-01).

Factor 1 asks whether indicators point to a change of phase and Factor 7 how to read the
market indicators and how large a drawdown could be (course-pdf-34.pdf S4.1.1, S4.1.7);
his chapter names the early indicators (course-pdf-28.pdf S5.1 pp.24-28). Factor 16 asks
separately for an internal and an external catalyst (S4.2.6).
"""
import numpy as np
import pandas as pd

from src.dal import fundamentals_history as fh, macro_regime as mr
from src.workflows.macro import evaluate_factor_1_sector_wind, evaluate_factor_7_macro_crv
from src.workflows.macro.step_01_sector_wind import LEADING_INDICATORS_ENV
from src.workflows.macro.step_07_macro_crv import MARKET_DRAWDOWN_ENV, MARKET_INDICATORS_ENV
from src.workflows.micro import evaluate_factor_16_catalysts
from src.workflows.micro.step_16_catalysts import CATALYST_SEPARATE_ENV
from tests.measured_fixtures import measured_fin, measured_macro, measured_market
from tests.measuring_router import MeasuringRouter, _StubDossier


def _monthly(start_year, end_year, value=lambda i: float(i)):
    months = [f"{y}-{m:02d}-01" for y in range(start_year, end_year + 1) for m in range(1, 13)]
    return {d: value(i) for i, d in enumerate(months)}


def test_a_path_is_the_latest_reading_and_eight_quarters_back_oldest_first():
    steps = mr._quarterly_steps(_monthly(2018, 2020))
    assert [d for d, _ in steps] == ["2018-12-01", "2019-03-01", "2019-06-01", "2019-09-01", "2019-12-01",
                                     "2020-03-01", "2020-06-01", "2020-09-01", "2020-12-01"]


def test_a_daily_series_takes_the_last_reading_of_each_step():
    daily = {"2020-11-30": 0.5, "2020-12-01": 0.6, "2021-02-10": 1.04, "2021-02-11": 1.05, "2020-11-11": 0.4}
    steps = dict(mr._quarterly_steps(daily, points=2))
    assert steps == {"2020-11-11": 0.4, "2021-02-11": 1.05}


def test_a_series_shorter_than_the_path_gives_what_it_has():
    assert [d for d, _ in mr._quarterly_steps({"2020-06-01": 1.0, "2020-12-01": 2.0})] == ["2020-06-01", "2020-12-01"]
    assert mr._quarterly_steps({}) == []


def _patch_fred(monkeypatch, histories, basis="as published on the date (ALFRED)"):
    monkeypatch.setattr(mr, "get_point_in_time_fred_history", lambda sid, d: histories.get(sid, {}))
    monkeypatch.setattr(mr, "fred_series_basis", lambda d: {s: basis for s in histories})
    monkeypatch.setattr(mr, "ALFRED_BASIS", "as published on the date (ALFRED)")


def test_the_us_reads_his_five_indicators(monkeypatch):
    _patch_fred(monkeypatch, {sid: _monthly(2019, 2020) for _, sid in mr.US_LEADING_INDICATORS})
    fact, prov = mr.leading_indicators_fact("2021-02-11", "US")
    assert prov == mr.PROVENANCE_REAL
    for name in ("the yield curve, 10y less 2y", "M2 money velocity", "consumer sentiment", "new orders", "housing starts",
                 "the inventory-to-sales ratio"):
        assert name in fact
    assert "(as published on the date) [T10Y2Y, M2V, UMCSENT, NEWORDER, HOUST, ISRATIO]" in fact
    assert "the US, " not in fact


def test_another_country_reads_its_own_series_and_no_us_figure_under_its_name(monkeypatch):
    ids = mr.FRED_SERIES_IDS_BY_COUNTRY["DE"]
    _patch_fred(monkeypatch, {ids["treasury_10y_yield"]: _monthly(2018, 2018, lambda i: 1.0),
                              ids["short_rate_3m"]: _monthly(2018, 2018, lambda i: -0.25),
                              ids["consumer_sentiment"]: _monthly(2018, 2018)})
    fact, _ = mr.leading_indicators_fact("2019-05-28", "de")
    assert "the yield curve of DE, 10y less 3m (percentage points): " in fact and "1.25" in fact
    assert "consumer confidence survey of DE" in fact
    assert "T10Y2Y" not in fact and "UMCSENT" not in fact and "M2V" not in fact


def test_another_country_has_the_us_lines_beside_its_own_and_labelled(monkeypatch):
    ids = mr.FRED_SERIES_IDS_BY_COUNTRY["DE"]
    _patch_fred(monkeypatch, {ids["consumer_sentiment"]: _monthly(2018, 2018), "T10Y2Y": _monthly(2018, 2018, lambda i: 0.5)})
    fact, _ = mr.leading_indicators_fact("2019-05-28", "DE")
    assert "consumer confidence survey of DE" in fact and "the US, the yield curve, 10y less 2y (percentage points): " in fact
    assert fact.index("consumer confidence survey of DE") < fact.index("the US, the yield curve")


def test_a_series_from_todays_file_says_so_and_no_series_reads_unavailable(monkeypatch):
    _patch_fred(monkeypatch, {"M2V": _monthly(2019, 2020)}, basis="today's FRED file, period-end rule")
    assert "except today's file for M2V" in mr.leading_indicators_fact("2021-02-11", "US")[0]
    _patch_fred(monkeypatch, {})
    assert mr.leading_indicators_fact("2021-02-11", "US") == (None, mr.PROVENANCE_UNAVAILABLE)
    assert mr.leading_indicators_fact("2021-02-11", None) == (None, mr.PROVENANCE_UNAVAILABLE)


def _patch_drawdown(monkeypatch, prices, cape, z_now=0.0, prov="REAL"):
    monkeypatch.setattr(mr, "fetch_shiller_price_series", lambda: prices)
    monkeypatch.setattr(mr, "fetch_shiller_cape_series", lambda: cape)
    monkeypatch.setattr(mr, "get_point_in_time_shiller_cape_zscore", lambda d: (z_now, prov))
    monkeypatch.setattr(mr, "_elapsed_observation_dates", lambda series, d: sorted(k for k in series if k < d))


def test_the_drawdown_is_measured_only_from_months_whose_year_had_passed(monkeypatch):
    def price(i):
        return 100.0 + i if i != 300 else 50.0     # one crash, month 300
    prices = _monthly(1990, 2019, price)
    cape = _monthly(1990, 2019, lambda i: 20.0 + (i % 7))
    _patch_drawdown(monkeypatch, prices, cape, z_now=0.0)
    fact, prov = mr.market_drawdown_history_fact("2020-01-15")
    assert prov == mr.PROVENANCE_REAL
    assert "CAPE z-score on the date +0.00" in fact
    assert "After all " in fact and "Engineering judgment, not his rule" in fact
    assert "at worst 87% (from 2014-" in fact, "the windows before the crash month, in 2014-2015, reach it"
    early = mr.market_drawdown_history_fact("2014-12-15")[0]
    assert "at worst 87%" not in early, "the crash, month 300 (2015-01), is not known yet on that date"


def test_a_market_that_only_rose_has_no_loss_to_report_below_its_start(monkeypatch):
    prices = _monthly(1990, 2019)
    cape = _monthly(1990, 2019, lambda i: 20.0 + (i % 5))
    _patch_drawdown(monkeypatch, {k: v + 100.0 for k, v in prices.items()}, cape)
    assert "a median 0% below the starting level" in mr.market_drawdown_history_fact("2020-01-15")[0]


def test_no_zscore_reads_unavailable(monkeypatch):
    _patch_drawdown(monkeypatch, {}, {}, z_now=None, prov="UNAVAILABLE")
    assert mr.market_drawdown_history_fact("2020-01-15") == (None, mr.PROVENANCE_UNAVAILABLE)


def _run_f1(macro):
    router = MeasuringRouter()
    evaluate_factor_1_sector_wind(measured_market(ticker="XYZ", sector="Industrials"), macro, router=router, dossier=_StubDossier())
    return router.measured


def _run_f7(macro):
    router = MeasuringRouter()
    evaluate_factor_7_macro_crv(measured_market(ticker="XYZ", sector="Industrials"), macro, router=router, dossier=_StubDossier())
    return router.measured


def test_factor_1_reads_the_paths_by_default_and_factor_7_does_not(monkeypatch):
    """Split 2026-11-12: Factor 1's leading indicators are on by default, Factor 7's market
    indicators have their own switch, off, which Factor 1's switch does not reach."""
    monkeypatch.delenv(LEADING_INDICATORS_ENV, raising=False)
    monkeypatch.delenv(MARKET_INDICATORS_ENV, raising=False)
    macro = measured_macro(leading_indicators_fact="the yield curve: 2021-02 1.05", leading_indicators_provenance="REAL")
    text = _run_f1(macro)
    assert "HIS LEADING INDICATORS, each as a path over two years" in text and "the yield curve: 2021-02 1.05" in text
    assert "UNAVAILABLE -- no leading indicator" in _run_f1(measured_macro())
    assert "LEADING_INDICATORS" not in _run_f7(macro)
    monkeypatch.setenv(LEADING_INDICATORS_ENV, "1")
    assert "LEADING_INDICATORS" not in _run_f7(macro), "Factor 1's switch no longer reaches Factor 7"


def test_factor_1_asks_the_old_way_with_the_switch_at_zero(monkeypatch):
    monkeypatch.setenv(LEADING_INDICATORS_ENV, "0")
    macro = measured_macro(leading_indicators_fact="the yield curve: 2021-02 1.05", leading_indicators_provenance="REAL")
    assert "LEADING_INDICATORS" not in _run_f1(macro)


def test_with_the_switch_factor_7_reads_bands_paths_and_drawdown(monkeypatch):
    monkeypatch.setenv(MARKET_INDICATORS_ENV, "1")
    text = _run_f7(measured_macro(leading_indicators_fact="the yield curve: 2021-02 1.05", leading_indicators_provenance="REAL",
                                  market_drawdown_history_fact="S&P composite ... at worst 46%",
                                  market_drawdown_history_provenance="REAL",
                                  shiller_cape_pe=30.0, shiller_cape_zscore=1.9, shiller_cape_zscore_provenance="REAL"))
    assert "the rate band the listing country's policy rate): SHILLER_CAPE 30.00x (z=+1.90)" in text
    assert "the yield curve: 2021-02 1.05" in text and "HISTORICAL_DRAWDOWN: S&P composite ... at worst 46%" in text
    gaps = _run_f7(measured_macro())
    assert "UNAVAILABLE -- no valuation band" in gaps and "UNAVAILABLE -- the valuation history" in gaps


def test_with_the_switch_factor_7_reads_the_sector_funds_beta_and_states_the_ratio(monkeypatch):
    monkeypatch.setenv(MARKET_INDICATORS_ENV, "1")
    router = MeasuringRouter()
    market = measured_market(ticker="XYZ", sector="Industrials", sector_etf_ticker="XLI", sector_etf_scope="SECTOR",
                             sector_etf_market_beta=1.11, sector_etf_market_beta_provenance="OLS_VS_SPY_DAILY")
    evaluate_factor_7_macro_crv(market, measured_macro(), router=router, dossier=_StubDossier())
    assert "SECTOR_MARKET_BETA: sector ETF (XLI) against SPY, weekly over two years: 1.11" in router.measured
    assert "the ratio of upside times its probability to downside times its probability" in router.measured
    assert "SECTOR_MARKET_BETA: UNAVAILABLE -- no comparison fund's beta" in _run_f7(measured_macro())


def test_an_industry_fund_has_the_sectors_fund_beside_it(monkeypatch):
    from src.workflows.macro import step_07_macro_crv as step
    monkeypatch.setenv(MARKET_INDICATORS_ENV, "1")
    monkeypatch.setenv(MARKET_DRAWDOWN_ENV, "0")
    monkeypatch.setattr(step, "resolve_sector_etf", lambda sector, listing: "XLI")
    monkeypatch.setattr(step, "compute_point_in_time_weekly_beta", lambda ticker, date: {"XLI": 1.09}[ticker])
    dossier = _StubDossier()
    dossier.analysis_date = "2021-02-11"
    router = MeasuringRouter()
    market = measured_market(ticker="XYZ", sector="Industrials", listing_id="XYZ:XNYS", sector_etf_ticker="ITA", sector_etf_scope="INDUSTRY",
                             sector_etf_market_beta=1.2, sector_etf_market_beta_provenance="OLS_VS_SPY_DAILY")
    evaluate_factor_7_macro_crv(market, measured_macro(), router=router, dossier=dossier)
    assert ("SECTOR_MARKET_BETA: industry ETF (ITA) against SPY, weekly over two years: 1.20; "
            "sector ETF (XLI) against SPY, weekly over two years: 1.09") in router.measured


def _weekly_prices(returns, start="2019-01-04"):
    days = pd.date_range(start, periods=len(returns) + 1, freq="W-FRI")
    return pd.DataFrame({"Close": np.exp(np.cumsum([0.0] + list(returns))) * 100.0}, index=days)


def _patch_prices(monkeypatch, histories):
    from src.dal import sqlite_cache
    monkeypatch.setattr(sqlite_cache.GLOBAL_DIRECT_FETCHER, "get_or_fetch_history", lambda t, start, end: histories.get(t))


def test_the_weekly_beta_measures_the_slope_on_weeks(monkeypatch):
    market_returns = [0.02 if i % 2 else -0.015 for i in range(104)]
    _patch_prices(monkeypatch, {"SPY": _weekly_prices(market_returns), "FUND": _weekly_prices([2 * r for r in market_returns])})
    assert fh.compute_point_in_time_weekly_beta("FUND", "2021-01-01") == 2.0


def test_the_weekly_beta_reads_none_below_a_year_of_weeks_or_without_prices(monkeypatch):
    market_returns = [0.02 if i % 2 else -0.015 for i in range(40)]
    _patch_prices(monkeypatch, {"SPY": _weekly_prices(market_returns), "FUND": _weekly_prices(market_returns)})
    assert fh.compute_point_in_time_weekly_beta("FUND", "2021-01-01") is None
    assert fh.compute_point_in_time_weekly_beta("NONE", "2021-01-01") is None


def test_an_index_like_series_keeps_its_decimals_in_the_path():
    assert mr._indicator_path("survey", {"2019-04-01": 100.85}) == "survey: 2019-04 100.85"
    assert mr._indicator_path("orders", {"2019-04-01": 68766.4}) == "orders: 2019-04 68,766"


def test_the_sector_beta_stays_out_of_factor_7_without_the_switch(monkeypatch):
    monkeypatch.delenv(MARKET_INDICATORS_ENV, raising=False)
    monkeypatch.delenv(LEADING_INDICATORS_ENV, raising=False)
    assert "SECTOR_MARKET_BETA" not in _run_f7(measured_macro())


def _run_f16():
    router = MeasuringRouter()
    evaluate_factor_16_catalysts(measured_market(ticker="XYZ", sector="Industrials"), measured_fin(),
                                 router=router, dossier=_StubDossier())
    return router.measured


def test_the_catalyst_rubric_is_unchanged_by_default_and_separates_the_two_with_the_switch(monkeypatch):
    monkeypatch.delenv(CATALYST_SEPARATE_ENV, raising=False)
    off = _run_f16()
    assert "Item 7 (MD&A) and Item 1A (Risk Factors) are where pending events and their timing are disclosed" in off
    assert "EACH ANSWERED ON ITS OWN" not in off
    monkeypatch.setenv(CATALYST_SEPARATE_ENV, "1")
    on = _run_f16()
    assert "THE INTERNAL OR DIRECT CATALYST" in on and "THE EXTERNAL OR INDIRECT CATALYST" in on
    assert "its own filing rarely names it" in on
    assert "are where pending events and their timing are disclosed" not in on, "the pointer now covers the internal one only"


def test_industry_evidence_is_off_by_default_and_gives_factors_2_and_6_tools_and_a_line_when_on(monkeypatch):
    """Factors 2 and 6 read the industry through the company's own filing (2026-11-01)."""
    from src.router import step_tools
    from src.workflows.macro import evaluate_factor_2_demographics, evaluate_factor_6_industry_success
    from tests.measured_fixtures import measured_market, measured_macro
    from tests.measuring_router import MeasuringRouter, _StubDossier
    monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", "0")
    monkeypatch.delenv(step_tools.ENV, raising=False)
    market = measured_market(ticker="XYZ", sector="Industrials", industry="Packaged Foods")

    def texts():
        out = []
        for evaluate in (evaluate_factor_2_demographics, evaluate_factor_6_industry_success):
            router = MeasuringRouter()
            evaluate(market, measured_macro(), router=router, dossier=_StubDossier())
            out.append(router.measured)
        return out

    monkeypatch.delenv(step_tools.INDUSTRY_EVIDENCE_ENV, raising=False)
    assert not step_tools.enabled_for("Factor 2") and not step_tools.enabled_for("Factor 6")
    assert all("INDEPENDENT EVIDENCE ON THE INDUSTRY" not in t for t in texts())

    monkeypatch.setenv(step_tools.INDUSTRY_EVIDENCE_ENV, "1")
    assert step_tools.enabled_for("Factor 2") and step_tools.enabled_for("Factor 6")
    assert not step_tools.enabled_for("Factor 3"), "only the two steps"
    f2, f6 = texts()
    assert "INDEPENDENT EVIDENCE ON THE INDUSTRY" in f2 and "Nachfrage > = < Angebot?" in f2
    assert "INDEPENDENT EVIDENCE ON THE INDUSTRY" in f6 and "Industrie, Branche, Land, Politik, Währung" in f6


def test_with_the_drawdown_switch_factor_7_reads_the_markets_fall_to_date(monkeypatch):
    """2026-11-13, HOMM_MARKET_DRAWDOWN (on by default): his question how large the possible
    drawdown is had only monthly valuation averages, which at 2020-03-23 still read
    February's level after a fall of about a third. With the switch the step sees the
    listing's home index on the date and its fall from its highs."""
    monkeypatch.setenv(MARKET_DRAWDOWN_ENV, "0")
    monkeypatch.delenv(MARKET_INDICATORS_ENV, raising=False)
    assert "MARKET_LEVEL_AND_FALL_TO_DATE" not in _run_f7(measured_macro()), "=0 asks the old way"
    monkeypatch.delenv(MARKET_DRAWDOWN_ENV, raising=False)  # on by default since 2026-11-13
    monkeypatch.setattr(fh, "market_fall_to_date_fact", lambda symbol, name, d: f"the {name} ({symbol}) on {d}")
    router = MeasuringRouter()
    market = measured_market(ticker="XYZ", sector="Industrials", listing_id="XYZ:XETR")
    evaluate_factor_7_macro_crv(market, measured_macro(), router=router, dossier=_StubDossier(analysis_date="2020-03-23"))
    assert "MARKET_LEVEL_AND_FALL_TO_DATE: the DAX (^GDAXI) on 2020-03-23" in router.measured
    assert "how far the market has already fallen by the date" in router.measured
    assert "MARKET_LEVEL_AND_FALL_TO_DATE: UNAVAILABLE" in _run_f7(measured_macro()), "no listing, no index"


def test_factor_7_says_a_measured_beta_at_or_below_zero_and_why_it_gives_no_reading():
    """2026-11-13: a beta measured at or below zero read "UNAVAILABLE" with nothing
    else, beside a basis naming the weeks it rests on."""
    router = MeasuringRouter()
    market = measured_market(ticker="XYZ", sector="Industrials", beta=-0.17, beta_provenance="OLS_VS_HOME_INDEX_WEEKLY",
                             beta_basis="against the DAX (^GDAXI), from 84 weekly returns over the two years to the date")
    evaluate_factor_7_macro_crv(market, measured_macro(), router=router, dossier=_StubDossier())
    assert ("REAL_POINT_IN_TIME_BETA: UNAVAILABLE (measured at -0.17: a beta at or below zero gives no offensive or "
            "defensive reading) (against the DAX (^GDAXI), from 84 weekly returns") in router.measured
    plain = MeasuringRouter()
    evaluate_factor_7_macro_crv(measured_market(ticker="XYZ", sector="Industrials", beta=1.2,
                                                beta_provenance="OLS_VS_SPY_DAILY"),
                                measured_macro(), router=plain, dossier=_StubDossier())
    assert "REAL_POINT_IN_TIME_BETA: 1.20 (MILDLY_OFFENSIVE)" in plain.measured
