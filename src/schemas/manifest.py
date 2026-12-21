"""The run manifest's schema: what one analysis ran on (2026-10-05).

Built by src/run_manifest.build_run_manifest and carried on the report
(Homm30FactorReport.run_manifest). Kept apart from the builder so the report
schema can hold it without importing the router.
"""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class StepCall(BaseModel):
    """One call to the qualitative layer as the router made it."""
    step_id: str
    tier: Optional[str] = None
    prompt_sha256: str
    # "cache": a usable answer was read from the step cache; "model": the model
    # answered; "no_usable_answer": neither (the step is then retried or
    # INCOMPLETE).
    source: str
    attempts: int = 1
    # What the CLI reported answering with -- None when it reported nothing
    # (always None for a cached answer). Models are not pinned
    # (src/router/cli_config.py), so this is the only record of which one ran.
    models: Optional[List[str]] = None


class RunManifest(BaseModel):
    # 2: `ratings_enabled` and `overall_verdict` removed with the grading
    # (2026-10-15).
    schema_version: int = 2
    run_id: str
    started_at: str = Field(description="UTC, ISO 8601")
    finished_at: str = Field(description="UTC, ISO 8601: when the report was assembled (before any export)")
    duration_seconds: float

    # The request.
    listing: str
    price_symbol: Optional[str] = Field(
        default=None, description="The provider symbol prices and the market profile were read under; "
                                  "differs from `listing` after an exchange symbol change "
                                  "(src/dal/listings.py SYMBOL_CHANGES)")
    analysis_date: str
    as_of_date: Optional[str] = Field(description="None for a live run, which is dated today (analysis_date)")
    anonymize: bool

    # The code and the environment.
    git_commit: Optional[str] = None
    git_branch: Optional[str] = None
    git_dirty: Optional[bool] = Field(default=None, description="True when the checkout had uncommitted changes")
    python_version: str
    platform: str
    lock_sha256: Optional[str] = Field(default=None, description="requirements.lock, None when absent")
    lock_mismatches: Optional[List[str]] = Field(
        default=None, description="Installed packages whose version differs from requirements.lock; [] = the "
                                  "locked versions; None when there is no lock file")

    # The qualitative layer.
    cli_version: Optional[str] = None
    configured_models: Dict[str, Optional[str]] = Field(
        default_factory=dict, description="The model alias and effort every step is asked with")
    llm_calls: Dict[str, Any] = Field(default_factory=dict, description="This run's share of the router's counters")
    steps: List[StepCall] = Field(default_factory=list)

    # Where every input came from: each *_provenance field of the market,
    # financial-statement and macro records, as the data layer set it.
    input_provenance: Dict[str, Dict[str, Optional[str]]] = Field(default_factory=dict)
    # Every document the steps were shown, read whole: the annual filing and
    # each current report's documents -- form, filing date, accession, URL,
    # length and the SHA-256 of the text (SECFilingSections.read_documents).
    documents: List[Dict[str, Any]] = Field(default_factory=list)
    # Every FRED series read for the analysis date, and from where: as published
    # on that date (ALFRED) or today's file (macro_regime.fred_series_basis).
    fred_series_basis: Dict[str, str] = Field(default_factory=dict)

    # The outcome.
    run_status: str
    coverage: Dict[str, int] = Field(default_factory=dict)
    # Providers this run stopped asking after repeated failures
    # (src/dal/http_breaker.py): every fetch from one then read UNAVAILABLE.
    provider_outages: List[Dict[str, Any]] = Field(default_factory=list)

    # Filled in run_manifest.json only (see the module docstring).
    outputs: Dict[str, str] = Field(default_factory=dict, description="Bundle file -> sha256")
