"""Annual reports for companies SEC does not cover.

The load-bearing test here is the date one. Every other property of this fetcher
is a convenience; publishing-date gating is what stops it handing a 2020
analysis a report written in 2021, which is the look-ahead bug this repository
has already shipped once.
"""

import pathlib
import re

import pytest

from src.dal import foreign_filing_fetcher as fff


def _search_or_skip(*args, **kwargs):
    """Search candidates, or skip.

    These tests exercise a live search engine, which rate-limits and rotates
    results: the same query returned six candidates on one call and zero on the
    next, inside a single test run. An empty result cannot be distinguished from
    a code defect, so it is reported as a skip rather than passed off as either
    a pass or a failure. The tests that matter for correctness -- date gating,
    issuer gating, pinning -- do not depend on this.
    """
    candidates = fff.search_for_filings(*args, **kwargs)
    if not candidates:
        pytest.skip("the search engine returned nothing on this call (rate limit or rotation)")
    return candidates


@pytest.mark.live
def test_a_report_published_after_the_analysis_date_is_excluded():
    """THE load-bearing test. MGI's FY2020 year-end report was published in
    February 2021. An analysis dated June 2020 must not see it."""
    later = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2021-09-17")
    earlier = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2020-06-01")

    assert later is not None, "the FY2020 report exists by 2021-09-17"
    assert earlier is None, "and did not exist yet in June 2020"


@pytest.mark.live
def test_stroeer_is_served_from_the_public_esef_register():
    """filings.xbrl.org is the closest thing the EU has to EDGAR: free, public,
    machine-readable, and German issuers ARE in it. Its API's country filter
    returns nothing for DE, which is what sent an earlier pass down the scraping
    route, but the issuer is there and the country is in the storage path."""
    sections = fff.fetch_structured_filing_sections("SAX.DE", as_of_date="2021-12-31")
    assert sections is not None, "Stroeer's FY2020 ESEF report is public"
    assert len(sections.item_1_business or "") > 5000
    assert len(sections.item_1a_risk_factors or "") > 5000
    assert fff.PROVENANCE_ESEF in sections.item_1_business


@pytest.mark.live
def test_esef_alone_cannot_serve_a_date_before_the_mandate():
    """ESEF became mandatory only for financial years beginning on or after
    2020-01-01, so the register holds no FY2018 report for anyone. With no
    search fallback (no company_name), and every pinned document published
    after this date, the answer is None rather than a report from the wrong
    year."""
    early = "2018-06-01"
    assert all(pin["published"] > early for key, pin in fff._read_pins().items()
               if key.startswith("SAX.DE@"))
    assert fff.fetch_structured_filing_sections("SAX.DE", as_of_date=early) is None
    assert fff.has_foreign_source("SAX.DE") is True


@pytest.mark.live
def test_search_finds_the_pre_esef_report_the_register_cannot_hold():
    """Stroeer's FY2018 Geschaeftsbericht sits on its own IR CDN, invisible to
    the SvelteKit index in front of it and absent from the register. Search
    LOCATES it; the document itself is then fetched and read."""
    sections = fff.fetch_structured_filing_sections(
        "SAX.DE", as_of_date="2019-05-28", company_name="Ströer SE & Co. KGaA")
    assert sections is not None
    assert len(sections.item_1_business or "") > 5000
    assert len(sections.item_1a_risk_factors or "") > 5000
    assert fff.PROVENANCE_SEARCH in sections.item_1_business
    assert "Geschäftsbericht 2018" in sections.item_1_business


@pytest.mark.slow
def test_search_dates_documents_from_their_own_metadata_and_excludes_late_ones():
    """A search result carries no reliable date, so it comes from the PDF. The
    FY2019 report exists and was published 2020-03 -- it must not reach a 2019
    analysis."""
    candidates = _search_or_skip("Ströer SE & Co. KGaA", "SAX.DE", "2019-05-28")
    for c in candidates:
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["published"]), "every candidate must be dated"
    usable = [c for c in candidates if c["published"] <= "2019-05-28"]
    assert any(c["is_annual"] and "2018" in c["title"] for c in usable)
    assert not any("2019" in c["title"] and c["published"] <= "2019-05-28" for c in candidates), \
        "the FY2019 report was published in 2020 and must be excluded"


