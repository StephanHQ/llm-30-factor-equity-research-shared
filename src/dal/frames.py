"""Reading pandas/yfinance frames with the checks their types leave out.

yfinance's statement getters are unannotated -- they return a dict when asked
as_dict -- its columns are period-end Timestamps typed as any label, and one
cell is "any scalar", or a Series when a row label repeats. Each helper here
makes its check at runtime: whatever is not the expected shape is no value,
exactly as the per-cell try/except around these reads always treated it.
Moved out of fundamentals_history in the pyright pass (2026-10-05) so every
data-layer module reads frames the same way.
"""
import math
from datetime import datetime
from typing import Any, Optional

import pandas as pd


def statement(raw: Any) -> Optional[pd.DataFrame]:
    """A yfinance statement as a non-empty DataFrame, or None."""
    return raw if isinstance(raw, pd.DataFrame) and not raw.empty else None


def period_end(col: Any) -> Optional[datetime]:
    """A statement column's period end, or None when it is not a date."""
    try:
        return pd.Timestamp(col).to_pydatetime()
    except (TypeError, ValueError):
        return None


def cell(df: pd.DataFrame, row: Optional[str], col: Any) -> Optional[float]:
    """One statement cell as a finite number, or None: no row, a missing row,
    NaN, a non-numeric value, or a repeated row label (two values, no answer)."""
    if row is None or row not in df.index:
        return None
    v: Any = df.loc[row, col]
    if isinstance(v, (pd.Series, pd.DataFrame, bool)):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def ymd(stamp: Any) -> str:
    """An index label or statement column as YYYY-MM-DD (its own calendar date,
    never converted to another timezone)."""
    return pd.Timestamp(stamp).strftime("%Y-%m-%d")


def datetime_index(index: Any) -> pd.DatetimeIndex:
    """A price history's index as the DatetimeIndex it is at runtime."""
    return pd.DatetimeIndex(index)
