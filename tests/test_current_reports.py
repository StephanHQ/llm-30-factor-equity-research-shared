"""Current reports: every Form 8-K and 6-K of the year up to the analysis date
(SOURCING_PLAN.md Phase 2, 2026-10-14).

What a company files between annual reports reached no step: Lockheed's CEO
change and its Aerojet agreement, Alphatec's change of auditor, Oatly's Q2
report five days before Homm's date. They are now read whole, by EDGAR's filing
date, and printed after the annual filing in the block every step and the
forensic auditor share as one cached system prompt.
"""
import json
from types import SimpleNamespace
from typing import Any, Dict

import pytest

from src.dal import sec_text_fetcher as stf
from src.dal.sec_text_fetcher import (FILING_TEXT_BEGIN, FILING_TEXT_END, CurrentReport, CurrentReportDocument,
                                      SECFilingSections, SECTextFetcher)

FOLDER = "https://www.sec.gov/Archives/edgar/data/123"


class _Response:
    def __init__(self, status_code: int = 200, text: str = "", payload: Any = None):
        self.status_code, self.text, self._payload = status_code, text, payload

    def json(self) -> Any:
        return self._payload


def _columns(rows):
    keys = ("form", "filingDate", "reportDate", "items", "accessionNumber", "primaryDocument")
    return {k: [r[i] for r in rows] for i, k in enumerate(keys)}


def _fetcher(monkeypatch, rows, indexes: Dict[str, list], texts: Dict[str, str]):
    monkeypatch.setenv("AI_STOCK_ANALYST_SEC_CONTACT", "filing-test@example.invalid")
    fetcher = SECTextFetcher()
    asked = []

    def get(url, **kw):
        asked.append(url)
        if url.endswith("/index.json"):
            acc = url.split("/")[-2]
            return _Response(payload={"directory": {"item": [{"name": n} for n in indexes[acc]]}})
        name = url.split("/")[-1]
        return _Response(text=texts[name]) if name in texts else _Response(404)

    monkeypatch.setattr(stf, "get_cik_for_ticker", lambda t: "123")
    monkeypatch.setattr(fetcher, "filing_columns", lambda ticker, as_of_date=None, forms=None: _columns(rows))
    monkeypatch.setattr(stf.http_breaker, "get", get)
    monkeypatch.setattr(stf._RATE_LIMITER, "wait", lambda: None)
    return fetcher, asked


ROWS = [
    # form, filed, report date, items, accession, primary document
    ("8-K/A", "2021-02-12", "2021-01-26", "2.02", "0000000001-21-000009", "after-a.htm"),   # amendment after the date
    ("8-K", "2021-02-12", "2021-02-12", "5.02", "0000000001-21-000008", "after.htm"),        # filed the day after
    ("8-K", "2021-02-11", "2021-02-11", "8.01", "0000000001-21-000007", "same-day.htm"),     # filed on the date
    ("S-8", "2021-01-29", "", "", "0000000001-21-000006", "q.htm"),                 # a form that is not read
    ("8-K", "2020-03-16", "2020-03-12", "5.02,9.01", "0000000001-20-000005", "ceo.htm"),
    ("6-K", "2020-11-01", "2020-11-01", "", "0000000001-20-000004", "d1d6k.htm"),
    ("8-K", "2020-02-11", "2020-02-11", "2.02", "0000000001-20-000003", "too-old.htm"),     # 366 days before
]
INDEXES = {
    "000000000120000005": ["0000000001-20-000005.txt", "0000000001-20-000005-index.htm", "ceo.htm", "ex991.htm",
                           "ex101.htm", "R1.htm", "logo.jpg"],
    "000000000120000004": ["d1d6k.htm", "d1dex1.htm", "d1dex992.htm", "R2.htm"],
    "000000000121000007": ["same-day.htm"],
}
TEXTS = {
    "ceo.htm": "8-K Item 5.02 Departure of Directors. The board elected a new chief executive officer today.",
    "ex991.htm": "EX-99.1 2 ex991.htm EX-99.1 Press release. The company names a new chief executive officer.",
    "ex101.htm": "EX-10.1 3 ex101.htm EX-10.1 Employment agreement. Terms of employment of the officer follow here.",
    "d1d6k.htm": "6-K 1 d1d6k.htm 6-K Report of Foreign Private Issuer for the month of November 2020.",
    "d1dex1.htm": "Press release. The company reports its third quarter results for the period ended September.",
    "d1dex992.htm": "EX-99.2 3 d1dex992.htm EX-99.2 Management's discussion and analysis for the quarter ended.",
    "same-day.htm": "8-K Item 8.01 Other Events. The company announced a share repurchase programme today.",
}


