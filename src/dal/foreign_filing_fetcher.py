"""Annual reports for companies SEC does not cover.

WHY THIS EXISTS
`SECTextFetcher` needs a CIK. Stroeer (SAX.DE) and Media & Games Invest
(M8G.DE) have none -- they are German/Maltese listed and file nothing with SEC
-- so every step that reads Item 1 / Item 1A / Item 7 gets a 79-character stub
for them. That is two of the six calibration cases, and the same two that score
worst on grounding.

This is a different problem from Oatly's, which looked identical and was not.
Oatly HAS a CIK and files with SEC; it simply had no annual report on its
analysis date, and following its IPO prospectus fixed that (sec_text_fetcher).

WHAT IS ACTUALLY REACHABLE, MEASURED RATHER THAN ASSUMED
The spec that preceded this file recommended parsing the company's IR archive
index. That turned out to be wrong for one of the two companies, so the sources
below are the ones that were tested:

  investors.verve.com    WORKS. Verve is MGI renamed. The financial-reports
  (M8G.DE)               archive is server-rendered WordPress: 18 PDF links in
                         the raw HTML, filenames carrying the reporting period
                         end date. The FY2020 year-end report fetches as a real
                         6.5 MB PDF from the wp-content upload path, and that
                         path carries the upload month, which is a real
                         publication date.

  ir.stroeer.com         DOES NOT WORK. A SvelteKit single-page app: the raw
  (SAX.DE)               HTML is a 2.5 KB shell with zero PDF links and no
                         discoverable API. Rendering it needs a browser engine.

  hauptversammlung.de    Carries only the current year (Stroeer_GB25.pdf exists,
                         GB18/19/20/21 do not).

  bundesanzeiger.de      Responds 200 but its search is a Wicket form needing
                         session tokens; a plain query returns zero hits.

  financialfilings.com   403.

  Wayback                The closest snapshot to 2019-05-28 is from 2021-12 --
                         two and a half years of look-ahead -- and it is a
                         snapshot of the same SPA shell.

So there is no single mechanism that covers both companies, and pretending
otherwise would produce a fetcher that silently returns nothing for half its
inputs. Five are supported instead -- a local corpus, the ESEF register, a
document this cache already resolved, a crawl of the issuer's own site, and web
search, tried in that order until one produces an ANNUAL report -- and a
company none of them can serve gets an honest None.

Each rung must produce an annual report to stop the ladder. "Some document"
does not count: MGI's archive index returns investor presentations, and
stopping on those meant the crawl holding the real report never ran.

WHO THE ISSUER IS (2026-10-07)
The register is keyed by the issuer's LEI, and a filing is the issuer's only
when it comes from the issuer's own domain. Both used to be typed in for the
two calibration cases this fetcher was built for -- Stroeer's LEI, each one's
domains, and a registered PDF for MGI -- so no other European company had a
register, a crawl or an issuer check at all. They are looked up now, for any
company (issuer_lei, issuer_sites):

  the LEI      from GLEIF, the global LEI register, by the legal name the
               market-data profile gives. Only an exact match counts.
  the domains  from the company's own website and the hosts of the same name
               its home page links to: www.stroeer.de links to ir.stroeer.com,
               verve.com to investors.verve.com.

A company whose profile gives no name or website gets neither, and the rungs
that need them do not run. Yahoo no longer knows M8G.DE (2026-10-07: "Quote
not found"); since 2026-10-12 the M8G:XETR listing is read under VRV.DE, its
symbol since 2025-05-12 (listings.SYMBOL_CHANGES), so MGI has a profile again,
and a document resolved under M8G.DE is found under either symbol.

THE DATE RULE
A document is usable only when its PUBLICATION date is known and is on or before
`as_of_date`. Not its reporting period end -- a FY2020 report is published in
early 2021, so gating on the period end would hand a January-2021 analysis a
report that did not exist yet. That is the look-ahead bug this repository has
already shipped once, in the discovery service, labelled "(Point-in-Time)".
A document whose publication date cannot be established is skipped.

THE CONTENT RULE
A filename and a date say what a PDF claims to be. Every candidate is opened
and read before it is allowed to compete: it must carry enough text to be a
report, it must mention this company, and an annual candidate must read like an
annual report. Three real documents failed this and had been passing before it:
a 61-character scanned cover page named "financial-statements.pdf", an investor
deck carrying full-year vocabulary, and the audited accounts of Solidare Real
Estate -- a predecessor shell whose reports still sit in MGI's own archive. A
document that fails is dropped with a stated reason.
"""

import json
import logging
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, NamedTuple, Optional, Sequence, Tuple
from urllib.parse import urljoin, urlparse

import requests
from . import http_breaker

from .listings import same_security_symbols
from .sec_text_fetcher import SECFilingSections, contract_type_disclosures

logger = logging.getLogger(__name__)

# Investor-relations archives and filings.xbrl.org, never SEC: no contact
# address goes to them (the SEC contact is configuration, see sec_edgar.py).
_HEADERS = {"User-Agent": "AI_Stock_Analyst research"}
_ROOT = Path(__file__).resolve().parent.parent.parent
_CACHE_DIR = _ROOT / "_cache" / "foreign_filings"

PROVENANCE_IR_ARCHIVE = "IR_ARCHIVE_DATED"
PROVENANCE_LOCAL_CORPUS = "LOCAL_FILING_CORPUS"
PROVENANCE_ESEF = "ESEF_FILINGS_XBRL_ORG"
PROVENANCE_SEARCH = "WEB_SEARCH_DISCOVERED_DATED"

# ---------------------------------------------------------------------------
# MECHANISM 2 -- filings.xbrl.org, the closest thing the EU has to EDGAR
#
# A free, public, machine-readable index of ESEF filings: 25,892 reports at the
# time of writing, each with a reporting period, a content hash and a directly
# fetchable inline-XBRL report. German issuers ARE in it -- the API's `country`
# filter returns nothing for DE, which is what sent an earlier pass down the
# scraping route, but the issuer is there and the country appears in the storage
# path instead. Stroeer's FY2020 report is 2.27 million characters of real
# Lagebericht, Risikobericht and Prognosebericht.
#
# THE LIMIT THAT MATTERS: ESEF became mandatory only for financial years
# beginning on or after 2020-01-01. There is no FY2018 or FY2019 report here for
# anyone. So this serves current and recent analysis and cannot serve the 2019
# case-study date, which is why the local corpus stays.
#
# Layout: /{LEI}/{period_end}/ESEF/{country}/{n}/{slug}/reports/{slug}.xhtml.gz
# and the Apache index carries a real last-modified date per directory, which is
# the publication date this module gates on.
ESEF_BASE = "https://filings.xbrl.org"

# The register's key is the issuer's LEI, looked up from GLEIF (issuer_lei
# below). It used to be typed in, for Stroeer only.
GLEIF_LEI_RECORDS = "https://api.gleif.org/api/v1/lei-records"
_GLEIF_CACHE = _CACHE_DIR / "gleif_lei.json"
# A registration GLEIF itself marks as not identifying the entity. A RETIRED
# or MERGED LEI still does -- a company analysed before a merger filed under
# it -- so those stand.
_NOT_AN_IDENTIFIER = frozenset({"DUPLICATE", "ANNULLED", "CANCELLED"})


