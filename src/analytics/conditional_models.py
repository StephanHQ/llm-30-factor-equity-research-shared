"""
Archetype-Conditioned Financial Models & Greenblatt Magic Formula Screening Engine.
Implements:
1. Cash Burn & Dilution Runway Engine (for cash-burning growth & distressed short candidates).
2. Commodity Reserve Net Asset Value (NAV) Model (for natural resource extractors).
3. Joel Greenblatt Magic Formula Screening Table (Point 23 ROC + Earnings Yield ranking).
4. Buy-and-Build M&A Multiple Arbitrage Model (for consolidators and roll-up plays).
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field



# -------------------------------------------------------------------------------------------------
# 1. CASH BURN & DILUTION RUNWAY MODEL
#
# Every input is required (changed 2026-09-26): a missing cash balance, cash
# flow, capex or market cap makes the whole result None rather than a number
# computed on a stand-in. A company that is not burning cash has no finite
# runway, which is None -- it used to be the sentinel 999.0 months, printed in
# the narrative as if measured. A market cap of zero or less used to give a
# "projected dilution" of 0.0%, and the denominator was clamped to at least 1.0.
# -------------------------------------------------------------------------------------------------
class CashBurnRunwayResult(BaseModel):
    """Cash burn rate, liquidity runway, and projected 24-month dilution schedule."""
    ticker: str
    cash_and_equivalents: float
    quarterly_operating_cash_flow: float
    quarterly_capex: float
    quarterly_fcf_burn: float
    annual_fcf_burn: float
    cash_runway_months: Optional[float] = None  # None when free cash flow is not negative: no finite runway
    is_liquidity_distressed: bool  # True if runway < 12 months
    projected_24m_funding_gap: float
    current_market_cap: float
    projected_dilution_pct: float
    currency: Optional[str] = None  # the amounts' currency (raw units, not millions)
    analysis_narrative: str = ""


class CashBurnEngine:
    """Calculates cash burn and dilution runway for distressed / cash-burning businesses."""

    @staticmethod
    def evaluate_runway(
        ticker: str,
        cash_and_equivalents: Optional[float],
        annual_operating_cash_flow: Optional[float],
        annual_capex: Optional[float],
        market_cap: Optional[float],
        currency: Optional[str] = None,
    ) -> Optional[CashBurnRunwayResult]:
        """Cash burn velocity and estimated dilution, or None when any input is
        missing (or the market cap is not positive, which leaves dilution
        undefined). `annual_capex` is the capital expenditure as a positive
        outflow."""
        # Spelled out rather than `any(v is None ...)` so the type checker sees
        # every input narrowed (2026-10-05); the behaviour is the same.
        if (cash_and_equivalents is None or annual_operating_cash_flow is None
                or annual_capex is None or market_cap is None or market_cap <= 0):
            return None
        annual_fcf = annual_operating_cash_flow - annual_capex
        annual_burn = -annual_fcf if annual_fcf < 0 else 0.0
        q_burn = annual_burn / 4.0

        runway_months: Optional[float] = (
            round((cash_and_equivalents / annual_burn) * 12.0, 1) if annual_burn > 0 else None
        )
        is_distressed = runway_months is not None and runway_months < 12.0
        funding_gap_24m = max(0.0, (annual_burn * 2.0) - cash_and_equivalents)
        dilution_pct = round((funding_gap_24m / market_cap) * 100.0, 1)

        # Imported here, not at module level: importing src.dal runs its package
        # __init__, which reaches src/schemas/report.py and from there this
        # module again -- a cycle that broke any entry point importing this
        # module before src.dal (found 2026-10-06).
        from ..dal.fx import money
        runway_text = (f"yields a Liquidity Runway of {runway_months:.1f} months. "
                       if runway_months is not None else
                       "is zero: free cash flow is not negative, so there is no finite runway. ")
        narrative = (
            f"Cash Burn Audit for {ticker}: Annual FCF Burn of {money(annual_burn, currency, ',.0f')} "
            f"against Cash Reserves of {money(cash_and_equivalents, currency, ',.0f')} "
            f"{runway_text}"
            f"{'CRITICAL DISTRESS: Cash runway under 12 months creates immediate capital raise/dilution risk (' + str(dilution_pct) + '% projected share count expansion).' if is_distressed else 'No runway under 12 months.'}"
        )

        return CashBurnRunwayResult(
            ticker=ticker.upper(),
            cash_and_equivalents=round(cash_and_equivalents, 2),
            quarterly_operating_cash_flow=round(annual_operating_cash_flow / 4.0, 2),
            quarterly_capex=round(annual_capex / 4.0, 2),
            quarterly_fcf_burn=round(q_burn, 2),
            annual_fcf_burn=round(annual_burn, 2),
            cash_runway_months=runway_months,
            is_liquidity_distressed=is_distressed,
            projected_24m_funding_gap=round(funding_gap_24m, 2),
            current_market_cap=round(market_cap, 2),
            projected_dilution_pct=dilution_pct,
            currency=currency,
            analysis_narrative=narrative,
        )


# -------------------------------------------------------------------------------------------------
# 2. COMMODITY RESERVE REPLACEMENT NAV MODEL
#
# Every input is the caller's (changed 2026-09-26). The net cash pool used to be
# discounted by a fixed 30% "haircut for 15-year depletion discounting" -- a
# stand-in for a discount rate and a mine life, both of which are measurable --
# net debt defaulted to 0.0 when not passed, and the share count was clamped to
# at least 1. The pool is now discounted explicitly: the reserves are produced
# evenly over `mine_life_years` and each year's net cash is discounted at
# `discount_rate_pct`. Any missing input makes the result None.
# -------------------------------------------------------------------------------------------------
class CommodityReserveNAVResult(BaseModel):
    """In-ground mineral asset net asset value and cycle-normalized fair value."""
    ticker: str
    commodity_name: str
    proven_probable_reserves_unit: str  # the unit the reserves are reported in
    proven_probable_reserves_volume: float  # in proven_probable_reserves_unit
    current_spot_price_usd: float  # per reserves unit
    marginal_cost_of_production_usd: float  # per reserves unit
    long_term_incentive_price_usd: float  # per reserves unit
    total_inground_gross_value_spot: float
    total_inground_gross_value_incentive: float
    net_asset_value_per_share: float
    # Never computed: the engine is not given a share price. It was a literal
    # 0.0, which reads as "no upside" -- a finding nobody measured.
    nav_upside_pct: Optional[float] = None
    analysis_narrative: str = ""


class CommodityNAVEngine:
    """Calculates in-ground reserve replacement net asset value."""

    @staticmethod
    def evaluate_reserve_nav(
        ticker: str,
        commodity_name: str,
        reserves_volume: Optional[float],
        reserves_unit: str,
        current_spot_price: Optional[float],
        incentive_price: Optional[float],
        production_cost: Optional[float],
        shares_outstanding: Optional[float],
        net_debt: Optional[float] = None,
        discount_rate_pct: Optional[float] = None,
        mine_life_years: Optional[float] = None,
    ) -> Optional[CommodityReserveNAVResult]:
        """Reserve NAV at the incentive price, discounted over the mine life, or
        None when any input is missing (or a volume, count, rate or life is not
        positive)."""
        if (reserves_volume is None or current_spot_price is None or incentive_price is None
                or production_cost is None or shares_outstanding is None or net_debt is None
                or discount_rate_pct is None or mine_life_years is None):
            return None
        if reserves_volume <= 0 or shares_outstanding <= 0 or discount_rate_pct <= 0 or mine_life_years <= 0:
            return None
        gross_spot = reserves_volume * current_spot_price
        gross_incentive = reserves_volume * incentive_price

        # A deposit that cannot be mined at a profit is left in the ground.
        net_margin_incentive = max(0.0, incentive_price - production_cost)
        annual_net_cash = (reserves_volume / mine_life_years) * net_margin_incentive
        r = discount_rate_pct / 100.0
        annuity_factor = (1.0 - (1.0 + r) ** (-mine_life_years)) / r
        discounted_nav = annual_net_cash * annuity_factor - net_debt
        nav_per_share = round(max(0.0, discounted_nav) / shares_outstanding, 2)

        narrative = (
            f"Reserve NAV Model for {ticker} ({commodity_name}): {reserves_volume:,.0f} {reserves_unit} proven reserves "
            f"produced over {mine_life_years:g} years and discounted at {discount_rate_pct:g}%. "
            f"At Long-Term Incentive Price of ${incentive_price:.2f}/{reserves_unit} (Production Cost: ${production_cost:.2f}), "
            f"Implied Net Asset Value is ${nav_per_share:,.2f} per share."
        )

        return CommodityReserveNAVResult(
            ticker=ticker.upper(),
            commodity_name=commodity_name,
            proven_probable_reserves_unit=reserves_unit,
            proven_probable_reserves_volume=reserves_volume,
            current_spot_price_usd=current_spot_price,
            marginal_cost_of_production_usd=production_cost,
            long_term_incentive_price_usd=incentive_price,
            total_inground_gross_value_spot=round(gross_spot, 2),
            total_inground_gross_value_incentive=round(gross_incentive, 2),
            net_asset_value_per_share=nav_per_share,
            analysis_narrative=narrative,
        )


# -------------------------------------------------------------------------------------------------
# 3. JOEL GREENBLATT MAGIC FORMULA SCREENING TABLE (Point 23)
#
# REAL PEERS OR NO RANK (changed 2026-09-26). This used to carry
# CASE_STUDY_GREENBLATT_SETS, hand-written earnings yields and returns on
# capital for the peers of five course case studies, and for every other ticker
# it ranked the company against three invented rows ("PEER-1"/"Sector Peer A"
# at 7.5%/22.0% and so on). A missing EV turned the target's earnings yield into
# 5.0, an implausible one into 8.2, and a return on capital into 15.0 or 24.5.
# All of that is gone. The target's own earnings yield and return on capital are
# computed when their inputs are real; a rank exists only against peer rows the
# caller supplies with their provenance -- src/dal/screener_engine.py's
# compute_greenblatt_peer_rank builds exactly such rows from SEC XBRL -- and
# otherwise the result says the rank is unavailable.
# -------------------------------------------------------------------------------------------------
class GreenblattScreenRow(BaseModel):
    """Single company rank row in the Greenblatt Magic Formula screen."""
    ticker: str
    company_name: Optional[str] = None
    is_target_company: bool = False
    earnings_yield_pct: float  # EBIT / EV
    earnings_yield_rank: int
    return_on_capital_pct: float  # EBIT / (NWC + Net Fixed Assets)
    return_on_capital_rank: int
    combined_rank: int
    magic_formula_score_out_of_10: int
    status_pass: bool


class GreenblattScreenResult(BaseModel):
    """Greenblatt Magic Formula screen. Target figures are None when their inputs
    were not real; the rank fields are None unless a real peer table was ranked."""
    target_ticker: str
    target_company_name: Optional[str] = None
    target_earnings_yield_pct: Optional[float] = None
    target_return_on_capital_pct: Optional[float] = None
    target_combined_rank: Optional[int] = None
    total_peers_screened: int = 0
    is_magic_formula_pass: Optional[bool] = None  # True if in the top 40% of a real table
    screening_rows: List[GreenblattScreenRow] = Field(default_factory=list)
    summary_verdict: str = ""
    peer_set_provenance: str = Field(
        default="UNAVAILABLE",
        description="Source of the ranked peer rows as stated by the caller; "
                    "'UNAVAILABLE' when no real table was ranked.",
    )


def _pct_or_none(v: Optional[float]) -> str:
    return f"{v:+.1f}%" if v is not None else "UNAVAILABLE"


class GreenblattScreenEngine:
    """Executes Joel Greenblatt's Magic Formula cross-sectional screening test."""

    # ENGINEERING JUDGMENT, mirroring screener_engine.compute_greenblatt_peer_rank:
    # a table of fewer than three real rows is not a screen -- "1 of 2" is not a
    # ranking result.
    MIN_TABLE_SIZE = 3

    @classmethod
    def evaluate_greenblatt_screen(
        cls,
        target_ticker: str,
        target_company_name: Optional[str],
        ebit: Optional[float],
        enterprise_value: Optional[float],
        working_capital: Optional[float],
        net_fixed_assets: Optional[float],
        peer_rows: Optional[List[Dict[str, Any]]] = None,
        peer_set_provenance: Optional[str] = None,
    ) -> GreenblattScreenResult:
        """Target earnings yield (EBIT / EV) and return on capital (EBIT / (NWC +
        net fixed assets)) from the inputs, ranked against `peer_rows` -- dicts
        with ticker, company_name, earnings_yield_pct and return_on_capital_pct
        (or roc_pct) -- only when those come with a real `peer_set_provenance`."""
        ey: Optional[float] = None
        if ebit is not None and enterprise_value is not None and enterprise_value > 0:
            ey = round((ebit / enterprise_value) * 100.0, 1)
        roc: Optional[float] = None
        if ebit is not None and working_capital is not None and net_fixed_assets is not None:
            capital = working_capital + net_fixed_assets
            if capital > 0:
                roc = round((ebit / capital) * 100.0, 1)

        raw_rows: List[Dict[str, Any]] = []
        provenance = "UNAVAILABLE"
        if (peer_rows and peer_set_provenance and peer_set_provenance != "UNAVAILABLE"
                and ey is not None and roc is not None):
            raw_rows.append({"ticker": target_ticker.upper(), "company_name": target_company_name,
                             "is_target_company": True, "earnings_yield_pct": ey,
                             "return_on_capital_pct": roc})
            for p in peer_rows:
                p_ey = p.get("earnings_yield_pct")
                p_roc = p.get("return_on_capital_pct", p.get("roc_pct"))
                p_ticker = str(p.get("ticker") or "")
                if p_ey is None or p_roc is None or not p_ticker \
                        or p_ticker.upper() == target_ticker.upper():
                    continue
                raw_rows.append({"ticker": p_ticker, "company_name": p.get("company_name"),
                                 "is_target_company": False, "earnings_yield_pct": float(p_ey),
                                 "return_on_capital_pct": float(p_roc)})
            if len(raw_rows) < cls.MIN_TABLE_SIZE:
                raw_rows = []
            else:
                provenance = peer_set_provenance

        parsed_rows: List[GreenblattScreenRow] = []
        target_combined: Optional[int] = None
        target_passed: Optional[bool] = None
        total_screened = len(raw_rows)

        if raw_rows:
            # Rank by Earnings Yield and by ROC (descending); combined = sum.
            for rank, r in enumerate(sorted(raw_rows, key=lambda x: x["earnings_yield_pct"], reverse=True), 1):
                r["ey_rank"] = rank
            for rank, r in enumerate(sorted(raw_rows, key=lambda x: x["return_on_capital_pct"], reverse=True), 1):
                r["roc_rank"] = rank
            for r in raw_rows:
                r["combined_rank"] = r["ey_rank"] + r["roc_rank"]

            for rank_idx, r in enumerate(sorted(raw_rows, key=lambda x: x["combined_rank"]), 1):
                is_target = bool(r.get("is_target_company", False))
                if is_target:
                    target_combined = rank_idx
                    # Passed if in the top 40% of the screened table
                    target_passed = (rank_idx <= max(1, int(total_screened * 0.40))
                                     and r["earnings_yield_pct"] > 0 and r["return_on_capital_pct"] > 0)
                score_10 = max(1, 10 - int((rank_idx - 1) * (10 / max(1, total_screened))))
                parsed_rows.append(
                    GreenblattScreenRow(
                        ticker=r["ticker"],
                        company_name=r["company_name"],
                        is_target_company=is_target,
                        earnings_yield_pct=r["earnings_yield_pct"],
                        earnings_yield_rank=r["ey_rank"],
                        return_on_capital_pct=r["return_on_capital_pct"],
                        return_on_capital_rank=r["roc_rank"],
                        combined_rank=r["combined_rank"],
                        magic_formula_score_out_of_10=score_10,
                        status_pass=r["earnings_yield_pct"] > 5.0 and r["return_on_capital_pct"] > 15.0,
                    )
                )
            verdict = (
                f"Greenblatt Magic Formula Screen for {target_company_name} ({target_ticker}) "
                f"against {total_screened - 1} peers ({provenance}): Earnings Yield of {ey:+.1f}% and "
                f"ROC of {roc:+.1f}% ranks #{target_combined} of {total_screened}. "
                f"Verdict: {'GREENBLATT PASS - Exceptional Capital Compounder.' if target_passed else 'GREENBLATT FAIL / UNFAVORABLE - Low capital returns or elevated earnings multiple.'}"
            )
        else:
            verdict = (
                f"Greenblatt Magic Formula rank UNAVAILABLE for {target_company_name} ({target_ticker}): "
                f"no real peer table of at least {cls.MIN_TABLE_SIZE} rows was supplied, so no rank "
                f"was computed. The company's own Earnings Yield is {_pct_or_none(ey)} and its "
                f"Return on Capital is {_pct_or_none(roc)}."
            )

        return GreenblattScreenResult(
            target_ticker=target_ticker.upper(),
            target_company_name=target_company_name,
            target_earnings_yield_pct=ey,
            target_return_on_capital_pct=roc,
            target_combined_rank=target_combined,
            total_peers_screened=total_screened,
            is_magic_formula_pass=target_passed,
            screening_rows=parsed_rows,
            # This used to be passed as `screening_verdict_narrative`, a field the
            # model does not have, so pydantic dropped it and every report printed
            # an empty verdict line.
            summary_verdict=verdict,
            peer_set_provenance=provenance,
        )


