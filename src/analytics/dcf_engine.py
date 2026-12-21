"""
Discounted Cash Flow (DCF / FCFF) Financial Schedule Engine -- an explicit
forecast of dcf_forecast_years() years (HOMM_DCF_FORECAST_YEARS) and a terminal value.
Produces full multi-year Free Cash Flow to Firm schedules, WACC discounting,
perpetual terminal value, and sensitivity matrices matching institutional equity research.

Every company input is required and none has a default. A schedule whose
operating inputs were not all measured is not built (None); a value further
down the bridge that needs an input which is missing (net debt, the share
count, the traded price, a terminal value the perpetuity formula cannot
define) is None, and the text fields say UNAVAILABLE.
"""

from datetime import date
from typing import List, Dict, Any, Optional, Sequence
from pydantic import BaseModel, Field
import os

import numpy as np


# HOW MANY YEARS THE CASH FLOWS ARE FORECAST (2026-10-16). His theory: "Als
# Prognosezeitraum fuer den Cashflow empfiehlt sich grundsaetzlich eine mittlere
# Frist (circa drei bis fuenf Jahre). Denn wie verlaesslich koennen Sie den
# Cashflow eines Unternehmens fuer die naechsten zehn Jahre und mehr schaetzen?"
# (course-pdf-11.pdf p.7). The schedule forecast ten. HOMM_DCF_FORECAST_YEARS
# sets the horizon; the growth fades from its starting rate to the terminal
# rate over it, and the terminal value starts after it.
DEFAULT_FORECAST_YEARS = 10


def _check_forecast_years(years: int, name: str) -> int:
    # Two years at least: the growth fades from its first year to its last.
    if not 2 <= years <= 30:
        raise ValueError(f"{name}={years!r}: the forecast horizon must be 2-30 years")
    return years


def dcf_forecast_years() -> int:
    """The explicit forecast horizon in years: HOMM_DCF_FORECAST_YEARS, else
    DEFAULT_FORECAST_YEARS. A value outside 2-30 is refused, not clipped."""
    raw = os.environ.get("HOMM_DCF_FORECAST_YEARS", "").strip()
    return _check_forecast_years(int(raw) if raw else DEFAULT_FORECAST_YEARS, "HOMM_DCF_FORECAST_YEARS")


class DCFProjectionYear(BaseModel):
    """Detailed single-year financial projection row in the DCF schedule."""
    year_index: int
    calendar_year: int
    revenue: float
    revenue_growth_pct: float
    # None when the filer reports no gross profit or cost of revenue
    # (2026-10-16): these rows display the margin structure, and no cash
    # flow below is built from them.
    cogs: Optional[float]
    gross_profit: Optional[float]
    gross_margin_pct: Optional[float]
    sga: Optional[float]
    ebit: float
    operating_margin_pct: float
    effective_tax_rate_pct: float
    taxes: float
    nopat: float
    depreciation_amortization: float
    capex: float
    working_capital_change: float
    free_cash_flow_to_firm: float  # FCFF = NOPAT + D&A - Capex - Change in NWC
    discount_period: float
    discount_factor: float
    present_value: float


class DCFValuationResult(BaseModel):
    """Complete DCF financial schedule and valuation outcome.

    Every Optional value is None when it could not be computed -- never 0.0.
    A 0.0 equity value or per-share value is a computed one: enterprise value
    at or below net debt, floored at zero by limited liability.
    """
    ticker: str
    valuation_date: str
    currency: Optional[str] = None  # None: the reporting currency was not supplied
    # The scale of every amount below and in projections_10y (2026-10-06:
    # total_debt and cash used to be in currency units beside a net debt and
    # an enterprise value in millions). Per-share values are in `currency`
    # per share; shares_outstanding is a count of shares.
    amounts_scale: str = Field(default="millions", description="Every amount is in millions of `currency`")
    current_share_price: Optional[float]
    shares_outstanding: Optional[float]
    wacc_pct: float
    terminal_growth_pct: float
    # One row per forecast year -- `forecast_years` of them (the name predates
    # the horizon becoming a parameter, 2026-10-16).
    projections_10y: List[DCFProjectionYear]
    forecast_years: int = DEFAULT_FORECAST_YEARS
    cumulative_pv_explicit_fcf: float
    terminal_year_fcf: float
    terminal_value: Optional[float]
    pv_terminal_value: Optional[float]
    enterprise_value: Optional[float]
    total_debt: Optional[float]
    cash_and_equivalents: Optional[float]
    net_debt: Optional[float]
    implied_equity_value: Optional[float]
    implied_fair_value_per_share: Optional[float]
    upside_downside_pct: Optional[float]
    conservative_macro_target_price: Optional[float] = None
    macro_discount_pct: Optional[float] = None
    macro_discount_rationale: str
    sensitivity_wacc_steps: List[float] = Field(default_factory=list)
    sensitivity_growth_steps: List[float] = Field(default_factory=list)
    # [wacc_idx][growth_idx]; a cell is None where WACC <= terminal growth
    # (the perpetuity is undefined there).
    sensitivity_fair_values: List[List[Optional[float]]] = Field(default_factory=list)
    model_assumptions_summary: str


