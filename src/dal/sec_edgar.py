import os
import time
import json
import logging
import threading
import requests
from . import http_breaker
from typing import Dict, Any, List, Optional, Tuple
from .. import config_env  # noqa: F401  -- loads PROJECT_ROOT/.env, which holds the SEC contact
from .listings import sec_symbol_of
from .sec_edgar_cache import GLOBAL_SEC_FACTS_CACHE, STATUS_OK, STATUS_NO_CIK, STATUS_NOT_FOUND, STATUS_ERROR

logger = logging.getLogger(__name__)

SEC_CONTACT_ENV = "AI_STOCK_ANALYST_SEC_CONTACT"


class SECContactMissing(RuntimeError):
    """No contact is configured for SEC requests, so none is made."""


def sec_headers() -> Dict[str, str]:
    """The User-Agent SEC's fair-access policy asks every client to send:
    who is calling, and an e-mail address that reaches them.

    The address is configuration, never code: AI_STOCK_ANALYST_SEC_CONTACT,
    from .env locally and a repository variable in CI. Until 2026-10-06 every
    request carried a made-up admin@hommanalyst.org; without a configured
    address, no request is sent at all."""
    contact = os.environ.get(SEC_CONTACT_ENV, "").strip()
    if "@" not in contact:
        raise SECContactMissing(
            f"{SEC_CONTACT_ENV} is {'not set' if not contact else repr(contact) + ', not an e-mail address'}: "
            f"SEC asks every client for a reachable contact. Add {SEC_CONTACT_ENV}=you@example.com to .env.")
    return {"User-Agent": f"AI_Stock_Analyst {contact}"}

# Cache CIK lookup table (in-process mirror of GLOBAL_SEC_FACTS_CACHE's persisted map)
_CIK_CACHE: Dict[str, str] = {}
_cik_map_loaded = False
_cik_lock = threading.Lock()


class _SECRateLimiter:
    """
    Enforces SEC's strict 10 req/s limit across every call site and thread.
    A plain per-call `time.sleep(0.12)` only paces a single caller -- once
    fetch_company_facts is driven concurrently (e.g. a staged bulk-download
    script), independent threads each sleeping 0.12s can still burst well
    over 10 req/s in aggregate. This serializes real request timestamps
    behind one lock instead.
    """

    def __init__(self, min_interval: float = 1.0 / 9.0):
        self._min_interval = min_interval
        self._lock = threading.Lock()
        self._last_request_ts = 0.0

    def wait(self):
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_request_ts
            if elapsed < self._min_interval:
                time.sleep(self._min_interval - elapsed)
            self._last_request_ts = time.monotonic()


_RATE_LIMITER = _SECRateLimiter()


def _is_visible_as_of(item: Dict[str, Any], as_of_date: str) -> bool:
    """
    True only if this XBRL fact's real SEC filing date is on or before
    as_of_date -- i.e. the fact was actually public knowledge at decision
    time, not just that the fiscal period it covers had already ended.

    A fact with no recorded `filed` date is treated as NOT visible rather
    than assumed safe: SEC XBRL populates `filed` on essentially every
    modern company-facts entry, so the exclusion cost of this default is
    near zero, while the alternative (assume visible) is exactly the
    look-ahead bias this check exists to remove. Course grounding:
    course-pdf-18.pdf p.15 -- position limits should be updated only
    "nach der Veroeffentlichung von Geschaeftszahlen" (after figures are
    actually published), i.e. keyed to publication, not period-end.
    """
    filed = item.get("filed")
    if not filed:
        return False
    return filed <= as_of_date


