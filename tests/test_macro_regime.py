"""
Tests for Phase 8: real point-in-time macro-regime classification
(src/dal/macro_regime.py) -- replacing the hardcoded year-substring-bucketed
macro data in data_fetcher.py::fetch_macro_data (same VIX/CAPE/CPI number
for an entire calendar year) with real FRED/VIX/Shiller series.
"""

from datetime import datetime, timedelta

import pandas as pd
import pytest

from src.dal import macro_regime as mr
from src.dal.data_fetcher import DataFetcher


@pytest.mark.slow
def test_covid_crash_classified_as_crisis():
    """2020-03-15: real VIX spiked into the 50s-80s -- the canonical CRISIS date."""
    snap = mr.classify_macro_regime("2020-03-15", "US")
    assert snap.regime == mr.REGIME_CRISIS
    assert snap.vix_index is not None and snap.vix_index >= 30.0


@pytest.mark.slow
def test_2022_hiking_cycle_classified_as_stagflation():
    """2022-09-15: real inverted 2s10s curve + real ~8% CPI YoY -- textbook stagflation setup."""
    snap = mr.classify_macro_regime("2022-09-15", "US")
    assert snap.regime == mr.REGIME_STAGFLATION
    assert snap.yield_spread_10y_2y is not None and snap.yield_spread_10y_2y < 0
    assert snap.cpi_yoy_pct is not None and snap.cpi_yoy_pct > 4.0


@pytest.mark.slow
def test_two_different_dates_get_different_regimes():
    """
    Direct regression test for the original bug: fetch_macro_data used to
    return IDENTICAL hardcoded values for every date sharing a year
    substring (e.g. every "2021"/"2022" date got vix_index=22.0 exactly).
    """
    crisis_snap = mr.classify_macro_regime("2020-03-15", "US")
    calm_snap = mr.classify_macro_regime("2018-09-15", "US")
    assert crisis_snap.vix_index != calm_snap.vix_index
    assert crisis_snap.regime != calm_snap.regime


def test_cape_date_parsing_handles_yale_float_encoding():
    """Yale encodes dates as YYYY.MM floats (e.g. 2023.09 = Sept 2023, 1871.1 = Oct 1871)."""
    assert mr._parse_shiller_date(2023.09) == "2023-09-01"
    assert mr._parse_shiller_date(2023.01) == "2023-01-01"
    assert mr._parse_shiller_date(1871.1) == "1871-10-01"
    assert mr._parse_shiller_date(1871.12) == "1871-12-01"


@pytest.mark.slow
def test_point_in_time_fred_lookup_has_no_lookahead():
    """A lookup date before any real observation must return None, never a fabricated value."""
    val = mr.get_point_in_time_fred_value(mr.FRED_SERIES_IDS["fed_funds_rate"], "1900-01-01")
    assert val is None


@pytest.mark.slow
def test_cape_staleness_is_honestly_tagged():
    """A recent as_of_date beyond the real Shiller mirror's data extent must be tagged, not silently fresh."""
    cape, provenance = mr.get_point_in_time_cape("2025-09-15")
    assert provenance in (mr.PROVENANCE_STALE_CARRIED_FORWARD, mr.PROVENANCE_REAL)
    if provenance == mr.PROVENANCE_STALE_CARRIED_FORWARD:
        assert cape is not None  # still a real, just-old, carried-forward value -- not None/fabricated


@pytest.mark.slow
def test_fetch_macro_data_no_longer_year_bucketed():
    """
    Direct regression test for the original bug: fetch_macro_data used to
    return IDENTICAL hardcoded values (vix_index=22.0, cpi_inflation_rate=7.0,
    ...) for EVERY date sharing a "2021"/"2022" year substring, regardless of
    the real economic conditions on that specific date.
    """
    fetcher = DataFetcher(use_cache=False)
    macro_2021 = fetcher.fetch_macro_data(as_of_date="2021-03-15", country="US")  # pre-inflation-surge
    macro_2022 = fetcher.fetch_macro_data(as_of_date="2022-09-15", country="US")  # peak-inflation, hiking cycle
    assert macro_2021.vix_index != macro_2022.vix_index
    assert macro_2021.cpi_inflation_rate != macro_2022.cpi_inflation_rate
    assert macro_2021.fed_funds_rate != macro_2022.fed_funds_rate


@pytest.mark.slow
def test_fetch_macro_data_degrades_honestly_when_real_data_unavailable():
    """A pre-FRED-history date must fall back to the model's static defaults, not crash or fabricate."""
    fetcher = DataFetcher(use_cache=False)
    macro = fetcher.fetch_macro_data(as_of_date="1900-01-01", country="US")
    assert macro is not None
    regime_info = fetcher.raw_payloads.get("raw_macro_regime", {})
    assert len(regime_info.get("degraded_to_static_default_fields", [])) > 0


# -------------------------------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 4 (Key Correlations) rebuild -- real monthly
# macro driver series + the shared covariance/variance beta calculator
# (course-pdf-34.pdf S4.1: "five real point-in-time betas ... regressed
# against the sector ETF"). These are pure-math unit tests against directly
# constructed synthetic series (no network) -- proving the real regression
# METHODOLOGY (no-look-ahead month-end anchoring, real inner-join alignment,
# the covariance/variance formula itself, the minimum-observation gate, and
# the zero-variance guard) is correct in isolation from any live fetch.
# Live-network differentiation across real sector ETFs/macro series is
# covered separately below, marked @pytest.mark.slow.
# -------------------------------------------------------------------------------------------------

def test_month_end_anchors_never_look_ahead_into_the_future():
    """A mid-month as_of_date's anchors must snap DOWN to the last real completed month-end, never the still-in-progress current month (no look-ahead)."""
    anchors = mr._month_end_anchors("2022-09-15", 6)
    assert anchors[-1] == "2022-08-31"
    assert "2022-09-30" not in anchors
    assert len(anchors) == 6
    assert anchors == sorted(anchors)


def test_month_end_anchors_on_an_exact_month_end_date_includes_that_month():
    """An as_of_date that IS itself a real month-end must include that month as its own last anchor (still real data on/before as_of_date, not excluded just for landing exactly on the boundary)."""
    anchors = mr._month_end_anchors("2022-09-30", 3)
    assert anchors[-1] == "2022-09-30"


def test_trailing_month_anchors_end_on_the_date_and_clamp_a_month_end():
    """The direction line's anchors (2026-11-12): the date itself last, so the newest reading
    is the one published by the date, and each earlier one a whole month back."""
    anchors = mr._trailing_month_anchors("2009-03-09", 6)
    assert anchors[0] == (6, "2008-09-09") and anchors[-1] == (0, "2009-03-09") and len(anchors) == 7
    assert mr._trailing_month_anchors("2021-03-31", 1) == [(1, "2021-02-28"), (0, "2021-03-31")]


def test_the_direction_line_ends_at_the_month_published_by_the_date(monkeypatch):
    """On 2009-03-09 the vintage of the date held February's sentiment (56.3, published
    2009-02-27); the month-end anchors before the date read January's (61.2) as the newest and
    called the five months from August a six-month change."""
    from src.dal import alfred
    sentiment = {f"{y}-{m:02d}-01": 70.0 for y in (2007, 2008) for m in range(1, 13)}
    sentiment.update({"2008-08-01": 63.0, "2008-09-01": 70.3, "2008-10-01": 57.6, "2008-11-01": 55.3,
                      "2008-12-01": 60.1, "2009-01-01": 61.2, "2009-02-01": 56.3})
    sid = mr.series_id_for("consumer_sentiment", "US")
    blank = mr.MacroRegimeSnapshot(as_of_date="x", regime=None, rationale="UNAVAILABLE: test",
                                   vix_index=None, cpi_yoy_pct=None, yield_spread_10y_2y=None,
                                   fed_funds_rate=None, recession_indicator=None, shiller_cape_pe=None,
                                   cape_provenance=mr.PROVENANCE_UNAVAILABLE)
    monkeypatch.setattr(mr, "classify_macro_regime", lambda d, c: blank)
    monkeypatch.setattr(mr, "_term_spread", lambda d, c: None)
    monkeypatch.setattr(mr.alfred, "series_as_of",
                        lambda s, day: alfred.PublishedSeries(sentiment, day) if s == sid else None)
    monkeypatch.setattr(mr, "fetch_fred_full_series", lambda s: {})
    d = mr.get_regime_trajectory("2009-03-09", "US")["indicator_directions"]["consumer_sentiment"]
    assert (d["from"], d["to"], d["months"], d["improving"]) == (63.0, 56.3, 6, False)
    # The two ends, and where the window's high and low were read (2026-11-14): the ends alone
    # called a series "improving" across a peak inside the window.
    line = mr.format_regime_trajectory(mr.get_regime_trajectory("2009-03-09", "US"))
    assert ("consumer_sentiment 63.0 -> 56.3 (-6.7 over 6m, end against start deteriorating; within the window "
            "high 70.3 as read on 2008-10-09, low 55.3 as read on 2008-12-09)") in line


def test_delta_series_computes_real_consecutive_point_changes_only():
    """Real month-over-month point change, keyed to the LATER date of each real chronologically-adjacent pair -- never fabricated/interpolated across a gap."""
    levels = {"2022-01-31": 100.0, "2022-02-28": 102.5, "2022-03-31": 101.0}
    deltas = mr._delta_series(levels)
    assert deltas == {"2022-02-28": 2.5, "2022-03-31": -1.5}
    assert "2022-01-31" not in deltas, "the first real observation has no prior real point to diff against"


def test_delta_series_skips_a_genuine_data_gap_rather_than_interpolating():
    """A missing month in the real input dict must not be fabricated -- the delta series only ever contains real consecutive-in-the-data pairs."""
    levels = {"2022-01-31": 100.0, "2022-03-31": 110.0}  # Feb genuinely missing
    deltas = mr._delta_series(levels)
    assert deltas == {"2022-03-31": 10.0}


