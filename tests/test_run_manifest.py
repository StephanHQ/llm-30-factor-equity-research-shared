"""The run manifest (2026-10-05): what one analysis ran on.

Two runs that differ must be told apart from their manifests, and one must be
reproducible from its own: the request, the code, the environment against the
lock, each step's exact prompt (by hash) and whether the model or the cache
answered it, where every input came from, and the files written.
"""
import hashlib
import json
import subprocess

import pytest

from src import run_manifest as rm
from src.router.cli_client import _extract_usage
from src.router.llm_router import LLMRouter


def test_the_router_logs_each_steps_prompt_and_where_its_answer_came_from(monkeypatch):
    router = LLMRouter()
    router.begin_run()
    router.last_models = ["claude-x"]
    router._log_step("Factor 7", "prompt one", "default", "no_usable_answer")
    router._log_step("Factor 7", "prompt one", "default", "model")
    router._log_step("Factor 8", "prompt two", "deep", "cache")
    f7, f8 = router.step_calls["Factor 7"], router.step_calls["Factor 8"]
    assert f7 == {"tier": "default", "prompt_sha256": hashlib.sha256(b"prompt one").hexdigest(),
                  "source": "model", "attempts": 2, "models": ["claude-x"]}
    assert f8["source"] == "cache" and f8["models"] is None, "a cached answer names no model"
    router.begin_run()
    assert router.step_calls == {}, "each analysis starts its own log"


def test_the_models_are_read_from_what_the_cli_reports():
    envelope = {"usage": {"input_tokens": 1, "output_tokens": 1, "cache_creation_input_tokens": 0,
                          "cache_read_input_tokens": 0},
                "modelUsage": {"claude-b": {}, "claude-a": {}}}
    assert _extract_usage(envelope, 1.0, 1.0, 1.0, 1.0)["models"] == ["claude-a", "claude-b"]
    assert _extract_usage({"usage": {}}, 1.0, 1.0, 1.0, 1.0)["models"] is None, "unreported is None, never guessed"


class _Router:
    cli_version = "9.9.9 (Claude Code)"

    def __init__(self):
        self.step_calls = {"Factor 1": {"tier": "default", "prompt_sha256": "ab" * 32, "source": "model",
                                        "attempts": 1, "models": ["claude-x"]}}
        self.counters = {"calls_attempted": 40, "calls_succeeded": 38, "cache_hits": 5,
                         "estimated_cost_usd": 1.5, "llm_available": True, "warned": []}

    def run_summary(self):
        return dict(self.counters)


def _report():
    from src.schemas.report import Homm30FactorReport
    return Homm30FactorReport(ticker="TCK", analysis_date="2021-02-11", run_status="COMPLETE",
                              macro_factors=[], micro_factors=[], verification_points=[])


def test_the_manifest_records_the_request_code_environment_and_this_runs_share_of_the_calls():
    from src.dal.models import FinancialStatementData
    router = _Router()
    before = {"calls_attempted": 10, "calls_succeeded": 9, "cache_hits": 1, "estimated_cost_usd": 0.5}
    m = rm.build_run_manifest(
        run_id="r1", started_at="2026-10-05T10:00:00Z", duration_seconds=12.34, listing="TCK:XNYS",
        analysis_date="2021-02-11", as_of_date="2021-02-11", anonymize=True, router=router, llm_before=before,
        report=_report(), market=None, financials=FinancialStatementData(), macro=None)
    assert (m.listing, m.as_of_date, m.anonymize, m.duration_seconds) == ("TCK:XNYS", "2021-02-11", True, 12.3)
    assert m.llm_calls["calls_attempted"] == 30 and m.llm_calls["cache_hits"] == 4
    assert m.llm_calls["estimated_cost_usd"] == pytest.approx(1.0)
    assert m.cli_version == "9.9.9 (Claude Code)" and m.steps[0].models == ["claude-x"]
    assert m.run_status == "COMPLETE" and m.coverage["evaluated"] == 0
    assert m.schema_version == 2 and "overall_verdict" not in m.model_dump()
    if (rm.PROJECT_ROOT / ".git").exists():
        assert m.git_commit is not None and len(m.git_commit) == 40 and m.git_dirty is not None
    else:  # e.g. unpacked from an archive: unknown, never guessed
        assert m.git_commit is None and m.git_branch is None and m.git_dirty is None
    assert m.lock_sha256 == hashlib.sha256(rm.LOCK_FILE.read_bytes()).hexdigest()
    assert m.lock_mismatches == [], "the suite runs on the locked versions (tests/test_dependency_lock.py)"
    fin_prov = m.input_provenance["financials"]
    assert "fundamentals_data_provenance" in fin_prov and all(k.endswith("_provenance") for k in fin_prov)


