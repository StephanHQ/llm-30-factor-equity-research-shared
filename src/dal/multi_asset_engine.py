"""
Multi-Asset Resolution Engine: commodity spot prices, peer-basket multiples and
FX cross-rates, each from a real source or reported as unavailable.

REBUILT 2026-09-26. Everything this module returned used to be typed in, and
each result was stamped with a SHA-256 "integrity" hash over the engine's own
sentence, so it read as verified data:

  * commodities: a registry of "global cash cost", "incentive price", "cycle
    peak", "cycle trough" and "default spot" per commodity, plus a fixed spot
    price substituted for any 2020 or 2021 date; any query that matched nothing
    was answered with uranium's figures. Copper was labelled $/lb against a FRED
    series that publishes USD per metric ton, and the gold and oats series IDs
    do not exist on FRED at all (both return 404).
  * peer baskets: a hand-typed table of P/E, P/B, P/S, EV/EBITDA, margin and
    ROIC for sixteen tickers, and 18.0x / 2.5x / 2.0x / 12.0x / 12% / 10% for
    any other, each with a market cap of $5bn.
  * FX: 1.25 or 1.26 for USD/CAD, 1.18 for EUR/USD, and 1.0 for every other
    pair, with a narrative asserting the company earns in one currency and
    spends in the other.

Now: the commodity registry holds identifiers only (FRED series ID, name, the
unit the series is published in, its frequency), and the spot price is the FRED
observation available on the analysis date. FX is the FRED daily rate on or
before the analysis date. Peer multiples have no point-in-time source wired into
this engine, so a peer basket is reported as unavailable. Nothing is measured
here that the source does not publish: no cost curve, no incentive price, no
cycle levels, no revenue/cost currency split.

A hash is attached only to a quote stating a real observation. An unavailable
result carries an empty hash -- there is nothing to verify.

`as_of_date=None` means "the latest observation", which is correct only for a
live analysis. A historical caller must pass its analysis date.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple

from pydantic import BaseModel, Field

from ..integrity.validator import IntegrityValidator

logger = logging.getLogger(__name__)

PROVENANCE_FRED = "FRED_REAL"
PROVENANCE_UNAVAILABLE = "UNAVAILABLE"


class CommodityPriceCurveResult(BaseModel):
    """Commodity spot price from FRED. The cost-curve fields have no real source
    in this engine and are None; they are kept for schema compatibility."""
    commodity_name: str
    symbol_or_series: str
    current_spot_price: Optional[float] = None
    global_average_cash_cost: Optional[float] = None
    incentive_price_for_new_capacity: Optional[float] = None
    prior_cycle_peak_price: Optional[float] = None
    cycle_trough_price: Optional[float] = None
    unit: str = ""
    is_at_cyclical_trough: Optional[bool] = None
    spot_to_cash_cost_ratio: Optional[float] = None
    spot_to_incentive_ratio: Optional[float] = None
    analysis_narrative: str
    exact_verbatim_quote: str
    sha256_hash: str = ""
    spot_observation_date: Optional[str] = None
    spot_price_provenance: str = PROVENANCE_UNAVAILABLE  # "FRED_REAL" | "UNAVAILABLE"


class PeerMultipleRow(BaseModel):
    """Single competitor valuation and operating metrics row."""
    ticker: str
    company_name: str
    market_cap_usd: Optional[float] = None
    forward_pe: Optional[float] = None
    price_to_book: Optional[float] = None
    price_to_sales: Optional[float] = None
    ev_to_ebitda: Optional[float] = None
    operating_margin_pct: Optional[float] = None
    roic_pct: Optional[float] = None
    is_unprofitable: Optional[bool] = None


class PeerGroupBasketResult(BaseModel):
    """Cross-sectional peer valuation medians. None when no real multiples exist."""
    target_ticker: str
    peers_screened: List[PeerMultipleRow] = Field(default_factory=list)
    median_forward_pe: Optional[float] = None
    median_price_to_book: Optional[float] = None
    median_price_to_sales: Optional[float] = None
    median_ev_ebitda: Optional[float] = None
    median_operating_margin_pct: Optional[float] = None
    median_roic_pct: Optional[float] = None
    summary_verdict: str
    exact_verbatim_quote: str
    sha256_hash: str = ""
    provenance: str = PROVENANCE_UNAVAILABLE


class FXRateResult(BaseModel):
    """FX cross-rate from FRED (units of quote currency per one base currency)."""
    pair_symbol: str
    base_currency: str
    quote_currency: str
    current_rate: Optional[float] = None
    mismatch_impact_narrative: str
    exact_verbatim_quote: str
    sha256_hash: str = ""
    fred_series_id: str = ""
    rate_observation_date: Optional[str] = None
    rate_provenance: str = PROVENANCE_UNAVAILABLE  # "FRED_REAL" | "UNAVAILABLE"


# Commodity -> FRED series. IDENTIFIERS ONLY: series ID, display name, the unit
# FRED publishes the series in, and whether it is monthly. Each was checked
# against FRED on 2026-09-26 (fredgraph.csv returns data; the series page states
# the unit). No price or cost level lives here.
COMMODITY_METRIC_REGISTRY: Dict[str, Dict[str, Any]] = {
    "uranium": {
        "fred_id": "PURANUSDM",   # Global price of Uranium
        "name": "Uranium (U3O8)",
        "unit": "USD per pound",
        "monthly": True,
        "aliases": ("uran", "u3o8"),
    },
    "crude_oil": {
        "fred_id": "DCOILWTICO",  # Crude Oil Prices: West Texas Intermediate (WTI)
        "name": "Crude Oil (WTI)",
        "unit": "USD per barrel",
        "monthly": False,
        "aliases": ("crude", "wti"),
    },
    "copper": {
        "fred_id": "PCOPPUSDM",   # Global price of Copper
        "name": "Copper",
        "unit": "USD per metric ton",
        "monthly": True,
        "aliases": ("copper",),
    },
}

# (base, quote) -> (FRED daily series, invert). The rate returned is units of
# QUOTE per one BASE. DEXCAUS is Canadian dollars per one US dollar; DEXUSEU is
# US dollars per one euro. Both checked against FRED on 2026-09-26.
FX_FRED_SERIES: Dict[Tuple[str, str], Tuple[str, bool]] = {
    ("USD", "CAD"): ("DEXCAUS", False),
    ("CAD", "USD"): ("DEXCAUS", True),
    ("EUR", "USD"): ("DEXUSEU", False),
    ("USD", "EUR"): ("DEXUSEU", True),
}


def _fred_observation(series_id: str, as_of_date: Optional[str],
                      monthly: bool) -> Tuple[Optional[float], Optional[str]]:
    """(value, observation date) of the latest FRED observation usable at
    `as_of_date`, or (None, None).

    A MONTHLY observation is dated the 1st but holds that whole month's average,
    so it is usable only once its month has ended: the latest observation dated
    strictly before the first day of as_of_date's month (the same guard as
    macro_regime.fetch_point_in_time_commodity_spot). A daily observation is
    usable on its own date.
    """
    from .macro_regime import fetch_fred_full_series  # disk-cached, no API key
    try:
        series = fetch_fred_full_series(series_id)
    except Exception as exc:
        logger.warning("FRED %s could not be fetched: %s", series_id, exc)
        return None, None
    if not series:
        return None, None
    if as_of_date:
        cutoff = f"{as_of_date[:7]}-01" if monthly else as_of_date[:10]
        eligible = [d for d in series if (d < cutoff if monthly else d <= cutoff)]
    else:
        eligible = list(series)
    if not eligible:
        return None, None
    obs = max(eligible)
    val = series.get(obs)
    if val is None:
        return None, None
    return float(val), obs


def _match_commodity(query: str) -> Optional[str]:
    q = (query or "").lower().strip()
    if not q:
        return None
    for key, meta in COMMODITY_METRIC_REGISTRY.items():
        if key in q or meta["fred_id"].lower() in q or any(a in q for a in meta["aliases"]):
            return key
    return None


class MultiAssetResolutionEngine:
    """
    Resolves commodity spot prices, peer valuation baskets and currency
    cross-rates from real sources, or reports them unavailable.
    """

    @classmethod
    def resolve_commodity_cost_curve(
        cls,
        commodity_query: str,
        as_of_date: Optional[str] = None,
    ) -> CommodityPriceCurveResult:
        """
        The commodity's FRED spot price on the analysis date. The cost-curve
        fields (cash cost, incentive price, cycle levels) have no real source
        here and stay None; a query naming no registered commodity is
        unavailable rather than answered with another commodity's data.
        """
        key = _match_commodity(commodity_query)
        if key is None:
            reason = (f"no FRED commodity series is registered for {commodity_query!r} "
                      f"(registered: {', '.join(COMMODITY_METRIC_REGISTRY)})")
            return CommodityPriceCurveResult(
                commodity_name=commodity_query,
                symbol_or_series="",
                analysis_narrative=f"Commodity price UNAVAILABLE: {reason}.",
                exact_verbatim_quote=f"UNAVAILABLE: {reason}",
            )

        meta = COMMODITY_METRIC_REGISTRY[key]
        spot, obs_date = _fred_observation(meta["fred_id"], as_of_date, meta["monthly"])
        if spot is None:
            reason = (f"FRED {meta['fred_id']} has no observation usable at "
                      f"{as_of_date or 'the latest date'}, or could not be fetched")
            return CommodityPriceCurveResult(
                commodity_name=meta["name"],
                symbol_or_series=meta["fred_id"],
                unit=meta["unit"],
                analysis_narrative=f"{meta['name']} spot price UNAVAILABLE: {reason}.",
                exact_verbatim_quote=f"UNAVAILABLE: {reason}",
            )

        quote = (f"FRED {meta['fred_id']} ({meta['name']}, {meta['unit']}), "
                 f"observation {obs_date}: {spot:,.4f}")
        narrative = (
            f"{meta['name']} spot price is {spot:,.2f} {meta['unit']} (FRED {meta['fred_id']}, "
            f"observation {obs_date}). No production cost, incentive price or cycle level is "
            f"measured by this engine, so the spot price is not placed on a cost curve."
        )
        return CommodityPriceCurveResult(
            commodity_name=meta["name"],
            symbol_or_series=meta["fred_id"],
            current_spot_price=round(spot, 4),
            unit=meta["unit"],
            analysis_narrative=narrative,
            exact_verbatim_quote=quote,
            sha256_hash=IntegrityValidator.compute_sha256(quote),
            spot_observation_date=obs_date,
            spot_price_provenance=PROVENANCE_FRED,
        )

    @classmethod
    def resolve_peer_group_basket(
        cls,
        target_ticker: str,
        peer_tickers: List[str],
        as_of_date: Optional[str] = None,
    ) -> PeerGroupBasketResult:
        """
        Peer multiples for a basket of tickers. No point-in-time multiples
        source is wired into this engine, so the result is always unavailable:
        no rows, no medians. (Real point-in-time peer multiples are computed in
        src/dal/data_fetcher.py's _real_peer_medians from
        src/dal/fundamentals_history.py; that is the path to wire if this basket
        is ever needed.)
        """
        requested = [t.upper() for t in peer_tickers if t and t.upper() != target_ticker.upper()]
        reason = (f"no point-in-time peer multiples source is wired into this engine; "
                  f"requested basket for {target_ticker.upper()}: "
                  f"{', '.join(requested) if requested else 'none'}")
        return PeerGroupBasketResult(
            target_ticker=target_ticker.upper(),
            summary_verdict=f"Peer multiples UNAVAILABLE: {reason}.",
            exact_verbatim_quote=f"UNAVAILABLE: {reason}",
        )

    @classmethod
    def resolve_fx_currency_mismatch(
        cls,
        base_currency: str,
        quote_currency: str,
        as_of_date: Optional[str] = None,
    ) -> FXRateResult:
        """
        The FRED daily cross-rate, in units of `quote_currency` per one
        `base_currency`, on or before the analysis date. Only the rate is
        measured: the company's revenue and cost currency split is not, so no
        margin effect is inferred from it. Both currencies are required -- the
        pair used to default to USD/CAD, one case study's currency exposure.
        """
        base, quote_c = base_currency.upper(), quote_currency.upper()
        pair = f"{base}{quote_c}"
        entry = FX_FRED_SERIES.get((base, quote_c))
        if entry is None:
            reason = f"no FRED series is registered for {base}/{quote_c}"
            return FXRateResult(
                pair_symbol=pair, base_currency=base, quote_currency=quote_c,
                mismatch_impact_narrative=f"FX rate UNAVAILABLE: {reason}.",
                exact_verbatim_quote=f"UNAVAILABLE: {reason}",
            )

        series_id, invert = entry
        raw, obs_date = _fred_observation(series_id, as_of_date, monthly=False)
        if raw is None or raw <= 0:
            reason = (f"FRED {series_id} has no observation usable at "
                      f"{as_of_date or 'the latest date'}, or could not be fetched")
            return FXRateResult(
                pair_symbol=pair, base_currency=base, quote_currency=quote_c,
                fred_series_id=series_id,
                mismatch_impact_narrative=f"FX rate UNAVAILABLE: {reason}.",
                exact_verbatim_quote=f"UNAVAILABLE: {reason}",
            )

        rate = round(1.0 / raw, 6) if invert else round(raw, 6)
        derivation = f"1 / {raw:.4f}" if invert else f"{raw:.4f}"
        quote = (f"FRED {series_id}, observation {obs_date}: {base}/{quote_c} = {rate:.4f} "
                 f"({quote_c} per 1 {base}; {derivation})")
        narrative = (
            f"FX {base}/{quote_c} = {rate:.4f} {quote_c} per {base} (FRED {series_id}, "
            f"observation {obs_date}). The company's revenue and cost currency split is not "
            f"measured by this engine, so no margin effect is inferred from the rate."
        )
        return FXRateResult(
            pair_symbol=pair,
            base_currency=base,
            quote_currency=quote_c,
            current_rate=rate,
            mismatch_impact_narrative=narrative,
            exact_verbatim_quote=quote,
            sha256_hash=IntegrityValidator.compute_sha256(quote),
            fred_series_id=series_id,
            rate_observation_date=obs_date,
            rate_provenance=PROVENANCE_FRED,
        )
