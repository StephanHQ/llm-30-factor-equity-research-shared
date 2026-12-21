"""
src/router/cli_client.py -- Claude Code CLI wrapper.

Ported verbatim (transport layer only) from the sibling LLM_Stock_Analyst
project's `src/engine/cli_client.py`, which is the user's own production-proven
`claude -p` wrapper. It replaces this repo's previous Groq/Gemini provider
paths, which died silently three separate ways: pinned model IDs that the
providers retired, client libraries that were never declared as dependencies,
and an availability check that tested for a key *string* rather than a working
client.

Why the CLI rather than the metered API: production runs on a Pro/Max
subscription via `claude setup-token` headless auth. Subscription plans have a
shared, rolling usage cap, so transient rate-limit errors are expected in
normal operation rather than exceptional -- hence the much longer backoff on
those specifically (CLI_RATE_LIMIT_BACKOFF_MULTIPLIER).

Two behaviours here are load-bearing and must not be "simplified" away:
  * the truncated-capture guard -- a CLI envelope can report success while its
    `result` is a partial capture that does not open with `{`;
  * `cli_resume()`, which continues a session WITHOUT re-sending the system
    prompt or the payload. That is the cost lever that makes chaining several
    factor evaluations off one expensive document read affordable.

Model IDs are deliberately NOT pinned here. See cli_config.CLAUDE_CLI_MODEL.
"""

import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import List, NamedTuple

from .cli_config import (
    CLAUDE_CLI_EFFORT, CLI_TIMEOUT_SECONDS,
    CLI_MAX_RETRIES, CLI_RETRY_BASE_DELAY, CLI_RATE_LIMIT_BACKOFF_MULTIPLIER,
)


class ClaudeCLIError(Exception):
    pass


class ClaudeCLIMaxTurns(ClaudeCLIError):
    """A call with tools used every turn it was allowed and wrote no answer
    (2026-10-25). Not transient: running it again repeats every fetch, so it is
    raised at once, with the session, which can be resumed for the answer."""

    def __init__(self, message: str, session_id: str = "", envelope: dict | None = None):
        super().__init__(message)
        self.session_id = session_id
        self.envelope = envelope or {}
        self.usage: dict | None = None      # what the call cost, set by cli_complete


def is_max_turns(reason: str) -> bool:
    """Whether a CLI error is the turn limit, not a fault worth retrying."""
    return "maximum number of turns" in (reason or "").lower()


# WHERE THE SUBPROCESS RUNS, and why it is not this repo.
#
# Two things follow from the CLI subprocess's working directory, and both were
# wrong while it inherited the caller's:
#
#   * Claude Code files every `-p` invocation as a SESSION belonging to whatever
#     project owns the cwd. One company is ~30 calls, so the repo's own
#     transcript directory had accumulated 1184 router sessions against 19 real
#     development ones (107 MB vs 85 MB), which makes `--resume` and session
#     history useless for actual work.
#
#   * Claude Code loads CLAUDE.md from the cwd and every directory above it.
#     Running in the repo injects this project's engineering notes into every
#     factor prompt -- and CLAUDE.md states the six case studies' ground-truth
#     totals. That is test-set contamination of precisely the kind the step
#     rubrics are audited for, it would reach every scored factor, and it would
#     be completely invisible in the output.
#
# Neither is affected by `--tools ""`: that blocks tool USE, not project context.
# A stable directory (not a fresh temp dir per call) is required because
# cli_resume() looks a session up again by id.
_CLI_CWD_ENV = "AI_STOCK_ANALYST_CLI_CWD"
_DEFAULT_CLI_CWD = Path.home() / ".cache" / "ai_stock_analyst" / "cli_cwd"


def _cli_cwd() -> str | None:
    """A neutral, repo-external working directory for the CLI subprocess.

    Returns None if the directory cannot be created, which makes subprocess.run
    inherit the caller's cwd -- the old behaviour. Degrading here rather than
    raising is deliberate: this is the transport layer, and losing a whole
    analysis run to a mkdir failure would cost far more than the session noise.
    """
    try:
        path = Path(os.environ.get(_CLI_CWD_ENV) or _DEFAULT_CLI_CWD).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        return str(path)
    except OSError:
        return None


