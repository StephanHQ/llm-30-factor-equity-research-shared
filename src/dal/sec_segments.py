"""Business segment results, read from the annual report's own XBRL (2026-10-07).

WHY
SEC's company-facts API -- the source of every other filed figure in this
engine -- carries only facts without dimensions: the consolidated statements.
A business segment's sales and operating profit are dimensional facts, so the
analysis had none of them. Lockheed's 10-K gives its outlook for the segments
("Total business segment operating margin in 2021 is expected to be
approximately 11.0%"), and the runs of 2026-10-07 set that against the one
margin they had, the 13.2% consolidated one -- which holds USD 1.49bn the
segments do not, the pension (FAS/CAS) adjustment above all -- and read 220
basis points of compression. The segments had earned 10.9% in 2020. The step
check caught the comparison in Factors 8, 13 and 14, and Factors 13, 14 and 20
each named the 2020 segment margin among the data they lacked.

WHAT IT READS
The XBRL instance of the latest annual report (10-K, 20-F or 40-F) filed on or
before the date, for the fiscal year it reports and the year before: each
business segment's revenue and operating profit (us-gaap
StatementBusinessSegmentsAxis, ifrs-full SegmentsAxis), the segments' total
operating profit as the filing tags it (the consolidation axis's
operating-segments member), and the consolidated revenue and operating
income. A fact also split by customer, region or product is not a segment's
figure and is skipped. Nothing is estimated: a total the filing does not tag
is shown as not tagged, and the only arithmetic is a margin and the
difference between the two filed totals.
"""
from __future__ import annotations

import logging
import re
import xml.etree.ElementTree as ET
from datetime import date
from typing import Any, Dict, Optional, Tuple

from . import http_breaker
from .fx import money
from .sec_edgar import get_cik_for_ticker, sec_headers

logger = logging.getLogger(__name__)

PROV_FILED = "SEC_XBRL_FILING"

_ANNUAL_FORMS = ("10-K", "20-F", "40-F")
_XBRLI = "{http://www.xbrl.org/2003/instance}"
_XBRLDI = "{http://xbrl.org/2006/xbrldi}"
_SEGMENT_AXES = ("StatementBusinessSegmentsAxis", "SegmentsAxis")
_CONSOLIDATION_AXES = ("ConsolidationItemsAxis", "SegmentConsolidationItemsAxis")
# The segments' total, on either axis (Cameco tags its reportable segments'
# total on the segments axis itself).
_TOTAL_MEMBERS = ("OperatingSegmentsMember", "ReportableSegmentsMember")
_NOT_SEGMENTS = ("CorporateNonSegmentMember", "SegmentReconcilingItemsMember", "IntersegmentEliminationMember",
                 "MaterialReconcilingItemsMember", "EliminationOfIntersegmentAmountsMember",
                 "UnallocatedAmountsMember")
_OPERATING_PROFIT = ("OperatingIncomeLoss", "ProfitLossFromOperatingActivities")
# A segment's profit is the measure its filing tags for it -- an IFRS filer
# may report its segments' gross profit only -- and is named with it.
_SEGMENT_PROFIT = (("OperatingIncomeLoss", "operating profit"),
                   ("ProfitLossFromOperatingActivities", "operating profit"),
                   ("GrossProfit", "gross profit"))
_MINOR_WORDS = frozenset("and of the for in on to".split())
_WHOLE, _SEGMENTS = "", "*"   # where a fact applies: the company, the segments' total, or a segment

_MEMO: Dict[Tuple[str, str], Optional[Dict[str, Any]]] = {}


def _local(qname: Optional[str]) -> str:
    """'us-gaap:OperatingSegmentsMember' or '{ns}OperatingIncomeLoss' -> the name alone."""
    return (qname or "").strip().split("}")[-1].split(":")[-1]


def _standard(tag: str) -> bool:
    """A us-gaap or ifrs-full element. A filer's own extension elements name
    the same things in its own words, which cannot be matched."""
    return "fasb.org/us-gaap/" in tag or "/ifrs-full" in tag


def segment_name(member: str) -> str:
    """'lmt:RotaryAndMissionSystemsMember' -> 'Rotary and Mission Systems'."""
    words = re.findall(r"[A-Z]+(?=[A-Z][a-z]|\d|$)|[A-Z]?[a-z]+|\d+", _local(member).removesuffix("Member"))
    return " ".join(w.lower() if i and w.lower() in _MINOR_WORDS else w for i, w in enumerate(words))


def _same_segment(member: str) -> str:
    """One key for a segment's spellings: Cameco tags one segment's revenue
    under FuelServiceMember and its contract revenue under FuelServicesMember."""
    return re.sub(r"s(?=[A-Z]|$)", "", _local(member).removesuffix("Member")).lower()


