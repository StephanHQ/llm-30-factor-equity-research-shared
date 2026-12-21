"""
Unit tests for Step 0 Quantitative Screener Engine.
Verifies Magic Formula, Piotroski F-Score, Sloan Accruals, Beneish M-Score, and Altman Z-Score.
"""

import pytest
from src.dal.models import TickerMarketData, FinancialStatementData
from src.dal.screener_engine import ScreenerEngine


def test_greenblatt_magic_formula():
    market = TickerMarketData(
        ticker="TEST",
        market_cap=50000.0,
        market_cap_provenance="SEC_EDGAR_XBRL",
        enterprise_value=55000.0,
        enterprise_value_provenance="SEC_EDGAR_XBRL",
    )
    fin = FinancialStatementData(
        ebit=5500.0,
        working_capital=2000.0,
        net_fixed_assets=8000.0,
        net_fixed_assets_provenance="SEC_EDGAR_XBRL",
    )
    res = ScreenerEngine.calculate_greenblatt_magic_formula(market, fin)
    assert res["greenblatt_roc"] == 0.55  # 5500 / 10000
    assert res["greenblatt_earnings_yield"] == 0.10  # 5500 / 55000
    assert res["magic_formula_combined_score"] > 0


def test_piotroski_f_score_healthy():
    market = TickerMarketData(ticker="LMT")
    fin = FinancialStatementData(
        total_assets=50000.0,
        net_income=6000.0,
        operating_cash_flow=8000.0,
        roic_pct=15.0,
        roic_pct_provenance="SEC_EDGAR_XBRL",
        debt_to_equity_ratio=1.2,
        debt_to_equity_ratio_provenance="SEC_EDGAR_XBRL",
        current_ratio=1.4,
        current_ratio_provenance="SEC_EDGAR_XBRL",
        gross_margin_pct=38.0,
        historical_10y_gross_margin_median=35.0,
        total_revenue=55000.0,  # asset turnover is computed from measured revenue / assets
    )
    res = ScreenerEngine.calculate_piotroski_f_score(market, fin)
    assert res["piotroski_f_score"] >= 7
    assert res["piotroski_signals"]["roa_positive"] == 1
    assert res["piotroski_signals"]["cfo_greater_net_income"] == 1


def test_sloan_accrual_ratio():
    fin_clean = FinancialStatementData(
        total_assets=100000.0,
        net_income=5000.0,
        operating_cash_flow=7000.0,
        free_cash_flow=5000.0,  # CFI = FCF - CFO = -2000 -> CFO + CFI = 5000
    )
    res_clean = ScreenerEngine.calculate_sloan_accruals(fin_clean)
    assert res_clean["is_high_accrual_risk"] is False


def test_beneish_m_score_clean_and_manipulator():
    # Clean company
    fin_clean = FinancialStatementData(
        beneish_m_components={
            "DSRI": 1.0,
            "GMI": 1.0,
            "AQI": 1.0,
            "SGI": 1.05,
            "DEPI": 1.0,
            "SGAI": 1.0,
            "TATA": 0.02,
            "LVGI": 1.0,
        }
    )
    res_clean = ScreenerEngine.calculate_beneish_m_score(fin_clean)
    assert res_clean["beneish_m_score"] < -1.78
    assert res_clean["is_manipulation_suspect"] is False

    # Manipulator
    fin_flagged = FinancialStatementData(
        beneish_m_components={
            "DSRI": 2.5,
            "GMI": 1.8,
            "AQI": 2.2,
            "SGI": 2.1,
            "DEPI": 1.5,
            "SGAI": 1.8,
            "TATA": 0.35,
            "LVGI": 1.9,
        }
    )
    res_flagged = ScreenerEngine.calculate_beneish_m_score(fin_flagged)
    assert res_flagged["beneish_m_score"] > -1.78
    assert res_flagged["is_manipulation_suspect"] is True


