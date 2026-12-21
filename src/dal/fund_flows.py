"""Money flowing into or out of an industry's funds, as reported to the SEC
(Form N-PORT) and public on the analysis date (2026-10-15).

WHY
Factor 3 asks where money is flowing. Homm answers it with fund flows by
industry ("of 75 industries, the one Lockheed operates in has the eighth-largest
inflows", from an ETF-flow ranking). The engine had no flow data: it read the
industry ETF's one-year price return against the S&P 500's and called the gap a
flow -- on Lockheed's 2021-02-11 a commercial-aerospace slump in ITA's price
read as "money leaving the industry". A price return is not a flow.

WHAT IS READ
Form N-PORT, Item B.6 ("flow information"): for each of the three months of a
fiscal quarter, the dollar value of fund shares sold, of distributions
reinvested and of shares redeemed, beside the fund's net assets. Each quarter
is filed within 60 days of its end, and its quarter-end report is public upon
filing (SEC Release IC-33384, 2019), so on any date the latest quarter the
filings had made public is known exactly -- no look-ahead, no revision.

- The fund: SEC's fund ticker file (company_tickers_mf.json) gives a ticker's
  trust CIK and series id; EDGAR lists the series' NPORT-P filings, read whole
  and filtered by filing date here (see _filings_before for why not by EDGAR).
- Net flow per month = sales + reinvestment - redemption; the quarter's sum as
  a share of net assets is the flow intensity, comparable across funds. Each
  of the three is a total, whatever sign a filer gives it (month_net_flow).
- Ranking: the company's fund among the sector and industry ETFs the engine
  maps (data_fetcher.SECTOR_ETF_MAP, INDUSTRY_ETF_MAP), each on its own latest
  public quarter -- funds' fiscal quarters differ, and each period is stated.
  With the fund chosen from the funds' holdings (HOMM_ETF_BY_HOLDINGS, on by default,
  src/dal/fund_holdings.py), among the sector ETFs only: the industry table
  is hand-made.

LIMITS, stated rather than papered over
- A European UCITS fund files no N-PORT; nor does a unit investment trust such
  as SPY. Those read UNAVAILABLE.
- Public N-PORT filings begin in 2019; an earlier date reads UNAVAILABLE.
- The ticker file is SEC's current one: a fund ticker reused since the date
  would map to the new fund. Sector and industry ETF tickers are stable; the
  series name is printed so a reader can see which fund was read.
"""

import html
import json
import logging
import os
import re
from datetime import date
from typing import Dict, Iterable, List, NamedTuple, Optional, Tuple

from . import http_breaker
from .sqlite_cache import resolve_cache_dir
from .sec_edgar import _RATE_LIMITER, _SECRateLimiter, sec_headers

logger = logging.getLogger(__name__)

_TICKERS_URL = "https://www.sec.gov/files/company_tickers_mf.json"
_SERIES_FEED = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={series}&type=NPORT-P"
                "&owner=include&count={count}&start={start}&output=atom")
_FEED_PAGE = 100
_TIMEOUT = 30
# EDGAR answers a query for a series it was asked about within the last moment
# from that earlier answer, whatever the date filter (2026-10-15).
_FEED_LIMITER = _SECRateLimiter(min_interval=1.0)

PROV_REAL = "SEC_NPORT"
PROV_NO_FUND = "UNAVAILABLE_NO_SEC_FUND"
PROV_NO_FILING = "UNAVAILABLE_NO_NPORT_BY_DATE"
PROV_FETCH_FAILED = "UNAVAILABLE_FETCH_FAILED"
PROV_NEGATIVE_SALES = "UNAVAILABLE_NEGATIVE_SALES"


class FundFlow(NamedTuple):
    """One fund's latest public quarter of flows."""
    ticker: str
    series_name: str
    filed: str                 # the N-PORT's filing date (YYYY-MM-DD)
    period_end: str            # the quarter it reports (YYYY-MM-DD)
    net_assets: float          # USD
    monthly_net: List[float]   # three months, oldest first, USD
    quarter_net: float         # USD
    quarter_pct: float         # quarter_net / net_assets * 100


def _cache_dir() -> str:
    d = os.path.join(resolve_cache_dir()[0], "fund_flows")
    os.makedirs(d, exist_ok=True)
    return d


def _get(url: str) -> Optional[str]:
    try:
        _RATE_LIMITER.wait()
        res = http_breaker.get(url, headers=sec_headers(), timeout=_TIMEOUT)
        if res.status_code == 200:
            return res.text
        logger.warning("fund_flows: %s returned %s", url, res.status_code)
    except Exception as exc:  # a provider failure reads UNAVAILABLE, never a guess
        logger.warning("fund_flows: %s failed (%s)", url, exc)
    return None