def _days(start: str, end: str) -> int:
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def parse_segment_results(instance: bytes, fiscal_year_end: str) -> Optional[Dict[str, Any]]:
    """Segment results from one XBRL instance -- {"currency", "years": {year
    end: {"segments": [{"name", "revenue", "profit", "measure"}],
    "segment_operating_profit", "revenue", "operating_income"}}} -- for the
    fiscal year to `fiscal_year_end` and the one before; None when the filing
    tags no segment figure for that year."""
    from .fundamentals_history import _XBRL_CONCEPT_MAP, _revenue_of_filing

    root = ET.fromstring(instance)
    contexts: Dict[str, Tuple[str, str, Dict[str, str]]] = {}
    for ctx in root.iter(f"{_XBRLI}context"):
        period = ctx.find(f"{_XBRLI}period")
        start = period.findtext(f"{_XBRLI}startDate") if period is not None else None
        end = period.findtext(f"{_XBRLI}endDate") if period is not None else None
        if not start or not end or ctx.find(f".//{_XBRLDI}typedMember") is not None:
            continue
        dims = {_local(m.get("dimension")): _local(m.text) for m in ctx.iter(f"{_XBRLDI}explicitMember")}
        contexts[ctx.get("id") or ""] = (start.strip(), end.strip(), dims)
    currencies = {u.get("id"): _local(u.findtext(f"{_XBRLI}measure")) for u in root.iter(f"{_XBRLI}unit")}

    year_ends = {fiscal_year_end}
    prior = [e for _, e, _ in contexts.values() if 350 <= _days(e, fiscal_year_end) <= 380]
    if prior:
        year_ends.add(max(prior))
    revenue_aliases = set(_XBRL_CONCEPT_MAP["total_revenue"])
    wanted = revenue_aliases | {c for c, _ in _SEGMENT_PROFIT}

    # (year end, where, concept) -> (value, tagged as an operating segment's)
    found: Dict[Tuple[str, str, str], Tuple[float, bool]] = {}
    names: Dict[str, str] = {}
    currency: Optional[str] = None
    for el in root:
        if not isinstance(el.tag, str) or not _standard(el.tag) or _local(el.tag) not in wanted:
            continue
        concept = _local(el.tag)
        ctx = contexts.get(el.get("contextRef") or "")
        text = (el.text or "").strip()
        if ctx is None or not text:
            continue
        start, end, dims = ctx
        if end not in year_ends or not 350 <= _days(start, end) <= 380:
            continue
        segment = next((m for a, m in dims.items() if a in _SEGMENT_AXES), None)
        consolidation = next((m for a, m in dims.items() if a in _CONSOLIDATION_AXES), None)
        if len(dims) > (segment is not None) + (consolidation is not None):
            continue                      # also split by customer, region, product ...
        if consolidation is not None and consolidation not in _TOTAL_MEMBERS:
            continue                      # eliminations, reconciling items
        if segment in _NOT_SEGMENTS:
            continue
        try:
            value = float(text)
        except ValueError:
            continue
        if segment is None or segment in _TOTAL_MEMBERS:
            where = _SEGMENTS if (segment or consolidation) else _WHOLE
        else:
            where = _same_segment(segment)
            names[where] = min(names.get(where, segment), segment)
        key = (end, where, concept)
        as_segment = segment is not None and consolidation is not None
        # One figure per segment: the one tagged as an operating segment's
        # where the filing tags it both ways.
        if key in found and (found[key][1] or not as_segment):
            continue
        found[key] = (value, as_segment)
        currency = currency or currencies.get(el.get("unitRef"))

    def revenue(end: str, where: str) -> Optional[float]:
        values = {c: v for (e, w, c), (v, _) in found.items() if e == end and w == where and c in revenue_aliases}
        return _revenue_of_filing(values) if values else None

    def profit(end: str, where: str, measures) -> Tuple[Optional[float], Optional[str]]:
        return next(((found[(end, where, c)][0], label) for c, label in measures if (end, where, c) in found),
                    (None, None))

    operating = tuple((c, "operating profit") for c in _OPERATING_PROFIT)
    years: Dict[str, Dict[str, Any]] = {}
    for end in sorted(year_ends):
        members = sorted({w for (e, w, _) in found if e == end and w not in (_WHOLE, _SEGMENTS)})
        total = profit(end, _SEGMENTS, operating)[0]
        if not members and total is None:
            continue
        segments = []
        for m in members:
            value, measure = profit(end, m, _SEGMENT_PROFIT)
            segments.append({"name": segment_name(names[m]), "revenue": revenue(end, m),
                             "profit": value, "measure": measure})
        years[end] = {"segments": segments,
                      "segment_operating_profit": total,
                      "revenue": revenue(end, _WHOLE) or revenue(end, _SEGMENTS),
                      "operating_income": profit(end, _WHOLE, operating)[0]}
    if fiscal_year_end not in years:
        return None
    return {"currency": currency, "years": years}


