"""The fund a company's industry is read through, chosen from the funds' own
holdings as SEC Form N-PORT had made them public on the analysis date
(2026-10-19; on by default since 2026-10-23, after phase 4 measured it on the
four US cases and three companies outside them; HOMM_ETF_BY_HOLDINGS=0 reads
the hand-made industry table instead).

WHY
Factors 3 and 4 read the company's industry through one exchange-traded fund
-- its flows, its return against the market's, its betas to five macro series
-- and Factor 18 looks for an index hedge in it. Which fund was a hand-made
table, data_fetcher.INDUSTRY_ETF_MAP: twelve industries, three of them the
industries of three held-out cases, the ones it was built for, and the sector
fund for every other company. Rule 5 (check 5) rules out a hand-made list.
This module chooses the fund by a rule, from the funds' filings.

WHAT IS READ
SEC's Form N-PORT data sets (Division of Economic and Risk Analysis): one file
per calendar quarter of filings, from October 2019, holding every public
N-PORT -- each holding's issuer, CUSIP, the ticker where the filer gives one,
and its value as a percentage of the fund's net assets -- with each filing's
date. A quarter's file is 240-380 MB. It is read once into two small tables
kept in the cache (the funds, and their long positions in common stock), and
the file itself is not kept.

THE RULE
1. Each fund's report public on the date: of its filings on or before the
   date, the one for the latest period; an amendment filed by the date
   replaces the original. The quarter of the date and the one before are
   read, which holds every fund's latest quarterly report: each fund files
   one every three months.
2. The company: every CUSIP its shares are held under, found from the
   holdings that carry its name and its ticker. Where one of the two finds
   nothing, the other alone: a company renamed since keeps its ticker.
3. Its industry: the companies Yahoo files under the company's industry, the
   sixty largest US listings (peer_discovery._industry_members, the list peer
   discovery reads), each found by the CUSIP its ticker is held under.
4. The candidates: the exchange-traded funds that hold the company
   (fund_flows.exchange_traded_symbols: a share class whose symbol has at
   most four letters), and the sector ETF whether it holds the company or
   not. A fund whose long common stock is less than MIN_EQUITY_PCT of its net
   assets is not a candidate. A leveraged or an inverse fund holds 30-80% of
   its net assets in stocks and the rest in swaps and cash, so its price
   moves by a multiple of its holdings; an index fund holds 98-100% (21 funds
   read from the 2021 Q1 data set, 2026-10-19). The 90% between the two is
   ENGINEERING JUDGMENT, not course-cited.
5. The fund: the candidate with the largest share of its net assets in the
   industry's companies other than the company itself, where that share is
   larger than the sector ETF's; otherwise the sector ETF. Of two equal
   shares, the larger fund.

LIMITS, stated rather than papered over
- A European UCITS fund files no N-PORT: a European listing keeps its
  region's sector fund (DataFetcher.with_comparison_fund).
- The data sets begin with filings of October 2019. On a date in late 2019
  only the funds that had filed by then are seen; some filed their first
  public N-PORT in December 2019 or later.
- SEC's fund ticker file and Yahoo's industry members are today's: a fund
  closed since the date cannot be chosen, and a company that has changed
  industry since is counted in its industry of today.
- A quarter's file is published some weeks after the quarter ends. On a date
  in the quarter after, the latest filings are not in a file yet; the
  quarter before is read in their place, and the description says which
  filings were read.
"""
from __future__ import annotations

import fcntl
import logging
import os
import re
import shutil
import tempfile
import zipfile
from collections import Counter
from datetime import date
from typing import Dict, Iterable, List, NamedTuple, Optional, Set, Tuple

from . import fund_flows, http_breaker
from .sec_edgar import _RATE_LIMITER, sec_headers
from .sqlite_cache import resolve_cache_dir

logger = logging.getLogger(__name__)

