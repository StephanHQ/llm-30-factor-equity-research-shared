#!/usr/bin/env python3
"""
scripts/run_step.py -- run ONE step of the 30-step method across all six case studies.

WHY THIS EXISTS, NEXT TO step_harness.py
step_harness.py captures a whole run: all 30 steps, six cases, and on the
current model-authored path that is 1-7 hours PER CASE (see
reports/harness/method_all_console.log). Auditing a single step against Homm
does not need the other 29, and paying for them is what has kept the
step-by-step re-audit from being repeated after a fix.

This runs the shared prerequisites -- market/macro/financials, Step 0 sourcing,
the Step 1 archetype classifier, Step 1.5 metric discovery, and the dossier
every step reads -- and then exactly the requested step. Everything the step
produced is written out verbatim: its conclusion and state, each premise's
fact/mechanism/implication, every citation with its locator, the calculation,
the independent check, AND the exact prompt the model was sent. The prompt is included
because the previous Factor 1 finding was a prompt defect (the measured regime
never reached the model), and that is invisible in the output alone.

The step's own evaluator is called directly, so this is the same code path
run_macro_cluster takes -- not a re-implementation.

USAGE
  PYTHONPATH=. .venv/bin/python scripts/run_step.py --step "Factor 1" --variant step1_postfix
  PYTHONPATH=. .venv/bin/python scripts/run_step.py --step "Factor 1" --only LMT,CCJ
"""

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config_env  # noqa: F401  -- load .env regardless of entry point
from src.logging_setup import configure_logging  # noqa: E402
from src.dal.autonomous_discovery import AutonomousDataDiscoveryService
from src.dal.data_fetcher import DataFetcher
from src.dal.dated_identity import identity_of_the_date
from src.dal.listings import parse_listing
from src.dal.dossier import CompanyContextDossier
from typing import cast

from src.router.llm_router import LLMRouter
from src.router.llm_steps import LLMStepCache
from src.workflows import macro as macro_wf
from src.workflows import micro as micro_wf
from src.workflows.step0_sourcing import run_step0_sourcing
from src.workflows.step1_classifier import read_filing_for_step1, run_step1_classifier

ROOT = Path(__file__).resolve().parent.parent
CASES_FILE = ROOT / "tests" / "data" / "homm_case_studies.json"
OUT_DIR = ROOT / "reports" / "harness"

# Only the macro steps are individually callable with the prerequisites this
# script builds; the micro steps additionally need the completed macro context
# and the verification points need both. Listed explicitly so an unsupported
# --step fails immediately with a clear message rather than part-way through a
# case, after paying for the prerequisites.
MACRO_STEP_EVALUATORS = {
    "Factor 1": macro_wf.evaluate_factor_1_sector_wind,
    "Factor 2": macro_wf.evaluate_factor_2_demographics,
    "Factor 3": macro_wf.evaluate_factor_3_money_flows,
    "Factor 4": macro_wf.evaluate_factor_4_correlations,
    "Factor 5": macro_wf.evaluate_factor_5_bandranges,
    "Factor 6": macro_wf.evaluate_factor_6_industry_success,
    "Factor 7": macro_wf.evaluate_factor_7_macro_crv,
    "Factor 8": macro_wf.evaluate_factor_8_cost_trends,
    "Factor 9": macro_wf.evaluate_factor_9_government,
    "Factor 10": macro_wf.evaluate_factor_10_ideology_esg,
}

# The micro steps (2026-10-15), each called exactly as
# micro.evaluate_micro_cluster calls it. They take the completed macro context,
# but none of them reads it (no step_1x file touches `macro_context.`), so
# None stands in; the target price and stop they read are the archetype's,
# which run_step1_classifier resolves here as in the pipeline.
MICRO_STEP_EVALUATORS = {
    "Factor 11": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_11_peer_valuation(m, None, a, router=r, dossier=d),
    "Factor 12": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_12_value_creator(f, m, None, a, router=r, dossier=d),
    "Factor 13": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_13_moat_margins(f, m, None, a, router=r, dossier=d),
    "Factor 14": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_14_peg_ratio(m, f, None, a, router=r, dossier=d),
    "Factor 15": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_15_dcf_npv(f, m, None, a, router=r, dossier=d),
    "Factor 16": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_16_catalysts(m, f, None, a, router=r, dossier=d),
    "Factor 17": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_17_whole_company_durability(f, m, None, a, router=r, dossier=d),
    "Factor 18": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_18_hedging_quality(m, f, None, a, router=r, dossier=d, as_of_date=as_of),
    "Factor 19": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_19_insider_transparency(f, m, None, a, router=r, dossier=d),
    "Factor 20": lambda m, f, a, r, d, as_of: micro_wf.evaluate_factor_20_margin_squeeze(f, m, None, a, router=r, dossier=d),
}


