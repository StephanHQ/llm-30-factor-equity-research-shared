"""FRED series as they had been published on the analysis date -- ALFRED
(SOURCING_PLAN.md Phase 2, 2026-10-14).

Today's FRED file holds every revision and every observation published since a
date; the period-end rule kept out unfinished periods but not unpublished
figures (January 2021's CPI was released on 2021-02-10) nor later revisions.
ALFRED answers with the series as it stood on the day.
"""
import json

import pytest

from src.dal import alfred, http_breaker
from src.dal import macro_regime as mr
from src.dal.alfred import PublishedSeries


def _monthly(*months, value=1.0):
    return {f"2020-{m:02d}-01": value for m in months}


def test_the_latest_published_observation_is_knowable():
    # Published on the date: December and January (January's CPI came out the day
    # before). Today's file would need February's row to admit January.
    published = PublishedSeries({**_monthly(10, 11, 12), "2021-01-01": 2.0}, "2021-02-11")
    assert mr._latest_elapsed_observation(published, "2021-02-11") == ("2021-01-01", "2021-02-01")
    assert mr._elapsed_observation_dates(published, "2021-02-11")[-1] == "2021-01-01"
    todays_file = {**_monthly(10, 11, 12), "2021-01-01": 2.0}
    assert mr._latest_elapsed_observation(todays_file, "2021-02-11") == ("2020-12-01", "2021-01-01")
    quarterly = PublishedSeries({"2020-01-01": 1.0, "2020-04-01": 1.0, "2020-07-01": 1.0, "2020-10-01": 4.0},
                                "2021-02-11")
    assert mr._latest_elapsed_observation(quarterly, "2021-02-11") == ("2020-10-01", "2021-01-01")


