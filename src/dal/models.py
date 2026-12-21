"""
Data Transfer Objects (DTOs) for the Data Abstraction Layer.
Supplies structured market, macro, and financial statement data.

NO DATA DEFAULTS (2026-09-26). Every field that holds a measurement defaults to
None. These models used to default to plausible numbers -- WACC 8.0, beta 1.0,
peer P/E 22.0, VIX 18.5, CAPE 32.0, Beneish -2.45, 10% forward growth, a 1.5
current ratio, sector "General", listing country "US", 0.0 for every unfetched
amount -- which any consumer that skipped the provenance check read as a
measurement. A field that was not measured is now None, and a computation that
needs it must return None (or fail loudly) rather than substitute a value. The
`*_provenance` fields keep their "UNAVAILABLE" default: they are labels, not data.
"""

from typing import Dict, Any, Optional, List, Tuple
from pydantic import BaseModel, Field


class SegmentFinancialData(BaseModel):
    """Segment breakdown data for SOTP Sum-of-the-Parts valuations."""
    segment_name: str
    revenue_usd: Optional[float] = None
    operating_income_usd: Optional[float] = None
    ebitda_usd: Optional[float] = None
    peer_ev_ebitda_multiple: Optional[float] = None
    segment_equity_value_usd: Optional[float] = None


class InsiderTransactionData(BaseModel):
    """SEC Form 4 insider trading item."""
    filing_date: str
    insider_name: str
    relation: str  # CEO, CFO, Director, 10% Owner
    transaction_type: str  # BUY, SELL, OPTION_EXERCISE
    shares_count: float
    price_per_share: float
    total_value_usd: float


