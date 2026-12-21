"""
Integration tests for full Homm 30-Factor 8-Step DAG Pipeline and Multi-Source Evidentiary Triangulation.

2026-09-06: these run the pipeline through a recording qualitative-layer double
(tests/measuring_router.py::PipelineRouter). The deterministic scorer is gone,
so `analyze_ticker` requires a model and there is no cheap path for an
integration test to take. The `*_XFAIL_REASON` blocks that documented how
close each case's deterministic total came to Homm's own were deleted with his
scores on 2026-10-15 (they are in git history). The engine grades nothing: a live run
(scripts/step_harness.py) is compared with Homm's own analysis by its content
(scripts/compare_step_reasoning.py), over the same six cases at the same dates.
"""

import json
import re
from pathlib import Path

import pytest
import os
from src.pipeline import Homm30FactorPipeline
from src.integrity.validator import IntegrityValidator
from tests.measuring_router import PipelineRouter


@pytest.mark.live
def test_pipeline_execution_lmt():
    # The pipeline requires a qualitative layer since 2026-09-06: `use_llm` is
    # gone and there is no deterministic scorer underneath it. This drives the
    # eight-step DAG with a recording double, so the test still covers the
    # wiring -- thirty authored steps, integrity, grounding -- without a live
    # model. What it cannot assert is the analysis's judgment, which is the model's.
    pipeline = Homm30FactorPipeline(router=PipelineRouter())
    report = pipeline.analyze_ticker("LMT:XNYS", as_of_date="2021-02-11", include_points=True)

    assert report.ticker == "LMT"
    assert len(report.macro_factors) == 10
    assert len(report.micro_factors) == 10
    assert len(report.verification_points) == 10
    # The analysis alone (user decision 2026-10-15): no number anywhere -- no
    # subtotal, total or score band (gone 2026-09-27) -- and no grade, verdict
    # or overall verdict either.
    for gone in ("macro_subtotal", "micro_subtotal", "normalized_total_score", "decision", "overall_verdict"):
        assert not hasattr(report, gone), gone
    for f in report.macro_factors + report.micro_factors + report.verification_points:
        assert not hasattr(f, "rating") and not hasattr(f, "verdict"), f.factor_id
        assert f.conclusion is not None and f.conclusion.summary, f.factor_id
    assert report.run_status == "COMPLETE"
    assert report.audit_trace_valid is True

    # Check Step 1's classification and Step 2 Manifest. Step 1 classifies into
    # his investment categories (2026-11-25, src/schemas/archetype.py); the
    # offline rules read measured figures only -- the "defense" industry rule
    # that once made this listing a government contractor archetype is gone --
    # so the test asks for one of his categories, not a particular one.
    from src.schemas.archetype import LONG_CATEGORIES, NO_DIRECTION_ARCHETYPE, SHORT_CATEGORIES
    assert report.archetype_profile is not None
    assert report.archetype_profile.archetype in (*LONG_CATEGORIES, *SHORT_CATEGORIES, NO_DIRECTION_ARCHETYPE)
    assert report.chart_manifest is not None
    # Charts are drawn only from real data: a chart whose series is missing is
    # left out rather than plotted from defaults, and the report still builds.
    assert all(isinstance(p, str) and p for p in report.generated_chart_paths.values())


    # Multi-Source Evidentiary Triangulation verification (>= 3 sources per factor)
    all_factors = report.macro_factors + report.micro_factors + report.verification_points
    assert len(all_factors) == 30
    for factor in all_factors:
        assert len(factor.grounding_evidence) >= 3, f"{factor.factor_id} has only {len(factor.grounding_evidence)} sources (expected >= 3)"
        assert len(factor.analytical_reasoning.structured_premises) >= 4, f"{factor.factor_id} has only {len(factor.analytical_reasoning.structured_premises)} premises (expected >= 4)"

    # Total report grounding objects count check (expected >= 90 sources)
    total_sources = sum(len(f.grounding_evidence) for f in all_factors)
    assert total_sources >= 90, f"Total sources {total_sources} < 90"

    # Strict integrity audit
    valid, errors = IntegrityValidator.validate_full_report(report)
    assert valid is True, f"Integrity validation failed with errors: {errors}"


# RESOLVED 2026-08-22 -- retained as the diagnostic record for the fix, no longer applied as
# an xfail marker (see the M8G.DE pytest.param below for the removal rationale and the real
# measured before/after). Kept rather than deleted because its root-cause analysis is the
# clearest surviving account of WHY the fix takes the shape it does, and because its closing
# instruction ("confirm either (a) yfinance can resolve 'M8G.DE' again, or (b)
# fetch_market_data has a real (not fabricated) fallback for a fully-failed live sector
# fetch") is the condition that was actually checked before removal -- (a) is still false,
# (b) is now true. One correction to the text below, found while fixing it: the real damage
# was considerably worse than the "sector/industry degrade to 'General'" framing. M8G.DE has
# ZERO rows in the real price cache at any date, so it also missed the price-history branch
# entirely and fell to the live branch's own literal constants -- current_price=100.0 (real:
# ~3.33 EUR), market_cap=1e10 (real: ~450M EUR), fifty_two_week_high/low=120.0/80.0, beta=1.0,
# sector_etf_1y_return=14.5, peer_median_ev_ebitda=14.0, peer_median_ps=3.2,
# options_implied_volatility=25.0. The whole 106.0/200 score was computed off fabricated
# market data, not merely off a missing sector classification.
@pytest.mark.live
def test_the_markdown_report_is_the_analysis_alone(tmp_path):
    """User decision 2026-10-15: no step grade, no verdict on the thesis, no
    overall verdict -- the report is the analysis."""
    pipeline = Homm30FactorPipeline(router=PipelineRouter())
    report = pipeline.analyze_ticker("LMT:XNYS", as_of_date="2021-02-11")
    assert report.run_status == "COMPLETE"
    md = open(pipeline.export_markdown_report(report, output_path=str(tmp_path / "r.md")), encoding="utf-8").read()
    # A score is a number out of ten or two hundred. A bare "/10" also matched
    # "SENT/10Y" in an input listed as unmeasured (a FRED outage, 2026-09-28).
    assert not re.search(r"\b\d{1,3}\s*/\s*(?:10|200)\b", md)
    for gone in ("OVERALL VERDICT", "NOT RATED", "**Grade**", "Verdict on the thesis", "Why not higher"):
        assert gone not in md, gone
    # A default run is Factors 1-20 (2026-11-01), and the report says so.
    assert not report.verification_points and "Points 21-30 were not run" in md


