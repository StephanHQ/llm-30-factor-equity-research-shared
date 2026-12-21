"""
Excel Exporter for Florian Homm's 30-step analysis.
Generates structured multi-tab .xlsx workbooks with financial formatting.
"""

import math
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from typing import Any, Optional, TypeGuard
from ..schemas.factor import check_note, outcome_label
from ..schemas.report import Homm30FactorReport
from ..report_paths import reports_dir


# A value that was not measured is written as the absence it is -- never as a
# number, and never as an empty cell that a formula would read as zero. Prices,
# per-share values and multiples of 0.0 are the engines' "not computed" mark
# (the DCF used to leave its fair value at 0.0 without a share count), so they
# are written only when positive.
NA = "UNAVAILABLE"


def _is_num(value: Any) -> TypeGuard[float]:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value))


def _ccy(code: Optional[str]) -> str:
    """The currency code written before an amount ("USD "); amounts used to be
    printed with "$" whatever currency they were in."""
    return f"{code} " if code else "(currency not stated) "


def _fmt(value: Any, spec: str, prefix: str = "", suffix: str = "") -> str:
    return f"{prefix}{value:{spec}}{suffix}" if _is_num(value) else NA


def _positive(value: Any) -> Optional[float]:
    return float(value) if _is_num(value) and value > 0 else None


def _num_or_na(value: Any):
    """A numeric cell: the number itself, or UNAVAILABLE."""
    return value if _is_num(value) else NA


def _multiple(value: Any) -> str:
    """n/a when missing; n/m (not meaningful) when measured but zero or negative."""
    if not _is_num(value):
        return "n/a"
    return f"{value:.1f}x" if value > 0 else "n/m"


