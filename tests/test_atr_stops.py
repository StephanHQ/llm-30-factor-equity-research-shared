"""
Unit tests for the Average True Range and the volatility-relative stop
distance (src/analytics/atr.py), which the target price's stop-loss side uses.
They lived in the backtest's simulation core until it was removed (2026-10-15).
"""

import pandas as pd
import pytest

from src.analytics.atr import compute_atr, compute_atr_stop


def _build_hist(start_date, closes, high_mult=1.02, low_mult=0.98):
    """Synthetic daily OHLC with a fixed intraday range multiple, for controllable ATR."""
    dates = pd.date_range(start_date, periods=len(closes), freq="D")
    highs = [c * high_mult for c in closes]
    lows = [c * low_mult for c in closes]
    return pd.DataFrame({"Open": closes, "High": highs, "Low": lows, "Close": closes}, index=dates)


def test_compute_atr_matches_hand_calculation():
    # Flat series with a known, constant daily range: High=102, Low=98, Close=100 every day.
    closes = [100.0] * 25
    hist = _build_hist("2022-01-01", closes)
    atr = compute_atr(hist, as_of_idx=24, period=20)
    assert atr is not None
    # TR each day = max(102-98, |102-100|, |98-100|) = max(4, 2, 2) = 4
    assert atr == pytest.approx(4.0, abs=0.01)


def test_compute_atr_none_when_insufficient_history():
    hist = _build_hist("2022-01-01", [100.0] * 10)
    assert compute_atr(hist, as_of_idx=9, period=20) is None


def test_compute_atr_stop_uses_floor_when_atr_tiny():
    # Extremely low-volatility ATR (0.10) should still be floored to a
    # meaningful minimum stop distance, not left near-zero.
    stop = compute_atr_stop(entry_price=100.0, atr=0.10, multiplier=3.0, floor_pct=0.06)
    assert stop == pytest.approx(6.0, abs=0.01)  # floor (0.06*100) dominates 3.0*0.10=0.30


def test_compute_atr_stop_uses_atr_when_dominant():
    stop = compute_atr_stop(entry_price=100.0, atr=5.0, multiplier=3.0, floor_pct=0.06)
    assert stop == pytest.approx(15.0, abs=0.01)  # 3.0*5.0=15 dominates the 6.0 floor