_series_by_ticker: Optional[Dict[str, Tuple[int, str]]] = None


def _fund_tickers() -> Optional[Dict[str, Tuple[int, str]]]:
    """SEC's fund ticker file: ticker -> (trust CIK, series id); None when it
    could not be read."""
    global _series_by_ticker
    if _series_by_ticker is None:
        path = os.path.join(_cache_dir(), "company_tickers_mf.json")
        text = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        else:
            text = _get(_TICKERS_URL)
            if text is not None:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(text)
        if text is None:
            return None
        rows = json.loads(text).get("data") or []
        _series_by_ticker = {str(r[3]).upper(): (int(r[0]), str(r[1])) for r in rows if r[1]}
    return _series_by_ticker


def fund_series(ticker: str) -> Optional[Tuple[int, str]]:
    """(trust CIK, series id) for a fund ticker, from SEC's fund ticker file;
    None when SEC knows no fund under it."""
    tickers = _fund_tickers()
    return tickers.get(ticker.upper()) if tickers is not None else None


def exchange_traded_symbols() -> Dict[str, str]:
    """Series id -> the symbol of its exchange-traded share class, for every
    fund series in SEC's fund ticker file that has one: a symbol of at most
    four letters. A mutual fund's symbol has five letters ending in X (28,589
    rows read 2026-10-19: 22,773 of them), and a closed-end fund or a unit
    investment trust is not in the file. Where a series has several such
    classes, the first symbol in alphabetical order. Empty when the file could
    not be read."""
    out: Dict[str, str] = {}
    for symbol, (_, series_id) in sorted((_fund_tickers() or {}).items()):
        if 1 <= len(symbol) <= 4 and symbol.isalpha():
            out.setdefault(series_id, symbol)
    return out


def _series_filings(series_id: str) -> Optional[List[List[str]]]:
    """[filing date, index URL] of every NPORT-P the series has filed, newest
    first, page by page; None when EDGAR could not be read."""
    out: List[List[str]] = []
    start = 0
    while True:
        _FEED_LIMITER.wait()
        text = _get(_SERIES_FEED.format(series=series_id, count=_FEED_PAGE, start=start))
        if text is None or "<feed" not in text:
            return None
        page = re.findall(r"<filing-date>(.*?)</filing-date>.*?<filing-href>(.*?)</filing-href>", text, re.S)
        out.extend([d, u] for d, u in page)
        if len(page) < _FEED_PAGE:
            return out
        start += _FEED_PAGE


def _filings_before(series_id: str, as_of_date: str) -> Optional[List[Tuple[str, str]]]:
    """(filing date, index URL) of the series' NPORT-P filings on or before
    as_of_date, newest first; None when EDGAR could not be read.

    The series' whole list is read and the date applied here. EDGAR's own
    filter (dateb) cannot be trusted: asked about the same series again within
    a moment, it answers from the earlier answer, whatever date is asked --
    measured 2026-10-15, seven of twelve back-to-back reads of one series at
    alternating dates came back with another date's list, while twelve of
    twelve read a second apart were right and different series never crossed
    (22 of 22). Until then each (series, date) answer was cached on disk as
    read, so a wrong one stayed.
    A list read on a given day holds every filing made before it, so it serves
    any earlier date and is read again only for a later one."""
    path = os.path.join(_cache_dir(), f"feed_{series_id}.json")
    cached = None
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            cached = json.load(fh)
    if cached is None or as_of_date >= cached["read_on"]:
        filings = _series_filings(series_id)
        if filings is None:
            return None
        cached = {"read_on": date.today().isoformat(), "filings": filings}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(cached, fh)
    return [(d, u) for d, u in cached["filings"] if d <= as_of_date]


def _tag(xml: str, name: str) -> Optional[str]:
    m = re.search(r"<(?:\w+:)?%s>(.*?)</(?:\w+:)?%s>" % (name, name), xml, re.S)
    return m.group(1).strip() if m else None


def parse_nport(xml: str) -> Optional[dict]:
    """The flow information of one N-PORT: series, period, net assets and the
    three months' (sales, reinvestment, redemption); None when it lacks any."""
    months = []
    for n in (1, 2, 3):
        m = re.search(r"<(?:\w+:)?mon%dFlow\b([^>]*)/?>" % n, xml)
        if m is None:
            return None
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        try:
            months.append([float(attrs["sales"]), float(attrs["reinvestment"]), float(attrs["redemption"])])
        except (KeyError, ValueError):
            return None
    try:
        net_assets = float(_tag(xml, "netAssets") or "")
    except ValueError:
        return None
    period = _tag(xml, "repPdDate")
    if not period or net_assets <= 0:
        return None
    return {"series_id": _tag(xml, "seriesId"), "series_name": html.unescape(_tag(xml, "seriesName") or ""),
            "period_end": period, "net_assets": net_assets, "months": months}


