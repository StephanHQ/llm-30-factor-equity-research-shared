"""
Sum-of-the-Parts (SOTP) Segment Valuation Engine.
Values each reported operating segment at a caller-supplied multiple of the
segment's own measured revenue, EBIT, EBITDA or earnings, and aggregates them.

REAL SEGMENTS OR NOTHING (changed 2026-09-26). This engine used to carry
CASE_STUDY_SOTP_PROFILES -- hand-written segment revenues, margins, peer
multiples and conglomerate premiums for three of the course case studies -- and
for every other ticker it built a "single consolidated unit" valued at a fixed
10.0x, estimated a missing share count as revenue x 1.5 / price, and turned EBIT
into EBITDA by multiplying by 1.35. It also valued any segment named
"Aeronautics" with a special blend written for one case study. All of that is
gone. `evaluate_sotp` now returns None unless the caller supplies real reported
segments carrying the measurement their valuation metric needs, a positive share
count and a positive price. A one-line "SOTP" of the consolidated company is not
a sum of parts, and a segment without its own EBITDA cannot be valued on
EV/EBITDA without inventing one.

UNITS. Segment figures (revenue, ebitda, net_income) are in MILLIONS of the
reporting currency, the convention src/screening/category_classifier.py already
converts to. total_debt, cash_and_equivalents and shares_outstanding are raw
units, as they come off the financial statements.
"""

import logging
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class SOTPSegment(BaseModel):
    """Standalone financial profile and target valuation for an operating division."""
    segment_name: str
    segment_description: str
    revenue: float
    revenue_share_pct: float
    operating_income: float
    operating_margin_pct: float
    valuation_metric_type: str  # "P_E", "EV_EBITDA", "P_S", "EV_EBIT" -- required, never assumed
    assigned_peer_multiple: float
    implied_segment_value: float
    segment_rationale: str = ""


class SOTPValuationResult(BaseModel):
    """Comprehensive Sum-of-the-Parts valuation schedule and aggregation."""
    ticker: str
    valuation_date: Optional[str] = None
    # Not known to this engine: segment figures arrive without a currency, so
    # none is claimed (this used to default to "USD" for every company).
    currency: Optional[str] = None
    current_share_price: float
    shares_outstanding: float
    segments: List[SOTPSegment]
    total_segment_enterprise_value: float
    total_debt: float
    cash_and_equivalents: float
    net_debt: float
    non_operating_liabilities_or_pension: Optional[float] = None  # not measured; never assumed zero
    conglomerate_adjustment_pct: float = 0.0  # Positive = Synergy premium, Negative = Conglomerate discount
    adjusted_equity_value: float
    implied_sotp_fair_value_per_share: float
    sotp_upside_downside_pct: float
    model_summary: str = ""
    segment_provenance: str = Field(
        default="",
        description=(
            "Where the segment table came from. Only reported operating segments "
            "supplied by the caller are valued; there is no hand-written preset and "
            "no single-segment fallback (evaluate_sotp returns None instead). The "
            "PDF export once credited every source to 'SEC Form 10-K, Note 22'."
        ),
    )


# The measurement each valuation metric is a multiple of. A segment whose
# metric needs a measurement it does not carry cannot be valued.
_METRIC_BASIS = {
    "EV_EBITDA": "ebitda",
    "EV_EBIT": "operating_income",
    "P_S": "revenue",
    "P_E": "net_income",
}


def _positive(v: Any) -> Optional[float]:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f > 0 else None