def test_only_reports_filed_in_the_year_up_to_the_date_are_read(monkeypatch):
    """The load-bearing test: nothing filed after the analysis date -- an
    amendment of an earlier event included -- nothing older than the year, and
    no form but the ones read."""
    fetcher, asked = _fetcher(monkeypatch, ROWS, INDEXES, TEXTS)
    reports, prov, note, start = fetcher.current_reports("XYZ", "2021-02-11")
    assert (prov, note, start) == (stf.PROVENANCE_SEC_CURRENT_REPORTS, None, "2020-02-12")
    assert [(r.form, r.filed) for r in reports] == [("8-K", "2020-03-16"), ("6-K", "2020-11-01"),
                                                    ("8-K", "2021-02-11")], "oldest first"
    assert not any("after" in url or "too-old" in url or "q.htm" in url for url in asked)


def test_an_8k_brings_its_exhibits_99_and_a_6k_every_exhibit(monkeypatch):
    fetcher, _ = _fetcher(monkeypatch, ROWS, INDEXES, TEXTS)
    ceo, six_k, _ = fetcher.current_reports("XYZ", "2021-02-11")[0]
    assert [(d.name, d.kind) for d in ceo.documents] == [("ceo.htm", "8-K"), ("ex991.htm", "EX-99.1")], \
        "not the employment agreement, the XBRL view, the bundle, the index or the image"
    assert ceo.items == ["5.02", "9.01"] and ceo.report_date == "2020-03-12"
    assert ceo.documents[1].url == f"{FOLDER}/000000000120000005/ex991.htm"
    assert ceo.documents[1].text == TEXTS["ex991.htm"], "whole"
    assert [(d.name, d.kind) for d in six_k.documents] == [
        ("d1d6k.htm", "6-K"), ("d1dex1.htm", "exhibit"), ("d1dex992.htm", "EX-99.2")]


def test_an_unreadable_document_or_index_is_said_to_be(monkeypatch):
    texts = {k: v for k, v in TEXTS.items() if k != "ex991.htm"}
    indexes = {k: v for k, v in INDEXES.items() if k != "000000000120000004"}
    fetcher, _ = _fetcher(monkeypatch, ROWS, indexes, texts)
    real_get = stf.http_breaker.get

    def get(url, **kw):
        if url.endswith("000000000120000004/index.json"):
            return _Response(503)
        return real_get(url, **kw)

    monkeypatch.setattr(stf.http_breaker, "get", get)
    ceo, six_k, _ = fetcher.current_reports("XYZ", "2021-02-11")[0]
    assert ceo.documents[1].read is False and ceo.documents[1].text == ""
    assert six_k.exhibits_listed is False and [d.name for d in six_k.documents] == ["d1d6k.htm"]
    sections = SECFilingSections(ticker="XYZ", current_reports=[ceo, six_k], current_reports_from="2020-02-12")
    text = sections.current_reports_text("2021-02-11")
    assert "[8-K filed 2020-03-16, document 2 of 2: exhibit] UNAVAILABLE (it could not be read)" in text
    assert "[Its index could not be read: its exhibits are UNAVAILABLE, its own text follows.]" in text


def test_a_company_sec_does_not_cover_reads_unavailable(monkeypatch):
    monkeypatch.setattr(stf, "get_cik_for_ticker", lambda t: None)
    reports, prov, note, _ = SECTextFetcher().current_reports("SAX.DE", "2019-05-28")
    assert (reports, prov) == ([], "UNAVAILABLE") and note == "not an SEC registrant, so it files no Form 8-K or 6-K"


