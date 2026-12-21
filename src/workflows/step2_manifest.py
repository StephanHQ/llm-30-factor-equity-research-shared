"""
Step 2: Dynamic Chart Requirement Manifest Generator.
Dynamically defines data series and vector charts to plot based on the company's classified archetype.
"""

from typing import List, Dict
from ..schemas.archetype import CompanyArchetypeProfile, ChartRequirementManifest


def run_step2_manifest(
    archetype_profile: CompanyArchetypeProfile
) -> ChartRequirementManifest:
    """
    Generate dynamic ChartRequirementManifest tailored specifically to company archetype.
    """
    ticker = archetype_profile.ticker
    archetype = archetype_profile.archetype

    # 1. Universal Macro Series (Invariantly required for Factors 1-10)
    universal_macro = [
        "T10Y2Y",      # 10-Year Treasury Constant Maturity Minus 2-Year Treasury
        "FEDFUNDS",    # Effective Federal Funds Rate
        "CPIAUCSL",    # Consumer Price Index for All Urban Consumers
        "M2SL",        # M2 Money Supply
        "GFDEGDQ188S", # Federal Debt: Total Public Debt as Percent of GDP
    ]

    conditional_micro_charts: List[Dict[str, str]] = []
    industry_kpis: List[str] = []

    # Chart 1: Universal Macro & Yield Curve
    conditional_micro_charts.append({
        "chart_id": f"{ticker}_macro_yield_curve",
        "chart_type": "MACRO_YIELD_CURVE",
        "title": f"Macro Interest Rate Structure & Inflation Dynamics ({ticker})",
        "primary_factor_ref": "Factor 2",
    })

    # Chart 2: ROIC vs WACC Spread (Critical for Factor 12)
    conditional_micro_charts.append({
        "chart_id": f"{ticker}_roic_wacc_spread",
        "chart_type": "ROIC_WACC_SPREAD",
        "title": f"Historical Value Creation (ROIC vs. WACC) — {ticker}",
        "primary_factor_ref": "Factor 12",
    })

    # Chart 3: category-specific charts (his categories since 2026-11-25; the
    # government-contractor archetype and its "SIPRI Defense Budget Allocation"
    # KPI went with the archetypes -- src/schemas/archetype.py).
    if archetype == "ASSET_PLAY" or archetype_profile.has_multiple_operating_segments:
        conditional_micro_charts.append({
            "chart_id": f"{ticker}_sotp_breakdown",
            "chart_type": "SOTP_SEGMENT_BREAKDOWN",
            "title": f"SOTP Segment Valuation Breakdown — {ticker}",
            "primary_factor_ref": "Factor 15",
        })
        industry_kpis.append("Segment Margin Contribution")

    if archetype_profile.capital_allocation_regime == "DIVIDEND_BUYBACK" or archetype in ("ZINSSUBSTITUTE", "AVERAGE_GROWERS"):
        conditional_micro_charts.append({
            "chart_id": f"{ticker}_buyback_dividends",
            "chart_type": "DIVIDEND_BUYBACK_RAMP",
            "title": f"Capital Allocation (Buybacks & Dividends) — {ticker}",
            "primary_factor_ref": "Factor 18",
        })

    if archetype in ("TURNAROUND", "ASSET_PLAY", "TYPISCHE_ZYKLIKER"):
        conditional_micro_charts.append({
            "chart_id": f"{ticker}_insider_trades",
            "chart_type": "INSIDER_TRANSACTIONS",
            "title": f"SEC Form 4 Insider Transactions — {ticker}",
            "primary_factor_ref": "Point 23",
        })

    return ChartRequirementManifest(
        manifest_id=f"MANIFEST-{ticker}-2026",
        ticker_ref=ticker,
        archetype_ref=archetype,
        universal_macro_series=universal_macro,
        conditional_micro_charts=conditional_micro_charts,
        industry_specific_kpis=industry_kpis,
    )
