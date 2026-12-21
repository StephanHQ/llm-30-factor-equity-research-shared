"""
High-Performance Read-Only DuckDB Price Cache & Direct Yahoo Chart Fetcher.

Core Principles:
1. DuckDB is STRICTLY A READ-ONLY LOCAL PRICE CACHE, stored on the external SSD
   when it is mounted (~124 MB), otherwise in a repo-local `.cache/` directory.
   See resolve_cache_dir() below for the resolution order and what the local
   fallback does and does not give you.
2. NO analysis artifacts, NO temporary JSON payloads, and NO backtest results are ever written to DuckDB.
3. DuckDB is opened in read_only=True mode during analysis & screening, ensuring ZERO file size bloat.
4. Fast in-memory indexing for instantaneous 0.00005s price lookups.
"""

from .listings import yahoo_symbol_of
from .frames import datetime_index, ymd
import os
import time
import json
import random
import logging
import threading
from typing import Dict, Any, Optional, Tuple, List, Set
from datetime import datetime
import requests
from . import http_breaker
import pandas as pd
import duckdb

from .duckdb_shared import SharedConnection

logger = logging.getLogger(__name__)

# All DuckDB files (current and future) live on the external SSD, not in the repo.
# The SSD's mount point can be overridden via the AI_STOCK_ANALYST_SSD env var if the
# volume name or mount path ever changes.
SSD_VOLUME_NAME = "ATM_project"
SSD_MOUNT_PATH = os.environ.get("AI_STOCK_ANALYST_SSD", os.path.join("/Volumes", SSD_VOLUME_NAME))
SSD_CACHE_DIR = os.path.join(SSD_MOUNT_PATH, "AI_Stock_Analyst", "duckdb")

# Repo-local fallback (gitignored). sqlite_cache.py -> src/dal -> src -> repo root.
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOCAL_CACHE_DIR = os.path.join(_REPO_ROOT, ".cache")


def resolve_cache_dir() -> Tuple[str, bool]:
    """Pick the directory the DuckDB caches live in. Returns (dir, is_ssd).

    Resolution order:
      1. AI_STOCK_ANALYST_CACHE_DIR -- explicit override, used verbatim.
      2. The external SSD, when it is actually mounted.
      3. A repo-local `.cache/` directory.

    Case 3 is a *degraded* mode, not an equivalent one. The SSD holds the full
    ~1.2 GB working set (1.25M daily price bars plus the SEC company-facts
    blobs); the local directory holds only whatever subset happens to have been
    fetched into it, so every miss becomes a live network round-trip against
    the provider's rate limit. It is warned about loudly, once, at import.

    What it must not do is fail at import time. Before this, importing any
    module that transitively touched a cache raised ExternalSSDNotConnected-
    Error whenever the drive was unplugged, so the test suite could not even be
    collected and the project could not run at all on a machine without that
    specific physical disk.
    """
    override = os.environ.get("AI_STOCK_ANALYST_CACHE_DIR")
    if override:
        return override, False
    if os.path.ismount(SSD_MOUNT_PATH):
        return SSD_CACHE_DIR, True
    return LOCAL_CACHE_DIR, False


CACHE_DIR, CACHE_DIR_IS_SSD = resolve_cache_dir()
DB_PATH = os.path.join(CACHE_DIR, "market_data.duckdb")

if not CACHE_DIR_IS_SSD and not os.environ.get("AI_STOCK_ANALYST_CACHE_DIR"):
    logger.warning(
        "External SSD '%s' is not mounted (expected at %s). Falling back to the "
        "repo-local cache at %s, which holds only a partial working set -- every "
        "cache miss becomes a rate-limited network fetch, so backtests and "
        "universe screens will be far slower and may hit provider limits. Mount "
        "the SSD, or set AI_STOCK_ANALYST_SSD / AI_STOCK_ANALYST_CACHE_DIR, for "
        "full-speed runs.",
        SSD_VOLUME_NAME, SSD_MOUNT_PATH, LOCAL_CACHE_DIR,
    )


class ExternalSSDNotConnectedError(RuntimeError):
    """Raised when the external SSD holding the DuckDB caches is not mounted."""


