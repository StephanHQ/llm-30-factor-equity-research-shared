"""DuckDB caches that processes take turns with (src/dal/duckdb_shared.py).

Each cache used to hold its file from import to exit, so a long capture
locked every test run and script out of the cache (2026-10-06).
"""
import subprocess
import sys
import threading
import time

import duckdb
import pytest

from src.dal import duckdb_shared as ds


class _Cache(ds.SharedConnection):
    def __init__(self, path):
        self.db_path = str(path)
        self._lock = threading.Lock()
        self._init_shared()


def _another_process_can_open(path) -> bool:
    code = f"import duckdb; duckdb.connect({str(path)!r}).close()"
    return subprocess.run([sys.executable, "-c", code], capture_output=True).returncode == 0


def _hold_in_another_process(path, seconds):
    proc = subprocess.Popen(
        [sys.executable, "-c", f"import duckdb, time; c = duckdb.connect({str(path)!r}); print('held', flush=True); "
                               f"time.sleep({seconds}); c.close()"], stdout=subprocess.PIPE, text=True)
    assert proc.stdout is not None and proc.stdout.readline().strip() == "held"
    return proc


def test_the_file_is_free_for_another_process_once_the_cache_is_idle(monkeypatch, tmp_path):
    monkeypatch.setattr(ds, "IDLE_RELEASE_SECONDS", 0.2)
    path = tmp_path / "c.duckdb"
    cache = _Cache(path)
    with cache._lock:
        cache._con.execute("CREATE TABLE t (x INTEGER)")
    assert not _another_process_can_open(path), "held while in use"
    deadline = time.monotonic() + 5
    while cache._conn is not None and time.monotonic() < deadline:
        time.sleep(0.05)
    assert cache._conn is None and _another_process_can_open(path)
    with cache._lock:
        assert cache._con.execute("SELECT count(*) FROM t").fetchone() == (0,), "reopened on the next query"
    cache.release()


def test_a_file_another_process_holds_is_waited_for(tmp_path):
    path = tmp_path / "w.duckdb"
    duckdb.connect(str(path)).close()
    holder = _hold_in_another_process(path, 1.0)
    t0 = time.monotonic()
    con = ds.open_waiting(str(path))
    waited = time.monotonic() - t0
    con.close()
    holder.wait()
    assert waited > 0.3, "it used to fail at once"


def test_the_wait_has_a_limit(monkeypatch, tmp_path):
    monkeypatch.setattr(ds, "LOCK_WAIT_SECONDS", 0.3)
    path = tmp_path / "l.duckdb"
    duckdb.connect(str(path)).close()
    holder = _hold_in_another_process(path, 3.0)
    with pytest.raises(ds.CacheBusy):
        ds.open_waiting(str(path))
    holder.kill()
    holder.wait()
