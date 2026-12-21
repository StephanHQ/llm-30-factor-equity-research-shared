"""
Unified Stock Screening & Candidate Sourcing Engine.
Screens stock universes across point-in-time dates using the 5 Florian Homm
quantitative models and multi-category classification.
"""

import logging
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

from ..dal.data_fetcher import DataFetcher
from ..dal.screener_engine import ScreenerEngine, _roic_wacc_spread
from ..dal.fundamentals_history import measured
from ..dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData
from ..schemas.screening import SourcedCandidate
from ..schemas.categories import StockCategorizationProfile
from .category_classifier import CategoryClassifier

logger = logging.getLogger(__name__)


from concurrent.futures import ThreadPoolExecutor, as_completed

from .universes import (
    SP500_TICKERS,
    REAL_US_SMALL_MID_TICKERS,
    EUROPE_BROAD_TICKERS,
    TSX_CANADA_TICKERS,
    ASX_AUSTRALIA_TICKERS,
    HOMM_SPECIALIZED_TICKERS,
    GLOBAL_4500_MASTER,
)

# Standard Pre-Configured Universes
UNIVERSE_PRESETS: Dict[str, List[str]] = {
    "cases": ["LMT:XNYS", "CCJ:XNYS", "OTLY:XNAS", "SAX:XETR", "ATEC:XNAS", "M8G:XETR"],
    "case_studies": ["LMT:XNYS", "CCJ:XNYS", "OTLY:XNAS", "SAX:XETR", "ATEC:XNAS", "M8G:XETR"],
    "homm_universe": ["LMT:XNYS", "CCJ:XNYS", "OTLY:XNAS", "SAX:XETR", "ATEC:XNAS", "M8G:XETR", "BHP:XNYS", "CAT:XNYS"],
    "sp500_sample": ["AAPL:XNAS", "MSFT:XNAS", "NVDA:XNAS", "LMT:XNYS", "CAT:XNYS", "JPM:XNYS", "XOM:XNYS", "PFE:XNYS", "DIS:XNYS", "TSLA:XNAS"],
    "dax_sample": ["SAP:XETR", "SIE:XETR", "ALV:XETR", "DTE:XETR", "BMW:XETR", "MBG:XETR", "BAS:XETR", "BAYN:XETR"],
    "tech_sample": ["AAPL:XNAS", "MSFT:XNAS", "NVDA:XNAS", "M8G:XETR", "CRM:XNYS", "PLTR:XNAS"],
    "resources_sample": ["CCJ:XNYS", "BHP:XNYS", "RIO:XNYS", "XOM:XNYS", "FCX:XNYS"],
    "global_broad": [
        # US Large-Cap & Moat Compounders
        "AAPL:XNAS", "MSFT:XNAS", "NVDA:XNAS", "LMT:XNYS", "CAT:XNYS", "JPM:XNYS", "XOM:XNYS", "PFE:XNYS", "DIS:XNYS", "KO:XNYS",
        # High Beta / Growth / Speculative
        "TSLA:XNAS", "PLTR:XNAS", "CRM:XNYS", "CVNA:XNYS", "COIN:XNAS", "UPST:XNAS", "PTON:XNAS", "BYND:XNAS",
        # Natural Resources & Commodities
        "CCJ:XNYS", "BHP:XNYS", "RIO:XNYS", "FCX:XNYS", "NEM:XNYS",
        # European Leaders & Cyclicals
        "SAP:XETR", "SIE:XETR", "ALV:XETR", "BMW:XETR", "BAYN:XETR", "RHM:XETR",
        # Historical Case Studies for baseline
        "OTLY:XNAS", "ATEC:XNAS", "SAX:XETR", "M8G:XETR"
    ],
    # Every entry is a stated SYMBOL:MIC listing (2026-09-27; see src/dal/listings.py and
    # scripts/build_listing_universes.py). SQ (renamed), ARCH (merged) and GLNCY (OTC, no
    # exchange) had no listing in Nasdaq Trader's directory and were removed rather than guessed.
    "global_100": [
        # 1. US Mega-Cap & Moat Compounders (25)
        "AAPL:XNAS", "MSFT:XNAS", "GOOGL:XNAS", "AMZN:XNAS", "NVDA:XNAS", "META:XNAS", "BRK-B:XNYS", "V:XNYS", "MA:XNYS", "JNJ:XNYS",
        "PG:XNYS", "JPM:XNYS", "UNH:XNYS", "HD:XNYS", "LMT:XNYS", "CAT:XNYS", "XOM:XNYS", "CVX:XNYS", "KO:XNYS", "PEP:XNAS",
        "COST:XNAS", "MRK:XNYS", "ABBV:XNYS", "DIS:XNYS", "MCD:XNYS",
        # 2. High Beta / Speculative / Value Destroyer Candidates (25)
        "TSLA:XNAS", "PLTR:XNAS", "CRM:XNYS", "CVNA:XNYS", "COIN:XNAS", "UPST:XNAS", "PTON:XNAS", "BYND:XNAS", "AFRM:XNAS", "ROKU:XNAS",
        "SNAP:XNYS", "SHOP:XNAS", "DASH:XNAS", "ABNB:XNAS", "HOOD:XNAS", "SOFI:XNAS", "OPEN:XNAS", "DKNG:XNAS", "CHWY:XNYS",
        "TDOC:XNYS", "CLOV:XNAS", "ATEC:XNAS", "OTLY:XNAS", "M8G:XETR",
        # 3. Natural Resources / Commodities / Energy / Mining (20)
        "CCJ:XNYS", "BHP:XNYS", "RIO:XNYS", "FCX:XNYS", "NEM:XNYS", "VALE:XNYS", "GOLD:XNYS", "SCCO:XNYS", "COP:XNYS", "EOG:XNYS",
        "SLB:XNYS", "MOS:XNYS", "CF:XNYS", "NTR:XNYS", "OXY:XNYS", "MPC:XNYS", "VLO:XNYS", "BTU:XNYS", 
        # 4. European Leaders (DAX, EuroStoxx, Swiss, UK) (20)
        "SAP:XETR", "SIE:XETR", "ALV:XETR", "BMW:XETR", "BAYN:XETR", "RHM:XETR", "BAS:XETR", "DTE:XETR", "MBG:XETR", "AIR:XETR",
        "NESN:XSWX", "ROG:XSWX", "NOVN:XSWX", "ASML:XNAS", "SHEL:XNYS", "AZN:XNYS", "BP:XNYS", "SAX:XETR", "VOW3:XETR", "ADS:XETR",
        # 5. Global Industrials / Defense / Financials (10)
        "BA:XNYS", "GE:XNYS", "HON:XNAS", "DE:XNYS", "UNP:XNYS", "GS:XNYS", "MS:XNYS", "BAC:XNYS", "WFC:XNYS", "C:XNYS"
    ],
    "sp500": SP500_TICKERS,
    # Hand-picked lists, named for what they hold (2026-10-06). Until then they
    # were "russell2000", "europe_600", "tsx_canada" and "asx_australia" --
    # names promising an index none of them is.
    "us_small_mid_picked": REAL_US_SMALL_MID_TICKERS,
    "europe_picked": EUROPE_BROAD_TICKERS,
    "canada_picked": TSX_CANADA_TICKERS,
    "australia_picked": ASX_AUSTRALIA_TICKERS,
    "uranium": HOMM_SPECIALIZED_TICKERS["uranium"],
    "precious_metals": HOMM_SPECIALIZED_TICKERS["precious_metals"],
    "defense": HOMM_SPECIALIZED_TICKERS["defense_geopolitics"],
    "tankers": HOMM_SPECIALIZED_TICKERS["tankers_shipping"],
    "forensic_shorts": HOMM_SPECIALIZED_TICKERS["forensic_shorts"],
    "global_4500": GLOBAL_4500_MASTER,
    "global_all": GLOBAL_4500_MASTER,
}


