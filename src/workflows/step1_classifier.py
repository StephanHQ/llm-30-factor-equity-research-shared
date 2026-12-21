"""
Step 1: his investment category, the corporate lifecycle phase, and the catalysts.
Classifies a company into his investment categories (course-pdf-32 S3-4: 8 long,
4 short; src/schemas/archetype.py) and his five lifecycle phases, and names its
catalysts and kill-factors -- by the model, or offline by measured figures alone.

NO STAND-IN VALUES (2026-09-26). Every figure this module puts on the profile is
measured or None:
  * the entry price was `market.current_price or 100.0`;
  * with no real target price the target and stop were pinned to that price and
    the CRV set to 1.0 (and the schema's own CRV default is 3.0 -- a value that
    clears Homm's hurdle);
  * screener_origin_score was filled with 5.0 / -2.5 / 3.0 (Piotroski / Beneish
    / Altman) whenever there was no sourced candidate;
  * the offline branch read every financial field raw and wrote canned,
    company-agnostic catalyst and thesis text ("structural commodity supply
    deficit", "robust operating profitability") as if discovered.
CompanyArchetypeProfile (src/schemas/archetype.py) types current/target/stop/
CRV, the lifecycle / capital-regime labels and the identity text as Optional,
so an unmeasured leg travels as None.
"""

from .errors import QualitativeLayerFailed
from ._step_kit import is_measured, label, measured, measured_field
from typing import Dict, List, NamedTuple, Optional, TypedDict
from ..dal.dossier import company_filing, filing_former_names
from ..dal.models import TickerMarketData, FinancialStatementData
from ..dal.fx import money
from ..dal.sec_text_fetcher import SECFilingSections
from ..router.prompts import step1_evidence
from ..schemas.screening import BENEISH_MANIPULATION_THRESHOLD, SourcedCandidate
from ..schemas.archetype import (
    LONG_CATEGORIES,
    NO_DIRECTION_ARCHETYPE,
    SHORT_CATEGORIES,
    CompanyArchetypeProfile,
    ArchetypeType,
)
from ..router.llm_router import LLMRouter
from ..analytics.target_price import dcf_unavailable_reason, resolve_crv, resolve_target_price


_LONG_ARCHETYPES = LONG_CATEGORIES
_SHORT_ARCHETYPES = SHORT_CATEGORIES
_VALID_ARCHETYPES = _LONG_ARCHETYPES + _SHORT_ARCHETYPES + ("NEUTRAL_MARKET_PERFORMER",)
_SCREEN_SCORES = ("piotroski_f_score", "beneish_m_score", "altman_z_score")
_FP = "fundamentals_data_provenance"


class CrvLegs(TypedDict):
    """The CRV keyword legs of CompanyArchetypeProfile, as _real_crv returns them."""
    target_price: Optional[float]
    stop_loss_price: Optional[float]
    crv_ratio: Optional[float]
    target_price_source: str
    stop_source: str
    target_price_basis: str


def _real_crv(ticker: str, as_of_date: Optional[str], market: TickerMarketData, fin: FinancialStatementData,
              is_long: Optional[bool], current_p: Optional[float]) -> CrvLegs:
    """
    Real CRV via the single Fix-Design Phase 2 resolver (src/analytics/target_price.py).
    Returns the keyword legs for CompanyArchetypeProfile: target, stop, CRV and
    both sources, all None / "UNAVAILABLE" when no real target price or stop
    exists for this ticker/date or the price itself was not measured. It used to
    pin target and stop to the current price with a CRV of 1.0 in that case --
    placeholders that Point 21 and the dossier then printed.
    """
    if as_of_date and current_p is not None and is_long is None:
        # No thesis direction: the measured target stands, and no stop or CRV --
        # both are defined for a long or a short (2026-11-14).
        tp = resolve_target_price(ticker, as_of_date, market, fin)
        dcf = tp.dcf_result if tp is not None else None
        why = "" if dcf is not None else dcf_unavailable_reason(ticker, as_of_date, market, fin)
        basis = dcf.model_assumptions_summary if dcf is not None else (f"DCF UNAVAILABLE: {why}" if why else "")
        no_direction = f"UNAVAILABLE -- {NO_DIRECTION_ARCHETYPE} carries no thesis direction, so no stop"
        return {"target_price": tp.target_price if tp is not None else None, "stop_loss_price": None,
                "crv_ratio": None, "target_price_source": tp.source if tp is not None else "UNAVAILABLE",
                "stop_source": no_direction, "target_price_basis": basis}
    if as_of_date and current_p is not None:
        crv_res = resolve_crv(ticker, as_of_date, market, fin, "LONG" if is_long else "SHORT")
        dcf = (crv_res.target_price_result.dcf_result
               if crv_res is not None and crv_res.target_price_result is not None else None)
        # The DCF's own assumption line when it set the target, else why no
        # DCF did (2026-10-16): the step asking what the DCF says is told.
        why = "" if dcf is not None else dcf_unavailable_reason(ticker, as_of_date, market, fin)
        basis = dcf.model_assumptions_summary if dcf is not None else (f"DCF UNAVAILABLE: {why}" if why else "")
        if crv_res is not None:
            return {"target_price": crv_res.target_price, "stop_loss_price": crv_res.stop_price,
                    "crv_ratio": crv_res.crv_ratio, "target_price_source": crv_res.target_source,
                    "stop_source": crv_res.stop_source, "target_price_basis": basis}
        return {"target_price": None, "stop_loss_price": None, "crv_ratio": None,
                "target_price_source": "UNAVAILABLE", "stop_source": "UNAVAILABLE", "target_price_basis": basis}
    return {"target_price": None, "stop_loss_price": None, "crv_ratio": None,
            "target_price_source": "UNAVAILABLE", "stop_source": "UNAVAILABLE", "target_price_basis": ""}


