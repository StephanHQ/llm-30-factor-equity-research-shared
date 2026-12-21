"""
Florian Homm 8 Long and 4 Short Investment Categories Schemas.
Based on Modul 07 (course-pdf-32.pdf) and Modul 02 (course-pdf-21.pdf).
"""

from typing import List, Dict, Literal, Optional
from pydantic import BaseModel, Field


# Fix-Design Phase 4, Item 1: "BURGGRABEN_COMPOUNDER" was a confirmed
# FABRICATED 9th Long category -- the course (course-pdf-32.pdf sections 3-4)
# defines exactly 8 Long + 4 Short categories, and no "Burggraben-/Moat-
# Compounder" category is among them. It has been deleted. Its two real
# signals (ROIC-WACC spread, interest coverage) were not fabricated
# themselves -- only their filing under a made-up category name was wrong --
# so they were folded into AVERAGE_GROWERS below as a real "moat" sub-test,
# and AVERAGE_GROWERS's growth rule was corrected to the course's actual
# stated definition (growth >= real GDP growth) instead of the previous
# fixed, uncited 4%-14% band. See CategoryClassifier._match_average_growers.
LongCategoryType = Literal[
    # Fix-Design Phase 4, Item 5: the dividend-yield leg was previously a
    # single ">= 3.5% is bullish" test, which awarded positive entry-signal
    # credit squarely inside the course's own literal 3-4% SELL-trigger zone
    # (course-pdf-32.pdf S3.1). Rebuilt into a banded scale using the
    # course's real cited numbers: >=8% (engineering-judgment top tier,
    # bracketed by the course's own "still attractive" 6.8% cite and its
    # real EPD COVID-crash "weit über 10%" cite) and >=5% (course-stated
    # literal qualifying minimum) both score well; 4-5% barely qualifies
    # (marginal credit); 3-4% (the literal SELL-trigger zone) and below now
    # correctly score as failing/disqualifying, not a buy signal. See
    # CategoryClassifier._match_zinssubstitute for the full citation.
    "ZINSSUBSTITUTE",        # 1. FCF-covered dividend, low CapEx, banded yield (>=8%/>=5% strong, 4-5% marginal, <4% fails -- 3-4% is the course's explicit SELL zone)
    # Fix-Design Phase 4, Item 4: this category's real growth metric is
    # REVENUE growth (course-pdf-32.pdf S3), not profit/EPS growth -- the
    # previous version of this category reused AVERAGE_GROWERS' profit-
    # growth metric, collapsing two course-differentiated categories onto
    # one signal. The PEG "attractive" band was also widened from an
    # uncited 1.00-1.40 to the course's literal stated 1-2. See
    # CategoryClassifier._match_wachstumswerte.
    "WACHSTUMSWERTE",        # 2. Revenue growth >= 15%/yr, PEG 1-2 (attractive band), ROIC >= 15%, expanding margins
    "AVERAGE_GROWERS",       # 3. Growth >= real GDP growth, strong economic moat (ROIC-WACC spread + interest coverage), defensive
    "OPTIONALITAET",         # 4. Asymmetric upside, binary catalysts (patents, clinical trials), clean balance sheet
    "TYPISCHE_ZYKLIKER",     # 5. Classic/industrial cyclicals bought at cycle troughs, low P/B, low leverage
    # Fix-Design Phase 4, Item 8: added the course's 3 literal qualitative
    # "Turnaround" checks (course-pdf-32.pdf S3.6, verbatim German text lines
    # ~735-746) on top of the pre-existing Piotroski/CFO/leverage numeric
    # tests -- (1) "die Kompetenz des Managements" (management competence),
    # (2) a "konkreten Plan ... welcher klar kommuniziert, in welcher Weise
    # das Unternehmen sich aus der Krise retten will" (a concrete,
    # clearly-communicated restructuring/rescue plan), and (3) the company
    # must "bereit sein, schwere Entscheidungen ... zu treffen. Unprofitable
    # Geschäftsbereiche sollten zudem abgestoßen werden" (willingness to make
    # hard decisions / divest unprofitable business units, per the course's
    # own ThyssenKrupp elevator-division example). These are inherently
    # qualitative/narrative in the course text -- no XBRL numeric tag exists
    # for "management competence." Implemented as REAL, already-computed
    # Step 1 CompanyArchetypeProfile signals (same `discovered_catalysts` /
    # `capital_allocation_regime` / `thesis_narrative_summary` fields Factor
    # 16 and _match_valuation_bubble already reuse as this codebase's
    # established qualitative-signal pattern), gated honestly to UNAVAILABLE
    # (never fabricated) when no archetype is supplied. See
    # CategoryClassifier._match_turnaround's docstring for the full mapping
    # and every engineering-judgment call.
    "TURNAROUND",            # 6. Rebounding from distress, positive CFO inflection, debt restructuring + 3 real qualitative checks (management competence, communicated plan, willingness to divest)
    # Fix-Design Phase 4, Item 8: the course (course-pdf-32.pdf S3.7,
    # verbatim German text lines ~787-809) literally enumerates "fünf
    # Kategorien" (five categories) of hidden Asset-Play assets: (1)
    # diversified conglomerate/multi-segment holdings (ThyssenKrupp elevator
    # division example) -- segment SOTP, (2) large cash balances (already
    # implemented pre-Item-8, unchanged), (3) "Minority Holdings"
    # (Beteiligungen) in other firms (Fiat Chrysler/Ferrari example), (4)
    # real estate holdings (Walmart/McDonald's example), and (5) valuable
    # patents (Intel's 200,000+ patents example). Only (2) was implemented
    # before this item. Added real sub-tests for (1)/(3)/(4)/(5) below, each
    # backed by real data (SOTPEngine reuse for (1), real SEC EDGAR XBRL
    # `EquityMethodInvestments`/`RealEstateInvestmentPropertyNet` concepts
    # for (3)/(4), the existing real `patent_citations_count` field for (5)),
    # each with an honest UNAVAILABLE degradation -- never a fabricated
    # placeholder -- when no real signal exists. See
    # CategoryClassifier._match_asset_play's docstring for the full mapping,
    # every engineering-judgment call, and each sub-test's known real-data
    # coverage limitations.
    "ASSET_PLAY",            # 7. Hidden balance sheet assets across all 5 course-named types (segment SOTP, cash, minority equity holdings, real estate, patents), large NAV / SOTP discount, P/B < 0.8
    # Fix-Design Phase 4, Item 2: this category's real buy signal is spot
    # price >= 20% BELOW real cash cost of production (supply destruction),
    # not "low cash costs" generically -- the previous inverted version of
    # this rule (rewarding spot ABOVE cash cost) has been corrected in
    # CategoryClassifier._match_rohstoffe_edelmetalle; see that method's
    # docstring for the full course citation (course-pdf-32.pdf S3-4).
    "ROHSTOFFE_EDELMETALLE", # 8. Commodity / precious metal producers, spot >= 20% below cash cost = buy signal
]

