"""Workflow for Florian Homm Masterclass Part 2: Micro Company Valuation & Forensic Audit (Factors 11 to 20).
0 to 100 Points Total (Sum of 10 Weighted Scores).
Features:
- Zero static templates: 100% dynamic AI authoring via LLMRouter
- Strictly typed StructuredPremise nodes linking to [DS-1]..[DS-8] and [C1]..[C18]
- A StepConclusion per step: its conclusion in prose
- Integrated with Step 1 ArchetypeProfile and Step 3 MacroClusterContext
- 200% Red Flag weighting on Beneish Manipulators (M > -2.22, course-pdf-30 p.87)
  against homm_6_case_studies_scoring-v3.xlsx (the only non-1.0 weight in any
  of the 6 real case studies is on this factor, for Ströer's insider-selling/
  accounting-manipulation flag). A Value Destroyer (ROIC < WACC) scores low
  (2/10) at the normal weight, same as any other quality factor -- the course
  material has no basis for a separate 200% escalation there.

EVERY step of this cluster is one file in this package, named for its
step number, holding that step's complete business logic and the helpers
only it uses. This module keeps the cluster runner and re-exports all of
them, so `from src.workflows.micro import <anything>` resolves exactly as it
did when this was a single module.
"""

from typing import Any, Dict, Optional
from ...dal.models import FinancialStatementData, TickerMarketData
from ...router import carry_forward
from ...router.llm_router import LLMRouter
from ...schemas.archetype import ArchetypeProfile
from ...schemas.factor import FactorEvaluationObject, MacroClusterContext, MicroClusterContext
from .._step_kit import StepOutageBreaker, attempt_step, measured

# Re-exported so `from src.workflows.micro import <anything>` resolves exactly
# as it did when this cluster was a single module.
from .step_11_peer_valuation import (
    _factor11_metric_matrix_entry,
    evaluate_factor_11_peer_valuation,
)
from .step_12_value_creator import (
    evaluate_factor_12_value_creator,
    roic_wacc_spread,
)
from .step_13_moat_margins import (
    evaluate_factor_13_moat_margins,
)
from .step_14_peg_ratio import (
    evaluate_factor_14_peg_ratio,
    peg_inputs,
)
from .step_15_dcf_npv import (
    evaluate_factor_15_dcf_npv,
)
from .step_16_catalysts import (
    evaluate_factor_16_catalysts,
)
from .step_17_whole_company_durability import (
    _factor17_durability_note,
    _factor17_cashflow_note,
    _factor17_margin_of_safety_note,
    _factor17_compute_altman_z,
    evaluate_factor_17_whole_company_durability,
)
from .step_18_hedging_quality import (
    _factor18_cross_sector_hedge_search,
    _factor18_real_hedge_search,
    evaluate_factor_18_hedging_quality,
)
from .step_19_insider_transparency import (
    evaluate_factor_19_insider_transparency,
)
from .step_20_margin_squeeze import (
    evaluate_factor_20_margin_squeeze,
)