QUARTERS = [
    # form, filed, report date, items, accession, primary document
    ("10-Q", "2021-08-03", "2021-06-30", "", "0000000001-21-000020", "q2.htm"),
    ("10-Q", "2021-05-06", "2021-03-31", "", "0000000001-21-000019", "q1.htm"),
    ("DEF 14A", "2021-04-29", "", "", "0000000001-21-000018", "proxy21.htm"),
    ("10-K", "2021-03-05", "2020-12-31", "", "0000000001-21-000017", "k.htm"),
    ("10-Q", "2020-11-05", "2020-09-30", "", "0000000001-20-000016", "q3.htm"),     # a period the 10-K covers
    ("DEF 14A", "2020-11-02", "", "", "0000000001-20-000015", "proxy20.htm"),       # not the latest
]


def test_the_10qs_since_the_annual_report_and_the_latest_proxy_are_read(monkeypatch):
    """Alphatec at 2021-10-20 had filed two 10-Qs since its 10-K of 2021-03-05;
    its 10-Q for the third quarter of 2020 is covered by that 10-K."""
    texts = {n: f"{n} text." for n in ("q1.htm", "q2.htm", "q3.htm", "proxy20.htm", "proxy21.htm")}
    fetcher, asked = _fetcher(monkeypatch, QUARTERS, {}, texts)
    reports, _, _, _ = fetcher.current_reports("XYZ", "2021-10-20", annual_period_end="2020-12-31",
                                               annual_filed="2021-03-05")
    assert [(r.form, r.filed) for r in reports] == [("DEF 14A", "2021-04-29"), ("10-Q", "2021-05-06"),
                                                    ("10-Q", "2021-08-03")]
    assert [d.kind for r in reports for d in r.documents] == ["DEF 14A", "10-Q", "10-Q"], "their own text only"
    assert not any(url.endswith("index.json") for url in asked), "no exhibits are listed for them"
    assert reports[2].summary_line("2021-10-20") == ("10-Q filed 2021-08-03 (period ended 2021-06-30, 78 days "
                                                     "before the analysis date): 1 document(s): 10-Q")
    assert reports[0].summary_line("2021-10-20") == ("DEF 14A filed 2021-04-29 (174 days before the analysis date): "
                                                     "1 document(s): DEF 14A")
    assert [r.source_type() for r in reports] == ["REGULATORY_FILING", "SEC_10Q", "SEC_10Q"]
    # No period for the annual report (a prospectus): a 10-Q filed after it is read.
    reports, _, _, _ = fetcher.current_reports("XYZ", "2021-10-20", annual_filed="2021-03-05")
    assert [r.filed for r in reports if r.form == "10-Q"] == ["2021-05-06", "2021-08-03"]


def _report(form, filed, kind, text, items=(), report_date=None, acc="0000000001-20-000001"):
    return CurrentReport(form=form, filed=filed, report_date=report_date, items=list(items), accession=acc,
                         index_url=f"{FOLDER}/{acc}-index.htm",
                         documents=[CurrentReportDocument(name=f"{kind}.htm", kind=kind, url=f"{FOLDER}/{kind}.htm",
                                                          text=text)])


MDA = " ".join(f"Sentence number {i} of the annual discussion of uranium markets and contract prices." for i in range(30))


def test_a_copy_of_text_already_printed_is_named_and_nothing_in_it_is_lost():
    """Cameco's February 2019 6-K carried its annual MD&A, 99.9 % of whose
    sentences its 40-F prints: printed twice, its prompt would run past the
    model's window for nothing."""
    new = "A sentence the annual report does not have, about the fourth quarter dividend."
    copy = _report("6-K", "2019-02-11", "EX-99.2", MDA + " " + new)
    fresh = _report("6-K", "2019-07-25", "EX-99.1", "Second quarter results were announced by the company today.",
                    acc="0000000001-19-000002")
    sec = SECFilingSections(ticker="CCJ", form_type="40-F", filed_date="2019-03-29", full_text=MDA,
                            current_reports=[copy, fresh], current_reports_from="2018-12-01")
    text = sec.current_reports_text("2019-12-01")
    assert "A copy: 30 of its 31 sentences are in the 40-F filed 2019-03-29 printed above. " \
           "Its sentences not printed above:\n" + new in text
    assert text.count("Sentence number 7 of the annual discussion") == 0, "not printed again"
    assert "[6-K filed 2019-07-25, document 1 of 1: EX-99.1]\nSecond quarter results" in text, "whole"
    assert sec.document_text("2019-12-01") == MDA + "\n\n" + text