def ensure_ssd_connected() -> None:
    """Verify the external SSD is mounted before any DuckDB file is opened.

    Fails fast with a clear message instead of letting DuckDB silently create
    a fresh, empty database on the internal disk at the same relative path.

    Callers only invoke this for a db_path that actually resolves *under* the
    SSD mount point. That is the case the guard exists for: writing to
    /Volumes/<drive>/... while the drive is unplugged is exactly what silently
    creates an empty database shadowing the real one. A repo-local fallback
    path is not under the mount, so it correctly skips this check.
    """
    if not os.path.ismount(SSD_MOUNT_PATH):
        raise ExternalSSDNotConnectedError(
            f"External SSD '{SSD_VOLUME_NAME}' is not connected (expected mount point: "
            f"{SSD_MOUNT_PATH}). Plug in the SSD and make sure it's mounted, then retry. "
            f"If the drive is mounted under a different name/path, set the "
            f"AI_STOCK_ANALYST_SSD environment variable to its mount point."
        )

# The chart API is asked under this project's own name. It used to be asked
# under a browser User-Agent drawn at random from four per request, which is
# disguise, not identification. Measured 2026-10-06: Yahoo's edge answers this
# string with data (it refuses only python-requests' default, with a 429), and
# after a burst of requests it throttled the browser string while still
# answering this one.
YAHOO_HEADERS = {"User-Agent": "AI_Stock_Analyst research"}


