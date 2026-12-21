"""Workflow for Florian Homm Masterclass Part 1: Macro & Industry Cluster (Factors 1 to 10).
0 to 100 Points Total (Sum of 10 Weighted Scores).
Features:
- Zero static sentence templates: 100% dynamic AI authoring via LLMRouter
- Strictly typed StructuredPremise nodes linking to [DS-1]..[DS-8] and [C1]..[C18]
- A StepConclusion per step: its conclusion in prose
- Integrated with Step 1 ArchetypeProfile and MacroClusterContext

EVERY step of this cluster is one file in this package, named for its
step number, holding that step's complete business logic and the helpers
only it uses. This module keeps the cluster runner and re-exports all of
them, so `from src.workflows.macro import <anything>` resolves exactly as it
did when this was a single module.
"""

from typing import Any, Optional
from ...dal.models import FinancialStatementData, MacroEconomicData, TickerMarketData
from ...router.llm_router import LLMRouter
from ...schemas.archetype import ArchetypeProfile
from ...schemas.factor import MacroClusterContext
from .._step_kit import StepOutageBreaker, attempt_step, measured

# Re-exported so `from src.workflows.macro import <anything>` resolves exactly
# as it did when this cluster was a single module.
from ._shared import _REGIME_FAVOURABILITY, _COMMODITY_SECTORS, _f4_macro_favourability
from .step_01_sector_wind import (
    _REGIME_BAND_LABEL,
    _CYCLICAL_SECTORS,
    _DEFENSIVE_SECTORS,
    _classify_sector_cycle_bucket,
    evaluate_factor_1_sector_wind,
)
from .step_02_demographics import (
    _HEALTHCARE_SECTORS,
    _CONSUMER_SECTORS,
    _TECH_SECTORS,
    _DEFENSE_INDUSTRY_KEYWORDS,
    _SECTOR_UNAVAILABLE_SENTINEL,
    _classify_sector_demand_driver,
    _DEMAND_DRIVER_DISPATCH,
    evaluate_factor_2_demographics,
)
from .step_03_money_flows import (
    _f3_liquidity_tier,
    _f3_flow_label,
    evaluate_factor_3_money_flows,
)
from .step_04_correlations import (
    _f4_thesis_relative_tailwind,
    evaluate_factor_4_correlations,
)
from .step_05_bandranges import (
    _F5_INPUT_SPECS,
    _f5_gather_composite_inputs,
    evaluate_factor_5_bandranges,
)
from .step_06_industry_success import (
    _f6_cost_position_ratio,
    _f6_gross_margin_percentile,
    _f6_rd_intensity,
    evaluate_factor_6_industry_success,
)
from .step_07_macro_crv import (
    evaluate_factor_7_macro_crv,
)
from .step_08_cost_trends import (
    _F8_FINANCING_LEVERAGE_CAP,
    _f8_gather_raw_terms,
    _f8_cost_structure_weights,
    _f8_composite_cost_pressure,
    evaluate_factor_8_cost_trends,
)
from .step_09_government import (
    _F9_HIGH_INDUSTRY_KEYWORDS,
    _F9_HIGH_SECTOR_KEYWORDS,
    _F9_MEDIUM_INDUSTRY_KEYWORDS,
    _F9_MEDIUM_SECTOR_KEYWORDS,
    _f9_classify_regulation_intensity,
    evaluate_factor_9_government,
)
from .step_10_ideology_esg import (
    evaluate_factor_10_ideology_esg,
)


