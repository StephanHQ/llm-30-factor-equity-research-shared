"""DuckDB caches that processes take turns with (2026-10-06).

DuckDB lets one process at a time open a database file for writing, and each
of this data layer's three caches -- the price history (sqlite_cache), the SEC
company facts (sec_edgar_cache) and the XBRL alias discoveries -- opened its
file when it was imported and held it until the process ended. A capture that
ran for hours therefore locked every test run, script and second analysis on
the machine out at import ("One process at a time may touch the DAL",
CLAUDE.md); each had to be pointed at an isolated, empty cache instead.

A cache now holds its file only while it is in use. SharedConnection opens it
on the first query and closes it after IDLE_RELEASE_SECONDS without one, and a
process that finds the file held by another waits its turn -- saying so in the
log -- for up to LOCK_WAIT_SECONDS, rather than failing. A burst of queries
keeps the connection (reopening costs ~17 ms a query on the price cache,
against ~2 ms on an open one); the gaps an analysis spends waiting on the
model or the network are when another process gets in. Within one process the
cache's own lock serializes its queries, as before.
"""
from __future__ import annotations

import logging
import random
import threading
import time
from typing import Optional

import duckdb

logger = logging.getLogger(__name__)

# Engineering judgment, not measurements.
IDLE_RELEASE_SECONDS = 2.0
LOCK_WAIT_SECONDS = 600.0


class CacheBusy(RuntimeError):
    """Another process held the cache's file for LOCK_WAIT_SECONDS."""


def open_waiting(path: str) -> duckdb.DuckDBPyConnection:
    """A read-write connection to `path`, waiting while another process holds
    the file. Any other error is raised at once."""
    deadline = time.monotonic() + LOCK_WAIT_SECONDS
    delay = 0.05
    warned = False
    while True:
        try:
            return duckdb.connect(path, read_only=False)
        except duckdb.IOException as exc:
            if "lock" not in str(exc).lower():
                raise
            if time.monotonic() >= deadline:
                logger.warning("%s: held by another process for %.0fs; giving up", path, LOCK_WAIT_SECONDS)
                raise CacheBusy(f"{path} was held by another process for {LOCK_WAIT_SECONDS:.0f}s: {exc}") from exc
            if not warned:
                logger.warning("%s is held by another process; waiting for it (up to %.0fs)", path,
                               LOCK_WAIT_SECONDS)
                warned = True
            time.sleep(delay + random.uniform(0.0, delay))
            delay = min(delay * 2.0, 1.0)


class SharedConnection:
    """Mixin for a cache with `db_path` and a threading `_lock`: `self._con` is
    the open connection, opened on use and closed after IDLE_RELEASE_SECONDS
    idle. Read it only while holding `self._lock`, as every cache does."""

    db_path: str
    _lock: threading.Lock

    def _init_shared(self) -> None:
        self._conn: Optional[duckdb.DuckDBPyConnection] = None
        self._last_use = 0.0
        self._release_timer: Optional[threading.Timer] = None

    @property
    def _con(self) -> duckdb.DuckDBPyConnection:
        if self._conn is None:
            self._conn = open_waiting(self.db_path)
        self._last_use = time.monotonic()
        if self._release_timer is None:
            self._arm(IDLE_RELEASE_SECONDS)
        return self._conn

    def _arm(self, delay: float) -> None:
        timer = threading.Timer(delay, self._release_if_idle)
        timer.daemon = True
        self._release_timer = timer
        timer.start()

    def _release_if_idle(self) -> None:
        with self._lock:
            self._release_timer = None
            if self._conn is None:
                return
            idle = time.monotonic() - self._last_use
            if idle < IDLE_RELEASE_SECONDS:
                self._arm(IDLE_RELEASE_SECONDS - idle)
                return
            try:
                self._conn.close()
            finally:
                self._conn = None

    def release(self) -> None:
        """Close the file now (a test, or a process about to hand it over)."""
        with self._lock:
            if self._release_timer is not None:
                self._release_timer.cancel()
                self._release_timer = None
            if self._conn is not None:
                try:
                    self._conn.close()
                finally:
                    self._conn = None
