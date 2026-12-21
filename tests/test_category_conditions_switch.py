"""HOMM_CATEGORY_CONDITIONS (src/workflows/verification/step_24_time_horizon.py,
2026-10-18): Point 24 gets his category table's buy and close condition
(course-pdf-32 S3.10 p.30) for the engine's category of the position. The
short-categories overview is not readable in this copy of the course. Off by
default until measured (Rule 5)."""

import re
from types import SimpleNamespace

from src.dal.models import FinancialStatementData, TickerMarketData
from src.workflows.verification import step_24_time_horizon as s24
from tests.measuring_router import MeasuringRouter, _StubDossier

CASES = r"Lockheed|Cameco|Oatly|Alphatec|Str[oö]er|\bLMT\b|\bCCJ\b|\bOTLY\b|\bATEC\b|\bSAX\b|\bM8G\b"


def _told(monkeypatch, value, category="TYPISCHE_ZYKLIKER", direction="LONG"):
    if value is None:
        monkeypatch.delenv(s24.CATEGORY_CONDITIONS_ENV, raising=False)
    else:
        monkeypatch.setenv(s24.CATEGORY_CONDITIONS_ENV, value)
    from src.screening import category_classifier
    monkeypatch.setattr(category_classifier.CategoryClassifier, "classify",
                        classmethod(lambda cls, *a, **k: SimpleNamespace(primary_category=category,
                                                                         primary_direction=direction)))
    router = MeasuringRouter()
    s24.evaluate_point_24_time_horizon(TickerMarketData(ticker="XYZ"), financials=FinancialStatementData(ticker="XYZ"),
                                       router=router, dossier=_StubDossier(), as_of_date="2021-02-11")
    return router.measured


def test_off_by_default_the_step_is_asked_as_before(monkeypatch):
    assert "HIS CATEGORY TABLE" not in _told(monkeypatch, None)


def test_on_a_long_category_gets_his_buy_and_close_condition(monkeypatch):
    told = _told(monkeypatch, "1")
    assert "margins at the historical high (peak of the cycle)" in told and "cyclical low reached" in told
    assert "the classification is the engine's" in told


def test_a_short_category_reads_the_gap(monkeypatch):
    told = _told(monkeypatch, "1", category="WERTZERSTOERER", direction="SHORT")
    assert "not readable in this copy of the course" in told


def test_the_table_is_his_and_names_no_case():
    text = " ".join(" ".join(v) for v in s24.LONG_CATEGORY_CONDITIONS.values())
    assert not re.search(CASES, text)
