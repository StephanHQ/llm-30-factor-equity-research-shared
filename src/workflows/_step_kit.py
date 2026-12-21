"""The generic scaffolding every one of the thirty method steps is built on.

Until this module existed the four helpers below were carried three times over,
once in each cluster module. `build_dataset_citation`, `build_document_citation`
and `citation_for_premise` were byte-identical copies. `synthesize_step` was the
same 98-line function under three names (`_synthesize_factor`,
`_synthesize_micro_factor`, `_synthesize_verif_point`), differing only in the
default value of `premise_category` -- a default no caller ever used, since all
thirty step evaluators pass that argument explicitly. Collapsing them is
therefore a move, not a behaviour change.

A step file imports from here; nothing here imports a step.
"""

import hashlib
import logging
import os
from datetime import date
from typing import Any, Callable, List, Optional, cast, get_args
from ..router import carry_forward
from ..router.llm_router import LLMRouter
from ..router.homm_method import EVALUABILITY_VALUES, TOP_DOWN_STEPS
from ..schemas.core import (EvidenceCitationObject, PremiseCategory, Quarter, SourceType, StepConclusion,
                            StrictDateObject, StrictThoughtsObject, StructuredPremise)
from ..schemas.factor import FactorCategory, FactorEvaluationObject
from .errors import QualitativeLayerFailed
from .measured import format_measured_inputs, unavailable_inputs
from ..logging_setup import log_context

logger = logging.getLogger(__name__)


# -------------------------------------------------------------------------------------------------
# WAS THIS INPUT MEASURED? -- the one gate every step evaluator reads through
# -------------------------------------------------------------------------------------------------
# A provenance tag that does not denote a reading. COURSE_CASE_STUDY_FIXTURE is
# a figure typed into data_fetcher.HISTORICAL_PRESETS from the course's own
# case-study text: a hardcoded fact keyed by ticker, and for the six case
# studies the answer key's own evidence -- so a step treats it exactly like a
# value nobody measured. STALE_CARRIED_FORWARD (macro_regime) is a real print
# older than its series' staleness limit: not the value as of the analysis
# date, so it is not a measurement of it either.
NOT_MEASURED = frozenset({None, "", "UNAVAILABLE", "COURSE_CASE_STUDY_FIXTURE", "STALE_CARRIED_FORWARD"})


def is_measured(provenance: Optional[str]) -> bool:
    """True only for a tag naming a real source."""
    return provenance not in NOT_MEASURED


def measured(obj: Any, field: str, *provenance_fields: str) -> Any:
    """`obj.field` when it is a measurement, else None.

    Every named provenance field must name a real source. A provenance field the
    object does not carry counts as NOT measured -- a companion another change is
    still adding (market_cap_provenance) reads UNAVAILABLE until it exists,
    rather than letting the placeholder beside it through.
    """
    if obj is None:
        return None
    val = getattr(obj, field, None)
    if val is None:
        return None
    for prov in provenance_fields:
        if not is_measured(getattr(obj, prov, None)):
            return None
    return val


def measured_field(obj: Any, field: str, fallback_provenance: str) -> Any:
    """`obj.field` gated on its dedicated `<field>_provenance` when the model
    carries one, else on the named snapshot-level flag (the same fallback
    convention as fundamentals_history.field_provenance)."""
    dedicated = f"{field}_provenance"
    return measured(obj, field, dedicated if hasattr(obj, dedicated) else fallback_provenance)


def label(val: Any) -> str:
    """A text field (company name, sector, industry, ETF, country) for the
    model: the value itself, or UNAVAILABLE when it was not resolved -- never
    the string "None" and never a stand-in such as "General"."""
    return "UNAVAILABLE" if val in (None, "") else str(val)


_QUARTERS: tuple[Quarter, Quarter, Quarter, Quarter] = ("Q1", "Q2", "Q3", "Q4")