def test_a_report_after_the_date_is_refused_when_printed():
    late = _report("8-K", "2021-02-12", "8-K", "Text.", items=["5.02"])
    with pytest.raises(ValueError, match="after the analysis date"):
        late.summary_line("2021-02-11")
    line = _report("8-K", "2020-03-16", "8-K", "Text.", items=["5.02", "9.01"], report_date="2020-03-12") \
        .summary_line("2021-02-11")
    assert line == ("8-K filed 2020-03-16 (event 2020-03-12, 332 days before the analysis date): Item 5.02 Departure "
                    "of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers; "
                    "Compensatory Arrangements of Certain Officers; Item 9.01 Financial Statements and Exhibits")


def _dossier(sec):
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
    return CompanyContextDossier(ticker="XYZ", company_name="XYZ Corp", sector=None, industry=None,
                                 analysis_date="2021-02-11", market=TickerMarketData(ticker="XYZ"),
                                 macro=MacroEconomicData(), financials=FinancialStatementData(ticker="XYZ"),
                                 sec_filing_sections=sec)


def test_the_steps_and_the_auditor_read_the_reports_in_one_cached_block():
    from src.router.forensic_auditor import ForensicAuditorAgent  # noqa: F401  (the auditor's markers)
    from src.router.llm_router import SHARED_SYSTEM_PREAMBLE, _relocate_filing

    release = _report("8-K", "2021-01-26", "EX-99.1", "Lockheed-like quarterly results and the 2021 outlook.",
                      items=["2.02", "9.01"], report_date="2021-01-26")
    sec = SECFilingSections(ticker="XYZ", form_type="10-K", filed_date="2021-01-28", full_text="ITEM 1. Business.",
                            current_reports=[release], current_reports_provenance=stf.PROVENANCE_SEC_CURRENT_REPORTS,
                            current_reports_from="2020-02-12")
    dossier_text = _dossier(sec).format_dossier_text()
    _, system = _relocate_filing(dossier_text, "sys")
    auditor_payload = f"RAW SEC 10-K FILING TEXT PAYLOAD:{FILING_TEXT_BEGIN}{sec.document_text('2021-02-11')}{FILING_TEXT_END}"
    assert system == SHARED_SYSTEM_PREAMBLE + FILING_TEXT_BEGIN + sec.document_text("2021-02-11") + FILING_TEXT_END
    assert _relocate_filing(auditor_payload, "b")[1] == system, "the pipeline sends the auditor document_text"
    assert ("[The year's other filings (Form 8-K, 6-K, 10-Q, proxy statement) from 2020-02-12 to the analysis "
            "date: 1, oldest first -- each one's whole text is with the filing's]\n- 8-K filed 2021-01-26 (event "
            "2021-01-26, 16 days before the analysis date): Item 2.02 Results of Operations and Financial Condition; "
            "Item 9.01") in dossier_text
    doc = sec.quotable_documents()[-1]
    assert (doc.section, doc.document, doc.source_type, doc.source_url) == (
        "EX-99.1", "8-K filed 2021-01-26", "SEC_8K", f"{FOLDER}/EX-99.1.htm")


def test_a_quiet_year_and_a_company_outside_sec_say_so():
    quiet = SECFilingSections(ticker="XYZ", full_text="x", current_reports_provenance=stf.PROVENANCE_SEC_CURRENT_REPORTS,
                              current_reports_from="2020-02-12")
    assert "[The year's other filings (Form 8-K, 6-K, 10-Q, proxy statement)]: none filed from 2020-02-12 to the " \
           "analysis date" \
        in _dossier(quiet).format_dossier_text()
    outside = SECFilingSections(ticker="SAX.DE", full_text="x", current_reports_note="not an SEC registrant, so it "
                                "files no Form 8-K or 6-K")
    assert "[The year's other filings (Form 8-K, 6-K, 10-Q, proxy statement)]: UNAVAILABLE -- not an SEC " \
           "registrant" \
        in _dossier(outside).format_dossier_text()


def test_the_manifest_lists_every_document_read():
    release = _report("8-K", "2021-01-26", "EX-99.1", "Results.", items=["2.02"])
    release.documents.append(CurrentReportDocument(name="x.htm", kind="exhibit", url="u", text="", read=False))
    sec = SECFilingSections(ticker="XYZ", form_type="10-K", filed_date="2021-01-28", accession="a",
                            source_url="https://x/10k.htm", full_text="ITEM 1.", current_reports=[release])
    docs = sec.read_documents()
    assert [(d["form"], d["document"], d["chars"]) for d in docs] == [("10-K", None, 7), ("8-K", "EX-99.1", 8)]
    assert len(docs[1]["sha256"]) == 64
    json.dumps(docs)


