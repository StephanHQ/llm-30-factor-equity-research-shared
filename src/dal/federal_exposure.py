"""Which federal agencies regulate a company, and whether the federal government is a
major customer and which agency pays it -- read from the company's own annual report and
the government's own registers at the analysis date (2026-10-08). The functions for the
second half (tagged_government_share, federal_awards, federal_customer) say how below.

WHY
Until 2026-10-08 a hand-made table chose them by industry
(policy_momentum._INDUSTRY_AGENCIES): five industries had regulators of their
own -- exactly the industries of five of the six held-out case studies -- and
every other company inherited its sector's. A railroad was read against the
Department of Defense; a bank, a utility, a REIT and a retailer had no
regulator at all. A company's annual report names the agencies that regulate
it, and the Federal Register keeps the list of the agencies there are, so
neither needs a table.

WHAT IT READS
The latest annual report -- or prospectus -- filed on or before the date
(SECTextFetcher.latest_filing, the filing the dossier and peer discovery
read). Mentions are counted in its business and risk-factor sections (Items 1
to 2 of a 10-K, up to its legal proceedings; Items 3 and 4 of a 20-F), or in
the whole document where it has no such items (a Canadian annual information
form, a prospectus). Lawsuits, exhibits and the financial statements stay out
where the sections can be found.

An agency is named when the filing writes its name as the Federal Register
lists it, or in the order a filing writes a department ("Department of
Defense" for "Defense Department"; "and" for "&"). Its mentions are that name,
the short form the filing defines right after it ("(DoD)", '(the "FDA")') and
the register's own short form ("FERC"). Which forms are the agency's is read
from the whole filing: Duke Energy's and Pfizer's 10-Ks define "FERC" and
"FDA" in a glossary ahead of Item 1 and write only the short form after it.
Code reads the names and no model is asked, so an agency the register does not
list is never named.

Left out: the Securities and Exchange Commission and the Internal Revenue
Service, which every listed company answers to; and one-word names (the
register's "ACTION" matched capitalised headings).

Point-in-time: the filing is the one on file at the date. The register is
today's, so an agency renamed since is missed under its old name; an agency
created since cannot be named in an older filing.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
import uuid
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Tuple

from . import http_breaker
from .sqlite_cache import resolve_cache_dir

logger = logging.getLogger(__name__)

_REGISTER_URL = "https://www.federalregister.gov/api/v1/agencies"
_UA = {"User-Agent": "AI-Stock-Analyst research (contact: repo owner)"}
_REGISTER_MAX_AGE_S = 30 * 24 * 3600

# Every company listed in the US answers to these two; their names say nothing
# about its business.
EVERY_LISTED_COMPANY = frozenset({"securities-and-exchange-commission", "internal-revenue-service"})

# ENGINEERING JUDGMENT, not a course rule: which of the agencies a filing names
# are its regulators -- the most-named, up to MAX_REGULATORS, each named at
# least MIN_MENTIONS times in the sections read, and each measured on its own.
# Fewer mentions are incidental: NASA three times in Lockheed's Items 1 to 1B,
# the Patent and Trademark Office in a retailer's. A floor relative to the
# most-named agency was tried and dropped: it cut US Bancorp's Comptroller of
# the Currency (19 mentions beside the Federal Reserve's 70) and Alphatec's
# Medicare & Medicaid Services (6 beside the FDA's 89) -- the regulator of a
# national bank, and the payer whose rules decide a spinal implant's price.
MIN_MENTIONS = 5
MAX_REGULATORS = 3

_ALIAS = re.compile(r'\s*\((?:the\s+)?["“]?([A-Z][A-Za-z&.\- ]{1,30}?)["”]?\)')


@dataclass(frozen=True)
class Agency:
    slug: str            # "federal-energy-regulatory-commission"
    name: str            # "Federal Energy Regulatory Commission"
    short_name: str      # "FERC" ("" when the register gives none)


_REGISTER: Optional[List[Agency]] = None


def _register_path() -> str:
    d = os.path.join(resolve_cache_dir()[0], "policy_momentum")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "federal_register_agencies.json")


def agency_register() -> List[Agency]:
    """Every agency the Federal Register lists, kept on disk for 30 days; []
    when it cannot be read and nothing is kept."""
    global _REGISTER
    if _REGISTER is not None:
        return _REGISTER
    path = _register_path()
    payload = None
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < _REGISTER_MAX_AGE_S:
        try:
            with open(path, encoding="utf-8") as fh:
                payload = json.load(fh)
        except (OSError, json.JSONDecodeError):
            payload = None
    if payload is None:
        try:
            res = http_breaker.get(_REGISTER_URL, headers=_UA, timeout=60)
            res.raise_for_status()
            payload = res.json()
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh)
        except Exception as exc:
            logger.warning("Federal Register agency list unavailable: %r", exc)
            if os.path.exists(path):           # an old list beats none
                with open(path, encoding="utf-8") as fh:
                    payload = json.load(fh)
            else:
                return []
    _REGISTER = [Agency(str(a.get("slug") or ""), str(a.get("name") or "").strip(),
                        str(a.get("short_name") or "").strip())
                 for a in payload if a.get("slug") and a.get("name")]
    return _REGISTER


# ---------------------------------------------------------------------------
# The text
# ---------------------------------------------------------------------------
def clean(text: str) -> str:
    """One space for every run of whitespace (a name broken across lines is
    still the name), and the ampersand HTML left behind."""
    return re.sub(r"\s+", " ", text.replace("&amp;", "&").replace(" ", " "))


def business_and_risk_text(text: str) -> Tuple[str, str]:
    """(the business and risk-factor sections, which part was read). The
    longest span between the headings is the body -- the table of contents
    holds the same headings a few words apart."""
    t = clean(text)
    for pattern, part in (
            # "Items 1. and 2. Business and Properties" (Freeport) as well as "Item 1. Business".
            (r"items?\s*1\.?\s*(?:and\s*2\.?\s*)?business(.*?)item\s*3\.?\s*legal\s+proceedings",
             "Items 1 to 2 (business, risk factors and properties)"),
            (r"item\s*3\.?\s*key\s+information(.*?)item\s*5\.?\s*operating", "Items 3 and 4 (risk factors and the company)")):
        best = ""
        for m in re.finditer(pattern, t, re.IGNORECASE):
            if len(m.group(1)) > len(best):
                best = m.group(1)
        if len(best) >= 5000:
            return best, part
    return t, "the whole document"


def _name_forms(name: str) -> List[str]:
    forms = [name]
    if name.endswith(" Department"):
        base = name[: -len(" Department")]
        forms += [f"Department of {base}", f"Department of the {base}"]
    forms += [f.replace(" & ", " and ") for f in forms if " & " in f]
    return forms


def _usable_alias(alias: str) -> bool:
    """An abbreviation ("DoD", "FDA") or a name of several capitalised words
    ("Federal Reserve") -- never a word like "Commission" or "Board", whose every
    later use would count."""
    words = alias.split()
    if len(words) >= 2:
        return all(w[:1].isupper() for w in words if w.lower() not in ("of", "and", "the", "for", "&"))
    return sum(c.isupper() for c in alias) >= 2


def _count(form: str, text: str) -> int:
    if form not in text:
        return 0
    return len(re.findall(r"(?<![A-Za-z0-9])" + re.escape(form) + r"(?![A-Za-z0-9])", text))


def agencies_named(sections: str, register: List[Agency],
                   whole: Optional[str] = None) -> List[Tuple[Agency, int]]:
    """(agency, mentions in `sections`) for every listed agency the filing
    names, most-named first; never the SEC or the IRS, never a one-word name.
    `whole` is the entire filing, where the names and the short forms they are
    given are found (a glossary sits ahead of the sections); the sections
    themselves when omitted."""
    whole = sections if whole is None else whole
    found: List[Tuple[Agency, int]] = []
    for agency in register:
        if agency.slug in EVERY_LISTED_COMPANY or " " not in agency.name:
            continue
        names = [f for f in _name_forms(agency.name) if f in whole]
        if not names:
            continue
        forms = set(names)
        for name in names:
            for m in re.finditer(re.escape(name), whole):
                d = _ALIAS.match(whole, m.end())
                if d and _usable_alias(d.group(1).strip()):
                    forms.add(d.group(1).strip())
        short = agency.short_name
        if len(short) >= 3 and sum(c.isupper() for c in short) >= 2:
            forms.add(short)
        mentions = sum(_count(f, sections) for f in forms)
        if mentions:
            found.append((agency, mentions))
    found.sort(key=lambda x: (-x[1], x[0].name))
    return found


def select_regulators(named: List[Tuple[Agency, int]]) -> List[Tuple[Agency, int]]:
    """The agencies measured as the company's regulators (see MIN_MENTIONS)."""
    return [(a, n) for a, n in named if n >= MIN_MENTIONS][:MAX_REGULATORS]


