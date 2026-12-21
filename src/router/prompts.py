"""
Prompt Templates for Florian Homm's 30-Factor Sub-Workflows.
Provides structured system prompts and factor-specific evaluation rubrics for the
qualitative layer, which runs on the Claude CLI (src/router/cli_client.py).
"""

import json
import os
from datetime import date
from typing import Dict, Any, List, NamedTuple, Optional, Sequence, Tuple

from .masking import MASK_NAME, MASK_TICKER, Mask
from .step_tools import MAX_TURNS, TOOL_NAMES

from .homm_method import (
    build_method_rubric,
    qualitative_focus_for,
    top_down_lens_for,
)

# A step's analysis carries no grade or verdict (user rule 2026-10-07), and
# since 2026-10-15 nothing grades it afterwards: the engine is the analysis
# alone, compared with Homm's own by its content.
#
# Whether the step could be answered at all (user decision 2026-09-27 (b)): a
# statement about the evidence, not a rating, and it carries none of the rating
# vocabulary.
EVALUABILITY_CONTRACT = (
    '"evaluability": one of "EVALUATED" | "NOT_COMPUTABLE" | "NOT_EVALUABLE" -- whether this step could '
    'be answered at all. EVALUATED: the evidence answers it. NOT_COMPUTABLE: the company\'s own reported '
    'figures make the step\'s measure impossible, for example a ratio whose base those figures put at '
    'zero or below. That is a finding about the company, and the premises say what it shows. '
    'NOT_EVALUABLE: the evidence this step turns on is missing -- its inputs read UNAVAILABLE and nothing '
    'in the dossier stands in for them. That is a gap in this engine\'s sources, not a finding about the '
    'company: a figure that reads UNAVAILABLE never makes a step NOT_COMPUTABLE.,\n  '
    '"evaluability_reason": "" when EVALUATED; otherwise the company fact that makes the measure '
    'impossible, or the evidence that is missing, in one or two sentences')
_CONCLUSION_PLAIN = ('"conclusion": {"summary": "what the evidence establishes for this step and what it '
                     'leaves open, in two to four sentences"}')


# What the step lacked (2026-10-07). The steps named gaps only in passing --
# 19 of 30 on one Lockheed run, nearly always a measured input that read
# UNAVAILABLE -- and never the data they would have asked for, so nothing could
# collect it. It is about the evidence, not a grade.
DATA_WANTED_CONTRACT = (
    '"data_wanted": the data that would most change this step\'s conclusion and that you did not have -- '
    'up to three items, each {"data": "the specific series, document or figure, named so that it could be '
    'fetched", "question": "which of Homm\'s questions for this step it would answer", "status": "MISSING" '
    '(nothing in the inputs stands for it) or "UNAVAILABLE" (the inputs name it but read UNAVAILABLE)}; '
    '[] when nothing you lacked would change it')


# The fields that carry a step's conclusion. The same for every step and every
# run: an analysis is never asked for a grade (user rule 2026-10-07).
ANSWER_FIELDS = f"{EVALUABILITY_CONTRACT},\n  {DATA_WANTED_CONTRACT},\n  {_CONCLUSION_PLAIN}"
CLOSING_INSTRUCTION = "Close with a conclusion: what the evidence establishes for this step, and what it leaves open."


SYSTEM_BASE_PROMPT = """You are an institutional equity research AI evaluating {factor_id} ({factor_name}).

STRICT CONTEXTUAL INSTRUCTIONS:
1. Analyze how the given company metrics, macroeconomic series, SEC 10-K sections, and contract parameters impact THIS COMPANY given its business model, profit margins, capital structure, and debt load.
2. ZERO FLUFF & 3-TIER CAUSAL LOGIC: Eliminate all boilerplate and speculative prose. Every premise must follow the 3-tier causal chain:
   - EMPIRICAL FACT: Verifiable quantified metric, SEC 10-K item excerpt, or contract clause.
   - ECONOMIC MECHANISM: Direct economic transmission mechanism explaining how the fact influences margins, ROIC, cash runway, or moat.
   - DECISION IMPLICATION: Definitive impact on positioning (Long/Short), stop-loss, or valuation multiples.
3. SOURCE DISCIPLINE: DO NOT cite Florian Homm, course PDFs, or the investment model as a source. All facts and citations must strictly reference primary market datasets:
   - S1: SEC EDGAR Form 10-K Audited Financial Statements & Item 1/1A/7/15 Sections
   - S2: SEC EDGAR Form 4 Insider Ownership & Governance Logs
   - S3: Yahoo Finance Market Pricing & Multiples Feed
   - S4: FRED Macroeconomic Time-Series (St. Louis Fed)
   - S5: World Bank Global Demographics & Outlays
   - S6: Yale Shiller CAPE & S&P Multiples
   - S8: CBOE Volatility Index (^VIX)
4. OUTPUT FORMAT: Return strict JSON with:
   - {answer_fields}
   - "structured_premises": list of 3 to 5 objects, each with:
       * "empirical_fact": exact quantified fact or contract clause citing numbers.
       * "economic_mechanism": concrete economic transmission mechanism to business economics.
       * "decision_implication": what an investor should DO differently because this fact is true -- position sizing, entry/exit level, price target, stop-loss, hedge, or the specific event that would invalidate the thesis.
       * "is_emergent_insight": boolean (true if discovering an unprompted anomaly or off-balance-sheet friction).
       * "citation_ids": list of dataset tags (e.g. ["S1"] or ["S3"] or ["S4"]).
       * "source_quote": the VERBATIM sentence from the company's filing -- the COMPANY FILING section of the dossier -- this premise rests on, copied exactly so a reader can find it in the filing. Copy it character-for-character -- it is checked against the filing text and silently dropped if it does not occur there. A line this engine computed (a metric, a ratio, the archetype) is not a document and is not counted as a quote. Leave "" when the premise rests on a computed metric rather than filing text; an empty quote is honest, an approximated one is not.
       * "source_section": which filing section that quote came from, e.g. "Item 1A: Risk Factors".

EVALUATION RUBRIC FOR {factor_id}:
{factor_rubric}

DATA CONTEXT PROVIDED:
{data_context}
"""


# WHAT A PREMISE EXPLAINS IN A TOP-DOWN STEP (2026-10-16; on by default,
# HOMM_TOP_DOWN_LENS=0 turns it off; homm_method.TOP_DOWN_SCOPE). Both step
# templates ask every premise how its fact moves the company's margins, ROIC or
# moat, and to quote the company's filing -- the ten macro steps included,
# which are the top-down half of Homm's method (course-pdf-34.pdf S4.1.7). With
# the switch on, each pair's first line is replaced, for Factors 1-10 only, by
# its second: the premise explains how its fact moves the economy, the market
# or the industry, and quotes the filing where the filing describes them. The
# filing itself stays in the dossier (HOMM_TOP_DOWN_FILING): for some companies
# it is the only source on their market. With the switch off the templates are
# not touched, so every prompt is the one asked before 2026-10-16.
def _lensed(template: str, pairs: Sequence[Tuple[str, str]], factor_id: str) -> str:
    if not top_down_lens_for(factor_id):
        return template
    for company_line, top_down_line in pairs:
        template = template.replace(company_line, top_down_line)
    return template


