"""The companies a company is compared with, found at its analysis date (2026-10-08).

WHY
Until 2026-10-08 every peer set was typed by hand: five large companies per
sector, and seven industries with lists of their own, the last three built by
reading the companies' filings for the competitors they name. An industry
without a list fell back to its sector's five. This does that reading for any
company, at its own date -- and since the same day no industry has a list of
its own: five of the seven were the industries of five of the six held-out
case studies, which therefore had better peers than any other company.

WHAT IT DOES
1. NAMED. In the latest annual report -- or prospectus -- filed on or before
   the date (SECTextFetcher.latest_filing), every sentence that speaks of
   competitors, competing or rivals is read for the names of companies that
   filed XBRL statements with the SEC in the year to that filing: names as they
   were then, from SEC's quarterly XBRL index, so a company renamed since is
   still found (Northrop's 10-K of January 2021 names "Raytheon Technologies",
   RTX Corp today). Code reads the names and no model is asked: a name that is
   not a registered filer's is not a peer, and none is invented. A one-word
   name counts only where the filing never writes the word in lower case -- a
   filing that speaks of joint ventures does not name The Joint Corp. A named
   competitor in another sector is not a peer (Nvidia's 10-K names Alphabet and
   Tesla).
2. THE INDUSTRY. Then the companies Yahoo files under the industry, up to
   INDUSTRY_CANDIDATES of them, until the group holds PEER_TARGET:
   a. first those whose own latest filing names the company as a competitor
      (the same reading as 1, of their filing: Boeing's and Northrop's 10-Ks
      name Lockheed, whose own names no one);
   b. then the rest by revenue in the last fiscal year filed by the date --
      first those in an SEC industry group (the first two digits of the
      industry code SEC had assigned when the company filed its latest annual
      report, from that filing's header) shared with the company or with a
      peer named either way, then the others; a blank-check company (code
      6770) is never one. Ranked, not screened out: SEC files Centrus and
      Energy Fuels under nonmetallic minerals (14) beside the uranium miners
      (10), and screening would have cut Cameco's group from five to three.
   Yahoo's membership is today's: a company listed since is kept out by the
   rule below, one taken over since is missing, and one whose business
   changed is classed as it is now -- which put GE (SEC group 36) and Howmet
   (33) into Lockheed's 2021 group (37, with Boeing in 37 and Northrop in 38)
   and its peer P/E at 25.4x, where the defense primes' was 15.75x. The
   industry code alone is too coarse to make the group (it spreads the defense
   primes over six codes and ranks 3M first among Alphatec's), which is why it
   only screens. The basis line says which source each peer came from.

A peer has a ticker on a US exchange today (SEC's ticker register; Nasdaq
Trader's directories state the exchange), had filed annual statements on 10-K
or 40-F by the date and was still filing them, and is not the company itself.
The six case studies are peers like any other company (Rule 5, 2026-10-18):
until then they were left out of every peer set by name, so Northrop's group,
for one, lacked a competitor its own 10-K names. A 20-F filer is not a peer: its US
line is usually an ADR, priced per ADS while its per-share figures are per
ordinary share (WPP's ADS is five shares).

Found fewer than MIN_PEERS, the caller falls back to its sector's hand-made
list (industry_momentum.peer_group).
"""
from __future__ import annotations

import gzip
import logging
import os
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Dict, List, Optional, Set, Tuple

from . import http_breaker
from .listings import parse_listing
from .sec_edgar import get_cik_for_ticker, sec_headers
from .us_listings import us_mic

logger = logging.getLogger(__name__)

PEER_TARGET = 7        # named competitors first, then the industry's largest, up to this many
MAX_NAMED = 10
MIN_PEERS = 3          # fewer found: the sector's hand-made list (industry_momentum.peer_group)
INDUSTRY_CANDIDATES = 20   # today's largest members by market value that pass the date rules
_ANNUAL_FORMS = ("10-K", "10-KT", "10-K/A", "40-F", "20-F")   # whose header gives the industry code
_SIC_QUARTERS = 6      # the XBRL index quarters searched for that report (456 days back)
_BLANK_CHECK = "6770"  # SEC's code for a blank-check company: a shell with no business to compare
_STALE_DAYS = 456      # last statements older than this: the filer had stopped filing
_SIZE_DAYS = 730       # revenue used only to rank by size may be this old (a fiscal-year change)