# -------------------------------------------------------------------------------------------------
# 4. UNIVERSAL SERIAL ACQUIRER / ROLL-UP M&A MULTIPLE ARBITRAGE MODEL
#
# A scenario calculator: IF the company buys EBITDA at the target multiple while
# trading at its own multiple, what does each $100M deployed create? Every input
# is the caller's; this engine assumes none of them (changed 2026-09-26). It used
# to default a missing parent multiple to 12.0x, a missing target multiple to
# 5.0x and a missing budget to $100M, floor the multiples at 2.0x/1.0x, and state
# a "3-year EBITDA expansion" against a base EBITDA it invented as 2.5x the
# EBITDA acquired per year -- which made that line 120% for every company. It now
# returns None unless all four inputs, including the company's real base EBITDA,
# are supplied and positive.
# -------------------------------------------------------------------------------------------------
class RollUpMAArbitrageResult(BaseModel):
    """Universal M&A multiple arbitrage and EBITDA accretion model for serial acquirers."""
    ticker: str
    company_name: Optional[str] = None
    parent_ev_ebitda: float
    target_acquisition_ev_ebitda: float
    multiple_arbitrage_spread: float
    ebitda_accretion_per_100m_deployed: float
    instant_value_created_per_100m: float
    post_deal_roi_on_capital_pct: float
    reinvestment_capacity_annual_usd: float
    projected_3y_ebitda_expansion_pct: float
    analysis_narrative: str


