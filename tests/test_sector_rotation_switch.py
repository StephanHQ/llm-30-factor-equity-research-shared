"""HOMM_SECTOR_ROTATION (src/workflows/macro/step_01_sector_wind.py, 2026-10-18):
Factor 1 is handed his whole sector-rotation table (course-pdf-29 S5.2-5.3) in
place of the engine's sector bucket. Off by default until measured (Rule 5)."""

import re

from src.workflows.macro import evaluate_factor_1_sector_wind
from src.workflows.macro.step_01_sector_wind import HOMM_SECTOR_ROTATION_TABLE, SECTOR_ROTATION_ENV
from tests.measured_fixtures import measured_market, measured_macro
from tests.measuring_router import MeasuringRouter, _StubDossier

CASES = r"Lockheed|Cameco|Oatly|Alphatec|Str[oö]er|Media and Games|\bLMT\b|\bCCJ\b|\bOTLY\b|\bATEC\b|\bSAX\b|\bM8G\b"


def _measured(monkeypatch, value):
    if value is None:
        monkeypatch.delenv(SECTOR_ROTATION_ENV, raising=False)
    else:
        monkeypatch.setenv(SECTOR_ROTATION_ENV, value)
    router = MeasuringRouter()
    evaluate_factor_1_sector_wind(measured_market(ticker="XYZ", sector="Energy", industry="Uranium"),
                                  measured_macro(), router=router, dossier=_StubDossier())
    return router.measured


def test_on_by_default_since_measured_and_zero_asks_the_old_way(monkeypatch):
    """On by default since 2026-10-23 (phase 4: three cases slightly toward
    Homm, none away, applied correctly to three companies outside the cases)."""
    assert "HIS SECTOR ROTATION" in _measured(monkeypatch, None)
    measured = _measured(monkeypatch, "0")
    assert "REAL SECTOR CLASSIFICATION" in measured and "cycle bucket" in measured
    assert "HIS SECTOR ROTATION" not in measured


def test_on_the_step_gets_his_whole_table_and_places_the_phase_itself(monkeypatch):
    measured = _measured(monkeypatch, "1")
    for phase in ("EARLY PHASE", "MIDDLE PHASE", "LATE PHASE", "RECESSION", "HIS STRATEGY"):
        assert phase in measured, phase
    assert "zu früh dran zu sein" in measured, "his warning is part of the rule"
    assert "Place the measured phase" in measured and "(Uranium)" in measured
    assert "cycle bucket" not in measured and "REAL SECTOR CLASSIFICATION" not in measured


def test_the_table_is_his_rule_and_names_no_case():
    assert not re.search(CASES, HOMM_SECTOR_ROTATION_TABLE)
    assert "2022" not in HOMM_SECTOR_ROTATION_TABLE, "his examples from after the case dates are left out"