def test_the_dossier_attaches_the_reports_and_survives_a_failed_fetch(monkeypatch):
    from src.dal import foreign_filing_fetcher
    from src.dal.dossier import CompanyContextDossier
    from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData

    monkeypatch.setattr(foreign_filing_fetcher, "fetch_structured_filing_sections", lambda *a, **k: None)
    release = _report("8-K", "2021-01-26", "EX-99.1", "Results.", items=["2.02"])

    class _Fetcher:
        fail = False

        def fetch_structured_filing_sections(self, ticker, as_of_date=None):
            return SECFilingSections(ticker=ticker, item_1_business="B" * 3000, full_text="ITEM 1.")

        def current_reports(self, ticker, as_of_date, **kw):
            if self.fail:
                raise ConnectionError("simulated")
            return [release], stf.PROVENANCE_SEC_CURRENT_REPORTS, None, "2020-02-12"

    args = dict(market=TickerMarketData(ticker="XYZ"), financials=FinancialStatementData(ticker="XYZ"),
                macro=MacroEconomicData(), analysis_date="2021-02-11")
    fetcher = _Fetcher()
    d = CompanyContextDossier.build_from_dal(**args, sec_text_fetcher=fetcher)  # type: ignore[arg-type]
    assert d.sec_filing_sections is not None and d.sec_filing_sections.current_reports == [release]
    fetcher.fail = True
    d = CompanyContextDossier.build_from_dal(**args, sec_text_fetcher=fetcher)  # type: ignore[arg-type]
    assert d.sec_filing_sections is not None and d.sec_filing_sections.current_reports == []
    assert "UNAVAILABLE -- the fetch failed: ConnectionError('simulated')" in d.format_dossier_text()


# ---------------------------------------------------------------------------
# Live: the four cases SEC covers, at Homm's dates
# ---------------------------------------------------------------------------
@pytest.mark.live
def test_lockheeds_year_holds_its_ceo_change_and_the_aerojet_agreement():
    reports, prov, _, start = SECTextFetcher().current_reports("LMT", "2021-02-11", annual_period_end="2020-12-31",
                                                                annual_filed="2021-01-28")
    assert prov == stf.PROVENANCE_SEC_CURRENT_REPORTS and start == "2020-02-12"
    assert all(start <= r.filed <= "2021-02-11" for r in reports)
    # Measured 2026-10-14: twelve 8-Ks and the proxy statement of 2020-03-11; its three 2020
    # 10-Qs are for periods its 10-K of 2021-01-28 covers.
    assert [r.form for r in reports].count("8-K") == 12 and not any(r.form.startswith("10-Q") for r in reports)
    proxy = [r for r in reports if r.form == "DEF 14A"]
    assert [r.filed for r in proxy] == ["2020-03-11"] and len(proxy[0].documents[0].text) > 300_000
    by_day = {r.filed: r for r in reports}
    assert "5.02" in by_day["2020-03-16"].items and "1.01" in by_day["2020-12-21"].items
    release = by_day["2021-01-26"]
    assert release.items == ["2.02", "9.01"] and release.documents[1].kind == "EX-99.1"
    assert "outlook" in release.documents[1].text.lower()


@pytest.mark.live
def test_alphatecs_year_holds_its_change_of_auditor():
    reports, _, _, _ = SECTextFetcher().current_reports("ATEC", "2021-10-20")
    assert any("4.01" in r.items and r.filed == "2021-04-29" for r in reports)


@pytest.mark.live
def test_oatlys_q2_report_five_days_before_the_date_is_read():
    reports, _, _, _ = SECTextFetcher().current_reports("OTLY", "2021-08-21")
    q2 = [d for r in reports if r.filed == "2021-08-16" for d in r.documents]
    assert sum(len(d.text) for d in q2) > 100_000, "the interim report, whole"


