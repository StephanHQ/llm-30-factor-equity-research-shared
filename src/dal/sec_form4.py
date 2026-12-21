"""
Real, point-in-time SEC Form 4 (insider transaction) data -- Fix-Design
Phase 6 (open_insider_form4_data_gap.md). Insider buy/sell activity was
previously only ever populated by the 6 HISTORICAL_PRESETS fixtures in
data_fetcher.py; every real (non-fixture) ticker silently disabled Factor
19's insider-dumping/cluster-buying signal.

Data source: SEC EDGAR's public submissions API (data.sec.gov/submissions)
lists every filing's real form type, filingDate, and reportDate; the real
transaction detail (shares, price, transactionCode) lives in each Form 4's
own raw ownershipDocument XML at the filing's own Archives URL. This is a
genuinely different fetch/parse shape than fundamentals_history.py's XBRL
company-facts machinery (one list-then-fetch-many-XML-files sequence, not
one JSON blob) -- kept as its own sibling module for that reason, reusing
sec_edgar.py's shared User-Agent header and rate limiter (SEC's real 10
req/s cap applies here identically).

Point-in-time discipline mirrors sec_edgar.py's `_is_visible_as_of`: a
filing's real `filingDate` (when it became public knowledge) gates
as_of_date visibility, while the real `transactionDate` (the economic
event) determines which trailing-window bucket it falls in -- the same
filed-vs-period-end distinction already established for XBRL facts.

No value in this module stands in for a missing one. A Form 4 document that
cannot be fetched or parsed, an archive page that fails to load, or a
filing whose window membership cannot be decided makes the whole aggregate
None -- a partial sum is never reported as the total. A transaction whose
price, share count, date, owner or relationship is not in the document
carries None in that field, and every aggregate that needs it is None. An
all-zero aggregate is only returned when a zero is real knowledge: the
issuer was inside the Section 16 reporting regime (see
`_section16_regime_as_of`) and genuinely has no qualifying filing in the
window.

NOT cached persistently (unlike SEC XBRL's GLOBAL_SEC_FACTS_CACHE) -- an
accepted, deliberately-deferred scope decision, the same class of gap
already tracked for SEC-text dossier fetches and FRED/CBOE/Yahoo discovery
metrics (open_dossier_and_discovery_metrics_uncached_gap.md). A simple
in-process memoization avoids re-fetching within one process run (this
module's own result is consulted from two independent call sites --
fundamentals_history.py's FinancialStatementData wiring and its
TickerMarketData market-supplement wiring -- for the same (ticker,
as_of_date) pair).
"""

import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

import requests
from . import http_breaker

from .sec_edgar import _RATE_LIMITER, get_cik_for_ticker, sec_headers

logger = logging.getLogger(__name__)

PROVENANCE_SEC_FORM4 = "SEC_EDGAR_FORM4"
PROVENANCE_UNAVAILABLE = "UNAVAILABLE"

# Real SEC Form 4 transaction codes (Table I/II transactionCoding) that
# represent a genuine open-market, insider-conviction buy/sell -- excludes
# routine compensation-related codes (A=grant/award, M=option exercise,
# F=tax withholding, G=gift, D=disposition to issuer, etc.) that don't
# carry the same "insider is voting with their own money" signal Factor 19
# is meant to measure. This is an ENGINEERING JUDGMENT CALL (not itself a
# course citation) matching standard financial-industry practice for
# insider-sentiment screens.
_OPEN_MARKET_BUY_CODE = "P"
_OPEN_MARKET_SELL_CODE = "S"

# Section 16(a) of the Exchange Act is what obliges an issuer's officers,
# directors and 10% owners to report a trade on Form 4 within two business
# days. Securities of a foreign private issuer are exempt from Section 16
# (Exchange Act Rule 3a12-3(b)), so for an FPI the absence of Form 4 filings
# is not evidence that its insiders did not trade -- it is the absence of a
# reporting duty. Measured live while fixing this: CCJ (a 40-F/6-K filer)
# and OTLY at its 2021-08-21 case date (F-1 then 6-K; its insiders only
# began filing Forms 3/4 in 2026) both used to come back as an all-zero
# "SEC_EDGAR_FORM4" aggregate, i.e. "insiders were quiet", where the truth
# is that nothing was ever reportable here.
#
# Which regime a filer was in as of a date is read from its own periodic
# report and registration forms filed by then; the most recent one decides,
# so an issuer that later moved between regimes is judged by the regime it
# was in at the time. No such form visible as of the date means the regime
# is unknown, and the aggregate is None.
_REGIME_DOMESTIC = "DOMESTIC"
_REGIME_FOREIGN_PRIVATE_ISSUER = "FOREIGN_PRIVATE_ISSUER"
_DOMESTIC_FILER_FORMS = frozenset({
    "10-K", "10-K405", "10-KT", "10-Q", "10-QT", "S-1", "10-12B", "10-12G",
})
_FOREIGN_PRIVATE_ISSUER_FORMS = frozenset({
    "20-F", "40-F", "6-K", "F-1", "F-10", "20FR12B", "20FR12G", "40FR12B", "40FR12G",
})

