"""The company as it was on the analysis date (2026-11-25).

The data provider's profile of a listing -- the company's name, its sector and
its industry -- is today's. A dated analysis read it as the company's identity on
the date, and where the company had been renamed, or had changed its business,
since then, every step was told who the company is today: the two-reader
evaluation of 2026-11-24 found an analysis dated 2018 that named the company by
its 2025 name and classified it by its 2025 business, so its peers, its comparison
fund and its demand driver were chosen for a business it did not yet have. The
masked prompts hid the name; the answers written back for the report did not.

What is read instead, for every listing by the same rule:

- the name on the date: SEC's record of the filer's names, which dates each one
  (formerNames), for a listing SEC covers; for one it does not, the name a
  symbol change's own source states for the company before the change
  (listings.SYMBOL_CHANGES.former_name); where neither says, and the listing's
  symbol has changed since the date, there is no dated name, and the report
  names the company by its symbol of the date;
- the sector and industry: the provider's profile, labelled as today's, beside
  the SEC industry code on the latest annual report filed by the date
  (peer_discovery.sic_at) for a listing SEC covers; for a listing SEC does not
  cover whose symbol has changed since the date the profile describes the
  company it became, and the sector and industry are UNAVAILABLE for the date --
  a gap, never today's business in its place (Rule 1).
"""
from __future__ import annotations

import logging
from typing import Any, Dict, Optional, Tuple

from .listings import Listing, symbol_history
from .models import TickerMarketData

logger = logging.getLogger(__name__)

PROFILE_TODAY = "the data provider's (Yahoo's) profile of the listing today, not dated"


def _sec_name_on(sub: Dict[str, Any], as_of_date: str) -> Optional[str]:
    """The filer's name on the date by SEC's record of its names: a former name
    whose dates span the date, else its present name."""
    for former in sub.get("formerNames") or []:
        if not isinstance(former, dict) or not former.get("name"):
            continue
        start, end = str(former.get("from") or "")[:10], str(former.get("to") or "")[:10]
        if end and (not start or start <= as_of_date) and as_of_date < end:
            return str(former["name"]).strip()
    name = sub.get("name")
    return str(name).strip() if isinstance(name, str) and name.strip() else None


def _submissions(listing: Listing) -> Dict[str, Any]:
    if not listing.sec_symbol:
        return {}
    from .sec_text_fetcher import SECTextFetcher
    try:
        return SECTextFetcher().fetch_recent_submissions(listing.sec_symbol) or {}
    except Exception as exc:  # a failed read leaves the provider's name, labelled
        logger.warning("SEC submissions for %s: %r", listing.sec_symbol, exc)
        return {}


def name_on_date(listing: Listing, provider_name: Optional[str], as_of_date: str,
                 sub: Optional[Dict[str, Any]] = None) -> Tuple[Optional[str], str]:
    """(the company's name on the date, where it was read). None where no record
    dates it and the listing's symbol has changed since the date."""
    if listing.sec_symbol:
        sub = _submissions(listing) if sub is None else sub
        present = sub.get("name") if isinstance(sub.get("name"), str) else None
        dated = _sec_name_on(sub, as_of_date) if sub else None
        if dated and present and dated != present.strip():
            return dated, "SEC's record of the filer's names and the dates each was used"
        return provider_name, PROFILE_TODAY + "; SEC records no change of name since the date"
    history = symbol_history(listing.id)
    for _symbol, ended in history:
        if ended is not None and ended.effective > as_of_date:
            if ended.former_name:
                return ended.former_name, "the name it traded under on the date, from the issuer's own release"
            return None, "UNAVAILABLE: no dated record of its name on the date is read"
    return provider_name, PROFILE_TODAY + "; no change of symbol or name recorded since the date"


def industry_on_date(listing: Listing, as_of_date: str,
                     sub: Optional[Dict[str, Any]] = None) -> Tuple[bool, str]:
    """(whether the provider's sector and industry stand for the date, the line
    that says what they are)."""
    if listing.sec_symbol:
        sub = _submissions(listing) if sub is None else sub
        code: Optional[str] = None
        try:
            from .peer_discovery import sic_at
            from .sec_edgar import get_cik_for_ticker
            cik = get_cik_for_ticker(listing.sec_symbol)
            code = sic_at(int(cik), as_of_date) if cik else None
        except Exception as exc:  # the code is a label beside the profile, not a gate
            logger.warning("SEC industry code for %s at %s: %r", listing.sec_symbol, as_of_date, exc)
        today = str(sub.get("sic") or "").zfill(4) if sub.get("sic") else None
        if code is None:
            return True, PROFILE_TODAY + "; no SEC industry code read for the date"
        # SEC's description is of the code it assigns today; it is printed only for
        # the same code. Nothing here may say what changed after the date.
        described = (f" ({sub.get('sicDescription')})" if today == code and sub.get("sicDescription") else "")
        return True, (f"{PROFILE_TODAY}; SEC industry code on its latest annual report filed by the date: "
                      f"{code}{described}")
    # A change of symbol after the date, by the date itself (as name_on_date reads
    # it), not by whether the symbol given is the newest: the rule holds without
    # pipeline.check_symbol_date having run first.
    if any(ended is not None and ended.effective > as_of_date for _symbol, ended in symbol_history(listing.id)):
        # The reason -- the profile is of the company the listing became after a
        # later change of symbol -- is the module's, not the model's: the line a
        # step reads must not say what happened after the date.
        return False, "UNAVAILABLE for the date: no dated classification of the company is read"
    return True, PROFILE_TODAY


def identity_of_the_date(market: TickerMarketData, listing: Listing,
                         as_of_date: Optional[str]) -> TickerMarketData:
    """The market record with the company's name and the basis of its sector and
    industry as of the date (see the module). An undated analysis is of today."""
    if not as_of_date:
        return market.model_copy(update={"sector_industry_basis": PROFILE_TODAY})
    sub = _submissions(listing)
    name, name_basis = name_on_date(listing, market.company_name, as_of_date, sub)
    keep, industry_basis = industry_on_date(listing, as_of_date, sub)
    update: Dict[str, Any] = {"company_name_basis": name_basis, "sector_industry_basis": industry_basis}
    if name != market.company_name:
        update.update({"company_name": name, "company_name_provider": market.company_name})
    if not keep:
        update.update({"sector": None, "industry": None, "sector_industry_provenance": "UNAVAILABLE"})
    return market.model_copy(update=update)