def test_compute_beta_from_aligned_series_matches_the_standard_capm_formula():
    """Direct real covariance/variance beta check against a hand-computable synthetic case: independent moves 1:1 with itself (perfectly correlated identity relationship scaled by a known factor) must recover that exact known beta."""
    independent = {f"m{i}": float(i) for i in range(30)}
    dependent = {f"m{i}": float(i) * 1.75 - 3.0 for i in range(30)}  # y = 1.75x - 3 -> beta must be exactly 1.75
    beta = mr.compute_beta_from_aligned_series(dependent, independent)
    assert beta == pytest.approx(1.75, abs=1e-6)


def test_compute_beta_from_aligned_series_only_uses_the_real_intersection_of_dates():
    """Dates present in only ONE of the two real series must never be fabricated into the other -- only the real inner-joined dates feed the regression."""
    independent = {f"m{i}": float(i) for i in range(40)}
    dependent = {f"m{i}": float(i) * 2.0 for i in range(30)}  # only 30 of 40 real dates overlap
    beta = mr.compute_beta_from_aligned_series(dependent, independent)
    assert beta == pytest.approx(2.0, abs=1e-6)


def test_compute_beta_from_aligned_series_honestly_unavailable_below_minimum_observations():
    """Fewer than MIN_BETA_OBSERVATIONS real aligned points must return None (an honest UNAVAILABLE upstream), never a fabricated beta off too little real data."""
    independent = {f"m{i}": float(i) for i in range(mr.MIN_BETA_OBSERVATIONS - 1)}
    dependent = {f"m{i}": float(i) * 3.0 for i in range(mr.MIN_BETA_OBSERVATIONS - 1)}
    assert mr.compute_beta_from_aligned_series(dependent, independent) is None
    # One more real observation crosses the minimum and a real beta is returned.
    independent[f"m{mr.MIN_BETA_OBSERVATIONS}"] = float(mr.MIN_BETA_OBSERVATIONS)
    dependent[f"m{mr.MIN_BETA_OBSERVATIONS}"] = float(mr.MIN_BETA_OBSERVATIONS) * 3.0
    assert mr.compute_beta_from_aligned_series(dependent, independent) == pytest.approx(3.0, abs=1e-6)


def test_compute_beta_from_aligned_series_zero_variance_independent_is_honestly_unavailable():
    """A genuinely flat (zero-variance) real independent series can't support a covariance/variance divide -- must return None, never a fabricated 0.0 or a ZeroDivisionError crash."""
    independent = {f"m{i}": 5.0 for i in range(30)}  # perfectly flat
    dependent = {f"m{i}": float(i) for i in range(30)}
    assert mr.compute_beta_from_aligned_series(dependent, independent) is None


def test_compute_beta_and_correlation_are_scale_invariant_for_correlation_but_not_beta():
    """
    Direct unit coverage of the real bug fix (found by independent review of
    the F4 rebuild's own working tree): the raw beta scales with the
    independent series' own units, but the correlation companion does not.
    Two independent series related to the SAME dependent series by an
    identical real linear relationship, but on wildly different real scales
    (one in 'percentage points', one 100x smaller, mimicking a real
    10Y-yield-delta-vs-GDP-growth-rate unit mismatch) must produce very
    DIFFERENT raw betas but the SAME (or very close) real correlation --
    proving correlation is the right value to average across F4's five
    heterogeneous macro drivers, not the raw beta.
    """
    dependent = {f"m{i}": float(i) * 2.0 + 1.0 for i in range(30)}
    independent_normal_scale = {f"m{i}": float(i) for i in range(30)}
    independent_tiny_scale = {f"m{i}": float(i) * 0.01 for i in range(30)}  # same real relationship, 100x smaller units

    beta_normal, corr_normal = mr.compute_beta_and_correlation_from_aligned_series(dependent, independent_normal_scale)
    beta_tiny, corr_tiny = mr.compute_beta_and_correlation_from_aligned_series(dependent, independent_tiny_scale)

    assert beta_normal == pytest.approx(2.0, abs=1e-6)
    assert beta_tiny == pytest.approx(200.0, abs=1e-3)  # raw beta mechanically inflates 100x for the smaller-scale independent series
    assert beta_normal != beta_tiny  # the real scale-dominance problem, reproduced directly
    assert corr_normal == pytest.approx(1.0, abs=1e-6)
    assert corr_tiny == pytest.approx(1.0, abs=1e-6)
    assert corr_normal == pytest.approx(corr_tiny, abs=1e-6)  # correlation is genuinely scale-invariant, unlike beta


def test_compute_beta_and_correlation_from_aligned_series_correlation_bounded_and_matches_beta_sign():
    """The real correlation must be mathematically bounded to [-1, 1] and share beta's real directional sign for a genuine real dataset (not independently fabricated)."""
    independent = {f"m{i}": float(i) + (0.3 if i % 3 == 0 else 0.0) for i in range(40)}  # real-ish noisy series
    dependent = {f"m{i}": -1.5 * float(i) + 4.0 + (0.7 if i % 5 == 0 else -0.2) for i in range(40)}
    beta, corr = mr.compute_beta_and_correlation_from_aligned_series(dependent, independent)
    assert beta is not None and corr is not None
    assert -1.0 <= corr <= 1.0
    assert (beta < 0) == (corr < 0)


@pytest.mark.slow
def test_five_sector_macro_betas_real_differentiation_across_defensive_and_cyclical_etfs():
    """
    Live-network regression test for the spec's own explicit differentiation
    requirement: 'a defensive sector like healthcare should show different
    macro sensitivities than a cyclical sector like industrials or energy...
    should differ across at least 3-4 different real sector ETFs.' Computes
    the real five betas (data_fetcher.compute_five_sector_macro_betas) for
    XLU (Utilities, defensive), XLE (Energy, cyclical), XLK (Technology,
    growth-cyclical), and XLI (Industrials, cyclical) as of a real
    historical date -- 4 real sector ETFs, per the spec's own "3-4 different
    real sector ETFs" wording (a prior version of this test only exercised
    XLU/XLE) -- and asserts they are genuinely NOT identical and that at
    least the GDP beta (the least FRED-publication-lag-prone of the five,
    most likely to have enough real aligned monthly history) differs in
    magnitude across the real sector ETFs. Also independently re-derives
    each real correlation companion (not just synthetic hand-fed values, as
    tests/test_factor_scoring_fixes.py's tiering tests use) and asserts it
    is genuinely bounded to [-1, 1] -- a direct live-data check of the real
    scale-dominance bug fix in macro_regime.py::compute_beta_and_
    correlation_from_aligned_series. Retries a few real live attempts per
    ETF before failing -- the underlying live Yahoo sector-ETF fetch is
    documented as intermittently failing even for a genuinely fetchable
    ticker/date (see `_real_sector_etf_1y_return`'s own docstring in
    data_fetcher.py), the same real-world tolerance this codebase's own
    precedent (`_real_sector_etf_1y_return`) is itself written to expect.
    """
    from src.dal.data_fetcher import compute_five_sector_macro_betas, _SECTOR_ETF_MONTHLY_RETURNS_CACHE, _SECTOR_ETF_HIST_CACHE

    as_of = "2023-06-15"

    def _real_betas_with_retry(etf: str) -> tuple:
        for _ in range(3):
            _SECTOR_ETF_MONTHLY_RETURNS_CACHE.clear()
            _SECTOR_ETF_HIST_CACHE.pop(etf, None)
            betas, correlations = compute_five_sector_macro_betas(etf, as_of)
            real_betas = {k: v for k, (v, prov) in betas.items() if prov == "REAL"}
            real_corrs = {k: v for k, (v, prov) in correlations.items() if prov == "REAL"}
            if real_betas:
                return real_betas, real_corrs
        return {}, {}

    real_by_etf = {}
    for etf in ("XLU", "XLE", "XLK", "XLI"):
        real_betas, real_corrs = _real_betas_with_retry(etf)
        assert real_betas, f"{etf} should have produced at least one real beta over a normal 2023 window"
        real_by_etf[etf] = (real_betas, real_corrs)
        # Every real correlation must be genuinely bounded to [-1, 1] --
        # mathematically guaranteed for a real Pearson coefficient, so a
        # live value outside that range would indicate a real computation
        # bug, not just a scoring judgment call.
        for driver, corr_val in real_corrs.items():
            assert -1.0 <= corr_val <= 1.0, f"{etf}/{driver}: real correlation {corr_val} outside the mathematically guaranteed [-1, 1] bound"

    real_xlu, _ = real_by_etf["XLU"]
    real_xle, _ = real_by_etf["XLE"]
    real_xlk, _ = real_by_etf["XLK"]
    real_xli, _ = real_by_etf["XLI"]

    common_drivers = set(real_xlu) & set(real_xle)
    assert common_drivers, "expected at least one macro driver with real coverage for both real sector ETFs"
    assert any(real_xlu[k] != real_xle[k] for k in common_drivers), "XLU (defensive) and XLE (cyclical) must show genuinely different real macro betas, not an identical value"

    # Across all 4 real sector ETFs (not just the XLU/XLE pair), at least
    # one pair must genuinely differ on a commonly-covered real driver --
    # proving the real differentiation isn't a coincidental XLU/XLE-only
    # artifact.
    all_four = {"XLU": real_xlu, "XLE": real_xle, "XLK": real_xlk, "XLI": real_xli}
    any_pair_differs = False
    etfs = list(all_four)
    for i in range(len(etfs)):
        for j in range(i + 1, len(etfs)):
            a, b = all_four[etfs[i]], all_four[etfs[j]]
            shared = set(a) & set(b)
            if shared and any(a[k] != b[k] for k in shared):
                any_pair_differs = True
    assert any_pair_differs, "expected real beta differentiation across at least one pair among XLU/XLE/XLK/XLI"