class _PromptRecordingCache:
    """Wraps LLMStepCache so the exact prompt sent for each step is recoverable.

    The cache already writes a `.prompt.txt` sidecar, but only on a MISS -- a
    cache hit leaves no record of which of the several entries for a ticker/step
    was served, and there are eight distinct Factor 1 entries for LMT alone.
    Wrapping records it either way, and records which it was.
    """

    def __init__(self, inner):
        self._inner = inner
        self.prompts = {}   # step_id -> payload
        self.served = {}    # step_id -> "hit" | "miss"

    def get(self, ticker, as_of_date, step_id, payload):
        self.prompts[step_id] = payload
        res = self._inner.get(ticker, as_of_date, step_id, payload)
        self.served[step_id] = "hit" if res is not None else "miss"
        return res

    def put(self, ticker, as_of_date, step_id, payload, value):
        self.prompts[step_id] = payload
        return self._inner.put(ticker, as_of_date, step_id, payload, value)

    def __getattr__(self, name):
        return getattr(self._inner, name)


def _premise_record(p):
    return {
        "premise_id": getattr(p, "premise_id", ""),
        "category": getattr(p, "premise_category", ""),
        "empirical_fact": getattr(p, "empirical_fact", ""),
        "economic_mechanism": getattr(p, "economic_mechanism", ""),
        "decision_implication": getattr(p, "decision_implication", ""),
        "source_quote": getattr(p, "source_quote", "") or "",
    }


def _citation_record(g):
    return {
        "source_document": getattr(g, "source_document_id", "") or getattr(g, "source_name", ""),
        "page_or_coordinate": getattr(g, "page_or_coordinate", ""),
        "source_url": getattr(g, "source_url", "") or "",
        "exact_verbatim_quote": getattr(g, "exact_verbatim_quote", ""),
    }


def _calc_record(c):
    return {
        "calculation_id": getattr(c, "calculation_id", ""),
        "type": getattr(c, "calculation_type", ""),
        "formula": getattr(c, "applied_formula_text", ""),
        "output": getattr(c, "calculated_output", None),
        "inputs": [
            {"value": getattr(i, "raw_numerical_value", None),
             "unit": getattr(i, "unit", ""),
             "text": getattr(i, "raw_text_representation", "")}
            for i in (getattr(c, "inputs", None) or [])
        ],
    }


