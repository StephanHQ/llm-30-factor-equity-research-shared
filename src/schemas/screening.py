"""
Quantitative Sourcing and Screening schemas for Florian Homm 30-Factor Engine.
Implements the 5 core screening models: Magic Formula, Piotroski F-Score, Sloan Accruals,
Beneish M-Score, and Altman Z-Score.
"""

from typing import List, Dict, Literal, Optional
from pydantic import BaseModel, Field



# His threshold for the Beneish M-Score: "Ein Beneish M-Score von über -2,22 deutet
# auf eine mögliche Manipulation" (course-pdf-30 p.87, S8.4; course-pdf-11 p.42).
# The engine used -1.78 in the dossier, Step 1, the forensic audit, the screener
# and the category table until 2026-11-14 -- a figure his course does not give --
# while Factor 19's red flag used -2.22.
BENEISH_MANIPULATION_THRESHOLD = -2.22

class SourcedCandidate(BaseModel):
    """Quantitative screening candidate evaluated in Step 0 Sourcing Funnel.

    NO STAND-IN VALUES (2026-09-26). Every measured field is None when the
    screener could not compute it. The schema used to default them to typed-in
    figures -- a Piotroski score of 5, a Beneish M-Score of -2.5, an Altman Z of
    3.0 in the SAFE zone, a 999-month cash runway, SMAs and prices of 0.0, a 1%
    borrow fee, a 3.0 CRV and "Unknown"/"General" identity text -- which a
    consumer could not tell from a measurement. The boolean flags stay False
    by default: each fires only on a measurement, so False means "not flagged",
    not a stand-in value.
    """
    ticker: str
    company_name: Optional[str] = None
    sector: Optional[str] = None
    current_price: Optional[float] = None

    # 1. Joel Greenblatt Magic Formula
    greenblatt_roc: Optional[float] = Field(default=None, description="EBIT / (Net Working Capital + Net Fixed Assets)")
    greenblatt_earnings_yield: Optional[float] = Field(default=None, description="EBIT / Enterprise Value")
    magic_formula_combined_score: Optional[float] = Field(default=None, description="Combined ROC and EY percentile score")

    # 2. Joseph Piotroski 9-Point F-Score
    piotroski_f_score: Optional[int] = Field(default=None, ge=0, le=9, description="Piotroski F-Score: count of MEASURED signals that pass (0-9)")
    piotroski_signals: Dict[str, int] = Field(default_factory=dict, description="Measured binary signals (0 or 1); an unmeasured signal is absent")

    # 3. Richard Sloan Accrual Ratio
    sloan_accrual_ratio: Optional[float] = Field(default=None, description="(Net Income - (CFO + CFI)) / Total Assets")
    is_high_accrual_risk: bool = Field(default=False, description="True if a measured Accrual Ratio > 0.10 (low earnings quality)")

    # 4. Messod Beneish 8-Variable M-Score
    beneish_m_score: Optional[float] = Field(default=None, description="8-variable Beneish M-Score")
    is_manipulation_suspect: bool = Field(default=False,
                                          description="True if a measured M-Score > BENEISH_MANIPULATION_THRESHOLD")

    # 5. Edward Altman 5-Variable Z-Score
    altman_z_score: Optional[float] = Field(default=None, description="Altman Z-Score solvency metric")
    altman_zone: Optional[Literal["DISTRESS_ZONE", "GREY_ZONE", "SAFE_ZONE"]] = Field(
        default=None, description="Z < 1.81 (Distress), 1.81 <= Z <= 2.99 (Grey), Z > 2.99 (Safe); None when Z not measured"
    )

    # 6. Technical Momentum & Cash Runway Metrics
    cash_runway_months: Optional[float] = Field(default=None, description="Cash / Monthly FCF Burn Rate; None when not measured or not burning cash")
    sma_50: Optional[float] = Field(default=None, description="50-day Simple Moving Average")
    sma_200: Optional[float] = Field(default=None, description="200-day Simple Moving Average")
    momentum_roc_20_pct: Optional[float] = Field(default=None, description="20-day price Rate of Change (%)")
    technical_trend_state: Optional[str] = Field(default=None, description="BULLISH_TREND, BEARISH_BREAKDOWN, SQUEEZE_RISK, FALLING_KNIFE, NEUTRAL, or UNAVAILABLE/None when not measured")

    # 7. Level 2 Institutional Forensic & Squeeze Risk Metrics
    sbc_adjusted_fcf_usd: Optional[float] = Field(default=None, description="True FCF after deducting stock-based compensation")
    is_sbc_dilution_heavy: bool = Field(default=False, description="True if SBC >= 10% revenue or masks negative true FCF")
    is_short_squeeze_risk: bool = Field(default=False, description="True if short interest >= 20% or days to cover >= 8")
    borrow_fee_annual_pct: Optional[float] = Field(default=None, description="Annualized stock borrow fee (%)")
    insider_cluster_buying: bool = Field(default=False, description="True if CEO/CFO cluster buying observed")
    insider_dumping: bool = Field(default=False, description="True if aggressive insider selling observed")

    # Opportunity / Screening flags
    is_sourced_long: bool = Field(default=False, description="Qualifies as long sourcing idea")
    is_sourced_short: bool = Field(default=False, description="Qualifies as short sourcing idea")
    crv_estimate: Optional[float] = Field(default=None, description="Preliminary CRV estimate; None without a real target and stop")


class SourcedCandidateList(BaseModel):
    """Collection of screened candidates from Step 0."""
    as_of_date: str
    universe_size: int = 0
    long_candidates: List[SourcedCandidate] = Field(default_factory=list)
    short_candidates: List[SourcedCandidate] = Field(default_factory=list)
    neutral_candidates: List[SourcedCandidate] = Field(default_factory=list)