@pytest.mark.slow
def test_real_sector_etf_monthly_returns_has_no_lookahead_and_real_values():
    """
    Live-network sanity check: the real monthly ETF return series must be
    non-empty, real (provenance YAHOO_PRICE_HISTORY), and every anchor date must
    be on/before as_of_date. The underlying live Yahoo fetch is
    documented as intermittently failing (~1 of 3 real attempts, see
    `_real_sector_etf_1y_return`'s own docstring in data_fetcher.py) even
    when the ticker/date are genuinely fetchable -- this test retries a
    few real attempts before failing, the same tolerance an intermittent
    real network dependency needs, rather than asserting on a single
    real attempt that could spuriously fail this slow/optional test.
    """
    from src.dal.data_fetcher import _real_sector_etf_monthly_returns, _SECTOR_ETF_MONTHLY_RETURNS_CACHE, _SECTOR_ETF_HIST_CACHE

    series, prov = {}, "UNAVAILABLE"
    for _ in range(3):
        _SECTOR_ETF_MONTHLY_RETURNS_CACHE.clear()
        _SECTOR_ETF_HIST_CACHE.pop("XLK", None)
        series, prov = _real_sector_etf_monthly_returns("XLK", "2023-06-15", months_back=24)
        if prov == "YAHOO_PRICE_HISTORY":
            break
    assert prov == "YAHOO_PRICE_HISTORY"
    assert len(series) >= 12
    assert all(d <= "2023-06-15" for d in series)


# -------------------------------------------------------------------------------------------------
# Fix-Design Phase 3, Factor 5 (Key Bandranges & Mean Reversion) rebuild
# (course-pdf-34.pdf S4.1, "Corrected finding #4"). Real, market-wide,
# company-independent valuation-composite inputs: Shiller CAPE (already
# fetched by an earlier round, now actually wired into a z-score), Q-Ratio
# (FRED Financial Accounts Z1: NCBEILQ027S / TABSNNCB / TLBSNNCB), the
# Buffett-Ratio (Z1 NCBEILQ027S over nominal GDP since 2026-10-25; until then
# FRED DDDM01USA156NWDB, the World Bank/OECD series frozen at 2020), and Fed
# funds vs its own real historical band -- each as
# a real z-score vs its own real historical mean (point-in-time, no
# look-ahead). Live-network tests, same @pytest.mark.slow treatment as
# every other real-fetch test in this module.
# -------------------------------------------------------------------------------------------------

@pytest.mark.slow
def test_q_ratio_is_real_and_plausible_magnitude():
    """Real Q-Ratio for a real recent date must be a real positive number in a plausible historical range (Q-Ratio has never been observed outside roughly 0.3-2.2 across its real ~80-year history)."""
    q, prov = mr.get_point_in_time_q_ratio("2021-08-21")
    assert q is not None
    assert 0.3 <= q <= 2.5
    assert prov in (mr.PROVENANCE_REAL, mr.PROVENANCE_STALE_CARRIED_FORWARD)


@pytest.mark.slow
def test_q_ratio_has_no_lookahead():
    """A lookup date before the real Fed Financial Accounts series begins (1945) must return (None, UNAVAILABLE), never a fabricated value."""
    q, prov = mr.get_point_in_time_q_ratio("1900-01-01")
    assert q is None
    assert prov == mr.PROVENANCE_UNAVAILABLE


@pytest.mark.slow
def test_q_ratio_staleness_threshold_is_honestly_tagged():
    """
    RULE-1/RULE-4 REGRESSION (Fix-Design Phase 3, Factor 5 reviewer
    finding, round 2): get_point_in_time_q_ratio previously had ZERO
    staleness concept at all -- it would report a real value's mere
    presence forever, with no way to ever flag it STALE_CARRIED_FORWARD
    even if the underlying real FRED Financial Accounts (Z1) series
    stopped updating (exactly what already happened to the Buffett-Ratio's
    own World Bank/OECD source, frozen since 2020). Forcing
    max_real_staleness_days to -1 (staleness_days is always >= 0) proves
    the staleness machinery is real and wired: the SAME real value must
    now be tag-able STALE_CARRIED_FORWARD, not silently stuck at REAL
    forever.
    """
    q_default, prov_default = mr.get_point_in_time_q_ratio("2021-08-21")
    assert prov_default in (mr.PROVENANCE_REAL, mr.PROVENANCE_STALE_CARRIED_FORWARD)
    q_forced_stale, prov_forced_stale = mr.get_point_in_time_q_ratio("2021-08-21", max_real_staleness_days=-1)
    assert prov_forced_stale == mr.PROVENANCE_STALE_CARRIED_FORWARD
    assert q_forced_stale == q_default  # same real value -- only the staleness tag changes


@pytest.mark.slow
def test_q_ratio_zscore_provenance_mirrors_raw_value_staleness():
    """RULE-1/RULE-4 REGRESSION: get_point_in_time_q_ratio_zscore's provenance must mirror get_point_in_time_q_ratio's own raw-value provenance, never be independently inferred from "is the z-score non-None"."""
    z, prov = mr.get_point_in_time_q_ratio_zscore("2021-08-21")
    raw_val, raw_prov = mr.get_point_in_time_q_ratio("2021-08-21")
    assert z is not None
    assert prov == raw_prov


@pytest.mark.slow
def test_fed_funds_zscore_staleness_threshold_is_honestly_tagged():
    """
    RULE-1/RULE-4 REGRESSION (Fix-Design Phase 3, Factor 5 reviewer
    finding, round 2): get_point_in_time_fed_funds_zscore previously had
    ZERO staleness concept at all and always reported REAL whenever a
    z-score was computable. Forcing max_real_staleness_days to -1 proves
    the staleness machinery is real and wired.
    """
    z_default, prov_default = mr.get_point_in_time_fed_funds_zscore("2021-08-21")
    assert prov_default in (mr.PROVENANCE_REAL, mr.PROVENANCE_STALE_CARRIED_FORWARD)
    z_forced_stale, prov_forced_stale = mr.get_point_in_time_fed_funds_zscore("2021-08-21", max_real_staleness_days=-1)
    assert prov_forced_stale == mr.PROVENANCE_STALE_CARRIED_FORWARD
    assert z_forced_stale == z_default  # same real z-score -- only the staleness tag changes


@pytest.mark.slow
def test_buffett_ratio_is_real_and_honestly_tagged():
    """Real Buffett-Ratio (US nonfinancial corporate equities to GDP %%) for a real recent date must be a real positive percentage, honestly tagged REAL or STALE_CARRIED_FORWARD, never UNAVAILABLE for a date the real series covers."""
    val, prov = mr.get_point_in_time_buffett_ratio("2021-08-21")
    assert val is not None
    assert 20.0 <= val <= 400.0  # plausible real historical range for a %% -of-GDP ratio
    assert prov in (mr.PROVENANCE_REAL, mr.PROVENANCE_STALE_CARRIED_FORWARD)


@pytest.mark.slow
def test_buffett_ratio_has_no_lookahead():
    """A lookup date before the real series' first observation must return (None, UNAVAILABLE), never a fabricated value."""
    val, prov = mr.get_point_in_time_buffett_ratio("1900-01-01")
    assert val is None
    assert prov == mr.PROVENANCE_UNAVAILABLE


@pytest.mark.slow
def test_shiller_cape_and_fed_funds_zscores_are_real_and_finite():
    """Real z-scores for the two already-established real series (CAPE, Fed funds) must be real finite floats for a well-covered real historical date, not None/NaN."""
    cape_z, cape_z_prov = mr.get_point_in_time_shiller_cape_zscore("2021-08-21")
    fed_z, fed_z_prov = mr.get_point_in_time_fed_funds_zscore("2021-08-21")
    assert cape_z is not None and abs(cape_z) < 20  # sanity bound, not a fabricated-precision claim
    assert cape_z_prov in (mr.PROVENANCE_REAL, mr.PROVENANCE_STALE_CARRIED_FORWARD)
    assert fed_z is not None and abs(fed_z) < 20
    assert fed_z_prov in (mr.PROVENANCE_REAL, mr.PROVENANCE_STALE_CARRIED_FORWARD)


@pytest.mark.slow
def test_2021_valuation_extremes_produce_strongly_positive_zscores():
    """
    Real-world sanity check: 2021-08-21 is a well-documented historical
    valuation extreme (real Shiller CAPE ~38 vs its own ~17 long-run real
    mean, real Q-Ratio and Buffett-Ratio likewise near their own real
    historical highs) -- all three should show a real z-score meaningfully
    above 1.0 (more than one real standard deviation above their own real
    historical mean), not a near-zero/neutral reading.
    """
    cape_z, _ = mr.get_point_in_time_shiller_cape_zscore("2021-08-21")
    q_z, _ = mr.get_point_in_time_q_ratio_zscore("2021-08-21")
    buffett_z, _ = mr.get_point_in_time_buffett_ratio_zscore("2021-08-21")
    assert cape_z is not None and cape_z > 1.0
    assert q_z is not None and q_z > 1.0
    assert buffett_z is not None and buffett_z > 1.0


@pytest.mark.slow
def test_fetch_macro_data_surfaces_real_f5_composite_fields():
    """End-to-end: DataFetcher.fetch_macro_data must actually populate the four new F5 fields with REAL provenance for a well-covered real date, not leave them at the pydantic model's UNAVAILABLE defaults."""
    fetcher = DataFetcher(use_cache=False)
    macro = fetcher.fetch_macro_data(as_of_date="2021-08-21", country="US")
    assert macro.shiller_cape_zscore_provenance == "REAL" and macro.shiller_cape_zscore is not None
    assert macro.q_ratio_provenance == "REAL" and macro.q_ratio is not None
    assert macro.q_ratio_zscore_provenance == "REAL" and macro.q_ratio_zscore is not None
    assert macro.buffett_ratio_provenance in ("REAL", "STALE_CARRIED_FORWARD") and macro.buffett_ratio_pct is not None
    assert macro.buffett_ratio_zscore_provenance == "REAL" and macro.buffett_ratio_zscore is not None
    assert macro.fed_funds_zscore_provenance == "REAL" and macro.fed_funds_zscore is not None