TOP_DOWN_FALLBACK_LINES: Tuple[Tuple[str, str], ...] = (
    ("1. Analyze how the given company metrics, macroeconomic series, SEC 10-K sections, and contract "
     "parameters impact THIS COMPANY given its business model, profit margins, capital structure, and debt load.",
     "1. Analyze how the given macroeconomic series, market indicators, industry figures and filing sections "
     "bear on the economy, the market and THIS COMPANY'S INDUSTRY -- demand, prices, money flows, input "
     "costs, regulation -- with the company as one member of that industry, and directly only where this "
     "step's own question names it."),
    ("   - EMPIRICAL FACT: Verifiable quantified metric, SEC 10-K item excerpt, or contract clause.",
     "   - EMPIRICAL FACT: Verifiable quantified fact about the economy, the market or the industry, or a "
     "filing excerpt about them."),
    ("   - ECONOMIC MECHANISM: Direct economic transmission mechanism explaining how the fact influences "
     "margins, ROIC, cash runway, or moat.",
     "   - ECONOMIC MECHANISM: Direct economic transmission mechanism explaining how the fact moves the "
     "economy, the market or the industry, and through that the tailwind or headwind the industry faces."),
    ('       * "empirical_fact": exact quantified fact or contract clause citing numbers.',
     '       * "empirical_fact": exact quantified fact about the economy, the market or the industry, '
     'citing numbers.'),
    ('       * "economic_mechanism": concrete economic transmission mechanism to business economics.',
     '       * "economic_mechanism": concrete transmission mechanism to the economy, the market or the '
     'industry.'),
    ('Leave "" when the premise rests on a computed metric rather than filing text; an empty quote is '
     'honest, an approximated one is not.',
     'Leave "" when the premise rests on a measured series or a computed metric rather than filing text; '
     'an empty quote is honest, an approximated one is not.'),
)

# FACTOR_RUBRICS, the codebase's own one-paragraph paraphrase of each step, is
# gone (2026-09-26). Homm's method (homm_method.build_method_rubric) became the
# rubric for all thirty steps on 2026-09-02, and the paraphrase survived only as
# the rubric of the no-dossier path, build_factor_prompt below. There it still
# handed the model four case-study answers -- two of Homm's case scores, one of
# his case rulings, and a rule labelled as a case-study convention -- plus a
# Factor 18 band rule that step had since been rebuilt to eliminate, and a 0-10
# rating instruction for every step whatever mode the run was in. Both paths
# now read the same method rubric.
#
# A step with no method entry has no rubric, and the prompt builders raise for
# it. They used to fall back first to the measured-inputs block standing in as
# the rubric, then to a generic "answer the question in the step's name"
# instruction. None of the thirty steps lacks an entry, so either fallback
# could only ever have fired on a mistyped step id.
def _method_rubric_or_raise(factor_id: str, computed_inputs: Optional[str]) -> str:
    rubric = build_method_rubric(
        factor_id,
        computed_inputs=computed_inputs,
        qualitative_focus=qualitative_focus_for(factor_id),
    )
    if rubric is None:
        raise ValueError(
            f"no Homm method entry for step {factor_id!r} in homm_method_spec.json; "
            f"there is no rubric to evaluate it against")
    return rubric