class DCFEngine:
    """Institutional Discounted Cash Flow valuation engine."""

    @staticmethod
    def build_10y_schedule(
        ticker: str,
        *,
        current_price: Optional[float],
        shares_outstanding: Optional[float],
        base_revenue: Optional[float],
        base_ebit_margin_pct: Optional[float],
        base_gross_margin_pct: Optional[float],
        initial_revenue_growth_pct: Optional[float],
        terminal_revenue_growth_pct: Optional[float],
        wacc_pct: Optional[float],
        terminal_growth_pct: float,
        effective_tax_rate_pct: Optional[float],
        capex_to_revenue_pct: Optional[float],
        da_to_revenue_pct: Optional[float],
        nwc_change_to_revenue_pct: Optional[float],
        total_debt: Optional[float],
        cash_and_equivalents: Optional[float],
        factor_8_cost_score: Optional[float] = None,
        factor_9_gov_score: Optional[float] = None,
        macro_discount_pct: Optional[float] = None,
        start_year: Optional[int] = None,
        valuation_date: Optional[str] = None,
        currency: Optional[str] = None,
        initial_growth_basis: Optional[str] = None,
        forecast_years: Optional[int] = None,
        tax_basis: Optional[str] = None,
        bridge_basis: Optional[str] = None,
        terminal_capex_floor_pct: Optional[float] = None,
        terminal_capex_floor_basis: Optional[str] = None,
        revenue_growth_path: Optional[Sequence[float]] = None,
        ebit_margin_path: Optional[Sequence[float]] = None,
    ) -> Optional[DCFValuationResult]:
        """
        Builds a Free Cash Flow to Firm (FCFF) valuation schedule over `forecast_years`
        years (None: dcf_forecast_years(), HOMM_DCF_FORECAST_YEARS) -- the name
        predates the horizon becoming a parameter (2026-10-16).

        Returns None when any operating input of the schedule is None:
        base_revenue, base_ebit_margin_pct,
        initial_revenue_growth_pct, terminal_revenue_growth_pct, wacc_pct,
        effective_tax_rate_pct, capex_to_revenue_pct, da_to_revenue_pct,
        nwc_change_to_revenue_pct. None of them has a default: they used to
        default to 30.0 / 6.0 / 2.5 / 7.5 / 21.0 / 3.5 / 3.2 / 0.5, and every
        caller relied on those for the growth, tax, capex, D&A and NWC inputs,
        so every schedule was built from the same typed-in company.

        base_gross_margin_pct is required too, but None is not "no DCF"
        (2026-10-16): it only displays the margin structure (the rows' COGS,
        gross profit and SG&A, None without it); no cash flow is built from it,
        and a filer that reports no gross profit (P&G, Caterpillar) used to get
        no DCF at all.

        Units: base_revenue, total_debt and cash_and_equivalents are amounts
        in units of `currency` as filed (65.4e9 for 65.4 billion) and
        shares_outstanding is a count of shares; the schedule and every
        amount on the result are in millions of `currency`. Until 2026-10-06
        the scale was guessed -- inputs above 1e6 read as units and divided by
        a million, smaller ones as already in millions -- so a company with
        revenue under a million would have been valued a millionfold too high.
        Every *_pct input is a percentage (21.0 for 21%).
        nwc_change_to_revenue_pct is net working capital as a percentage of
        revenue (working-capital intensity); each year's change in NWC is
        that ratio x revenue x the year's growth rate.

        terminal_growth_pct is the method's perpetual-growth design
        parameter, not a measurement; it is required and has no default.

        Further down the bridge, a missing input leaves its own outputs None
        rather than the whole schedule: total_debt or cash_and_equivalents ->
        no net debt, equity or per-share value; shares_outstanding -> no
        per-share value or sensitivity grid; current_price -> no upside;
        WACC at or below terminal growth -> no terminal value (the perpetuity
        is undefined), hence no enterprise value either. None of these is
        clamped into range any more: the WACC used to be floored at 2%, the
        terminal growth clipped to 0.5pp below WACC (while the summary still
        printed the unclipped rate) and the gross margin floored at 5%.

        Corrected 2026-09-26: `valuation_date` no longer defaults to one case
        study's analysis date (an undated run is as of today), `start_year`
        follows the valuation date, a missing share count is no longer
        re-derived as revenue x 1.5 / price, and Factor 8/9 scores no longer
        default to 5.0 -- the macro haircut is applied only from real scores
        or an explicit discount. `currency` is None unless the caller knows
        the reporting currency (it used to default to "USD" for every company).
        """
        if terminal_growth_pct is None:
            raise ValueError("terminal_growth_pct is the DCF's perpetual-growth design parameter "
                             "and must be given explicitly")
        # Every operating input measured, or no schedule. Spelled out (not
        # `any(v is None ...)`) so the type checker sees each one narrowed.
        if (base_revenue is None or base_ebit_margin_pct is None
                or initial_revenue_growth_pct is None or terminal_revenue_growth_pct is None
                or wacc_pct is None or effective_tax_rate_pct is None or capex_to_revenue_pct is None
                or da_to_revenue_pct is None or nwc_change_to_revenue_pct is None):
            return None
        if wacc_pct <= -100.0:
            raise ValueError(f"wacc_pct={wacc_pct} cannot discount anything (1 + WACC <= 0)")

        if not valuation_date:
            valuation_date = date.today().isoformat()
        if start_year is None:
            # Year 1 of the schedule is the valuation year itself.
            start_year = int(valuation_date[:4]) - 1
        ccy = currency if currency else "[currency UNAVAILABLE]"
        n_years = (_check_forecast_years(forecast_years, "forecast_years") if forecast_years is not None
                   else dcf_forecast_years())
        # A year-by-year path in place of the linear fade or the held margin
        # (2026-10-17, for a step's own scenario: step_tools.dcf_valuation).
        for name, path in (("revenue_growth_path", revenue_growth_path), ("ebit_margin_path", ebit_margin_path)):
            if path is not None and len(path) != n_years:
                raise ValueError(f"{name} has {len(path)} years for a {n_years}-year forecast")

        # Units of currency in, millions out -- one conversion, never guessed.
        rev_m = base_revenue / 1e6
        debt_m = None if total_debt is None else total_debt / 1e6
        cash_m = None if cash_and_equivalents is None else cash_and_equivalents / 1e6

        shares_est = shares_outstanding if (shares_outstanding is not None and shares_outstanding > 0.0) else None
        shares_m = None if shares_est is None else shares_est / 1e6
        price = current_price if (current_price is not None and current_price > 0) else None

        projections: List[DCFProjectionYear] = []
        # (FCFF, discount period) unrounded: the terminal value and the
        # sensitivity grid are computed from these, never from the rows,
        # which are rounded for display (2026-10-06: rows rounded to 0.1m fed
        # the terminal value, which a small company's cash flows round to 0).
        fcff_path: List[tuple] = []
        cumulative_pv = 0.0
        current_rev = rev_m
        wacc = wacc_pct / 100.0
        t_growth = terminal_growth_pct / 100.0
        tax_rate = effective_tax_rate_pct / 100.0

        last_capex = 0.0  # the last forecast year's, for the terminal year
        # Linear fade of revenue growth rate from initial to terminal over the
        # explicit forecast: 0.0 in year 1, 1.0 in the last year.
        for yr_idx in range(1, n_years + 1):
            cal_year = start_year + yr_idx
            fade_factor = (yr_idx - 1) / (n_years - 1)
            growth_rate = (float(revenue_growth_path[yr_idx - 1]) if revenue_growth_path is not None else
                           initial_revenue_growth_pct + fade_factor * (terminal_revenue_growth_pct - initial_revenue_growth_pct))

            # Project Revenue
            current_rev = current_rev * (1.0 + growth_rate / 100.0)

            # Margins, both held at their measured base (the operating margin
            # already cycle-normalized when the company is at a trough,
            # target_price._cycle_normalized_ebit_margin). Until 2026-10-07
            # the operating margin drifted up by 0.5pp by year 10 for any
            # profitable company -- an assumption with no measurement and no
            # course rule behind it, where the course says "Schaetzen Sie aber
            # konservativ und vorsichtig" (course-pdf-11 S2).
            gross_margin = base_gross_margin_pct
            op_margin = float(ebit_margin_path[yr_idx - 1]) if ebit_margin_path is not None else base_ebit_margin_pct

            ebit = current_rev * (op_margin / 100.0)
            cogs = gross_profit = sga = None
            if gross_margin is not None:
                cogs = current_rev * (1.0 - gross_margin / 100.0)
                gross_profit = current_rev - cogs
                # Every operating cost between gross profit and EBIT; negative
                # when the measured gross margin sits below the operating margin.
                sga = gross_profit - ebit

            # Tax & NOPAT. No tax on an operating loss (the model carries no
            # loss carry-forward asset) -- a modelling convention, not a gap.
            taxes = ebit * tax_rate if ebit > 0 else 0.0
            nopat = ebit - taxes

            # D&A, Capex, NWC
            da = current_rev * (da_to_revenue_pct / 100.0)
            capex = current_rev * (capex_to_revenue_pct / 100.0)
            nwc_change = current_rev * (nwc_change_to_revenue_pct / 100.0) * (growth_rate / 100.0)

            fcff = nopat + da - capex - nwc_change
            last_capex = capex

            # Discounting (mid-year convention: t - 0.5)
            discount_period = float(yr_idx) - 0.5
            discount_factor = 1.0 / ((1.0 + wacc) ** discount_period)
            pv = fcff * discount_factor
            cumulative_pv += pv
            fcff_path.append((fcff, discount_period))

            projections.append(
                DCFProjectionYear(
                    year_index=yr_idx,
                    calendar_year=cal_year,
                    revenue=round(current_rev, 1),
                    revenue_growth_pct=round(growth_rate, 2),
                    cogs=None if cogs is None else round(cogs, 1),
                    gross_profit=None if gross_profit is None else round(gross_profit, 1),
                    gross_margin_pct=None if gross_margin is None else round(gross_margin, 2),
                    sga=None if sga is None else round(sga, 1),
                    ebit=round(ebit, 1),
                    operating_margin_pct=round(op_margin, 2),
                    effective_tax_rate_pct=effective_tax_rate_pct,
                    taxes=round(taxes, 1),
                    nopat=round(nopat, 1),
                    depreciation_amortization=round(da, 1),
                    capex=round(capex, 1),
                    working_capital_change=round(nwc_change, 1),
                    free_cash_flow_to_firm=round(fcff, 1),
                    discount_period=discount_period,
                    discount_factor=round(discount_factor, 4),
                    present_value=round(pv, 1),
                )
            )

        # Terminal Value Calculation (Gordon growth; undefined unless WACC > g)
        last_fcff = fcff_path[-1][0]
        # THE TERMINAL YEAR'S REINVESTMENT (2026-10-17). The perpetuity grows
        # the last forecast year's cash flow forever, so its capex must at
        # least replace what it depreciates: a business cannot depreciate more
        # than it reinvests for ever. Until this date a trough year's gap was
        # capitalised -- 15.7% of revenue in D&A against 2.6% in capex for a
        # miner with its largest mine on standby. ENGINEERING JUDGMENT, under
        # "Schaetzen Sie aber konservativ und vorsichtig" (course-pdf-11 p.10);
        # the forecast years keep their measured ratios.
        # The floor is the year's depreciation -- D&A less the amortization of
        # acquired intangibles, which no capex replaces -- where the caller
        # measured it (terminal_capex_floor_pct), else all of D&A.
        floor_pct = da_to_revenue_pct if terminal_capex_floor_pct is None else terminal_capex_floor_pct
        depreciation_surplus = max(0.0, current_rev * floor_pct / 100.0 - last_capex)
        terminal_base_fcff = last_fcff - depreciation_surplus
        terminal_year_fcf = terminal_base_fcff * (1.0 + t_growth)
        if wacc > t_growth:
            terminal_value = terminal_year_fcf / (wacc - t_growth)
            pv_terminal_value = terminal_value / ((1.0 + wacc) ** float(n_years))
            enterprise_val = cumulative_pv + pv_terminal_value
        else:
            terminal_value = pv_terminal_value = enterprise_val = None

        net_debt = (debt_m - cash_m) if (debt_m is not None and cash_m is not None) else None
        # Limited liability: equity is worth nothing, not less than nothing,
        # when enterprise value sits at or below net debt.
        equity_val = (max(0.0, enterprise_val - net_debt)
                      if (enterprise_val is not None and net_debt is not None) else None)

        fair_value_per_share = (round(equity_val / shares_m, 2)
                                if (equity_val is not None and shares_m is not None) else None)
        upside_downside = (round(((fair_value_per_share - price) / price) * 100.0, 1)
                           if (fair_value_per_share is not None and price is not None) else None)

        # What stopped the per-share value, for the report text.
        if terminal_value is None:
            per_share_gap = (f"the terminal value is undefined: WACC {wacc_pct:.2f}% is not above "
                             f"terminal growth {terminal_growth_pct:.2f}%")
        elif net_debt is None:
            per_share_gap = "total debt or cash was UNAVAILABLE, so net debt and equity value are unknown"
        elif shares_m is None:
            per_share_gap = "the share count was UNAVAILABLE"
        else:
            per_share_gap = None

        # 5x5 Sensitivity Matrix -- per-share values, so only with a real share
        # count and a known net debt.
        wacc_spread = [-1.5, -0.75, 0.0, +0.75, +1.5]
        growth_spread = [-0.5, -0.25, 0.0, +0.25, +0.5]
        sens_wacc_steps: List[float] = []
        sens_growth_steps: List[float] = []
        sens_matrix: List[List[Optional[float]]] = []
        if shares_m is not None and net_debt is not None:
            sens_wacc_steps = [round(wacc_pct + s, 2) for s in wacc_spread]
            sens_growth_steps = [round(terminal_growth_pct + s, 2) for s in growth_spread]

        for sw in sens_wacc_steps:
            assert shares_m is not None and net_debt is not None  # the grid exists only with both
            row: List[Optional[float]] = []
            sw_dec = sw / 100.0
            for sg in sens_growth_steps:
                sg_dec = sg / 100.0
                if sw_dec <= sg_dec or sw_dec <= -1.0:
                    row.append(None)  # perpetuity undefined at this WACC/growth pair
                    continue
                # Recalculate PV with sensitive WACC
                cum_pv_sens = sum(f / ((1.0 + sw_dec) ** period) for f, period in fcff_path)
                tv_sens = (terminal_base_fcff * (1.0 + sg_dec)) / (sw_dec - sg_dec)
                pv_tv_sens = tv_sens / ((1.0 + sw_dec) ** float(n_years))
                ev_sens = cum_pv_sens + pv_tv_sens
                eq_sens = max(0.0, ev_sens - net_debt)
                row.append(round(eq_sens / shares_m, 2))
            sens_matrix.append(row)

        # Dynamic Macro & Execution Risk Haircut (Dual Target Price)
        if macro_discount_pct is not None:
            disc_pct = max(0.0, min(60.0, macro_discount_pct))
            disc_basis = "an explicit macro discount"
        elif factor_8_cost_score is not None and factor_9_gov_score is not None:
            gov_risk_penalty = max(0.0, (10.0 - factor_9_gov_score) * 3.5)
            cost_risk_penalty = max(0.0, (10.0 - factor_8_cost_score) * 2.5)
            disc_pct = round(min(50.0, gov_risk_penalty + cost_risk_penalty), 1)
            disc_basis = (f"Factor 9 Gov Risk: {factor_9_gov_score:.1f}/10, "
                          f"Factor 8 Cost Inflation: {factor_8_cost_score:.1f}/10")
        else:
            disc_pct = None
            disc_basis = None

        if fair_value_per_share is None:
            conservative_target = None
            macro_rationale = (f"No per-share value: {per_share_gap}, so neither the DCF fair value per "
                               f"share nor a conservative target was computed.")
        elif disc_pct is None:
            conservative_target = None
            macro_rationale = ("No conservative target: Factors 8 and 9 were not scored in this run and no "
                               "explicit macro discount was given.")
        else:
            conservative_target = round(fair_value_per_share * (1.0 - (disc_pct / 100.0)), 2)
            macro_rationale = (
                f"Applied {disc_pct:.1f}% conservative macro/execution discount ({disc_basis}) "
                f"yielding a tactical price target of {ccy} {conservative_target:,.2f} vs pure DCF fair value of {ccy} {fair_value_per_share:,.2f}."
            )

        if fair_value_per_share is None:
            value_line = f"Implied Fair Value per share UNAVAILABLE ({per_share_gap})"
        elif upside_downside is None:
            value_line = (f"Implied Fair Value of {ccy} {fair_value_per_share:,.2f} "
                          f"(Current Price UNAVAILABLE, no upside computed)")
        else:
            value_line = (f"Implied Fair Value of {ccy} {fair_value_per_share:,.2f} "
                          f"vs Current Price {ccy} {price:,.2f} ({upside_downside:+.1f}%)")
        tv_line = (f"PV of Terminal Value = {ccy} {pv_terminal_value:,.0f}m" if pv_terminal_value is not None
                   else "PV of Terminal Value UNAVAILABLE (WACC not above terminal growth)")
        growth_basis = f" ({initial_growth_basis})" if initial_growth_basis else ""
        summary = (
            f"{n_years}-Year DCF Model for {ticker}: {value_line}. "
            f"Model parameters: WACC = {wacc_pct:.1f}%, Terminal Growth = {terminal_growth_pct:.1f}% (the inflation "
            f"target, capped by GDP growth: course-pdf-11 S2), "
            + (f"revenue growth by year {', '.join(f'{g:.1f}%' for g in revenue_growth_path)}, "
               if revenue_growth_path is not None else
               f"initial revenue growth {initial_revenue_growth_pct:.1f}%{growth_basis} fading to "
               f"{terminal_revenue_growth_pct:.1f}%, ")
            + (f"operating margin by year {', '.join(f'{m:.1f}%' for m in ebit_margin_path)}, "
               if ebit_margin_path is not None else
               f"gross margin {base_gross_margin_pct:.1f}% and operating margin {base_ebit_margin_pct:.1f}%, both held "
               f"at their base, " if base_gross_margin_pct is not None else
               f"operating margin {base_ebit_margin_pct:.1f}% held at its base (no gross margin measured; no cash "
               f"flow uses it), ") +
            f"capex {capex_to_revenue_pct:.1f}% / D&A {da_to_revenue_pct:.1f}% / operating NWC "
            f"{nwc_change_to_revenue_pct:.1f}% of revenue"
            + (f" (in the terminal year capex is raised to {floor_pct:.1f}% of revenue, "
               f"{terminal_capex_floor_basis or 'its D&A'}: no business depreciates more than it reinvests "
               f"forever)" if depreciation_surplus > 0 else "")
            + f", tax {effective_tax_rate_pct:.1f}%{f' ({tax_basis})' if tax_basis else ''}. "
            + (f"Net debt: {bridge_basis}. " if bridge_basis else "") +
            f"Cumulative {n_years}Y PV of FCFF = {ccy} {cumulative_pv:,.0f}m, {tv_line}."
        )

        def _r(v: Optional[float], nd: int = 2) -> Optional[float]:
            return None if v is None else round(v, nd)

        return DCFValuationResult(
            ticker=ticker.upper(),
            valuation_date=valuation_date,
            currency=currency if currency else None,
            current_share_price=price,
            shares_outstanding=shares_est,
            wacc_pct=wacc_pct,
            terminal_growth_pct=terminal_growth_pct,
            projections_10y=projections,
            forecast_years=n_years,
            cumulative_pv_explicit_fcf=round(cumulative_pv, 2),
            terminal_year_fcf=round(terminal_year_fcf, 2),
            terminal_value=_r(terminal_value),
            pv_terminal_value=_r(pv_terminal_value),
            enterprise_value=_r(enterprise_val),
            total_debt=_r(debt_m),
            cash_and_equivalents=_r(cash_m),
            net_debt=_r(net_debt),
            implied_equity_value=_r(equity_val),
            implied_fair_value_per_share=fair_value_per_share,
            upside_downside_pct=upside_downside,
            conservative_macro_target_price=conservative_target,
            macro_discount_pct=disc_pct,
            macro_discount_rationale=macro_rationale,
            sensitivity_wacc_steps=sens_wacc_steps,
            sensitivity_growth_steps=sens_growth_steps,
            sensitivity_fair_values=sens_matrix,
            model_assumptions_summary=summary,
        )