class RollUpMAArbitrageEngine:
    """Universal engine evaluating private-to-public multiple arbitrage for serial acquirers."""

    @classmethod
    def evaluate_ma_arbitrage(
        cls,
        ticker: str,
        company_name: Optional[str],
        parent_ev_ebitda: Optional[float] = None,
        target_acquisition_ev_ebitda: Optional[float] = None,
        annual_reinvestment_budget_usd: Optional[float] = None,
        base_ebitda_usd: Optional[float] = None,
    ) -> Optional[RollUpMAArbitrageResult]:
        """
        EBITDA accretion, capital deployment ROI and 3-year EBITDA expansion, or
        None when any input is missing or not positive. Budget and base EBITDA
        are in raw currency units.
        """
        if (parent_ev_ebitda is None or parent_ev_ebitda <= 0
                or target_acquisition_ev_ebitda is None or target_acquisition_ev_ebitda <= 0
                or annual_reinvestment_budget_usd is None or annual_reinvestment_budget_usd <= 0
                or base_ebitda_usd is None or base_ebitda_usd <= 0):
            return None
        p_mult = float(parent_ev_ebitda)
        t_mult = float(target_acquisition_ev_ebitda)
        spread = p_mult - t_mult

        # Deploy $100M capital into private market targets at t_mult
        ebitda_acquired_per_100m = 100.0 / t_mult
        value_in_parent = ebitda_acquired_per_100m * p_mult
        instant_value_created = value_in_parent - 100.0
        roi_pct = round((instant_value_created / 100.0) * 100.0, 1)

        # 3-year cumulative EBITDA added by the reinvestment budget, against the
        # company's own measured base EBITDA.
        annual_ebitda_added_m = (annual_reinvestment_budget_usd / 1e6) / t_mult
        total_3y_ebitda_added_m = annual_ebitda_added_m * 3.0
        ebitda_growth_3y_pct = round((total_3y_ebitda_added_m / (base_ebitda_usd / 1e6)) * 100.0, 1)

        narrative = (
            f"Buy-and-Build M&A Multiple Arbitrage for {company_name} ({ticker}): "
            f"Acquiring private bolt-on targets at {t_mult:.1f}x EBITDA while trading at a parent multiple of {p_mult:.1f}x "
            f"gives a {spread:+.1f}x Multiple Spread. Each $100M deployed acquires ${ebitda_acquired_per_100m:.1f}M incremental EBITDA, "
            f"creating ${instant_value_created:.1f}M in immediate enterprise value ({roi_pct:+.1f}% Capital ROI)."
        )

        return RollUpMAArbitrageResult(
            ticker=ticker.upper(),
            company_name=company_name,
            parent_ev_ebitda=round(p_mult, 1),
            target_acquisition_ev_ebitda=round(t_mult, 1),
            multiple_arbitrage_spread=round(spread, 1),
            ebitda_accretion_per_100m_deployed=round(ebitda_acquired_per_100m, 1),
            instant_value_created_per_100m=round(instant_value_created, 1),
            post_deal_roi_on_capital_pct=roi_pct,
            reinvestment_capacity_annual_usd=round(annual_reinvestment_budget_usd, 2),
            projected_3y_ebitda_expansion_pct=ebitda_growth_3y_pct,
            analysis_narrative=narrative,
        )
