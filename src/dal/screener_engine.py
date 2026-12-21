"""
Step 0 Sourcing Funnel and Quantitative Screener Engine.
Calculates the 5 Homm-specified quantitative screening algorithms:
1. Joel Greenblatt Magic Formula (ROC + Earnings Yield)
2. Joseph Piotroski 9-Point F-Score
3. Richard Sloan Accrual Ratio
4. Messod Beneish 8-Variable M-Score
5. Edward Altman 5-Variable Z-Score

No fallback values (user rule, 2026-09-26). Every input is read through
fundamentals_history.measured(): a value that was not measured is None, and
None propagates -- a computation that needs it returns None, a scored signal
that needs it awards nothing and is listed as not evaluated, a red flag that
needs it does not fire. Before this rule the module filled gaps with typed-in
figures: a days-to-cover of 2.0 (or short float / 2.5), a 1.0% borrow fee,
Beneish sub-indices of 1.0 / 1.05 / 0.02 that assembled an M-Score of -1.995
for every company with no real one, stock comp as 40% of non-GAAP add-backs,
total debt standing in for total liabilities in Altman's X4, book equity
standing in for capital employed, a 1-dollar enterprise value, a 12-month
insider transaction list summed as if it were the 3-month aggregate, and CRV
estimates of 3.5 / 3.2 / 2.0 keyed only to the screen's own verdict.
"""

from typing import Dict, Any, List, Optional, Tuple
from ..schemas.screening import BENEISH_MANIPULATION_THRESHOLD, SourcedCandidate, SourcedCandidateList
from .models import TickerMarketData, FinancialStatementData
from .fundamentals_history import (
    PROVENANCE_NEGATIVE_EQUITY,
    PROVENANCE_UNAVAILABLE,
    is_measured,
    measured,
)


# ---------------------------------------------------------------------------
# Measured-input helpers shared by every model below
# ---------------------------------------------------------------------------

def _positive(value: Optional[float]) -> Optional[float]:
    """The value when it is a measured positive number (a denominator), else None."""
    return value if (value is not None and value > 0) else None


def _leverage_state(fin: FinancialStatementData) -> Tuple[str, Optional[float]]:
    """("MEASURED", D/E) | ("NEGATIVE_EQUITY", None) | ("UNAVAILABLE", None).

    NEGATIVE_EQUITY_REAL is real data with no ratio: the company has no
    positive equity, i.e. more leverage than any ratio can express. Callers
    treat it as failing every low-leverage test."""
    if getattr(fin, "debt_to_equity_ratio_provenance", None) == PROVENANCE_NEGATIVE_EQUITY:
        return "NEGATIVE_EQUITY", None
    de = measured(fin, "debt_to_equity_ratio")
    if de is None:
        return "UNAVAILABLE", None
    return "MEASURED", de


def _roic_wacc_spread(fin: FinancialStatementData) -> Optional[float]:
    """ROIC - WACC in percentage points, or None unless BOTH were measured."""
    roic = measured(fin, "roic_pct")
    wacc = measured(fin, "wacc_pct")
    if roic is None or wacc is None:
        return None
    return roic - wacc


def _enterprise_value(market: Optional[TickerMarketData], fin: FinancialStatementData) -> Optional[float]:
    """A measured enterprise value, or one assembled here from a measured
    market cap, total debt and cash -- else None."""
    ev = measured(market, "enterprise_value")
    if ev is not None:
        return ev
    mc = _positive(measured(market, "market_cap"))
    debt = measured(fin, "total_debt")
    cash = measured(fin, "cash_and_equivalents")
    if mc is None or debt is None or cash is None:
        return None
    return mc + debt - cash


def _ebit(fin: FinancialStatementData) -> Optional[float]:
    ebit = measured(fin, "ebit")
    return ebit if ebit is not None else measured(fin, "operating_income")


def _flag(cond: Optional[bool]) -> Optional[int]:
    return None if cond is None else (1 if cond else 0)


def _any_true(*conds: Optional[bool]) -> Optional[bool]:
    """Three-valued OR: True if any leg is True, False only if every leg was
    evaluated and False, None when no leg is True and one could not be read."""
    if any(c is True for c in conds):
        return True
    if any(c is None for c in conds):
        return None
    return False