@dataclass
class Regulators:
    filing: str                              # "10-K filed 2021-01-28"
    part: str                                # which part of it was read
    selected: List[Tuple[Agency, int]]       # measured
    named: List[Tuple[Agency, int]]          # every listed agency it names, for the record


# ---------------------------------------------------------------------------
# The federal government as a customer
# ---------------------------------------------------------------------------
_XBRLI = "{http://www.xbrl.org/2003/instance}"
_XBRLDI = "{http://xbrl.org/2006/xbrldi}"
_REVENUE = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
            "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "SalesRevenueGoodsNet",
            "Revenue")
_CUSTOMER_AXIS = "MajorCustomersAxis"
_CONCENTRATION_AXES = frozenset({"ConcentrationRiskByTypeAxis", "ConcentrationRiskByBenchmarkAxis"})
# The whole US federal government as filers name the member they make for it:
# lmt:USGovernmentMember, gd:U.S.GovernmentMember, hii:U.S.FederalGovernmentMember,
# UnitedStatesGovernment..., FederalGovernment... -- never a state, local or
# foreign government, nor one agency (General Dynamics tags its DoD and non-DoD
# parts beside the whole, which is why the largest is taken).
_WHOLE_US_GOVERNMENT = re.compile(r"^(?:(?:us|unitedstates)(?:federal)?|federal)government", re.IGNORECASE)
MAJOR_CUSTOMER_SHARE = 0.10   # ASC 280-10-50-42; the federal government counts as one customer