class TickerMarketData(BaseModel):
    """Market price and trading multiples data for a ticker."""
    ticker: str
    company_name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    # The company's own website, from the same profile as company_name (Yahoo's
    # current one); None when the profile gives none. Not a measurement: it
    # tells the filing fetcher which web domains are the issuer's
    # (src/dal/foreign_filing_fetcher.issuer_sites).
    website: Optional[str] = None
    # Case-study date-correction round (2026-08-22): company_name/sector/
    # industry are the only widely-consumed fields on this model that had NO
    # provenance companion at all, despite being genuinely fallible -- when
    # the live yfinance identity lookup fails (e.g. M8G.DE returns a real,
    # deterministic 404), all three silently fall back to the literal
    # "General"/ticker-string sentinels above. No consumer could distinguish
    # a real yfinance "Technology" from a preset-backfilled "Technology"
    # from a resolution failure, and only ONE of the ~20 real sector readers
    # in this codebase (Factor 2's _SECTOR_UNAVAILABLE_SENTINEL check in
    # src/workflows/macro/) even tested for the sentinel -- every other
    # consumer scored "General" as if it were a real sector classification.
    #
    # Follows the established "..._provenance: str" pattern (see
    # commodity_cost_data_provenance / peer_median_pe_provenance below).
    # HONEST SCOPE, stated plainly after adversarial review: adding this field
    # does NOT by itself close the gap described above. As of 2026-08-22 no
    # scoring consumer reads it -- Factor 2 still tests the literal "General"
    # string rather than this flag, and the other ~19 sector readers still test
    # nothing at all. Its two real effects today are (a) making the degraded
    # state observable/greppable, and (b) driving the never-cache-a-failure
    # gate in fetch_market_data. Migrating the real consumers onto it is
    # tracked separately (see open_branch_c_fabricated_market_data_gap.md) and
    # was deliberately not bundled here: it changes scoring behaviour for
    # already-reviewed factors and deserves its own round.
    sector_industry_provenance: str = "UNAVAILABLE"  # "YAHOO_PROFILE_TODAY" (today's profile, on every run) | "UNAVAILABLE"
    # THE COMPANY AS IT WAS ON THE DATE (2026-11-25, src/dal/dated_identity.py).
    # The provider's profile -- name, sector, industry -- is today's. Where a
    # dated record gives another name for the date, company_name is that name and
    # company_name_provider today's (still masked with it); company_name_basis says
    # where the name was read. sector_industry_basis says what the sector and
    # industry are: today's profile, beside the SEC industry code on the latest
    # annual report filed by the date where there is one, or why they are withheld.
    company_name_provider: Optional[str] = None
    company_name_basis: str = ""
    sector_industry_basis: str = ""
    current_price: Optional[float] = None
    # THE SHARE BASIS OF THAT PRICE (2026-10-25). A dated price is read from a
    # history split-adjusted to `price_basis_date` (fundamentals_history, "THE
    # PRICE BASIS"). `price_splits_after_date` are the splits Yahoo records after
    # the analysis date up to that day, and `price_split_factor_after_date` their
    # product: 1.0 when there were none, None when the split history could not be
    # read. The price times the factor is the price on the date's own basis --
    # Oatly's close of 2021-08-20 reads USD 312.60 after its 1:20 reverse split
    # of 2025-02-18, and was USD 15.63 that day (fundamentals_history.
    # share_basis_note says so in the dossier).
    price_basis_date: Optional[str] = None
    price_splits_after_date: List[Tuple[str, float]] = Field(default_factory=list)
    price_split_factor_after_date: Optional[float] = None
    market_cap: Optional[float] = None
    # market_cap is price x shares outstanding, so it is only as real as both
    # legs. It used to be computed as `price * 1e8` whenever no real share count
    # resolved, with the resulting provenance computed locally in
    # data_fetcher.py and then dropped at this model boundary -- so every
    # consumer that re-derived shares as market_cap / current_price got exactly
    # 100,000,000 back, as if measured. None when not measured; the
    # provenance below says where a real value came from. Values: "SEC_EDGAR_XBRL" (price x SEC
    # point-in-time share count) | "TODAY_ONLY_YFINANCE_QUOTE" (live quote, no as_of_date)
    # | "UNAVAILABLE".
    market_cap_provenance: str = "UNAVAILABLE"
    enterprise_value: Optional[float] = None
    # enterprise_value = market cap + real total debt - real cash. It used to be
    # `market_cap * 1.15` when debt or cash was missing, and `mcap + 0.0 - 0.0`
    # on the live path when yfinance had neither -- both an invented balance
    # sheet. None when not measured.
    enterprise_value_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "TODAY_ONLY_YFINANCE_QUOTE" | "UNAVAILABLE"
    trailing_pe: Optional[float] = None
    forward_pe: Optional[float] = None
    # Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md,
    # user-decided design): forward_pe was previously only ever set on the
    # LIVE (no as_of_date) fetch_market_data branch, from yfinance's
    # current forward-P/E consensus -- the real point-in-time branch never
    # populated it at all, silently disabling WACHSTUMSWERTE's PEG
    # criterion (which needs a real forward_pe to compute anything other
    # than its flat 2.5 fallback) for every backtested/point-in-time ticker.
    # A genuine historical forward-P/E consensus isn't available from any
    # free data source this project uses -- so the point-in-time branch now
    # uses the REAL, honestly-labeled most-recent TRAILING P/E as of
    # as_of_date (fundamentals_history.compute_trailing_pe_series, already
    # used elsewhere in this codebase for real trailing-P/E history), NOT a
    # genuine forward estimate. The live branch's real yfinance-sourced
    # forward P/E is unaffected and still gets tagged as the stronger,
    # genuinely-forward-looking source. Never trust this value without
    # checking forward_pe_provenance first.
    forward_pe_provenance: str = "UNAVAILABLE"  # "TODAY_ONLY_YFINANCE_FORWARD_CONSENSUS" | "TRAILING_PROXY_NOT_FORWARD_CONSENSUS" | "UNAVAILABLE"
    price_to_book: Optional[float] = None
    price_to_sales: Optional[float] = None
    # Fix-Design Phase 6 (open_otly_historical_preset_dead_code_gap.md):
    # price_to_sales = market_cap / real_revenue in the real as_of_date
    # fetch path (src/dal/data_fetcher.py's fetch_market_data), None when
    # real_revenue is genuinely unavailable (e.g. OTLY, a 20-F foreign
    # filer with a real SEC XBRL revenue-coverage gap for its case-study
    # date). It was briefly backfilled from a hand-typed case-study table
    # (OTLY 20.0); that table is gone, so an uncomputable ratio stays None.
    price_to_sales_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    ev_to_ebitda: Optional[float] = None
    peg_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    # Fix-Design Phase 4, Item 5: companion provenance for dividend_yield,
    # following this file's established real-value provenance pattern (see
    # e.g. sector_etf_1y_return_provenance below). dividend_yield is always
    # a genuine FRACTION (e.g. 0.05 == 5%) when this names a source -- "REAL_SEC_XBRL_
    # TRAILING_FRACTION" on a dated run, "TODAY_ONLY_YFINANCE_*" on a live one --
    # never a percent-scale number -- see data_fetcher.py's
    # `_real_live_dividend_yield_fraction` and the as_of_date branch of
    # `fetch_market_data` for the two real sources. None/"UNAVAILABLE" when
    # no real dividend data could be found; consuming code must not treat a
    # missing/None provenance the same as a verified real fraction.
    dividend_yield_provenance: Optional[str] = None
    shares_outstanding: Optional[float] = None
    # None when not measured. A share count is only usable against this
    # record's price if both sit on the same split basis: the price history is
    # split-adjusted to today, an SEC-filed count is as-filed, so a count from
    # before a later split is left UNAVAILABLE rather than multiplied against a
    # price on a different basis (see data_fetcher.py _shares_on_price_basis).
    # Today's yfinance count is never used for a historical as_of_date: it is a
    # value from after that date. Values: "SEC_EDGAR_XBRL" | "TODAY_ONLY_YFINANCE_QUOTE"
    # (live path only) | "UNAVAILABLE".
    shares_outstanding_provenance: str = "UNAVAILABLE"
    historical_shares_outstanding: Dict[str, float] = Field(default_factory=dict)
    historical_dividends_per_share: Dict[str, float] = Field(default_factory=dict)
    beta: Optional[float] = None
    # Fetch paths used to write a literal 1.0 whenever the real regression
    # failed, which no consumer could tell from a real market-neutral beta; the
    # field is None when not measured. Values: "OLS_VS_SPY_DAILY"
    # (point-in-time regression, fundamentals_history.compute_point_in_time_beta)
    # | "TODAY_ONLY_YFINANCE_QUOTE" (live path) | "UNAVAILABLE".
    beta_provenance: str = "UNAVAILABLE"
    # How the beta was measured where HOMM_BETA_BASIS is on (2026-11-13: the
    # index and the weeks, or why there is none); empty otherwise.
    beta_basis: str = ""
    fifty_two_week_high: Optional[float] = None
    fifty_two_week_low: Optional[float] = None
    short_percent_of_float: Optional[float] = None
    days_to_cover: Optional[float] = None
    borrow_fee_annual_pct: Optional[float] = None
    insider_buying_3m_usd: Optional[float] = None
    insider_selling_3m_usd: Optional[float] = None
    # Fix-Design Phase 6 (open_insider_form4_data_gap.md): real, point-in-time
    # SEC Form 4 open-market (transactionCode P/S) buy/sell USD in the
    # trailing 3 months as of as_of_date -- src/dal/sec_form4.py. Previously
    # only ever populated by a hand-typed six-ticker case-study table (never
    # wired for a real ticker at all); stays None (never
    # fabricated) when no real Form 4 coverage exists. Gate on
    # insider_activity_provenance, not raw truthiness -- 0.0 is also the
    # real value for a genuinely quiet insider (no transactions in-window).
    insider_activity_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_FORM4" | "UNAVAILABLE"
    # Insider transactions outside SEC Form 4 -- the register for the listing's
    # country (src/dal/insider_registers.py; DataFetcher.with_insider_register,
    # for an analysis, under HOMM_INSIDER_REGISTERS, on by default). The line Factor 19
    # reads, or UNAVAILABLE with the reason; None when not asked.
    insider_register_fact: Optional[str] = None
    insider_register_provenance: str = "UNAVAILABLE"
    institutional_ownership_pct: Optional[float] = None
    sector_etf_ticker: Optional[str] = None
    # "INDUSTRY" when sector_etf_ticker is the company's industry ETF, "SECTOR"
    # when it is the broader sector's (data_fetcher.resolve_comparison_etf).
    sector_etf_scope: Optional[str] = None
    # How the fund was chosen from the funds' own holdings, one line for
    # Factors 3 and 4, and its provenance (src/dal/fund_holdings.py;
    # DataFetcher.with_comparison_fund, for an analysis, under
    # HOMM_ETF_BY_HOLDINGS, on by default). None when not asked.
    comparison_fund_basis: Optional[str] = None
    comparison_fund_provenance: str = "UNAVAILABLE"
    sector_etf_1y_return: Optional[float] = None
    # Fix-Design Phase 3, Factor 3 (Money Flows) rebuild: sector_etf_1y_return
    # itself predates this rebuild and had no provenance companion despite
    # being a genuinely-fallible real fetch (data_fetcher.py's
    # `_real_sector_etf_1y_return` silently returns the flat 12.5 default on
    # any fetch failure) -- Factor 3 now makes this value load-bearing in its
    # score (see macro.py), so it needs the same "never trust a fallback
    # constant as if it were real" provenance check every other real-computed
    # field in this file already gets. spy_1y_return is the new companion
    # leg this rebuild adds -- SPY's OWN real trailing return over the
    # identical lookback window, needed to compute the course's relative
    # "sector ETF flow minus SPY" term (course-pdf-34.pdf S4.1) rather than
    # the old nationwide-M2 driver. Both share sector_etf_1y_return's
    # existing 12.5 default so that an honest double-UNAVAILABLE degrades to
    # a real zero relative-flow term, not a fabricated nonzero one -- Factor
    # 3 still checks both provenance flags before trusting the diff, never
    # relying on this coincidental cancellation alone.
    sector_etf_1y_return_provenance: str = "UNAVAILABLE"
    # Factor 7's "Sind der Sektor und die Branche des Unternehmens eher offensiv oder
    # defensiv?" (course-pdf-34.pdf S4.1.7, 2026-11-01): the fund's own weekly beta
    # against SPY over two years, weekly so that it holds across exchanges.
    sector_etf_market_beta: Optional[float] = None
    sector_etf_market_beta_provenance: str = "UNAVAILABLE"
    spy_1y_return: Optional[float] = None
    spy_1y_return_provenance: str = "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 4 (Key Correlations) rebuild (course-pdf-34.pdf
    # S4.1): "Replace the single CAPM beta with five real point-in-time betas
    # (GDP, M2, CPI, consumer sentiment, 10Y yield), regressed against the
    # sector ETF -- not the individual ticker." Each is a real covariance/
    # variance regression beta of `sector_etf_ticker`'s own real monthly price
    # returns against a real FRED macro series over a trailing window (see
    # src/dal/macro_regime.py::compute_five_sector_macro_betas for the full
    # regression methodology and the window-length engineering-judgment-call
    # citation). Optional + companion provenance, following the established
    # pattern (see peer_median_pe_provenance etc. above) -- "REAL" only when
    # the regression actually had enough real aligned monthly observations;
    # never a fabricated beta when the real series don't cover the window.
    sector_gdp_beta: Optional[float] = None
    sector_gdp_beta_provenance: str = "UNAVAILABLE"
    sector_m2_beta: Optional[float] = None
    sector_m2_beta_provenance: str = "UNAVAILABLE"
    sector_cpi_beta: Optional[float] = None
    sector_cpi_beta_provenance: str = "UNAVAILABLE"
    sector_sentiment_beta: Optional[float] = None
    sector_sentiment_beta_provenance: str = "UNAVAILABLE"
    sector_10y_yield_beta: Optional[float] = None
    sector_10y_yield_beta_provenance: str = "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 4 rebuild -- REAL BUG FIX from independent
    # review of this rebuild's own working tree (not a course citation):
    # the five sector_*_beta fields above are each in their OWN driver's
    # natural units (e.g. a 10Y-yield beta is "per percentage-point of
    # yield move", a GDP beta is "per percentage-point of GDP growth"), so
    # their raw magnitudes are NOT comparable to each other -- averaging
    # them directly (as `evaluate_factor_4_correlations` in macro.py
    # originally did) let whichever driver's independent series happened to
    # have the smallest real variance (10Y-yield and, to a lesser degree,
    # CPI YoY) mechanically dominate the average via Cov/Var's own division,
    # turning F4 into a disguised single-driver score instead of the
    # genuine five-driver blend the spec asks for (verified against 4 real
    # case-study tickers: the real 10Y-yield beta term alone made up
    # 80.8%-91.2% of the summed |beta| across all five real drivers).
    # These five companion fields carry the real Pearson correlation
    # coefficient computed from the exact same real aligned regression data
    # (src/dal/macro_regime.py::compute_beta_and_correlation_from_aligned_
    # series) -- mathematically bounded to [-1, 1] regardless of either
    # series' units, so it IS comparable across drivers. macro.py now
    # averages these (not the raw betas) for F4's score; the raw betas
    # above are unchanged and still reported, per the spec's own literal
    # "five real point-in-time betas" wording. Independently gated
    # provenance (rather than reusing the beta provenance fields) because a
    # real beta and its correlation companion can -- in the rare case the
    # dependent sector-ETF-return series itself has ~zero real variance --
    # genuinely diverge in availability.
    sector_gdp_correlation: Optional[float] = None
    sector_gdp_correlation_provenance: str = "UNAVAILABLE"
    sector_m2_correlation: Optional[float] = None
    sector_m2_correlation_provenance: str = "UNAVAILABLE"
    sector_cpi_correlation: Optional[float] = None
    sector_cpi_correlation_provenance: str = "UNAVAILABLE"
    sector_sentiment_correlation: Optional[float] = None
    sector_sentiment_correlation_provenance: str = "UNAVAILABLE"
    sector_10y_yield_correlation: Optional[float] = None
    sector_10y_yield_correlation_provenance: str = "UNAVAILABLE"
    peer_median_pe: Optional[float] = None
    peer_median_pb: Optional[float] = None
    peer_median_ev_ebitda: Optional[float] = None
    peer_median_ps: Optional[float] = None
    # Fix-Design Phase 3, Factor 11 review fix: peer_median_pe/pb/ev_ebitda/ps
    # above kept their long-standing non-zero pydantic defaults for backward
    # compatibility with existing non-Factor-11 consumers (dossier.py,
    # target_price.py, category_classifier.py all read peer_median_pe
    # directly), but that meant a real peer-median computation and a
    # never-attempted/failed one were silently indistinguishable -- the
    # exact gap that let a sector-taxonomy mismatch (e.g. real yfinance
    # sector "Basic Materials" not matching this codebase's internal
    # "Materials" key) silently present _PEER_MEDIAN_DEFAULTS as if real.
    # These four companion flags follow the same provenance pattern as
    # historical_5y_median_pb/ps/ev_ebitda_provenance directly below:
    # Factor 11's matrix-entry function must check them before trusting the
    # peer_median_X value, exactly as it already does for the own-history axis.
    peer_median_pe_provenance: str = "UNAVAILABLE"
    peer_median_pb_provenance: str = "UNAVAILABLE"
    peer_median_ps_provenance: str = "UNAVAILABLE"
    # The peer set's median P/S by fiscal year ({"2016": 1.4, ...}), each year the median
    # of at least two peers' filed P/S -- the industry's own band for Step 5's "How is
    # the industry's P/S ratio developing?" (SOURCING_PLAN.md 1.5).
    industry_ps_history: Dict[str, float] = Field(default_factory=dict)
    industry_ps_history_provenance: str = "UNAVAILABLE"
    peer_median_ev_ebitda_provenance: str = "UNAVAILABLE"
    # Which peers the P/E median rests on, with each peer's P/E -- the
    # industry list when there is one, else the sector's
    # (data_fetcher._real_peer_medians, 2026-10-07).
    peer_group_basis: str = ""
    # The peers found at the date (peer_discovery.discover), as listings, for
    # the steps that compare the company with them one by one: Factor 18's
    # hedge candidates (2026-10-16). Empty off the analysis path (the screener
    # keeps the hand-made sector lists).
    discovered_peer_listings: List[str] = Field(default_factory=list)
    # Each discovered peer's multiples as measured for the medians, for the
    # report's peer table (DataFetcher.with_discovered_peers, 2026-10-18).
    peer_rows: List[Dict[str, Any]] = Field(default_factory=list)
    peer_rows_provenance: str = "UNAVAILABLE"
    # Each discovered peer's consolidated GAAP operating margin for its latest
    # fiscal year filed by the date, and the company's own on the same basis
    # (data_fetcher._peer_operating_margins, 2026-10-16), for Factor 20's "does
    # the company show better margins than the competition?" (course-pdf-34
    # S4.2.10). One row per company: {"ticker", "fy_end", "margin_pct",
    # "reason"} -- a peer not compared keeps its reason and no margin.
    peer_operating_margins: List[Dict[str, Any]] = Field(default_factory=list)
    peer_operating_margins_provenance: str = "UNAVAILABLE"
    historical_5y_median_pe: Optional[float] = None
    historical_5y_median_pb: Optional[float] = None
    historical_5y_median_ps: Optional[float] = None
    historical_5y_median_ev_ebitda: Optional[float] = None
    # Fix-Design Phase 3, Factor 11: historical_5y_median_pe already had its
    # own real/default distinction (valuation_history_provenance below);
    # pb/ps/ev_ebitda previously had no such flag at all, silently
    # indistinguishable from a real computation -- Factor 11's own-history
    # axis needs to know which. ps/ev_ebitda default to UNAVAILABLE (their
    # values themselves default to None, so an unset provenance can't be
    # mistaken for "real"); pb keeps its long-standing 2.1 default value for
    # backward compatibility with existing non-Factor-11 consumers.
    historical_5y_median_pb_provenance: str = "UNAVAILABLE"
    historical_5y_median_ps_provenance: str = "UNAVAILABLE"
    historical_5y_median_ev_ebitda_provenance: str = "UNAVAILABLE"
    options_implied_volatility: Optional[float] = None
    # No fetch path in this codebase measures implied volatility. The point-in-
    # time path used to write a literal 25.0 for every ticker on every date and
    # the live path did the same. It is None, and this stays "UNAVAILABLE",
    # until a real options-chain source exists.
    options_implied_volatility_provenance: str = "UNAVAILABLE"
    order_backlog_usd: Optional[float] = None
    # Distinguishes a real, measured "this company has no backlog" from
    # "nobody looked". yfinance does not expose contract backlog at all, so the
    # live-fetch path used to hardcode 0.0 -- and that 0.0 was then displayed as
    # positive evidence: LMT's Point 24 defended a 9/10 citing "Order backlog
    # delivery ($0.0B)". A hand-typed case-study figure filled it for six
    # tickers until that table was removed. Since 2026-10-06 it is the SEC
    # filer's remaining performance obligations (ASC 606), point in time
    # (fundamentals_history.fetch_point_in_time_order_backlog); UNAVAILABLE for
    # a filer that tags none.
    order_backlog_provenance: str = "UNAVAILABLE"
    order_backlog_period_end: Optional[str] = None  # the balance-sheet date it stands at
    commodity_spot_price: Optional[float] = None
    commodity_incentive_price: Optional[float] = None
    commodity_cash_cost: Optional[float] = None
    commodity_name: Optional[str] = None
    # Fix-Design Phase 3, Factor 6 (Industry Success Factors) rebuild: these
    # four commodity_* fields above pre-date this rebuild but had no
    # companion provenance flag at all, despite being genuinely fallible
    # (Optional[float] = None whenever no real spot/cash-cost data source
    # exists for this ticker). Follows the established
    # "..._provenance: str" pattern (see peer_median_pe_provenance etc.
    # above) -- Factor 6's real cost-position branch must check this before
    # trusting commodity_spot_price/commodity_cash_cost, exactly as Factor
    # 11's matrix-entry function already does for peer_median_X.
    commodity_cost_data_provenance: str = "UNAVAILABLE"  # always "UNAVAILABLE" today -- covers commodity_cash_cost/commodity_incentive_price, which have no machine-readable source anywhere in this codebase (they were hand-typed for one ticker until that table was removed; see commodity_spot_price_provenance below: the SPOT leg alone is real)
    # Case-study date-correction round (2026-08-22): commodity_spot_price
    # used to come exclusively from the CCJ course fixture -- a frozen
    # 32.50 that did NOT move with as_of_date, so the same spot price was
    # reported for 2019 and 2021 alike. It is now resolved from a real,
    # point-in-time FRED series (macro_regime.
    # fetch_point_in_time_commodity_spot / COMMODITY_SPOT_FRED_SERIES), keyed
    # by the company's real yfinance industry (data_fetcher.py
    # _INDUSTRY_TO_COMMODITY), and is UNAVAILABLE when no real observation
    # exists -- the frozen fixture fallback is gone.
    #
    # Deliberately SEPARATE from commodity_cost_data_provenance above
    # rather than folded into it: the spot leg and the cash-cost/incentive
    # legs now have genuinely different real-data status (spot = real and
    # date-sensitive; cash cost + incentive price = no real source exists,
    # always UNAVAILABLE), and collapsing them into one flag would let
    # a consumer read "the cost data is real" off the back of a real spot
    # price alone.
    commodity_spot_price_provenance: str = "UNAVAILABLE"  # "FRED_REAL" | "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 9 (Government Involvement) rebuild
    # (course-pdf-34.pdf S4.1): replaces the old always-"US" World Bank
    # government-EXPENDITURE driver with the company's own real listing
    # country and a real point-in-time DEBT-to-GDP series for that country.
    # `listing_country` is the ISO-3166 alpha-2 country of the STATED
    # exchange (the MIC in the caller's SYMBOL:MIC listing, src/dal/
    # listings.py). The course says "listing country", not headquarters
    # country. It used to be inferred from a ticker's Yahoo suffix, with an
    # unsuffixed ticker taken to be a US listing; since 2026-09-27 nothing about
    # the listing is inferred. `debt_to_gdp_pct` IS a
    # genuinely fallible real fetch (World Bank GC.DOD.TOTL.GD.ZS has real,
    # honest coverage gaps for some countries -- e.g. Germany has only a
    # single 1990 print in this indicator) and follows the established
    # "..._provenance: str" pattern; Factor 9 must check
    # debt_to_gdp_provenance before trusting debt_to_gdp_pct.
    listing_country: Optional[str] = None
    # The stated listing (src/dal/listings.py): "SYMBOL:MIC", the exchange's ISO
    # 10383 MIC, and the currency that exchange quotes the shares in. Set from
    # the caller's listing, never inferred from a ticker string.
    listing_id: Optional[str] = None
    mic: Optional[str] = None
    trading_currency: Optional[str] = None

    # Homm's `Politik` category (course-pdf-34.pdf S4.1.6), resolved
    # point-in-time in src/dal/policy_momentum.py from the Federal Register and
    # USAspending. Until this existed the only sourced categories were
    # Industrie and Branche, and a measured six-case run had the model
    # answering Politik out of filing text -- the two cases Homm decides on
    # policy (a spine-device maker on US health policy, a defense prime on
    # party control of the budget) were both reasoning-divergent.
    # `policy_momentum_fact` is the formatted line the step consumes; the two
    # scalars are the same numbers for any consumer that wants them typed.
    # UNAVAILABLE is the default and is never replaced by a plausible stand-in:
    # both sources are US-federal, so a non-US issuer keeps the sentinel.
    policy_momentum_fact: Optional[str] = None
    policy_momentum_provenance: str = "UNAVAILABLE"
    # Money flowing into or out of the comparison ETF (sector_etf_ticker) over
    # its latest quarter public on the date, and its rank among the sector and
    # industry ETFs the engine maps -- SEC Form N-PORT (src/dal/fund_flows.py,
    # 2026-10-15). Factor 3 reads it; for an analysis only
    # (DataFetcher.with_fund_flows). The fact says why when it is UNAVAILABLE.
    industry_fund_flow_fact: Optional[str] = None
    industry_fund_flow_pct: Optional[float] = None
    industry_fund_flow_provenance: str = "UNAVAILABLE"
    # For a defence company: world, US, Chinese and Russian military
    # expenditure in the latest year SIPRI had published by the date
    # (macro_regime.military_expenditure_fact, 2026-10-15). Factors 2 and 6.
    military_expenditure_fact: Optional[str] = None
    military_expenditure_provenance: str = "UNAVAILABLE"
    policy_rule_change_pct: Optional[float] = None
    policy_agency_budget_yoy_pct: Optional[float] = None
    debt_to_gdp_pct: Optional[float] = None
    debt_to_gdp_provenance: str = "UNAVAILABLE"
    fx_rate_usd_local: Optional[float] = None
    fx_pair_symbol: Optional[str] = None
    historical_prices_5y: Dict[str, float] = Field(default_factory=dict)
    insider_transactions: List[InsiderTransactionData] = Field(default_factory=list)
    # Provenance of the PRICE record every other market field is built on
    # (current_price, the 52-week range, and the price leg of every multiple):
    # "YAHOO_PRICE_HISTORY" (a real close on or shortly before as_of_date) |
    # "TODAY_ONLY_YFINANCE_QUOTE" (live quote, no as_of_date) | "UNAVAILABLE" (no real
    # price -- current_price and the 52-week range stay None).
    # It used to carry the share-count provenance instead, which is now
    # market_cap_provenance / shares_outstanding_provenance.
    market_data_provenance: str = "UNAVAILABLE"
    valuation_history_provenance: str = "UNAVAILABLE"  # provenance of historical_5y_median_pe specifically


