"""
src/router/homm_method.py -- Homm's own method, per step, as the rubric.

WHY THIS REPLACES FACTOR_RUBRICS
The rubrics in prompts.py were written by this codebase. They are reasonable
paraphrases, but they are not Homm's method, and the difference is not cosmetic.
His Factor 1 asks about GDP, central-bank rate and money-supply policy,
inflation, unemployment, corporate inventories, profit margins, the credit
cycle, order books and consumer expectations -- eleven named lines of enquiry.
The rubric that replaced it read, in full: "Rate sector tailwinds 0-10. Beta
< 1.1 with stable GDP growth (>2.0%) scores 7-10."

That gap is the whole quality problem. An audit of all 180 step-cases found the
engine agreeing with Homm on the reasoning in 15 of 120 scored cells; 70 landed
the right number from a different measurement. A model asked the codebase's
question cannot answer Homm's.

So the rubric is now BUILT from `data/homm_method_spec.json`, which carries his
questions verbatim out of course-pdf-34.pdf. German is kept as written: it is
the source of truth, and every paraphrase in this project so far has drifted
from what it claimed to summarise.

WHAT THIS MODULE DOES NOT DO
It does not supply a score, a grade, or a band. Nine rubrics used to end
"Deterministic reference score ... Defend why score is exactly N", and on a
measured run all nine reproduced that number exactly while the eleven that did
not leak it moved. Homm's scoring bands left the rubric on 2026-10-07 (an
analysis is written with no grade in view), and the grading that read them in a
call of its own was removed on 2026-10-15: the engine is the analysis alone.
"""

import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Tuple, get_args

from ..schemas.core import Evaluability

_SPEC_PATH = Path(__file__).resolve().parent / "data" / "homm_method_spec.json"


@lru_cache(maxsize=1)
def _spec() -> Dict:
    return json.loads(_SPEC_PATH.read_text())


def _step_number(step_id: str) -> Optional[str]:
    """'Factor 13' / 'Point 27' -> '13' / '27'."""
    parts = (step_id or "").split()
    return parts[1] if len(parts) == 2 and parts[1].isdigit() else None


def method_for(step_id: str) -> Optional[Dict]:
    return _spec()["steps"].get(_step_number(step_id) or "")


def analyst_questions(step_id: str) -> Optional[List[str]]:
    """Homm's questions for the step, or None when the spec has no entry."""
    m = method_for(step_id)
    return list(m["analyst_questions_de"]) if m else None


# One of Homm's questions (Point 27) asks whether every argument went into his
# "Punktevergabe" -- his allocation of points. An analysis allocates none, and a
# prompt that names one reintroduces the grading it is written without; the
# question asks about the analysis instead. The spec keeps his wording verbatim.
def _without_points_allocation(text: str) -> str:
    return re.sub(r"\bPunktevergabe\b", "Analyse", text)


# Points 21-30 each put one question to the thesis, and Homm answers each on
# its own subject. On the Lockheed run of 2026-10-15 most of the ten points
# instead re-derived the same target, stop and kill lines (2026-10-15; the
# dossier now shows those only to the steps that ask about them,
# src/workflows/_step_kit.VALUATION_STEPS / THESIS_STEPS).
POINT_SCOPE = (
    "THIS POINT PUTS ONE QUESTION TO THE THESIS. Answer it from the evidence that bears on it. The "
    "other points examine the rest -- the chance-risk ratio against a stop (Point 21), the probability "
    "the thesis plays out (Point 22), the catalyst's timeframe (Point 24), what the price already "
    "holds (Point 26), the case against it (Point 27) -- so do not work those out again here unless "
    "this point's own question turns on them.")


# The points also kept raising the same filing facts. On a run of 2026-10-15
# (one of the cases) the two most material items in the company's annual
# report -- an unfunded pension plan and a tax change's cash effect -- came up
# in 9 and in all 10 of the points, 17 of those 19 premises flagged as an
# "emergent insight": the template every step shares asks for an "unprompted
# off-balance-sheet liability ... or thesis-breaking insight", and a point sees
# the whole filing but not the factors' premises, so it cannot know they were
# weighed. His third part verifies the thesis the factors built ("Teil 3: 10
# Faktor-Verifizierung", the scoring table of course-pdf-34.pdf), and each of
# his points asks its own question (S4.3, pp.26-31). Two of them turn on the
# earlier work -- that no significant fact was overlooked (S4.3.3) and that the
# earlier answers were given rationally (S4.3.7) -- and the note leaves those
# to their question. HOMM_POINT_FILING_SCOPE=0 asks the points without it (a
# measurement switch).
POINT_FILING_SCOPE = (
    "The twenty factors before the points each read the company's filing and figures and weighed what "
    "they found -- its liabilities, its risks, its guidance -- and the points verify the thesis those "
    "factors built (Homm's 'Teil 3: 10 Faktor-Verifizierung', course-pdf-34.pdf). A fact from the "
    "filing therefore enters this point only where this point's own question turns on it, however "
    "material it is to the company, and it is an emergent insight here only if it bears on this "
    "question: restating what the factors weighed verifies nothing. Three premises that answer this "
    "point's question are a complete answer.")