def _norm_name(name: str) -> str:
    return re.sub(r"\s+", " ", name or "").strip().casefold()


def issuer_lei(company_name: Optional[str], listing_country: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """The issuer GLEIF registers under exactly this legal name, as
    {"lei", "legal_name", "country", "names"}, or None.

    Exact means the whole name, case and spacing aside: GLEIF's own filter also
    returns longer names that begin with it ("Hannover Rück SE" brings the
    company's Brazilian representative office). A registration GLEIF marks
    DUPLICATE, ANNULLED or CANCELLED is not the identifier. Two entities left
    with the same name are told apart by the listing's country or not at all --
    an LEI picked between two companies would read the wrong one's filings.
    `names` is the legal name and every other name GLEIF records, previous legal
    names among them ("AIRBUS GROUP SE"), for the masking (src/router/masking.py).
    A found LEI is kept on disk; a failed lookup is asked again next time.
    """
    if not company_name:
        return None
    key = f"{_norm_name(company_name)}|{(listing_country or '').upper()}"
    try:
        cache = json.loads(_GLEIF_CACHE.read_text())
    except Exception:
        cache = {}
    if key in cache:
        return cache[key]
    try:
        res = http_breaker.get(GLEIF_LEI_RECORDS, headers=_HEADERS, timeout=30,
                               params={"filter[entity.legalName]": company_name, "page[size]": 50})
        if res.status_code != 200:
            return None
        records = res.json().get("data") or []
    except Exception as exc:
        logger.info("GLEIF lookup for %r failed: %r", company_name, exc)
        return None

    def _entity(rec: Dict[str, Any]) -> Dict[str, Any]:
        return (rec.get("attributes") or {}).get("entity") or {}

    matches = [r for r in records
               if _norm_name((_entity(r).get("legalName") or {}).get("name") or "") == _norm_name(company_name)
               and ((r.get("attributes") or {}).get("registration") or {}).get("status") not in _NOT_AN_IDENTIFIER]
    if len(matches) > 1 and listing_country:
        local = [r for r in matches if listing_country.upper() in
                 ((_entity(r).get("legalAddress") or {}).get("country"),
                  (_entity(r).get("headquartersAddress") or {}).get("country"))]
        matches = local or matches
    if len(matches) != 1:
        if matches:
            logger.info("GLEIF holds %d entities named %r; no LEI is taken", len(matches), company_name)
        return None
    ent = _entity(matches[0])
    names = [(ent.get("legalName") or {}).get("name")]
    names += [o.get("name") for o in (ent.get("otherNames") or []) + (ent.get("transliteratedOtherNames") or [])]
    found = {"lei": (matches[0].get("attributes") or {}).get("lei") or matches[0].get("id"),
             "legal_name": names[0],
             "country": (ent.get("legalAddress") or {}).get("country"),
             "names": list(dict.fromkeys(n.strip() for n in names if n and n.strip()))}
    if not found["lei"]:
        return None
    cache[key] = found
    try:
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        _GLEIF_CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False))
    except Exception as exc:
        logger.warning("could not keep the LEI found for %r: %s", company_name, exc)
    return found

# Interim reports are not annual reports, and several carry "financial
# statements" in the name, so the hint list alone would mark them annual.
_INTERIM_MARKERS = ("interim", "half-year", "half_year", "q1", "q2", "q3",
                    "-0630", "_30062", "30062", "quarterly")

# An investor presentation, an earnings-call deck or a capital-markets-day
# slide pack is not a filing. They carry annual-report vocabulary ("FY2020",
# "full year") and sit beside the real reports on every IR site, and one was
# selected as the base document before this list existed.
_NOT_A_FILING = ("presentation", "earningscall", "earnings-call", "earnings_call",
                 "capital-markets", "capital_markets", "roadshow", "factsheet",
                 "fact-sheet", "webcast", "transcript", "press", "release")


# ---------------------------------------------------------------------------
# MECHANISM 1 -- a local corpus, for companies with no reachable archive
#
# Same shape as freehomes/: real documents on disk, gitignored, supplied by the
# operator. `filings/manifest.json` maps them to publication dates, which is the
# one fact this module cannot infer from a local file:
#
#   {"SAX.DE": [{"published": "2019-03-27", "period_end": "2018-12-31",
#                "file": "stroeer_gb2018.pdf", "title": "Geschaeftsbericht 2018"}]}
#
# This is not a lesser source. It is the most reliable one here -- no scraping,
# no site redesign to break it, and reproducible across runs.
# ---------------------------------------------------------------------------
LOCAL_CORPUS_DIR = _ROOT / "filings"
LOCAL_MANIFEST = LOCAL_CORPUS_DIR / "manifest.json"


# ---------------------------------------------------------------------------
# THE LEDGER
#
# Every document a run actually reads is recorded: where it came from, when it
# was published, when it was fetched, and a hash of the bytes. Without that, a
# report sourced from a company website is an unfalsifiable claim -- the URL can
# change, the file behind it can be replaced, and nothing afterwards could tell.
# The hash is what makes "this is the document we read" checkable later.
#
# One line per use, appended, never rewritten.
# ---------------------------------------------------------------------------
LEDGER_PATH = _CACHE_DIR / "used_documents.jsonl"

# Search results are NOT stable. The same query returned six candidates on one
# call and three on the next, with the 2019 document present in the first and
# absent from the second -- ordinary result rotation and rate limiting. This
# repository depends on runs being reproducible; case-study determinism was
# fixed once already and must not be undone by a fetcher that consults a search
# engine on every run.
#
# So the first successful resolution of a (ticker, as_of_date) is PINNED, and
# every later run reuses that document without searching. Searching stays a
# discovery step that happens once, not a dependency of every run.
PINS_PATH = _CACHE_DIR / "resolved_documents.json"


def _read_pins() -> Dict[str, Any]:
    try:
        return json.loads(PINS_PATH.read_text())
    except Exception:
        return {}


def _pin_key(ticker: str, as_of_date: Optional[str]) -> str:
    return f"{ticker.upper()}@{as_of_date or 'latest'}"


def _write_pin(ticker: str, as_of_date: Optional[str], doc: Dict[str, Any]) -> None:
    pins = _read_pins()
    pins[_pin_key(ticker, as_of_date)] = {
        k: doc.get(k) for k in
        ("url", "published", "period_end", "title", "provenance", "is_annual", "esef_lei", "path")
    }
    try:
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        PINS_PATH.write_text(json.dumps(pins, indent=1, ensure_ascii=False))
    except Exception as exc:
        logger.warning("could not pin the resolved document: %s", exc)


def _sidecar(path: Path) -> Path:
    return path.with_suffix(path.suffix + ".meta.json")


def _record_fetch(path: Path, url: str, content: bytes) -> None:
    """When a document is first downloaded, stamp it with the time and a hash."""
    import hashlib
    from datetime import datetime, timezone
    meta = {
        "url": url,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sha256": hashlib.sha256(content).hexdigest(),
        "bytes": len(content),
    }
    try:
        _sidecar(path).write_text(json.dumps(meta, indent=1))
    except Exception as exc:
        logger.warning("could not write fetch metadata for %s: %s", path, exc)


