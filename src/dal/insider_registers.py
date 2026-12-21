"""Insider transactions outside SEC Form 4: the registers that publish managers'
transactions under MAR Art. 19, and Canada's SEDI (2026-10-18; Rule 5 plan, item
3; read by Factor 19, on by default since 2026-10-23 after phase 4,
HOMM_INSIDER_REGISTERS=0 leaves it out).

WHICH REGISTER -- ENGINEERING JUDGMENT: by the listing's exchange country.
Sweden: Finansinspektionen's insider register; Germany: BaFin's database of
managers' transactions; Canada: SEDI. Under MAR an EU issuer reports to the
authority of its home member state, which is usually, not always, the country of
the listing it is analysed on. An issuer the register does not hold reads
UNAVAILABLE with that reason -- never "no transactions".

WHAT EACH CAN SERVE (probed 2026-10-18):
- Finansinspektionen (marknadssok.fi.se): a public search by issuer and
  publication date, with a CSV export (UTF-16, semicolon-separated); history back
  to at least 2018. Every notification published in the 12 months to the date.
- BaFin (portal.mvp.bafin.de): "Die Geschäfte sind in der Datenbank für 12 Monate
  nach der Erstveröffentlichung abrufbar" (bafin.de, the database's own notes).
  The 12 months before a past date are therefore no longer complete, and only an
  analysis dated today is served. Its result table states the kind of
  transaction and its dates, not the amounts.
- SEDI (sedi.ca) refuses automated access under its terms of use ("does not
  appear to comply with our terms of use and has been blocked"). It reads
  UNAVAILABLE, and is never worked around.

A failed or empty read is never cached as an answer.
"""

import csv
import io
import logging
import re
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from . import http_breaker

logger = logging.getLogger(__name__)

PROVENANCE_FI = "FI_INSIDER_REGISTER"
PROVENANCE_BAFIN = "BAFIN_MANAGERS_TRANSACTIONS"

REGISTER_BY_COUNTRY = {"SE": "FI", "DE": "BAFIN", "CA": "SEDI"}

_UA = {"User-Agent": "AI-Stock-Analyst research (contact: repo owner)"}
_FI_SEARCH = "https://marknadssok.fi.se/Publiceringsklient/sv-SE/Search/Search"
_BAFIN_SEARCH = "https://portal.mvp.bafin.de/database/DealingsInfo/sucheForm.do"

SEDI_REASON = ("SEDI refuses automated access under its terms of use, so Canadian insider filings "
               "are not read")
BAFIN_RETENTION_REASON = ("BaFin keeps managers' transactions in its database for 12 months after first "
                          "publication (bafin.de), so the 12 months before {as_of} are no longer complete")

_memo: Dict[Tuple[str, str, str], Dict[str, Any]] = {}


def register_for(listing_country: Optional[str]) -> Optional[str]:
    """The register read for a listing in this country, or None (none is read)."""
    return REGISTER_BY_COUNTRY.get((listing_country or "").upper())


def issuer_query(name: Optional[str]) -> str:
    """The issuer's name as the registers file it: without a parenthesised
    suffix such as "(publ)", which the search does not match."""
    return re.sub(r"\s*\([^)]*\)\s*$", "", (name or "").strip()).strip()


def _key(name: str) -> str:
    return re.sub(r"[^0-9a-zäöüåæø]", "", name.casefold())


def same_issuer(filed: str, query: str) -> bool:
    """A row belongs to the issuer when either name starts with the other, read
    without case, spaces or punctuation (the registers search by substring)."""
    a, b = _key(filed), _key(query)
    return bool(a and b) and (a.startswith(b) or b.startswith(a))


def _number(raw: str) -> Optional[float]:
    text = (raw or "").replace(" ", "").replace(" ", "").replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return None


def _window(as_of_date: str) -> Tuple[str, str]:
    end = datetime.strptime(as_of_date[:10], "%Y-%m-%d").date()
    return (end - timedelta(days=365)).isoformat(), end.isoformat()


# ---------------------------------------------------------------------------
# Finansinspektionen
# ---------------------------------------------------------------------------
def _filed_value(unit: str, volume: Optional[float], price: Optional[float]) -> Optional[float]:
    """A notification's amount, by the unit its volume is filed in ("Volymsenhet").
    "Antal" is a number of instruments, so the amount is volume x price;
    "Belopp" is an amount, so the volume is the amount and the price field is
    not multiplied in -- a synthetic option filed as NOK 741,176 in both fields
    read as NOK 549bn until 2026-10-23. Any other unit has no amount here."""
    if volume is None:
        return None
    if unit == "Antal":
        return volume * price if price is not None else None
    if unit == "Belopp":
        return volume
    return None