def test_the_reader_takes_alfred_where_it_has_the_series_and_says_where_it_read(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", "test-key")
    published = PublishedSeries(_monthly(1, 2, 3), "2021-02-11")
    monkeypatch.setattr(alfred, "series_as_of", lambda sid, day: published if sid == "CPIAUCSL" else None)
    monkeypatch.setattr(mr, "fetch_fred_full_series", lambda sid: {"todays": 1.0})
    assert mr.fred_series_as_of("CPIAUCSL", "2021-02-11") is published
    assert mr.fred_series_as_of("ECBDFR", "2021-02-11") == {"todays": 1.0}
    basis = mr.fred_series_basis("2021-02-11")
    assert basis["CPIAUCSL"] == mr.ALFRED_BASIS
    assert basis["ECBDFR"] == "today's FRED file, period-end rule (ALFRED has no vintage of it on that day)"
    monkeypatch.setenv("FRED_API_KEY", "")
    mr.fred_series_as_of("ECBDFR", "2021-02-11")
    assert mr.fred_series_basis("2021-02-11")["ECBDFR"] == "today's FRED file, period-end rule (no FRED_API_KEY)"


def test_a_snapshot_records_only_the_series_it_read(monkeypatch):
    """The record is printed into every step's prompt, so it must not depend on
    what else the process read that day -- the step cache keys on the prompt."""
    monkeypatch.setattr(mr, "fetch_fred_full_series", lambda sid: {})
    monkeypatch.setattr(mr, "fetch_world_bank_full_series", lambda code, country: {})
    monkeypatch.setattr(mr, "get_point_in_time_vix", lambda d: None)
    for name in ("fetch_shiller_cape_series", "fetch_shiller_dividend_yield_series", "fetch_shiller_price_series",
                 "fetch_shiller_quarterly_earnings_series"):
        monkeypatch.setattr(mr, name, lambda: {})
    monkeypatch.setattr(mr, "_get_krbn_hist_df", lambda: None)
    monkeypatch.setattr(mr, "_q_ratio_series_cache", None)
    mr.fred_series_as_of("SOMETHING_ELSE", "2021-02-11")         # read before, outside the snapshot
    snap = mr.build_real_macro_snapshot("2021-02-11", "US")
    assert "SOMETHING_ELSE" not in snap["fred_series_basis"]
    assert {"CPIAUCSL", "FEDFUNDS", "NCBEILQ027S", "GDP"} <= set(snap["fred_series_basis"])
    assert snap == mr.build_real_macro_snapshot("2021-02-11", "US"), "the same twice"


def test_the_q_ratio_converts_each_vintage_to_one_unit_first(monkeypatch):
    """On 2021-02-11 the equities were in millions of dollars and the assets and
    liabilities in billions; divided as read they gave 2,344 (measured
    2026-10-14). The figures are the Q3 2020 values of that vintage."""
    values = {"NCBEILQ027S": 37389108.0, "TABSNNCB": 47181.445, "TLBSNNCB": 31235.585}
    scales = {"NCBEILQ027S": 1.0, "TABSNNCB": 1000.0, "TLBSNNCB": 1000.0}
    monkeypatch.setattr(mr, "fred_series_as_of", lambda sid, day: PublishedSeries({"2020-07-01": values[sid]}, day))
    monkeypatch.setattr(alfred, "money_scale_as_of", lambda sid, day: scales[sid])
    q = mr.build_q_ratio_series("2021-02-11")
    assert isinstance(q, PublishedSeries) and q == {"2020-07-01": pytest.approx(2.3448, abs=1e-4)}
    monkeypatch.setattr(alfred, "money_scale_as_of", lambda sid, day: None if sid == "TLBSNNCB" else scales[sid])
    assert mr.build_q_ratio_series("2021-02-11") == {}, "units unknown: no ratio rather than a guessed one"


def test_a_units_text_becomes_millions_of_dollars_per_unit():
    assert [alfred.money_scale_from_units(u) for u in ("Millions of Dollars", "Billions of Dollars",
                                                         "Millions of U.S. Dollars", "Percent", "Index 1982-1984=100",
                                                         "Thousands of Persons", "")] == [1.0, 1000.0, 1.0, None, None,
                                                                                          None, None]


def test_a_rolling_read_takes_the_analysis_dates_vintage_once(monkeypatch):
    """Factor 4's betas read a series at five years of month-ends: each from the
    analysis date's vintage -- one request -- each month-end by the period-end
    rule within it."""
    monkeypatch.setenv("FRED_API_KEY", "test-key")
    asked = []
    vintage = PublishedSeries({f"{y}-{m:02d}-01": float(y * 100 + m) for y in (2019, 2020) for m in range(1, 13)}
                              | {"2021-01-01": 202101.0}, "2021-02-11")

    def series_as_of(sid, day):
        asked.append(day)
        return vintage
    monkeypatch.setattr(alfred, "series_as_of", series_as_of)
    levels = mr._rolling_level_series("CPIAUCSL", "2021-02-11", 6)
    assert set(asked) == {"2021-02-11"}
    # At the January month-end the period-end rule within the vintage reads December
    # (January's row proves December ended); on the date itself, January is published.
    assert levels["2021-01-31"] == 202012.0 and levels["2020-12-31"] == 202011.0
    assert mr.get_point_in_time_fred_value("CPIAUCSL", "2021-02-11") == 202101.0
    monkeypatch.setattr(mr, "fred_series_as_of", lambda sid, day: {"2020-07-01": 1.0})
    monkeypatch.setattr(mr, "_q_ratio_series_cache", None)
    monkeypatch.setattr(mr, "fetch_fred_full_series", lambda sid: {"2020-04-01": {"NCBEILQ027S": 20.0, "TABSNNCB": 50.0,
                                                                                   "TLBSNNCB": 30.0}[sid]})
    assert mr.build_q_ratio_series("2021-02-11") == {"2020-04-01": 1.0}, "today's file, all three alike"


class _Response:
    def __init__(self, status_code, payload=None, text=""):
        self.status_code, self._payload, self.text = status_code, payload, text or json.dumps(payload or {})

    def json(self):
        return self._payload


@pytest.fixture
def scratch_alfred(monkeypatch, tmp_path):
    from src.dal import sqlite_cache
    monkeypatch.setattr(sqlite_cache, "GLOBAL_DUCKDB_CACHE",
                        sqlite_cache.DuckDBMarketDataCache(db_path=str(tmp_path / "alfred.duckdb")))
    monkeypatch.setattr(alfred, "_memo", {})
    monkeypatch.setattr(alfred, "_MIN_INTERVAL_S", 0.0)
    monkeypatch.setenv("FRED_API_KEY", "test-key")
    asked = []

    def serve(answers):
        def get(url, params=None, **kw):
            asked.append(dict(params or {}))
            return answers[params["series_id"]]
        monkeypatch.setattr(http_breaker, "get", get)
    return serve, asked


def test_alfred_reads_the_day_and_keeps_a_past_vintage(scratch_alfred):
    serve, asked = scratch_alfred
    serve({"CPIAUCSL": _Response(200, {"observations": [
        {"date": "2020-12-01", "value": "261.560"}, {"date": "2021-01-01", "value": "262.231"},
        {"date": "2020-11-01", "value": "."}]}),
        "ECBDFR": _Response(400, text='{"error_message": "Bad Request.  The series does not exist in ALFRED but '
                                      'may exist in FRED."}')})
    s = alfred.series_as_of("CPIAUCSL", "2021-02-11")
    assert isinstance(s, PublishedSeries) and s == {"2020-12-01": 261.56, "2021-01-01": 262.231} and s.as_of == "2021-02-11"
    assert asked[0]["realtime_start"] == asked[0]["realtime_end"] == "2021-02-11"
    assert alfred.series_as_of("ECBDFR", "2021-02-11") is None
    alfred._memo.clear()
    n = len(asked)
    assert alfred.series_as_of("CPIAUCSL", "2021-02-11") == s and alfred.series_as_of("ECBDFR", "2021-02-11") is None
    assert len(asked) == n, "a past day's vintage, and its absence, come from disk"


def test_alfred_asks_nothing_without_a_key_and_keeps_no_failure(scratch_alfred, monkeypatch):
    serve, asked = scratch_alfred
    serve({"CPIAUCSL": _Response(503)})
    monkeypatch.setattr(alfred.time, "sleep", lambda s: None)
    assert alfred.series_as_of("CPIAUCSL", "2021-02-11") is None and len(asked) == 3, "retried, then given up"
    serve({"CPIAUCSL": _Response(200, {"observations": [{"date": "2021-01-01", "value": "1"}]})})
    assert alfred.series_as_of("CPIAUCSL", "2021-02-11") == {"2021-01-01": 1.0}, "the failure was not kept"
    monkeypatch.setenv("FRED_API_KEY", "")
    n = len(asked)
    assert alfred.series_as_of("CPIAUCSL", "2021-02-11") is None and len(asked) == n


def test_todays_vintage_is_not_kept_on_disk(scratch_alfred):
    from datetime import date
    serve, asked = scratch_alfred
    serve({"CPIAUCSL": _Response(200, {"observations": [{"date": "2026-01-01", "value": "1"}]})})
    today = date.today().isoformat()
    alfred.series_as_of("CPIAUCSL", today)
    alfred._memo.clear()
    alfred.series_as_of("CPIAUCSL", today)
    assert len(asked) == 2, "a release later today would change it"


def test_a_recorded_failure_carries_no_api_key():
    why = ("ConnectionError: HTTPSConnectionPool(host='api.stlouisfed.org', port=443): Max retries exceeded with "
           "url: /fred/series/observations?series_id=CPIAUCSL&api_key=4e1c1bf6&file_type=json")
    assert "api_key=REDACTED&file_type" in http_breaker._redacted(why) and "4e1c1bf6" not in http_breaker._redacted(why)


def test_the_dossier_says_where_the_macro_figures_were_read():
    from src.dal.dossier import _fred_basis_line
    line = _fred_basis_line({"CPIAUCSL": mr.ALFRED_BASIS, "FEDFUNDS": mr.ALFRED_BASIS,
                             "ECBDFR": "today's FRED file, period-end rule (ALFRED has no vintage of it on that day)"})
    assert line == ("- FRED series read: 2 of 3 as published on the analysis date (ALFRED); today's FRED file, "
                    "period-end rule (ALFRED has no vintage of it on that day): ECBDFR\n")
    assert _fred_basis_line({}) == ""


# ---------------------------------------------------------------------------
# Live: what had been published on Lockheed's date (measured 2026-10-14)
# ---------------------------------------------------------------------------
@pytest.mark.live
def test_on_lockheeds_date_january_cpi_was_out_and_the_world_bank_ratio_ran_to_2017():
    assert max(alfred.series_as_of("CPIAUCSL", "2021-02-09") or {"": 0}) == "2020-12-01", "released 2021-02-10"
    assert max(alfred.series_as_of("CPIAUCSL", "2021-02-11") or {"": 0}) == "2021-01-01"
    gdp = alfred.series_as_of("A191RL1Q225SBEA", "2021-02-11") or {}
    assert max(gdp) == "2020-10-01" and gdp["2020-10-01"] == 4.0, "the advance estimate of 2021-01-28"
    assert max(alfred.series_as_of("DDDM01USA156NWDB", "2021-02-11") or {"": 0}) == "2017-01-01"
    assert alfred.series_as_of("ECBDFR", "2021-02-11") is None, "a policy rate ALFRED does not hold"
    # The engine's Buffett-Ratio no longer reads that series (2026-10-25): the
    # Fed's equities over GDP, as published, ran through 2020-Q3 that day.
    value, prov = mr.get_point_in_time_buffett_ratio("2021-02-11")
    assert value == pytest.approx(176.61, abs=0.05) and prov == mr.PROVENANCE_REAL


@pytest.mark.live
def test_the_buffett_ratio_is_the_feds_equities_over_gdp_each_in_its_own_units():
    """On 2021-02-11 the equities (NCBEILQ027S) were in millions of dollars and
    GDP in billions: divided as read the ratio would be a thousand times too big."""
    series = mr.build_buffett_ratio_series("2021-02-11")
    assert isinstance(series, PublishedSeries), "both as published on the date"
    assert max(series) == "2020-07-01"
    assert series["2020-07-01"] == pytest.approx(176.61, abs=0.05)
    assert 40.0 < series["1990-01-01"] < 80.0, "about 60% in 1990 -- the units are right across the history"


def test_the_recession_regime_says_what_nber_had_dated_by_the_date(monkeypatch):
    """As published on 2021-02-11 USREC was 1 from March 2020 on: NBER had dated
    the peak (announced 2020-06-08), not the trough (announced 2021-07-19).
    Today's file has that trough -- look-ahead -- so the regime read EXPANSION."""
    usrec = PublishedSeries({**{f"2019-{m:02d}-01": 0.0 for m in range(1, 13)},
                             "2020-01-01": 0.0, "2020-02-01": 0.0,
                             **{f"2020-{m:02d}-01": 1.0 for m in range(3, 13)}, "2021-01-01": 1.0}, "2021-02-11")
    monkeypatch.setattr(mr, "fred_series_as_of", lambda sid, day: usrec)
    assert mr._nber_dating_note("2021-02-11") == (
        "; as published on the analysis date, NBER had dated this contraction from 2020-03 and had not dated its "
        "end -- it names turning points months after them, so this says no trough had been dated yet, not by "
        "itself that output was still falling")
    monkeypatch.setattr(mr, "fred_series_as_of", lambda sid, day: dict(usrec))
    assert mr._nber_dating_note("2021-02-11") == "", "only from a vintage"


@pytest.mark.live
def test_on_lockheeds_date_nber_had_not_dated_the_2020_trough_and_the_real_time_read_is_expansion():
    """NBER's trough came on 2021-07-19, so the published flag still read 1; the
    real-time probability published that day read 0.3% for 2020-12. The regime
    is read from the probability (2026-10-15) and the flag stays in the text."""
    snap = mr.classify_macro_regime("2021-02-11", "US")
    assert snap.regime == mr.REGIME_EXPANSION, snap.rationale
    assert "real-time recession probability 0.3% for 2020-12 as published" in snap.rationale
    assert "NBER had dated this contraction from 2020-03 and had not dated its end" in snap.rationale