def _ensure_cik_map_loaded() -> bool:
    """
    Load the full ticker->CIK table exactly once per process: from the
    persistent DuckDB cache if present, otherwise from SEC's bulk
    company_tickers.json file (then persisted for next time).

    Previously, a ticker with no CIK (any non-US-filer, ~300+ of them in the
    global universe) caused a fresh ~9MB re-download of this file on every
    single lookup, because "not found in the in-memory dict" was
    indistinguishable from "map never loaded" -- this flag fixes that.

    Returns whether the map is loaded. When it is not, a ticker missing from
    it says nothing about whether that ticker has a CIK.

    An entry with no ticker or no CIK is skipped. It used to be stored as
    ticker "" or CIK "0000000000" (the empty string zero-padded), a
    placeholder identifier that then went to SEC as a real request.
    """
    global _cik_map_loaded
    if _cik_map_loaded:
        return True
    with _cik_lock:
        if _cik_map_loaded:
            return True
        cached = GLOBAL_SEC_FACTS_CACHE.get_all_cik()
        if cached:
            _CIK_CACHE.update(cached)
            _cik_map_loaded = True
            return True

        url = "https://www.sec.gov/files/company_tickers.json"
        try:
            _RATE_LIMITER.wait()
            res = http_breaker.get(url, headers=sec_headers(), timeout=15)
            if res.status_code == 200:
                data = res.json()
                fetched_map = {}
                for entry in data.values():
                    symbol = entry.get("ticker")
                    cik_str = entry.get("cik_str")
                    if not symbol or cik_str in (None, ""):
                        continue
                    fetched_map[str(symbol).upper()] = str(cik_str).zfill(10)
                _CIK_CACHE.update(fetched_map)
                GLOBAL_SEC_FACTS_CACHE.store_cik_map(fetched_map)
                _cik_map_loaded = True
            else:
                logger.warning(f"Failed to load SEC ticker->CIK map: HTTP {res.status_code}")
        except Exception as e:
            logger.warning(f"Failed to load SEC ticker->CIK map: {e}")
        return _cik_map_loaded


def get_cik_for_ticker(ticker: str) -> Optional[str]:
    """Look up 10-digit CIK number for a given US ticker symbol.

    A symbol carrying a data-provider suffix ("SAX.DE") is by construction a
    listing on a non-US exchange (src/dal/listings.py: only US venues have no
    suffix), and SEC does not cover it -- even when its root matches a US
    ticker. It is never looked up.
    """
    t_code = ticker.upper().strip()
    if ":" in t_code:                      # a stated listing: SEC covers US venues only
        t_code = sec_symbol_of(t_code)
        if t_code is None:
            return None
    if "." in t_code:
        return None
    # A CIK given for a filer stands for itself (2026-10-15). The ticker map is
    # SEC's current one, so a company whose ticker has gone since -- Aerojet
    # Rocketdyne, acquired in 2023 -- had no way in; its filings are still on
    # EDGAR under its CIK. No ticker is all digits, so nothing is shadowed.
    if t_code.isdigit():
        return t_code.zfill(10)
    _ensure_cik_map_loaded()
    return _CIK_CACHE.get(t_code)