def run_case(step_id, key, meta, evaluator, anonymize=False):
    """Build the shared prerequisites for one case, then run the one step."""
    ticker, as_of = meta["listing"], meta["as_of_date"]   # stated SYMBOL:MIC
    fetcher = DataFetcher()
    router = LLMRouter()
    recording = _PromptRecordingCache(router.step_cache)
    router.step_cache = cast(LLMStepCache, recording)  # duck-typed wrapper (see _PromptRecordingCache)

    if not router.is_llm_available():
        raise RuntimeError("no qualitative layer: the `claude` CLI is not available")

    t0 = time.time()
    market = fetcher.fetch_market_data(ticker, as_of_date=as_of)
    # The company as it was on the date, as the pipeline reads it (2026-11-25):
    # without this a step run named it as the provider names it today.
    market = identity_of_the_date(market, parse_listing(ticker), as_of)
    market = fetcher.with_discovered_peers(market, ticker, as_of)   # as the pipeline does
    market = fetcher.with_comparison_fund(market, ticker, as_of)    # likewise (HOMM_ETF_BY_HOLDINGS)
    market = fetcher.with_policy_exposure(market, ticker, as_of)    # likewise
    market = fetcher.with_fund_flows(market, ticker, as_of)         # likewise
    market = fetcher.with_insider_register(market, ticker, as_of)   # likewise (HOMM_INSIDER_REGISTERS)
    # The harness must fetch macro exactly as the pipeline does, country and
    # all. Without this it reads US series for a German issuer while the real
    # run reads German ones -- a harness that disagrees with the thing it is
    # meant to measure, which is how the isolated Factor 1 read EXPANSION while
    # the pipeline read RECESSION for the same company and date.
    macro_data = fetcher.fetch_macro_data(
        as_of_date=as_of, country=market.listing_country)
    # The issuer's home country beside the listing's (HOMM_HOME_COUNTRY), as the pipeline reads it.
    macro_data = fetcher.with_home_country(macro_data, market, as_of)
    fin = fetcher.fetch_financial_statements(ticker, as_of_date=as_of)
    t_data = time.time() - t0

    sourced = run_step0_sourcing(market, fin, as_of_date=as_of)
    step1_filing = read_filing_for_step1(market, as_of)   # as the pipeline does (HOMM_STEP1_EVIDENCE)
    archetype = run_step1_classifier(
        market, fin, sourced_candidate=sourced, router=router,
        anonymize=anonymize, as_of_date=as_of, filing=step1_filing,
    )
    t_arch = time.time() - t0 - t_data

    discovery = AutonomousDataDiscoveryService(fetcher=fetcher, as_of_date=as_of)
    discovered = router.ideate_and_discover_metrics(
        company_name=market.company_name,
        ticker=market.ticker,
        sector=market.sector,
        industry=market.industry,
        archetype_name=str(archetype.archetype),
        catalysts=archetype.discovered_catalysts,
        kill_factors=archetype.discovered_kill_factors,
        discovery_service=discovery,
        market=market,
        fin=fin,
        macro=macro_data,
        anonymize=anonymize,
        # Keys the metric selection by the analysis date, as the pipeline does;
        # without it the selection was cached as "live" and could differ from
        # the full run's, so this script read another dossier than the run.
        as_of_date=as_of,
    )
    dossier = CompanyContextDossier.build_from_dal(
        market=market, financials=fin, macro=macro_data, archetype=archetype,
        discovered_metrics=discovered, analysis_date=as_of, anonymize=anonymize,
        filing_read=step1_filing.read, sec_filing_sections=step1_filing.sections,
    )
    t_pre = time.time() - t0

    t1 = time.time()
    # Factors 6 and 8 additionally take the financials (see
    # evaluate_macro_cluster's own call block); every other macro step takes the
    # uniform three positionals.
    if step_id in MICRO_STEP_EVALUATORS:
        fev = MICRO_STEP_EVALUATORS[step_id](market, fin, archetype, router, dossier, as_of)
    else:
        extra = {"financials": fin} if step_id in ("Factor 6", "Factor 8") else {}
        fev = evaluator(market, macro_data, archetype, router=router, dossier=dossier, **extra)
    t_step = time.time() - t1

    c = fev.conclusion
    return {
        "ticker": ticker,
        "as_of_date": as_of,
        "step_id": step_id,
        "step_name": fev.factor_name,
        "evaluability": fev.evaluability,
        "evaluability_reason": fev.evaluability_reason,
        "unavailable_inputs": list(fev.unavailable_inputs),
        "summary": (c.summary if c else "") or "",
        # The independent check of the answer (src/router/step_check.py):
        # its status, what it found, and what the step said to each finding.
        "check": c.check.model_dump() if c is not None and c.check is not None else None,
        "premises": [_premise_record(p) for p in (fev.structured_premises or [])],
        "citations": [_citation_record(g) for g in (fev.grounding_evidence or [])],
        "calculations": [_calc_record(c) for c in (fev.calculated_metrics or [])],
        # What the engine measured and fed in, independent of what the model
        # then did with it. This is the half of the audit the output cannot show.
        "prompt_sent": recording.prompts.get(step_id, ""),
        "cache": recording.served.get(step_id, "unknown"),
        # The upstream context every step inherits, recorded so a step's
        # conclusion can be attributed to the step or to its inputs.
        "context": {
            "company_name": market.company_name,
            "sector": market.sector,
            "industry": market.industry,
            "current_price": market.current_price,
            "macro_regime": macro_data.regime,
            "macro_regime_provenance": macro_data.regime_provenance,
            "macro_regime_rationale": macro_data.regime_rationale,
            "archetype": str(archetype.archetype),
            "lifecycle": str(archetype.corporate_lifecycle_phase),
            "is_long_candidate": archetype.is_long_candidate,
            "dominant_catalyst": archetype.dominant_catalyst,
            "discovered_catalysts": list(archetype.discovered_catalysts or []),
            "discovered_kill_factors": list(archetype.discovered_kill_factors or []),
            "thesis_narrative_summary": archetype.thesis_narrative_summary,
        },
        "timing": {"data": round(t_data, 1), "archetype": round(t_arch, 1),
                   "prereq_total": round(t_pre, 1), "step": round(t_step, 1)},
    }