class ExcelReportExporter:
    """Exports a Homm30FactorReport into a styled, professional Excel workbook."""

    # Colors
    HEADER_FILL = PatternFill(start_color="0B192C", end_color="0B192C", fill_type="solid")
    SUBHEADER_FILL = PatternFill(start_color="1E3E62", end_color="1E3E62", fill_type="solid")
    ZEBRA_FILL = PatternFill(start_color="F5F7FA", end_color="F5F7FA", fill_type="solid")
    WHITE_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    BOLD_FONT = Font(name="Calibri", size=11, bold=True)
    REGULAR_FONT = Font(name="Calibri", size=11)
    TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="0B192C")
    
    THIN_BORDER = Border(
        left=Side(style="thin", color="CCCCCC"),
        right=Side(style="thin", color="CCCCCC"),
        top=Side(style="thin", color="CCCCCC"),
        bottom=Side(style="thin", color="CCCCCC"),
    )

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or reports_dir()
        os.makedirs(self.output_dir, exist_ok=True)

    def export_report(self, report: Homm30FactorReport, filename: Optional[str] = None) -> str:
        """Export full 30-factor report to Excel (.xlsx)."""
        if not filename:
            filename = f"{report.ticker}_homm_30factor_analysis.xlsx"
        filepath = os.path.join(self.output_dir, filename)

        wb = openpyxl.Workbook()
        # Remove default sheet
        if wb.active is not None:
            wb.remove(wb.active)

        # Tab 1: Executive Summary
        self._build_summary_sheet(wb, report)

        # Tab 2: Peer Comparables (Factor 11)
        if report.peer_benchmarking_matrix:
            self._build_peer_matrix_sheet(wb, report.peer_benchmarking_matrix)

        # Tab 3: DCF Financial Model (Factor 15)
        if report.dcf_valuation_result:
            self._build_dcf_sheet(wb, report.dcf_valuation_result)

        # Tab 4: SOTP Valuation (Factor 15)
        if report.sotp_valuation_result:
            self._build_sotp_sheet(wb, report.sotp_valuation_result)

        # Tab 5: Greenblatt Magic Formula Screen (Point 23)
        if report.greenblatt_screen_result:
            self._build_greenblatt_sheet(wb, report.greenblatt_screen_result)

        # Tab 6: Buy-and-Build M&A Multiple Arbitrage (if applicable)
        if getattr(report, "ma_arbitrage_result", None):
            self._build_ma_arbitrage_sheet(wb, report.ma_arbitrage_result)

        # Tab 7: Macro (Factors 1-10)
        self._build_factor_sheet(wb, "Macro (1-10)", report.macro_factors)

        # Tab 8: Micro (Factors 11-20)
        self._build_factor_sheet(wb, "Micro (11-20)", report.micro_factors)

        # Tab 9: Verification (Points 21-30), which run on demand (2026-11-01)
        self._build_factor_sheet(wb, "Verification (21-30)", report.verification_points,
                                 empty_note=report.steps_run)

        # Tab 10: what the run could and could not measure
        self._build_coverage_sheet(wb, report)

        wb.save(filepath)
        return filepath

    def _build_summary_sheet(self, wb: openpyxl.Workbook, report: Homm30FactorReport) -> None:
        ws = wb.create_sheet(title="Executive Summary")
        ws.views.sheetView[0].showGridLines = True

        ws["A1"] = f"Florian Homm 30-Factor Stock Analysis: {report.ticker}"
        ws["A1"].font = self.TITLE_FONT

        ws["A3"] = "Company Name:"
        ws["B3"] = report.company_name or NA
        ws["A4"] = "Sector:"
        ws["B4"] = report.sector or NA
        ws["A5"] = "Analysis Date:"
        ws["B5"] = report.analysis_date

        # No overall verdict (user decision 2026-10-15: the engine is the
        # analysis alone); the run's status says whether every step was written.
        ws["A7"] = "Run Status:"
        ws["A7"].font = self.BOLD_FONT
        ws["B7"] = report.run_status + (": " + " | ".join(report.incomplete_reasons)
                                        if report.incomplete_reasons else "")
        ws["B7"].alignment = Alignment(wrap_text=True, vertical="top")
        cov = report.coverage
        ws["A8"] = "Coverage:"
        ws["B8"] = (f"{cov.evaluated} evaluated, {cov.not_computable} not computable, "
                    f"{cov.not_evaluable} not evaluable, {cov.incomplete} incomplete (see the Coverage tab)")

        if report.archetype_profile:
            ws["A10"] = "Archetype Classification:"
            ws["A10"].font = self.BOLD_FONT
            ws["A11"] = "Investment Category:"
            ws["B11"] = report.archetype_profile.archetype
            ws["A12"] = "Lifecycle Phase:"
            ws["B12"] = report.archetype_profile.corporate_lifecycle_phase or NA
            ws["A13"] = "Capital Allocation:"
            ws["B13"] = report.archetype_profile.capital_allocation_regime or NA
            ws["A14"] = "Dominant Catalyst:"
            ws["B14"] = report.archetype_profile.dominant_catalyst or NA
            ws["A15"] = "Primary Kill-Factor:"
            ws["B15"] = report.archetype_profile.primary_kill_factor or NA
            # Target, stop and CRV are None unless the resolver named a real
            # target source. The thesis the points verified (Factor 15's
            # central scenario) where it differs from Step 1's (2026-10-18),
            # Step 1's own target on the row below it.
            step1 = report.archetype_profile
            ap = report.verified_thesis or step1
            has_target = bool(ap.target_price_source) and ap.target_price_source != "UNAVAILABLE"
            ws["A16"] = "Risk-Reward Ratio (CRV):"
            ws["B16"] = _fmt(ap.crv_ratio, ".1f", suffix=":1") if has_target else NA
            ws["A17"] = "Target Price / Source:"
            ws["B17"] = f"{_fmt(_positive(ap.target_price), ',.2f', prefix=_ccy(report.trading_currency)) if has_target else NA} ({ap.target_price_source or NA})"
            if report.verified_thesis is not None:
                ws["A18"] = "Step 1's target, before the factors ran:"
                ws["B18"] = (f"{_fmt(_positive(step1.target_price), ',.2f', prefix=_ccy(report.trading_currency))} "
                             f"({step1.target_price_source or NA}), CRV {_fmt(step1.crv_ratio, '.1f', suffix=':1')}")

        # Adjust columns
        ws.column_dimensions["A"].width = 38
        ws.column_dimensions["B"].width = 45

    def _build_factor_sheet(
        self,
        wb: openpyxl.Workbook,
        title: str,
        factors: list,
        empty_note: Optional[str] = None,
    ) -> None:
        ws = wb.create_sheet(title=title)
        ws.views.sheetView[0].showGridLines = True

        headers = ["Factor ID", "Factor Name", "State", "Independent Check", "Conclusion", "Analytical Reasoning / Premises", "Cryptographic Citations (SHA-256)"]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.fill = self.HEADER_FILL
            cell.font = self.WHITE_FONT
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        ws.row_dimensions[1].height = 28

        for row_idx, factor in enumerate(factors, 2):
            fill = self.ZEBRA_FILL if row_idx % 2 == 0 else PatternFill(fill_type=None)

            c1 = ws.cell(row=row_idx, column=1, value=factor.factor_id)
            c2 = ws.cell(row=row_idx, column=2, value=factor.factor_name)
            # The step's state (EVALUATED, NOT COMPUTABLE, NOT EVALUABLE,
            # INCOMPLETE) and what the independent check found. No grade.
            concl = factor.conclusion
            c3 = ws.cell(row=row_idx, column=3, value=outcome_label(factor))
            c4 = ws.cell(row=row_idx, column=4, value=check_note(factor))
            c5 = ws.cell(row=row_idx, column=5, value=(concl.summary if concl else "") or NA)

            if factor.structured_premises:
                premises_text = "\n".join([p.format_causal_narrative() if hasattr(p, "format_causal_narrative") else str(p) for p in factor.structured_premises])
            else:
                premises_text = "\n".join(factor.analytical_reasoning.structured_premises)
            c6 = ws.cell(row=row_idx, column=6, value=premises_text)

            citations_text = "\n".join([f"[{g.source_type}] {g.exact_verbatim_quote}" for g in factor.grounding_evidence])
            c7 = ws.cell(row=row_idx, column=7, value=citations_text)

            for col in (c1, c2, c3, c4, c5, c6, c7):
                col.font = self.REGULAR_FONT
                col.border = self.THIN_BORDER
                if fill.fill_type:
                    col.fill = fill

            c1.alignment = Alignment(horizontal="center", vertical="top")
            c3.alignment = Alignment(horizontal="center", vertical="top")
            c4.alignment = Alignment(wrap_text=True, vertical="top")
            c5.alignment = Alignment(wrap_text=True, vertical="top")
            c6.alignment = Alignment(wrap_text=True, vertical="top")
            c7.alignment = Alignment(wrap_text=True, vertical="top")
        if not factors and empty_note:
            # Steps this run did not run (Points 21-30 by default): said, not blank.
            ws.cell(row=2, column=1, value=f"{empty_note}.")

        ws.column_dimensions["A"].width = 14
        ws.column_dimensions["B"].width = 30
        ws.column_dimensions["C"].width = 16
        ws.column_dimensions["D"].width = 16
        ws.column_dimensions["E"].width = 18
        ws.column_dimensions["F"].width = 50
        ws.column_dimensions["G"].width = 50

    def _build_coverage_sheet(self, wb: openpyxl.Workbook, report: Homm30FactorReport) -> None:
        """Every step that was not EVALUATED, or was evaluated with inputs this
        engine could not measure (user decision 2026-09-27 (b))."""
        ws = wb.create_sheet(title="Coverage")
        cov = report.coverage
        ws["A1"] = (f"{cov.evaluated} evaluated, {cov.not_computable} not computable (a finding about the "
                    f"company), {cov.not_evaluable} not evaluable (a gap in this engine's sources), "
                    f"{cov.incomplete} incomplete (not authored)")
        ws["A1"].font = self.BOLD_FONT
        headers = ["Step", "Step Name", "State", "Why", "Inputs This Engine Could Not Measure"]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col_num, value=header)
            cell.fill = self.HEADER_FILL
            cell.font = self.WHITE_FONT
        for row_idx, g in enumerate(cov.gaps, 4):
            values = (g.step_id, g.step_name, (g.evaluability or "NOT RECORDED").replace("_", " "),
                      g.reason or "", "\n".join(g.unavailable_inputs))
            for col_num, value in enumerate(values, 1):
                c = ws.cell(row=row_idx, column=col_num, value=value)
                c.font = self.REGULAR_FONT
                c.border = self.THIN_BORDER
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for col, width in zip("ABCDE", (12, 34, 18, 50, 70)):
            ws.column_dimensions[col].width = width

    def _build_peer_matrix_sheet(self, wb: openpyxl.Workbook, matrix: Any) -> None:
        """Builds 10-Competitor Multi-Ratio Benchmarking Matrix sheet."""
        ws = wb.create_sheet(title="Peer Comparables")
        ws.views.sheetView[0].showGridLines = True

        ws["A1"] = f"Peer Group Benchmarking Matrix: {matrix.target_company_name} ({matrix.target_ticker})"
        ws["A1"].font = self.TITLE_FONT

        headers = ["Ticker", "Company Name", "Trailing P/E", "P/B", "P/S", "EV/Sales", "EV/EBITDA", "P/FCF", "Op. Margin", "ROIC"]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col_idx, value=h)
            cell.font = self.WHITE_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for r_idx, peer in enumerate(matrix.peers, 4):
            fill = self.ZEBRA_FILL if r_idx % 2 == 0 else PatternFill(fill_type=None)
            target_flag = " (TARGET)" if peer.is_target_company else ""
            
            row_data = [
                peer.ticker,
                f"{peer.company_name}{target_flag}",
                _multiple(peer.trailing_pe),
                _multiple(peer.price_to_book),
                _multiple(peer.price_to_sales),
                _multiple(peer.ev_to_sales),
                _multiple(peer.ev_to_ebitda),
                _multiple(peer.price_to_fcf),
                _fmt(peer.operating_margin_pct, ".1f", suffix="%"),
                _fmt(peer.roic_pct, ".1f", suffix="%"),
            ]
            for col_idx, val in enumerate(row_data, 1):
                c = ws.cell(row=r_idx, column=col_idx, value=val)
                c.font = self.BOLD_FONT if peer.is_target_company else self.REGULAR_FONT
                c.border = self.THIN_BORDER
                if fill.fill_type:
                    c.fill = fill
                if col_idx > 2:
                    c.alignment = Alignment(horizontal="center", vertical="center")

        ws.column_dimensions["A"].width = 14
        ws.column_dimensions["B"].width = 34
        for col_letter in ["C", "D", "E", "F", "G", "H", "I", "J"]:
            ws.column_dimensions[col_letter].width = 16

    def _build_dcf_sheet(self, wb: openpyxl.Workbook, dcf: Any) -> None:
        """Builds the DCF / FCFF projections schedule sheet (dcf.forecast_years rows)."""
        ws = wb.create_sheet(title="DCF Model")
        ws.views.sheetView[0].showGridLines = True

        ws["A1"] = f"{dcf.forecast_years}-Year Free Cash Flow to Firm (FCFF) Model: {dcf.ticker}"
        ws["A1"].font = self.TITLE_FONT
        ws["A2"] = (f"WACC: {_fmt(dcf.wacc_pct, '.1f', suffix='%')} | Terminal Growth: "
                    f"{_fmt(dcf.terminal_growth_pct, '.1f', suffix='%')} | Currency: {dcf.currency or NA}")
        ws["A2"].font = self.BOLD_FONT

        headers = [h.replace("$M", f"{dcf.currency or 'currency not stated'} M") for h in ["Year", "Cal. Year", "Revenue ($M)", "Growth %", "Gross Profit ($M)", "EBIT ($M)", "Taxes ($M)", "Capex ($M)", "D&A ($M)", "FCFF ($M)", "Discount Factor", "PV of FCFF ($M)"]]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col_idx, value=h)
            cell.font = self.WHITE_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for r_idx, py in enumerate(dcf.projections_10y, 5):
            fill = self.ZEBRA_FILL if r_idx % 2 == 0 else PatternFill(fill_type=None)
            row_data = [
                f"Year {py.year_index}",
                py.calendar_year,
                _num_or_na(py.revenue),
                _fmt(py.revenue_growth_pct, "+.1f", suffix="%"),
                _num_or_na(py.gross_profit),
                _num_or_na(py.ebit),
                _num_or_na(py.taxes),
                _num_or_na(py.capex),
                _num_or_na(py.depreciation_amortization),
                _num_or_na(py.free_cash_flow_to_firm),
                _num_or_na(py.discount_factor),
                _num_or_na(py.present_value),
            ]
            for col_idx, val in enumerate(row_data, 1):
                c = ws.cell(row=r_idx, column=col_idx, value=val)
                c.font = self.REGULAR_FONT
                c.border = self.THIN_BORDER
                if fill.fill_type:
                    c.fill = fill
                c.alignment = Alignment(horizontal="center" if col_idx in [1, 2, 4, 11] else "right", vertical="center")

        # Summary box
        sr = len(dcf.projections_10y) + 6
        ws.cell(row=sr, column=1, value=f"Cumulative {dcf.forecast_years}Y PV of FCFF:").font = self.BOLD_FONT
        ws.cell(row=sr, column=3, value=_fmt(dcf.cumulative_pv_explicit_fcf, ",.1f", prefix=_ccy(dcf.currency), suffix="M"))

        ws.cell(row=sr+1, column=1, value="Perpetual Terminal Value:").font = self.BOLD_FONT
        ws.cell(row=sr+1, column=3, value=f"{_fmt(dcf.terminal_value, ',.1f', prefix=_ccy(dcf.currency), suffix='M')} (PV: {_fmt(dcf.pv_terminal_value, ',.1f', prefix=_ccy(dcf.currency), suffix='M')})")

        ws.cell(row=sr+2, column=1, value="Enterprise Value:").font = self.BOLD_FONT
        ws.cell(row=sr+2, column=3, value=_fmt(dcf.enterprise_value, ",.1f", prefix=_ccy(dcf.currency), suffix="M"))

        ws.cell(row=sr+3, column=1, value="Less Net Debt:").font = self.BOLD_FONT
        ws.cell(row=sr+3, column=3, value=_fmt(dcf.net_debt, ",.1f", prefix=_ccy(dcf.currency), suffix="M"))

        ws.cell(row=sr+4, column=1, value="Implied Equity Value:").font = self.BOLD_FONT
        ws.cell(row=sr+4, column=3, value=_fmt(dcf.implied_equity_value, ",.1f", prefix=_ccy(dcf.currency), suffix="M"))

        # The engine leaves the per-share fair value (and its upside) and the
        # conservative target uncomputed -- None, or 0.0 in older results --
        # when it has no share count or no Factor 8/9 scores, and says why in
        # macro_discount_rationale. They used to be written as "$0.00 per share
        # (Upside: +0.0%)" -- read as a measured valuation of zero.
        fair_value = _positive(dcf.implied_fair_value_per_share)
        ws.cell(row=sr+5, column=1, value="Unconstrained DCF Fair Value:").font = self.BOLD_FONT
        if fair_value is not None:
            ws.cell(row=sr+5, column=3, value=f"{_ccy(dcf.currency)}{fair_value:,.2f} per share (Upside: {_fmt(dcf.upside_downside_pct, '+.1f', suffix='%')})")
        else:
            ws.cell(row=sr+5, column=3, value=f"Not computed -- {dcf.macro_discount_rationale or NA}")

        conservative = _positive(dcf.conservative_macro_target_price)
        ws.cell(row=sr+6, column=1, value="Tactical Conservative Target:").font = self.BOLD_FONT
        if conservative is not None:
            ws.cell(row=sr+6, column=3, value=f"{_ccy(dcf.currency)}{conservative:,.2f} per share ({dcf.macro_discount_rationale})")
        else:
            ws.cell(row=sr+6, column=3, value=f"Not computed -- {dcf.macro_discount_rationale or NA}")

        # 5x5 Sensitivity Matrix with Color Heatmap -- per-share values, so the
        # engine leaves it empty without a share count. Say so rather than write
        # an empty or ragged grid.
        sens_start_row = sr + 9
        wacc_steps = list(dcf.sensitivity_wacc_steps or [])
        growth_steps = list(dcf.sensitivity_growth_steps or [])
        grid = list(dcf.sensitivity_fair_values or [])
        grid_ok = (wacc_steps and growth_steps and len(grid) == len(wacc_steps)
                   and all(len(row or []) == len(growth_steps) for row in grid))
        if not grid_ok:
            ws.cell(row=sens_start_row, column=1, value="DCF Valuation Sensitivity Matrix: not computed").font = self.BOLD_FONT
            reason = (dcf.macro_discount_rationale if fair_value is None and dcf.macro_discount_rationale
                      else "the engine returned no complete WACC x terminal-growth grid for this run.")
            ws.cell(row=sens_start_row + 1, column=1, value=reason)
        else:
            ws.cell(row=sens_start_row, column=1, value="DCF Valuation Sensitivity Matrix (WACC vs Perpetual Terminal Growth)").font = self.BOLD_FONT

            # Header row
            ws.cell(row=sens_start_row+1, column=1, value="WACC \\ Growth").font = self.WHITE_FONT
            ws.cell(row=sens_start_row+1, column=1).fill = self.HEADER_FILL
            ws.cell(row=sens_start_row+1, column=1).alignment = Alignment(horizontal="center", vertical="center")

            for g_i, g_val in enumerate(growth_steps, 2):
                c = ws.cell(row=sens_start_row+1, column=g_i, value=_fmt(g_val, ".2f", suffix="%"))
                c.font = self.WHITE_FONT
                c.fill = self.HEADER_FILL
                c.alignment = Alignment(horizontal="center", vertical="center")

            fill_green = PatternFill(start_color="D5F5E3", end_color="D5F5E3", fill_type="solid")
            fill_light_green = PatternFill(start_color="EAFAF1", end_color="EAFAF1", fill_type="solid")
            fill_yellow = PatternFill(start_color="FCF3CF", end_color="FCF3CF", fill_type="solid")
            fill_red = PatternFill(start_color="FADBD8", end_color="FADBD8", fill_type="solid")
            market_px = _positive(dcf.current_share_price)

            for w_i, (w_val, row) in enumerate(zip(wacc_steps, grid)):
                row_num = sens_start_row + 2 + w_i
                c_w = ws.cell(row=row_num, column=1, value=_fmt(w_val, ".2f", suffix="%"))
                c_w.font = self.BOLD_FONT
                c_w.alignment = Alignment(horizontal="center", vertical="center")
                c_w.border = self.THIN_BORDER

                for g_i, fv_val in enumerate(row):
                    fv = _positive(fv_val)
                    c_val = ws.cell(row=row_num, column=g_i+2, value=fv if fv is not None else NA)
                    c_val.font = self.REGULAR_FONT
                    c_val.border = self.THIN_BORDER
                    c_val.alignment = Alignment(horizontal="right", vertical="center")
                    c_val.number_format = "$#,##0.00"

                    # Conditional heatmap relative to the market price, only when both are real
                    if fv is None or market_px is None:
                        continue
                    if fv >= market_px * 1.25:
                        c_val.fill = fill_green
                    elif fv >= market_px:
                        c_val.fill = fill_light_green
                    elif fv >= market_px * 0.75:
                        c_val.fill = fill_yellow
                    else:
                        c_val.fill = fill_red

        for col_letter in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]:
            ws.column_dimensions[col_letter].width = 18

    def _build_ma_arbitrage_sheet(self, wb: openpyxl.Workbook, ma: Any) -> None:
        """Builds Universal Buy-and-Build M&A Multiple Arbitrage sheet."""
        ws = wb.create_sheet(title="M&A Arbitrage")
        ws.views.sheetView[0].showGridLines = True

        ws["A1"] = f"Buy-and-Build M&A Multiple Arbitrage Model: {ma.company_name or NA} ({ma.ticker})"
        ws["A1"].font = self.TITLE_FONT
        ws["A2"] = ma.analysis_narrative
        ws["A2"].font = self.BOLD_FONT

        headers = ["Strategic M&A Metric", "Quantified Value", "Strategic Economic Rationale"]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col_idx, value=h)
            cell.font = self.WHITE_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")

        rows = [
            ("Parent Public Trading Multiple", f"{_fmt(ma.parent_ev_ebitda, '.1f', suffix='x')} EV/EBITDA", "Current market multiple assigned to parent equity"),
            ("Private Target Acquisition Multiple", f"{_fmt(ma.target_acquisition_ev_ebitda, '.1f', suffix='x')} EV/EBITDA", "Private unlisted bolt-on purchase valuation"),
            ("Multiple Arbitrage Spread", f"{_fmt(ma.multiple_arbitrage_spread, '+.1f', suffix='x')} Multiple Expansion", "Instant multiple arbitrage captured upon acquisition closing"),
            ("EBITDA Acquired per $100M Deployed", f"{_fmt(ma.ebitda_accretion_per_100m_deployed, '.1f', prefix='$', suffix='M')} EBITDA", "Direct annual EBITDA cash generation from acquired assets"),
            ("Immediate Enterprise Value Created per $100M", _fmt(ma.instant_value_created_per_100m, ".1f", prefix="$", suffix="M"), f"{_fmt(ma.post_deal_roi_on_capital_pct, '+.1f', suffix='%')} immediate return on invested capital"),
            ("Projected 3-Year EBITDA Expansion from M&A", _fmt(ma.projected_3y_ebitda_expansion_pct, "+.1f", suffix="%"), "Compound growth through accretive bolt-on capital reinvestment"),
        ]

        for r_idx, (m_label, m_val, m_rat) in enumerate(rows, 5):
            fill = self.ZEBRA_FILL if r_idx % 2 == 0 else PatternFill(fill_type=None)
            c1 = ws.cell(row=r_idx, column=1, value=m_label)
            c2 = ws.cell(row=r_idx, column=2, value=m_val)
            c3 = ws.cell(row=r_idx, column=3, value=m_rat)
            for c in [c1, c2, c3]:
                c.border = self.THIN_BORDER
                if fill.fill_type:
                    c.fill = fill
            c1.font = self.BOLD_FONT
            c2.font = self.BOLD_FONT
            c2.alignment = Alignment(horizontal="center", vertical="center")

        ws.column_dimensions["A"].width = 42
        ws.column_dimensions["B"].width = 32
        ws.column_dimensions["C"].width = 55

    def _build_sotp_sheet(self, wb: openpyxl.Workbook, sotp: Any) -> None:
        """Builds Granular Sum-of-the-Parts (SOTP) Segment breakdown sheet."""
        ws = wb.create_sheet(title="SOTP Valuation")
        ws.views.sheetView[0].showGridLines = True

        ws["A1"] = f"Sum-of-the-Parts (SOTP) Segment Valuation: {sotp.ticker}"
        ws["A1"].font = self.TITLE_FONT

        headers = [h.replace("$M", f"{sotp.currency or 'currency not stated'} M") for h in ["Operating Division", "Revenue ($M)", "Rev Share %", "Op. Margin %", "Metric Type", "Target Multiple", "Implied Value ($M)", "Strategic Rationale"]]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col_idx, value=h)
            cell.font = self.WHITE_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for r_idx, seg in enumerate(sotp.segments, 4):
            fill = self.ZEBRA_FILL if r_idx % 2 == 0 else PatternFill(fill_type=None)
            row_data = [
                seg.segment_name,
                _num_or_na(seg.revenue),
                _fmt(seg.revenue_share_pct, ".1f", suffix="%"),
                _fmt(seg.operating_margin_pct, ".1f", suffix="%"),
                seg.valuation_metric_type,
                _fmt(seg.assigned_peer_multiple, ".1f", suffix="x"),
                _num_or_na(seg.implied_segment_value),
                seg.segment_rationale,
            ]
            for col_idx, val in enumerate(row_data, 1):
                c = ws.cell(row=r_idx, column=col_idx, value=val)
                c.font = self.REGULAR_FONT
                c.border = self.THIN_BORDER
                if fill.fill_type:
                    c.fill = fill
                c.alignment = Alignment(horizontal="left" if col_idx in [1, 8] else "center", vertical="center")

        sr = len(sotp.segments) + 5
        ws.cell(row=sr, column=1, value="Aggregated Segment EV:").font = self.BOLD_FONT
        ws.cell(row=sr, column=7, value=_fmt(sotp.total_segment_enterprise_value, ",.1f", prefix=_ccy(sotp.currency), suffix="M"))

        ws.cell(row=sr+1, column=1, value="Conglomerate Adjustment:").font = self.BOLD_FONT
        ws.cell(row=sr+1, column=7, value=_fmt(sotp.conglomerate_adjustment_pct, "+.1f", suffix="%"))

        ws.cell(row=sr+2, column=1, value="Less Net Debt:").font = self.BOLD_FONT
        ws.cell(row=sr+2, column=7, value=_fmt(-sotp.net_debt if _is_num(sotp.net_debt) else None, ",.1f", prefix=_ccy(sotp.currency), suffix="M"))

        ws.cell(row=sr+3, column=1, value="Implied SOTP Equity Value:").font = self.BOLD_FONT
        ws.cell(row=sr+3, column=7, value=f"{_fmt(sotp.adjusted_equity_value, ',.1f', prefix=_ccy(sotp.currency), suffix='M')} ({_fmt(_positive(sotp.implied_sotp_fair_value_per_share), ',.2f', prefix=_ccy(sotp.currency))}/share)")

        ws.column_dimensions["A"].width = 36
        ws.column_dimensions["B"].width = 16
        ws.column_dimensions["C"].width = 14
        ws.column_dimensions["D"].width = 14
        ws.column_dimensions["E"].width = 16
        ws.column_dimensions["F"].width = 16
        ws.column_dimensions["G"].width = 20
        ws.column_dimensions["H"].width = 50

    def _build_greenblatt_sheet(self, wb: openpyxl.Workbook, gb: Any) -> None:
        """Builds Joel Greenblatt Magic Formula Screening Table sheet."""
        ws = wb.create_sheet(title="Greenblatt Screen")
        ws.views.sheetView[0].showGridLines = True

        ws["A1"] = f"Joel Greenblatt Magic Formula Screening Table: {gb.target_company_name or NA} ({gb.target_ticker})"
        ws["A1"].font = self.TITLE_FONT
        ws["A2"] = gb.summary_verdict
        ws["A2"].font = self.BOLD_FONT

        headers = ["Rank", "Ticker", "Company Name", "Earnings Yield (EBIT/EV)", "EY Rank", "Return on Capital (ROC)", "ROC Rank", "Combined Score", "Magic Formula Status"]
        for col_idx, h in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col_idx, value=h)
            cell.font = self.WHITE_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for r_idx, row in enumerate(gb.screening_rows, 5):
            fill = self.ZEBRA_FILL if r_idx % 2 == 0 else PatternFill(fill_type=None)
            target_flag = " (TARGET)" if row.is_target_company else ""
            pass_str = "PASS" if row.status_pass else "FAIL"
            
            row_data = [
                f"#{r_idx-4}",
                row.ticker,
                f"{row.company_name or NA}{target_flag}",
                _fmt(row.earnings_yield_pct, "+.1f", suffix="%"),
                _fmt(row.earnings_yield_rank, "d", prefix="#"),
                _fmt(row.return_on_capital_pct, "+.1f", suffix="%"),
                _fmt(row.return_on_capital_rank, "d", prefix="#"),
                _num_or_na(row.combined_rank),
                pass_str,
            ]
            for col_idx, val in enumerate(row_data, 1):
                c = ws.cell(row=r_idx, column=col_idx, value=val)
                c.font = self.BOLD_FONT if row.is_target_company else self.REGULAR_FONT
                c.border = self.THIN_BORDER
                if fill.fill_type:
                    c.fill = fill
                c.alignment = Alignment(horizontal="left" if col_idx == 3 else "center", vertical="center")

        ws.column_dimensions["A"].width = 10
        ws.column_dimensions["B"].width = 14
        ws.column_dimensions["C"].width = 34
        ws.column_dimensions["D"].width = 24
        ws.column_dimensions["E"].width = 12
        ws.column_dimensions["F"].width = 24
        ws.column_dimensions["G"].width = 12
        ws.column_dimensions["H"].width = 16
        ws.column_dimensions["I"].width = 22

