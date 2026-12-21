"""Point-in-time US federal policy momentum, for Homm's `Politik` category.

WHY THIS EXISTS
Factor 6 asks which of five categories -- Industrie, Branche, Land, Politik,
Waehrung -- is creating the industry's momentum. Until 2026-09-15 only the first
two had a data source behind them, so the model answered `Politik` out of filing
text and inference. Measured on the six cases, the two whose step Homm decides
on policy were both divergent: he scores Alphatec's spine industry on US
partisan health policy (Republican continuity preserves five- and six-figure
procedure billing; a Democratic universal-insurance regime negotiates tariffs
down), and half his Lockheed argument is which party controls the defense
budget. Neither fact is in a 10-K.

WHAT IT MEASURES, AND WHAT IT DOES NOT
Two real, free, keyless federal sources:

  * **Federal Register** -- how much binding rulemaking a company's regulators
    published in the year before the analysis date, against the year before
    that, each regulator on its own. This is regulatory *momentum*: a
    regulator that has just issued a payment rule is acting on the industry
    now.
  * **USAspending** -- the paying agency's own obligations for the last
    federal fiscal year that had actually closed on the analysis date, against
    the prior one. This is the budget direction Homm reads off
    spending-by-president charts, taken from disbursements rather than from an
    announcement.

WHICH AGENCIES (2026-10-08)
The company's own: the regulators its latest annual report names most
(src/dal/federal_exposure.py). They used to come from a hand-made table keyed
by industry, whose five industries were those of five of the six held-out
case studies; every other company took its sector's, so a railroad was read
against the Department of Defense, and a bank, a utility, a REIT or a
retailer had no regulator at all.

It does NOT measure party control, polling, or legislative intent. Those are the
other half of his argument and are not in these sources; nothing here should be
read as supplying them.

POINT-IN-TIME, HONESTLY QUALIFIED
Federal Register documents are immutable and carry a publication date, so a
window bounded by `as_of_date` is exactly what an analyst could have read that
day. USAspending is weaker and is labelled as such: only fiscal years that had
CLOSED on the analysis date are used (FY2021 is invisible to a 2021-02-11 run,
whose last closed year is FY2020), but the agency may have RESTATED a closed
year since. The direction of a year-over-year change survives restatement; the
absolute figure is not a vintage. `budget_provenance` says this rather than
implying a precision the source does not have.

NON-US ISSUERS GET NOTHING, AND SAY SO
Both sources are US federal. For a German issuer this resolver returns
UNAVAILABLE_NON_US_ISSUER, not a US number standing in for a German one. Closing
`Politik` for the European cases needs EUR-Lex or a national equivalent; that is
a separate source, not a fallback for this one.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import requests
from . import http_breaker

from src.dal.sqlite_cache import resolve_cache_dir

logger = logging.getLogger(__name__)

_FEDREG = "https://www.federalregister.gov/api/v1/documents.json"
_USASPENDING = "https://api.usaspending.gov/api/v2/agency/{code}/budgetary_resources/"
_UA = {"User-Agent": "AI-Stock-Analyst research (contact: repo owner)"}
_TIMEOUT = 30

PROV_FULL = "REAL_FEDERAL_REGISTER+USASPENDING"
PROV_FEDREG_ONLY = "REAL_FEDERAL_REGISTER"
PROV_NON_US = "UNAVAILABLE_NON_US_ISSUER"
PROV_UNKNOWN_COUNTRY = "UNAVAILABLE_UNKNOWN_LISTING_COUNTRY"
PROV_NO_FILING = "UNAVAILABLE_NO_ANNUAL_REPORT"
PROV_NO_REGULATOR = "UNAVAILABLE_NO_REGULATOR_NAMED"
PROV_FETCH_FAILED = "UNAVAILABLE_FETCH_FAILED"


def _cache_dir() -> str:
    d = os.path.join(resolve_cache_dir()[0], "policy_momentum")
    os.makedirs(d, exist_ok=True)
    return d


def _cached_get(url: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """GET with a permanent on-disk cache.

    Every query this module makes is bounded by a historical date, so the answer
    cannot change; caching forever is correct rather than merely convenient, and
    it keeps a six-case run off the wire on the second pass.
    """
    key = hashlib.sha1(
        (url + json.dumps(params, sort_keys=True)).encode()).hexdigest()
    path = os.path.join(_cache_dir(), f"{key}.json")
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except (json.JSONDecodeError, OSError):
            pass  # a corrupt cache entry is refetched, never trusted
    try:
        resp = http_breaker.get(url, params=params, headers=_UA, timeout=_TIMEOUT)
        resp.raise_for_status()
        payload = resp.json()
    except (requests.RequestException, ValueError) as exc:
        logger.warning("policy_momentum: %s failed (%s)", url, exc)
        return None
    try:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh)
    except OSError:
        pass
    return payload


def _agency_filter_held(payload: Dict[str, Any], slugs: List[str]) -> bool:
    """Refuse a response whose own description does not name every agency asked for.

    The Federal Register echoes the query back in `description` ("Documents
    published from ... from Centers for Medicare & Medicaid Services ..."). When
    the agency condition is dropped, that clause is simply absent -- the request
    still returns 200 with a plausible count. Checking the echo is the only
    cheap way to tell a filtered answer from an unfiltered one, and an
    unfiltered one is worse than no answer: it reads as national rulemaking
    volume while claiming to be one industry's regulator.
    """
    desc = (payload.get("description") or "").lower()
    if not desc:
        return False
    for slug in slugs:
        head = slug.split("-")[0]
        if head and head not in desc.replace("&", "and"):
            logger.warning(
                "policy_momentum: Federal Register dropped the agency filter "
                "(%s not echoed in %r) -- discarding the response", slug, desc[:120])
            return False
    return True


def _fedreg_count(slugs: List[str], start: str, end: str) -> Optional[int]:
    """Binding rules published by these agencies in [start, end], inclusive."""
    params = {
        "per_page": 1,
        "conditions[publication_date][gte]": start,
        "conditions[publication_date][lte]": end,
        "conditions[type][]": "RULE",
        # The API honours ONLY the repeated `conditions[agencies][]=slug` form.
        # An indexed `conditions[agencies][0]=` is accepted and then ignored, so
        # the query silently widens to the whole Federal Register: every agency
        # came back with ~3,300 rules and the Department of Agriculture's most
        # recent "rule" was an FAA airworthiness directive. requests emits the
        # repeated form from a list value.
        "conditions[agencies][]": list(slugs),
    }
    payload = _cached_get(_FEDREG, params)
    if payload is None:
        return None
    if not _agency_filter_held(payload, slugs):
        return None
    count = payload.get("count")
    return int(count) if isinstance(count, int) else None


def _fedreg_titles(slugs: List[str], start: str, end: str,
                   limit: int = 3) -> List[Dict[str, str]]:
    params = {
        "per_page": limit,
        "order": "newest",
        "conditions[publication_date][gte]": start,
        "conditions[publication_date][lte]": end,
        "conditions[type][]": "RULE",
        "fields[]": ["title", "publication_date", "type"],
        "conditions[agencies][]": list(slugs),
    }
    payload = _cached_get(_FEDREG, params)
    if payload is None or not _agency_filter_held(payload, slugs):
        return []
    out = []
    for r in (payload.get("results") or []):
        pub = r.get("publication_date")
        # Re-check the bound on the way out: a filter that silently stopped
        # being applied is exactly how look-ahead gets into this codebase.
        if pub and pub <= end:
            out.append({"title": (r.get("title") or "")[:300], "published": pub})
    return out


def _last_closed_fiscal_year(as_of: date) -> int:
    """The last federal fiscal year that had ENDED on `as_of`.

    The US federal year ends 30 September. On 2021-02-11 the last closed year is
    FY2020: FY2021 was four months old and its final obligations did not exist
    yet, so reading them would be look-ahead.
    """
    return as_of.year - 1 if (as_of.month, as_of.day) <= (9, 30) else as_of.year


def _budget_momentum(code: str, as_of: date) -> Optional[Dict[str, Any]]:
    payload = _cached_get(_USASPENDING.format(code=code), {})
    if not payload:
        return None
    rows = {r.get("fiscal_year"): r for r in (payload.get("agency_data_by_year") or [])}
    last_fy = _last_closed_fiscal_year(as_of)
    cur, prior = rows.get(last_fy), rows.get(last_fy - 1)
    if not cur or not prior:
        return None
    a = cur.get("agency_total_obligated")
    b = prior.get("agency_total_obligated")
    if not a or not b:
        return None
    return {
        "fiscal_year": last_fy,
        "obligated_usd": float(a),
        "prior_obligated_usd": float(b),
        "yoy_pct": round((float(a) / float(b) - 1.0) * 100.0, 1),
    }


def resolve_policy_momentum(
    sec_symbol: Optional[str],
    listing_country: Optional[str],
    as_of_date: str,
    lookback_days: int = 365,
) -> Dict[str, Any]:
    """Real, dated evidence for Homm's `Politik` category, or an honest gap.

    The regulators are the ones the company's own annual report names most
    (federal_exposure.regulators_of), each measured on its own; the paying
    agency is the one the company's own filing and its federal contracts point
    to (federal_exposure.federal_customer), when the federal government is a
    major customer.

    Never returns a number it did not fetch. Every failure mode -- a non-US
    issuer, no annual report on file, a filing that names no regulator, an API
    that did not answer -- comes back as its own UNAVAILABLE_* provenance so a
    consumer can tell them apart, because they mean different things about the
    company.
    """
    from . import federal_exposure

    blank: Dict[str, Any] = {
        "regulators": [], "filing": None, "part": None, "recent_rules": [],
        "rule_change_pct": None, "government": None,
        "budget": None, "budget_provenance": None,
        "window": None, "provenance": PROV_NO_FILING,
    }

    # An unknown listing country is not the US (it used to be read as one).
    if not listing_country:
        blank["provenance"] = PROV_UNKNOWN_COUNTRY
        return blank
    if listing_country.upper() != "US":
        blank["provenance"] = PROV_NON_US
        return blank
    if not sec_symbol:
        return blank

    as_of = datetime.strptime(as_of_date[:10], "%Y-%m-%d").date()
    found = federal_exposure.regulators_of(sec_symbol, as_of.isoformat())
    if found is None:
        return blank
    blank.update({"filing": found.filing, "part": found.part})
    blank["government"] = federal_exposure.federal_customer(sec_symbol, as_of.isoformat())
    if not found.selected:
        blank["provenance"] = PROV_NO_REGULATOR
        return blank

    win_start = as_of - timedelta(days=lookback_days)
    base_start = win_start - timedelta(days=lookback_days)
    regulators = []
    for agency, mentions in found.selected:
        cur = _fedreg_count([agency.slug], win_start.isoformat(), as_of.isoformat())
        if cur is None:
            continue
        prior = _fedreg_count([agency.slug], base_start.isoformat(),
                              (win_start - timedelta(days=1)).isoformat())
        regulators.append({
            "slug": agency.slug, "name": agency.name, "mentions": mentions,
            "rule_count": cur, "rule_count_prior": prior,
            "rule_change_pct": round((cur / prior - 1.0) * 100.0, 1) if prior else None,
        })
    if not regulators:
        blank["provenance"] = PROV_FETCH_FAILED
        blank["regulators"] = [{"slug": a.slug, "name": a.name, "mentions": n} for a, n in found.selected]
        return blank

    out = dict(blank)
    out.update({
        "regulators": regulators,
        "rule_change_pct": regulators[0]["rule_change_pct"],
        "recent_rules": _fedreg_titles([r["slug"] for r in regulators], win_start.isoformat(),
                                       as_of.isoformat()),
        "window": f"{win_start.isoformat()}..{as_of.isoformat()}",
        "provenance": PROV_FEDREG_ONLY,
    })

    payer = (out["government"] or {}).get("payer") or {}
    if payer.get("toptier_code"):
        bud = _budget_momentum(payer["toptier_code"], as_of)
        if bud:
            out["budget"] = bud
            out["budget_provenance"] = (
                f"USASPENDING_CLOSED_FY{bud['fiscal_year']}_SUBJECT_TO_RESTATEMENT")
            out["provenance"] = PROV_FULL
    return out


# US political control, as public record. Homm's own Politik argument is about
# PARTY direction, not rulemaking volume: for the spine-device case he contrasts
# Republican continuity ("weiterhin 5- bis 6-stellige Betraege fuer Operationen")
# with a Democratic universal-insurance regime negotiating tariffs down, and for
# the defense case he traces the budget by president (Bush +65%, Obama -17%,
# Trump rebuilding). Rule counts cannot express any of that. This is a small
# table of who held what on a given date -- fully verifiable public record, no
# API, no forecast -- and it stops at the edges of what is encoded rather than
# extrapolating.
#
# Presidential terms begin at noon on 20 January; Congresses on 3 January.
_PRESIDENT_TERMS = [
    ("1993-01-20", "2001-01-20", "D", "Clinton"),
    ("2001-01-20", "2009-01-20", "R", "Bush"),
    ("2009-01-20", "2017-01-20", "D", "Obama"),
    ("2017-01-20", "2021-01-20", "R", "Trump"),
    ("2021-01-20", "2025-01-20", "D", "Biden"),
    ("2025-01-20", "2029-01-20", "R", "Trump"),
]

# (start, end, senate, house, congress). The 117th Senate is split deliberately:
# Republicans held it until 20 January 2021, when the two Georgia runoff winners
# were seated and the Vice President's tiebreak made it 50-50 Democratic.
_CONGRESS = [
    ("2009-01-03", "2011-01-03", "D", "D", "111th"),
    ("2011-01-03", "2013-01-03", "D", "R", "112th"),
    ("2013-01-03", "2015-01-03", "D", "R", "113th"),
    ("2015-01-03", "2017-01-03", "R", "R", "114th"),
    ("2017-01-03", "2019-01-03", "R", "R", "115th"),
    ("2019-01-03", "2021-01-03", "R", "D", "116th"),
    ("2021-01-03", "2021-01-20", "R", "D", "117th"),
    ("2021-01-20", "2023-01-03", "D (50-50, VP tiebreak)", "D", "117th"),
    ("2023-01-03", "2025-01-03", "D", "R", "118th"),
    ("2025-01-03", "2027-01-03", "R", "R", "119th"),
]

_FEDERAL_ELECTIONS = [
    ("2010-11-02", "midterm"), ("2012-11-06", "presidential"),
    ("2014-11-04", "midterm"), ("2016-11-08", "presidential"),
    ("2018-11-06", "midterm"), ("2020-11-03", "presidential"),
    ("2022-11-08", "midterm"), ("2024-11-05", "presidential"),
    ("2026-11-03", "midterm"), ("2028-11-07", "presidential"),
]

PROV_CONTROL = "REAL_PUBLIC_RECORD"


def us_political_control(as_of_date: str) -> Dict[str, Any]:
    """Who held the presidency, Senate and House on this date, and what is next.

    Point-in-time by construction: every row is a dated fact of record and the
    function knows nothing after its own table, returning UNAVAILABLE outside it
    rather than assuming the last row continues.
    """
    d = as_of_date[:10]
    pres = next(((party, who) for s, e, party, who in _PRESIDENT_TERMS if s <= d < e), None)
    cong = next(((sen, house, num) for s, e, sen, house, num in _CONGRESS if s <= d < e), None)
    if not pres or not cong:
        return {"provenance": "UNAVAILABLE_OUTSIDE_ENCODED_RANGE"}
    nxt = next(((date, kind) for date, kind in _FEDERAL_ELECTIONS if date > d), None)
    nxt_pres = next(((date) for date, kind in _FEDERAL_ELECTIONS
                     if date > d and kind == "presidential"), None)
    party, who = pres
    sen, house, num = cong
    unified = (party == sen.split()[0] == house)
    return {
        "president_party": party, "president": who,
        "senate": sen, "house": house, "congress": num,
        "government": "unified" if unified else "divided",
        "next_federal_election": nxt[0] if nxt else None,
        "next_federal_election_type": nxt[1] if nxt else None,
        "next_presidential_election": nxt_pres,
        "provenance": PROV_CONTROL,
    }


# Which long-run federal series stands for a mapped agency's spending. Only
# entries whose series has been verified live belong here: FDEFX is already
# carried and documented in macro_regime.FRED_SERIES_IDS. A domain with no
# verified series returns nothing rather than a plausible-looking id.
_DOMAIN_SPENDING_SERIES = {
    "097": ("FDEFX", "US federal defense consumption expenditures & gross investment"),
}


def spending_by_administration(toptier_code: Optional[str], as_of_date: str) -> Optional[Dict[str, Any]]:
    """What happened to this domain's federal spending under each past president.

    This is the chart Homm reads for the defense case -- "US-Militaerausgaben in
    US-Dollar nach Praesidenten", from which he draws that George W. Bush raised
    the budget over 65% while Obama cut it 17%. It is the evidence that makes
    party control mean something: without it a model asked about Politik will
    assert that "defense budgets have grown under both parties", which is what
    one did, and which his own figures contradict.

    Point-in-time: only observations dated on or before `as_of_date` are used,
    so an administration still in office is reported as far as it had run --
    and, since 2026-10-14, as they had been published on that date (ALFRED):
    the quarter not yet released is out, and revisions made since are not in.
    """
    entry = _DOMAIN_SPENDING_SERIES.get(toptier_code or "")
    if not entry:
        return None
    series_id, label = entry
    try:
        from src.dal import macro_regime
        series = macro_regime.fred_series_as_of(series_id, as_of_date) or {}
    except Exception as exc:                       # pragma: no cover - network
        logger.warning("policy_momentum: %s unavailable (%s)", series_id, exc)
        return None
    obs = sorted((d, v) for d, v in series.items() if d[:10] <= as_of_date[:10])
    if len(obs) < 8:
        return None

    out = []
    for start, end, party, who in _PRESIDENT_TERMS:
        span = [v for d, v in obs if start <= d[:10] < end]
        if len(span) < 4 or span[0] <= 0:
            continue                                # too little of the term to read
        partial = end > as_of_date[:10]
        out.append({
            "president": who, "party": party,
            "change_pct": round((span[-1] / span[0] - 1.0) * 100.0, 1),
            "through_analysis_date_only": partial,
        })
    return {"series_id": series_id, "label": label, "terms": out} if out else None


def format_spending_by_administration(sba: Optional[Dict[str, Any]]) -> str:
    if not sba:
        return ""
    bits = []
    for t in sba["terms"]:
        note = " (term still running at the analysis date)" if t["through_analysis_date_only"] else ""
        bits.append(f"{t['president']} ({t['party']}) {t['change_pct']:+.1f}%{note}")
    return (f"POLITICS (the record): {sba['label']} by administration, FRED "
            f"{sba['series_id']}, observations up to the analysis date only -- "
            + "; ".join(bits) + ".")


def format_political_control(pc: Dict[str, Any]) -> str:
    if pc.get("provenance") != PROV_CONTROL:
        return ("POLITICS (US political control): UNAVAILABLE -- this date is outside "
                "the encoded record.")
    return (
        f"POLITICS (US political control, public record at this date): President "
        f"{pc['president']} ({pc['president_party']}), Senate {pc['senate']}, House "
        f"{pc['house']} ({pc['congress']} Congress) -- {pc['government']} government. "
        f"Next federal election {pc['next_federal_election']} "
        f"({pc['next_federal_election_type']}); next presidential election "
        f"{pc['next_presidential_election']}. Which party holds which chamber is what "
        f"decides the direction of spending and regulation for a policy-exposed "
        f"industry; the election date is when that can change."
    )


def format_government_fact(government: Optional[Dict[str, Any]]) -> str:
    """The federal government as a customer, when the company's filing says it
    is a major one (federal_exposure.federal_customer); "" otherwise. The
    paying agency is named from its contract awards; their amounts are kept off
    this line, for the reason format_policy_fact gives."""
    if not government or government.get("status") != "MAJOR_CUSTOMER":
        return ""
    share = government.get("share_pct")
    line = (f"FEDERAL CUSTOMER: the U.S. Government accounted for {share:.0f}% of its revenue "
            f"({government.get('basis')})" if share is not None else
            f"FEDERAL CUSTOMER: a major one -- {government.get('basis')}")
    payer = government.get("payer") or {}
    if payer.get("name"):
        line += (f"; the agency awarding it the most federal contracts in FY{payer.get('fiscal_year')} "
                 f"(USAspending): {payer['name']}")
    return line


def format_policy_fact(pm: Dict[str, Any]) -> str:
    """One line for the model, carrying the provenance with the number.

    A gap is stated as a gap and named: "no US federal source applies to this
    issuer" and "this industry has no mapped federal regulator" are different
    findings, and the model should be able to say which one it hit rather than
    reasoning around a blank.
    """
    prov = pm.get("provenance")
    if prov == PROV_NON_US:
        return ("POLITICS (US federal policy momentum): UNAVAILABLE -- non-US issuer; "
                "these sources are US-federal only and no substitute was used.")
    if prov == PROV_UNKNOWN_COUNTRY:
        return ("POLITICS (US federal policy momentum): UNAVAILABLE -- the issuer's listing "
                "country is unknown, so whether a US federal source applies is not known.")
    government = format_government_fact(pm.get("government"))
    if prov == PROV_NO_FILING:
        return ("POLITICS (US federal policy momentum): UNAVAILABLE -- no annual report or "
                "prospectus of the company was on file at the date, so its regulators are not known.")
    if prov == PROV_NO_REGULATOR:
        return (f"POLITICS (US federal policy momentum): its {pm['filing']} names no federal regulator "
                f"often enough to measure (searched: {pm['part']}) -- read as little direct federal "
                f"regulation, not as an unknown." + (f" | {government}" if government else ""))
    if prov == PROV_FETCH_FAILED:
        return ("POLITICS (US federal policy momentum): UNAVAILABLE -- the Federal "
                "Register did not answer; treat as unknown, not as quiet.")

    bits = [f"POLITICS: the federal regulators its {pm['filing']} names most, read in {pm['part']}"]
    for r in pm["regulators"]:
        line = (f"{r['name']} (named {r['mentions']} times) published {r['rule_count']} binding "
                f"rules in {pm['window']}")
        if r.get("rule_count_prior") is not None:
            line += (f" vs {r['rule_count_prior']} in the prior 12 months "
                     f"({r['rule_change_pct']:+.1f}% rulemaking momentum)"
                     if r.get("rule_change_pct") is not None else
                     f" vs {r['rule_count_prior']} in the prior 12 months")
        bits.append(line)
    if government:
        bits.append(government)
    # The agency-outlay series is DELIBERATELY not shown to the model, though it
    # is resolved and kept on the record for any consumer that wants it.
    # Measured 2026-09-15: handing Lockheed's step "DoD obligations FY2020
    # $1,130.1B vs FY2019 $1,154.9B (-2.1%)" produced the decisive sentence "the
    # obligations decline signals no fiscal tailwind" and a defense concluding
    # "no category shows positive incremental momentum" -- in an output that
    # separately cited the record $741B FY2021 appropriation. A closed year's
    # obligations are what was already spent; Factor 6 scores where the industry
    # is GOING. Real number, wrong question, and the model used it as
    # instructed. Restoring it needs forward budget authority for the relevant
    # subfunction, not total agency obligations.
    for r in (pm.get("recent_rules") or [])[:3]:
        bits.append(f"most recent: \"{r['title'][:180]}\" ({r['published']})")
    return " | ".join(bits)
