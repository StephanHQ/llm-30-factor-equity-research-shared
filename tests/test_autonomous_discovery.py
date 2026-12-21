"""
Unit tests for Universal Autonomous Data Discovery Service across all free API providers:
FRED, SEC EDGAR XBRL, Yahoo Finance, World Bank Open Data, CBOE, and AST Math Derivations.
"""

import pytest
from src.dal.autonomous_discovery import AutonomousDataDiscoveryService
from src.dal.models import TickerMarketData, FinancialStatementData, MacroEconomicData


@pytest.fixture
def mock_context():
    market = TickerMarketData(
        ticker="LMT",
        company_name="Lockheed Martin Corp",
        sector="Industrials",
        industry="Aerospace & Defense",
        current_price=340.43,
        market_cap=95e9,
        beta=0.85,
        forward_pe=14.0,
        order_backlog_usd=147e9,
        # The World Bank provider reads the company's own listing country; it
        # used to assume "US" for every company.
        listing_country="US",
    )
    fin = FinancialStatementData(
        total_revenue=65e9,
        operating_income=8.7e9,
        net_income=6.8e9,
        free_cash_flow=5.5e9,
        operating_cash_flow=7.0e9,
        # Measured capex, consistent with OCF - FCF above. Capital intensity is
        # read from it, not re-derived as OCF - FCF floored at 0.
        capital_expenditures=1.5e9,
        total_assets=50e9,
        total_debt=12e9,
        cash_and_equivalents=2.5e9,
        roic_pct=22.3,
        wacc_pct=5.5,
        gross_margin_pct=38.0,
        operating_margin_pct=13.5,
        current_ratio=1.45,
        # Measured, for this fixture. No fetcher sets current_ratio yet, so in a
        # real run it is the model's 1.5 default and discovery reports nothing.
        current_ratio_provenance="SEC_EDGAR_XBRL",
        return_on_equity_pct=35.0,
    )
    macro = MacroEconomicData(
        gdp_growth_rate=2.5,
        fed_funds_rate=0.25,
        cpi_inflation_rate=7.0,
        vix_index=22.0,
    )
    return market, fin, macro