def _filing_flows(index_url: str) -> Optional[dict]:
    """The parsed N-PORT behind one filing index page, cached per accession."""
    acc = index_url.rstrip("/").rsplit("/", 1)[-1].replace("-index.htm", "")
    path = os.path.join(_cache_dir(), f"nport_{acc}.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    index = _get(index_url)
    if index is None:
        return None
    # The raw document, not the XSL rendering (xslFormNPORT-P_X01/...).
    docs = [d for d in re.findall(r'href="(/Archives/edgar/data/[^"]+/primary_doc\.xml)"', index) if "/xsl" not in d]
    if not docs:
        return None
    xml = _get("https://www.sec.gov" + docs[0])
    parsed = parse_nport(xml) if xml else None
    if parsed is not None:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(parsed, fh)
    return parsed


def month_net_flow(sales: float, reinvestment: float, redemption: float) -> Optional[float]:
    """One month's net flow, or None when the month cannot be read.

    Item B.6 asks for totals -- "Total net asset value of shares sold",
    "... sold in connection with reinvestments", "... shares redeemed or
    repurchased" (Form N-PORT, sec.gov/files/formn-port.pdf p.8) -- and where
    the form wants a negative number it says so (losses, depreciation). Three
    of the 22 funds this engine maps enter redemptions as negative numbers
    (URA and JETS in every filing read, GDX in 2019), the other nineteen as
    positive. Until 2026-10-16 the net was sales + reinvestment - redemption
    either way, so their money going out counted as money coming in: URA's
    4.35M redeemed in August 2019 read as a 4.35M inflow, while the fund's own
    page showed 150,000 shares fewer. A redemption is an outflow whatever its
    sign. A negative amount sold has no reading under the form -- it could be
    a correction or a netted figure -- so that month is not read."""
    if sales < 0 or reinvestment < 0:
        return None
    return sales + reinvestment - abs(redemption)


def fund_flow_on(ticker: str, as_of_date: str) -> Tuple[Optional[FundFlow], str]:
    """(the fund's latest public quarter of flows on as_of_date, provenance)."""
    series = fund_series(ticker)
    if series is None:
        return None, PROV_NO_FUND
    filings = _filings_before(series[1], as_of_date)
    if filings is None:
        return None, PROV_FETCH_FAILED
    for filed, index_url in filings:
        parsed = _filing_flows(index_url)
        if parsed is None or (parsed.get("series_id") and parsed["series_id"] != series[1]):
            continue
        nets = [month_net_flow(s, r, d) for s, r, d in parsed["months"]]
        monthly = [n for n in nets if n is not None]
        if len(monthly) < len(nets):
            # The latest public quarter is unreadable; an older one is not
            # put in its place.
            return None, PROV_NEGATIVE_SALES
        q = sum(monthly)
        return FundFlow(ticker.upper(), parsed["series_name"], filed, parsed["period_end"], parsed["net_assets"],
                        monthly, q, q / parsed["net_assets"] * 100.0), PROV_REAL
    return None, PROV_NO_FILING


def flow_rank(ticker: str, universe: Iterable[str], as_of_date: str
              ) -> Tuple[Optional[int], List[FundFlow]]:
    """(the fund's rank by quarterly flow as a share of net assets, 1 = largest
    inflow, among the funds of `universe` that had a public quarter; those
    funds, ranked). None when the fund itself has none."""
    flows = []
    for t in dict.fromkeys([ticker.upper(), *(u.upper() for u in universe)]):
        f, _ = fund_flow_on(t, as_of_date)
        if f is not None:
            flows.append(f)
    flows.sort(key=lambda f: f.quarter_pct, reverse=True)
    rank = next((i for i, f in enumerate(flows, 1) if f.ticker == ticker.upper()), None)
    return rank, flows


def describe(flow: FundFlow) -> str:
    """One line for a step's measured inputs."""
    months = ", ".join(f"{m / 1e6:+,.1f}M" for m in flow.monthly_net)
    return (f"{flow.ticker} ({flow.series_name}): net flow {flow.quarter_net / 1e6:+,.1f}M USD over the quarter "
            f"to {flow.period_end} ({flow.quarter_pct:+.1f}% of its net assets at the quarter's end, {flow.net_assets / 1e9:,.2f}bn; "
            f"by month {months}); SEC Form N-PORT filed {flow.filed}, the latest public by the date")