def test_altman_z_score_distress_vs_safe():
    market_safe = TickerMarketData(ticker="SAFE", market_cap=80000.0, market_cap_provenance="SEC_EDGAR_XBRL")
    fin_safe = FinancialStatementData(
        total_assets=40000.0,
        total_liabilities=15000.0,
        total_liabilities_provenance="SEC_EDGAR_XBRL",
        working_capital=8000.0,
        retained_earnings=18000.0,
        ebit=7000.0,
        total_revenue=45000.0,
    )
    res_safe = ScreenerEngine.calculate_altman_z_score(market_safe, fin_safe)
    assert res_safe["altman_zone"] == "SAFE_ZONE"
    assert res_safe["altman_z_score"] > 2.99

    market_distress = TickerMarketData(ticker="DISTRESS", market_cap=200.0, market_cap_provenance="SEC_EDGAR_XBRL")
    fin_distress = FinancialStatementData(
        total_assets=1000.0,
        total_liabilities=3000.0,
        total_liabilities_provenance="SEC_EDGAR_XBRL",
        working_capital=-400.0,
        retained_earnings=-1500.0,
        ebit=-250.0,
        total_revenue=300.0,
    )
    res_distress = ScreenerEngine.calculate_altman_z_score(market_distress, fin_distress)
    assert res_distress["altman_zone"] == "DISTRESS_ZONE"
    assert res_distress["altman_z_score"] < 1.81


# ---------------------------------------------------------------------------
# No fallback values (2026-09-26): an unmeasured input is None, awards nothing,
# fires nothing, and is never replaced by a typed-in figure.
# ---------------------------------------------------------------------------

def test_unmeasured_inputs_award_no_piotroski_points_and_no_altman_zone():
    market = TickerMarketData(ticker="EMPTY")
    fin = FinancialStatementData()
    pio = ScreenerEngine.calculate_piotroski_f_score(market, fin)
    assert pio["piotroski_f_score"] == 0
    assert pio["piotroski_signals"] == {}
    assert len(pio["piotroski_unmeasured_signals"]) == 9
    alt = ScreenerEngine.calculate_altman_z_score(market, fin)
    assert alt["altman_z_score"] is None and alt["altman_zone"] is None


def test_unlabelled_current_ratio_and_asset_turnover_defaults_do_not_score():
    # current_ratio / asset_turnover were pydantic defaults (1.5 / 1.0) that
    # no fetcher set, yet each earned a Piotroski point for every company.
    fin = FinancialStatementData(current_ratio=1.5, current_ratio_provenance="UNAVAILABLE", asset_turnover=1.0)
    pio = ScreenerEngine.calculate_piotroski_f_score(TickerMarketData(ticker="X"), fin)
    assert "current_ratio_healthy" in pio["piotroski_unmeasured_signals"]
    assert "asset_turnover_healthy" in pio["piotroski_unmeasured_signals"]


def test_beneish_without_real_score_or_components_is_none_not_minus_1_995():
    res = ScreenerEngine.calculate_beneish_m_score(FinancialStatementData())
    assert res["beneish_m_score"] is None
    assert res["is_manipulation_suspect"] is False
    assert res["beneish_available"] is False


def test_short_squeeze_has_no_typed_in_days_to_cover_or_borrow_fee():
    res = ScreenerEngine.calculate_short_squeeze_risk_and_borrow_cost(TickerMarketData(ticker="X", short_percent_of_float=12.0))
    assert res["days_to_cover"] is None  # used to be short_float / 2.5
    assert res["borrow_fee_annual_pct"] is None  # used to be 1.0
    assert res["short_interest_available"] is True


def test_sbc_is_not_estimated_from_non_gaap_addbacks():
    fin = FinancialStatementData(non_gaap_addbacks_pct=25.0, total_revenue=1e9, free_cash_flow=1e8)
    res = ScreenerEngine.calculate_sbc_dilution_and_adjusted_fcf(fin)
    assert res["stock_based_compensation_usd"] is None  # used to be 40% of non-GAAP add-backs
    assert res["is_sbc_dilution_heavy"] is False