# -------------------------------------------------------------------------------------------------
# MASTER MICRO CLUSTER EVALUATOR (Factors 11 to 20)
# -------------------------------------------------------------------------------------------------
def evaluate_micro_cluster(
    financials: FinancialStatementData,
    market: TickerMarketData,
    macro_context: Optional[MacroClusterContext] = None,
    archetype: Optional[ArchetypeProfile] = None,
    router: Optional[LLMRouter] = None,
    dossier: Optional[Any] = None,
    as_of_date: Optional[str] = None,
    breaker: Optional[StepOutageBreaker] = None,
) -> MicroClusterContext:
    """Execute evaluation for all 10 Micro Factors and aggregate into MicroClusterContext."""
    # Every step runs through attempt_step (user decision 2026-09-27 (b)): a step
    # the model cannot author after one retry is recorded INCOMPLETE instead of
    # ending the company's run. The names are each evaluator's own, for the
    # INCOMPLETE record. Order matters -- a later step may continue an earlier
    # one's model session.
    #
    # Factor 18 alone (of the 10 micro factors) needs a real as_of_date: its
    # real same-sector hedge-candidate search (Fix-Design Phase 3) fetches real
    # point-in-time price history directly at scoring time rather than reading
    # it off an already-point-in-time-filtered financials/market field, so it
    # must receive the real analysis date explicitly instead of implicitly
    # inheriting it the way every other already-rebuilt factor here does.
    steps = (
        ("Factor 11", "Peer Group Valuation",
         lambda: evaluate_factor_11_peer_valuation(market, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 12", "Value Creator vs. Destroyer",
         lambda: evaluate_factor_12_value_creator(financials, market, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 13", "Pricing Power & Moat",
         lambda: evaluate_factor_13_moat_margins(financials, market, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 14", "PEG Opportunities",
         lambda: evaluate_factor_14_peg_ratio(market, financials, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 15", "NPV & Sum-of-the-Parts (DCF)",
         lambda: evaluate_factor_15_dcf_npv(financials, market, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 16", "Catalysts",
         lambda: evaluate_factor_16_catalysts(market, financials, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 17", "Long or Short the Whole Company?",
         lambda: evaluate_factor_17_whole_company_durability(financials, market, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 18", "Downside Protection & Hedging Opportunities",
         lambda: evaluate_factor_18_hedging_quality(market, financials, macro_context, archetype, router=router, dossier=dossier, as_of_date=as_of_date)),
        ("Factor 19", "Insider Action & Transparency",
         lambda: evaluate_factor_19_insider_transparency(financials, market, macro_context, archetype, router=router, dossier=dossier)),
        ("Factor 20", "Margin Squeeze & Expansion Trends",
         lambda: evaluate_factor_20_margin_squeeze(financials, market, macro_context, archetype, router=router, dossier=dossier)),
    )
    step1_archetype = archetype
    run_ticker = getattr(dossier, "ticker", None) or market.ticker
    run_date = getattr(dossier, "analysis_date", None) or as_of_date
    factors: Dict[str, FactorEvaluationObject] = {}
    for sid, name, run in steps:
        factors[sid] = attempt_step(sid, name, "PART_2_MICRO", run, dossier=dossier, as_of_date=as_of_date,
                                    breaker=breaker)
        if sid == "Factor 15":
            # Factor 15's central scenario, where it named one, is the target
            # the later steps verify (HOMM_CARRY_FORWARD; off, the thesis as
            # Step 1 wrote it). The lambdas above read `archetype` when called.
            archetype = carry_forward.thesis_with_valuation(step1_archetype, run_ticker, run_date)
            if archetype is not step1_archetype and dossier is not None:
                dossier.archetype = archetype

    # The ROIC-WACC spread and the PEG are recomputed from the measurements by
    # the same helpers Factors 12 and 14 use -- as the Altman Z and the Beneish
    # M below are -- rather than read off those steps' calculations, which an
    # INCOMPLETE step does not have.
    _, _, f12_spread = roic_wacc_spread(financials)
    # Fix-Design Phase 3 (Factor 17 rebuild): Factor 17's own
    # calculated_metrics[0].calculated_output is now the real three-pillar
    # composite raw score, not the Altman Z-Score (the old bare-Z-Score
    # implementation's calculated_output WAS the Z-Score, which this field
    # inherited its name from) -- recomputed directly here via the same
    # real helper Factor 17 itself uses, so this field keeps meaning what
    # its name says rather than silently being repurposed to a different
    # number.
    f17_z, _ = _factor17_compute_altman_z(financials, market)
    # Read the REAL Beneish M-Score off the financials with its own provenance
    # gate, exactly as f17_z above is recomputed rather than scraped out of a
    # factor's calculated_output. Reading C15 here was the Point 27 units bug:
    # whatever C15 happens to compute is not, and was never, an M-Score. When
    # this filer/date has no real Beneish coverage the value stays None, so
    # verification.py's `m_score is not None` guard correctly declines to run
    # the manipulation test instead of running it against a sentinel.
    f19_m = measured(financials, "beneish_m_score", "beneish_m_score_provenance")
    f14_peg = peg_inputs(market, financials)[3]

    # Fix-Design Phase 2: dcf_intrinsic_value used to be populated from
    # Factor 15's calculated_output, which is an upside PERCENTAGE, not a
    # dollar fair value -- despite the field's own name/docstring ("fair
    # value per share"). archetype.target_price is the real, single-source-
    # of-truth dollar figure now. sotp_intrinsic_value used to never be
    # populated anywhere in this codebase at all; now real whenever the
    # resolver's precedence chain actually picked SOTP for this ticker.
    # The measured valuation, whatever target the later steps verify.
    dcf_value = (step1_archetype.target_price
                 if (step1_archetype and step1_archetype.target_price_source not in (None, "", "UNAVAILABLE")) else None)
    sotp_value = (step1_archetype.target_price
                  if (step1_archetype and (step1_archetype.target_price_source or "").startswith("SOTP")) else None)

    ctx = MicroClusterContext(
        factor_evaluations=factors,
        dcf_intrinsic_value=dcf_value,
        sotp_intrinsic_value=sotp_value,
        roic_wacc_spread=f12_spread,
        altman_z_score=f17_z,
        beneish_m_score=f19_m,
        peg_ratio=f14_peg,
        # None when there is no measured spread: it used to be False, "not a
        # value destroyer" asserted about a company nobody measured, which
        # Points 25 and 27 then read as known quality.
        is_value_destroyer=(f12_spread < 0) if f12_spread is not None else None,
    )
    return ctx


def run_micro_cluster(
    market: TickerMarketData,
    financials: FinancialStatementData,
    macro_context: Optional[MacroClusterContext] = None,
    archetype: Optional[ArchetypeProfile] = None,
    router: Optional[LLMRouter] = None,
    dossier: Optional[Any] = None,
    as_of_date: Optional[str] = None,
    breaker: Optional[StepOutageBreaker] = None,
) -> MicroClusterContext:
    """Pipeline runner for Micro cluster supporting (market, financials) signature."""
    return evaluate_micro_cluster(
        financials=financials,
        market=market,
        macro_context=macro_context,
        archetype=archetype,
        router=router,
        dossier=dossier,
        as_of_date=as_of_date,
        breaker=breaker,
    )
