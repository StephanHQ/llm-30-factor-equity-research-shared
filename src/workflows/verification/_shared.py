"""Values shared by more than one step of the Qualitative Thesis Verification cluster.

Everything here is used by at least two step files; a helper used by a
single step lives in that step's own file.
"""

from typing import Optional

from ...dal.models import TickerMarketData
from .._step_kit import measured


# -------------------------------------------------------------------------------------------------
# SHARED BETA READ -- Points 28 (Alpha Potential) and 30 (Portfolio Covariance)
# -------------------------------------------------------------------------------------------------
# This sat under Point 21's section banner when the cluster was one module,
# which is where the banner above it came from; it was never Point 21's.
def _real_beta(market: TickerMarketData) -> "tuple[Optional[float], bool]":
    """(beta, is_real) -- one shared read, so Points 28 and 30 cannot disagree.

    Beta is None, and is_real False, unless `beta_provenance` names a real
    source. Points 28 and 30 previously read this field raw, on two different
    thresholds, which is how M8G's beta of exactly 0.90 scored 8 at one point
    and 6 at the other in the same report.

    2026-09-26: this returned (1.0, False) for a missing beta -- a stand-in
    market beta that both callers printed ("Asset Beta: 1.00") -- and, because
    the model had no beta_provenance field at all, it returned the pydantic
    default 1.0 as (1.0, True): real. Both are gone.
    """
    val = measured(market, "beta", "beta_provenance")
    if val is None or val <= 0.0:
        return None, False
    return float(val), True
