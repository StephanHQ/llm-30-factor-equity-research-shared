"""Industry-level operating momentum, in numbers, for Homm's Factor 6.

WHY THIS EXISTS
Factor 6 asks what an industry's success factors are and which way their
momentum runs. Measured across the six case studies on 2026-09-15, the step kept
answering with the COMPANY's gross-margin percentile and R&D intensity, and no
amount of rubric wording moved it for long. The reason is structural rather than
rhetorical: those were the only numbers it had. Its two branches are

  * resource sectors -- spot price against the INDUSTRY-average cash cost, an
    industry quantity; and
  * everything else -- margin percentile within the company's own history, and
    the company's own R&D intensity.

Cameco, the one case on the first branch, is also the one case whose reasoning
stayed on the industry in every run of that day. The other five drifted back to
the company every time. Telling a model to disregard the only figures in front
of it is a losing instruction; giving it industry figures is not.

Homm's own sections are dense with industry quantities -- 43 active uranium
mines with 80% of production from ten of them, NATO's 2%-of-GDP floor, Saudi
Arabia sourcing 79% of imports from the US. This supplies the same KIND of
evidence from what the engine can actually measure.

WHAT IT MEASURES, AND WHAT IT IS NOT
The median revenue growth of a same-sector peer set at the analysis date, and
whether that median is accelerating or decelerating against the prior fiscal
year. Revenue growth across several firms is demand reaching the industry, which
is what the step asks; a single firm's growth is its own share gain.

An analysis reads it against the peers found at its date (peer_discovery.py:
the competitors the company's filing names, then its industry). Without them
it falls back to `SECTOR_PEER_TICKERS`, five large-cap names per sector -- so a
spinal-implant maker's comparison set was Johnson & Johnson, Pfizer, AbbVie,
Merck and UnitedHealth, and Lockheed's was Caterpillar, GE, Honeywell, Union
Pacific and Raytheon, whose median revenue fell 1.9% in the year to its 2021
analysis. That is a fair proxy for Homm's broad `Industrie` category and a
poor one for his narrower `Branche`. The peers
are therefore NAMED in the output, and the line says which set it is, so the
reader can discount it when the set is a bad fit -- an unnamed median invites
more trust than this deserves.
"""

from __future__ import annotations

import logging
import statistics
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

PROV_REAL = "REAL_SEC_XBRL_PEER_SET"
PROV_INSUFFICIENT = "UNAVAILABLE_TOO_FEW_REAL_PEERS"
PROV_NO_PEER_SET = "UNAVAILABLE_NO_PEER_SET_FOR_SECTOR"

# Two real peers is not an industry. Below this the median is a coincidence of
# whichever filers happened to have XBRL coverage, so it degrades rather than
# reporting a number that would read as a measurement.
_MIN_PEERS = 3


def peer_group(industry: Optional[str], sector: Optional[str],
               exclude_ticker: Optional[str] = None, as_of_date: Optional[str] = None,
               listing: Optional[str] = None) -> Tuple[List[str], str, Optional[str]]:
    """The companies a company is compared with -- (peers, scope, group),
    never the company itself. One rule for every comparison: Factor 6's
    industry momentum and, since 2026-10-07, the valuation peer medians
    (data_fetcher._real_peer_medians).

    Given the company's listing and the date, the peers are found at that date
    (src/dal/peer_discovery.py): the competitors its own filing names, then its
    industry ("DISCOVERED"). Otherwise -- too few found, or no listing and date,
    as for the screener -- its sector's hand-made list
    (data_fetcher.SECTOR_PEER_TICKERS, "SECTOR"). The seven industries that had
    lists of their own until 2026-10-08, five of them the held-out cases',
    have none: an industry's peers are found, not typed."""
    from .data_fetcher import SECTOR_PEER_TICKERS, _normalize_sector_for_peer_lookup
    from .listings import yahoo_symbol_of

    if listing and as_of_date:
        from .peer_discovery import discover
        found = discover(listing, industry, sector, as_of_date)
        if found is not None:
            return found.listings(), "DISCOVERED", found.label()

    peers: List[str] = list(SECTOR_PEER_TICKERS.get(_normalize_sector_for_peer_lookup(sector or ""), []))
    scope, group = "SECTOR", sector
    if exclude_ticker:
        # Same security, same Yahoo symbol. The suffix used to be stripped
        # ("SAX.DE" -> "SAX"), which would drop an unrelated US "SAX" peer.
        own = yahoo_symbol_of(exclude_ticker.upper())
        peers = [p for p in peers if yahoo_symbol_of(p) != own]
    return peers, scope, group