_insider_activity_cache: Dict[str, Optional[Dict[str, Any]]] = {}


def _fetch_json(url: str) -> Optional[Dict[str, Any]]:
    try:
        _RATE_LIMITER.wait()
        res = http_breaker.get(url, headers=sec_headers(), timeout=15)
        if res.status_code == 200:
            return res.json()
    except Exception as e:
        logger.warning(f"SEC Form 4 JSON fetch error ({url}): {e}")
    return None


def _fetch_text(url: str) -> Optional[str]:
    try:
        _RATE_LIMITER.wait()
        res = http_breaker.get(url, headers=sec_headers(), timeout=15)
        if res.status_code == 200:
            return res.text
    except Exception as e:
        logger.warning(f"SEC Form 4 XML fetch error ({url}): {e}")
    return None


def _days_before(as_of_date: str, days: int) -> str:
    return (datetime.strptime(as_of_date, "%Y-%m-%d") - timedelta(days=days)).strftime("%Y-%m-%d")


def _cik_int(raw: Optional[str]) -> Optional[int]:
    if raw is None:
        return None
    try:
        return int(str(raw).strip())
    except ValueError:
        return None


def _filter_form4_entries(entries: Dict[str, List[Any]], as_of_date: str, window_start: str) -> Optional[List[Dict[str, Optional[str]]]]:
    """
    entries: a submissions-JSON-shaped dict of parallel arrays (either the
    top-level `filings.recent` block or one paginated `filings.files[]`
    JSON, both share the exact same array-of-columns shape). Real
    point-in-time filter: real filingDate <= as_of_date (public knowledge
    at decision time) AND real reportDate within [window_start, as_of_date]
    (the actual transaction period this filing covers).

    Returns None when a Form 4's visibility or window membership cannot be
    decided from the listing: a missing filingDate, or a missing reportDate
    on a filing made inside the window. A Form 4's reportDate is its
    earliest reported transaction date, which cannot follow its filingDate,
    so a filing made before the window opened is excluded with certainty
    even without a reportDate; one made inside the window may still report
    older transactions, so it is not guessed in or out.
    """
    forms = entries.get("form", [])
    filing_dates = entries.get("filingDate", [])
    report_dates = entries.get("reportDate", [])
    accessions = entries.get("accessionNumber", [])
    primary_docs = entries.get("primaryDocument", [])

    out: List[Dict[str, Optional[str]]] = []
    for i, form in enumerate(forms):
        if form != "4":
            continue
        accession = accessions[i] if i < len(accessions) else None
        filing_date = filing_dates[i] if i < len(filing_dates) else None
        if not filing_date:
            logger.warning(f"SEC Form 4 {accession}: no filingDate in the submissions listing -- visibility as of {as_of_date} unknown")
            return None
        if filing_date > as_of_date:
            continue
        report_date = report_dates[i] if i < len(report_dates) else None
        if report_date:
            if not (window_start <= report_date <= as_of_date):
                continue
        elif filing_date < window_start:
            continue
        else:
            logger.warning(
                f"SEC Form 4 {accession} filed {filing_date}: no reportDate in the submissions listing -- "
                f"cannot tell whether its transactions fall inside [{window_start}, {as_of_date}]"
            )
            return None
        out.append({
            "accessionNumber": accession,
            "filingDate": filing_date,
            "reportDate": report_date,
            "primaryDocument": primary_docs[i] if i < len(primary_docs) else None,
        })
    return out