def _read_fetch_meta(path: Path) -> Dict[str, Any]:
    """Fetch metadata, backfilled for anything cached before stamping existed.

    A file already on disk still has a verifiable hash, so that is backfilled.
    Its fetch time is not: the file's mtime used to be recorded as an
    "inferred" fetch time, which is a stand-in for a time nobody recorded.
    """
    try:
        meta = json.loads(_sidecar(path).read_text())
        # Sidecars written before 2026-09-26 may carry an mtime-inferred time.
        if meta.get("fetched_at_is_inferred"):
            meta["fetched_at"] = None
        return meta
    except Exception:
        pass
    if not path or not Path(path).exists():
        return {}
    import hashlib
    try:
        content = Path(path).read_bytes()
        meta = {
            "url": None,
            "fetched_at": None,   # not recorded when this file was cached
            "sha256": hashlib.sha256(content).hexdigest(),
            "bytes": len(content),
        }
        _sidecar(path).write_text(json.dumps(meta, indent=1))
        return meta
    except Exception:
        return {}


def record_document_use(ticker: str, as_of_date: Optional[str], doc: Dict[str, Any],
                        local_path: Optional[Path] = None) -> Dict[str, Any]:
    """Append one line to the ledger for a document this run actually read."""
    from datetime import datetime, timezone
    meta = _read_fetch_meta(local_path) if local_path else {}
    entry = {
        "ticker": ticker,
        "as_of_date": as_of_date,
        "provenance": doc.get("provenance"),
        "title": doc.get("title"),
        "url": doc.get("url") or meta.get("url"),
        "published": doc.get("published"),
        "period_end": doc.get("period_end"),
        "fetched_at": meta.get("fetched_at"),
        "sha256": meta.get("sha256"),
        "bytes": meta.get("bytes"),
        "used_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "local_path": str(local_path) if local_path else None,
    }
    try:
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        with LEDGER_PATH.open("a") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as exc:
        logger.warning("could not append to the filing ledger: %s", exc)
    return entry


def read_ledger(ticker: Optional[str] = None) -> List[Dict[str, Any]]:
    """Every document use recorded so far, newest last."""
    if not LEDGER_PATH.exists():
        return []
    out = []
    for line in LEDGER_PATH.read_text().splitlines():
        try:
            e = json.loads(line)
        except Exception:
            continue
        if ticker is None or e.get("ticker", "").upper() == ticker.upper():
            out.append(e)
    return out


