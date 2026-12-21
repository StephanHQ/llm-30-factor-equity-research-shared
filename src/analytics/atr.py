"""Average True Range and the volatility-relative stop distance built on it.

Moved here from src/backtest/simulation_core.py when the backtest was removed
(user decision 2026-10-15: the engine is the analysis alone). The analysis
uses them for the stop-loss side of the target price
(src/analytics/target_price.py).
"""
from typing import Any, Optional

ATR_PERIOD = 20


def compute_atr(df: Any, as_of_idx: int, period: int = ATR_PERIOD) -> Optional[float]:
    """
    Standard Average True Range over the `period` bars ending at (and
    including) as_of_idx, using each bar's true range against the PRIOR
    bar's close: TR = max(high-low, |high-prev_close|, |low-prev_close|).
    Returns None if there isn't enough history before as_of_idx (e.g. a
    recently-IPO'd stock) -- callers must fall back to a documented
    percentage-based stop in that case, not silently use a partial/biased ATR.
    """
    if as_of_idx < period:
        return None
    window = df.iloc[as_of_idx - period + 1: as_of_idx + 1]
    prev_closes = df["Close"].iloc[as_of_idx - period: as_of_idx].tolist()
    if len(window) < period or len(prev_closes) < period:
        return None
    trs = []
    highs = window["High"].tolist()
    lows = window["Low"].tolist()
    for i in range(len(window)):
        h, l, pc = highs[i], lows[i], prev_closes[i]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    if not trs:
        return None
    atr = sum(trs) / len(trs)
    return atr if atr > 0 else None


def compute_atr_stop(entry_price: float, atr: Optional[float], multiplier: float, floor_pct: float) -> float:
    """Real volatility-relative stop distance: max(multiplier * ATR, floor_pct * price).
    Without a measured ATR the stop is the floor alone (floor_pct is a trading
    parameter, not a measurement)."""
    floor_distance = floor_pct * entry_price
    if atr is None:
        return floor_distance
    return max(multiplier * atr, floor_distance)
