"""Step 5's dividend-yield band (SOURCING_PLAN.md 1.5).

Homm asks "How is the dividend yield developing?" and reads the S&P 500's yield
against its mean and standard deviations over "the last 30 years", a low yield
being the rich extreme (course-pdf-28.pdf pp.37-38). The engine had no dividend
yield at all; it now reads Shiller's D / P from the workbook it already fetches.
"""
import pytest

from src.dal import macro_regime as mr
from src.dal.models import MacroEconomicData
from src.workflows.macro.step_05_bandranges import _f5_gather_composite_inputs


def _monthly(start_year: int, end_year: int, value) -> dict:
    return {f"{y:04d}-{m:02d}-01": value(y, m) for y in range(start_year, end_year + 1) for m in range(1, 13)}


def test_the_z_score_is_against_the_30_years_before_the_date(monkeypatch):
    # Yields of ~5 % before 1991, ~2 % (with some spread) after -- the shift Homm
    # describes. Over the whole record the old yields set the mean and widen the
    # spread; over the last 30 years -- his window -- they do not, and the same
    # 1.0 % reads differently.
    series = {**_monthly(1950, 1990, lambda y, m: 5.0), **_monthly(1991, 2020, lambda y, m: 2.0 + 0.3 * ((m % 3) - 1))}
    # January is knowable on 2021-02-11 once February's row proves its period ended
    # (macro_regime's period-has-elapsed rule).
    series["2021-01-01"] = series["2021-02-01"] = 1.0
    monkeypatch.setattr(mr, "fetch_shiller_dividend_yield_series", lambda: series)

    value, prov = mr.get_point_in_time_sp500_dividend_yield("2021-02-11")
    assert (value, prov) == (1.0, mr.PROVENANCE_REAL)
    z, z_prov = mr.get_point_in_time_sp500_dividend_yield_zscore("2021-02-11")
    window_only = mr._real_point_in_time_zscore({k: v for k, v in series.items() if k >= "1991-02-11"},
                                                "2021-02-11", 1.0)
    assert z == window_only and z_prov == mr.PROVENANCE_REAL
    assert z != mr._real_point_in_time_zscore(series, "2021-02-11", 1.0), "the 1950-1990 yields stay out"


def test_a_series_that_stopped_long_before_the_date_is_stale_not_current(monkeypatch):
    monkeypatch.setattr(mr, "fetch_shiller_dividend_yield_series", lambda: _monthly(1990, 2020, lambda y, m: 2.0))
    assert mr.get_point_in_time_sp500_dividend_yield("2022-06-30")[1] == mr.PROVENANCE_STALE_CARRIED_FORWARD


def test_step5_reads_a_low_yield_as_the_rich_extreme():
    macro = MacroEconomicData(sp500_dividend_yield_pct=1.32, sp500_dividend_yield_zscore=-1.35,
                              sp500_dividend_yield_zscore_provenance="REAL")
    by_name = {i["name"]: i for i in _f5_gather_composite_inputs(macro)}
    assert by_name["SP500_DIVIDEND_YIELD"]["signed_zscore"] == 1.35, "a yield at its lows adds to richness"


@pytest.mark.live
def test_the_real_yield_matches_homms_reading_of_it():
    series = mr.fetch_shiller_dividend_yield_series()
    since_1992 = [v for k, v in series.items() if "1992-01-01" <= k < "2022-01-01"]
    assert 1.8 < sum(since_1992) / len(since_1992) < 2.1, "his mean for the last 30 years is about 1.93 %"
    z, prov = mr.get_point_in_time_sp500_dividend_yield_zscore("2021-09-17")
    assert prov == mr.PROVENANCE_REAL and z is not None and z < -1.0, "2021: lowest since the dot-com bubble"


# ---------------------------------------------------------------------------
# The industry's P/S band (the other half of 1.5): "How is the industry's P/S
# ratio developing?", from the peer set's own filed P/S, fiscal year by year.
# ---------------------------------------------------------------------------

def test_the_industry_ps_history_is_the_peers_median_year_by_year(monkeypatch):
    from src.dal import data_fetcher as dfm
    from src.dal import fundamentals_history as fh
    from src.dal import industry_momentum

    ps = {"AAA": {"2018-12-31": 1.0, "2019-12-31": 1.2, "2020-12-31": 1.6},
          "BBB": {"2018-06-30": 3.0, "2019-06-30": 2.8, "2020-06-30": 3.4, "2021-06-30": 9.9},
          "CCC": {"2019-09-30": 2.0, "2020-09-30": 2.2}}
    monkeypatch.setattr(industry_momentum, "peer_group",
                        lambda *a, **k: (["AAA:XNYS", "BBB:XNYS", "CCC:XNYS"], "INDUSTRY", "Test"))
    monkeypatch.setattr(dfm, "_PEER_MEDIAN_CACHE", {})
    for name in ("compute_trailing_pe_series", "compute_trailing_pb_series", "compute_annual_ev_ebitda_series"):
        monkeypatch.setattr(fh, name, lambda *a, **k: {})
    monkeypatch.setattr(fh, "compute_annual_ps_series", lambda t, d: ps[t])

    medians = dfm._real_peer_medians("Industrials", "2021-02-11", industry="Test")
    # 2018: two peers (1.0, 3.0); 2019 and 2020: three; 2021's point is after the date.
    assert medians["ps_history"] == {"2018": 2.0, "2019": 2.0, "2020": 2.2}
    assert medians["ps_history_provenance"] == fh.PROVENANCE_SEC_XBRL


def test_step5_places_the_industrys_ps_in_its_own_range():
    from src.dal.models import TickerMarketData
    from src.workflows.macro.step_05_bandranges import industry_ps_band

    m = TickerMarketData(ticker="X", industry_ps_history={"2017": 1.0, "2018": 1.5, "2019": 2.0, "2020": 1.8},
                         industry_ps_history_provenance="SEC_EDGAR_XBRL")
    assert industry_ps_band(m) == (
        "INDUSTRY_PS_BAND: the peer set's median P/S 1.80x in fiscal 2020, at the 75th percentile of its own "
        "4-year range (low 1.00x, high 2.00x); by fiscal year: 2017 1.00x, 2018 1.50x, 2019 2.00x, 2020 1.80x")
    short = m.model_copy(update={"industry_ps_history": {"2019": 2.0, "2020": 1.8}})
    unmeasured = m.model_copy(update={"industry_ps_history_provenance": "UNAVAILABLE"})
    assert industry_ps_band(short).startswith("INDUSTRY_PS_BAND: UNAVAILABLE")
    assert industry_ps_band(unmeasured).startswith("INDUSTRY_PS_BAND: UNAVAILABLE")


@pytest.mark.live
def test_a_dated_market_record_carries_its_industrys_ps_history():
    from src.dal.data_fetcher import DataFetcher

    m = DataFetcher(use_cache=False).fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    assert m.industry_ps_history_provenance == "SEC_EDGAR_XBRL"
    years = sorted(m.industry_ps_history)
    # Measured 2026-10-12: 2016-2019. The price store holds one ten-year fetch per
    # ticker, so a P/S needs a fiscal year end from 2016 on; FY2020 had too few
    # peers filed by 2021-02-11.
    assert len(years) >= 3 and years[-1] <= "2020", years