def _latest_annual_report(sec_symbol: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """Form, filing date, fiscal year end and accession of the latest annual
    report filed on or before as_of_date."""
    from .sec_text_fetcher import SECTextFetcher
    recent = SECTextFetcher().filing_columns(sec_symbol, as_of_date, forms=_ANNUAL_FORMS)
    for i, form in enumerate(recent.get("form", [])):
        filed = recent.get("filingDate", [""])[i]
        report_date = recent.get("reportDate", [""])[i]
        if form in _ANNUAL_FORMS and filed and filed <= as_of_date and report_date:
            return {"form": form, "filed": filed, "fiscal_year_end": report_date,
                    "accession": recent.get("accessionNumber", [""])[i]}
    return None


_INSTANCES: Dict[Tuple[int, str], Optional[bytes]] = {}


def _instance(cik: int, accession: str) -> Optional[bytes]:
    """The filing's XBRL instance: the one extracted from its inline XBRL
    ("..._htm.xml"), else its largest .xml that is not a linkbase or summary.
    The last few are kept for the process: the segments and the federal
    government's share of revenue (src/dal/federal_exposure.py) read the same
    one."""
    key = (cik, accession)
    if _INSTANCES.get(key) is None:           # a failed fetch is not kept
        _INSTANCES[key] = _fetch_instance(cik, accession)
        while len(_INSTANCES) > 4:
            _INSTANCES.pop(next(iter(_INSTANCES)))
    return _INSTANCES[key]


def _fetch_instance(cik: int, accession: str) -> Optional[bytes]:
    folder = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}"
    res = http_breaker.get(f"{folder}/index.json", headers=sec_headers(), timeout=15)
    if res.status_code != 200:
        return None
    items = res.json().get("directory", {}).get("item", [])
    names = [(it.get("name", ""), int(it.get("size") or 0)) for it in items]
    inline = [n for n, _ in names if n.endswith("_htm.xml")]
    plain = sorted(((s, n) for n, s in names if n.endswith(".xml") and n != "FilingSummary.xml"
                    and not re.search(r"_(cal|def|lab|pre)\.xml$", n)), reverse=True)
    name = inline[0] if inline else (plain[0][1] if plain else None)
    if name is None:
        return None
    res = http_breaker.get(f"{folder}/{name}", headers=sec_headers(), timeout=60)
    return res.content if res.status_code == 200 else None


def segment_results(sec_symbol: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """parse_segment_results for the latest annual report filed on or before
    as_of_date, with its form, filing date, fiscal year end and accession;
    None when there is none or it tags no segment figure."""
    key = (sec_symbol.upper(), as_of_date)
    if key in _MEMO:
        return _MEMO[key]
    result = None
    report = _latest_annual_report(sec_symbol, as_of_date)
    cik = get_cik_for_ticker(sec_symbol)
    if report and cik:
        instance = _instance(int(cik), report["accession"])
        parsed = parse_segment_results(instance, report["fiscal_year_end"]) if instance else None
        if parsed:
            result = {**report, **parsed}
    _MEMO[key] = result
    return result


def _margin(profit: Optional[float], revenue: Optional[float]) -> str:
    return f" ({profit / revenue * 100:.1f}%)" if profit is not None and revenue else ""


def segment_results_text(results: Dict[str, Any]) -> str:
    """One line for the dossier: the latest year's segments, their total with
    the year before's, and the consolidated operating income beside it."""
    ccy = results.get("currency")
    end = results["fiscal_year_end"]
    years = results["years"]
    latest = years[end]

    def amount(v: Optional[float]) -> str:
        # In millions, as a filing's tables give them, so a figure quoted from
        # the filing text is the figure here.
        spec = ",.0f" if v is not None and abs(v) >= 1e8 else ",.1f"
        return money(v, ccy, spec, "M", unavailable="not tagged")

    text = f"fiscal year to {end}, from the {results['form']} filed {results['filed']}: "
    if latest["segments"]:
        text += "; ".join(f"{s['name']} revenue {amount(s['revenue'])}, {s['measure'] or 'profit'} "
                          f"{amount(s['profit'])}{_margin(s['profit'], s['revenue'])}"
                          for s in latest["segments"]) + ". "
    total, revenue = latest["segment_operating_profit"], latest["revenue"]
    if total is None:
        text += "The filing tags no total of the segments' operating profit. "
    else:
        text += f"Total business segment operating profit {amount(total)}"
        if revenue:
            text += f", {total / revenue * 100:.1f}% of revenue of {amount(revenue)}"
        before = [e for e in years if e < end and years[e]["segment_operating_profit"] is not None]
        if before:
            b = years[before[-1]]
            margin = (f", {b['segment_operating_profit'] / b['revenue'] * 100:.1f}%" if b["revenue"] else "")
            text += f" (fiscal year to {before[-1]}: {amount(b['segment_operating_profit'])}{margin})"
        text += ". "
    op = latest["operating_income"]
    if op is not None:
        text += f"Consolidated operating income {amount(op)}{_margin(op, revenue)}"
        if total is not None:
            gap = op - total
            text += (f": {amount(abs(gap))} {'more' if gap >= 0 else 'less'} than the segments' total, "
                     f"from items not allocated to them")
        text += "."
    return text.strip()
