"""
Cross-Sectional Peer Benchmarking Matrix Engine.
Builds a valuation comparison across P/E, P/B, P/S, EV/Sales, EV/EBITDA,
Price/FCF, operating margin and ROIC in the shape of Florian Homm's Factor 11
tables -- from real, caller-supplied multiples only.

WHAT THIS ENGINE DOES NOT DO (changed 2026-09-26). It used to carry
CASE_STUDY_PEER_SETS, a hand-written table of peers and their multiples for the
six course case studies, and for every other ticker it invented a peer set:
"PEER-1"/"PEER-2" rows whose multiples were the target's own scaled by 1.35x,
1.5x and so on, fixed margins and ROICs, and a target row padded with an EV/Sales
of P/S x 1.2, a P/FCF of P/E x 1.1, a 15% operating margin and a 12% ROIC. Both
are gone. This engine fetches nothing: it shows the target's multiples exactly as
the caller measured them, and it computes peer medians only from peer rows the
caller supplies together with their provenance. Without them the result says
so -- no peer rows, no medians, no discount -- identically for every ticker.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
import statistics


class PeerCompetitorRow(BaseModel):
    """Financial and valuation multiples row for a single competitor."""
    ticker: str
    company_name: Optional[str] = None
    is_target_company: bool = False
    forward_pe: Optional[float] = None
    trailing_pe: Optional[float] = None
    price_to_book: Optional[float] = None
    price_to_sales: Optional[float] = None  # KUV
    ev_to_sales: Optional[float] = None
    ev_to_ebitda: Optional[float] = None
    price_to_fcf: Optional[float] = None
    operating_margin_pct: Optional[float] = None
    roic_pct: Optional[float] = None
    net_debt_to_ebitda: Optional[float] = None


class PeerBenchmarkingMatrix(BaseModel):
    """Cross-sectional benchmarking schedule. Medians and discounts are None
    unless real peer rows were supplied (see peer_set_provenance)."""
    target_ticker: str
    target_company_name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    valuation_date: Optional[str] = None
    # Multiples are unitless and this engine is told no reporting currency, so
    # none is claimed (this used to default to "USD" for every company).
    currency: Optional[str] = None
    peers: List[PeerCompetitorRow]
    median_forward_pe: Optional[float] = None
    # The P/E compared (2026-10-18): trailing for the company and its peers alike,
    # the multiple the peers are measured on; a forward P/E against trailing ones
    # would compare two different quantities.
    median_trailing_pe: Optional[float] = None
    median_price_to_book: Optional[float] = None
    median_price_to_sales: Optional[float] = None
    median_ev_to_sales: Optional[float] = None
    median_ev_to_ebitda: Optional[float] = None
    median_price_to_fcf: Optional[float] = None
    target_pe_discount_pct: Optional[float] = None
    target_ev_ebitda_discount_pct: Optional[float] = None
    matrix_summary: str = ""
    peer_set_provenance: str = Field(
        default="UNAVAILABLE",
        description=(
            "Where the peer rows came from, as stated by the caller that supplied "
            "them; 'UNAVAILABLE' when no real peer set was supplied, in which case "
            "`peers` holds only the target row and every median/discount is None."
        ),
    )


def _median_of_positive(values: List[Optional[float]]) -> Optional[float]:
    """Median of the strictly positive values, or None when there are none.

    Negative and zero multiples (loss-makers) carry no valuation information in
    a median, which is the same exclusion the previous implementation applied."""
    real = [v for v in values if v is not None and v > 0]
    return round(statistics.median(real), 1) if real else None


def _fmt_x(v: Optional[float]) -> str:
    return f"{v:.1f}x" if v is not None and v > 0 else "N/A"


class PeerMatrixEngine:
    """Cross-sectional peer group valuation from real, supplied multiples."""

    @classmethod
    def build_peer_matrix(
        cls,
        target_ticker: str,
        target_company_name: Optional[str],
        sector: Optional[str],
        industry: Optional[str],
        current_forward_pe: Optional[float] = None,
        current_trailing_pe: Optional[float] = None,
        current_pb: Optional[float] = None,
        current_ps: Optional[float] = None,
        current_ev_ebitda: Optional[float] = None,
        valuation_date: Optional[str] = None,
        peer_rows: Optional[List[Dict[str, Any]]] = None,
        peer_set_provenance: Optional[str] = None,
    ) -> PeerBenchmarkingMatrix:
        """
        Build the matrix. The target row carries exactly the four multiples
        passed in (None where the caller has none). `peer_rows` -- dicts with
        PeerCompetitorRow's fields -- are used only together with a
        `peer_set_provenance` naming their real source; medians are taken over
        the peers, never over the target itself.
        """
        target_row = PeerCompetitorRow(
            ticker=target_ticker.upper(),
            company_name=target_company_name,
            is_target_company=True,
            forward_pe=current_forward_pe,
            trailing_pe=current_trailing_pe,
            price_to_book=current_pb,
            price_to_sales=current_ps,
            ev_to_ebitda=current_ev_ebitda,
        )

        peers: List[PeerCompetitorRow] = []
        provenance = "UNAVAILABLE"
        if peer_rows and peer_set_provenance and peer_set_provenance != "UNAVAILABLE":
            for p in peer_rows:
                row = PeerCompetitorRow(**{**p, "is_target_company": False})
                if row.ticker.upper() != target_row.ticker:
                    peers.append(row)
            if peers:
                provenance = peer_set_provenance

        med_pe = _median_of_positive([r.trailing_pe for r in peers])
        med_pb = _median_of_positive([r.price_to_book for r in peers])
        med_ps = _median_of_positive([r.price_to_sales for r in peers])
        med_ev_s = _median_of_positive([r.ev_to_sales for r in peers])
        med_ev_e = _median_of_positive([r.ev_to_ebitda for r in peers])
        med_pfcf = _median_of_positive([r.price_to_fcf for r in peers])

        t_pe = target_row.trailing_pe
        t_ev_e = target_row.ev_to_ebitda
        pe_disc = (round(((t_pe - med_pe) / med_pe) * 100.0, 1)
                   if (t_pe is not None and t_pe > 0 and med_pe) else None)
        ev_disc = (round(((t_ev_e - med_ev_e) / med_ev_e) * 100.0, 1)
                   if (t_ev_e is not None and t_ev_e > 0 and med_ev_e) else None)

        if peers:
            pe_part = (f"({pe_disc:+.1f}% discount/premium)" if pe_disc is not None
                       else "(no comparable P/E)")
            ev_part = (f"({ev_disc:+.1f}%)" if ev_disc is not None
                       else "(no comparable EV/EBITDA)")
            summary = (
                f"Peer Benchmarking for {target_company_name} ({target_ticker}) against "
                f"{len(peers)} peers ({provenance}): Target Trailing P/E of {_fmt_x(t_pe)} vs "
                f"Peer Median of {_fmt_x(med_pe)} {pe_part}. EV/EBITDA of {_fmt_x(t_ev_e)} vs "
                f"Peer Median of {_fmt_x(med_ev_e)} {ev_part}."
            )
        else:
            summary = (
                f"Peer Benchmarking UNAVAILABLE for {target_company_name} ({target_ticker}): "
                f"no real peer set was supplied, so no peer medians or relative discounts "
                f"were computed. Target multiples as measured: Trailing P/E {_fmt_x(t_pe)}, "
                f"P/B {_fmt_x(target_row.price_to_book)}, P/S {_fmt_x(target_row.price_to_sales)}, "
                f"EV/EBITDA {_fmt_x(t_ev_e)}."
            )

        return PeerBenchmarkingMatrix(
            target_ticker=target_ticker.upper(),
            target_company_name=target_company_name,
            sector=sector,
            industry=industry,
            valuation_date=valuation_date,
            peers=[target_row] + peers,
            median_trailing_pe=med_pe,
            median_price_to_book=med_pb,
            median_price_to_sales=med_ps,
            median_ev_to_sales=med_ev_s,
            median_ev_to_ebitda=med_ev_e,
            median_price_to_fcf=med_pfcf,
            target_pe_discount_pct=pe_disc,
            target_ev_ebitda_discount_pct=ev_disc,
            matrix_summary=summary,
            peer_set_provenance=provenance,
        )
