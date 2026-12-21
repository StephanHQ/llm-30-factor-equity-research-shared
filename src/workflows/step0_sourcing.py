"""
Step 0: Sourcing Funnel and Quantitative Filtering Workflow.
Executes 5 quantitative screening models and separates candidates into Long, Short, and Neutral.
"""

from typing import List, Optional
from ..dal.models import TickerMarketData, FinancialStatementData
from ..dal.screener_engine import ScreenerEngine
from ..schemas.screening import SourcedCandidate, SourcedCandidateList


def run_step0_sourcing(
    market: TickerMarketData,
    fin: FinancialStatementData,
    as_of_date: Optional[str] = None,
) -> SourcedCandidate:
    """
    Execute Step 0 Quantitative Screener on a target stock ticker.
    Returns SourcedCandidate containing Greenblatt, Piotroski, Sloan, Beneish, and Altman scores.
    """
    candidate = ScreenerEngine.screen_candidate(market, fin)
    return candidate


def run_universe_sourcing_funnel(
    pairs: List[tuple[TickerMarketData, FinancialStatementData]],
    as_of_date: str,
) -> SourcedCandidateList:
    """
    Execute Step 0 Funnel across a list of market/financial pairs.
    `as_of_date` is the date the pairs were fetched for (required: it used to
    default to a literal 2026-08-14 whatever date the data came from).
    """
    candidates = [ScreenerEngine.screen_candidate(m, f) for m, f in pairs]
    longs = [c for c in candidates if c.is_sourced_long]
    shorts = [c for c in candidates if c.is_sourced_short]
    neutrals = [c for c in candidates if not c.is_sourced_long and not c.is_sourced_short]

    return SourcedCandidateList(
        as_of_date=as_of_date,
        universe_size=len(candidates),
        long_candidates=longs,
        short_candidates=shorts,
        neutral_candidates=neutrals,
    )