@pytest.mark.live
def test_the_register_outranks_search_when_it_can_serve_the_date():
    """Search is a fallback, not a peer: the register's dates come from filing
    infrastructure rather than a document's own metadata."""
    sections = fff.fetch_structured_filing_sections(
        "SAX.DE", as_of_date="2022-06-01", company_name="Ströer SE & Co. KGaA")
    assert sections is not None
    assert fff.PROVENANCE_ESEF in sections.item_1_business
    assert fff.PROVENANCE_SEARCH not in sections.item_1_business


@pytest.mark.live
def test_sections_are_labelled_and_never_claim_to_be_sec_items():
    sections = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2021-09-17")
    business = sections.item_1_business
    assert "NOT an SEC Item 1" in business
    assert fff.PROVENANCE_IR_ARCHIVE in business
    assert "published 2021-04-28" in business, "the publication date must be visible"
    assert len(business) > 5000


def test_the_crawl_tells_interim_reports_from_annual_ones_and_dates_each_from_itself(monkeypatch, tmp_path):
    """"Financial statements" also names half-year reports, so the filename
    alone would mark them annual. And a document's date comes from the
    document: every PDF on MGI's IR archive sits under /uploads/2026/03/, a
    site migration, so a date read from the path would be two to five years
    late -- or, for an earlier upload month, early. A PDF whose own metadata
    carries no date is never yielded. Offline: a fixed IR page on the issuer's
    domain, and fixed PDF dates."""
    names = ("mgi-consolidated-financial-statements-31-12-2019.pdf",
             "blockescence-plc-interim-consolidated-financial-statements-30062018.pdf",
             "interim-report-q2-2023.pdf")

    class _Page:
        status_code = 200
        url = "https://investors.issuer.test/"
        text = "".join(f'<a href="https://investors.issuer.test/wp-content/uploads/2026/03/{n}">'
                       for n in names) + '<a href="https://other.test/annual-report.pdf">' + " " * 5000

    monkeypatch.setattr(fff.requests, "get", lambda *a, **kw: _Page())
    monkeypatch.setattr(fff, "_fetch_pdf", lambda url: tmp_path / url.rsplit("/", 1)[-1])
    monkeypatch.setattr(fff, "_pdf_title", lambda p: None)
    monkeypatch.setattr(fff, "verify_document", lambda p, name, expect_annual=True, legal_names=(): (True, "ok", None))
    monkeypatch.setattr(fff, "_pdf_dates", lambda p: "2021-01-01")
    sites = fff.IssuerSites(("issuer.test",), ("https://investors.issuer.test/",))

    docs = {d["title"]: d for d in fff.discover_from_issuer_site(sites)}
    assert set(docs) == set(names), "a PDF on another company's domain is not the issuer's"
    assert docs[names[0]]["is_annual"] is True
    assert docs[names[1]]["is_annual"] is False, "30062018 half-year statements are interim"
    assert docs[names[2]]["is_annual"] is False
    assert all(d["published"] == "2021-01-01" for d in docs.values())

    monkeypatch.setattr(fff, "_pdf_dates", lambda p: None)
    assert fff.discover_from_issuer_site(sites) == [], "an undated PDF is never yielded"


@pytest.mark.live
def test_the_dossier_falls_back_only_when_sec_has_nothing_substantial():
    """LMT has a real 10-K and must keep it; M8G has no CIK and must get its own
    annual report instead."""
    from src.dal.dossier import CompanyContextDossier
    from src.dal.data_fetcher import DataFetcher

    fetcher = DataFetcher()

    def _item1(ticker, date):
        market = fetcher.fetch_market_data(ticker, as_of_date=date)
        fin = fetcher.fetch_financial_statements(ticker, as_of_date=date)
        macro = fetcher.fetch_macro_data(as_of_date=date, country=market.listing_country)
        dossier = CompanyContextDossier.build_from_dal(market, fin, macro, analysis_date=date)
        return (dossier.sec_filing_sections.item_1_business or "") if dossier.sec_filing_sections else ""

    lmt = _item1("LMT:XNYS", "2021-02-11")
    assert len(lmt) > 5000 and "NOT an SEC Item 1" not in lmt, "LMT must keep its real 10-K"

    m8g = _item1("M8G:XETR", "2021-09-17")
    assert len(m8g) > 5000 and fff.PROVENANCE_IR_ARCHIVE in m8g