def _load_submission_blocks(cik: str, as_of_date: str, window_start: str) -> Optional[List[Dict[str, List[Any]]]]:
    """
    The submissions-JSON column blocks that together cover
    [window_start, as_of_date]: the `filings.recent` block, plus every
    paginated `filings.files[]` archive whose date range overlaps the window
    when `recent` does not reach back far enough. None when any block that is
    needed fails to load -- an incomplete listing is not passed off as a
    complete one.
    """
    submissions = _fetch_json(f"https://data.sec.gov/submissions/CIK{cik}.json")
    if submissions is None:
        return None

    recent = submissions.get("filings", {}).get("recent", {})
    blocks: List[Dict[str, List[Any]]] = [recent]

    # The `recent` block only covers a filer's most recent ~1000 filings of
    # ANY form type -- for an as_of_date old enough (or a filer active
    # enough) that the window extends past its oldest recent filingDate,
    # real coverage requires also consulting the paginated `filings.files[]`
    # JSON archives, each covering an older, real [filingFrom, filingTo]
    # date range.
    recent_filing_dates = [d for d in recent.get("filingDate", []) if d]
    oldest_recent_date = min(recent_filing_dates) if recent_filing_dates else None
    if oldest_recent_date is None or window_start < oldest_recent_date:
        for file_entry in submissions.get("filings", {}).get("files", []):
            file_from = file_entry.get("filingFrom")
            file_to = file_entry.get("filingTo")
            if not file_from or not file_to:
                logger.warning(
                    f"SEC submissions archive {file_entry.get('name')} for CIK {cik} carries no date range -- "
                    f"cannot tell whether it covers [{window_start}, {as_of_date}]"
                )
                return None
            # Only fetch a paginated file whose real date range genuinely
            # overlaps the window under search.
            if file_to < window_start or file_from > as_of_date:
                continue
            paginated = _fetch_json(f"https://data.sec.gov/submissions/{file_entry['name']}")
            if paginated is None:
                logger.warning(f"SEC submissions archive {file_entry['name']} for CIK {cik} failed to load -- Form 4 listing incomplete")
                return None
            blocks.append(paginated)
    return blocks


def _collect_form4_filings(blocks: List[Dict[str, List[Any]]], as_of_date: str, window_start: str) -> Optional[List[Dict[str, Optional[str]]]]:
    out: List[Dict[str, Optional[str]]] = []
    for block in blocks:
        part = _filter_form4_entries(block, as_of_date, window_start)
        if part is None:
            return None
        out.extend(part)
    return out


def _section16_regime_as_of(blocks: List[Dict[str, List[Any]]], as_of_date: str) -> Optional[str]:
    """
    The Section 16 regime this filer was in as of as_of_date, read from the
    most recent periodic-report or registration form it had filed by then
    (see _DOMESTIC_FILER_FORMS / _FOREIGN_PRIVATE_ISSUER_FORMS). None when no
    such form is visible in the loaded blocks.
    """
    latest_date: Optional[str] = None
    latest_regime: Optional[str] = None
    for block in blocks:
        for form, filing_date in zip(block.get("form", []), block.get("filingDate", [])):
            if not filing_date or filing_date > as_of_date:
                continue
            base_form = str(form).split("/")[0]
            if base_form in _DOMESTIC_FILER_FORMS:
                regime = _REGIME_DOMESTIC
            elif base_form in _FOREIGN_PRIVATE_ISSUER_FORMS:
                regime = _REGIME_FOREIGN_PRIVATE_ISSUER
            else:
                continue
            if latest_date is None or filing_date > latest_date:
                latest_date, latest_regime = filing_date, regime
    return latest_regime


def list_form4_filings(ticker: str, as_of_date: str, lookback_days: int = 365) -> Optional[List[Dict[str, Optional[str]]]]:
    """
    Real Form 4 filing metadata (accession/filingDate/reportDate/
    primaryDocument) for `ticker`, point-in-time filtered to real filings
    visible as of as_of_date whose real reportDate falls within the
    trailing `lookback_days` window. Returns None (never []) when no real
    CIK exists for this ticker, when any part of its filing listing fails to
    load, or when a filing's window membership cannot be decided -- distinct
    from a real CIK with genuinely zero qualifying Form 4 filings in the
    window, which returns a real empty list.
    """
    cik = get_cik_for_ticker(ticker)
    if not cik:
        return None

    window_start = _days_before(as_of_date, lookback_days)
    blocks = _load_submission_blocks(cik, as_of_date, window_start)
    if blocks is None:
        return None
    return _collect_form4_filings(blocks, as_of_date, window_start)


def _flag_set(element: ET.Element, tag: str) -> bool:
    # Real Form 4 XML encodes the relationship flags both as "1"/"0" and as
    # "true"/"false" -- ATEC's 10% owner files `<isTenPercentOwner>1`, which
    # a "true"-only check used to misread as no relationship at all.
    return (element.findtext(tag) or "").strip().lower() in ("1", "true")


