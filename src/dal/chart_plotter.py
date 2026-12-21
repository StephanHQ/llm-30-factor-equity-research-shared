"""
ChartPlotterService: In-House Vector Chart Engine.
Replaces paid Bloomberg and GuruFocus charts with crisp, publication-ready vector charts (SVG / PDF / PNG).
Ensures strict point-in-time historical date boundaries matching analysis timestamps.

REAL SERIES OR NO CHART (changed 2026-09-26). Every chart here used to fall back
to a typed-in series whenever its input was missing or short: an eight-year
10Y-2Y spread / CPI / Fed-funds "simulation" captioned "Source: FRED", a six-year
ROIC/WACC history captioned "SEC EDGAR 10-K", a seven-year share-count and
dividend ramp, and the four named segments of one case-study company with
equity values attached. Single missing points were filled with fixed values
(spread 0.5, CPI 3.0, Fed funds 2.5, ROIC 14.0, WACC 7.5, shares 280, DPS 10.0,
segment value 1000). The insider chart never read its input at all: it drew the
same eight quarters of invented purchases and sales for every ticker, under a
"SEC EDGAR Form 4" caption, with quarter labels running past the as-of date.
No fetch path populates the historical series the first four charts read, so
every report that drew charts carried those invented ones.

Now each chart plots only the observations it is given that are dated on or
before the as-of date (every supplied observation when no as-of date is given --
no date is substituted for it). A missing observation is a gap, a series with
none is left off and named as not available, and a chart without enough real
data is not drawn at all: the plot_* method returns "" -- no path, which the
pipeline's Dict[str, str] of chart paths can carry and which every consumer
treats as "no file" -- and deletes any chart of the same name left by an earlier
run, so a stale chart cannot stand in for this one. The reason is kept in
`skipped_charts`. No value is ever filled in for a missing one.

UNITS, as the model fields carry them: historical_shares_outstanding holds raw
share counts (drawn in millions); segment_equity_value_usd holds raw currency
units (drawn in billions); insider total_value_usd is in dollars (drawn in $k).
"""

import math
import numbers
import os
import re
import logging
from typing import Dict, List, Optional, Any
import matplotlib
matplotlib.use("Agg")  # Headless rendering
import matplotlib.pyplot as plt
import numpy as np

from ..report_paths import reports_dir

logger = logging.getLogger(__name__)

# Homm Analysis Clean Financial Theme Palette
HOMM_COLORS = {
    "dark_navy": "#0B192C",
    "card_bg": "#1E201E",
    "accent_blue": "#1E3E62",
    "bullish_green": "#2E7D32",
    "bearish_red": "#C62828",
    "gold_accent": "#F57C00",
    "text_dark": "#212121",
    "text_light": "#ECEFF1",
    "grid_gray": "#E0E0E0",
}

# Presentation minimums: fewer real observations than this is not a history
# worth a trend chart. They decide whether a chart is drawn, never what it shows.
_MIN_MACRO_POINTS = 4
_MIN_ANNUAL_POINTS = 3

_YEAR_KEY = re.compile(r"^\d{4}$")
_MONTH_KEY = re.compile(r"^\d{4}-\d{2}$")
_DATE_KEY = re.compile(r"^\d{4}-\d{2}-\d{2}")


def _finite(value: Any) -> Optional[float]:
    """The value as a float when it is a real, finite number; otherwise None.
    Strings, booleans and NaN are not measurements and are never coerced."""
    if isinstance(value, bool) or not isinstance(value, numbers.Real):
        return None
    f = float(value)
    return f if math.isfinite(f) else None


def _cutoff(as_of_date: Optional[str]) -> Optional[str]:
    """The last date a plotted observation may carry: the as-of date. None on a
    live run with no as-of date, when every supplied observation is plotted --
    no date is substituted for the one that was not given."""
    return as_of_date[:10] if as_of_date else None


def _window(cutoff: Optional[str]) -> str:
    return f"on or before {cutoff}" if cutoff else "supplied (no as-of date given)"