def _amount(currency: str, value: float) -> str:
    return f"{currency} {value / 1e6:,.2f}M" if abs(value) >= 1e6 else f"{currency} {value:,.0f}"


def parse_fi_export(raw: bytes, query: str, as_of_date: str) -> List[Dict[str, Any]]:
    """The export's rows for this issuer, published in the 12 months to the date,
    as they stood on it: cancelled rows dropped ("Makulerad"), and where one
    transaction was filed more than once (a correction), its latest version
    published by the date kept."""
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-16-le")
    rows = list(csv.reader(io.StringIO(text), delimiter=";"))
    if not rows:
        return []
    head = rows[0]
    col = {name: head.index(name) for name in head if name}
    start, end = _window(as_of_date)
    kept: Dict[Tuple[str, ...], Dict[str, Any]] = {}
    for r in rows[1:]:
        if len(r) < len(col):
            continue
        published = r[col["Publiceringsdatum"]][:10]
        if not (start < published <= end) or not same_issuer(r[col["Emittent"]], query):
            continue
        if r[col["Status"]] == "Makulerad":
            continue
        volume, price = _number(r[col["Volym"]]), _number(r[col["Pris"]])
        unit = r[col["Volymsenhet"]].strip() if "Volymsenhet" in col else ""
        row = {
            "published": published,
            "person": r[col["Person i ledande ställning"]],
            "role": r[col["Befattning"]],
            "closely_associated": bool(r[col["Närstående"]].strip()),
            "kind": r[col["Karaktär"]],
            "instrument": r[col["Instrumentnamn"]],
            "date": r[col["Transaktionsdatum"]][:10],
            "volume": volume,
            "price": price,
            "currency": r[col["Valuta"]],
            "programme": r[col["Är kopplad till aktieprogram"]] == "Ja",
            "value": _filed_value(unit, volume, price),
        }
        same = (row["person"], row["date"], row["instrument"], row["kind"])
        if same not in kept or kept[same]["published"] <= published:
            kept[same] = row
    return sorted(kept.values(), key=lambda x: (x["published"], x["date"]))


def summarize(rows: List[Dict[str, Any]], source: str, start: str, end: str) -> str:
    """One line for Factor 19: acquisitions and disposals with their amounts by
    currency, the programme-linked ones, and the largest three."""
    def tally(kinds: Tuple[str, ...]) -> Tuple[int, str]:
        hits = [r for r in rows if r["kind"] in kinds]
        by_ccy: Dict[str, float] = {}
        for r in hits:
            if r["value"] is not None:
                by_ccy[r["currency"]] = by_ccy.get(r["currency"], 0.0) + r["value"]
        money = ", ".join(_amount(c, v) for c, v in sorted(by_ccy.items())) or "no amounts filed"
        return len(hits), money
    n_buy, buy_money = tally(("Förvärv",))
    n_sell, sell_money = tally(("Avyttring",))
    n_other = sum(1 for r in rows if r["kind"] not in ("Förvärv", "Avyttring"))
    n_prog = sum(1 for r in rows if r["programme"])
    # The largest are ranked within one currency -- the one most amounts are
    # filed in -- since amounts in two currencies do not compare as filed.
    valued = [r for r in rows if r["value"] is not None]
    counts: Dict[str, int] = {}
    for r in valued:
        counts[r["currency"]] = counts.get(r["currency"], 0) + 1
    main = max(sorted(counts), key=lambda c: counts[c]) if counts else None
    largest = sorted((r for r in valued if r["currency"] == main), key=lambda r: -r["value"])[:3]
    top = "; ".join(f"{r['person']} ({r['role'] or 'role not stated'}{', closely associated' if r['closely_associated'] else ''}) "
                    f"{r['kind']} {r['date']}, {_amount(r['currency'], r['value'])}" for r in largest)
    return (f"INSIDER_REGISTER ({source}, MAR Art. 19; notifications published {start} to {end}): "
            f"{n_buy} acquisitions ({buy_money}), {n_sell} disposals ({sell_money}), {n_other} other "
            f"(grants, subscriptions, exercises); {n_prog} linked to a share programme. "
            + (f"Largest in {main}: {top}." if top else "Largest: none with an amount."))