# -------------------------------------------------------------------------------------------------
# MASTER MACRO CLUSTER EVALUATOR (Factors 1 to 10)
# -------------------------------------------------------------------------------------------------
def evaluate_macro_cluster(
    market: TickerMarketData,
    macro: MacroEconomicData,
    archetype: Optional[ArchetypeProfile] = None,
    router: Optional[LLMRouter] = None,
    dossier: Optional[Any] = None,
    financials: Optional[FinancialStatementData] = None,
    breaker: Optional[StepOutageBreaker] = None,
) -> MacroClusterContext:
    """
    Execute evaluation for all 10 Macro Factors and aggregate into MacroClusterContext.

    `financials` is optional and defaults to None for backward compatibility
    with any existing caller that doesn't have it available yet. As of the
    Factor 8 rebuild, two macro factors consume it: Factor 6's real
    gross-margin-percentile / R&D-intensity non-resource-sector branch, and
    Factor 8's real company-leverage financing term + real cost-structure
    exposure weighting (both Fix-Design Phase 3 rebuilds); every other macro
    factor is unaffected. When None, the company-specific inputs of both are
    UNAVAILABLE (Factor 8's weighted composite included) rather than
    substituted -- see evaluate_factor_6_industry_success's and
    evaluate_factor_8_cost_trends's own docstrings.
    """
    # Every step runs through attempt_step (user decision 2026-09-27 (b)): a step
    # the model cannot author after one retry is recorded INCOMPLETE instead of
    # ending the company's run. The names are each evaluator's own, for the
    # INCOMPLETE record, which has no evaluator result to take one from. Order
    # matters -- a later step may continue an earlier one's model session.
    steps = (
        ("Factor 1", "Sector Wind / Market Environment",
         lambda: evaluate_factor_1_sector_wind(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 2", "Demographics of the Market",
         lambda: evaluate_factor_2_demographics(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 3", "Money Flows & Valuation Multiples",
         lambda: evaluate_factor_3_money_flows(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 4", "Key Correlations (Macro Drivers)",
         lambda: evaluate_factor_4_correlations(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 5", "Key Bandranges & Mean Reversion",
         lambda: evaluate_factor_5_bandranges(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 6", "Key Industry Success Factors",
         lambda: evaluate_factor_6_industry_success(market, macro, archetype, financials=financials, router=router, dossier=dossier)),
        ("Factor 7", "Macro Risk-Reward (CRV-Macro)",
         lambda: evaluate_factor_7_macro_crv(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 8", "Global Cost Trends (Input Squeeze)",
         lambda: evaluate_factor_8_cost_trends(market, macro, archetype, financials=financials, router=router, dossier=dossier)),
        ("Factor 9", "Government Involvement",
         lambda: evaluate_factor_9_government(market, macro, archetype, router=router, dossier=dossier)),
        ("Factor 10", "Ideology & Leadership",
         lambda: evaluate_factor_10_ideology_esg(market, macro, archetype, router=router, dossier=dossier)),
    )
    factors = {sid: attempt_step(sid, name, "PART_1_MACRO", run, dossier=dossier, breaker=breaker)
               for sid, name, run in steps}

    # Each label and figure below is derived only from a measured input
    # (2026-09-26). The labels used to be read off the MacroEconomicData
    # defaults (5.25% fed funds -> "rate_hikes", 3.0% CPI -> "moderate") when
    # the fetch failed, and the recession probability was the 0.15 default
    # whenever the FRED series had nothing -- which Points 22, 24 and 30 then
    # printed as a "real recession risk" of 15%.
    fed_funds = measured(macro, "fed_funds_rate", "fed_funds_rate_provenance")
    cpi = measured(macro, "cpi_inflation_rate", "cpi_inflation_rate_provenance")
    recession = measured(macro, "recession_probability", "recession_probability_provenance")
    rate_env = ("UNAVAILABLE" if fed_funds is None else
                "rate_hikes" if fed_funds > 3.0 else ("rate_cuts" if fed_funds < 1.0 else "neutral"))
    infl_trend = ("UNAVAILABLE" if cpi is None else
                  "high_inflation" if cpi > 5.0 else ("disinflation" if cpi < 2.0 else "moderate"))

    # The measured recession probability (None when not measured); every
    # reader (Points 22, 24, 30) treats None as UNAVAILABLE.
    return MacroClusterContext(
        factor_evaluations=factors,
        rates_environment=rate_env,
        inflation_trend=infl_trend,
        recession_risk_score=recession,
    )


# Pipeline compatibility alias
run_macro_cluster = evaluate_macro_cluster
