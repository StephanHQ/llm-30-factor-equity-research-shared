"""What one analysis ran on (2026-10-05).

A report says what the engine concluded. The manifest says what produced it --
the request, the code, the environment, every call to the qualitative layer
(with the exact prompt each step was given, by SHA-256, and whether the answer
came from the step cache or the model), where every input came from, and the
files the run wrote -- so two runs can be told apart, and one reproduced.

It travels on the report (Homm30FactorReport.run_manifest, so report_data.json
carries it) and is written last into every analysis bundle as
run_manifest.json, which alone adds the hash of each other file in the bundle:
a file cannot carry its own hash, and report_data.json is written before the
files it would have to list.

Nothing here is guessed. A value the run cannot establish -- no git checkout,
no lock file, a CLI that does not report its model -- is None, and says so.
"""
import hashlib
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any, Dict, List, Optional

from .dal import http_breaker, macro_regime
from .router import cli_config
from .schemas.manifest import RunManifest, StepCall

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCK_FILE = PROJECT_ROOT / "requirements.lock"


def _run_git(*args: str) -> Optional[str]:
    try:
        proc = subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout.strip() if proc.returncode == 0 else None


def _git(*args: str) -> Optional[str]:
    """git's answer about this project's checkout, or None when there is none.

    git looks upward for a repository, so a copy of the project unpacked
    inside some other checkout would otherwise report that one's commit."""
    top = _run_git("rev-parse", "--show-toplevel")
    if top is None or Path(top).resolve() != PROJECT_ROOT:
        return None
    return _run_git(*args)


def _lock_state() -> "tuple[Optional[str], Optional[List[str]]]":
    """(sha256 of requirements.lock, installed packages that differ from it).

    A locked package that is not installed is not listed: the lock is
    universal, and some of its entries apply to other platforms only."""
    if not LOCK_FILE.exists():
        return None, None
    raw = LOCK_FILE.read_bytes()
    mismatches = []
    for line in raw.decode("utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "--")) or "==" not in line:
            continue
        name, _, rest = line.partition("==")
        version = rest.split(";")[0].replace("\\", "").strip()
        try:
            installed = metadata.version(name.strip())
        except metadata.PackageNotFoundError:
            continue
        if installed != version:
            mismatches.append(f"{name.strip()} {installed} (locked {version})")
    return hashlib.sha256(raw).hexdigest(), mismatches


def _provenance(obj: Any) -> Dict[str, Optional[str]]:
    if obj is None:
        return {}
    fields = getattr(type(obj), "model_fields", {})
    return {name: getattr(obj, name, None) for name in sorted(fields) if name.endswith("_provenance")}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_run_manifest(
    *,
    run_id: str,
    started_at: str,
    duration_seconds: float,
    listing: str,
    analysis_date: str,
    as_of_date: Optional[str],
    anonymize: bool,
    router: Any,
    llm_before: Dict[str, Any],
    report: Any,
    market: Any,
    financials: Any,
    macro: Any,
    price_symbol: Optional[str] = None,
    documents: Optional[List[Dict[str, Any]]] = None,
) -> RunManifest:
    lock_sha, lock_mismatches = _lock_state()
    llm_after = router.run_summary()
    # The router's counters run across every analysis it served; this run's
    # share is the difference.
    llm_calls = {k: (v - llm_before.get(k, 0) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)
                 for k, v in llm_after.items()}
    status = _git("status", "--porcelain")
    cov = report.coverage
    return RunManifest(
        run_id=run_id,
        started_at=started_at,
        finished_at=utc_now(),
        duration_seconds=round(duration_seconds, 1),
        listing=listing,
        price_symbol=price_symbol,
        analysis_date=analysis_date,
        as_of_date=as_of_date,
        anonymize=anonymize,
        git_commit=_git("rev-parse", "HEAD"),
        git_branch=_git("rev-parse", "--abbrev-ref", "HEAD"),
        git_dirty=None if status is None else bool(status),
        python_version=sys.version.split()[0],
        platform=platform.platform(),
        lock_sha256=lock_sha,
        lock_mismatches=lock_mismatches,
        cli_version=router.cli_version,
        configured_models={"model": cli_config.CLAUDE_CLI_MODEL, "effort": cli_config.CLAUDE_CLI_EFFORT},
        llm_calls=llm_calls,
        steps=[StepCall(step_id=sid, **call) for sid, call in router.step_calls.items()],
        input_provenance={"market": _provenance(market), "financials": _provenance(financials),
                          "macro": _provenance(macro)},
        documents=documents or [],
        fred_series_basis=macro_regime.fred_series_basis(analysis_date),
        run_status=report.run_status,
        coverage={"evaluated": cov.evaluated, "not_computable": cov.not_computable,
                  "not_evaluable": cov.not_evaluable, "incomplete": cov.incomplete, "unrecorded": cov.unrecorded,
                  **{f"check_{state.lower()}": n for state, n in cov.checks.items()}},
        provider_outages=[o for o in http_breaker.outages() if o["since"] >= started_at],
    )


def with_outputs(manifest: RunManifest, bundle_dir: str) -> RunManifest:
    """The manifest with the sha256 of every file in the bundle (its own
    run_manifest.json excepted -- a file cannot carry its own hash)."""
    root = Path(bundle_dir)
    outputs = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if rel == "run_manifest.json":
            continue
        outputs[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return manifest.model_copy(update={"outputs": outputs})