_REGISTER_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
_INDEX_URL = "https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{quarter}/xbrl.gz"
_EXCHANGES = ("NYSE", "Nasdaq", "CBOE")
_COMPETITION = re.compile(r"\b(?:competitors?|compet(?:e|es|ed|ing|ition)|rivals?)\b", re.IGNORECASE)
_SENTENCE = re.compile(r"(?<=[.;!?])\s+(?=[A-Z(\"'])")
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'\-.]*")
_LEGAL_TAIL = re.compile(
    r"(?:\s+(?:corporation|corp|incorporated|inc|company|companies|co|ltd|limited|plc|llc|lp|l p|"
    r"ag|se|sa|s a|nv|n v|bv|b v|ab|asa|holdings?|group|the|de|del|new))+$")
_MAX_SENTENCE = 1500   # longer "sentences" are tables run together


@dataclass
class Peer:
    listing: str                 # "NOC:XNYS"
    name: str                    # as SEC registers it today
    source: str                  # "named" | "names_it" (its filing names the company) |
                                 # "industry" | "industry_other" (outside the SEC groups)
    revenue_usd: Optional[float] = None
    sic: Optional[str] = None    # SEC's code as filed, shown for a peer outside the groups


@dataclass
class PeerGroup:
    peers: List[Peer]
    industry: Optional[str]
    filing: Optional[str] = None          # "10-K filed 2021-01-28"
    not_compared: List[str] = field(default_factory=list)
    sic_groups: List[str] = field(default_factory=list)       # the SEC industry groups ranked first
    left_out: List[str] = field(default_factory=list)         # industry members that are no peer

    def listings(self) -> List[str]:
        return [p.listing for p in self.peers]

    def label(self) -> str:
        parts = []
        if any(p.source == "named" for p in self.peers):
            parts.append(f"named as competitors in its {self.filing}")
        if any(p.source == "names_it" for p in self.peers):
            parts.append(f"companies of its industry, {self.industry}, whose own filings name it as a competitor")
        if any(p.source in ("industry", "industry_other") for p in self.peers):
            parts.append(f"the largest by revenue at the date of the members Yahoo files under its industry, "
                         f"{self.industry}, today")
        return " and ".join(parts)

    def describe(self) -> str:
        """Where every peer came from, for the dossier and the steps."""
        def names(source: str) -> str:
            return ", ".join(f"{p.name} ({p.listing.split(':')[0]})" for p in self.peers if p.source == source)
        text = []
        if any(p.source == "named" for p in self.peers):
            text.append(f"named as competitors in its {self.filing}: {names('named')}")
        if any(p.source == "names_it" for p in self.peers):
            text.append(f"then companies Yahoo files under its industry, {self.industry}, whose own latest "
                        f"filings name it as a competitor: {names('names_it')}")
        if any(p.source in ("industry", "industry_other") for p in self.peers):
            groups = (f", those in SEC industry group {' or '.join(self.sic_groups)} first (the first two "
                      f"digits of the code SEC had assigned the company and the peers named either way, as "
                      f"filed)" if self.sic_groups else "")
            listed = [p for p in self.peers if p.source in ("industry", "industry_other")]
            text.append(f"then the largest companies Yahoo files under its industry, {self.industry}{groups}, "
                        f"by revenue in the last fiscal year filed by the date: "
                        + ", ".join(f"{p.name} ({p.listing.split(':')[0]}"
                                    + (f", SEC code {p.sic or 'not found'}" if p.source == "industry_other" else "")
                                    + ")" for p in listed)
                        + " -- the industry's members today: one taken over since is missing, and one "
                        "whose business changed is classed as it is now")
        if self.left_out:
            text.append("not compared: " + "; ".join(self.left_out))
        if self.not_compared:
            text.append("named but not compared: " + "; ".join(self.not_compared))
        return "; ".join(text)