@pytest.mark.slow
def test_fetch_macro_data_honestly_tags_stale_f5_zscore_provenance():
    """
    RULE-4 REGRESSION (Fix-Design Phase 3, Factor 5 reviewer finding): the
    z-score's provenance mirrors the raw value's, never "REAL" because a
    z-score could be computed. Until 2026-10-25 the Buffett-Ratio's source was
    the World Bank series frozen at 2020, and this date (2024-06-01) read
    STALE_CARRIED_FORWARD. The Fed's quarterly equities over GDP is current
    there: REAL, the quarter published in March 2024. The staleness path itself
    is exercised with a window shorter than the quarter's age.
    """
    date_ = "2024-06-01"
    raw_val, raw_prov = mr.get_point_in_time_buffett_ratio(date_)
    assert raw_val is not None and raw_prov == mr.PROVENANCE_REAL
    z, z_prov = mr.get_point_in_time_buffett_ratio_zscore(date_)
    assert z is not None and z_prov == raw_prov

    _, short_window_prov = mr.get_point_in_time_buffett_ratio(date_, max_real_staleness_days=30)
    assert short_window_prov == mr.PROVENANCE_STALE_CARRIED_FORWARD

    fetcher = DataFetcher(use_cache=False)
    macro = fetcher.fetch_macro_data(as_of_date=date_, country="US")
    assert macro.buffett_ratio_zscore is not None
    assert macro.buffett_ratio_zscore_provenance == "REAL"


@pytest.mark.slow
def test_two_different_real_tickers_same_date_get_identical_f5_score():
    """
    CORE real, end-to-end Fix-Design Phase 3 Factor 5 requirement: two
    genuinely different real tickers (OTLY, ATEC -- different sectors,
    different archetypes, wildly different real P/B and P/E multiples)
    scored on two DIFFERENT real as_of_dates get their own (possibly
    different) macro snapshots as expected, but the SAME real ticker
    pair scored on the SAME real as_of_date must get the IDENTICAL real
    Factor 5 score -- this factor is company-independent by design, not
    just in a synthetic-fixture unit test.
    """
    from src.workflows.macro import evaluate_factor_5_bandranges
    fetcher = DataFetcher(use_cache=False)
    macro = fetcher.fetch_macro_data(as_of_date="2021-08-21", country="US")
    otly_market = fetcher.fetch_market_data("OTLY:XNAS", as_of_date="2021-08-21")
    atec_market = fetcher.fetch_market_data("ATEC:XNAS", as_of_date="2021-08-21")
    otly_result = evaluate_factor_5_bandranges(otly_market, macro)
    atec_result = evaluate_factor_5_bandranges(atec_market, macro)
    assert otly_result.calculated_metrics[0].calculated_output == atec_result.calculated_metrics[0].calculated_output


@pytest.fixture
def scratch_macro_cache(monkeypatch, tmp_path):
    """
    Isolated, empty DuckDBMarketDataCache for tests that exercise
    fetch_fred_full_series/fetch_world_bank_full_series/get_point_in_time_vix's
    disk-persistence and failure-recovery paths.

    Using the REAL shared GLOBAL_DUCKDB_CACHE for these tests has two real
    problems, both found the hard way (a full-suite run failed on
    preconditions that passed in isolation): (1) it's shared, persistent,
    module-level state -- a prior test run (this session or an earlier
    pytest invocation against the same DB file) leaves synthetic keys
    already populated, breaking "must not already exist" preconditions; (2)
    writing synthetic/fake values into the real production cache under
    real-looking date keys (e.g. "VIX_CLOSE"/"2021-03-01") risks a later
    REAL analysis silently picking up fake test data, and risks a test
    passing vacuously off real pre-existing disk data rather than actually
    exercising the code path it claims to test. A fresh, file-backed (not
    in-memory, since DuckDBMarketDataCache always opens a real file)
    scratch instance in tmp_path avoids both.
    """
    from src.dal.sqlite_cache import DuckDBMarketDataCache

    scratch = DuckDBMarketDataCache(db_path=str(tmp_path / "scratch_macro_cache.duckdb"))
    monkeypatch.setattr(mr, "GLOBAL_DUCKDB_CACHE", scratch)
    return scratch


def test_fred_fetch_does_not_poison_cache_on_total_network_failure(monkeypatch, scratch_macro_cache):
    """
    Regression for open_lmt_case_study_flakiness.md: a transient network
    failure across all retry attempts must NOT be cached as "this series has
    no data" -- otherwise a single bad network moment permanently poisons
    every later real analysis in that process (and, before this fix, the
    process's own cache never survived to the next process anyway).
    """
    synthetic_series_id = "SYNTHETIC_TEST_SERIES_FAILURE_CASE"
    disk_key = f"FRED:{synthetic_series_id}"
    mr._fred_series_cache.pop(synthetic_series_id, None)
    assert not scratch_macro_cache.has_macro_series(disk_key), "test precondition: scratch cache starts empty"

    def _always_raise(*args, **kwargs):
        raise ConnectionError("simulated total network failure")

    monkeypatch.setattr(mr.requests, "get", _always_raise)
    monkeypatch.setattr(mr.time, "sleep", lambda *_: None)  # skip the real retry backoff delays

    result = mr.fetch_fred_full_series(synthetic_series_id)
    assert result == {}
    assert synthetic_series_id not in mr._fred_series_cache, "a total failure must not populate the in-process cache"
    assert not scratch_macro_cache.has_macro_series(disk_key), "a total failure must not populate the disk cache"

    # Now simulate the network recovering -- a later call (still within this
    # same process) must actually retry, not trust a poisoned {} forever.
    canned_csv = "DATE,SYNTHETIC_TEST_SERIES_FAILURE_CASE\n2021-01-01,5.5\n2021-02-01,5.7\n"

    class _FakeResponse:
        status_code = 200
        text = canned_csv

    monkeypatch.setattr(mr.requests, "get", lambda *args, **kwargs: _FakeResponse())
    recovered = mr.fetch_fred_full_series(synthetic_series_id)
    assert recovered == {"2021-01-01": 5.5, "2021-02-01": 5.7}
    assert mr._fred_series_cache[synthetic_series_id] == recovered
    assert scratch_macro_cache.has_macro_series(disk_key), "a genuinely confirmed response must now be persisted to disk"


def test_fred_fetch_serves_from_disk_cache_without_a_network_call_after_in_process_cache_is_cleared(monkeypatch, scratch_macro_cache):
    """
    Direct proof of cross-process persistence: clearing ONLY the in-process
    dict (simulating a fresh process, which starts with an empty dict but
    the same disk file) must still resolve the series correctly, with ZERO
    real network calls -- served entirely from the disk-backed cache. If
    this fails, the disk-persistence claim is false and every fresh process
    would still pay the full network cost.
    """
    synthetic_series_id = "SYNTHETIC_TEST_SERIES_DISK_PERSISTENCE"
    disk_key = f"FRED:{synthetic_series_id}"
    mr._fred_series_cache.pop(synthetic_series_id, None)

    canned_csv = "DATE,SYNTHETIC_TEST_SERIES_DISK_PERSISTENCE\n2020-06-01,1.25\n"

    class _FakeResponse:
        status_code = 200
        text = canned_csv

    monkeypatch.setattr(mr.requests, "get", lambda *args, **kwargs: _FakeResponse())
    first = mr.fetch_fred_full_series(synthetic_series_id)
    assert first == {"2020-06-01": 1.25}
    assert scratch_macro_cache.has_macro_series(disk_key)

    # Simulate a fresh process: clear the in-process dict only, and block ALL
    # network access so a second live fetch would fail this test outright.
    mr._fred_series_cache.pop(synthetic_series_id, None)

    def _fail_if_called(*args, **kwargs):
        raise AssertionError("must be served from the disk cache -- no real network call should occur here")

    monkeypatch.setattr(mr.requests, "get", _fail_if_called)
    second = mr.fetch_fred_full_series(synthetic_series_id)
    assert second == {"2020-06-01": 1.25}


def test_world_bank_fetch_does_not_poison_cache_on_total_network_failure(monkeypatch, scratch_macro_cache):
    """World Bank mirror of the FRED failure-poisoning regression above."""
    indicator, country = "SYNTHETIC.TEST.INDICATOR.FAILURE", "US"
    disk_key = f"WB:{country}:{indicator}"
    mr._world_bank_series_cache.pop((indicator, country), None)
    assert not scratch_macro_cache.has_macro_series(disk_key)

    def _always_raise(*args, **kwargs):
        raise ConnectionError("simulated total network failure")

    monkeypatch.setattr(mr.requests, "get", _always_raise)
    monkeypatch.setattr(mr.time, "sleep", lambda *_: None)

    result = mr.fetch_world_bank_full_series(indicator, country)
    assert result == {}
    assert (indicator, country) not in mr._world_bank_series_cache
    assert not scratch_macro_cache.has_macro_series(disk_key)

    class _FakeResponse:
        status_code = 200
        def json(self):
            return [{}, [{"date": "2021", "value": 42.0}, {"date": "2020", "value": None}]]

    monkeypatch.setattr(mr.requests, "get", lambda *args, **kwargs: _FakeResponse())
    recovered = mr.fetch_world_bank_full_series(indicator, country)
    assert recovered == {"2021": 42.0}
    assert scratch_macro_cache.has_macro_series(disk_key)