def _local(qname: Optional[str]) -> str:
    return (qname or "").strip().split("}")[-1].split(":")[-1]


def _member(qname: Optional[str]) -> str:
    return _local(qname).replace(".", "").removesuffix("Member")


def tagged_government_share(instance: bytes, fiscal_year_end: str) -> Dict[str, Any]:
    """The US federal government's share of revenue for the fiscal year the
    annual report covers, as its XBRL tags it, and that year's revenue:
    {"share", "how", "revenue"} (each None where not tagged).

    First the revenue tagged on the major-customers axis for the whole federal
    government, over the same concept's total; else a concentration percentage
    tagged for that member (not a bound -- Huntington Ingalls tags "over 95%"
    on a range axis). A share tagged on the generic government-contracts member
    does not say which government and is not taken."""
    out: Dict[str, Any] = {"share": None, "how": None, "revenue": None}
    try:
        root = ET.fromstring(instance)
    except ET.ParseError:
        return out
    contexts: Dict[str, Dict[str, str]] = {}
    for c in root.iter(f"{_XBRLI}context"):
        p = c.find(f"{_XBRLI}period")
        start = p.findtext(f"{_XBRLI}startDate") if p is not None else None
        end = p.findtext(f"{_XBRLI}endDate") if p is not None else None
        if not start or not end or c.find(f".//{_XBRLDI}typedMember") is not None:
            continue
        start, end = start.strip(), end.strip()
        if end != fiscal_year_end or not 350 <= (date.fromisoformat(end) - date.fromisoformat(start)).days <= 380:
            continue                                   # the year the report covers, nothing else
        contexts[c.get("id") or ""] = {_local(m.get("dimension")): _local(m.text)
                                       for m in c.iter(f"{_XBRLDI}explicitMember")}
    totals: Dict[str, float] = {}
    by_member: Dict[str, List[Tuple[float, str]]] = {}
    tagged: List[Tuple[float, str]] = []
    for el in root:
        if not isinstance(el.tag, str) or ("fasb.org/us-gaap/" not in el.tag and "/ifrs-full" not in el.tag):
            continue
        dims = contexts.get(el.get("contextRef") or "")
        if dims is None:
            continue
        try:
            value = float((el.text or "").strip())
        except ValueError:
            continue
        concept = _local(el.tag)
        if concept in _REVENUE:
            if not dims:
                totals[concept] = max(totals.get(concept, value), value)
            elif set(dims) == {_CUSTOMER_AXIS} and _WHOLE_US_GOVERNMENT.match(_member(dims[_CUSTOMER_AXIS])):
                by_member.setdefault(concept, []).append((value, dims[_CUSTOMER_AXIS]))
        elif (concept == "ConcentrationRiskPercentage1" and _CUSTOMER_AXIS in dims
              and not set(dims) - _CONCENTRATION_AXES - {_CUSTOMER_AXIS}
              and _WHOLE_US_GOVERNMENT.match(_member(dims[_CUSTOMER_AXIS]))):
            tagged.append((value, dims[_CUSTOMER_AXIS]))
    out["revenue"] = max((v for c, v in totals.items()
                          if c != "RevenueFromContractWithCustomerIncludingAssessedTax"), default=None)
    for concept, members in by_member.items():
        if totals.get(concept):
            value, member = max(members)
            out.update(share=value / totals[concept], how=f"revenue tagged {member} / {concept}")
            return out
    if tagged:
        value, member = max(tagged)
        out.update(share=value, how=f"concentration percentage tagged {member}")
    return out