def _reporting_relation(relationship: Optional[ET.Element]) -> Optional[str]:
    """
    The reporting owner's relationship to the issuer as the document states
    it, or None when the document states none.
    """
    if relationship is None:
        return None
    officer_title = (relationship.findtext("officerTitle") or "").strip()
    if _flag_set(relationship, "isDirector"):
        return "DIRECTOR"
    if officer_title:
        return officer_title
    if _flag_set(relationship, "isOfficer"):
        return "OFFICER"
    if _flag_set(relationship, "isTenPercentOwner"):
        return "10_PERCENT_OWNER"
    if _flag_set(relationship, "isOther"):
        other_text = (relationship.findtext("otherText") or "").strip()
        return other_text if other_text else "OTHER"
    return None


def _to_float(raw: Optional[str]) -> Optional[float]:
    if raw is None or not raw.strip():
        return None
    try:
        return float(raw)
    except ValueError:
        return None


def _parse_form4(xml_text: str) -> Optional[Dict[str, Any]]:
    """
    {"issuer_cik": ..., "transactions": [...]} from one Form 4's raw
    ownershipDocument XML, or None when the XML does not parse. See
    `_parse_form4_transactions` for the transaction shape.
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as e:
        logger.warning(f"Form 4 XML parse error: {e}")
        return None

    issuer_cik = (root.findtext("./issuer/issuerCik") or "").strip() or None
    owner_name = (root.findtext(".//reportingOwner/reportingOwnerId/rptOwnerName") or "").strip() or None
    relation = _reporting_relation(root.find(".//reportingOwnerRelationship"))

    out: List[Dict[str, Any]] = []
    for tx in root.findall(".//nonDerivativeTransaction"):
        code = (tx.findtext("./transactionCoding/transactionCode") or "").strip()
        if code not in (_OPEN_MARKET_BUY_CODE, _OPEN_MARKET_SELL_CODE):
            continue
        tx_date = (tx.findtext("./transactionDate/value") or "").strip() or None
        shares = _to_float(tx.findtext("./transactionAmounts/transactionShares/value"))
        price = _to_float(tx.findtext("./transactionAmounts/transactionPricePerShare/value"))
        out.append({
            # Adversarial-review note (open_insider_form4_data_gap.md): this
            # key is named "filing_date" only because it feeds the
            # pre-existing InsiderTransactionData.filing_date model field --
            # the real value stored here is the transaction's own
            # transactionDate (tx_date above), NOT the Form 4's real SEC
            # filingDate (that lives one level up, on the filing dict from
            # list_form4_filings, not here). This is deliberate (the
            # trailing-3mo/12mo window bucketing in compute_point_in_time_
            # insider_activity below needs the real economic transaction
            # date, not the filing date), but the field name alone doesn't
            # make that obvious to a future reader.
            "filing_date": tx_date,
            "insider_name": owner_name,
            "relation": relation,
            "transaction_type": "BUY" if code == _OPEN_MARKET_BUY_CODE else "SELL",
            "shares_count": shares,
            "price_per_share": price,
            "total_value_usd": round(shares * price, 2) if shares is not None and price is not None else None,
        })
    return {"issuer_cik": issuer_cik, "transactions": out}


def _parse_form4_transactions(xml_text: str) -> Optional[List[Dict[str, Any]]]:
    """
    Real non-derivative (open-market common stock) transactions from a
    single Form 4's raw ownershipDocument XML. Derivative (option/RSU)
    transactions are deliberately excluded -- see _OPEN_MARKET_BUY_CODE/
    _OPEN_MARKET_SELL_CODE's own docstring for the rationale; this module
    only needs the real open-market P/S signal, not the full derivative
    transaction table.

    Every field the document does not carry is None (a missing price is not
    0.0, a missing owner is not "UNKNOWN", a missing relationship is not
    "OTHER"). Returns None when the XML does not parse at all -- not [],
    which would read as "this filing reported no open-market trades".
    """
    parsed = _parse_form4(xml_text)
    return None if parsed is None else parsed["transactions"]


def _raw_document_url(cik: str, accession_number: str, primary_document: str) -> str:
    """
    The real raw ownershipDocument XML lives at the accession root under
    just the primaryDocument's basename -- primaryDocument itself often
    points at an XSLT-rendered display wrapper (e.g.
    "xslF345X06/form4.xml"), but the underlying raw XML (what this module
    parses) is the SAME filename with any subdirectory prefix stripped,
    confirmed live against real SEC EDGAR filings.
    """
    accession_no_dashes = accession_number.replace("-", "")
    basename = primary_document.rsplit("/", 1)[-1]
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_no_dashes}/{basename}"


def _compute_insider_activity(ticker: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    cik = get_cik_for_ticker(ticker)
    if not cik:
        return None
    issuer_cik = _cik_int(cik)

    window_start = _days_before(as_of_date, 365)
    blocks = _load_submission_blocks(cik, as_of_date, window_start)
    if blocks is None:
        return None

    regime = _section16_regime_as_of(blocks, as_of_date)
    if regime != _REGIME_DOMESTIC:
        logger.info(
            f"[sec_form4] {ticker} as of {as_of_date}: Section 16 regime is {regime or 'unknown'} -- "
            f"Form 4 absence carries no information, insider activity UNAVAILABLE"
        )
        return None

    filings_12m = _collect_form4_filings(blocks, as_of_date, window_start)
    if filings_12m is None:
        return None

    three_months_ago = _days_before(as_of_date, 90)

    net_shares: Optional[float] = 0.0
    usd_3m: Dict[str, Optional[float]] = {"BUY": 0.0, "SELL": 0.0}
    own_filings_count = 0
    all_transactions: List[Dict[str, Any]] = []

    for filing in filings_12m:
        accession = filing.get("accessionNumber")
        primary_doc = filing.get("primaryDocument")
        if not accession or not primary_doc:
            logger.warning(f"[sec_form4] {ticker}: Form 4 listed without accession/primaryDocument ({filing}) -- aggregate UNAVAILABLE")
            return None
        xml_text = _fetch_text(_raw_document_url(cik, accession, primary_doc))
        if xml_text is None:
            logger.warning(f"[sec_form4] {ticker}: Form 4 {accession} failed to load -- aggregate UNAVAILABLE")
            return None
        parsed = _parse_form4(xml_text)
        if parsed is None or _cik_int(parsed["issuer_cik"]) is None:
            logger.warning(f"[sec_form4] {ticker}: Form 4 {accession} has no readable issuer -- aggregate UNAVAILABLE")
            return None
        if _cik_int(parsed["issuer_cik"]) != issuer_cik:
            # A company's own submissions list also carries the Form 4s it
            # filed as the REPORTING OWNER of another issuer's stock; those
            # are not trades in this company's shares.
            continue
        own_filings_count += 1

        for tx in parsed["transactions"]:
            side = tx["transaction_type"]
            shares = tx["shares_count"]
            if net_shares is not None:
                net_shares = None if shares is None else net_shares + (shares if side == "BUY" else -shares)
            if usd_3m[side] is not None:
                tx_date = tx["filing_date"]
                if tx_date is None:
                    usd_3m[side] = None
                elif tx_date >= three_months_ago:
                    value = tx["total_value_usd"]
                    usd_3m[side] = None if value is None else usd_3m[side] + value
            all_transactions.append(tx)

    return {
        "net_shares_bought_sold": round(net_shares, 2) if net_shares is not None else None,
        "filings_count_12m": own_filings_count,
        "buying_3m_usd": round(usd_3m["BUY"], 2) if usd_3m["BUY"] is not None else None,
        "selling_3m_usd": round(usd_3m["SELL"], 2) if usd_3m["SELL"] is not None else None,
        "transactions": all_transactions,
        "provenance": PROVENANCE_SEC_FORM4,
    }


def compute_point_in_time_insider_activity(ticker: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """
    Real, point-in-time insider-activity aggregate as of as_of_date: net
    open-market shares bought/sold (trailing 12mo), a real count of Form 4
    filings about this issuer's stock (any transaction type, trailing 12mo),
    real buying/selling USD (trailing 3mo, open-market only), and the
    individual real transactions themselves.

    Returns None (never fabricated) when this ticker has no real CIK, when
    the issuer was not demonstrably inside the Section 16 reporting regime
    as of the date (a foreign private issuer, or no regime-deciding form
    visible), or when any Form 4 in the window failed to load or parse. A
    domestic filer with genuinely zero qualifying Form 4 filings in the
    window returns a real, honest all-zero result (still
    PROVENANCE_SEC_FORM4, since the absence itself is real knowledge there).
    Inside a returned aggregate, net_shares_bought_sold is None when any
    transaction lacks a share count, and buying_3m_usd / selling_3m_usd is
    None when any transaction on that side lacks a date or, inside the
    3-month window, a price.
    """
    cache_key = f"{ticker.upper()}_{as_of_date}"
    if cache_key in _insider_activity_cache:
        return _insider_activity_cache[cache_key]
    result = _compute_insider_activity(ticker, as_of_date)
    _insider_activity_cache[cache_key] = result
    return result
