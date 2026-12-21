"""Point-in-time foreign-exchange rates, so no ratio ever mixes two currencies.

Why this exists (2026-09-27): a filer's statements are in its REPORTING
currency (Cameco: CAD), its share price in the listing's TRADING currency
(CCJ:XNYS: USD). Ratios that combine the two -- market cap / revenue, EV /
EBITDA, price / book, a DCF value per share against the price -- were computed
across the two currencies as if they were one. Every such combination now
converts the statement figure into the trading currency first, at a rate that
was known on the relevant date, or yields None.

SOURCE: the Federal Reserve's H.10 daily noon buying rates in New York, as
published on FRED (series below). Each series is quoted against the US dollar;
a cross rate between two non-USD currencies is the ratio of their two USD rates
on the same day -- arithmetic on two measured rates, not an estimate.

Conventions:
- A balance-sheet amount (a stock, at a date) converts at the rate on its
  period-end date.
- A flow over a period (revenue, EBITDA, cash flow) converts at the average of
  the daily rates over that period.
- London prices are in pence (GBX): 1 GBP = 100 GBX, exactly.
- A rate is the latest daily observation on or before the date, and no older
  than _MAX_RATE_AGE_DAYS (engineering judgment: weekends and holidays leave
  gaps of a few days in a daily series; a larger gap means the series stopped).
"""
from __future__ import annotations

from bisect import bisect_right
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Tuple

# currency -> (FRED series, True if the series quotes USD per one unit of the
# currency, False if it quotes units of the currency per one USD)
FRED_H10: Dict[str, Tuple[str, bool]] = {
    "CAD": ("DEXCAUS", False),
    "EUR": ("DEXUSEU", True),
    "GBP": ("DEXUSUK", True),
    "SEK": ("DEXSDUS", False),
    "CHF": ("DEXSZUS", False),
    "JPY": ("DEXJPUS", False),
    "HKD": ("DEXHKUS", False),
    "AUD": ("DEXUSAL", True),
    "NOK": ("DEXNOUS", False),
    "DKK": ("DEXDNUS", False),
    "KRW": ("DEXKOUS", False),
    "INR": ("DEXINUS", False),
    "SGD": ("DEXSIUS", False),
    "BRL": ("DEXBZUS", False),
}
# A sub-unit quoted by an exchange: (base currency, sub-units per base unit).
SUB_UNITS: Dict[str, Tuple[str, float]] = {"GBX": ("GBP", 100.0)}

_MAX_RATE_AGE_DAYS = 7          # engineering judgment, see module docstring
_MIN_AVERAGE_COVERAGE = 0.5     # engineering judgment: >= half the period's weekdays observed


def _series(currency: str) -> Optional[Dict[str, float]]:
    from .macro_regime import fetch_fred_full_series
    spec = FRED_H10.get(currency)
    if spec is None:
        return None
    try:
        return fetch_fred_full_series(spec[0]) or None
    except Exception:
        return None


def _usd_per_unit_series(currency: str) -> Optional[Dict[str, float]]:
    """{date: USD per one unit of `currency`} or None if no series exists."""
    if currency == "USD":
        return None  # handled by the callers as exactly 1.0
    if currency in SUB_UNITS:
        base, per = SUB_UNITS[currency]
        base_series = _usd_per_unit_series(base)
        return {d: v / per for d, v in base_series.items()} if base_series else None
    raw = _series(currency)
    if raw is None:
        return None
    usd_per = FRED_H10[currency][1]
    return {d: (v if usd_per else 1.0 / v) for d, v in raw.items() if v}


# {currency: (sorted dates, USD per unit)} -- built once per process, so a
# daily mark-to-market (a backtest's NAV walk) does not rebuild a fifty-year
# series for every day. Only a series that came back is kept: a failed fetch
# is asked again next time, never remembered as "no rate".
_TABLES: Dict[str, Tuple[List[str], List[float]]] = {}


def _usd_per_unit_table(currency: str) -> Optional[Tuple[List[str], List[float]]]:
    if currency not in _TABLES:
        series = _usd_per_unit_series(currency)
        if not series:
            return None
        dates = sorted(series)
        _TABLES[currency] = (dates, [series[d] for d in dates])
    return _TABLES[currency]