# ---------------------------------------------------------------------------
# Names
# ---------------------------------------------------------------------------
def normalize_name(name: str) -> str:
    """A company's name as compared: lower case, no punctuation, no legal form
    and no SEC state tag ("NORTHROP GRUMMAN CORP /DE/" -> "northrop grumman";
    "Coca-Cola" and "COCA COLA CO" -> "coca cola"). An ampersand is dropped:
    filing text stripped of HTML has lost it ("Johnson Johnson")."""
    n = name.lower().replace("&amp;", " ").replace("&", " ")
    n = re.sub(r"/[a-z]{1,4}/?", " ", n)
    n = re.sub(r"[^a-z0-9]+", " ", n).strip()
    previous = None
    while previous != n:
        previous, n = n, _LEGAL_TAIL.sub("", n).strip()
    return re.sub(r"^the\s+", "", n)


def display_name(name: str) -> str:
    """SEC's register name for reading: no legal form or state tag, and not in
    capitals ("HUNTINGTON INGALLS INDUSTRIES, INC." -> "Huntington Ingalls
    Industries"); a word of three letters or fewer is left as written (RTX)."""
    n = re.sub(r"\s*/[A-Za-z]{1,4}/?\s*$", "", name).strip()
    previous = None
    while previous != n:
        previous = n
        n = re.sub(r",?\s+(?:inc|corp|corporation|co|company|ltd|limited|plc|llc|lp|n\.?v|s\.?a|ag|se|"
                   r"holdings?|group)\.?$", "", n, flags=re.IGNORECASE).strip()
    if n.isupper():
        n = " ".join(w if len(w) <= 3 else w.capitalize() for w in n.split())
    return n


@dataclass
class NameIndex:
    """Who filed XBRL statements with the SEC over a window, by name as filed."""
    names: Dict[str, Set[int]] = field(default_factory=dict)     # normalized name -> CIKs
    filed_as: Dict[int, str] = field(default_factory=dict)       # CIK -> latest name in the window

    def add(self, cik: int, name: str) -> None:
        key = normalize_name(name)
        if len(key) < 3 or key.isdigit():
            return
        self.names.setdefault(key, set()).add(cik)
        self.filed_as[cik] = name


def named_companies(text: str, index: NameIndex, own_cik: Optional[int] = None) -> List[Tuple[int, str]]:
    """(CIK, the words the filing used) of every filer the text's sentences on
    competition name, in order of first mention; never the company itself.

    A phrase is a filer's whole name as filed (legal form aside), matched
    longest first; it begins and ends with a capital (or digit) and is not
    written in capitals throughout -- a heading, or a segment's name in a
    table ("RENEWABLE ENERGY" in GE's 10-K is not Renewable Energy Group). A
    one-word name counts only where the filing never uses the word in lower
    case. A short form of a name ("Northrop") is not matched: a first word
    alone named a mine ("River") and a project ("Millennium") in Cameco's
    annual information form. A name more than one filer used is skipped."""
    lower_words = set(re.findall(r"\b[a-z][a-z0-9'\-]*\b", text))
    found: Dict[int, str] = {}
    for sentence in _SENTENCE.split(text):
        if len(sentence) > _MAX_SENTENCE or not _COMPETITION.search(sentence):
            continue
        tokens = [t.rstrip(".'-") for t in _TOKEN.findall(sentence)]
        i = 0
        while i < len(tokens):
            if not tokens[i] or not (tokens[i][0].isupper() or tokens[i][0].isdigit()):
                i += 1
                continue
            hit = None
            for length in range(min(6, len(tokens) - i), 0, -1):
                last = tokens[i + length - 1]
                if not last or not (last[0].isupper() or last[0].isdigit()):
                    continue
                phrase = " ".join(tokens[i:i + length])
                key = normalize_name(phrase)
                if not key:
                    continue
                letters = re.sub(r"[^A-Za-z]", "", phrase)
                if letters.isupper() and (length > 1 or len(letters) > 4):
                    continue
                if length == 1 and key in lower_words:
                    continue
                ciks = index.names.get(key)
                if ciks and len(ciks) == 1:
                    hit = (next(iter(ciks)), phrase, length)
                    break
            if hit is None:
                i += 1
                continue
            cik, phrase, length = hit
            if cik != own_cik and cik not in found:
                found[cik] = phrase
            i += length
    return list(found.items())