# An old name is refused with its new one, not read as a ticker.
RENAMED_PRESETS: Dict[str, str] = {
    "russell2000": "us_small_mid_picked",
    "europe_600": "europe_picked",
    "tsx_canada": "canada_picked",
    "asx_australia": "australia_picked",
}


def universe_preset(name: str) -> Optional[List[str]]:
    """The listings of a preset universe, None for a name that is not one.

    Raises ValueError for a renamed preset: "russell2000" used to fall
    through to being screened as a single ticker of that name."""
    key = name.lower().strip()
    if key in RENAMED_PRESETS:
        raise ValueError(f"universe '{key}' is now '{RENAMED_PRESETS[key]}' (renamed 2026-10-06): it was a "
                         f"hand-picked list, never the index its old name suggested")
    return UNIVERSE_PRESETS.get(key)


class CategorizedCandidate(BaseModel):
    """Candidate enriched with both 5-model quantitative screening and Homm category profile.

    ranking_score is None when any input the composite needs was not
    measured (see UniversalStockScreener._ranking_score); an unranked
    candidate is never admitted by a rank threshold."""
    candidate: SourcedCandidate
    category_profile: StockCategorizationProfile
    ranking_score: Optional[float] = None


class ScreeningRunResult(BaseModel):
    """Overall results of a screening run across a universe."""
    as_of_date: str
    universe_name: str
    total_screened: int = 0
    top_long_candidates: List[CategorizedCandidate] = Field(default_factory=list)
    top_short_candidates: List[CategorizedCandidate] = Field(default_factory=list)
    neutral_candidates: List[CategorizedCandidate] = Field(default_factory=list)
    category_distribution: Dict[str, int] = Field(default_factory=dict)
    # Tickers whose screen raised, with the error. They used to drop out of
    # the run with only a log line.
    screening_failures: Dict[str, str] = Field(default_factory=dict)