def test_world_bank_fetch_does_not_poison_cache_on_malformed_200_response(monkeypatch, scratch_macro_cache):
    """
    Regression for a real bug found by adversarial review (2026-08-21): a
    genuine HTTP 200 whose body fails to parse (res.json() raising -- a
    truncated read, a non-JSON error/rate-limit page returned with a 200
    status, a connection reset mid-body) must NOT be treated as a confirmed
    empty series. The status-code check alone is not sufficient evidence of
    a real response; the body must actually parse before the result is
    trusted enough to persist to disk forever.
    """
    indicator, country = "SYNTHETIC.TEST.INDICATOR.MALFORMED_BODY", "US"
    disk_key = f"WB:{country}:{indicator}"
    mr._world_bank_series_cache.pop((indicator, country), None)

    class _MalformedResponse:
        status_code = 200
        def json(self):
            raise ValueError("simulated malformed/truncated JSON body")

    monkeypatch.setattr(mr.requests, "get", lambda *args, **kwargs: _MalformedResponse())
    monkeypatch.setattr(mr.time, "sleep", lambda *_: None)

    result = mr.fetch_world_bank_full_series(indicator, country)
    assert result == {}
    assert (indicator, country) not in mr._world_bank_series_cache, (
        "a 200-with-unparseable-body response must not populate the in-process cache"
    )
    assert not scratch_macro_cache.has_macro_series(disk_key), (
        "a 200-with-unparseable-body response must not populate the disk cache"
    )


def test_world_bank_fetch_serves_from_disk_cache_after_in_process_cache_is_cleared(monkeypatch, scratch_macro_cache):
    """World Bank mirror of the FRED disk-persistence regression above."""
    indicator, country = "SYNTHETIC.TEST.INDICATOR.PERSISTENCE", "US"
    mr._world_bank_series_cache.pop((indicator, country), None)

    class _FakeResponse:
        status_code = 200
        def json(self):
            return [{}, [{"date": "2019", "value": 7.0}]]

    monkeypatch.setattr(mr.requests, "get", lambda *args, **kwargs: _FakeResponse())
    first = mr.fetch_world_bank_full_series(indicator, country)
    assert first == {"2019": 7.0}
    assert scratch_macro_cache.has_macro_series(f"WB:{country}:{indicator}")

    mr._world_bank_series_cache.pop((indicator, country), None)

    def _fail_if_called(*args, **kwargs):
        raise AssertionError("must be served from the disk cache -- no real network call should occur here")

    monkeypatch.setattr(mr.requests, "get", _fail_if_called)
    second = mr.fetch_world_bank_full_series(indicator, country)
    assert second == {"2019": 7.0}


def test_get_point_in_time_vix_includes_same_day_close_not_just_prior_day(monkeypatch, scratch_macro_cache):
    """
    Regression for open_lmt_case_study_flakiness.md: the raw VIX history
    DataFrame's DatetimeIndex carries a non-midnight time-of-day component
    (real observed example: "2021-02-11 08:00:00"), so comparing it against
    a bare date-only as_of_date string via `<=` used to silently exclude
    that day's own close (08:00:00 > 00:00:00 on the same calendar date),
    even though this function's own `<=` semantics clearly intend to
    include a same-day close when available.
    """
    import pandas as pd

    mr._vix_series_cache = None  # force a fresh fetch for this test

    idx = pd.to_datetime(["2021-02-09 08:00:00", "2021-02-10 08:00:00", "2021-02-11 08:00:00"])
    fake_df = pd.DataFrame({"Close": [21.63, 21.99, 21.25]}, index=idx)
    monkeypatch.setattr(mr.GLOBAL_DIRECT_FETCHER, "fetch_10year_history", lambda ticker: fake_df)

    assert mr.get_point_in_time_vix("2021-02-11") == 21.25, "must use 2021-02-11's own close, not fall back to 2021-02-10"
    assert mr.get_point_in_time_vix("2021-02-10") == 21.99
    assert mr.get_point_in_time_vix("2021-02-09") == 21.63


def test_get_point_in_time_vix_persists_to_disk_and_serves_without_a_network_call(monkeypatch, scratch_macro_cache):
    """
    Direct proof of cross-process persistence for VIX, mirroring the FRED
    disk-persistence regression test above. Before this fix, get_point_in_
    time_vix always did a fresh, wholly uncached live fetch on every single
    process (confirmed via a real 5-run soak test: two separate live fetches
    for the identical as_of_date returned genuinely different VIX values,
    18.5 vs 21.99).
    """
    import pandas as pd

    mr._vix_series_cache = None

    idx = pd.to_datetime(["2021-03-01 08:00:00"])
    fake_df = pd.DataFrame({"Close": [30.0]}, index=idx)
    monkeypatch.setattr(mr.GLOBAL_DIRECT_FETCHER, "fetch_10year_history", lambda ticker: fake_df)

    first = mr.get_point_in_time_vix("2021-03-01")
    assert first == 30.0
    assert scratch_macro_cache.has_macro_series("VIX_CLOSE")

    # Simulate a fresh process: clear the in-process cache only, and block
    # the live fetch entirely -- a correct implementation must serve this
    # from the disk cache instead.
    mr._vix_series_cache = None

    def _fail_if_called(*args, **kwargs):
        raise AssertionError("must be served from the disk cache -- no real network call should occur here")

    monkeypatch.setattr(mr.GLOBAL_DIRECT_FETCHER, "fetch_10year_history", _fail_if_called)
    second = mr.get_point_in_time_vix("2021-03-01")
    assert second == 30.0


def test_get_point_in_time_vix_does_not_poison_cache_on_total_fetch_failure(monkeypatch, scratch_macro_cache):
    """A failed live VIX fetch (returns None) must not be cached -- a later call must retry."""
    mr._vix_series_cache = None

    monkeypatch.setattr(mr.GLOBAL_DIRECT_FETCHER, "fetch_10year_history", lambda ticker: None)
    result = mr.get_point_in_time_vix("2021-03-01")
    assert result is None
    assert mr._vix_series_cache is None, "a failed fetch must not populate the in-process cache"
    assert not scratch_macro_cache.has_macro_series("VIX_CLOSE"), "a failed fetch must not populate the disk cache"


# -------------------------------------------------------------------------------------------------
# No fallback values (2026-09-26). Offline: every live accessor is monkeypatched to a synthetic
# series, so these pin the rules themselves -- the period-has-elapsed point-in-time rule, the
# refusal to name a regime off a missing input, and None propagating instead of a stand-in.
# -------------------------------------------------------------------------------------------------

def _fake_fred(monkeypatch, table):
    monkeypatch.setattr(mr, "fetch_fred_full_series", lambda sid: table.get(sid, {}))


def test_monthly_fred_observation_is_used_only_once_its_month_has_ended(monkeypatch):
    """A monthly row dated the 1st is that whole month's average. It used to be read from inside
    the month (`obs_date <= as_of_date`), a month of look-ahead."""
    _fake_fred(monkeypatch, {"M": {"2019-10-01": 1.0, "2019-11-01": 2.0, "2019-12-01": 3.0, "2020-01-01": 4.0}})
    assert mr.get_point_in_time_fred_value("M", "2019-12-01") == 2.0   # not December's 3.0
    assert mr.get_point_in_time_fred_value("M", "2019-12-15") == 2.0
    assert mr.get_point_in_time_fred_value("M", "2020-01-01") == 3.0
    # The final row is never provably over: a late date stays on the last closed month.
    assert mr.get_point_in_time_fred_value("M", "2020-06-01") == 3.0
    assert mr.get_point_in_time_fred_value("M", "2019-10-15") is None
    assert mr.get_point_in_time_fred_history("M", "2019-12-15") == {"2019-10-01": 1.0, "2019-11-01": 2.0}


def test_quarterly_and_annual_rows_wait_for_their_period_to_end(monkeypatch):
    _fake_fred(monkeypatch, {
        "Q": {"2020-07-01": 10.0, "2020-10-01": 11.0, "2021-01-01": 12.0, "2021-04-01": 13.0},
        "A": {"2018-01-01": 1.0, "2019-01-01": 2.0, "2020-01-01": 3.0},
    })
    assert mr.get_point_in_time_fred_value("Q", "2021-02-11") == 11.0   # Q4 2020, not the unfinished Q1 2021
    assert mr.get_point_in_time_fred_value("A", "2020-06-01") == 2.0    # 2019, not 2020 from inside 2020
    assert mr.get_point_in_time_fred_value("A", "2021-02-11") == 2.0


def test_daily_fred_series_keeps_the_same_day_print_and_a_lone_observation_is_not_guessed(monkeypatch):
    _fake_fred(monkeypatch, {
        "D": {"2021-02-09": 1.0, "2021-02-10": 2.0, "2021-02-11": 3.0},
        "ONE": {"2021-01-01": 5.0},
    })
    assert mr.get_point_in_time_fred_value("D", "2021-02-11") == 3.0
    assert mr.get_point_in_time_fred_value("ONE", "2022-01-01") is None   # frequency unknowable


def test_yoy_compares_observations_exactly_a_year_apart(monkeypatch):
    """The prior print is anchored on the current observation, not on as_of_date: with the newest
    month not yet provably over, an as_of anchor would compare July with the previous August."""
    months = pd.date_range("2019-01-01", "2020-08-01", freq="MS").strftime("%Y-%m-%d")
    series = {d: 100.0 + i for i, d in enumerate(months)}
    _fake_fred(monkeypatch, {"LVL": series})
    expected = round((series["2020-07-01"] / series["2019-07-01"] - 1.0) * 100.0, 2)
    assert mr._get_point_in_time_yoy("LVL", "2020-08-20") == expected


def test_zscore_history_excludes_the_period_that_has_not_ended(monkeypatch):
    months = pd.date_range("2019-01-01", "2020-01-01", freq="MS").strftime("%Y-%m-%d")
    series = {d: float(i % 3) for i, d in enumerate(months)}
    series["2020-01-01"] = 1000.0            # the unfinished month must not enter the history
    z = mr._real_point_in_time_zscore(series, "2020-01-15", 1.0)
    hist = pd.Series([series[d] for d in months[:-1]], dtype=float)   # through 2019-12, which has ended
    assert z == round(float((1.0 - hist.mean()) / hist.std()), 4)


