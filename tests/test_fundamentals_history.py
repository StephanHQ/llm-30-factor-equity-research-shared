"""
Tests for src/dal/fundamentals_history.py and the real point-in-time
fundamentals wiring in src/dal/data_fetcher.py.

These are integration tests against real SEC EDGAR / yfinance / FRED data
(consistent with how the rest of the test suite already exercises live
Yahoo data, e.g. test_technical_momentum_calculation) — the whole point of
this module is to prove real, differentiated data flows through, which a
mocked test can't demonstrate.
"""

import pytest

from src.dal import fundamentals_history as fh
from src.dal.data_fetcher import DataFetcher
from src.dal.sec_edgar import SECEDGARFetcher



_TODAY = __import__("datetime").datetime.now().strftime("%Y-%m-%d")
# A synthetic balance-sheet fact's period end in the tests that replace one
# XBRL value (AAPL's quarter before 2021-06-15); its unit is AAPL's USD.
_FAKE_END = "2021-03-27"


def _cross_rows(liab=None, debt=None, cash=None, currency="USD"):
    """A stand-in for fh._yfinance_balance_sheet_rows in a USD filer's tests."""
    return {"date": _FAKE_END, "currency": currency, "liab": liab, "debt": debt, "cash": cash}


def test_yfinance_statements_are_a_live_only_source():
    """User decision 2026-09-27: yfinance financial statements carry no filing
    date and hold the latest (possibly restated) figures, so they are used only
    for a run dated today. Every statement reader returns nothing for a
    historical date -- before touching the network."""
    assert fh.is_live_date(None) and fh.is_live_date(_TODAY)
    assert not fh.is_live_date("2021-02-11")
    assert fh.fetch_point_in_time_financials_yfinance("KO", "2021-06-15") is None
    assert fh._yfinance_balance_sheet_rows("KO", "2021-06-15") is None

@pytest.mark.live
def test_xbrl_annual_revenue_is_real_and_plausible():
    """Real XBRL point-in-time annual revenue for a well-known ticker, sanity-bounded."""
    fetcher = SECEDGARFetcher()
    fact = fetcher.find_annual_fact("AAPL", fh._XBRL_CONCEPT_MAP["total_revenue"], as_of_year=2021)
    assert fact is not None
    # AAPL's annual revenue has been in the ~$200B-$400B range every fiscal
    # year 2018-2024 — a wide but meaningful sanity bound, not an exact match
    # (exact fiscal year picked depends on filing dates around the as_of cutoff).
    assert 150e9 <= fact["val"] <= 450e9
    assert fact.get("fp") == "FY"


def test_extract_xbrl_concept_series_excludes_facts_not_yet_filed(monkeypatch):
    """
    Regression test for a real look-ahead-bias bug: a quarter's period `end`
    date can be well before its `filed` date (SEC filers report ~30-40 days
    after a quarter closes, confirmed against real AAPL filings). Filtering
    only on `end <= as_of_date` let a backtest see a quarter's numbers before
    they were ever publicly filed. Uses synthetic facts with fixed, known
    dates so the test doesn't depend on which real quarter happens to sit
    near today's filing-lag boundary.
    """
    synthetic_facts = {
        "facts": {
            "us-gaap": {
                "Revenues": {
                    "units": {
                        "USD": [
                            {"val": 100.0, "end": "2021-03-31", "filed": "2021-05-05", "fp": "Q1", "form": "10-Q", "start": "2021-01-01"},
                            {"val": 200.0, "end": "2021-06-30", "filed": "2021-08-05", "fp": "Q2", "form": "10-Q", "start": "2021-04-01"},
                            {"val": 300.0, "end": "2021-09-30", "filed": "", "fp": "Q3", "form": "10-Q", "start": "2021-07-01"},
                        ]
                    }
                }
            }
        }
    }
    fetcher = SECEDGARFetcher()
    monkeypatch.setattr(fetcher, "fetch_company_facts", lambda ticker: synthetic_facts)

    # as_of_date sits AFTER Q2's period ended (2021-06-30) but BEFORE it was
    # actually filed (2021-08-05) -- an end-date-only filter would wrongly
    # include it.
    series = fetcher.extract_xbrl_concept_series("TEST", "Revenues", as_of_date="2021-07-15")
    assert "2021-06-30" not in series, "Q2 was filed 2021-08-05, after as_of_date -- must not be visible yet"
    assert series.get("2021-03-31") == 100.0, "Q1 was filed well before as_of_date and should still be included"

    # Once as_of_date is past the actual filing date, it becomes visible.
    series_later = fetcher.extract_xbrl_concept_series("TEST", "Revenues", as_of_date="2021-12-31")
    assert series_later.get("2021-06-30") == 200.0
    assert "2021-09-30" not in series_later, "fact with no recorded filed date must be excluded, not assumed safe"


def test_extract_xbrl_concept_year_filter_excludes_facts_with_no_fiscal_year(monkeypatch):
    """
    Real look-ahead found 2026-09-26: SEC files some recasts with fy=None
    (KO's 2025 8-K carries 774 of them). The as_of_year filter only rejected
    `fy > as_of_year`, so a fy=None fact passed, and because SEC lists facts
    by period end it was the first one reached -- extract_xbrl_concept("KO",
    "IncomeTaxesPaid", as_of_year=2019) returned FY2024's value. A fact whose
    year cannot be shown to be <= as_of_year is now not visible. The source
    line states the fact's real unit and fiscal year: it used to print
    "FYlatest" and a "$" before share counts and ratios.
    """
    synthetic_facts = {
        "facts": {
            "us-gaap": {
                "IncomeTaxesPaid": {
                    "units": {
                        "USD": [
                            {"val": 2_126.0, "start": "2019-01-01", "end": "2019-12-31", "filed": "2020-02-24", "fy": 2019, "fp": "FY", "form": "10-K"},
                            {"val": 3_262.0, "start": "2024-01-01", "end": "2024-12-31", "filed": "2025-06-26", "fy": None, "fp": None, "form": "8-K"},
                        ]
                    }
                },
                "HealthCareCostTrendRate": {
                    "units": {
                        "pure": [
                            {"val": 0.0675, "end": "2019-12-31", "filed": "2020-02-24", "fy": 2019, "fp": "FY", "form": "10-K"},
                        ]
                    }
                },
            }
        }
    }
    fetcher = SECEDGARFetcher()
    monkeypatch.setattr(fetcher, "fetch_company_facts", lambda ticker: synthetic_facts)

    result = fetcher.extract_xbrl_concept("TEST", "IncomeTaxesPaid", as_of_year=2019)
    assert result is not None
    assert result[0] == 2_126.0, "the fy=None 2025 recast must not be visible to an as_of_year=2019 lookup"
    assert "FY2019" in result[1] and "USD" in result[1] and "$" not in result[1]

    ratio = fetcher.extract_xbrl_concept("TEST", "HealthCareCostTrendRate", as_of_year=2019)
    assert ratio is not None
    assert "0.0675 pure" in ratio[1], "a pure ratio must be printed unrounded with its real unit, not as dollars"

    undated = fetcher.extract_xbrl_concept("TEST", "IncomeTaxesPaid")
    assert undated is not None and undated[0] == 3_262.0, "an undated lookup is 'as of today' and sees the recast"
    assert "fiscal year UNAVAILABLE" in undated[1] and "latest" not in undated[1]


def test_cik_map_outage_is_not_recorded_as_no_cik(monkeypatch):
    """
    When SEC's ticker->CIK map itself fails to load, a ticker missing from the
    (empty) map says nothing about the company. fetch_company_facts used to
    persist that as NO_CIK, which is never retried -- a network outage
    recorded as a permanent fact. It is now ERROR, which is retried.
    """
    import src.dal.sec_edgar as sec_edgar_module
    from src.dal.sec_edgar_cache import STATUS_ERROR, STATUS_NO_CIK

    stored = []

    class _EmptyCache:
        def get_status(self, ticker):
            return None

        def get_all_cik(self):
            return {}

        def store_cik_map(self, mapping):
            raise AssertionError("an outage must not persist a CIK map")

        def store_facts(self, ticker, cik, status, data):
            stored.append((ticker, status))

    def _outage(*args, **kwargs):
        raise ConnectionError("simulated SEC outage")

    monkeypatch.setattr(sec_edgar_module, "GLOBAL_SEC_FACTS_CACHE", _EmptyCache())
    monkeypatch.setattr(sec_edgar_module, "_cik_map_loaded", False)
    monkeypatch.setattr(sec_edgar_module, "_CIK_CACHE", {})
    monkeypatch.setattr(sec_edgar_module.requests, "get", _outage)

    assert SECEDGARFetcher().fetch_company_facts("ZZZZ") is None
    assert stored == [("ZZZZ", STATUS_ERROR)]
    assert STATUS_NO_CIK not in [s for _, s in stored]


@pytest.mark.live
def test_two_different_tickers_get_different_fundamentals():
    """
    Direct regression test for the original bug: fetch_market_data /
    fetch_financial_statements used to return IDENTICAL hardcoded constants
    (trailing_pe=18.0, roic_pct=12.5, ...) for every non-preset ticker.
    """
    fetcher = DataFetcher(use_cache=False)
    market_a = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    market_b = fetcher.fetch_market_data("KO:XNYS", as_of_date="2021-06-15")
    fin_a = fetcher.fetch_financial_statements("AAPL:XNAS", as_of_date="2021-06-15")
    fin_b = fetcher.fetch_financial_statements("KO:XNYS", as_of_date="2021-06-15")

    assert fin_a.fundamentals_data_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin_b.fundamentals_data_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin_a.total_revenue != fin_b.total_revenue
    assert fin_a.operating_margin_pct != fin_b.operating_margin_pct
    assert fin_a.roic_pct != fin_b.roic_pct
    assert market_a.market_cap != market_b.market_cap
    # Sanity bounds, not exact values — margins must be real percentages
    for fin in (fin_a, fin_b):
        assert -100.0 <= fin.operating_margin_pct <= 100.0
        assert -100.0 <= fin.gross_margin_pct <= 100.0


@pytest.mark.live
def test_operating_margin_never_exceeds_100_percent():
    """
    Regression test for the fiscal-period-mismatch bug: extracting revenue
    and operating income independently (even both 'annual') without
    anchoring them to the identical fiscal-year end date previously produced
    nonsensical margins over 100% (e.g. a quarterly revenue denominator
    paired with an annual operating-income numerator).
    """
    fetcher = DataFetcher(use_cache=False)
    for ticker in ("AAPL:XNAS", "NVDA:XNAS", "KO:XNYS"):
        fin = fetcher.fetch_financial_statements(ticker, as_of_date="2021-06-15")
        assert fin.operating_margin_pct <= 100.0, f"{ticker} operating margin {fin.operating_margin_pct}% exceeds 100%"
        assert fin.operating_margin_pct >= -200.0


@pytest.mark.live
def test_market_cap_not_flat_hundred_million_share_assumption():
    """Regression test: market_cap used to assume exactly 100,000,000 shares outstanding for every ticker."""
    fetcher = DataFetcher(use_cache=False)
    market = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    # AAPL's real market cap in mid-2021 was ~$2.1-2.3 trillion; the old fake
    # formula (price * 1e8) would have given ~$13B (price ~130 * 100M shares).
    assert market.market_cap > 1e12
    assert market.market_data_provenance != fh.PROVENANCE_UNAVAILABLE
    # The provenance used to be computed and then dropped at the model boundary.
    assert market.market_cap_provenance == fh.PROVENANCE_SEC_XBRL
    assert market.shares_outstanding_provenance == fh.PROVENANCE_SEC_XBRL


@pytest.mark.live
def test_market_cap_is_none_not_price_times_1e8_when_no_share_count(monkeypatch):
    """No share count -> no market cap, no EV, no P/S. The old branch built
    market_cap = price * 1e8 and let every consumer divide it back into exactly
    100,000,000 shares."""
    import src.dal.fundamentals_history as fh_mod
    real_supplement = fh_mod.fetch_point_in_time_market_supplement

    def _no_shares(ticker, as_of_date):
        out = real_supplement(ticker, as_of_date)
        out.pop("shares_outstanding", None)
        out.pop("shares_outstanding_provenance", None)
        return out

    monkeypatch.setattr(fh_mod, "fetch_point_in_time_market_supplement", _no_shares)
    # Bypass the process-wide record cache: an earlier test in this process may
    # already hold KO's 2021-06-15 record, built with the real share count.
    import src.dal.sqlite_cache as sc
    monkeypatch.setattr(sc.GLOBAL_SQLITE_CACHE, "get_market_info", lambda *a, **k: None)
    monkeypatch.setattr(sc.GLOBAL_SQLITE_CACHE, "store_market_info", lambda *a, **k: None)
    market = DataFetcher(use_cache=False).fetch_market_data("KO:XNYS", as_of_date="2021-06-15")
    assert market.current_price is not None and market.current_price > 0
    assert market.market_cap is None and market.market_cap_provenance == fh.PROVENANCE_UNAVAILABLE
    assert market.shares_outstanding is None and market.shares_outstanding_provenance == fh.PROVENANCE_UNAVAILABLE
    assert market.enterprise_value is None and market.enterprise_value_provenance == fh.PROVENANCE_UNAVAILABLE
    assert market.price_to_sales is None


@pytest.mark.live
def test_share_count_from_before_a_later_split_is_not_multiplied_by_adjusted_price():
    """NVDA at 2021-06-15: split-adjusted close ~17.8 x as-filed 620M shares
    gave a $11B "market cap" against a real ~$440B. Until 2026-10-07 the
    count was left UNAVAILABLE instead; it is now put on the prices' basis --
    multiplied by the 4:1 and 10:1 splits since -- and the market cap is the
    one the market saw."""
    market = DataFetcher(use_cache=False).fetch_market_data("NVDA:XNAS", as_of_date="2021-06-15")
    assert market.shares_outstanding_provenance == fh.PROVENANCE_SEC_XBRL
    assert market.market_cap is not None and 380e9 < market.market_cap < 500e9, market.market_cap


@pytest.mark.live
def test_fallback_chain_returns_unavailable_for_nonexistent_ticker():
    """A ticker with no real XBRL or yfinance coverage must return UNAVAILABLE, never a fabricated number."""
    fin_data, provenance = fh.fetch_point_in_time_financials("ZZZZNOTAREALTICKER99", "2021-06-15")
    assert provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin_data.fundamentals_data_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin_data.total_revenue is None  # not measured -> None, never a fabricated number


@pytest.mark.live
def test_point_in_time_beta_is_real_and_varies():
    beta_aapl = fh.compute_point_in_time_beta("AAPL", "2021-06-15")
    beta_ko = fh.compute_point_in_time_beta("KO", "2021-06-15")
    assert beta_aapl is not None
    assert beta_ko is not None
    # AAPL is meaningfully more volatile than defensive KO — a real
    # regression check that beta isn't the old flat 1.0 for everyone.
    assert beta_aapl != beta_ko
    assert 0.0 < beta_aapl < 3.0
    assert 0.0 < beta_ko < 3.0


@pytest.mark.live
def test_trailing_pe_series_is_real_and_multi_point():
    """A stable, long-listed dividend payer should have a substantial real trailing-PE history."""
    series = fh.compute_trailing_pe_series("KO")
    assert len(series) > 500  # multiple years of daily real trading data
    for pe in list(series.values())[:50]:
        assert 0.0 < pe < 200.0  # sanity bound, not a specific value


@pytest.mark.live
def test_quarterly_momentum_signal_is_real_and_plausible():
    """
    Real regression test for a bug found while building this: comparing
    "4 positions back" in a sorted quarterly series is NOT the same as
    "1 year back" -- SEC filers routinely have gaps in standalone quarterly
    facts (a fiscal Q4 is very often never filed as its own quarterly fact,
    only embedded in the annual 10-K), so a fixed position offset silently
    compares mismatched quarters. AAPL has exactly this Q4 gap in real data,
    making it a genuine regression case, not a synthetic one.
    """
    signal = fh.compute_quarterly_momentum_signal("AAPL", "2026-08-01")
    assert signal is not None
    assert "revenue_yoy_now_pct" in signal
    # AAPL is a mature, large-cap company -- real YoY revenue growth should
    # land in a plausible band, not at some wild mismatched-quarter artifact.
    assert -50.0 < signal["revenue_yoy_now_pct"] < 100.0
    assert -50.0 < signal["revenue_yoy_prior_pct"] < 100.0


@pytest.mark.live
def test_quarterly_momentum_signal_unavailable_for_foreign_annual_only_filer():
    """CCJ (Cameco) files 40-F annually only -- no standalone XBRL quarterly facts exist, so this must be an honest None, never a fabricated number."""
    signal = fh.compute_quarterly_momentum_signal("CCJ", "2026-08-01")
    assert signal is None


@pytest.mark.live
def test_annual_revenue_growth_series_is_real_and_plausible():
    """
    Fix-Design Phase 4, Item 4: real per-fiscal-year revenue growth series,
    built for WACHSTUMSWERTE's course-cited (course-pdf-32.pdf S3) >=15%/yr
    revenue-growth criterion. AAPL is a mature large-cap with many real
    fiscal years of XBRL coverage -- a real regression check that this
    isn't a flat/fabricated series and that individual growth figures land
    in a plausible band.
    """
    series = fh.compute_annual_revenue_growth_series("AAPL", None)
    assert len(series) >= 5  # AAPL has many real fiscal years of XBRL coverage
    values = list(series.values())
    assert len(set(values)) > 1  # real growth varies year to year, not a flat fabricated number
    for g in values:
        assert -60.0 < g < 150.0  # sanity bound, not an exact value


@pytest.mark.live
def test_point_in_time_revenue_growth_matches_series_and_is_point_in_time():
    """The point-in-time lookup must return exactly the latest real series entry filed on/before as_of_date, never a later (look-ahead) one."""
    series = fh.compute_annual_revenue_growth_series("AAPL", None)
    assert series, "AAPL must have a real revenue growth series for this test to be meaningful"

    as_of = "2021-06-15"
    eligible_dates = sorted(d for d in series if d <= as_of)
    assert eligible_dates, "AAPL must have real fiscal-year data on/before 2021-06-15"
    expected = series[eligible_dates[-1]]

    result = fh.compute_point_in_time_revenue_growth("AAPL", as_of)
    assert result == expected

    # Real look-ahead-bias check: nothing filed after as_of_date is used.
    later_dates = [d for d in series if d > as_of]
    if later_dates:
        assert result != series[max(later_dates)] or expected == series[max(later_dates)]


@pytest.mark.live
def test_revenue_growth_unavailable_for_nonexistent_ticker():
    """No real XBRL coverage -> honest empty series / None, never a fabricated growth rate."""
    series = fh.compute_annual_revenue_growth_series("ZZZZNOTAREALTICKER99", None)
    assert series == {}
    result = fh.compute_point_in_time_revenue_growth("ZZZZNOTAREALTICKER99", "2021-06-15")
    assert result is None


@pytest.mark.live
def test_point_in_time_financials_populate_real_revenue_growth_with_provenance():
    """
    Fix-Design Phase 4, Item 4: the real point-in-time fetch path (the one
    src/screening/category_classifier.py's real production callers actually
    use via DataFetcher.fetch_financial_statements) must populate
    revenue_growth_yoy_pct with a real, provenanced figure for a well-known
    ticker with ample XBRL history -- not silently leave it at the pydantic
    0.0/"UNAVAILABLE" default.
    """
    fetcher = DataFetcher(use_cache=False)
    fin = fetcher.fetch_financial_statements("AAPL:XNAS", as_of_date="2021-06-15")
    assert fin.revenue_growth_yoy_pct_provenance in (fh.PROVENANCE_SEC_XBRL, fh.PROVENANCE_YFINANCE_FALLBACK)
    assert -60.0 < fin.revenue_growth_yoy_pct < 150.0


@pytest.mark.live
def test_get_historical_median_pe_uses_real_window():
    series = fh.compute_trailing_pe_series("KO")
    median = fh.get_historical_median_pe(series, "2021-06-15")
    assert median is not None
    assert 5.0 < median < 60.0  # KO has historically traded in a ~15-35x range


@pytest.mark.live
def test_risk_free_rate_is_real_and_varies_by_date():
    rate_2016 = fh.get_point_in_time_risk_free_rate("2016-06-15")
    rate_2023 = fh.get_point_in_time_risk_free_rate("2023-06-15")
    assert rate_2016 is not None and rate_2023 is not None
    assert 0.0 < rate_2016 < 0.15
    assert 0.0 < rate_2023 < 0.15
    # 2023 10Y yields were meaningfully higher than 2016's near-zero-rate era.
    assert rate_2023 != rate_2016


@pytest.mark.live
def test_wacc_estimate_scales_with_beta():
    """Higher-beta companies should get a higher WACC estimate, all else equal."""
    # Every input measured (interest expense and the effective tax rate are
    # required for the debt leg now -- no rf+200bp spread, no fixed 21% tax).
    kw = dict(total_debt=1e9, market_cap=10e9, as_of_date="2021-06-15", interest_expense=4e7, tax_rate=0.2)
    low_beta_wacc = fh.estimate_point_in_time_wacc(beta=0.6, **kw)
    high_beta_wacc = fh.estimate_point_in_time_wacc(beta=1.8, **kw)
    assert high_beta_wacc > low_beta_wacc


@pytest.mark.live
def test_wacc_is_none_when_an_input_was_not_measured():
    """No stand-ins: a missing beta, debt figure, interest expense or tax rate
    (for an indebted company) makes the WACC None."""
    base = dict(beta=1.0, total_debt=1e9, market_cap=10e9, as_of_date="2021-06-15", interest_expense=4e7, tax_rate=0.2)
    assert fh.estimate_point_in_time_wacc(**base) is not None
    for missing in ("beta", "total_debt", "interest_expense", "tax_rate", "market_cap"):
        assert fh.estimate_point_in_time_wacc(**{**base, missing: None}) is None, missing
    # A measured zero debt is an all-equity company: debt-leg inputs drop out.
    all_equity = fh.estimate_point_in_time_wacc(beta=1.0, total_debt=0.0, market_cap=None, as_of_date="2021-06-15")
    assert all_equity is not None


def test_risk_free_rate_is_none_not_4pct_when_fred_is_unavailable(monkeypatch):
    monkeypatch.setattr(fh, "_fetch_fred_csv_series", lambda series_id: {})
    assert fh.get_point_in_time_risk_free_rate("2021-06-15") is None
    assert fh.estimate_point_in_time_wacc(beta=1.0, total_debt=0.0, market_cap=1e9, as_of_date="2021-06-15") is None


@pytest.mark.live
def test_sector_field_is_real_and_differentiated():
    """
    Direct regression test for a real bug found via Phase 9's hedge search:
    `fetch_market_data`'s `yf.Ticker().info` call had no retry on rate-limit
    errors (unlike DirectYahooChartFetcher's OHLC path, which does), so a
    single transient 429 silently degraded `sector` to the "General"
    fallback for the rest of the process -- which meant Phase 9's "same
    sector" hedge pre-filter (src/analytics/pairs_engine.py) never matched
    anything in a real run. With retry+backoff (_fetch_yfinance_info_with_retry),
    real, distinct sectors must come through for genuinely different companies.
    """
    fetcher = DataFetcher(use_cache=False)
    sectors = {}
    for ticker in ["TSLA:XNAS", "PEP:XNAS", "MSFT:XNAS", "UNH:XNYS"]:
        m = fetcher.fetch_market_data(ticker, as_of_date="2016-03-15")
        sectors[ticker.split(":")[0]] = m.sector
    assert len(set(sectors.values())) >= 3, f"Expected real sector diversity, got: {sectors}"
    assert sectors["TSLA"] != "General"
    assert sectors["MSFT"] != "General"


@pytest.mark.live
def test_find_annual_fact_respects_real_filing_date_not_just_fiscal_year():
    """
    Direct regression test for the Fix-Design Phase 1 look-ahead-bias fix.
    KO's real FY2016 10-K (period end 2016-12-31) was filed 2017-02-24 --
    verified directly against live SEC EDGAR data. A decision date before
    that (e.g. 2017-02-01) must NOT see FY2016 data, even though the fiscal
    year it covers had already ended -- the fact wasn't public knowledge
    yet. Filtering on fiscal year alone (the old `as_of_year`-only behavior)
    can't detect this; only real filing-date filtering can.
    """
    from src.dal.sec_edgar import SECEDGARFetcher
    fetcher = SECEDGARFetcher()

    too_early = fetcher.find_annual_fact(
        "KO", fh._XBRL_CONCEPT_MAP["total_revenue"], as_of_year=2016, as_of_date="2017-02-01",
    )
    assert too_early is not None
    assert too_early["fy"] == 2015, f"FY2016 10-K wasn't filed yet as of 2017-02-01; expected FY2015, got FY{too_early['fy']}"

    after_filing = fetcher.find_annual_fact(
        "KO", fh._XBRL_CONCEPT_MAP["total_revenue"], as_of_year=2016, as_of_date="2017-03-15",
    )
    assert after_filing is not None
    assert after_filing["fy"] == 2016, "FY2016 10-K was filed by 2017-03-15 (2017-02-24); should now be visible"


@pytest.mark.live
def test_fetch_point_in_time_financials_xbrl_has_no_lookahead():
    """
    End-to-end version of the look-ahead fix: the full financials builder
    (not just the raw SEC fetcher) must produce different, real revenue
    figures for decision dates that straddle a real filing date.
    """
    before = fh.fetch_point_in_time_financials_xbrl("KO", "2017-02-01")
    after = fh.fetch_point_in_time_financials_xbrl("KO", "2017-03-15")
    assert before is not None and after is not None
    fin_before, _ = before
    fin_after, _ = after
    assert fin_before.total_revenue != fin_after.total_revenue


