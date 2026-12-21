"""One logging setup for every entry point, with the run it belongs to (2026-10-06).

No entry point configured logging: every warning the engine writes -- a step's
retry, a provider failure, a check that could not be completed -- reached
stderr through Python's last-resort handler, without a time, a logger name or
the analysis it came from. A finance user running a backtest over hundreds of
listings could not tell which warning belonged to which run.

configure_logging() installs one handler on the root logger:
  - AI_STOCK_ANALYST_LOG_FORMAT=text (default): a line per record with its UTC
    time, level, logger and context;
  - AI_STOCK_ANALYST_LOG_FORMAT=json: one JSON object per line -- "ts",
    "level", "logger", "msg", and "run_id" / "listing" / "step" when set, plus
    "exc" for a traceback -- for a log collector.
AI_STOCK_ANALYST_LOG_LEVEL sets the level (default WARNING -- what the
unconfigured root logger showed, so nothing gets noisier).

The context is set by the code that knows it: the pipeline sets the run id
and the listing for the length of an analysis (log_context), and the step kit
sets the step while one is asked.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Dict, Iterator, Optional

_CONTEXT: ContextVar[Dict[str, str]] = ContextVar("ai_stock_analyst_log_context", default={})
_FIELDS = ("run_id", "listing", "step")


@contextmanager
def log_context(**fields: Optional[str]) -> Iterator[None]:
    """Attach fields (run_id, listing, step) to every record logged inside."""
    merged = {**_CONTEXT.get(), **{k: str(v) for k, v in fields.items() if v is not None}}
    token = _CONTEXT.set(merged)
    try:
        yield
    finally:
        _CONTEXT.reset(token)


def add_log_fields(**fields: Optional[str]) -> None:
    """Add fields to the current context -- inside a log_context block, they
    last until it ends (the run id, known only once the analysis starts)."""
    _CONTEXT.set({**_CONTEXT.get(), **{k: str(v) for k, v in fields.items() if v is not None}})


class _ContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        ctx = _CONTEXT.get()
        for f in _FIELDS:
            setattr(record, f, ctx.get(f))
        return True


def _ts(record: logging.LogRecord) -> str:
    return datetime.fromtimestamp(record.created, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        out: Dict[str, Any] = {"ts": _ts(record), "level": record.levelname, "logger": record.name,
                               "msg": record.getMessage()}
        for f in _FIELDS:
            if getattr(record, f, None):
                out[f] = getattr(record, f)
        if record.exc_info:
            out["exc"] = self.formatException(record.exc_info)
        return json.dumps(out, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        ctx = " ".join(f"{f}={getattr(record, f)}" for f in _FIELDS if getattr(record, f, None))
        line = f"{_ts(record)} {record.levelname:<7} {record.name}: {record.getMessage()}" + (f" [{ctx}]" if ctx else "")
        if record.exc_info:
            line += "\n" + self.formatException(record.exc_info)
        return line


def configure_logging(fmt: Optional[str] = None, level: Optional[str] = None) -> None:
    """Install the one handler on the root logger (idempotent: a second call
    replaces it). `fmt` / `level` override the environment."""
    fmt = (fmt or os.environ.get("AI_STOCK_ANALYST_LOG_FORMAT", "text")).strip().lower()
    level_name = (level or os.environ.get("AI_STOCK_ANALYST_LOG_LEVEL", "WARNING")).strip().upper()
    root = logging.getLogger()
    for h in list(root.handlers):
        if getattr(h, "_ai_stock_analyst", False):
            root.removeHandler(h)
    handler = logging.StreamHandler(sys.stderr)
    handler._ai_stock_analyst = True  # type: ignore[attr-defined]
    handler.setFormatter(JsonFormatter() if fmt == "json" else TextFormatter())
    handler.addFilter(_ContextFilter())
    root.addHandler(handler)
    root.setLevel(getattr(logging, level_name, logging.WARNING))