def test_shiller_date_with_no_valid_month_is_not_a_date():
    assert mr._parse_shiller_date(2023.0) is None
    assert mr._parse_shiller_date(2023.13) is None
    assert mr._parse_shiller_date(float("nan")) is None


def test_failed_shiller_download_is_not_cached_as_an_empty_series(monkeypatch):
    monkeypatch.setattr(mr, "_cape_series_cache", None)
    monkeypatch.setattr(mr, "_shiller_frame_cache", None)

    def _raise(*a, **k):
        raise ConnectionError("simulated")

    monkeypatch.setattr(mr.requests, "get", _raise)
    assert mr.fetch_shiller_cape_series() == {}
    assert mr._cape_series_cache is None


class _Response:
    def __init__(self, status_code=200, text="", content=b""):
        self.status_code, self.text, self.content = status_code, text, content


_LINKED = "//img1.wsimg.com/blobby/go/site/downloads/1449043e/ie_data.xls?ver=1&amp;x=2"


def test_the_shiller_workbook_is_read_where_his_data_page_links_it(monkeypatch):
    """The pinned address froze at 2024-09 while the page linked a workbook to
    2026-10 (2026-10-12): each upload goes to a new folder."""
    page = f'<a href="//img1.wsimg.com/x/Fig3-1.xls">fig</a> <a href="{_LINKED}">Download</a>'
    monkeypatch.setattr(mr.http_breaker, "get", lambda url, **k: _Response(text=page))
    assert mr._shiller_workbook_urls() == [
        "https://img1.wsimg.com/blobby/go/site/downloads/1449043e/ie_data.xls?ver=1&x=2", mr.SHILLER_CAPE_URL]

    for broken in (lambda url, **k: _Response(text="<html>no link</html>"), lambda url, **k: _Response(503)):
        monkeypatch.setattr(mr.http_breaker, "get", broken)
        assert mr._shiller_workbook_urls() == [mr.SHILLER_CAPE_URL]

    def _down(url, **k):
        raise ConnectionError("simulated")
    monkeypatch.setattr(mr.http_breaker, "get", _down)
    assert mr._shiller_workbook_urls() == [mr.SHILLER_CAPE_URL]


def test_a_linked_workbook_that_fails_falls_back_to_the_pinned_one(monkeypatch):
    asked = []
    frame = pd.DataFrame([{"Date": 2021.01, "P": 3793.75, "E": 105.49}])

    def _get(url, **k):
        asked.append(url)
        if url == mr.SHILLER_DATA_PAGE_URL:
            return _Response(text=f'<a href="{_LINKED}">Download</a>')
        return _Response(404) if "1449043e" in url else _Response(content=b"pinned")

    monkeypatch.setattr(mr, "_shiller_frame_cache", None)
    monkeypatch.setattr(mr.http_breaker, "get", _get)
    monkeypatch.setattr(mr.pd, "read_excel", lambda src, **k: frame if src.read() == b"pinned" else None)
    read = mr._fetch_shiller_frame()
    assert read is not None and read["P"].tolist() == [3793.75]
    assert asked == [mr.SHILLER_DATA_PAGE_URL, "https:" + _LINKED.replace("&amp;", "&"), mr.SHILLER_CAPE_URL]


@pytest.mark.live
def test_the_shiller_workbook_read_today_is_current():
    """A frozen copy reads every recent date's CAPE, dividend yield and P/E as
    stale. Shiller's file runs to the current month (a part-month row)."""
    newest = max(mr.fetch_shiller_price_series())
    cutoff = (datetime.now() - timedelta(days=180)).strftime("%Y-%m-%d")
    assert newest >= cutoff, f"Shiller's workbook ends {newest}: is the page's link still found?"


def test_empty_krbn_fetch_is_not_memoised(monkeypatch, scratch_macro_cache):
    monkeypatch.setattr(mr, "_krbn_hist_df", None)
    monkeypatch.setattr(mr.time, "sleep", lambda *_: None)
    monkeypatch.setattr(mr.GLOBAL_DIRECT_FETCHER, "fetch_10year_history", lambda t: pd.DataFrame())
    assert mr._get_krbn_hist_df() is None
    assert mr._krbn_hist_df is None
    assert mr.get_point_in_time_carbon_price("2022-06-15") == (None, mr.PROVENANCE_UNAVAILABLE)


def _fake_regime_inputs(monkeypatch, vix=None, rec=None, cpi=None, spread=None, cape=None, prob=None,
                        gdp_yoy=None, gdp_quarter=None):
    """`prob`: (month, percent) of the US real-time recession probability, or None."""
    monkeypatch.setattr(mr, "_real_gdp_growth_pct", lambda d, c: gdp_yoy)
    monkeypatch.setattr(mr, "_real_gdp_quarter_change_pct", lambda d, c: gdp_quarter)
    monkeypatch.setattr(mr, "get_point_in_time_recession_probability_observation", lambda d, c: prob)
    monkeypatch.setattr(mr, "_nber_dating_note", lambda d: "; NBER had dated no trough")
    monkeypatch.setattr(mr, "get_point_in_time_vix", lambda d: vix)
    monkeypatch.setattr(mr, "get_point_in_time_cpi_yoy", lambda d, c: cpi)
    monkeypatch.setattr(mr, "_term_spread", lambda d, c: spread)
    monkeypatch.setattr(mr, "get_point_in_time_fred_value",
                        lambda sid, d: rec if sid in ("USREC", "DEUREC") else None)
    monkeypatch.setattr(mr, "get_point_in_time_cape",
                        lambda d: (cape, mr.PROVENANCE_REAL if cape is not None else mr.PROVENANCE_UNAVAILABLE))


def test_regime_is_not_named_when_every_input_is_missing(monkeypatch):
    """It used to fall through to "default expansion regime" -- an outage read as a measured
    EXPANSION."""
    _fake_regime_inputs(monkeypatch)
    snap = mr.classify_macro_regime("2021-02-11", "US")
    assert snap.regime is None
    assert "UNAVAILABLE" in snap.rationale and "VIX" in snap.rationale


def test_regime_is_not_named_while_a_higher_priority_test_is_unmeasured(monkeypatch):
    _fake_regime_inputs(monkeypatch, vix=None, rec=1.0, cpi=2.0, cape=25.0)
    assert mr.classify_macro_regime("2021-02-11", "US").regime is None      # CRISIS not ruled out
    _fake_regime_inputs(monkeypatch, vix=15.0, rec=0.0, cpi=2.0, cape=None)
    snap = mr.classify_macro_regime("2021-02-11", "US")
    assert snap.regime is None and "CAPE" in snap.rationale                # BOOM not ruled out


def test_regime_positive_and_complete_reads_still_classify(monkeypatch):
    _fake_regime_inputs(monkeypatch, vix=35.0)
    assert mr.classify_macro_regime("2020-03-15", "US").regime == mr.REGIME_CRISIS
    _fake_regime_inputs(monkeypatch, vix=20.0, rec=0.0, cpi=2.0, spread=1.0, cape=30.0)
    snap = mr.classify_macro_regime("2021-02-11", "US")
    assert snap.regime == mr.REGIME_EXPANSION
    _fake_regime_inputs(monkeypatch, vix=20.0, rec=0.0, cpi=5.0, spread=None, cape=None, gdp_yoy=1.2, gdp_quarter=-0.1)
    assert mr.classify_macro_regime("2021-08-21", "US").regime == mr.REGIME_STAGFLATION


def test_stagflation_needs_a_stagnating_economy_beside_the_inflation(monkeypatch):
    """His definition (course-pdf-28 p.13): "eine Stagflation von einer
    stagnierenden Wirtschaft, bei gleichzeitig hoher Inflation". CPI above 4%
    alone named it until 2026-11-14, with real GDP up 12% on the year."""
    _fake_regime_inputs(monkeypatch, vix=20.0, rec=0.0, cpi=5.3, spread=1.2, cape=37.4, gdp_yoy=12.2, gdp_quarter=1.6)
    snap = mr.classify_macro_regime("2021-08-21", "US")
    assert snap.regime == mr.REGIME_EXPANSION
    assert "CPI YoY +5.3% is high, but the economy is growing" in snap.rationale
    _fake_regime_inputs(monkeypatch, vix=20.0, rec=0.0, cpi=5.3, spread=-0.4, cape=37.4, gdp_yoy=1.7, gdp_quarter=-0.1)
    snap = mr.classify_macro_regime("2022-09-15", "US")
    assert snap.regime == mr.REGIME_STAGFLATION and "stagnating economy" in snap.rationale
    assert snap.rationale.startswith("Inverted yield curve (-0.40)")
    _fake_regime_inputs(monkeypatch, vix=20.0, rec=0.0, cpi=5.3, spread=1.0, cape=37.4, gdp_yoy=None, gdp_quarter=None)
    snap = mr.classify_macro_regime("2021-08-21", "US")
    assert snap.regime is None and "real GDP growth" in snap.rationale
    assert mr._stagnating(2.0, None) is None and mr._stagnating(-0.5, None) is True
    assert mr._stagnating(-2.5, 1.0) is True and mr._stagnating(1.0, 0.3) is False


@pytest.mark.live
def test_us_real_gdp_growth_is_on_the_year_as_published():
    """The dossier's "Real GDP Growth YoY" read the quarter's annualised change
    (A191RL1Q225SBEA): 4.0% at 2021-02-11, when 2020-Q4 real GDP stood 2.5% below
    2019-Q4 as published that day."""
    assert mr._real_gdp_growth_pct("2021-02-11", "US") == pytest.approx(-2.46, abs=0.01)
    assert mr._real_gdp_quarter_change_pct("2021-02-11", "US") == pytest.approx(0.99, abs=0.01)