# The catalyst instruction below (item 5) said, until 2026-10-16, "Under
# Homm's own ruling a recurring backlog is NOT a catalyst". No such ruling is
# in his method or theory: his catalyst section (course-pdf-34 S4.2.6, p.21)
# never mentions a backlog, his industry chapter names an unfilled order book
# only as an indicator (course-pdf-29 p.12), and the reading came from one
# held-out case -- it left Factor 16's rubric on 2026-10-07 for that reason
# (src/workflows/micro/step_16_catalysts.py) and survived here and in the
# step's focus line. The archetype's catalysts reach every step's dossier.
# Until 2026-11-25 the look-ahead paragraph ended "and Homm records his own gaps
# rather than filling them": what he does in the held-out cases, not a rule of
# his method (Rule 2).
# Also until 2026-11-25 item 1 offered "the 12 Florian Homm Archetypes", three of
# them in no chapter of his course (one, a government contractor, one held-out
# case's business), and item 4 eleven "Florian Homm patterns", in none either.
# Item 1 now offers his categories as his chapter describes them
# (src/schemas/archetype.py); the patterns are gone.
ARCHETYPE_CLASSIFIER_PROMPT = """You are a senior hedge fund strategist and equity analyst classifying a company into Florian Homm's investment categories, auditing its corporate lifecycle and discovering its forward catalysts according to his investment methodology.

POINT IN TIME: TODAY IS {as_of_date}. You are standing on that date and nothing after it has happened yet.
This matters more here than anywhere else in the analysis, because catalysts are the one place a model reaches for what it remembers, and whatever this step names is read by every later step as if it were context.
So: name no event, budget cycle, program milestone, price level, transaction or regulation later than {as_of_date}. Every catalyst and kill-factor must be derivable from the figures below or from what was publicly known on that date. If you are unsure whether something had happened yet, leave it out -- a shorter, defensible list is the correct answer.

Analyze the company's real business model, unit economics, profitability, capital structure, and competitive position:

INPUT COMPANY PROFILE:
- Ticker: {ticker}
- Company Name: {company_name}
- Sector: {sector}
- Industry: {industry}
- Valuation: Forward P/E: {forward_pe}, P/B: {price_to_book}, Market Cap: {market_cap}
- Profitability (consolidated, GAAP): Gross Margin: {gross_margin_pct}, Operating Margin: {operating_margin_pct}, ROIC: {roic_pct}, WACC: {wacc_pct}
- Economic Spread (ROIC - WACC): {roic_wacc_spread}
- Leverage & Solvency: Debt-to-Equity: {debt_to_equity}, Altman Z-Score: {altman_z_score}, Beneish M-Score: {beneish_m_score}
- Growth & Cash Flow: Trailing 3Y EPS Growth (filed results, not a forecast): {eps_growth_3y_pct}, FCF: {free_cash_flow}
- Backlog / Segments / IP: Order Backlog: {order_backlog_usd}, Patents: {patent_citations_count}
(UNAVAILABLE means the engine could not measure that figure at this date. It is a gap, not a zero -- do not reason from it.)

INSTRUCTIONS:
1. Select `archetype`: his investment category for this company (course-pdf-32 S3-4). Each long category is given as his overview table describes it (p.30), with when he buys it:
   Long:
   - "ZINSSUBSTITUTE" (Zinssubstitute): low revenue growth and a high dividend yield -- at least 5% for this category in his section ("mindestens 5%", S3.1); bought when the dividend yield is historically high.
   - "WACHSTUMSWERTE" (Wachstumswerte): high growth, between 15% and 40% in the last two years, and "Niedrige CapEx und ROI"; bought while the growth is intact and the valuation (PEG) reasonable.
   - "AVERAGE_GROWERS" (Average Growers): steady earnings increases at annual rates of 3% to 15%, and a significant moat; bought when its own band valuation is below its historical average.
   - "OPTIONALITAET" (Optionalität): high potential growth and a very good balance sheet; bought as long as good progress is visible.
   - "TYPISCHE_ZYKLIKER" (Typische Zykliker): earnings and margins depend on particular cycles (e.g. the economy); bought when the cyclical low is reached and the valuation is high.
   - "TURNAROUND" (Turnaround): a high insolvency risk, a company that finds its old strength again; bought on a concrete plan and acceptable debt.
   - "ASSET_PLAY" (Asset Play): undervalued shares with profitable assets the market has not discovered; bought on the prospect of the assets being monetised.
   - "ROHSTOFFE_EDELMETALLE" (Edelmetalle & Rohstoffe): precious metals, primarily a hedge against market risks and inflation, and commodities; bought when the market grows nervous, or when the demand for a commodity rises while its supply stagnates or falls.
   Short (his section 4):
   - "WERTZERSTOERER" (Wertzerstörer): a company that does not even earn its own cost of capital (WACC > ROIC); one whose debt rises and whose margins shrink during an upswing is one beyond doubt (S4.1).
   - "PAIR_TRADES" (Pair Trades): the short side of a pair -- a share expected to lose value, held against a long one expected to gain, usually from the same industry or market segment, to limit the market risk (S4.2).
   - "BETTING_ON_ZERO" (Betting on Zero): a share expected to fall to zero, in most cases a company that embellishes or falsifies its balance sheet, revenue and earnings (S4.3).
   - "VALUATION" (Valuation): a short on the valuation; his chapter's first measure of overvaluation compares ratios such as the P/E with their historical average (S4, p.31).
   - "NEUTRAL_MARKET_PERFORMER": none of his categories fits on this evidence. This is the engine's own class, not one of his, and it carries no direction.
   A long category is a long thesis and a short category a short one: his chapter divides them so.
2. Select `corporate_lifecycle_phase`: "PHASE_1_STARTUP", "PHASE_2_STARS", "PHASE_3_CASH_COW", "PHASE_4_AVERAGE", "PHASE_5_DECLINE".
3. Select `capital_allocation_regime`: "DIVIDEND_BUYBACK", "DILUTIVE_CAPITAL_RAISE", "REINVESTMENT_INTERNAL", "DEBT_REDUCTION".
4. Formulate 3-5 specific, forward-looking `discovered_catalysts` tailored strictly to THIS specific company's business model (e.g. specific product ramps, customer contracts, regulatory approvals, capital return, margin expansions). Each must be anchored in a figure given above or in something publicly known by {as_of_date}, and must state that anchor. In his section (course-pdf-34 S4.2.6) a catalyst is an event that moves the price -- a discrete event that can be dated, not necessarily the cause of the move -- coming from the company itself or acting on it or its industry, and it should come within a reasonable time frame.
5. Formulate 3-5 specific `discovered_kill_factors` (conditions that would invalidate the thesis and trigger an immediate stop-loss).
6. Formulate a 2-3 sentence `thesis_narrative_summary` describing the asymmetric risk-reward profile.

OUTPUT FORMAT: Strict JSON only:
{{
  "archetype": "string",
  "corporate_lifecycle_phase": "string",
  "capital_allocation_regime": "string",
  "is_long_candidate": boolean,
  "dominant_catalyst": "string",
  "primary_kill_factor": "string",
  "discovered_catalysts": ["string", "string", "string"],
  "discovered_kill_factors": ["string", "string", "string"],
  "thesis_narrative_summary": "string"
}}
"""


UNAVAILABLE = "UNAVAILABLE"
_NOT_MEASURED = (None, "", "UNAVAILABLE", "COURSE_CASE_STUDY_FIXTURE", "STALE_CARRIED_FORWARD")  # a fixture tag is not a measurement (same set as src/workflows/_step_kit.NOT_MEASURED)


def _measured_value(obj: Any, field: str, *provenance: str) -> Any:
    """`obj.field` if it was measured, else None. Every named provenance field
    must say it was; one the object does not carry counts as not measured
    (same rule as src/workflows/_step_kit.measured)."""
    val = getattr(obj, field, None)
    if val is None:
        return None
    for p in provenance:
        if getattr(obj, p, None) in _NOT_MEASURED:
            return None
    return val


def _pv(obj: Any, field: str, *provenance: str, spec: str = "", prefix: str = "",
        suffix: str = "", zero_is_absent: bool = False) -> str:
    """A measured value formatted for a prompt, or UNAVAILABLE."""
    val = _measured_value(obj, field, *provenance)
    if val is None or (zero_is_absent and not val):
        return UNAVAILABLE
    try:
        return f"{prefix}{val:{spec}}{suffix}"
    except (TypeError, ValueError):
        return f"{prefix}{val}{suffix}"


def _eps_growth(fin: Any) -> str:
    """The trailing 3-year EPS growth, with the reason it misleads when its base
    year is an outlier (2026-10-06: Lockheed's 53% from its 2017 tax-charge year
    reached Step 1 bare and came back as a "program ramp phase")."""
    text = _pv(fin, "eps_growth_3y_pct", "forward_eps_growth_3yr_provenance", spec=".1f", suffix="%")
    note = getattr(fin, "eps_growth_3yr_base_note", None)
    return text if text == UNAVAILABLE or not note else f"{text} [{note}]"


def _backlog(market: Any) -> str:
    """The contract backlog with its currency and the date it stands at, or
    UNAVAILABLE. It used to be written with a bare "$"."""
    text = _pv(market, "order_backlog_usd", "order_backlog_provenance", spec=",.0f", prefix="USD ")
    end = getattr(market, "order_backlog_period_end", None)
    return text if text == UNAVAILABLE or not end else f"{text} (remaining performance obligations at {end})"


def _currency_prefix(obj: Any, attr: str) -> str:
    """ "USD " -- the currency a value is in, written before it (it used to be
    "$" for every company)."""
    code = getattr(obj, attr, None)
    return f"{code} " if code else "(currency not stated) "


