"""
Regression tests for open_llm_router_missing_dispatch_gap.md: ideate_and_discover_metrics
used to dispatch every one of its six advertised providers (FRED/SEC_EDGAR/YFINANCE/
WORLD_BANK/CBOE/DERIVED) to AutonomousDataDiscoveryService methods that did not exist,
crashing any live use_llm=True run the moment the LLM proposed a metric with a provider
and identifier -- which is exactly what METRIC_IDEATION_PROMPT instructs it to do.

These tests monkeypatch only the LLM call itself (so they are deterministic and don't spend
real API credits); the downstream discovery_service.fetch_or_derive_metric calls hit real
free data providers (FRED, SEC EDGAR, Yahoo Finance, World Bank, CBOE), matching this
codebase's existing real-data-only test convention in tests/test_autonomous_discovery.py.
"""

import pytest
from src.router.llm_router import LLMRouter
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
        listing_country="US",   # the World Bank provider reads the company's own country
    )
    fin = FinancialStatementData(
        total_revenue=65e9,
        operating_income=8.7e9,
        net_income=6.8e9,
        free_cash_flow=5.5e9,
        operating_cash_flow=7.0e9,
        total_assets=50e9,
        total_debt=12e9,
        cash_and_equivalents=2.5e9,
        current_ratio=1.45,
        current_ratio_provenance="SEC_EDGAR_XBRL",   # measured, for this fixture
    )
    macro = MacroEconomicData(gdp_growth_rate=2.5, fed_funds_rate=0.25, cpi_inflation_rate=7.0, vix_index=22.0)
    return market, fin, macro


def _router_with_canned_llm_response(canned_response):
    router = LLMRouter()
    # `is_llm_available()` probes for the `claude` CLI; the stub below is what
    # actually answers, so the probe is forced rather than depending on whether
    # a CLI happens to be installed on the machine running the tests.
    router.is_llm_available = lambda: True
    router._call_default_tier = lambda prompt, system_message=None: canned_response
    return router


@pytest.mark.live
def test_ideate_and_discover_metrics_routes_all_six_advertised_providers(mock_context):
    """Direct regression for the crash: on unmodified pre-fix code, this raises
    AttributeError the moment the loop reaches the first requested metric, because
    ideate_and_discover_metrics called six discover_* methods that don't exist."""
    market, fin, macro = mock_context
    canned = {
        "requested_metrics": [
            {"metric_name": "High Yield Spread", "provider": "FRED", "provider_identifier": "BAMLH0A0HYM2", "category": "MACRO"},
            {"metric_name": "R&D Investment Expense", "provider": "SEC_EDGAR", "provider_identifier": "ResearchAndDevelopmentExpense", "category": "FINANCIAL"},
            {"metric_name": "Current Ratio Liquidity", "provider": "YFINANCE", "provider_identifier": "current_ratio", "category": "FINANCIAL"},
            {"metric_name": "Military Expenditure % GDP", "provider": "WORLD_BANK", "provider_identifier": "MS.MIL.XPND.GD.ZS", "category": "MACRO"},
            {"metric_name": "CBOE SKEW Index", "provider": "CBOE", "provider_identifier": "^SKEW", "category": "MACRO"},
            {"metric_name": "FCF Conversion Quality", "provider": "DERIVED", "derivation_formula": "(fcf / operating_income) * 100", "category": "FINANCIAL"},
        ]
    }
    router = _router_with_canned_llm_response(canned)
    service = AutonomousDataDiscoveryService()

    items = router.ideate_and_discover_metrics(
        company_name="Lockheed Martin Corp",
        ticker="LMT",
        sector="Industrials",
        industry="Aerospace & Defense",
        discovery_service=service,
        market=market,
        fin=fin,
        macro=macro,
    )

    # All six are routed without crashing (the regression this pins). Five
    # answer; CBOE has no data source and now says nothing rather than a
    # constant, and the current ratio is credited to where it came from rather
    # than to Yahoo, which it never was.
    assert len(items) >= 5
    sources = [it.source_name for it in items]
    assert any("FRED" in s for s in sources)
    assert any("SEC" in s for s in sources)
    assert any("Current Ratio" in it.exact_citation_quote and "SEC_EDGAR_XBRL" in it.source_name for it in items)
    assert any("World Bank" in s for s in sources)
    assert not any("CBOE" in s for s in sources)
    assert any("AST Algebra" in s for s in sources)


@pytest.mark.live
def test_ideate_and_discover_metrics_does_not_leak_commodity_resolution(mock_context):
    """Regression for the multi-asset guard: a real FRED request whose metric name happens
    to mention a commodity keyword must not be silently rerouted into the fabricated
    commodity registry -- it should resolve as a real FRED fetch instead."""
    market, fin, macro = mock_context
    canned = {
        "requested_metrics": [
            {"metric_name": "Uranium Spot Price vs Cash Cost", "provider": "FRED", "provider_identifier": "PURANUSDM", "category": "MACRO"},
        ]
    }
    router = _router_with_canned_llm_response(canned)
    service = AutonomousDataDiscoveryService()

    items = router.ideate_and_discover_metrics(
        company_name="Cameco Corp",
        ticker="CCJ",
        sector="Energy",
        industry="Uranium",
        discovery_service=service,
        market=market,
        fin=fin,
        macro=macro,
    )

    uranium_items = [it for it in items if "Uranium" in it.metric_name]
    assert len(uranium_items) >= 1
    assert "Autonomous Commodity Engine" not in uranium_items[0].source_name