def test_the_us_recession_test_reads_the_real_time_probability_not_nbers_lagged_dating(monkeypatch):
    """2026-10-15: NBER announced the 2020 trough on 2021-07-19, so USREC as
    published stayed 1 through the recovery and 2021-02-11 classified
    RECESSION, where the real-time probability published that day read 0.3%."""
    _fake_regime_inputs(monkeypatch, vix=21.0, rec=1.0, cpi=1.4, spread=1.1, cape=34.5, prob=("2020-12", 0.28))
    snap = mr.classify_macro_regime("2021-02-11", "US")
    assert snap.regime == mr.REGIME_EXPANSION
    assert "real-time recession probability 0.3% for 2020-12" in snap.rationale
    assert "NBER had dated no trough" in snap.rationale, "the flag stays as what the dating had announced"
    _fake_regime_inputs(monkeypatch, vix=25.0, rec=1.0, cpi=1.0, prob=("2008-06", 87.16))
    snap = mr.classify_macro_regime("2008-07-15", "US")
    assert snap.regime == mr.REGIME_RECESSION and snap.rationale.startswith("Real-time recession probability 87.2%")
    _fake_regime_inputs(monkeypatch, vix=25.0, rec=0.0, cpi=1.0, prob=("2008-06", 50.0))
    assert mr.classify_macro_regime("2008-07-15", "US").regime == mr.REGIME_RECESSION, "50% is the likelier state"


def test_without_the_probability_the_us_reads_nbers_flag_and_says_so(monkeypatch):
    _fake_regime_inputs(monkeypatch, vix=21.0, rec=1.0, cpi=1.4, cape=34.5, prob=None)
    snap = mr.classify_macro_regime("2021-02-11", "US")
    assert snap.regime == mr.REGIME_RECESSION
    assert "NBER-dated business-cycle contraction (FRED USREC) active" in snap.rationale
    assert "the real-time recession probability was unavailable" in snap.rationale
    _fake_regime_inputs(monkeypatch, vix=21.0, rec=None, cpi=1.4, cape=34.5, prob=None)
    assert mr.classify_macro_regime("2021-02-11", "US").regime is None


def test_germany_reads_its_own_indicator_and_no_us_probability(monkeypatch):
    _fake_regime_inputs(monkeypatch, vix=21.0, rec=1.0, cpi=1.4, cape=34.5, prob=("2020-12", 0.28))
    snap = mr.classify_macro_regime("2021-02-11", "DE")
    assert snap.regime == mr.REGIME_RECESSION and "OECD peak-to-trough" in snap.rationale
    assert "Chauvet" not in snap.rationale


def test_unknown_country_is_not_read_as_the_us():
    for country in (None, ""):
        assert mr.series_id_for("cpi_index", country) is None
        assert mr._term_spread("2021-02-11", country) is None
        assert mr.get_point_in_time_recession_probability("2021-02-11", country) is None
    assert mr.series_id_for("cpi_index", "US") == "CPIAUCSL"
    assert mr.series_id_for("ppi_commodities", None) == "PPIACO"   # market-wide by design


def test_policy_rate_change_follows_the_company_economy(monkeypatch):
    """The snapshot's `fed_funds_rate` level was already the ECB rate for DE while its YoY change
    was still the US Fed's."""
    ecb = {d: -0.40 for d in pd.date_range("2018-05-01", "2018-06-10", freq="D").strftime("%Y-%m-%d")}
    ecb.update({d: -0.50 for d in pd.date_range("2019-05-01", "2019-05-28", freq="D").strftime("%Y-%m-%d")})
    fed = {"2018-04-01": 1.69, "2018-05-01": 1.70, "2019-04-01": 2.42, "2019-05-01": 2.38, "2019-06-01": 2.40}
    _fake_fred(monkeypatch, {"ECBDFR": ecb, "FEDFUNDS": fed})
    assert mr.get_point_in_time_fed_funds_change_yoy("2019-05-28", "DE") == pytest.approx(-0.10)
    assert mr.get_point_in_time_fed_funds_change_yoy("2019-05-28", "US") == pytest.approx(2.42 - 1.69)
    assert mr.get_point_in_time_fed_funds_change_yoy("2019-05-28", None) is None


def test_macro_snapshot_under_total_outage_is_unavailable_not_a_regime(monkeypatch):
    monkeypatch.setattr(mr, "fetch_fred_full_series", lambda sid: {})
    monkeypatch.setattr(mr, "fetch_world_bank_full_series", lambda code, country: {})
    monkeypatch.setattr(mr, "get_point_in_time_vix", lambda d: None)
    monkeypatch.setattr(mr, "fetch_shiller_cape_series", lambda: {})
    monkeypatch.setattr(mr, "fetch_shiller_dividend_yield_series", lambda: {})
    monkeypatch.setattr(mr, "fetch_shiller_price_series", lambda: {})
    monkeypatch.setattr(mr, "fetch_shiller_quarterly_earnings_series", lambda: {})
    monkeypatch.setattr(mr, "_get_krbn_hist_df", lambda: None)
    monkeypatch.setattr(mr, "_q_ratio_series_cache", None)
    snap = mr.build_real_macro_snapshot("2021-02-11", "US")
    assert snap["eci_series_id"] == "ECIALLCIV"   # which wage series, even when its value is missing
    assert snap["fed_funds_series_id"] == "FEDFUNDS"
    assert snap["regime"] is None
    assert snap["sp500_pe_ratio"] is None and snap["sp500_pe_ratio_provenance"] == mr.PROVENANCE_UNAVAILABLE
    assert snap["sp500_pe_basis"] is None
    for key in ("gdp_growth_rate", "fed_funds_rate", "cpi_inflation_rate", "vix_index", "shiller_cape_pe",
                "q_ratio", "buffett_ratio_pct", "eci_yoy", "fed_funds_change_yoy", "carbon_price_yoy_pct",
                "sp500_dividend_yield_pct", "sp500_dividend_yield_zscore"):
        assert snap[key] is None, key


def test_monetary_position_is_unknown_when_an_input_is_missing(monkeypatch):
    """It used to fall through to NEUTRAL / "no binding constraint on further easing" with an
    input missing -- an absence of evidence reported as a finding."""
    monkeypatch.setattr(mr, "get_point_in_time_fred_value", lambda sid, d: None)
    monkeypatch.setattr(mr, "get_point_in_time_cpi_yoy", lambda d, c: 2.0)
    monkeypatch.setattr(mr, "get_point_in_time_m2_yoy", lambda d, c: 3.0)
    monkeypatch.setattr(mr, "get_point_in_time_central_bank_assets_yoy", lambda d, c: None)
    monkeypatch.setattr(mr, "get_point_in_time_central_bank_assets_3m", lambda d, c: None)
    pos = mr.get_monetary_cycle_position("2021-02-11", "US")
    assert pos["position"] == "UNKNOWN"
    note = mr.format_monetary_cycle_position(pos)
    assert "no binding constraint" not in note and "policy rate not measured" in note

    monkeypatch.setattr(mr, "get_point_in_time_fred_value", lambda sid, d: 2.0)
    assert mr.get_monetary_cycle_position("2021-02-11", "US")["position"] == "NEUTRAL"
    # Two measured constraints settle it even with M2 missing.
    monkeypatch.setattr(mr, "get_point_in_time_fred_value", lambda sid, d: 0.25)
    monkeypatch.setattr(mr, "get_point_in_time_cpi_yoy", lambda d, c: 5.0)
    monkeypatch.setattr(mr, "get_point_in_time_m2_yoy", lambda d, c: None)
    assert mr.get_monetary_cycle_position("2021-08-21", "US")["position"] == "VICIOUS_OR_TURNING"


@pytest.mark.live
def test_regime_trajectory_does_not_claim_no_change_off_a_missing_read(monkeypatch):
    blank = mr.MacroRegimeSnapshot(as_of_date="x", regime=None, rationale="UNAVAILABLE: test",
                                   vix_index=None, cpi_yoy_pct=None, yield_spread_10y_2y=None,
                                   fed_funds_rate=None, recession_indicator=None, shiller_cape_pe=None,
                                   cape_provenance=mr.PROVENANCE_UNAVAILABLE)
    monkeypatch.setattr(mr, "classify_macro_regime", lambda d, c: blank)
    monkeypatch.setattr(mr, "_rolling_level_series", lambda sid, d, n: {})
    traj = mr.get_regime_trajectory("2021-02-11", "US")
    assert traj["regime_changed_in_window"] is None
    note = mr.format_regime_trajectory(traj)
    assert "CHANGED_IN_WINDOW: UNAVAILABLE" in note and "REGIME_NOW (US series): UNAVAILABLE" in note
    with pytest.raises(ValueError):
        mr.get_regime_trajectory("2021-02-11", "US", lookbacks_months=())


@pytest.mark.live
def test_fred_answers_the_request_exactly_as_the_engine_sends_it(monkeypatch):
    """Every cache bypassed, as on a cold run, which asks FRED for every series.
    On 2026-10-06 a custom User-Agent made FRED's edge withhold every answer:
    each request sat out its timeout, a cold suite ran for hours, and the warm
    local suite passed because it never asked."""
    import time
    monkeypatch.setattr(mr, "_fred_series_cache", {})
    monkeypatch.setattr(mr.GLOBAL_DUCKDB_CACHE, "get_macro_series", lambda key: None)
    monkeypatch.setattr(mr.GLOBAL_DUCKDB_CACHE, "store_macro_series", lambda key, series: None)
    started = time.monotonic()
    series = mr.fetch_fred_full_series("DGS10")
    assert series, "FRED answered nothing"
    assert time.monotonic() - started < 30, "FRED answered only after retries: it is refusing the request"


