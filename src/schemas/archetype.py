"""
Step 1's classification and the dynamic chart requirement manifest schemas.
Step 1 classifies a company into his investment categories (course-pdf-32 S3-4:
8 long, 4 short) and his five lifecycle phases (course-pdf-30), and names its
catalysts and kill-factors.
"""

from typing import List, Dict, Literal, Optional
from pydantic import BaseModel, Field


# HIS INVESTMENT CATEGORIES (2026-11-25). Step 1 classifies a company into the
# categories of his chapter on them (course-pdf-32 S3-4; the long overview table,
# p.30), the same eight long and four short the screener uses
# (src/schemas/categories.py). His table has a ninth long column, currencies
# ("Makroökonomische Analyse"): a currency position is not a company, so it is
# not offered. Two short names are his as he writes them, "Pair Trades" and
# "Valuation"; the screener's identifiers add a gloss (PAIR_TRADES_LAGGARD,
# VALUATION_BUBBLE). NEUTRAL_MARKET_PERFORMER is the engine's own class for a
# company none of his categories fits; it carries no direction.
#
# Until 2026-11-25 Step 1 offered twelve "Florian Homm Archetypes", three of
# them in no chapter of his course: GOVERNMENT_B2G_COMPOUNDER (one held-out
# case's business, a government contractor), MULTI_SEGMENT_CONGLOMERATE and
# MARGIN_SQUEEZE_DISRUPTOR. It lacked his interest substitutes and folded his
# turnarounds and asset plays into one. A second list, eleven "Florian Homm
# patterns" (homm_pattern_tag), is in no chapter either, and every step's
# dossier printed the one chosen as "Florian Homm Pattern"; it is gone.
LONG_CATEGORIES = (
    "ZINSSUBSTITUTE",        # S3.1 Zinssubstitute
    "WACHSTUMSWERTE",        # S3.2 Wachstumswerte
    "AVERAGE_GROWERS",       # S3.3 Average Growers
    "OPTIONALITAET",         # S3.4 Optionalität
    "TYPISCHE_ZYKLIKER",     # S3.5 Typische Zykliker
    "TURNAROUND",            # S3.6 Turnaround
    "ASSET_PLAY",            # S3.7 Asset Play
    "ROHSTOFFE_EDELMETALLE", # S3.8 Edelmetalle & Rohstoffe
)
SHORT_CATEGORIES = (
    "WERTZERSTOERER",        # S4.1 Wertzerstörer
    "PAIR_TRADES",           # S4.2 Pair Trades
    "BETTING_ON_ZERO",       # S4.3 Betting on Zero
    "VALUATION",             # S4.4 Valuation
)

ArchetypeType = Literal[
    "ZINSSUBSTITUTE",
    "WACHSTUMSWERTE",
    "AVERAGE_GROWERS",
    "OPTIONALITAET",
    "TYPISCHE_ZYKLIKER",
    "TURNAROUND",
    "ASSET_PLAY",
    "ROHSTOFFE_EDELMETALLE",
    "WERTZERSTOERER",
    "PAIR_TRADES",
    "BETTING_ON_ZERO",
    "VALUATION",
    # The engine's own class: none of his categories fits (no direction).
    "NEUTRAL_MARKET_PERFORMER",
]

LifecyclePhaseType = Literal[
    "PHASE_1_STARTUP",
    "PHASE_2_STARS",
    "PHASE_3_CASH_COW",
    "PHASE_4_AVERAGE",
    "PHASE_5_DECLINE",
]

CapitalAllocationRegimeType = Literal[
    "DIVIDEND_BUYBACK",
    "DILUTIVE_CAPITAL_RAISE",
    "REINVESTMENT_INTERNAL",
    "DEBT_REDUCTION",
]

