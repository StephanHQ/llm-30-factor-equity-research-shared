"""
Unit Tests for SQLite Disk Cache & Adaptive Rate Limiter.
"""

import os
import tempfile
import pandas as pd
import pytest
from src.dal.sqlite_cache import SQLiteMarketDataCache, AdaptiveRateLimiter


def test_sqlite_cache_price_storage_and_retrieval():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tf:
        temp_db = tf.name

    try:
        cache = SQLiteMarketDataCache(db_path=temp_db)
        dates = pd.date_range("2023-01-01", periods=10, freq="D")
        test_df = pd.DataFrame({
            "Open": [100.0 + i for i in range(10)],
            "High": [105.0 + i for i in range(10)],
            "Low": [95.0 + i for i in range(10)],
            "Close": [102.0 + i for i in range(10)],
            "Volume": [1000000 for _ in range(10)],
        }, index=dates)

        cache.store_price_history("TEST_TICKER", test_df)

        fetched = cache.get_price_history("TEST_TICKER", "2023-01-01", "2023-01-10")
        assert fetched is not None
        assert len(fetched) == 10
        assert fetched["Close"].iloc[0] == 102.0
        assert fetched["Close"].iloc[-1] == 111.0

        # Sub-slice test
        sub = cache.get_price_history("TEST_TICKER", "2023-01-03", "2023-01-07")
        assert sub is not None
        assert len(sub) == 5
    finally:
        if os.path.exists(temp_db):
            os.remove(temp_db)


def test_sqlite_cache_json_storage():
    with tempfile.NamedTemporaryFile(suffix=".sqlite", delete=False) as tf:
        temp_db = tf.name

    try:
        cache = SQLiteMarketDataCache(db_path=temp_db)
        sample_fin = {"revenue": 1000000, "ebitda": 250000, "roic_pct": 18.5}
        cache.store_financials("AAPL", "2023-06-30", sample_fin)

        retrieved = cache.get_financials("AAPL", "2023-06-30")
        assert retrieved is not None
        assert retrieved["roic_pct"] == 18.5
        assert retrieved["revenue"] == 1000000

        # Missing date returns None
        assert cache.get_financials("AAPL", "1999-01-01") is None
    finally:
        if os.path.exists(temp_db):
            os.remove(temp_db)


def test_price_store_keeps_missing_fields_missing(tmp_path):
    """
    A bar with no open/high/low or volume is stored with those fields NULL.
    They used to be filled in -- open/high/low with that day's close and
    volume with 0.0 -- writing a flat, zero-volume bar into the cache. A day
    with no close is not stored at all. The confirmed-empty macro marker
    carries NULL rather than a 0.0 observation, and never reads back as data.
    """
    cache = SQLiteMarketDataCache(db_path=str(tmp_path / "prices.duckdb"))
    dates = pd.date_range("2023-01-01", periods=4, freq="D")
    cache.store_price_history("NOFIELDS", pd.DataFrame(
        {"Close": [10.0, float("nan"), 12.0, 13.0], "High": [11.0, 11.0, float("nan"), 14.0]}, index=dates,
    ))

    got = cache.get_price_history("NOFIELDS", "2023-01-01", "2023-01-04")
    assert got is not None
    assert list(got["Close"]) == [10.0, 12.0, 13.0], "the day with no close must be skipped, not stored"
    assert got["Open"].isna().all(), "a missing open must stay missing, not be copied from close"
    assert got["Low"].isna().all(), "a missing low must stay missing, not be copied from close"
    assert got["Volume"].isna().all(), "a missing volume must stay missing, not become 0.0"
    assert got["High"].iloc[0] == 11.0 and pd.isna(got["High"].iloc[1])

    cache.store_macro_series("TEST:CONFIRMED_EMPTY", {})
    assert cache.has_macro_series("TEST:CONFIRMED_EMPTY")
    assert cache.get_macro_series("TEST:CONFIRMED_EMPTY") == {}
    marker = cache._con.execute(
        "SELECT value FROM macro_series WHERE series_key = 'TEST:CONFIRMED_EMPTY';"
    ).fetchall()
    assert marker == [(None,)]