# ---------------------------------------------------------------------------
# WHAT THE PRICE ALREADY ASSUMES
#
# Point 26 asks Homm's "Was ist bereits im Kurs abgebildet?" and answered it
# with realised quarterly momentum -- what the company has just done, which is
# a different quantity from what the market has already paid for.
#
# The direct answer is a reverse DCF: hold every other assumption fixed and
# solve for the revenue growth at which the model's fair value equals the
# traded price. That growth rate IS what is priced in. No consensus-estimate
# feed is wired into this engine (and none of the wired sources carries one),
# but this needs none: it is the same DCF the engine already runs, inverted.
# ---------------------------------------------------------------------------

def solve_implied_revenue_growth(
    *,
    low_pct: float = -30.0,
    high_pct: float = 60.0,
    tolerance_pct: float = 0.05,
    max_iterations: int = 40,
    **dcf_kwargs,
) -> Optional[Dict[str, Any]]:
    """The revenue growth at which this DCF prints the traded price.

    `dcf_kwargs` are build_10y_schedule's arguments, every required one
    included, except initial_revenue_growth_pct -- the unknown this solves
    for. A missing argument raises TypeError here; it is not read as
    "unsolvable".

    Returns None when the DCF cannot produce a per-share value at all (an
    operating input, net debt, the share count or the traded price is
    unavailable, or the terminal value is undefined).

    Returns {"solved": False, ...} when the price cannot be reached anywhere
    in the bracket -- which is itself a finding, not a gap: a price no growth
    rate in [-30%, +60%] can justify is being held up by something the model
    does not contain.
    """
    price = dcf_kwargs.get("current_price")
    if price is None or price <= 0:
        return None
    # The growth solved for is the first forecast year's; it fades to the
    # terminal revenue growth over this many years.
    horizon = dcf_kwargs.get("forecast_years")
    horizon = horizon if horizon is not None else dcf_forecast_years()

    def _value_at(growth_pct: float) -> Optional[float]:
        res = DCFEngine.build_10y_schedule(**{**dcf_kwargs, "initial_revenue_growth_pct": growth_pct})
        return None if res is None else res.implied_fair_value_per_share

    v_low, v_high = _value_at(low_pct), _value_at(high_pct)
    if v_low is None or v_high is None:
        return None
    if not (min(v_low, v_high) <= price <= max(v_low, v_high)):
        return {
            "solved": False,
            "reason": (f"no revenue growth between {low_pct:+.0f}% and {high_pct:+.0f}% reproduces the traded "
                       f"price of {price:.2f} (that bracket spans fair values {v_low:.2f} to {v_high:.2f})"),
            "bracket_low_value": round(v_low, 2),
            "bracket_high_value": round(v_high, 2),
        }

    lo, hi = (low_pct, high_pct) if v_low <= v_high else (high_pct, low_pct)
    for _ in range(max_iterations):
        mid = (lo + hi) / 2.0
        v = _value_at(mid)
        if v is None:
            return None
        if abs(v - price) <= max(0.01, price * 0.001):
            return {"solved": True, "implied_revenue_growth_pct": round(mid, 2),
                    "fair_value_at_solution": round(v, 2), "traded_price": round(price, 2),
                    "forecast_years": horizon}
        if v < price:
            lo = mid
        else:
            hi = mid
        if abs(hi - lo) < tolerance_pct:
            break
    mid = (lo + hi) / 2.0
    v = _value_at(mid)
    return {"solved": True, "implied_revenue_growth_pct": round(mid, 2),
            "fair_value_at_solution": round(v, 2) if v is not None else None,
            "traded_price": round(price, 2), "forecast_years": horizon}
