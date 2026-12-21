"""A router double that records what the engine actually measured.

Since 2026-09-06 there is no deterministic scorer, so a step evaluator cannot
be called without a qualitative layer, and what it concludes is whatever the
model wrote -- nothing a regression test can assert against. (Since 2026-10-15
a step carries no grade at all; the double answers the same way.)

What a test CAN assert, and what most of these tests were really pinning all
along, is the measurement: the value the engine computed and whether it reached
the model that scores it. Those two are the same question now, because
`format_measured_inputs` (src/workflows/measured.py) folds `data_context` and
`raw_metric_facts` into the `custom_rubric` this double captures.

So `router.measured` is the exact text the model was given for the step, and a
test that used to read "this input produces score 7" now reads "this input is
measured as X and X is what the model is told".
"""

from typing import Any, Dict, List, Optional

from src.schemas.core import StepConclusion, StructuredPremise


class MeasuringRouter:
    """Captures the measured-input block; returns a fixed, valid authored step."""

    def __init__(self):
        self.calls: List[Dict[str, Any]] = []
        # The run-manifest surface of the real router (src/run_manifest.py):
        # the double reports what it is -- no CLI, no model, no cost.
        self.cli_version: Optional[str] = None
        self.step_calls: Dict[str, Dict[str, Any]] = {}

    def begin_run(self) -> None:
        self.step_calls = {}

    def run_summary(self) -> Dict[str, Any]:
        return {"llm_available": True, "calls_attempted": len(self.calls), "calls_succeeded": len(self.calls),
                "calls_failed": 0, "cache_hits": 0, "estimated_cost_usd": 0.0,
                "cost_unreported_calls": 0, "warned": []}

    # -- the two surfaces the evaluators call -----------------------------
    def is_llm_available(self) -> bool:
        return True

    def evaluate_factor_unconstrained(self, **kwargs) -> Dict[str, Any]:
        self.calls.append(kwargs)
        return self._authored(kwargs.get("factor_id") or "", kwargs.get("premise_ids") or ["P1", "P2", "P3"],
                              kwargs.get("premise_category") or "GENERAL")

    def evaluate_factor_structured(self, **kwargs) -> Dict[str, Any]:
        self.calls.append(kwargs)
        return self._authored(kwargs.get("factor_id") or "", kwargs.get("premise_ids") or ["P1", "P2", "P3"],
                              kwargs.get("premise_category") or "GENERAL")

    # -- what the test reads ----------------------------------------------
    @property
    def measured(self) -> str:
        """Everything the model was told about the most recent step."""
        if not self.calls:
            raise AssertionError("the evaluator never called the qualitative layer")
        last = self.calls[-1]
        return "\n".join(str(last.get(k) or "") for k in ("custom_rubric", "data_context", "dossier_text"))

    def measured_for(self, factor_id: str) -> str:
        for call in self.calls:
            if call.get("factor_id") == factor_id:
                return "\n".join(str(call.get(k) or "") for k in ("custom_rubric", "data_context", "dossier_text"))
        raise AssertionError(f"{factor_id} never reached the qualitative layer")

    def _authored(self, factor_id: str, premise_ids: List[str], category: str) -> Dict[str, Any]:
        # premise_category is a schema Literal; the evaluators pass real
        # members, but a test double must not crash on an unexpected one.
        valid = {"MACRO_TAILWIND", "MOAT_STRENGTH", "SOLVENCY_RISK", "VALUATION_MISMATCH",
                 "FORENSIC_FLAG", "MANAGEMENT_INTEGRITY", "CATALYST_EVENT", "QUALITY_FACTOR", "GENERAL"}
        cat = category if category in valid else "GENERAL"
        return {
            "structured_premises": [
                StructuredPremise(
                    premise_id=pid,
                    premise_category=cat,
                    empirical_fact=f"authored fact {i}",
                    economic_mechanism="authored mechanism",
                    decision_implication="authored implication",
                )
                for i, pid in enumerate(premise_ids)
            ],
            "conclusion": StepConclusion(
                evaluability="EVALUATED",
                summary="authored conclusion",
                referenced_premise_ids=list(premise_ids),
            ),
        }


class _StubDossier:
    """Minimal dossier so evaluators take the unconstrained (production) branch."""

    def __init__(self, ticker: str = "TEST", company_name: str = "Test Co", analysis_date: Optional[str] = None):
        self.ticker = ticker
        self.company_name = company_name
        self.analysis_date = analysis_date

    def format_dossier_text(self, focus_category=None, top_down: bool = False, valuation: bool = True, filing: bool = True,
                            thesis: bool = True) -> str:
        return f"Dossier for {self.company_name} ({self.ticker})."


class PipelineRouter(MeasuringRouter):
    """MeasuringRouter plus the three whole-pipeline surfaces.

    `Homm30FactorPipeline.analyze_ticker` now requires a working qualitative
    layer -- there is no deterministic path for a test to fall back to -- so a
    pipeline test either calls a live model (minutes, quota-bound, and not
    deterministic) or injects this. It authors the minimum each surface needs
    and nothing more: the point of a pipeline test is the wiring, not the
    model's judgment.
    """

    def __init__(self, archetype: str = "AVERAGE_GROWERS", is_long: bool = True):
        super().__init__()
        self.archetype = archetype
        self.is_long = is_long

    def classify_archetype_and_catalysts(self, market, fin, anonymize: bool = False, as_of_date=None):
        return {
            "archetype": self.archetype,
            "is_long_candidate": self.is_long,
            "corporate_lifecycle_phase": "PHASE_3_CASH_COW",
            "capital_allocation_regime": "REINVESTMENT_INTERNAL",
            "discovered_catalysts": ["Test-double catalyst"],
            "discovered_kill_factors": ["Test-double kill factor"],
            "dominant_catalyst": "Test-double catalyst",
            "primary_kill_factor": "Test-double kill factor",
            "thesis_narrative_summary": "Authored by the pipeline test double.",
        }

    def ideate_and_discover_metrics(self, **kwargs):
        # An empty discovery is a real outcome (the model proposes nothing it
        # can ground), so the pipeline must handle it -- which is what a test
        # of the wiring wants to exercise.
        return []

    def author_company_profile(self, **kwargs):
        # None is the honest "the model declined", which routes the pipeline
        # down its fixture/degrade path rather than fabricating a profile.
        return None

    # ForensicAuditorAgent drives the router's raw CLI surface directly rather
    # than a named method, so the double has to answer at that level too --
    # and, since 2026-10-07, through the step cache and the step log, as it
    # does on the real router (a cache that is off: a test reads nothing old).
    TIER_DEFAULT = "default"
    TIER_CHEAP = "cheap"

    @property
    def step_cache(self):
        from src.router.llm_steps import LLMStepCache
        cache = self.__dict__.get("_step_cache")
        if cache is None:
            cache = self.__dict__["_step_cache"] = LLMStepCache(enabled=False)
        return cache

    cache_hits = 0

    def _log_step(self, step_id: str, prompt: str, tier, source: str) -> None:
        # The real router's record, field for field (src/run_manifest.py reads it).
        import hashlib
        prev = self.step_calls.get(step_id)
        self.step_calls[step_id] = {"tier": tier, "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
                                    "source": source, "attempts": (prev["attempts"] + 1) if prev else 1,
                                    "models": None}

    def _call_cli(self, prompt: str, system: str = "", tier: str = "default", **kwargs):
        return None