class DuckDBMarketDataCache(SharedConnection):
    """Thread-safe persistent DuckDB price cache for 10-year daily OHLC market history."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        if os.path.abspath(db_path).startswith(os.path.abspath(SSD_MOUNT_PATH) + os.sep):
            ensure_ssd_connected()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        if os.path.exists(self.db_path) and os.path.getsize(self.db_path) == 0:
            try:
                os.remove(self.db_path)
            except Exception:
                pass
        self._lock = threading.Lock()
        self._init_shared()   # opened on use, released when idle (duckdb_shared)
        self._mem_prices: Dict[str, pd.DataFrame] = {}
        self._mem_market: Dict[str, Dict[str, Any]] = {}
        self._mem_fin: Dict[str, Dict[str, Any]] = {}
        self._cached_ticker_set: Set[str] = set()
        self._cached_macro_series_keys: Set[str] = set()
        self._init_cache()

    def _init_cache(self):
        """Initialize database schema and in-memory ticker registry."""
        with self._lock:
            self._con.execute("""
                CREATE TABLE IF NOT EXISTS daily_prices (
                    ticker VARCHAR,
                    date VARCHAR,
                    open DOUBLE,
                    high DOUBLE,
                    low DOUBLE,
                    close DOUBLE,
                    volume DOUBLE,
                    PRIMARY KEY (ticker, date)
                );
            """)
            try:
                res = self._con.execute("SELECT DISTINCT ticker FROM daily_prices;").fetchall()
                self._cached_ticker_set = set(r[0] for r in res)
            except Exception as e:
                logger.debug(f"DuckDB init error: {e}")
                self._cached_ticker_set = set()

            # Fix-Design Phase 6 (open_lmt_case_study_flakiness.md): real
            # full-history FRED/World Bank series (src/dal/macro_regime.py),
            # persisted across process boundaries -- previously only cached
            # in a bare process-local dict, so every fresh process (including
            # every real production run and backtest worker) re-fetched over
            # the network, and a single transient failure silently and
            # permanently poisoned that process's copy with {} as if the
            # series genuinely had no data.
            self._con.execute("""
                CREATE TABLE IF NOT EXISTS macro_series (
                    series_key VARCHAR,
                    date VARCHAR,
                    value DOUBLE,
                    PRIMARY KEY (series_key, date)
                );
            """)
            try:
                res = self._con.execute("SELECT DISTINCT series_key FROM macro_series;").fetchall()
                self._cached_macro_series_keys = set(r[0] for r in res)
            except Exception as e:
                logger.debug(f"DuckDB macro_series init error: {e}")
                self._cached_macro_series_keys = set()

    def has_macro_series(self, series_key: str) -> bool:
        """Instant in-memory check for whether a FRED/World-Bank series was ever successfully persisted."""
        return series_key in self._cached_macro_series_keys

    def get_macro_series(self, series_key: str) -> Optional[Dict[str, float]]:
        """
        Real disk-persisted full history for a FRED/World-Bank series
        (`series_key` e.g. "FRED:FEDFUNDS" or "WB:US:SP.POP.GROW"), or None
        if this key was never successfully persisted (distinct from "was
        fetched once and confirmed to genuinely have zero real observations,"
        which IS persisted -- an empty dict -- once genuinely confirmed).
        """
        if series_key not in self._cached_macro_series_keys:
            return None
        with self._lock:
            try:
                rows = self._con.execute(
                    "SELECT date, value FROM macro_series WHERE series_key = ?;", [series_key]
                ).fetchall()
                return {r[0]: r[1] for r in rows if r[0] != "__CONFIRMED_EMPTY__"}
            except Exception as e:
                logger.debug(f"DuckDB macro_series read error for {series_key}: {e}")
                return None

    def store_macro_series(self, series_key: str, series: Dict[str, float]) -> None:
        """
        Persists a real, successfully-fetched (even if genuinely empty)
        FRED/World-Bank series. Callers must only invoke this after a real
        confirmed server response -- never after a network failure/exception,
        which should leave the series un-persisted so a later call (in this
        process or a fresh one) retries instead of trusting a poisoned empty
        result forever.
        """
        with self._lock:
            try:
                if series:
                    rows = [(series_key, d, v) for d, v in series.items()]
                    self._con.executemany(
                        "INSERT OR REPLACE INTO macro_series (series_key, date, value) VALUES (?, ?, ?);", rows
                    )
                else:
                    # Genuinely-confirmed-empty series: persist a sentinel row
                    # so has_macro_series()/get_macro_series() can distinguish
                    # "confirmed empty" from "never successfully fetched" on a
                    # later call, without needing a special-cased empty-dict
                    # INSERT (DuckDB has nothing to insert for zero rows).
                    # The marker row carries NULL, not a 0.0 observation.
                    self._con.execute(
                        "INSERT OR REPLACE INTO macro_series (series_key, date, value) VALUES (?, ?, ?);",
                        [series_key, "__CONFIRMED_EMPTY__", None],
                    )
                self._cached_macro_series_keys.add(series_key)
            except Exception as e:
                logger.debug(f"DuckDB macro_series store error for {series_key}: {e}")

    def has_ticker_history(self, ticker: str) -> bool:
        """Instant in-memory check if ticker has historical prices in DuckDB.

        Prices are keyed by the Yahoo symbol; a stated listing (SYMBOL:MIC) is
        translated first, as everywhere price history meets the store.
        """
        return yahoo_symbol_of(ticker.upper().strip()) in self._cached_ticker_set

    def price_date_range(self, ticker: str) -> Optional[Tuple[str, str]]:
        """(first, last) day of the prices stored for `ticker`, or None."""
        t_clean = yahoo_symbol_of(ticker.upper().strip())
        if t_clean not in self._cached_ticker_set:
            return None
        with self._lock:
            try:
                row = self._con.execute("SELECT MIN(date), MAX(date) FROM daily_prices WHERE ticker = ?;",
                                        [t_clean]).fetchone()
            except Exception as e:
                logger.debug(f"DuckDB range read error for {t_clean}: {e}")
                return None
        if not row or row[0] is None or row[1] is None:
            return None
        return str(row[0])[:10], str(row[1])[:10]

    def get_price_history(self, ticker: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """Fetch cached daily price history directly from DuckDB."""
        t_clean = yahoo_symbol_of(ticker.upper().strip())
        if t_clean not in self._cached_ticker_set:
            return None

        mem_key = f"{t_clean}_{start_date}_{end_date}"
        if mem_key in self._mem_prices:
            return self._mem_prices[mem_key]

        query = """
            SELECT date, open as Open, high as High, low as Low, close as Close, volume as Volume 
            FROM daily_prices 
            WHERE ticker = ? AND date >= ? AND date <= ? 
            ORDER BY date ASC;
        """
        with self._lock:
            try:
                df = self._con.execute(query, [t_clean, start_date, end_date]).fetchdf()
                if df is not None and not df.empty and len(df) >= 3:
                    df["date"] = pd.to_datetime(df["date"])
                    df.set_index("date", inplace=True)
                    self._mem_prices[mem_key] = df
                    return df
            except Exception as e:
                logger.debug(f"DuckDB read error for {t_clean}: {e}")
        return None

    def store_price_history(self, ticker: str, df: pd.DataFrame) -> None:
        """Store daily price DataFrame into DuckDB (used ONLY during initial universe download)."""
        if df is None or df.empty:
            return
        t_clean = yahoo_symbol_of(ticker.upper().strip())

        def _real_or_none(value: Any) -> Optional[float]:
            # A missing or NaN field is stored as NULL. It used to be filled
            # in: open/high/low with that day's close and volume with 0.0,
            # which wrote a flat bar and a zero-volume day into the cache.
            if value is None or pd.isna(value):
                return None
            return float(value)

        clean_rows = []
        for dt_idx, row in df.iterrows():
            try:
                d_str = ymd(dt_idx)  # an unreadable date is skipped with its row, never stored
                c_val = _real_or_none(row.get("Close"))
                if c_val is None or c_val <= 0.001:
                    continue
                clean_rows.append({
                    "ticker": t_clean,
                    "date": d_str,
                    "open": _real_or_none(row.get("Open")),
                    "high": _real_or_none(row.get("High")),
                    "low": _real_or_none(row.get("Low")),
                    "close": c_val,
                    "volume": _real_or_none(row.get("Volume")),
                })
            except Exception:
                continue

        if not clean_rows:
            return

        insert_df = pd.DataFrame(clean_rows)

        with self._lock:
            try:
                con = self._con
                con.register("insert_view", insert_df)
                # Delete-then-insert rather than INSERT OR REPLACE.
                #
                # The live database has NO constraints: `CREATE TABLE IF NOT
                # EXISTS` above declares PRIMARY KEY (ticker, date), but the
                # table was rebuilt without it during the DuckDB compaction, and
                # `IF NOT EXISTS` never re-applies a schema to a table that is
                # already there. So `INSERT OR REPLACE` raised
                #   Binder Error: There are no UNIQUE/PRIMARY KEY constraints
                #   that refer to this table
                # on every single call, and the bare `except` below logged it at
                # DEBUG and moved on -- meaning NO new ticker could be added to
                # the price cache at all, silently, for as long as that schema
                # has been in place.
                #
                # That is what left the sector ETFs (XLI/XLP/XLK/...) permanently
                # uncached, forcing a live rate-limited Yahoo fetch on every
                # process and making Factors 3 and 4 non-reproducible across
                # runs. This form is idempotent and depends on no constraint, so
                # it works on the existing 3.4M-row table without migrating it.
                con.execute("BEGIN TRANSACTION;")
                con.execute(
                    "DELETE FROM daily_prices WHERE ticker = ? "
                    "AND date IN (SELECT date FROM insert_view);",
                    [t_clean],
                )
                con.execute("INSERT INTO daily_prices SELECT * FROM insert_view;")
                con.execute("COMMIT;")
                con.unregister("insert_view")
                self._cached_ticker_set.add(t_clean)
            except Exception as e:
                # The connection is shared now (duckdb_shared): a transaction
                # left open would fail every later query on it.
                if self._conn is not None:
                    try:
                        self._conn.execute("ROLLBACK;")
                    except Exception:
                        pass
                # WARNING, not DEBUG: a silent store failure is precisely how the
                # bug above stayed invisible. A cache that cannot be written is a
                # correctness problem, not a performance note.
                logger.warning(f"DuckDB store price FAILED for {t_clean}: {e}")

    # Fast in-memory caching for fundamentals and market info (0 disk writes, 0 DB bloat)
    def get_market_info(self, ticker: str, as_of_date: Optional[str]) -> Optional[Dict[str, Any]]:
        t_clean = ticker.upper().strip()
        date_key = as_of_date or "latest"
        return self._mem_market.get(f"{t_clean}_{date_key}")

    def store_market_info(self, ticker: str, as_of_date: Optional[str], data: Dict[str, Any]) -> None:
        t_clean = ticker.upper().strip()
        date_key = as_of_date or "latest"
        self._mem_market[f"{t_clean}_{date_key}"] = data

    def get_financials(self, ticker: str, as_of_date: Optional[str]) -> Optional[Dict[str, Any]]:
        t_clean = ticker.upper().strip()
        date_key = as_of_date or "latest"
        return self._mem_fin.get(f"{t_clean}_{date_key}")

    def store_financials(self, ticker: str, as_of_date: Optional[str], data: Dict[str, Any]) -> None:
        t_clean = ticker.upper().strip()
        date_key = as_of_date or "latest"
        self._mem_fin[f"{t_clean}_{date_key}"] = data


def _calendar_days(df: pd.DataFrame) -> pd.DataFrame:
    """Daily bars indexed by calendar day, as the price store keeps them.

    Yahoo stamps each bar at its session's open in UTC (14:30 for New York,
    07:00 for Xetra), the store at midnight. A live series sliced with
    `index <= as_of_date` therefore lost the date's own bar while the stored
    one kept it, so the first run of an analysis and every later one read
    different closes (2026-10-23: EXV1.DE's 1-year return to 2021-06-30 was
    +46.69% live, +45.23% from the store). Where a day appears twice (a
    session bar and an intraday one), the later is kept."""
    if df.empty:
        return df
    out = df.copy()
    out.index = pd.DatetimeIndex(out.index).normalize()
    return out[~out.index.duplicated(keep="last")]


class DirectYahooChartFetcher:
    """High-speed direct Yahoo Finance v8 chart API client with automatic DuckDB caching."""

    def __init__(self, cache: Optional[DuckDBMarketDataCache] = None):
        self.cache = cache or DuckDBMarketDataCache()

    def fetch_10year_history(self, ticker: str) -> Optional[pd.DataFrame]:
        """Fetch 10-year daily OHLC history directly from Yahoo v8 endpoint with 429 retry."""
        t_clean = yahoo_symbol_of(ticker.upper().strip())
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{t_clean}?interval=1d&range=10y"

        for attempt in range(3):
            try:
                resp = http_breaker.get(url, headers=YAHOO_HEADERS, timeout=8)
                if resp.status_code == 429:
                    time.sleep(1.0 + random.uniform(0.5, 1.2))
                    continue
                if resp.status_code != 200:
                    # Transient (502/503/connection-reset-as-error-page) as well
                    # as genuine 404s land here -- retry rather than bailing on
                    # the first hiccup, since a real 404 will just fail all 3
                    # attempts anyway and a transient one recovers.
                    time.sleep(0.5)
                    continue
                data = resp.json()
                res_list = data.get("chart", {}).get("result")
                if not res_list:
                    time.sleep(0.5)
                    continue
                res = res_list[0]
                timestamps = res.get("timestamp")
                quotes_list = res.get("indicators", {}).get("quote")
                if not timestamps or not quotes_list:
                    time.sleep(0.5)
                    continue
                quotes = quotes_list[0]
                # A series Yahoo did not return is missing (NaN, stored as
                # NULL), not an empty list -- which made the frame fail to
                # build. A missing close leaves nothing after the dropna below.
                df = pd.DataFrame({
                    "Open": quotes.get("open"),
                    "High": quotes.get("high"),
                    "Low": quotes.get("low"),
                    "Close": quotes.get("close"),
                    "Volume": quotes.get("volume"),
                }, index=pd.to_datetime(timestamps, unit="s")).astype(float)
                df.dropna(subset=["Close"], inplace=True)
                df = _calendar_days(df)
                if not df.empty and len(df) >= 5:
                    self.cache.store_price_history(t_clean, df)
                    return df
                time.sleep(0.5)
            except Exception:
                time.sleep(0.5)

        return None

    def fetch_history_explicit_range(self, ticker: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """
        Real live fetch using explicit period1/period2 Unix timestamps
        instead of a relative range (e.g. "10y") -- avoids a real clock-
        drift bug found via a Fix-Design Phase 1 data-truth audit: the
        cache's rolling "10 years back from whenever it was populated"
        window silently stops covering a FIXED historical backtest date as
        real wall-clock time passes (verified directly: XOM's real cached
        coverage starts 2016-08-15, no longer reaching back to this
        project's own fixed 2016-03-15 backtest start date). An explicit
        date range is immune to this -- confirmed against live Yahoo data
        back to 2014-12-31 regardless of "today"'s date.
        """
        ticker = yahoo_symbol_of(ticker.upper().strip())
        t_clean = ticker.upper().strip()
        try:
            from datetime import datetime as _dt
            period1 = int(_dt.strptime(start_date, "%Y-%m-%d").timestamp())
            period2 = int(_dt.strptime(end_date, "%Y-%m-%d").timestamp()) + 86400
        except Exception:
            return None
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{t_clean}?interval=1d&period1={period1}&period2={period2}"

        for attempt in range(3):
            try:
                resp = http_breaker.get(url, headers=YAHOO_HEADERS, timeout=10)
                if resp.status_code == 429:
                    time.sleep(1.0 + random.uniform(0.5, 1.2))
                    continue
                if resp.status_code != 200:
                    time.sleep(0.5)
                    continue
                data = resp.json()
                res_list = data.get("chart", {}).get("result")
                if not res_list:
                    time.sleep(0.5)
                    continue
                res = res_list[0]
                timestamps = res.get("timestamp")
                quotes_list = res.get("indicators", {}).get("quote")
                if not timestamps or not quotes_list:
                    time.sleep(0.5)
                    continue
                quotes = quotes_list[0]
                # A series Yahoo did not return is missing (NaN, stored as
                # NULL), not an empty list -- which made the frame fail to
                # build. A missing close leaves nothing after the dropna below.
                df = pd.DataFrame({
                    "Open": quotes.get("open"),
                    "High": quotes.get("high"),
                    "Low": quotes.get("low"),
                    "Close": quotes.get("close"),
                    "Volume": quotes.get("volume"),
                }, index=pd.to_datetime(timestamps, unit="s")).astype(float)
                df.dropna(subset=["Close"], inplace=True)
                df = _calendar_days(df)
                if not df.empty:
                    return df
                time.sleep(0.5)
            except Exception:
                time.sleep(0.5)
        return None

    def get_or_fetch_history(self, ticker: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """Check DuckDB disk cache first (instant read-only lookup).

        `ticker` may be a stated listing (SYMBOL:MIC); it is translated to the
        Yahoo symbol here, the one place price history meets the provider.
        """
        ticker = yahoo_symbol_of(ticker.upper().strip())
        cached = self.cache.get_price_history(ticker, start_date, end_date)
        if cached is not None and not cached.empty and len(cached) >= 3:
            return cached

        if not self.cache.has_ticker_history(ticker):
            df_full = self.fetch_10year_history(ticker)
            if df_full is not None and not df_full.empty:
                recovered = self.cache.get_price_history(ticker, start_date, end_date)
                if recovered is not None and not recovered.empty and len(recovered) >= 3:
                    return recovered

        # Real coverage-gap fallback: the ticker IS cached, but not for this
        # specific (typically early) requested window -- a live fetch with
        # an explicit date range, not persisted (the compacted cache is
        # read-only), returned in-memory. Only reached when the fast cache
        # paths above have already failed, so this doesn't add live-network
        # cost to the common case.
        live = self.fetch_history_explicit_range(ticker, start_date, end_date)
        if live is not None and not live.empty:
            # Compare by calendar day: Yahoo stamps bars at the session open
            # (14:30 / 07:00 UTC), so a raw `index <= end_date` dropped the
            # end date's own bar (uncached LMT at 2021-02-11 returned the
            # 2021-02-10 close 342.19 instead of 339.14).
            days = datetime_index(live.index).normalize()
            mask = (days >= pd.Timestamp(start_date)) & (days <= pd.Timestamp(end_date))
            sliced = live.loc[mask]
            if not sliced.empty:
                return sliced

        return None


class AdaptiveRateLimiter:
    """Intelligent rate-limiting and backoff engine with circuit-breaker."""

    def __init__(self, initial_delay_sec: float = 0.02, max_retries: int = 3):
        self.delay_sec = initial_delay_sec
        self.max_retries = max_retries
        self.consecutive_rate_limits = 0

    def throttle(self):
        jitter = random.uniform(0.01, 0.03)
        time.sleep(self.delay_sec + jitter)

    def on_rate_limit(self):
        self.consecutive_rate_limits += 1
        backoff = min(5.0, 1.5 ** min(self.consecutive_rate_limits, 4) + random.uniform(0.2, 0.8))
        time.sleep(backoff)
        self.delay_sec = min(0.25, self.delay_sec * 1.3)

    def on_success(self):
        if self.consecutive_rate_limits > 0:
            self.consecutive_rate_limits = max(0, self.consecutive_rate_limits - 1)
        self.delay_sec = max(0.01, self.delay_sec * 0.95)


# Global Singletons & Backward Compatibility Alias
SQLiteMarketDataCache = DuckDBMarketDataCache
GLOBAL_DUCKDB_CACHE = DuckDBMarketDataCache()
GLOBAL_SQLITE_CACHE = GLOBAL_DUCKDB_CACHE
GLOBAL_DIRECT_FETCHER = DirectYahooChartFetcher(cache=GLOBAL_DUCKDB_CACHE)
GLOBAL_RATE_LIMITER = AdaptiveRateLimiter()
