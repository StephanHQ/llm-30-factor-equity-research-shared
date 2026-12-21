"""
Batch Universe Caching & Pre-population Script with DuckDB ZSTD Columnar Compression.
Pre-downloads 10-year OHLC historical daily prices for all stocks in a universe
and stores them into the DuckDB cache on the external SSD (see src/dal/sqlite_cache.py
for the mount path) with polite rate-limiting.
"""

import sys
import os
import time
import argparse
from typing import Tuple, List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.screening.universes import (
    GLOBAL_4500_MASTER,
    SP500_TICKERS,
    REAL_US_SMALL_MID_TICKERS,
    EUROPE_BROAD_TICKERS,
    TSX_CANADA_TICKERS,
    ASX_AUSTRALIA_TICKERS,
    HOMM_SPECIALIZED_TICKERS,
)
from src.screening.screener import UNIVERSE_PRESETS, universe_preset
from src.dal.sqlite_cache import GLOBAL_DUCKDB_CACHE, GLOBAL_DIRECT_FETCHER, DB_PATH


def cache_single_ticker(ticker: str) -> Tuple[str, bool, int]:
    """Cache 10-year history for a single ticker."""
    t_clean = ticker.upper().strip()
    if GLOBAL_DUCKDB_CACHE.has_ticker_history(t_clean):
        return (t_clean, True, 0)
    
    # Polite throttle
    time.sleep(0.04)
    df = GLOBAL_DIRECT_FETCHER.fetch_10year_history(t_clean)
    if df is not None and not df.empty:
        return (t_clean, True, len(df))
    return (t_clean, False, 0)


def main():
    parser = argparse.ArgumentParser(description="Cache entire universe into DuckDB.")
    parser.add_argument("--universe", type=str, default="global_4500", help="Universe name to cache")
    parser.add_argument("--workers", type=int, default=6, help="Concurrent worker threads (polite: 4-6)")
    args = parser.parse_args()

    univ_key = args.universe.lower().strip()
    # An unknown name used to cache all of GLOBAL_4500_MASTER instead.
    tickers = universe_preset(univ_key)
    if tickers is None:
        raise SystemExit(f"Unknown universe '{univ_key}'. Known: {sorted(UNIVERSE_PRESETS)}")

    print("=" * 80)
    print(f"📦 DUCKDB UNIVERSE CACHING ENGINE")
    print(f"Target Universe: [{univ_key.upper()}] ({len(tickers)} Tickers) | Workers: {args.workers}")
    print(f"Database File:   {DB_PATH}")
    print("=" * 80)

    t0 = time.time()
    success_count = 0
    skipped_cached = 0
    failed_count = 0
    total_bars = 0

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(cache_single_ticker, t): t for t in tickers}
        done_count = 0
        for f in as_completed(futures):
            done_count += 1
            t_sym, success, n_bars = f.result()
            if success:
                if n_bars == 0:
                    skipped_cached += 1
                else:
                    success_count += 1
                    total_bars += n_bars
                    if success_count % 50 == 0 or done_count == len(tickers):
                        sz_mb = os.path.getsize(DB_PATH) / (1024 * 1024) if os.path.exists(DB_PATH) else 0.0
                        elapsed = time.time() - t0
                        rate = done_count / max(elapsed, 0.1)
                        print(f"  [{done_count:>4}/{len(tickers)}] Cached: {success_count:>4} | Skipped: {skipped_cached:>4} | Failed: {failed_count:>3} | DuckDB Size: {sz_mb:.2f} MB ({rate:.1f} tick/s)")
            else:
                failed_count += 1

    elapsed = time.time() - t0
    final_sz_mb = os.path.getsize(DB_PATH) / (1024 * 1024) if os.path.exists(DB_PATH) else 0.0

    print("\n" + "=" * 80)
    print(f"✅ UNIVERSE CACHING COMPLETED IN {elapsed:.2f} SECONDS ({elapsed/60.0:.2f} MINUTES)")
    print(f"  - Total Tickers Processed:  {len(tickers)}")
    print(f"  - Newly Cached Tickers:     {success_count}")
    print(f"  - Already in Cache:         {skipped_cached}")
    print(f"  - Failed / Delisted / OTC:  {failed_count}")
    print(f"  - Total Historical Bars:    {total_bars:,}")
    print(f"  - Final DuckDB File Size:   {final_sz_mb:.2f} MB (ZSTD Compressed!)")
    print("=" * 80)


if __name__ == "__main__":
    main()