class SECEDGARFetcher:
    """Fetcher for public SEC EDGAR XBRL company facts with strict 10 req/s rate-limiting."""

    def fetch_company_facts(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch all historical XBRL facts for a given ticker, backed by the
        persistent DuckDB cache (GLOBAL_SEC_FACTS_CACHE). A prior negative
        result (no CIK / SEC 404) is cached too, so repeat runs don't retry
        known-dead lookups against SEC every time -- only a prior ERROR
        (network hiccup, non-200/404 status) is retried.
        """
        t_clean = ticker.upper().strip()
        if ":" in t_clean:                 # a stated listing -> its SEC symbol, or not covered
            t_clean = sec_symbol_of(t_clean)
            if t_clean is None:
                return None
        cached_status = GLOBAL_SEC_FACTS_CACHE.get_status(t_clean)
        if cached_status == STATUS_OK:
            return GLOBAL_SEC_FACTS_CACHE.get_facts(t_clean)
        if cached_status in (STATUS_NO_CIK, STATUS_NOT_FOUND):
            return None

        cik = get_cik_for_ticker(ticker)
        if not cik:
            # Only a loaded map can say a ticker has no CIK. If the map itself
            # failed to load, recording NO_CIK would persist a network failure
            # as a permanent fact about the company (NO_CIK is never retried);
            # ERROR is retried on the next call.
            status = STATUS_NO_CIK if _cik_map_loaded else STATUS_ERROR
            GLOBAL_SEC_FACTS_CACHE.store_facts(t_clean, None, status, None)
            return None

        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        try:
            _RATE_LIMITER.wait()
            res = http_breaker.get(url, headers=sec_headers(), timeout=15)
            if res.status_code == 200:
                data = res.json()
                GLOBAL_SEC_FACTS_CACHE.store_facts(t_clean, cik, STATUS_OK, data)
                return data
            elif res.status_code == 404:
                GLOBAL_SEC_FACTS_CACHE.store_facts(t_clean, cik, STATUS_NOT_FOUND, None)
            else:
                GLOBAL_SEC_FACTS_CACHE.store_facts(t_clean, cik, STATUS_ERROR, None)
        except Exception as e:
            logger.warning(f"SEC EDGAR fetch error for {ticker}: {e}")
            GLOBAL_SEC_FACTS_CACHE.store_facts(t_clean, cik, STATUS_ERROR, None)
        return None

    # extract_point_in_time_metrics() was removed 2026-09-26. It had no caller
    # anywhere in the repo, and after its worst aliases were taken out it still
    # defaulted the analysis year to a hardcoded 2021, filled "total_debt" with
    # noncurrent long-term debt only, let ProfitLoss (which includes minority
    # interests) stand in for NetIncomeLoss, took a quarterly figure as readily
    # as an annual one for revenue/income/cash flow, and filtered on the filing's
    # fiscal year rather than its filing date. Use find_annual_fact() or
    # extract_xbrl_concept(as_of_date=...) instead.

    def extract_xbrl_concept(
        self,
        ticker: str,
        concept_name: str,
        as_of_year: Optional[int] = None,
        as_of_date: Optional[str] = None,
        forms: Optional[List[str]] = None,
        annual_only: bool = False,
        required_end_date: Optional[str] = None,
        max_fact_age_years: Optional[int] = None,
        with_fact: bool = False,
    ) -> Optional[tuple]:
        """
        Extract value for any specific US-GAAP or IFRS XBRL tag from official
        SEC EDGAR facts.

        Returns (value, provenance). With `with_fact=True` it returns
        (value, provenance, {"start", "end", "unit"}) -- the fact's own period
        and unit, which the currency conversion needs (src/dal/fx.py): a CAD
        filer's facts are in CAD, and a balance-sheet amount converts at its
        own period-end date.

        `annual_only=True` restricts duration-based (flow) concepts —
        revenue/operating income/net income/operating cash flow/capex/
        interest expense — to genuine full-fiscal-year figures, checked via
        BOTH `fp == "FY"` and an actual ~350-380 day start/end span. This
        matters because SEC XBRL data is messier than `form` alone
        (10-K vs 10-Q) suggests: a 10-Q filing can carry a 6-month
        year-to-date cumulative figure under the same concept, and some
        `form="10-K"` entries even carry quarterly-length sub-schedule data.
        Mixing a quarterly numerator with an annual denominator (or vice
        versa) when computing a ratio silently produces nonsense (e.g. an
        operating margin over 100%) — `fp`/duration is the only reliable
        signal for "this is genuinely the full fiscal year," not `form`.
        Point-in-time (stock) concepts like total assets/debt/cash are
        instantaneous snapshots with no such risk and should leave this False.

        `forms`, when given, additionally restricts to specific filing types.

        `as_of_date` (real filing-date visibility, e.g. "2016-03-15") takes
        precedence over `as_of_year` (fiscal-year-covered) when both are
        given — real look-ahead bias found via a course-methodology cross-
        check: filtering only on the fiscal year a fact COVERS (the old
        `as_of_year` behavior) let a March decision see full-year figures
        for that same year, filed up to ~2 months LATER. `as_of_year` alone
        is kept for callers with no real date (e.g. live/latest-only
        lookups) — it is a strictly weaker, coarser filter than `as_of_date`.

        `max_fact_age_years`, when set, additionally rejects (skips, not
        returns) a real, genuinely-visible fact whose period `end` date is
        more than that many years before the effective as-of point --
        without this, "most recent visible fact" can still mean "the only
        fact this filer ever tagged under this concept, from over a decade
        ago" for a filer that quietly stopped reporting it (Fix-Design Phase
        6, open_shares_outstanding_xbrl_scale_gap.md adversarial-review
        finding: BRK.A's real `dei:EntityCommonStockSharesOutstanding` last
        updated 2011-05-06 -- a real, correctly-filed, but 13+-year-stale
        fact was otherwise silently accepted and stamped SEC_EDGAR_XBRL
        provenance as if it were current). Left `None` (no staleness check)
        by default so this stays a strictly opt-in, non-breaking addition
        for every existing caller.
        """
        facts = self.fetch_company_facts(ticker)
        if not facts or "facts" not in facts:
            return None

        taxonomies = facts["facts"]
        facts_dict = {}
        if "us-gaap" in taxonomies:
            facts_dict.update(taxonomies["us-gaap"])
        if "ifrs-full" in taxonomies:
            facts_dict.update(taxonomies["ifrs-full"])
        if "dei" in taxonomies:
            # DEI (cover-page) taxonomy -- e.g. EntityCommonStockSharesOutstanding.
            # Some filers (KO confirmed) never tag a us-gaap
            # CommonStockSharesOutstanding series at all and only report shares
            # outstanding via this cover-page concept. Mirrors the identical
            # merge already done in extract_xbrl_concept_series below -- this
            # single-snapshot sibling was missing it (Fix-Design Phase 6,
            # open_shares_outstanding_xbrl_scale_gap.md), making the concept
            # map's 'EntityCommonStockSharesOutstanding' alias dead code here.
            facts_dict.update(taxonomies["dei"])

        # Try exact concept or case-insensitive search
        target_key = None
        if concept_name in facts_dict:
            target_key = concept_name
        else:
            c_lower = concept_name.lower().replace("_", "").replace("-", "")
            for k in facts_dict.keys():
                if k.lower().replace("_", "").replace("-", "") == c_lower:
                    target_key = k
                    break

        # The staleness check used to switch itself off (reference year None)
        # when as_of_date did not parse or no date was given, so a fact of any
        # age passed as current. A malformed date is now an error, and an
        # undated lookup measures age from today, which is what undated means.
        effective_as_of_year: Optional[int] = None
        if max_fact_age_years is not None:
            if as_of_date is not None:
                try:
                    effective_as_of_year = int(as_of_date[:4])
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"extract_xbrl_concept: as_of_date {as_of_date!r} is not an ISO date") from exc
            elif as_of_year is not None:
                effective_as_of_year = as_of_year
            else:
                from datetime import date as _date
                effective_as_of_year = _date.today().year

        allowed_forms = set(forms) if forms else None
        # A concept can carry an empty "units" block (General Dynamics' restricted-
        # cash tag, 2026-10-17): no fact, not an error.
        if target_key and facts_dict[target_key].get("units"):
            unit_key = max(facts_dict[target_key]["units"].keys(), key=lambda uk: len(facts_dict[target_key]["units"][uk]))
            items = facts_dict[target_key]["units"][unit_key]
            for item in reversed(items):
                fy = item.get("fy")
                val = item.get("val")
                # No default: a fact with no recorded form used to be labelled
                # "10-K", which also let it through a forms=["10-K"] filter.
                form = item.get("form")
                if val is None:
                    continue
                if allowed_forms is not None and form not in allowed_forms:
                    continue
                if as_of_date is not None:
                    if not _is_visible_as_of(item, as_of_date):
                        continue
                elif as_of_year is not None and (fy is None or fy > as_of_year):
                    # A fact with no fiscal year cannot be shown to fall on or
                    # before as_of_year, so it is not visible -- the same rule
                    # _is_visible_as_of applies to a missing `filed`. Letting it
                    # through was a real look-ahead: KO's 8-K recasts filed in
                    # 2025 carry fy=None, and extract_xbrl_concept("KO",
                    # "IncomeTaxesPaid", as_of_year=2019) returned FY2024's value.
                    continue
                if annual_only and not self._is_genuine_annual_fact(item):
                    continue
                if required_end_date is not None and item.get("end") != required_end_date:
                    continue
                if effective_as_of_year is not None:
                    # The age check needs the fact's own period end. The
                    # filing's fiscal year `fy` is a different quantity (a
                    # 10-K's comparative columns carry the filing's fy), so
                    # it no longer stands in; a fact whose age cannot be
                    # established is rejected, as a stale one is.
                    end_str = item.get("end")
                    try:
                        fact_year = int(end_str[:4])
                    except (TypeError, ValueError):
                        continue
                    if max_fact_age_years is not None and (effective_as_of_year - fact_year) > max_fact_age_years:
                        continue
                if with_fact:
                    return (float(val), self._fact_provenance(item, target_key, unit_key),
                            {"start": item.get("start"), "end": item.get("end"), "unit": unit_key})
                return (float(val), self._fact_provenance(item, target_key, unit_key))
        return None

    @staticmethod
    def _fact_provenance(item: Dict[str, Any], concept: str, unit: str) -> str:
        """
        Human-readable source line for one XBRL fact, stating only what the
        fact itself records. It used to print "FYlatest" when the fact had no
        fiscal year and a "$" in front of every value -- including share
        counts, per-share figures, percentages and non-USD filers' amounts.
        """
        form = item.get("form") or "form UNAVAILABLE"
        fy = item.get("fy")
        fy_label = f"FY{fy}" if fy is not None else "fiscal year UNAVAILABLE"
        end = item.get("end") or "UNAVAILABLE"
        filed = item.get("filed") or "UNAVAILABLE"
        return (
            f"SEC EDGAR Form {form} ({fy_label}, period end {end}, filed {filed}): "
            f"{concept} = {float(item['val']):,} {unit}"
        )

    def find_annual_fact(
        self,
        ticker: str,
        concept_names: List[str],
        as_of_year: Optional[int] = None,
        required_end_date: Optional[str] = None,
        as_of_date: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Like `extract_xbrl_concept(..., annual_only=True)` but returns the
        raw matched fact dict (val/end/fy/form) instead of just the value, so
        callers can anchor subsequent concept lookups to this fact's exact
        period `end` date — guaranteeing every line of an income statement
        (revenue, gross profit, operating income, net income, operating cash
        flow) used together in a ratio comes from the identical fiscal year,
        not just "some annual figure, possibly a different fiscal year than
        the other concepts in the ratio."

        Tries every alias in `concept_names`, not just the first one present
        in the filer's facts. A company can switch which XBRL tag it reports
        revenue under between fiscal years (e.g. ATEC filed under `Revenues`
        through FY2017, then switched to
        `RevenueFromContractWithCustomerIncludingAssessedTax` from FY2018
        onward, verified directly against live SEC EDGAR data) — committing
        to the first alias that has *any* genuine annual fact silently
        freezes every `as_of_year` from the tag-switch year onward at that
        alias's last real fiscal year, even though a later alias has real,
        more recent data for the same company. This collects the best (most
        recent, real annual, visible-as-of) candidate from every alias and
        returns whichever candidate's fiscal year is closest to the cutoff —
        real regression test in tests/test_fundamentals_history.py.

        `as_of_date` (real filing-date visibility) takes precedence over
        `as_of_year` (fiscal-year-covered) when both are given — the same
        look-ahead-bias fix as `extract_xbrl_concept`: a fact whose fiscal
        year ended before `as_of_date` can still have been FILED after it
        (typically 1-3 months later for a 10-K), which `as_of_year` alone
        cannot detect. `as_of_year` is kept for callers with no real date.
        """
        facts = self.fetch_company_facts(ticker)
        if not facts or "facts" not in facts:
            return None
        taxonomies = facts["facts"]
        facts_dict: Dict[str, Any] = {}
        if "us-gaap" in taxonomies:
            facts_dict.update(taxonomies["us-gaap"])
        if "ifrs-full" in taxonomies:
            facts_dict.update(taxonomies["ifrs-full"])

        best_fact: Optional[Dict[str, Any]] = None
        best_fy: Optional[int] = None
        for concept_name in concept_names:
            target_key = concept_name if concept_name in facts_dict else None
            if target_key is None:
                c_lower = concept_name.lower().replace("_", "").replace("-", "")
                for k in facts_dict.keys():
                    if k.lower().replace("_", "").replace("-", "") == c_lower:
                        target_key = k
                        break
            if not target_key or not facts_dict[target_key].get("units"):
                continue  # no units at all: no fact
            units = facts_dict[target_key]["units"]
            unit_key = max(units.keys(), key=lambda uk: len(units[uk]))
            for item in reversed(units[unit_key]):
                fy = item.get("fy")
                if item.get("val") is None:
                    continue
                # Candidates are ranked by fiscal year below, so a fact with
                # none cannot be ranked -- nor, under as_of_year, shown to be
                # visible. It is skipped rather than given a -1 rank.
                if fy is None:
                    continue
                if as_of_date is not None:
                    if not _is_visible_as_of(item, as_of_date):
                        continue
                elif as_of_year is not None and fy > as_of_year:
                    continue
                if not self._is_genuine_annual_fact(item):
                    continue
                if required_end_date is not None and item.get("end") != required_end_date:
                    continue
                # First (most recent, since we iterate reversed) genuine
                # annual fact for THIS alias, visible as of the cutoff — now
                # compare it against the best candidate found across all
                # aliases so far, instead of returning immediately.
                if best_fy is None or fy > best_fy:
                    best_fact = {**item, "_concept": target_key, "_unit": unit_key}
                    best_fy = fy
                break
        return best_fact

    @staticmethod
    def _is_genuine_annual_fact(item: Dict[str, Any]) -> bool:
        """True only if an XBRL fact both self-declares as full-year (fp == 'FY') AND its start/end span is genuinely ~350-380 days."""
        if item.get("fp") != "FY":
            return False
        days = SECEDGARFetcher._span_days(item)
        return days is not None and 350 <= days <= 380

    @staticmethod
    def _is_genuine_single_quarter_fact(item: Dict[str, Any]) -> bool:
        """
        True only if an XBRL fact is a genuine single ~3-month quarter, not a
        6-month or 9-month year-to-date cumulative figure filed under the
        same `fp` tag (SEC XBRL duration concepts routinely carry both under
        the same quarterly `fp`/`form` — `fp` alone is not sufficient).
        """
        if item.get("fp") not in ("Q1", "Q2", "Q3", "Q4"):
            return False
        days = SECEDGARFetcher._span_days(item)
        return days is not None and 80 <= days <= 99

    @staticmethod
    def _is_genuine_full_year_fact(item: Dict[str, Any]) -> bool:
        """
        True only if an XBRL fact spans a genuine ~12-month fiscal year, not
        a single quarter or year-to-date partial period that happens to
        share the same `end` date. Real bug found building a real operating-
        margin history series: a 10-K's XBRL can ALSO carry a "Selected
        Quarterly Financial Data" footnote table where the Q4-only figure is
        tagged with the exact same `end` date as the full fiscal year (Q4
        ends when the year ends) — without a duration check, whichever fact
        happens to be filed last (or iterated last) silently overwrites the
        correct annual value with a quarterly one, verified directly against
        real AAPL XBRL data (produced an impossible >100% operating margin).
        """
        days = SECEDGARFetcher._span_days(item)
        return days is not None and 350 <= days <= 379

    @staticmethod
    def _span_days(item: Dict[str, Any]) -> Optional[int]:
        """Days between a fact's `start` and `end`, or None when either is missing or unparseable (was a -1 sentinel)."""
        start, end = item.get("start"), item.get("end")
        if not start or not end:
            return None
        try:
            from datetime import date as _date
            return (_date.fromisoformat(end) - _date.fromisoformat(start)).days
        except (TypeError, ValueError):
            return None

    def extract_xbrl_concept_series(
        self,
        ticker: str,
        concept_name: str,
        as_of_date: Optional[str] = None,
        forms: Optional[List[str]] = None,
        single_quarter_only: bool = False,
        full_year_only: bool = False,
        unit: Optional[str] = None,
    ) -> Dict[str, float]:
        """
        Extract the FULL historical time series (period end-date -> value) for a
        single XBRL concept, not just the single nearest snapshot that
        `extract_xbrl_concept` returns.

        This is what real point-in-time valuation-multiple history (e.g. a
        genuine trailing-P/E-over-time series) has to be built from: join
        this per-period EPS/dividend series against the real daily price
        series already fetched via GLOBAL_DIRECT_FETCHER.

        Returns {end_date (YYYY-MM-DD): value}, deduplicated to one entry per
        period end-date (keeping the last-filed value, which supersedes any
        earlier restatement), optionally filtered to end_date <= as_of_date
        AND filed <= as_of_date. Only 10-K/10-Q filings are kept by default
        (forms=None) to exclude amendments/other filing types that can carry
        duplicate or restated figures for the same period.

        Both the period's `end` date AND its `filed` date are checked against
        as_of_date -- a quarter's period can close well before the company
        actually files the number (measured directly against real filings:
        ~30-40 days is typical). Filtering on `end` alone lets a backtest see
        a quarter's real revenue/EPS before it was ever publicly filed, which
        for a single quarter is a much bigger fraction of the period than the
        same lag is for annual data. A fact with no recorded `filed` date is
        excluded rather than assumed safe, with or without as_of_date.

        `full_year_only=True` keeps only genuine ~12-month-duration facts --
        needed for real annual-total concepts like revenue/operating income,
        since a 10-K's XBRL can also carry a same-`end`-date quarterly (Q4)
        fact from a "Selected Quarterly Financial Data" footnote table that
        would otherwise silently overwrite the correct annual value.
        """
        series: Dict[str, float] = {}
        filed_by_end: Dict[str, str] = {}
        for end_date, filed, val in self.extract_xbrl_concept_facts(
                ticker, concept_name, forms=forms,
                single_quarter_only=single_quarter_only, full_year_only=full_year_only, unit=unit):
            if as_of_date and end_date > as_of_date:
                continue
            if as_of_date and filed > as_of_date:
                continue
            # Keep the latest-filed value for a given period end-date (handles
            # restatements — a later `filed` date supersedes an earlier one).
            if end_date not in series or filed >= filed_by_end[end_date]:
                series[end_date] = val
                filed_by_end[end_date] = filed
        return series

    def _concept_units(self, ticker: str, concept_name: str) -> Dict[str, Any]:
        """{XBRL unit: [fact, ...]} for one concept (us-gaap, IFRS or DEI), or {}."""
        facts = self.fetch_company_facts(ticker)
        if not facts or "facts" not in facts:
            return {}

        taxonomies = facts["facts"]
        facts_dict: Dict[str, Any] = {}
        if "us-gaap" in taxonomies:
            facts_dict.update(taxonomies["us-gaap"])
        if "ifrs-full" in taxonomies:
            facts_dict.update(taxonomies["ifrs-full"])
        if "dei" in taxonomies:
            # DEI (cover-page) taxonomy -- e.g. EntityCommonStockSharesOutstanding.
            # Some filers (KO confirmed) never tag a us-gaap
            # CommonStockSharesOutstanding series at all and only report
            # shares outstanding via this cover-page concept.
            facts_dict.update(taxonomies["dei"])

        target_key = None
        if concept_name in facts_dict:
            target_key = concept_name
        else:
            c_lower = concept_name.lower().replace("_", "").replace("-", "")
            for k in facts_dict.keys():
                if k.lower().replace("_", "").replace("-", "") == c_lower:
                    target_key = k
                    break

        if not target_key or "units" not in facts_dict[target_key]:
            return {}
        return facts_dict[target_key]["units"]

    def concept_unit_names(self, ticker: str, concept_name: str) -> List[str]:
        """The XBRL units a filer reported a concept in -- "USD/shares", or
        "CAD/shares" for a filer reporting in Canadian dollars -- most facts first."""
        units = self._concept_units(ticker, concept_name)
        return sorted(units, key=lambda uk: -len(units[uk]))

    def extract_xbrl_concept_facts(
        self,
        ticker: str,
        concept_name: str,
        forms: Optional[List[str]] = None,
        single_quarter_only: bool = False,
        full_year_only: bool = False,
        unit: Optional[str] = None,
    ) -> List[Tuple[str, str, float]]:
        """Every filed fact for one XBRL concept as (period end, filed date,
        value), with the same form / duration filters as
        extract_xbrl_concept_series but no date filter and no de-duplication.

        For a series that must be point-in-time at EACH of many dates (a
        trailing P/E per trading day): the caller picks, per date, only the
        facts filed on or before it. A fact with no filing date is excluded.

        `unit` (e.g. "USD/shares", "USD", "shares") restricts the facts to that
        XBRL unit; with no match the result is empty. Without it the unit with
        the most facts is used -- which for an IFRS filer reporting in CAD is
        CAD, so a caller dividing a USD price by it must pass the unit.
        """
        units = self._concept_units(ticker, concept_name)
        if not units:
            return []

        allowed_forms = set(forms) if forms else {"10-K", "10-Q", "10-K/A", "10-Q/A", "20-F", "40-F"}
        if unit is not None:
            if unit not in units:
                return []
            unit_key = unit
        else:
            unit_key = max(units.keys(), key=lambda uk: len(units[uk]))
        items = units[unit_key]

        out: List[Tuple[str, str, float]] = []
        for item in items:
            val = item.get("val")
            end_date = item.get("end")
            form = item.get("form")
            filed = item.get("filed")
            if val is None or not end_date:
                continue
            if form not in allowed_forms:
                continue
            # A fact with no filing date can neither be shown visible as of a
            # date nor ordered against a restatement of the same period, so
            # it is excluded in every mode (it used to be compared as "").
            if not filed:
                continue
            if single_quarter_only and not self._is_genuine_single_quarter_fact(item):
                continue
            if full_year_only and not self._is_genuine_full_year_fact(item):
                continue
            out.append((end_date, filed, float(val)))
        return out