def _cache_path(url_or_name: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", url_or_name)[-120:]
    return _CACHE_DIR / safe


def _pdf_to_text(pdf_path: Path) -> Optional[str]:
    """pdftotext, already a dependency of this repo (the course PDFs use it)."""
    if not shutil.which("pdftotext"):
        logger.warning("pdftotext not installed; cannot read %s", pdf_path)
        return None
    try:
        out = subprocess.run(["pdftotext", str(pdf_path), "-"],
                             capture_output=True, text=True, timeout=120)
        return out.stdout or None
    except Exception as exc:
        logger.warning("pdftotext failed on %s: %s", pdf_path, exc)
        return None


def _fetch_pdf(url: str) -> Optional[Path]:
    """Download once, then serve from disk. Reproducibility depends on this."""
    dest = _cache_path(url)
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    try:
        res = http_breaker.get(url, headers=_HEADERS, timeout=60)
        if res.status_code != 200 or not res.content.startswith(b"%PDF"):
            return None
        _CACHE_DIR.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(res.content)
        _record_fetch(dest, url, res.content)
        return dest
    except Exception as exc:
        logger.warning("could not fetch %s: %s", url, exc)
        return None


def discover_esef_documents(lei: Optional[str]) -> List[Dict[str, Any]]:
    """Every ESEF report filings.xbrl.org holds for the issuer with this LEI,
    with its date; [] without an LEI."""
    if not lei:
        return []
    try:
        res = http_breaker.get(f"{ESEF_BASE}/{lei}/", headers=_HEADERS, timeout=30)
        if res.status_code != 200:
            return []
    except Exception:
        return []

    out: List[Dict[str, Any]] = []
    # Apache autoindex rows: <a href="2020-12-31/">2020-12-31/</a> ... 2021-05-18 14:24
    for m in re.finditer(r'<a href="(\d{4}-\d{2}-\d{2})/">[^<]*</a></td><td align="right">\s*'
                         r'(\d{4}-\d{2}-\d{2})', res.text):
        period_end, published = m.group(1), m.group(2)
        out.append({
            "period_end": period_end,
            "published": published,
            "title": f"ESEF annual report {period_end}",
            "is_annual": True,
            "esef_lei": lei,
        })
    return sorted(out, key=lambda d: d["published"])


def _esef_report_url(lei: str, period_end: str) -> Optional[str]:
    """Walk the storage path down to the inline-XBRL report."""
    path = f"{ESEF_BASE}/{lei}/{period_end}/"
    # Six directory levels before the report itself:
    # {LEI}/{period}/ESEF/{cc}/{n}/{slug}/reports/{slug}.xhtml.gz
    for _ in range(8):
        try:
            res = http_breaker.get(path, headers=_HEADERS, timeout=30)
        except Exception:
            return None
        if res.status_code != 200:
            return None
        # The viewer shell sits beside the report and sorts first, so take the
        # first NON-viewer .xhtml rather than the first .xhtml.
        for m in re.finditer(r'<a href="([^"?/]+\.xhtml(?:\.gz)?)">', res.text):
            if "viewer" not in m.group(1).lower():
                return path + m.group(1)
        subdirs = [m.group(1) for m in re.finditer(r'<a href="([^"?/][^"]*/)">', res.text)]
        subdirs = [d for d in subdirs if "META-INF" not in d]
        # prefer the reports/ directory when it appears
        nxt = next((d for d in subdirs if d.rstrip("/") == "reports"), subdirs[0] if subdirs else None)
        if not nxt:
            return None
        path += nxt
    return None


def _fetch_esef_text(lei: str, period_end: str) -> Optional[str]:
    url = _esef_report_url(lei, period_end)
    if not url:
        return None
    cached = _cache_path(url).with_suffix(".txt")
    if cached.exists() and cached.stat().st_size > 2000:
        return cached.read_text(errors="replace")
    try:
        res = http_breaker.get(url, headers=_HEADERS, timeout=120)
        if res.status_code != 200:
            return None
        # requests transparently decodes Content-Encoding: gzip, so the .gz
        # suffix does not mean the body still needs decompressing.
        raw = res.content.decode("utf-8", "replace")
        if raw.lstrip().startswith("\x1f\x8b"):
            import gzip
            raw = gzip.decompress(res.content).decode("utf-8", "replace")
    except Exception as exc:
        logger.warning("could not fetch ESEF report %s: %s", url, exc)
        return None
    text = re.sub(r"<[^>]+>", " ", raw)
    text = re.sub(r"&#x[0-9a-fA-F]+;|&[a-z]+;", " ", text)
    text = re.sub(r"\s+", " ", text)
    if len(text) < 2000:
        return None
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached.write_text(text)
    _record_fetch(cached, url, res.content)
    return text


# ---------------------------------------------------------------------------
# MECHANISM 5 -- search, to LOCATE a document the register does not hold
# (mechanism 3 is a document this cache already resolved: the pins above)
#
# The register (mechanism 2) is the primary source and covers ESEF filings from
# FY2020 on. Before that -- and for issuers outside ESEF entirely, like the
# Malta-domiciled MGI -- there is no register, but the reports are usually
# sitting on the company's own IR domain. Stroeer's FY2018 Geschaeftsbericht is
# at ir.stroeer.com/media/document/.../DE0007493991-JA-2018-EQ-D-00.pdf: a
# direct, fetchable CDN path, invisible to the SvelteKit index that sits in
# front of it and findable in one search.
#
# SEARCH IS USED ONLY TO LOCATE. Nothing from a result page is quoted or
# scored: the URL is taken, the PDF is fetched, and everything downstream reads
# the document. A result snippet is not evidence.
#
# THE DATE COMES FROM THE DOCUMENT. A search result carries no reliable
# publication date, so it is read from the PDF's own metadata (pdfinfo
# CreationDate/ModDate), taking the LATER of the two -- a report created in
# draft on 11 March and finalised on 25 March was not public on the 11th.
# A PDF whose metadata carries no date is discarded rather than guessed at.
# ---------------------------------------------------------------------------
# A FILING COMES FROM THE ISSUER. Searching for a company's annual report
# surfaces a great deal of writing ABOUT the company: broker notes from
# gbc-ag.de, research distributed through irpages2.eqs.com, press releases on
# mb.cision.com. Every one of those is a real dated PDF that mentions the
# company, and reading one as the company's own filing would be a fabrication of
# exactly the kind the rest of this codebase refuses.
#
# So a candidate is only eligible to BE the annual report when it sits on the
# issuer's own domain. Anything else is kept in the candidate list, flagged, and
# never selected.
#
# The issuer's domains are read from its own website (issuer_sites). They were
# typed in per ticker until 2026-10-07, for the two calibration cases only.
_SECOND_LEVEL_SUFFIXES = frozenset({
    "co.uk", "org.uk", "com.au", "co.jp", "co.nz", "com.br", "co.za", "com.cn", "com.hk",
    "com.sg", "co.kr", "com.mx", "co.in", "com.tr", "com.pl", "co.il"})
# A host on the issuer's domain whose name or path marks investor pages.
_IR_HOST_PREFIXES = ("ir.", "investor.", "investors.", "investoren.", "finanzen.")
_IR_PATH = re.compile(r"invest|(?:^|/)ir(?:/|$)|finanz|bericht|annual|financial-reports", re.I)


def _registrable(host: str) -> str:
    """ir.stroeer.com -> stroeer.com; www.example.co.uk -> example.co.uk."""
    parts = host.lower().split(":")[0].strip(".").split(".")
    n = 3 if len(parts) >= 3 and ".".join(parts[-2:]) in _SECOND_LEVEL_SUFFIXES else 2
    return ".".join(parts[-n:])


class IssuerSites(NamedTuple):
    """The issuer's own web domains, and the pages a crawl starts from."""
    domains: Tuple[str, ...]
    roots: Tuple[str, ...]

    def owns(self, url: str) -> bool:
        host = urlparse(url).netloc
        return bool(host) and _registrable(host) in self.domains


def issuer_sites(website: Optional[str]) -> IssuerSites:
    """The domains of the company's own website and of the hosts with the
    same name that its home page links to, and the investor pages among them.

    Read from the issuer's own home page, so nothing is inferred from a name
    that merely resembles the company's: www.stroeer.de links to
    ir.stroeer.com, verve.com to investors.verve.com,
    www.lockheedmartin.com to investors.lockheedmartin.com. A host whose name
    differs (a campaign site, a CDN, a social network) is not the issuer's
    even when the home page links to it.
    """
    if not website:
        return IssuerSites((), ())
    home = website if "://" in website else f"https://{website}"
    domains = {_registrable(urlparse(home).netloc)}
    roots = {home}
    try:
        res = http_breaker.get(home, headers=_SEARCH_UA, timeout=25)
        page = res.text if res.status_code == 200 else ""
        final = res.url or home
    except Exception as exc:
        logger.info("the issuer's website %s did not answer: %r", home, exc)
        page, final = "", home
    domains.add(_registrable(urlparse(final).netloc))
    names = {d.split(".")[0] for d in domains}
    for href in re.findall(r'href="([^"#]+)"', page):
        link = urljoin(final, href)
        host = urlparse(link).netloc.lower()
        if not host or _registrable(host).split(".")[0] not in names:
            continue
        domains.add(_registrable(host))
        if host.startswith(_IR_HOST_PREFIXES) or _IR_PATH.search(urlparse(link).path or ""):
            roots.add(link)
    return IssuerSites(tuple(sorted(domains)), tuple(sorted(roots))[:12])

# Hosts that publish research and press releases about issuers. Listed so the
# reason a candidate was rejected is legible, not to be exhaustive -- the
# issuer-domain test above is what actually decides.
THIRD_PARTY_HOSTS = ("gbc-ag.de", "cision.com", "irpages2.eqs.com", "eqs-news.com",
                     "investegate.co.uk", "webwire.com", "statista.com")

# ---------------------------------------------------------------------------
# MECHANISM 4 -- crawl the issuer's own site
#
# Better than search in every way that matters: no rate limit, no result
# rotation, and authoritative by construction, because the document comes from
# the company rather than from whatever a search engine decided to surface. It
# is also what a person would do -- open the IR page and look at the reports.
#
# Measured: search collapses under repetition (8 candidates, then 3, then 0, 0,
# 0 for the same query), so it can resolve a document about once and then stops.
# A crawl of a server-rendered IR site returns the same list every time.
#
# The limit is rendering. A server-rendered site (WordPress, most IR templates)
# puts its PDF links in the HTML; a single-page app does not. Stroeer's IR site
# is SvelteKit and serves a 2.5 KB shell for every route -- no __data.json, no
# API in the bundles, nothing to parse -- so it is the case this cannot serve
# and search had to.
IR_PATHS = (
    "", "/investor-relations/", "/investor-relations",
    "/financial-reports/", "/financial-reports-archive/",
    "/en/documents", "/de/documents",
    "/investoren/", "/finanzberichte/", "/berichte/",
    "/reports/", "/publications/",
)


def discover_from_issuer_site(sites: IssuerSites, max_pdfs: int = 150,
                              company_name: Optional[str] = None,
                              verify: bool = True, legal_names: Sequence[str] = ()) -> List[Dict[str, Any]]:
    """PDFs linked from the issuer's own IR pages, dated and read before use.

    The pages are the investor pages the home page links to, and the usual IR
    paths on each of their hosts. A host that does not answer at its root is
    not asked for its paths: a dozen failures on a host that does not exist
    would read as a provider outage in the run's record."""
    pages: Dict[str, None] = {}
    for root in sites.roots:
        pages.setdefault(root, None)
        host = urlparse(root).netloc
        for path in IR_PATHS:
            pages.setdefault(f"https://{host}{path}", None)
    found: Dict[str, Dict[str, Any]] = {}
    silent: set = set()
    for url in pages:
        if len(found) >= max_pdfs:
            break
        host = urlparse(url).netloc
        if host in silent:
            continue
        try:
            res = http_breaker.get(url, headers=_SEARCH_UA, timeout=25)
        except Exception:
            silent.add(host)
            continue
        if res.status_code != 200 or len(res.text) < 5000:
            continue          # a SPA shell is small and has no links
        for href in re.findall(r'href="([^"]+\.pdf)"', res.text, re.I):
            pdf = href if href.startswith("http") else urljoin(url, href)
            # A protocol-relative href like "//report.pdf" urljoins into
            # "http://report.pdf" -- a bare filename treated as a hostname.
            # Requiring an issuer domain drops those, and keeps a stray
            # off-site link from entering as though it were the issuer's.
            if not sites.owns(pdf):
                continue
            found.setdefault(pdf, {"url": pdf})
            if len(found) >= max_pdfs:
                break

    out: List[Dict[str, Any]] = []
    for url in found:
        path_ = _fetch_pdf(url)
        if not path_:
            continue
        published = _pdf_dates(path_)
        if not published:
            continue          # undated -> unusable; never dated from the URL
        name = url.rsplit("/", 1)[-1].lower()
        title = _pdf_title(path_) or url.rsplit("/", 1)[-1]
        blob = name + " " + title.lower()
        is_filing = not any(m in blob for m in _NOT_A_FILING)
        is_annual = (any(h in blob for h in
                         ("geschäftsbericht", "geschaeftsbericht", "annual", "jahresabschluss",
                          "-ja-", "year-end", "year end", "financial-statements",
                          "financial statements", "fyr_"))
                     and not any(m in name for m in _INTERIM_MARKERS)
                     and is_filing)
        cand = {"url": url, "published": published, "title": title,
                "is_annual": is_annual, "is_filing": is_filing, "from_issuer": True,
                "third_party_host": False, "path": str(path_)}
        if verify:
            ok, why, _ = verify_document(path_, company_name, expect_annual=is_annual, legal_names=legal_names)
            cand["verified"] = ok
            cand["verification"] = why
            if not ok:
                # A candidate that is not the document it claims to be is not a
                # candidate. Recorded rather than silently dropped.
                logger.info("rejected %s: %s", url, why)
                continue
        out.append(cand)
    return sorted(out, key=lambda d: d["published"])


SEARCH_ENDPOINT = "https://html.duckduckgo.com/html/"
_SEARCH_UA = {"User-Agent": "Mozilla/5.0 (compatible; AI_Stock_Analyst research)"}


def _pdf_dates(pdf_path: Path) -> Optional[str]:
    """Publication date from the PDF's own metadata, or None."""
    if not shutil.which("pdfinfo"):
        return None
    try:
        info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True,
                              text=True, timeout=60).stdout
    except Exception:
        return None
    found = []
    for key in ("CreationDate", "ModDate"):
        m = re.search(rf"^{key}:\s+(.+)$", info, re.M)
        if not m:
            continue
        try:
            from datetime import datetime
            # "Mon Mar 11 12:35:15 2019 CET"
            parts = m.group(1).split()
            dt = datetime.strptime(" ".join(parts[1:5]), "%b %d %H:%M:%S %Y")
            found.append(dt.strftime("%Y-%m-%d"))
        except Exception:
            continue
    return max(found) if found else None


