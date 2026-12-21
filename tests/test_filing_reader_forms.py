"""Filings the reader could not read until 2026-10-15, found when a step's own
tools asked for competitors' reports: a combined or described Item 1 heading,
a heading with its last letter split off, a later amendment displacing the
annual report, a fiscal-year-change report (10-KT), and a company whose ticker
has gone since."""
from collections import OrderedDict

import pytest

from src.dal import sec_text_fetcher as stf
from src.dal.sec_edgar import get_cik_for_ticker
from src.dal.sec_text_fetcher import SECTextFetcher

BODY = "We mine uranium in Wyoming and process it at our mill. " * 60


def test_a_combined_or_described_business_heading_and_a_split_letter_are_read():
    f = SECTextFetcher()
    text = ("Table of contents Items 1 and 2. Business and Properties 9 Item 1A. Risk Factors 30 "
            "Item 1B. Unresolved Staff Comments 39 "
            f"Items 1 and 2. BUSINESS AND PROPERTIE S {BODY} Item 1A. RISK FACTOR S An investment is risky. "
            f"{BODY} Item 1B. UNRESOLVED STAFF COMMENT S None")
    parsed = f._parse_sec_items(text, "TEST", caps={})
    assert parsed.item_1_business.startswith("Items 1 and 2. BUSINESS") and len(parsed.item_1_business) > 2000
    assert parsed.item_1a_risk_factors.startswith("Item 1A. RISK FACTOR S")
    described = f"ITEM 1. DESCRIPTION OF BUSINESS {BODY} ITEM 1A. RISK FACTORS Risky. {BODY} ITEM 1B. None"
    assert f._parse_sec_items(described, "TEST", caps={}).item_1_business.startswith("ITEM 1. DESCRIPTION OF BUSINESS")


def test_a_cik_stands_for_itself():
    assert get_cik_for_ticker("40888") == "0000040888"
    assert get_cik_for_ticker("0000040888") == "0000040888"


class _Response:
    status_code = 200

    def __init__(self, text):
        self.text = text


def _reader(monkeypatch, rows):
    """A reader whose filings are `rows` -- (form, filed, document), newest first."""
    monkeypatch.setattr(stf, "_FILING_MEMO", OrderedDict())
    monkeypatch.setattr(stf, "get_cik_for_ticker", lambda t: "0000000001")
    _serving(monkeypatch, lambda url, attempt: _Response(f"<p>{url}</p>"))
    f = SECTextFetcher()
    columns = {"form": [r[0] for r in rows], "filingDate": [r[1] for r in rows],
               "accessionNumber": [f"000000000{i}-19-00000{i}" for i in range(len(rows))],
               "primaryDocument": [r[2] for r in rows], "reportDate": ["2018-12-31"] * len(rows)}
    monkeypatch.setattr(f, "filing_columns", lambda ticker, as_of_date=None, forms=None: columns)
    return f


def test_the_annual_report_comes_before_a_later_amendment(monkeypatch):
    f = _reader(monkeypatch, [("10-K/A", "2019-03-14", "amendment.htm"), ("10-K", "2019-03-12", "report.htm")])
    filing = f.latest_filing("XYZ", "2019-12-01")
    assert filing is not None and filing["form"] == "10-K" and "report.htm" in filing["text"]


def test_an_amendment_is_read_when_no_report_was_filed(monkeypatch):
    f = _reader(monkeypatch, [("10-K/A", "2019-03-14", "amendment.htm")])
    filing = f.latest_filing("XYZ", "2019-12-01")
    assert filing is not None and filing["form"] == "10-K/A"


def test_a_transition_report_is_an_annual_report(monkeypatch):
    f = _reader(monkeypatch, [("10-KT", "2020-03-03", "transition.htm"), ("10-K", "2019-08-22", "old.htm")])
    filing = f.latest_filing("XYZ", "2021-02-11")
    assert filing is not None and filing["form"] == "10-KT"


@pytest.mark.live
def test_the_reports_that_read_as_missing_are_read():
    """Energy Fuels (a 10-K/A of 2019-03-14 had displaced its report; "Description
    of Business"), Ur-Energy ("Items 1 and 2", "RISK FACTOR S"), Aerojet
    Rocketdyne by CIK (its ticker gone), L3Harris (a 10-KT)."""
    f = SECTextFetcher()
    for who, day, form in [("UUUU", "2019-12-01", "10-K"), ("URG", "2019-12-01", "10-K"),
                           ("0000040888", "2021-02-11", "10-K"), ("LHX", "2021-02-11", "10-KT")]:
        sections = f.fetch_structured_filing_sections(who, as_of_date=day)
        assert sections.form_type == form, who
        assert len(sections.item_1_business) > 2000 and sections.item_1a_risk_factors, who
        assert (sections.filed_date or "9999") <= day, who


# ---------------------------------------------------------------------------
# AN UNREAD REPORT IS UNAVAILABLE, NOT REPLACED (2026-10-25). A timeout on
# Cameco's FY2018 40-F made a run read its FY2017 one, filed 613 days before
# the date, and the run called itself COMPLETE. The newest report on or before
# the date is read, asked once more when the server is slow or busy, and
# otherwise its text is UNAVAILABLE -- never an older report's.
# ---------------------------------------------------------------------------

import requests  # noqa: E402