def build_factor_prompt(
    factor_id: str,
    factor_name: str,
    data_context: str,
    custom_rubric: Optional[str] = None,
) -> str:
    """Build the structured prompt for one step -- the path taken when no dossier exists.

    Same rubric as the dossier path: Homm's method for the step, with any
    measured inputs folded in. It used to read FACTOR_RUBRICS instead; see
    _method_rubric_or_raise for why that is gone.
    """
    rubric = _method_rubric_or_raise(factor_id, custom_rubric)
    return _lensed(SYSTEM_BASE_PROMPT, TOP_DOWN_FALLBACK_LINES, factor_id).format(
        factor_id=factor_id,
        factor_name=factor_name,
        factor_rubric=rubric,
        data_context=data_context,
        answer_fields=ANSWER_FIELDS,
    )


def build_archetype_prompt(
    market: Any,
    fin: Any,
    anonymize: bool = False,
    as_of_date: Optional[str] = None,
) -> str:
    """Build prompt for AI Archetype Classification and Catalyst Discovery.

    `as_of_date` is not cosmetic here. This step's output -- the dominant
    catalyst, the kill-factor and the catalyst list -- is embedded in the
    dossier that ALL 30 steps read, so anything it invents contaminates every
    one of them. It ran without a date until 2026-09-02 and duly answered from
    training memory -- two case studies came back citing events two to five
    years past their analysis dates.

    Those measured examples used to be quoted in the prompt itself, by company
    and date, together with the later events the model must not mention. That
    told a run of either case what came next, and gave away its identity to an
    anonymized run through the matching date. The rule is stated without them.
    """
    # Every figure below is shown only if it was measured, else UNAVAILABLE. This
    # used to print defaults and literal fallbacks as data: WACC 8.0 and an
    # Altman Z of 3.0 (a field this model does not even carry), a market cap of
    # $0 when none was found, gross/operating margins, D/E, Beneish, FCF and the
    # backlog as they stood whatever their provenance.
    fwd = _pv(market, "forward_pe", "forward_pe_provenance", spec=".1f", suffix="x", zero_is_absent=True)
    if fwd == UNAVAILABLE:
        trailing = _pv(market, "trailing_pe", "market_data_provenance", spec=".1f", suffix="x", zero_is_absent=True)
        if trailing != UNAVAILABLE:
            fwd = f"UNAVAILABLE (trailing P/E {trailing})"
    roic = _measured_value(fin, "roic_pct", "roic_pct_provenance")
    wacc = _measured_value(fin, "wacc_pct", "wacc_pct_provenance")
    # Only a sector/industry the identity lookup resolved; a failed lookup used
    # to arrive here as the literal "General".
    sector = _measured_value(market, "sector", "sector_industry_provenance") or UNAVAILABLE
    industry = _measured_value(market, "industry", "sector_industry_provenance") or UNAVAILABLE
    t_name = MASK_TICKER if anonymize else market.ticker
    c_name = (f"{MASK_NAME} ({sector} / {industry})" if anonymize
              else (market.company_name or UNAVAILABLE))

    return ARCHETYPE_CLASSIFIER_PROMPT.format(
        # An undated run is an analysis as of today. This used to read "the
        # analysis date given in the data below", and no date is given below.
        as_of_date=as_of_date or date.today().isoformat(),
        ticker=t_name,
        company_name=c_name,
        sector=sector,
        industry=industry,
        forward_pe=fwd,
        price_to_book=_pv(market, "price_to_book", "market_data_provenance", spec=".2f", suffix="x", zero_is_absent=True),
        market_cap=_pv(market, "market_cap", "market_cap_provenance", "market_data_provenance",
                       spec=",.0f", prefix=_currency_prefix(market, "trading_currency"), zero_is_absent=True),
        gross_margin_pct=_pv(fin, "gross_margin_pct", "gross_profit_provenance", "fundamentals_data_provenance",
                             spec=".1f", suffix="%"),
        operating_margin_pct=_pv(fin, "operating_margin_pct", "fundamentals_data_provenance", spec=".1f", suffix="%"),
        roic_pct=UNAVAILABLE if roic is None else f"{roic:.1f}%",
        wacc_pct=UNAVAILABLE if wacc is None else f"{wacc:.1f}%",
        roic_wacc_spread=UNAVAILABLE if roic is None or wacc is None else f"{roic - wacc:+.1f}%",
        debt_to_equity=_pv(fin, "debt_to_equity_ratio", "debt_to_equity_ratio_provenance", spec=".2f"),
        # The model's altman_z_score property returns only a Z computed from
        # real components (altman_z_components["z_score"]), else None. It used
        # to hold the market-value term at a constant 2.16.
        altman_z_score=_pv(fin, "altman_z_score", spec=".2f"),
        beneish_m_score=_pv(fin, "beneish_m_score", "beneish_m_score_provenance", spec=".2f"),
        # eps_growth_3y_pct is a derived property off forward_eps_growth_3yr,
        # None unless that field was measured; the provenance gate is repeated
        # here because the property's input used to default to a flat 0.10
        # (open_forward_growth_peg_point_in_time_gap.md).
        eps_growth_3y_pct=_eps_growth(fin),
        free_cash_flow=_pv(fin, "free_cash_flow", "fundamentals_data_provenance", spec=",.0f",
                           prefix=_currency_prefix(fin, "amounts_currency")),
        # A measured zero backlog is a measurement; only its provenance says
        # whether the figure is real.
        order_backlog_usd=_backlog(market),
        patent_citations_count=_pv(fin, "patent_citations_count", "qualitative_ip_data_provenance"),
    )


# STEP 1'S EVIDENCE (2026-11-25, off until measured). Step 1 classified on the
# measured figures alone, while the thirty steps read the whole filing; where the
# data layer measured no figure -- a company outside SEC, one whose first annual
# report came after the date -- it saw nothing and answered that no category
# fits, and every later step read the thesis without a direction. The switch:
#   figures (unset) -- the figures alone, as before;
#   filing          -- the figures and the company's filing, whole: the document
#                      the dossier prints (dal.dossier.company_filing);
#   tools           -- the figures and the date-locked tools (router.step_tools),
#                      the company's own filing among what they read: the step
#                      fetches what it decides it needs.
# The last two put the same question; they differ in who chooses the evidence.
STEP1_EVIDENCE_ENV = "HOMM_STEP1_EVIDENCE"
STEP1_EVIDENCE_MODES = ("figures", "filing", "tools")


def step1_evidence() -> str:
    """What Step 1 is shown beyond its figures: "figures" (nothing), "filing" or
    "tools". A value outside these fails: a misspelt measurement arm must not
    run as the default and be read as the arm."""
    raw = (os.environ.get(STEP1_EVIDENCE_ENV) or "").strip().lower()
    if raw in ("", "0", "off", "none", "figures"):
        return "figures"
    if raw in STEP1_EVIDENCE_MODES:
        return raw
    raise ValueError(f"{STEP1_EVIDENCE_ENV}={raw!r}: expected one of {', '.join(STEP1_EVIDENCE_MODES)}")