class ScreenerEngine:
    """Quantitative screening engine for stock sourcing and preliminary filtering."""

    @staticmethod
    def calculate_greenblatt_magic_formula(
        market: TickerMarketData, fin: FinancialStatementData
    ) -> Dict[str, Any]:
        """
        Calculate Greenblatt ROC and Earnings Yield.
        ROC = EBIT / (Net Working Capital + Net Fixed Assets)
        Earnings Yield = EBIT / Enterprise Value

        Each is None when an input was not measured, or when capital employed /
        EV is not positive (the ratio has no meaning there).
        """
        ebit = _ebit(fin)
        wc = measured(fin, "working_capital")
        nfa = measured(fin, "net_fixed_assets")
        ev = _enterprise_value(market, fin)
        unmeasured = [name for name, v in (("ebit", ebit), ("working_capital", wc),
                                           ("net_fixed_assets", nfa), ("enterprise_value", ev)) if v is None]

        roc: Optional[float] = None
        if ebit is not None and wc is not None and nfa is not None and wc + nfa > 0:
            roc = ebit / (wc + nfa)
        earnings_yield = (ebit / ev) if (ebit is not None and ev is not None and ev > 0) else None

        # ENGINEERING JUDGMENT scaling (not Greenblatt's construction, which is
        # a rank across a universe -- see compute_greenblatt_peer_rank below):
        # ROC% and 5x EY% each clamped to 0-100, averaged; only when both legs
        # were measured.
        combined_score: Optional[float] = None
        if roc is not None and earnings_yield is not None:
            roc_score = min(max(roc * 100.0, 0.0), 100.0)
            ey_score = min(max(earnings_yield * 100.0 * 5.0, 0.0), 100.0)
            combined_score = round((roc_score + ey_score) / 2.0, 2)

        return {
            "greenblatt_roc": round(roc, 4) if roc is not None else None,
            "greenblatt_earnings_yield": round(earnings_yield, 4) if earnings_yield is not None else None,
            "magic_formula_combined_score": combined_score,
            "greenblatt_unmeasured": unmeasured,
        }

    @staticmethod
    def calculate_piotroski_f_score(
        market: TickerMarketData, fin: FinancialStatementData
    ) -> Dict[str, Any]:
        """
        Calculate Joseph Piotroski 9-Point F-Score.
        Profitability (4 pts), Leverage/Liquidity (3 pts), Operating Efficiency (2 pts).

        A signal whose input was not measured is NOT EVALUATED: it scores
        nothing, is left out of `piotroski_signals`, and is listed in
        `piotroski_unmeasured_signals`. The F-score is therefore a lower bound
        whenever anything is unmeasured; `piotroski_f_score_ceiling` is the
        score if every unevaluated signal had passed.

        ENGINEERING JUDGMENT (pre-existing, kept): Piotroski's signals 3, 5, 6,
        8 and 9 are year-over-year CHANGES; this implementation tests LEVELS
        (ROA > 2% or ROIC > 8%, D/E <= 1.5, current ratio >= 1.2, gross margin
        vs its own historical median, asset turnover >= 0.8) because the
        snapshot carries one year.
        """
        net_income = measured(fin, "net_income")
        assets = _positive(measured(fin, "total_assets"))
        cfo = measured(fin, "operating_cash_flow")
        roa = (net_income / assets) if (net_income is not None and assets is not None) else None
        roic = measured(fin, "roic_pct")
        lev_state, de = _leverage_state(fin)
        current_ratio = measured(fin, "current_ratio")
        non_gaap = measured(fin, "non_gaap_addbacks_pct")
        gross_margin = measured(fin, "gross_margin_pct")
        gm_median = measured(fin, "historical_10y_gross_margin_median")
        revenue = measured(fin, "total_revenue")
        turnover = (revenue / assets) if (revenue is not None and assets is not None) else None

        signals: Dict[str, Optional[int]] = {
            "roa_positive": _flag(None if roa is None else roa > 0),
            "cfo_positive": _flag(None if cfo is None else cfo > 0),
            "delta_roa_positive": _flag(_any_true(
                None if roa is None else roa > 0.02,
                None if roic is None else roic > 8.0,
            )),
            "cfo_greater_net_income": _flag(None if (cfo is None or net_income is None) else cfo > net_income),
            # A negative-equity company fails the low-leverage test outright.
            "low_or_decreasing_debt": _flag(
                (de <= 1.5) if (lev_state == "MEASURED" and de is not None)
                else (False if lev_state == "NEGATIVE_EQUITY" else None)
            ),
            "current_ratio_healthy": _flag(None if current_ratio is None else current_ratio >= 1.2),
            "no_dilution": _flag(None if non_gaap is None else non_gaap <= 5.0),
            "gross_margin_healthy": _flag(None if (gross_margin is None or gm_median is None) else gross_margin >= gm_median),
            "asset_turnover_healthy": _flag(None if turnover is None else turnover >= 0.8),
        }

        measured_signals = {k: v for k, v in signals.items() if v is not None}
        unmeasured = [k for k, v in signals.items() if v is None]
        f_score = sum(measured_signals.values())
        return {
            "piotroski_f_score": f_score,
            "piotroski_f_score_ceiling": f_score + len(unmeasured),
            "piotroski_signals": measured_signals,
            "piotroski_signals_measured": len(measured_signals),
            "piotroski_unmeasured_signals": unmeasured,
        }

    @staticmethod
    def calculate_sloan_accruals(fin: FinancialStatementData) -> Dict[str, Any]:
        """
        Calculate Richard Sloan Accrual Ratio.
        Accruals = (Net Income - (CFO + CFI)) / Total Assets

        ENGINEERING JUDGMENT approximation (pre-existing): investing cash flow
        is taken as -capex (FCF - CFO). None -- and no accrual-risk flag --
        when any input was not measured.
        """
        net_income = measured(fin, "net_income")
        cfo = measured(fin, "operating_cash_flow")
        fcf = measured(fin, "free_cash_flow")
        assets = _positive(measured(fin, "total_assets"))
        if net_income is None or cfo is None or fcf is None or assets is None:
            return {"sloan_accrual_ratio": None, "is_high_accrual_risk": False, "sloan_available": False}

        cfi = fcf - cfo
        accruals = (net_income - (cfo + cfi)) / assets
        return {
            "sloan_accrual_ratio": round(accruals, 4),
            "is_high_accrual_risk": accruals > 0.10 or accruals < -0.10,
            "sloan_available": True,
        }

    # Beneish (1999) 8-variable model -- the same coefficients as
    # fundamentals_history.compute_beneish_m_score. (This path used 4.037 for
    # TATA and +0.0327 for LVGI, which are not Beneish's published values.)
    # All eight are required: dropping SGAI evaluates the formula at SGAI = 0.
    _BENEISH_REQUIRED = ("DSRI", "GMI", "AQI", "SGI", "DEPI", "SGAI", "TATA", "LVGI")

    @staticmethod
    def calculate_beneish_m_score(fin: FinancialStatementData) -> Dict[str, Any]:
        """
        Calculate Messod Beneish 8-Variable M-Score.
        M > -2.22 signals a possible manipulation (BENEISH_MANIPULATION_THRESHOLD, course-pdf-30 p.87).

        Source, in order: a complete set of all eight real sub-indices in
        fin.beneish_m_components; else the real score fundamentals_history
        computed, gated on beneish_m_score_provenance. Otherwise None: no
        score and no manipulation flag. There are no default sub-indices.
        """
        comps = dict(getattr(fin, "beneish_m_components", None) or {})
        if comps and all(comps.get(k) is not None for k in ScreenerEngine._BENEISH_REQUIRED):
            m_score = (
                -4.84
                + 0.920 * comps["DSRI"]
                + 0.528 * comps["GMI"]
                + 0.404 * comps["AQI"]
                + 0.892 * comps["SGI"]
                + 0.115 * comps["DEPI"]
                - 0.172 * comps["SGAI"]
                + 4.679 * comps["TATA"]
                - 0.327 * comps["LVGI"]
            )
            provenance = "REAL_8_VARIABLE"
            components = {k: comps[k] for k in ScreenerEngine._BENEISH_REQUIRED}
        else:
            m_score = measured(fin, "beneish_m_score")
            provenance = getattr(fin, "beneish_m_score_provenance", PROVENANCE_UNAVAILABLE)
            components = {}
            if m_score is None:
                return {
                    "beneish_m_score": None,
                    "is_manipulation_suspect": False,
                    "beneish_available": False,
                    "beneish_provenance": PROVENANCE_UNAVAILABLE,
                    "beneish_components": {},
                }

        return {
            "beneish_m_score": round(m_score, 3),
            "is_manipulation_suspect": m_score > BENEISH_MANIPULATION_THRESHOLD,
            "beneish_available": True,
            "beneish_provenance": provenance,
            "beneish_components": components,
        }

    @staticmethod
    def calculate_altman_z_score(
        market: TickerMarketData, fin: FinancialStatementData
    ) -> Dict[str, Any]:
        """
        Calculate Edward Altman 5-Variable Z-Score.
        Z = 1.2*X1 + 1.4*X2 + 3.3*X3 + 0.6*X4 + 0.999*X5
        Z < 1.81 (Distress), 1.81 <= Z <= 2.99 (Grey), Z > 2.99 (Safe).

        All five terms need measured inputs. Otherwise the score AND the zone
        are None and the missing inputs are listed in altman_unmeasured (total
        debt used to stand in for missing total liabilities).
        """
        inputs = {
            "total_assets": _positive(measured(fin, "total_assets")),
            "working_capital": measured(fin, "working_capital"),
            "retained_earnings": measured(fin, "retained_earnings"),
            "ebit": _ebit(fin),
            "total_liabilities": _positive(measured(fin, "total_liabilities")),
            "market_cap": _positive(measured(market, "market_cap")),
            "total_revenue": measured(fin, "total_revenue"),
        }
        unmeasured = [k for k, v in inputs.items() if v is None]
        if unmeasured:
            return {
                "altman_z_score": None,
                "altman_zone": None,
                "altman_available": False,
                "altman_unmeasured": unmeasured,
                "altman_components": {},
            }

        total_assets = inputs["total_assets"]
        x1 = inputs["working_capital"] / total_assets
        x2 = inputs["retained_earnings"] / total_assets
        x3 = inputs["ebit"] / total_assets
        x4 = inputs["market_cap"] / inputs["total_liabilities"]
        x5 = inputs["total_revenue"] / total_assets

        z_score = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 0.999 * x5

        if z_score < 1.81:
            zone = "DISTRESS_ZONE"
        elif z_score <= 2.99:
            zone = "GREY_ZONE"
        else:
            zone = "SAFE_ZONE"

        return {
            "altman_z_score": round(z_score, 2),
            "altman_zone": zone,
            "altman_available": True,
            "altman_unmeasured": [],
            "altman_components": {
                "X1_wc_to_assets": round(x1, 3),
                "X2_re_to_assets": round(x2, 3),
                "X3_ebit_to_assets": round(x3, 3),
                "X4_mc_to_liab": round(x4, 3),
                "X5_sales_to_assets": round(x5, 3),
            },
        }

    @staticmethod
    def calculate_sbc_dilution_and_adjusted_fcf(fin: FinancialStatementData) -> Dict[str, Any]:
        """
        Calculate stock-based compensation (SBC) impact on true cash flow.
        Adjusted FCF = FCF - Stock Based Compensation.

        SBC counts only when measured. No fetch path measures it today, so this
        reports None -- never "0.0% of sales", and no longer an estimate of 40%
        of non-GAAP add-backs. The dilution flag fires only on measurements.
        """
        sbc = measured(fin, "stock_based_compensation")
        if sbc is None:
            return {
                "stock_based_compensation_usd": None,
                "sbc_adjusted_fcf_usd": None,
                "sbc_to_revenue_pct": None,
                "is_sbc_dilution_heavy": False,
                "sbc_available": False,
            }

        fcf = measured(fin, "free_cash_flow")
        revenue = _positive(measured(fin, "total_revenue"))
        adjusted_fcf = (fcf - sbc) if fcf is not None else None
        sbc_to_revenue = (sbc / revenue) * 100.0 if revenue is not None else None
        is_dilution_heavy = bool(
            (sbc_to_revenue is not None and sbc_to_revenue >= 10.0)
            or (adjusted_fcf is not None and fcf is not None and fcf > 0 and adjusted_fcf < 0)
        )

        return {
            "stock_based_compensation_usd": round(sbc, 2),
            "sbc_adjusted_fcf_usd": round(adjusted_fcf, 2) if adjusted_fcf is not None else None,
            "sbc_to_revenue_pct": round(sbc_to_revenue, 2) if sbc_to_revenue is not None else None,
            "is_sbc_dilution_heavy": is_dilution_heavy,
            "sbc_available": True,
        }

    @staticmethod
    def calculate_short_squeeze_risk_and_borrow_cost(market: TickerMarketData) -> Dict[str, Any]:
        """
        Evaluate short squeeze vulnerability and stock loan borrow fees.
        High short interest (> 20%) or days-to-cover (> 8d) triggers squeeze alert.

        Each figure is None when not measured. days_to_cover and
        borrow_fee_annual_pct have no fetch path at all, so today they are
        always None; short_percent_of_float is set only on the live (no
        as_of_date) path. `short_interest_available` says whether the squeeze
        verdict rests on any measurement.
        """
        short_float = measured(market, "short_percent_of_float")
        # yfinance publishes a fraction of float (0.22 -> 22%); pre-existing
        # normalisation, shared with Factor 18's display.
        if short_float is not None and 0.0 < short_float <= 1.0:
            short_float = short_float * 100.0
        days_to_cover = measured(market, "days_to_cover")
        borrow_fee = measured(market, "borrow_fee_annual_pct")

        is_squeeze_risk = bool(
            (short_float is not None and short_float >= 20.0)
            or (days_to_cover is not None and days_to_cover >= 8.0)
        )
        return {
            "short_percent_of_float": round(short_float, 2) if short_float is not None else None,
            "days_to_cover": round(days_to_cover, 1) if days_to_cover is not None else None,
            "borrow_fee_annual_pct": round(borrow_fee, 2) if borrow_fee is not None else None,
            "is_short_squeeze_risk": is_squeeze_risk,
            "is_expensive_borrow": borrow_fee is not None and borrow_fee >= 15.0,
            "short_interest_available": short_float is not None or days_to_cover is not None,
            "borrow_fee_available": borrow_fee is not None,
        }

    @staticmethod
    def calculate_insider_activity_sentiment(market: TickerMarketData, fin: FinancialStatementData) -> Dict[str, Any]:
        """
        Evaluate SEC Form 4 insider transactions for 'Skin in the Game' vs 'Insider Dumping'.

        Two measured axes, each gated on its own provenance:
          - dollars: market.insider_buying_3m_usd / insider_selling_3m_usd, the
            real trailing-3-month aggregates (sec_form4 via fundamentals_history);
          - shares: fin.insider_net_shares_bought_sold.
        When the dollar aggregates are real they decide; the share-count leg may
        only ADD a signal they cannot see (a filing with no dollar value), never
        contradict them (OTLY once reported "AGGRESSIVE_INSIDER_DUMPING" beside
        its own "Selling: $0.0M" evidence line from a fixture share count).

        No fallback: market.insider_transactions is a trailing-12-month list and
        is no longer summed into the 3-month aggregates when those were never
        computed -- 12 months of transactions are not a 3-month figure. An
        unmeasured aggregate is None and fires nothing; `insider_activity_
        available` says whether either axis was measured at all.
        """
        usd_axis_real = is_measured(getattr(market, "insider_activity_provenance", None))
        shares_axis_real = is_measured(getattr(fin, "insider_activity_provenance", None))
        buy_usd = market.insider_buying_3m_usd if usd_axis_real else None
        sell_usd = market.insider_selling_3m_usd if usd_axis_real else None
        net_shares = fin.insider_net_shares_bought_sold if shares_axis_real else None

        cluster_buying = buy_usd is not None and buy_usd >= 250_000.0
        insider_dumping = sell_usd is not None and sell_usd >= 2_000_000.0
        usd_saw_activity = (buy_usd or 0) > 0 or (sell_usd or 0) > 0
        if net_shares is not None and not (usd_axis_real and usd_saw_activity):
            cluster_buying = cluster_buying or net_shares > 50_000
            insider_dumping = insider_dumping or net_shares < -200_000

        return {
            "insider_buying_3m_usd": round(buy_usd, 2) if buy_usd is not None else None,
            "insider_selling_3m_usd": round(sell_usd, 2) if sell_usd is not None else None,
            "insider_cluster_buying": cluster_buying,
            "insider_dumping": insider_dumping,
            "insider_activity_available": usd_axis_real or shares_axis_real,
        }

    @classmethod
    def screen_candidate(
        cls, market: TickerMarketData, fin: FinancialStatementData
    ) -> SourcedCandidate:
        """Execute all screening models for a candidate.

        Every value is passed through as measured, None included (the
        SourcedCandidate schema, src/schemas/screening.py, types each measured
        field Optional with no typed-in default).

        The Long/Short qualifications use measured evidence only: a Long needs
        its positive tests measured, a red flag fires only on a measurement,
        and a low Piotroski score counts as a Short signal only if it would
        stay low with every unevaluated signal awarded.
        """
        greenblatt = cls.calculate_greenblatt_magic_formula(market, fin)
        piotroski = cls.calculate_piotroski_f_score(market, fin)
        sloan = cls.calculate_sloan_accruals(fin)
        beneish = cls.calculate_beneish_m_score(fin)
        altman = cls.calculate_altman_z_score(market, fin)
        sbc_data = cls.calculate_sbc_dilution_and_adjusted_fcf(fin)
        squeeze_data = cls.calculate_short_squeeze_risk_and_borrow_cost(market)
        insider_data = cls.calculate_insider_activity_sentiment(market, fin)

        spread = _roic_wacc_spread(fin)
        f_score = piotroski["piotroski_f_score"]

        # Long: F-Score >= 6, measured Altman not in distress, M-Score clean,
        # measured spread >= 0, no heavy dilution.
        is_long = (
            f_score >= 6
            and not beneish["is_manipulation_suspect"]
            and altman["altman_zone"] is not None
            and altman["altman_zone"] != "DISTRESS_ZONE"
            and spread is not None
            and spread >= 0.0
            and not sbc_data["is_sbc_dilution_heavy"]
        )

        # Short: measured value destroyer (spread < -2) OR Altman distress OR
        # Beneish manipulation OR a Piotroski score that stays <= 3 even with
        # every unevaluated signal passing OR heavy dilution OR high accruals.
        is_short = (
            (spread is not None and spread < -2.0)
            or beneish["is_manipulation_suspect"]
            or altman["altman_zone"] == "DISTRESS_ZONE"
            or piotroski["piotroski_f_score_ceiling"] <= 3
            or sbc_data["is_sbc_dilution_heavy"]
            or sloan["is_high_accrual_risk"]
        )

        return SourcedCandidate(
            ticker=market.listing_id or market.ticker,   # the stated listing when the record came from the data layer
            company_name=market.company_name,
            sector=market.sector,
            current_price=measured(market, "current_price"),
            greenblatt_roc=greenblatt["greenblatt_roc"],
            greenblatt_earnings_yield=greenblatt["greenblatt_earnings_yield"],
            magic_formula_combined_score=greenblatt["magic_formula_combined_score"],
            piotroski_f_score=f_score,
            piotroski_signals=piotroski["piotroski_signals"],
            sloan_accrual_ratio=sloan["sloan_accrual_ratio"],
            is_high_accrual_risk=sloan["is_high_accrual_risk"],
            beneish_m_score=beneish["beneish_m_score"],
            is_manipulation_suspect=beneish["is_manipulation_suspect"],
            altman_z_score=altman["altman_z_score"],
            altman_zone=altman["altman_zone"],
            sbc_adjusted_fcf_usd=sbc_data["sbc_adjusted_fcf_usd"],
            is_sbc_dilution_heavy=sbc_data["is_sbc_dilution_heavy"],
            is_short_squeeze_risk=squeeze_data["is_short_squeeze_risk"],
            borrow_fee_annual_pct=squeeze_data["borrow_fee_annual_pct"],
            insider_cluster_buying=insider_data["insider_cluster_buying"],
            insider_dumping=insider_data["insider_dumping"],
            is_sourced_long=is_long,
            is_sourced_short=is_short,
            # A chance/risk ratio needs a target and a stop; the screen has
            # neither (it used to write 3.5 / 3.2 / 2.0 keyed to its verdict).
            crv_estimate=None,
        )