def point_filing_scope() -> bool:
    """Points 21-30 are told the factors already weighed the filing
    (POINT_FILING_SCOPE). On by default since 2026-10-16;
    HOMM_POINT_FILING_SCOPE=0 asks them as before that date."""
    return os.environ.get("HOMM_POINT_FILING_SCOPE", "1").strip().lower() not in ("0", "false", "off", "no")


# Factors 1-10 are the top-down half of Homm's method. His total-return
# approach "tries to combine both the bottom-up approach (company-specific
# factors) and the top-down approach (macroeconomic factors)"
# (course-pdf-34.pdf S4.1.7, p.14), and the method sets the ten macro factors
# (S4.1, p.9) before the ten micro factors that examine the company (S4.2,
# p.18). His macro questions ask about the industry, the market or a region;
# three also name the company: a correlation that matters "for the industry or
# the company" (S4.1.4), the "sector and industry of the company" and the beta
# (S4.1.7), and how strongly "the industry / the company" is affected by
# material, labour and other input costs (S4.1.8). The template every step
# shares asked each premise how its fact moves the company's margins, and on
# the run of 2026-10-15 read beside his case the macro steps answered with the
# company's own contracts, backlog and margins. This note, and the premise lines
# in prompts.TOP_DOWN_DOSSIER_LINES, ask them about their own subject instead.
# On by default since it was measured on two cases from different industries
# (2026-10-16: the company dropped out of every macro step's premises, one
# case's Factor 6 took his cost-position driver, and nothing became unanswerable);
# HOMM_TOP_DOWN_LENS=0 asks the old way, as a measurement switch. It is a rule
# about the subject, not a count of company premises.
TOP_DOWN_STEPS = frozenset(f"Factor {n}" for n in range(1, 11))

TOP_DOWN_SCOPE = (
    "THIS IS ONE OF HOMM'S TEN MACRO FACTORS, THE TOP-DOWN HALF OF HIS METHOD. His total-return approach "
    "'tries to combine both the bottom-up approach (company-specific factors) and the top-down approach "
    "(macroeconomic factors)' (course-pdf-34.pdf S4.1.7, p.14): the ten macro factors are its top-down "
    "part, and the ten micro factors after them examine the company itself. The subject of this step is "
    "therefore the economy, the market and the industry. The company enters as one member of its "
    "industry, and directly only where this step's own questions name the company; otherwise a fact "
    "about the company alone -- its contracts, its guidance, its margins -- answers this step only "
    "through what it shows about its market or its industry.")


def top_down_lens() -> bool:
    """Factors 1-10 are told their subject (TOP_DOWN_SCOPE) and asked what each
    premise's fact does to the economy, the market or the industry
    (prompts.TOP_DOWN_DOSSIER_LINES). On by default since 2026-10-16;
    HOMM_TOP_DOWN_LENS=0 turns it off, and every prompt is then the one asked
    before that date."""
    return os.environ.get("HOMM_TOP_DOWN_LENS", "1").strip().lower() not in ("0", "false", "off", "no")


def top_down_lens_for(step_id: str) -> bool:
    return step_id in TOP_DOWN_STEPS and top_down_lens()


