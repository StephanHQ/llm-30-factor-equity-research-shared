"""
Tests for Phase 9: real correlated-pair hedging (src/analytics/pairs_engine.py)
-- PAIR_TRADES_LAGGARD previously existed only as an unlinked category label;
nothing computed real correlation or sized a short off a paired long.
"""

import numpy as np
import pandas as pd
import pytest

from src.analytics import pairs_engine as pe
from src.dal.sqlite_cache import GLOBAL_DIRECT_FETCHER


def _synthetic_hist(closes):
    dates = pd.date_range("2023-01-02", periods=len(closes), freq="B")
    return pd.DataFrame({"Close": closes}, index=dates)


def _fetch_fn_from(series_map):
    def _fn(ticker, start_date, end_date):
        hist = series_map.get(ticker)
        if hist is None:
            return None
        return hist.loc[(hist.index >= start_date) & (hist.index <= end_date)]
    return _fn


def test_correlation_of_identical_series_is_one():
    base = 100 + np.cumsum(np.random.RandomState(42).normal(0, 1, 300))
    hist = _synthetic_hist(base)
    fetch_fn = _fetch_fn_from({"A": hist, "B": hist})
    corr = pe.compute_price_correlation(fetch_fn, "A", "B", "2023-12-01")
    assert corr == pytest.approx(1.0, abs=1e-6)


def test_correlation_of_inverse_series_is_negative():
    rng = np.random.RandomState(7)
    returns = rng.normal(0, 0.01, 300)
    base = 100 * np.cumprod(1 + returns)
    inverse = 100 * np.cumprod(1 - returns)
    fetch_fn = _fetch_fn_from({"A": _synthetic_hist(base), "B": _synthetic_hist(inverse)})
    corr = pe.compute_price_correlation(fetch_fn, "A", "B", "2023-12-01")
    assert corr is not None and corr < -0.9


def test_correlation_of_independent_random_series_is_near_zero():
    rng = np.random.RandomState(1)
    a = 100 + np.cumsum(rng.normal(0, 1, 300))
    rng2 = np.random.RandomState(99)
    b = 100 + np.cumsum(rng2.normal(0, 1, 300))
    fetch_fn = _fetch_fn_from({"A": _synthetic_hist(a), "B": _synthetic_hist(b)})
    corr = pe.compute_price_correlation(fetch_fn, "A", "B", "2023-12-01")
    assert corr is not None and abs(corr) < 0.35


def test_correlation_returns_none_with_insufficient_data():
    hist = _synthetic_hist([100.0] * 10)  # far below the real minimum sample size
    fetch_fn = _fetch_fn_from({"A": hist, "B": hist})
    corr = pe.compute_price_correlation(fetch_fn, "A", "B", "2023-01-10")
    assert corr is None


def test_correlation_returns_none_when_ticker_missing():
    hist = _synthetic_hist(100 + np.cumsum(np.random.RandomState(3).normal(0, 1, 300)))
    fetch_fn = _fetch_fn_from({"A": hist})  # "B" deliberately absent
    corr = pe.compute_price_correlation(fetch_fn, "A", "B", "2023-12-01")
    assert corr is None


def test_find_hedge_candidates_filters_by_sector_and_correlation():
    rng = np.random.RandomState(11)
    short_series = 100 + np.cumsum(rng.normal(0, 1, 300))
    same_sector_high_corr = short_series + rng.normal(0, 0.5, 300)  # tightly tracks the short
    same_sector_low_corr = 100 + np.cumsum(np.random.RandomState(22).normal(0, 1, 300))  # independent
    other_sector_high_corr = short_series + rng.normal(0, 0.5, 300)  # would hedge well, wrong sector

    series_map = {
        "SHORT_TICKER": _synthetic_hist(short_series),
        "LONG_A": _synthetic_hist(same_sector_high_corr),
        "LONG_B": _synthetic_hist(same_sector_low_corr),
        "LONG_C": _synthetic_hist(other_sector_high_corr),
    }
    fetch_fn = _fetch_fn_from(series_map)
    long_pool = [
        {"ticker": "LONG_A", "sector": "Materials"},
        {"ticker": "LONG_B", "sector": "Materials"},
        {"ticker": "LONG_C", "sector": "Technology"},  # different sector -- must be excluded
    ]
    matches = pe.find_hedge_candidates(fetch_fn, "SHORT_TICKER", "Materials", long_pool, "2023-12-01")
    matched_tickers = [m.long_ticker for m in matches]
    assert "LONG_A" in matched_tickers
    assert "LONG_B" not in matched_tickers  # same sector but too low correlation
    assert "LONG_C" not in matched_tickers  # high correlation but wrong sector


def test_find_hedge_candidates_caps_at_max_links():
    rng = np.random.RandomState(5)
    short_series = 100 + np.cumsum(rng.normal(0, 1, 300))
    series_map = {"SHORT_TICKER": _synthetic_hist(short_series)}
    long_pool = []
    for i in range(6):
        tracking = short_series + rng.normal(0, 0.3, 300)
        ticker = f"LONG_{i}"
        series_map[ticker] = _synthetic_hist(tracking)
        long_pool.append({"ticker": ticker, "sector": "Materials"})
    fetch_fn = _fetch_fn_from(series_map)
    matches = pe.find_hedge_candidates(fetch_fn, "SHORT_TICKER", "Materials", long_pool, "2023-12-01", max_links=3)
    assert len(matches) <= 3


@pytest.mark.slow
def test_real_correlated_uranium_miners_show_high_correlation():
    """
    Integration test on a real historical high-correlation pair, mirroring
    the Cameco case study: CCJ (Cameco) and DNN (Denison Mines) are both
    pure-play uranium miners and should show real, meaningfully positive
    price correlation over a real trailing window.
    """
    def _live_fetch_fn(ticker, start_date, end_date):
        df = GLOBAL_DIRECT_FETCHER.fetch_10year_history(ticker)
        if df is None or df.empty:
            return None
        return df.loc[(df.index >= start_date) & (df.index <= end_date)]

    corr = pe.compute_price_correlation(_live_fetch_fn, "CCJ", "DNN", "2023-06-15")
    assert corr is not None
    assert corr > 0.4, f"Expected meaningfully positive correlation between two uranium miners, got {corr}"