@pytest.mark.live
def test_fred_series_discovery(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()
    
    # 1. High Yield Spread
    item = service.fetch_or_derive_metric(
        requested_name="High Yield Spread",
        category="MACRO",
        ticker="LMT",
        market=market,
        fin=fin,
        macro=macro,
        provider="FRED",
        provider_identifier="BAMLH0A0HYM2",
    )
    assert item is not None
    assert "FRED" in item.source_name
    assert item.raw_value > 0
    assert len(item.exact_citation_quote) > 0


@pytest.mark.live
def test_sec_edgar_xbrl_discovery(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()
    
    # 2. SEC EDGAR R&D or SG&A
    item = service.fetch_or_derive_metric(
        requested_name="R&D Investment Expense",
        category="FINANCIAL",
        ticker="LMT",
        market=market,
        fin=fin,
        macro=macro,
        provider="SEC_EDGAR",
        provider_identifier="ResearchAndDevelopmentExpense",
    )
    assert item is not None
    assert "SEC EDGAR" in item.source_name
    assert item.exact_citation_quote.startswith("SEC_EDGAR") or "SEC" in item.source_name


def test_yfinance_extended_discovery(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()
    
    # 3. Current Ratio Liquidity
    item = service.fetch_or_derive_metric(
        requested_name="Current Ratio Liquidity",
        category="FINANCIAL",
        ticker="LMT",
        market=market,
        fin=fin,
        macro=macro,
        provider="YFINANCE",
        provider_identifier="current_ratio",
    )
    assert item is not None
    assert item.raw_value == 1.45
    assert "Current Ratio" in item.exact_citation_quote


@pytest.mark.live
def test_world_bank_open_data_discovery(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()
    
    # 4. World Bank Sovereign Military % GDP
    item = service.fetch_or_derive_metric(
        requested_name="Military Expenditure % GDP",
        category="MACRO",
        ticker="LMT",
        market=market,
        fin=fin,
        macro=macro,
        provider="WORLD_BANK",
        provider_identifier="MS.MIL.XPND.GD.ZS",
    )
    assert item is not None
    assert "World Bank" in item.source_name
    assert "MS.MIL.XPND.GD.ZS" in item.exact_citation_quote
    assert item.raw_value > 0


def test_cboe_discovery_reports_nothing_rather_than_a_constant(mock_context):
    """The CBOE provider has no data source. It used to answer from a table of
    constants -- SKEW 134.2, VIX 18.5, VVIX 92.4 -- for every date, and this
    test pinned "SKEW > 100" to that constant. It now pins the absence."""
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()

    # 5. CBOE SKEW Tail-Risk Index
    item = service.fetch_or_derive_metric(
        requested_name="CBOE SKEW Index",
        category="MACRO",
        ticker="LMT",
        market=market,
        fin=fin,
        macro=macro,
        provider="CBOE",
        provider_identifier="^SKEW",
    )
    assert item is None or "CBOE" not in item.source_name


def test_ast_custom_derivation_discovery(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()
    
    # 6. AST Formula Derivation: (FCF / Operating Income) * 100
    item = service.fetch_or_derive_metric(
        requested_name="FCF Conversion Quality",
        category="FINANCIAL",
        ticker="LMT",
        market=market,
        fin=fin,
        macro=macro,
        provider="DERIVED",
        custom_derivation="(fcf / operating_income) * 100",
    )
    assert item is not None
    assert item.raw_value == pytest.approx((5.5e9 / 8.7e9) * 100, 0.1)
    assert "AST Algebra" in item.source_name
    assert "DERIVED_METRIC" in item.exact_citation_quote


@pytest.mark.live
def test_baseline_multi_provider_discovery(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()

    # 7. Baseline discovery across providers
    items = service.discover_extended_company_metrics(market, fin, macro)
    assert len(items) >= 4
    sources = [it.source_name for it in items]
    # The backlog has no measured provenance in this fixture (none exists in a
    # real run either), so the capital-intensity branch answers, from the
    # measured capex; and the derived items no longer claim "SEC EDGAR" as their
    # source, which they never checked.
    names = [it.metric_name for it in items]
    assert "Capital Intensity Ratio" in names and "Free Cash Flow Conversion Ratio" in names
    assert not any(it.raw_value is None for it in items)
    assert any("FRED" in s for s in sources)
    # The current ratio is reported under the source it came from (this
    # fixture's statements), not as "Yahoo Finance", which it never was; and
    # the CBOE constant that used to make up the count is gone.
    assert any("Current Ratio" in it.exact_citation_quote and "SEC_EDGAR_XBRL" in it.source_name
               for it in items)
    assert not any("CBOE" in s for s in sources)


@pytest.mark.live
def test_fetch_or_derive_metric_commodity_guard_off(mock_context):
    """Regression for open_llm_router_missing_dispatch_gap.md: a real FRED request whose
    metric name happens to mention a commodity keyword (e.g. "uranium") must NOT be
    keyword-matched into MultiAssetResolutionEngine's fabricated commodity registry when
    allow_multi_asset_resolution=False -- it should fall through to the real FRED fetch."""
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()

    item = service.fetch_or_derive_metric(
        requested_name="Uranium Spot Price vs Cash Cost",
        category="MACRO",
        ticker="CCJ",
        market=market,
        fin=fin,
        macro=macro,
        provider="FRED",
        provider_identifier="PURANUSDM",
        allow_multi_asset_resolution=False,
    )
    assert item is not None
    assert "Autonomous Commodity Engine" not in item.source_name
    assert "FRED" in item.source_name


@pytest.mark.live
def test_fetch_or_derive_metric_commodity_guard_default_on_unchanged(mock_context):
    """Non-regression: the new allow_multi_asset_resolution parameter defaults to True, so
    discover_extended_company_metrics and any other caller that doesn't pass it explicitly
    keeps today's existing commodity-keyword-match behavior unchanged."""
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()

    item = service.fetch_or_derive_metric(
        requested_name="Uranium Spot Price vs Cash Cost",
        category="MACRO",
        ticker="CCJ",
        market=market,
        fin=fin,
        macro=macro,
        provider="FRED",
        provider_identifier="PURANUSDM",
    )
    assert item is not None
    assert "Autonomous Commodity Engine" in item.source_name


# ---------------------------------------------------------------------------
# No fallback values: an input that is missing yields no item, never a stand-in.
# These run offline -- every request below resolves (or fails to) without a
# provider call.
# ---------------------------------------------------------------------------

def test_unresolvable_request_is_unavailable_not_one(mock_context):
    """It used to end in a 'deterministic fallback' answering 1.0, labelled
    'Autonomous Industry Model (<sector>)'."""
    market, fin, macro = mock_context
    item = AutonomousDataDiscoveryService().fetch_or_derive_metric(
        "Made Up Metric", "MACRO", "LMT", market, fin, macro,
        provider="NOT_A_REAL_PROVIDER", provider_identifier="XYZ123")
    assert item is None


def test_fred_request_naming_no_series_is_unavailable_not_indpro(mock_context):
    market, fin, macro = mock_context
    item = AutonomousDataDiscoveryService().fetch_or_derive_metric(
        "Some Macro Thing", "MACRO", "LMT", market, fin, macro, provider="FRED")
    assert item is None


def test_world_bank_needs_the_company_listing_country(mock_context):
    """No listing country means no World Bank answer -- it used to be the US's."""
    market, fin, macro = mock_context
    market = market.model_copy(update={"listing_country": None})
    item = AutonomousDataDiscoveryService().fetch_or_derive_metric(
        "Military Expenditure % GDP", "MACRO", "LMT", market, fin, macro,
        provider="WORLD_BANK", provider_identifier="MS.MIL.XPND.GD.ZS")
    assert item is None or "World Bank" not in item.source_name


def test_domain_derivations_use_measured_inputs_without_floors(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()

    # Net cash is a negative net debt, not a floor at 0.00x.
    net_cash = fin.model_copy(update={
        "total_debt": 1e9, "total_debt_provenance": "SEC_EDGAR_XBRL",
        "cash_and_equivalents": 3e9, "cash_and_equivalents_provenance": "SEC_EDGAR_XBRL",
        "ebitda": 10e9})
    lev = service._derive_domain_metric("net_debt_leverage", "LMT", market, net_cash, macro)
    assert lev is not None and lev.raw_value == -0.2

    # No EBITDA means no leverage ratio -- it used to be operating income x 1.25.
    assert service._derive_domain_metric(
        "net_debt_leverage", "LMT", market, net_cash.model_copy(update={"ebitda": None}), macro) is None
    # Debt whose provenance says UNAVAILABLE is not used, whatever number sits in it.
    assert service._derive_domain_metric(
        "net_debt_leverage", "LMT", market,
        net_cash.model_copy(update={"total_debt_provenance": "UNAVAILABLE"}), macro) is None

    # A negative operating income has no FCF conversion -- it used to be floored
    # to 1.0, giving FCF / $1 * 100.
    assert service._derive_domain_metric(
        "fcf_conversion", "LMT", market, fin.model_copy(update={"operating_income": -2e9}), macro) is None

    # No measured capex means no capital intensity -- it used to be OCF - FCF
    # floored at 0, a measured-looking 0.00% for an untagged filer.
    assert service._derive_domain_metric(
        "capital_intensity", "LMT", market, fin.model_copy(update={"capital_expenditures": None}), macro) is None

    # A backlog with no measured provenance is not divided by anything.
    assert service._derive_domain_metric("backlog_coverage", "LMT", market, fin, macro) is None


def test_ast_formula_with_an_unmeasured_variable_is_unavailable(mock_context):
    market, fin, macro = mock_context
    service = AutonomousDataDiscoveryService()
    # No macro record: `gdp` is unavailable, not a default-built model's value.
    assert service._evaluate_custom_ast_derivation(
        "revenue * gdp", "X", "MACRO", "LMT", market, fin, None) is None
    # `pe` is the forward P/E only; it no longer falls back to the trailing P/E.
    no_forward = market.model_copy(update={"forward_pe": None, "trailing_pe": 20.0})
    assert service._evaluate_custom_ast_derivation(
        "revenue / pe", "X", "FINANCIAL", "LMT", no_forward, fin, macro) is None
    with_forward = market.model_copy(update={"forward_pe_provenance": "TODAY_ONLY_YFINANCE_FORWARD_CONSENSUS"})
    item = service._evaluate_custom_ast_derivation(
        "revenue / pe", "X", "FINANCIAL", "LMT", with_forward, fin, macro)
    assert item is not None and item.raw_value == pytest.approx(65e9 / 14.0, rel=1e-6)