def _screener_scores(sourced_candidate: Optional[SourcedCandidate]) -> Dict[str, float]:
    """The screen's scores that were actually computed (a score the screener
    could not measure is None on SourcedCandidate and is left out)."""
    if sourced_candidate is None:
        return {}
    return {k: float(getattr(sourced_candidate, k)) for k in _SCREEN_SCORES
            if getattr(sourced_candidate, k, None) is not None}


class Step1Filing(NamedTuple):
    """The company's filing, read before Step 1 when Step 1 is shown it
    (HOMM_STEP1_EVIDENCE=filing or tools, 2026-11-25): the dossier's own document
    (dal.dossier.company_filing), handed to the dossier afterwards so that it is
    read once. `sections` is None where none was found; `read` is False when the
    switch did not ask for it, and the dossier then reads it itself."""
    read: bool
    sections: Optional[SECFilingSections]
    former_names: List[str]


FILING_NOT_READ = Step1Filing(False, None, [])


def read_filing_for_step1(market: TickerMarketData, as_of_date: Optional[str]) -> Step1Filing:
    """The filing for Step 1 under HOMM_STEP1_EVIDENCE, else FILING_NOT_READ.
    Pass it to run_step1_classifier, then `read` and `sections` to
    CompanyContextDossier.build_from_dal (filing_read, sec_filing_sections)."""
    if step1_evidence() == "figures":
        return FILING_NOT_READ
    sections = company_filing(market, as_of_date)
    return Step1Filing(True, sections, filing_former_names(market, sections))


def _money(v: Optional[float], currency: Optional[str]) -> str:
    return money(v, currency, ".1f", "M")


def _pct(v: Optional[float], spec: str = ".1f") -> str:
    return f"{v:{spec}}%" if v is not None else "UNAVAILABLE"