def test_a_copy_inside_another_checkout_does_not_report_that_checkouts_commit(tmp_path, monkeypatch):
    outer = tmp_path / "outer"
    project = outer / "project"
    project.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(outer)], check=True)
    # Signing and hooks off: a developer's global git config must not decide this test.
    subprocess.run(["git", "-C", str(outer), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "-c", "commit.gpgsign=false", "commit", "-q", "--no-verify", "--allow-empty", "-m", "outer"],
                   check=True)
    monkeypatch.setattr(rm, "PROJECT_ROOT", project.resolve())
    assert rm._run_git("rev-parse", "HEAD") is not None, "git itself answers with the outer checkout"
    assert rm._git("rev-parse", "HEAD") is None
    monkeypatch.setattr(rm, "PROJECT_ROOT", outer.resolve())
    assert rm._git("rev-parse", "HEAD") == rm._run_git("rev-parse", "HEAD")


def test_outputs_are_the_hash_of_every_file_but_the_manifest_itself(tmp_path):
    (tmp_path / "report_data.json").write_text("{}")
    (tmp_path / "charts").mkdir()
    (tmp_path / "charts" / "c.svg").write_text("<svg/>")
    (tmp_path / "run_manifest.json").write_text("old")
    from src.schemas.manifest import RunManifest
    base = RunManifest(run_id="r", started_at="s", finished_at="f", duration_seconds=1.0, listing="T:XNYS",
                       analysis_date="2021-02-11", as_of_date=None, anonymize=True,
                       python_version="3.14", platform="p", run_status="COMPLETE")
    out = rm.with_outputs(base, str(tmp_path)).outputs
    assert out == {"charts/c.svg": hashlib.sha256(b"<svg/>").hexdigest(),
                   "report_data.json": hashlib.sha256(b"{}").hexdigest()}


@pytest.mark.live
def test_an_analysis_bundle_carries_its_run_manifest(tmp_path):
    """End to end through the real pipeline (test-double router: no model call)."""
    from src.pipeline import Homm30FactorPipeline
    from tests.measuring_router import PipelineRouter
    pipeline = Homm30FactorPipeline(router=PipelineRouter())
    report = pipeline.analyze_ticker("LMT:XNYS", as_of_date="2021-02-11", auto_export=False, include_points=True)
    m = report.run_manifest
    assert m is not None and m.listing == "LMT:XNYS" and m.analysis_date == "2021-02-11"
    assert m.run_status == report.run_status and sum(m.coverage.values()) == 30
    assert m.input_provenance["market"] and m.input_provenance["macro"]
    pipeline.export_analysis_bundle(report, bundle_dir=str(tmp_path))
    written = json.loads((tmp_path / "run_manifest.json").read_text())
    assert written["run_id"] == m.run_id
    assert written["outputs"]["report_data.json"] == hashlib.sha256(
        (tmp_path / "report_data.json").read_bytes()).hexdigest()
    assert "run_manifest.json" not in written["outputs"]
    md = (tmp_path / "full_report.md").read_text()
    assert f"`{m.run_id}`" in md