ShortCategoryType = Literal[
    # Fix-Design Phase 4, Item 6: added a real multi-year "trend-through-
    # cycle" test alongside the pre-existing point-in-time snapshot
    # criteria -- the course's real definitive diagnostic (course-pdf-32.pdf
    # S3-4) is behavioral (real debt RISING + real margins FALLING over
    # multiple years, specifically DURING a real economic upcycle), not a
    # single snapshot. Reuses Factor 20's real historical_operating_margin_series
    # for the margin leg, a new real historical_total_debt_series
    # (src/dal/fundamentals_history.py) for the debt leg, and the real F1-F10
    # macro-regime classifier (src/dal/macro_regime.py) per real fiscal year
    # in the trend window for the upcycle leg. See
    # CategoryClassifier._match_wertzerstoerer's docstring for the full
    # citation and every engineering judgment call.
    "WERTZERSTOERER",        # 1. ROIC < WACC, chronic negative economic spread, debt traps, + real trend-through-cycle (debt up + margin down during a real upcycle)
    "PAIR_TRADES_LAGGARD",   # 2. Industry laggard with inferior margins/ROIC vs peers
    "BETTING_ON_ZERO",       # 3. Solvency wall, obsolete business, or Beneish M-Score manipulation
    # Fix-Design Phase 4, Item 3: the actual matching logic previously used
    # P/S >= 25x, disagreeing with this very comment's own stated ">50" --
    # corrected to the literal P/S > 50x, and two course-required (not
    # optional) qualification gates were added on top of the raw multiple:
    # a real premium vs. the direct competitor/peer group, and a concrete,
    # identifiable catalyst for the bubble to pop. See
    # CategoryClassifier._match_valuation_bubble's docstring for the full
    # citation and implementation.
    "VALUATION_BUBBLE",      # 4. Extreme multiples (P/S > 50, EV/EBITDA >= 35) + REQUIRED real premium vs. direct competitors + REQUIRED concrete catalyst
]