def test_the_credit_cycle_is_read_from_lending_standards_spreads_and_financial_conditions(monkeypatch):
    """2026-10-15: Factor 1's "What phase is the credit cycle in?" had no series."""
    monkeypatch.setattr(mr, "get_point_in_time_fred_history",
                        lambda sid, d: {"2020-10-01": 37.7, "2021-01-01": 5.5} if sid == "DRTSCILM" else {})
    obs = {("BAA10Y", "2021-02-11"): ("2021-02-10", 2.16), ("BAA10Y", "2020-02-12"): ("2020-02-11", 2.05),
           ("NFCI", "2021-02-11"): ("2021-02-05", -0.62)}
    monkeypatch.setattr(mr, "get_point_in_time_fred_observation", lambda sid, d: obs.get((sid, d)))
    fact, prov = mr.credit_cycle_fact("2021-02-11", "US")
    assert prov == mr.PROVENANCE_REAL
    assert "banks net tightening C&I lending standards +5.5% in the survey for 2021-01 (previous survey, " \
           "2020-10: +37.7%)" in fact
    assert "2.16pp on 2021-02-10 (a year earlier, 2020-02-11: 2.05pp)" in fact
    assert "financial conditions index -0.62 for the week of 2021-02-05" in fact
    assert mr.credit_cycle_fact("2021-09-17", "DE") == (None, "UNAVAILABLE_NON_US_ECONOMY")
    monkeypatch.setattr(mr, "get_point_in_time_fred_history", lambda sid, d: {})
    monkeypatch.setattr(mr, "get_point_in_time_fred_observation", lambda sid, d: None)
    assert mr.credit_cycle_fact("2021-02-11", "US") == (None, mr.PROVENANCE_UNAVAILABLE)


def test_factor1_is_told_the_credit_cycle_or_why_not():
    from src.workflows.macro import evaluate_factor_1_sector_wind
    from tests.measured_fixtures import measured_market, measured_macro
    from tests.measuring_router import MeasuringRouter, _StubDossier
    for macro, expected in (
            (measured_macro(credit_cycle_fact="banks net tightening ... [DRTSCILM]", credit_cycle_provenance="REAL"),
             "CREDIT_CYCLE (as published on the date): banks net tightening ... [DRTSCILM]"),
            (measured_macro(credit_cycle_provenance="UNAVAILABLE_NON_US_ECONOMY"),
             "CREDIT_CYCLE (as published on the date): UNAVAILABLE -- the credit series read here are US series")):
        router = MeasuringRouter()
        evaluate_factor_1_sector_wind(measured_market(ticker="XYZ", sector="Industrials"), macro,
                                      router=router, dossier=_StubDossier())
        assert expected in router.measured


def test_the_federal_deficit_is_twelve_months_of_the_treasury_statement_against_gdp(monkeypatch):
    """2026-10-15: Factor 9 had the debt ratio and no deficit."""
    mts = {f"2019-{m:02d}-01": -80000.0 for m in range(2, 13)}
    mts.update({"2020-01-01": -30000.0})
    mts.update({f"2020-{m:02d}-01": -250000.0 for m in range(2, 13)})
    mts.update({"2021-01-01": -160000.0})
    monkeypatch.setattr(mr, "get_point_in_time_fred_history", lambda sid, d: mts if sid == "MTSDS133FMS" else {})
    obs = {"GDP": ("2020-10-01", 21479.5), "FYFSGDA188S": ("2020-01-01", -14.96)}
    monkeypatch.setattr(mr, "get_point_in_time_fred_observation", lambda sid, d: obs.get(sid))
    fact, prov = mr.fiscal_deficit_fact("2021-02-11", "US")
    assert prov == mr.PROVENANCE_REAL
    assert "over the 12 months to 2021-01: -2,910.0bn USD = -13.5% of GDP (2020-10 quarter, annual rate)" in fact
    assert "the 12 months before: -910.0bn USD" in fact and "fiscal year 2020: -15.0% of GDP" in fact
    assert mr.fiscal_deficit_fact("2021-09-17", "DE") == (None, "UNAVAILABLE_NON_US_ECONOMY")


def test_factor9_is_told_the_deficit():
    from src.workflows.macro import evaluate_factor_9_government
    from tests.measured_fixtures import measured_market, measured_macro
    from tests.measuring_router import MeasuringRouter, _StubDossier
    router = MeasuringRouter()
    evaluate_factor_9_government(measured_market(ticker="XYZ", sector="Industrials"),
                                 measured_macro(fiscal_deficit_fact="over the 12 months to 2021-01: -3,478.6bn USD",
                                                fiscal_deficit_provenance="REAL"),
                                 router=router, dossier=_StubDossier())
    assert "FEDERAL_DEFICIT (as published on the date): over the 12 months to 2021-01: -3,478.6bn USD" in router.measured


def test_military_expenditure_is_the_latest_year_sipri_had_published(monkeypatch):
    """A year counts as known from July 1 of the year after it (SIPRI publishes at
    the end of April; the World Bank carries it from mid-year)."""
    series = {"WLD": {"2014": 1700e9, "2018": 1806e9, "2019": 1857e9, "2020": 1934e9},
              "USA": {"2018": 682e9, "2019": 734e9}, "CHN": {}, "RUS": {"2019": 65e9}}
    monkeypatch.setattr(mr, "fetch_world_bank_full_series", lambda ind, code: series[code])
    fact, prov = mr.military_expenditure_fact("2021-02-11")
    assert prov == mr.PROVENANCE_REAL
    assert "world 1,857bn USD in 2019 (+2.8% on 2018, +1.8% a year since 2014)" in fact
    assert "the US 734bn USD in 2019 (+7.6% on 2018)" in fact and "Russia 65bn USD in 2019" in fact
    assert "China" not in fact, "no figure, no line"
    assert "1,934bn" not in mr.military_expenditure_fact("2021-06-30")[0], "2020 is not known before July 2021"
    assert "world 1,934bn USD in 2020" in mr.military_expenditure_fact("2021-07-01")[0]
    monkeypatch.setattr(mr, "fetch_world_bank_full_series", lambda ind, code: {})
    assert mr.military_expenditure_fact("2021-02-11") == (None, mr.PROVENANCE_UNAVAILABLE)


def test_a_defence_company_is_shown_military_expenditure_and_no_one_else_is(monkeypatch):
    monkeypatch.setenv("HOMM_CURRENCY_MOMENTUM", "0")   # its figure reads FRED and Yahoo; not this test's subject
    from src.workflows.macro import evaluate_factor_2_demographics, evaluate_factor_6_industry_success
    from tests.measured_fixtures import measured_market, measured_macro
    from tests.measuring_router import MeasuringRouter, _StubDossier
    milex = dict(military_expenditure_fact="world 1,857bn USD in 2019", military_expenditure_provenance="REAL")
    for industry, shown in (("Aerospace & Defense", True), ("Packaged Foods", False)):
        market = measured_market(ticker="XYZ", sector="Industrials", industry=industry,
                                 **(milex if shown else {}))
        for evaluate in (evaluate_factor_2_demographics, evaluate_factor_6_industry_success):
            router = MeasuringRouter()
            evaluate(market, measured_macro(), router=router, dossier=_StubDossier())
            assert ("WORLD_MILITARY_EXPENDITURE: world 1,857bn USD in 2019" in router.measured) == shown, \
                (industry, evaluate.__name__)


def test_the_wage_series_follows_the_listing_country():
    """Factor 8's wage term is a level of the company's own economy (2026-10-25):
    the US ECI for a US listing, OECD hourly earnings for a German or Swedish
    one (every country by the same OECD codes since the same day), and no
    series -- UNAVAILABLE, never the US figure -- for a country FRED has none
    for, or an unknown one."""
    assert mr.series_id_for("employment_cost_index", "US") == "ECIALLCIV"
    assert mr.series_id_for("employment_cost_index", "DE") == "DEUHOUREAQISMEI"
    assert mr.series_id_for("employment_cost_index", "SE") == "SWEHOUREAQISMEI"
    assert mr.series_id_for("employment_cost_index", "HK") is None
    assert mr.series_id_for("employment_cost_index", None) is None


def test_wage_growth_reads_the_series_of_its_country(monkeypatch):
    asked = []
    monkeypatch.setattr(mr, "_get_point_in_time_yoy", lambda sid, d: asked.append((sid, d)) or 2.5)
    assert mr.get_point_in_time_eci_yoy("2019-05-28", "DE") == 2.5
    assert mr.get_point_in_time_eci_yoy("2019-05-28", "SE") == 2.5
    assert mr.get_point_in_time_eci_yoy("2019-05-28", "HK") is None
    assert asked == [("DEUHOUREAQISMEI", "2019-05-28"), ("SWEHOUREAQISMEI", "2019-05-28")]


@pytest.mark.live
def test_german_wage_growth_as_published():
    """DEUHOUREAQISMEI as published on 2019-05-28 (ALFRED vintage 2019-05-22):
    its latest quarter was 2018-Q4, 108.63 against 105.52 a year earlier."""
    yoy = mr.get_point_in_time_eci_yoy("2019-05-28", "DE")
    assert yoy is not None and 2.0 < yoy < 4.0


def test_the_balance_sheet_line_gives_the_year_and_the_latest_months_without_a_verdict():
    """A rise on the year can be purchases that ended months ago: the line said
    "easing through asset purchases continues" whenever the year was up
    (2026-11-14). It now gives the latest three months beside the year."""
    pos = {"available": True, "fed_funds_pct": -0.4, "cpi_yoy_pct": 2.1, "m2_yoy_pct": 4.7, "constraints": [],
           "missing": [], "position": "AT_FLOOR", "country": "DE", "central_bank_assets_yoy_pct": 2.87,
           "central_bank_assets_3m_pct": 0.01}
    line = mr.format_monetary_cycle_position(pos)
    assert "central-bank total assets +2.87% YoY and +0.01% over the latest three months" in line
    assert "purchases continue" not in line
    pos["central_bank_assets_3m_pct"] = None
    assert "the latest three months UNAVAILABLE" in mr.format_monetary_cycle_position(pos)