# ---------------------------------------------------------------------------
# Sources (each read once per process; the quarterly indexes kept on disk)
# ---------------------------------------------------------------------------
_REGISTER: Optional[Dict[int, Tuple[str, str]]] = None      # CIK -> (ticker, name)
_INDEX_QUARTERS: Dict[Tuple[int, int], List[Tuple[int, str, str, str, str]]] = {}
_ANNUAL_BY_CIK: Dict[Tuple[int, int], Dict[int, List[Tuple[str, str]]]] = {}
_NAMES: Dict[str, NameIndex] = {}
_SIC: Dict[Tuple[int, str], Optional[str]] = {}
_NAMES_IT: Dict[Tuple[int, int, str], bool] = {}
_INDUSTRY: Dict[str, List[str]] = {}
_SECTOR: Dict[str, Optional[str]] = {}
_MEMO: Dict[Tuple[str, str, str, str], PeerGroup] = {}


def _register() -> Dict[int, Tuple[str, str]]:
    """SEC's register of companies with a ticker on a US exchange today: CIK ->
    (ticker, name), the first ticker SEC lists for a company."""
    global _REGISTER
    if _REGISTER is None:
        res = http_breaker.get(_REGISTER_URL, headers=sec_headers(), timeout=30)
        if res.status_code != 200:
            logger.warning("SEC ticker register: HTTP %s", res.status_code)
            return {}
        register: Dict[int, Tuple[str, str]] = {}
        for cik, name, ticker, exchange in res.json().get("data", []):
            if ticker and exchange in _EXCHANGES and int(cik) not in register:
                register[int(cik)] = (str(ticker).upper(), str(name))
        _REGISTER = register
    return _REGISTER


def _quarters(day: str, count: int = 5) -> List[Tuple[int, int]]:
    """The quarter of `day` and the count - 1 before it, oldest first."""
    d = date.fromisoformat(day)
    year, quarter = d.year, (d.month - 1) // 3 + 1
    out = []
    for _ in range(count):
        out.append((year, quarter))
        year, quarter = (year, quarter - 1) if quarter > 1 else (year - 1, 4)
    return out[::-1]


def _index_quarter(year: int, quarter: int) -> List[Tuple[int, str, str, str, str]]:
    """(CIK, company name as filed, form, date filed, path) of every XBRL filing
    SEC took in one quarter (its full index). A quarter that has ended is kept
    on disk."""
    key = (year, quarter)
    if key in _INDEX_QUARTERS:
        return _INDEX_QUARTERS[key]
    from .sqlite_cache import CACHE_DIR
    path = os.path.join(CACHE_DIR, "sec_full_index", f"{year}Q{quarter}_xbrl.gz")
    raw: Optional[bytes] = None
    if os.path.exists(path):
        with open(path, "rb") as fh:
            raw = fh.read()
    else:
        res = http_breaker.get(_INDEX_URL.format(year=year, quarter=quarter), headers=sec_headers(), timeout=30)
        if res.status_code != 200:
            logger.warning("SEC XBRL index %sQ%s: HTTP %s", year, quarter, res.status_code)
            return []
        raw = res.content
        quarter_end = date(year + (quarter == 4), quarter * 3 % 12 + 1, 1)
        if date.today() >= quarter_end:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as fh:
                fh.write(raw)
    rows = []
    for line in gzip.decompress(raw).decode("latin-1").splitlines():
        cols = line.split("|")
        if len(cols) == 5 and cols[0].isdigit():
            rows.append((int(cols[0]), cols[1], cols[2], cols[3], cols[4]))
    _INDEX_QUARTERS[key] = rows
    return rows