CategoryDirection = Literal["LONG", "SHORT", "NEUTRAL"]


class CategoryMatchResult(BaseModel):
    """Detailed evaluation result for a single investment category match."""
    category_id: str
    category_name: str
    direction: CategoryDirection
    match_score: float = Field(default=0.0, ge=0.0, le=100.0, description="Match score from 0 to 100")
    is_primary_match: bool = False
    matching_criteria: List[str] = Field(default_factory=list, description="Specific metrics satisfying the criteria")
    failing_criteria: List[str] = Field(default_factory=list, description="Criteria that were not satisfied")
    recommended_catalyst: str = Field(default="", description="Key expected catalyst or trigger")
    recommended_kill_factor: str = Field(default="", description="Stop-loss or thesis invalidation trigger")

    # Fix-Design Phase 4, Item 7: PAIR_TRADES_LAGGARD-specific real second-leg
    # fields, following this codebase's established "..._provenance: str"
    # companion pattern (see e.g. TickerMarketData.peer_median_pe_provenance)
    # -- a genuinely-computed real value (here: the real, same-sector,
    # correlated LONG leg identified via pairs_engine.py's cached-price
    # correlation search, see CategoryClassifier._pair_trades_real_long_leg_search)
    # that can genuinely be unavailable needs a companion field so a real
    # "no qualifying long leg found" never silently masquerades as "field not
    # populated for this category." Left at their defaults (None/"UNAVAILABLE")
    # for every category OTHER than PAIR_TRADES_LAGGARD, which is the only one
    # that runs this real search.
    paired_long_ticker: Optional[str] = Field(default=None, description="PAIR_TRADES_LAGGARD only: the real same-sector ticker identified as this pair trade's LONG leg. None when no real qualifying long leg was found (check paired_long_ticker_provenance) or for any other category.")
    paired_long_ticker_correlation: Optional[float] = Field(default=None, description="PAIR_TRADES_LAGGARD only: real Pearson price correlation (pairs_engine.compute_price_correlation) of paired_long_ticker vs. the short candidate, when paired_long_ticker is set.")
    paired_long_ticker_provenance: str = Field(default="UNAVAILABLE", description="PAIR_TRADES_LAGGARD only: 'REAL' when a real qualifying long leg was found; 'NO_SEARCH_UNIVERSE' when no real sector-peer universe/cached price history existed to even attempt a search; 'ZERO_QUALIFYING' when a real search ran but found no real qualifying candidate; 'UNAVAILABLE' default for every other category.")

    # Fix-Design Phase 4, Item 8: ASSET_PLAY-specific real segment-SOTP
    # sub-test result, following the same companion "..._provenance"
    # pattern as paired_long_ticker_provenance above -- a genuinely-computed
    # SOTP hidden-value signal (via SOTPEngine.evaluate_sotp, reused as-is)
    # that can genuinely be unavailable (no real multi-segment data source
    # for this ticker) needs a companion field so "no real signal" never
    # silently masquerades as "0% SOTP upside." Left at defaults for every
    # category OTHER than ASSET_PLAY.
    asset_play_sotp_upside_pct: Optional[float] = Field(default=None, description="ASSET_PLAY only: real SOTPEngine-computed SOTP-implied upside/downside %% vs. current price, when a real multi-segment data source exists for this ticker (see asset_play_sotp_provenance). None otherwise.")
    asset_play_sotp_provenance: str = Field(default="UNAVAILABLE", description="ASSET_PLAY only: 'REAL_FILED_SEGMENT_DATA' when fin.operating_segments carried >=2 real segments; 'UNAVAILABLE' when no real multi-segment source exists (a real, known limitation -- most tickers have no real per-segment XBRL data pipeline in this codebase yet) or for any other category.")

    # Fix-Design Phase 4, Item 9: OPTIONALITAET-specific real over-sizing
    # WARNING SIGNAL, following the same companion "..._provenance" pattern
    # as asset_play_sotp_provenance/paired_long_ticker_provenance above.
    #
    # DESIGN CHOICE (labeled per standing rule 3): the spec asks for a signal
    # "a future risk-budget consumer could use" -- NOT the full
    # PortfolioRiskBudget system itself (that's a separate, not-yet-built
    # Phase 5 item). CategoryClassifier.classify() is never called with any
    # real live position-size or portfolio-context data at either of its
    # call sites (src/screening/screener.py's pre-trade screen; Point 24's
    # holding period) -- so a live "this specific position IS
    # currently over-sized" boolean is impossible to compute honestly here
    # without fabricating a position size that doesn't exist at this call
    # site. This is therefore shaped as a real RECOMMENDED MAX POSITION-SIZE
    # CEILING (as %% of total portfolio) that a future position-sizing/
    # PortfolioRiskBudget consumer could compare a real position size
    # against, rather than a live alert -- see
    # CategoryClassifier._match_optionalitaet's docstring for the full real-
    # input derivation and course citation.
    optionalitaet_recommended_max_position_pct: Optional[float] = Field(default=None, description="OPTIONALITAET only: real, engineering-judgment-derived recommended MAX single-position size as %% of total portfolio for this speculative/binary-catalyst position (see optionalitaet_position_sizing_provenance and _match_optionalitaet's docstring for the full derivation from this category's own real match_score and real balance-sheet distress signal). A threshold for a future consumer to compare a real position size against -- NOT a live 'currently over-sized' alert, since no real position-size data reaches CategoryClassifier.classify(). None for every other category.")
    optionalitaet_position_sizing_provenance: str = Field(default="UNAVAILABLE", description="OPTIONALITAET only: 'ENGINEERING_JUDGMENT_THRESHOLD' -- this ceiling is always computable from this category's own real match_score and real fin.debt_to_equity_ratio/operating_cash_flow (never fabricated), but the ceiling VALUE itself is an engineering judgment call, not a literal course-cited number (the course gives no single-position %% ceiling for Optionalität specifically -- see _match_optionalitaet's docstring). 'UNAVAILABLE' default for every other category.")


class StockCategorizationProfile(BaseModel):
    """Full category classification profile for a candidate stock."""
    ticker: str
    # Identity text as resolved; None when unresolved (was "Unknown"/"General").
    company_name: Optional[str] = None
    sector: Optional[str] = None
    primary_category: str = "UNCLASSIFIED"
    primary_direction: CategoryDirection = "NEUTRAL"
    confidence_score: float = 0.0
    long_matches: List[CategoryMatchResult] = Field(default_factory=list)
    short_matches: List[CategoryMatchResult] = Field(default_factory=list)
    qualifying_long_categories: List[str] = Field(default_factory=list)
    qualifying_short_categories: List[str] = Field(default_factory=list)
    sourcing_rationale: str = ""