class CompanyArchetypeProfile(BaseModel):
    """Classification profile generated in Step 1 of the DAG pipeline.

    NO STAND-IN VALUES (2026-09-26). Every figure and label here is either what
    Step 1 measured / classified or None. The schema used to default an
    unclassified profile to NEUTRAL_MARKET_PERFORMER / PHASE_3_CASH_COW /
    DIVIDEND_BUYBACK / QUALITY_MOAT_COMPOUNDER, a long direction, "Unknown" /
    "General" identity text, a price of 0.0 and a CRV of 3.0 (a value that
    clears Homm's own hurdle). The category and its direction are what Step 1
    exists to decide, so they are required; the rest is Optional.
    """
    ticker: str
    company_name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    archetype: ArchetypeType = Field(
        description="His investment category (course-pdf-32 S3-4): one of the 8 long or 4 short, or "
                    "NEUTRAL_MARKET_PERFORMER when none fits",
    )
    corporate_lifecycle_phase: Optional[LifecyclePhaseType] = Field(
        default=None,
        description="One of the 5 Corporate Lifecycle Phases (PDF 30, S. 6-12); None when not classifiable from measured inputs",
    )
    # None for NEUTRAL_MARKET_PERFORMER (2026-11-14): a neutral class carries no
    # thesis direction. The model's yes/no field said "not long" for it, and every
    # later step read that as a short thesis (three of the six cases).
    is_long_candidate: Optional[bool] = Field(
        description="True for his long categories, False for his short ones, None for "
                    "NEUTRAL_MARKET_PERFORMER (no direction)")
    has_multiple_operating_segments: bool = Field(
        default=False, description="True if SOTP valuation is strictly required (only set from reported segments)"
    )
    segment_names: List[str] = Field(default_factory=list, description="Names of operating divisions")
    capital_allocation_regime: Optional[CapitalAllocationRegimeType] = Field(
        default=None, description="Primary capital allocation behavior; None when not classifiable from measured inputs"
    )
    primary_kill_factor: Optional[str] = Field(
        default=None, description="Primary risk or condition that invalidates the investment thesis"
    )
    dominant_catalyst: Optional[str] = Field(
        default=None, description="Dominant expected event within 6-24 months"
    )
    discovered_catalysts: List[str] = Field(
        default_factory=list, description="3-5 company-specific forward-looking positive catalysts"
    )
    discovered_kill_factors: List[str] = Field(
        default_factory=list, description="3-5 company-specific thesis invalidation / stop-loss conditions"
    )
    thesis_narrative_summary: Optional[str] = Field(
        default=None, description="Crisp executive summary of the asymmetric investment setup"
    )
    screener_origin_score: Dict[str, float] = Field(
        default_factory=dict, description="Numerical scores from Step 0 quantitative screener (only scores it computed)"
    )
    crv_ratio: Optional[float] = Field(default=None, description="Risk/Reward ratio (CRV >= 3:1 required); None without a real target and stop")
    current_price: Optional[float] = Field(default=None)
    target_price: Optional[float] = Field(default=None)
    stop_loss_price: Optional[float] = Field(default=None)
    target_price_source: str = Field(
        default="UNAVAILABLE",
        description="Provenance of target_price: SOTP | DCF | HISTORICAL_PE_BAND | PEER_MULTIPLE | UNAVAILABLE (Fix-Design Phase 2 -- real target-price resolver, never a fixed percentage of current price)",
    )
    stop_source: str = Field(
        default="UNAVAILABLE",
        description="Provenance of stop_loss_price (e.g. ATR-based); UNAVAILABLE when no real stop could be computed",
    )
    target_price_basis: str = Field(
        default="",
        description="How the target was built, for the step that asks about it (Factor 15): the DCF's own "
                    "assumption line (dcf_engine model_assumptions_summary) when target_price_source is DCF; "
                    "empty otherwise",
    )

    @property
    def primary_archetype(self) -> str:
        return self.archetype


class ChartRequirementManifest(BaseModel):
    """Dynamic Chart and Data Ingestion Manifest generated in Step 2 of the DAG pipeline."""
    manifest_id: str = Field(description="Unique manifest ID e.g. MANIFEST-XYZ-2026")
    ticker_ref: str
    archetype_ref: str
    universal_macro_series: List[str] = Field(
        default_factory=lambda: ["T10Y2Y", "FEDFUNDS", "CPIAUCSL", "M2SL", "GFDEGDQ188S"],
        description="Standard invariant macroeconomic time-series IDs from FRED",
    )
    conditional_micro_charts: List[Dict[str, str]] = Field(
        default_factory=list,
        description="List of conditional chart specifications tailored to company archetype and financials",
    )
    industry_specific_kpis: List[str] = Field(
        default_factory=list,
        description="Industry specific metrics to plot (e.g. segment margin contribution)",
    )
    generated_chart_paths: Dict[str, str] = Field(
        default_factory=dict, description="Map of chart_id to local SVG/PDF vector file paths"
    )


# Alias for concise typing
ArchetypeProfile = CompanyArchetypeProfile


# The Step 1 class that carries no thesis direction (2026-11-14).
NO_DIRECTION_ARCHETYPE = "NEUTRAL_MARKET_PERFORMER"


def thesis_direction_label(archetype: Optional[CompanyArchetypeProfile]) -> str:
    """LONG, SHORT, or why the thesis has no direction -- the one wording every
    step that states the direction uses."""
    if archetype is None:
        return "UNAVAILABLE (no Step 1 classification)"
    if archetype.is_long_candidate is None:
        return (f"NONE (Step 1 classified the company {archetype.archetype}, a class that carries no thesis "
                f"direction)")
    return "LONG" if archetype.is_long_candidate else "SHORT"