_SYSTEM_PROMPT_INLINE_MAX = 100_000


def _system_prompt_file(system_prompt: str) -> str:
    """The system prompt written to a file named by its content hash, once."""
    folder = Path(_cli_cwd() or tempfile.gettempdir()) / "system_prompts"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"system_{hashlib.sha256(system_prompt.encode('utf-8')).hexdigest()[:24]}.txt"
    if not path.exists():
        path.write_text(system_prompt, encoding="utf-8")
    return str(path)


class StepToolsConfig(NamedTuple):
    """The tools one step call may use (src/router/step_tools.py): the MCP
    config the CLI starts the engine's tool server from, the tool names it
    allows, the turns and time a call with fetches needs, and the most tokens
    one tool result may carry to the model (0: the CLI's own setting)."""
    mcp_config: str
    allowed_tools: List[str]
    max_turns: int
    timeout: int
    result_token_limit: int = 0


def _looks_like_rate_limit(text: str) -> bool:
    text = text.lower()
    return any(kw in text for kw in ("rate limit", "usage limit", "usage cap", "quota", "429", "overloaded", "529"))


def _run_cli(prompt: str, system_prompt: str | None, max_turns: int,
             resume_session_id: str | None, model: str | None, effort: str = CLAUDE_CLI_EFFORT,
             tools: "StepToolsConfig | None" = None) -> dict:
    # The prompt goes in on stdin, not as an argument: a step now carries the
    # whole filing (2026-10-12), and an argument list is capped at ARG_MAX --
    # 1 MB on macOS, less than Stroeer's annual report alone.
    cmd = ["claude", "-p"]
    if model is not None:
        cmd += ["--model", model]
    cmd += [
        "--effort", effort,
        "--output-format", "json",
        "--tools", "",
        "--strict-mcp-config",
        "--max-turns", str(max_turns),
    ]
    if resume_session_id:
        cmd += ["--resume", resume_session_id]
    elif system_prompt is not None and len(system_prompt) > _SYSTEM_PROMPT_INLINE_MAX:
        # A system prompt carrying a whole filing is passed as a file: an
        # argument list is capped at ARG_MAX (1 MB on macOS). Named by its
        # content, so the same filing is the same file.
        cmd += ["--system-prompt-file", _system_prompt_file(system_prompt)]
    elif system_prompt is not None:
        cmd += ["--system-prompt", system_prompt]
    if tools is not None:
        # The step's own tools (src/router/step_tools.py), served by the engine
        # and nothing else: --tools "" keeps every built-in tool off and
        # --strict-mcp-config every other MCP server. Last, because
        # --allowedTools takes a list.
        cmd += ["--mcp-config", tools.mcp_config, "--allowedTools", *tools.allowed_tools]
    timeout = tools.timeout if tools is not None else CLI_TIMEOUT_SECONDS
    # The CLI withholds a tool result above MAX_MCP_OUTPUT_TOKENS from the
    # model, and unset, a remote setting can move that limit: the step tools
    # page their answers to fit the one they pin (2026-10-25).
    env = None
    if tools is not None and tools.result_token_limit > 0:
        env = dict(os.environ, MAX_MCP_OUTPUT_TOKENS=str(tools.result_token_limit))

    last_error = ""
    for attempt in range(1, CLI_MAX_RETRIES + 1):
        try:
            proc = subprocess.run(cmd, input=prompt, capture_output=True, text=True,
                                  timeout=timeout, cwd=_cli_cwd(), env=env)
        except subprocess.TimeoutExpired:
            last_error = f"claude CLI timed out after {timeout}s"
            print(f"  ⏳ {last_error} (attempt {attempt}/{CLI_MAX_RETRIES})")
            if attempt < CLI_MAX_RETRIES:
                time.sleep(CLI_RETRY_BASE_DELAY * attempt)
                continue
            raise ClaudeCLIError(last_error)

        stdout = proc.stdout.strip()
        if proc.returncode != 0 and not stdout:
            last_error = f"claude CLI exited {proc.returncode}: {proc.stderr[:300]}"
            print(f"  ⏳ {last_error} (attempt {attempt}/{CLI_MAX_RETRIES})")
            if attempt < CLI_MAX_RETRIES:
                time.sleep(CLI_RETRY_BASE_DELAY * attempt)
                continue
            raise ClaudeCLIError(last_error)

        try:
            envelope = json.loads(stdout)
        except json.JSONDecodeError:
            last_error = f"claude CLI produced non-JSON output: {stdout[:300]}"
            print(f"  ⏳ {last_error} (attempt {attempt}/{CLI_MAX_RETRIES})")
            if attempt < CLI_MAX_RETRIES:
                time.sleep(CLI_RETRY_BASE_DELAY * attempt)
                continue
            raise ClaudeCLIError(last_error)

        if envelope.get("is_error"):
            reason = str(envelope.get("result") or envelope.get("errors") or "unknown CLI error")
            if is_max_turns(reason):
                raise ClaudeCLIMaxTurns(f"claude CLI error: {reason}", session_id=envelope.get("session_id") or "",
                                        envelope=envelope)
            is_rate_limit = _looks_like_rate_limit(reason)
            last_error = reason
            if attempt < CLI_MAX_RETRIES:
                multiplier = CLI_RATE_LIMIT_BACKOFF_MULTIPLIER if is_rate_limit else 1
                delay = CLI_RETRY_BASE_DELAY * attempt * multiplier
                kind = "rate-limit" if is_rate_limit else "error"
                print(f"  ⏳ CLI {kind} (attempt {attempt}/{CLI_MAX_RETRIES}): {reason[:200]} — retrying in {delay}s...")
                time.sleep(delay)
                continue
            raise ClaudeCLIError(f"claude CLI error: {reason}")

        # Defensive check for the truncated-capture bug observed empirically:
        # a "successful" envelope whose result is missing the expected JSON opening.
        result_text = (envelope.get("result") or "").strip()
        stripped = result_text
        if stripped.startswith("```"):
            stripped = stripped.split("\n", 1)[1] if "\n" in stripped else ""
        # A result that opens with a sentence and then gives its JSON object is
        # an answer: the router reads the first object (extract_first_json_object).
        # Until 2026-11-14 it was taken for a truncated capture and the whole call
        # asked again, every tool fetch included.
        if stripped and not stripped.lstrip().startswith("{") and not _holds_json_object(stripped):
            last_error = "claude CLI result did not start with valid JSON (suspected capture truncation)"
            print(f"  ⏳ {last_error} (attempt {attempt}/{CLI_MAX_RETRIES})")
            if attempt < CLI_MAX_RETRIES:
                time.sleep(CLI_RETRY_BASE_DELAY * attempt)
                continue
            raise ClaudeCLIError(last_error)

        return envelope

    raise ClaudeCLIError(f"claude CLI retries exhausted: {last_error}")