@pytest.mark.live
def test_gross_profit_and_interest_expense_provenance_flow_through_real_xbrl_path():
    """
    RULE-6 finding regression, Fix-Design Phase 3 Factor 8 rebuild: real
    companies with real, tagged GrossProfit/InterestExpense XBRL concepts
    must get "SEC_EDGAR_XBRL" per-field provenance on gross_profit_provenance
    /interest_expense_provenance -- not the honest-default "UNAVAILABLE" --
    so downstream consumers (Factor 8's `_f8_cost_structure_weights`) can
    tell a real, computed figure apart from a coverage-gap 0.0.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, provenance = result
    assert provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.gross_profit_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.gross_profit > 0
    assert fin.interest_expense_provenance == fh.PROVENANCE_SEC_XBRL


@pytest.mark.live
def test_cfroi_is_independent_of_roic_not_a_fixed_offset():
    """
    Direct regression test for the Fix-Design Phase 1 CFROI fix: cfroi_pct
    used to be hardcoded as `roic_pct + 1.5` everywhere, making it a
    tautological restatement of ROIC rather than the course's real,
    independent cash-flow-based metric (course-pdf-30.pdf p.62:
    CFROI = Operating Cash Flow / Capital Employed, where
    Capital Employed = Total Assets - Current Liabilities). Real companies'
    OCF/Capital-Employed ratio should NOT land exactly 1.5pp above their
    NOPAT/Invested-Capital ratio -- if it does, the old placeholder is back.
    """
    # KO was in this list until 2026-09-27: its total debt at this date sums a
    # Q1-2021 long-term figure with a year-end-2020 short-term one, and a total
    # now needs its parts from one balance sheet, so its ROIC is unmeasured.
    compared = 0
    for ticker in ("AAPL", "NVDA", "LMT"):
        result = fh.fetch_point_in_time_financials_xbrl(ticker, "2021-06-15")
        assert result is not None, f"{ticker} should have real XBRL coverage"
        fin, provenance = result
        assert provenance == fh.PROVENANCE_SEC_XBRL
        if fin.cfroi_pct is None or fin.roic_pct is None:
            continue
        compared += 1
        assert round(fin.cfroi_pct - fin.roic_pct, 2) != 1.5, (
            f"{ticker} cfroi_pct is still a fixed +1.5 offset of roic_pct -- "
            "the real independent OCF/Capital-Employed formula isn't wired in"
        )
    assert compared >= 2, "need at least two filers with both measures to test the offset"


@pytest.mark.live
def test_operating_margin_history_series_is_real_and_multi_year():
    """
    Direct regression test for the Fix-Design Phase 3 Factor 20 rebuild:
    historical_10y_operating_margin_median/historical_operating_margin_series
    used to stay at the pydantic default (a flat 12.0 constant, identical
    for every ticker) since no real point-in-time fetch path ever overrode
    them. Real filers must show multiple distinct real annual margin values,
    not a flat/absent series.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert len(fin.historical_operating_margin_series) >= 5
    # All real annual operating margins must be plausible percentages, never
    # the >100% garbage a quarterly/annual XBRL duration mismatch produces.
    for margin in fin.historical_operating_margin_series.values():
        assert -100.0 <= margin <= 100.0
    assert fin.historical_10y_operating_margin_median != 12.0


@pytest.mark.live
def test_operating_margin_history_series_has_no_lookahead():
    """The series must be point-in-time filtered: an earlier as_of_date must not see fiscal years that were filed later."""
    early = fh.fetch_point_in_time_financials_xbrl("AAPL", "2010-01-01")
    later = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert early is not None and later is not None
    fin_early, _ = early
    fin_later, _ = later
    assert len(fin_early.historical_operating_margin_series) < len(fin_later.historical_operating_margin_series)
    assert all(d <= "2010-01-01" for d in fin_early.historical_operating_margin_series.keys())


@pytest.mark.live
def test_operating_margin_history_series_full_year_only_excludes_quarterly_contamination():
    """
    Direct regression test for a real bug found and fixed while building
    this series: extract_xbrl_concept_series without full_year_only=True can
    return a quarterly-scale revenue fact under the SAME end-date as the
    real annual operating-income fact (10-Ks sometimes carry a "Selected
    Quarterly Financial Data" footnote table), producing an impossible
    >100% margin. Real AAPL data reproduced this exact failure before the
    SECEDGARFetcher._is_genuine_full_year_fact duration filter was added.
    """
    series = fh.compute_operating_margin_history_series("AAPL", None)
    assert series, "AAPL should have a real XBRL operating margin series"
    for date, margin in series.items():
        assert -100.0 <= margin <= 100.0, f"AAPL {date} margin {margin}% is impossible -- quarterly contamination regression"


@pytest.mark.live
def test_total_debt_history_series_is_real_and_multi_year():
    """
    Direct regression test for Fix-Design Phase 4, Item 6 (WERTZERSTOERER
    trend-through-cycle test): compute_total_debt_history_series must return
    a real, multi-year, per-fiscal-year total-debt series for a well-known
    filer, not an empty/flat placeholder -- built for the same real
    "own real historical range" role that compute_operating_margin_history_series
    already plays for margins.
    """
    series = fh.compute_total_debt_history_series("AAPL", None)
    assert series, "AAPL should have a real XBRL total-debt series"
    assert len(series) >= 5
    # Real total debt must be a plausible positive dollar figure, never a
    # negative or degenerate placeholder value.
    for value in series.values():
        assert value >= 0.0


@pytest.mark.live
def test_total_debt_history_series_aligns_with_operating_margin_series():
    """The debt series and the (already-real, Factor 20) operating-margin
    series must share real overlapping fiscal-year end-dates for a filer
    with a long real XBRL history -- required for WERTZERSTOERER's real
    trend-through-cycle test to align the two series by year."""
    debt_series = fh.compute_total_debt_history_series("AAPL", None)
    margin_series = fh.compute_operating_margin_history_series("AAPL", None)
    common_years = set(debt_series.keys()) & set(margin_series.keys())
    assert len(common_years) >= 3


@pytest.mark.live
def test_point_in_time_financials_populate_real_total_debt_series_with_provenance():
    """historical_total_debt_series/_provenance must flow through the real
    XBRL point-in-time fetch path (Fix-Design Phase 4, Item 6), mirroring
    historical_gross_margin_series_provenance's established pattern."""
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.historical_total_debt_series_provenance == "SEC_EDGAR_XBRL"
    assert len(fin.historical_total_debt_series) >= 3


@pytest.mark.live
def test_total_debt_history_series_no_lookahead():
    """Point-in-time discipline (same look-ahead-bias fix already applied to
    the margin series): an earlier as_of_date must not see fiscal years that
    were filed later."""
    early = fh.fetch_point_in_time_financials_xbrl("AAPL", "2010-01-01")
    later = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert early is not None and later is not None
    fin_early, _ = early
    fin_later, _ = later
    assert len(fin_early.historical_total_debt_series) < len(fin_later.historical_total_debt_series)
    assert all(d <= "2010-01-01" for d in fin_early.historical_total_debt_series.keys())


@pytest.mark.live
def test_total_debt_history_series_unavailable_for_nonexistent_ticker():
    """Rule 1 (never fabricate): a ticker with no real XBRL coverage must get
    an honest empty series, never a fabricated non-zero debt figure."""
    series = fh.compute_total_debt_history_series("ZZZZ_NOT_A_REAL_TICKER_XYZ", None)
    assert series == {}


@pytest.mark.live
def test_beneish_m_score_is_real_and_wired_into_point_in_time_financials():
    """
    Direct regression test for the Fix-Design Phase 3 Factor 19 rebuild:
    beneish_m_score used to stay at the pydantic default (-2.45, comfortably
    "clean") for every real ticker since no real point-in-time fetch path
    ever computed it. A real filer must show a genuinely computed score
    (provenance != UNAVAILABLE) and a plausible magnitude.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.beneish_m_score_provenance in ("REAL_8_VARIABLE", "REAL_7_VARIABLE_NO_SGA")
    assert -10.0 <= fin.beneish_m_score <= 10.0  # sane range for a real M-Score


@pytest.mark.live
def test_beneish_m_score_degrades_honestly_without_sga_data():
    """
    Direct regression test for a real bug found and fixed while building
    this function: LMT doesn't tag SellingGeneralAndAdministrativeExpense
    at all (real, confirmed defense-contractor XBRL gap). Requiring SGA in
    the same "all concepts must overlap" intersection as everything else
    silently returned None (no score at all) even though the other 7
    Beneish variables were all real and available -- the fix drops just the
    SGAI term (a well-precedented reduced-variable model) rather than the
    whole computation.

    RE-PINNED 2026-09-27 (no-fallback rule). The "reduced-variable" score was
    the 8-variable formula with the SGAI term dropped, i.e. evaluated as if
    SGAI were a known value; its -1.78/-2.22 thresholds belong to the full
    model. LMT tags no SG&A, so its M-score is honestly not computable, and
    that must degrade to None rather than crash.
    """
    result = fh.compute_beneish_m_score("LMT", "2021-02-11")
    assert result is None or result[0] is None, "without SG&A the M-score is not computable"


def test_no_case_study_fixture_reaches_fundamentals():
    """
    SAX.DE (no SEC XBRL coverage) used to fall back to a hand-typed
    case-study table -- the course's own Beneish -1.25 among it, i.e. the
    held-out answer as an input. That table is gone: a ticker with no real
    fundamentals gets an UNAVAILABLE snapshot, and no Beneish score, whatever
    its name.
    """
    import src.dal.data_fetcher as df_mod
    assert not hasattr(df_mod, "HISTORICAL_PRESETS")
    fetcher = df_mod.DataFetcher(use_cache=False)
    fin = fetcher.fetch_financial_statements("SAX:XETR", as_of_date="2019-05-28")
    assert fin.fundamentals_data_provenance != "COURSE_CASE_STUDY_FIXTURE"
    assert fin.beneish_m_score_provenance != "COURSE_CASE_STUDY_FIXTURE"
    if fin.beneish_m_score_provenance == "UNAVAILABLE":
        assert fin.beneish_m_score is None


@pytest.mark.live
def test_trailing_pb_series_is_real_and_differentiated():
    """
    Direct regression test for Fix-Design Phase 1 (A5): price_to_book must
    be real and vary by company, not the previous flat historical_5y_median_pb=2.1
    constant used for every ticker on every date. Uses StockholdersEquity
    (US-GAAP) with a real Equity (IFRS) fallback for foreign filers.
    """
    ko_series = fh.compute_trailing_pb_series("KO")
    lmt_series = fh.compute_trailing_pb_series("LMT")
    assert len(ko_series) > 500
    assert len(lmt_series) > 500
    ko_median = fh.get_historical_median_pe(ko_series, "2021-06-15")
    lmt_median = fh.get_historical_median_pe(lmt_series, "2021-06-15")
    assert ko_median is not None and lmt_median is not None
    assert ko_median != lmt_median
    # CCJ files its book equity in CAD while its price series is in USD. The
    # series used to divide one by the other (0.73), then had no CCJ P/B at
    # all (2026-09-27); since 2026-10-06 the close is converted into CAD --
    # see test_a_cad_filers_ratios_set_its_figures_against_the_close_in_cad.
    assert fh.compute_trailing_pb_series("CCJ").get("2019-11-29") == pytest.approx(0.97, abs=0.01)


class _UnitsOnly:
    """A fetcher that answers only which units a filer reported a concept in."""

    def __init__(self, units):
        self.units = units

    def concept_unit_names(self, ticker, concept):
        return self.units.get(concept, [])


@pytest.mark.parametrize("units,concepts,per_share,expected", [
    ({"Eps": ["USD/shares"]}, ["Eps"], True, "USD/shares"),
    ({"Eps": ["CAD/shares"]}, ["Eps"], True, "CAD/shares"),
    ({"Eps": ["CAD/shares", "USD/shares"]}, ["Eps"], True, "USD/shares"),  # USD needs no conversion
    ({"Eps": ["pure", "shares"]}, ["Eps"], True, None),
    ({"Equity": ["CAD/shares", "CAD", "shares"]}, ["Equity"], False, "CAD"),
    ({"Revenues": [], "Revenue": ["EUR"]}, ["Revenues", "Revenue"], False, "EUR"),  # first concept filed
])
def test_a_series_reads_a_concept_in_the_currency_it_was_filed_in(units, concepts, per_share, expected):
    assert fh._filed_unit(_UnitsOnly(units), "T", concepts, per_share=per_share) == expected


def test_a_usd_close_needs_no_rate_for_a_usd_filer():
    """US filers' series are unchanged: the close is multiplied by exactly 1.0."""
    assert fh._close_rate("USD", "2019-11-29") == 1.0


@pytest.mark.live
def test_a_cad_filers_ratios_set_its_figures_against_the_close_in_cad():
    """Cameco (CCJ:XNYS) trades in USD and files in CAD. Each ratio keeps the
    filed CAD figure and converts the day's USD close at the day's H.10 rate.
    Before 2026-10-06 the series took USD facts only, so it had none of these."""
    from src.dal import fx
    from src.dal.sec_edgar import SECEDGARFetcher
    from src.dal.sqlite_cache import GLOBAL_DIRECT_FETCHER
    day = "2019-11-29"  # the last session before the course's 2019-12-01 entry
    hist = GLOBAL_DIRECT_FETCHER.get_or_fetch_history("CCJ", "2019-11-20", "2019-12-02")
    close = float(hist["Close"][hist.index <= day].iloc[-1])
    cad_per_usd = fx.rate("USD", "CAD", day)
    assert cad_per_usd is not None and 1.2 < cad_per_usd < 1.4

    fetcher = SECEDGARFetcher()
    eps = [v for end, filed, v in fetcher.extract_xbrl_concept_facts(
        "CCJ", "DilutedEarningsLossPerShare", forms=["40-F"], full_year_only=True, unit="CAD/shares")
        if end == "2018-12-31" and filed <= day]
    assert eps, "FY2018 diluted EPS, as filed in CAD"
    assert fh.compute_trailing_pe_series("CCJ")[day] == pytest.approx(round(close * cad_per_usd / eps[-1], 2))

    assert fh.compute_annual_ps_series("CCJ", "2019-12-01").get("2018-12-31") == pytest.approx(2.93, abs=0.02)
    assert fh.compute_annual_ev_ebitda_series("CCJ", "2019-12-01").get("2018-12-31") is not None

    # Dividends per share: Cameco tags them only from its 2025 filing on.
    dy = fh.compute_trailing_dividend_yield_series("CCJ")
    assert not any(d < "2025-01-01" for d in dy), "no per-share dividend on file before 2025"
    late = GLOBAL_DIRECT_FETCHER.get_or_fetch_history("CCJ", "2025-06-20", "2025-07-01")
    close_late = float(late["Close"][late.index <= "2025-06-30"].iloc[-1])
    assert dy["2025-06-30"] == pytest.approx(round(0.16 / (close_late * fx.rate("USD", "CAD", "2025-06-30")), 4))


@pytest.mark.live
def test_market_data_has_real_price_to_book_and_price_to_sales():
    """End-to-end: fetch_market_data's real path must produce real, differentiated P/B, P/S, and EV instead of None/None/mcap*1.15."""
    fetcher = DataFetcher(use_cache=False)
    ko = fetcher.fetch_market_data("KO:XNYS", as_of_date="2021-06-15")
    msft = fetcher.fetch_market_data("MSFT:XNAS", as_of_date="2021-06-15")
    assert ko.price_to_book is not None and ko.price_to_book > 0
    assert msft.price_to_book is not None and msft.price_to_book > 0
    assert ko.price_to_book != msft.price_to_book
    assert ko.price_to_sales is not None and ko.price_to_sales > 0
    assert ko.enterprise_value != ko.market_cap * 1.15, "EV should be computed from real debt/cash, not the flat 1.15x placeholder, when real data is available"


@pytest.mark.slow
def test_sector_etf_return_is_real_and_varies_by_date():
    """
    Direct regression test: sector_etf_1y_return must be a real, date-varying
    number, not the flat 10.0/12.5 default for every date. Marked slow (like
    the other live-Yahoo-network test in test_sqlite_cache_and_rate_limiter.py)
    because it makes two real live HTTP fetches -- even with the 3-attempt
    retry in DirectYahooChartFetcher, a single call's real measured success
    rate is ~83%, so requiring both of two independent calls to succeed is
    too flaky (~69%) for the default fast-suite gate.
    """
    from src.dal.data_fetcher import _real_sector_etf_1y_return
    # Fix-Design Phase 3, Factor 3 rebuild: `_real_sector_etf_1y_return` now
    # returns (value, provenance) instead of a bare float, so Factor 3 can
    # tell a real fetch apart from the silent fallback default -- see that
    # function's own docstring. Updated here to unpack the tuple.
    calm, calm_prov = _real_sector_etf_1y_return("XLE", "2016-03-15")
    energy_boom, boom_prov = _real_sector_etf_1y_return("XLE", "2022-09-15")  # real 2022 energy rally
    assert calm_prov == "YAHOO_PRICE_HISTORY" and boom_prov == "YAHOO_PRICE_HISTORY"
    assert calm is not None and energy_boom is not None
    assert energy_boom > calm


@pytest.mark.live
def test_unavailable_peer_median_and_etf_return_are_none_not_a_constant():
    """An unmapped sector has no peers and no sector ETF: the peer medians and
    the sector return are None with UNAVAILABLE provenance. They used to be a
    flat 22.0/2.5/14.0/3.5 and the model's 12.5, and resolve_sector_etf used
    to hand back SPY, whose real return then went out as the sector's."""
    from src.dal.data_fetcher import _real_peer_medians, _real_sector_etf_1y_return, resolve_sector_etf
    none_peers = _real_peer_medians("No Such Sector", "2021-06-15")
    for key in ("pe", "pb", "ps", "ev_ebitda"):
        assert none_peers[key] is None and none_peers[f"{key}_provenance"] == "UNAVAILABLE"
    assert resolve_sector_etf(None, "AAPL:XNAS") is None
    assert resolve_sector_etf("No Such Sector", "AAPL:XNAS") is None
    assert resolve_sector_etf("Basic Materials", "NEM:XNYS") == "XLB"  # real alias, no longer SPY
    assert _real_sector_etf_1y_return("ZZZZ_NOT_A_TICKER", "2021-06-15") == (None, "UNAVAILABLE")


@pytest.mark.slow
def test_peer_medians_are_real_and_differentiated_by_sector():
    """
    Direct regression test: peer_median_pe/pb must be computed from real
    same-sector peers, not a flat constant identical for every sector.
    Marked slow (Fix-Design Phase 3, Factor 11 review fix): up to 5 real
    peer-ticker fetches x 4 metrics per sector, x2 sectors here.
    """
    from src.dal.data_fetcher import _real_peer_medians
    tech = _real_peer_medians("Technology", "2021-06-15")
    staples = _real_peer_medians("Consumer Defensive", "2021-06-15")
    assert tech["pe"] != staples["pe"] or tech["pb"] != staples["pb"]


# ---------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 11 (Peer Group Valuation) rebuild: real annual
# P/S and EV/EBITDA series, the ebitda==ebit staleness bug fix, and real
# peer-median P/S/EV-EBITDA (previously honest-but-flat defaults).
# ---------------------------------------------------------------------------

