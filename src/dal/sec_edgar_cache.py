"""
Persistent DuckDB cache for raw SEC EDGAR company-facts XBRL payloads and the
ticker -> CIK lookup table, stored on the external SSD alongside the price
cache (see sqlite_cache.py for the SSD mount-check the two caches share).

Downloading a company's full XBRL facts blob is the expensive part of
point-in-time fundamentals: one network round-trip per ticker against SEC's
strict 10 req/s rate limit. Previously this was cached in-process only
(sqlite_cache.GLOBAL_SQLITE_CACHE's in-memory dict), so every fresh process
(every backtest run) re-fetched from SEC from scratch. This module persists
it to disk once so repeat backtests read from the SSD instead of the network.
"""

import os
import json
import gzip
import logging
import threading
from typing import Any, Dict, Optional

import duckdb

from .duckdb_shared import SharedConnection

from .sqlite_cache import SSD_MOUNT_PATH, CACHE_DIR, ensure_ssd_connected

logger = logging.getLogger(__name__)

SEC_DB_PATH = os.path.join(CACHE_DIR, "sec_edgar_facts.duckdb")

STATUS_OK = "OK"
STATUS_NO_CIK = "NO_CIK"
STATUS_NOT_FOUND = "NOT_FOUND"
STATUS_ERROR = "ERROR"