# Appended to Step 1's prompt; case-agnostic, they name what the evidence is and
# how a figure from it is cited, never what to find.
STEP1_FILING_NOTE = (
    "\n\nTHE COMPANY'S FILING ({document}) is given in full, with the company's other filings of the year up to "
    "the analysis date. The figures above are what the engine measured. Where one is UNAVAILABLE, or where a "
    "category's test turns on what the company does and how it earns, read it in the filing -- its business, "
    "its revenue and earnings over the years it reports, its margins, its dividend, its debt -- and judge it on "
    "that. A figure taken from the filing is as filed: say so, and give its period. Name in "
    "thesis_narrative_summary the figures and passages that decided the category."
)
STEP1_NO_FILING_NOTE = (
    "\n\nTHE COMPANY'S FILING: UNAVAILABLE -- no annual report or prospectus filed on or before the analysis date "
    "was found for this company."
)
STEP1_TOOLS_NOTE = (
    "\n\nTOOLS: beyond the figures above you can fetch evidence with the tools provided "
    f"({', '.join(TOOL_NAMES)}). Every tool answers only as of the analysis date -- nothing published later is "
    "visible -- and says where its answer comes from. Where the figures above leave a category's test open -- a "
    "figure UNAVAILABLE, or what the company does and how it earns -- fetch what would decide it: the company's "
    "own annual report (annual_report_section reads the one filed by the date for this company, inside or "
    "outside SEC), its filed figures, its prices, another company's filing, a series. Every fetch should serve "
    "the classification; do not fetch for its own sake. A figure you fetched is as its source states it: say "
    "so, and give its period. Name in thesis_narrative_summary the figures and passages that decided the "
    f"category. You have at most {MAX_TURNS - 2} rounds of tool calls: put the fetches that do not depend on "
    "each other into one round, fetch first what the classification most needs, and keep the last round for "
    "your answer. A long answer comes in parts (its first line says part k of n): ask for the parts you need "
    "together."
)

# The FRED examples below are kinds of series that exist for every industry
# (Rule 5, 2026-10-18). Until then they were twelve named series, two of them
# the industries of two held-out cases (defence goods output, the uranium
# price), which put those series in front of the model for those companies
# and no comparable one for anyone else. Any FRED ID is fetched either way.
METRIC_IDEATION_PROMPT = """You are Florian Homm's Chief Quantitative Strategist conducting an autonomous Information Needs Assessment for stock: {ticker} ({company_name}, Sector: {sector}, Industry: {industry}).

Look at the standard macro and company data available:
{dossier_summary}

GOAL: You have full autonomous access to multiple FREE data providers and calculation engines. Think deeply about what specialized macroeconomic series, sovereign indicators, balance-sheet XBRL line items, market options/liquidity stats, or derived formulas would provide the most critical asymmetrical edge for analyzing THIS SPECIFIC company.

AVAILABLE FREE PROVIDERS & CAPABILITIES:
1. "FRED" (Federal Reserve Economic Data):
   - Any FRED series, by its ID. The kinds of series, none of them tied to one industry: credit spreads (BAMLH0A0HYM2), breakeven inflation (T10YIE), capacity utilization (TCU), industrial production (INDPRO, and an IPG or IPN series for any NAICS industry), consumer sentiment (UMCSENT), producer prices (a WPU or PCU series for any commodity or industry), and the IMF's monthly benchmark price of a commodity (a P...USDM series).
2. "SEC_EDGAR" (Official Public XBRL Filings):
   - Concept Tags: ResearchAndDevelopmentExpense (R&D), SellingGeneralAndAdministrativeExpense (SG&A), ShareBasedCompensation (SBC), PaymentsToAcquirePropertyPlantAndEquipment (CapEx), Goodwill, OperatingLeaseLiability, PaymentsForRepurchaseOfCommonStock (Buybacks), DeferredRevenue.
3. "YFINANCE" (company statistics the engine already holds):
   - Fields: current_ratio.
4. "WORLD_BANK" (Sovereign Development Indicators, for the company's own listing country):
   - Indicator Codes: MS.MIL.XPND.GD.ZS (Military % GDP), SP.POP.GROW (Population Growth), GB.XPD.RSDV.GD.ZS (R&D % GDP), TX.VAL.TECH.MF.ZS (High-Tech Exports % of Mfg).
5. "DERIVED" (Dynamic AST Algebraic Formula):
   - Custom arithmetic formula using variables: revenue, operating_income, net_income, fcf, cash, debt, assets, liabilities, roic, wacc, gross_margin, op_margin, price, market_cap, beta, pe, backlog, gdp, fed_rate, cpi, vix.

Identify 2 to 4 specialized metrics to query or derive:

Return STRICT JSON with format:
{{
  "requested_metrics": [
    {{
      "metric_name": "string (descriptive name)",
      "category": "MACRO | INDUSTRY | FINANCIAL | PROPRIETARY",
      "provider": "FRED | SEC_EDGAR | YFINANCE | WORLD_BANK | DERIVED",
      "provider_identifier": "string (series ID, XBRL tag, YF field or WB indicator) or null",
      "derivation_formula": "string (Python math formula e.g. '(fcf / net_income) * 100' if provider is DERIVED) or null",
      "strategic_rationale": "string (why this specific metric is critical for this company's thesis)"
    }}
  ]
}}
"""


def build_metric_ideation_prompt(
    ticker: str,
    company_name: Optional[str],
    sector: Optional[str],
    industry: Optional[str],
    dossier_summary: str,
    anonymize: bool = False,
    former_names: Sequence[str] = (),
) -> str:
    """Build prompt for AI autonomous metric ideation.

    Company name, sector and industry are None when the identity lookup did
    not resolve them, and read UNAVAILABLE rather than "None". Anonymised, the
    summary is masked as well as the header: it carries Step 1's catalysts,
    which name the company as often as not.
    """
    sector = sector or UNAVAILABLE
    industry = industry or UNAVAILABLE
    t_name = MASK_TICKER if anonymize else ticker
    c_name = (f"{MASK_NAME} ({sector} / {industry})" if anonymize
              else (company_name or UNAVAILABLE))
    if anonymize:
        dossier_summary = Mask(company_name, ticker, former_names).apply(dossier_summary)

    return METRIC_IDEATION_PROMPT.format(
        ticker=t_name,
        company_name=c_name,
        sector=sector,
        industry=industry,
        dossier_summary=dossier_summary,
    )