def _names_index(filed: str) -> NameIndex:
    """Every XBRL filer's name as filed in the year to `filed`, up to that day."""
    if filed not in _NAMES:
        index = NameIndex()
        for year, quarter in _quarters(filed):
            for cik, name, _, day, _ in _index_quarter(year, quarter):
                if day <= filed:
                    index.add(cik, name)
        _NAMES[filed] = index
        while len(_NAMES) > 32:
            _NAMES.pop(next(iter(_NAMES)))
    return _NAMES[filed]


def _annual_reports(year: int, quarter: int) -> Dict[int, List[Tuple[str, str]]]:
    """CIK -> [(date filed, path)] of the annual reports in one quarter's index."""
    key = (year, quarter)
    if key not in _ANNUAL_BY_CIK:
        found: Dict[int, List[Tuple[str, str]]] = {}
        for cik, _, form, day, path in _index_quarter(year, quarter):
            if form in _ANNUAL_FORMS:
                found.setdefault(cik, []).append((day, path))
        _ANNUAL_BY_CIK[key] = found
    return _ANNUAL_BY_CIK[key]


def sic_at(cik: int, as_of_date: str) -> Optional[str]:
    """The industry code SEC had assigned a company when it filed its latest
    annual report on or before the date, read from that filing's header
    (<ASSIGNED-SIC>, about a kilobyte); None when no annual report is in the
    XBRL index of the quarters searched or the header cannot be read. Today's
    code (the submissions record) is not used: 6.5% of filers have a different
    one in 2026 than in 2021."""
    key = (cik, as_of_date)
    if key in _SIC:
        return _SIC[key]
    latest: Optional[Tuple[str, str]] = None
    for year, quarter in _quarters(as_of_date, _SIC_QUARTERS):
        for day, path in _annual_reports(year, quarter).get(cik, []):
            if day <= as_of_date and (latest is None or day > latest[0]):
                latest = (day, path)
    if latest is None:
        _SIC[key] = None
        return None
    accession = latest[1].rsplit("/", 1)[-1].removesuffix(".txt")
    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{accession}.hdr.sgml"
    try:
        res = http_breaker.get(url, headers=sec_headers(), timeout=15)
    except Exception as exc:                          # pragma: no cover - network
        logger.warning("SEC filing header %s: %r", accession, exc)
        return None                                   # not kept: a failure is not a finding
    match = re.search(r"<ASSIGNED-SIC>\s*(\d{3,4})", res.text) if res.status_code == 200 else None
    _SIC[key] = match.group(1).zfill(4) if match else None
    return _SIC[key]


def names_the_company(symbol: str, cik: int, own_cik: int, as_of_date: str) -> bool:
    """Whether a company's own latest annual report or prospectus filed on or
    before the date names `own_cik` as a competitor (named_companies, the same
    reading as the company's own filing gets)."""
    from .sec_text_fetcher import SECTextFetcher
    key = (cik, own_cik, as_of_date)
    if key not in _NAMES_IT:
        filing = SECTextFetcher().latest_filing(symbol, as_of_date)
        _NAMES_IT[key] = bool(filing) and any(
            c == own_cik for c, _ in named_companies(filing["text"], _names_index(filing["filed"]), cik))
    return _NAMES_IT[key]


def _industry_members(industry: str) -> List[str]:
    """Today's US-listed members of a Yahoo industry, largest by market value
    first (Yahoo's screener)."""
    if industry in _INDUSTRY:
        return _INDUSTRY[industry]
    import yfinance as yf
    from yfinance import EquityQuery
    from .sqlite_cache import GLOBAL_RATE_LIMITER
    symbols: List[str] = []
    for name in dict.fromkeys((industry, industry.replace(" - ", "—"))):
        GLOBAL_RATE_LIMITER.throttle()
        try:
            res = yf.screen(EquityQuery("and", [EquityQuery("eq", ["industry", name]),
                                                EquityQuery("eq", ["region", "us"])]),
                            sortField="intradaymarketcap", sortAsc=False, size=60)
        except Exception as exc:                          # pragma: no cover - network
            logger.warning("Yahoo screener for %r failed: %r", name, exc)
            continue
        symbols = [q["symbol"] for q in (res or {}).get("quotes", []) if q.get("symbol")]
        if symbols:
            break
    if symbols:
        _INDUSTRY[industry] = symbols
    return symbols