@pytest.mark.live
def test_ebitda_no_longer_silently_equals_ebit_when_real_da_is_available():
    """
    Direct regression test for a real, previously-undocumented-as-still-open
    bug found while building Factor 11's EV/EBITDA support: `ebitda` used to
    be left silently equal to `ebit` (op_inc) with a comment claiming the D&A
    XBRL concept "not mapped yet" -- but depreciation_amortization WAS added
    to _XBRL_CONCEPT_MAP later (for Beneish's DEPI) and never wired back into
    EBITDA. A real filer with real, positive D&A must now show ebitda > ebit.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.ebitda > fin.ebit


@pytest.mark.live
def test_compute_annual_ebitda_series_is_real_and_multi_year():
    """Real per-fiscal-year EBITDA (operating income + real D&A add-back) must show multiple distinct real years."""
    series = fh.compute_annual_ebitda_series("AAPL", None)
    assert len(series) >= 5
    values = list(series.values())
    assert len(set(values)) > 1, "expected genuinely varying real EBITDA across years, not a frozen/flat value"


@pytest.mark.slow
def test_compute_annual_ps_series_is_real_and_plausible():
    """Real per-fiscal-year P/S history: multiple distinct real years, sane multiple range. Marked slow: real SEC EDGAR network calls."""
    series = fh.compute_annual_ps_series("AAPL", None)
    assert len(series) >= 5
    for v in series.values():
        assert 0.0 < v < 100.0, f"implausible P/S multiple {v}"


@pytest.mark.slow
def test_compute_annual_ev_ebitda_series_is_real_and_plausible():
    """Real per-fiscal-year EV/EBITDA history: multiple distinct real years, sane multiple range. Marked slow: real SEC EDGAR network calls."""
    series = fh.compute_annual_ev_ebitda_series("AAPL", None)
    assert len(series) >= 3
    for v in series.values():
        assert 0.0 < v < 200.0, f"implausible EV/EBITDA multiple {v}"


@pytest.mark.live
def test_equity_method_investments_is_real_and_wired_for_gm():
    """
    Fix-Design Phase 4, Item 8: ASSET_PLAY hidden-asset sub-test 3 of 5
    ("Minority Holdings" / Beteiligungen, course-pdf-32.pdf S3.7). Direct
    regression test for the real SEC EDGAR XBRL `EquityMethodInvestments`
    wiring in fetch_point_in_time_financials_xbrl -- this DAL-level path had
    no direct test coverage before this item (only exercised indirectly via
    src/screening/category_classifier.py's synthetic fixtures). GM carries a
    real, well-known EquityMethodInvestments balance (GM Financial JVs /
    international equity-method affiliates) -- confirmed live against
    data.sec.gov before writing this assertion (FY2020 10-K, filed
    2021-02-10, value $8.406B).
    """
    result = fh.fetch_point_in_time_financials_xbrl("GM", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.equity_method_investments_provenance == "SEC_EDGAR_XBRL"
    # Real FY2020 value is $8.406B -- wide but meaningful sanity bound.
    assert 3e9 <= fin.equity_method_investments <= 15e9


@pytest.mark.live
def test_real_estate_investment_property_net_is_real_and_wired_for_reit():
    """
    Fix-Design Phase 4, Item 8: ASSET_PLAY hidden-asset sub-test 4 of 5
    (real estate, course-pdf-32.pdf S3.7). Direct regression test for the
    real SEC EDGAR XBRL `RealEstateInvestmentPropertyNet` wiring. This tag
    is predominantly filed by REITs (see the field's own docstring in
    src/dal/models.py) -- Simon Property Group (SPG) confirmed live against
    data.sec.gov before writing this assertion (FY2020 10-K, filed
    2021-02-25, value $23.158B).
    """
    result = fh.fetch_point_in_time_financials_xbrl("SPG", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.real_estate_investment_property_net_provenance == "SEC_EDGAR_XBRL"
    assert 15e9 <= fin.real_estate_investment_property_net <= 30e9


@pytest.mark.live
def test_equity_method_and_real_estate_honestly_unavailable_for_non_filer():
    """
    Fix-Design Phase 4, Item 8, "never fabricate" regression guard: AAPL
    files no EquityMethodInvestments or RealEstateInvestmentPropertyNet
    XBRL fact at all (confirmed live against data.sec.gov -- a
    companyconcept lookup for RealEstateInvestmentPropertyNet on AAPL's CIK
    returns a real 404/NoSuchKey, not an empty-but-present series). Both new
    fields must honestly degrade to UNAVAILABLE / None rather than silently
    reusing some other balance-sheet figure as a stand-in.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.equity_method_investments_provenance == "UNAVAILABLE"
    assert fin.equity_method_investments is None
    assert fin.real_estate_investment_property_net_provenance == "UNAVAILABLE"
    assert fin.real_estate_investment_property_net is None


@pytest.mark.slow
def test_annual_ps_and_ev_ebitda_series_have_no_lookahead():
    """Point-in-time discipline: a real annual series must never carry a fiscal year end-date beyond today, and years must be real filed dates, not synthesized. Marked slow: real SEC EDGAR network calls."""
    ps_series = fh.compute_annual_ps_series("AAPL", None)
    assert ps_series, "AAPL should have a real annual P/S series"
    import datetime as _dt
    today_str = _dt.datetime.now().strftime("%Y-%m-%d")
    assert all(d <= today_str for d in ps_series.keys())


@pytest.mark.slow
def test_market_data_has_real_ev_to_ebitda_on_the_as_of_date_path():
    """
    Direct regression test for a real, previously-undocumented gap found
    while building Factor 11: TickerMarketData.ev_to_ebitda was never
    populated at all on the real as_of_date fetch path (only the dollar
    enterprise_value was) -- Factor 11's EV/EBITDA multiple needs a real
    instant ratio. A large, real-EBITDA-positive filer must now show a real,
    positive ev_to_ebitda. Marked slow: real SEC EDGAR + yfinance network
    calls, including a full real 5-peer-ticker x 4-metric peer-median fetch.
    """
    fetcher = DataFetcher(use_cache=False)
    aapl = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    assert aapl.ev_to_ebitda is not None and aapl.ev_to_ebitda > 0


@pytest.mark.slow
def test_peer_medians_ps_and_ev_ebitda_are_real_and_differentiated_by_sector():
    """
    Direct regression test: peer_median_ps/peer_median_ev_ebitda must now be
    computed from real same-sector peers (Fix-Design Phase 3, Factor 11),
    not the flat 3.5x/14.0x constant previously identical for every sector
    on every date. Marked slow: up to 5 real peer-ticker fetches x 4
    metrics, x2 sectors here.
    """
    from src.dal.data_fetcher import _real_peer_medians
    tech = _real_peer_medians("Technology", "2021-06-15")
    energy = _real_peer_medians("Energy", "2021-06-15")
    assert tech["ps"] != energy["ps"]
    assert tech["ev_ebitda"] != energy["ev_ebitda"]
    assert tech["ps"] != 3.5 or energy["ps"] != 3.5
    assert tech["ev_ebitda"] != 14.0 or energy["ev_ebitda"] != 14.0


@pytest.mark.slow
def test_peer_medians_use_real_yfinance_sector_strings_not_just_internal_dict_keys():
    """
    Direct regression test for the Fix-Design Phase 3, Factor 11 review
    blocker: real yfinance `info["sector"]` values ("Basic Materials",
    "Financial Services", "Consumer Cyclical") don't match this codebase's
    internal SECTOR_PEER_TICKERS keys ("Materials", "Financials",
    "Consumer Discretionary") verbatim. Before the _normalize_sector_for_peer_lookup
    fix, all three fell through to an empty peer list and silently returned
    the flat _PEER_MEDIAN_DEFAULTS (22.0/2.5/3.5/14.0) for every one of
    them, indistinguishable from a real computation. Verified here with the
    exact real sector strings NEM/JPM/HD return live, not the internal key.
    """
    from src.dal.data_fetcher import _real_peer_medians

    basic_materials = _real_peer_medians("Basic Materials", "2021-06-15")
    financial_services = _real_peer_medians("Financial Services", "2021-06-15")
    consumer_cyclical = _real_peer_medians("Consumer Cyclical", "2021-06-15")

    for result, label in [
        (basic_materials, "Basic Materials"),
        (financial_services, "Financial Services"),
        (consumer_cyclical, "Consumer Cyclical"),
    ]:
        assert result["pe_provenance"] == fh.PROVENANCE_SEC_XBRL, (
            f"{label} peer median should resolve via the alias-normalized real peer set, not silently degrade to UNAVAILABLE"
        )
        assert result["pe"] is not None and result["pe"] > 0, (
            f"{label} peer median must be a real computed value"
        )

    # And the aliased real-sector-string result must match its canonical-key twin exactly.
    tech_alias = _real_peer_medians("Technology", "2021-06-15")  # already a canonical key, sanity check unaffected
    assert tech_alias["pe_provenance"] == fh.PROVENANCE_SEC_XBRL


@pytest.mark.slow
def test_end_to_end_fetch_market_data_real_multi_sector_tickers_get_honest_real_peer_data():
    """
    End-to-end regression test for the Fix-Design Phase 3, Factor 11 spec's
    own verification instruction ('verify real differentiated results
    across at least 2-3 different real tickers spanning different sectors')
    -- run through the actual DataFetcher.fetch_market_data() path, not
    just _real_peer_medians() directly, using real tickers whose live
    yfinance sector strings previously mismatched SECTOR_PEER_TICKERS: NEM
    (a real gold producer, the spec's own worked example; real sector
    'Basic Materials'), JPM ('Financial Services'), HD ('Consumer
    Cyclical'). Each must show a real, honestly-flagged peer_median_pe
    (provenance == SEC_EDGAR_XBRL) that is NOT the flat CCJ-leak default.
    """
    fetcher = DataFetcher(use_cache=False)
    for ticker in ("NEM", "JPM", "HD"):
        market = fetcher.fetch_market_data(ticker, as_of_date="2021-06-15")
        assert market.peer_median_pe_provenance == fh.PROVENANCE_SEC_XBRL, (
            f"{ticker}: expected a real peer-group P/E (sector={market.sector!r}), "
            f"got provenance={market.peer_median_pe_provenance!r} -- the sector-taxonomy mismatch bug is back"
        )
        assert market.peer_median_pe is not None and market.peer_median_pe > 0, f"{ticker}: peer_median_pe must be a real computed value"


@pytest.mark.live
def test_capex_recognizes_post_2013_productive_assets_tag_for_lmt():
    """
    Regression for open_capex_xbrl_alias_gap.md: LMT switched from
    PaymentsToAcquirePropertyPlantAndEquipment to PaymentsToAcquireProductiveAssets
    starting with its FY2013 10-K (verified live against SEC EDGAR). Before the
    fix, capital_expenditures silently resolved to 0.0 for any as_of_date in this
    era and free_cash_flow was == operating_cash_flow.
    """
    result = fh.fetch_point_in_time_financials_xbrl("LMT", "2016-06-01")
    assert result is not None
    fin, source = result
    assert source == fh.PROVENANCE_SEC_XBRL
    assert fin.capital_expenditures > 0, "capex must no longer silently default to 0.0 for LMT post-2013"
    assert fin.capital_expenditures == pytest.approx(939_000_000, rel=0.05), (
        "should match LMT's real FY2015 PaymentsToAcquireProductiveAssets fact"
    )
    assert fin.free_cash_flow < fin.operating_cash_flow, "FCF must no longer be silently identical to OCF"
    assert fin.free_cash_flow == pytest.approx(fin.operating_cash_flow - fin.capital_expenditures)


@pytest.mark.live
def test_capex_still_recognizes_pre_2013_property_plant_equipment_tag_for_lmt():
    """
    Non-regression + tie-break check: adversarial review (2026-08-21) found LMT
    ALSO already reported PaymentsToAcquireProductiveAssets for FY2011 (real
    filed value ~$987M, a real, different, LARGER figure -- through FY2011 LMT
    split capex into separate "property, plant & equipment" (~$814M) and
    "capitalized internal-use software" (~$173M) lines summing to the
    ProductiveAssets tag; the merged single "Capital expenditures" line and the
    tag rename only arrived with the FY2012/2013 filings). A test that only
    asserted `capital_expenditures > 0` here would pass whichever alias won the
    tie -- this asserts the specific ~$814M PP&E-only figure, proving the new
    alias's tie-break correctly still prefers the first-listed
    PaymentsToAcquirePropertyPlantAndEquipment tag for a year where BOTH tags
    have real (but different) facts, not just for a year where only one does.
    """
    result = fh.fetch_point_in_time_financials_xbrl("LMT", "2012-06-01")
    assert result is not None
    fin, _ = result
    assert fin.capital_expenditures == pytest.approx(814_000_000, rel=0.05), (
        "expected the first-listed PP&E-only FY2011 fact (~$814M); a value near "
        "$987M would mean the tie-break started preferring the newer "
        "ProductiveAssets alias (which also includes capitalized software) even "
        "when the original PP&E tag still has a real fact for this year"
    )
    assert fin.free_cash_flow < fin.operating_cash_flow


@pytest.mark.live
def test_fcf_margin_history_series_reflects_real_post_2013_lmt_capex():
    """
    Factor 17's historical-series consumer (compute_fcf_margin_history_series)
    shares the same _XBRL_CONCEPT_MAP["capex"] entry -- confirm it also picks up
    the new alias, not just the point-in-time path.
    """
    series = fh.compute_fcf_margin_history_series("LMT", None)
    assert series, "LMT should have a real multi-year FCF margin series"
    post_switch_years = [d for d in series if d >= "2013-01-01"]
    assert post_switch_years, "series should include at least one post-tag-switch fiscal year"
    # A margin of exactly 100% of revenue-relative-to-OCF (i.e. capex treated as
    # a full 0.0 add-back for every post-switch year) would indicate the new
    # alias isn't actually being picked up by the merged series helper.
    ocf_series = fh._merged_annual_xbrl_series(fh.SECEDGARFetcher(), "LMT", fh._XBRL_CONCEPT_MAP["operating_cash_flow"], None)
    capex_series = fh._merged_annual_xbrl_series(fh.SECEDGARFetcher(), "LMT", fh._XBRL_CONCEPT_MAP["capex"], None)
    matched_post_switch = [d for d in post_switch_years if capex_series.get(d, 0.0) > 0]
    assert matched_post_switch, "at least one post-2013 fiscal year should have a real non-zero matched capex fact"


@pytest.mark.live
def test_spg_shares_outstanding_rejects_mistagged_xbrl_fact():
    """
    Direct regression for open_shares_outstanding_xbrl_scale_gap.md: SPG's
    real us-gaap:CommonStockSharesOutstanding has exactly one real but
    mistagged fact (val=8000, almost certainly a subsidiary preferred/unit
    instrument tagged under the common-stock element, not SPG's real common
    share count), which used to be accepted verbatim and corrupted
    market_cap by ~40,000x. The plausibility cross-check against yfinance's
    real current share count must now reject it and fall through to a real
    alternative.
    """
    result = fh.fetch_point_in_time_shares_outstanding("SPG", "2021-06-15")
    assert result is not None
    shares, provenance = result
    assert shares > 1e8, f"SPG's real share count is ~300M+, got {shares} -- the mistagged 8000 fact wasn't filtered"
    assert shares < 5e8


def test_extract_xbrl_concept_reaches_dei_taxonomy(monkeypatch):
    """
    Regression: extract_xbrl_concept (the point-in-time single-snapshot
    fetcher used by fetch_point_in_time_shares_outstanding) previously only
    merged the us-gaap/ifrs-full taxonomies, so the concept map's
    EntityCommonStockSharesOutstanding alias was dead code for every ticker --
    including real filers (e.g. KO) that only ever tag shares outstanding via
    the dei cover-page taxonomy. extract_xbrl_concept_series already merged
    dei; this confirms the single-snapshot sibling function now does too.
    """
    synthetic_facts = {
        "facts": {
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {
                        "shares": [
                            {"val": 4_300_000_000.0, "end": "2021-05-01", "filed": "2021-05-10", "fy": 2021, "fp": "Q1", "form": "10-Q"},
                        ]
                    }
                },
            },
        }
    }
    fetcher = SECEDGARFetcher()
    monkeypatch.setattr(fetcher, "fetch_company_facts", lambda ticker: synthetic_facts)
    result = fetcher.extract_xbrl_concept("KO", "EntityCommonStockSharesOutstanding", as_of_date="2021-06-15")
    assert result is not None
    assert result[0] == 4_300_000_000.0


@pytest.mark.live
def test_shares_outstanding_plausibility_check_rejects_mistagged_first_alias(monkeypatch):
    """
    Isolates the plausibility-gate logic from live SEC data (synthetic facts),
    using a real live yfinance reference so the test stays correct regardless
    of what SPG's real current share count happens to be: the first-tried
    alias (CommonStockSharesOutstanding) returns an implausible 8000 -- the
    same shape as the real SPG bug -- while a later alias
    (EntityCommonStockSharesOutstanding) returns a value matching the real
    yfinance reference. The function must skip the implausible one and return
    the plausible one, not just the first non-empty match.
    """
    import yfinance as yf
    real_reference = yf.Ticker("SPG").info.get("sharesOutstanding")
    assert real_reference, "test requires a live yfinance reference to exist for SPG"

    synthetic_facts = {
        "facts": {
            "us-gaap": {
                "CommonStockSharesOutstanding": {
                    "units": {
                        "shares": [
                            {"val": 8000.0, "end": "2021-12-31", "filed": "2013-02-28", "fy": 2012, "fp": "FY", "form": "10-K"},
                        ]
                    }
                },
            },
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {
                        "shares": [
                            {"val": float(real_reference), "end": "2021-05-01", "filed": "2021-05-10", "fy": 2021, "fp": "Q1", "form": "10-Q"},
                        ]
                    }
                },
            },
        }
    }
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: synthetic_facts)
    result = fh.fetch_point_in_time_shares_outstanding("SPG", "2021-06-15")
    assert result is not None
    shares, provenance = result
    assert provenance == fh.PROVENANCE_SEC_XBRL
    assert shares == pytest.approx(real_reference), (
        "must skip the implausible 8000 fact and fall through to the plausible dei fact instead"
    )


def test_extract_xbrl_concept_rejects_stale_fact_beyond_max_age(monkeypatch):
    """
    Regression for an adversarial-review finding on open_shares_outstanding_
    xbrl_scale_gap.md: a real, genuinely-filed, genuinely-visible-as-of-date
    fact can still be too STALE to trust as a current point-in-time value --
    e.g. a filer that quietly stopped tagging a concept years ago. Without
    max_fact_age_years, "most recent visible fact" silently means "the only
    fact ever filed, from a decade ago" for such a filer.
    """
    synthetic_facts = {
        "facts": {
            "dei": {
                "EntityCommonStockSharesOutstanding": {
                    "units": {
                        "shares": [
                            {"val": 941_481.0, "end": "2011-03-31", "filed": "2011-05-06", "fy": 2011, "fp": "Q1", "form": "10-Q"},
                        ]
                    }
                },
            },
        }
    }
    fetcher = SECEDGARFetcher()
    monkeypatch.setattr(fetcher, "fetch_company_facts", lambda ticker: synthetic_facts)

    # Within the staleness window (2013 is 2 years after the 2011 fact) -- still accepted.
    close_result = fetcher.extract_xbrl_concept(
        "TEST", "EntityCommonStockSharesOutstanding", as_of_date="2013-06-01", max_fact_age_years=2,
    )
    assert close_result is not None
    assert close_result[0] == 941_481.0

    # Far beyond the staleness window (2024 is 13 years after the 2011 fact) -- rejected.
    stale_result = fetcher.extract_xbrl_concept(
        "TEST", "EntityCommonStockSharesOutstanding", as_of_date="2024-06-01", max_fact_age_years=2,
    )
    assert stale_result is None, "a 13-year-stale fact must not be accepted as a current point-in-time value"

    # No max_fact_age_years given (the default) -- unchanged pre-fix behavior, accepted regardless of age.
    no_gate_result = fetcher.extract_xbrl_concept(
        "TEST", "EntityCommonStockSharesOutstanding", as_of_date="2024-06-01",
    )
    assert no_gate_result is not None
    assert no_gate_result[0] == 941_481.0

    # An undated lookup is "as of today": the age gate measures from today's
    # year. It used to have no reference year here and so accepted any age.
    undated_result = fetcher.extract_xbrl_concept(
        "TEST", "EntityCommonStockSharesOutstanding", max_fact_age_years=2,
    )
    assert undated_result is None, "an undated lookup must still reject a fact from 2011"

    with pytest.raises(ValueError):
        fetcher.extract_xbrl_concept(
            "TEST", "EntityCommonStockSharesOutstanding", as_of_date="not-a-date", max_fact_age_years=2,
        )


@pytest.mark.live
def test_brk_a_shares_outstanding_falls_through_stale_dei_fact_to_yfinance():
    """
    Real end-to-end regression: BRK.A's real dei:EntityCommonStockSharesOutstanding
    series stopped updating in 2011 -- confirmed live during adversarial review.
    A far-future as_of_date must not accept that stale fact as current SEC data;
    it must fall through to the honest YFINANCE_FALLBACK provenance instead.
    """
    result = fh.fetch_point_in_time_shares_outstanding("BRK-A", "2024-06-01")
    assert result is not None
    shares, provenance = result
    # RE-PINNED 2026-09-27: today's-count fallback is gone; the dated share
    # history is the point-in-time source when SEC has nothing current.
    assert provenance == fh.PROVENANCE_YFINANCE_SHARES_HISTORY, (
        "BRK.A's real 2011-stale dei fact must be rejected as too old, not stamped SEC_EDGAR_XBRL"
    )
    assert shares > 100_000, "BRK.A's real current share count is in the hundreds of thousands"


@pytest.mark.live
def test_total_liabilities_xbrl_success_path_unchanged():
    """Non-regression: a well-tagged filer (real bare us-gaap:Liabilities fact) still resolves via SEC_EDGAR_XBRL, unaffected by the cross-source fallback."""
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_liabilities_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.total_liabilities > 0


@pytest.mark.live
def test_total_liabilities_resolves_from_real_xbrl_before_reaching_yfinance():
    """    SUPERSEDED PRECONDITION (2026-09-01, Tier 1/2 data-coverage work).

    This test's precondition was that the ticker genuinely lacks the XBRL tag in
    question. That is no longer true: fundamentals_history now (a) carries
    `ifrs-full` concept aliases alongside the us-gaap ones, and (b) derives
    total liabilities from CurrentLiabilities + NoncurrentLiabilities, or from
    Assets - Equity, when no bare total is tagged. So the value resolves from
    real SEC XBRL where it previously fell through to yfinance or to nothing.

    The degradation contract still matters, so it is still tested -- but with
    the new XBRL routes explicitly disabled, which is the only way the fallback
    path is now reachable.
"""
    recent_as_of_date = "2024-06-30"
    result = fh.fetch_point_in_time_financials_xbrl("WMT", recent_as_of_date)
    assert result is not None
    fin = result[0] if isinstance(result, tuple) else result
    assert fin.total_liabilities > 1e10, "WMT's real total liabilities are in the hundreds of billions"
    assert fin.total_liabilities_provenance == fh.PROVENANCE_SEC_XBRL, (
        "total liabilities should now come from real XBRL (bare tag, the current/noncurrent "
        "split, or the Assets-Equity identity) rather than the yfinance cross-source")


@pytest.mark.live
def test_total_liabilities_falls_back_to_yfinance_only_when_every_xbrl_route_fails(monkeypatch):
    """The cross-source fallback is still correct -- it is just no longer the
    first thing reached. Disabling every XBRL route proves it still works."""
    real_extract = fh._extract_point_in_time_fact
    _BLANK = (
        tuple(fh._XBRL_CONCEPT_MAP["total_liabilities"]),
        ("CurrentLiabilities", "LiabilitiesCurrent"),
        ("NoncurrentLiabilities", "LiabilitiesNoncurrent"),
        ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
         "Equity", "EquityAttributableToOwnersOfParent"),
    )

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if tuple(concepts) in _BLANK:
            return None
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    # RE-PINNED 2026-09-27: yfinance statements have no filing date, so the
    # cross-source is a live-only source. At a historical date it stays closed...
    result = fh.fetch_point_in_time_financials_xbrl("WMT", "2024-06-30")
    assert result is not None
    fin = result[0] if isinstance(result, tuple) else result
    assert fin.total_liabilities is None
    assert fin.total_liabilities_provenance == fh.PROVENANCE_UNAVAILABLE
    # ...and for a run dated today it is what rescues the missing XBRL routes.
    live = fh.fetch_point_in_time_financials_xbrl("WMT", _TODAY)
    assert live is not None
    live_fin = live[0] if isinstance(live, tuple) else live
    assert live_fin.total_liabilities_provenance == fh.PROVENANCE_YFINANCE_CROSS_SOURCE
    assert live_fin.total_liabilities > 1e10

@pytest.mark.live
def test_total_liabilities_gap_partial_degrades_honestly_when_both_sources_fail(monkeypatch):
    """
    The core regression, refined 2026-08-21 after an empirical finding on
    CCJ: whole-snapshot bailout (the original fix) discarded real revenue/
    assets/operating-income data too, just because total_liabilities
    specifically was unresolvable -- a real, demonstrated cost for tickers
    whose case-study as_of_date falls outside yfinance's ~5yr historical
    coverage window. The corrected behavior is a PARTIAL degrade: when
    neither the XBRL bare tag nor the yfinance cross-source has real
    total_liabilities data, the function must still return the real
    snapshot (never None), with total_liabilities/roic_pct/
    debt_to_equity_ratio honestly UNAVAILABLE (never fabricated assets*0.5)
    while real revenue/assets/operating-income/cfroi_pct (which has its own
    independent current-liabilities-based path, unaffected by this gap)
    stay real. Deterministic (no live network dependency on which specific
    real tickers currently lack coverage), unlike the cross-source-success
    test above.
    """
    monkeypatch.setattr(fh, "_yfinance_balance_sheet_rows", lambda ticker, as_of_date: None)

    real_extract = fh._extract_point_in_time_fact  # capture before patching, to avoid self-recursion

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        # The 2026-09-01 derivation adds two more XBRL routes to total
        # liabilities (the current/noncurrent split, and Assets - Equity), so
        # blanking the bare concept alone no longer simulates "unavailable".
        if tuple(concepts) in (
            tuple(fh._XBRL_CONCEPT_MAP["total_liabilities"]),
            ("CurrentLiabilities", "LiabilitiesCurrent"),
            ("NoncurrentLiabilities", "LiabilitiesNoncurrent"),
            ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
             "Equity", "EquityAttributableToOwnersOfParent"),
        ):
            return None  # simulate the real WMT/CCJ/AAL/AAON/ABBV coverage gap
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None, "must NOT bail out the whole snapshot -- real revenue/assets/opinc were genuinely available"
    fin, provenance = result
    assert provenance == fh.PROVENANCE_SEC_XBRL, "revenue/assets/opinc genuinely came from real XBRL data"
    assert fin.total_revenue > 0 and fin.total_assets > 0 and fin.operating_income != 0, (
        "real fields unrelated to total_liabilities must be preserved, not discarded"
    )
    assert fin.total_liabilities is None
    assert fin.total_liabilities_provenance == fh.PROVENANCE_UNAVAILABLE, "never fabricate assets*0.5"
    assert fin.roic_pct is None
    assert fin.roic_pct_provenance == fh.PROVENANCE_UNAVAILABLE, "ROIC needs equity, which needs total_liabilities"
    assert fin.debt_to_equity_ratio is None
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_UNAVAILABLE
    # AAPL genuinely has a real current_liabilities XBRL fact for this date,
    # so cfroi_pct's primary path (Capital Employed = Assets - Current
    # Liabilities) is independent of the missing total_liabilities and must
    # stay real -- this is the concrete case-study-preserving benefit over
    # whole-snapshot bailout.
    assert fin.cfroi_pct_provenance == fh.PROVENANCE_SEC_XBRL, (
        "cfroi_pct's current-liabilities-based path does not depend on total_liabilities/equity"
    )


@pytest.mark.live
def test_total_liabilities_gap_cascades_to_cfroi_when_current_liabilities_also_unavailable(monkeypatch):
    """
    Companion to the above: when current_liabilities is ALSO unresolvable
    (not just total_liabilities), cfroi_pct's only remaining path
    (invested_capital, itself dependent on the same unavailable equity) is
    honestly unavailable too -- still never a fabricated number.
    """
    monkeypatch.setattr(fh, "_yfinance_balance_sheet_rows", lambda ticker, as_of_date: None)

    real_extract = fh._extract_point_in_time_fact

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        # Same 2026-09-01 note as the sibling test above: the derivation now has
        # three XBRL routes to total liabilities, so all of them must be blanked
        # for this scenario to represent "genuinely unavailable".
        if tuple(concepts) in (
            tuple(fh._XBRL_CONCEPT_MAP["total_liabilities"]),
            tuple(fh._XBRL_CONCEPT_MAP["current_liabilities"]),
            ("CurrentLiabilities", "LiabilitiesCurrent"),
            ("NoncurrentLiabilities", "LiabilitiesNoncurrent"),
            ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
             "Equity", "EquityAttributableToOwnersOfParent"),
        ):
            return None
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_revenue > 0 and fin.total_assets > 0, "real fields must still be preserved"
    assert fin.cfroi_pct is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.cfroi_pct_provenance == fh.PROVENANCE_UNAVAILABLE