@pytest.mark.live
def test_camecos_annual_md_and_a_on_a_6k_is_not_printed_twice():
    fetcher = SECTextFetcher()
    sec = fetcher.fetch_structured_filing_sections("CCJ", as_of_date="2019-12-01")
    sec.current_reports, _, _, sec.current_reports_from = fetcher.current_reports("CCJ", "2019-12-01")
    text = sec.current_reports_text("2019-12-01")
    # Its February 2019 6-K carried the annual MD&A (EX-2) and statements (EX-3) the 40-F prints.
    assert "[6-K filed 2019-02-11, document 3 of 4: EX-2] A copy: 832 of its 833 sentences are in the 40-F filed " \
           "2019-03-29 printed above." in text
    assert "[6-K filed 2019-02-11, document 4 of 4: EX-3] A copy:" in text
    assert "[6-K filed 2019-04-05, document 4 of 6: EX-99.3]\n" in text, "the proxy circular, new, whole"
    # Measured 2026-10-14: the 40-F 847,393 characters, the reports 1,261,668 printed.
    assert len(sec.document_text("2019-12-01")) < 2_400_000, "about 600k tokens, inside the 1M window"


def test_a_block_near_the_models_window_is_warned_of_not_cut(monkeypatch, caplog):
    from src.dal import dossier as dossier_module
    from src.dal import foreign_filing_fetcher
    from src.dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData

    monkeypatch.setattr(foreign_filing_fetcher, "fetch_structured_filing_sections", lambda *a, **k: None)
    monkeypatch.setattr(dossier_module, "MODEL_CONTEXT_TOKENS", 100)
    filing = "x" * 1000

    class _Fetcher:
        def fetch_structured_filing_sections(self, ticker, as_of_date=None):
            return SECFilingSections(ticker=ticker, item_1_business="B" * 3000, full_text=filing)

        def current_reports(self, ticker, as_of_date, **kw):
            return [], stf.PROVENANCE_SEC_CURRENT_REPORTS, None, "2020-02-12"

    with caplog.at_level("WARNING"):
        d = dossier_module.CompanyContextDossier.build_from_dal(
            market=TickerMarketData(ticker="XYZ"), financials=FinancialStatementData(ticker="XYZ"),
            macro=MacroEconomicData(), analysis_date="2021-02-11", sec_text_fetcher=_Fetcher())  # type: ignore[arg-type]
    assert "near or past the model's 100-token window" in caplog.text
    assert filing in d.format_dossier_text(), "warned, not cut"


@pytest.mark.live
def test_alphatecs_two_10qs_since_its_10k_and_its_proxy_are_read():
    reports, _, _, _ = SECTextFetcher().current_reports("ATEC", "2021-10-20", annual_period_end="2020-12-31",
                                                        annual_filed="2021-03-05")
    assert [r.filed for r in reports if r.form == "10-Q"] == ["2021-05-06", "2021-08-03"]
    assert [r.filed for r in reports if r.form == "DEF 14A"] == ["2021-04-29"]
    assert all(len(r.documents[0].text) > 100_000 for r in reports if r.form in ("10-Q", "DEF 14A"))



def test_a_slow_or_busy_sec_read_is_asked_once_more_and_a_refusal_is_not(monkeypatch):
    """One 8-K's index timed out on two runs in a row and read in half a second
    later (2026-10-17); an unread index changes the filing text every step reads."""
    import requests
    from src.dal import sec_text_fetcher as stf

    monkeypatch.setattr(stf._RATE_LIMITER, "wait", lambda: None)
    answers = []

    def fake_get(url, headers=None, timeout=None):
        answers.append(timeout)
        nxt = script.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        return SimpleNamespace(status_code=nxt, text="ok")

    monkeypatch.setattr(stf.http_breaker, "get", fake_get)
    script = [requests.exceptions.ReadTimeout("slow"), 200]
    assert stf._get_with_one_retry("u", {}, (15, 45), "x").status_code == 200 and answers == [15, 45]
    answers.clear()
    script = [503, 200]
    assert stf._get_with_one_retry("u", {}, (15, 45), "x").status_code == 200
    answers.clear()
    script = [404]
    assert stf._get_with_one_retry("u", {}, (15, 45), "x") is None and answers == [15], "a refusal is final"
    script = [requests.exceptions.ReadTimeout("slow"), requests.exceptions.ConnectionError("down")]
    assert stf._get_with_one_retry("u", {}, (15, 45), "x") is None