# ---------------------------------------------------------------------------
# THE LEDGER
# ---------------------------------------------------------------------------

@pytest.mark.live
def test_every_document_a_run_reads_is_recorded_with_its_source_and_dates():
    """A report sourced from a company website is an unfalsifiable claim without
    this: the URL can change and the file behind it can be replaced, and nothing
    afterwards could tell. The hash is what makes "this is the document we read"
    checkable later."""
    before = len(fff.read_ledger("SAX.DE"))
    sections = fff.fetch_structured_filing_sections(
        "SAX.DE", as_of_date="2019-05-28", company_name="Ströer SE & Co. KGaA")
    assert sections is not None
    after = fff.read_ledger("SAX.DE")
    assert len(after) == before + 1, "one line per use, appended"

    entry = after[-1]
    assert entry["url"] and entry["url"].startswith("http")
    assert entry["published"] == "2019-03-25"
    assert entry["as_of_date"] == "2019-05-28"
    assert entry["provenance"] == fff.PROVENANCE_SEARCH
    assert re.fullmatch(r"[0-9a-f]{64}", entry["sha256"] or ""), "the bytes must be hashed"
    assert entry["bytes"] > 100000
    assert entry["used_at"]
    # The fetch time is the recorded one, or None when the file was cached
    # before fetches were stamped -- never a time inferred from the file's mtime
    # (2026-09-26; see test_an_inferred_fetch_time_is_never_reported).
    assert entry["fetched_at"] is None or re.fullmatch(r"\d{4}-\d{2}-\d{2}T[\d:]{8}Z", entry["fetched_at"])
    assert "fetched_at_is_inferred" not in entry


@pytest.mark.live
def test_the_source_travels_with_the_text_not_only_in_the_ledger():
    """A premise grounded in this document should carry its origin, rather than
    referring to a ledger the reader may not have."""
    sections = fff.fetch_structured_filing_sections(
        "SAX.DE", as_of_date="2019-05-28", company_name="Ströer SE & Co. KGaA")
    business = sections.item_1_business
    assert "published 2019-03-25" in business
    assert "fetched" in business
    assert "ir.stroeer.com" in business


def test_an_inferred_fetch_time_is_never_reported(tmp_path):
    """A file cached before stamping existed still has a real hash, so that is
    backfilled. Its fetch time is not: this used to be the file's mtime,
    labelled "inferred" -- a stand-in for a time nobody recorded -- and it is
    now None. A sidecar written back then still holds such a time; it is not
    read back as a fetch time either."""
    cached = tmp_path / "report.pdf"
    cached.write_bytes(b"%PDF-1.4 cached before stamping existed")
    meta = fff._read_fetch_meta(cached)
    assert meta["fetched_at"] is None
    assert re.fullmatch(r"[0-9a-f]{64}", meta["sha256"])
    assert "fetched_at_is_inferred" not in meta

    fff._sidecar(cached).write_text(
        '{"url": null, "fetched_at": "2026-09-08T10:47:24Z", "fetched_at_is_inferred": true, '
        '"sha256": "' + "0" * 64 + '", "bytes": 38}')
    assert fff._read_fetch_meta(cached)["fetched_at"] is None


@pytest.mark.live
def test_a_resolved_document_is_pinned_so_runs_stay_reproducible():
    """Search results are not stable -- the same query returned six candidates on
    one call and three on the next, with the 2019 document present in the first
    and absent from the second. Case-study determinism was fixed once already and
    must not be undone by a fetcher that consults a search engine every run."""
    first = fff.fetch_structured_filing_sections(
        "SAX.DE", as_of_date="2019-05-28", company_name="Ströer SE & Co. KGaA")
    assert first is not None

    pin = fff._read_pins().get(fff._pin_key("SAX.DE", "2019-05-28"))
    assert pin and pin["url"].startswith("http")
    assert pin["published"] == "2019-03-25"

    # The second call must not need the search at all.
    second = fff.fetch_structured_filing_sections("SAX.DE", as_of_date="2019-05-28")
    assert second is not None
    assert second.item_1_business == first.item_1_business


# ---------------------------------------------------------------------------
# SEARCH MUST NOT MISTAKE WRITING ABOUT A COMPANY FOR THE COMPANY'S FILING
# ---------------------------------------------------------------------------