def search_for_filings(company_name: str, ticker: str, as_of_date: Optional[str] = None,
                       max_candidates: int = 10, kind: str = "annual",
                       sites: Optional[IssuerSites] = None, legal_names: Sequence[str] = ()) -> List[Dict[str, Any]]:
    """Candidate annual-report PDFs for this company, each with a real date.

    Queries are deliberately narrow -- the company's name plus annual-report
    vocabulary in both languages -- and every candidate is fetched and dated
    before it is offered. A candidate that cannot be dated is dropped.
    """
    # The annual report available AT a date covers the PRIOR fiscal year: at
    # 2019-05-28 the newest published report is the FY2018 one. Querying only
    # the as-of year finds the report that does not exist yet.
    year = (as_of_date or "")[:4]
    prior = str(int(year) - 1) if year.isdigit() else ""
    # Both vocabularies: a German AG publishes a Geschaeftsbericht, a
    # Malta-domiciled issuer reporting in English publishes an annual report or
    # consolidated financial statements.
    if kind == "interim":
        # A half-year or quarterly report published between the annual report
        # and the analysis date is closer to the question being asked. These
        # queries name the as-of year, not the prior one, because that is when
        # an interim covering it is published.
        queries = [
            f"{company_name} half-year report {year} pdf",
            f"{company_name} interim report {year} pdf",
            f"{company_name} Halbjahresbericht {year} pdf",
            f"{company_name} Q2 {year} report pdf",
            f"{company_name} quarterly report {year} pdf",
        ]
    else:
        queries = [
            f"{company_name} Geschäftsbericht {prior} pdf",
            f"{company_name} annual report {prior} pdf",
            f"{company_name} {prior} consolidated financial statements pdf",
            f"{company_name} Geschäftsbericht {year} pdf",
            f"{company_name} annual report pdf",
        ]
    seen: Dict[str, Dict[str, Any]] = {}
    for q in queries:
        if len(seen) >= max_candidates:
            break
        try:
            res = http_breaker.get(SEARCH_ENDPOINT, headers=_SEARCH_UA, params={"q": q}, timeout=25)
            if res.status_code != 200:
                continue
        except Exception:
            continue
        import urllib.parse
        for enc in re.findall(r"uddg=([^&\"']+)", res.text):
            url = urllib.parse.unquote(enc)
            if not url.lower().endswith(".pdf") or url in seen:
                continue
            seen[url] = {"url": url}
            if len(seen) >= max_candidates:
                break

    out: List[Dict[str, Any]] = []
    for url in seen:
        path = _fetch_pdf(url)
        if not path:
            continue
        published = _pdf_dates(path)
        if not published:
            continue                      # undated -> unusable, never guessed
        host = urlparse(url).netloc.lower()
        # Without the issuer's website nothing can be the issuer's own filing.
        from_issuer = bool(sites and sites.owns(url))

        name = url.rsplit("/", 1)[-1].lower()
        title = _pdf_title(path) or url.rsplit("/", 1)[-1]
        blob = name + " " + title.lower()
        looks_annual = (any(h in blob for h in
                            ("geschäftsbericht", "geschaeftsbericht", "annual", "jahresabschluss",
                             "-ja-", "year-end", "year end", "financial-statements",
                             "financial statements", "fyr_", f"fy{prior}"))
                        and not any(m in name for m in _INTERIM_MARKERS)
                        and not any(m in blob for m in _NOT_A_FILING))
        cand = {"url": url, "published": published, "title": title,
                # Only a document from the issuer may BE the annual report.
                "is_annual": bool(looks_annual and from_issuer),
                "from_issuer": from_issuer,
                "third_party_host": any(h in host for h in THIRD_PARTY_HOSTS),
                "path": str(path)}
        ok, why, _ = verify_document(path, company_name if from_issuer else None,
                                     expect_annual=cand["is_annual"],
                                     legal_names=legal_names if from_issuer else ())
        cand["verified"] = ok
        cand["verification"] = why
        if not ok:
            logger.info("rejected %s: %s", url, why)
            continue
        out.append(cand)
    return sorted(out, key=lambda d: d["published"])