def _extract_usage(envelope: dict, price_input: float, price_output: float,
                    price_cache_write: float, price_cache_read: float) -> dict:
    # A count the CLI did not report is None, not 0, and the cost is None unless
    # every count it depends on was reported -- a zero here would understate
    # the run's cost as if it were measured.
    usage = envelope.get("usage") or {}
    in_tok = usage.get("input_tokens")
    out_tok = usage.get("output_tokens")
    cache_write = usage.get("cache_creation_input_tokens")
    cache_read = usage.get("cache_read_input_tokens")
    if in_tok is None or out_tok is None or cache_write is None or cache_read is None:
        cost = None
    else:
        cost = (in_tok * price_input + out_tok * price_output
                + cache_write * price_cache_write + cache_read * price_cache_read) / 1_000_000
    # The models that answered, as the CLI names them (models are not pinned,
    # so this is the only record of which one ran); None when not reported.
    model_usage = envelope.get("modelUsage")
    models = sorted(model_usage) if isinstance(model_usage, dict) and model_usage else None
    return {
        "input_tokens": in_tok, "output_tokens": out_tok,
        "cache_write_tokens": cache_write, "cache_read_tokens": cache_read,
        "cost": cost, "models": models,
        # The CLI's own API-equivalent cost, cache writes and reads included at
        # their prices -- the formula above prices them at whatever the caller
        # passed, which was nothing (2026-10-12).
        "cli_cost": envelope.get("total_cost_usd"),
    }