@pytest.mark.slow
def test_search_refuses_third_party_documents_as_the_annual_report():
    """Searching for MGI's annual report surfaces broker notes from gbc-ag.de,
    research distributed through irpages2.eqs.com and press releases on
    mb.cision.com. Each is a real dated PDF that mentions the company, and
    reading one as the company's own filing would be a fabrication."""
    candidates = _search_or_skip("Media and Games Invest plc", "M8G.DE", "2021-09-17")

    third_party = [c for c in candidates if not c["from_issuer"]]
    assert third_party, "this query really does surface third-party documents"
    for c in third_party:
        assert not c["is_annual"], f"{c['url']} is not the issuer's own filing"

    annual = [c for c in candidates if c["is_annual"]]
    assert annual, "and it must still find the issuer's own report"
    for c in annual:
        assert c["from_issuer"]


@pytest.mark.slow
def test_search_finds_m8gs_audited_annual_report():
    """The mechanism that found Stroeer's FY2018 report must work for MGI too.
    Its audited FY2020 statements carry the risk and outlook sections the
    year-end report originally registered here does not have."""
    candidates = _search_or_skip("Media and Games Invest plc", "M8G.DE", "2021-09-17")
    usable = [c for c in candidates if c["is_annual"] and c["published"] <= "2021-09-17"]
    assert usable, "the audited FY2020 statements were published 2021-04-28"
    best = max(usable, key=lambda c: c["published"])
    assert "financial-statements" in best["url"] or "fy2020" in best["url"].lower()


@pytest.mark.live
def test_m8g_now_has_risk_and_outlook_sections():
    """The gap this closed: the year-end report is a results announcement with
    neither section, so Points reading Item 1A and Item 7 got nothing."""
    sections = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2021-09-17")
    assert sections is not None
    assert len(sections.item_1_business or "") > 5000
    assert len(sections.item_1a_risk_factors or "") > 5000, "risk report must be present"
    assert len(sections.item_7_mda or "") > 5000, "outlook must be present"


# ---------------------------------------------------------------------------
# A NEWER INTERIM REPORT, WHERE ONE EXISTS
# ---------------------------------------------------------------------------

@pytest.mark.slow
def test_a_newer_interim_report_supplements_the_annual_one():
    """The business description and risk factors move slowly; results and
    outlook go stale within a quarter. MGI analysed at 2021-09-17 has an audited
    FY2020 report from April and a half-year report from 31 August -- the latter
    is seventeen days from the question being asked."""
    sections = fff.fetch_structured_filing_sections(
        "M8G.DE", as_of_date="2021-09-17", company_name="Media and Games Invest plc")
    assert sections is not None
    mda = sections.item_7_mda or ""
    if "MORE RECENT INTERIM REPORT" not in mda:
        pytest.skip("the search engine did not return the interim on this call")
    assert "published 2021-08-31" in mda
    # The annual report must remain the base for the slow-moving sections.
    assert "NOT an SEC Item 1" in (sections.item_1_business or "")
    assert len(sections.item_1a_risk_factors or "") > 5000


@pytest.mark.slow
def test_an_interim_never_displaces_the_business_and_risk_sections():
    """An interim report has no full business description or risk register, so
    using one as the base would lose both. It supplements, never replaces."""
    sections = fff.fetch_structured_filing_sections(
        "M8G.DE", as_of_date="2021-09-17", company_name="Media and Games Invest plc")
    business = sections.item_1_business or ""
    assert "MORE RECENT INTERIM REPORT" not in business
    assert "MORE RECENT INTERIM REPORT" not in (sections.item_1a_risk_factors or "")


# ---------------------------------------------------------------------------
# OPENING THE DOCUMENT
#
# A filename and a date say what a PDF claims to be. These tests cover what it
# turns out to BE once opened, which is how a 61-character scanned cover page
# and an investor deck both got selected as annual reports.
# ---------------------------------------------------------------------------

def _verify(monkeypatch, text, **kwargs):
    monkeypatch.setattr(fff, "_pdf_to_text", lambda p: text)
    return fff.verify_document(pathlib.Path("/nonexistent.pdf"), **kwargs)