UNCONSTRAINED_FACTOR_PROMPT = """You are an institutional equity research AI evaluating {factor_id}: {factor_name}.

You are provided with the COMPLETE, UNCONSTRAINED macroeconomic, market, fundamental, and SEC 10-K contract dossier for {company_name} ({ticker}).

EVALUATION MANDATE FOR {factor_id}:
{factor_rubric}

STRICT CONTEXTUAL & CAUSAL REASONING INSTRUCTIONS:
1. ZERO FLUFF / ZERO BOILERPLATE: Every premise must represent an authentic, verifiable empirical fact linked to a concrete economic mechanism and a definitive investment decision impact.
2. Formulate 3 to 5 structured 3-tier causal premises:
   - "empirical_fact": Quantified metric, verbatim SEC 10-K section excerpt, or material contract term.
   - "economic_mechanism": Economic transmission mechanism explaining how the fact influences margins, unit economics, ROIC, or competitive moat.
   - "decision_implication": What to DO differently because this fact is true -- positioning (Long/Short), sizing, stop-loss, entry/exit level, or the event that would invalidate the thesis.
   - "is_emergent_insight": Boolean (true if uncovering an unprompted off-balance-sheet liability, supplier bottleneck, or thesis-breaking insight).
   - "citation_ids": Dataset tags (e.g. ["S1", "S3", "S4"]).
   - "source_quote": The VERBATIM sentence from the company's filing (the COMPANY FILING section of the dossier) this premise rests on, copied character-for-character so a reader can find it in the filing. It is checked against the filing text and DROPPED if it does not occur there, so do not paraphrase, trim or reflow it; a line this engine computed is not a document and does not count. Use "" when the premise rests on a computed metric rather than filing text -- an empty quote is honest, an approximated one is a fabricated citation.
   - "source_section": Which filing section the quote came from, e.g. "Item 1A: Risk Factors".
   - Words you set in quotation marks, single or double, in any field are a document's own words, as written there; a translation in quotation marks is followed by "(translated)".
3. {closing_instruction}
4. Dataset Mapping:
   - S1: SEC EDGAR Form 10-K Audited Financial Statements & Item 1/1A/7/15 Sections
   - S2: SEC EDGAR Form 4 Insider Ownership & Governance Logs
   - S3: Yahoo Finance Market Pricing & Multiples Feed
   - S4: FRED Macroeconomic Time-Series (St. Louis Fed)
   - S5: World Bank Global Demographics & Outlays
   - S6: Yale Shiller CAPE & S&P Multiples
   - S8: CBOE Volatility Index (^VIX)

FULL COMPREHENSIVE CONTEXT DOSSIER:
{dossier_text}

OUTPUT FORMAT: Return STRICT JSON:
{{
  "structured_premises": [
    {{
      "empirical_fact": "quantified fact or contract clause citing exact numbers",
      "economic_mechanism": "concrete economic transmission mechanism to business economics",
      "decision_implication": "what to do differently: positioning, sizing, stop-loss, or thesis-invalidation trigger",
      "is_emergent_insight": false,
      "citation_ids": ["S1"],
      "source_quote": "verbatim sentence copied exactly from the company's filing, or \"\" if this premise rests on a computed metric",
      "source_section": "e.g. Item 1A: Risk Factors"
    }}
  ],
  {answer_fields}
}}
"""

# The same lens for the dossier path every analysis takes (see _lensed above).
TOP_DOWN_DOSSIER_LINES: Tuple[Tuple[str, str], ...] = (
    ('   - "empirical_fact": Quantified metric, verbatim SEC 10-K section excerpt, or material contract term.',
     '   - "empirical_fact": Quantified fact about the economy, the market or the industry -- a measured '
     'series, a market indicator, an industry figure -- or a verbatim filing excerpt about them; a fact '
     'about the company itself where this step\'s own question names it.'),
    ('   - "economic_mechanism": Economic transmission mechanism explaining how the fact influences margins, '
     'unit economics, ROIC, or competitive moat.',
     '   - "economic_mechanism": Economic transmission mechanism explaining how the fact moves the economy, '
     'the market or the industry -- demand, prices, money flows, input costs, regulation -- and through '
     'that the tailwind or headwind the industry faces.'),
    ('   - "source_quote": The VERBATIM sentence from the company\'s filing (the COMPANY FILING section of '
     'the dossier) this premise rests on, copied character-for-character so a reader can find it in the '
     'filing.',
     '   - "source_quote": Where the premise rests on the company\'s filing (the COMPANY FILING section of '
     'the dossier) -- what it says about the market or the industry, or about the company where this '
     'step\'s question names it -- the VERBATIM sentence, copied character-for-character so a reader can '
     'find it in the filing.'),
    ('Use "" when the premise rests on a computed metric rather than filing text -- an empty quote is '
     'honest, an approximated one is a fabricated citation.',
     'Use "" when the premise rests on a measured series or a computed metric rather than filing text -- '
     'an empty quote is honest, an approximated one is a fabricated citation.'),
    ('      "empirical_fact": "quantified fact or contract clause citing exact numbers",',
     '      "empirical_fact": "quantified fact about the economy, the market or the industry, citing exact '
     'numbers",'),
    ('      "economic_mechanism": "concrete economic transmission mechanism to business economics",',
     '      "economic_mechanism": "concrete transmission mechanism to the economy, the market or the '
     'industry",'),
    ('or "" if this premise rests on a computed metric",',
     'or "" if this premise rests on a measured series or a computed metric",'),
)


def build_unconstrained_factor_prompt(
    factor_id: str,
    factor_name: str,
    company_name: Optional[str],
    ticker: str,
    dossier_text: str,
    custom_rubric: Optional[str] = None,
    anonymize: bool = False,
    former_names: Sequence[str] = (),
) -> str:
    """Build complete unconstrained factor evaluation prompt with full dossier.

    RUBRIC PRECEDENCE (changed 2026-09-01):
      1. Homm's own method for this step (src/router/homm_method.py, built from
         course-pdf-34.pdf) -- his questions and his scoring bands, verbatim.
      2. `custom_rubric`, when a factor evaluator passes real computed values
         that the dossier does not otherwise surface. It is folded INTO the
         method rubric as measured input, not used instead of it.
      3. Nothing: a step with no method entry raises. (This slot held
         FACTOR_RUBRICS, the codebase's own paraphrase, until 2026-09-26, and
         then a generic stand-in instruction.)

    The reordering is the point. FACTOR_RUBRICS asked the codebase's question:
    Factor 1 was "Rate sector tailwinds 0-10. Beta < 1.1 with stable GDP growth
    (>2.0%) scores 7-10." Homm's Factor 1 asks about GDP, central-bank policy,
    money supply, inflation, unemployment, inventories, profit margins, the
    credit cycle, order books and consumer expectations -- and whether all of
    that is a tailwind for THIS industry. A model asked the narrower question
    cannot produce the broader answer, which is why the engine agreed with Homm
    on the reasoning in only 15 of 120 scored cells.
    """
    rubric, dossier_text, c_name, t_name = _step_parts(factor_id, company_name, ticker, dossier_text,
                                                       custom_rubric, anonymize, former_names)
    return _lensed(UNCONSTRAINED_FACTOR_PROMPT, TOP_DOWN_DOSSIER_LINES, factor_id).format(
        factor_id=factor_id,
        factor_name=factor_name,
        company_name=c_name,
        ticker=t_name,
        factor_rubric=rubric,
        dossier_text=dossier_text,
        answer_fields=ANSWER_FIELDS,
        closing_instruction=CLOSING_INSTRUCTION,
    )