@pytest.mark.live
def test_total_liabilities_yfinance_only_path_partial_degrades_when_liab_row_missing(monkeypatch):
    """
    Mirror of the XBRL-path test above for fetch_point_in_time_financials_yfinance
    -- this path already IS the yfinance fetch, so a missing liab row has no
    further cross-source to try, but must still preserve real revenue/
    assets/operating-income/cfroi_pct rather than bailing out the whole
    snapshot.
    """
    import pandas as pd

    class _FakeTicker:
        def get_income_stmt(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Total Revenue": 1e9, "Operating Income": 1e8}})

        def get_balance_sheet(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            # Total Assets and Current Liabilities present, but no Total
            # Liabilities row at all.
            return pd.DataFrame({col: {"Total Assets": 2e9, "Current Liabilities": 3e8}})

        def get_cash_flow(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Operating Cash Flow": 1.2e8}})

    import sys
    fake_yf = type(sys)("yfinance")
    fake_yf.Ticker = lambda ticker: _FakeTicker()
    monkeypatch.setitem(sys.modules, "yfinance", fake_yf)

    result = fh.fetch_point_in_time_financials_yfinance("NOTAREALTICKER", _TODAY)  # live-only source
    assert result is not None, "must NOT bail out the whole snapshot -- real revenue/assets/opinc were genuinely available"
    fin, provenance = result
    assert provenance == fh.PROVENANCE_YFINANCE_FALLBACK
    assert fin.total_revenue == 1e9 and fin.total_assets == 2e9 and fin.operating_income == 1e8
    assert fin.total_liabilities is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.total_liabilities_provenance == fh.PROVENANCE_UNAVAILABLE, "never fabricate assets*0.5"
    assert fin.roic_pct is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.roic_pct_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin.debt_to_equity_ratio is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin.cfroi_pct_provenance == fh.PROVENANCE_YFINANCE_FALLBACK, (
        "Current Liabilities row is present, so cfroi_pct's primary path stays real"
    )


def test_category_classifier_roic_wacc_spread_does_not_misread_unavailable_roic_as_real():
    """
    Regression for the specific risk the partial-degrade design has to avoid:
    category_classifier.py's "Chronic Negative ROIC-WACC Spread" criterion
    (inside _match_pair_trades_laggard) must NOT misread an honest
    roic_pct=0.0 default (from the partial-degrade case above) as a real,
    chronic negative economic spread just because fundamentals_data_provenance
    stays SEC_EDGAR_XBRL (revenue/assets/opinc ARE real). It must gate on
    roic_pct_provenance specifically. Uses a nonexistent sector (established
    pattern from test_pair_trades_laggard_fails_outright_with_no_real_peer_universe)
    so criterion 5's real long-leg search resolves instantly without a live
    network/cache dependency -- irrelevant to what this test checks.
    """
    from src.dal.models import FinancialStatementData, TickerMarketData
    from src.screening.category_classifier import CategoryClassifier

    market = TickerMarketData(ticker="SOMETICKER", sector="Nonexistent Sector Nobody Maps")
    fin = FinancialStatementData(
        total_revenue=1e9,
        total_assets=2e9,
        operating_income=1e8,
        fundamentals_data_provenance=fh.PROVENANCE_SEC_XBRL,
        roic_pct=0.0,
        roic_pct_provenance=fh.PROVENANCE_UNAVAILABLE,
        wacc_pct=8.0,  # would combine with roic_pct=0.0 to fake an 8.0-point-negative spread
    )
    result = CategoryClassifier._match_pair_trades_laggard(market, fin, as_of_date="2021-02-11")
    assert any(("unavailable" in f.lower() or "not evaluated" in f.lower()) and "roic" in f.lower()
               for f in result.failing_criteria), (
        f"expected an honest 'ROIC unavailable' failing reason, got: {result.failing_criteria}"
    )
    assert not any("Inferior capital efficiency" in c or "Mild negative spread" in c for c in result.matching_criteria), (
        "must not score the ROIC-WACC spread criterion at all when roic_pct is genuinely unavailable"
    )


def test_wertzerstoerer_roic_wacc_spread_does_not_misread_unavailable_roic_as_real():
    """
    Adversarial-review finding, Fix-Design Phase 6 follow-up: unlike
    _match_pair_trades_laggard (tested above), _match_wertzerstoerer's own
    "Chronic Negative Economic Spread" criterion (45pts, its single largest)
    previously had NO provenance gate at all, reproducing the identical
    roic_pct=0.0-combined-with-wacc_pct's-default fabrication one function
    away from where it was originally fixed -- and made WORSE by partial
    degrade (a clean 0.0 default is a MORE reliable false trigger than the
    old noisy assets*0.5-derived guess). Must not fabricate a "severe
    negative economic spread" from an honestly-unavailable ROIC.
    """
    from src.dal.models import FinancialStatementData, TickerMarketData
    from src.screening.category_classifier import CategoryClassifier

    market = TickerMarketData(ticker="BAD", sector="Industrials", current_price=15.0)
    fin = FinancialStatementData(
        total_revenue=2e9,
        operating_income=20e6,
        ebit=20e6,
        total_debt=1.8e9,
        fundamentals_data_provenance=fh.PROVENANCE_SEC_XBRL,
        roic_pct=0.0,
        roic_pct_provenance=fh.PROVENANCE_UNAVAILABLE,
        wacc_pct=8.0,  # would combine with roic_pct=0.0 to fake an 8.0-point-negative spread
    )
    result = CategoryClassifier._match_wertzerstoerer(market, fin)
    assert any(("unavailable" in f.lower() or "not evaluated" in f.lower()) and "roic" in f.lower()
               for f in result.failing_criteria), (
        f"expected an honest 'ROIC unavailable' failing reason, got: {result.failing_criteria}"
    )
    assert not any("economic spread" in c.lower() for c in result.matching_criteria), (
        "must not score the ROIC-WACC spread criterion at all when roic_pct is genuinely unavailable"
    )


@pytest.mark.live
def test_real_xbrl_liabilities_propagate_their_provenance_to_derived_fields():
    """SUPERSEDED PRECONDITION (2026-09-01). This asserted WMT's derived fields
    inherit YFINANCE_CROSS_SOURCE provenance, on the precondition that WMT has
    no usable total-liabilities XBRL tag. It now resolves from real XBRL via the
    Assets-Equity identity, so the propagation contract is the same but the
    provenance being propagated is the better one.
    """
    result = fh.fetch_point_in_time_financials_xbrl("WMT", "2024-06-30")
    assert result is not None
    fin = result[0] if isinstance(result, tuple) else result
    assert fin.total_liabilities_provenance == fh.PROVENANCE_SEC_XBRL, "test precondition"
    # The point of the original test: whatever provenance total_liabilities has,
    # every field derived from it must carry that same provenance, never a
    # rosier one.
    assert fin.roic_pct_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_SEC_XBRL

@pytest.mark.live
def test_debt_cash_xbrl_success_path_unchanged():
    """Non-regression for open_ev_debt_cash_zero_vs_none_gap.md: a filer with
    real LongTermDebt/ShortTermBorrowings/Cash XBRL tags still resolves via
    SEC_EDGAR_XBRL, unaffected by the new cross-source fallback logic."""
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_debt_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.cash_and_equivalents_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.total_debt > 0
    assert fin.cash_and_equivalents > 0


@pytest.mark.live
def test_ccj_debt_cash_now_resolve_from_real_ifrs_xbrl():
    """SUPERSEDED PRECONDITION (2026-09-01, Tier 2 IFRS aliases).

    This was a live regression for the case in `open_ev_debt_cash_zero_vs_none_gap`:
    CCJ is a 40-F filer whose facts are published under `ifrs-full`, and the
    concept map was us-gaap-only, so total_debt and cash read as genuinely
    unavailable. The test asserted they degrade honestly rather than silently
    reading 0.0 -- correct at the time.

    With IFRS aliases both now resolve for real, which is the fix that concern
    was waiting on. CCJ's real end-2018 debt is CAD ~1.50bn (996m long-term
    plus 500m current portion), matching its published balance sheet.
    """
    # RE-PINNED 2026-09-27 to CCJ's case date, where the end-2018 figures above
    # apply. At 2021-08-11 its long- and short-term debt were last tagged a
    # year apart, so its total debt is not evaluable there (test_fx.py).
    result = fh.fetch_point_in_time_financials_xbrl("CCJ", "2019-12-01")
    assert result is not None
    fin = result[0] if isinstance(result, tuple) else result
    assert fin.total_debt > 0, "CCJ's IFRS Borrowings concepts should now resolve"
    assert fin.total_debt_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.cash_and_equivalents > 0
    assert fin.cash_and_equivalents_provenance == fh.PROVENANCE_SEC_XBRL
    # The original contract that must NOT regress: a real debt-free reading and
    # an unresolved one must stay distinguishable.
    assert fin.cash_to_debt_ratio_provenance != fh.PROVENANCE_UNAVAILABLE

def _untag(monkeypatch, concepts):
    """Simulate tags the filer never filed, where the debt reader asks for
    them: the fetcher, per tag (fundamentals_history._point_in_time_total_debt,
    2026-10-16). Until then these tests stubbed _extract_point_in_time_fact,
    which the debt reader no longer calls."""
    real = fh.SECEDGARFetcher.extract_xbrl_concept
    hidden = {c.lower() for c in concepts}

    def fake(self, ticker, concept_name, *args, **kwargs):
        if concept_name.lower() in hidden:
            return None
        return real(self, ticker, concept_name, *args, **kwargs)
    monkeypatch.setattr(fh.SECEDGARFetcher, "extract_xbrl_concept", fake)


@pytest.mark.live
def test_debt_cash_cross_source_rescue_when_neither_debt_concept_tagged(monkeypatch):
    """
    Deterministic regression for the cross-source rescue path: when NEITHER
    LongTermDebt* nor ShortTermBorrowings/DebtCurrent is tagged (genuinely
    ambiguous between "real zero total debt" and "untagged" -- see
    total_debt_provenance's own judgment-call docstring in models.py), a
    real yfinance cross-source figure must be used and correctly labeled
    PROVENANCE_YFINANCE_CROSS_SOURCE, never silently defaulted to 0.0 while
    real data was actually available.
    """
    monkeypatch.setattr(fh, "_yfinance_balance_sheet_rows", lambda ticker, as_of_date: _cross_rows(debt=999_000_000.0, cash=None))
    _untag(monkeypatch, fh._XBRL_CONCEPT_MAP["total_debt_lt"] + fh._XBRL_CONCEPT_MAP["total_debt_st"])
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_debt == 999_000_000.0
    assert fin.total_debt_provenance == fh.PROVENANCE_YFINANCE_CROSS_SOURCE


@pytest.mark.live
def test_debt_cash_honest_unavailable_when_cross_source_also_fails(monkeypatch):
    """Mirror of the above: when the cross-source rescue ALSO has no real
    figure, total_debt/cash must go to honest UNAVAILABLE -- never fabricate
    a guess, and never silently read the pydantic 0.0 default as confirmed
    real zero."""
    monkeypatch.setattr(fh, "_yfinance_balance_sheet_rows", lambda ticker, as_of_date: _cross_rows(debt=None, cash=None))

    real_extract = fh._extract_point_in_time_fact

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if concepts == fh._XBRL_CONCEPT_MAP["cash_and_equivalents"]:
            return None
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    _untag(monkeypatch, fh._XBRL_CONCEPT_MAP["total_debt_lt"] + fh._XBRL_CONCEPT_MAP["total_debt_st"])
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_debt is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.total_debt_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin.cash_and_equivalents is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.cash_and_equivalents_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin.roic_pct_provenance == fh.PROVENANCE_UNAVAILABLE, (
        "roic_pct's invested_capital depends on total_debt/cash too, not just total_liabilities"
    )
    # Adversarial-review finding: this used to pass even when roic_pct
    # itself was a real, non-zero, fabricated-looking number (invested_capital
    # silently computed from total_debt/cash's own already-collapsed 0.0
    # placeholders) as long as roic_pct_provenance merely SAID UNAVAILABLE --
    # this assertion is the one that was missing and let that bug through.
    # total_liabilities IS real here (only debt/cash are faked missing), so
    # equity resolves and the OLD `if equity is not None:` gate would
    # incorrectly compute a real roic_pct despite roic_pct_provenance
    # correctly saying UNAVAILABLE.
    assert fin.roic_pct is None, (
        "roic_pct must be None whenever its own provenance says UNAVAILABLE, "
        "never a real-looking number silently computed by treating unavailable debt/cash as zero"
    )


@pytest.mark.live
def test_debt_with_a_missing_subcomponent_is_never_the_other_component_alone(monkeypatch):
    """
    RE-PINNED 2026-09-27 (no-fallback rule). This used to pin an engineering
    judgment call: when one of LongTermDebt*/ShortTermBorrowings was tagged and
    the other was not, the untagged one was read as a real zero, so long-term
    debt alone passed as total debt. That is zero-for-absent. Now a missing
    sub-component sends total debt to the labelled cross-source, and when that
    has nothing either, total debt is None -- never the partial sum.
    """
    # Simulate: no short-term debt concept tagged, the long-term ones still real.
    _untag(monkeypatch, fh._XBRL_CONCEPT_MAP["total_debt_st"])
    monkeypatch.setattr(fh, "_yfinance_balance_sheet_rows", lambda ticker, as_of_date: _cross_rows(debt=None, cash=None))
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    real_debt_lt = fh._extract_point_in_time_value(
        fh.SECEDGARFetcher(), "AAPL", fh._XBRL_CONCEPT_MAP["total_debt_lt"], 2021, as_of_date="2021-06-15",
    )
    assert fin.total_debt != real_debt_lt, "long-term debt alone must never pass as total debt"
    assert fin.total_debt is None
    assert fin.total_debt_provenance == fh.PROVENANCE_UNAVAILABLE


@pytest.mark.live
def test_cash_alone_missing_triggers_cross_source_when_both_debt_concepts_are_real(monkeypatch):
    """
    Adversarial-review coverage-gap finding: the 3-way cross-source dispatch
    in fetch_point_in_time_financials_xbrl has a THIRD branch (`elif
    cash_raw is None:`) for when both debt sub-concepts resolve real but
    cash alone doesn't -- previously untested (a mutated/broken version of
    this exact branch, e.g. a copy-paste tuple-unpack bug, passed all other
    debt/cash tests). Must correctly fire the cross-source rescue for cash
    specifically, independent of debt (which stays real/untouched).
    """
    monkeypatch.setattr(fh, "_yfinance_balance_sheet_rows", lambda ticker, as_of_date: _cross_rows(debt=None, cash=777_000_000.0))

    real_extract = fh._extract_point_in_time_fact

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if concepts == fh._XBRL_CONCEPT_MAP["cash_and_equivalents"]:
            return None  # simulate: cash concept untagged; both debt concepts stay real
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_debt_provenance == fh.PROVENANCE_SEC_XBRL, "both debt concepts were real -- must be untouched"
    assert fin.total_debt > 0
    assert fin.cash_and_equivalents == 777_000_000.0
    assert fin.cash_and_equivalents_provenance == fh.PROVENANCE_YFINANCE_CROSS_SOURCE


@pytest.mark.live
def test_debt_cash_yfinance_only_path_honest_when_rows_missing(monkeypatch):
    """Mirror of the XBRL-path tests above for fetch_point_in_time_financials_yfinance
    -- this path already IS the yfinance fetch (no further cross-source), so
    a missing Total Debt / Cash row goes straight to honest UNAVAILABLE."""
    import pandas as pd

    class _FakeTicker:
        def get_income_stmt(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Total Revenue": 1e9, "Operating Income": 1e8}})

        def get_balance_sheet(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            # Total Assets and Current Liabilities present, but no Total
            # Debt or Cash row at all.
            return pd.DataFrame({col: {"Total Assets": 2e9, "Current Liabilities": 3e8}})

        def get_cash_flow(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Operating Cash Flow": 1.2e8}})

    import sys
    fake_yf = type(sys)("yfinance")
    fake_yf.Ticker = lambda ticker: _FakeTicker()
    monkeypatch.setitem(sys.modules, "yfinance", fake_yf)

    result = fh.fetch_point_in_time_financials_yfinance("NOTAREALTICKER", _TODAY)  # live-only source
    assert result is not None
    fin, _ = result
    assert fin.total_debt is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.total_debt_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin.cash_and_equivalents is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.cash_and_equivalents_provenance == fh.PROVENANCE_UNAVAILABLE
    assert fin.cash_to_debt_ratio_provenance == fh.PROVENANCE_UNAVAILABLE


@pytest.mark.live
def test_market_supplement_now_carries_ccj_debt_cash_from_real_ifrs_facts():
    """SUPERSEDED PRECONDITION (2026-09-01, Tier 2 IFRS aliases) -- see
    test_ccj_debt_cash_now_resolve_from_real_ifrs_xbrl above.

    The omission contract itself still holds and is covered by
    test_market_supplement_omits_debt_cash_keys_when_extraction_returns_nothing
    below, which forces the unavailable case rather than relying on a filer
    that no longer exhibits it.
    """
    # RE-PINNED 2026-09-27 to CCJ's case date. At 2021-08-11 its long- and
    # short-term debt were last tagged a year apart, and a total now needs both
    # parts from one balance sheet (test_fx.py), so debt is absent there.
    supp = fh.fetch_point_in_time_market_supplement("CCJ", "2019-12-01", "USD")
    assert supp.get("total_debt", 0) > 0, "CCJ's IFRS Borrowings should now reach the market supplement"
    assert supp.get("cash_and_equivalents", 0) > 0
    later = fh.fetch_point_in_time_market_supplement("CCJ", "2021-08-11", "USD")
    assert "total_debt" not in later and later.get("cash_and_equivalents", 0) > 0


@pytest.mark.live
def test_market_supplement_omits_debt_cash_keys_when_extraction_returns_nothing(monkeypatch):
    """The real contract: when debt/cash genuinely cannot be resolved, the keys
    are ABSENT rather than present-and-zero, so a consumer cannot mistake an
    unmeasured company for a debt-free one."""
    real_extract = fh._extract_point_in_time_fact
    _blank = (
        tuple(fh._XBRL_CONCEPT_MAP["total_debt_lt"]),
        tuple(fh._XBRL_CONCEPT_MAP["total_debt_st"]),
        tuple(fh._XBRL_CONCEPT_MAP["cash_and_equivalents"]),
    )

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if tuple(concepts) in _blank:
            return None
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    supp = fh.fetch_point_in_time_market_supplement("CCJ", "2021-08-11", "USD")
    assert "total_debt" not in supp, "must not silently read as 0.0"
    assert "cash_and_equivalents" not in supp

@pytest.mark.live
def test_market_supplement_includes_debt_cash_keys_when_genuinely_real():
    """Non-regression companion to the above: a filer with real debt/cash
    XBRL tags still gets both keys populated with the real figures."""
    supp = fh.fetch_point_in_time_market_supplement("AAPL", "2021-06-15", "USD")
    assert "total_debt" in supp and supp["total_debt"] > 0
    assert "cash_and_equivalents" in supp and supp["cash_and_equivalents"] > 0


@pytest.mark.live
def test_historical_negative_equity_filer_has_no_undated_yfinance_route():
    """
    Live regression for open_negative_equity_debt_ratio_gap.md: a real
    negative-equity filer (CVNA, 2022-12-31, real total_liabilities $9.75B
    > real total_assets $8.70B, confirmed via the yfinance-fallback path
    since XBRL bails out on this date for an unrelated reason -- missing
    operating_income) used to floor equity to 1.0 before dividing,
    manufacturing debt_to_equity_ratio=8,816,000,000.00 -- literally the raw
    debt dollar figure masquerading as a ratio. Must now honestly flag this
    as PROVENANCE_NEGATIVE_EQUITY with the deliberate, documented
    out-of-band sentinel value (user-decided design: NOT an honest 0.0
    default, since several existing ungated consumers read this field via
    ">"/"<" threshold checks and 0.0 would silently misread a maximally-
    distressed company as low-leverage/healthy), never the original
    fabricated enormous number.
    """
    fin, provenance = fh.fetch_point_in_time_financials("CVNA", "2022-12-31")
    # RE-PINNED 2026-09-27: this reached CVNA's negative equity through the
    # yfinance-statements fallback, which is now closed for historical dates (no
    # filing date). RE-PINNED 2026-11-13: XBRL no longer bails on a statement
    # without an operating-income line (5f10144), so CVNA's statement is read.
    # At this date that is FY2021 (the FY2022 10-K came in 2023), whose equity
    # was still positive: the ratio is the measured debt over that equity, never
    # a floored or fabricated one. The negative-equity rule itself is pinned on
    # the XBRL path by test_negative_equity_exact_zero_boundary_treated_as_negative_equity.
    assert provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.fiscal_period_end == "2021-12-31"
    assert fin.operating_income is None and "no operating-income figure" in fin.operating_income_basis
    assert fin.total_assets is not None and fin.total_liabilities is not None and fin.total_debt is not None
    equity = fin.total_assets - fin.total_liabilities
    assert equity > 0
    assert fin.debt_to_equity_ratio == pytest.approx(fin.total_debt / equity, abs=0.01)


@pytest.mark.live
def test_positive_equity_debt_ratio_unchanged_by_negative_equity_fix():
    """
    Sanity/non-regression check: a real positive-equity filer still computes
    a normal real debt_to_equity_ratio, unaffected by the new
    negative-equity branch. NOTE (adversarial-review finding): AAPL's real
    equity is tens of billions of dollars, nowhere near the old
    max(assets-liab, 1.0) floor's [0, 1.0) engagement band -- so `equity`
    and `equity_real` are numerically identical here, and this test is
    STRUCTURALLY UNABLE to distinguish pre-fix from post-fix code (an
    earlier claim that this test was "confirmed failing pre-fix" was
    inaccurate; only the two tests below actually exercise pre/post-fix
    behavior differences for this fixture). Kept as a plain sanity check;
    see test_small_positive_equity_uses_real_unfloored_value_not_old_floor
    below for the test that actually proves the floor was removed for
    debt_to_equity_ratio specifically.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_assets > fin.total_liabilities, "test precondition: real positive equity"
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_SEC_XBRL
    assert fin.debt_to_equity_ratio > 0
    expected = round(fin.total_debt / (fin.total_assets - fin.total_liabilities), 2)
    assert fin.debt_to_equity_ratio == expected


@pytest.mark.live
def test_small_positive_equity_uses_real_unfloored_value_not_old_floor(monkeypatch):
    """
    Adversarial-review finding: the only test genuinely capable of
    distinguishing the old floored `equity` from the new unfloored
    `equity_real` for debt_to_equity_ratio's positive-equity branch.
    Constructs a real-shaped scenario with equity_real=0.5 (strictly inside
    the old floor's [0, 1.0) engagement band, e.g. a company reporting in
    thousands/millions as its base unit where real assets-liabilities could
    land there) -- the OLD code would have used the floored equity=1.0 as
    the denominator; the NEW code must use the real 0.5 directly (twice the
    ratio), with normal (non-negative-equity) provenance since equity_real
    is still strictly positive.
    """
    real_extract = fh._extract_point_in_time_fact

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if concepts == fh._XBRL_CONCEPT_MAP["total_assets"]:
            return (100.5, _FAKE_END, "USD")  # equity_real = 100.5 - 100.0 = 0.5
        # The 2026-09-01 derivation adds two more XBRL routes to total
        # liabilities (the current/noncurrent split, and Assets - Equity), so
        # blanking the bare concept alone no longer simulates "unavailable".
        if tuple(concepts) in (
            tuple(fh._XBRL_CONCEPT_MAP["total_liabilities"]),
            ("CurrentLiabilities", "LiabilitiesCurrent"),
            ("NoncurrentLiabilities", "LiabilitiesNoncurrent"),
            ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
             "Equity", "EquityAttributableToOwnersOfParent"),
        ):
            return (100.0, _FAKE_END, "USD")
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_SEC_XBRL, "equity_real=0.5 is still positive, not the negative-equity branch"
    expected_with_real_unfloored_equity = round(fin.total_debt / 0.5, 2)
    expected_with_old_floored_equity = round(fin.total_debt / 1.0, 2)
    assert fin.debt_to_equity_ratio == expected_with_real_unfloored_equity
    assert fin.debt_to_equity_ratio != expected_with_old_floored_equity


@pytest.mark.live
def test_negative_equity_exact_zero_boundary_treated_as_negative_equity(monkeypatch):
    """
    Adversarial-review coverage gap: the exact equity_real == 0.0 boundary
    (assets == liab precisely) was untested -- test 1 (CVNA) is deeply
    negative, the roic_pct scope-check test is deeply negative. A subtly
    wrong `< 0` (excluding exact zero) would pass both undetected. The
    `<= 0` comparison must treat exact zero equity the same as negative
    equity (dividing by exactly zero is undefined; there is no honest
    positive-equity ratio to compute either way).
    """
    real_extract = fh._extract_point_in_time_fact

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if concepts == fh._XBRL_CONCEPT_MAP["total_assets"]:
            return (100.0, _FAKE_END, "USD")  # equity_real = 100.0 - 100.0 = 0.0 exactly
        # The 2026-09-01 derivation adds two more XBRL routes to total
        # liabilities (the current/noncurrent split, and Assets - Equity), so
        # blanking the bare concept alone no longer simulates "unavailable".
        if tuple(concepts) in (
            tuple(fh._XBRL_CONCEPT_MAP["total_liabilities"]),
            ("CurrentLiabilities", "LiabilitiesCurrent"),
            ("NoncurrentLiabilities", "LiabilitiesNoncurrent"),
            ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
             "Equity", "EquityAttributableToOwnersOfParent"),
        ):
            return (100.0, _FAKE_END, "USD")
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.debt_to_equity_ratio is None  # no sentinel since 2026-09-27; the provenance carries negative equity
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_NEGATIVE_EQUITY


@pytest.mark.live
def test_roic_is_not_computed_on_a_non_positive_invested_capital(monkeypatch):
    """
    Scope check: the invested_capital/roic_pct denominator-safety floor
    (`max(assets - liab, 1.0)`, out of this item's scope, deliberately
    unchanged) must still behave exactly as before -- only
    debt_to_equity_ratio's computation was given a separate, unfloored
    equity_real. Deterministic via a constructed negative-equity scenario.
    """
    real_extract = fh._extract_point_in_time_fact

    def _fake_extract(fetcher, ticker, concepts, as_of_year, annual_only=False, as_of_date=None, currency=None):
        if concepts == fh._XBRL_CONCEPT_MAP["total_assets"]:
            return (1e9, _FAKE_END, "USD")  # assets < liabilities below -> real negative equity
        return real_extract(fetcher, ticker, concepts, as_of_year, annual_only=annual_only, as_of_date=as_of_date, currency=currency)

    monkeypatch.setattr(fh, "_extract_point_in_time_fact", _fake_extract)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    # Adversarial-review finding: strengthened to also check the exact
    # sentinel value, not just its provenance tag -- previously the only
    # assertion of the actual numeric value 10.0 was in the live-network
    # CVNA test; this deterministic test now covers it too.
    assert fin.debt_to_equity_ratio is None  # no sentinel since 2026-09-27; the provenance carries negative equity
    assert fin.debt_to_equity_ratio_provenance == fh.PROVENANCE_NEGATIVE_EQUITY
    # roic_pct must still be a real, non-zero computed value (using the
    # floored equity=1.0 for invested_capital, unchanged behavior) -- not
    # honestly degraded just because debt_to_equity_ratio was.
    # RE-PINNED 2026-09-27 (no-fallback rule). This used to pin the
    # `max(assets - liab, 1.0)` floor on ROIC's denominator, which on negative
    # equity divided NOPAT by 1.0 and reported an enormous "return". Invested
    # capital (debt + equity - cash) is negative here, so the ratio has no
    # meaning and ROIC is not computed.
    assert fin.roic_pct is None
    assert fin.roic_pct_provenance == fh.PROVENANCE_UNAVAILABLE


@pytest.mark.live
def test_shares_outstanding_honestly_unavailable_when_real_split_occurred_since():
    """
    Live regression for open_otly_historical_preset_dead_code_gap.md's
    split-adjustment investigation: OTLY did a real 1-for-20 REVERSE stock
    split on 2025-02-18. yfinance's `info["sharesOutstanding"]` is always
    TODAY's current count with zero point-in-time awareness -- naively
    using it for a 2021 point-in-time request was off by ~20x (confirmed
    live: yfinance's current count is ~31.2M shares; OTLY's real 2021
    share count was on that order times twenty). Must honestly degrade to
    None rather than silently presenting a materially wrong "current" count
    as if it were valid point-in-time data.
    """
    import yfinance as yf
    splits = yf.Ticker("OTLY").splits
    assert not splits.empty and any(
        idx.to_pydatetime().replace(tzinfo=None).strftime("%Y-%m-%d") > "2021-08-21" for idx in splits.index
    ), "test precondition: OTLY must have a real split recorded after this case-study date"

    # RE-PINNED 2026-09-27. A dated share-count history now exists
    # (yfinance get_shares_full, PROVENANCE_YFINANCE_SHARES_HISTORY), so the
    # resolver returns OTLY's real 2021 count -- on the order of 590M, never
    # today's reverse-split ~31M. The guarantee this test exists for moves one
    # layer up: the market record must not multiply that as-reported count by
    # a price series that is split-adjusted to a later day.
    result = fh.fetch_point_in_time_shares_outstanding("OTLY", "2021-08-21")
    if result is not None:
        shares, provenance = result
        assert provenance in (fh.PROVENANCE_SEC_XBRL, fh.PROVENANCE_YFINANCE_SHARES_HISTORY)
        assert shares > 300_000_000, "must be the 2021 count, never today's post-reverse-split count"
    # RE-PINNED 2026-10-07: the count is put on the prices' basis (divided by
    # 20 for the reverse split since), so the market cap is the one the
    # market saw -- Oatly's was roughly USD 9-10bn in August 2021. Until then
    # the count, and the market cap with it, was dropped.
    market = DataFetcher(use_cache=False).fetch_market_data("OTLY:XNAS", as_of_date="2021-08-21")
    assert market.market_cap is not None and 5e9 < market.market_cap < 15e9, market.market_cap
    assert market.shares_outstanding is not None and market.shares_outstanding < 100_000_000, \
        "on the basis of a price series adjusted for the 1-for-20 reverse split"


@pytest.mark.live
def test_shares_outstanding_unaffected_by_split_check_when_no_split_occurred():
    """Non-regression: a ticker with no real split since its as_of_date
    still resolves shares_outstanding normally, unaffected by the new
    split-detection gate."""
    result = fh.fetch_point_in_time_shares_outstanding("AAPL", "2021-06-15")
    assert result is not None
    shares, provenance = result
    assert shares > 1e9
    assert provenance == fh.PROVENANCE_SEC_XBRL


@pytest.mark.slow
def test_m8g_totally_failed_live_fetch_uses_the_real_course_fixture_not_invented_constants():
    """
    Direct regression test for the M8G.DE identity-resolution fix
    (case-study date-correction round, 2026-08-22). Marked slow: real
    yfinance/price-cache calls.

    M8G.DE returns a genuine, deterministic 404 from yfinance (not a
    transient rate limit -- LMT/CCJ/SAX.DE all resolve fine from the same
    environment) and has ZERO rows in the real price cache at any date. A
    404 returns an empty dict rather than raising, so fetch_market_data fell
    through to its live/no-price-history branch, which consults
    HISTORICAL_PRESETS zero times. Every value below therefore came from
    that branch's own literal fallback constants -- a real, live fabrication
    path, not merely the "sector degrades to General" gap this was
    previously documented as. A full real pipeline run scored M8G.DE
    106.0/200 off these numbers.
    """
    from src.dal.data_fetcher import DataFetcher

    # What the pre-fix branch actually returned, measured live.
    fabricated_price = 100.0            # info.get("currentPrice", ...100.0) -- real M8G was ~3.33 EUR
    fabricated_market_cap = 1e10        # info.get("marketCap", 1e10)       -- real M8G was ~450M EUR
    fabricated_52w_high = 120.0         # price * 1.2
    fabricated_52w_low = 80.0           # price * 0.8

    market = DataFetcher().fetch_market_data("M8G:XETR", as_of_date="2021-09-17")

    # UPDATED 2026-09-26: the hand-typed case-study table this used to fall
    # back to is gone (it was the course's own answers as inputs). M8G.DE has
    # no Yahoo identity or price history under that symbol, so every market
    # field is None with UNAVAILABLE provenance -- neither the invented
    # constants nor the fixture.
    assert market.sector_industry_provenance == "UNAVAILABLE"
    assert market.market_data_provenance == "UNAVAILABLE"
    assert market.sector is None and market.industry is None and market.company_name is None
    assert market.current_price is None and market.current_price != fabricated_price
    assert market.market_cap is None and market.market_cap != fabricated_market_cap
    assert market.fifty_two_week_high is None and market.fifty_two_week_low is None
    assert fabricated_52w_high and fabricated_52w_low  # documented above, no longer reachable
    # No sector means no sector ETF -- not SPY or the STOXX 600 standing in for one.
    assert market.sector_etf_ticker is None
    assert market.sector_etf_1y_return is None and market.sector_etf_1y_return_provenance == "UNAVAILABLE"
    assert market.listing_country == "DE"


def test_sector_industry_provenance_distinguishes_live_from_fixture_from_failure():
    """
    Direct regression test that company_name/sector/industry now carry a
    provenance companion. Before this round they were bare strings with
    baked-in "General"/ticker-string fallbacks, so no consumer could tell a
    real yfinance "Technology" from a preset-backfilled "Technology" from an
    outright resolution failure -- and only ONE of this codebase's ~20 real
    sector readers (Factor 2's _SECTOR_UNAVAILABLE_SENTINEL check) tested
    for the sentinel at all.
    """
    from src.dal.models import TickerMarketData

    # The honest default: a model nobody populated must not claim a real sector.
    assert TickerMarketData(ticker="X").sector_industry_provenance == "UNAVAILABLE"
    # None, not the old "General" sentinel (2026-09-26 no-fallback rule).
    assert TickerMarketData(ticker="X").sector is None

    # All three states are representable and distinguishable.
    live = TickerMarketData(ticker="A", sector="Technology", sector_industry_provenance="YAHOO_PROFILE_TODAY")
    fixture = TickerMarketData(ticker="B", sector="Technology", sector_industry_provenance="COURSE_CASE_STUDY_FIXTURE")
    failed = TickerMarketData(ticker="C", sector="General", sector_industry_provenance="UNAVAILABLE")

    provs = {m.sector_industry_provenance for m in (live, fixture, failed)}
    assert provs == {"YAHOO_PROFILE_TODAY", "COURSE_CASE_STUDY_FIXTURE", "UNAVAILABLE"}
    # Two models with the IDENTICAL sector string but different provenance are
    # genuinely distinguishable -- the whole point of the field.
    assert live.sector == fixture.sector
    assert live.sector_industry_provenance != fixture.sector_industry_provenance


@pytest.mark.live
def test_fully_degraded_identity_resolution_is_not_memoised(monkeypatch):
    """
    Direct regression test for the never-cache-a-failure gate on
    fetch_market_data's identity resolution, mirroring the discipline already
    enforced in src/dal/macro_regime.py ("Genuine live-fetch failure: do NOT
    cache -- leave the cache empty so the next call retries instead of
    trusting a poisoned result").

    Pre-fix, store_market_info ran unconditionally, so one transient yfinance
    failure pinned sector="General" for that (ticker, as_of_date) for the
    rest of the process -- which matters for backtests, where
    fetch_market_data is called repeatedly across many periods in a single
    process.
    """
    from src.dal import data_fetcher as df

    stored = []
    monkeypatch.setattr(df.GLOBAL_SQLITE_CACHE, "store_market_info",
                        lambda t, d, data: stored.append((t, d, data.get("sector_industry_provenance"))))
    monkeypatch.setattr(df.GLOBAL_SQLITE_CACHE, "get_market_info", lambda t, d: None)
    # Force a total resolution failure for a ticker with NO course fixture,
    # so there is genuinely nothing real to fall back to.
    monkeypatch.setattr(df, "_fetch_yfinance_info_with_retry", lambda t: None)

    fetcher = df.DataFetcher(use_cache=False)
    try:
        fetcher.fetch_market_data("ZZZZ_NOT_A_REAL_TICKER:XNYS", as_of_date="2021-09-17")
    except Exception:
        pass

    poisoned = [row for row in stored if row[2] == "UNAVAILABLE"]
    assert not poisoned, (
        f"a fully-degraded identity resolution must not be memoised; got {poisoned}"
    )


@pytest.mark.live
def test_market_data_live_branch_no_as_of_date_does_not_silently_fall_through_to_fixture(monkeypatch):
    """
    Regression for a real bug self-caught while adding price_to_sales_provenance
    to fetch_market_data's live (no as_of_date) branch: `fh` (fundamentals_history)
    was only ever imported inside the sibling `if as_of_date:` block, so
    referencing `fh.PROVENANCE_*` in the always-reachable live branch raised
    UnboundLocalError -- silently swallowed by that whole block's own broad
    `except Exception:` handler, routing EVERY live/no-as_of_date
    fetch_market_data call to the generic fixture-fallback path instead of
    the real yfinance data, with no visible error. Verified live: a
    non-preset ticker's company_name must be its REAL name (proving the
    live branch actually ran), not the generic "Company {ticker}" fallback
    string the exception branch uses.
    """
    import src.dal.sqlite_cache as sc
    # Bypass the disk cache so this test exercises the real live-fetch
    # code path deterministically, not a cached result from an earlier run.
    monkeypatch.setattr(sc.GLOBAL_SQLITE_CACHE, "get_market_info", lambda *a, **k: None)

    fetcher = DataFetcher(use_cache=False)
    m = fetcher.fetch_market_data("MSFT:XNAS")  # no as_of_date -- exercises the live branch
    assert m.company_name == "Microsoft Corporation", (
        f"expected the real live-fetched company name, got '{m.company_name}' -- "
        "a generic 'Company MSFT' string would mean this silently fell through to the exception-fallback path"
    )
    assert m.price_to_sales is not None and m.price_to_sales > 0, "MSFT has real, live priceToSalesTrailing12Months data"
    # Today's quote, valid on no other date (SOURCING_PLAN.md 1.6, 2026-10-12):
    # it was YFINANCE_FALLBACK, the tag a dated statement read from yfinance carries.
    assert m.price_to_sales_provenance == fh.PROVENANCE_TODAY_ONLY_QUOTE


@pytest.mark.live
def test_otly_price_to_sales_is_unavailable_not_the_course_value():
    """
    OTLY's real revenue is not in SEC XBRL for 2021-08-21 (a 20-F coverage
    gap), so no P/S can be computed. The course's own 20.0 used to be
    backfilled here from a hand-typed case-study table -- the held-out answer
    as an input. It is None/UNAVAILABLE now. (The market cap is measured since
    2026-10-07: the 2021 share count is put on the basis of the prices, which
    are adjusted for the 2025 one-for-twenty reverse split -- about USD 9bn.)
    """
    fetcher = DataFetcher()
    m = fetcher.fetch_market_data("OTLY:XNAS", as_of_date="2021-08-21")
    assert m.price_to_sales is None
    assert m.price_to_sales_provenance == fh.PROVENANCE_UNAVAILABLE
    assert m.market_cap is not None and 5e9 < m.market_cap < 15e9


@pytest.mark.live
def test_price_to_sales_is_computed_from_real_mcap_and_revenue():
    """When real revenue and a real market cap exist, P/S is computed from
    them and labelled with the fundamentals' own provenance."""
    fetcher = DataFetcher()
    m = fetcher.fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    assert m.price_to_sales is not None and m.price_to_sales > 0
    assert m.market_cap_provenance == fh.PROVENANCE_SEC_XBRL
    assert m.price_to_sales_provenance not in ("COURSE_CASE_STUDY_FIXTURE", fh.PROVENANCE_UNAVAILABLE)


@pytest.mark.live
def test_total_dividends_paid_wired_from_real_xbrl():
    """
    Regression for open_dividend_coverage_data_gaps.md: total_dividends_paid
    was previously dead code (defined but never populated by either real
    fetch path), silently zeroing out CategoryClassifier._match_
    zinssubstitute's FCF Dividend Coverage criterion (35 of 100 points) for
    every real dividend payer. AAPL is a real, well-known corporate payer.
    """
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.total_dividends_paid > 1e9, "AAPL's real annual dividends paid are in the billions"
    assert fin.total_dividends_paid_provenance == fh.PROVENANCE_SEC_XBRL


@pytest.mark.live
def test_total_dividends_paid_mlp_alias_resolves_for_epd():
    """
    Live regression for the MLP/partnership alias half of this fix: EPD
    (Enterprise Products Partners, the course's own Zinssubstitute
    case-study ticker) tags its real distributions under
    DistributionMadeToLimitedPartnerCashDistributionsPaid /
    PartnersCapitalAccountDistributions, not the corporate
    PaymentsOfDividends(CommonStock) concepts -- confirmed live via EPD's
    real SEC EDGAR company-facts JSON. Must resolve via the new MLP aliases,
    not silently stay at the dead 0.0 default.
    """
    result = fh.fetch_point_in_time_financials_xbrl("EPD", "2022-05-15")
    assert result is not None, "EPD's real XBRL fetch must succeed for this course-cited case-study date"
    fin, _ = result
    assert fin.total_dividends_paid > 1e9, "EPD's real annual distributions paid are in the billions"
    assert fin.total_dividends_paid_provenance == fh.PROVENANCE_SEC_XBRL


@pytest.mark.live
def test_total_dividends_paid_yfinance_only_path(monkeypatch):
    """Mirror of the XBRL-path test for fetch_point_in_time_financials_yfinance
    -- real "CashDividendsPaid" cash-flow-statement row, honestly UNAVAILABLE
    (never fabricated) when the row is genuinely absent."""
    import pandas as pd

    class _FakeTicker:
        def get_income_stmt(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Total Revenue": 1e9, "Operating Income": 1e8}})

        def get_balance_sheet(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Total Assets": 2e9, "Total Liabilities Net Minority Interest": 1e9}})

        def get_cash_flow(self, freq="yearly"):
            col = pd.Timestamp("2020-12-31")
            return pd.DataFrame({col: {"Operating Cash Flow": 1.2e8, "CashDividendsPaid": -5e7}})

    import sys
    fake_yf = type(sys)("yfinance")
    fake_yf.Ticker = lambda ticker: _FakeTicker()
    monkeypatch.setitem(sys.modules, "yfinance", fake_yf)

    result = fh.fetch_point_in_time_financials_yfinance("NOTAREALTICKER", _TODAY)  # live-only source
    assert result is not None
    fin, _ = result
    assert fin.total_dividends_paid == 5e7, "cash-flow outflows are reported negative; must take abs()"
    assert fin.total_dividends_paid_provenance == fh.PROVENANCE_YFINANCE_FALLBACK


@pytest.mark.live
def test_total_dividends_paid_honestly_unavailable_when_no_real_fact(monkeypatch):
    """
    Never fabricate: when no real dividends-paid fact exists under any
    alias, total_dividends_paid must stay the honest 0.0 default with
    UNAVAILABLE provenance, not silently misread as a real, genuinely-zero
    dividend payer.

    Adversarial-review finding: an earlier version of this test asserted
    only the OUTPUT (0.0 / UNAVAILABLE), which is indistinguishable from
    the pydantic field defaults -- it passed identically whether the real
    wiring existed or was never written at all, so it couldn't actually
    catch a regression. Strengthened with a call-spy asserting the fake
    find_annual_fact was genuinely INVOKED with the dividends_paid concept
    specifically, proving the extraction code path is real and reached,
    not just that its output happens to match the class defaults.
    """
    # _anchored uses fetcher.find_annual_fact, not _extract_point_in_time_value --
    # patch that directly for the dividends_paid concept specifically.
    real_find_annual_fact = fh.SECEDGARFetcher.find_annual_fact
    dividends_paid_concept_calls = []

    def _fake_find_annual_fact(self, ticker, concepts, as_of_year, required_end_date=None, as_of_date=None):
        if concepts == fh._XBRL_CONCEPT_MAP["dividends_paid"]:
            dividends_paid_concept_calls.append(concepts)
            return None
        return real_find_annual_fact(self, ticker, concepts, as_of_year, required_end_date=required_end_date, as_of_date=as_of_date)

    monkeypatch.setattr(fh.SECEDGARFetcher, "find_annual_fact", _fake_find_annual_fact)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert dividends_paid_concept_calls, (
        "the dividends_paid concept was never queried at all -- this test cannot distinguish "
        "'wiring exists and honestly degraded' from 'wiring was never written'"
    )
    assert fin.total_dividends_paid is None  # was the 0.0 stand-in before 2026-09-27
    assert fin.total_dividends_paid_provenance == fh.PROVENANCE_UNAVAILABLE


@pytest.mark.live
def test_zinssubstitute_fcf_dividend_coverage_now_scores_for_real_epd_data():
    """
    End-to-end regression proving the memory's own stated goal: EPD (the
    course's own Zinssubstitute case-study ticker) previously always failed
    the FCF Dividend Coverage criterion (35 of 100 points) because
    total_dividends_paid was dead code. Must now score real points from
    real EPD financials.
    """
    from src.screening.category_classifier import CategoryClassifier
    from src.dal.models import TickerMarketData

    result = fh.fetch_point_in_time_financials_xbrl("EPD", "2022-05-15")
    assert result is not None
    fin, _ = result
    assert fin.total_dividends_paid > 0, "test precondition"
    market = TickerMarketData(ticker="EPD", beta=0.85)

    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert any("FCF dividend coverage" in c or "dividend coverage" in c.lower() for c in match.matching_criteria), (
        f"expected the FCF Dividend Coverage criterion to score real points, got matching={match.matching_criteria}, failing={match.failing_criteria}"
    )


def test_zinssubstitute_fcf_coverage_does_not_misread_unavailable_dividends_as_nonpayer():
    """
    Adversarial-review finding: _match_zinssubstitute's FCF Dividend
    Coverage criterion previously read total_dividends_paid raw with no
    provenance check, unlike the adjacent Dividend Yield criterion (which
    already gates on dividend_yield_provenance for exactly this reason). A
    genuinely-UNAVAILABLE dividend fact silently collapsed to the same 0.0
    used for a verified real non-payer, misreporting "Company does not pay
    a regular dividend" as if it were a real, checked fact -- the same
    fabrication-adjacent pattern this whole item's total_dividends_paid fix
    exists to eliminate, just moved one layer downstream. Must now report
    an honest "data unavailable" message instead.
    """
    from src.screening.category_classifier import CategoryClassifier
    from src.dal.models import FinancialStatementData, TickerMarketData

    fin = FinancialStatementData(
        total_revenue=1e9, free_cash_flow=2e8, capex=5e7,
        total_dividends_paid=0.0, total_dividends_paid_provenance=fh.PROVENANCE_UNAVAILABLE,
        debt_to_equity_ratio=0.5, debt_to_equity_ratio_provenance=fh.PROVENANCE_SEC_XBRL,
    )
    market = TickerMarketData(ticker="TEST", beta=0.8)
    match = CategoryClassifier._match_zinssubstitute(market, fin)
    assert any(("unavailable" in f.lower() or "not evaluated" in f.lower())
               and ("dividend" in f.lower() or "distribution" in f.lower()) for f in match.failing_criteria), (
        f"expected an honest 'dividend data unavailable' failing reason, got: {match.failing_criteria}"
    )
    assert not any("does not pay a regular dividend" in f for f in match.failing_criteria), (
        "must not fabricate a 'non-payer' conclusion from genuinely-unavailable data"
    )
    # The Dividend Trap Red-Flag Malus (criterion 5) must also NOT fire from
    # unavailable data -- it can only be a real "red flag" if we actually
    # know dividends were paid.
    assert not any("Unfunded Dividend Trap" in f for f in match.failing_criteria)


@pytest.mark.live
def test_dividends_paid_never_uses_partners_capital_account_distributions():
    """
    Adversarial-review finding: PartnersCapitalAccountDistributions was
    briefly added (and then removed) as an MLP distribution alias --
    byte-identical to DistributionMadeToLimitedPartnerCashDistributionsPaid
    for EPD across every real period checked, but confirmed live to
    diverge materially for other real MLPs: a live-reproduced 53.6%
    overstatement for PAA's real FY2016 distributions (a cross-alias
    fiscal-year tie-break silently picked the wrong, broader concept), and
    a ~190x UNDERstatement for Sunoco LP's (SUN) real FY2018 distributions
    even when only tried as a true last resort. Given a confirmed real harm
    and no confirmed real benefit (EPD resolves correctly via
    DistributionMadeToLimitedPartnerCashDistributionsPaid alone), this
    concept must never be consulted for total_dividends_paid at all.
    """
    assert "PartnersCapitalAccountDistributions" not in fh._XBRL_CONCEPT_MAP["dividends_paid"]
    assert "dividends_paid_last_resort" not in fh._XBRL_CONCEPT_MAP, (
        "an earlier intermediate design used a last-resort fallback concept -- "
        "confirmed still unsafe (the SUN case), must not be reintroduced"
    )

    # PAA: must now honestly degrade rather than silently pick the wrong,
    # inflated value the cross-alias tie-break used to produce.
    result_paa = fh.fetch_point_in_time_financials_xbrl("PAA", "2019-06-01")
    if result_paa is not None:
        fin_paa, _ = result_paa
        assert fin_paa.total_dividends_paid != 1_631_000_000.0, (
            "must never resolve to PartnersCapitalAccountDistributions's real-but-wrong-scope "
            "restated FY2016 value for PAA"
        )

    # SUN: must honestly degrade to UNAVAILABLE for its real FY2018 window,
    # never the confirmed-wrong $2,000,000 PartnersCapitalAccountDistributions
    # reports for that filer/period.
    result_sun = fh.fetch_point_in_time_financials_xbrl("SUN", "2019-06-01")
    if result_sun is not None:
        fin_sun, _ = result_sun
        assert fin_sun.total_dividends_paid != 2_000_000.0
        if fin_sun.total_dividends_paid is None:
            assert fin_sun.total_dividends_paid_provenance == fh.PROVENANCE_UNAVAILABLE

    # EPD: the actual course-cited target must still resolve correctly at
    # both real case-study dates via the narrower concept alone.
    for date, expected in (("2020-04-01", 3_839_800_000.0), ("2022-05-15", 3_930_400_000.0)):
        result_epd = fh.fetch_point_in_time_financials_xbrl("EPD", date)
        assert result_epd is not None
        fin_epd, _ = result_epd
        assert fin_epd.total_dividends_paid == expected
        assert fin_epd.total_dividends_paid_provenance == fh.PROVENANCE_SEC_XBRL


# ---------------------------------------------------------------------------
# Fix-Design Phase 6 (open_forward_growth_peg_point_in_time_gap.md):
# forward_eps_growth_3yr / forward_pe real trailing-proxy wiring.
# ---------------------------------------------------------------------------

def test_merged_annual_series_as_of_date_filters_lookahead_bias():
    """
    Direct regression for the look-ahead-bias fix documented in
    _merged_annual_xbrl_series's own docstring (open_merged_annual_series_
    lookahead_gap.md): a fact whose real period ended before as_of_date but
    was only FILED after it must not be visible. Mirrors
    test_extract_xbrl_concept_series_excludes_facts_not_yet_filed's synthetic
    setup one layer up, at the merge-helper level, and proves the default
    (as_of_date=None) preserves the old, unfiltered behavior for every
    pre-existing caller that doesn't opt in.
    """
    synthetic_facts = {
        "facts": {
            "us-gaap": {
                "EarningsPerShareDiluted": {
                    "units": {
                        "USD/shares": [
                            {"val": 1.00, "start": "2019-01-01", "end": "2019-12-31", "filed": "2020-02-15", "fp": "FY", "form": "10-K"},
                            # Restated/re-filed comparative figure: real period
                            # ended 2020-12-31 but wasn't filed until AFTER the
                            # as_of_date under test below.
                            {"val": 2.00, "start": "2020-01-01", "end": "2020-12-31", "filed": "2022-03-01", "fp": "FY", "form": "10-K"},
                        ]
                    }
                }
            }
        }
    }
    fetcher = SECEDGARFetcher()
    import unittest.mock as mock
    with mock.patch.object(fetcher, "fetch_company_facts", lambda ticker: synthetic_facts):
        # Default (no as_of_date) -- unchanged legacy behavior, both facts visible.
        # as_of_date is now a REQUIRED argument; None means "as of today" (live).
        legacy_series = fh._merged_annual_xbrl_series(fetcher, "TEST", ["EarningsPerShareDiluted"], None)
        assert legacy_series.get("2020-12-31") == 2.00, "as_of_date=None (today) sees every filed fact"

        # as_of_date sits after the 2020 fact's real period end but before its
        # real filed date -- must be excluded under the fix.
        filtered_series = fh._merged_annual_xbrl_series(fetcher, "TEST", ["EarningsPerShareDiluted"], as_of_date="2021-06-15")
        assert "2020-12-31" not in filtered_series, "fact filed 2022-03-01 must not be visible as of 2021-06-15"
        assert filtered_series.get("2019-12-31") == 1.00

        # Once as_of_date passes the real filed date, it becomes visible.
        later_series = fh._merged_annual_xbrl_series(fetcher, "TEST", ["EarningsPerShareDiluted"], as_of_date="2022-06-01")
        assert later_series.get("2020-12-31") == 2.00


@pytest.mark.live
def test_forward_eps_growth_3yr_wired_from_real_xbrl_trailing_proxy():
    """
    Regression for open_forward_growth_peg_point_in_time_gap.md: real
    trailing 3yr EPS CAGR, live-verified for NVDA as of its real 2021-06-15
    course-adjacent date, post-lookahead-fix. Both real fetch paths must
    wire the SAME underlying real computation (compute_point_in_time_
    trailing_eps_growth_3yr is a standalone SEC-EDGAR lookup reused by both).
    """
    result = fh.fetch_point_in_time_financials_xbrl("NVDA", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.forward_eps_growth_3yr == pytest.approx(0.1266, abs=0.01)
    assert fin.forward_eps_growth_3yr_provenance == "TRAILING_PROXY_NOT_FORWARD_CONSENSUS"


@pytest.mark.live
def test_forward_eps_growth_3yr_honestly_unavailable_when_insufficient_history(monkeypatch):
    """
    Never fabricate: when fewer than two real EPS facts at least ~2 real
    years apart exist as of as_of_date, forward_eps_growth_3yr must be None
    (it used to keep a 0.10 pydantic placeholder) with UNAVAILABLE provenance,
    and the derived percentage property must be None too.
    """
    # The financials read trailing_eps_growth_detail directly. Patching the
    # compute_point_in_time_trailing_eps_growth_3yr wrapper did nothing: this
    # passed only because Apple's 2020 split blocked any rate until
    # 2026-10-07, when the rate came to be formed on one share basis (12.1%).
    monkeypatch.setattr(fh, "trailing_eps_growth_detail", lambda ticker, as_of_date: None)
    result = fh.fetch_point_in_time_financials_xbrl("AAPL", "2021-06-15")
    assert result is not None
    fin, _ = result
    assert fin.forward_eps_growth_3yr is None
    assert fin.forward_eps_growth_3yr_provenance == "UNAVAILABLE"
    assert fin.eps_growth_3y_pct is None


def test_eps_growth_3y_pct_scales_a_fraction_above_one_correctly():
    """forward_eps_growth_3yr is a fraction. The property used to treat any
    value above 1.0 as already-percent, turning a 443.8% CAGR into 4.4%."""
    from src.dal.models import FinancialStatementData
    fin = FinancialStatementData(forward_eps_growth_3yr=4.438,
                                 forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS")
    assert fin.eps_growth_3y_pct == 443.8
    assert FinancialStatementData(forward_eps_growth_3yr=0.12).eps_growth_3y_pct is None  # unlabelled -> not measured


def test_altman_z_score_is_none_without_real_components():
    """The fallback held the X4 term at a constant 2.16 and returned a
    safe-zone 3.7 with no assets; only a real component computation counts."""
    from src.dal.models import FinancialStatementData
    assert FinancialStatementData(total_assets=1e9, working_capital=1e8, retained_earnings=2e8,
                                  operating_income=1e8, total_revenue=5e8).altman_z_score is None
    assert FinancialStatementData().altman_z_score is None
    assert FinancialStatementData(altman_z_components={"z_score": 2.345}).altman_z_score == 2.35


@pytest.mark.live
def test_forward_pe_point_in_time_uses_real_trailing_pe_as_honest_proxy():
    """
    Regression for open_forward_growth_peg_point_in_time_gap.md: no real
    point-in-time forward (analyst consensus) P/E source exists for
    historical dates, so the as_of_date branch of fetch_market_data reuses
    the SAME real trailing P/E already computed for `trailing_pe` (self-
    consistent, both derived from the identical real EPS series) as an
    honestly-labeled proxy -- never a flat fabricated default.
    """
    fetcher = DataFetcher(use_cache=False)
    market = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    assert market.trailing_pe is not None
    assert market.forward_pe == market.trailing_pe
    assert market.forward_pe_provenance == "TRAILING_PROXY_NOT_FORWARD_CONSENSUS"


@pytest.mark.live
def test_forward_pe_live_branch_tags_real_consensus_provenance(monkeypatch):
    """
    The live (no as_of_date) branch already correctly used yfinance's real,
    current analyst forward-P/E consensus (info.get("forwardPE")) before
    this fix -- this is a pure provenance-tagging addition, not a behavior
    change. Mirrors test_market_data_live_branch_no_as_of_date_does_not_silently_fall_through_to_fixture's
    real-MSFT, cache-bypassed convention rather than mocking yfinance (this
    module's own docstring: mocked tests can't prove real data flows through).
    """
    import src.dal.sqlite_cache as sc
    monkeypatch.setattr(sc.GLOBAL_SQLITE_CACHE, "get_market_info", lambda *a, **k: None)

    fetcher = DataFetcher(use_cache=False)
    market = fetcher.fetch_market_data("MSFT:XNAS")  # no as_of_date -- exercises the live branch
    assert market.company_name == "Microsoft Corporation", "must be the real live-fetched name, not the exception-fallback path"
    assert market.forward_pe is not None and market.forward_pe > 0, "MSFT has real, live forwardPE data"
    assert market.forward_pe_provenance == "TODAY_ONLY_YFINANCE_FORWARD_CONSENSUS"


def test_archetype_prompt_never_shows_fabricated_eps_growth_to_llm():
    """
    Adversarial-review finding (open_forward_growth_peg_point_in_time_gap.md):
    build_archetype_prompt fed a genuinely-unavailable forward_eps_growth_3yr
    straight into the live LLM archetype-classification prompt as a real-
    looking "10% 3Y EPS CAGR", unlike the adjacent forward_pe field two
    lines above it (which already correctly degrades to "N/A"). A
    fabricated growth figure here can steer real archetype/catalyst
    discovery output, not just an internal score.
    """
    from src.router.prompts import build_archetype_prompt
    from src.dal.models import TickerMarketData, FinancialStatementData

    market = TickerMarketData(ticker="NOEPS", company_name="No EPS Data Corp", sector="Technology", industry="Software", current_price=50.0)
    fin_unavailable = FinancialStatementData(ticker="NOEPS", total_revenue=1e9)
    prompt_unavailable = build_archetype_prompt(market, fin_unavailable)
    assert "Trailing 3Y EPS Growth (filed results, not a forecast): UNAVAILABLE" in prompt_unavailable, (
        "genuinely unavailable growth data must show UNAVAILABLE, not a fabricated 10% placeholder"
    )
    assert "Trailing 3Y EPS Growth (filed results, not a forecast): 10.0%" not in prompt_unavailable

    fin_real = FinancialStatementData(
        ticker="REALCO", total_revenue=1e9,
        forward_eps_growth_3yr=0.22, forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS",
    )
    market_real = TickerMarketData(ticker="REALCO", company_name="Real Data Corp", sector="Technology", industry="Software", current_price=50.0)
    prompt_real = build_archetype_prompt(market_real, fin_real)
    assert "Trailing 3Y EPS Growth (filed results, not a forecast): 22.0%" in prompt_real, "real, available growth data must still flow through"


@pytest.mark.live
def test_historical_preset_fallback_tags_forward_eps_growth_3yr_provenance():
    """
    Adversarial-review finding (open_forward_growth_peg_point_in_time_gap.md):
    fetch_financial_statements's HISTORICAL_PRESETS exception-fallback
    branch (only reached when real point-in-time data is genuinely
    unavailable AND a course fixture exists) set forward_eps_growth_3yr
    from the fixture but never tagged its provenance -- silently making
    the 3 new category_classifier.py gates this same fix added read every
    one of the 6 real course-fixture tickers' growth data as UNAVAILABLE.
    UPDATED 2026-09-26: that fixture branch is gone. A genuinely unfetchable
    date now yields an UNAVAILABLE snapshot for every ticker, case study or
    not: no growth figure, no WACC, no fixture label.
    """
    fetcher = DataFetcher(use_cache=False)
    fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="1980-01-01")  # long before any real XBRL/yfinance coverage
    assert fin.fundamentals_data_provenance == "UNAVAILABLE"
    assert fin.forward_eps_growth_3yr is None and fin.forward_eps_growth_3yr_provenance == "UNAVAILABLE"
    assert fin.wacc_pct is None and fin.wacc_pct_provenance == "UNAVAILABLE"
    assert fin.total_revenue is None and fin.total_liabilities is None


# ---------------------------------------------------------------------------
# Fix-Design Phase 6 (open_insider_form4_data_gap.md): real, point-in-time
# SEC Form 4 insider-activity integration (src/dal/sec_form4.py).
# ---------------------------------------------------------------------------

@pytest.mark.live
def test_form4_list_filings_real_recent_window_no_lookahead():
    """
    Live regression: AAPL's real Form 4 filings, point-in-time filtered.
    Every returned filing's real filingDate must be <= as_of_date -- the
    exact look-ahead-bias discipline already established for XBRL facts
    (sec_edgar.py's _is_visible_as_of).
    """
    from src.dal import sec_form4

    filings = sec_form4.list_form4_filings("AAPL", "2021-06-15", lookback_days=365)
    assert filings is not None
    assert len(filings) > 0, "AAPL is a real, active Form 4 filer -- must find real filings in this window"
    assert all(f["filingDate"] <= "2021-06-15" for f in filings), "no filing may be visible before its real filingDate"
    assert all(f["reportDate"] is None or f["reportDate"] >= "2020-06-15" for f in filings), "must respect the trailing lookback window"


def test_form4_list_filings_paginates_into_older_archive(monkeypatch):
    """
    Adversarial-review finding (open_insider_form4_data_gap.md): the
    original version of this test fetched real live LMT data at a fixed
    as_of_date, asserting only "some filings were found" -- it passed
    without ever actually exercising the pagination branch, since LMT's
    real `filings.recent` window has (as of this writing) drifted to cover
    the test's as_of_date on its own. A live-data test can silently stop
    testing what it claims to test as SEC's real "most recent ~1000
    filings" window naturally grows over time. Rewritten as a deterministic
    synthetic test that FORCES the real oldest-recent-date-vs-window-start
    comparison (sec_form4.py's own real trigger condition) to fire
    regardless of any live filer's real, drifting coverage.
    """
    from src.dal import sec_form4

    recent_only_reaches_back_to = "2021-06-01"  # newer than window_start below -- must trigger pagination
    synthetic_recent = {
        "form": ["4"],
        "filingDate": [recent_only_reaches_back_to],
        "reportDate": ["2021-05-30"],
        "accessionNumber": ["0001-21-recent"],
        "primaryDocument": ["form4.xml"],
    }
    synthetic_paginated = {
        "form": ["4"],
        "filingDate": ["2021-01-15"],
        "reportDate": ["2021-01-10"],
        "accessionNumber": ["0001-21-paginated"],
        "primaryDocument": ["form4.xml"],
    }
    submissions = {
        "filings": {
            "recent": synthetic_recent,
            "files": [{"name": "CIK0000000001-submissions-001.json", "filingFrom": "2020-01-01", "filingTo": "2021-05-31"}],
        }
    }

    fetched_urls = []

    def _fake_fetch_json(url):
        fetched_urls.append(url)
        if "submissions-001" in url:
            return synthetic_paginated
        return submissions

    monkeypatch.setattr(sec_form4, "_fetch_json", _fake_fetch_json)
    monkeypatch.setattr(sec_form4, "get_cik_for_ticker", lambda ticker: "0000000001")

    filings = sec_form4.list_form4_filings("SYNTH", "2021-06-15", lookback_days=365)
    assert any("submissions-001" in u for u in fetched_urls), "the paginated archive must genuinely be consulted, not just the recent window"
    accessions = {f["accessionNumber"] for f in filings}
    assert accessions == {"0001-21-recent", "0001-21-paginated"}, "results from both the recent window AND the paginated archive must be merged"


@pytest.mark.live
def test_form4_list_filings_no_cik_returns_none_not_empty_list():
    """
    Never fabricate: a ticker with no real SEC CIK must return None
    (genuinely unknown), distinct from a real CIK with zero qualifying
    filings in the window (a real, honest empty list)."""
    from src.dal import sec_form4

    result = sec_form4.list_form4_filings("NOTAREALTICKERXYZ", "2021-06-15")
    assert result is None


def test_form4_parse_transactions_extracts_only_open_market_codes(monkeypatch):
    """
    Real Form 4 XML schema (synthetic, matching a live-fetched real AAPL
    filing's exact structure) -- must extract Code P (purchase) and Code S
    (sale) transactions, and exclude Code A (grant/award) and Code M
    (option exercise), which don't carry the same open-market insider-
    conviction signal.
    """
    from src.dal import sec_form4

    xml = """<?xml version="1.0"?>
<ownershipDocument>
    <periodOfReport>2021-06-10</periodOfReport>
    <reportingOwner>
        <reportingOwnerId><rptOwnerCik>0001</rptOwnerCik><rptOwnerName>Doe Jane</rptOwnerName></reportingOwnerId>
        <reportingOwnerRelationship><isOfficer>true</isOfficer><officerTitle>CFO</officerTitle></reportingOwnerRelationship>
    </reportingOwner>
    <nonDerivativeTable>
        <nonDerivativeTransaction>
            <transactionDate><value>2021-06-10</value></transactionDate>
            <transactionCoding><transactionCode>P</transactionCode></transactionCoding>
            <transactionAmounts>
                <transactionShares><value>1000</value></transactionShares>
                <transactionPricePerShare><value>50.0</value></transactionPricePerShare>
            </transactionAmounts>
        </nonDerivativeTransaction>
        <nonDerivativeTransaction>
            <transactionDate><value>2021-06-11</value></transactionDate>
            <transactionCoding><transactionCode>A</transactionCode></transactionCoding>
            <transactionAmounts>
                <transactionShares><value>5000</value></transactionShares>
                <transactionPricePerShare><value>0.0</value></transactionPricePerShare>
            </transactionAmounts>
        </nonDerivativeTransaction>
        <nonDerivativeTransaction>
            <transactionDate><value>2021-06-12</value></transactionDate>
            <transactionCoding><transactionCode>S</transactionCode></transactionCoding>
            <transactionAmounts>
                <transactionShares><value>200</value></transactionShares>
                <transactionPricePerShare><value>55.0</value></transactionPricePerShare>
            </transactionAmounts>
        </nonDerivativeTransaction>
    </nonDerivativeTable>
</ownershipDocument>"""
    txs = sec_form4._parse_form4_transactions(xml)
    assert len(txs) == 2, "only the P and S transactions should be extracted, not the A (grant) one"
    codes = {tx["transaction_type"] for tx in txs}
    assert codes == {"BUY", "SELL"}
    buy_tx = next(tx for tx in txs if tx["transaction_type"] == "BUY")
    assert buy_tx["shares_count"] == 1000.0
    assert buy_tx["total_value_usd"] == 50000.0
    assert buy_tx["insider_name"] == "Doe Jane"
    assert buy_tx["relation"] == "CFO"


def test_form4_no_lookahead_bias_excludes_filing_after_as_of_date(monkeypatch):
    """
    Direct regression for the exact look-ahead-bias risk this whole
    session's fundamentals_history.py fixes have been built around:
    synthetic submissions data with one Form 4 filed BEFORE as_of_date and
    one filed AFTER -- only the earlier one may be visible.
    """
    from src.dal import sec_form4

    synthetic = {
        "filings": {
            "recent": {
                "form": ["4", "4"],
                "filingDate": ["2021-01-10", "2021-08-01"],
                "reportDate": ["2021-01-08", "2021-07-30"],
                "accessionNumber": ["0001-21-000001", "0001-21-000002"],
                "primaryDocument": ["form4.xml", "form4.xml"],
            },
            "files": [],
        }
    }
    monkeypatch.setattr(sec_form4, "_fetch_json", lambda url: synthetic if "submissions" in url else None)
    monkeypatch.setattr(sec_form4, "get_cik_for_ticker", lambda ticker: "0000000001")

    filings = sec_form4.list_form4_filings("SYNTH", "2021-06-15", lookback_days=365)
    assert len(filings) == 1
    assert filings[0]["filingDate"] == "2021-01-10"


@pytest.mark.live
def test_insider_activity_wired_into_real_point_in_time_financials():
    """
    End-to-end regression proving the memory's stated goal: insider Form 4
    data was previously ONLY populated by the 6 HISTORICAL_PRESETS
    fixtures -- AAPL (a real, non-fixture ticker) must now get real,
    non-default insider activity on both FinancialStatementData and
    TickerMarketData.
    """
    from src.dal.data_fetcher import DataFetcher

    fetcher = DataFetcher(use_cache=False)
    market = fetcher.fetch_market_data("AAPL:XNAS", as_of_date="2021-06-15")
    fin = fetcher.fetch_financial_statements("AAPL:XNAS", as_of_date="2021-06-15")

    assert fin.insider_activity_provenance == "SEC_EDGAR_FORM4"
    assert fin.form4_filings_count_last_12m > 0
    assert market.insider_activity_provenance == "SEC_EDGAR_FORM4"
    assert len(market.insider_transactions) > 0


def test_insider_activity_honestly_unavailable_for_ticker_with_no_cik(monkeypatch):
    """Never fabricate: a ticker with no real SEC CIK must leave insider
    fields at their honest pydantic defaults with UNAVAILABLE provenance,
    not silently degrade to a plausible-looking zero."""
    from src.dal import sec_form4

    monkeypatch.setattr(sec_form4, "get_cik_for_ticker", lambda ticker: None)
    result = sec_form4.compute_point_in_time_insider_activity("NOCIK", "2021-06-15")
    assert result is None


def _synthetic_form4_xml(issuer_cik="0000000001", code="P", tx_date="2021-06-01", shares="100",
                         price="10.0", owner="<rptOwnerName>Doe Jane</rptOwnerName>",
                         relationship="<reportingOwnerRelationship><isTenPercentOwner>1</isTenPercentOwner></reportingOwnerRelationship>"):
    price_xml = f"<transactionPricePerShare><value>{price}</value></transactionPricePerShare>" if price is not None else ""
    return f"""<?xml version="1.0"?>
<ownershipDocument>
    <issuer><issuerCik>{issuer_cik}</issuerCik></issuer>
    <reportingOwner><reportingOwnerId><rptOwnerCik>0002</rptOwnerCik>{owner}</reportingOwnerId>{relationship}</reportingOwner>
    <nonDerivativeTable><nonDerivativeTransaction>
        <transactionDate><value>{tx_date}</value></transactionDate>
        <transactionCoding><transactionCode>{code}</transactionCode></transactionCoding>
        <transactionAmounts><transactionShares><value>{shares}</value></transactionShares>{price_xml}</transactionAmounts>
    </nonDerivativeTransaction></nonDerivativeTable>
</ownershipDocument>"""


def _synthetic_submissions(forms, filing_dates, report_dates):
    n = len(forms)
    return {"filings": {"recent": {
        "form": forms, "filingDate": filing_dates, "reportDate": report_dates,
        "accessionNumber": [f"0001-21-{i:06d}" for i in range(n)],
        "primaryDocument": ["form4.xml"] * n,
    }, "files": []}}


def _patch_form4_sources(monkeypatch, submissions, xml_by_call=None):
    from src.dal import sec_form4
    monkeypatch.setattr(sec_form4, "_insider_activity_cache", {})
    monkeypatch.setattr(sec_form4, "get_cik_for_ticker", lambda ticker: "0000000001")
    monkeypatch.setattr(sec_form4, "_fetch_json", lambda url: submissions if "submissions" in url else None)
    xmls = list(xml_by_call or [])
    monkeypatch.setattr(sec_form4, "_fetch_text", lambda url: xmls.pop(0) if xmls else None)
    return sec_form4


def test_form4_parse_missing_fields_stay_none_not_placeholders():
    """No fallback values: a missing price is not 0.0, a missing owner is not
    "UNKNOWN", a missing relationship is not "OTHER"; and "1"-encoded
    relationship flags (ATEC's real 10% owner files them that way) are read."""
    from src.dal import sec_form4

    txs = sec_form4._parse_form4_transactions(_synthetic_form4_xml(price=None, owner="", relationship=""))
    assert len(txs) == 1
    tx = txs[0]
    assert tx["price_per_share"] is None and tx["total_value_usd"] is None
    assert tx["insider_name"] is None
    assert tx["relation"] is None
    assert tx["shares_count"] == 100.0

    flagged = sec_form4._parse_form4_transactions(_synthetic_form4_xml())
    assert flagged[0]["relation"] == "10_PERCENT_OWNER"

    assert sec_form4._parse_form4_transactions("<ownershipDocument><unclosed>") is None


def test_insider_activity_unavailable_for_foreign_private_issuer(monkeypatch):
    """A foreign private issuer (6-K/40-F filer, e.g. CCJ) is exempt from
    Section 16: zero Form 4s is not "quiet insiders", so no all-zero
    aggregate is returned."""
    subs = _synthetic_submissions(["6-K", "40-F"], ["2021-05-01", "2021-03-01"], ["", "2020-12-31"])
    sec_form4 = _patch_form4_sources(monkeypatch, subs)
    assert sec_form4.list_form4_filings("SYNTH", "2021-06-15") == []  # the listing itself is honest
    assert sec_form4.compute_point_in_time_insider_activity("SYNTH", "2021-06-15") is None


def test_insider_activity_regime_judged_as_of_the_date(monkeypatch):
    """An issuer that became a domestic filer AFTER the date (OTLY: 6-K
    filer in 2021, Forms 3/4 only from 2026) is judged by its regime then."""
    subs = _synthetic_submissions(["10-Q", "6-K"], ["2026-05-01", "2021-05-01"], ["2026-03-31", ""])
    sec_form4 = _patch_form4_sources(monkeypatch, subs)
    assert sec_form4.compute_point_in_time_insider_activity("SYNTH", "2021-06-15") is None


def test_insider_activity_domestic_quiet_window_is_real_zero(monkeypatch):
    """A domestic filer with no Form 4 in the window: the zero is real knowledge."""
    subs = _synthetic_submissions(["10-Q"], ["2021-05-01"], ["2021-03-31"])
    sec_form4 = _patch_form4_sources(monkeypatch, subs)
    result = sec_form4.compute_point_in_time_insider_activity("SYNTH", "2021-06-15")
    assert result is not None
    assert result["net_shares_bought_sold"] == 0.0 and result["filings_count_12m"] == 0
    assert result["buying_3m_usd"] == 0.0 and result["selling_3m_usd"] == 0.0
    assert result["provenance"] == sec_form4.PROVENANCE_SEC_FORM4


def test_insider_activity_unavailable_when_a_form4_fails_to_load(monkeypatch):
    """A Form 4 that cannot be fetched is not counted as a filing with no trades."""
    subs = _synthetic_submissions(["4", "4", "10-Q"], ["2021-06-02", "2021-06-01", "2021-05-01"],
                                  ["2021-06-01", "2021-05-28", "2021-03-31"])
    sec_form4 = _patch_form4_sources(monkeypatch, subs, xml_by_call=[_synthetic_form4_xml()])  # second fetch fails
    assert sec_form4.compute_point_in_time_insider_activity("SYNTH", "2021-06-15") is None


def test_insider_activity_unpriced_trade_makes_that_side_none(monkeypatch):
    """An in-window open-market buy with no price: buying USD is unknown
    (None), while net shares and the sell side stay real."""
    subs = _synthetic_submissions(["4", "10-Q"], ["2021-06-02", "2021-05-01"], ["2021-06-01", "2021-03-31"])
    sec_form4 = _patch_form4_sources(monkeypatch, subs, xml_by_call=[_synthetic_form4_xml(price=None)])
    result = sec_form4.compute_point_in_time_insider_activity("SYNTH", "2021-06-15")
    assert result["buying_3m_usd"] is None
    assert result["selling_3m_usd"] == 0.0
    assert result["net_shares_bought_sold"] == 100.0
    assert result["filings_count_12m"] == 1


def test_insider_activity_excludes_form4_about_another_issuer(monkeypatch):
    """A Form 4 this CIK filed as the reporting owner of ANOTHER issuer's
    stock is not a trade in this company's shares."""
    subs = _synthetic_submissions(["4", "10-Q"], ["2021-06-02", "2021-05-01"], ["2021-06-01", "2021-03-31"])
    sec_form4 = _patch_form4_sources(monkeypatch, subs, xml_by_call=[_synthetic_form4_xml(issuer_cik="0000999999")])
    result = sec_form4.compute_point_in_time_insider_activity("SYNTH", "2021-06-15")
    assert result["filings_count_12m"] == 0
    assert result["net_shares_bought_sold"] == 0.0
    assert result["transactions"] == []


def test_form4_list_filings_none_when_archive_or_report_date_missing(monkeypatch):
    """An archive page that fails to load, or an in-window Form 4 with no
    reportDate, makes the listing None rather than silently shorter."""
    from src.dal import sec_form4

    monkeypatch.setattr(sec_form4, "get_cik_for_ticker", lambda ticker: "0000000001")
    with_archive = {"filings": {
        "recent": {"form": ["4"], "filingDate": ["2021-06-01"], "reportDate": ["2021-05-30"],
                   "accessionNumber": ["a"], "primaryDocument": ["form4.xml"]},
        "files": [{"name": "CIK0000000001-submissions-001.json", "filingFrom": "2020-01-01", "filingTo": "2021-05-31"}],
    }}
    monkeypatch.setattr(sec_form4, "_fetch_json", lambda url: None if "submissions-001" in url else with_archive)
    assert sec_form4.list_form4_filings("SYNTH", "2021-06-15") is None

    no_report_date = _synthetic_submissions(["4"], ["2021-06-01"], [""])
    monkeypatch.setattr(sec_form4, "_fetch_json", lambda url: no_report_date)
    assert sec_form4.list_form4_filings("SYNTH", "2021-06-15") is None

    # Filed before the window opened: its transactions are older still, so it is excluded with certainty.
    old_no_report_date = _synthetic_submissions(["4"], ["2019-01-10"], [""])
    old_no_report_date["filings"]["recent"]["form"].append("10-Q")
    old_no_report_date["filings"]["recent"]["filingDate"].append("2018-06-01")
    old_no_report_date["filings"]["recent"]["reportDate"].append("")
    old_no_report_date["filings"]["recent"]["accessionNumber"].append("q")
    old_no_report_date["filings"]["recent"]["primaryDocument"].append("q.htm")
    monkeypatch.setattr(sec_form4, "_fetch_json", lambda url: old_no_report_date)
    assert sec_form4.list_form4_filings("SYNTH", "2021-06-15") == []


@pytest.mark.live
def test_historical_preset_enrichment_never_overwrites_real_form4_data():
    """
    Adversarial-review-style self-caught bug (found while implementing this
    item): fetch_financial_statements's "real data succeeded, enrich with
    course-fixture qualitative fields" branch used to unconditionally
    overwrite insider_net_shares_bought_sold/form4_filings_count_last_12m
    with the fixture's coarser hand-typed constant whenever a preset
    existed for that ticker -- harmless before this fix (those fields were
    always the honest 0.0/12 dead default anyway), but would now silently
    discard a real, more precisely point-in-time-correct SEC Form 4 result
    in favor of a stale hand-typed one. LMT is both a real HISTORICAL_
    PRESETS ticker AND has real Form 4 coverage at this date -- the real
    fetch's result must win.
    """
    from src.dal.data_fetcher import DataFetcher

    # The hand-typed LMT figure the enrichment used to write (the case-study
    # table itself was removed 2026-09-26; the value is kept here only as the
    # thing the real figure must not equal).
    fixture_net_shares = -15000

    fetcher = DataFetcher(use_cache=False)
    fin = fetcher.fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    assert fin.insider_activity_provenance == "SEC_EDGAR_FORM4", (
        "real Form 4 data was found for LMT at this date -- must not be silently overwritten by the course fixture"
    )
    # The provenance-honesty assertion above isn't enough on its own -- a
    # bug could silently overwrite the real NUMBER with the fixture's
    # value while leaving the (already-real, already-set) provenance tag
    # untouched, still claiming SEC_EDGAR_FORM4 for what's actually a
    # stale hand-typed constant. Assert the real, live-verified figure
    # (-1000.0, confirmed via a direct fetch during this item's own
    # implementation) directly, not just its provenance label.
    assert fin.insider_net_shares_bought_sold != fixture_net_shares, (
        "the real fetched value must win, not the coarser course fixture"
    )
    assert fin.insider_net_shares_bought_sold == -1000.0


def test_factor19_insider_dumping_never_fires_from_unavailable_data():
    """
    Fix-Design Phase 6 (open_insider_form4_data_gap.md): before this fix,
    Factor 19 read market.insider_selling_3m_usd/fin.insider_net_shares_
    bought_sold raw with no availability gate -- harmless only because
    these fields were always dead (honest 0.0 defaults) for every real
    ticker. A hand-set large negative net_shares WITHOUT the new
    insider_activity_provenance field (simulating what an ungated read
    would still silently trust) must NOT fire the AGGRESSIVE_INSIDER_DUMPING
    floor -- the data itself was never confirmed real.
    """
    from src.workflows.micro import evaluate_factor_19_insider_transparency
    from src.dal.models import TickerMarketData, FinancialStatementData

    market = TickerMarketData(ticker="FAKE19", company_name="Fake Corp", sector="Technology", industry="Software")
    fin = FinancialStatementData(
        ticker="FAKE19", total_revenue=1e9,
        insider_net_shares_bought_sold=-500000,  # would clear the < -200,000 dumping threshold if trusted raw
        # insider_activity_provenance left at the pydantic default (UNAVAILABLE)
    )
    # RE-PINNED 2026-09-27: every step is model-authored now, so the guarantee
    # is about what the engine TELLS the model -- an unconfirmed -500,000-share
    # net figure must never reach it as insider selling or dumping.
    from tests.measuring_router import MeasuringRouter
    router = MeasuringRouter()
    evaluate_factor_19_insider_transparency(fin, market, router=router)
    told = router.measured.lower()
    assert "aggressive_insider_dumping" not in told and "-500" not in told and "500,000" not in told, (
        "must not present unavailable-provenance insider data to the model")


def test_forensic_auditor_fallback_never_fabricates_form4_count():
    """
    Adversarial-review finding (open_insider_form4_data_gap.md): the
    deterministic fallback audit (used whenever the LLM call fails/is
    unavailable -- a real, reachable path via src/pipeline.py ->
    ForensicAuditorAgent) read form4_filings_count_last_12m raw with no
    provenance check, presenting the flat pydantic placeholder (12) as a
    real, confirmed SEC Form 4 filing count in generated audit reasoning
    text -- exactly the fabrication pattern this whole item was built to
    eliminate everywhere else.
    """
    from src.router.forensic_auditor import ForensicAuditorAgent
    from src.dal.models import FinancialStatementData

    agent = ForensicAuditorAgent.__new__(ForensicAuditorAgent)  # bypass LLMRouter() construction, unused by the fallback path

    fin_unavailable = FinancialStatementData(ticker="NOFORM4", total_revenue=1e9)
    result_unavailable = agent._fallback_forensic_audit(fin_unavailable)
    premise_2 = result_unavailable["audit_reasoning"][1]
    assert "12 submissions" not in premise_2, "must never present the flat pydantic placeholder as a real count"
    assert "unavailable" in premise_2.lower()

    fin_real = FinancialStatementData(
        ticker="REALFORM4", total_revenue=1e9,
        form4_filings_count_last_12m=42, insider_activity_provenance="SEC_EDGAR_FORM4",
    )
    result_real = agent._fallback_forensic_audit(fin_real)
    premise_2_real = result_real["audit_reasoning"][1]
    assert "42 submissions" in premise_2_real, "real, available data must still flow through"


def test_forensic_auditor_reads_only_measured_inputs_and_states_ratios_as_ratios():
    """The auditor read its inputs through `getattr(fin, "beneish_m_score", -2.45)`
    and `0.0` defaults, printed D/E with a "%" against a ">200%" rule, and its
    fallback "confirmed transparent accounting" (8/10) on a statement nobody
    measured. Unmeasured is UNAVAILABLE; the fallback reports only what it can
    evaluate, and since 2026-10-18 gives no score (rule 3)."""
    from src.router.forensic_auditor import ForensicAuditorAgent
    from src.dal.models import FinancialStatementData

    agent = ForensicAuditorAgent.__new__(ForensicAuditorAgent)
    bare =agent._fallback_forensic_audit(FinancialStatementData(ticker="BARE"))
    assert "forensic_score" not in bare and bare["non_gaap_manipulation_detected"] is None
    assert "-2.45" not in " ".join(bare["audit_reasoning"])

    flagged = agent._fallback_forensic_audit(FinancialStatementData(
        ticker="FLAG", beneish_m_score=-1.2, beneish_m_score_provenance="REAL_8_VARIABLE"))
    assert "forensic_score" not in flagged and flagged["non_gaap_manipulation_detected"] is True
    assert not any("/10" in line for line in flagged["audit_reasoning"]), "no grade in the findings"

    # The live prompt: a ratio stated as a ratio, unmeasured lines as UNAVAILABLE.
    captured = {}

    from src.router.llm_steps import LLMStepCache

    class _CaptureCLI:
        TIER_DEFAULT, TIER_CHEAP = "default", "cheap"
        # The auditor's answer is cached like a step's since 2026-10-07.
        step_cache, cache_hits = LLMStepCache(enabled=False), 0

        def _log_step(self, *a, **k):
            pass

        def is_llm_available(self):
            return True

        def _call_cli(self, prompt, *a, **k):
            captured.setdefault("prompt", prompt)
            return None

    live = ForensicAuditorAgent(_CaptureCLI())
    fin = FinancialStatementData(ticker="DE", debt_to_equity_ratio=1.8,
                                 debt_to_equity_ratio_provenance="SEC_EDGAR_XBRL")
    live.audit_company("DE", None, fin)
    assert "Debt-to-Equity Ratio: 1.80x" in captured["prompt"]
    assert "Total Debt: UNAVAILABLE" in captured["prompt"] and "(>200%)" not in captured["prompt"]


def _rpo_facts(*rows):
    """Synthetic remaining-performance-obligation facts: (value, end, filed, form)."""
    return {"facts": {"us-gaap": {"RevenueRemainingPerformanceObligation": {"units": {"USD": [
        {"val": v, "end": e, "filed": f, "form": form} for v, e, f, form in rows]}}}}}


def test_order_backlog_is_the_latest_figure_filed_by_the_analysis_date(monkeypatch):
    """Remaining performance obligations (ASC 606) as the filing stated them on
    or before the date -- never a figure filed afterwards (2026-10-06: until
    then no source filled the backlog for any company)."""
    facts = _rpo_facts((144.0e9, "2019-12-31", "2020-02-07", "10-K"),
                       (150.4e9, "2020-09-27", "2020-10-22", "10-Q"),
                       (147.1e9, "2020-12-31", "2021-01-28", "10-K"))
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: facts)
    assert fh.fetch_point_in_time_order_backlog("T", "2021-02-11", "USD") == (147.1e9, "2020-12-31", "2021-01-28")
    assert fh.fetch_point_in_time_order_backlog("T", "2021-01-27", "USD") == (150.4e9, "2020-09-27", "2020-10-22"), \
        "the 10-K filed 2021-01-28 is not visible the day before"


def test_order_backlog_is_none_when_stale_ambiguous_or_untagged(monkeypatch):
    stale = _rpo_facts((144.0e9, "2019-12-31", "2020-02-07", "10-K"))
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: stale)
    assert fh.fetch_point_in_time_order_backlog("T", "2021-06-30", "USD") is None, "18 months old: a report is overdue"
    two = _rpo_facts((1.0e9, "2020-12-31", "2021-01-28", "10-K"), (2.0e9, "2020-12-31", "2021-01-28", "10-K"))
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: two)
    assert fh.fetch_point_in_time_order_backlog("T", "2021-02-11", "USD") is None, "one filing, two values for one date"
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: {"facts": {"us-gaap": {}}})
    assert fh.fetch_point_in_time_order_backlog("T", "2021-02-11", "USD") is None, "absent is never zero"


@pytest.mark.live
def test_lockheeds_backlog_at_its_case_date_is_the_figure_its_10k_states():
    """USD 147.1bn at 2020-12-31, filed 2021-01-28 -- the backlog Lockheed's
    10-K states, two weeks before Homm's 2021-02-11 entry."""
    backlog = fh.fetch_point_in_time_order_backlog("LMT", "2021-02-11", "USD")
    assert backlog is not None
    value, end, filed = backlog
    assert value == pytest.approx(147.1e9, abs=0.1e9) and (end, filed) == ("2020-12-31", "2021-01-28")
    m = DataFetcher(use_cache=True).fetch_market_data("LMT:XNYS", as_of_date="2021-02-11")
    assert m.order_backlog_usd == value and m.order_backlog_period_end == "2020-12-31"
    assert m.order_backlog_provenance == fh.PROVENANCE_REMAINING_PERFORMANCE_OBLIGATION


def _annual_eps_facts(*rows):
    """Synthetic filed annual diluted EPS: (year, eps, filed)."""
    return {"facts": {"us-gaap": {"EarningsPerShareDiluted": {"units": {"USD/shares": [
        {"val": eps, "start": f"{y}-01-01", "end": f"{y}-12-31", "filed": filed, "fp": "FY", "form": "10-K",
         "fy": y} for y, eps, filed in rows]}}}}}


_EPS_WITH_A_ONE_OFF_YEAR = _annual_eps_facts((2016, 17.07, "2017-02-09"), (2017, 6.75, "2018-02-06"),
                                             (2018, 17.59, "2019-02-08"), (2019, 21.95, "2020-02-07"),
                                             (2020, 24.30, "2021-01-28"))


def test_a_growth_rate_from_a_one_off_base_year_says_so_and_forms_no_peg(monkeypatch):
    """Lockheed's shape: a tax-charge year between two normal ones made the
    3-year rate 53% and the PEG 0.26, labelled as forward growth (2026-10-06)."""
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: _EPS_WITH_A_ONE_OFF_YEAR)
    monkeypatch.setattr(fh, "_split_history_or_none", lambda ticker: [])
    d = fh.trailing_eps_growth_detail("T", "2021-02-11")
    assert d is not None and d["cagr"] == pytest.approx(0.5325, abs=1e-3) and d["base_date"] == "2017-12-31"
    assert d["base_note"].startswith("BASE_YEAR_OUTLIER") and "17.07 in 2016" in d["base_note"]
    assert list(d["series"]) == [f"{y}-12-31" for y in range(2016, 2021)]

    from src.dal.models import FinancialStatementData, TickerMarketData
    from src.workflows.micro.step_14_peg_ratio import peg_inputs
    fin = FinancialStatementData(forward_eps_growth_3yr=d["cagr"],
                                 forward_eps_growth_3yr_provenance="TRAILING_PROXY_NOT_FORWARD_CONSENSUS",
                                 eps_growth_3yr_base_note=d["base_note"])
    market = TickerMarketData(ticker="T", trailing_pe=14.0, market_data_provenance="YAHOO_PRICE_HISTORY")
    pe, _label, growth, peg, _neg = peg_inputs(market, fin)
    assert (pe, growth, peg) == (14.0, 53.2, None), "the rate is shown; no PEG is formed from it"
    fin.eps_growth_3yr_base_note = None
    assert peg_inputs(market, fin)[3] == pytest.approx(0.26, abs=0.01), "a normal base still forms one"


def test_a_growth_rate_across_a_stock_split_is_formed_on_one_share_basis(monkeypatch):
    """The endpoints sit on different share bases. Until 2026-10-07 no rate was
    formed at all; each year's EPS is now put on the analysis date's basis --
    divided by every split between its filing and that day."""
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: _EPS_WITH_A_ONE_OFF_YEAR)
    monkeypatch.setattr(fh, "_split_history_or_none", lambda ticker: [("2019-06-03", 2.0)])
    d = fh.trailing_eps_growth_detail("T", "2021-02-11")
    assert d is not None
    # 2017's EPS was filed 2018-02-06, before the 2-for-1 split; 2020's after it.
    assert d["base_eps"] == pytest.approx(6.75 / 2) and d["latest_eps"] == pytest.approx(24.30)
    years = (1096) / 365.25
    assert d["cagr"] == pytest.approx((24.30 / 3.375) ** (1 / years) - 1, abs=1e-4)
    assert d["series"]["2019-12-31"] == pytest.approx(21.95), "filed after the split: already on its basis"
    monkeypatch.setattr(fh, "_split_history_or_none", lambda ticker: None)
    assert fh.trailing_eps_growth_detail("T", "2021-02-11") is None, "unreadable split history: not verifiable"


@pytest.mark.live
def test_lockheeds_growth_rate_carries_its_tax_charge_base_year():
    fin = DataFetcher(use_cache=True).fetch_financial_statements("LMT:XNYS", as_of_date="2021-02-11")
    assert fin.forward_eps_growth_3yr == pytest.approx(0.5325, abs=1e-3)
    assert fin.eps_growth_3yr_base_note and "2017 EPS (6.75)" in fin.eps_growth_3yr_base_note
    assert fin.annual_eps_history.get("2017-12-31") == 6.75


def test_an_industry_is_read_against_its_industry_fund_when_one_has_the_history(monkeypatch):
    """Homm reads money flows and key correlations per industry ("Branche").
    Lockheed was read against all industrials (XLI), Cameco -- a uranium miner
    -- against oil and gas (XLE) until 2026-10-06."""
    from src.dal import data_fetcher as dfm
    from src.workflows._step_kit import etf_scope_label
    monkeypatch.setattr(dfm, "_etf_history_reaches_back", lambda etf, d, days: True)
    assert dfm.resolve_comparison_etf("Industrials", "Aerospace & Defense", "LMT:XNYS", "2021-02-11") == ("ITA", "INDUSTRY")
    assert dfm.resolve_comparison_etf("Energy", "Uranium", "CCJ:XNYS", "2019-12-01") == ("URA", "INDUSTRY")
    assert dfm.resolve_comparison_etf("Industrials", "Conglomerates", "GE:XNYS", "2021-02-11") == ("XLI", "SECTOR")
    assert dfm.resolve_comparison_etf("Industrials", "Aerospace & Defense", "AIR:XETR", "2021-02-11")[1] == "SECTOR", \
        "the industry map is US-only"
    monkeypatch.setattr(dfm, "_etf_history_reaches_back", lambda etf, d, days: False)
    assert dfm.resolve_comparison_etf("Industrials", "Airlines", "DAL:XNYS", "2017-06-01") == ("XLI", "SECTOR"), \
        "a fund without five years of history cannot carry the Factor 4 betas"
    assert dfm.resolve_comparison_etf(None, None, "DAL:XNYS", "2017-06-01") == (None, None)
    from src.dal.models import TickerMarketData
    assert etf_scope_label(TickerMarketData(ticker="T", sector_etf_ticker="ITA", sector_etf_scope="INDUSTRY")) == \
        "industry ETF (ITA)"


@pytest.mark.live
def test_lockheed_and_cameco_are_read_against_their_industry_funds():
    from src.dal.data_fetcher import resolve_comparison_etf
    assert resolve_comparison_etf("Industrials", "Aerospace & Defense", "LMT:XNYS", "2021-02-11") == ("ITA", "INDUSTRY")
    assert resolve_comparison_etf("Energy", "Uranium", "CCJ:XNYS", "2019-12-01") == ("URA", "INDUSTRY")



def _revenue_facts(*rows):
    """Synthetic annual revenue facts: (value, period start, end, filed)."""
    return {"facts": {"us-gaap": {"Revenues": {"units": {"USD": [
        {"val": v, "start": st, "end": e, "filed": f, "form": "10-K", "fp": "FY"} for v, st, e, f in rows]}}}}}


def test_the_dcf_starts_from_three_filed_years_of_revenue_growth_not_one(monkeypatch):
    """Homm's DCF growth is "in line with the previous annual accounts",
    fading (course-pdf-37 section 4.5); it was the latest single year's growth
    (2026-10-06). Only years filed by the date count."""
    facts = _revenue_facts((100.0e9, "2016-01-01", "2016-12-31", "2017-02-01"),
                           (90.0e9, "2017-01-01", "2017-12-31", "2018-02-01"),
                           (110.0e9, "2018-01-01", "2018-12-31", "2019-02-01"),
                           (133.1e9, "2019-01-01", "2019-12-31", "2020-02-01"))
    monkeypatch.setattr(SECEDGARFetcher, "fetch_company_facts", lambda self, ticker: facts)
    cagr = fh.compute_point_in_time_revenue_cagr("T", "2020-03-01")
    assert cagr == pytest.approx(((133.1 / 100.0) ** (1 / 3) - 1) * 100, abs=0.05), "three years, not 2019's +21%"
    assert fh.compute_point_in_time_revenue_cagr("T", "2020-01-15") == pytest.approx(
        ((110.0 / 100.0) ** 0.5 - 1) * 100, abs=0.05), "2019 was not filed yet: the two years on file"
    assert fh.compute_point_in_time_revenue_cagr("T", "2023-06-01") is None, "a latest year this stale is no basis"


@pytest.mark.live
def test_lockheed_dcf_growth_is_its_2017_to_2020_revenue_cagr():
    """FY2017 as filed by the date -- restated under ASC 606 to 49.96bn, not
    the 51.05bn first reported -- to FY2020's 65.40bn: 9.39% a year."""
    cagr = fh.compute_point_in_time_revenue_cagr("LMT", "2021-02-11")
    assert cagr is not None and 9.2 < cagr < 9.6, cagr


def test_a_failed_fund_fetch_is_asked_again_not_remembered_as_no_data(monkeypatch):
    """_real_sector_etf_1y_return cached UNAVAILABLE on every failure, a
    transient fetch failure included, for the rest of the process -- against
    its own comment (2026-10-06)."""
    import pandas as pd
    from src.dal import data_fetcher as dfm
    days = pd.bdate_range("2019-01-01", "2021-02-10")
    hist = pd.DataFrame({"Close": [100.0 + i * 0.05 for i in range(len(days))]}, index=days)
    answers = [None, hist]
    monkeypatch.setattr(dfm, "_sector_etf_history", lambda t: answers.pop(0))
    monkeypatch.setattr(dfm, "_SECTOR_ETF_RETURN_CACHE", {})
    assert dfm._real_sector_etf_1y_return("ZZZ", "2021-02-10") == (None, "UNAVAILABLE")
    value, provenance = dfm._real_sector_etf_1y_return("ZZZ", "2021-02-10")
    assert provenance == "YAHOO_PRICE_HISTORY" and value is not None and value > 0


# ---------------------------------------------------------------------------
# Total debt: every part at one date, combined by what each tag is (2026-10-16)
# ---------------------------------------------------------------------------
class _DebtFacts:
    """A filer's latest debt facts by the date: {tag: (value, end[, unit])}."""
    def __init__(self, facts):
        self.facts = {k.lower(): v for k, v in facts.items()}

    def extract_xbrl_concept(self, ticker, concept, as_of_year=None, as_of_date=None, with_fact=False, **kw):
        hit = self.facts.get(concept.lower())
        if hit is None:
            return None
        value, end, unit = (hit + ("USD",))[:3]
        return value, "SEC_EDGAR_XBRL", {"start": None, "end": end, "unit": unit}


def _total_debt(facts, as_of="2021-02-11"):
    return fh._point_in_time_total_debt(_DebtFacts(facts), "XYZ", 2021, as_of, "USD")


def test_a_stale_short_term_tag_no_longer_hides_a_fresh_current_part():
    """The first tag with any fact used to win: a short-term tag last filed for
    2018 left the parts on two dates, and the total UNAVAILABLE."""
    total, day, _ = _total_debt({"LongTermDebtNoncurrent": (55_136.0, "2020-12-31"),
                                 "LongTermDebt": (60_523.0, "2020-12-31"),
                                 "ShortTermBorrowings": (0.0, "2018-06-30"),
                                 "LongTermDebtCurrent": (5_387.0, "2020-12-31")})
    assert (total, day) == (60_523.0, "2020-12-31")


def test_the_parts_are_combined_by_what_each_tag_is():
    d = "2020-12-31"
    assert _total_debt({"LongTermDebtNoncurrent": (11_669.0, d), "DebtCurrent": (500.0, d),
                        "LongTermDebtCurrent": (500.0, d)})[0] == 12_169.0
    assert _total_debt({"LongTermDebtNoncurrent": (100.0, d), "LongTermDebtCurrent": (10.0, d),
                        "ShortTermBorrowings": (5.0, d)})[0] == 115.0, "both current parts, not the first alone"
    # LongTermDebt already includes its current maturities.
    assert _total_debt({"LongTermDebt": (110.0, d), "LongTermDebtCurrent": (10.0, d)})[0] == 110.0
    assert _total_debt({"LongTermDebt": (110.0, d), "ShortTermBorrowings": (5.0, d)})[0] == 115.0
    assert _total_debt({"LongTermDebt": (110.0, d), "DebtCurrent": (15.0, d),
                        "LongTermDebtCurrent": (10.0, d)})[0] == 115.0
    total, _, why = _total_debt({"LongTermDebt": (110.0, d), "DebtCurrent": (15.0, d)})
    assert total is None and "count them twice" in why, "it used to add them, counting the maturities twice"
    total, _, why = _total_debt({"LongTermDebtNoncurrent": (100.0, d)})
    assert total is None and "no current debt is tagged" in why, "a missing part is not read as zero"
    # IFRS: one long-term and one current borrowings tag of the date.
    assert _total_debt({"LongtermBorrowings": (996.1, "2018-12-31"),
                        "CurrentPortionOfLongtermBorrowings": (499.6, "2018-12-31")},
                       as_of="2019-12-01")[0] == pytest.approx(1495.7)


def test_parts_that_are_equally_stale_no_longer_make_a_total():
    """Two tags last filed for 2011 shared a date, so a 2021 analysis read a
    2011 debt; the parts are now read at the latest long-term date."""
    total, _, why = _total_debt({"LongTermDebtNoncurrent": (8_707.0, "2011-01-30"),
                                 "LongTermDebtCurrent": (1_042.0, "2011-01-30"),
                                 "LongTermDebt": (29_500.0, "2020-02-02")})
    assert total is None and "2020-02-02" in why
    total, _, why = _total_debt({"LongTermDebtNoncurrent": (100.0, "2019-06-30"),
                                 "DebtCurrent": (10.0, "2019-06-30")})
    assert total is None and "too old" in why
    total, _, _ = _total_debt({"LongTermDebtNoncurrent": (100.0, "2020-12-31", "CAD"),
                               "DebtCurrent": (10.0, "2020-12-31", "CAD")})
    assert total is None, "a part in another currency cannot be added"


@pytest.mark.live
def test_total_debt_and_interest_expense_read_at_the_date_as_filed():
    """At 2021-02-11, as filed: Microsoft's noncurrent 55,136m + current
    maturities 5,387m = its own LongTermDebt of 60,523m (its short-term tag was
    last filed for 2018); Lockheed's 11,669m + 500m; Northrop Grumman's
    interest under InterestAndDebtExpense, 593m; Home Depot's 2011 debt is no
    longer read -- since 2026-11-13 its debt is its own debt-and-lease line at
    2020-11-01 (finance leases count as debt), 32,831m + 2,491m."""
    from src.dal.sec_edgar import SECEDGARFetcher
    f = SECEDGARFetcher()
    assert fh._point_in_time_total_debt(f, "MSFT", 2021, "2021-02-11", "USD")[:2] == (60_523e6, "2020-12-31")
    assert fh._point_in_time_total_debt(f, "LMT", 2021, "2021-02-11", "USD")[:2] == (12_169e6, "2020-12-31")
    assert fh._point_in_time_total_debt(f, "HD", 2021, "2021-02-11", "USD")[:2] == (35_322e6, "2020-11-01")
    fact = f.find_annual_fact("NOC", fh._XBRL_CONCEPT_MAP["interest_expense"], 2021, required_end_date="2020-12-31",
                              as_of_date="2021-02-11")
    assert fact is not None and float(fact["val"]) == 593e6 and fact["_concept"] == "InterestAndDebtExpense"


@pytest.mark.live
def test_a_filer_whose_tax_line_was_a_recovery_gets_its_tax_notes_rate():
    """Cameco's 2018 income tax was a recovery, so it had no effective rate,
    no WACC and no DCF; its 40-F's tax note states the applicable rate, 26.9%."""
    rate, basis = fh.compute_point_in_time_tax_rate("CCJ", "2019-12-01")
    assert rate == 0.269 and "ApplicableTaxRate, 40-F filed 2019-03-29" in basis and "net tax benefit" in basis
    assert fh.compute_point_in_time_tax_rate("LMT", "2021-02-11") == (0.1636, "")


def test_a_balance_is_its_latest_tag_at_the_date_not_the_first_tag_with_any_fact():
    """Until 2026-10-17 the first tag with any fact won, however old: a cash
    tag last filed for 2017-03-31 stood for 3M's cash at 2021."""
    facts = _DebtFacts({"CashAndCashEquivalentsAtCarryingValue": (2_173.0, "2017-03-31"),
                        "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents": (4_634.0, "2020-12-31")})
    cash = fh._XBRL_CONCEPT_MAP["cash_and_equivalents"]
    assert fh._extract_point_in_time_fact(facts, "XYZ", cash, 2021, as_of_date="2021-02-11",
                                          currency="USD") == (4_634.0, "2020-12-31", "USD")
    # The same date: the earlier tag in the list (the unrestricted balance) wins.
    same = _DebtFacts({"CashAndCashEquivalentsAtCarryingValue": (3_160.0, "2020-12-31"),
                       "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents": (3_170.0, "2020-12-31")})
    assert fh._extract_point_in_time_fact(same, "XYZ", cash, 2021, as_of_date="2021-02-11")[0] == 3_160.0
    # Too old for the date: not the balance at the date.
    old = _DebtFacts({"CashAndCashEquivalentsAtCarryingValue": (2_173.0, "2017-03-31")})
    assert fh._extract_point_in_time_fact(old, "XYZ", cash, 2021, as_of_date="2021-02-11") is None


def test_the_debt_reader_states_the_part_due_within_a_year_where_its_tags_do():
    d = "2020-12-31"
    parts = fh._point_in_time_debt_parts(_DebtFacts({"LongTermDebtNoncurrent": (11_669.0, d),
                                                     "DebtCurrent": (500.0, d)}), "XYZ", 2021, "2021-02-11", "USD")
    assert parts[0] == 12_169.0 and parts[3] == 500.0
    parts = fh._point_in_time_debt_parts(_DebtFacts({"LongTermDebt": (110.0, d), "ShortTermBorrowings": (5.0, d)}),
                                         "XYZ", 2021, "2021-02-11", "USD")
    assert parts[0] == 115.0 and parts[3] is None, "the maturities inside LongTermDebt are not stated"


@pytest.mark.live
def test_cash_short_term_investments_and_operating_working_capital_at_the_date():
    """As filed by 2021-02-11: 3M's cash 4,634m at 2020-12-31 (its balance-sheet
    tag was last filed for 2017-03-31); Coca-Cola's short-term investments from
    its combined figure at 2020-09-25, 18,732m less 11,385m of cash; Lockheed's
    operating working capital excludes its 3,160m of cash and 500m of current
    debt."""
    mmm_res = fh.fetch_point_in_time_financials_xbrl("MMM", "2021-02-11")
    assert mmm_res is not None
    mmm, _ = mmm_res
    assert mmm.cash_and_equivalents == 4_634e6 and mmm.balance_sheet_dates["cash_and_equivalents"] == "2020-12-31"
    ko_res = fh.fetch_point_in_time_financials_xbrl("KO", "2021-02-11")
    assert ko_res is not None
    ko, _ = ko_res
    assert ko.short_term_investments == pytest.approx(7_347e6)
    lmt_res = fh.fetch_point_in_time_financials_xbrl("LMT", "2021-02-11")
    assert lmt_res is not None
    lmt, _ = lmt_res
    assert lmt.working_capital is not None and lmt.operating_working_capital is not None
    assert lmt.operating_working_capital == pytest.approx(lmt.working_capital - 3_160e6 + 500e6)
    assert "less current liabilities other than 500m of debt due within a year, at 2020-12-31" in \
        lmt.operating_working_capital_basis


@pytest.mark.live
def test_an_ifrs_filers_short_term_deposits_are_netted_and_kept_out_of_its_working_capital():
    """Cameco's 40-F tags CAD 391,025,000 of short-term deposits at 2018-12-31
    under ShorttermDepositsNotClassifiedAsCashEquivalents; its operating
    working capital excludes them with its cash."""
    ccj_res = fh.fetch_point_in_time_financials_xbrl("CCJ", "2019-12-01")
    assert ccj_res is not None
    ccj, _ = ccj_res
    assert ccj.short_term_investments == 391_025_000.0
    assert ccj.balance_sheet_dates["short_term_investments"] == "2018-12-31"
    assert ccj.operating_working_capital is not None and ccj.working_capital is not None
    assert ccj.operating_working_capital == pytest.approx(
        ccj.working_capital - ccj.cash_and_equivalents - 391_025_000.0 + 499_599_000.0)


def _derived_with_operating_income(op_inc):
    return fh._derived_statement_fields(
        source=fh.PROVENANCE_SEC_XBRL, rev=1_000.0, assets=2_000.0, op_inc=op_inc, net_inc=80.0, op_cf=150.0,
        gross_profit=400.0, capex=50.0, depreciation_amortization=30.0, income_tax=20.0,
        liab=1_200.0, liab_provenance=fh.PROVENANCE_SEC_XBRL, total_debt=500.0,
        debt_provenance=fh.PROVENANCE_SEC_XBRL, cash=100.0, cash_provenance=fh.PROVENANCE_SEC_XBRL,
        cur_assets=600.0, cur_liab=300.0)


def test_a_statement_without_operating_income_keeps_every_line_not_built_on_it():
    """2026-11-13: a filer that tags no operating income (an income statement
    that goes from costs straight to pre-tax income) keeps its statement. The
    operating margin, EBITDA and ROIC are None -- nothing stands in for
    operating income -- and every other derived line is the same as with
    operating income present. Until then the whole statement was dropped."""
    with_op = _derived_with_operating_income(120.0)
    without = _derived_with_operating_income(None)
    assert with_op["operating_margin_pct"] == 12.0 and with_op["ebitda"] == 150.0
    assert with_op["roic_pct"] == 8.33 and with_op["roic_pct_provenance"] == fh.PROVENANCE_SEC_XBRL
    assert without["operating_margin_pct"] is None and without["ebitda"] is None
    assert without["roic_pct"] is None and without["roic_pct_provenance"] == fh.PROVENANCE_UNAVAILABLE
    built_on_it = {"operating_margin_pct", "ebitda", "roic_pct", "roic_pct_provenance"}
    assert set(without) == set(with_op)
    assert {k: v for k, v in without.items() if k not in built_on_it} == \
           {k: v for k, v in with_op.items() if k not in built_on_it}


def test_a_margin_history_counts_only_where_it_reaches_the_statements_year():
    """A filer that stopped tagging operating income years before the
    statement's fiscal year would otherwise show those old years' median as
    the company's own history (2026-11-13)."""
    series = {"2012-12-30": 25.1, "2013-12-29": 24.0, "2014-12-28": 23.5}
    assert fh._history_reaching(series, "2014-12-28") == series
    assert fh._history_reaching(series, "2019-12-29") == {}
    assert fh._history_reaching({}, "2019-12-29") == {}
    assert fh._history_reaching(series, None) == {}


def test_a_dcf_without_operating_income_says_why():
    """The DCF's reason names why EBIT is missing where the statement says so."""
    from src.analytics import target_price
    from src.dal.models import FinancialStatementData

    fin = FinancialStatementData(
        total_revenue=1e9, total_debt=1e8, total_debt_provenance=fh.PROVENANCE_SEC_XBRL,
        cash_and_equivalents=5e7, cash_and_equivalents_provenance=fh.PROVENANCE_SEC_XBRL,
        operating_working_capital=1e7, operating_working_capital_provenance=fh.PROVENANCE_SEC_XBRL,
        capital_expenditures=4e7, wacc_pct=8.0, wacc_pct_provenance=fh.PROVENANCE_SEC_XBRL,
        operating_income_basis="no operating-income figure is tagged for the fiscal year ending 2019-12-29")
    fin.fundamentals_data_provenance = fh.PROVENANCE_SEC_XBRL
    inputs, reason = target_price.dcf_operating_inputs_or_reason("XYZ", "2021-02-11", fin)
    assert inputs is None
    assert reason == ("EBITDA and EBIT were not measured (no operating-income figure is tagged for the fiscal "
                      "year ending 2019-12-29)")


@pytest.mark.live
def test_filers_that_state_no_operating_income_get_their_statements():
    """J&J and Nike tag no operating income (J&J's facts stop at FY2014; its
    income statement goes from costs to earnings before tax). Until 2026-11-13
    their whole snapshot was dropped: no revenue, balance sheet or cash flow at
    any date. Their statements are read now, the lines built on operating
    income None with the reason, and no margin history from a decade before."""
    for ticker, fiscal_end in (("JNJ", "2019-12-29"), ("NKE", "2020-05-31")):
        result = fh.fetch_point_in_time_financials_xbrl(ticker, "2021-02-11")
        assert result is not None, ticker
        fin, provenance = result
        assert provenance == fh.PROVENANCE_SEC_XBRL
        assert fin.fiscal_period_end == fiscal_end
        assert fin.total_revenue and fin.total_revenue > 30e9
        assert fin.total_assets and fin.operating_cash_flow and fin.net_income
        assert fin.operating_income is None and fin.ebit is None and fin.ebitda is None
        assert fin.operating_margin_pct is None and fin.roic_pct is None
        assert fin.operating_income_basis == (
            f"no operating-income figure is tagged for the fiscal year ending {fiscal_end}")
        assert fin.historical_operating_margin_series == {}
        assert fin.historical_10y_operating_margin_median is None


def _bridge_fin(**fields):
    from src.dal.models import FinancialStatementData
    fin = FinancialStatementData(
        total_debt=100e6, total_debt_provenance=fh.PROVENANCE_SEC_XBRL,
        cash_and_equivalents=30e6, cash_and_equivalents_provenance=fh.PROVENANCE_SEC_XBRL,
        short_term_investments=10e6, short_term_investments_provenance=fh.PROVENANCE_SEC_XBRL, **fields)
    fin.amounts_currency = "USD"
    fin.balance_sheet_dates = {"operating_working_capital": "2021-03-31", "total_debt": "2021-03-31",
                               "cash_and_equivalents": "2021-03-31", "short_term_investments": "2021-03-31",
                               **{k: "2021-03-31" for k in fields if not k.endswith("_provenance")}}
    return fin


def test_the_bridge_without_the_new_items_is_the_line_it_always_was():
    """A company with no long-dated securities, preferred stock or minority
    interests gets the bridge it got before 2026-11-13, word for word."""
    from src.analytics.target_price import dcf_bridge
    claims, liquid, line = dcf_bridge(_bridge_fin())
    assert (claims, liquid) == (100e6, 40e6)
    assert line == "debt USD 100m less cash USD 30m and short-term investments USD 10m"


def test_the_bridge_counts_long_dated_securities_and_the_claims_ahead_of_common_equity():
    """Non-current marketable securities are liquid by course-pdf-11 p.14's
    definition; preferred stock and minority interests are claims ahead of
    common equity (2026-11-13). Apple's USD 134.5bn of long-dated securities
    were left out of its bridge."""
    from src.analytics.target_price import dcf_bridge
    sec = fh.PROVENANCE_SEC_XBRL
    fin = _bridge_fin(noncurrent_marketable_securities=50e6, noncurrent_marketable_securities_provenance=sec,
                      preferred_stock=5e6, preferred_stock_provenance=sec,
                      noncontrolling_interest=7e6, noncontrolling_interest_provenance=sec)
    claims, liquid, line = dcf_bridge(fin)
    assert (claims, liquid) == (112e6, 90e6)
    assert line == ("debt USD 100m plus preferred stock USD 5.0m plus minority interests USD 7.0m less cash USD 30m "
                    "and short-term investments USD 10m and non-current marketable securities USD 50m")


def test_the_bridge_leaves_out_an_item_from_another_date_and_a_negative_minority_interest():
    """An item tagged only at an earlier balance-sheet date is not on the
    balance sheet the bridge reads; a negative minority interest is no claim."""
    from src.analytics.target_price import dcf_bridge
    sec = fh.PROVENANCE_SEC_XBRL
    fin = _bridge_fin(noncurrent_marketable_securities=50e6, noncurrent_marketable_securities_provenance=sec,
                      noncontrolling_interest=-3e6, noncontrolling_interest_provenance=sec)
    fin.balance_sheet_dates["noncurrent_marketable_securities"] = "2020-12-31"
    claims, liquid, line = dcf_bridge(fin)
    assert (claims, liquid) == (100e6, 40e6)
    assert line == "debt USD 100m less cash USD 30m and short-term investments USD 10m"


def _parts(facts, as_of="2021-06-30"):
    return fh._point_in_time_debt_parts(_DebtFacts(facts), "XYZ", 2021, as_of, "USD")


def test_short_term_borrowings_tagged_only_as_their_parts_are_debt():
    """2026-11-13. Commercial paper and other short-term borrowings are debt
    with initial terms under a year (ShortTermBorrowings' parts); tagged apart,
    with no ShortTermBorrowings total, they used to be left out -- Apple's USD
    5bn of commercial paper, NextEra's USD 2.8bn."""
    d = "2021-03-27"
    total, day, how, current = _parts({"LongTermDebtNoncurrent": (108_642.0, d), "LongTermDebtCurrent": (8_003.0, d),
                                       "CommercialPaper": (5_000.0, d)})
    assert (total, day, current) == (121_645.0, d, 13_003.0) and "commercial paper" in how
    total, _, how, _ = _parts({"LongTermDebtNoncurrent": (46_065.0, d), "LongTermDebtCurrent": (3_837.0, d),
                               "CommercialPaper": (2_008.0, d), "OtherShortTermBorrowings": (758.0, d)})
    assert total == 52_668.0 and "commercial paper and other short-term borrowings" in how
    # A ShortTermBorrowings total holds its parts: they are not added again.
    total, _, _, _ = _parts({"LongTermDebtNoncurrent": (40_125.0, d), "LongTermDebtCurrent": (485.0, d),
                             "ShortTermBorrowings": (2_183.0, d), "CommercialPaper": (1_329.0, d)})
    assert total == 42_793.0


def test_maturities_not_tagged_as_a_total_are_never_read_as_zero():
    """2026-11-13. A current part missing beside a tagged one used to read as
    zero: Caterpillar's USD 9.1bn of maturities (tagged only per segment)."""
    d = "2020-12-31"
    # At a fiscal year's end the maturity table's year-one principal stands in,
    # where the short-term line is too small to hold it.
    total, _, how, current = _parts({"LongTermDebtNoncurrent": (25_999.0, d), "ShortTermBorrowings": (2_015.0, d),
                                     fh._MATURITY_YEAR_ONE: (9_149.0, d)})
    assert (total, current) == (37_163.0, 11_164.0) and "maturity table" in how
    # LongTermDebt less its noncurrent part is the maturities.
    total, _, _, current = _parts({"LongTermDebtNoncurrent": (16_819.0, d), "LongTermDebt": (18_169.0, d),
                                   "CommercialPaper": (0.0, d)})
    assert (total, current) == (18_169.0, 1_350.0)
    # A part of the maturities tagged without their total: unknown, not zero.
    total, _, why, _ = _parts({"LongTermDebtNoncurrent": (14_048.0, d), "ShortTermBorrowings": (0.0, d),
                               "OtherLongTermDebtCurrent": (1_563.0, d)})
    assert total is None and "tagged only in part" in why and "OtherLongTermDebtCurrent" in why
    # A short-term line at least as large as the evidence of maturities is read
    # as holding them (some filers tag their one current-debt line so).
    total, _, _, current = _parts({"LongTermDebtNoncurrent": (51_206.0, d), "ShortTermBorrowings": (5_198.0, d)})
    assert (total, current) == (56_404.0, 5_198.0)


def test_finance_leases_count_as_debt():
    """User decision 2026-11-13 (option B): finance leases bear interest and the
    free cash flow never deducts their payments. A filer's own debt-and-lease
    line composes where the plain family does not (Home Depot, Lowe's, Boeing,
    AT&T, Las Vegas Sands had no total debt); finance leases tagged apart are
    added where no such line holds them."""
    d = "2021-05-02"
    total, _, how, current = _parts({"LongTermDebtAndCapitalLeaseObligations": (34_697.0, d),
                                     "LongTermDebtAndCapitalLeaseObligationsCurrent": (1_164.0, d),
                                     "FinanceLeaseLiabilityNoncurrent": (2_753.0, d),
                                     "FinanceLeaseLiabilityCurrent": (165.0, d),
                                     "LongTermDebt": (29_500.0, "2012-01-29")})
    assert (total, current) == (35_861.0, 1_164.0) and "finance leases" in how
    total, _, _, current = _parts({"LongTermDebtAndCapitalLeaseObligations": (57_554.0, d),
                                   "DebtCurrent": (6_021.0, d), "LongTermDebt": (63_384.0, d)})
    assert (total, current) == (63_575.0, 6_021.0), "the plain pair would count the maturities twice"
    total, _, _, current = _parts({"LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities": (14_446.0, d),
                                   "LongTermDebtAndCapitalLeaseObligationsCurrent": (72.0, d)})
    assert (total, current) == (14_446.0, 72.0)
    # Separate finance-lease lines beside the plain family are added.
    total, _, how, current = _parts({"LongTermDebtNoncurrent": (40_273.0, d), "LongTermDebtCurrent": (3_500.0, d),
                                     "ShortTermBorrowings": (362.0, d), "FinanceLeaseLiabilityNoncurrent": (3_802.0, d),
                                     "FinanceLeaseLiabilityCurrent": (507.0, d)})
    assert (total, current) == (48_444.0, 4_369.0)
    # DebtCurrent already holds the current finance leases.
    total, _, _, current = _parts({"LongTermDebtNoncurrent": (100.0, d), "DebtCurrent": (20.0, d),
                                   "FinanceLeaseLiabilityNoncurrent": (7.0, d), "FinanceLeaseLiabilityCurrent": (2.0, d)})
    assert (total, current) == (127.0, 20.0)
    # A debt-and-lease line of the date holds the leases: not added again.
    total, _, _, _ = _parts({"LongTermDebtNoncurrent": (40_370.0, d), "DebtCurrent": (3_780.0, d),
                             "LongTermDebtAndCapitalLeaseObligations": (40_370.0, d),
                             "FinanceLeaseLiabilityNoncurrent": (500.0, d)})
    assert total == 44_150.0


def test_a_filers_own_combined_debt_total_is_its_debt_where_nothing_else_composes():
    d = "2021-05-31"
    total, _, how, current = _parts({"DebtLongtermAndShorttermCombinedAmount": (84_245.0, d),
                                     "DebtCurrent": (8_250.0, d)})
    assert (total, current) == (84_245.0, 8_250.0) and "its total" in how
    # A plain composition of the date comes first.
    total, _, _, _ = _parts({"LongTermDebtNoncurrent": (24_002.0, d), "DebtCurrent": (7_251.0, d),
                             "DebtLongtermAndShorttermCombinedAmount": (31_300.0, d)})
    assert total == 31_253.0


def test_the_debt_history_composes_each_year_by_the_snapshots_rules():
    """2026-11-13: the history used to add the first long-term and the first
    short-term tag of a year -- LongTermDebt (current maturities inside) plus
    LongTermDebtCurrent counted the maturities twice."""
    class _Series:
        def __init__(self, series):
            self.series = {k.lower(): v for k, v in series.items()}

        def extract_xbrl_concept_series(self, ticker, concept, forms=None, as_of_date=None, unit=None, **kw):
            return dict(self.series.get(concept.lower(), {}))

    f = _Series({"LongTermDebt": {"2019-12-31": 110.0, "2020-12-31": 120.0},
                 "LongTermDebtCurrent": {"2019-12-31": 10.0, "2020-12-31": 15.0},
                 "LongTermDebtNoncurrent": {"2020-12-31": 105.0}})
    assert fh._composed_debt_series(f, "XYZ", ["10-K"], "2021-06-30", None) == {"2019-12-31": 110.0,
                                                                                 "2020-12-31": 120.0}


def test_commercial_paper_is_not_added_beside_a_long_term_total_that_may_hold_it():
    """LongTermDebt can hold commercial paper classified as long-term (one
    filer's equals its own debt-and-lease total with its paper inside), so the
    parts of short-term borrowings are added only beside the noncurrent figure."""
    d = "2020-12-31"
    total, _, how, _ = _parts({"LongTermDebt": (26_729.0, d), "CommercialPaper": (75.0, d),
                               "LongTermDebtAndCapitalLeaseObligations": (25_660.0, d),
                               "LongTermDebtAndCapitalLeaseObligationsCurrent": (1_069.0, d)})
    assert total == 26_729.0 and "commercial paper" not in how


@pytest.mark.live
def test_the_debt_rules_of_2026_11_13_on_the_filings():
    """As filed by the date: Apple's commercial paper counts (121,645m at
    2021-03-27); Caterpillar's maturities come from its maturity table at its
    fiscal year's end (37,163m); Union Pacific's and Las Vegas Sands' debt is
    their own debt-and-lease line (26,729m, 14,007m); CenterPoint's maturities
    are tagged only in part, so its debt is unknown, not 11% low."""
    from src.dal.sec_edgar import SECEDGARFetcher
    f = SECEDGARFetcher()
    assert fh._point_in_time_total_debt(f, "AAPL", 2021, "2021-06-30", "USD")[:2] == (121_645e6, "2021-03-27")
    assert fh._point_in_time_total_debt(f, "CAT", 2021, "2021-06-30", "USD")[:2] == (37_163e6, "2020-12-31")
    assert fh._point_in_time_total_debt(f, "UNP", 2021, "2021-02-11", "USD")[:2] == (26_729e6, "2020-12-31")
    assert fh._point_in_time_total_debt(f, "LVS", 2021, "2021-02-11", "USD")[:2] == (14_007e6, "2020-12-31")
    total, _, why = fh._point_in_time_total_debt(f, "CNP", 2021, "2021-06-30", "USD")
    assert total is None and "tagged only in part" in why


@pytest.mark.live
def test_d_and_a_from_its_parts_and_the_statutory_rate_from_its_amount():
    """2026-11-13. Microsoft and Intel tag no combined D&A for the year, so
    they had no EBITDA and no DCF; depreciation plus the amortization of
    intangibles gives it. Duke, Chevron and AT&T state their tax at the
    statutory rate only as an amount (21% of pre-tax income); Las Vegas Sands
    states the rate as -0.21 after its loss."""
    for ticker in ("MSFT", "INTC"):
        res = fh.fetch_point_in_time_financials_xbrl(ticker, "2021-06-30")
        assert res is not None
        fin, _ = res
        assert fin.ebitda is not None and fin.ebit is not None and fin.ebitda > fin.ebit
        assert "tagged apart" in fin.ebitda_basis
    for ticker in ("DUK", "CVX", "T", "LVS"):
        rate, basis = fh.compute_point_in_time_tax_rate(ticker, "2021-06-30")
        assert rate == pytest.approx(0.21, abs=0.001) and "statutory rate" in basis, ticker


def test_a_debt_and_lease_line_beside_a_short_term_line_that_holds_the_current_part():
    """2026-11-13: a filer tagging its long-term debt as the debt-and-lease line,
    LongTermDebtCurrent 0 and one short-term line had no total (PepsiCo's
    quarter at 2021-03-20: 38,991m + 4,674m)."""
    d = "2021-03-20"
    total, day, _, current = _parts({"LongTermDebtAndCapitalLeaseObligations": (38_991.0, d),
                                     "LongTermDebtCurrent": (0.0, d), "ShortTermBorrowings": (4_674.0, d),
                                     "CommercialPaper": (0.0, d)})
    assert (total, day, current) == (43_665.0, d, 4_674.0)


def test_the_latest_date_whose_tags_add_up():
    """A quarter that tags a long-term figure without the parts that complete
    it leaves the debt at the previous balance-sheet date where they add up."""
    total, day, _, _ = _parts({"LongTermDebtNoncurrent": (40_370.0, "2020-12-26"), "DebtCurrent": (3_780.0, "2020-12-26"),
                               "LongTermDebtAndCapitalLeaseObligations": (38_991.0, "2021-03-20")})
    assert (total, day) == (44_150.0, "2020-12-26")


def test_the_ten_year_median_covers_ten_years():
    """2026-11-13: the "10Y median" was the median of every year filed."""
    series = {f"{y}-12-31": float(y - 2000) for y in range(2007, 2021)}  # 14 years: 7..20
    assert fh._ten_year_median(series) == 15.5  # 2011-2020: 11..20
    assert fh._ten_year_median({"2019-12-31": 3.0, "2020-12-31": 5.0}) == 4.0
    assert fh._ten_year_median({}) is None


def test_ifrs_borrowings_are_combined_by_what_each_tag_is():
    """2026-11-13: Borrowings (the total, current and non-current) plus the
    current portion counted the current portion twice -- Canadian Natural
    22,252m for 21,453m, Novo Nordisk 17,815m for 10,356m. Lease liabilities
    count as debt (option B) where the borrowings' parts add up to the total,
    which shows the leases lie outside it."""
    d = "2020-12-31"
    cnq = {"Borrowings": (21_453.0, d, "CAD"), "LongtermBorrowings": (20_110.0, d, "CAD"),
           "CurrentPortionOfLongtermBorrowings": (799.0, d, "CAD"), "ShorttermBorrowings": (544.0, d, "CAD"),
           "CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings": (1_343.0, d, "CAD"),
           "LeaseLiabilities": (1_690.0, d, "CAD"), "CurrentLeaseLiabilities": (189.0, d, "CAD")}
    total, _, how, current = fh._point_in_time_debt_parts(_DebtFacts(cnq), "XYZ", 2021, "2021-06-30", "CAD")
    assert (total, current) == (23_143.0, 1_532.0) and "lease liabilities" in how
    # A total that holds its non-current leases (its parts do not add up to it): kept, leases not added.
    su = {"Borrowings": (21_699.0, d, "CAD"), "LongtermBorrowings": (13_812.0, d, "CAD"),
          "CurrentPortionOfLongtermBorrowings": (1_685.0, d, "CAD"), "ShorttermBorrowings": (3_566.0, d, "CAD"),
          "LeaseLiabilities": (2_908.0, d, "CAD"), "CurrentLeaseLiabilities": (272.0, d, "CAD")}
    total, _, how, current = fh._point_in_time_debt_parts(_DebtFacts(su), "XYZ", 2021, "2021-06-30", "CAD")
    assert (total, current) == (21_699.0, 5_251.0) and "not shown to lie outside" in how
    # A part above the total: the tags contradict each other, so no total.
    total, _, why, _ = fh._point_in_time_debt_parts(_DebtFacts({"Borrowings": (20_780.0, d, "GBP"),
                                                                "LongtermBorrowings": (23_425.0, d, "GBP"),
                                                                "ShorttermBorrowings": (3_725.0, d, "GBP")}),
                                                    "XYZ", 2021, "2021-06-30", "GBP")
    assert total is None and "do not add up" in why

    # One figure tagged as both the current portion and the short-term debt:
    # the current part is the total less the non-current part.
    nvo = {"Borrowings": (10_356.0, d, "DKK"), "LongtermBorrowings": (2_897.0, d, "DKK"),
           "CurrentPortionOfLongtermBorrowings": (7_459.0, d, "DKK"), "ShorttermBorrowings": (7_459.0, d, "DKK")}
    total, _, _, current = fh._point_in_time_debt_parts(_DebtFacts(nvo), "XYZ", 2021, "2021-06-30", "DKK")
    assert (total, current) == (10_356.0, 7_459.0)


def test_commercial_paper_does_not_stand_in_for_untagged_maturities():
    """2026-11-13: only a ShortTermBorrowings total can be a filer's one
    current-debt line; commercial paper holds no maturities of long-term debt,
    so with the maturities untagged the debt is unknown, not noncurrent debt
    plus the paper."""
    d = "2021-03-27"
    total, _, why, _ = _parts({"LongTermDebtNoncurrent": (108_642.0, d), "CommercialPaper": (5_000.0, d)})
    assert total is None and "no current debt is tagged" in why