# ---------------------------------------------------------------------------
# OPEN THE DOCUMENT AND CHECK IT IS WHAT WE ASKED FOR
#
# A filename and a date are not enough. Crawling MGI's IR site surfaced a PDF
# whose URL contained "financial-statements" and which extracted to SIXTY-ONE
# characters -- a scanned cover page, filed under a name that matched. It was
# selected as the annual report. An investor presentation was selected once too.
#
# So every candidate is opened and read before it is allowed to be a candidate:
# does it contain enough text to be a report at all, does it mention this
# company, and does it read like an annual report rather than a deck or a cover
# sheet. A document that fails is dropped with a stated reason rather than
# silently ranked below the others.
# ---------------------------------------------------------------------------

_ANNUAL_CONTENT_MARKERS = (
    "lagebericht", "risikobericht", "prognosebericht", "konzernabschluss",
    "annual report", "consolidated financial statements", "independent auditor",
    "statement of financial position", "statement of comprehensive income",
    "notes to the consolidated", "management report", "geschäftsbericht",
)
MIN_REPORT_CHARS = 20000


# WHOSE REPORT IT IS (2026-11-13). A group's domain carries its subsidiaries'
# reports too: for Siemens AG at 2021-06-30 the search took "2020 Annual Report
# Siemens AS" (the Norwegian company, NOK 1,086m of revenue) and the interim
# report of Siemens Financieringsmaatschappij N.V., both from siemens.com, and
# the name check passed them, since each mentions "Siemens". Where the global
# LEI register gives the issuer's legal name, a report's cover -- its title and
# first pages -- must name the issuer, or at least not name another company of
# the same name: one with another legal form or more words before it (Siemens
# AS, Siemens, S.A., Siemens Financieringsmaatschappij N.V.). A cover that names
# neither is kept, as before.
# Legal forms as companies write them; matched in their own capitals, so "as"
# and "ab" in running text are not read as Norwegian or Swedish companies.
_LEGAL_FORMS = (r"AG|SE|AS|ASA|AB|A/S|N\.V\.|NV|B\.V\.|BV|S\.A\.|S\.p\.A\.|SpA|GmbH|GMBH|plc|PLC|Ltd\.?|LTD\.?|"
                r"Limited|LIMITED|Inc\.?|INC\.?|Corp\.?|Corporation|Oyj|OYJ|KGaA|KGAA|LLC|Pty|S\.A\.S\.")
_COVER_CHARS = 3000
_COVER_TOP_CHARS = 400
_FORM_ALIASES = (("aktiengesellschaft", "ag"), ("societas europaea", "se"), ("public limited company", "plc"))


def _plain(text: str) -> str:
    t = re.sub(r"\s+", " ", (text or "")).strip().lower()
    for a, b in (("ä", "a"), ("ö", "o"), ("ü", "u"), ("ß", "ss"), ("é", "e"), ("è", "e")):
        t = t.replace(a, b)
    return t


def _issuer_forms(legal_names: Sequence[str]) -> List[str]:
    forms: List[str] = []
    for name in legal_names:
        n = _plain(name)
        forms.append(n)
        for long_form, short_form in _FORM_ALIASES:
            if n.endswith(" " + long_form):
                forms.append(n[: -len(long_form)] + short_form)
            if n.endswith(" " + short_form):
                forms.append(n[: -len(short_form)] + long_form)
    return list(dict.fromkeys(f for f in forms if f))


def _other_entity(text: str, legal_names: Sequence[str], forms: Sequence[str]) -> Optional[str]:
    distinctive = re.escape(legal_names[0].split(" ")[0])
    pattern = re.compile(rf"(?<![\w])((?i:{distinctive})(?:,?\s+[^\s,]+){{0,3}}?,?\s+(?:{_LEGAL_FORMS}))(?![\w])")
    for m in pattern.finditer(text):
        entity = m.group(1).strip()
        if _plain(entity) not in forms:
            return entity
    return None


def other_entity_on_cover(title: str, text: str, legal_names: Sequence[str]) -> Optional[str]:
    """The name of another company of the issuer's name that a document's cover
    presents as its own, or None. The top of the cover (the title and the first
    _COVER_TOP_CHARS) decides first: a subsidiary names its parent further in
    (Siemens Financieringsmaatschappij N.V.'s report names Siemens AG), never at
    its own top. Then the first _COVER_CHARS: the issuer named keeps the
    document, another company of its name alone does not."""
    forms = _issuer_forms(legal_names)
    if not forms:
        return None
    flat = re.sub(r"\s+", " ", text or "")
    top = f"{title or ''} {flat[:_COVER_TOP_CHARS]}"
    if any(f in _plain(top) for f in forms):
        return None
    other = _other_entity(top, legal_names, forms)
    if other:
        return other
    window = f"{title or ''} {flat[:_COVER_CHARS]}"
    if any(f in _plain(window) for f in forms):
        return None
    return _other_entity(window, legal_names, forms)


def verify_document(pdf_path: Path, company_name: Optional[str] = None,
                    expect_annual: bool = True, legal_names: Sequence[str] = ()) -> tuple:
    """(ok, reason, text) -- open the PDF and check it is the document wanted.
    With the issuer's legal names (from the LEI register), a document whose
    cover presents another company of its name is not its report
    (other_entity_on_cover, 2026-11-13)."""
    text = _pdf_to_text(Path(pdf_path))
    if not text:
        return False, "no extractable text (scanned or malformed)", None
    flat = re.sub(r"\s+", " ", text)
    if len(flat) < MIN_REPORT_CHARS:
        return False, f"only {len(flat)} characters -- too short to be a report", None

    if company_name:
        # Match on the distinctive words, not the full legal name: a report says
        # "Ströer SE & Co. KGaA" in some places and "Ströer" in most.
        stop = {"se", "ag", "plc", "kgaa", "co", "and", "&", "group", "holding",
                "holdings", "inc", "ltd", "limited", "the"}
        words = [w for w in re.findall(r"[A-Za-zÄÖÜäöüß]{3,}", company_name)
                 if w.lower() not in stop]
        if words and not any(w.lower() in flat.lower() for w in words):
            return False, f"does not mention {company_name}", None
    if legal_names:
        other = other_entity_on_cover(_pdf_title(Path(pdf_path)) or "", text, legal_names)
        if other:
            return False, f"the report of {other}, not of the issuer ({legal_names[0]})", None

    if expect_annual:
        hits = [m for m in _ANNUAL_CONTENT_MARKERS if m in flat.lower()]
        if len(hits) < 2:
            return False, ("does not read like an annual report "
                           f"(matched {len(hits)} of the expected sections)"), None

    return True, f"verified: {len(flat)} chars, reads as a report", text