def _step_parts(factor_id: str, company_name: Optional[str], ticker: str, dossier_text: str,
                custom_rubric: Optional[str], anonymize: bool, former_names: Sequence[str] = ()):
    """(rubric, dossier, company, ticker) exactly as a step is shown them.

    Anonymised (src/router/masking.py), the company's names and ticker are
    masked in the measured inputs and the dossier both. Homm's own method text
    is left as written: it names no company. Until 2026-10-07 only the dossier
    was masked, and only where it spelled the full legal name, so "Lockheed
    Martin" and "Lockheed" reached the model in every filing quote -- and no
    step was ever called with the flag."""
    if not anonymize:
        return _method_rubric_or_raise(factor_id, custom_rubric), dossier_text, company_name or UNAVAILABLE, ticker
    mask = Mask(company_name, ticker, former_names)
    rubric = _method_rubric_or_raise(factor_id, mask.apply(custom_rubric) if custom_rubric else custom_rubric)
    return rubric, mask.apply(dossier_text), MASK_NAME, MASK_TICKER


# ---------------------------------------------------------------------------
# THE INDEPENDENT CHECK OF A STEP'S ANALYSIS (2026-10-06; src/router/step_check.py)
#
# A second call, which did not write the step, reads what the step was given
# and then its answer, and asks two narrow questions. Nothing else reaches it:
# not Homm's case studies (the held-out set), not the company's later history.
# It carries no rating language.
# ---------------------------------------------------------------------------
class StepInputs(NamedTuple):
    """Everything a step was given to reason from, as one text, and the names
    it knew the company by. The check reads `text` and its quotes are verified
    against it."""
    text: str
    company: str
    ticker: str
    # An anonymised run's mask. The check and the step's second answer read
    # the step's answer through it: a model that recognises the company writes
    # its name whatever it was shown (the first masked Lockheed step, Factor 1
    # on 2026-10-07, wrote "LMT's $65.4B in 2020 sales").
    mask: Optional[Mask] = None


def step_inputs(factor_id: str, factor_name: str, company_name: Optional[str], ticker: str,
                dossier_text: str, custom_rubric: Optional[str] = None, anonymize: bool = False,
                former_names: Sequence[str] = ()) -> StepInputs:
    rubric, dossier, c_name, t_name = _step_parts(factor_id, company_name, ticker, dossier_text,
                                                  custom_rubric, anonymize, former_names)
    text = (f"=== HOMM'S METHOD FOR {factor_id} ({factor_name}), WITH THE VALUES MEASURED FOR THIS "
            f"COMPANY ===\n{rubric}\n\n=== THE DOSSIER ===\n{dossier}")
    return StepInputs(text, c_name, t_name, Mask(company_name, ticker, former_names) if anonymize else None)


STEP_CHECK_PROMPT = """You are checking one step of an equity analysis of {company_name} ({ticker}) as of {as_of_date}. Someone else wrote it. You are not asked to do the step again -- only to check its answer against what the step was given.

Everything the step was given comes first: Homm's method for the step with the values this engine measured, then the dossier. Nothing else was available to it.

{inputs}

=== THE STEP'S ANSWER ===
{answer}
{unmatched}
Check the answer against those inputs on these questions, and only these:

{questions}

How to check:
- The inputs above are the only evidence. Use nothing you know about this company and nothing that happened after {as_of_date}: a figure that is true but missing from the inputs is missing.
- A figure derived correctly from the inputs -- a difference, a ratio, a growth rate, a conversion -- counts as in them: check its arithmetic and its basis, not whether the result is printed there.
- A level the answer sets itself as a decision -- a stop, a size, an entry -- is not a fact, and is checked only where the answer says it was derived from the inputs.
- {judge}
- Report only what is wrong. Each finding quotes the answer's own words ("answer_says") and the words in the inputs that show the problem ("inputs_say"), both copied character-for-character: they are checked against the texts above, and a finding whose quotes are not found there is dropped. Leave "inputs_say" empty only for a figure the inputs do not contain.
- An answer with nothing wrong has no findings. Do not report style, emphasis, or what you would have added.

OUTPUT FORMAT: Return STRICT JSON:
{{
  "findings": [
    {{
      "question": {question_names},
      "where": "P1" to "P{n_premises}" for a premise, or "conclusion",
      "answer_says": "the answer's words the finding is about, copied exactly",
      "inputs_say": "the words in the inputs that show the problem, copied exactly, or \"\" for a figure the inputs do not contain",
      "problem": "what is wrong, in one or two sentences"
    }}
  ]
}}
"""

_CHECK_FIGURES = (
    "FIGURES -- Is every figure the answer states as a fact in the inputs, or derived from them correctly? "
    "And does every comparison set like against like: the same basis (a business segment or the whole "
    "company; adjusted or as reported; guidance or a result), the same period, the same currency? A figure "
    "on one basis set against a figure on another is a finding even when both figures are right.")
# Widened 2026-10-07. CONTRADICTION covered measured values only, so a claim
# the filing contradicts in words -- cost-plus terms passing every cost
# through, beside "may not be fully recoverable ... particularly fixed-price
# contracts" -- passed.
_CHECK_CONTRADICTION = (
    "CONTRADICTION -- Does any premise, or the conclusion, contradict what the inputs say -- a value or signal "
    "they measured, or a statement in their own words (a filing's account of its contracts, costs, risks or "
    "business) -- without saying so? An answer may weigh a signal or a statement down or argue against it, but "
    "it must name it; one that states the opposite of what the inputs say, or reasons as if it were not there, "
    "is a finding.")
# A third question, RULE -- does the grade follow from Homm's grading -- left
# this check on 2026-10-07 with the grade, and was removed with the grading on
# 2026-10-15.
_CHECK_JUDGE_PLAIN = ("Do not judge whether you would have concluded differently: only whether the answer "
                      "is true to its inputs.")