def industry_members(industry: str) -> List[str]:
    """Today's US-listed members of a Yahoo industry, the largest sixty by
    market value first; empty when Yahoo's screener cannot be read. Kept for
    the process, so an analysis asks Yahoo once (peer discovery reads it too)."""
    return _industry_members(industry)


def _sector_of(symbol: str) -> Optional[str]:
    if symbol not in _SECTOR:
        from .data_fetcher import _fetch_yfinance_info_with_retry
        _SECTOR[symbol] = (_fetch_yfinance_info_with_retry(symbol) or {}).get("sector") or None
    return _SECTOR[symbol]


def standing(sec_symbol: str, as_of_date: str) -> Optional[float]:
    """Revenue in USD of the last fiscal year filed by the date (0.0 for a
    company that reports none), or None when it had filed no statements on
    10-K, 10-Q or 40-F by then, or had stopped filing them. The revenue is a
    size, for ranking: a full year up to _SIZE_DAYS old stands (L3Harris moved
    its year-end in 2019, and its next full year was filed in February 2021)."""
    from . import fundamentals_history as fh
    from .fx import convert_flow
    fetcher = fh.SECEDGARFetcher()
    assets = fetcher.extract_xbrl_concept_series(sec_symbol, "Assets", as_of_date=as_of_date,
                                                 forms=["10-K", "10-KT", "10-Q", "40-F"])
    if not assets or fh._days_between(max(assets), as_of_date) > _STALE_DAYS:
        return None
    currency = fh._filed_unit(fetcher, sec_symbol, fh._XBRL_CONCEPT_MAP["total_revenue"], per_share=False)
    series = fh._merged_annual_revenue_series(fetcher, sec_symbol, as_of_date, unit=currency) if currency else {}
    ends = sorted(d for d in series if d <= as_of_date)
    if not ends or fh._days_between(ends[-1], as_of_date) > _SIZE_DAYS:
        return 0.0
    revenue = series[ends[-1]]
    if currency == "USD":
        return revenue
    start = (date.fromisoformat(ends[-1]) - timedelta(days=364)).isoformat()
    usd = convert_flow(revenue, currency, "USD", start, ends[-1])
    return usd if usd is not None else 0.0


# ---------------------------------------------------------------------------
# The group
# ---------------------------------------------------------------------------
def _candidate(cik: int, register: Dict[int, Tuple[str, str]], own_symbol: Optional[str],
               as_of_date: str) -> Tuple[Optional[Peer], Optional[str]]:
    """(the peer, None) or (None, why it is not one)."""
    if cik not in register:
        # Not "not listed on a US exchange today" (until 2026-11-25): a step must
        # not learn that a competitor of the date has left its exchange since.
        return None, "not in the register of listed companies this engine reads prices from"
    ticker, name = register[cik]
    if ticker == own_symbol:
        return None, ""
    mic = us_mic(ticker)
    if mic is None:
        return None, "its exchange is not stated in the US listing directories"
    revenue = standing(ticker, as_of_date)
    if revenue is None:
        return None, "filed no statements on 10-K, 10-Q or 40-F by the date"
    return Peer(f"{ticker}:{mic}", display_name(name), "", revenue), None