ENV = "HOMM_ETF_BY_HOLDINGS"
PROV_REAL = "SEC_NPORT_HOLDINGS"
PROV_NO_SET = "UNAVAILABLE_NO_NPORT_DATA_SET"
PROV_NOT_HELD = "UNAVAILABLE_COMPANY_NOT_IN_HOLDINGS"
PROV_SECTOR = "SEC_NPORT_HOLDINGS (sector ETF kept)"

_URL = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/{label}_nport.zip"
FIRST_QUARTER = (2019, 4)   # "XML data submitted from October 2019" (the data sets' readme)
MIN_EQUITY_PCT = 90.0       # ENGINEERING JUDGMENT, see THE RULE, step 4
_TIMEOUT = 120
_TABLES = ("SUBMISSION", "FUND_REPORTED_INFO", "FUND_REPORTED_HOLDING", "IDENTIFIERS")
_TABLES_VERSION = "v1"      # raised whenever build_tables writes other columns: the old tables are then not read
_CUSIP = re.compile(r"^[0-9A-Z]{8}[0-9]$")


def enabled() -> bool:
    return (os.environ.get(ENV) or "1").strip().lower() not in {"0", "false", "off", "no"}


class FundChoice(NamedTuple):
    """One candidate fund, as its latest N-PORT public on the date holds."""
    ticker: str
    series_name: str
    filed: str              # the N-PORT's filing date
    period: str             # the date its holdings are reported at
    net_assets: float       # USD
    industry_pct: float     # % of net assets in the industry's companies, the company apart
    company_pct: float      # % of net assets in the company
    members_held: int       # how many of the industry's companies it holds
    is_sector_etf: bool


class Ranking(NamedTuple):
    """The candidates of THE RULE, step 5, best first, and what they were read from."""
    funds: List[FundChoice]     # the funds holding the company that beat the sector ETF, ranked
    sector: Optional[FundChoice]  # the sector ETF, where its N-PORT was read
    holders: int                # exchange-traded funds holding the company
    members_found: int          # industry companies found in any fund's holdings
    filings_read: str           # "filings of 2020 Q4 and 2021 Q1, to 2021-02-11"
    provenance: str
    reason: str = ""            # why there is no ranking, when there is none


# ---------------------------------------------------------------------------
# The quarterly data sets
# ---------------------------------------------------------------------------
def _quarter(day: str) -> Tuple[int, int]:
    d = date.fromisoformat(day)
    return d.year, (d.month - 1) // 3 + 1


def _previous(q: Tuple[int, int]) -> Tuple[int, int]:
    return (q[0], q[1] - 1) if q[1] > 1 else (q[0] - 1, 4)


def _label(q: Tuple[int, int]) -> str:
    return f"{q[0]}q{q[1]}"


def _set_dir() -> str:
    d = os.path.join(resolve_cache_dir()[0], "nport_sets")
    os.makedirs(d, exist_ok=True)
    return d


def _sql_path(path: str) -> str:
    return path.replace("'", "''")


def _sql_list(paths: Iterable[str]) -> str:
    """A list of file paths as a SQL literal (DuckDB prepares no CREATE VIEW)."""
    return "[" + ", ".join(f"'{_sql_path(p)}'" for p in paths) + "]"


def ticker_key(symbol: Optional[str]) -> str:
    """A ticker as compared: its first word, upper case, letters and digits
    only ("LMT US" -> "LMT"; "BRK/B", "BRK.B" and "BRK-B" -> "BRKB")."""
    first = (symbol or "").strip().split(" ")[0]
    return re.sub(r"[^0-9A-Z]", "", first.upper())


