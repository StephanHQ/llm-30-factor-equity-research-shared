"""One logging setup, with the run each record belongs to (2026-10-06)."""
import json
import logging

import pytest

from src.logging_setup import add_log_fields, configure_logging, log_context


@pytest.fixture(autouse=True)
def _remove_the_handler():
    """The handler is bound to this test's captured stderr; later tests must
    not write to it once that stream is gone."""
    root = logging.getLogger()
    level = root.level
    yield
    for h in list(root.handlers):
        if getattr(h, "_ai_stock_analyst", False):
            root.removeHandler(h)
    root.setLevel(level)


def _lines(capsys):
    return [l for l in capsys.readouterr().err.splitlines() if l.strip()]


def test_a_json_record_names_its_run_listing_and_step(capsys):
    configure_logging(fmt="json", level="INFO")
    log = logging.getLogger("src.test")
    with log_context(listing="LMT:XNYS"):
        add_log_fields(run_id="abc123")
        with log_context(step="Factor 8"):
            log.warning("the check found %d problem(s)", 2)
        log.info("after the step")
    log.info("outside the run")
    a, b, c = (json.loads(line) for line in _lines(capsys))
    assert a["msg"] == "the check found 2 problem(s)" and a["level"] == "WARNING" and a["logger"] == "src.test"
    assert (a["run_id"], a["listing"], a["step"]) == ("abc123", "LMT:XNYS", "Factor 8")
    assert "step" not in b and b["run_id"] == "abc123", "the step ends with its block, the run does not"
    assert "run_id" not in c and "listing" not in c
    assert a["ts"].endswith("Z")


def test_the_text_format_carries_the_same_context_and_one_handler_only(capsys):
    configure_logging(fmt="text", level="WARNING")
    configure_logging(fmt="text", level="WARNING")
    with log_context(listing="SAX:XETR", step="Point 21"):
        logging.getLogger("src.x").warning("no rate for EUR")
        logging.getLogger("src.x").info("not shown at WARNING")
    (line,) = _lines(capsys)
    assert "WARNING" in line and "src.x: no rate for EUR" in line and "[listing=SAX:XETR step=Point 21]" in line
    assert sum(getattr(h, "_ai_stock_analyst", False) for h in logging.getLogger().handlers) == 1