def build_method_rubric(
    step_id: str,
    computed_inputs: Optional[str] = None,
    qualitative_focus: Optional[str] = None,
) -> Optional[str]:
    """The rubric for one step: Homm's questions and our real numbers.

    `computed_inputs` is what the engine measured for this company -- passed in
    so the model reasons from real values rather than inventing its own. It must
    never contain a score: since 2026-09-06 there is no deterministic score for
    it to leak, and the measurement strings were stripped of the score
    arithmetic (tilts, adjustments, base scores) that used to travel with them.
    src/workflows/measured.py::format_measured_inputs builds this block.

    `qualitative_focus` names the part of the question no computation can reach,
    so the model spends its effort there instead of restating arithmetic.

    Returns None for a step with no spec entry. The prompt builders raise on
    that rather than substituting a rubric of their own.
    """
    m = method_for(step_id)
    if not m:
        return None

    parts = [
        f"You are answering Florian Homm's own analytical step {step_id}: "
        f"{m['name']} -- \"{m['title_de']}\".",
        "",
    ]

    # Some steps open with a paragraph of Homm's own framing before the bullet
    # list, and it carries the part of the method the questions alone do not:
    # 4.1.6 names profit development as the LESSER success factor and puts the
    # timing of the industry's own arc beside it. Dropping it left the step with
    # a "one of the following factors" question and no list (see the spec's own
    # entry before this was repaired).
    if m.get("context_de"):
        parts += [
            "HOMM'S OWN FRAMING OF THIS STEP (verbatim):",
            f"  {m['context_de']}",
            "",
        ]

    parts += [
        "HOMM'S OWN QUESTIONS FOR THIS STEP (verbatim from his methodology, "
        "course-pdf-34.pdf). Work through the ones the evidence can actually "
        # Until 2026-11-25 this went on "-- Homm does exactly that, recording where
        # his team could not reach an operator or verify a claim": what his team did
        # in the held-out cases, in every step's rubric (Rule 2).
        "support, and say plainly which you could not answer and why. An honest gap is part "
        "of the analysis; a confident answer without evidence is not.",
    ]
    for q in m["analyst_questions_de"]:
        parts.append(f"  - {_without_points_allocation(q)}")

    if step_id.startswith("Point "):
        parts += ["", POINT_SCOPE]
        if point_filing_scope():
            parts.append(POINT_FILING_SCOPE)
    elif top_down_lens_for(step_id):
        parts += ["", TOP_DOWN_SCOPE]

    # NO GRADING HERE (user rule 2026-10-07). An analysis is written with no
    # grade in view: no vocabulary, no bands, not even an instruction not to
    # give one -- an instruction the model can quote is one it will quote ("No
    # numeric score is issued per mandate" appeared 13 times across six cases
    # when the mode was explained to it). Until 2026-10-07 the bands were here
    # whenever ratings were on, so the analysis was written toward a grade; the
    # grading call that then read the finished analysis beside them was removed
    # on 2026-10-15.

    if computed_inputs:
        parts += [
            "",
            "REAL VALUES THIS ENGINE MEASURED for this company at this date. Use "
            "these rather than recalling figures: they are point-in-time and "
            "provenance-checked. Where one reads UNAVAILABLE, that is a genuine "
            "gap -- treat it as unknown, never substitute a plausible number:",
            f"  {computed_inputs}",
        ]

    if qualitative_focus:
        parts += [
            "",
            "WHERE YOUR JUDGMENT IS ACTUALLY NEEDED (no computation reaches "
            f"this): {qualitative_focus}",
        ]

    parts += [
        "",
        "Ground every premise in a specific fact from the dossier -- a filing "
        "sentence, a contract term, a named competitor, a measured figure. A "
        "premise that would read the same for any company in this sector is not "
        "a premise. Cite the real number or the real clause.",
        "",
        # 2026-10-06: Lockheed's 2021 guidance for its business-SEGMENT margin
        # (~11.0%) was set against its 2020 CONSOLIDATED margin (13.2%) and read
        # as a 2.2-point fall, by Haiku and by Opus alike; its 2020 segment
        # margin was 10.9%, so the guidance was flat.
        "Compare like with like. A figure quoted from a filing may be on another "
        "basis than the engine's measured figures -- a business segment rather "
        "than the consolidated company, adjusted or non-GAAP rather than GAAP, "
        "guidance rather than a result, another period or currency. Set a quoted "
        "figure only against one stated on the same basis; where the dossier "
        "gives none for the earlier period, say the comparison cannot be made "
        "rather than making it.",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# WHERE JUDGMENT IS ACTUALLY NEEDED, per step.
#
# Derived by comparing Homm's questions above against what the deterministic
# path can compute. These are the questions that survive: the ones no ratio
# answers, which is precisely where the engine was substituting one.
# ---------------------------------------------------------------------------
QUALITATIVE_FOCUS: Dict[str, str] = {
    "Factor 1": "whether the measured regime is a tailwind or a headwind FOR THIS INDUSTRY specifically -- Homm judges the industry's wind, not the market's. Name the transmission channel.",
    "Factor 2": "the size and growth of the addressable market, which demographic drivers actually move this company's demand, and whether it rides a secular trend. Population growth is a proxy, not the answer.",
    "Factor 3": "intermediation/disintermediation, and whether a sector-wide re-rating or de-rating is in prospect. Homm counts it in the industry's favour only when flows are favourable AND multiples are low enough to re-rate.",
    "Factor 4": "whether each correlation HELPS OR HURTS this position, and whether any long-standing correlation is about to break. Sign and thesis-direction matter more than magnitude.",
    "Factor 5": "which bandranges are at genuine extremes versus merely elevated, and over what horizon mean reversion would plausibly bite.",
    "Factor 6": "the actual barriers to entry and the industry's real success factors -- switching costs, network effects, regulatory moats, cost-curve position. Margin percentile is a symptom, not a cause.",
    # The worked asymmetry that used to illustrate this line -- a downside
    # scenario and an upside scenario, each with its move and its probability --
    # was one held-out case study's own Factor 7 figures, verbatim from its
    # scoring paragraph. The method chapter states no such example.
    "Factor 7": "the probability-weighted top-down payoff: each scenario's move weighted by its probability, downside against upside (course-pdf-34 S4.1.7 and S4.3.2); state your scenarios, your probabilities and why.",
    "Factor 8": "which specific input costs this company is exposed to and whether it can pass them through -- pricing power, contract structure, hedges, indexation clauses.",
    "Factor 9": "the real nature of the government relationship -- dependence, subsidy, regulation, procurement -- and whether the state's part in this industry helps or hurts it (course-pdf-34 S4.1.9).",
    # Until 2026-11-25: "whether ideological and policy direction helps or hurts
    # this specific industry", the engine's policy-exposure question, not his
    # (S4.1.10, pp.16-17: ESG objectives and the leading government's efficiency).
    "Factor 10": "how ideological ESG objectives act on the economy of the listing's region and on this industry -- reporting costs, over-regulation, subsidies, an industry's (wrongly) negative image -- whether only regionally or globally, which other ideologies act on the market, and how economically efficiently the region's leading government acts (course-pdf-34 S4.1.10).",
    "Factor 11": "which multiples are the RIGHT ones for this industry, whether cheapness is a value trap, and where the company sits against its own historical band -- not just the peer median.",
    # Until 2026-11-25 this ended "whether a cyclical is preserving value at a
    # trough rather than destroying it" -- one held-out case's reading of value
    # preservation. His method defines Werterhalt as a company that merely
    # preserves real value (S4.2.2 p.20).
    "Factor 12": "which of his three classes the company is in -- value creator, value preserver ('lediglich einen realen Werterhalt'), value destroyer -- and whether that differs with the horizon (trade, medium term, long term) because the business is cyclical (course-pdf-34 S4.2.2).",
    "Factor 13": "Porter's five forces and Homm's additions: market share, brand, switching costs, network effects, first-mover advantage, supplier and buyer power, substitutes, barriers to entry. This is a documents question; no margin ratio answers it.",
    "Factor 14": "whether the growth rate in the PEG is durable, and whether the earnings base is cyclically depressed or inflated.",
    # Until 2026-11-25 this ended "For a pre-profit company say so and value it
    # relatively": the peer multiple is his Factor 11 (S4.2.1); his Factor 15
    # values the company "neben dem Vergleich zur Peergroup" (S4.2.5 p.21), and
    # its four questions are the ones now named.
    "Factor 15": "the assumptions the valuation rests on and what would have to be true for them to hold; whether single parts can be valued apart, by past M&A transactions or their own cash flows, or (in)tangible assets make up a large part of the company; and whether the implied value is above or below the market capitalisation (course-pdf-34 S4.2.5).",
    # Until 2026-10-16 this line ended "Recurring backlog is explicitly NOT a
    # catalyst under Homm's own ruling." No such ruling exists: his section
    # (course-pdf-34 S4.2.6, p.21) never mentions backlog, his theory names an
    # unfilled order book only as an indicator to watch (course-pdf-29 p.12),
    # and the only course text that discusses a backlog is one held-out case.
    "Factor 16": "the specific forward event that would move the price -- internal, coming from the company itself, or external, acting on the company or its industry -- when it would come, and what effect it would have; and the kill-factor that would invalidate the thesis (course-pdf-34 S4.2.6).",
    "Factor 17": "the Buffett test in Homm's own words: would you buy the whole company if the exchange closed for ten years? Answer it as a judgment about the business, not a composite of ratios.",
    "Factor 18": "how this position sits against the rest of a book -- what it correlates with, what could hedge it, and what that costs.",
    "Factor 19": "accounting quality, transparency, insider alignment and culture. Insider dollar flows are one input; compensation structure, disclosure candour and restatement history are the rest.",
    "Factor 20": "whether margins are at a cyclical high or low, and what structurally drives them from here -- mix, pricing, input costs, scale.",
    "Point 21": "the bottom-up payoff against a real stop: Homm requires at least 3:1 risk-adjusted.",
    "Point 22": "how likely the thesis is to actually play out, and what has to happen for it to work.",
    "Point 23": "whether a mechanical screen corroborates or contradicts the thesis, and what the screen cannot see.",
    "Point 24": "whether the catalyst's timeframe matches the holding period you would actually accept.",
    "Point 25": "the paradox test: great company versus great investment, and bad company versus good investment. They are different questions.",
    "Point 26": "what consensus already prices in, and where your view genuinely differs from it.",
    "Point 27": "argue the OPPOSITE case as strongly as you can, then say honestly whether it survives. Homm's point here is falsification, not confirmation.",
    "Point 28": "whether there is a real, statable reason this position beats the index rather than tracking it.",
    # Until 2026-11-25 this said "Homm records this himself when it fails": what
    # he did in the held-out cases, not a rule of S4.3.9.
    "Point 29": "what you legally know that the market does not -- from customers, suppliers, employees, competitors and other parties beside the management, his Competitive Verification (course-pdf-34 S4.3.9) -- and whether you have any such edge at all.",
    "Point 30": "what this position does to overall portfolio risk and concentration.",
}


# Whether a step could be answered at all (user decision 2026-09-27 (b)). The
# model states one of these beside its conclusion; the order is the schema's
# (src/schemas/core.StepConclusion.evaluability). A fourth state, INCOMPLETE,
# is the engine's -- the model could not author the step -- and is never asked.
EVALUABILITY_VALUES: Tuple[Evaluability, ...] = get_args(Evaluability)


# Three of the lines above were written about the company for a step whose
# question is about the industry or the economy, and they pulled the macro
# steps back to the company after the top-down lens had turned them (the runs
# of 2026-10-16 on two of the cases): Factor 2's "this company's demand",
# where S4.1.2 (p.10) asks about the demand of the relevant market and "Surft
# die Branche auf einem saekularen Trend?"; Factor 6's barriers to entry,
# switching costs and network effects -- Porter's forces, the subject of Factor
# 13 -- where S4.1.6 (p.13) asks for the industry's success factors and their
# momentum in five categories and ranks profit development below them; and
# Factor 8's company input costs alone, where S4.1.8 (p.14) asks whether the
# macro trend is a virtuous or a vicious cycle and how it reaches the industry,
# the company named beside it. These replace them under the lens
# (HOMM_TOP_DOWN_LENS=0 keeps the lines above).
TOP_DOWN_FOCUS: Dict[str, str] = {
    "Factor 2": "the size and growth of the industry's addressable market, which demographic drivers actually move the industry's demand, and whether the industry rides a secular trend (course-pdf-34 S4.1.2). Population growth is a proxy, not the answer.",
    "Factor 6": "the industry's real success factors and whether their momentum is positive or negative in each of his five categories -- industry, sector, country, politics, currency -- and when in the industry's arc it pays to invest (course-pdf-34 S4.1.6). Homm counts profit development as one success factor and the lesser one; a company's margin is a symptom, not the industry's success factor.",
    "Factor 8": "whether the macro trend is a virtuous or a vicious cycle -- central-bank and political intervention, zombie firms, pressure from rates, currencies and inflation -- and how it reaches the industry's interest, labour, material and other input costs; then, since his questions name the company too, which of those costs this company bears and whether it can pass them through (course-pdf-34 S4.1.8).",
}


def qualitative_focus_for(step_id: str) -> Optional[str]:
    if step_id in TOP_DOWN_FOCUS and top_down_lens_for(step_id):
        return TOP_DOWN_FOCUS[step_id]
    return QUALITATIVE_FOCUS.get(step_id)