class SECFactsCache(SharedConnection):
    """Thread-safe persistent DuckDB cache for SEC EDGAR company facts + the ticker->CIK lookup table."""

    def __init__(self, db_path: str = SEC_DB_PATH):
        self.db_path = db_path
        if os.path.abspath(db_path).startswith(os.path.abspath(SSD_MOUNT_PATH) + os.sep):
            ensure_ssd_connected()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._lock = threading.Lock()
        self._init_shared()   # opened on use, released when idle (duckdb_shared)
        self._mem_facts: Dict[str, Dict[str, Any]] = {}
        self._facts_status: Dict[str, str] = {}
        self._cik_map: Dict[str, str] = {}
        # In-process L1 cache of parsed facts JSON, on top of the DuckDB L2
        # cache. Worth it for the real pipeline (re-reads the same ticker's
        # facts 15-20+ times per analysis to pull different XBRL concepts).
        # A one-shot bulk downloader that writes each ticker exactly once and
        # never reads it back in the same process should disable this --
        # otherwise every fetched company's multi-MB JSON blob accumulates in
        # memory for the life of the run (observed: 4GB+ RSS after ~500
        # tickers), degrading throughput as the process thrashes.
        self.mem_cache_enabled = True
        self._init_schema()

    def _init_schema(self):
        with self._lock:
            try:
                col = self._con.execute(
                    "SELECT data_type FROM information_schema.columns "
                    "WHERE table_name = 'company_facts' AND column_name = 'facts_json';"
                ).fetchone()
                if col and col[0] != "BLOB":
                    # Pre-compression schema (plain-text VARCHAR) -- migrate by
                    # dropping and re-fetching rather than an in-place rewrite.
                    # This is a rebuildable cache (one SEC round-trip per
                    # ticker, well under a second each), and the old
                    # uncompressed rows were themselves the cause of the
                    # storage bloat/write-latency problem being fixed here.
                    logger.info("Migrating company_facts to compressed BLOB storage -- existing rows will be re-fetched.")
                    self._con.execute("DROP TABLE company_facts;")
            except Exception as e:
                logger.debug(f"SEC facts schema migration check error: {e}")

            self._con.execute("""
                CREATE TABLE IF NOT EXISTS company_facts (
                    ticker VARCHAR PRIMARY KEY,
                    cik VARCHAR,
                    status VARCHAR,
                    facts_json BLOB,
                    fetched_at TIMESTAMP DEFAULT current_timestamp
                );
            """)
            self._con.execute("""
                CREATE TABLE IF NOT EXISTS cik_lookup (
                    ticker VARCHAR PRIMARY KEY,
                    cik VARCHAR,
                    fetched_at TIMESTAMP DEFAULT current_timestamp
                );
            """)
            try:
                res = self._con.execute("SELECT ticker, status FROM company_facts;").fetchall()
                self._facts_status = {r[0]: r[1] for r in res}
            except Exception as e:
                logger.debug(f"SEC facts cache init error: {e}")
            try:
                res = self._con.execute("SELECT ticker, cik FROM cik_lookup;").fetchall()
                self._cik_map = {r[0]: r[1] for r in res}
            except Exception as e:
                logger.debug(f"SEC CIK cache init error: {e}")

    # --- ticker -> CIK lookup table (bulk file from SEC, fetched once) ---------

    def get_all_cik(self) -> Dict[str, str]:
        return dict(self._cik_map)

    def store_cik_map(self, mapping: Dict[str, str]) -> None:
        """Bulk persist the full ticker->CIK table in one transaction."""
        if not mapping:
            return
        rows = list(mapping.items())
        with self._lock:
            try:
                self._con.executemany(
                    "INSERT OR REPLACE INTO cik_lookup (ticker, cik) VALUES (?, ?);", rows
                )
                self._cik_map.update(mapping)
            except Exception as e:
                logger.debug(f"SEC CIK bulk store error: {e}")

    # --- per-ticker company facts (the big XBRL JSON blob) ---------------------

    def get_status(self, ticker: str) -> Optional[str]:
        """Cached fetch outcome ('OK'/'NO_CIK'/'NOT_FOUND'/'ERROR'), or None if never attempted."""
        return self._facts_status.get(ticker.upper().strip())

    def get_facts(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Parsed facts JSON for a ticker cached with status OK, else None."""
        t_clean = ticker.upper().strip()
        if self._facts_status.get(t_clean) != STATUS_OK:
            return None
        if t_clean in self._mem_facts:
            return self._mem_facts[t_clean]
        with self._lock:
            try:
                row = self._con.execute(
                    "SELECT facts_json FROM company_facts WHERE ticker = ?;", [t_clean]
                ).fetchone()
            except Exception as e:
                logger.debug(f"SEC facts read error for {t_clean}: {e}")
                return None
        if not row or row[0] is None:
            return None
        try:
            data = json.loads(gzip.decompress(row[0]).decode("utf-8"))
        except Exception as e:
            logger.debug(f"SEC facts JSON decode error for {t_clean}: {e}")
            return None
        if self.mem_cache_enabled:
            self._mem_facts[t_clean] = data
        return data

    def store_facts(self, ticker: str, cik: Optional[str], status: str, data: Optional[Dict[str, Any]]) -> None:
        """
        Persists `data` gzip-compressed (SEC XBRL JSON is highly repetitive
        text -- ~14x smaller compressed, e.g. AAPL's 4.0MB raw payload ->
        0.27MB). This isn't just disk savings: writing far fewer bytes per
        row directly cut the intermittent multi-second DuckDB write stalls
        observed when bulk-downloading thousands of multi-MB rows.
        """
        t_clean = ticker.upper().strip()
        payload = gzip.compress(json.dumps(data).encode("utf-8"), compresslevel=6) if data is not None else None
        with self._lock:
            try:
                self._con.execute(
                    "INSERT OR REPLACE INTO company_facts (ticker, cik, status, facts_json, fetched_at) "
                    "VALUES (?, ?, ?, ?, current_timestamp);",
                    [t_clean, cik, status, payload],
                )
                self._facts_status[t_clean] = status
                if data is not None and self.mem_cache_enabled:
                    self._mem_facts[t_clean] = data
            except Exception as e:
                logger.debug(f"SEC facts store error for {t_clean}: {e}")

    def stats(self) -> Dict[str, int]:
        """Counts by status, for progress reporting in the staged download script."""
        out: Dict[str, int] = {}
        for status in self._facts_status.values():
            out[status] = out.get(status, 0) + 1
        return out


GLOBAL_SEC_FACTS_CACHE = SECFactsCache()
