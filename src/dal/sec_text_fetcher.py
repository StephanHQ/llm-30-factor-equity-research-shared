"""
SEC EDGAR Form 10-K / 20-F / 8-K / Form 4 Raw Text & Contract Ingestion Layer.
Fetches and parses full official SEC filing sections:
- Item 1 (Business): Segments, supplier dependencies, co-packers vs owned facilities, customer concentration (>10% revenue).
- Item 1A (Risk Factors): Material litigation, regulatory threats, debt covenant triggers.
- Item 7 (MD&A): Cash burn rates, organic vs M&A growth decomposition, liquidity runway, backlog schedules.
- Item 15 (Material Contracts & Exhibits): Long-term supply agreements, pricing formulas, government procurement.
- The year's other filings (SOURCING_PLAN.md Phase 2, 2026-10-14): every Form
  8-K and 6-K filed in the year up to the analysis date, whole, with its
  exhibits 99; the 10-Qs since the annual report; the latest proxy statement
  (SECTextFetcher.current_reports), for the analysis only.
Form 4 is NOT fetched here: form_4_insider_activity stays empty (insider
transactions come from src/dal/sec_form4.py). A fetch that finds no real filing
returns empty sections with filing_provenance "UNAVAILABLE" -- nothing is
filled in by hand.
100% Free, zero API key required. SEC's terms for EDGAR (sec.gov/os/accessing-
edgar-data, read 2026-10-14): automated access is allowed with a User-Agent
naming the requester and a contact (sec_edgar.sec_headers), at no more than
ten requests a second.
"""

import re
import hashlib
import logging
import requests
from collections import Counter
from datetime import date, datetime, timedelta
from . import http_breaker
from collections import OrderedDict
from typing import Optional, Dict, Any, List, Tuple
from pydantic import BaseModel, Field, PrivateAttr
from .sec_edgar import _RATE_LIMITER, get_cik_for_ticker, sec_headers

logger = logging.getLogger(__name__)

# Where a SECFilingSections came from. Real filing text carries its source;
# a fetch that produced nothing carries UNAVAILABLE and empty sections.
PROVENANCE_SEC_FILING_TEXT = "SEC_EDGAR_FILING_TEXT"
PROVENANCE_UNAVAILABLE = "UNAVAILABLE"

# A filer's sales by contract type, in its own words (2026-10-07). Read from the
# whole filing, because the sections the steps read are cut to length: Lockheed's
# FY2020 10-K states it once, 280,000 characters in -- "cost-reimbursable
# contracts, which represented approximately 40% of the sales we recorded in
# 2020" -- and a step that never saw that sentence argued that cost-plus terms
# passed every cost through.
_CONTRACT_TYPE = re.compile(r"fixed[- ]price|cost[- ]reimbursable|cost[- ]plus|time[- ]and[- ]materials", re.I)
_SHARE = re.compile(r"\d+(?:\.\d+)?\s*(?:%|percent)", re.I)


def contract_type_disclosures(text: Optional[str], limit: int = 4) -> List[str]:
    """Sentences, verbatim, that state a share of sales by contract type."""
    out: List[str] = []
    for sent in re.split(r"(?<=[.;])\s+(?=[A-Z])", re.sub(r"\s+", " ", text or "")):
        sent = sent.strip()
        if len(sent) < 600 and _CONTRACT_TYPE.search(sent) and _SHARE.search(sent) and sent not in out:
            out.append(sent)
            if len(out) >= limit:
                break
    return out


# Guidance is stated as a range or an approximation ("$26.00 - $26.30",
# "approximately $7.10"); a quarter's results are stated as one figure. Lockheed's
# release names its "2021 financial outlook" in the headline, and the passage
# after the headline is the quarter's results per share.
_GUIDANCE_FIGURE = re.compile(r"\$?\d[\d,.]*\s*(?:-|–|to)\s*\$?\d|approximately\s+\$?\d|~\s*\$?\d", re.I)


def _outlook_excerpt(text: Optional[str], span: int = 1500) -> Optional[str]:
    """The first passage of an earnings release that opens on its outlook or
    guidance and carries a per-share figure stated as guidance -- a range or an
    approximation -- verbatim; None when it has none."""
    flat = re.sub(r"\s+", " ", text or "")
    for m in re.finditer(r"outlook|guidance", flat, re.I):
        window = flat[m.start(): m.start() + span]
        if re.search(r"per share", window, re.I) and _GUIDANCE_FIGURE.search(window):
            return window.strip()
    return None


def extract_competition_section(item_1_business: str, cap: int = 2500) -> str:
    """The Competition subsection of Item 1, where new entrants are named.

    Homm's Factor 6 for the oat-milk case turns on entry, not on the incumbent:
    "Fast jedes Unternehmen, das im Markt fuer Lebensmittelerzeugnisse taetig
    ist, fokussiert sich aktuell ebenfalls auf Milchersatzprodukte. In wenigen
    Quartalen wird der Markt von verschiedensten Produkten ueberschwemmt."
    Item 1's Competition subsection is where a filer must name exactly that --
    who else is in the category and what stops them -- and the step was reading
    Item 1 for the business description instead.

    Returns "" when the filing has no such subsection, which is a real answer:
    some issuers fold competition into the general business narrative.
    """
    if not item_1_business:
        return ""
    import re as _re
    flat = _re.sub(r"[ \t]+", " ", item_1_business)
    pat = _re.compile(r"\bcompetiti(?:on|ve\s+(?:landscape|conditions|environment))\b|"
                      r"\bour\s+competitors\b|\bwettbewerb\b", _re.IGNORECASE)
    for m in pat.finditer(flat):
        chunk = flat[m.start():m.start() + cap]
        # A heading introduces a discussion; a passing mention does not. Require
        # the window to actually talk about other firms.
        if len(chunk) > 400 and _re.search(
                r"compet|rival|entrant|peer|brand", chunk[100:], _re.IGNORECASE):
            return chunk
    return ""



# The latest filing per (ticker, date) for this process (SECTextFetcher.
# latest_filing): the dossier and peer discovery read the same one.
_FILING_MEMO: "OrderedDict[Tuple[str, Optional[str]], Dict[str, str]]" = OrderedDict()
_FILING_MEMO_SIZE = 8


# The cut every section that ends at a heading used to get before it reached
# the dossier, keeping its FRONT. No analysis is cut any more (user decision
# 2026-10-12: "I don't want to cap characters because info is lost"): the
# fetch keeps sections whole and the dossier prints the whole filing. Kept as
# _parse_sec_items' default and for scripts/measure_filing_truncation.py,
# which measures what the cut used to drop.
SECTION_CAPS: Dict[str, int] = {"item_1": 15000, "item_1a": 15000, "item_7": 20000, "item_15": 10000}


# The company's filing text travels between these two lines wherever a prompt
# carries it (the dossier, the forensic auditor). LLMRouter._call_cli lifts the
# block into a system prompt that is the same for every call about the company,
# so the prompt cache serves it after the first call: measured 2026-10-12 on
# Lockheed's whole 10-K, $1.00 for the first call and $0.08 for the next
# (SOURCING_PLAN.md, 1.4). Lines no masking or filing text can produce.
FILING_TEXT_BEGIN = "\n<<<COMPANY FILING TEXT>>>\n"
FILING_TEXT_END = "\n<<<END OF COMPANY FILING TEXT>>>\n"