# ---------------------------------------------------------------------------
# GREENBLATT AS A RANK, WHICH IS WHAT IT IS
#
# `ScreenerEngine.calculate_greenblatt_magic_formula` above computes one
# company's return on capital and earnings yield and then clamps each into a
# 0-100 band it calls, in its own comment, a "percentile rank approximation".
# The Magic Formula is not an absolute: it ranks a universe on each measure and
# sums the two ranks, lowest total best. An absolute cannot reproduce that, and
# Point 23 said so in its own docstring for as long as it has existed.
#
# Homm performs the rank against a SMALL PEER TABLE, not the whole market. His
# Lockheed case ranks six companies pulled from Gurufocus -- LMT, AMAT, HII, GD,
# ADI and BA -- and concludes "Lockheed Martin ist laut der Greenblatt-Formel
# die bestmoegliche Investition". SECTOR_PEER_TICKERS gives five same-sector
# peers, which with the company under analysis is the same shape as his table.
#
# COST: six tickers x (SEC XBRL financials + shares outstanding + price
# history), all disk-cached after the first call for a given date.
# ---------------------------------------------------------------------------

def _greenblatt_row(listing: str, as_of_date: str) -> Optional[Dict[str, Any]]:
    """One real, fully-provenanced row, or None when any input is not real.

    `listing` is SYMBOL:MIC. The statement amounts are converted into the
    listing's trading currency (fh.convert_statement_currency) before EBIT,
    debt and cash meet the market cap -- earnings yield divides one by the
    other, and a CAD filer's EBIT over its USD market value is not a yield.

    Every term is gated: a company missing net PP&E, working capital, shares,
    a price, EBIT, debt or cash is left OUT of the table rather than carried
    with a fabricated stand-in. A rank computed against invented peers is
    worse than no rank, which is why the older GreenblattScreenEngine peer
    rows ("PEER-1"/"Sector Peer A") were never wired into Point 23.

    The SEC share count is as-filed while the price history is split-adjusted
    to today; _gate_share_count drops the count when a split falls after
    as_of_date (or the split history could not be read), so the two legs of
    market cap are never on different bases.
    """
    from . import fundamentals_history as fh
    from .listings import ListingError, parse_listing

    try:
        lst = parse_listing(listing)
    except ListingError:
        return None
    ticker = lst.yahoo_symbol
    try:
        fin, _prov = fh.fetch_point_in_time_financials(ticker, as_of_date)
    except Exception:
        return None
    if fin is None:
        return None
    fin = fh.convert_statement_currency(fin, lst.currency)

    ebit = _ebit(fin)
    # Working capital used to be invented as 15% of total assets when the
    # current-asset/liability lines were untagged, and entered this table as
    # if filed; untagged debt/cash entered EV as 0.0.
    wc = measured(fin, "working_capital")
    nfa = measured(fin, "net_fixed_assets")
    debt = measured(fin, "total_debt")
    cash = measured(fin, "cash_and_equivalents")
    if ebit is None or wc is None or nfa is None or debt is None or cash is None:
        return None

    capital_employed = wc + nfa
    if capital_employed <= 0:
        return None

    # Same share-count and price gates as the market record (data_fetcher):
    # a dated count on the price history's split basis, and a fresh close on
    # or before as_of_date (by calendar day -- Yahoo stamps some bars at the
    # session open, which a raw `index <= as_of_date` used to drop).
    from .data_fetcher import _gate_share_count, _fresh_price_history, _price_in_listing_currency
    if not _price_in_listing_currency(lst):
        return None
    shares_res = fh.fetch_point_in_time_shares_outstanding(ticker, as_of_date)
    if not shares_res:
        return None
    shares, shares_prov = _gate_share_count(ticker, as_of_date, False, *shares_res)
    if shares is None:
        return None

    window = _fresh_price_history(ticker, as_of_date)
    if window is None or "Close" not in window.columns:
        return None
    price = float(window["Close"].iloc[-1])
    if price <= 0:
        return None

    market_cap = price * shares
    ev = market_cap + debt - cash
    if ev <= 0:
        return None

    return {
        "ticker": lst.id,
        "roc_pct": round((ebit / capital_employed) * 100.0, 2),
        "earnings_yield_pct": round((ebit / ev) * 100.0, 2),
        "shares_provenance": shares_prov,
    }