class MacroEconomicData(BaseModel):
    """Macroeconomic data series from FRED, World Bank, and Yale Shiller."""
    gdp_growth_rate: Optional[float] = None
    # Fix-Design Phase 4, Item 1 (Category classification -- AVERAGE_GROWERS
    # growth rule): gdp_growth_rate itself pre-dates this rebuild and was
    # never load-bearing in any real score -- it silently fell back to this
    # static 2.0 default on any real FRED fetch failure with no way to tell
    # "real 2.0 print" from "fabricated fallback" (same class of gap as
    # population_growth_rate before its own Factor 2 rebuild -- see that
    # field's companion provenance comment above). AVERAGE_GROWERS is the
    # first real consumer to make this value load-bearing in a score (its
    # course-cited "growth >= real GDP growth" rule -- see
    # CategoryClassifier._match_average_growers), so it now gets the same
    # "..._provenance: str" companion; consuming code MUST check this before
    # trusting gdp_growth_rate as real.
    gdp_growth_rate_provenance: str = "UNAVAILABLE"  # "REAL" | "UNAVAILABLE"
    fed_funds_rate: Optional[float] = None
    cpi_inflation_rate: Optional[float] = None
    yield_spread_10y_2y: Optional[float] = None
    m2_money_supply_yoy: Optional[float] = None
    # Factor 3 rebuild (2026-09-01): M2 and the policy rate are the real
    # liquidity drivers Homm's "wohin fliesst Geld?" question is about, so they
    # need the same REAL/UNAVAILABLE gate every other scored input has. Without
    # it a consumer cannot tell a real FRED print from the hardcoded 1.5/5.25
    # defaults above, which is precisely the fabrication Rule 1 prohibits.
    m2_money_supply_yoy_provenance: str = "UNAVAILABLE"
    fed_funds_rate_provenance: str = "UNAVAILABLE"
    # This model's fields used to default to plausible readings (cpi 3.0,
    # spread 0.5, VIX 18.5, CAPE 32.0, S&P P/E 24.5, gov. spending 38.5,
    # recession 0.15, ...), and fetch_macro_data copied them into the snapshot
    # whenever a real series came back empty, with nothing marking which fields
    # had been substituted. They are None now; each field below says whether
    # it was measured. "REAL" | "UNAVAILABLE" (CAPE also
    # "STALE_CARRIED_FORWARD", mirroring its z-score).
    cpi_inflation_rate_provenance: str = "UNAVAILABLE"
    yield_spread_10y_2y_provenance: str = "UNAVAILABLE"
    vix_index_provenance: str = "UNAVAILABLE"
    shiller_cape_pe_provenance: str = "UNAVAILABLE"
    # The S&P 500's trailing P/E from Shiller's workbook
    # (macro_regime.get_point_in_time_sp500_trailing_pe): "REAL" |
    # "STALE_CARRIED_FORWARD" | "UNAVAILABLE". Its basis names the price month
    # and the quarters of earnings it sets against each other.
    sp500_pe_ratio_provenance: str = "UNAVAILABLE"
    sp500_pe_basis: Optional[str] = None
    # The credit cycle (Factor 1's "What phase is the credit cycle in?"): bank
    # lending standards, the Baa-Treasury spread and the Chicago Fed financial
    # conditions index, as published on the date; US only
    # (macro_regime.credit_cycle_fact, 2026-10-15).
    credit_cycle_fact: Optional[str] = None
    credit_cycle_provenance: str = "UNAVAILABLE"
    # Factor 1's "Wie entwickeln sich die Profitmargen der Unternehmen?": US
    # corporate profits after tax as a share of GDP, as published on the date
    # (macro_regime.corporate_profit_share_fact, 2026-10-25); US only.
    corporate_profit_fact: Optional[str] = None
    corporate_profit_provenance: str = "UNAVAILABLE"
    # Factor 1's "Wie verhalten sich die Zentralbanken ...?": the FOMC's median
    # projections as published on the date (macro_regime.
    # central_bank_projections_fact, 2026-10-25); US only.
    central_bank_projections_fact: Optional[str] = None
    central_bank_projections_provenance: str = "UNAVAILABLE"
    # The US federal deficit as published on the date -- 12 months of the
    # Monthly Treasury Statement against GDP, and the last fiscal year -- for
    # Factor 9 (macro_regime.fiscal_deficit_fact, 2026-10-15).
    fiscal_deficit_fact: Optional[str] = None
    fiscal_deficit_provenance: str = "UNAVAILABLE"
    # Factor 9's fiscal questions for the listing's country: general government
    # debt and net borrowing (IMF, as published on the date), expense, consumption,
    # taxes, subsidies and private credit (World Bank), each as a path of years
    # (macro_regime.government_finance_fact, 2026-11-01).
    government_finance_fact: Optional[str] = None
    government_finance_provenance: str = "UNAVAILABLE"
    # His leading indicators as two-year paths (macro_regime.leading_indicators_fact)
    # and how far the US market fell within a year from valuations like the date's
    # (market_drawdown_history_fact, engineering judgment), 2026-11-01.
    leading_indicators_fact: Optional[str] = None
    leading_indicators_provenance: str = "UNAVAILABLE"
    # The issuer's home country where it differs from the listing's
    # (HOMM_HOME_COUNTRY, user decision 2026-11-14 "both"): the business address on
    # its own latest SEC filing by the date (src/dal/home_country.py), and Factor 1,
    # 8 and 9's readings of that economy, keyed by step (macro_regime.home_country_facts).
    home_country: Optional[str] = None
    home_country_basis: str = ""
    home_country_facts: Dict[str, str] = Field(default_factory=dict)
    # The US economy as the global reference beside a listing outside it, Factor 1
    # and 8's lines (HOMM_US_AS_GLOBAL, 2026-11-25; macro_regime.global_reference_facts).
    global_reference_facts: Dict[str, str] = Field(default_factory=dict)
    market_drawdown_history_fact: Optional[str] = None
    market_drawdown_history_provenance: str = "UNAVAILABLE"
    # Where the snapshot's FRED series were read from (2026-10-14): as they had
    # been published on the date (ALFRED), or today's file under the period-end
    # rule where ALFRED has no vintage of a series on that day
    # (macro_regime.fred_series_as_of). {series id: basis}.
    fred_series_basis: Dict[str, str] = Field(default_factory=dict)
    recession_probability_provenance: str = "UNAVAILABLE"
    # World Bank GC.XPN.TOTL.GD.ZS for the listing country, point in time
    # (it used to be the latest US print whatever the date, 38.5 on failure).
    gov_expenditure_provenance: str = "UNAVAILABLE"
    vix_index: Optional[float] = None
    shiller_cape_pe: Optional[float] = None
    sp500_pe_ratio: Optional[float] = None
    population_growth_rate: Optional[float] = None
    # Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild --
    # RULE-6 FINDING (fixed inline, in F2's own change path): this field was
    # previously fetched with `fetch_world_bank_population_growth("US")`
    # called with NO as_of_date, so a backtest for e.g. 2018 silently got
    # 2026's live World Bank print instead of a real 2018-point-in-time
    # value -- a genuine look-ahead-bias bug, and it also had no companion
    # provenance flag despite being able to genuinely fail (network error ->
    # silent hardcoded 0.55 with no signal that it wasn't real). Both are
    # fixed together: `fetch_macro_data` now resolves this field
    # point-in-time via the same real World Bank series-with-history
    # machinery added for the other three F2 demand-driver fields below (see
    # src/dal/macro_regime.py), and reports honest provenance here.
    population_growth_provenance: str = "UNAVAILABLE"
    gov_expenditure_pct_gdp: Optional[float] = None
    commodity_index_yoy: Optional[float] = None
    recession_probability: Optional[float] = None
    historical_yield_curve: Dict[str, float] = Field(default_factory=dict)
    historical_cpi: Dict[str, float] = Field(default_factory=dict)
    historical_fed_funds: Dict[str, float] = Field(default_factory=dict)
    # Fix-Design Phase 3, Factor 1 (Sector Wind) rebuild: real point-in-time
    # macro-cycle-phase classification (src/dal/macro_regime.py) surfaced onto
    # the model so Factor 1 can consume it without re-deriving a second
    # regime classifier. "UNKNOWN" (never a fabricated specific phase) plus
    # its own provenance flag follows the established provenance pattern
    # (see peer_median_pe_provenance etc. above) -- Factor 1 must check
    # regime_provenance before trusting `regime`.
    regime: Optional[str] = None
    regime_provenance: str = "UNAVAILABLE"
    regime_rationale: Optional[str] = None
    # Real FRED series the course names (course-pdf-34.pdf S.9, F1 question
    # list: "Wie entwickeln sich die Inventare der Unternehmen?" / "Wie
    # entwickelt sich die Konsumentenerwartung?") that Factor 1 previously
    # lacked entirely. Optional + companion provenance (never fabricated
    # when the real FRED series has no observation on/before as_of_date).
    business_inventory_yoy: Optional[float] = None
    business_inventory_provenance: str = "UNAVAILABLE"
    consumer_sentiment_index: Optional[float] = None
    consumer_sentiment_provenance: str = "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 2 (Demographics of the Market) rebuild
    # (course-pdf-34.pdf S4.1): real sector-to-end-market demand-driver
    # signals, replacing the old hardcoded-US-only population growth used
    # for every ticker regardless of sector. Each is Optional + has its own
    # provenance (never fabricated when the real series has no observation
    # on/before as_of_date) -- see macro.py's Factor 2 docstring for the
    # full course citation and the sector-dispatch logic that consumes these.
    elderly_population_growth_yoy: Optional[float] = None  # World Bank SP.POP.65UP.TO (US), real YoY growth of the 65+ cohort -- healthcare driver
    elderly_population_growth_provenance: str = "UNAVAILABLE"
    internet_penetration_yoy_pp: Optional[float] = None  # World Bank IT.NET.USER.ZS (WORLD aggregate), real YoY percentage-point change -- tech driver
    internet_penetration_provenance: str = "UNAVAILABLE"
    defense_spending_yoy: Optional[float] = None  # FRED FDEFX (US), real YoY growth of federal defense consumption expenditures -- defense driver
    defense_spending_provenance: str = "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 5 (Key Bandranges & Mean Reversion) rebuild
    # (course-pdf-34.pdf S4.1, "Corrected finding #4"): real market-wide
    # valuation-composite inputs, each with its own real z-score vs its own
    # real historical mean (the course's own stated "+/-1-standard-deviation"
    # methodology) plus a companion provenance flag (established pattern --
    # see peer_median_pe_provenance-style fields above). See
    # evaluate_factor_5_bandranges (src/workflows/macro/) for the
    # combination/scoring logic and src/dal/macro_regime.py for the real
    # sourcing of each input. DELIBERATELY company-independent: identical
    # for every ticker scored on the same as_of_date -- Factor 5 no longer
    # reads anything off TickerMarketData at all (the old per-stock P/B
    # branch was deleted, not repaired; per-company P/B lives in Factor 11).
    shiller_cape_zscore: Optional[float] = None  # real z-score of shiller_cape_pe vs its own real 1871-present historical mean/std
    shiller_cape_zscore_provenance: str = "UNAVAILABLE"
    q_ratio: Optional[float] = None  # real Tobin's Q approximation (FRED Flow-of-Funds nonfinancial corporate equities market value / net worth at replacement cost)
    q_ratio_provenance: str = "UNAVAILABLE"
    q_ratio_zscore: Optional[float] = None
    q_ratio_zscore_provenance: str = "UNAVAILABLE"
    buffett_ratio_pct: Optional[float] = None  # US nonfinancial corporate equities at market value (Z1, NCBEILQ027S) as % of nominal GDP (GDP), as published (macro_regime, BUFFETT-RATIO; since 2026-10-25)
    buffett_ratio_provenance: str = "UNAVAILABLE"
    buffett_ratio_zscore: Optional[float] = None
    buffett_ratio_zscore_provenance: str = "UNAVAILABLE"
    # The S&P 500 dividend yield (percent, Shiller's D / P) and its z-score
    # against the 30 years before the date -- Homm's own band and window,
    # course-pdf-28.pdf pp.37-38 (macro_regime, SOURCING_PLAN.md 1.5).
    sp500_dividend_yield_pct: Optional[float] = None
    sp500_dividend_yield_zscore: Optional[float] = None
    sp500_dividend_yield_zscore_provenance: str = "UNAVAILABLE"
    fed_funds_zscore: Optional[float] = None  # real z-score of fed_funds_rate vs its own real 1954-present historical mean/std -- the course's own literal "Fed funds vs. its own band" input
    fed_funds_zscore_provenance: str = "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 8 (Global Cost Trends) rebuild
    # (course-pdf-34.pdf S4.1): `commodity_index_yoy` above pre-dates this
    # rebuild but has never had a companion provenance flag -- it silently
    # fell back to its then static 4.2 pydantic default (now None) via
    # `data_fetcher.py::fetch_macro_data`'s `_field()` helper whenever the
    # real FRED PPIACO fetch fails, indistinguishable from a real 4.2%
    # print. Factor 8 is the first real consumer of this field (it was
    # otherwise fetched but never wired to any factor -- see this round's
    # own report for the "mis-wired to Factor 6" spec note, found stale
    # post-F6-rebuild), so it now needs the same "..._provenance: str"
    # companion pattern as every other genuinely-fallible real field in this
    # file (rule 4) -- consuming code must check this before trusting the
    # numeric field.
    commodity_index_yoy_provenance: str = "UNAVAILABLE"
    # Real wage-index YoY of the listing's country (eci_series_id) -- Factor 8's real
    # "labour" cost term (course-pdf-34.pdf S4.1). Optional + companion
    # provenance, same established pattern (never fabricated when the real
    # series has no observation on/before as_of_date).
    eci_yoy: Optional[float] = None
    eci_yoy_provenance: str = "UNAVAILABLE"
    # The FRED series that wage figure was read from: the wage index of the
    # listing's country (macro_regime.FRED_SERIES_IDS_BY_COUNTRY) -- ECIALLCIV
    # for the US, DEUHOUREAQISMEI for Germany -- or None where that country
    # publishes none in the table (2026-10-25; it used to be the US ECI for all).
    eci_series_id: Optional[str] = None
    # The consumer-confidence series read (UMCSENT for the US; the OECD's
    # CSCICP03 index, 100 = its long-run average, elsewhere), 2026-10-25.
    consumer_sentiment_series_id: Optional[str] = None
    # The policy-rate series `fed_funds_change_yoy` was read from (FEDFUNDS for
    # the US, ECBDFR for Germany): Factor 8 used to call it FEDFUNDS for all.
    fed_funds_series_id: Optional[str] = None
    # Real YoY change (absolute percentage points) in the Fed funds rate --
    # Factor 8's real "financing" rate-change term (course-pdf-34.pdf S4.1:
    # "financing via rate change x the company's own real leverage").
    # Optional + companion provenance, same established pattern.
    fed_funds_change_yoy: Optional[float] = None
    fed_funds_change_yoy_provenance: str = "UNAVAILABLE"
    # Fix-Design Phase 3, Factor 10 (Ideology & Leadership / ESG) rebuild
    # (course-pdf-34.pdf S4.1): real carbon-price and green-subsidy-proxy
    # trend series, replacing the old bare hardcoded "6" and its fabricated
    # Yahoo-ESG-feed citation (see evaluate_factor_10_ideology_esg's own
    # docstring in src/workflows/macro/ for the full citation, including
    # the spec's own verbatim judgment-call quote). Both Optional +
    # companion provenance (established "..._provenance: str" pattern,
    # rule 4 -- never fabricated when the real series has no observation
    # on/before as_of_date). DELIBERATELY company-independent (identical for
    # every ticker scored on the same as_of_date, same as Factor 5's real
    # valuation-composite inputs above) -- Factor 10's per-company
    # differentiation comes from the separate hand-built industry
    # exposure-tier lookup in macro.py, not from these two macro-level series.
    carbon_price_yoy_pct: Optional[float] = None  # real YoY %% change in the KraneShares Global Carbon ETF (KRBN close), a real market-traded proxy for global carbon-allowance prices (EU ETS/UK ETS/California/RGGI) -- see src/dal/macro_regime.py::get_point_in_time_carbon_price_yoy
    carbon_price_provenance: str = "UNAVAILABLE"
    green_subsidy_proxy_yoy: Optional[float] = None  # real YoY %% growth in FRED TLPWRCONS (Total Construction Spending: Power) -- an honestly-disclosed ENGINEERING JUDGMENT proxy for green-energy investment/subsidy trend, not literal subsidy dollars -- see src/dal/macro_regime.py::get_point_in_time_green_subsidy_proxy_yoy
    green_subsidy_proxy_provenance: str = "UNAVAILABLE"