def test_a_cover_page_is_not_an_annual_report(monkeypatch):
    """The document that prompted this check: MGI's IR site serves a PDF named
    ...financial-statements.pdf that extracts to 61 characters."""
    ok, why, _ = _verify(monkeypatch, "MEDIA AND GAMES INVEST PLC Financial Statements 2015")
    assert ok is False
    assert "too short" in why


def test_a_scanned_document_with_no_text_layer_is_rejected(monkeypatch):
    ok, why, _ = _verify(monkeypatch, "")
    assert ok is False
    assert "no extractable text" in why


def test_a_report_belonging_to_a_predecessor_company_is_rejected(monkeypatch):
    """MGI's archive still hosts the reports of the shells it was built from --
    Solidare Real Estate and Xanthus Holdings. They are long, they are audited,
    and they are not this company's annual report."""
    body = ("Solidare Real Estate Holding plc consolidated financial statements "
            "independent auditor report ") * 500
    ok, why, _ = _verify(monkeypatch, body, company_name="Media and Games Invest plc")
    assert ok is False
    assert "does not mention" in why


def test_the_legal_form_alone_does_not_count_as_a_company_match(monkeypatch):
    """"plc" and "SE" appear in every European report. Matching on them would
    make the company check unconditionally true."""
    body = "Some other plc SE AG group holdings limited consolidated statements " * 500
    ok, _, _ = _verify(monkeypatch, body, company_name="Ströer SE & Co. KGaA")
    assert ok is False


def test_a_real_annual_report_verifies(monkeypatch):
    body = ("Ströer SE & Co. KGaA Geschäftsbericht Konzernabschluss Lagebericht "
            "Risikobericht ") * 500
    ok, why, text = _verify(monkeypatch, body, company_name="Ströer SE & Co. KGaA")
    assert ok is True, why
    assert text is not None


def test_an_interim_report_is_not_held_to_the_annual_report_shape(monkeypatch):
    """A half-year report has no Lagebericht or auditor's opinion. It is still a
    filing, and it is still the closest document to the analysis date."""
    body = "Media and Games Invest plc half-year report six months ended 30 June " * 500
    assert _verify(monkeypatch, body, company_name="Media and Games Invest plc",
                   expect_annual=True)[0] is False
    assert _verify(monkeypatch, body, company_name="Media and Games Invest plc",
                   expect_annual=False)[0] is True


# ---------------------------------------------------------------------------
# THE SOURCE LADDER
#
# Each rung is tried until one produces an ANNUAL report. Stopping on "any
# document at all" is what made the M8G fetch return None: the archive index
# offered two investor presentations, the ladder stopped there, and the issuer
# crawl that had the real report never ran.
# ---------------------------------------------------------------------------

def _fake_pdf(tmp_path, name):
    path = tmp_path / name
    path.write_bytes(b"%PDF-1.4 fake")
    return str(path)


def _isolate(monkeypatch, tmp_path, *, crawl=(), search=None, pins=None, search_raises=True):
    """A fetcher wired to fixed sources, writing nothing to the real cache."""
    monkeypatch.setattr(fff, "_local_documents", lambda t: [])
    monkeypatch.setattr(fff, "issuer_lei", lambda *a, **kw: None)
    monkeypatch.setattr(fff, "issuer_sites", lambda website: fff.IssuerSites((), ()))
    monkeypatch.setattr(fff, "discover_esef_documents", lambda lei: [])
    monkeypatch.setattr(fff, "discover_from_issuer_site",
                        lambda sites, **kw: list(crawl))
    monkeypatch.setattr(fff, "_read_pins", lambda: dict(pins or {}))
    monkeypatch.setattr(fff, "_write_pin", lambda *a, **kw: None)
    monkeypatch.setattr(fff, "record_document_use", lambda *a, **kw: {"url": "", "fetched_at": ""})
    monkeypatch.setattr(fff, "_pdf_to_text", lambda p: "annual report text " * 500)
    if search is not None:
        monkeypatch.setattr(fff, "search_for_filings",
                            lambda *a, **kw: [] if kw.get("kind") == "interim" else list(search))
    elif search_raises:
        def _no_search(*a, **kw):
            raise AssertionError("search must not run while a nearer source can serve the date")
        monkeypatch.setattr(fff, "search_for_filings", _no_search)
    else:
        monkeypatch.setattr(fff, "search_for_filings", lambda *a, **kw: [])
    chosen = {}
    monkeypatch.setattr(fff, "_parse_report_sections",
                        lambda text, t, label: (chosen.update(label=label)
                                                or fff.SECFilingSections(
                                                    ticker=t, item_1_business=label)))
    return chosen


