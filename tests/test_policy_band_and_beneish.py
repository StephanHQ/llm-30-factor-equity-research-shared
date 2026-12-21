"""Factor 5's policy-rate band and the Beneish threshold (2026-11-14).

The band set a German listing's ECB deposit rate beside the US Fed funds
rate's z-score. The dossier, Step 1, the forensic audit, the screener and the
category table tested the M-Score against -1.78, which Homm's course does not
give: "Ein Beneish M-Score von über -2,22 deutet auf eine mögliche
Manipulation" (course-pdf-30 p.87; course-pdf-11 p.42)."""
from pathlib import Path

import pytest

from src.dal import macro_regime as mr
from src.schemas.screening import BENEISH_MANIPULATION_THRESHOLD

ROOT = Path(__file__).resolve().parents[1]


def test_the_band_reads_the_listing_countrys_own_rate(monkeypatch):
    read = []

    def series(sid, as_of):
        read.append(sid)
        return {}
    monkeypatch.setattr(mr, "fred_series_as_of", series)
    mr.get_point_in_time_fed_funds_zscore("2019-05-28", country="DE")
    mr.get_point_in_time_fed_funds_zscore("2019-05-28", country="US")
    assert read == ["ECBDFR", "FEDFUNDS"]
    assert mr.get_point_in_time_fed_funds_zscore("2019-05-28", country=None) == (None, mr.PROVENANCE_UNAVAILABLE)


@pytest.mark.live
def test_the_ecb_rate_has_its_own_z_score():
    z, prov = mr.get_point_in_time_fed_funds_zscore("2019-05-28", country="DE")
    assert prov == mr.PROVENANCE_REAL and z == pytest.approx(-1.12, abs=0.02)


def test_one_beneish_threshold_his_own():
    assert BENEISH_MANIPULATION_THRESHOLD == -2.22
    for f in ("src/dal/dossier.py", "src/workflows/step1_classifier.py", "src/router/forensic_auditor.py",
              "src/dal/screener_engine.py", "src/screening/category_classifier.py"):
        code = [ln for ln in (ROOT / f).read_text().splitlines() if not ln.strip().startswith("#")]
        assert not any("-1.78" in ln for ln in code), f