@pytest.mark.live
def test_a_step_the_model_cannot_author_leaves_the_run_incomplete_not_ended(tmp_path):
    """User decision 2026-09-27 (b): a step the qualitative layer cannot author
    is retried once and then recorded INCOMPLETE. The run carries on through
    the other twenty-nine, reports them, and is INCOMPLETE. Until then the
    first such step ended the company's run and everything already authored
    was lost."""
    class OneDeadStep(PipelineRouter):
        def __init__(self):
            super().__init__()
            self.dead_calls = 0

        def evaluate_factor_unconstrained(self, **kwargs):
            if kwargs.get("factor_id") == "Factor 7":
                self.dead_calls += 1
                return None
            return super().evaluate_factor_unconstrained(**kwargs)

    router = OneDeadStep()
    pipeline = Homm30FactorPipeline(router=router)
    report = pipeline.analyze_ticker("LMT:XNYS", as_of_date="2021-02-11", auto_export=False, include_points=True)
    steps = report.macro_factors + report.micro_factors + report.verification_points
    f7 = next(f for f in steps if f.factor_id == "Factor 7")
    assert f7.evaluability == "INCOMPLETE" and f7.conclusion is None
    assert router.dead_calls == 2, "one step-level retry, then INCOMPLETE"
    assert all(f.evaluability == "EVALUATED" for f in steps if f.factor_id != "Factor 7")
    assert report.run_status == "INCOMPLETE"
    assert any(r.startswith("Factor 7") for r in report.incomplete_reasons)
    assert report.coverage.incomplete == 1 and report.coverage.evaluated == 29
    md = open(pipeline.export_markdown_report(report, output_path=str(tmp_path / "r.md")), encoding="utf-8").read()
    assert "RUN INCOMPLETE" in md and "**INCOMPLETE**" in md


@pytest.mark.live
def test_an_outage_stops_the_run_asking_after_three_steps_not_thirty(tmp_path):
    """A layer that answers nothing usable for any step: three steps are tried
    twice each, then the breaker trips and the other twenty-seven are recorded
    INCOMPLETE without a call (src/workflows/_step_kit.StepOutageBreaker)."""
    class DeadLayer(PipelineRouter):
        def __init__(self):
            super().__init__()
            self.model_calls = 0

        def evaluate_factor_unconstrained(self, **kwargs):
            self.model_calls += 1
            return None

    router = DeadLayer()
    report = Homm30FactorPipeline(router=router).analyze_ticker("LMT:XNYS", as_of_date="2021-02-11",
                                                                auto_export=False, include_points=True)
    steps = report.macro_factors + report.micro_factors + report.verification_points
    assert router.model_calls == 6
    assert all(f.evaluability == "INCOMPLETE" for f in steps)
    assert sum(f.evaluability_reason.startswith("not attempted") for f in steps) == 27
    assert report.run_status == "INCOMPLETE"


@pytest.mark.parametrize(
    "ticker,as_of_date",
    [(c["listing"], c["as_of_date"]) for c in json.loads(
        (Path(__file__).parent / "data" / "homm_case_studies.json").read_text())["cases"].values()],
)
@pytest.mark.live
def test_pipeline_all_6_case_studies(ticker, as_of_date):
    """Structural coverage of all six case studies end to end.

    The DIRECTION check this test used to make -- does the engine reach Homm's
    own Long/Short call for each case -- was a property of the deterministic
    scorer, which is gone, and since 2026-10-15 the engine reaches no
    direction at all: a live run (scripts/step_harness.py) is compared with
    Homm's analysis by its content. The cases and their dates come from
    tests/data/homm_case_studies.json.

    What this test still covers is everything around the score: that all six
    tickers get through the eight-step DAG at their own real historical dates,
    that thirty steps come back authored, that the report passes SHA-256/AST
    integrity, and that the grounding evidence is really attached.
    """
    pipeline = Homm30FactorPipeline(router=PipelineRouter())
    report = pipeline.analyze_ticker(ticker, as_of_date=as_of_date, include_points=True)

    # The report keeps the stated listing; `ticker` is the provider symbol queried.
    assert report.listing_id == ticker
    assert len(report.macro_factors) == 10
    assert len(report.micro_factors) == 10
    assert len(report.verification_points) == 10
    valid, errors = IntegrityValidator.validate_full_report(report)
    assert valid is True, f"{ticker} failed integrity verification: {errors}"

    all_factors = report.macro_factors + report.micro_factors + report.verification_points
    total_sources = sum(len(f.grounding_evidence) for f in all_factors)
    assert total_sources >= 90
