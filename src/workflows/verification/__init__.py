"""Workflow for Florian Homm Masterclass Part 3: Qualitative Thesis Verification (Points 21 to 30).
Integrates with:
- Step 1: ArchetypeProfile
- Step 3: MacroClusterContext
- Step 4: MicroClusterContext
- Step 5: ForensicAuditObject
Features:
- Zero static sentence templates: 100% dynamic AI authoring via LLMRouter
- Strictly typed StructuredPremise nodes linking to [DS-1]..[DS-8] and [C1]..[C18]
- A StepConclusion per step: its conclusion in prose
- Point 21's CRV reads archetype.target_price/stop_loss_price directly -- as of
  Fix-Design Phase 2, those are the real, single-source-of-truth resolved
  values from src/analytics/target_price.py::resolve_crv (SOTP/DCF/P-E-band/
  peer-multiple precedence), not a fixed-percentage formula. This makes
  Point 21 automatically consistent with the archetype classifier's own CRV
  by construction, since both now read from the same real computation.

EVERY step of this cluster is one file in this package, named for its
step number, holding that step's complete business logic and the helpers
only it uses. This module keeps the cluster runner and re-exports all of
them, so `from src.workflows.verification import <anything>` resolves exactly as it
did when this was a single module.
"""

from typing import Any, Dict, List, Optional
from ...dal.models import FinancialStatementData, TickerMarketData
from ...router.llm_router import LLMRouter
from ...schemas.archetype import ArchetypeProfile
from ...schemas.factor import (
    FactorEvaluationObject,
    ForensicAuditObject,
    MacroClusterContext,
    MicroClusterContext,
)

# Re-exported so `from src.workflows.verification import <anything>` resolves exactly
# as it did when this cluster was a single module.
from .._step_kit import StepOutageBreaker, attempt_step
from ._shared import _real_beta
from .step_21_crv import (
    evaluate_point_21_crv,
)
from .step_22_win_probability import (
    evaluate_point_22_win_probability,
)
from .step_23_greenblatt import (
    evaluate_point_23_greenblatt,
)
from .step_24_time_horizon import (
    evaluate_point_24_time_horizon,
)
from .step_25_paradox_setup import (
    evaluate_point_25_paradox_setup,
)
from .step_26_consensus_skew import (
    evaluate_point_26_consensus_skew,
)
from .step_27_cognitive_bias import (
    evaluate_point_27_cognitive_bias,
)
from .step_28_active_share import (
    evaluate_point_28_active_share,
)
from .step_29_legal_info_edge import (
    evaluate_point_29_legal_info_edge,
)
from .step_30_portfolio_covariance import (
    evaluate_point_30_portfolio_covariance,
)


# -------------------------------------------------------------------------------------------------
# MASTER VERIFICATION WORKFLOW (Points 21 to 30)
# -------------------------------------------------------------------------------------------------
def evaluate_verification_workflow(
    financials: FinancialStatementData,
    market: TickerMarketData,
    macro_context: Optional[MacroClusterContext] = None,
    micro_context: Optional[MicroClusterContext] = None,
    archetype: Optional[ArchetypeProfile] = None,
    forensic_audit: Optional[ForensicAuditObject] = None,
    router: Optional[LLMRouter] = None,
    dossier: Optional[Any] = None,
    as_of_date: Optional[str] = None,
    breaker: Optional[StepOutageBreaker] = None,
) -> Dict[str, FactorEvaluationObject]:
    """Execute all 10 Qualitative Verification Checks with full prior-step DAG context.

    Every check runs through attempt_step (user decision 2026-09-27 (b)): one
    the model cannot author after one retry is recorded INCOMPLETE instead of
    ending the company's run. The names are each evaluator's own, for the
    INCOMPLETE record. Order matters -- a later check may continue an earlier
    one's model session.
    """
    steps = (
        ("Point 21", "Bottom-Up Risk-Reward Ratio (CRV)",
         lambda: evaluate_point_21_crv(market, financials, macro_context, micro_context, archetype, router=router, dossier=dossier)),
        ("Point 22", "Probability of Success",
         lambda: evaluate_point_22_win_probability(market, macro_context, micro_context, archetype, router=router, dossier=dossier)),
        ("Point 23", "Algorithmic Screening & Joel Greenblatt Magic Formula Validation",
         lambda: evaluate_point_23_greenblatt(financials, market, macro_context, micro_context, archetype, router=router, dossier=dossier, as_of_date=as_of_date)),
        ("Point 24", "Investment Horizon, Catalyst Timeframe & Strategy Fit",
         lambda: evaluate_point_24_time_horizon(market, macro_context, micro_context, archetype, router=router, dossier=dossier, financials=financials, as_of_date=as_of_date)),
        ("Point 25", "Paradox Setup (Great Company vs Good Investment)",
         lambda: evaluate_point_25_paradox_setup(market, macro_context, micro_context, archetype, router=router, dossier=dossier)),
        ("Point 26", "Consensus Skew & Priced-in Growth",
         lambda: evaluate_point_26_consensus_skew(financials, market, macro_context, micro_context, archetype, router=router, dossier=dossier, as_of_date=as_of_date)),
        ("Point 27", "Cognitive Bias Audit",
         lambda: evaluate_point_27_cognitive_bias(market, macro_context, micro_context, archetype, router=router, dossier=dossier)),
        ("Point 28", "Alpha Potential at Lower Volatility",
         lambda: evaluate_point_28_active_share(market, macro_context, micro_context, archetype, router=router, dossier=dossier)),
        ("Point 29", "Legal Info Edge & Proprietary Data",
         lambda: evaluate_point_29_legal_info_edge(market, financials, macro_context, micro_context, archetype, router=router, dossier=dossier)),
        ("Point 30", "Portfolio Covariance & Risk Contribution",
         lambda: evaluate_point_30_portfolio_covariance(market, macro_context, micro_context, archetype, router=router, dossier=dossier)),
    )
    return {sid: attempt_step(sid, name, "PART_3_VERIFICATION", run, dossier=dossier, as_of_date=as_of_date,
                              breaker=breaker)
            for sid, name, run in steps}


def run_verification_cluster(
    market: TickerMarketData,
    financials: FinancialStatementData,
    macro_context: Optional[MacroClusterContext] = None,
    micro_context: Optional[MicroClusterContext] = None,
    archetype: Optional[ArchetypeProfile] = None,
    forensic_audit: Optional[ForensicAuditObject] = None,
    router: Optional[LLMRouter] = None,
    dossier: Optional[Any] = None,
    as_of_date: Optional[str] = None,
    breaker: Optional[StepOutageBreaker] = None,
) -> List[FactorEvaluationObject]:
    """Pipeline runner for verification cluster returning list of FactorEvaluationObjects."""
    res_dict = evaluate_verification_workflow(
        financials=financials,
        market=market,
        macro_context=macro_context,
        micro_context=micro_context,
        archetype=archetype,
        forensic_audit=forensic_audit,
        router=router,
        dossier=dossier,
        as_of_date=as_of_date,
        breaker=breaker,
    )
    return list(res_dict.values())