class QuotableDocument(BaseModel):
    """One verbatim text a step is shown, and what it is. Only text like this
    can ground a quote: the dossier's other lines are this engine's own
    measurements and the classifier's hypotheses, and a "quote" of them cites
    nothing a reader could open (SOURCING_PLAN.md 1.2)."""
    text: str
    section: str                      # the dossier heading it is printed under
    document: str                     # "10-K filed 2021-01-28"
    source_type: str                  # a schemas.core.SourceType value
    source_url: Optional[str] = None


# CURRENT REPORTS (SOURCING_PLAN.md Phase 2, 2026-10-14). What a company files
# between annual reports: a domestic filer an 8-K -- an earnings release with
# its outlook, an acquisition, a change of auditor, a restatement, a new chief
# executive -- and a foreign private issuer a 6-K, on which it furnishes its
# quarterly reports, circulars and press releases. Measured over the year
# before each case's date: Lockheed 12 (the CEO change of March 2020, the
# Aerojet agreement of December 2020), Alphatec 20 (a change of auditor in
# April 2021, the EOS acquisition, convertible notes), Cameco 12 (three
# quarterly reports, its proxy circular), Oatly 2 (its Q2 2021 report, filed
# five days before the date). None of it reached a step before.
CURRENT_REPORT_FORMS = ("8-K", "8-K/A", "6-K", "6-K/A")
# THE QUARTERLY REPORTS AND THE PROXY STATEMENT (2026-10-14), read with them.
# A 10-Q for a period that ended after the annual report's carries the quarters
# since: Alphatec, at 2021-10-20, had filed two (Q1 and Q2 2021, 268,000
# characters) seven months after its 10-K. One for an earlier period is
# superseded by the annual report and is not read (Lockheed's three 2020
# 10-Qs). The latest proxy statement of the year -- management's pay and
# holdings, the board -- is read whole (Lockheed's of 2020-03-11, 414,000
# characters). Both are the filing's own text; their exhibits are certifications.
QUARTERLY_REPORT_FORMS = ("10-Q", "10-Q/A")
PROXY_FORM = "DEF 14A"
# ENGINEERING JUDGMENT (the plan names no window): the year up to the date,
# the span an annual report covers, so every event since the one before it is
# in. An amendment counts on its own filing date.
CURRENT_REPORT_WINDOW_DAYS = 365
PROVENANCE_SEC_CURRENT_REPORTS = "SEC_EDGAR_CURRENT_REPORTS"

# Form 8-K's items, named as the form names them. A filing lists the numbers
# only (EDGAR's "items" column), so the names are added for the reader.
EIGHT_K_ITEMS: Dict[str, str] = {
    "1.01": "Entry into a Material Definitive Agreement",
    "1.02": "Termination of a Material Definitive Agreement",
    "1.03": "Bankruptcy or Receivership",
    "1.04": "Mine Safety - Reporting of Shutdowns and Patterns of Violations",
    "1.05": "Material Cybersecurity Incidents",
    "2.01": "Completion of Acquisition or Disposition of Assets",
    "2.02": "Results of Operations and Financial Condition",
    "2.03": "Creation of a Direct Financial Obligation or an Obligation under an Off-Balance Sheet Arrangement",
    "2.04": "Triggering Events That Accelerate or Increase a Direct Financial Obligation or an Obligation under "
            "an Off-Balance Sheet Arrangement",
    "2.05": "Costs Associated with Exit or Disposal Activities",
    "2.06": "Material Impairments",
    "3.01": "Notice of Delisting or Failure to Satisfy a Continued Listing Rule or Standard; Transfer of Listing",
    "3.02": "Unregistered Sales of Equity Securities",
    "3.03": "Material Modification to Rights of Security Holders",
    "4.01": "Changes in Registrant's Certifying Accountant",
    "4.02": "Non-Reliance on Previously Issued Financial Statements or a Related Audit Report or Completed "
            "Interim Review",
    "5.01": "Changes in Control of Registrant",
    "5.02": "Departure of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers; "
            "Compensatory Arrangements of Certain Officers",
    "5.03": "Amendments to Articles of Incorporation or Bylaws; Change in Fiscal Year",
    "5.04": "Temporary Suspension of Trading Under Registrant's Employee Benefit Plans",
    "5.05": "Amendment to Registrant's Code of Ethics, or Waiver of a Provision of the Code of Ethics",
    "5.06": "Change in Shell Company Status",
    "5.07": "Submission of Matters to a Vote of Security Holders",
    "5.08": "Shareholder Director Nominations",
    "7.01": "Regulation FD Disclosure",
    "8.01": "Other Events",
    "9.01": "Financial Statements and Exhibits",
}

# An 8-K's exhibit 99 is what it furnishes: the press release, the investor
# presentation, the acquired company's statements. Its other exhibits are
# contracts, indentures and bylaws. A 6-K's exhibits are its content, however
# they are numbered (Cameco files its quarterly report as EX-99.1 to 99.5 and
# its press releases as EX-1).
_EX99_NAME = re.compile(r"ex(?:hibit)?[-_]?99", re.I)
_DOC_KIND = re.compile(r"^\s*(EX-\d+(?:\.\d+)?[A-Z]?|[86]-K(?:/A)?)\s+\d+\s+\S+")
_XBRL_VIEW = re.compile(r"^R\d+\.htm$", re.I)

# A document of which this share of sentences is already printed above it is a
# copy -- a foreign issuer files its annual MD&A and statements on a 6-K and
# again with its annual report (Cameco's February 2019 6-K: 99.9 % of their
# sentences are in its 40-F). It is named, and only its sentences not printed
# above follow, so nothing is dropped and nothing is read twice. ENGINEERING
# JUDGMENT; sentences shorter than _MIN_SENTENCE (page headers, "Page 45")
# do not count toward the share.
REPEAT_SHARE = 0.9
_MIN_SENTENCE = 40


def _sentences(text: str) -> List[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text or "") if s.strip()]


class CurrentReportDocument(BaseModel):
    """One document of a current report: the 8-K or 6-K itself, or an exhibit."""
    name: str                          # its file name in the filing
    kind: str                          # "8-K", "6-K", "EX-99.1" ... as EDGAR's header states; else "exhibit"
    url: str
    text: str = ""                     # the whole text
    read: bool = True                  # False: listed in the filing, but could not be read


class CurrentReport(BaseModel):
    """One Form 8-K or 6-K, filed on or before the analysis date."""
    form: str
    filed: str
    report_date: Optional[str] = None  # an 8-K's earliest event reported; a 6-K's report date
    items: List[str] = Field(default_factory=list)
    accession: str
    index_url: str
    documents: List[CurrentReportDocument] = Field(default_factory=list)
    exhibits_listed: bool = True       # False: the filing's index could not be read, so only its own text is here

    def document_name(self) -> str:
        return f"{self.form} filed {self.filed}"

    def source_type(self) -> str:
        if self.form.startswith("8-K"):
            return "SEC_8K"
        return "SEC_10Q" if self.form.startswith("10-Q") else "REGULATORY_FILING"

    def summary_line(self, analysis_date: Optional[str]) -> str:
        """"8-K filed 2020-03-16 (event 2020-03-12, 332 days before the
        analysis date): Item 5.02 Departure of ...; Item 9.01 ..." -- raises on a
        report filed after the analysis date, look-ahead past the fetch's filter."""
        when = []
        if self.report_date:
            label = "event" if self.form.startswith("8-K") else (
                "period ended" if self.form.startswith("10-Q") else "report date")
            when.append(f"{label} {self.report_date}")
        if analysis_date:
            days = (date.fromisoformat(analysis_date[:10]) - date.fromisoformat(self.filed[:10])).days
            if days < 0:
                raise ValueError(f"{self.form} filed {self.filed} is after the analysis date {analysis_date} -- "
                                 f"look-ahead past the current-report filter")
            when.append(f"{days} days before the analysis date")
        items = "; ".join(f"Item {i} {EIGHT_K_ITEMS.get(i, '')}".strip() for i in self.items)
        kinds = ", ".join(d.kind for d in self.documents)
        what = items or (f"{len(self.documents)} document(s): {kinds}" if self.documents else "no document read")
        return f"{self.document_name()}" + (f" ({', '.join(when)})" if when else "") + f": {what}"


