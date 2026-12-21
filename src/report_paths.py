"""Where an analysis writes its reports (2026-10-07).

`reports/` under the working directory, as before, unless
AI_STOCK_ANALYST_REPORTS_DIR names another directory. The test suite sets it to
a temporary directory (tests/conftest.py): a live run of the suite wrote its
test doubles' reports over reports/LMT_2021-02-11/, the bundle of a real
Lockheed analysis, and its charts into reports/charts/.
"""
import os

REPORTS_DIR_ENV = "AI_STOCK_ANALYST_REPORTS_DIR"


def reports_dir() -> str:
    """The directory reports, bundles and charts are written under."""
    return os.environ.get(REPORTS_DIR_ENV) or "reports"