class _Status:
    def __init__(self, status_code, text="", payload=None):
        self.status_code, self.text, self._payload = status_code, text, payload

    def json(self):
        return self._payload


def _serving(monkeypatch, answer):
    """http_breaker.get answering by `answer(url, attempt)`, counting attempts per url."""
    monkeypatch.setenv("AI_STOCK_ANALYST_SEC_CONTACT", "filing-test@example.invalid")
    attempts = {}

    def get(url, headers=None, timeout=None):
        attempts[url] = attempts.get(url, 0) + 1
        return answer(url, attempts[url])
    monkeypatch.setattr(stf.http_breaker, "get", get)
    return attempts


def test_an_unread_latest_report_is_not_replaced_by_an_older_one(monkeypatch):
    f = _reader(monkeypatch, [("10-K", "2019-03-12", "new.htm"), ("10-K", "2018-03-10", "old.htm")])

    def answer(url, attempt):
        if url.endswith("new.htm"):
            raise requests.exceptions.ReadTimeout("read timed out")
        return _Status(200, f"<p>{url}</p>")
    attempts = _serving(monkeypatch, answer)
    assert f.latest_filing("XYZ", "2019-12-01") is None
    assert [n for u, n in attempts.items() if u.endswith("new.htm")] == [2]      # asked once more
    assert not any(u.endswith("old.htm") for u in attempts)                      # never the older one
    assert not stf._FILING_MEMO                                                  # and nothing kept


def test_a_busy_server_is_asked_once_more(monkeypatch):
    f = _reader(monkeypatch, [("10-K", "2019-03-12", "new.htm"), ("10-K", "2018-03-10", "old.htm")])
    _serving(monkeypatch, lambda url, attempt: _Status(503) if attempt == 1 else _Status(200, f"<p>{url}</p>"))
    filing = f.latest_filing("XYZ", "2019-12-01")
    assert filing is not None and "new.htm" in filing["text"]


def test_an_unread_report_does_not_fall_to_an_amendment_or_prospectus(monkeypatch):
    f = _reader(monkeypatch, [("10-K/A", "2019-04-01", "amend.htm"), ("10-K", "2019-03-12", "new.htm"),
                              ("424B4", "2018-01-10", "prospectus.htm")])

    def answer(url, attempt):
        if url.endswith("new.htm"):
            return _Status(404)
        return _Status(200, f"<p>{url}</p>")
    _serving(monkeypatch, answer)
    assert f.latest_filing("XYZ", "2019-12-01") is None


def test_a_40f_whose_exhibits_cannot_be_read_is_unread(monkeypatch):
    f = _reader(monkeypatch, [("40-F", "2019-03-29", "wrapper.htm"), ("40-F", "2018-03-28", "old.htm")])

    def answer(url, attempt):
        if url.endswith("index.json"):
            raise requests.exceptions.ConnectionError("503 storm")
        return _Status(200, "<p>Form 40-F cover page, contents incorporated by reference.</p>")
    attempts = _serving(monkeypatch, answer)
    assert f.latest_filing("XYZ", "2019-12-01") is None
    assert not any(u.endswith("old.htm") for u in attempts)


def test_a_40f_that_lists_no_exhibits_reads_its_own_text(monkeypatch):
    f = _reader(monkeypatch, [("40-F", "2019-03-29", "wrapper.htm")])

    def answer(url, attempt):
        if url.endswith("index.json"):
            return _Status(200, payload={"directory": {"item": [{"name": "wrapper.htm", "size": "900"}]}})
        return _Status(200, "<p>Form 40-F, the whole report in its own document.</p>")
    _serving(monkeypatch, answer)
    filing = f.latest_filing("XYZ", "2019-12-01")
    assert filing is not None and "whole report in its own document" in filing["text"]


def test_an_unread_exhibit_makes_the_exhibits_unread(monkeypatch):
    f = SECTextFetcher()
    listing = {"directory": {"item": [{"name": "ex991.htm", "size": "900000"}, {"name": "ex992.htm", "size": "800000"}]}}

    def answer(url, attempt):
        if url.endswith("index.json"):
            return _Status(200, payload=listing)
        if url.endswith("ex992.htm"):
            raise requests.exceptions.ReadTimeout("read timed out")
        return _Status(200, "<p>Annual information form.</p>")
    _serving(monkeypatch, answer)
    assert f._fetch_filing_exhibits(1, "000000000119000001") is None          # not the AIF without the MD&A
    _serving(monkeypatch, lambda url, attempt: _Status(200, payload={"directory": {"item": []}}))
    assert f._fetch_filing_exhibits(1, "000000000119000001") == ""            # none listed: none


def test_an_unread_earnings_release_says_so(monkeypatch):
    f = SECTextFetcher()
    monkeypatch.setattr(stf, "get_cik_for_ticker", lambda t: "0000000001")
    monkeypatch.setattr(f, "filing_columns", lambda ticker, as_of_date=None, forms=None: {
        "form": ["8-K"], "items": ["2.02,9.01"], "filingDate": ["2019-11-01"],
        "accessionNumber": ["0000000001-19-000001"]})
    monkeypatch.setattr(f, "_fetch_filing_exhibits", lambda cik, acc: None)
    release = f.latest_earnings_release_outlook("XYZ", "2019-12-01")
    assert release is not None and release["unread"] is True and release["excerpt"] is None