def _pdf_title(pdf_path: Path) -> Optional[str]:
    if not shutil.which("pdfinfo"):
        return None
    try:
        info = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True,
                              text=True, timeout=60).stdout
    except Exception:
        return None
    m = re.search(r"^Title:\s+(.+)$", info, re.M)
    return m.group(1).strip() if m else None


def _local_documents(ticker: str) -> List[Dict[str, str]]:
    if not LOCAL_MANIFEST.exists():
        return []
    try:
        manifest = json.loads(LOCAL_MANIFEST.read_text())
    except Exception as exc:
        logger.warning("filings/manifest.json is unreadable: %s", exc)
        return []
    out = []
    entries = [e for name in sorted(same_security_symbols(ticker)) for e in manifest.get(name, [])]
    for entry in entries:
        if not entry.get("published") or not entry.get("file"):
            continue
        path = LOCAL_CORPUS_DIR / entry["file"]
        if path.exists():
            out.append({**entry, "path": str(path), "is_annual": True})
    return sorted(out, key=lambda d: d["published"])


def _parse_report_sections(text: str, ticker: str, label: str) -> SECFilingSections:
    """Map a German/IFRS annual report onto the section shape the steps read.

    A Geschaeftsbericht has no SEC "Item" headings. Its equivalents are the
    Lagebericht (management report -- business and market), the Risikobericht
    (risks) and the Wirtschaftsbericht/Prognosebericht (results and outlook).
    Each section is labelled for what it is; nothing claims to be an SEC Item.
    """
    flat = re.sub(r"[ \t]+", " ", text)

    def _region(pattern: str, cap: int) -> str:
        """First sufficiently long match, not the last.

        This used to keep the LAST match, which is how Media & Games Invest's
        FY2020 report produced 15,275 characters containing the word "gaming"
        zero times: `business model` matches IFRS 9 accounting-policy language
        ("a business model whose objective is to hold financial assets to
        collect the contractual cash flows"), the notes sit AFTER the management
        report, so the boilerplate overwrote the real section every time. A
        headline section is at the front of the document; later repetitions of
        a heading word are references to it, not the section itself.
        """
        for m in re.finditer(pattern, flat, re.IGNORECASE):
            chunk = flat[m.start():m.start() + cap]
            if len(chunk) >= min(cap, 2000):
                return chunk
        return ""

    def _tiered(strong: str, weak: str, cap: int) -> str:
        """Try the unambiguous headings before the ambiguous ones.

        `business model` is a term of art in IFRS 9 and appears in every set of
        notes; it can only be trusted once the real headings have been ruled
        out, and even then not in its accounting sense.
        """
        found = _region(strong, cap)
        if found:
            return found
        for m in re.finditer(weak, flat, re.IGNORECASE):
            tail = flat[m.end():m.end() + 120].lower()
            if any(k in tail for k in ("whose objective", "financial assets",
                                       "test", "assessment", "solely payments")):
                continue      # IFRS 9 classification, not a business description
            chunk = flat[m.start():m.start() + cap]
            if len(chunk) >= min(cap, 2000):
                return chunk
        return ""

    # Continental issuers reporting in English (MGI is Malta-domiciled and
    # reports in English) use neither the German headings nor the SEC ones, so
    # both vocabularies are tried.
    business = _tiered(
        r"(?:zusammengefasster\s+)?lagebericht|"
        r"grundlagen\s+des\s+konzerns|"
        r"combined\s+management\s+report|"
        r"about\s+(?:the\s+)?(?:group|company)|our\s+business|"
        r"group\s+overview|segment\s+(?:report|overview)",
        r"business\s+model", 15000)
    risks = _region(r"risiko(?:bericht|management)|risk\s+report|"
                    r"risks?\s+and\s+(?:opportunit|uncertaint)|"
                    r"principal\s+risks|risk\s+factors", 15000)
    outlook = _region(r"wirtschaftsbericht|prognosebericht|ertrags-,?\s*finanz-|"
                      r"results\s+of\s+operations|outlook|"
                      r"financial\s+(?:review|position\s+and\s+performance)|"
                      r"management\s+discussion", 20000)

    if business:
        business = f"[{label} -- management report (Lagebericht), NOT an SEC Item 1:] " + business
    if risks:
        risks = f"[{label} -- risk report (Risikobericht), NOT an SEC Item 1A:] " + risks
    if outlook:
        outlook = f"[{label} -- results and outlook, NOT an SEC Item 7:] " + outlook

    return SECFilingSections(
        ticker=ticker,
        item_1_business=business,
        item_1a_risk_factors=risks,
        item_7_mda=outlook,
        item_15_material_contracts="",
        full_text=flat,   # the whole report (no cut, 2026-10-12)
        contract_type_disclosures=contract_type_disclosures(flat),
    )


