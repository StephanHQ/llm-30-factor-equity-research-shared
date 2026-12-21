"""ALFRED: a FRED series as it stood on a given day (SOURCING_PLAN.md Phase 2, 2026-10-14).

FRED serves a series as it stands today -- every observation revised to date,
and observations published after an analysis date included. The engine's rule
for today's file (macro_regime, "WHEN IS AN OBSERVATION KNOWABLE?") keeps out
periods that had not ended, but not figures that had not been published, nor
later revisions; its own comment names the residual. ALFRED, the St. Louis
Fed's archive of past vintages, answers the question itself: the observations
published on or before a day, at the values of that day.

Measured at 2021-02-11 (Lockheed's date), 2026-10-14: January 2021's CPI was
published on 2021-02-10 -- as of 2021-02-09 the latest was December's, which
the period-end rule would have replaced with January's from 2021-02-01; the
stock-market-cap-to-GDP ratio (the Buffett ratio) had been published through
2017, where today's file gives 2019; Germany's recession indicator ran to
2019-10. 32 of the engine's 33 FRED series have vintages; the ECB's deposit
rate, a daily policy rate that is never revised, does not.

ALFRED holds a series only from its first recorded vintage (the recession
probability's from 2012, the ECB balance sheet's from February 2020). For a
day before that, or a series ALFRED does not track, it answers "does not exist
in ALFRED", and the caller reads today's file under the period-end rule; the
basis it records says which (macro_regime.fred_series_as_of).

Needs FRED_API_KEY in .env (free). Terms of use (fred.stlouisfed.org/docs/api/
terms_of_use.html, read 2026-10-14): an application must show FRED_NOTICE
prominently -- the report does; series may belong to third parties. Requests
are paced at one a second.
"""
import logging
import os
import threading
import time
from datetime import date
from typing import Dict, List, Optional

from . import http_breaker
from .. import config_env  # noqa: F401  (.env, for FRED_API_KEY)

logger = logging.getLogger(__name__)

API = "https://api.stlouisfed.org/fred/series/observations"
FRED_NOTICE = "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis."
_NOT_IN_ALFRED = "does not exist in ALFRED"
_MIN_INTERVAL_S = 1.0

_lock = threading.Lock()
_last_request = 0.0
_memo: Dict[str, Optional["PublishedSeries"]] = {}
_warned_no_key = False


class PublishedSeries(dict):
    """{observation date: value} as published on or before `as_of`, each at its
    value of that day: every observation in it was knowable then."""

    def __init__(self, data: Dict[str, float], as_of: str):
        super().__init__(data)
        self.as_of = as_of


def api_key() -> Optional[str]:
    return os.environ.get("FRED_API_KEY") or None