def _discover(listing: str, industry: Optional[str], sector: Optional[str], as_of_date: str) -> PeerGroup:
    from .sec_text_fetcher import SECTextFetcher
    lst = parse_listing(listing)
    own_symbol = lst.sec_symbol
    own_cik_str = get_cik_for_ticker(own_symbol) if own_symbol else None
    own_cik = int(own_cik_str) if own_cik_str else None
    register = _register()
    group = PeerGroup(peers=[], industry=industry)
    if not register:
        return group
    taken: Set[str] = set()

    named_ciks: List[int] = []
    if own_symbol:
        filing = SECTextFetcher().latest_filing(own_symbol, as_of_date)
        if filing:
            group.filing = f"{filing['form']} filed {filing['filed']}"
            index = _names_index(filing["filed"])
            for cik, phrase in named_companies(filing["text"], index, own_cik):
                if len(group.peers) >= MAX_NAMED:
                    break
                peer, why = _candidate(cik, register, own_symbol, as_of_date)
                if peer is not None and sector and _sector_of(peer.listing.split(":")[0]) not in (None, sector):
                    peer, why = None, "in another sector"
                if peer is None:
                    if why:
                        group.not_compared.append(f"{phrase} ({why})")
                    continue
                # The filing's words ("Raytheon Technologies", RTX Corp today),
                # unless they lost an ampersand with the HTML ("Johnson Johnson").
                lost = "&" in register[cik][1] and "&" not in phrase
                peer.source, peer.name = "named", (peer.name if lost else phrase)
                group.peers.append(peer)
                named_ciks.append(cik)
                taken.add(peer.listing)

    if industry and len(group.peers) < PEER_TARGET:
        by_symbol = {ticker: cik for cik, (ticker, _) in register.items()}
        candidates: List[Tuple[Peer, int]] = []
        for symbol in _industry_members(industry):
            if len(candidates) >= INDUSTRY_CANDIDATES:
                break
            cik = by_symbol.get(symbol.upper())
            if cik is None:
                continue                      # not on a US exchange (an OTC line, a foreign listing)
            peer, _ = _candidate(cik, register, own_symbol, as_of_date)
            if peer is None or peer.listing in taken:
                continue
            candidates.append((peer, cik))

        def by_revenue(found: List[Tuple[Peer, int]]) -> List[Tuple[Peer, int]]:
            return sorted(found, key=lambda pc: -(pc[0].revenue_usd or 0.0))

        naming = [(p, c) for p, c in candidates
                  if own_cik is not None and names_the_company(p.listing.split(":")[0], c, own_cik, as_of_date)]
        for p, _ in naming:
            p.source = "names_it"
        # The fill-up keeps to the SEC industry groups of the company and of the
        # peers named either way; with none known (a company outside SEC
        # coverage that names no one) it cannot screen and does not.
        groups = sorted({sic[:2] for sic in (sic_at(c, as_of_date) for c in
                                             ([own_cik] if own_cik is not None else []) + named_ciks
                                             + [c for _, c in naming]) if sic})
        inside: List[Tuple[Peer, int]] = []
        outside: List[Tuple[Peer, int]] = []
        for p, c in by_revenue([(p, c) for p, c in candidates if p.source != "names_it"]):
            sic = sic_at(c, as_of_date)
            if sic == _BLANK_CHECK:
                group.left_out.append(f"{p.name} ({p.listing.split(':')[0]}, a blank-check company at the date)")
                continue
            if not groups or (sic is not None and sic[:2] in groups):
                p.source = "industry"
                inside.append((p, c))
            else:
                p.source, p.sic = "industry_other", sic
                outside.append((p, c))
        group.sic_groups = groups
        ordered = by_revenue(naming) + inside + outside
        group.peers.extend(p for p, _ in ordered[:PEER_TARGET - len(group.peers)])
    return group


def discover(listing: str, industry: Optional[str], sector: Optional[str], as_of_date: str) -> Optional[PeerGroup]:
    """The peers of `listing` at `as_of_date` (see the module), or None when
    fewer than MIN_PEERS were found. Kept for the process."""
    key = (listing.upper(), industry or "", sector or "", as_of_date)
    if key not in _MEMO:
        try:
            group = _discover(listing, industry, sector, as_of_date)
        except Exception as exc:
            logger.warning("peer discovery for %s at %s failed: %r", listing, as_of_date, exc)
            return None
        _MEMO[key] = group
    group = _MEMO[key]
    return group if len(group.peers) >= MIN_PEERS else None

