"""The dependency lock (2026-10-05): what the code imports is declared, every
declared package is pinned with hashes, and the environment the suite runs in
is the locked one.

requirements.txt / requirements-dev.txt are edited by hand and carry lower
bounds; requirements.lock / requirements-dev.lock are generated from them by
scripts/lock_dependencies.sh and pin the whole dependency closure, one exact
version and its hashes per package, for Linux and macOS alike. These tests
read files and installed-package metadata only -- no network.
"""
import ast
import sys
from importlib import metadata
from pathlib import Path

import pytest
from packaging.markers import Marker
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version

ROOT = Path(__file__).resolve().parents[1]
LOCAL_MODULES = {"src", "tests", "scripts", "main", "measuring_router", "conftest"}


def _direct(path: Path) -> dict:
    """{canonical name: Requirement} for one hand-edited .txt, following -r."""
    out = {}
    for raw in path.read_text().splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("-r "):
            out.update(_direct(path.parent / line[3:].strip()))
            continue
        req = Requirement(line)
        out[canonicalize_name(req.name)] = req
    return out


def _locked(path: Path) -> dict:
    """{canonical name: (version, marker or None, hash count)} for one lock."""
    out, current = {}, None
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("--hash="):
            assert current is not None, f"{path.name}: a hash before any package"
            ver, marker, hashes = out[current]
            out[current] = (ver, marker, hashes + 1)
            continue
        spec = line.rstrip("\\").strip()
        req = Requirement(spec)
        pins = [s for s in req.specifier if s.operator == "=="]
        assert len(pins) == 1 and len(req.specifier) == 1, f"{path.name}: not one exact pin: {spec}"
        current = canonicalize_name(req.name)
        out[current] = (pins[0].version, req.marker, 0)
    return out


RUNTIME_TXT, DEV_TXT = ROOT / "requirements.txt", ROOT / "requirements-dev.txt"
RUNTIME_LOCK, DEV_LOCK = ROOT / "requirements.lock", ROOT / "requirements-dev.lock"


def _third_party_imports() -> dict:
    """{top-level import name: [files]} across src/, scripts/, tests/ and main.py."""
    files = [ROOT / "main.py"] + [f for d in ("src", "scripts", "tests") for f in (ROOT / d).rglob("*.py")]
    found = {}
    for f in files:
        tree = ast.parse(f.read_text(), filename=str(f))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names = [node.module.split(".")[0]]
            else:
                continue
            for n in names:
                if n not in sys.stdlib_module_names and n not in LOCAL_MODULES:
                    found.setdefault(n, []).append(str(f.relative_to(ROOT)))
    return found


def test_every_imported_package_is_declared():
    """An undeclared import works in the one venv it was installed into and
    nowhere else -- exactly how the LLM layer once disabled itself on every
    other checkout."""
    declared = set(_direct(DEV_TXT))
    import_to_dists = metadata.packages_distributions()
    missing = []
    for mod, where in sorted(_third_party_imports().items()):
        dists = {canonicalize_name(d) for d in import_to_dists.get(mod, [])}
        if not dists & declared:
            missing.append(f"{mod} (from {where[0]}; installed as {sorted(dists) or 'nothing'})")
    assert not missing, "imported but declared in neither requirements file:\n" + "\n".join(missing)


# Readers pandas completes by importing a package by name, so no import
# statement shows the dependency (2026-10-06: Shiller's .xls CAPE workbook
# failed on a clean install, which had no xlrd).
_PANDAS_LOADS = {".read_excel(": ("xlrd", "openpyxl"), ".read_parquet(": ("pyarrow",), ".read_html(": ("lxml",)}


def test_every_package_pandas_loads_by_name_is_declared():
    declared = set(_direct(RUNTIME_TXT))
    files = [ROOT / "main.py"] + [f for d in ("src", "scripts") for f in (ROOT / d).rglob("*.py")]
    missing = sorted({f"{pkg} (pandas{call[:-1]}, {f.relative_to(ROOT)})"
                      for f in files for call, pkgs in _PANDAS_LOADS.items() if call in f.read_text()
                      for pkg in pkgs if canonicalize_name(pkg) not in declared})
    assert not missing, "loaded by pandas but not declared in requirements.txt:\n" + "\n".join(missing)


@pytest.mark.parametrize("txt,lock", [(RUNTIME_TXT, RUNTIME_LOCK), (DEV_TXT, DEV_LOCK)],
                         ids=["runtime", "dev"])
def test_each_lock_pins_every_declared_package_within_its_bounds_with_hashes(txt, lock):
    locked = _locked(lock)
    for name, req in _direct(txt).items():
        assert name in locked, f"{lock.name} lacks {name}: rerun scripts/lock_dependencies.sh"
        ver = locked[name][0]
        assert req.specifier.contains(ver, prereleases=True), (
            f"{lock.name} pins {name}=={ver}, outside {txt.name}'s {req.specifier}: the lock is stale")
    unhashed = [n for n, (_, _, hashes) in locked.items() if hashes == 0]
    assert not unhashed, f"{lock.name}: no hash for {unhashed} -- pip --require-hashes would refuse it"


def test_the_runtime_and_dev_locks_agree():
    """The dev lock is the runtime lock plus tools; a package at two versions
    would mean CI tests something other than what runs."""
    runtime, dev = _locked(RUNTIME_LOCK), _locked(DEV_LOCK)
    assert set(runtime) <= set(dev), f"in the runtime lock only: {sorted(set(runtime) - set(dev))}"
    differ = {n: (runtime[n][0], dev[n][0]) for n in runtime if runtime[n][0] != dev[n][0]}
    assert not differ, f"runtime vs dev versions differ: {differ}"


def test_the_suite_runs_on_the_locked_versions():
    """Every package the dev lock pins for this platform is installed at
    exactly that version. A local upgrade without a relock fails here, which is
    the point: otherwise a green suite says nothing about the locked set."""
    wrong = []
    for name, (ver, marker, _) in sorted(_locked(DEV_LOCK).items()):
        if marker is not None and not Marker(str(marker)).evaluate():
            continue
        try:
            installed = metadata.version(name)
        except metadata.PackageNotFoundError:
            wrong.append(f"{name}: locked {ver}, not installed")
            continue
        if Version(installed) != Version(ver):
            wrong.append(f"{name}: locked {ver}, installed {installed}")
    assert not wrong, ("the environment is not the locked one -- install requirements-dev.lock, or "
                       "relock with scripts/lock_dependencies.sh:\n" + "\n".join(wrong))


def test_the_python_version_is_the_one_the_locks_were_resolved_for():
    pinned = (ROOT / ".python-version").read_text().strip()
    assert f"{sys.version_info.major}.{sys.version_info.minor}" == pinned