def compute_greenblatt_peer_rank(ticker: str, peers: List[str], as_of_date: str,
                                 min_table_size: int = 3) -> Dict[str, Any]:
    """Rank a company against its peers on Greenblatt's two measures.

    `ticker` and `peers` are listings (SYMBOL:MIC); see _greenblatt_row.

    Ranks are 1-based and independent per measure; the combined score is their
    sum, lowest best, which is Greenblatt's own construction. A table with fewer
    than `min_table_size` real rows produces no rank at all -- being "1 of 2" is
    not a screening result, and reporting it as one would be the fabrication
    this function exists to avoid.
    """
    universe = [ticker] + [p for p in peers if p and p.upper() != ticker.upper()]
    rows = [r for r in (_greenblatt_row(t, as_of_date) for t in universe) if r]

    if len(rows) < min_table_size or not any(r["ticker"].upper() == ticker.upper() for r in rows):
        return {
            "available": False,
            "reason": (f"only {len(rows)} of {len(universe)} companies had real, fully-provenanced "
                       f"Greenblatt inputs at {as_of_date} (need {min_table_size})"),
            "rows": rows,
        }

    by_roc = sorted(rows, key=lambda r: r["roc_pct"], reverse=True)
    by_ey = sorted(rows, key=lambda r: r["earnings_yield_pct"], reverse=True)
    roc_rank = {r["ticker"]: i + 1 for i, r in enumerate(by_roc)}
    ey_rank = {r["ticker"]: i + 1 for i, r in enumerate(by_ey)}
    for r in rows:
        r["roc_rank"] = roc_rank[r["ticker"]]
        r["earnings_yield_rank"] = ey_rank[r["ticker"]]
        r["combined_rank_score"] = roc_rank[r["ticker"]] + ey_rank[r["ticker"]]
    ordered = sorted(rows, key=lambda r: r["combined_rank_score"])
    overall = {r["ticker"]: i + 1 for i, r in enumerate(ordered)}
    me = next(r for r in rows if r["ticker"].upper() == ticker.upper())

    return {
        "available": True,
        "table_size": len(rows),
        "rows": ordered,
        "self": me,
        "self_overall_rank": overall[me["ticker"]],
    }


def format_greenblatt_peer_rank(result: Dict[str, Any]) -> str:
    """The table as one line the model can read, in Homm's own reporting shape."""
    if not result.get("available"):
        return (f"GREENBLATT_PEER_RANK: UNAVAILABLE -- {result.get('reason', 'no real peer table')}. "
                f"A data gap, not a finding.")
    me, n = result["self"], result["table_size"]
    table = "; ".join(
        f"{r['ticker']} ROC {r['roc_pct']:.1f}% (#{r['roc_rank']}), EY {r['earnings_yield_pct']:.1f}% "
        f"(#{r['earnings_yield_rank']})" for r in result["rows"]
    )
    return (f"GREENBLATT_PEER_RANK: {me['ticker']} is #{result['self_overall_rank']} of {n} on the combined "
            f"rank (ROC rank #{me['roc_rank']} + earnings-yield rank #{me['earnings_yield_rank']} = "
            f"{me['combined_rank_score']}, lowest best -- Greenblatt's own construction). "
            f"REAL PEER TABLE at this date: {table}")