def _pace() -> None:
    global _last_request
    with _lock:
        wait = _MIN_INTERVAL_S - (time.monotonic() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.monotonic()


def series_as_of(series_id: str, as_of_date: str) -> Optional[PublishedSeries]:
    """The series as published on as_of_date, or None when ALFRED cannot say:
    no FRED_API_KEY, no vintage of the series on that day ("does not exist in
    ALFRED"), or a request that failed. A vintage of a past day never changes,
    so it is kept on disk; one of today is kept for the process only, since a
    release later today would change it."""
    global _warned_no_key
    day = as_of_date[:10]
    key = api_key()
    if not key:                                  # before the memo: no key, no ALFRED, whatever was read before
        if not _warned_no_key:
            logger.warning("FRED_API_KEY is not set: macro series are read from today's FRED file, not as published")
            _warned_no_key = True
        return None
    memo_key = f"{series_id}@{day}"
    if memo_key in _memo:
        return _memo[memo_key]

    from .sqlite_cache import GLOBAL_DUCKDB_CACHE
    persist = day < date.today().isoformat()
    disk, none_disk = f"ALFRED:{memo_key}", f"ALFRED-NONE:{memo_key}"
    if persist:
        if GLOBAL_DUCKDB_CACHE.get_macro_series(none_disk) is not None:
            _memo[memo_key] = None
            return None
        stored = GLOBAL_DUCKDB_CACHE.get_macro_series(disk)
        if stored is not None:
            _memo[memo_key] = PublishedSeries(stored, day)
            return _memo[memo_key]

    params = {"series_id": series_id, "api_key": key, "file_type": "json",
              "realtime_start": day, "realtime_end": day}
    for attempt in range(3):
        _pace()
        try:
            res = http_breaker.get(API, params=params, timeout=30)
        except Exception as exc:
            logger.warning("ALFRED %s as of %s: request failed (%s)", series_id, day, type(exc).__name__)
            time.sleep(2.0 * (attempt + 1))
            continue
        if res.status_code == 200:
            observations = res.json().get("observations") or []
            data: Dict[str, float] = {}
            for o in observations:
                try:
                    data[o["date"]] = float(o["value"])
                except (KeyError, TypeError, ValueError):
                    continue                     # "." -- no value for that period
            published = PublishedSeries({d: v for d, v in data.items() if d <= day}, day)
            if persist:
                GLOBAL_DUCKDB_CACHE.store_macro_series(disk, dict(published))
            _memo[memo_key] = published
            return published
        if res.status_code == 400 and _NOT_IN_ALFRED in res.text:
            if persist:
                GLOBAL_DUCKDB_CACHE.store_macro_series(none_disk, {})
            _memo[memo_key] = None
            return None
        if res.status_code in (429, 500, 502, 503, 504):
            time.sleep(2.0 * (attempt + 1))
            continue
        logger.warning("ALFRED %s as of %s: HTTP %s", series_id, day, res.status_code)
        return None                              # not kept: the next call asks again
    return None


# A PROJECTION AS PUBLISHED (2026-10-25). series_as_of keeps observations dated
# on or before the day, which is right for data and wrong for a projection: the
# FOMC's Summary of Economic Projections dates each median by the year it
# projects (GDPC1MD as of 2021-02-11: 2020 -2.4, 2021 4.2, 2022 3.2, 2023 2.4,
# all published 2020-12-16). The vintage of the day is still the whole lock --
# nothing published later is in it -- so this reader keeps every observation of
# it. Memoised for the process; a projection is never revised.
_projection_memo: Dict[str, Optional[Dict[str, float]]] = {}


def projection_as_of(series_id: str, as_of_date: str) -> Optional[Dict[str, float]]:
    """{observation date: value} of a projection series' vintage of as_of_date,
    the projected years after the day included; None when ALFRED cannot say."""
    key = api_key()
    if not key:
        return None
    day = as_of_date[:10]
    memo_key = f"{series_id}@{day}"
    if memo_key in _projection_memo:
        return _projection_memo[memo_key]
    params = {"series_id": series_id, "api_key": key, "file_type": "json",
              "realtime_start": day, "realtime_end": day}
    for attempt in range(3):
        _pace()
        try:
            res = http_breaker.get(API, params=params, timeout=30)
        except Exception as exc:
            logger.warning("ALFRED projection %s as of %s: request failed (%s)", series_id, day, type(exc).__name__)
            time.sleep(2.0 * (attempt + 1))
            continue
        if res.status_code == 200:
            data: Dict[str, float] = {}
            for o in res.json().get("observations") or []:
                try:
                    data[o["date"]] = float(o["value"])
                except (KeyError, TypeError, ValueError):
                    continue
            _projection_memo[memo_key] = data
            return data
        if res.status_code == 400 and _NOT_IN_ALFRED in res.text:
            _projection_memo[memo_key] = None
            return None
        if res.status_code in (429, 500, 502, 503, 504):
            time.sleep(2.0 * (attempt + 1))
            continue
        return None
    return None


# FRED'S CATALOGUE AS OF A DAY (2026-10-25, Rule 6). A step that needs a series
# its inputs lack has to find it first: FRED's search asked with a real-time
# period of one day returns the series known that day, each with its metadata
# of that day -- the last observation published by then, never a later one
# (measured: "Germany unemployment rate" as of 2019-05-28 ends 2019-03, the
# FOMC's GDP projections as of 2021-02-11 are December 2020's). A projection's
# own observations are dated by the year they project, so its last one lies
# after the day by design.
SEARCH_API = "https://api.stlouisfed.org/fred/series/search"
_SEARCH_FIELDS = ("id", "title", "frequency_short", "units_short", "seasonal_adjustment_short",
                  "observation_start", "observation_end")
_search_memo: Dict[str, Optional[List[Dict[str, str]]]] = {}


def search_as_of(text: str, as_of_date: str, limit: int = 20) -> Optional[List[Dict[str, str]]]:
    """The series a FRED search for `text` finds in the catalogue as it stood on
    as_of_date, most relevant first, each with its metadata of that day. None
    when FRED cannot be asked (no FRED_API_KEY, a failed request) -- never a
    guess; [] when the search finds nothing."""
    key = api_key()
    query = " ".join(str(text or "").split())[:200]
    if not key or not query:
        return None
    day = as_of_date[:10]
    memo_key = f"{query.lower()}@{day}@{limit}"
    if memo_key in _search_memo:
        return _search_memo[memo_key]
    params = {"search_text": query, "api_key": key, "file_type": "json",
              "realtime_start": day, "realtime_end": day, "limit": max(1, min(int(limit), 100))}
    for attempt in range(3):
        _pace()
        try:
            res = http_breaker.get(SEARCH_API, params=params, timeout=30)
        except Exception as exc:
            logger.warning("FRED search %r as of %s: request failed (%s)", query, day, type(exc).__name__)
            time.sleep(2.0 * (attempt + 1))
            continue
        if res.status_code == 200:
            rows = [{k: str(s.get(k) or "") for k in _SEARCH_FIELDS} for s in res.json().get("seriess") or []]
            _search_memo[memo_key] = rows
            return rows
        if res.status_code in (429, 500, 502, 503, 504):
            time.sleep(2.0 * (attempt + 1))
            continue
        logger.warning("FRED search %r as of %s: HTTP %s", query, day, res.status_code)
        return None
    return None


# THE UNITS OF A VINTAGE. A vintage is stated in the units of its day, and they
# change: on 2021-02-11 nonfinancial corporations' equities (NCBEILQ027S) were in
# millions of dollars and their total assets and liabilities (TABSNNCB,
# TLBSNNCB) in billions -- today all three are in millions. Dividing one by the
# others as read gave a Q-ratio of 2,344 where it was 1.66 (measured
# 2026-10-14). A figure built from more than one series converts each to
# millions of dollars first (money_scale_as_of).
SERIES_API = "https://api.stlouisfed.org/fred/series"
_TO_MILLIONS = {"thousands": 1e-3, "millions": 1.0, "billions": 1e3, "trillions": 1e6}
_NOT_MONEY = -1.0
_scale_memo: Dict[str, Optional[float]] = {}


def money_scale_from_units(units: str) -> Optional[float]:
    """Millions of dollars per unit for a units text like "Billions of Dollars"
    or "Millions of U.S. Dollars"; None for anything that is not a dollar amount."""
    words = (units or "").lower().split()
    if not words or "dollars" not in words:
        return None
    return _TO_MILLIONS.get(words[0])


def money_scale_as_of(series_id: str, as_of_date: str) -> Optional[float]:
    """Millions of dollars per unit of the series' vintage of as_of_date, from
    its units that day; None when it is not a dollar amount, has no vintage
    that day, or ALFRED cannot be asked. Kept on disk for a past day."""
    day = as_of_date[:10]
    key = api_key()
    if not key:
        return None
    memo_key = f"{series_id}@{day}"
    if memo_key in _scale_memo:
        return _scale_memo[memo_key]
    from .sqlite_cache import GLOBAL_DUCKDB_CACHE
    persist = day < date.today().isoformat()
    disk = f"ALFRED-UNITS:{memo_key}"
    if persist:
        stored = GLOBAL_DUCKDB_CACHE.get_macro_series(disk)
        if stored:
            scale = next(iter(stored.values()))
            _scale_memo[memo_key] = None if scale == _NOT_MONEY else scale
            return _scale_memo[memo_key]
    _pace()
    try:
        res = http_breaker.get(SERIES_API, params={"series_id": series_id, "api_key": key, "file_type": "json",
                                                   "realtime_start": day, "realtime_end": day}, timeout=30)
    except Exception as exc:
        logger.warning("ALFRED units of %s as of %s: request failed (%s)", series_id, day, type(exc).__name__)
        return None
    if res.status_code != 200:
        return None                              # not kept: the next call asks again
    seriess = res.json().get("seriess") or []
    units = str(seriess[0].get("units") or "") if seriess else ""
    scale = money_scale_from_units(units)
    if persist:
        GLOBAL_DUCKDB_CACHE.store_macro_series(disk, {units or "(none)": scale if scale is not None else _NOT_MONEY})
    _scale_memo[memo_key] = scale
    return scale