@pytest.mark.slow
def test_get_or_fetch_history_covers_dates_before_cache_population_window():
    """
    Direct regression test for a real, serious bug found via a Fix-Design
    Phase 1 audit: DirectYahooChartFetcher's cache is populated via a
    relative "range=10y" fetch, so its real coverage window rolls forward
    with wall-clock time -- verified directly that XOM's cached coverage
    starts 2016-08-15, no longer reaching back to this project's own fixed
    2016-03-15 backtest start date (a rolling 10y window drifts past a
    fixed historical date as real time passes). Before this fix,
    get_or_fetch_history silently returned None for an early date even
    though the ticker WAS cached, causing callers to fall through to a
    fabricated/live-snapshot fallback instead of real historical data. The
    explicit-period1/period2 fallback (fetch_history_explicit_range) must
    recover real data for a date before the rolling window's start.
    """
    from src.dal.sqlite_cache import GLOBAL_DIRECT_FETCHER
    hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history("XOM", "2015-01-01", "2016-03-15")
    assert hist is not None and not hist.empty
    last_close = float(hist["Close"].iloc[-1])
    # Real XOM price in March 2016 was ~$75-85 -- nowhere near a 2026 price (~$110-170+).
    assert 50.0 < last_close < 100.0, f"expected a real ~2016 XOM price, got {last_close}"


def test_adaptive_rate_limiter_backoff_and_recovery():
    limiter = AdaptiveRateLimiter(initial_delay_sec=0.01)
    assert limiter.consecutive_rate_limits == 0

    # Simulate rate-limit trigger
    limiter.on_rate_limit()
    assert limiter.consecutive_rate_limits == 1
    assert limiter.delay_sec > 0.01

    # Simulate success recovery
    limiter.on_success()
    assert limiter.consecutive_rate_limits == 0


def test_a_live_series_is_indexed_by_calendar_day_as_the_store_is(monkeypatch):
    """Yahoo stamps each bar at its session's open in UTC (07:00 for Xetra);
    the store keeps midnight. Until 2026-10-23 a live series sliced with
    `index <= as_of_date` lost the date's own bar while the stored one kept it,
    so a first run and a later run read different closes."""
    from datetime import datetime, timezone
    import src.dal.sqlite_cache as sc

    days = ["2021-06-28", "2021-06-29", "2021-06-30", "2021-07-01", "2021-07-02", "2021-07-05"]
    stamps = [int(datetime.strptime(d, "%Y-%m-%d").replace(hour=7, tzinfo=timezone.utc).timestamp()) for d in days]

    class _Res:
        status_code = 200

        def json(self):
            return {"chart": {"result": [{"timestamp": stamps, "indicators": {"quote": [{
                "open": [1.0] * 6, "high": [1.0] * 6, "low": [1.0] * 6,
                "close": [10.0, 11.0, 12.0, 13.0, 14.0, 15.0], "volume": [1.0] * 6}]}}]}}

    monkeypatch.setattr(sc.http_breaker, "get", lambda *a, **k: _Res())
    with tempfile.NamedTemporaryFile(suffix=".duckdb", delete=False) as tf:
        temp_db = tf.name
    os.remove(temp_db)
    try:
        fetcher = sc.DirectYahooChartFetcher(cache=SQLiteMarketDataCache(db_path=temp_db))
        for live in (fetcher.fetch_history_explicit_range("X.DE", "2021-06-28", "2021-07-05"),
                     fetcher.fetch_10year_history("X.DE")):
            assert live is not None and all(ts.hour == 0 for ts in live.index)
            assert float(live.loc[live.index <= "2021-06-30", "Close"].iloc[-1]) == 12.0
        stored = fetcher.cache.get_price_history("X.DE", "2021-06-01", "2021-06-30")
        assert stored is not None and float(stored["Close"].iloc[-1]) == 12.0
    finally:
        if os.path.exists(temp_db):
            os.remove(temp_db)