# ---------------------------------------------------------------------------
# Who pays it: USAspending, the company identified exactly
# ---------------------------------------------------------------------------
_USASPENDING = "https://api.usaspending.gov/api/v2"
_CONTRACTS = ["A", "B", "C", "D"]
_LEGAL_FORMS = frozenset({"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LLC", "LTD",
                          "LIMITED", "LP", "LLP", "PLC", "NV", "SA", "AG", "SE"})
# USAspending publishes Defense and Army Corps of Engineers contracts 90 days
# after the period: a federal year that ended on 30 September was whole on the
# record from about 31 December.
_PUBLICATION_LAG_DAYS = 92


def recipient_key(name: str) -> str:
    """A name as SEC and USAspending are compared: capitals, no SEC state tag,
    "&" as AND, no full stops or apostrophes, no leading THE and no legal form
    -- "HUNTINGTON INGALLS INDUSTRIES, INC." and "HUNTINGTON INGALLS
    INDUSTRIES INC" agree. HOLDINGS stays: Leidos's and Booz Allen's parents
    are their holding companies."""
    s = re.sub(r"\s*/[A-Z]{2,5}/?\s*$", "", name.upper()).replace("&", " AND ")
    s = re.sub(r"[^A-Z0-9 ]+", " ", re.sub(r"[.'’]", "", s))
    words = s.split()
    if words[:1] == ["THE"]:
        words = words[1:]
    while words and words[-1] in _LEGAL_FORMS:
        words.pop()
    return " ".join(words)


def _keywords(name: str) -> List[str]:
    """What USAspending's recipient list is searched by: the first two words
    of the name before its legal form, as written ("FREEPORT-MCMORAN"), then
    the first alone."""
    words = [w.strip(".,;:") for w in re.sub(r"\s*/[A-Z]{2,5}/?\s*$", "", name.upper()).split()]
    core: List[str] = []
    for w in words:
        if re.sub(r"[^A-Z0-9]", "", w) in _LEGAL_FORMS:
            break
        core.append(w)
    core = [w for w in core if w] or words[:1]
    return [" ".join(core[:2]), core[0]] if len(core) > 1 else core[:1]


def published_fiscal_year(as_of: date) -> int:
    """The last federal fiscal year whose contracts were all on USAspending's
    record at the date (the year ends 30 September; _PUBLICATION_LAG_DAYS)."""
    return as_of.year if as_of >= date(as_of.year, 9, 30) + timedelta(days=_PUBLICATION_LAG_DAYS) else as_of.year - 1


