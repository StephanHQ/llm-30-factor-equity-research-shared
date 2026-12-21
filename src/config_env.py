"""
src/config_env.py -- project-root .env loading, importable from anywhere.

Before this existed, `load_dotenv()` was called only in main.py. Any other entry
point -- a script under scripts/, a pytest run, a notebook, the case-study
comparison harness -- therefore started with no API configuration at all, and
because the old availability check degraded silently, the result was a run that
looked complete while the entire qualitative layer had been skipped.

`load_dotenv()` with no argument resolves the file relative to the CALLING
FRAME's directory and walks up from there, so a script living outside the repo
never finds it. This module resolves the path from its own location instead,
which is stable no matter who imports it or what the working directory is.

Import for side effect, once, as early as possible:

    from .. import config_env  # noqa: F401
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

_loaded = False


def load_project_env() -> bool:
    """Load PROJECT_ROOT/.env into os.environ. Idempotent; safe if the file is absent.

    Returns True if the file was found and read. Never raises: a missing .env is
    a normal state (CI, a fresh clone), and the callers that need a key check for
    it explicitly rather than relying on this.
    """
    global _loaded
    if _loaded:
        return True
    try:
        from dotenv import load_dotenv
    except ImportError:
        return False
    if not ENV_PATH.exists():
        return False
    load_dotenv(ENV_PATH)
    _loaded = True
    return True


load_project_env()


# --------------------------------------------------------------------------
# NO CASE-STUDY FIXTURES (2026-09-26)
#
# Five hand-written tables used to be keyed to the six course case studies and
# supplied values that reached scored factors -- HISTORICAL_PRESETS
# (src/dal/data_fetcher.py), CASE_STUDY_SEC_CORPORA (src/dal/sec_text_fetcher.py),
# CASE_STUDY_PEER_SETS (src/analytics/peer_matrix_engine.py),
# CASE_STUDY_SOTP_PROFILES (src/analytics/sotp_engine.py) and
# CASE_STUDY_GREENBLATT_SETS (src/analytics/conditional_models.py) -- and a
# fixtures_disabled() switch here, driven by HOMM_DISABLE_FIXTURES=1, turned them
# off. The tables are deleted, so the switch is too: every consumer reads its
# real source or degrades to UNAVAILABLE, for a case-study ticker exactly as for
# any other. tests/test_rebuild_phases.py::test_no_case_study_fixture_table_remains
# pins that.
# --------------------------------------------------------------------------