def _usd_per_unit_on(currency: str, on: str) -> Optional[float]:
    if currency == "USD":
        return 1.0
    table = _usd_per_unit_table(currency)
    if table is None:
        return None
    dates, values = table
    on = on[:10]
    i = bisect_right(dates, on) - 1
    earliest = (datetime.strptime(on, "%Y-%m-%d") - timedelta(days=_MAX_RATE_AGE_DAYS)).strftime("%Y-%m-%d")
    return values[i] if i >= 0 and dates[i] >= earliest else None


def rate(from_currency: Optional[str], to_currency: Optional[str], on: str) -> Optional[float]:
    """Units of `to_currency` per one unit of `from_currency` on `on`, or None.

    None when either currency is unknown to the H.10 set or no observation lies
    within _MAX_RATE_AGE_DAYS on or before the date. Same currency: 1.0.
    """
    if not from_currency or not to_currency:
        return None
    if from_currency == to_currency:
        return 1.0
    a = _usd_per_unit_on(from_currency, on)
    b = _usd_per_unit_on(to_currency, on)
    if a is None or b is None or b == 0:
        return None
    return a / b


def average_rate(from_currency: Optional[str], to_currency: Optional[str],
                 start: str, end: str) -> Optional[float]:
    """Average daily rate over [start, end] (for a flow over that period), or None."""
    if not from_currency or not to_currency:
        return None
    if from_currency == to_currency:
        return 1.0
    sa = None if from_currency == "USD" else _usd_per_unit_series(from_currency)
    sb = None if to_currency == "USD" else _usd_per_unit_series(to_currency)
    if (from_currency != "USD" and not sa) or (to_currency != "USD" and not sb):
        return None
    start, end = start[:10], end[:10]
    d0 = datetime.strptime(start, "%Y-%m-%d").date()
    d1 = datetime.strptime(end, "%Y-%m-%d").date()
    if d1 < d0:
        return None
    rates, weekdays = [], 0
    day = d0
    while day <= d1:
        if day.weekday() < 5:
            weekdays += 1
            key = day.isoformat()
            # No series means USD (the guard above returned on any other).
            a = sa.get(key) if sa is not None else 1.0
            b = sb.get(key) if sb is not None else 1.0
            if a is not None and b:
                rates.append(a / b)
        day += timedelta(days=1)
    if not weekdays or len(rates) < _MIN_AVERAGE_COVERAGE * weekdays:
        return None
    return sum(rates) / len(rates)


def convert(amount: Optional[float], from_currency: Optional[str], to_currency: Optional[str],
            on: str) -> Optional[float]:
    """A stock amount (balance sheet, per-share, price) converted at the rate on `on`."""
    if amount is None:
        return None
    r = rate(from_currency, to_currency, on)
    return None if r is None else amount * r


_SCALES = {"B": 1e9, "M": 1e6, "k": 1e3, "": 1.0}


def money(amount: Optional[float], currency: Optional[str], spec: str = ",.1f", scale: str = "",
          unavailable: str = "UNAVAILABLE") -> str:
    """An amount written with its currency code: "USD 1,615.1M", "CAD 70.2M",
    "EUR 12.34". `scale` is "B", "M", "k" or "" (none); "auto" picks B or M.

    The code is the data's own (a snapshot's amounts_currency, a listing's
    trading currency). Every amount used to be printed with "$", which states
    a currency the figure may not be in -- a Xetra listing's euros, or a
    Canadian filer's reporting-currency debt history. With no stated currency
    the figure says so rather than borrowing one.
    """
    if amount is None:
        return unavailable
    if scale == "auto":
        scale = "B" if abs(amount) >= 1e9 else "M"
    code = currency or "(currency not stated)"
    return f"{code} {amount / _SCALES[scale]:{spec}}{scale}"


def convert_flow(amount: Optional[float], from_currency: Optional[str], to_currency: Optional[str],
                 start: str, end: str) -> Optional[float]:
    """A flow over [start, end] converted at that period's average rate."""
    if amount is None:
        return None
    r = average_rate(from_currency, to_currency, start, end)
    return None if r is None else amount * r
