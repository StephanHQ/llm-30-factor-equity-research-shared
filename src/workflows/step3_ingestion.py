"""
Step 3: DAL Ingestion and Vector Chart Plotting Workflow.
Executes ChartPlotterService to render publication-ready vector charts (PDF/SVG)
for every item specified in the ChartRequirementManifest with strict point-in-time boundaries.
"""

from typing import Dict, Optional
from ..dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData
from ..dal.chart_plotter import ChartPlotterService
from ..schemas.archetype import ChartRequirementManifest


def run_step3_chart_ingestion(
    manifest: ChartRequirementManifest,
    market: TickerMarketData,
    fin: FinancialStatementData,
    macro: MacroEconomicData,
    plotter: Optional[ChartPlotterService] = None,
    as_of_date: Optional[str] = None,
) -> Dict[str, str]:
    """
    Generate all required vector charts defined in manifest and return mapping of chart_id to file path.
    """
    plotter = plotter or ChartPlotterService()
    ticker = manifest.ticker_ref
    generated_paths: Dict[str, str] = {}

    for chart_spec in manifest.conditional_micro_charts:
        c_type = chart_spec.get("chart_type")
        c_id = chart_spec.get("chart_id")
        if not c_id:
            continue  # a spec without an id has nowhere to record its chart

        if c_type == "MACRO_YIELD_CURVE":
            path = plotter.plot_macro_rates_and_yield_curve(
                ticker=ticker,
                historical_spread=macro.historical_yield_curve,
                historical_cpi=macro.historical_cpi,
                historical_fed_funds=macro.historical_fed_funds,
                as_of_date=as_of_date,
            )
            if path:  # "" = the plotter had no real data to draw from; the chart is left out
                generated_paths[c_id] = path

        elif c_type == "ROIC_WACC_SPREAD":
            path = plotter.plot_roic_wacc_spread_history(
                ticker=ticker,
                historical_roic=fin.historical_roic_5y,
                historical_wacc=fin.historical_wacc_5y,
                as_of_date=as_of_date,
            )
            if path:  # "" = the plotter had no real data to draw from; the chart is left out
                generated_paths[c_id] = path

        elif c_type == "DIVIDEND_BUYBACK_RAMP":
            path = plotter.plot_dividend_buyback_ramp(
                ticker=ticker,
                historical_shares=market.historical_shares_outstanding,
                historical_dps=market.historical_dividends_per_share,
                as_of_date=as_of_date,
            )
            if path:  # "" = the plotter had no real data to draw from; the chart is left out
                generated_paths[c_id] = path

        elif c_type == "SOTP_SEGMENT_BREAKDOWN":
            segs = [s.model_dump() for s in fin.operating_segments] if fin.operating_segments else []
            path = plotter.plot_sotp_segment_breakdown(
                ticker=ticker,
                segments=segs,
                as_of_date=as_of_date,
            )
            if path:  # "" = the plotter had no real data to draw from; the chart is left out
                generated_paths[c_id] = path

        elif c_type == "INSIDER_TRANSACTIONS":
            insider_list = [i.model_dump() for i in market.insider_transactions] if market.insider_transactions else []
            path = plotter.plot_insider_transactions(
                ticker=ticker,
                insider_data=insider_list,
                as_of_date=as_of_date,
            )
            if path:  # "" = the plotter had no real data to draw from; the chart is left out
                generated_paths[c_id] = path

    manifest.generated_chart_paths = generated_paths
    return generated_paths