@pytest.mark.live
def test_ideate_and_discover_metrics_never_crashes_on_hallucinated_provider(mock_context):
    """A provider value the LLM invents that isn't one of the six advertised options must
    never crash the pipeline."""
    market, fin, macro = mock_context
    canned = {
        "requested_metrics": [
            {"metric_name": "Made Up Metric", "provider": "NOT_A_REAL_PROVIDER", "provider_identifier": "XYZ123", "category": "MACRO"},
        ]
    }
    router = _router_with_canned_llm_response(canned)
    service = AutonomousDataDiscoveryService()

    items = router.ideate_and_discover_metrics(
        company_name="Lockheed Martin Corp",
        ticker="LMT",
        sector="Industrials",
        industry="Aerospace & Defense",
        discovery_service=service,
        market=market,
        fin=fin,
        macro=macro,
    )
    assert isinstance(items, list)


@pytest.mark.live
def test_ideate_and_discover_metrics_dispatch_exception_degrades_gracefully(mock_context, monkeypatch):
    """Defense-in-depth: even if fetch_or_derive_metric itself raises, the router must not
    propagate the exception, and should still backfill via the baseline discovery path."""
    market, fin, macro = mock_context
    canned = {
        "requested_metrics": [
            {"metric_name": "High Yield Spread", "provider": "FRED", "provider_identifier": "BAMLH0A0HYM2", "category": "MACRO"},
        ]
    }
    router = _router_with_canned_llm_response(canned)
    service = AutonomousDataDiscoveryService()

    real_fetch_or_derive_metric = service.fetch_or_derive_metric

    def _boom_only_for_llm_requested_metric(requested_name, *args, **kwargs):
        if requested_name == "High Yield Spread":
            raise ValueError("simulated provider failure")
        return real_fetch_or_derive_metric(requested_name, *args, **kwargs)

    monkeypatch.setattr(service, "fetch_or_derive_metric", _boom_only_for_llm_requested_metric)

    items = router.ideate_and_discover_metrics(
        company_name="Lockheed Martin Corp",
        ticker="LMT",
        sector="Industrials",
        industry="Aerospace & Defense",
        discovery_service=service,
        market=market,
        fin=fin,
        macro=macro,
    )
    # No metric survived the simulated failure, so the baseline backfill (>= 2 metrics) must fire.
    assert len(items) >= 2


# ---------------------------------------------------------------------------
# THE IDEATION RESULT HAS TO BE PINNED
#
# Which metrics get ideated is a model call, and its answer is embedded in all
# thirty downstream step prompts. It was the only model call in a run that was
# not cached, so a fresh draw changed every prompt, changed every prompt hash,
# and missed the whole step cache: SAX accumulated five distinct Factor 1
# entries, and a re-run that should have replayed from disk paid for all thirty
# steps again. Measured on two consecutive SAX runs -- one drew "Share
# Repurchase Cash Outflow", the next "FCF Yield on Market Cap".
# ---------------------------------------------------------------------------

def test_the_ideated_metric_set_is_cached_so_two_runs_get_the_same_prompts(mock_context, tmp_path):
    from src.router import llm_steps
    market, fin, macro = mock_context
    calls = []

    def _router():
        r = LLMRouter()
        r.is_llm_available = lambda: True
        r.step_cache = llm_steps.LLMStepCache(cache_dir=tmp_path)
        def _spy(prompt, system_message=None):
            calls.append(prompt)
            return {"requested_metrics": [
                {"metric_name": "High Yield Spread", "provider": "FRED",
                 "provider_identifier": "BAMLH0A0HYM2", "category": "MACRO"}]}
        r._call_default_tier = _spy
        return r

    kwargs = dict(company_name="Ströer SE & Co. KGaA", ticker="SAX.DE", sector="Communication Services",
                  industry="Advertising", archetype_name="X", as_of_date="2019-05-28")
    _router().ideate_and_discover_metrics(**kwargs)
    assert len(calls) == 1

    # A SECOND run, on a fresh router: the selection must come off disk.
    _router().ideate_and_discover_metrics(**kwargs)
    assert len(calls) == 1, "the second run re-ideated instead of reusing the pinned set"


def test_a_different_as_of_date_ideates_again(mock_context, tmp_path):
    """The pin is per (ticker, as_of_date). Reusing one date's metric set for
    another date would be look-ahead by the back door."""
    from src.router import llm_steps
    calls = []

    def _router():
        r = LLMRouter()
        r.is_llm_available = lambda: True
        r.step_cache = llm_steps.LLMStepCache(cache_dir=tmp_path)
        r._call_default_tier = lambda prompt, system_message=None: (
            calls.append(prompt) or {"requested_metrics": []})
        return r

    base = dict(company_name="Ströer SE & Co. KGaA", ticker="SAX.DE",
                sector="Communication Services", industry="Advertising", archetype_name="X")
    _router().ideate_and_discover_metrics(**base, as_of_date="2019-05-28")
    _router().ideate_and_discover_metrics(**base, as_of_date="2021-12-31")
    assert len(calls) == 2
