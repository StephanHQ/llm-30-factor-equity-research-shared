"""
Staged SEC EDGAR XBRL Company-Facts Caching Script.

Downloads each ticker's full SEC EDGAR company-facts payload once and
persists it to the DuckDB cache on the external SSD (sec_edgar_facts.duckdb,
next to market_data.duckdb -- see src/dal/sec_edgar_cache.py), so backtests
read fundamentals from disk instead of re-fetching from SEC on every run.

Respects SEC's strict 10 req/s rate limit via a single shared limiter
(src/dal/sec_edgar.py's _RATE_LIMITER), which serializes real request
timestamps across every worker thread -- so it's safe to Ctrl+C and re-run
at any time: already-cached tickers (including "no CIK" / "not found"
negative results) are skipped, so a re-run only continues the remaining
work instead of restarting. Use --limit to explicitly cap how many NEW
tickers a single invocation attempts, for running the download in
deliberate stages across multiple sessions.
"""

import sys
import os
import time
import argparse
from typing import Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.screening.universes import GLOBAL_4500_MASTER
from src.screening.screener import UNIVERSE_PRESETS, universe_preset
from src.dal.sec_edgar import SECEDGARFetcher, _ensure_cik_map_loaded
from src.dal.sec_edgar_cache import (
    GLOBAL_SEC_FACTS_CACHE,
    SEC_DB_PATH,
    STATUS_OK,
    STATUS_NO_CIK,
    STATUS_NOT_FOUND,
    STATUS_ERROR,
)

_fetcher = SECEDGARFetcher()

# This script writes each ticker's facts exactly once and never reads them
# back in the same process, so the in-process L1 JSON cache (built for the
# pipeline's repeated same-ticker reads) only adds unbounded memory growth
# here -- observed 4GB+ RSS and a 9req/s -> ~1req/s throughput collapse
# after ~500 tickers before this was disabled. The DuckDB L2 cache on the
# SSD is unaffected; this only skips the extra in-memory copy.
GLOBAL_SEC_FACTS_CACHE.mem_cache_enabled = False


def cache_single_ticker(ticker: str) -> Tuple[str, str]:
    """Fetch (or confirm cached) SEC EDGAR facts for one ticker. Returns (ticker, status)."""
    t_clean = ticker.upper().strip()
    _fetcher.fetch_company_facts(t_clean)
    return (t_clean, GLOBAL_SEC_FACTS_CACHE.get_status(t_clean) or STATUS_ERROR)


def main():
    parser = argparse.ArgumentParser(description="Cache SEC EDGAR XBRL company facts for a universe into DuckDB.")
    parser.add_argument("--universe", type=str, default="global_4500", help="Universe name to cache")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent worker threads (rate-limited globally regardless)")
    parser.add_argument("--limit", type=int, default=None, help="Stop after this many NEW tickers attempted this run (for manual staging)")
    parser.add_argument("--retry-errors", action="store_true", help="Also retry tickers previously cached with status ERROR")
    args = parser.parse_args()

    univ_key = args.universe.lower().strip()
    if univ_key == "global_4500":
        tickers = GLOBAL_4500_MASTER
    else:
        # An unknown name used to cache all of GLOBAL_4500_MASTER instead.
        preset = universe_preset(univ_key)
        if preset is None:
            raise SystemExit(f"Unknown universe '{univ_key}'. Known: {sorted(UNIVERSE_PRESETS)}")
        tickers = preset
    tickers = sorted(set(t.upper().strip() for t in tickers))

    print("=" * 80)
    print("📄 SEC EDGAR XBRL COMPANY-FACTS CACHING ENGINE")
    print(f"Target Universe: [{univ_key.upper()}] ({len(tickers)} tickers)")
    print(f"Database File:   {SEC_DB_PATH}")

    # Load (or fetch once, if never cached) the full ticker->CIK map up front
    # so its single request doesn't compete with per-ticker facts requests
    # for the first slot(s) of the rate limiter mid-run.
    print("Loading SEC ticker -> CIK map...")
    _ensure_cik_map_loaded()

    retryable_statuses = {STATUS_ERROR} if args.retry_errors else set()
    pending = []
    already_done = 0
    for t in tickers:
        status = GLOBAL_SEC_FACTS_CACHE.get_status(t)
        if status is None or status in retryable_statuses:
            pending.append(t)
        else:
            already_done += 1

    if args.limit is not None:
        pending = pending[: args.limit]

    print(f"Already cached:  {already_done}")
    print(f"Pending this run: {len(pending)}" + (f" (capped by --limit {args.limit})" if args.limit is not None else ""))
    print(f"Workers: {args.workers} | Rate limit: shared ~9 req/s across all workers")
    print("=" * 80)

    if not pending:
        print("Nothing to do -- universe is fully cached (use --retry-errors to retry prior failures).")
        return

    t0 = time.time()
    counts = {STATUS_OK: 0, STATUS_NO_CIK: 0, STATUS_NOT_FOUND: 0, STATUS_ERROR: 0}
    done_count = 0

    try:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = {executor.submit(cache_single_ticker, t): t for t in pending}
            for f in as_completed(futures):
                done_count += 1
                try:
                    t_sym, status = f.result()
                except Exception:
                    t_sym, status = futures[f], STATUS_ERROR
                counts[status] = counts.get(status, 0) + 1

                if done_count % 50 == 0 or done_count == len(pending):
                    elapsed = time.time() - t0
                    rate = done_count / max(elapsed, 0.1)
                    eta_s = (len(pending) - done_count) / max(rate, 0.01)
                    sz_mb = os.path.getsize(SEC_DB_PATH) / (1024 * 1024) if os.path.exists(SEC_DB_PATH) else 0.0
                    print(
                        f"  [{done_count:>5}/{len(pending)}] OK: {counts[STATUS_OK]:>5} | "
                        f"NO_CIK: {counts[STATUS_NO_CIK]:>4} | NOT_FOUND: {counts[STATUS_NOT_FOUND]:>4} | "
                        f"ERROR: {counts[STATUS_ERROR]:>3} | DB: {sz_mb:.1f} MB | "
                        f"{rate:.2f} tick/s | ETA {eta_s/60.0:.1f} min"
                    )
    except KeyboardInterrupt:
        print("\nInterrupted -- progress so far is already persisted to DuckDB. Re-run this script to continue.")

    elapsed = time.time() - t0
    final_sz_mb = os.path.getsize(SEC_DB_PATH) / (1024 * 1024) if os.path.exists(SEC_DB_PATH) else 0.0
    remaining = len(pending) - done_count

    print("\n" + "=" * 80)
    print(f"✅ STAGE COMPLETE IN {elapsed:.1f}s ({elapsed/60.0:.2f} min)")
    print(f"  - Attempted this run:      {done_count}")
    print(f"  - Newly cached OK:         {counts[STATUS_OK]}")
    print(f"  - No SEC CIK (non-US/OTC): {counts[STATUS_NO_CIK]}")
    print(f"  - Not found on SEC (404):  {counts[STATUS_NOT_FOUND]}")
    print(f"  - Errors (retryable):      {counts[STATUS_ERROR]}")
    if remaining > 0:
        print(f"  - Still pending:           {remaining} (re-run this script to continue)")
    print(f"  - Final DuckDB File Size:  {final_sz_mb:.2f} MB")
    print("=" * 80)


if __name__ == "__main__":
    main()