def _usaspending(method: str, path: str, body: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """One USAspending API call, kept on disk; None when it did not answer.
    Its recipient list answers HTTP 500 now and then, so a failure is asked
    twice more."""
    key = hashlib.sha1((method + path + json.dumps(body, sort_keys=True)).encode()).hexdigest()
    folder = os.path.join(resolve_cache_dir()[0], "policy_momentum", "usaspending")
    os.makedirs(folder, exist_ok=True)
    path_on_disk = os.path.join(folder, f"{key}.json")
    if os.path.exists(path_on_disk):
        try:
            with open(path_on_disk, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, json.JSONDecodeError):
            pass
    for attempt in range(3):
        try:
            if method == "GET":
                res = http_breaker.get(_USASPENDING + path, params=body, headers=_UA, timeout=90)
            else:
                res = http_breaker.post(_USASPENDING + path, json=body, headers=_UA, timeout=90)
        except Exception as exc:
            logger.warning("USAspending %s: %r", path, exc)
            return None
        if res.status_code == 200:
            payload = res.json()
            with open(path_on_disk, "w", encoding="utf-8") as fh:
                json.dump(payload, fh)
            return payload
        if res.status_code < 500:
            logger.warning("USAspending %s: HTTP %s", path, res.status_code)
            return None
        time.sleep(2 * (attempt + 1))
    return None


_TOPTIER: Optional[Dict[int, Dict[str, Any]]] = None


def _toptier_agencies() -> Dict[int, Dict[str, Any]]:
    """USAspending's agencies by id, with the toptier code its budget
    endpoint takes (Defense 1173 -> "097")."""
    global _TOPTIER
    if _TOPTIER is None:
        payload = _usaspending("GET", "/references/toptier_agencies/", {})
        _TOPTIER = {int(a["agency_id"]): a for a in (payload or {}).get("results") or [] if a.get("agency_id")}
    return _TOPTIER


def _recipient_id(uei: str, level: str) -> str:
    return f"{uuid.UUID(hashlib.md5(('UEI-' + uei.upper()).encode()).hexdigest())}-{level}"


def federal_awards(names: List[str], as_of_date: str) -> Optional[Dict[str, Any]]:
    """Contract obligations to the company in the last federal fiscal year on
    the record at the date, by the agency that funded them: {"fiscal_year",
    "total_usd", "agencies": [{"name", "toptier_code", "amount_usd"}] (largest
    first), "recipient"}. A company with no recipient of its name has none
    (total 0); None when USAspending did not answer.

    The company is the recipient whose name, as `recipient_key` compares it,
    is one SEC records for it now or before ("TARGET" matches 33 others), at
    the parent level -- which brings in the subsidiaries that record it as
    their parent -- and of several such parents the one with the most in the
    year, joined by any that shares its DUNS number. The agency is the funding
    one: Booz Allen's contracts are 29% "awarded" by GSA for other agencies.
    Not point-in-time: names and parents are today's, and a year's total
    holds the corrections made since."""
    fy = published_fiscal_year(date.fromisoformat(as_of_date[:10]))
    keys = {recipient_key(n) for n in names if n}
    candidates: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for phase in (0, 1):
        for name in names:
            words = _keywords(name)
            if phase >= len(words):
                continue
            listing = _usaspending("POST", "/recipient/", {"keyword": words[phase], "award_type": "all",
                                                           "limit": 1000, "page": 1, "order": "desc",
                                                           "sort": "amount"})
            if listing is None:
                return None
            for row in listing.get("results") or []:
                if (row.get("recipient_level") in ("P", "R") and row.get("uei")
                        and recipient_key(row.get("name") or "") in keys):
                    candidates[(row["uei"], row["recipient_level"])] = row
        if candidates:
            break
    pool = [r for (_, level), r in candidates.items() if level == "P"] or list(candidates.values())
    out: Dict[str, Any] = {"fiscal_year": fy, "total_usd": 0.0, "agencies": [], "recipient": None}
    if not pool:
        return out
    by_uei: Dict[str, List[Dict[str, Any]]] = {}
    for row in pool:
        payload = _usaspending("POST", "/search/spending_by_category/funding_agency/", {
            "filters": {"recipient_id": _recipient_id(row["uei"], row["recipient_level"]),
                        "time_period": [{"start_date": f"{fy - 1}-10-01", "end_date": f"{fy}-09-30"}],
                        "award_type_codes": _CONTRACTS},
            "limit": 100, "page": 1})
        if payload is None:
            return None
        by_uei[row["uei"]] = payload.get("results") or []
    totals = {u: sum(float(r.get("amount") or 0.0) for r in rows) for u, rows in by_uei.items()}
    anchor = max(pool, key=lambda r: totals[r["uei"]])
    joined = [r for r in pool if r is anchor or (r.get("duns") and r.get("duns") == anchor.get("duns"))]
    amounts: Dict[int, float] = {}
    names_by_id: Dict[int, str] = {}
    for row in joined:
        for r in by_uei[row["uei"]]:
            if r.get("id") is None:
                continue
            amounts[int(r["id"])] = amounts.get(int(r["id"]), 0.0) + float(r.get("amount") or 0.0)
            names_by_id[int(r["id"])] = str(r.get("name") or "")
    toptier = _toptier_agencies()
    out.update({
        "total_usd": sum(amounts.values()),
        "recipient": anchor.get("name"),
        "agencies": [{"name": names_by_id[i], "amount_usd": a,
                      "toptier_code": (toptier.get(i) or {}).get("toptier_code")}
                     for i, a in sorted(amounts.items(), key=lambda kv: -kv[1]) if a > 0],
    })
    return out


def federal_customer(sec_symbol: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """The US federal government as the company's customer at the date:
    {"status": "MAJOR_CUSTOMER" | "NOT_A_MAJOR_CUSTOMER" | "UNREAD",
     "share_pct", "basis", "payer", "awards"}; None without an annual report.

    The company's own annual report decides, where its XBRL tags the federal
    government's share of revenue (tagged_government_share): a major customer
    at 10% or more, the line ASC 280 draws for disclosing one. Where it tags
    none -- Booz Allen tags only its client groups, L3Harris only words --
    the federal contracts funded in the last published fiscal year decide
    against its revenue (peer_discovery.standing), and the basis says so:
    obligations run ahead of revenue, so they only screen. The payer, for a
    major customer, is the agency that funded the most of them."""
    from . import sec_segments
    from .peer_discovery import standing
    from .sec_edgar import get_cik_for_ticker
    from .sec_text_fetcher import SECTextFetcher
    cik = get_cik_for_ticker(sec_symbol)
    report = sec_segments._latest_annual_report(sec_symbol, as_of_date)
    if not cik or not report:
        return None
    instance = sec_segments._instance(int(cik), report["accession"])
    tagged = (tagged_government_share(instance, report["fiscal_year_end"]) if instance
              else {"share": None, "how": None, "revenue": None})
    awards = federal_awards(SECTextFetcher().issuer_names(sec_symbol), as_of_date)
    filing = f"{report['form']} filed {report['filed']}, fiscal year to {report['fiscal_year_end']}"
    out: Dict[str, Any] = {"status": "UNREAD", "share_pct": None, "basis": None, "payer": None,
                           "awards": awards}
    if tagged["share"] is not None:
        out.update(share_pct=round(100.0 * tagged["share"], 1), basis=f"its {filing}",
                   status="MAJOR_CUSTOMER" if tagged["share"] >= MAJOR_CUSTOMER_SHARE else "NOT_A_MAJOR_CUSTOMER")
    elif awards is not None:
        revenue = standing(sec_symbol, as_of_date)
        if revenue:
            major = awards["total_usd"] >= MAJOR_CUSTOMER_SHARE * revenue
            out.update(status="MAJOR_CUSTOMER" if major else "NOT_A_MAJOR_CUSTOMER",
                       basis=(f"federal contracts funded in FY{awards['fiscal_year']} came to 10% or more of its "
                              f"revenue (USAspending); its {report['form']} tags no federal share") if major else None)
    if out["status"] == "MAJOR_CUSTOMER" and awards and awards["agencies"]:
        out["payer"] = {**awards["agencies"][0], "fiscal_year": awards["fiscal_year"]}
    return out


def regulators_of(sec_symbol: str, as_of_date: str) -> Optional[Regulators]:
    """The agencies a company's own annual report names as regulating it, at
    the date; None when no annual report or prospectus was on file or the
    register cannot be read."""
    from .sec_text_fetcher import SECTextFetcher
    register = agency_register()
    if not register:
        return None
    filing = SECTextFetcher().latest_filing(sec_symbol, as_of_date)
    if not filing or not filing.get("text"):
        return None
    text, part = business_and_risk_text(filing["text"])
    named = agencies_named(text, register, whole=clean(filing["text"]))
    return Regulators(filing=f"{filing['form']} filed {filing['filed']}", part=part,
                      selected=select_regulators(named), named=named)