def build_step_check_prompt(inputs: StepInputs, as_of_date: Optional[str], answer_text: str,
                            unmatched: Sequence[str], n_premises: int, unmatched_quotes: Sequence[str] = ()) -> str:
    """The independent check of one step's analysis: its figures and its
    reading of its inputs. It names no rating at all."""
    questions = [_CHECK_FIGURES, _CHECK_CONTRADICTION]
    names = ["FIGURES", "CONTRADICTION"]
    unmatched_block = ""
    if unmatched:
        unmatched_block = (
            "\nFIGURES THIS ENGINE COULD NOT FIND, TO THEIR ROUNDING, IN THE INPUTS. Most will be derivations: "
            "check each one's arithmetic and basis. One that is neither in the inputs nor derived from them "
            "correctly is a finding:\n" + "\n".join(f"- {u}" for u in unmatched) + "\n")
    if unmatched_quotes:
        # 2026-11-13: a block of its own, only where there is a passage, so a
        # check without one is asked as before.
        unmatched_block += (
            "\nPASSAGES THE ANSWER QUOTES THAT THIS ENGINE COULD NOT FIND IN THE INPUTS. A passage the answer "
            "presents as a document's own words that occurs in none of the inputs is a finding -- the step may have "
            "quoted a part of a document it never fetched. One the answer marks as its own words or a paraphrase is "
            "not:\n" + "\n".join(f"- {u}" for u in unmatched_quotes) + "\n")
    return STEP_CHECK_PROMPT.format(
        company_name=inputs.company, ticker=inputs.ticker,
        as_of_date=as_of_date or date.today().isoformat(),
        inputs=inputs.text, answer=answer_text, unmatched=unmatched_block,
        questions="\n\n".join(f"{i}. {q}" for i, q in enumerate(questions, 1)),
        judge=_CHECK_JUDGE_PLAIN,
        question_names=" | ".join(f'"{n}"' for n in names),
        n_premises=n_premises,
    )


def build_step_redo_prompt(step_prompt: str, first_answer: Dict[str, Any], findings: Sequence[Any]) -> str:
    """The step asked once more, with its first answer and what the check
    found in it. `findings` are StepCheckFinding objects. A grade or verdict
    the model wrote unasked is not shown back to it."""
    # The engine's own fields ("_tool_calls": every fetch with its whole result
    # and each document's text) are not the answer (2026-11-14): one step's
    # second request reached 2.64M characters this way and was refused four
    # times, so its first answer stood with the check's findings in it. The
    # calls are listed instead; the step has its tools again, and the recheck
    # still reads what the first answer fetched.
    shown = {k: v for k, v in first_answer.items()
             if k not in ("check_responses", "rating", "verdict") and not str(k).startswith("_")}
    calls: List[str] = []
    for c in first_answer.get("_tool_calls") or []:
        if not isinstance(c, dict) or c.get("repeat"):
            continue
        args = ", ".join(f"{k}={v}" for k, v in (c.get("arguments") or {}).items())
        line = f"{c.get('tool')}({args})" + (" [failed]" if c.get("error") else "")
        if line not in calls:
            calls.append(line)
    fetched = ("The first answer fetched with the tools (their results are not repeated here; fetch again what "
               "you need to correct or to keep):\n" + "\n".join(f"- {c}" for c in calls) + "\n\n") if calls else ""
    listed = []
    for i, f in enumerate(findings, 1):
        said = f'The inputs say: "{f.inputs_say}". ' if f.inputs_say else "The inputs do not contain it. "
        listed.append(f'{i}. [{f.where}, {f.question}] The answer says: "{f.answer_says}". {said}{f.problem}')
    return (
        f"{step_prompt}\n\n"
        "=== A FIRST ANSWER TO THIS STEP, AND WHAT AN INDEPENDENT CHECK FOUND IN IT ===\n"
        "A first answer to this step was checked against the inputs above. The first answer:\n"
        f"{json.dumps(shown, ensure_ascii=False, indent=1, default=str)}\n\n"
        f"{fetched}"
        "What the check found (P1, P2 ... are that answer's premises in order):\n"
        + "\n".join(listed) + "\n\n"
        "Answer the step again, in full and in the same JSON format. For each finding: where the inputs bear "
        "it out, correct the answer -- the figure, the comparison, the premise, and the conclusion where it rested "
        "on what you correct; where you are certain the finding is mistaken, keep that part and say why. "
        "Change nothing the findings do not touch. Add one field to the JSON:\n"
        '  "check_responses": [{"finding": 1, "corrected": true, "note": "what you changed, or why the '
        'finding does not hold"}]\n')



# ---------------------------------------------------------------------------
# CHAPTER 2 -- Homm's "Einleitung"
#
# Every case study in the course opens the same way (course-pdf-36 to 41): a
# short business description, the latest fiscal year's revenue,
# EBITDA and net income, the customer split by geography, and the revenue split
# by segment. It is the frame the 30 steps hang off.
#
# In this engine it was a hand-written per-ticker table: six `elif "CCJ" in
# t_clean` branches carrying prose AND figures such as "U.S. Government /
# Department of Defense: ~74%" with no source, and a generic filler paragraph
# for every other company. The financial lines beside it were real, which is
# what made the invented ones read as measured.
#
# So Chapter 2 is now written from the same dossier the 30 steps read, with the
# same rule that governs them: quote the filing or say the filing does not
# disclose it.
# ---------------------------------------------------------------------------
COMPANY_PROFILE_PROMPT = """You are writing the opening section of an institutional case study on {company_name} ({ticker}), as of {as_of_date}.

This is Florian Homm's "Einleitung": the short factual frame that precedes his 30 analytical steps. His own reads like this: what the company does, its position in its industry, the scale of its asset base, where its customers are, and how revenue splits by segment -- roughly 150-250 words, specific, no adjectives that are not load-bearing.

WRITE IT FROM THE DOSSIER BELOW. Two hard rules:
1. Every concrete claim -- a percentage, a segment, a customer concentration, a reserve figure, a geography -- must come from the dossier text. If the filing does not break out a split, write exactly "Not disclosed in the filing" for that field. Do NOT estimate, do NOT reason from industry norms, do NOT carry over what you happen to know about this company from training. An invented split is the single worst failure here, because it will be read as measured.
2. Do not evaluate or recommend. This section frames the company; the 30 steps judge it.

The financial aggregates are already measured and are given to you below -- use them as written rather than re-deriving them from the text.

MEASURED FINANCIALS (point-in-time, provenance-checked):
{financial_facts}

FULL DOSSIER:
{dossier_text}

OUTPUT FORMAT: Return STRICT JSON:
{{
  "business_description": "150-250 words: what the company does, its segments, its position in the industry, its asset base. Specific and sourced.",
  "customer_breakdown": "customer concentration or channel split with percentages if the filing discloses them, else exactly: Not disclosed in the filing",
  "geographic_breakdown": "revenue or customer split by geography with percentages if the filing discloses them, else exactly: Not disclosed in the filing",
  "source_quotes": ["verbatim sentences from the company's filing supporting the claims above, copied character-for-character; each is checked against the filing text and dropped if it does not occur there"]
}}
"""


def build_company_profile_prompt(
    company_name: Optional[str], ticker: str, as_of_date: Optional[str], dossier_text: str,
    financial_facts: str,
) -> str:
    # An undated run is an analysis as of today; this used to read "as of the
    # analysis date", which names no date at all.
    return COMPANY_PROFILE_PROMPT.format(
        company_name=company_name or UNAVAILABLE, ticker=ticker,
        as_of_date=as_of_date or date.today().isoformat(),
        dossier_text=dossier_text, financial_facts=financial_facts,
    )
