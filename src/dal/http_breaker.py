"""Every data-layer HTTP request, with a per-provider outage breaker (2026-10-06).

WHY
A provider that is down does not fail fast. Each request waits out its
timeout, the caller retries with back-off, and the next fetch does the same:
when FRED's edge refused this project's requests (2026-10-06, ee183fc) a cold
run sat through every one of them. Missing data never ends a run here -- a
failed fetch reads UNAVAILABLE -- so the right response to an outage is to
stop asking that provider for a while and let every later fetch degrade at
once, and to say so in the run's record.

THE RULE (engineering judgment, not a measurement)
After FAILURE_LIMIT failures IN A ROW from one host -- a connection error, a
timeout, or a 5xx answer other than 503 -- the host is treated as down for
COOL_OFF_SECONDS: requests to it raise ProviderDown without being sent. After
the cool-off one request is let through; an answer closes the breaker, another
failure opens it again. A 4xx is an answer (a 404 is "no such series"), and a
503 or a 429 says "slow down": SEC answers a burst of requests with 503s, and
treating them as an outage made a busy run skip SEC for five minutes where the
callers' own back-off would have got the data (seen 2026-10-07, while a
classification pass ran beside the test suite).

ProviderDown subclasses requests' ConnectionError, so every handler that
already treats a failed request as a gap treats a skipped one the same way.
`outages()` is what the run manifest records (src/run_manifest.py).
"""
from __future__ import annotations

import re
import threading
import time
from datetime import datetime, timezone
from typing import Any, Dict, List
from urllib.parse import urlparse

import requests

FAILURE_LIMIT = 5
COOL_OFF_SECONDS = 300.0
# Answers that mean "slow down", not "down": never counted as a failure.
_THROTTLING = frozenset({429, 503})


class ProviderDown(requests.exceptions.ConnectionError):
    """A request not sent: its host failed FAILURE_LIMIT times in a row and is
    in its cool-off."""


class _Host:
    def __init__(self) -> None:
        self.failures_in_a_row = 0
        self.down_until = 0.0
        self.outages: List[Dict[str, Any]] = []


_HOSTS: Dict[str, _Host] = {}
_LOCK = threading.Lock()


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _host(url: str) -> str:
    return urlparse(url).netloc.lower()


# A request's error text can carry its URL, query and all, and the outage record
# reaches run_manifest.json: an API key passed as a query parameter (FRED's
# api_key, ALFRED 2026-10-14) would be written into every report bundle.
_SECRET_PARAM = re.compile(r"((?:api_?key|apikey|token|key|secret|password)=)[^&\s'\"]+", re.I)


def _redacted(text: str) -> str:
    return _SECRET_PARAM.sub(r"\1REDACTED", text)


def _record(host: str, failed: bool, why: str = "") -> None:
    why = _redacted(why)
    with _LOCK:
        h = _HOSTS.setdefault(host, _Host())
        if not failed:
            h.failures_in_a_row = 0
            return
        h.failures_in_a_row += 1
        if h.failures_in_a_row >= FAILURE_LIMIT and h.down_until <= time.monotonic():
            h.down_until = time.monotonic() + COOL_OFF_SECONDS
            h.outages.append({"host": host, "since": _now_iso(), "failures_in_a_row": h.failures_in_a_row,
                              "last_failure": why[:200]})


def _send(method: str, url: str, **kwargs: Any) -> requests.Response:
    host = _host(url)
    with _LOCK:
        h = _HOSTS.get(host)
        if h is not None and h.down_until > time.monotonic():
            raise ProviderDown(f"{host} is treated as down after {h.failures_in_a_row} failed requests in a row; "
                               f"not asked again for {h.down_until - time.monotonic():.0f}s")
    try:
        res = (requests.post if method == "POST" else requests.get)(url, **kwargs)
    except requests.RequestException as exc:
        _record(host, failed=True, why=f"{type(exc).__name__}: {exc}")
        raise
    _record(host, failed=res.status_code >= 500 and res.status_code not in _THROTTLING, why=f"HTTP {res.status_code}")
    return res


def get(url: str, **kwargs: Any) -> requests.Response:
    """requests.get through the breaker. The caller still sets its timeout
    and headers; this only decides whether the request is sent."""
    return _send("GET", url, **kwargs)


def post(url: str, **kwargs: Any) -> requests.Response:
    """requests.post through the breaker (USAspending's search API is POST)."""
    return _send("POST", url, **kwargs)


def outages() -> List[Dict[str, Any]]:
    """Every outage this process opened a breaker for: host, when, and the
    last failure that tripped it."""
    with _LOCK:
        return [o for h in _HOSTS.values() for o in h.outages]


def reset() -> None:
    """Forget every host's state (a new run, or a test)."""
    with _LOCK:
        _HOSTS.clear()