class SOTPEngine:
    """Sum-of-the-Parts valuation from real reported segments only."""

    @classmethod
    def evaluate_sotp(
        cls,
        ticker: str,
        current_price: Optional[float],
        shares_outstanding: Optional[float],
        total_debt: Optional[float],
        cash_and_equivalents: Optional[float],
        total_revenue: Optional[float],
        total_operating_income: Optional[float],
        valuation_date: Optional[str] = None,
        custom_segments: Optional[List[Dict[str, Any]]] = None,
    ) -> Optional[SOTPValuationResult]:
        """
        Sum-of-the-Parts over `custom_segments`, or None when no honest SOTP can
        be computed. Each segment dict needs segment_name, revenue (millions),
        operating_margin_pct, assigned_peer_multiple, valuation_metric_type, and
        the measurement that metric multiplies (see _METRIC_BASIS): `ebitda` or
        `net_income` in millions where the metric requires it.

        total_revenue and total_operating_income are accepted for signature
        compatibility; the aggregate is built from the segments alone.
        """
        t = ticker.upper()
        if not custom_segments:
            logger.info("%s: no reported operating segments supplied; SOTP UNAVAILABLE", t)
            return None
        price = _positive(current_price)
        shares = _positive(shares_outstanding)
        if price is None or shares is None:
            logger.info("%s: SOTP needs a positive price and share count; UNAVAILABLE", t)
            return None
        if total_debt is None or cash_and_equivalents is None:
            logger.info("%s: SOTP needs measured debt and cash for net debt; UNAVAILABLE", t)
            return None

        parsed_segments: List[SOTPSegment] = []
        valued: List[Dict[str, Any]] = []
        for s in custom_segments:
            name = s.get("segment_name")
            rev = _positive(s.get("revenue"))
            multiple = _positive(s.get("assigned_peer_multiple"))
            # No assumed method: a segment that does not name its valuation
            # metric is not valued (it used to be taken as EV/EBITDA).
            m_type = s.get("valuation_metric_type")
            try:
                margin = float(s["operating_margin_pct"])
            except (KeyError, TypeError, ValueError):
                margin = None
            basis_key = _METRIC_BASIS.get(m_type) if isinstance(m_type, str) else None
            if not name or rev is None or multiple is None or margin is None or basis_key is None:
                logger.info("%s: segment %r lacks a revenue, margin, multiple or known metric; "
                            "SOTP UNAVAILABLE", t, name)
                return None
            ebit = rev * (margin / 100.0)
            basis = {"revenue": rev, "operating_income": ebit}.get(basis_key)
            if basis is None:
                raw = s.get(basis_key)
                try:
                    basis = float(raw) if raw is not None else None
                except (TypeError, ValueError):
                    basis = None
            if basis is None:
                logger.info("%s: segment %r is valued on %s but carries no %s; SOTP UNAVAILABLE",
                            t, name, m_type, basis_key)
                return None
            valued.append({"s": s, "name": name, "rev": rev, "margin": margin, "ebit": ebit,
                           "multiple": multiple, "m_type": m_type,
                           "value": max(0.0, basis * multiple)})

        tot_rev_sum = sum(v["rev"] for v in valued)
        total_ev = 0.0
        for v in valued:
            total_ev += v["value"]
            parsed_segments.append(
                SOTPSegment(
                    segment_name=v["name"],
                    segment_description=v["s"].get("segment_description", ""),
                    revenue=round(v["rev"], 2),
                    revenue_share_pct=round((v["rev"] / tot_rev_sum) * 100.0, 1),
                    operating_income=round(v["ebit"], 2),
                    operating_margin_pct=round(v["margin"], 1),
                    valuation_metric_type=v["m_type"],
                    assigned_peer_multiple=v["multiple"],
                    implied_segment_value=round(v["value"], 2),
                    segment_rationale=v["s"].get("segment_rationale", ""),
                )
            )

        # No conglomerate premium or discount is applied: the per-case values
        # that used to sit here were part of the hand-written presets.
        adj_pct = 0.0
        adjusted_ev = total_ev * (1.0 + (adj_pct / 100.0))

        # Segments are in millions; the balance sheet and share count are raw.
        net_debt_m = (total_debt - cash_and_equivalents) / 1e6
        equity_val_m = max(0.0, adjusted_ev - net_debt_m)
        fair_value = round((equity_val_m * 1e6) / shares, 2)
        upside = round(((fair_value - price) / price) * 100.0, 1)

        summary = (
            f"SOTP Valuation for {t}: {len(parsed_segments)} reported operating segments aggregate "
            f"to Total Enterprise Value of {total_ev:,.0f}M (no conglomerate adjustment). "
            f"Implied SOTP Fair Value is {fair_value:,.2f} per share vs Current Price "
            f"{price:,.2f} ({upside:+.1f}%)."
        )

        return SOTPValuationResult(
            ticker=t,
            valuation_date=valuation_date,
            current_share_price=price,
            shares_outstanding=shares,
            segments=parsed_segments,
            total_segment_enterprise_value=round(total_ev, 2),
            total_debt=round(total_debt, 2),
            cash_and_equivalents=round(cash_and_equivalents, 2),
            net_debt=round(net_debt_m, 2),
            conglomerate_adjustment_pct=adj_pct,
            adjusted_equity_value=round(equity_val_m, 2),
            implied_sotp_fair_value_per_share=fair_value,
            sotp_upside_downside_pct=upside,
            model_summary=summary,
            segment_provenance="Reported operating segments (supplied by the caller)",
        )