def fetch_structured_filing_sections(
    ticker: str, as_of_date: Optional[str] = None, company_name: Optional[str] = None,
    website: Optional[str] = None, listing_country: Optional[str] = None,
) -> Optional[SECFilingSections]:
    """Latest annual report PUBLISHED on or before `as_of_date`, or None.

    None is a correct and common answer. Every step that reads these sections
    already degrades honestly when they are absent, and an absent section is far
    better than one from a report that did not exist yet.

    `company_name` and `website` are the market-data profile's; the issuer's
    LEI and domains are looked up from them (issuer_lei, issuer_sites).
    """
    t = ticker.upper()
    identity = issuer_lei(company_name, listing_country)
    legal_names: List[str] = list(identity.get("names") or []) if identity else []
    sites_memo: List[IssuerSites] = []

    def _sites() -> IssuerSites:
        # The home page is read only when a rung needs the issuer's domains.
        if not sites_memo:
            sites_memo.append(issuer_sites(website))
        return sites_memo[0]

    def _usable(docs, provenance):
        out = [{**d, "provenance": provenance} for d in docs]
        return [c for c in out if not as_of_date or c["published"] <= as_of_date]

    # SOURCE ORDER. The register is the primary source: it is public,
    # machine-readable, and its dates come from the filing infrastructure rather
    # than from a document's own metadata. Search runs only when nothing above
    # it can serve THIS date -- which is the common case before FY2020, since
    # ESEF did not exist then.
    #
    # The local corpus outranks even the register, because an operator who put a
    # document on disk has made an explicit choice that should not be overridden
    # by a network fetch.
    #
    # Each rung is tried until one yields an ANNUAL report usable at this date.
    # "Any document at all" is not enough to stop: an IR archive index (a rung
    # until 2026-10-07) returned investor presentations for MGI, and stopping
    # on those meant the issuer crawl never ran and the whole fetch returned
    # None. Everything found along
    # the way is kept, because a non-annual document from an early rung is still
    # a valid interim supplement.
    pool: List[Dict[str, Any]] = []
    crawled = False

    def _has_annual() -> bool:
        return any(c.get("is_annual") for c in pool)

    def _crawl() -> List[Dict[str, Any]]:
        nonlocal crawled
        crawled = True
        return _usable(discover_from_issuer_site(_sites(), company_name=company_name, legal_names=legal_names),
                       PROVENANCE_IR_ARCHIVE)

    def _pinned() -> List[Dict[str, Any]]:
        # Every pin for this ticker, not only the one keyed to this exact date.
        # A pin records that a URL really is this company's report published on
        # that day; whether it may be used on some other analysis date is the
        # `published <= as_of_date` filter's job, not the key's. SAX.DE resolved
        # its FY2018 report once for a 2019 question, and that same report is
        # the correct answer for a 2020-03 question -- which the exact-key
        # lookup could not see, so the fetch fell through to a fresh search.
        # A pin made under a symbol the listing has since replaced is the same
        # company's (listings.same_security_symbols).
        out: List[Dict[str, Any]] = []
        names = same_security_symbols(t)
        for key, pin in _read_pins().items():
            if key.split("@")[0] not in names or not pin.get("published"):
                continue
            if legal_names and pin.get("url") and not pin.get("esef_lei"):
                # A pin made before the cover check (2026-11-13) is checked
                # again: Siemens AG's held a subsidiary's report.
                cached = _cache_path(pin["url"])
                path = cached if cached.exists() else _fetch_pdf(pin["url"])
                if path is not None:
                    other = other_entity_on_cover(_pdf_title(Path(path)) or "", _pdf_to_text(Path(path)) or "",
                                                  legal_names)
                    if other:
                        logger.info("pinned %s set aside: the report of %s, not of %s", pin["url"], other,
                                    legal_names[0])
                        continue
            out += _usable([pin], pin.get("provenance", PROVENANCE_SEARCH))
        return out

    for rung in (
        lambda: _usable(_local_documents(t), PROVENANCE_LOCAL_CORPUS),
        lambda: _usable(discover_esef_documents(identity["lei"] if identity else None), PROVENANCE_ESEF),
        # A previously resolved document, so a run that searched once behaves
        # identically forever after.
        _pinned,
        _crawl,
        lambda: (_usable(search_for_filings(company_name, t, as_of_date, sites=_sites(), legal_names=legal_names),
                         PROVENANCE_SEARCH) if company_name else []),
    ):
        pool += rung()
        if _has_annual():
            break

    candidates = pool
    if not candidates:
        return None

    # The base document must be an annual report. Falling back to whatever else
    # was found put an investor presentation in the Item 1 slot -- a deck is not
    # a filing, and a business description taken from one is not the company's.
    annual = [c for c in candidates if c.get("is_annual")]
    if not annual:
        return None
    chosen = max(annual, key=lambda c: c["published"])

    # A NEWER INTERIM REPORT, when one exists between the annual report and the
    # analysis date. The business description and the risk factors move slowly;
    # results and outlook go stale within a quarter. MGI analysed at 2021-09-17
    # has an audited FY2020 report from April and a half-year report from
    # August, and the August one is five months closer to the question being
    # asked. The annual report stays the base -- it is the only document with a
    # full business and risk section -- and the interim is appended to the
    # results/outlook section, labelled with its own date so the two are never
    # conflated.
    # Interim candidates are pooled across mechanisms, not just the one that
    # supplied the annual report. An IR archive's upload paths can date
    # everything to a site migration (MGI's: 2026), which filters its interims
    # out; search dates from the PDF's own metadata and finds them. Without this the supplement would
    # only ever appear for companies whose annual ALSO came from search.
    interim_pool = list(candidates) + ([] if crawled else _crawl())
    if company_name:
        interim_pool += _usable(
            search_for_filings(company_name, t, as_of_date, kind="interim", sites=_sites(), legal_names=legal_names),
            PROVENANCE_SEARCH)
    interim = [c for c in interim_pool
               if not c.get("is_annual") and c.get("from_issuer", True)
               and c.get("is_filing", True)
               and c["published"] > chosen["published"]]
    latest_interim = max(interim, key=lambda c: c["published"]) if interim else None

    used_path: Optional[Path] = None
    if chosen.get("esef_lei"):
        text = _fetch_esef_text(chosen["esef_lei"], chosen["period_end"])
        url = _esef_report_url(chosen["esef_lei"], chosen["period_end"])
        if url:
            chosen = {**chosen, "url": url}
            used_path = _cache_path(url).with_suffix(".txt")
    else:
        path = Path(chosen["path"]) if chosen.get("path") else _fetch_pdf(chosen["url"])
        if not path or not Path(path).exists():
            return None
        used_path = Path(path)
        text = _pdf_to_text(Path(path))
    if not text or len(text) < 2000:
        return None

    _write_pin(t, as_of_date, chosen)
    entry = record_document_use(t, as_of_date, chosen, used_path)
    # The source travels WITH the text, so a premise grounded in this document
    # carries its origin rather than referring to a ledger the reader may not
    # have. Truncated because a CDN URL can run to 150 characters.
    src = (entry.get("url") or "")[:110]
    label = (f"{chosen['provenance']} ({chosen.get('title', 'annual report')}, "
             f"published {chosen['published']}, fetched {entry.get('fetched_at') or 'from cache'}"
             + (f", {src}" if src else "") + ")")
    sections = _parse_report_sections(text, t, label)
    if not (sections.item_1_business or sections.item_1a_risk_factors or sections.item_7_mda):
        return None
    sections.filing_provenance = chosen["provenance"]
    sections.issuer_names = identity["names"] if identity else []
    # The document itself (SOURCING_PLAN.md 1.3): an issuer's annual report,
    # dated by its publication, not by the period it covers.
    sections.form_type = "ANNUAL_REPORT"
    sections.period_end = chosen.get("period_end") or None
    sections.filed_date = chosen.get("published") or None
    sections.source_url = entry.get("url") or chosen.get("url") or None

    if latest_interim:
        supplement = _interim_supplement(t, as_of_date, latest_interim)
        if supplement:
            sections.item_7_mda = (sections.item_7_mda or "") + "\n\n" + supplement
            # The whole interim report follows the whole annual report.
            sections.full_text = (sections.full_text or "") + "\n\n" + supplement
    return sections


def _interim_supplement(ticker: str, as_of_date: Optional[str],
                        doc: Dict[str, Any]) -> Optional[str]:
    """The newer interim report's results section, labelled with its own date."""
    path = Path(doc["path"]) if doc.get("path") else _fetch_pdf(doc["url"])
    if not path or not Path(path).exists():
        return None
    text = _pdf_to_text(Path(path))
    if not text or len(text) < 2000:
        return None
    record_document_use(ticker, as_of_date, {**doc, "provenance": doc.get("provenance")},
                        Path(path))
    flat = re.sub(r"[ \t]+", " ", text)
    return (f"[MORE RECENT INTERIM REPORT ({doc.get('title', 'interim')}, published "
            f"{doc['published']}) -- newer than the annual report above, and closer to the "
            f"analysis date. Results and outlook only; the business and risk sections above "
            f"remain the annual report's:]\n" + flat)


def has_foreign_source(ticker: str, company_name: Optional[str] = None, website: Optional[str] = None,
                       listing_country: Optional[str] = None) -> bool:
    """Whether any mechanism could serve this issuer at all: a document on
    disk or already resolved, an LEI for the register, or a website to crawl."""
    t = ticker.upper()
    names = same_security_symbols(t)
    return (bool(_local_documents(t)) or any(k.split("@")[0] in names for k in _read_pins())
            or bool(website) or issuer_lei(company_name, listing_country) is not None)
