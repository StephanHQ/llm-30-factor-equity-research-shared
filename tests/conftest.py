"""The offline test tier's network guard (2026-10-05).

The suite hits live providers by design: that is what catches fabrication and
look-ahead bugs, which mocks cannot (CLAUDE.md). It runs in two tiers;
CI (.github/workflows/ci.yml) runs the first:

- OFFLINE, on every push: `-m "not live and not slow"` with
  AI_STOCK_ANALYST_OFFLINE=1 and an empty cache directory. Nothing is mocked --
  these tests simply need no network -- and this guard makes that a checked
  fact instead of an assumption: any network access fails the test, naming the
  host, unless the test is marked `live`.
- LIVE, on a developer's machine only: everything but `slow`, against the
  real providers (they refuse or throttle GitHub's runners).

The guard blocks at two levels, because Yahoo bypasses the first: Python
sockets (requests / urllib3 / http.client -- SEC EDGAR, FRED, World Bank,
CBOE, ...) and libcurl via curl_cffi (yfinance's transport). Without
AI_STOCK_ANALYST_OFFLINE it does nothing.
"""
import os
import shutil
import socket
import tempfile
from typing import Any, List

import pytest

OFFLINE = os.environ.get("AI_STOCK_ANALYST_OFFLINE", "").strip().lower() in ("1", "true", "yes", "on")

# Reports, bundles and charts go to a temporary directory, removed when the
# session ends (src/report_paths.py). A live run of the suite wrote its test
# doubles' reports over reports/LMT_2021-02-11/, the bundle of a real analysis.
# Set here, before any test imports the pipeline, whatever the shell holds.
_REPORTS_DIR = tempfile.mkdtemp(prefix="ai_stock_analyst_test_reports_")
os.environ["AI_STOCK_ANALYST_REPORTS_DIR"] = _REPORTS_DIR


def pytest_sessionfinish(session, exitstatus):
    shutil.rmtree(_REPORTS_DIR, ignore_errors=True)

# Hosts the current test phase tried to reach; reset at every phase.
_attempts: List[str] = []


class NetworkBlocked(BaseException):
    """Raised for any network access in the offline tier.

    A BaseException on purpose: the data layer catches `Exception` around
    every provider call and retries with back-off, so an ordinary error would
    be retried (and slept on) before degrading. This one is not caught there,
    and ends the test at the first attempt; pytest still records it as a
    failure of that test only."""


def _is_local(host: Any) -> bool:
    return host in (None, "", "localhost", "127.0.0.1", "::1") or (isinstance(host, str) and host.startswith("/"))


def _blocked(host: Any) -> NetworkBlocked:
    _attempts.append(str(host))
    return NetworkBlocked(f"offline test tier: network access to {host!r} is blocked "
                          f"(AI_STOCK_ANALYST_OFFLINE=1)")


if OFFLINE:
    _real_getaddrinfo = socket.getaddrinfo
    _real_connect = socket.socket.connect
    _real_connect_ex = socket.socket.connect_ex

    def _getaddrinfo(host, *args, **kwargs):
        if not _is_local(host):
            raise _blocked(host)
        return _real_getaddrinfo(host, *args, **kwargs)

    def _connect(self, address):
        host = address[0] if isinstance(address, tuple) else address
        if self.family in (socket.AF_INET, socket.AF_INET6) and not _is_local(host):
            raise _blocked(host)
        return _real_connect(self, address)

    def _connect_ex(self, address):
        host = address[0] if isinstance(address, tuple) else address
        if self.family in (socket.AF_INET, socket.AF_INET6) and not _is_local(host):
            raise _blocked(host)
        return _real_connect_ex(self, address)

    socket.getaddrinfo = _getaddrinfo
    socket.socket.connect = _connect
    socket.socket.connect_ex = _connect_ex

    try:  # yfinance's transport: libcurl, below Python's socket module
        from curl_cffi.requests.session import Session as _CurlSession

        def _curl_request(self, method, url, *args, **kwargs):
            raise _blocked(url)

        setattr(_CurlSession, "request", _curl_request)
    except ImportError:  # yfinance then falls back to requests, which the socket guard covers
        pass


def _check(item: pytest.Item) -> None:
    """Fail an unmarked test that tried the network, whether or not the code
    under test swallowed the error (the data layer degrades honestly, so a
    blocked call usually returns UNAVAILABLE rather than raising)."""
    hosts = sorted(set(_attempts))
    _attempts.clear()
    if OFFLINE and hosts and item.get_closest_marker("live") is None:
        raise pytest.fail.Exception(
            f"{item.nodeid} touched the network in the offline tier ({', '.join(hosts)[:300]}). "
            f"Mark it @pytest.mark.live -- never mock the provider.", pytrace=False)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_setup(item):
    _attempts.clear()
    try:
        return (yield)
    finally:
        _check(item)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    _attempts.clear()
    try:
        return (yield)
    finally:
        _check(item)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_teardown(item):
    _attempts.clear()
    try:
        return (yield)
    finally:
        _check(item)


@pytest.fixture(autouse=True)
def _fresh_outage_breaker():
    """Each test starts with every provider closed in the data layer's outage
    breaker (src/dal/http_breaker.py): one test's failures must not make a
    later test skip that provider. Imported only once the data layer is."""
    import sys
    breaker = sys.modules.get("src.dal.http_breaker")
    if breaker is not None:
        breaker.reset()
    yield


@pytest.fixture(autouse=True)
def _alfred_for_live_tests_only(request, monkeypatch):
    """A test not marked `live` reads FRED the way it stubs it: with an empty
    FRED_API_KEY, src/dal/alfred.py asks nothing and the readers take today's
    file -- fetch_fred_full_series, which such a test replaces. Empty rather than
    unset, so loading .env later (src/config_env.py) does not put the key back.
    A live test keeps the key, and ALFRED."""
    if request.node.get_closest_marker("live") is None:
        monkeypatch.setenv("FRED_API_KEY", "")
    yield

