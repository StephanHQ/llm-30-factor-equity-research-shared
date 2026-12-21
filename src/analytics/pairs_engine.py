"""
Real correlated-pair hedging (Phase 9).

`PAIR_TRADES_LAGGARD` previously existed only as an unlinked category label
-- nothing computed real correlation between a short candidate and any long
position, and nothing sized a short off a paired long's real notional. This
module computes real Pearson correlation of daily log returns from the same
real price cache used everywhere else in this engine, searches a period's
already-qualified long positions for real hedge candidates (same sector,
correlation above a real threshold) -- never a fabricated link or a
coincidental pairing.
"""

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, List, Optional, cast

import numpy as np
import pandas as pd

DEFAULT_MIN_CORRELATION = 0.6
# No cap (2026-10-18): every candidate above the correlation threshold is
# returned, ranked. It was 3, "matching" one held-out case's three correlated
# shorts -- a number read off a case (Rule 5).
DEFAULT_MAX_HEDGE_LINKS: Optional[int] = None
DEFAULT_LOOKBACK_DAYS = 252

FetchHistFn = Callable[[str, str, str], Optional[pd.DataFrame]]


def compute_price_correlation(
    fetch_hist_fn: FetchHistFn,
    ticker_a: str,
    ticker_b: str,
    as_of_date: str,
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
) -> Optional[float]:
    """
    Real Pearson correlation of daily log returns over the trailing
    `lookback_days`, from real price history only. Returns None (never a
    fabricated correlation) if either ticker lacks real data or the aligned
    real sample is too small to be meaningful.
    """
    if ticker_a == ticker_b:
        return 1.0
    end_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    start_dt = end_dt - timedelta(days=int(lookback_days * 1.6))  # calendar-day buffer for weekends/holidays
    start_str = start_dt.strftime("%Y-%m-%d")

    hist_a = fetch_hist_fn(ticker_a, start_str, as_of_date)
    hist_b = fetch_hist_fn(ticker_b, start_str, as_of_date)
    if hist_a is None or hist_b is None or hist_a.empty or hist_b.empty:
        return None

    df = pd.DataFrame({"a": hist_a["Close"], "b": hist_b["Close"]}).dropna()
    if len(df) < 30:
        return None

    # np.log of a DataFrame is a DataFrame at runtime (ufunc dispatch); the
    # stubs type it as an ndarray.
    log_ret = cast(pd.DataFrame, np.log(df / df.shift(1))).dropna()
    if len(log_ret) < 20:
        return None

    corr = log_ret["a"].corr(log_ret["b"])
    if corr is None or (isinstance(corr, float) and math.isnan(corr)):
        return None
    return round(float(corr), 4)


@dataclass
class HedgeCandidate:
    long_ticker: str
    correlation: float


def find_hedge_candidates(
    fetch_hist_fn: FetchHistFn,
    short_ticker: str,
    short_sector: Optional[str],
    long_pool: List[dict],  # [{"ticker": str, "sector": str}, ...] -- the period's already-qualified longs
    as_of_date: str,
    min_correlation: float = DEFAULT_MIN_CORRELATION,
    max_links: Optional[int] = DEFAULT_MAX_HEDGE_LINKS,
) -> List[HedgeCandidate]:
    """
    Real hedge search: same-sector longs from the period's qualifying pool,
    ranked by real price correlation, kept above `min_correlation`, and capped
    at `max_links` only when a caller passes one (none by default).
    Never returns a cross-sector or low-correlation "coincidental" pairing.
    """
    # An unresolved sector is no sector: two positions whose sectors are both
    # unknown are not "same-sector".
    if not short_sector:
        return []
    same_sector = [c for c in long_pool if c.get("sector") == short_sector and c.get("ticker") != short_ticker]
    scored: List[HedgeCandidate] = []
    for cand in same_sector:
        corr = compute_price_correlation(fetch_hist_fn, short_ticker, cand["ticker"], as_of_date)
        if corr is not None and corr >= min_correlation:
            scored.append(HedgeCandidate(long_ticker=cand["ticker"], correlation=corr))
    scored.sort(key=lambda c: c.correlation, reverse=True)
    return scored[:max_links]