def _fi_activity(name: str, as_of_date: str) -> Dict[str, Any]:
    query = issuer_query(name)
    start, end = _window(as_of_date)
    params = {"SearchFunctionType": "Insyn", "Utgivare": query, "Publiceringsdatum.From": start,
              "Publiceringsdatum.To": end, "button": "export"}
    try:
        res = http_breaker.get(_FI_SEARCH, params=params, headers=_UA, timeout=60)
    except Exception as exc:  # noqa: BLE001 -- a failed read is a named gap
        return {"reason": f"Finansinspektionen's register could not be read ({type(exc).__name__})"}
    if res.status_code != 200 or "csv" not in (res.headers.get("Content-Type") or ""):
        return {"reason": f"Finansinspektionen's register answered {res.status_code} without its export"}
    rows = parse_fi_export(res.content, query, as_of_date)
    if not rows:
        return {"reason": f"Finansinspektionen's register holds no notification for '{query}' published "
                          f"{start} to {end} -- an issuer it does not hold, or one with none"}
    return {"provenance": PROVENANCE_FI, "rows": len(rows),
            "fact": summarize(rows, "Finansinspektionen", start, end)}


# ---------------------------------------------------------------------------
# BaFin
# ---------------------------------------------------------------------------
def _bafin_rows(page_html: str) -> List[List[str]]:
    import html as _html
    out = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page_html, re.S):
        cells = [" ".join(_html.unescape(re.sub(r"<[^>]+>", " ", c)).split())
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        if len(cells) >= 10:
            out.append(cells)
    return out


def _bafin_activity(name: str, as_of_date: str, today: Optional[date] = None) -> Dict[str, Any]:
    today = today or date.today()
    if as_of_date[:10] < today.isoformat():
        return {"reason": BAFIN_RETENTION_REASON.format(as_of=as_of_date[:10])}
    query = issuer_query(name)
    start, end = _window(as_of_date)
    try:
        res = http_breaker.post(_BAFIN_SEARCH, data={"emittentName": query, "zeitraum": "0",
                                                     "emittentButton": "Suche Emittent"},
                                headers=_UA, timeout=60)
    except Exception as exc:  # noqa: BLE001
        return {"reason": f"BaFin's database could not be read ({type(exc).__name__})"}
    if res.status_code != 200:
        return {"reason": f"BaFin's database answered {res.status_code}"}
    kinds: Dict[str, int] = {}
    n = 0
    for cells in _bafin_rows(res.text):
        issuer, kind, activated = cells[0], cells[6], cells[9][:10]
        if not same_issuer(issuer, query):
            continue
        try:
            published = datetime.strptime(activated, "%d.%m.%Y").date().isoformat()
        except ValueError:
            continue
        if start < published <= end:
            kinds[kind] = kinds.get(kind, 0) + 1
            n += 1
    if not n:
        return {"reason": f"BaFin's database holds no managers' transaction for '{query}' published "
                          f"{start} to {end} -- an issuer it does not hold, or one with none"}
    parts = ", ".join(f"{v} {k}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1]))
    return {"provenance": PROVENANCE_BAFIN, "rows": n,
            "fact": (f"INSIDER_REGISTER (BaFin, MAR Art. 19; notifications published {start} to {end}): "
                     f"{n} transactions -- {parts}. The database states the kind of transaction, not its "
                     f"amount.")}


# ---------------------------------------------------------------------------
def register_activity(company_name: Optional[str], listing_country: Optional[str],
                      as_of_date: Optional[str]) -> Dict[str, Any]:
    """{provenance, rows, fact} from the register for this listing's country, or
    {reason} -- the gap, named. Successful reads are kept for the process."""
    register = register_for(listing_country)
    if register is None:
        return {"reason": f"no insider register outside SEC Form 4 is read for listings in "
                          f"{listing_country or 'an unknown country'}"}
    if register == "SEDI":
        return {"reason": SEDI_REASON}
    if not company_name or not as_of_date:
        return {"reason": "no issuer name or no analysis date"}
    key = (register, issuer_query(company_name), as_of_date[:10])
    if key in _memo:
        return _memo[key]
    out = _fi_activity(company_name, as_of_date) if register == "FI" else _bafin_activity(company_name, as_of_date)
    if "fact" in out:
        _memo[key] = out
    return out


def register_fact(company_name: Optional[str], listing_country: Optional[str], as_of_date: Optional[str]) -> Tuple[str, str]:
    """(the line Factor 19 reads, its provenance) -- UNAVAILABLE with the reason
    when the register cannot serve this listing and date."""
    out = register_activity(company_name, listing_country, as_of_date)
    if "fact" in out:
        return out["fact"], out["provenance"]
    return f"INSIDER_REGISTER: UNAVAILABLE -- {out['reason']}", "UNAVAILABLE"