def step_data_date(dossier: Any = None, as_of_date: Optional[str] = None) -> Optional[StrictDateObject]:
    """The analysis date a step's inputs are point-in-time to, as the report's
    data_date: the explicit as_of_date, else the dossier's analysis_date, else
    None. Every step used to stamp a literal 2026-08-13 here whatever date it
    was actually run for."""
    raw = as_of_date or getattr(dossier, "analysis_date", None)
    if not raw:
        return None
    d = date.fromisoformat(str(raw)[:10])
    return StrictDateObject(iso_timestamp=f"{d.isoformat()}T00:00:00Z", year=d.year,
                            quarter=_QUARTERS[(d.month - 1) // 3], month=d.month)


def build_dataset_citation(
    doc_name: str, metric_text: str, source_type: SourceType = "FRED_SERIES"
) -> EvidenceCitationObject:
    """Cite a COMPUTED metric honestly -- as a derived value, not a document quote.

    RULE 4 CORRECTION (2026-09-01). This used to put `metric_text` -- the
    engine's own generated string, e.g.
    "GROSS_PROFIT_MARGIN: UNAVAILABLE (filer reports no separate gross-profit
    line...)" -- into `exact_verbatim_quote`, hash it, and attribute it to a
    named filing such as "SEC EDGAR Audited Income Statements". Measured on a
    real report: 90 of 90 citations were of this shape, and none carried a URL.

    The SHA-256 was valid, which is what made it convincing: it hashed the
    engine's own sentence. Rule 4 requires "verbatim text matching source
    documents", and a self-hash satisfies the letter of it while inverting the
    intent -- the engine was citing documents it had never opened.

    A derived metric is a legitimate thing to record. It is just not a quote. So
    the verbatim-quote field is left EMPTY here, and the computed value goes in
    `section_or_item` where it belongs, tagged so nothing downstream can mistake
    it for filing text. Use `build_document_citation` below when real fetched
    text is genuinely available.
    """
    h = hashlib.sha256(metric_text.strip().encode("utf-8")).hexdigest()
    return EvidenceCitationObject(
        citation_id=f"CITE-{h[:8].upper()}",
        source_type=source_type,
        source_name=doc_name,
        source_doc=doc_name,
        section_or_item=f"DERIVED_METRIC (computed by this engine, not quoted): {metric_text}",
        # Deliberately empty: there is no document quote here to verify.
        exact_quote_1_1="",
        exact_verbatim_quote="",
        # And therefore NO hash. The hash exists to prove a quote matches its
        # source document; stating one over text we are not quoting is the same
        # false assurance this change removes. IntegrityValidator skips the
        # comparison when the stated hash is empty, which is the correct
        # outcome: nothing to verify, so nothing verified.
        verification_hash="",
        sha256_hash="",
    )


def build_document_citation(
    doc_name: str, verbatim_quote: str, source_type: SourceType = "SEC_10K",
    section: str = "", page_or_coordinate: str = "", source_url: Optional[str] = None,
) -> EvidenceCitationObject:
    """Cite REAL fetched document text. The quote must come from the document.

    This is the counterpart to `build_dataset_citation`: use it only where the
    text genuinely was retrieved (the dossier already fetches Item 1, 1A, 7 and
    15 full text via SECTextFetcher). The locator fields are what make a citation
    checkable by a reader, which a self-hash never was.
    """
    h = hashlib.sha256(verbatim_quote.strip().encode("utf-8")).hexdigest()
    return EvidenceCitationObject(
        citation_id=f"CITE-{h[:8].upper()}",
        source_type=source_type,
        source_name=doc_name,
        source_doc=doc_name,
        section_or_item=section,
        page_or_coordinate=page_or_coordinate,
        exact_quote_1_1=verbatim_quote,
        exact_verbatim_quote=verbatim_quote,
        verification_hash=h,
        sha256_hash=h,
        source_url=source_url,
    )


def citation_for_premise(doc_name: str, premise) -> EvidenceCitationObject:
    """A grounded citation when the premise carries a verified document quote,
    an honest derived-metric record when it does not.

    This is the join that was missing. The model was already reading real filing
    text and quoting it in its premises, but the citation OBJECTS were built
    separately from the engine's own metric strings -- so 0 of 90 citations
    carried anything a reader could check, even on runs where the reasoning was
    genuinely drawn from a 10-K.
    """
    quote = (getattr(premise, "source_quote", "") or "").strip()
    if quote:
        # Named after the document the router FOUND the quote in -- its form,
        # filing date and URL -- not after the slot label, and typed by it:
        # every quoted citation used to say SEC_10K, a 40-F exhibit, an IPO
        # prospectus and a German annual report included (SOURCING_PLAN.md 1.2).
        document = (getattr(premise, "source_document", "") or "").strip()
        source_type = (getattr(premise, "source_type", "") or "").strip()
        section = (getattr(premise, "source_section", "") or "").strip()
        return build_document_citation(
            f"{document}, {section}" if document and section else (document or doc_name),
            verbatim_quote=quote,
            source_type=cast(SourceType, source_type if source_type in get_args(SourceType) else "OTHER"),
            section=section,
            page_or_coordinate=section or "filing text",
            source_url=getattr(premise, "source_url", None),
        )
    return build_dataset_citation(doc_name, getattr(premise, "core_assertion", "") or "")


def etf_scope_label(market: Any) -> str:
    """ "industry ETF (ITA)" or "sector ETF (XLI)" -- which kind of fund the
    company's industry is read against (data_fetcher.resolve_comparison_etf)."""
    scope = (getattr(market, "sector_etf_scope", None) or "sector").lower()
    return f"{scope} ETF ({label(getattr(market, 'sector_etf_ticker', None))})"


# Homm's macro part (Factors 1-10, homm_method.TOP_DOWN_STEPS, imported above):
# judged top-down, from the market and the industry, so the dossier withholds
# this company's valuation target from them. The set lives with the method
# since the top-down lens (2026-10-16) reads it there too.

# Each step is shown the parts of the Step 1 thesis its own question is about
# (2026-10-15, after the Lockheed run of that day was read beside Homm's case:
# the budget catalyst ran through all ten macro steps and the same kill lines
# through most of the verification points, where Homm answers each step's
# question on its own subject).
#   VALUATION_STEPS see the target, the stop and the CRV: the NPV (Factor 15),
#   owning the whole company below its value (Factor 17), the chance-risk ratio
#   (Point 21), the probability-weighted payoff (Point 22), price against
#   intrinsic value (Point 25), what the price already holds (Point 26) and the
#   case against the thesis (Point 27).
#   THESIS_STEPS see the classifier's catalyst and kill-factor hypotheses: the
#   catalyst and what would invalidate it (Factor 16), the probability the
#   thesis plays out (Point 22), the catalyst's timing (Point 24), what is
#   already priced in (Point 26) and the case against (Point 27).
VALUATION_STEPS = frozenset({"Factor 15", "Factor 17", "Point 21", "Point 22", "Point 25", "Point 26", "Point 27"})


def top_down_filing() -> bool:
    """Whether the top-down steps (Factors 1-10) are shown the company's
    filings. On by default; HOMM_TOP_DOWN_FILING=0 withholds them -- the switch
    for measuring whether the annual report, sent whole to every step since
    2026-10-12, pulls the macro steps toward the company's own budget and
    contracts (the Lockheed run of 2026-10-15 read beside Homm's case)."""
    return os.environ.get("HOMM_TOP_DOWN_FILING", "1").strip().lower() not in ("0", "false", "off", "no")
THESIS_STEPS = frozenset({"Factor 16", "Point 22", "Point 24", "Point 26", "Point 27"})


def synthesize_step(
    factor_id: str,
    factor_name: str,
    data_context: str,
    premise_ids: List[str],
    default_datasets: List[str],
    raw_metric_facts: List[str],
    premise_category: PremiseCategory = "GENERAL",
    calculation_ids: Optional[List[str]] = None,
    router: Optional[LLMRouter] = None,
    dossier: Optional[Any] = None,
    anonymize: bool = False,
    custom_rubric: Optional[str] = None,
) -> tuple[List[StructuredPremise], StepConclusion]:
    """Author one step: its premises and its conclusion. LLM only; returns
    (premises, conclusion).

    THE ONLY AUTHORING PATH. There is no deterministic scorer to fall back on
    (removed 2026-09-06): a step is authored by the model or it raises
    `QualitativeLayerFailed`. What the engine measured still reaches the model:
    `data_context` and `raw_metric_facts` are folded into the method rubric's
    `computed_inputs` slot beside any hand-written `custom_rubric`
    (src/workflows/measured.py).

    NO GRADE (user decision 2026-10-15: the engine is the analysis alone). The
    step's grade in words (HIGH / NEUTRAL / LOW, a verdict for Points 21-30),
    which a graded run added in a call of its own, is gone; so is the 0-10
    score it replaced (2026-09-27).

    WHETHER THE STEP COULD BE ANSWERED (user decision 2026-09-27 (b)). The
    model states it on the conclusion -- EVALUATED, NOT_COMPUTABLE or
    NOT_EVALUABLE, with the reason when it is not EVALUATED. The conclusion
    also records which of the measured inputs the model was shown as
    UNAVAILABLE, for the coverage report.
    """
    if router is None or not router.is_llm_available():
        raise QualitativeLayerFailed(
            f"{factor_id}: no qualitative layer available, and there is no deterministic "
            f"path to fall back to. Every step is authored by the model or the run "
            f"fails. Check that the `claude` CLI resolves on PATH "
            f"(LLMRouter.is_llm_available)."
        )

    computed_inputs = format_measured_inputs(data_context, raw_metric_facts, custom_rubric)

    if dossier is not None:
        run_ticker, run_date = getattr(dossier, "ticker", ""), getattr(dossier, "analysis_date", None)
        # What the earlier steps concluded (HOMM_CARRY_FORWARD; "" when off).
        carry_forward.note_inputs(run_ticker, run_date, factor_id, computed_inputs or "")
        llm_res = router.evaluate_factor_unconstrained(
            factor_id=factor_id,
            factor_name=factor_name,
            company_name=getattr(dossier, "company_name", ""),
            ticker=getattr(dossier, "ticker", ""),
            dossier_text=dossier.format_dossier_text(top_down=factor_id in TOP_DOWN_STEPS,
                                                     valuation=factor_id in VALUATION_STEPS,
                                                     thesis=factor_id in THESIS_STEPS,
                                                     filing=factor_id not in TOP_DOWN_STEPS or top_down_filing())
            + carry_forward.block(factor_id, run_ticker, run_date),
            premise_ids=premise_ids,
            default_datasets=default_datasets,
            premise_category=premise_category,
            calculation_ids=calculation_ids,
            # An anonymised run masks the company in every step's prompt
            # (src/router/masking.py); the flag travels on the dossier.
            anonymize=anonymize or bool(getattr(dossier, "anonymize", False)),
            former_names=tuple(getattr(dossier, "former_names", None) or ()),
            custom_rubric=computed_inputs,
            as_of_date=getattr(dossier, "analysis_date", None),
            # The document text a quote must be found in (SOURCING_PLAN.md 1.2).
            documents=dossier.quotable_documents() if hasattr(dossier, "quotable_documents") else None,
        )
        if llm_res:
            carry_forward.note_tool_calls(run_ticker, run_date, factor_id, llm_res.get("_tool_calls"))
    else:
        llm_res = router.evaluate_factor_structured(
            factor_id=factor_id,
            factor_name=factor_name,
            data_context=data_context,
            premise_ids=premise_ids,
            default_datasets=default_datasets,
            premise_category=premise_category,
            calculation_ids=calculation_ids,
        )

    if not (llm_res and llm_res.get("structured_premises") and llm_res.get("conclusion")):
        raise QualitativeLayerFailed(
            f"{factor_id}: the qualitative layer returned no usable premises or "
            f"conclusion. A run authors every step through the model or not at all."
        )

    # The router validates the state too, but a step does not trust it to.
    conclusion = llm_res["conclusion"]
    state = conclusion.evaluability
    if state not in EVALUABILITY_VALUES:
        raise QualitativeLayerFailed(
            f"{factor_id}: the qualitative layer did not say whether the step could be answered "
            f"(got {state!r}; expected one of {' / '.join(EVALUABILITY_VALUES)}).")
    if state != "EVALUATED" and not conclusion.evaluability_reason.strip():
        raise QualitativeLayerFailed(
            f"{factor_id}: the qualitative layer answered {state} without saying why.")
    conclusion = conclusion.model_copy(
        update={"unavailable_inputs": unavailable_inputs(raw_metric_facts, custom_rubric)})
    return llm_res["structured_premises"], conclusion


# -------------------------------------------------------------------------------------------------
# ONE STEP, WITH ONE RETRY -- the cluster runners call every step through this
# -------------------------------------------------------------------------------------------------
# User decision 2026-09-27 (b): a provider or model failure makes a step
# INCOMPLETE after one step-level retry; it no longer ends the company's run.
# The CLI transport already retries a failed call and backs off on rate limits
# (src/router/cli_client.py); this retry is for an answer that came back but
# was unusable -- no state, no conclusion, too few premises -- which the router no
# longer caches, so the second attempt really asks again.
STEP_ATTEMPTS = 2

# ENGINEERING JUDGMENT, approved by the user 2026-09-28 -- operations, not
# method, so there is no course source for it. After this many steps IN A ROW
# come back INCOMPLETE within one run, the qualitative layer is treated as down
# and the rest of the run's steps are not asked. One INCOMPLETE step already
# makes the run INCOMPLETE, so carrying on would buy only analysis text -- at
# up to about six minutes of rate-limit backoff per attempt
# (src/router/cli_config.py), i.e. hours for a run during an outage.
OUTAGE_STEP_LIMIT = 3


class StepOutageBreaker:
    """Counts INCOMPLETE steps in a row across one run's three clusters, and
    trips at OUTAGE_STEP_LIMIT. The pipeline makes one per run; a step that is
    authored resets the count."""

    def __init__(self, limit: int = OUTAGE_STEP_LIMIT):
        self.limit = limit
        self.failed_in_a_row: List[str] = []

    @property
    def tripped(self) -> bool:
        return len(self.failed_in_a_row) >= self.limit

    def record(self, step_id: str, incomplete: bool) -> None:
        self.failed_in_a_row = self.failed_in_a_row + [step_id] if incomplete else []


def _incomplete_step(step_id: str, step_name: str, category: FactorCategory, reason: str,
                     dossier: Optional[Any], as_of_date: Optional[str]) -> FactorEvaluationObject:
    return FactorEvaluationObject(
        factor_id=step_id,
        factor_name=step_name,
        factor_category=category,
        data_date=step_data_date(dossier, as_of_date),
        analytical_reasoning=StrictThoughtsObject(structured_premises=[], inference_rule_applied="not_assessed"),
        evaluability="INCOMPLETE",
        evaluability_reason=reason,
    )


def attempt_step(
    step_id: str,
    step_name: str,
    category: FactorCategory,
    evaluate: Callable[[], FactorEvaluationObject],
    dossier: Optional[Any] = None,
    as_of_date: Optional[str] = None,
    breaker: Optional[StepOutageBreaker] = None,
) -> FactorEvaluationObject:
    """`evaluate()`, retried once if the qualitative layer could not author it;
    after that an INCOMPLETE step -- no premises, no conclusion, and the
    failure as its reason. With the run's `breaker` tripped, the step is
    INCOMPLETE without being asked.

    Only QualitativeLayerFailed is caught. Anything else is a bug (a step
    called without its analysis date, a schema violation) and still raises.
    """
    if breaker is not None and breaker.tripped:
        return _recorded(_incomplete_step(
            step_id, step_name, category,
            f"not attempted: the qualitative layer failed on the {len(breaker.failed_in_a_row)} steps "
            f"before it ({', '.join(breaker.failed_in_a_row)}), so this run stopped asking it",
            dossier, as_of_date), dossier, as_of_date)
    failures: List[str] = []
    for attempt in range(1, STEP_ATTEMPTS + 1):
        try:
            with log_context(step=step_id):
                result = evaluate()
        except QualitativeLayerFailed as exc:
            failures.append(str(exc))
            logger.warning("%s: attempt %d of %d failed: %s", step_id, attempt, STEP_ATTEMPTS, exc)
            continue
        if breaker is not None:
            breaker.record(step_id, incomplete=False)
        return _recorded(result, dossier, as_of_date)
    if breaker is not None:
        breaker.record(step_id, incomplete=True)
        if breaker.tripped:
            logger.warning("%s: %d steps in a row not authored (%s); not asking the qualitative layer "
                           "for the rest of this run", step_id, len(breaker.failed_in_a_row),
                           ", ".join(breaker.failed_in_a_row))
    return _recorded(_incomplete_step(
        step_id, step_name, category,
        f"the qualitative layer could not author this step in {STEP_ATTEMPTS} attempts: {failures[-1]}",
        dossier, as_of_date), dossier, as_of_date)


def _recorded(result: FactorEvaluationObject, dossier: Optional[Any],
              as_of_date: Optional[str]) -> FactorEvaluationObject:
    """The finished step, kept for the steps after it (HOMM_CARRY_FORWARD;
    nothing when off)."""
    carry_forward.record(getattr(dossier, "ticker", ""), getattr(dossier, "analysis_date", None) or as_of_date,
                         result)
    return result


def home_country_lines(macro: Any, factor_id: str) -> List[str]:
    """The readings of the economies a step reads beside the listing's: the
    issuer's home country where it differs from the listing's (HOMM_HOME_COUNTRY,
    2026-11-14), and the US as the global reference for a listing outside it
    (HOMM_US_AS_GLOBAL, 2026-11-25, off by default); none otherwise."""
    lines = [(getattr(macro, field, None) or {}).get(factor_id)
             for field in ("home_country_facts", "global_reference_facts")]
    return [line for line in lines if line]