def _point_in_time(series: Optional[Dict[str, Any]], cutoff: Optional[str]) -> Dict[str, float]:
    """The real observations of `series` that existed on `cutoff`.

    A full date key is kept when it is on or before the cutoff. A bare year
    ("2020") or month ("2020-06") cannot be placed inside its period, and an
    annual or monthly value is not complete until the period ends, so it is
    kept only when the whole period precedes the cutoff. With no cutoff every
    well-formed key is kept. Keys of any other shape and non-numeric values are
    dropped rather than guessed at.
    """
    out: Dict[str, float] = {}
    for key, value in (series or {}).items():
        k = str(key).strip()
        v = _finite(value)
        if v is None:
            continue
        if _YEAR_KEY.match(k):
            keep = cutoff is None or k < cutoff[:4]
        elif _MONTH_KEY.match(k):
            keep = cutoff is None or k < cutoff[:7]
        elif _DATE_KEY.match(k):
            keep = cutoff is None or k[:10] <= cutoff
        else:
            keep = False
        if keep:
            out[k] = v
    return out


def _aligned(series: Dict[str, float], keys: List[str]) -> List[float]:
    """`series` on `keys`, with NaN (a gap in the plot) where it has no observation."""
    return [series[k] if k in series else float("nan") for k in keys]


def _has_any(values: List[float]) -> bool:
    return any(not math.isnan(v) for v in values)


def _quarter(iso_date: str) -> str:
    return f"{iso_date[:4]}-Q{(int(iso_date[5:7]) - 1) // 3 + 1}"