def test_the_ladder_escalates_past_a_source_with_no_annual_report(monkeypatch, tmp_path):
    """The crawl returns only a presentation. That is not an answer, and the
    search below it must still run."""
    deck = {"url": "https://x/deck.pdf", "published": "2021-03-01", "title": "Q4 deck",
            "is_annual": False, "is_filing": False, "from_issuer": True,
            "path": _fake_pdf(tmp_path, "deck.pdf")}
    report = {"url": "https://x/annual.pdf", "published": "2021-04-28",
              "title": "FY2020 annual report", "is_annual": True, "is_filing": True,
              "from_issuer": True, "path": _fake_pdf(tmp_path, "annual.pdf")}
    chosen = _isolate(monkeypatch, tmp_path, crawl=[deck], search=[report])

    sections = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2021-09-17",
                                                    company_name="Media and Games Invest SE")
    assert sections is not None, "the search below the crawl had the report"
    assert "FY2020 annual report" in chosen["label"]


def test_a_slide_deck_is_never_used_as_an_interim_supplement(monkeypatch, tmp_path):
    """A deck published after the annual report is newer, from the issuer, and
    not an annual report -- which was every condition the interim filter had."""
    report = {"url": "https://x/annual.pdf", "published": "2021-04-28", "title": "FY2020",
              "is_annual": True, "is_filing": True, "from_issuer": True,
              "path": _fake_pdf(tmp_path, "a.pdf")}
    deck = {"url": "https://x/deck.pdf", "published": "2021-08-01", "title": "Q2 presentation",
            "is_annual": False, "is_filing": False, "from_issuer": True,
            "path": _fake_pdf(tmp_path, "d.pdf")}
    _isolate(monkeypatch, tmp_path, crawl=[report, deck])
    calls = []
    monkeypatch.setattr(fff, "_interim_supplement",
                        lambda t, d, doc: calls.append(doc) or "SUPPLEMENT")

    sections = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2021-09-17")
    assert sections is not None
    assert calls == [], "a deck is not a filing and cannot supplement a filing"


def test_a_pin_from_another_date_serves_a_later_question(monkeypatch, tmp_path):
    """A pin records that a URL really is this company's report published on
    that day. Whether it may be used for some other analysis date is the date
    filter's job -- keying pins to the exact date made a resolved document
    invisible to every question but the one that resolved it."""
    pin = {"url": "https://x/gb2018.pdf", "published": "2019-03-25",
           "title": "Geschäftsbericht 2018", "provenance": fff.PROVENANCE_SEARCH,
           "is_annual": True, "path": _fake_pdf(tmp_path, "gb.pdf")}
    chosen = _isolate(monkeypatch, tmp_path, pins={"SAX.DE@2019-05-28": pin})

    assert fff.fetch_structured_filing_sections("SAX.DE", as_of_date="2020-03-16") is not None
    assert "Geschäftsbericht 2018" in chosen["label"]


def test_a_pin_is_still_refused_for_a_date_before_the_document_existed(monkeypatch, tmp_path):
    """Reusing pins across dates must not reuse them BACKWARDS."""
    pin = {"url": "https://x/gb2018.pdf", "published": "2019-03-25",
           "title": "Geschäftsbericht 2018", "provenance": fff.PROVENANCE_SEARCH,
           "is_annual": True, "path": _fake_pdf(tmp_path, "gb.pdf")}
    _isolate(monkeypatch, tmp_path, pins={"SAX.DE@2019-05-28": pin}, search_raises=False)

    assert fff.fetch_structured_filing_sections("SAX.DE", as_of_date="2018-06-01") is None


def test_a_pin_for_another_ticker_is_not_reused(monkeypatch, tmp_path):
    pin = {"url": "https://x/gb2018.pdf", "published": "2019-03-25", "title": "GB 2018",
           "provenance": fff.PROVENANCE_SEARCH, "is_annual": True,
           "path": _fake_pdf(tmp_path, "gb.pdf")}
    _isolate(monkeypatch, tmp_path, pins={"SAX.DE@2019-05-28": pin}, search_raises=False)

    assert fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2020-03-16") is None


