"""The issuer's home country at a date (2026-11-14, user decision "both").

A company listed outside its home country -- Cameco, a Canadian company, on the
NYSE; Oatly, a Swedish one, on Nasdaq -- was read through the listing's economy
alone: Factors 1, 8 and 9 read the US for both. The user's decision: read the
home country beside the listing's, where they differ.

The home country is the business address on the issuer's own latest filing to
SEC on or before the date, read from that filing's header as filed -- dated,
unlike SEC's submissions record (today's address) or GLEIF's (today's record).
An issuer that files nothing with SEC has no dated record here: its home
country is not established, and the listing's country stands alone.

SEC writes a US state or a Canadian province, or a country, as its own two-
character code (EDGAR State and Country Codes, sec.gov; "CA" is California,
"DE" Delaware, "Q8" Norway). The table below maps the codes of the countries the
exchange table lists, plus two common domiciles, to ISO 3166 alpha-2; any other
code is reported as such, with no economy read for it.
"""
from __future__ import annotations

import logging
import re
from typing import Dict, Optional, Tuple

from . import http_breaker
from .sec_edgar import get_cik_for_ticker, sec_headers

logger = logging.getLogger(__name__)

_US_STATES = frozenset(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND "
    "OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR GU VI AS MP".split())
_CANADA = frozenset("A0 A1 A2 A3 A4 A5 A6 A7 A8 A9 B0 Z4".split())
# SEC's codes (read from its table, 2026-11-14) -> ISO 3166 alpha-2.
EDGAR_COUNTRY = {
    "C4": "AT", "C3": "AU", "C9": "BE", "D5": "BR", "V8": "CH", "2M": "DE", "G7": "DK", "U3": "ES", "H9": "FI",
    "I0": "FR", "X0": "GB", "K3": "HK", "K7": "IN", "L6": "IT", "M0": "JP", "M5": "KR", "P7": "NL", "Q8": "NO",
    "S1": "PT", "V7": "SE", "U0": "SG", "X1": "US", "L2": "IE", "N4": "LU",
}
# The issuer's own forms: an insider's Form 4 or a holder's 13G is filed under the
# issuer's number too, with the filer's own address first in its header.
_ISSUER_FORMS = frozenset({
    "10-K", "10-K/A", "10-KT", "10-Q", "10-Q/A", "8-K", "8-K/A", "20-F", "20-F/A", "40-F", "40-F/A", "6-K",
    "6-K/A", "F-1", "F-1/A", "S-1", "S-1/A", "F-10", "424B1", "424B3", "424B4", "DEF 14A",
})
_MAX_HEADERS = 3

_CACHE: Dict[Tuple[str, str], Tuple[Optional[str], str]] = {}


def country_of_edgar_code(code: Optional[str]) -> Optional[str]:
    """ISO 3166 alpha-2 for SEC's state or country code, or None."""
    c = (code or "").strip().upper()
    if c in _US_STATES:
        return "US"
    if c in _CANADA:
        return "CA"
    return EDGAR_COUNTRY.get(c)


def business_address_code(header: str) -> Optional[str]:
    """The state or country code of the filer's business address in a filing
    header (the first <BUSINESS-ADDRESS> block, the filer's own)."""
    block = re.search(r"<BUSINESS-ADDRESS>(.*?)(?:</BUSINESS-ADDRESS>|<MAIL-ADDRESS>|<FORMER-COMPANY>|<FILER>|\Z)",
                      header or "", re.S)
    m = re.search(r"<STATE>\s*([A-Z0-9]{2})", block.group(1)) if block else None
    return m.group(1) if m else None


def home_country_at(ticker: str, as_of_date: str) -> Tuple[Optional[str], str]:
    """(the issuer's home country, how it was read): the business address on
    its latest own filing to SEC on or before the date. (None, why) where it
    files nothing with SEC, where the code names a country this table does not
    map, or where no header could be read (not kept: a failure is no finding)."""
    key = ((ticker or "").upper(), as_of_date)
    if key in _CACHE:
        return _CACHE[key]
    cik = get_cik_for_ticker(ticker)
    if not cik:
        _CACHE[key] = (None, "the issuer files nothing with SEC, so no dated record of its address is read")
        return _CACHE[key]
    from .sec_text_fetcher import SECTextFetcher
    cols = SECTextFetcher().filing_columns(ticker, as_of_date)
    forms, dates, accs = cols.get("form", []), cols.get("filingDate", []), cols.get("accessionNumber", [])
    tried = 0
    for i, form in enumerate(forms):
        filed = dates[i] if i < len(dates) else ""
        if form not in _ISSUER_FORMS or not filed or filed > as_of_date or i >= len(accs):
            continue
        tried += 1
        if tried > _MAX_HEADERS:
            break
        acc = accs[i]
        url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/{acc}.hdr.sgml"
        try:
            res = http_breaker.get(url, headers=sec_headers(), timeout=15)
        except Exception as exc:                          # pragma: no cover - network
            logger.warning("SEC filing header %s: %r", acc, exc)
            return None, "UNAVAILABLE: the filing header could not be read"
        if res.status_code != 200:
            continue
        code = business_address_code(res.text)
        if code is None:
            continue
        country = country_of_edgar_code(code)
        where = f"the business address on its {form} filed {filed} (SEC code {code})"
        _CACHE[key] = (country, where if country else f"{where}, a country no economy is read for here")
        return _CACHE[key]
    return None, "UNAVAILABLE: no filing of the issuer's own on or before the date gave a business address"