def run_step1_classifier(
    market: TickerMarketData,
    fin: FinancialStatementData,
    sourced_candidate: Optional[SourcedCandidate] = None,
    router: Optional[LLMRouter] = None,
    anonymize: bool = False,
    as_of_date: Optional[str] = None,
    filing: Step1Filing = FILING_NOT_READ,
) -> CompanyArchetypeProfile:
    """
    Classify the company into his investment categories (8 long, 4 short) and the
    5 corporate lifecycle phases, and discover 3-5 company-specific forward-looking
    catalysts and kill factors. `filing`: read_filing_for_step1's, under
    HOMM_STEP1_EVIDENCE.
    """
    ticker = market.ticker.upper()
    # Identity text is passed through as resolved -- None when unresolved (the
    # "General" this module used to substitute is gone).
    identity = {"company_name": market.company_name or None, "sector": market.sector or None,
                "industry": market.industry or None}
    _px = measured(market, "current_price", "market_data_provenance")
    current_p = _px if (_px is not None and _px > 0) else None
    roic = measured(fin, "roic_pct", "roic_pct_provenance")
    wacc = measured_field(fin, "wacc_pct", _FP)
    spread = round(roic - wacc, 1) if (roic is not None and wacc is not None) else None
    screen_scores = _screener_scores(sourced_candidate)

    # -------------------------------------------------------------
    # 1. AI Dynamic Classification & Catalyst Discovery (Live Mode)
    # -------------------------------------------------------------
    if router and router.is_llm_available():
        # The filing goes with the call only where it was read for it.
        shown = {"filing": filing.sections, "former_names": filing.former_names} if filing.read else {}
        ai_res = router.classify_archetype_and_catalysts(market, fin, anonymize=anonymize, as_of_date=as_of_date,
                                                         **shown)
        if ai_res and isinstance(ai_res, dict):
            arch = ai_res.get("archetype")
            if arch in _VALID_ARCHETYPES:
                # The neutral class carries no thesis direction (2026-11-14): its
                # yes/no field is answered all the same, and its "not long" was read
                # by every later step as a short thesis. His categories carry their
                # direction by definition -- his chapter divides them into long and
                # short (course-pdf-32 S3, S4) -- so the category decides it, not the
                # yes/no field beside it (2026-11-25).
                is_long: Optional[bool] = None if arch == NO_DIRECTION_ARCHETYPE else arch in _LONG_ARCHETYPES
                # These labels used to default to PHASE_3_CASH_COW /
                # REINVESTMENT_INTERNAL when the model omitted them -- a
                # classification nobody made.
                missing = [k for k in ("corporate_lifecycle_phase", "capital_allocation_regime")
                           if not ai_res.get(k)]
                if missing:
                    raise QualitativeLayerFailed(
                        f"{ticker}: Step 1 classification returned no {', '.join(missing)}; no default label "
                        f"is substituted for a classification the model did not make.")
                dominant = ai_res.get("dominant_catalyst") or ""
                primary_kill = ai_res.get("primary_kill_factor") or ""
                # Absent lists stay empty: the canned "Operational execution and
                # multiple expansion" / "Fundamental deterioration below stop-loss
                # boundary" stand-ins are gone.
                cat_list = list(ai_res.get("discovered_catalysts") or ([dominant] if dominant else []))
                kill_list = list(ai_res.get("discovered_kill_factors") or ([primary_kill] if primary_kill else []))

                crv_legs = _real_crv(ticker, as_of_date, market, fin, is_long, current_p)
                has_multiple_segments = bool(fin.operating_segments and len(fin.operating_segments) > 1)
                segment_names = [s.segment_name for s in fin.operating_segments] if fin.operating_segments else []

                profile = CompanyArchetypeProfile(
                    ticker=ticker,
                    archetype=arch,
                    corporate_lifecycle_phase=ai_res["corporate_lifecycle_phase"],
                    is_long_candidate=is_long,
                    has_multiple_operating_segments=has_multiple_segments,
                    segment_names=segment_names,
                    capital_allocation_regime=ai_res["capital_allocation_regime"],
                    primary_kill_factor=primary_kill or (kill_list[0] if kill_list else None),
                    dominant_catalyst=dominant or (cat_list[0] if cat_list else None),
                    discovered_catalysts=cat_list,
                    discovered_kill_factors=kill_list,
                    thesis_narrative_summary=ai_res.get("thesis_narrative_summary") or None,
                    screener_origin_score=screen_scores,
                    current_price=current_p,
                    **crv_legs,
                    **identity,
                )
                return profile

    # A router that IS available but whose classification came back unusable
    # must not slide into the branch below. That would put a deterministic
    # archetype -- which every one of the thirty steps then reads out of the
    # dossier -- inside an otherwise model-authored run, with nothing in the
    # report to mark it. Same rule as the step evaluators (src/workflows/
    # errors.py): author it or fail.
    if router is not None and router.is_llm_available():
        raise QualitativeLayerFailed(
            f"{ticker}: Step 1 could not classify an archetype (router present and reporting "
            f"available, but returned no usable classification). Every step of a run is authored "
            f"by the model or the run fails; pass router=None for the offline path."
        )

    # -------------------------------------------------------------
    # 2. Pure Quantitative Financial Classification (offline path, router=None)
    # -------------------------------------------------------------
    # Every input measured or None. A rule whose input is None does not fire;
    # a catch-all that would only be reached because inputs were missing yields
    # None instead of its default label.
    rev = measured(fin, "total_revenue", _FP)
    op_inc = measured(fin, "operating_income", _FP)
    ocf = measured_field(fin, "operating_cash_flow", _FP)
    fcf = measured_field(fin, "free_cash_flow", _FP)
    opm = measured(fin, "operating_margin_pct", _FP)
    opm10 = measured(fin, "historical_10y_operating_margin_median")
    de_ratio = measured(fin, "debt_to_equity_ratio", "debt_to_equity_ratio_provenance")
    beneish = measured(fin, "beneish_m_score", "beneish_m_score_provenance")
    sloan = measured_field(fin, "sloan_accrual_ratio", _FP)
    non_gaap = measured(fin, "non_gaap_addbacks_pct")
    _g = measured(fin, "forward_eps_growth_3yr", "forward_eps_growth_3yr_provenance")
    eps_g = round(_g * 100.0, 1) if _g is not None else None  # every producer writes a fraction
    div_yield = measured(market, "dividend_yield", "dividend_yield_provenance")
    div_pct = div_yield * 100.0 if div_yield is not None else None
    altman = getattr(fin, "altman_z_score", None)
    sc_beneish = sourced_candidate.beneish_m_score if sourced_candidate is not None else None
    sc_distress = sourced_candidate is not None and sourced_candidate.altman_zone == "DISTRESS_ZONE"

    def _gt(x, t):
        return x is not None and x > t

    def _lt(x, t):
        return x is not None and x < t

    # Determine Lifecycle Phase
    if _gt(rev, 0) and _lt(op_inc, 0) and _lt(ocf, 0):
        lifecycle: Optional[str] = "PHASE_1_STARTUP"
    elif _gt(eps_g, 18.0) and _gt(op_inc, 0):
        lifecycle = "PHASE_2_STARS"
    # Fix-Design Phase 6 (open_dividend_yield_scale_inconsistency_gap.md):
    # market.dividend_yield is a FRACTION, compared here in percent. The
    # 1.0%/1.5% cutoffs are this fallback classifier's own engineering
    # thresholds (course-pdf-32.pdf's >=5% interest-substitute band belongs to a
    # different function).
    elif _gt(fcf, 0) and _gt(div_pct, 1.0):
        lifecycle = "PHASE_3_CASH_COW"
    elif eps_g is not None and eps_g <= 4.0 and opm is not None and opm10 is not None and opm < opm10:
        lifecycle = "PHASE_4_AVERAGE"
    elif _lt(op_inc, 0) or _gt(de_ratio, 3.0):
        lifecycle = "PHASE_5_DECLINE"
    elif None in (rev, op_inc, ocf, eps_g, fcf, div_pct, opm, opm10, de_ratio):
        lifecycle = None  # the catch-all would only be reached because inputs are missing
    else:
        lifecycle = "PHASE_3_CASH_COW"

    # Determine Capital Allocation Regime (same fraction-vs-percent handling).
    if _gt(div_pct, 1.5) and market.historical_shares_outstanding:
        capital_regime: Optional[str] = "DIVIDEND_BUYBACK"
    elif _gt(non_gaap, 10.0) or _gt(sloan, 0.10):
        capital_regime = "DILUTIVE_CAPITAL_RAISE"
    elif _gt(de_ratio, 2.0):
        capital_regime = "DEBT_REDUCTION"
    elif None in (div_pct, non_gaap, sloan, de_ratio):
        capital_regime = None
    else:
        capital_regime = "REINVESTMENT_INTERNAL"

    has_multiple_segments = bool(fin.operating_segments and len(fin.operating_segments) > 1)
    segment_names = [s.segment_name for s in fin.operating_segments] if fin.operating_segments else []

    # His category by measured figures alone (the model is absent). Catalyst and
    # kill-factor text is kept only where it states a measured figure. No rule
    # reads the company's industry: until 2026-11-25 the first two did -- a
    # defence or aerospace industry, or an order backlog above USD 10bn, made a
    # "government B2G compounder" (a category in no chapter of his course, and
    # one held-out case's business), and energy, materials or mining a
    # "commodity cyclical". Each rule names his category's section.
    cat_list: List[str] = []
    kill_list: List[str] = []
    dom_cat = prim_kill = ""

    if _gt(sc_beneish, BENEISH_MANIPULATION_THRESHOLD) or _gt(beneish, BENEISH_MANIPULATION_THRESHOLD):
        # S4.3: "in den meisten Fällen" a company that embellishes or falsifies its
        # figures; the M-score threshold is his (course-pdf-30 p.87).
        archetype: ArchetypeType = "BETTING_ON_ZERO"
        is_long = False
        m_val = beneish if _gt(beneish, BENEISH_MANIPULATION_THRESHOLD) else sc_beneish
        dom_cat = f"Forensic Beneish M-Score manipulation flag ({m_val:.2f} > {BENEISH_MANIPULATION_THRESHOLD:.2f})"
        cat_list.append(dom_cat)
        if _lt(ocf, 0):
            cat_list.append(f"Negative operating cash flow ({_money(ocf, fin.amounts_currency)})")

    elif _lt(spread, 0.0):
        # S4.1: a company that does not earn its own cost of capital (WACC > ROIC).
        archetype = "WERTZERSTOERER"
        is_long = False
        dom_cat = f"Structural value destruction (ROIC {roic:.1f}% < WACC {wacc:.1f}%)"
        cat_list.append(dom_cat)
        if de_ratio is not None and fin.debt_to_equity_ratio_provenance != "NEGATIVE_EQUITY_REAL":
            cat_list.append(f"Financial leverage (Debt/Equity: {de_ratio:.2f})")

    elif sc_distress or _lt(altman, 1.8):
        # S4.3: a share expected to fall to zero.
        archetype = "BETTING_ON_ZERO"
        is_long = False
        if altman is not None:
            dom_cat = f"Altman Z-Score distress zone ({altman:.2f} < 1.80)"
            cat_list.append(dom_cat)
        if _lt(fcf, 0):
            cat_list.append(f"Negative free cash flow ({_money(fcf, fin.amounts_currency)})")

    elif _gt(fcf, 0) and div_pct is not None and div_pct >= 5.0:
        # S3.1: a dividend yield "mindestens 5%" for this category.
        archetype = "ZINSSUBSTITUTE"
        is_long = True
        dom_cat = f"Dividend yield {div_pct:.1f}%, covered by free cash flow ({_money(fcf, fin.amounts_currency)})"
        cat_list.append(dom_cat)

    elif eps_g is not None and 15.0 <= eps_g <= 40.0:
        # S3.2 and his overview table (p.30): growth between 15% and 40%.
        archetype = "WACHSTUMSWERTE"
        is_long = True
        dom_cat = f"EPS growth trajectory ({eps_g:.1f}% 3Y trailing CAGR)"
        cat_list.append(dom_cat)

    elif spread is not None:
        # S3.3: steady earnings growth and a significant moat; a measured spread at
        # or above zero is the one figure here that bears on it.
        archetype = "AVERAGE_GROWERS"
        is_long = True
        dom_cat = f"ROIC {roic:.1f}% vs WACC {wacc:.1f}% (spread {spread:+.1f}pp)"
        cat_list.append(dom_cat)
        if opm is not None:
            cat_list.append(f"Operating margin {opm:.1f}%")

    else:
        # is_long_candidate is read as a bool by every downstream step, so an
        # unknown direction cannot travel as None; it stops here instead.
        raise ValueError(
            f"{ticker}: Step 1 offline classifier -- no category rule fired and the ROIC-WACC spread "
            f"is not measured (ROIC {_pct(roic)}, WACC {_pct(wacc)}), so no thesis direction can be "
            f"established. No default direction is substituted.")

    # Real CRV target/stop (Fix-Design Phase 2) -- see _real_crv above.
    crv_legs = _real_crv(ticker, as_of_date, market, fin, is_long, current_p)
    target_p, stop_p, crv = crv_legs["target_price"], crv_legs["stop_loss_price"], crv_legs["crv_ratio"]
    target_source = crv_legs["target_price_source"]

    # Thesis narrative: the direction and the measured figures, nothing else.
    # Seven tickers -- the six course case studies and NVDA -- once got a
    # hand-written paragraph here (fixed figures and, for the six cases, the
    # direction of Homm's own verdict); the generic template that replaced it
    # still asserted unmeasured qualities ("favorable competitive moat",
    # "robust operating profitability", "solid balance sheet liquidity") for
    # every company. Both are gone.
    def _usd(v: Optional[float]) -> str:
        return f"${v:.2f}" if v is not None else "UNAVAILABLE"

    thesis_summary = (
        f"{'Long' if is_long else 'Short'} candidate ({archetype}) for {label(market.company_name)} ({ticker}), "
        f"offline quantitative classification. Risk-reward: CRV "
        f"{f'{crv:.1f}:1' if crv is not None else 'UNAVAILABLE'} (target {_usd(target_p)}, entry "
        f"{_usd(current_p)}, stop {_usd(stop_p)}, target source {target_source}). Measured: operating margin "
        f"{_pct(opm)}, ROIC {_pct(roic)} vs WACC {_pct(wacc)}."
        + (f" Leading measured signal: {dom_cat}." if dom_cat else "")
    )

    profile = CompanyArchetypeProfile(
        ticker=ticker,
        archetype=archetype,
        is_long_candidate=is_long,
        has_multiple_operating_segments=has_multiple_segments,
        segment_names=segment_names,
        primary_kill_factor=prim_kill or None,
        dominant_catalyst=dom_cat or None,
        discovered_catalysts=cat_list,
        discovered_kill_factors=kill_list,
        thesis_narrative_summary=thesis_summary,
        screener_origin_score=screen_scores,
        corporate_lifecycle_phase=lifecycle,
        capital_allocation_regime=capital_regime,
        current_price=current_p,
        **crv_legs,
        **identity,
    )
    return profile