def build_tables(zip_path: str, funds_out: str, holdings_out: str) -> None:
    """One quarter's data set into two tables (Parquet): the funds -- each
    filing's accession, filing date, form, report date, series and net
    assets -- and their long positions in common stock, with the issuer's
    name as compared (peer_discovery.normalize_name), its CUSIP, the ticker
    where the filer gives one, and the percentage of net assets. Raises when
    the file cannot be read; nothing is written then."""
    import duckdb
    from .peer_discovery import normalize_name

    tmp = tempfile.mkdtemp(dir=os.path.dirname(funds_out) or None)
    try:
        with zipfile.ZipFile(zip_path) as zf:
            for name in _TABLES:
                zf.extract(f"{name}.tsv", tmp)

        def tsv(name: str) -> str:
            path = _sql_path(os.path.join(tmp, f"{name}.tsv"))
            return f"read_csv('{path}', delim='\t', header=true, all_varchar=true, quote='', escape='')"

        con = duckdb.connect()
        con.execute(f"""
            create table funds as
            select s.ACCESSION_NUMBER acc, strptime(s.FILING_DATE, '%d-%b-%Y')::date filed, s.SUB_TYPE sub_type,
                   strptime(s.REPORT_DATE, '%d-%b-%Y')::date period, f.SERIES_ID series_id,
                   f.SERIES_NAME series_name, try_cast(f.NET_ASSETS as double) net_assets
            from {tsv('SUBMISSION')} s join {tsv('FUND_REPORTED_INFO')} f using (ACCESSION_NUMBER)
            where s.SUB_TYPE in ('NPORT-P', 'NPORT-P/A')""")
        con.execute(f"""
            create table ids as
            select HOLDING_ID hid, min(upper(trim(IDENTIFIER_TICKER))) ticker
            from {tsv('IDENTIFIERS')} where nullif(trim(IDENTIFIER_TICKER), '') is not null group by 1""")
        con.execute(f"""
            create table hold as
            select ACCESSION_NUMBER acc, HOLDING_ID hid, ISSUER_NAME issuer, ISSUER_CUSIP cusip,
                   try_cast(PERCENTAGE as double) pct
            from {tsv('FUND_REPORTED_HOLDING')} where ASSET_CAT = 'EC' and PAYOFF_PROFILE = 'Long'""")
        names = [r[0] for r in con.execute("select distinct issuer from hold where issuer is not null").fetchall()]
        con.execute("create table keys (issuer varchar, name_key varchar)")
        con.executemany("insert into keys values (?, ?)", [(n, normalize_name(n)) for n in names])
        tickers = [r[0] for r in con.execute("select distinct ticker from ids").fetchall()]
        con.execute("create table tkeys (ticker varchar, ticker_key varchar)")
        con.executemany("insert into tkeys values (?, ?)", [(t, ticker_key(t)) for t in tickers])
        con.execute(f"copy funds to '{_sql_path(funds_out)}.part' (format parquet)")
        con.execute(f"""
            copy (select h.acc, k.name_key, h.cusip, t.ticker_key ticker, h.pct
                  from hold h left join keys k using (issuer) left join ids i using (hid)
                  left join tkeys t using (ticker))
            to '{_sql_path(holdings_out)}.part' (format parquet)""")
        con.close()
        os.replace(holdings_out + ".part", holdings_out)
        os.replace(funds_out + ".part", funds_out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        for p in (funds_out + ".part", holdings_out + ".part"):
            if os.path.exists(p):
                os.remove(p)


def quarter_tables(q: Tuple[int, int]) -> Optional[Tuple[str, str]]:
    """(funds table, holdings table) of one quarter's data set, built on first
    use; None when SEC has not published it (before October 2019, or a
    quarter too recent) or it could not be read. A miss is not kept: a later
    call asks again."""
    if q < FIRST_QUARTER:
        return None
    d, label = _set_dir(), _label(q)
    funds = os.path.join(d, f"{label}_funds.{_TABLES_VERSION}.parquet")
    holdings = os.path.join(d, f"{label}_holdings.{_TABLES_VERSION}.parquet")
    if os.path.exists(funds) and os.path.exists(holdings):
        return funds, holdings
    with open(os.path.join(d, f"{label}.lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)      # one process builds a quarter; another waits for it
        try:
            if os.path.exists(funds) and os.path.exists(holdings):
                return funds, holdings
            zip_path = os.path.join(d, f"{label}_nport.zip")
            try:
                _RATE_LIMITER.wait()
                with http_breaker.get(_URL.format(label=label), headers=sec_headers(), timeout=_TIMEOUT,
                                      stream=True) as res:
                    if res.status_code != 200:
                        logger.info("N-PORT data set %s: HTTP %s", label, res.status_code)
                        return None
                    with open(zip_path + ".part", "wb") as fh:
                        for chunk in res.iter_content(1 << 20):
                            fh.write(chunk)
                os.replace(zip_path + ".part", zip_path)
                build_tables(zip_path, funds, holdings)
            except Exception as exc:  # a failed read is a gap, never a guess
                logger.warning("N-PORT data set %s could not be read: %r", label, exc)
                return None
            finally:
                for p in (zip_path, zip_path + ".part"):
                    if os.path.exists(p):
                        os.remove(p)
            return funds, holdings
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _sets_for(as_of_date: str) -> Tuple[List[Tuple[str, str]], List[Tuple[int, int]]]:
    """The tables of the date's quarter and the one before; where the one
    before is not published, the quarter before that in its place."""
    q = _quarter(as_of_date)
    tables, read = [], []
    own = quarter_tables(q)
    if own is not None:
        tables.append(own)
        read.append(q)
    p = _previous(q)
    for _ in range(2):
        if p < FIRST_QUARTER:
            break
        t = quarter_tables(p)
        if t is not None:
            tables.append(t)
            read.append(p)
            break
        p = _previous(p)
    return tables, sorted(read)


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------
def _valid(cusip: Optional[str]) -> bool:
    return bool(cusip) and bool(_CUSIP.match(cusip or "")) and cusip != "000000000"


def _company_cusips(con, symbol: str, name: Optional[str]) -> Set[str]:
    """THE RULE, step 2."""
    from .peer_discovery import normalize_name
    key = normalize_name(name or "")
    by_name: Counter = Counter()
    if key:
        by_name = Counter(c for (c,) in con.execute("select cusip from h where name_key = ?", [key]).fetchall()
                          if _valid(c))
    by_ticker = Counter(c for (c,) in con.execute("select cusip from h where ticker = ?",
                                                  [ticker_key(symbol)]).fetchall() if _valid(c))
    if by_name:
        return set(by_name)   # every class held under its name, the listing's among them where it has a ticker
    if by_ticker:
        return {by_ticker.most_common(1)[0][0]}
    return set()


def _member_cusips(con, symbols: Iterable[str], company: Set[str]) -> Set[str]:
    """THE RULE, step 3: each member's CUSIP is the one its ticker is held
    under most often (a foreign company's local ticker can be the same)."""
    keys = sorted({ticker_key(s) for s in symbols} - {""})
    if not keys:
        return set()
    counts: Dict[str, Counter] = {}
    for tk, cusip, n in con.execute(
            "select ticker, cusip, count(*) from h where ticker in (select unnest(?::varchar[])) group by 1, 2",
            [keys]).fetchall():
        if _valid(cusip):
            counts.setdefault(tk, Counter())[cusip] += n
    return {c.most_common(1)[0][0] for c in counts.values()} - company


def rank(company_name: Optional[str], symbol: str, industry_symbols: Iterable[str],
         sector_etf: Optional[str], as_of_date: str) -> Ranking:
    """THE RULE, steps 1-5, on the data sets that cover the date."""
    import duckdb
    tables, read = _sets_for(as_of_date)
    if not tables:
        return Ranking([], None, 0, 0, "", PROV_NO_SET,
                       f"no N-PORT data set covers {as_of_date} (the data sets begin with filings of "
                       f"October 2019)")
    quarters = " and ".join(f"{y} Q{n}" for y, n in read)
    filings_read = f"the N-PORTs filed in {quarters}, to {as_of_date}"
    con = duckdb.connect()
    con.execute(f"create view funds as select * from read_parquet({_sql_list(f for f, _ in tables)})")
    con.execute(f"create view hold as select * from read_parquet({_sql_list(h for _, h in tables)})")
    con.execute("""
        create table latest as
        with f as (select * from funds where filed <= ?::date and series_id is not null and series_id <> 'N/A'),
             p as (select series_id, max(period) period from f group by 1)
        select f.* from f join p using (series_id, period)
        qualify row_number() over (partition by series_id order by filed desc, acc desc) = 1""", [as_of_date])
    con.execute("create table h as select hold.* from hold join latest using (acc)")
    company = _company_cusips(con, symbol, company_name)
    if not company:
        return Ranking([], None, 0, 0, filings_read, PROV_NOT_HELD,
                       f"no fund held the company's shares in {filings_read}")
    members = _member_cusips(con, [s for s in industry_symbols if ticker_key(s) != ticker_key(symbol)], company)
    rows = con.execute("""
        select l.series_id, l.series_name, l.filed, l.period, l.net_assets, sum(h.pct) equity,
               coalesce(sum(h.pct) filter (where h.cusip in (select unnest(?::varchar[]))), 0) company,
               coalesce(sum(h.pct) filter (where h.cusip in (select unnest(?::varchar[]))), 0) industry,
               count(distinct h.cusip) filter (where h.cusip in (select unnest(?::varchar[]))) held
        from latest l join h using (acc) group by all""",
                       [sorted(company), sorted(members), sorted(members)]).fetchall()
    con.close()
    etfs = fund_flows.exchange_traded_symbols()
    sector_key = (sector_etf or "").upper()
    sector: Optional[FundChoice] = None
    holding: List[FundChoice] = []
    for sid, name, filed, period, net_assets, equity, company_pct, industry_pct, held in rows:
        ticker = etfs.get(sid)
        if ticker is None or (equity or 0) < MIN_EQUITY_PCT or not net_assets:
            continue
        choice = FundChoice(ticker, name or "", str(filed), str(period), float(net_assets), float(industry_pct),
                            float(company_pct), int(held), ticker == sector_key)
        if choice.is_sector_etf:
            sector = choice
        elif company_pct > 0:
            holding.append(choice)
    floor = sector.industry_pct if sector is not None else 0.0
    better = sorted((c for c in holding if c.industry_pct > floor),
                    key=lambda c: (-c.industry_pct, -c.net_assets, c.ticker))
    return Ranking(better, sector, len(holding), len(members), filings_read, PROV_REAL)


def describe(choice: Optional[FundChoice], ranking: Ranking, industry: Optional[str],
             sector_etf: Optional[str]) -> str:
    """One line on how the comparison fund was chosen, for Factors 3 and 4."""
    if ranking.provenance not in (PROV_REAL,):
        return f"{sector_etf or 'no fund'} (the sector ETF): no fund chosen by holdings -- {ranking.reason}"
    of_industry = (f"the {ranking.members_found} companies Yahoo files under its industry, {industry}, that "
                   f"funds held" if industry else "its industry's companies")
    sector_part = (f"the sector ETF {ranking.sector.ticker} holds {ranking.sector.industry_pct:.1f}% in them"
                   if ranking.sector is not None else
                   f"the sector ETF {sector_etf or '(none)'} was not among the N-PORTs read")
    if choice is None or choice.is_sector_etf:
        if ranking.holders == 0:
            return (f"{sector_etf or 'no fund'} (the sector ETF): no exchange-traded fund held the company in "
                    f"{ranking.filings_read}")
        return (f"{sector_etf or 'no fund'} (the sector ETF): none of the {ranking.holders} exchange-traded funds "
                f"holding the company in {ranking.filings_read} held more of {of_industry} than the sector "
                f"ETF; {sector_part}")
    others = [c for c in ranking.funds if c.ticker != choice.ticker][:3]
    runners = ("; next: " + ", ".join(f"{c.ticker} {c.industry_pct:.1f}%" for c in others)) if others else ""
    return (f"{choice.ticker} ({choice.series_name}): {choice.industry_pct:.1f}% of its net assets in "
            f"{choice.members_held} of {of_industry}, beside {choice.company_pct:.2f}% in the company -- the "
            f"largest share among the {ranking.holders} exchange-traded funds holding the company in "
            f"{ranking.filings_read} (its own filed {choice.filed}, holdings at {choice.period}); "
            f"{sector_part}{runners}")
