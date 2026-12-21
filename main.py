"""
CLI Entry Point for Florian Homm's 30-Factor Model Agentic Workflow System.
Supports:
1. Single Stock Point-in-Time 30-Factor Analysis & Report Bundle Generation
2. Wide Universe Candidate Screening & Multi-Category Sourcing (8 Longs / 4 Shorts)
(The historical backtest and the grading were removed on 2026-10-15: the engine
is the analysis alone.)
"""

import sys
import json
import argparse
from datetime import date
from typing import List, Optional

import src.config_env  # noqa: F401  (loads .env from the repo root for its side effect)
from src.logging_setup import configure_logging
from src.pipeline import Homm30FactorPipeline
from src.schemas.factor import outcome_label
from src.screening.screener import UniversalStockScreener, UNIVERSE_PRESETS
from src.dal.fx import money
from src.dal.listings import ListingError, parse_listing


def _na(val, spec: str = "") -> str:
    """A value for the terminal, or UNAVAILABLE when it was not measured /
    resolved -- never "None" and never a stand-in."""
    if val is None or val == "":
        return "UNAVAILABLE"
    return f"{val:{spec}}" if spec else str(val)


def handle_screening_mode(args):
    """Execute Candidate Screening & Sourcing across a universe."""
    screener = UniversalStockScreener()
    custom_tickers = _parse_listing_args(args.tickers)
    
    date_label = args.date or f"today ({date.today().isoformat()})"
    univ_label = args.universe or ("Custom Tickers" if custom_tickers else "cases")
    print(f"🔍 Screening Universe [{univ_label.upper()}] as of {date_label}...\n")
    
    res = screener.screen_universe(
        universe=args.universe or "cases",
        custom_tickers=custom_tickers,
        as_of_date=args.date,
        top_n=args.top or 10,
    )
    
    if args.json:
        print(json.dumps(res.model_dump(), indent=2))
        return

    print("=" * 96)
    print(f"  FLORIAN HOMM CANDIDATE SCREENING REPORT: UNIVERSE [{res.universe_name.upper()}]")
    print(f"  As of Date: {res.as_of_date} | Total Screened: {res.total_screened} Companies")
    print("=" * 96)

    print("\n🟢 TOP SOURCED LONG CANDIDATES (Across 8 Long Categories)")
    print("-" * 96)
    print(f"  {'Listing':<11} {'Company Name':<26} {'Primary Category':<24} {'Criteria':<9} {'F-Score':<8} {'Magic ROC':<10}")
    print("-" * 96)
    for c in res.top_long_candidates:
        cand = c.candidate
        cat = c.category_profile
        roc = _na(cand.greenblatt_roc * 100 if cand.greenblatt_roc is not None else None, ".1f")
        print(
            f"  {cand.ticker:<11} {_na(cand.company_name)[:24]:<26} {cat.primary_category:<24} "
            f"{_criteria_met(cat):<9} {_na(cand.piotroski_f_score):>5}/9 {roc:>7}%"
        )
        print(f"   ↳ 🎯 {cat.sourcing_rationale}")

    print("\n🔴 TOP SOURCED SHORT CANDIDATES (Across 4 Short Categories)")
    print("-" * 96)
    print(f"  {'Listing':<11} {'Company Name':<26} {'Primary Category':<24} {'Criteria':<9} {'Altman Z':<10} {'Beneish M':<10}")
    print("-" * 96)
    for c in res.top_short_candidates:
        cand = c.candidate
        cat = c.category_profile
        print(
            f"  {cand.ticker:<11} {_na(cand.company_name)[:24]:<26} {cat.primary_category:<24} "
            f"{_criteria_met(cat):<9} {_na(cand.altman_z_score, '.2f'):>8} {_na(cand.beneish_m_score, '.2f'):>8}"
        )
        print(f"   ↳ ⚠️ {cat.sourcing_rationale}")

    print("\n" + "=" * 96)
    print("  CATEGORY DISTRIBUTION SUMMARY")
    print("-" * 96)
    for cat_id, count in sorted(res.category_distribution.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {cat_id:<32}: {count} candidates")
    print("=" * 96 + "\n")


def _criteria_met(profile) -> str:
    """How many of the primary category's criteria were met, e.g. "4 of 6".
    The screener's 0-100 match value ranks candidates internally and is never
    shown as a rating (user decision 2026-09-27)."""
    matches = [m for m in (list(profile.long_matches) + list(profile.short_matches))
               if m.category_id == profile.primary_category]
    if not matches:
        return "n/a"
    m = matches[0]
    met, total = len(m.matching_criteria), len(m.matching_criteria) + len(m.failing_criteria)
    return f"{met} of {total}" if total else "n/a"


def _parse_listing_args(raw):
    """Comma-separated SYMBOL:MIC listings -> canonical ids; exits on a bad one."""
    if not raw:
        return None
    try:
        return [parse_listing(t).id for t in raw.split(",") if t.strip()]
    except ListingError as exc:
        raise SystemExit(str(exc))


def handle_single_ticker_analysis(args):
    """Analyse one listing: Factors 1-20, and Points 21-30 with --points."""
    try:
        ticker = parse_listing(args.ticker).id     # stated SYMBOL:MIC; never guessed
    except ListingError as exc:
        raise SystemExit(str(exc))
    as_of_date = args.date
    anonymize = not args.unmask

    date_str = f" (Point-in-Time: {as_of_date})" if as_of_date else f" (as of today, {date.today().isoformat()})"
    anon_str = " 🔒 [BLIND ANONYMIZED MODE]" if anonymize else " 🔓 [UNMASKED MODE]"
    steps_str = " [Factors 1-20 and Points 21-30]" if args.points else " [Factors 1-20; Points 21-30 with --points]"
    print(f"🚀 Running Florian Homm 30-Factor Model Analysis for: {ticker}{date_str}{anon_str}{steps_str}...\n")

    pipeline = Homm30FactorPipeline()
    report = pipeline.analyze_ticker(ticker, as_of_date=as_of_date, anonymize=anonymize,
                                     include_points=args.points)

    if args.json:
        print(json.dumps(report.model_dump(), indent=2))
        return

    print("=" * 85)
    print(f"  FLORIAN HOMM MASTERCLASS 30-FACTOR SCORING REPORT: {_na(report.company_name)} ({report.ticker})")
    print(f"  Sector: {_na(report.sector)} | Date: {report.analysis_date}")
    print("=" * 85)
    
    if report.archetype_profile:
        print(f"  Investment Archetype:   {report.archetype_profile.archetype}")
        ap = report.archetype_profile
        print(f"  Lifecycle Phase:        {_na(ap.corporate_lifecycle_phase)}")
        print(f"  Capital Allocation:     {_na(ap.capital_allocation_regime)}")
        print(f"  Dominant Catalyst:      {_na(ap.dominant_catalyst)}")
        print(f"  Primary Kill-Factor:    {_na(ap.primary_kill_factor)}")
        crv = f"{ap.crv_ratio:.1f}:1" if ap.crv_ratio is not None else "UNAVAILABLE"
        tgt = money(ap.target_price, report.trading_currency, ".2f")
        stp = money(ap.stop_loss_price, report.trading_currency, ".2f")
        print(f"  Risk-Reward (CRV):      {crv} (Target: {tgt}, Stop: {stp})")
        print("-" * 85)

    print(f"  ----------------------------------------------------------------------")
    if report.run_status == "INCOMPLETE":
        print("  RUN INCOMPLETE. The qualitative layer could not author all of it after a")
        print("  retry; the analysis below is what was written:")
        for reason in report.incomplete_reasons:
            print(f"    - {reason}")
    else:
        print("  RUN COMPLETE: every step of the analysis was written.")
    print(f"  AUDIT TRACE INTEGRITY:                {'✅ PASSED' if report.audit_trace_valid else '❌ FAILED'}")
    print("=" * 85)

    print("\nPART 1: 10 MACRO FACTORS")
    print("-" * 85)
    for f in report.macro_factors:
        print(f"  [{f.factor_id:9}] {f.factor_name:40} {outcome_label(f)}")

    print("\nPART 2: 10 MICRO FACTORS")
    print("-" * 85)
    for f in report.micro_factors:
        print(f"  [{f.factor_id:9}] {f.factor_name:40} {outcome_label(f)}")

    print("\nPART 3: 10 FACTOR VERIFICATION (Qualitative Thesis Checks)")
    print("-" * 85)
    if not report.verification_points:
        print(f"  {report.steps_run}.")
    for f in report.verification_points:
        print(f"  [{f.factor_id:9}] {f.factor_name:40} {outcome_label(f)}")

    # What the run could and could not measure (user decision 2026-09-27 (b)).
    cov = report.coverage
    print("\nCOVERAGE -- WHAT THIS RUN COULD AND COULD NOT MEASURE")
    print("-" * 85)
    print(f"  {cov.evaluated} evaluated · {cov.not_computable} not computable (a finding) · "
          f"{cov.not_evaluable} not evaluable (a source gap) · {cov.incomplete} incomplete")
    for g in cov.gaps:
        print(f"  [{g.step_id:9}] {(g.evaluability or 'NOT RECORDED').replace('_', ' ')}"
              + (f": {g.reason}" if g.reason else ""))
        for item in g.unavailable_inputs:
            print(f"      unmeasured: {item}")

    print("\nCRITICAL EVIDENCE & GROUNDED CITATIONS")
    print("-" * 85)
    for cite in report.critical_evidence_summary:
        print(f"  • {cite}")
    print("=" * 85)

    # Export full step-by-step Report Bundle (MD, JSON, API payloads, Source PDFs, Vector Charts, Excel)
    bundle_dir = pipeline.export_analysis_bundle(report)
    print(f"\n📦 FULL ANALYSIS BUNDLE SAVED TO: {bundle_dir}/")
    if report.run_manifest is not None:
        print(f"   ├── 🧾 run_manifest.json                    (What this run ran on: run {report.run_manifest.run_id})")
    print(f"   ├── 📄 full_report.md                       (Step-by-step markdown report)")
    print(f"   ├── 📊 report_data.json                      (Complete structured JSON report)")
    print(f"   ├── 📈 charts/                               (In-House publication-grade vector charts)")
    print(f"   ├── 📑 homm_30_factor_{report.ticker}_scoring.xlsx  (Multi-tab Excel workbook)")
    print(f"   ├── 📕 homm_30_factor_{report.ticker}_report.pdf   (Compiled LaTeX PDF research report)")
    print(f"   ├── 🌐 fetched_api_data/                     (Raw yfinance / macro / financial API payloads)")
    print(f"   └── 📑 source_documents/                    (Source PDF & citation evidence)\n")


def main():
    configure_logging()
    parser = argparse.ArgumentParser(
        description="Florian Homm 30-Factor Model Agentic Stock Analysis"
    )
    
    # Operation Modes
    parser.add_argument(
        "ticker", nargs="?", default=None, help="Listing to analyze as SYMBOL:MIC -- the symbol and the exchange's ISO 10383 MIC (e.g. LMT:XNYS, SAX:XETR, OTLY:XNAS)"
    )
    parser.add_argument(
        "--screen", action="store_true", help="Run Wide Universe Candidate Screening & Multi-Category Sourcing"
    )
    
    # Universe & Tickers options
    parser.add_argument(
        "--universe", "-u", type=str, default="cases", help=f"Pre-configured universe name ({', '.join(UNIVERSE_PRESETS.keys())})"
    )
    parser.add_argument(
        "--tickers", type=str, default=None, help="Comma-separated listings as SYMBOL:MIC (e.g. AAPL:XNAS,LMT:XNYS,SAX:XETR)"
    )
    parser.add_argument(
        "--top", type=int, default=10, help="Number of top Long and Short candidates to return"
    )
    
    # Date
    parser.add_argument(
        "--date", type=str, default=None, help="Historical analysis date (YYYY-MM-DD) for point-in-time evaluation"
    )

    # General options
    parser.add_argument(
        "--json", action="store_true", help="Output results as structured JSON"
    )
    parser.add_argument(
        "--unmask", "--no-anonymize", action="store_true", help="Disable blind anonymization and reveal company name/ticker to LLM"
    )
    parser.add_argument(
        "--anonymize", "-a", action="store_true", default=True, help="Mask company name & ticker in LLM prompts"
    )
    # (--rated / --unrated went with the grading on 2026-10-15: a run is the
    # analysis alone.)
    # Factors 1-20 are the default run; Points 21-30 run on demand (user
    # decision 2026-11-01). --factors-only, the flag that asked for the
    # factors alone until then, still parses and changes nothing.
    steps = parser.add_mutually_exclusive_group()
    steps.add_argument(
        "--points", action="store_true",
        help="Also run Points 21-30, the verification of the thesis the factors built (by default a run "
             "is Factors 1-20 alone, and the report says the points were not run)"
    )
    steps.add_argument("--factors-only", action="store_true", help=argparse.SUPPRESS)

    args = parser.parse_args()

    if args.screen:
        handle_screening_mode(args)
    elif args.ticker:
        handle_single_ticker_analysis(args)
    else:
        # Default to screening cases universe if no arguments provided
        args.screen = True
        handle_screening_mode(args)


if __name__ == "__main__":
    main()