class SECFilingSections(BaseModel):
    """Structured representation of parsed Form 10-K / 20-F sections and material exhibits."""
    ticker: str
    company_name: str = ""
    fiscal_year: Optional[int] = None
    item_1_business: str = Field(default="", description="Item 1: Business model, segments, co-packers, customer concentration")
    item_1a_risk_factors: str = Field(default="", description="Item 1A: Risk factors, debt covenants, regulatory threats")
    item_7_mda: str = Field(default="", description="Item 7: MD&A, cash burn rate, organic vs M&A growth, liquidity runway")
    item_15_material_contracts: str = Field(default="", description="Item 15: Material contracts, long-term supply agreements, procurement terms")
    # Every 8-K / 6-K of the CURRENT_REPORT_WINDOW_DAYS up to the analysis date,
    # oldest first, attached for an analysis (CompanyContextDossier.build_from_dal).
    current_reports: List[CurrentReport] = Field(default_factory=list)
    current_reports_provenance: str = PROVENANCE_UNAVAILABLE   # SEC_EDGAR_CURRENT_REPORTS once read
    current_reports_from: Optional[str] = None                 # the window's first day
    current_reports_note: Optional[str] = None                 # why UNAVAILABLE, when it is
    form_4_insider_activity: List[str] = Field(default_factory=list, description="Form 4 insider transactions summary")
    _printed_reports: Dict[Any, str] = PrivateAttr(default_factory=dict)
    full_text: str = Field(default="", description="Full-length extracted filing text")
    contract_type_disclosures: List[str] = Field(
        default_factory=list,
        description=("Sentences, verbatim from the whole filing, in which the company states what share of its "
                     "sales comes from fixed-price, cost-reimbursable or time-and-materials contracts (the "
                     "sections above are cut to length)"),
    )
    issuer_names: List[str] = Field(
        default_factory=list,
        description=(
            "Every name the issuer is registered under, present and former: SEC's submissions "
            "record (`name`, `formerNames`) for an SEC filer, GLEIF's legal and other names for a "
            "non-SEC report. A filing uses the name of its day, and the masking of an anonymised "
            "run takes them all (src/router/masking.py)."),
    )
    filing_provenance: str = Field(
        default=PROVENANCE_UNAVAILABLE,
        description=(
            "Where these sections were read from: 'SEC_EDGAR_FILING_TEXT' for an SEC "
            "filing fetched point-in-time, the foreign-filing fetcher's own provenance "
            "(ESEF register, issuer IR archive, local corpus, dated search result) for a "
            "non-SEC annual report, or 'UNAVAILABLE' when nothing real was obtained -- in "
            "which case every section is empty. Nothing is ever filled in from memory."
        ),
    )

    # WHICH DOCUMENT (SOURCING_PLAN.md 1.3, 2026-10-12). The fetchers knew the
    # form, the filing date and the accession and dropped them, so a step was
    # handed sections without being told whether they came from a 10-K, a 40-F
    # exhibit or a prospectus, for which period, or how old they were.
    form_type: Optional[str] = Field(
        default=None, description="10-K, 20-F, 40-F, 424B4 ... as SEC lists it, or ANNUAL_REPORT for an issuer's "
                                  "own report outside SEC")
    period_end: Optional[str] = Field(default=None, description="The period the document reports on (ISO date)")
    filed_date: Optional[str] = Field(default=None, description="The day it was filed with SEC, or published (ISO date)")
    source_url: Optional[str] = Field(
        default=None, description="Where the document is. Kept out of an anonymised prompt: a filing's URL names "
                                  "the company (lmt-20201231.htm)")
    accession: Optional[str] = None

    def document_line(self, analysis_date: Optional[str], with_url: bool = True) -> str:
        """One line naming the document the sections came from, and how old it
        was on the analysis date. A document dated after the analysis date is
        look-ahead that the fetchers' date filters exist to prevent: raise."""
        if not (self.form_type or self.filed_date):
            return "Document: UNAVAILABLE (no form type or filing date was recorded for these sections)"
        parts = [f"Document: {self.form_type or 'form UNAVAILABLE'}"]
        parts.append(f"for the period ending {self.period_end}" if self.period_end else "period UNAVAILABLE")
        if self.filed_date:
            age = ""
            if analysis_date:
                days = (date.fromisoformat(analysis_date[:10]) - date.fromisoformat(self.filed_date[:10])).days
                if days < 0:
                    raise ValueError(f"{self.ticker}: {self.form_type} filed {self.filed_date} is after the analysis "
                                     f"date {analysis_date} -- look-ahead past the fetcher's date filter")
                age = f" ({days} days before the analysis date)"
            parts.append(f"filed {self.filed_date}{age}")
        line = ", ".join(parts)
        return line + (f" -- {self.source_url}" if with_url and self.source_url else "")

    def source_type(self) -> str:
        """The citation source type (schemas.core.SourceType) for this document."""
        form = (self.form_type or "").upper()
        if form.startswith("10-K"):
            return "SEC_10K"
        if form.startswith("10-Q"):
            return "SEC_10Q"
        if form.startswith("8-K"):
            return "SEC_8K"
        if form == "ANNUAL_REPORT":
            return "ANNUAL_REPORT"
        if form:
            return "REGULATORY_FILING"   # 20-F, 40-F and their exhibits, a 424B prospectus, an F-1/S-1
        return "OTHER"

    def document_name(self) -> str:
        """"10-K filed 2021-01-28": what a citation names as its document."""
        form = self.form_type or "filing"
        return f"{form} filed {self.filed_date}" if self.filed_date else form

    def quotable_documents(self) -> List["QuotableDocument"]:
        """The filing's text, each part with the document it is from: what a
        step's quote has to be found in to count as a citation (SOURCING_PLAN.md
        1.2). The parsed sections come first, so a quote inside one is placed in
        it; then the whole filing text, which the dossier prints uncut, for a
        quote from anywhere else in it."""
        return [QuotableDocument(text=text, section=heading, document=self.document_name(),
                                 source_type=self.source_type(), source_url=self.source_url)
                for heading, text in (("Item 1: Business", self.item_1_business),
                                      ("Item 1A: Risk Factors", self.item_1a_risk_factors),
                                      ("Item 7: Management's Discussion and Analysis", self.item_7_mda),
                                      ("Item 15: Exhibits and Material Contracts", self.item_15_material_contracts))
                if text] + ([QuotableDocument(text=self.full_text, section="Filing text", document=self.document_name(),
                                              source_type=self.source_type(), source_url=self.source_url)]
                            if self.full_text else []) + [
            QuotableDocument(text=doc.text, section=doc.kind, document=report.document_name(),
                             source_type=report.source_type(), source_url=doc.url)
            for report in self.current_reports for doc in report.documents if doc.read and doc.text]

    def current_reports_text(self, analysis_date: Optional[str]) -> str:
        """Every current report's documents, whole, oldest first, each under a
        line naming it -- except a copy of text already printed (REPEAT_SHARE),
        which is named with what it repeats and followed by its sentences not
        printed above. "" when there are none. Kept per date: the dossier is
        printed for every step."""
        if not self.current_reports:
            return ""
        key = (analysis_date, len(self.full_text), tuple((r.accession, len(r.documents)) for r in self.current_reports))
        if key not in self._printed_reports:
            self._printed_reports[key] = self._current_reports_text(analysis_date)
        return self._printed_reports[key]

    def _current_reports_text(self, analysis_date: Optional[str]) -> str:
        first_printed: Dict[str, str] = {}

        def printed(text: str, where: str) -> None:
            for sent in _sentences(text):
                first_printed.setdefault(sent, where)

        printed(self.full_text, f"{self.document_name()} printed above")
        out = [f"=== THE YEAR'S OTHER FILINGS: every Form 8-K and 6-K filed from "
               f"{self.current_reports_from or 'UNAVAILABLE'} to the analysis date, the 10-Qs since the annual "
               f"report, and the latest proxy statement (DEF 14A) -- oldest first, each document whole ==="]
        for report in self.current_reports:
            out.append(f"--- {report.summary_line(analysis_date)} ---")
            if not report.exhibits_listed:
                out.append("[Its index could not be read: its exhibits are UNAVAILABLE, its own text follows.]")
            for k, doc in enumerate(report.documents, 1):
                head = f"[{report.document_name()}, document {k} of {len(report.documents)}: {doc.kind}]"
                if not (doc.read and doc.text):
                    out.append(f"{head} UNAVAILABLE (it could not be read)")
                    continue
                sents = _sentences(doc.text)
                counted = [s for s in sents if len(s) >= _MIN_SENTENCE]
                seen = [s for s in counted if s in first_printed]
                if counted and len(seen) / len(counted) >= REPEAT_SHARE:
                    source = Counter(first_printed[s] for s in seen).most_common(1)[0][0]
                    new = [s for s in sents if s not in first_printed]
                    out.append(f"{head} A copy: {len(seen)} of its {len(counted)} sentences are in the {source}. "
                               + ("Its sentences not printed above:" if new else "Nothing in it is not printed above."))
                    if new:
                        out.append(" ".join(new))
                else:
                    out.append(head)
                    out.append(doc.text)
                printed(doc.text, f"{report.document_name()} ({doc.kind})")
        return "\n".join(out)

    def document_text(self, analysis_date: Optional[str]) -> str:
        """Everything the dossier prints between the filing markers: the
        annual filing whole, then the current reports. The forensic auditor is
        sent the same text, so both read one cached system prompt."""
        reports = self.current_reports_text(analysis_date)
        return "\n\n".join(part for part in (self.full_text, reports) if part)

    def read_documents(self) -> List[Dict[str, Any]]:
        """What the analysis read, for run_manifest.json: each document's form,
        filing date, accession, URL, length and the SHA-256 of its text."""
        def entry(form: Optional[str], filed: Optional[str], accession: Optional[str], url: Optional[str],
                  text: str, kind: Optional[str] = None) -> Dict[str, Any]:
            return {"form": form, "filed": filed, "accession": accession, "document": kind, "url": url,
                    "chars": len(text), "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}
        out = [entry(self.form_type, self.filed_date, self.accession, self.source_url, self.full_text)] \
            if self.full_text else []
        return out + [entry(r.form, r.filed, r.accession, d.url, d.text, d.kind)
                      for r in self.current_reports for d in r.documents if d.read]

_RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def _get_with_one_retry(url: str, headers: Dict[str, str], timeouts: Tuple[int, int],
                        what: str) -> Optional[requests.Response]:
    """A 200 answer, or None. A timeout, a connection error or a busy server
    (429, 5xx) is asked once more with the longer timeout; any other answer
    is taken as given. Nothing here is cached: a filing read is asked again
    on the next run, and an unread one is said so in the text."""
    last: Any = None
    for timeout in timeouts:
        try:
            _RATE_LIMITER.wait()
            res = http_breaker.get(url, headers=headers, timeout=timeout)
        except Exception as exc:
            last = exc
            continue
        if res.status_code == 200:
            return res
        last = f"HTTP {res.status_code}"
        if res.status_code not in _RETRYABLE_STATUS:
            break
    logger.warning(f"{what}: {last}")
    return None


class SECTextFetcher:
    """Institutional-grade SEC EDGAR Form 10-K / 20-F / 8-K text and material contract fetcher."""

    @property
    def headers(self) -> Dict[str, str]:
        """Read at each request, so a missing SEC contact fails that request
        (and is logged there) rather than the construction of the fetcher."""
        return sec_headers()

    def fetch_recent_submissions(self, ticker: str) -> Optional[Dict[str, Any]]:
        """Fetch list of recent filing submission accession numbers for a ticker from SEC EDGAR.

        Kept for this fetcher's lifetime once fetched, so the filing and the
        issuer's names (issuer_names) are read from one request."""
        memo: Dict[str, Dict[str, Any]] = self.__dict__.setdefault("_submissions", {})
        if ticker.upper() in memo:
            return memo[ticker.upper()]
        cik = get_cik_for_ticker(ticker)
        if not cik:
            return None

        url = f"https://data.sec.gov/submissions/CIK{cik}.json"
        try:
            res = http_breaker.get(url, headers=self.headers, timeout=10)
            if res.status_code == 200:
                memo[ticker.upper()] = res.json()
                return memo[ticker.upper()]
        except Exception as e:
            logger.warning(f"Failed fetching SEC submissions for {ticker}: {e}")
        return None

    def filing_columns(self, ticker: str, as_of_date: Optional[str] = None,
                       forms: Optional[Tuple[str, ...]] = None) -> Dict[str, List[Any]]:
        """The submissions' filing columns (form, filingDate, reportDate,
        accessionNumber, primaryDocument, items ...), newest first.

        SEC lists a filer's latest 1,000 filings under "recent" and the older
        ones on pages of their own. Those pages are read too, oldest last,
        until the columns reach back to as_of_date -- or, given `forms`, until
        they hold a filing of one of those forms filed on or before it.

        2026-10-08: Huntington Ingalls files so often that its "recent" began
        in August 2021, and its 10-K of February 2021 was not found. Reaching
        the date was not enough either: Microsoft's "recent" -- insiders' Form
        4s, mostly -- began in August 2020, after its 10-K of July 2020, and
        JPMorgan's ran through note prospectuses back to the day before
        2021-02-11 and no further, so neither had an annual report at that
        date. A reader that wants a form passes it."""
        sub = self.fetch_recent_submissions(ticker) or {}
        filings = sub.get("filings") or {}
        recent = filings.get("recent") or {}

        def reached(cols: Dict[str, Any]) -> bool:
            dates = cols.get("filingDate") or []
            if forms is None:
                return bool(dates) and min(dates) <= str(as_of_date)
            return any(f in forms and d and d <= str(as_of_date)
                       for f, d in zip(cols.get("form") or [], dates))

        if not as_of_date or not (recent.get("filingDate") or []) or reached(recent):
            return recent
        columns = {k: list(v) for k, v in recent.items() if isinstance(v, list)}
        pages: Dict[str, Any] = self.__dict__.setdefault("_older_pages", {})
        for page in filings.get("files") or []:
            name = page.get("name")
            if not name:
                continue
            if name not in pages:
                try:
                    res = http_breaker.get(f"https://data.sec.gov/submissions/{name}", headers=self.headers, timeout=15)
                    pages[name] = res.json() if res.status_code == 200 else None
                except Exception as e:
                    logger.warning(f"Failed fetching SEC submissions page {name}: {e}")
                    pages[name] = None
            older = pages[name]
            if not older:
                break                          # a gap: nothing older is read past it
            n = len(older.get("filingDate") or [])
            for key in columns:
                columns[key].extend(older.get(key) or [""] * n)
            if reached(older):
                break
        return columns

    def latest_earnings_release_outlook(self, ticker: str, as_of_date: str,
                                        max_age_days: int = 120) -> Optional[Dict[str, Any]]:
        """The outlook passage of the company's latest earnings release -- a
        Form 8-K under Item 2.02, its exhibit 99 -- filed on or before
        as_of_date and at most `max_age_days` before it: {"filed",
        "accession", "unread", "excerpt"}, the excerpt verbatim or None when the
        release gives no outlook with a per-share figure -- or could not be read
        ("unread"). None when there is no such
        release (2026-10-07, for Factor 14: management's own guidance is
        evidence for the next three years' growth, which a trailing rate is
        not)."""
        earliest = (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=max_age_days)).strftime("%Y-%m-%d")
        recent = self.filing_columns(ticker, earliest)     # back to the oldest release that may count
        cik = get_cik_for_ticker(ticker)
        if not recent or not cik:
            return None
        forms, items = recent.get("form", []), recent.get("items", [])
        dates, accs = recent.get("filingDate", []), recent.get("accessionNumber", [])
        for idx, form in enumerate(forms):
            filed = dates[idx] if idx < len(dates) else ""
            if form != "8-K" or not filed or filed > as_of_date or filed < earliest:
                continue
            if "2.02" not in (items[idx] if idx < len(items) else ""):
                continue
            text = self._fetch_filing_exhibits(int(cik), accs[idx].replace("-", ""))
            # An unread release is not a release without an outlook (2026-10-25).
            return {"filed": filed, "accession": accs[idx], "unread": text is None,
                    "excerpt": _outlook_excerpt(text) if text is not None else None}
        return None

    def current_reports(self, ticker: str, as_of_date: str, window_days: int = CURRENT_REPORT_WINDOW_DAYS,
                        annual_period_end: Optional[str] = None, annual_filed: Optional[str] = None
                        ) -> Tuple[List[CurrentReport], str, Optional[str], str]:
        """(reports, provenance, note, first day) -- every Form 8-K, 8-K/A,
        6-K and 6-K/A FILED within `window_days` up to and including
        as_of_date, oldest first: the report's own text and, for an 8-K, its
        exhibits 99; for a 6-K, every exhibit. With them, in the same window,
        each 10-Q for a period that ended after `annual_period_end` (the annual
        report the dossier prints; failing a period, filed after
        `annual_filed`) and the latest proxy statement (DEF 14A), each its own
        text. Each document whole.

        The filing date is EDGAR's, the day the filing was accepted; nothing
        filed after as_of_date is read, an amendment included. An empty list
        with SEC_EDGAR_CURRENT_REPORTS is a finding (none was filed);
        UNAVAILABLE says why nothing could be read."""
        start = (date.fromisoformat(as_of_date[:10]) - timedelta(days=window_days)).isoformat()
        end = as_of_date[:10]
        cik = get_cik_for_ticker(ticker)
        if not cik:
            return [], PROVENANCE_UNAVAILABLE, "not an SEC registrant, so it files no Form 8-K or 6-K", start
        cols = self.filing_columns(ticker, start)
        if not cols.get("form"):
            return [], PROVENANCE_UNAVAILABLE, "SEC's list of the company's filings could not be read", start

        def col(key: str, i: int) -> str:
            values = cols.get(key) or []
            return str(values[i] or "") if i < len(values) else ""

        def superseded(i: int) -> bool:
            """A 10-Q for a period the annual report already covers."""
            period = col("reportDate", i)
            if annual_period_end and period:
                return period <= annual_period_end
            return bool(annual_filed) and col("filingDate", i) <= str(annual_filed)

        chosen = [i for i in range(len(cols["form"]))
                  if start <= col("filingDate", i) <= end and (
                      col("form", i) in CURRENT_REPORT_FORMS
                      or (col("form", i) in QUARTERLY_REPORT_FORMS and not superseded(i)))]
        proxies = [i for i in range(len(cols["form"]))
                   if col("form", i) == PROXY_FORM and start <= col("filingDate", i) <= end]
        if proxies:
            chosen.append(max(proxies, key=lambda i: (col("filingDate", i), col("accessionNumber", i))))
        reports = []
        for i in chosen:
            form, filed, accession = col("form", i), col("filingDate", i), col("accessionNumber", i)
            folder = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}"
            documents, listed = self._current_report_documents(folder, accession, col("primaryDocument", i), form)
            reports.append(CurrentReport(
                form=form, filed=filed, report_date=col("reportDate", i) or None,
                items=[x.strip() for x in col("items", i).split(",") if x.strip()], accession=accession,
                index_url=f"{folder}/{accession}-index.htm", documents=documents, exhibits_listed=listed))
        reports.sort(key=lambda r: (r.filed, r.accession))
        return reports, PROVENANCE_SEC_CURRENT_REPORTS, None, start

    def _filing_index(self, folder: str, accession: str) -> Optional[List[Dict[str, Any]]]:
        """The documents a filing's index lists; None when it could not be read.

        A slow or refused answer is asked once more, with longer to answer
        (2026-10-17): the index of one 8-K timed out on two runs in a row and
        read in half a second minutes later, and every step that reads the
        filing then saw "[Its index could not be read ...]" -- a different
        prompt, so none of them replayed its cached answer."""
        res = _get_with_one_retry(f"{folder}/index.json", self.headers, (15, 45),
                                  f"Could not list the documents of {accession}")
        if res is None:
            return None
        try:
            return res.json().get("directory", {}).get("item", [])
        except ValueError as exc:
            logger.warning(f"Could not list the documents of {accession}: {exc}")
            return None

    def _current_report_documents(self, folder: str, accession: str, primary: str, form: str
                                  ) -> Tuple[List[CurrentReportDocument], bool]:
        """The report's own document, then its exhibits in the filing's order
        (see _EX99_NAME); False when the filing's index could not be read."""
        names: List[str] = [primary] if primary else []
        listed = True
        if form in QUARTERLY_REPORT_FORMS or form == PROXY_FORM:
            items: Optional[List[Dict[str, Any]]] = []       # its own text only
        else:
            items = self._filing_index(folder, accession)
        if items is None:
            listed = False
        else:
            for it in items:
                name = str(it.get("name") or "")
                if (name == primary or not name.lower().endswith((".htm", ".html", ".txt"))
                        or name.startswith(accession) or "-index" in name or _XBRL_VIEW.match(name)):
                    continue
                if form.startswith("6-K") or _EX99_NAME.search(name):
                    names.append(name)
        memo: Dict[str, str] = self.__dict__.setdefault("_report_documents", {})
        documents = []
        for name in names:
            url = f"{folder}/{name}"
            if url not in memo:
                res = _get_with_one_retry(url, self.headers, (30, 60), f"Could not read {url}")
                if res is not None:
                    memo[url] = self._strip_html(res.text).strip()
            text = memo.get(url)
            kind_match = _DOC_KIND.match(text or "")
            kind = form if name == primary else (kind_match.group(1) if kind_match else "exhibit")
            documents.append(CurrentReportDocument(name=name, kind=kind, url=url, text=text or "", read=text is not None))
        return documents, listed

    def issuer_names(self, ticker: str) -> List[str]:
        """The filer's present name and every former one SEC records -- a
        2019 filing of Meta Platforms calls it Facebook."""
        sub = self.fetch_recent_submissions(ticker) or {}
        names = [sub.get("name")] + [f.get("name") for f in sub.get("formerNames") or [] if isinstance(f, dict)]
        return list(dict.fromkeys(n.strip() for n in names if isinstance(n, str) and n.strip()))

    def fetch_structured_filing_sections(
        self, ticker: str, as_of_year: Optional[int] = None, as_of_date: Optional[str] = None
    ) -> SECFilingSections:
        """
        Structured Form 10-K / 20-F / 40-F / prospectus sections (Items 1, 1A,
        7, 15), read from the latest filing made ON OR BEFORE `as_of_date`.

        Real filing text or nothing. Until 2026-09-26 two things stood behind a
        failed fetch. For the six course case studies it was
        CASE_STUDY_SEC_CORPORA: hand-written ~800-character paraphrases of each
        company's filing, with typed-in figures, served as though they were the
        filing -- and three of the six paraphrased a fiscal year that had not
        closed on their own case's analysis date. For every other ticker it was
        a set of one-line placeholders per Item, plus a placeholder 8-K and
        Form 4 line, that read as filing sections without saying anything. Both
        are gone. A fetch that produces no real filing now returns this same
        structure with every section empty and
        `filing_provenance == "UNAVAILABLE"`, identically for every ticker.

        The date filter is not optional. Without `as_of_date` the live path takes
        the LATEST filing, which for a 2021 analysis of Lockheed returned the
        FY2025 10-K -- four years of look-ahead. Every historical caller must
        pass one.

        `as_of_year` is accepted for signature compatibility and ignored: the
        fiscal year of a filing that was not found is unknown, not the year
        the caller asked about.
        """
        # Real EDGAR filing text, point-in-time.
        raw_live = self._fetch_live_sec_text(ticker, as_of_date=as_of_date)
        if raw_live:
            # Whole sections (caps={}): nothing a step reads is cut (user decision 2026-10-12).
            parsed = self._parse_sec_items(raw_live, ticker, caps={})
            # Accepted only if the parse produced a genuine business section.
            # Every Item heading also appears in the table of contents, and a
            # parse that captured only that line is not a business description.
            if len(parsed.item_1_business or "") > 2000:
                parsed.issuer_names = self.issuer_names(ticker)
                parsed.contract_type_disclosures = contract_type_disclosures(raw_live)
                # The filing _fetch_live_sec_text just read: latest_filing keeps
                # it for the process (_FILING_MEMO), so this is not a second fetch.
                filing = self.latest_filing(ticker, as_of_date) or {}
                parsed.form_type = filing.get("form") or None
                parsed.filed_date = filing.get("filed") or None
                parsed.period_end = filing.get("period") or None
                parsed.source_url = filing.get("url") or None
                parsed.accession = filing.get("accession") or None
                return parsed
            logger.info("%s: filing text on or before %s parsed to no usable Item 1; "
                        "sections UNAVAILABLE", ticker.upper(), as_of_date)

        # Nothing real was obtained: empty sections, labelled as such. The
        # dossier treats a short Item 1 as "no SEC filing" and tries the
        # foreign-filing fetcher next, which is the correct next source.
        return SECFilingSections(
            ticker=ticker.upper(),
            filing_provenance=PROVENANCE_UNAVAILABLE,
        )

    def _fetch_filing_exhibits(self, cik: int, acc_no: str, limit: int = 3) -> Optional[str]:
        """Text of a filing's largest EX-99 exhibits, concatenated; "" when it
        has none, None when its index or one of those exhibits could not be read
        after one retry (2026-10-25: an unread exhibit used to read as an absent
        one, and a 40-F's 17,000-character cover page then stood in for the
        whole report).

        A 40-F is a WRAPPER. Canadian issuers file a short cover document that
        incorporates the Annual Information Form, the MD&A and the financial
        statements BY REFERENCE, as exhibits 99.1/99.2/99.3. Cameco's 2018 40-F
        primary document is 17,447 characters and contains not one Item heading;
        its real content is a 1.46 MB AIF and a 1.13 MB MD&A sitting beside it.
        Parsing only the primary document is why a 40-F filer looked like it had
        no filing text at all.

        Largest-first, capped, because the exhibit list also carries XBRL
        artefacts and R-files that are not prose.
        """
        idx = _get_with_one_retry(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc_no}/index.json",
                                  self.headers, (15, 45), f"Could not list exhibits for {cik}/{acc_no}")
        if idx is None:
            return None
        try:
            items = idx.json().get("directory", {}).get("item", [])
        except ValueError as e:
            logger.warning(f"Could not list exhibits for {cik}/{acc_no}: {e}")
            return None

        candidates = [
            it for it in items
            if re.search(r"ex99", it.get("name", ""), re.I) and it.get("name", "").lower().endswith((".htm", ".html"))
        ]
        candidates.sort(key=lambda it: -int(it.get("size") or 0))

        chunks = []
        for it in candidates[:limit]:
            res = _get_with_one_retry(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc_no}/{it['name']}",
                                      self.headers, (20, 60), f"Could not read exhibit {it.get('name')} of {acc_no}")
            if res is None:
                return None          # a report missing its AIF or MD&A is not the report
            chunks.append(self._strip_html(res.text))
        return " ".join(chunks)

    @staticmethod
    def _strip_html(text: str) -> str:
        # An inline-XBRL document opens with a hidden <ix:header> of tagged facts
        # ("20-F 0001843586 FY false true 0.05 ifrs-full:IssuedCapitalMember ...");
        # it is not filing prose and is dropped before the tags are.
        clean = re.sub(r"<ix:header>.*?</ix:header>", " ", text, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r"<style[^>]*>.*?</style>", " ", clean, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r"<script[^>]*>.*?</script>", " ", clean, flags=re.DOTALL | re.IGNORECASE)
        clean = re.sub(r"<[^>]+>", " ", clean)
        clean = re.sub(r"&#\d+;", " ", clean)
        clean = re.sub(r"&[a-z]+;", " ", clean)
        return re.sub(r"\s+", " ", clean)

    # An annual report is the first choice. A company that has not filed one yet
    # is not a company without filings: its IPO prospectus carries the same
    # material -- business description, risk factors, and the market-opportunity
    # section that annual reports usually lack. Oatly is the case that surfaced
    # this. Analysed at 2021-08-21, three months after its May 2021 IPO, it had
    # filed no 10-K, 20-F or 40-F at all, so this method returned None and the
    # step fell through to a 706-character hand-written fixture. What it HAD
    # filed on/before that date was a 424B4 prospectus and two F-1/A amendments,
    # which is where Homm's own figures for that case come from ("909 Millionen
    # Tonnen Milch von 278 Millionen Milchkuehen", "17 Milliarden USD" of
    # milk-alternative retail value against "120 Milliarden USD" of dairy).
    #
    # The prospectus is tried only AFTER the annual forms, so a company with a
    # real annual report is unaffected, and the same as_of_date filter applies.
    # ORIGINALS FIRST (2026-10-15). An amendment used to count as the annual
    # report, so a later 10-K/A displaced the report itself: Energy Fuels' at
    # 2019-12-01 was a 10-K/A of 2019-03-14 with no Item 1 at all, and the
    # company read as having no filing. An amendment is now read only when no
    # original annual report was filed by the date. A 10-KT is the annual
    # report for a changed fiscal year: L3Harris filed one on 2020-02-28, and
    # without it a 2021-02-11 read fell back to its 10-K of August 2019.
    ANNUAL_FORMS = ("10-K", "20-F", "40-F", "10-KT")
    ANNUAL_AMENDMENTS = ("10-K/A", "20-F/A", "40-F/A", "10-KT/A")
    PROSPECTUS_FORMS = ("424B4", "424B3", "424B1", "F-1/A", "F-1", "S-1/A", "S-1")

    def _fetch_live_sec_text(self, ticker: str, as_of_date: Optional[str] = None) -> Optional[str]:
        """Raw text of the latest annual report -- or, failing that, prospectus --
        FILED ON OR BEFORE `as_of_date`.

        POINT-IN-TIME (added 2026-09-01). This used to take the most recent
        filing unconditionally. Verified against real data: asking for Lockheed
        at a 2021 as-of date returned `lmt-20251231`, the FY2025 10-K -- four
        years of look-ahead handed straight to the reasoning layer. That is
        strictly worse than having no filing text at all, so the date filter is
        a precondition of using this path for anything scored, not a refinement.

        A filing with no recorded `filingDate` is skipped rather than assumed
        safe, matching the same rule the XBRL point-in-time extractor uses.
        """
        filing = self.latest_filing(ticker, as_of_date)
        return filing["text"] if filing else None

    def latest_filing(self, ticker: str, as_of_date: Optional[str] = None) -> Optional[Dict[str, str]]:
        """The filing _fetch_live_sec_text reads, with what it is: {"form",
        "filed", "accession", "text"}. Kept for the process (_FILING_MEMO): the
        dossier and peer discovery read the same filing, up to a megabyte of
        text. A failed fetch is not kept."""
        key = (ticker.upper(), as_of_date)
        if key in _FILING_MEMO:
            return _FILING_MEMO[key]
        recent = self.filing_columns(ticker, as_of_date, forms=self.ANNUAL_FORMS + self.ANNUAL_AMENDMENTS)
        if not recent:
            return None
        forms = recent.get("form", [])
        acc_nums = recent.get("accessionNumber", [])
        filed_dates = recent.get("filingDate", [])

        # Annual reports first, then their amendments, and only if neither
        # exists on/before the date the prospectus, so neither fallback ever
        # displaces a real annual report.
        for accepted in (self.ANNUAL_FORMS, self.ANNUAL_AMENDMENTS, self.PROSPECTUS_FORMS):
            found, unread = self._first_matching_filing(ticker, recent, forms, acc_nums,
                                                        filed_dates, accepted, as_of_date)
            if unread:
                # NOTHING STANDS IN FOR AN UNREAD REPORT (2026-10-25). The latest
                # report on or before the date exists and could not be read after
                # one retry, so its text is UNAVAILABLE for this run (and not
                # kept). It used to fall through to the report before it: a
                # timeout on Cameco's FY2018 40-F made a run read the FY2017 one,
                # filed 613 days before the date, and call itself COMPLETE.
                logger.warning("%s: %s -- its text is UNAVAILABLE; no older report is read in its place",
                               ticker.upper(), unread)
                return None
            if found:
                _FILING_MEMO[key] = found
                while len(_FILING_MEMO) > _FILING_MEMO_SIZE:
                    _FILING_MEMO.popitem(last=False)
                return found
        return None

    def _first_matching_filing(self, ticker, recent, forms, acc_nums, filed_dates, accepted_forms,
                               as_of_date) -> Tuple[Optional[Dict[str, str]], Optional[str]]:
        """(the newest filing of `accepted_forms` on or before the date, None)
        -- or (None, why) when that filing could not be read, or (None, None)
        when there is none. Only the newest is ever read: an older report is a
        different document, not a fallback (2026-10-25)."""
        for idx, form in enumerate(forms):
            filed = filed_dates[idx] if idx < len(filed_dates) else ""
            if as_of_date and (not filed or filed > as_of_date):
                continue
            if form not in accepted_forms:
                continue
            what = f"the {form} filed {filed}"
            acc_no = acc_nums[idx].replace("-", "")
            doc_name = recent.get("primaryDocument", [""])[idx]
            cik = get_cik_for_ticker(ticker)
            if not (cik and acc_no and doc_name):
                return None, f"{what} names no document to read"
            doc_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_no}/{doc_name}"
            res = _get_with_one_retry(doc_url, self.headers, (20, 60), f"Could not read {what} ({doc_url})")
            if res is None:
                return None, f"{what} could not be read"
            text = res.text
            # A 40-F/20-F wrapper carries no Item headings of its
            # own; its content is incorporated by reference. When
            # the primary document is thin, follow the exhibits.
            periods = recent.get("reportDate", [])
            meta = {"form": form, "filed": filed, "accession": acc_nums[idx], "url": doc_url,
                    "period": (periods[idx] if idx < len(periods) else "") or ""}
            if form in ("40-F", "20-F") and len(self._strip_html(text)) < 60000:
                ex = self._fetch_filing_exhibits(int(cik), acc_no)
                if ex is None:
                    return None, f"the exhibits of {what}, which carry its content, could not be read"
                if len(ex) > len(self._strip_html(text)):
                    # The text is the exhibits', so the URL is the filing's folder.
                    folder = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_no}/"
                    return {**meta, "url": folder, "text": ex}, None
            # Strip HTML and normalize whitespace
            clean_text = re.sub(r"<ix:header>.*?</ix:header>", " ", text, flags=re.DOTALL | re.IGNORECASE)
            clean_text = re.sub(r"<style[^>]*>.*?</style>", " ", clean_text, flags=re.DOTALL | re.IGNORECASE)
            clean_text = re.sub(r"<script[^>]*>.*?</script>", " ", clean_text, flags=re.DOTALL | re.IGNORECASE)
            clean_text = re.sub(r"<[^>]+>", " ", clean_text)
            clean_text = re.sub(r"&#\d+;", " ", clean_text)
            clean_text = re.sub(r"&[a-z]+;", " ", clean_text)
            clean_text = re.sub(r"\s+", " ", clean_text)
            return {**meta, "text": clean_text}, None
        return None, None

    def _parse_sec_items(self, raw_text: str, ticker: str,
                         caps: Optional[Dict[str, int]] = None) -> SECFilingSections:
        """Parse raw filing text into Item 1, Item 1A, Item 7, and Item 15 sections.

        A section that ends at the next heading is cut to `caps` (SECTION_CAPS
        when None; pass {} for whole sections, as scripts/measure_filing_truncation.py
        does). A section found by content has no end heading and is a fixed
        window from where it starts; `caps` does not apply to it."""
        caps = SECTION_CAPS if caps is None else caps
        # LONGEST-SPAN SELECTION (fixed 2026-09-01). Every one of these headings
        # appears at least twice in a 10-K -- once in the table of contents and
        # once at the real section -- and `.*?` is non-greedy, so re.search
        # matched the TOC pair every time. Measured on Lockheed's real filing:
        # Item 1 came back as 19 characters, Item 1A as 25. The reasoning layer
        # was being handed a table-of-contents line and told it was the business
        # description.
        #
        # Taking the LONGEST match instead picks the body: a real Item 1 runs to
        # thousands of characters, its TOC entry to a few dozen.
        def _longest(pattern: str, section: str) -> str:
            best = ""
            for m in re.finditer(pattern, raw_text, re.IGNORECASE | re.DOTALL):
                if len(m.group(1)) > len(best):
                    best = m.group(1)
            cap = caps.get(section)
            return best[:cap] if cap is not None else best

        def _region(pattern: str, cap: int) -> str:
            """Last occurrence that still has a full section's worth of text after it.

            Taking the plain last match put CCJ's MD&A 40 characters from the end
            of an 847,000-character document. Taking the first match lands in the
            table of contents. This wants the last real one. Used by both the
            foreign-annual-report branch and the prospectus branch below.
            """
            best = ""
            for m in re.finditer(pattern, raw_text, re.IGNORECASE):
                chunk = raw_text[m.start():m.start() + cap]
                if len(chunk) >= min(cap, 2000):
                    best = chunk
            return best

        # 10-K item scheme (domestic filers).
        # "Items 1 and 2. Business and Properties" is the heading of many mining
        # and real-estate filers, "Item 1. Description of Business" of others,
        # and a heading set in small capitals can reach the text with its last
        # letter split off ("RISK FACTOR S"). Ur-Energy's 10-K of 2019-03-01 has
        # the first and the last, Energy Fuels' of 2019-03-12 the second; both
        # parsed to no section at all until 2026-10-15, so the whole filing was
        # dropped.
        item1 = _longest(r"(items?\s+1(?:\s*(?:and|&)\s*2)?\.?\s+(?:description\s+of\s+(?:the\s+)?)?business.*?)"
                         r"(?=item\s+1a\.?\s+risk)", "item_1")
        item1a = _longest(r"(item\s+1a\.?\s+risk\s+factor\s?s.*?)(?=item\s+1b\.|item\s+2\.)", "item_1a")
        item7 = _longest(r"(item\s+7\.?\s+management.*?discussion.*?)(?=item\s+7a\.|item\s+8\.)", "item_7")
        item15 = _longest(r"(item\s+15\.?\s+exhibits.*?)(?=signat|item\s+16)", "item_15")

        # 20-F / 40-F item scheme (foreign private issuers) -- a completely
        # different numbering, which the 10-K patterns above cannot match.
        # Without this, OTLY (20-F) and CCJ (40-F) parsed to nothing. Two of the
        # six calibration cases are foreign filers, so this is the common case
        # here, not an edge case.
        if not item1:
            item1 = _longest(r"(item\s+4\.?\s+information\s+on\s+the\s+company.*?)(?=item\s+4a\.|item\s+5\.)", "item_1")
        if not item1a:
            item1a = _longest(r"(item\s+3\.?\s*d?\.?\s*risk\s+factors.*?)(?=item\s+4\.)", "item_1a")
        if not item7:
            item7 = _longest(r"(item\s+5\.?\s+operating\s+and\s+financial\s+review.*?)(?=item\s+6\.)", "item_7")
        if not item15:
            item15 = _longest(r"(item\s+19\.?\s+exhibits.*?)(?=signat)", "item_15")

        # FOREIGN ANNUAL REPORTS (Canadian AIF, and 20-F exhibits) are a
        # different genre: they carry no SEC "Item" headings at all. Cameco's
        # 2018 AIF has one occurrence of "risk factors" -- inside an audit-
        # committee charter -- and none of "description of the business". Trying
        # to force it into the 10-K item scheme produced empty sections, so
        # instead the real regions are found by CONTENT and labelled for what
        # they are. Nothing here claims to be an SEC Item it is not.
        if not (item1 or item1a or item7):
            is_foreign_report = re.search(r"annual information form|20-F|40-F", raw_text[:4000], re.I)
            if is_foreign_report:
                item1 = ("[FOREIGN ANNUAL REPORT -- Canadian AIF / 20-F exhibit text, NOT an SEC Item 1. "
                         "Business overview section:] " + raw_text[:15000])
                item1a = _region(r"risk\s+factors", 15000)
                item7 = _region(r"management.s\s+discussion\s+and\s+analysis|results\s+of\s+operations", 20000)
                item15 = _region(r"material\s+contracts", 10000)

        # A PROSPECTUS (424B4 / F-1 / S-1) is a third genre. It has no SEC "Item"
        # headings at all -- its sections are "Business", "Risk Factors" and
        # "Management's Discussion and Analysis" as plain titles -- so both
        # schemes above return nothing for it. This is not a rare shape: a
        # company analysed before its first annual report has only a prospectus,
        # which is Oatly's position at 2021-08-21, three months after its IPO.
        #
        # The prospectus is also the RICHER document for this engine's purposes.
        # Its market-opportunity section carries figures an annual report
        # usually omits -- Oatly's carries "$18 billion in 2020 according to
        # Euromonitor, representing approximately 3% of the global dairy" market
        # "worth approximately $600 billion", which is the same evidence Homm
        # works from in that case study.
        if not any((item1, item1a, item7)):
            is_prospectus = re.search(r"424b|prospectus\s+summary|initial\s+public\s+offering",
                                      raw_text[:20000], re.I)
            if is_prospectus:
                # Anchor on the LAST standalone "BUSINESS" heading, not on the
                # first occurrence of the word: a prospectus says "business"
                # hundreds of times in prose, and the longest span starting at
                # one of those landed inside the MD&A's gross-margin discussion.
                # The real Business section is where the market-opportunity
                # figures live ("Market Opportunity" is a subsection of it).
                item1 = _region(r"business\s+our\s+(?:mission|market|purpose|company)", 15000) or \
                        _region(r"our\s+market\s+opportunity", 15000) or \
                        _longest(r"(prospectus\s+summary.{200,}?)(?=risk\s+factors)", "item_1")
                item1a = _longest(r"(risk\s+factors.{200,}?)(?=use\s+of\s+proceeds|special\s+note)", "item_1a")
                item7 = _longest(r"(management.s\s+discussion\s+and\s+analysis.{200,}?)"
                                 r"(?=quantitative\s+and\s+qualitative|business\s)", "item_7")
                if item1:
                    item1 = ("[IPO PROSPECTUS (424B4/F-1), NOT an SEC Item 1 -- this company had filed no "
                             "annual report on or before the analysis date. Business and market-opportunity "
                             "section:] " + item1)
                if item1a:
                    item1a = "[IPO PROSPECTUS risk factors, NOT an SEC Item 1A:] " + item1a

        # NO raw-text fallback. This used to be `raw_text[:8000]`, which for a
        # 20-F handed back the filing's XBRL header -- " 20-F 0001843586 FY false
        # true 0.05 ... ifrs-full:IssuedCapitalMember" -- as the business
        # description. That junk is 8000 characters long, so it sailed past the
        # caller's length check and BEAT the hand-written corpus. An empty
        # section is the honest result of a failed parse, and lets the caller
        # fall back correctly.

        # The header names no form type: this text may be a 10-K, a 20-F/40-F
        # exhibit or an IPO prospectus, and each section above already says
        # which. Form 8-K and Form 4 are not fetched by this parser, so those
        # lists stay empty rather than carrying a placeholder line per ticker.
        full = f"=== SEC FILING TEXT FOR {ticker} ===\n\n{item1}\n\n{item1a}\n\n{item7}\n\n{item15}"

        return SECFilingSections(
            ticker=ticker.upper(),
            item_1_business=item1,
            item_1a_risk_factors=item1a,
            item_7_mda=item7,
            item_15_material_contracts=item15,
            # The WHOLE filing text, not the sections joined: the notes, the statements and
            # everything between the Items are filing text a step may need (2026-10-12).
            full_text=raw_text,
            filing_provenance=PROVENANCE_SEC_FILING_TEXT,
        )