class FinancialStatementData(BaseModel):
    """Key balance sheet, income statement, cash flow, and forensic items."""
    total_revenue: Optional[float] = None
    gross_profit: Optional[float] = None
    # RULE-6 finding, Fix-Design Phase 3 Factor 8 (Cost Trends) rebuild:
    # gross_profit (XBRL concept "GrossProfit") silently defaulted to 0.0 --
    # not None -- in both real fetch paths (fetch_point_in_time_financials_xbrl
    # / _yfinance in src/dal/fundamentals_history.py) whenever a filer simply
    # doesn't tag the concept, indistinguishable from a real, genuinely-zero
    # gross profit. This was harmless while nothing numerically consumed
    # gross_profit/gross_margin_pct beyond display, but Factor 8's real
    # cost-structure-exposure weighting (`_f8_cost_structure_weights` in
    # src/workflows/macro/) is the first place to build a materials/labour
    # weight mix directly from gross_margin_pct (which itself derives from
    # gross_profit) -- a silent 0.0 there previously would have skewed the
    # weight mix toward materials=100% for a filer this XBRL tag simply
    # missed, not a real all-COGS cost structure. Same class of gap already
    # tracked for capex (open_capex_xbrl_alias_gap.md) and EV debt/cash
    # (open_ev_debt_cash_zero_vs_none_gap.md); companion field follows the
    # same "..._provenance: str" pattern as research_and_development_provenance
    # above. Governs gross_margin_pct too, since both are derived together
    # from the same single gross_profit fetch in both real fetch paths.
    gross_profit_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"
    operating_income: Optional[float] = None
    # Why operating income is None in a statement that was read (2026-11-13). Some
    # filers state no operating-income line (an income statement that goes from
    # costs straight to pre-tax income); their statements used to be dropped
    # whole. Operating income, EBIT, EBITDA, the operating margin and ROIC are
    # then None; empty when operating income was read.
    operating_income_basis: str = ""
    net_income: Optional[float] = None
    operating_cash_flow: Optional[float] = None
    free_cash_flow: Optional[float] = None
    total_assets: Optional[float] = None
    total_liabilities: Optional[float] = None
    # Fix-Design Phase 6 (open_total_liabilities_gap.md, user-decided fix
    # approach): total_liabilities used to silently fabricate `assets * 0.5`
    # whenever no bare us-gaap:Liabilities XBRL tag existed (real filers
    # confirmed affected: WMT, CCJ, AAL, AAON, ABBV). Now tries a real
    # yfinance balance-sheet cross-source before giving up -- this provenance
    # flag distinguishes which real source (if any) the value came from,
    # since neither fetch path can ever produce a fabricated guess anymore.
    # UPDATE (partial-degrade refinement, same session): a total failure no
    # longer bails out the whole snapshot -- see the "PARTIAL DEGRADE"
    # comment in fetch_point_in_time_financials_xbrl/_yfinance in
    # fundamentals_history.py. Real revenue/assets/operating_income/margins
    # stay populated; only this field (and its dependents roic_pct,
    # cfroi_pct, debt_to_equity_ratio -- see their own "..._provenance"
    # comments below) go honestly to their pydantic defaults. So
    # total_liabilities==0.0 here only ever means "this pydantic default was
    # never overwritten," never "confirmed real zero liabilities" -- check
    # provenance, not the bare float, before trusting this field.
    total_liabilities_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    total_debt: Optional[float] = None
    # Fix-Design Phase 6 (open_ev_debt_cash_zero_vs_none_gap.md): total_debt
    # used to silently default to 0.0 (real zero indistinguishable from
    # "LongTermDebt*/ShortTermBorrowings/DebtCurrent concepts simply aren't
    # tagged"), understating EV/EBITDA and roic_pct/debt_to_equity_ratio for
    # coverage-gap filers (confirmed live: CCJ, an IFRS 40-F filer, tags
    # NEITHER debt concept at all for its 2021-08-11 case-study date). Both
    # real fetch paths now try a real yfinance cross-source before giving
    # up, same pattern as total_liabilities_provenance above.
    # How it is composed (2026-11-13, fundamentals_history._compose_debt): every
    # part at one balance-sheet date, each by what its tag is; finance leases
    # count as debt (user decision 2026-11-13), operating leases do not. A part
    # not tagged is never read as zero -- the judgment call that once read an
    # untagged short-term component as a real zero was retired on 2026-09-27,
    # and the last such reading (a missing current part beside a tagged one)
    # on 2026-11-13.
    total_debt_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    cash_and_equivalents: Optional[float] = None
    # Same rationale as total_debt_provenance above, but WITHOUT that
    # judgment call: a real operating company essentially never holds
    # exactly $0.00 cash, so an untagged CashAndCashEquivalentsAtCarryingValue
    # concept is treated the same way total_liabilities is -- almost always
    # "untagged," not "real zero" -- and always goes through the
    # cross-source rescue before falling back to honest UNAVAILABLE.
    cash_and_equivalents_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    capital_expenditures: Optional[float] = None
    research_and_development: Optional[float] = None
    # Fix-Design Phase 3, Factor 6 (Industry Success Factors) rebuild:
    # research_and_development above pre-dates this rebuild but was NEVER
    # actually populated by either real point-in-time fetch path
    # (fetch_point_in_time_financials_xbrl/_yfinance in
    # src/dal/fundamentals_history.py) -- it silently stayed at its then 0.0
    # pydantic default (now None) for every real ticker on earth, indistinguishable
    # from a real, genuinely-zero R&D spend. Factor 6's non-resource-sector
    # "R&D intensity" barrier-to-entry proxy needs to tell those two cases
    # apart, so this gets the same "..._provenance: str" companion pattern
    # as every other genuinely-fallible real-computed field in this file.
    research_and_development_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"
    stock_based_compensation: Optional[float] = None
    interest_expense: Optional[float] = None
    # RULE-6 finding, Fix-Design Phase 3 Factor 8 (Cost Trends) rebuild:
    # same "0.0 vs genuinely unavailable" gap as gross_profit_provenance
    # above -- interest_expense's real XBRL alias list is narrow
    # (InterestExpense/InterestExpenseDebt) and silently defaulted to 0.0
    # (not None) in both real fetch paths whenever a filer's tag isn't
    # covered. Factor 8's real financing-exposure weight
    # (interest_expense/revenue in `_f8_cost_structure_weights`) is the
    # first numeric consumer of this field; a silent 0.0 there previously
    # would have zeroed out the financing weight for a real, non-zero-debt
    # company this XBRL extraction simply couldn't see.
    interest_expense_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"
    total_dividends_paid: Optional[float] = None
    # Fix-Design Phase 6 (open_dividend_coverage_data_gaps.md): this field
    # was previously dead code -- defined but never populated by either
    # real fetch path, silently zeroing out CategoryClassifier._match_
    # zinssubstitute's FCF Dividend Coverage criterion (35 of 100 points)
    # for every real dividend/distribution payer. Now populated from real
    # PaymentsOfDividends/PaymentsOfDividendsCommonStock/
    # DistributionMadeToLimitedPartnerCashDistributionsPaid XBRL facts (the
    # last is an MLP/partnership-unit alias -- see
    # _XBRL_CONCEPT_MAP["dividends_paid"]'s own comment in
    # fundamentals_history.py, including why a second candidate MLP alias,
    # PartnersCapitalAccountDistributions, was tried and then deliberately
    # excluded after live-confirmed real-world harm). 0.0 (never a
    # fabricated non-zero guess) when this filer/date has no real fact
    # under any alias -- check the provenance field, not the bare float,
    # before trusting this field. This criterion is gated on this field's
    # own provenance in category_classifier.py's _match_zinssubstitute.
    total_dividends_paid_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"
    retained_earnings: Optional[float] = None
    working_capital: Optional[float] = None
    # Securities held beside cash, at the cash's date (2026-10-17); None when
    # the filer tags none at that date.
    short_term_investments: Optional[float] = None
    short_term_investments_provenance: str = "UNAVAILABLE"
    # The year's amortization of acquired intangible assets, the part of D&A
    # no capex replaces (2026-10-17); None when untagged.
    amortization_of_intangibles: Optional[float] = None
    amortization_of_intangibles_provenance: str = "UNAVAILABLE"
    # Current assets less cash and short-term investments, less current
    # liabilities other than debt due within a year (2026-10-17): the working
    # capital a DCF projects. working_capital above keeps cash and debt in.
    operating_working_capital: Optional[float] = None
    operating_working_capital_provenance: str = "UNAVAILABLE"
    operating_working_capital_basis: str = ""  # how it was built, or why it is None
    # The rest of the bridge from enterprise value to equity (2026-11-13), each
    # at its own balance-sheet date, None where untagged. Non-current marketable
    # securities are liquid by course-pdf-11 p.14's definition ("dass sich die
    # Vermögenswerte schnell in Cash umwandeln lassen"), whatever their
    # maturity; preferred stock and noncontrolling interests are claims ahead of
    # common equity (p.39: equity is what the enterprise is worth less the
    # claims of the providers of other capital).
    noncurrent_marketable_securities: Optional[float] = None
    noncurrent_marketable_securities_provenance: str = "UNAVAILABLE"
    preferred_stock: Optional[float] = None
    preferred_stock_provenance: str = "UNAVAILABLE"
    noncontrolling_interest: Optional[float] = None
    noncontrolling_interest_provenance: str = "UNAVAILABLE"
    ebit: Optional[float] = None
    ebitda: Optional[float] = None
    # How EBITDA's D&A was read where it was not the year's combined D&A tag (2026-11-13); empty otherwise.
    ebitda_basis: str = ""
    net_fixed_assets: Optional[float] = None
    # Declared since the Greenblatt screen was written and, until the transfer
    # audit's Phase 4, assigned by nothing: every company carried the 0.0
    # default, so Point 23's return-on-capital denominator was net working
    # capital alone. Greenblatt's capital employed is net working capital PLUS
    # net fixed assets, so ROC was overstated for every filer with real PP&E.
    net_fixed_assets_provenance: str = "UNAVAILABLE"
    roic_pct: Optional[float] = None
    # Fix-Design Phase 6 (open_total_liabilities_gap.md, partial-degrade
    # refinement): roic_pct has no independent computation path when
    # total_liabilities can't be resolved from any real source (it needs
    # equity = assets - liabilities), unlike gross_profit/interest_expense/
    # beneish_m_score/etc which each already have their own "..._provenance"
    # companion. Both real point-in-time fetch paths in
    # src/dal/fundamentals_history.py set this to "SEC_EDGAR_XBRL"/
    # "YFINANCE_FALLBACK" whenever a real equity figure was available to
    # compute roic_pct from, and "UNAVAILABLE" (roic_pct None) otherwise -- never a fabricated placeholder ROIC.
    # category_classifier.py's "Chronic Negative ROIC-WACC Spread" criterion
    # gates on this field specifically (a real per-field check) rather than
    # only the coarser fundamentals_data_provenance flag, so a genuinely
    # unavailable ROIC can no longer misread as a real, chronic negative
    # economic spread. KNOWN, DELIBERATELY DEFERRED GAP: several other
    # consumers (step1_classifier.py, dossier.py, screener_engine.py,
    # forensic_auditor.py, screening/screener.py) read roic_pct directly
    # with no provenance check at all -- a pre-existing gap (the same is
    # already true today for a fully-unavailable snapshot's roic_pct=0.0
    # default), not introduced by this fix, just now reachable for a
    # slightly wider set of tickers/dates. Separately tracked, not blocking.
    # FURTHER UPDATE (open_ev_debt_cash_zero_vs_none_gap.md): invested_capital
    # = total_debt + equity - cash, so roic_pct also numerically depends on
    # total_debt/cash_and_equivalents, not just equity -- this field now
    # reflects the combined provenance of all three inputs (see
    # _combine_provenance in fundamentals_history.py). ADVERSARIAL-REVIEW
    # FIX (same item): both real fetch paths originally still gated the
    # roic_pct COMPUTATION on `equity is not None` alone, even after this
    # field's own provenance was correctly widened above -- so whenever
    # total_liabilities resolved but total_debt/cash didn't, roic_pct came
    # out as a real, non-zero, plausible-looking number (invested_capital
    # silently computed from total_debt/cash's own already-collapsed 0.0
    # placeholders) while THIS field correctly said UNAVAILABLE, breaking
    # the "never a fabricated placeholder ROIC" promise two paragraphs
    # above. Fixed: the roic_pct computation itself now gates on this
    # field's own combined value (`if roic_pct_provenance !=
    # PROVENANCE_UNAVAILABLE`) instead of `equity is not None` alone, so
    # roic_pct==0.0 is now guaranteed whenever roic_pct_provenance ==
    # "UNAVAILABLE" -- restoring the invariant the KNOWN-DEFERRED-GAP note
    # above depends on (those unguarded consumers are only safe to defer
    # because roic_pct==0.0 is a harmless default, never a real-looking
    # wrong number).
    roic_pct_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    wacc_pct: Optional[float] = None
    # How the WACC was built, in one line (fundamentals_history.
    # estimate_point_in_time_wacc_detail): the risk-free rate, beta, the
    # measured market risk premium, the cost of debt and the weights.
    wacc_basis: str = ""
    # Why there is no WACC, when there is none (2026-10-16; the report could
    # say only "UNAVAILABLE" before): the first input the estimate lacked.
    wacc_unavailable_reason: str = ""
    # The business segments as the latest annual report's XBRL tags them
    # (src/dal/sec_segments.py, 2026-10-07): the segments' total operating
    # profit in the filer's reporting currency, and one line with each
    # segment, the year before's total and the consolidated figure beside it.
    # A company's outlook is often stated for its segments, whose margin is
    # not the consolidated one.
    segment_operating_profit: Optional[float] = None
    segment_operating_profit_provenance: str = "UNAVAILABLE"  # "SEC_XBRL_FILING" | "UNAVAILABLE"
    segment_results_basis: str = ""
    # None unless estimated (it used to default to 8.0). A real WACC here is a CAPM estimate
    # (fundamentals_history.estimate_point_in_time_wacc) from a real
    # point-in-time beta, real total debt and a real equity weight; it used to
    # be computed from a literal beta of 1.0 whenever the regression failed,
    # and with total assets standing in for equity when liabilities were
    # unknown. "CAPM_MARKET_WEIGHTS" (equity weight = price x SEC share count)
    # | "UNAVAILABLE" (book equity no longer stands in for a missing market
    # equity weight).
    wacc_pct_provenance: str = "UNAVAILABLE"
    cfroi_pct: Optional[float] = None
    # Same rationale and same known-deferred-consumer-gap as
    # roic_pct_provenance above -- cfroi_pct's own invested_capital fallback
    # path (used only when this filer's current-liabilities XBRL/yfinance
    # concept isn't populated for this date) shares roic_pct's dependency on
    # a real equity figure; cfroi_pct's primary path (Capital Employed =
    # Total Assets - Current Liabilities) does NOT depend on equity/
    # liabilities at all and stays real whenever cur_liab itself is real.
    cfroi_pct_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    operating_margin_pct: Optional[float] = None
    gross_margin_pct: Optional[float] = None
    debt_to_equity_ratio: Optional[float] = None
    # RULE-6 finding, Fix-Design Phase 3 Factor 8 (Cost Trends) rebuild,
    # round 2: same "0.0 vs genuinely unavailable" gap already closed above
    # for gross_profit_provenance/interest_expense_provenance, just missed
    # for this third field feeding the same F8 computation. Both real
    # point-in-time fetch paths (fetch_point_in_time_financials_xbrl /
    # _yfinance in src/dal/fundamentals_history.py) always derive a real
    # debt_to_equity_ratio and set this to "SEC_EDGAR_XBRL" /
    # "YFINANCE_FALLBACK" accordingly -- UPDATE (Fix-Design Phase 6,
    # open_total_liabilities_gap.md partial-degrade refinement): this is no
    # longer unconditional. When total_liabilities can't be resolved from
    # any real source, equity can't be honestly computed either, so
    # debt_to_equity_ratio is None with this field set to "UNAVAILABLE" -- see total_liabilities_provenance
    # and roic_pct_provenance's own comments for the full rationale. FURTHER
    # UPDATE (open_ev_debt_cash_zero_vs_none_gap.md): debt_to_equity_ratio =
    # total_debt / equity also numerically depends on total_debt, so this
    # field now reflects the combined provenance of BOTH total_liabilities
    # (via equity) and total_debt -- see _combine_provenance in
    # fundamentals_history.py. A snapshot with no real fundamentals never
    # sets this field, so it correctly stays at the "UNAVAILABLE"
    # default -- honestly distinguishing "no real leverage signal" from a
    # real, genuinely-zero-debt company, instead of silently reading as
    # real leverage=0.0. `_f8_gather_raw_terms` in src/workflows/macro/
    # gates the financing term on this field's own provenance rather than
    # only the coarse aggregate `fundamentals_data_provenance` flag.
    # FURTHER UPDATE (open_negative_equity_debt_ratio_gap.md): a real
    # negative-equity filer (real total_liabilities > real total_assets, e.g.
    # CVNA circa 2022) has no meaningful debt-to-equity ratio. It used to get
    # an out-of-band sentinel ratio (and, before that, equity floored at 1.0);
    # since 2026-09-26 debt_to_equity_ratio is None with THIS field set to
    # "NEGATIVE_EQUITY_REAL" -- a real, distinct signal (extreme leverage
    # distress) that consumers read from the provenance, never conflated with
    # "no real data" (UNAVAILABLE).
    debt_to_equity_ratio_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "NEGATIVE_EQUITY_REAL" | "UNAVAILABLE"
    cash_to_debt_ratio: Optional[float] = None
    # Fix-Design Phase 6 (open_ev_debt_cash_zero_vs_none_gap.md): companion
    # provenance for cash_to_debt_ratio = cash_and_equivalents / total_debt,
    # following the same "..._provenance" pattern as debt_to_equity_ratio
    # above -- UNAVAILABLE (never a fabricated ratio) when either
    # cash_and_equivalents or total_debt couldn't be resolved from any real
    # source (see _combine_provenance in fundamentals_history.py).
    cash_to_debt_ratio_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "YFINANCE_FALLBACK_CROSS_SOURCE" | "UNAVAILABLE"
    current_ratio: Optional[float] = None
    # current_ratio is None unless a fetcher measured it (it used to default to
    # 1.5). Consumers that show it to the model check this first.
    current_ratio_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"
    asset_turnover: Optional[float] = None
    forward_eps_growth_3yr: Optional[float] = None
    # Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md,
    # user-decided design): this field previously stayed at its flat 0.10
    # pydantic default for EVERY real point-in-time-fetched ticker (neither
    # real fetch path ever set it), silently feeding a fake-looking-real
    # "10% profit growth" into AVERAGE_GROWERS' real-GDP comparison and
    # WACHSTUMSWERTE's PEG denominator. A genuine forward-looking analyst
    # consensus estimate isn't available from any free data source this
    # project uses (SEC XBRL is filed actuals, not forecasts; yfinance's
    # forward-looking fields are always TODAY's consensus, not point-in-time
    # historical) -- so this is now a REAL, honestly-labeled TRAILING
    # 3-year EPS CAGR proxy (fundamentals_history.compute_point_in_time_
    # trailing_eps_growth_3yr), computed from genuine historical XBRL/
    # yfinance EPS data as of the real as_of_date, NOT a genuine forward
    # estimate. Never trust this value without checking
    # forward_eps_growth_3yr_provenance != "UNAVAILABLE" first -- and even
    # when available, remember it answers "how has this company grown
    # recently," not "what do analysts expect it to grow," a real,
    # documented approximation gap the user explicitly accepted.
    forward_eps_growth_3yr_provenance: str = "UNAVAILABLE"  # "TRAILING_PROXY_NOT_FORWARD_CONSENSUS" | "UNAVAILABLE"
    # What the trailing rate is measured from: the annual EPS filed by the date
    # (reporting currency, last five fiscal years), and -- when the rate's base
    # year is an outlier against both neighbours -- why it measures a one-off
    # rebound or fall rather than growth (fundamentals_history.
    # trailing_eps_growth_detail, 2026-10-06).
    annual_eps_history: Dict[str, float] = Field(default_factory=dict)
    eps_growth_3yr_base_note: Optional[str] = None
    # Fix-Design Phase 4, Item 4: real YoY revenue growth (%, e.g. 18.4 for
    # 18.4%), companion "..._provenance" field per the established pattern
    # (see gross_profit_provenance above). This is WACHSTUMSWERTE's own real
    # growth metric (course-pdf-32.pdf S3: revenue growth >= 15%/yr) --
    # deliberately a DIFFERENT metric from forward_eps_growth_3yr above,
    # which is AVERAGE_GROWERS' profit-growth metric (course-pdf-32.pdf S3:
    # growth >= real GDP growth). See fundamentals_history.
    # compute_point_in_time_revenue_growth for the real computation and
    # CategoryClassifier._match_wachstumswerte for the consumer. 0.0 here is
    # the pydantic default ONLY -- never trust it without first checking
    # revenue_growth_yoy_pct_provenance != "UNAVAILABLE".
    revenue_growth_yoy_pct: Optional[float] = None
    revenue_growth_yoy_pct_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"
    beneish_m_score: Optional[float] = None
    beneish_m_score_provenance: str = "UNAVAILABLE"  # "REAL_8_VARIABLE" | "UNAVAILABLE" (the 7-variable no-SG&A variant is gone: it was the formula at SGAI = 0) -- Fix-Design Phase 3, Factor 19: distinguishes a genuinely computed score from the neutral default (never treat -2.45 as if it were computed)
    non_gaap_addbacks_pct: Optional[float] = None
    off_balance_sheet_debt: Optional[float] = None
    historical_10y_operating_margin_median: Optional[float] = None
    historical_10y_gross_margin_median: Optional[float] = None
    historical_operating_margin_series: Dict[str, float] = Field(
        default_factory=dict,
        description="Real per-fiscal-year operating margin history (date -> pct), point-in-time filtered to periods before the report's as_of_date. Fix-Design Phase 3, Factor 20's real level/cycle-position rebuild. Empty when no real series is available -- never fabricated.",
    )
    historical_fcf_margin_series: Dict[str, float] = Field(
        default_factory=dict,
        description="Real per-fiscal-year free-cash-flow margin history ((OperatingCashFlow-Capex)/Revenue*100, date -> pct), point-in-time filtered. Fix-Design Phase 3, Factor 17 rebuild's real 'cash-flow predictability' pillar (course's Sec 4.2.7 Buffett ownership test -- see evaluate_factor_17_whole_company_durability's docstring). Empty when no real series is available -- never fabricated.",
    )
    historical_fcf_margin_series_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE" -- companion provenance flag (see beneish_m_score_provenance for the established pattern); consuming code must check this before trusting the series, since an empty dict alone can't distinguish "never attempted" from "attempted, no real data".
    historical_gross_margin_series: Dict[str, float] = Field(
        default_factory=dict,
        description="Real per-fiscal-year gross margin history (date -> pct), point-in-time filtered to periods before the report's as_of_date. Fix-Design Phase 3, Factor 6's real 'gross-margin percentile within own real historical range' barrier-to-entry proxy (course-pdf-34.pdf S4.1) -- mirrors historical_operating_margin_series's Factor 20 precedent. Empty when no real series is available -- never fabricated.",
    )
    historical_gross_margin_series_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE" -- companion provenance flag, same pattern as historical_fcf_margin_series_provenance.
    # Fix-Design Phase 4, Item 6: real per-fiscal-year total debt (LT+ST,
    # summed) history, keyed by real filed period-end date -- e.g.
    # {"2019-09-28": 1.2e9, ...}. Built for WERTZERSTOERER's real
    # "trend-through-cycle" behavioral diagnostic (course-pdf-32.pdf S3-4:
    # rising debt + falling margins DURING a real economic upcycle is the
    # course's definitive Value-Destroyer signal, not a single point-in-time
    # debt-level snapshot). Direct sibling of historical_operating_margin_series
    # / historical_gross_margin_series above -- same real SEC EDGAR XBRL
    # annual-cadence construction (see compute_total_debt_history_series in
    # src/dal/fundamentals_history.py), just the balance-sheet LongTermDebt*/
    # ShortTermBorrowings* concepts instead of an income-statement ratio.
    # Empty dict when no real series is available -- never fabricated.
    historical_total_debt_series: Dict[str, float] = Field(
        default_factory=dict,
        description="Real per-fiscal-year total debt (LT+ST) history (date -> $), point-in-time filtered to periods before the report's as_of_date. Fix-Design Phase 4, Item 6's real WERTZERSTOERER trend-through-cycle diagnostic. Empty when no real series is available -- never fabricated.",
    )
    historical_total_debt_series_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE" -- companion provenance flag, same pattern as historical_fcf_margin_series_provenance; consuming code (CategoryClassifier._match_wertzerstoerer) must check this before trusting historical_total_debt_series, since an empty dict alone can't distinguish "never attempted" from "attempted, no real data".
    historical_roic_5y: Dict[str, float] = Field(default_factory=dict)
    historical_wacc_5y: Dict[str, float] = Field(default_factory=dict)
    sloan_accrual_ratio: Optional[float] = None
    altman_z_components: Dict[str, float] = Field(default_factory=dict)
    beneish_m_components: Dict[str, float] = Field(default_factory=dict)
    piotroski_signals: Dict[str, int] = Field(default_factory=dict)
    insider_net_shares_bought_sold: Optional[float] = None
    form4_filings_count_last_12m: Optional[int] = None
    # Fix-Design Phase 6 (open_insider_form4_data_gap.md): real, point-in-time
    # net shares from SEC Form 4 open-market (transactionCode P=purchase,
    # S=sale) transactions in the trailing 12 months as of as_of_date, and a
    # real count of Form 4 filings (any transaction type) in that same
    # window -- src/dal/sec_form4.py. Previously only ever populated by a
    # hand-typed six-ticker case-study table (since removed); real fetches
    # always left these at their flat 0.0/12 pydantic placeholders, silently
    # disabling Factor 19's
    # insider-dumping/cluster-buying signal for every real ticker. Gate on
    # insider_activity_provenance -- 0.0/12-lookalike real values are
    # possible too (a genuinely quiet insider), so raw truthiness can't
    # distinguish "real, confirmed neutral" from "never checked."
    insider_activity_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_FORM4" | "UNAVAILABLE"
    clinical_trials_count: Optional[int] = None
    patent_citations_count: Optional[int] = None
    # Fix-Design Phase 6 (open_verification_points_qualitative_gates.md):
    # neither field above has a real point-in-time-safe fetch path (the old
    # live ClinicalTrials.gov query searched the TICKER string and counted
    # at most one 5-row page, so it measured nothing about the company; it
    # is gone, and patent_citations_count never had a source). Six tickers
    # used to get hand-typed counts from a case-study table that has been
    # removed, so both fields are UNAVAILABLE everywhere until a real source
    # is built. None until then, never a measured zero.
    qualitative_ip_data_provenance: str = "UNAVAILABLE"  # "UNAVAILABLE" until a real source exists
    operating_segments: List[SegmentFinancialData] = Field(default_factory=list)
    # Fix-Design Phase 4, Item 8: real SEC EDGAR XBRL "Minority Holdings"
    # (Beteiligungen) balance-sheet figure -- ASSET_PLAY hidden-asset type 3
    # of 5 (course-pdf-32.pdf S3.7, verbatim: "Das Unternehmen verfügt über
    # erhebliche 'Minority Holdings' (Beteiligungen) in anderen Firmen").
    # Real us-gaap:EquityMethodInvestments XBRL tag, verified against live
    # SEC EDGAR company-facts data for GM/F/CVX/KO/GE/T (see
    # fetch_point_in_time_financials_xbrl for the real extraction). Same
    # "..._provenance" companion pattern as every other genuinely-fallible
    # real-computed field in this file -- None unless measured; check
    # equity_method_investments_provenance.
    equity_method_investments: Optional[float] = None
    equity_method_investments_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "UNAVAILABLE" -- XBRL-only; no reliable yfinance balance-sheet row for this concept, so the yfinance fallback path never sets this (stays honestly UNAVAILABLE rather than guessing).
    # Fix-Design Phase 4, Item 8: real SEC EDGAR XBRL real-estate/property
    # holdings figure -- ASSET_PLAY hidden-asset type 4 of 5 (course-pdf-32.pdf
    # S3.7, verbatim: "Das Asset Play verfügt über ein besonders hohes
    # Immobilienvermögen"). Real us-gaap:RealEstateInvestmentPropertyNet XBRL
    # tag, verified against live SEC EDGAR data for real REITs (O/SPG/PLD).
    # KNOWN LIMITATION (verified while implementing this item): this specific
    # tag is predominantly filed by REITs/real-estate-specialty issuers --
    # the course's own examples (Walmart, McDonald's) fold owned real estate
    # into generic PropertyPlantAndEquipment without a separately-tagged
    # real-estate value, so this sub-test will honestly read UNAVAILABLE for
    # those company types even though they likely do hold real estate value
    # the course would flag. Not fabricated as a workaround -- see
    # CategoryClassifier._match_asset_play's docstring.
    real_estate_investment_property_net: Optional[float] = None
    real_estate_investment_property_net_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "UNAVAILABLE" -- XBRL-only, same rationale as equity_method_investments_provenance above.
    fundamentals_data_provenance: str = "UNAVAILABLE"  # "SEC_EDGAR_XBRL" | "YFINANCE_FALLBACK" | "UNAVAILABLE"

    # Currency (2026-09-27). A filer's statements are in its REPORTING currency
    # (Cameco: CAD); its listing trades in another (CCJ:XNYS: USD). Every
    # absolute amount above is in `amounts_currency`: the reporting currency as
    # the snapshot is built, the listing's trading currency once
    # fundamentals_history.convert_statement_currency has run (data_fetcher
    # does that before anything combines an amount with a price). Ratios --
    # margins, D/E, ROIC, turnover -- are computed from the filed amounts and
    # are the same in every currency; the historical series stay in the
    # reporting currency (a debt trend converted day by day would carry the
    # exchange rate's own movement). None when the source did not state it.
    reporting_currency: Optional[str] = None
    amounts_currency: Optional[str] = None
    # The fiscal period the flow amounts (revenue, income, cash flow) cover,
    # and the period end of each balance-sheet amount by field name -- a flow
    # converts at the period's average rate, a balance at its own date's rate.
    fiscal_period_start: Optional[str] = None
    fiscal_period_end: Optional[str] = None
    balance_sheet_dates: Dict[str, str] = Field(default_factory=dict)
    # "UNAVAILABLE" (never converted) | "SAME_CURRENCY" | "FRED_H10_DAILY" |
    # "AMOUNTS_DROPPED_NO_RATE" (conversion asked for but no rate, currency or
    # date: every absolute amount it could not convert is None, its own
    # provenance UNAVAILABLE). A status, not a data source. A consumer that
    # combines an amount with a price checks amounts_currency against the
    # listing's trading currency, not this flag.
    currency_conversion_provenance: str = "UNAVAILABLE"

    @property
    def capex(self) -> Optional[float]:
        return self.capital_expenditures

    @property
    def operating_income_usd(self) -> Optional[float]:
        return self.operating_income

    @property
    def eps_growth_3y_pct(self) -> Optional[float]:
        """forward_eps_growth_3yr as a percentage, or None when it was not measured.

        Two defects fixed together. It read the field with no provenance check,
        so the 0.10 pydantic default reached the lifecycle classifier and
        Factor 14 as a measured "10% growth". And it guessed the unit from the
        magnitude (`<= 1.0` -> fraction, else already a percent), which turned a
        real 443.8% CAGR (fraction 4.438) into 4.4%. Every producer of
        forward_eps_growth_3yr writes a FRACTION (the trailing-CAGR proxy in
        fundamentals_history, yfinance's earningsGrowth), so it is always
        scaled by 100.
        """
        if self.forward_eps_growth_3yr is None or self.forward_eps_growth_3yr_provenance in (None, "", "UNAVAILABLE"):
            return None
        return round(self.forward_eps_growth_3yr * 100.0, 1)

    @property
    def altman_z_score(self) -> Optional[float]:
        """The Altman Z computed from real inputs, or None.

        Only altman_z_components["z_score"] is a real computation (screener_engine
        builds it with the real market value of equity). The fallback that used
        to live here held the whole X4 term at a constant (market value of
        equity / total liabilities = 2.16) and returned a safe-zone 3.7 when
        total assets were missing -- a Z-score assembled around invented terms.
        """
        if self.altman_z_components and "z_score" in self.altman_z_components:
            return round(self.altman_z_components["z_score"], 2)
        return None