def cli_complete(prompt: str, system_prompt: str, model: str | None,
                  price_input: float, price_output: float,
                  price_cache_write: float = 0.0, price_cache_read: float = 0.0,
                  max_turns: int = 1, effort: str = CLAUDE_CLI_EFFORT,
                  tools: "StepToolsConfig | None" = None) -> tuple[str, dict, str]:
    """Fresh (non-resumed) call. Returns (raw_result_text, usage_dict, session_id)."""
    try:
        envelope = _run_cli(prompt, system_prompt, max_turns if tools is None else tools.max_turns,
                            resume_session_id=None, model=model, effort=effort, tools=tools)
    except ClaudeCLIMaxTurns as turns:
        # Every round of fetching was paid for: the caller counts it.
        turns.usage = _extract_usage(turns.envelope, price_input, price_output, price_cache_write,
                                     price_cache_read)
        raise
    raw = (envelope.get("result") or "").strip()
    usage = _extract_usage(envelope, price_input, price_output, price_cache_write, price_cache_read)
    return raw, usage, envelope.get("session_id", "")


def cli_resume(session_id: str, prompt: str, model: str | None,
               price_input: float, price_output: float,
               price_cache_write: float = 0.0, price_cache_read: float = 0.0,
               max_turns: int = 1, effort: str = CLAUDE_CLI_EFFORT,
               tools: "StepToolsConfig | None" = None) -> tuple[str, dict, str]:
    """Continue an existing session (used for schema-correction rounds) — no system
    prompt re-sent, no payload re-sent, just the follow-up message."""
    envelope = _run_cli(prompt, None, max_turns if tools is None else tools.max_turns,
                        resume_session_id=session_id, model=model, effort=effort, tools=tools)
    raw = (envelope.get("result") or "").strip()
    usage = _extract_usage(envelope, price_input, price_output, price_cache_write, price_cache_read)
    return raw, usage, envelope.get("session_id", session_id)


def _holds_json_object(text: str) -> bool:
    """Whether a complete JSON object can be read from the text (after any prose)."""
    start = text.find("{")
    if start == -1:
        return False
    try:
        obj, _end = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError:
        return False
    return isinstance(obj, dict)


def extract_first_json_object(raw: str) -> str:
    """Return the first complete JSON object in `raw`, ignoring anything after it.

    Added 2026-09-01 after a real failure: with a 62,000-character filing-text
    dossier in the prompt, the model began returning a valid JSON object FOLLOWED
    by explanatory prose. `json.loads` rejects the whole payload with
    "Extra data: line 46 column 1", so a perfectly good answer was discarded and
    the factor silently fell back to deterministic scoring -- the exact failure
    shape this transport exists to prevent.

    Uses raw_decode, which parses one value and reports where it stopped, rather
    than brace-counting (which breaks on braces inside strings).
    """
    s = strip_json_fences(raw)
    start = s.find("{")
    if start == -1:
        return s
    try:
        _obj, end = json.JSONDecoder().raw_decode(s[start:])
        return s[start:start + end]
    except json.JSONDecodeError:
        return s


def strip_json_fences(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1] if "\n" in raw else ""
    if raw.endswith("```"):
        raw = raw[:-3]
    return raw.strip()
