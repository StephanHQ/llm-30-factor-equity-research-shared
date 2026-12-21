"""Values shared by more than one step of the Macro & Industry cluster.

Everything here is used by at least two step files; a helper used by a
single step lives in that step's own file.
"""

from typing import Dict, Optional
from ...dal import macro_regime
from ...router import step_tools


def industry_evidence_note(his_questions: str) -> str:
    """Factors 2 and 6 ask about the industry and read it through the company's own
    filing (2026-11-01). With HOMM_INDUSTRY_EVIDENCE on they get the date-locked
    tools (Rule 6) and this line; off, nothing is added and the prompt is unchanged."""
    if not step_tools.industry_evidence_enabled():
        return ""
    return (f" INDEPENDENT EVIDENCE ON THE INDUSTRY: {his_questions} These are questions about the industry, and a "
            f"company's filing describes its market from its own side. You have date-locked tools for this step: "
            f"FRED's catalogue, the World Bank, any filer's annual-report section and EDGAR full-text search. Test "
            f"the company's framing against at least one source that is not the company, such as a rival's annual "
            f"report or a public data series on the industry's demand, supply or prices. Say what you fetched and "
            f"whether it agrees with the filing; if a fetch finds nothing usable, say that.")


# -------------------------------------------------------------------------------------------------
# THE REAL MEASURED REGIME, AS THE THREE MACRO STEPS THAT READ IT SEE IT
#   Factor 1  scores the environment itself (via _REGIME_BAND_LABEL, which
#             stays in step_01 because only Factor 1 labels the band)
#   Factor 4  multiplies this backdrop by a measured correlation
#   Factor 7  reads the same backdrop for its macro risk-reward
# The block below is Factor 1's original course citation, kept with the table
# it justifies. Factor 1's own scoring logic is in step_01_sector_wind.py.
# -------------------------------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 1 rebuild (course-pdf-34.pdf S.9-10, S4.1.1
# "What is the current market environment, and does it give the industry a
# tailwind or a headwind?"). The course:
#   1. Names six cycle phases: Stagflation, Stagnation, Recession, Depression,
#      Expansion, Boom -- and gives REAL, course-cited score bands for three
#      of them: Expansion 7-10 (highest), Boom 5-6 ("relatively neutral", late-
#      cycle caution), Recession 1-3 (lowest); trough phases get
#      4-5 (deliberately higher than mid-recession, to price in a possible
#      bottom rather than reflexively scoring every downturn at the floor).
#      Stagflation/Stagnation get no literal numeric band in the source text.
#   2. Explicitly asks whether the environment is a tailwind or headwind for
#      the GIVEN INDUSTRY (sector) -- not just the market overall.
#   3. Lists "How are companies' inventories developing?" (business
#      inventories) and (implicitly, via "consumer expectations") consumer
#      sentiment among the real inputs to judge the phase -- both real FRED
#      series this factor previously lacked entirely.
#
# This codebase's real point-in-time macro-regime classifier
# (src/dal/macro_regime.py, already built) resolves to 5 regimes: EXPANSION,
# BOOM, STAGFLATION, RECESSION, CRISIS. Reused here rather than building a
# second parallel classifier.

# ENGINEERING JUDGMENT CALL: the course's 5 EXPLICIT phases collapse onto
# this codebase's 5 real regimes almost 1:1 (Stagnation has no separate
# regime and is folded into STAGFLATION, since the real classifier does not
# distinguish a non-inflationary growth-stall from an inflationary one).
# CRISIS is not itself a named course phase -- it is this codebase's proxy
# for acute market stress (real VIX >= 30). The course's closest analogous
# phase, the trough (Depression), actually scores HIGHER (4-5) than
# ongoing Recession (1-3), on the theory that a market low is often already
# priced in. That specific contrarian read is NOT applied to CRISIS here:
# a VIX>=30 trigger fires at the START of a real crash just as often as at
# its exhaustion low, and this codebase has no independent real signal that
# confirms "the bottom is actually in" -- presenting a VIX spike as if it
# were a confirmed course-cited trough would be fabricating a call the
# data doesn't support. CRISIS is therefore scored at the conservative floor,
# below RECESSION, not at the course's trough band.
#
# Course bands are ranges, not single numbers ("the score should differ with
# the state of the market" -- no formula is given);
# the single integer below is this rebuild's representative point within
# each course-cited (or, for STAGFLATION/CRISIS, judgment-interpolated) band,
# left adjustable by the real sector-tilt and FRED-signal terms below.
_REGIME_FAVOURABILITY: Dict[str, float] = {
    # How favourable the real measured regime is, signed on [-1, +1]. This
    # replaces REGIME_BASE_SCORE, the 0-10 table that used to BE Factor 1's
    # score and that Factor 4 rescaled into a backdrop term. The scorer is
    # gone; the backdrop is a real quantity Factor 4 still multiplies by a
    # measured correlation, so it is stated directly instead of being derived
    # from a score that no longer exists. Values are the previous table's,
    # carried over unchanged as (old_score - 5) / 5 so Factor 4's measured
    # backdrop is identical to what it was.
    macro_regime.REGIME_EXPANSION:   0.6,
    macro_regime.REGIME_BOOM:        0.0,   # a late, over-extended expansion
    macro_regime.REGIME_STAGFLATION: -0.4,
    macro_regime.REGIME_RECESSION:   -0.6,
    macro_regime.REGIME_CRISIS:      -0.8,
}


_COMMODITY_SECTORS = {"Energy", "Materials", "Basic Materials"}


def _f4_macro_favourability(regime: Optional[str]) -> Optional[float]:
    """Real macro backdrop as a signed [-1, +1] figure, derived from the same
    real point-in-time regime classification Factor 1 already scores from.

    Sharing one regime read with Factor 1 rather than inventing a second
    keeps the two factors consistent and asking genuinely different questions:
    F1 asks "is the environment a tailwind for this industry", F4 asks "does
    this position actually participate in it, and does that help or hurt".
    Returns None when the regime is genuinely unavailable.
    """
    if regime is None or regime == "UNKNOWN" or regime not in _REGIME_FAVOURABILITY:
        return None
    return _REGIME_FAVOURABILITY[regime]