def main():
    configure_logging()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", default="Factor 1")
    # The analysis is the result (user decision 2026-10-15): there is no grade
    # to ask for, and --rated went with the grading.
    ap.add_argument("--variant", default=None, help="output name; defaults to a slug of --step")
    ap.add_argument("--only", default=None, help="comma-separated case keys, e.g. LMT,CCJ")
    # A company outside the case set (Rule 5, check 8: a change is measured
    # beyond the cases before it becomes a default). Replaces the case list.
    ap.add_argument("--company", action="append", default=[], metavar="SYMBOL:MIC@YYYY-MM-DD",
                    help="a listing and its analysis date outside the case set; repeatable")
    a = ap.parse_args()

    step_id = a.step.strip()

    evaluator = MACRO_STEP_EVALUATORS.get(step_id) or MICRO_STEP_EVALUATORS.get(step_id)
    if evaluator is None:
        raise SystemExit(
            f"--step {step_id!r} is not individually runnable here. Supported: "
            f"{', '.join([*MACRO_STEP_EVALUATORS, *MICRO_STEP_EVALUATORS])}. The verification points "
            f"need the completed macro and micro contexts -- use scripts/step_harness.py for those."
        )
    variant = a.variant or step_id.lower().replace(" ", "")

    gt = json.loads(CASES_FILE.read_text())["cases"]
    cases = gt
    if a.company:
        cases = {}
        for spec in a.company:
            listing, _, day = spec.partition("@")
            if not day:
                raise SystemExit(f"--company {spec!r}: expected SYMBOL:MIC@YYYY-MM-DD")
            symbol = listing.split(":")[0].upper()
            cases[symbol] = {"listing": listing.upper(), "as_of_date": day, "ticker": symbol}
    elif a.only:
        keep = {k.strip().upper() for k in a.only.split(",")}
        cases = {k: v for k, v in gt.items() if k in keep}
        if not cases:
            raise SystemExit(f"--only matched no cases. Known: {sorted(gt)}")

    out = {"step": step_id, "variant": variant, "cases": {}}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"{variant}.json"

    for key, meta in cases.items():
        print(f"=== {key} ({meta['ticker']} @ {meta['as_of_date']})  {step_id}", flush=True)
        t0 = time.time()
        try:
            rec = run_case(step_id, key, meta, evaluator)
        except Exception as exc:
            print(f"    ERROR: {type(exc).__name__}: {exc}", flush=True)
            traceback.print_exc()
            out["cases"][key] = {"error": f"{type(exc).__name__}: {exc}",
                                 "elapsed": round(time.time() - t0, 1)}
            out_path.write_text(json.dumps(out, indent=1, default=str) + "\n")
            continue
        rec["elapsed"] = round(time.time() - t0, 1)
        out["cases"][key] = rec
        head = (rec.get("summary") or "").strip().split(". ")[0][:150]
        state = rec.get("evaluability")
        tag = f"[{state}: {rec.get('evaluability_reason') or ''}] " if state not in (None, "EVALUATED") else ""
        lead = f"    {tag}{head or '(no conclusion returned)'}"
        check = (rec.get("check") or {}).get("status", "not checked")
        print(f"{lead} check={check} regime={rec['context']['macro_regime']} "
              f"({rec['context']['macro_regime_provenance']}) cache={rec['cache']} "
              f"prereq={rec['timing']['prereq_total']}s step={rec['timing']['step']}s", flush=True)
        out_path.write_text(json.dumps(out, indent=1, default=str) + "\n")

    print(f"\nRead the reasoning beside Homm's own with:\n"
          f"  PYTHONPATH=. python scripts/compare_step_reasoning.py "
          f"--step \"{step_id}\" --variant {variant}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
