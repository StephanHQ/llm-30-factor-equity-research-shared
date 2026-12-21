"""The data layer's outage breaker (src/dal/http_breaker.py, 2026-10-06).

A provider that is down used to cost every request its full timeout and the
caller's retries; a cold run during the FRED refusal waited out all of them.
"""
import pytest
import requests

from src.dal import http_breaker


class _Resp:
    def __init__(self, status):
        self.status_code = status


@pytest.fixture(autouse=True)
def _fresh():
    http_breaker.reset()
    yield
    http_breaker.reset()


def _provider(monkeypatch, answers):
    sent = []

    def fake_get(url, **kw):
        sent.append(url)
        a = answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return _Resp(a)
    monkeypatch.setattr(http_breaker.requests, "get", fake_get)
    return sent


def test_a_host_that_keeps_failing_is_not_asked_again_until_its_cool_off(monkeypatch):
    fails = [requests.exceptions.ConnectTimeout("t")] * http_breaker.FAILURE_LIMIT
    sent = _provider(monkeypatch, list(fails))
    for _ in range(http_breaker.FAILURE_LIMIT):
        with pytest.raises(requests.exceptions.ConnectTimeout):
            http_breaker.get("https://fred.example/a", timeout=1)
    with pytest.raises(http_breaker.ProviderDown):
        http_breaker.get("https://fred.example/b", timeout=1)
    assert len(sent) == http_breaker.FAILURE_LIMIT, "the request after the trip was never sent"
    assert isinstance(http_breaker.ProviderDown("x"), requests.RequestException), "existing handlers catch it"
    (outage,) = http_breaker.outages()
    assert outage["host"] == "fred.example" and "ConnectTimeout" in outage["last_failure"]

    # After the cool-off one request goes through; an answer closes the breaker.
    clock = [http_breaker.time.monotonic() + http_breaker.COOL_OFF_SECONDS + 1]
    monkeypatch.setattr(http_breaker.time, "monotonic", lambda: clock[0])
    _provider(monkeypatch, [200])
    assert http_breaker.get("https://fred.example/c", timeout=1).status_code == 200


def test_an_answer_or_a_throttle_is_never_an_outage_and_a_server_error_is(monkeypatch):
    """A 404 is an answer; a 503 or 429 is SEC saying "slow down" to a burst,
    which the callers' back-off handles -- treating it as an outage made a busy
    run skip SEC for five minutes (2026-10-07)."""
    n = http_breaker.FAILURE_LIMIT
    _provider(monkeypatch, [404] * 10 + [503] * (2 * n) + [429] * (2 * n) + [502] * n)
    for _ in range(10 + 4 * n):
        assert http_breaker.get("https://sec.example/x").status_code in (404, 503, 429)
    assert http_breaker.outages() == []
    for _ in range(n):
        http_breaker.get("https://sec.example/x")
    with pytest.raises(http_breaker.ProviderDown):
        http_breaker.get("https://sec.example/x")


def test_one_success_resets_the_count_and_hosts_are_independent(monkeypatch):
    n = http_breaker.FAILURE_LIMIT
    _provider(monkeypatch, [500] * (n - 1) + [200] + [500] * (n - 1) + [200])
    for _ in range(2 * n):
        http_breaker.get("https://a.example/x")
    assert http_breaker.outages() == []
    _provider(monkeypatch, [500] * n + [200])
    for _ in range(n):
        http_breaker.get("https://b.example/x")
    assert http_breaker.get("https://c.example/x").status_code == 200, "another host is unaffected"