def test_a_pin_made_under_a_replaced_symbol_serves_the_new_one(monkeypatch, tmp_path):
    """MGI's report was resolved as M8G.DE; since the listing is read under
    VRV.DE (listings.SYMBOL_CHANGES, 2026-10-12) the pipeline asks for VRV.DE.
    Same company, same reports -- the pin must still be found."""
    pin = {"url": "https://x/fy2020.pdf", "published": "2021-04-28", "title": "FY2020 financial statements",
           "provenance": fff.PROVENANCE_IR_ARCHIVE, "is_annual": True, "path": _fake_pdf(tmp_path, "fy.pdf")}
    chosen = _isolate(monkeypatch, tmp_path, pins={"M8G.DE@2021-09-17": pin}, search_raises=False)

    assert fff.fetch_structured_filing_sections("VRV.DE", as_of_date="2021-09-17") is not None
    assert "FY2020 financial statements" in chosen["label"]
    assert fff.has_foreign_source("VRV.DE")


def test_foreign_sections_name_their_document_dated_by_publication(monkeypatch, tmp_path):
    """SOURCING_PLAN.md 1.3: an annual report's sections carry what it is, the
    day it was published and where it is -- dated by publication, which is
    the date the as-of filter compares, not by the period it covers."""
    pin = {"url": "https://x/fy2020.pdf", "published": "2021-04-28", "period_end": "2020-12-31",
           "title": "FY2020 financial statements", "provenance": fff.PROVENANCE_IR_ARCHIVE, "is_annual": True,
           "path": _fake_pdf(tmp_path, "fy.pdf")}
    _isolate(monkeypatch, tmp_path, pins={"M8G.DE@2021-09-17": pin}, search_raises=False)

    sections = fff.fetch_structured_filing_sections("M8G.DE", as_of_date="2021-09-17")
    assert sections is not None
    assert (sections.form_type, sections.filed_date, sections.period_end) == ("ANNUAL_REPORT", "2021-04-28",
                                                                              "2020-12-31")
    assert sections.document_line("2021-09-17", with_url=False) == (
        "Document: ANNUAL_REPORT, for the period ending 2020-12-31, filed 2021-04-28 "
        "(142 days before the analysis date)")


# ---------------------------------------------------------------------------
# WHO THE ISSUER IS (2026-10-07)
#
# The register's LEI and the issuer's domains were typed in for the two
# calibration cases this fetcher was built for, so no other European company had
# a register, a crawl or an issuer check. They are looked up for any company.
# ---------------------------------------------------------------------------

def test_a_host_is_the_issuers_only_on_a_domain_its_own_site_names():
    sites = fff.IssuerSites(("stroeer.com", "stroeer.de"), ())
    assert sites.owns("https://ir.stroeer.com/media/document/x/DE0007493991-JA-2018-EQ-D-00.pdf")
    assert sites.owns("https://www.stroeer.de/")
    assert not sites.owns("https://www.gbc-ag.de/stroeer-research.pdf"), "writing about the company is not its filing"
    assert not sites.owns("https://stroeer.com.mirror.test/report.pdf")
    assert fff._registrable("ir.stroeer.com") == "stroeer.com"
    assert fff._registrable("www.example.co.uk") == "example.co.uk"