class ChartPlotterService:
    """Zero-Cost In-House Chart Generation Service using Matplotlib vector graphics."""

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = output_dir or os.path.join(reports_dir(), "charts")
        os.makedirs(self.output_dir, exist_ok=True)
        # chart file stem -> why it was not drawn on the most recent call.
        self.skipped_charts: Dict[str, str] = {}
        self._setup_style()

    def _setup_style(self) -> None:
        """Apply clean financial styling."""
        plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Helvetica", "Arial"]
        plt.rcParams["axes.edgecolor"] = "#CCCCCC"
        plt.rcParams["axes.linewidth"] = 0.8
        plt.rcParams["grid.color"] = "#EAEAEA"
        plt.rcParams["grid.linestyle"] = "--"
        plt.rcParams["figure.autolayout"] = True

    def _no_chart(self, stem: str, reason: str) -> str:
        """Draw nothing: record why, remove any same-named chart an earlier run
        left behind, and return the empty path."""
        self.skipped_charts[stem] = reason
        for ext in ("pdf", "svg"):
            stale = os.path.join(self.output_dir, f"{stem}.{ext}")
            if os.path.exists(stale):
                os.remove(stale)
        logger.info("Chart %s not drawn: %s", stem, reason)
        return ""

    def _save(self, fig: Any, stem: str) -> str:
        """Write the figure as PDF and SVG and return the PDF path."""
        self.skipped_charts.pop(stem, None)
        filepath = os.path.join(self.output_dir, f"{stem}.pdf")
        try:
            fig.savefig(filepath, format="pdf", bbox_inches="tight")
            fig.savefig(os.path.join(self.output_dir, f"{stem}.svg"), format="svg", bbox_inches="tight")
        finally:
            plt.close(fig)
        return filepath

    def plot_macro_rates_and_yield_curve(
        self,
        ticker: str,
        historical_spread: Optional[Dict[str, float]] = None,
        historical_cpi: Optional[Dict[str, float]] = None,
        historical_fed_funds: Optional[Dict[str, float]] = None,
        as_of_date: Optional[str] = None,
    ) -> str:
        """Plot 10Y-2Y Treasury Yield Spread, Fed Funds Rate, and CPI Inflation strictly point-in-time.

        Returns "" (no chart) unless at least four real spread observations
        precede the as-of date. CPI and Fed funds are drawn on the spread's own
        dates, with gaps where they have no observation, and left off when they
        have none."""
        stem = f"{ticker}_macro_yield_curve"
        cutoff = _cutoff(as_of_date)
        spread = _point_in_time(historical_spread, cutoff)
        if len(spread) < _MIN_MACRO_POINTS:
            return self._no_chart(
                stem, f"{len(spread)} point-in-time 10Y-2Y spread observations {_window(cutoff)} "
                      f"(a chart needs {_MIN_MACRO_POINTS})")

        dates = sorted(spread)[-8:]
        spread_vals = [spread[d] for d in dates]
        cpi_vals = _aligned(_point_in_time(historical_cpi, cutoff), dates)
        fed_vals = _aligned(_point_in_time(historical_fed_funds, cutoff), dates)
        has_cpi, has_fed = _has_any(cpi_vals), _has_any(fed_vals)

        fig, ax1 = plt.subplots(figsize=(8, 4.2), dpi=150)
        x_pos = np.arange(len(dates))

        # Yield spread area
        ax1.plot(x_pos, spread_vals, color=HOMM_COLORS["accent_blue"], linewidth=2.0, label="10Y - 2Y Yield Spread (%)")
        ax1.axhline(0, color="black", linestyle="--", linewidth=0.8, alpha=0.7)
        ax1.fill_between(x_pos, spread_vals, 0, where=(np.array(spread_vals) < 0), color=HOMM_COLORS["bearish_red"], alpha=0.25, label="Yield Inversion (Recession Signal)")
        ax1.fill_between(x_pos, spread_vals, 0, where=(np.array(spread_vals) >= 0), color=HOMM_COLORS["bullish_green"], alpha=0.15)

        ax1.set_ylabel("10Y - 2Y Yield Spread (%)", color=HOMM_COLORS["accent_blue"], fontsize=10, fontweight="bold")
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(dates, rotation=25, fontsize=9)

        series_ids = ["T10Y2Y"] + (["CPIAUCSL"] if has_cpi else []) + (["FEDFUNDS"] if has_fed else [])
        missing = [name for name, ok in (("CPI", has_cpi), ("Fed Funds", has_fed)) if not ok]
        missing_note = f" | not available: {', '.join(missing)}" if missing else ""
        date_label = f" (As of {as_of_date})" if as_of_date else ""
        ax1.set_title(f"Macro Interest Rate Structure & Inflation Dynamics — {ticker}{date_label}\nAI-Generated Vector Analytics | Source: FRED Series {', '.join(series_ids)} [S4]{missing_note}", fontsize=10, fontweight="bold")

        lines, labels = ax1.get_legend_handles_labels()
        if has_cpi or has_fed:
            # Second axis for Fed Funds & CPI
            ax2 = ax1.twinx()
            if has_cpi:
                ax2.plot(x_pos, cpi_vals, color=HOMM_COLORS["gold_accent"], linestyle="-.", linewidth=1.8, label="CPI Inflation (%)")
            if has_fed:
                ax2.plot(x_pos, fed_vals, color="#5E35B1", linestyle=":", linewidth=1.8, label="Fed Funds Rate (%)")
            ax2.set_ylabel("Inflation & Policy Rate (%)", color="#5E35B1", fontsize=10)
            ax2.grid(False)
            lines2, labels2 = ax2.get_legend_handles_labels()
            lines, labels = lines + lines2, labels + labels2

        # Combined Legend
        ax1.legend(lines, labels, loc="upper left", frameon=True, fontsize=8)
        return self._save(fig, stem)

    def plot_roic_wacc_spread_history(
        self,
        ticker: str,
        historical_roic: Optional[Dict[str, float]] = None,
        historical_wacc: Optional[Dict[str, float]] = None,
        as_of_date: Optional[str] = None,
    ) -> str:
        """Plot historical ROIC vs WACC and Value Creation Spread strictly point-in-time.

        Returns "" (no chart) unless at least three real ROIC observations
        precede the as-of date. WACC bars and the spread line appear only for
        periods with a real WACC."""
        stem = f"{ticker}_roic_wacc_spread"
        cutoff = _cutoff(as_of_date)
        roic = _point_in_time(historical_roic, cutoff)
        if len(roic) < _MIN_ANNUAL_POINTS:
            return self._no_chart(
                stem, f"{len(roic)} point-in-time ROIC observations {_window(cutoff)} "
                      f"(a chart needs {_MIN_ANNUAL_POINTS})")

        years = sorted(roic)[-6:]
        roic_vals = [roic[y] for y in years]
        wacc_vals = _aligned(_point_in_time(historical_wacc, cutoff), years)
        has_wacc = _has_any(wacc_vals)

        fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=150)
        x = np.arange(len(years))
        width = 0.35

        ax.bar(x - width/2, roic_vals, width, label="ROIC (%)", color=HOMM_COLORS["bullish_green"], alpha=0.85)
        if has_wacc:
            ax.bar(x + width/2, wacc_vals, width, label="WACC (%)", color="#78909C", alpha=0.85)
            # Spread line -- NaN (a gap) wherever WACC is missing
            spread = [r - w for r, w in zip(roic_vals, wacc_vals)]
            ax.plot(x, spread, color=HOMM_COLORS["gold_accent"], marker="o", linewidth=2.0, label="Spread (ROIC - WACC)")

        ax.axhline(0, color="black", linestyle="--", linewidth=0.8)
        ax.set_ylabel("Percentage (%)", fontsize=10, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(years, fontsize=9)
        date_label = f" (As of {as_of_date})" if as_of_date else ""
        wacc_note = "WACC is an engine estimate" if has_wacc else "WACC not available, no spread drawn"
        ax.set_title(f"Factor 12: Historical Value Creation (ROIC vs. WACC) — {ticker}{date_label}\nAI-Generated Vector Analytics | Source: SEC EDGAR 10-K Financials [S1]; {wacc_note}", fontsize=10, fontweight="bold")
        ax.legend(loc="upper left", frameon=True, fontsize=8)
        return self._save(fig, stem)

    def plot_dividend_buyback_ramp(
        self,
        ticker: str,
        historical_shares: Optional[Dict[str, float]] = None,
        historical_dps: Optional[Dict[str, float]] = None,
        as_of_date: Optional[str] = None,
    ) -> str:
        """Plot Dividend per Share growth vs Shares Outstanding Buyback Ramp strictly point-in-time.

        Returns "" (no chart) unless the two series together cover at least
        three periods before the as-of date. Share counts are raw and drawn in
        millions; a series with no observations is left off."""
        stem = f"{ticker}_buyback_dividends"
        cutoff = _cutoff(as_of_date)
        shares = _point_in_time(historical_shares, cutoff)
        dps = _point_in_time(historical_dps, cutoff)
        periods = sorted(set(shares) | set(dps))[-7:]
        if len(periods) < _MIN_ANNUAL_POINTS:
            return self._no_chart(
                stem, f"{len(periods)} point-in-time share-count/DPS periods {_window(cutoff)} "
                      f"(a chart needs {_MIN_ANNUAL_POINTS})")

        shares_m = [v / 1e6 for v in _aligned(shares, periods)]
        dps_vals = _aligned(dps, periods)
        has_shares, has_dps = _has_any(shares_m), _has_any(dps_vals)

        fig, ax1 = plt.subplots(figsize=(7.5, 4.0), dpi=150)
        x = np.arange(len(periods))

        # Shares outstanding bars
        if has_shares:
            ax1.bar(x, shares_m, color="#90A4AE", alpha=0.6, width=0.45, label="Shares Outstanding (M)")
            ax1.set_ylabel("Diluted Shares Outstanding (M)", color="#546E7A", fontsize=10)
        ax1.set_xticks(x)
        ax1.set_xticklabels(periods, fontsize=9)

        lines, labels = ax1.get_legend_handles_labels()
        if has_dps:
            # DPS Line
            ax2 = ax1.twinx()
            ax2.plot(x, dps_vals, color=HOMM_COLORS["bullish_green"], marker="s", linewidth=2.2, label="Dividend per Share")
            ax2.set_ylabel("DPS (reporting currency)", color=HOMM_COLORS["bullish_green"], fontsize=10, fontweight="bold")
            ax2.grid(False)
            lines2, labels2 = ax2.get_legend_handles_labels()
            lines, labels = lines + lines2, labels + labels2

        missing = [name for name, ok in (("share count", has_shares), ("dividends", has_dps)) if not ok]
        missing_note = f" | not available: {', '.join(missing)}" if missing else ""
        date_label = f" (As of {as_of_date})" if as_of_date else ""
        ax1.set_title(f"Factor 18: Capital Allocation (Buybacks & Dividends) — {ticker}{date_label}\nAI-Generated Vector Analytics | Source: SEC EDGAR 10-K & Market Pricing [S1, S3]{missing_note}", fontsize=10, fontweight="bold")
        ax1.legend(lines, labels, loc="lower left", frameon=True, fontsize=8)
        return self._save(fig, stem)

    def plot_sotp_segment_breakdown(
        self,
        ticker: str,
        segments: List[Dict[str, Any]],
        as_of_date: Optional[str] = None,
    ) -> str:
        """Plot SOTP Sum-of-the-Parts segmental Equity Contribution.

        Draws only segments carrying a real, positive `segment_equity_value_usd`
        (raw currency units, drawn in billions); 0.0 is that field's unset
        default, not a valuation. Returns "" (no chart) when no segment has one."""
        stem = f"{ticker}_sotp_breakdown"
        valued = []
        for idx, s in enumerate(segments or [], 1):
            if not isinstance(s, dict):
                continue
            value = _finite(s.get("segment_equity_value_usd"))
            if value is not None and value > 0:
                name = s.get("segment_name")
                label = str(name) if name else f"segment {idx} (name not available)"
                valued.append((label, value / 1e9))
        if not valued:
            return self._no_chart(
                stem, f"none of {len(segments or [])} supplied segments carries an estimated equity value")

        fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=150)
        seg_names = [name for name, _ in valued]
        eq_values = [value for _, value in valued]

        y_pos = np.arange(len(seg_names))
        colors = [HOMM_COLORS["accent_blue"], HOMM_COLORS["gold_accent"], HOMM_COLORS["bullish_green"], "#5E35B1"]

        bars = ax.barh(y_pos, eq_values, color=colors[:len(seg_names)], alpha=0.85, height=0.55)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(seg_names, fontsize=9, fontweight="bold")
        ax.set_xlabel("Estimated Segment Equity Value (billions)", fontsize=10)
        date_label = f" (As of {as_of_date})" if as_of_date else ""
        ax.set_title(f"Factor 15: SOTP Segment Valuation Breakdown — {ticker}{date_label}\nAI-Generated Vector Analytics | Source: Reported Operating Segments [S1]; equity values are model estimates", fontsize=10, fontweight="bold")

        # Value annotations (axis padding scales with the largest bar)
        max_val = max(eq_values)
        for bar in bars:
            width = bar.get_width()
            ax.text(width + max_val * 0.02, bar.get_y() + bar.get_height()/2, f"{width:.1f}B", va="center", fontsize=8, fontweight="bold")
        return self._save(fig, stem)

    def plot_insider_transactions(
        self,
        ticker: str,
        insider_data: Optional[List[Dict[str, Any]]] = None,
        as_of_date: Optional[str] = None,
    ) -> str:
        """Plot Form 4 open-market insider buys vs sells per calendar quarter, strictly point-in-time.

        Reads the real transactions (InsiderTransactionData dumps: a BUY/SELL
        `transaction_type`, the transaction date in `filing_date`, and
        `total_value_usd`). Only quarters with at least one priced transaction
        are drawn; a quarter is never zero-filled, because a missing Form 4
        fetch and a quiet quarter look the same here. Returns "" (no chart)
        when no priced open-market transaction precedes the as-of date."""
        stem = f"{ticker}_insider_trades"
        cutoff = _cutoff(as_of_date)
        buys: Dict[str, float] = {}
        sells: Dict[str, float] = {}
        unpriced = 0
        for tx in insider_data or []:
            if not isinstance(tx, dict):
                continue
            tx_date = tx.get("filing_date")
            kind = tx.get("transaction_type")
            if not isinstance(tx_date, str) or not _DATE_KEY.match(tx_date) or kind not in ("BUY", "SELL"):
                continue
            tx_date = tx_date[:10]
            if cutoff is not None and tx_date > cutoff:
                continue
            value = _finite(tx.get("total_value_usd"))
            if value is None or value <= 0:
                unpriced += 1
                continue
            bucket = buys if kind == "BUY" else sells
            q = _quarter(tx_date)
            bucket[q] = bucket[q] + value if q in bucket else value

        quarters = sorted(set(buys) | set(sells))
        if not quarters:
            return self._no_chart(
                stem, f"no priced open-market Form 4 transaction {_window(cutoff)} "
                      f"({len(insider_data or [])} transactions supplied)")

        fig, ax = plt.subplots(figsize=(7.5, 3.8), dpi=150)
        x = np.arange(len(quarters))
        # A quarter with no purchases (or no sales) gets no bar on that side:
        # NaN, not a zero bar standing in for transactions that were not supplied.
        ax.bar(x, _aligned({q: v / 1e3 for q, v in buys.items()}, quarters), color=HOMM_COLORS["bullish_green"], alpha=0.85, width=0.4, label="Insider Purchases ($k)")
        ax.bar(x, _aligned({q: -v / 1e3 for q, v in sells.items()}, quarters), color=HOMM_COLORS["bearish_red"], alpha=0.85, width=0.4, label="Insider Sales ($k)")

        ax.axhline(0, color="black", linestyle="-", linewidth=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(quarters, fontsize=9)
        ax.set_ylabel("Transaction Volume ($k)", fontsize=10)
        date_label = f" (As of {as_of_date})" if as_of_date else ""
        unpriced_note = f" | {unpriced} unpriced transactions not shown" if unpriced else ""
        ax.set_title(f"SEC Form 4 Open-Market Insider Transactions — {ticker}{date_label}\nAI-Generated Vector Analytics | Source: SEC EDGAR Form 4 Ownership Logs [S2]{unpriced_note}", fontsize=10, fontweight="bold")
        ax.legend(loc="upper left", frameon=True, fontsize=8)
        return self._save(fig, stem)