def _rank_key(c: "CategorizedCandidate"):
    """Sort key: ranked candidates first, highest score first; unranked last."""
    return (c.ranking_score is not None, c.ranking_score if c.ranking_score is not None else 0)


class UniversalStockScreener:
    """
    High-throughput Screener Engine that processes universes of tickers
    at any historical point-in-time date using multi-threaded parallelization.
    """

    def __init__(self, fetcher: Optional[DataFetcher] = None, max_workers: int = 8):
        self.fetcher = fetcher or DataFetcher(use_cache=True)
        self.max_workers = max_workers

    @staticmethod
    def _ranking_score(
        sourced: SourcedCandidate, cat_profile: StockCategorizationProfile, fin: FinancialStatementData,
        runway_months: Optional[float], burning_cash: Optional[bool],
    ) -> Optional[float]:
        """Composite ranking score for the backtest's Tier-1 filter, or None.

        The weights and adjustments are ranking design parameters (unchanged).
        Every input must be measured; a missing one makes the score None
        rather than contributing a neutral stand-in (the NEUTRAL branch used
        to rank every neutral candidate at a flat 50.0).

        ENGINEERING JUDGMENT: the Piotroski term uses the share of MEASURED
        signals that pass (signal 7, non-GAAP add-backs, has no source at all,
        so a full 9-signal score never exists).
        """
        trend = sourced.technical_trend_state
        trend_known = trend not in (None, "UNAVAILABLE")
        momentum = sourced.momentum_roc_20_pct

        if cat_profile.primary_direction == "LONG":
            n_measured = len(sourced.piotroski_signals or {})
            mf = sourced.magic_formula_combined_score
            if mf is None or n_measured == 0 or not trend_known or sourced.piotroski_f_score is None:
                return None
            f_pct = (sourced.piotroski_f_score / n_measured) * 100.0
            trend_adj = 10.0 if trend == "BULLISH_TREND" else (-25.0 if trend == "FALLING_KNIFE" else 0.0)
            rank_score = mf * 0.35 + f_pct * 0.35 + cat_profile.confidence_score * 0.30 + trend_adj
            return round(max(0.0, rank_score), 1)

        if cat_profile.primary_direction == "SHORT":
            spread = _roic_wacc_spread(fin)
            if (sourced.beneish_m_score is None or sourced.altman_zone is None or spread is None
                    or burning_cash is None or not trend_known or momentum is None
                    or (burning_cash and runway_months is None)):
                return None
            distress_score = (
                (100.0 if sourced.is_manipulation_suspect else 0.0)
                + (80.0 if sourced.altman_zone == "DISTRESS_ZONE" else (40.0 if sourced.altman_zone == "GREY_ZONE" else 0.0))
                + max(-spread * 5.0, 0.0)
            ) / 3.0

            if not burning_cash or runway_months is None:
                catalyst_adj = -20.0  # no cash burn: runway unlimited (> 36 months)
            elif runway_months <= 6.0:
                catalyst_adj = 25.0
            elif runway_months <= 12.0:
                catalyst_adj = 15.0
            elif runway_months > 36.0:
                catalyst_adj = -20.0
            else:
                catalyst_adj = 0.0

            if trend == "BEARISH_BREAKDOWN":
                trend_adj = 20.0
            elif trend == "SQUEEZE_RISK" or momentum > 15.0:
                trend_adj = -40.0
            elif momentum > 8.0:
                trend_adj = -20.0
            else:
                trend_adj = 0.0

            rank_score = distress_score * 0.45 + cat_profile.confidence_score * 0.35 + catalyst_adj + trend_adj
            return round(max(0.0, rank_score), 1)

        return None

    def _screen_single_ticker(
        self, ticker: str, as_of_date: Optional[str]
    ) -> Optional[CategorizedCandidate]:
        """Screen and categorize a single ticker. Returns None only for the
        deliberate fast-skip (no cached price history); errors propagate to
        screen_universe, which records them in screening_failures."""
        from ..dal.sqlite_cache import GLOBAL_DUCKDB_CACHE
        t_clean = ticker.upper().strip()
        # Fast-skip tickers without valid market history in cache.
        if as_of_date and not GLOBAL_DUCKDB_CACHE.has_ticker_history(t_clean):
            return None

        market = self.fetcher.fetch_market_data(ticker, as_of_date=as_of_date)
        # The company's own economy (the fetcher caches per country and date).
        # One US snapshot used to be fetched for the whole universe and handed
        # to every ticker, foreign listings included.
        macro = self.fetcher.fetch_macro_data(as_of_date=as_of_date, country=market.listing_country)
        fin = self.fetcher.fetch_financial_statements(ticker, as_of_date=as_of_date)

        # 1. 5-Model Quantitative Screen
        sourced = ScreenerEngine.screen_candidate(market, fin)

        # 2. Technical Momentum & Cash Runway Enrichment -- measured values
        # only (the SMAs used to default to the current price, the 20-day
        # rate of change to 0.0, the trend to NEUTRAL and the runway to 999).
        tech_data = self.fetcher.fetch_technical_momentum(ticker, as_of_date=as_of_date)
        cash = measured(fin, "cash_and_equivalents")
        fcf = measured(fin, "free_cash_flow")
        op_inc = measured(fin, "operating_income")
        burning_cash: Optional[bool] = None
        runway: Optional[float] = None
        if cash is not None and fcf is not None and op_inc is not None:
            burning_cash = fcf < 0 or op_inc < 0
            if burning_cash:
                burn = abs(fcf) if fcf < 0 else abs(op_inc)
                runway = round((cash / burn * 12.0), 1)

        sourced.sma_50 = tech_data.get("sma_50")
        sourced.sma_200 = tech_data.get("sma_200")
        sourced.momentum_roc_20_pct = tech_data.get("momentum_roc_20_pct")
        sourced.technical_trend_state = tech_data.get("technical_trend_state")
        sourced.cash_runway_months = runway

        # 3. Multi-Category Classification
        cat_profile = CategoryClassifier.classify(market, fin, macro=macro, as_of_date=as_of_date)

        return CategorizedCandidate(
            candidate=sourced,
            category_profile=cat_profile,
            ranking_score=self._ranking_score(sourced, cat_profile, fin, runway, burning_cash),
        )

    def screen_universe(
        self,
        universe: str = "cases",
        custom_tickers: Optional[List[str]] = None,
        as_of_date: Optional[str] = None,
        top_n: int = 10,
    ) -> ScreeningRunResult:
        """
        Execute parallel screening run over a universe or ticker list as of a specific date.
        """
        date_str = as_of_date or "latest"

        if custom_tickers:
            tickers = [t.strip().upper() for t in custom_tickers if t.strip()]
            univ_label = "custom_list"
        else:
            univ_key = universe.lower().strip()
            preset = universe_preset(univ_key)
            if preset is not None:
                tickers = preset
            elif "," in univ_key:
                tickers = [t.strip().upper() for t in univ_key.split(",") if t.strip()]
            else:
                tickers = [univ_key.upper()]
            univ_label = univ_key

        logger.info(f"Starting parallel screen on universe '{univ_label}' ({len(tickers)} tickers, {self.max_workers} threads) as of {date_str}")

        long_candidates: List[CategorizedCandidate] = []
        short_candidates: List[CategorizedCandidate] = []
        neutral_candidates: List[CategorizedCandidate] = []
        category_counts: Dict[str, int] = {}
        failures: Dict[str, str] = {}

        # Multi-Threaded Concurrent Execution across Tickers
        with ThreadPoolExecutor(max_workers=min(self.max_workers, len(tickers) or 1)) as executor:
            future_to_ticker = {
                executor.submit(self._screen_single_ticker, t, as_of_date): t
                for t in tickers
            }
            for future in as_completed(future_to_ticker):
                t = future_to_ticker[future]
                try:
                    res = future.result()
                except Exception as e:
                    logger.error(f"Error screening ticker {t}: {e}")
                    failures[t] = f"{type(e).__name__}: {e}"
                    continue
                if res:
                    primary_cat = res.category_profile.primary_category
                    category_counts[primary_cat] = category_counts.get(primary_cat, 0) + 1

                    if res.category_profile.primary_direction == "LONG":
                        long_candidates.append(res)
                    elif res.category_profile.primary_direction == "SHORT":
                        short_candidates.append(res)
                    else:
                        neutral_candidates.append(res)

        # Sort ranked lists
        long_candidates.sort(key=_rank_key, reverse=True)
        short_candidates.sort(key=_rank_key, reverse=True)

        return ScreeningRunResult(
            as_of_date=date_str,
            universe_name=univ_label,
            total_screened=len(tickers),
            top_long_candidates=long_candidates[:top_n],
            top_short_candidates=short_candidates[:top_n],
            neutral_candidates=neutral_candidates,
            category_distribution=category_counts,
            screening_failures=failures,
        )