def test_only_an_exact_live_registration_is_taken_as_the_lei(monkeypatch, tmp_path):
    """GLEIF's name filter also returns longer names that begin with the one
    asked for, and keeps registrations it has itself marked duplicate. Offline:
    fixed GLEIF answers in its own record shape."""
    def rec(lei, name, country, status="ISSUED", other=()):
        return {"id": lei, "attributes": {"lei": lei, "registration": {"status": status}, "entity": {
            "legalName": {"name": name}, "legalAddress": {"country": country},
            "headquartersAddress": {"country": country},
            "otherNames": [{"name": o, "type": "PREVIOUS_LEGAL_NAME"} for o in other]}}}

    answers = {
        "Hannover Rück SE": [rec("529900KIN5BE45V5KB18", "Hannover Rück SE", "DE"),
                             rec("529900GHAZOX17TJ2194", "Hannover Rück SE Escritório de Representação no "
                                                         "Brasil Ltda.", "BR")],
        "Ströer SE & Co. KGaA": [rec("391200UIZ4WIUO3TAK11", "Ströer SE & Co. KGaA", "DE", status="DUPLICATE"),
                                 rec("529900MBF3N1ATE55378", "Ströer SE & Co. KGaA", "DE")],
        "Airbus SE": [rec("MINO79WLOO247M1IL051", "AIRBUS SE", "NL", other=("AIRBUS GROUP SE",))],
        "Alpha AG": [rec("LEIDE", "Alpha AG", "DE"), rec("LEICH", "Alpha AG", "CH")],
    }

    class _Answer:
        status_code = 200

        def __init__(self, name):
            self.name = name

        def json(self):
            return {"data": answers.get(self.name, [])}

    monkeypatch.setattr(fff, "_GLEIF_CACHE", tmp_path / "gleif.json")
    monkeypatch.setattr(fff.requests, "get",
                        lambda url, **kw: _Answer(kw["params"]["filter[entity.legalName]"]))
    assert fff.issuer_lei("Hannover Rück SE", "DE")["lei"] == "529900KIN5BE45V5KB18"
    assert fff.issuer_lei("Ströer SE & Co. KGaA", "DE")["lei"] == "529900MBF3N1ATE55378"
    airbus = fff.issuer_lei("Airbus SE", "FR")
    assert airbus["lei"] == "MINO79WLOO247M1IL051" and airbus["names"] == ["AIRBUS SE", "AIRBUS GROUP SE"]
    assert fff.issuer_lei("Alpha AG", "CH")["lei"] == "LEICH", "the listing's country tells two apart"
    assert fff.issuer_lei("Alpha AG", None) is None, "and without it, neither is taken"
    assert fff.issuer_lei("Unknown SE", "DE") is None and fff.issuer_lei(None) is None


def test_the_issuers_domains_are_the_ones_its_home_page_links_to(monkeypatch):
    """Offline: www.stroeer.de's home page as it links to its IR site, its blog,
    a campaign site and a social network (2026-10-07)."""
    class _Home:
        status_code = 200
        url = "https://www.stroeer.de/"
        text = ('<a href="http://ir.stroeer.com/">IR</a><a href="https://ir.stroeer.com/de">IR</a>'
                '<a href="https://blog.stroeer.de/x">blog</a><a href="https://kulturkampagne.de/">x</a>'
                '<a href="https://www.linkedin.com/company/stroeer">in</a><a href="/karriere">jobs</a>')

    monkeypatch.setattr(fff.requests, "get", lambda *a, **kw: _Home())
    sites = fff.issuer_sites("https://www.stroeer.de")
    assert sites.domains == ("stroeer.com", "stroeer.de")
    assert "https://ir.stroeer.com/de" in sites.roots and not any("blog" in r for r in sites.roots)
    assert fff.issuer_sites(None) == fff.IssuerSites((), ())


@pytest.mark.live
def test_any_european_issuer_gets_its_lei_and_domains_without_an_entry_for_it():
    assert fff.issuer_lei("PUMA SE", "DE")["lei"] == "529900GRZ2BQY5ZM9N49"
    assert fff.issuer_lei("Ströer SE & Co. KGaA", "DE")["lei"] == "529900MBF3N1ATE55378"
    assert "AIRBUS GROUP SE" in fff.issuer_lei("Airbus SE", "FR")["names"]
    sites = fff.issuer_sites("https://www.stroeer.de")
    assert sites.owns("https://ir.stroeer.com/media/document/x.pdf")
    assert fff.issuer_sites("https://verve.com").owns("https://investors.verve.com/wp-content/uploads/x.pdf")


@pytest.mark.live
def test_a_company_never_entered_by_hand_is_served_from_the_register():
    """PUMA had no entry anywhere in this module. Its FY2020 ESEF report is
    found from its name through GLEIF, and dated by the register."""
    sections = fff.fetch_structured_filing_sections(
        "PUM.DE", as_of_date="2021-06-30", company_name="PUMA SE",
        website="https://www.about.puma.com", listing_country="DE")
    assert sections is not None and sections.filing_provenance == fff.PROVENANCE_ESEF
    assert "published 2021-05-15" in sections.item_1_business
    assert len(sections.item_1a_risk_factors or "") > 5000
    assert sections.issuer_names == ["PUMA SE"]