def industry_operating_momentum(
    sector: str,
    as_of_date: str,
    exclude_ticker: Optional[str] = None,
    industry: Optional[str] = None,
    listing: Optional[str] = None,
) -> Dict[str, Any]:
    """Median peer revenue growth at the date, and its direction against last year.

    Point-in-time throughout: each peer's growth series is filtered to fiscal
    years whose period-end falls on or before `as_of_date`, the same rule the
    peer-median multiples already use.

    `exclude_ticker` drops the company being analysed from its own industry
    measure -- otherwise a large constituent would partly measure itself.
    """
    from .listings import sec_symbol_of
    from . import fundamentals_history as fh

    peers, scope, group = peer_group(industry, sector, exclude_ticker, as_of_date=as_of_date, listing=listing)
    if not peers:
        return {"provenance": PROV_NO_PEER_SET, "sector": sector, "scope": scope, "group": group}

    latest: Dict[str, float] = {}
    prior: Dict[str, float] = {}
    for peer in peers:
        try:
            sec_symbol = sec_symbol_of(peer)
            if sec_symbol is None:
                continue  # a peer outside SEC coverage has no XBRL revenue history to read
            series = fh.compute_annual_revenue_growth_series(sec_symbol, as_of_date) or {}
        except Exception as exc:                      # pragma: no cover - network
            logger.warning("industry_momentum: %s failed (%s)", peer, exc)
            continue
        eligible = sorted(d for d in series if d[:10] <= as_of_date[:10])
        if not eligible:
            continue
        latest[peer] = series[eligible[-1]]
        if len(eligible) >= 2:
            prior[peer] = series[eligible[-2]]

    if len(latest) < _MIN_PEERS:
        return {"provenance": PROV_INSUFFICIENT, "sector": sector, "scope": scope, "group": group,
                "peers_attempted": peers, "peers_with_data": sorted(latest)}

    med_latest = statistics.median(latest.values())
    med_prior = statistics.median(prior.values()) if len(prior) >= _MIN_PEERS else None
    return {
        "provenance": PROV_REAL,
        "sector": sector,
        "scope": scope,
        "group": group,
        "peers": sorted(latest),
        "per_peer_growth_pct": {k: round(v, 1) for k, v in sorted(latest.items())},
        "median_growth_pct": round(med_latest, 1),
        "median_prior_growth_pct": round(med_prior, 1) if med_prior is not None else None,
        "acceleration_pp": (round(med_latest - med_prior, 1)
                            if med_prior is not None else None),
        # Dispersion says whether "the industry" is moving together or whether
        # the median is hiding two different businesses in one sector bucket.
        "dispersion_pp": (round(max(latest.values()) - min(latest.values()), 1)
                          if len(latest) > 1 else None),
    }


def format_industry_momentum(im: Dict[str, Any]) -> str:
    """One line for the model, naming the peers rather than hiding them."""
    prov = im.get("provenance")
    if prov == PROV_NO_PEER_SET:
        return (f"SECTOR (peer-set operating momentum): UNAVAILABLE -- no peer set "
                f"is defined for sector '{im.get('sector')}'.")
    if prov == PROV_INSUFFICIENT:
        return (f"SECTOR (peer-set operating momentum): UNAVAILABLE -- fewer than "
                f"{_MIN_PEERS} peers had real filed revenue history on or before this "
                f"date (attempted {', '.join(im.get('peers_attempted') or [])}).")

    acc = im.get("acceleration_pp")
    direction = ("accelerating" if acc is not None and acc > 0.5 else
                 "decelerating" if acc is not None and acc < -0.5 else
                 "flat" if acc is not None else "direction unknown")
    per = ", ".join(f"{k} {v:+.1f}%" for k, v in im["per_peer_growth_pct"].items())
    scope = im.get("scope", "SECTOR")
    line = (f"SECTOR (operating momentum across the {scope.lower()} peer set '{im.get('group')}', real "
            f"filed revenue, point-in-time): median peer revenue growth "
            f"{im['median_growth_pct']:+.1f}%")
    if im.get("median_prior_growth_pct") is not None:
        line += (f" against {im['median_prior_growth_pct']:+.1f}% the prior fiscal "
                 f"year -- {direction} ({acc:+.1f}pp)")
    if im.get("dispersion_pp") is not None:
        line += f"; spread across peers {im['dispersion_pp']:.1f}pp"
    if scope == "DISCOVERED":
        return (line + f". Peers: {per}. These are the competitors the company's own filing names "
                f"and then companies of its industry, found at the date; where the spread shows "
                f"different businesses, read them peer by peer and say which stand for the business "
                f"actually under analysis.")
    if scope == "INDUSTRY":
        return (line + f". Peers: {per}. These are the industry's largest US filers; where "
                f"the spread shows two businesses under one industry name, read them peer by peer "
                f"and say which stand for the business actually under analysis.")
    return (line + f". Peers: {per}. These are large-cap names in the same SECTOR, "
            f"not a narrow industry group -- judge how well they stand for the "
            f"industry actually under analysis, and say so if they do not.")
