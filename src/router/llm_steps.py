"""
src/router/llm_steps.py -- per-step LLM intensity tiers, caching, and session reuse.

THE PROBLEM THIS SOLVES
The only out-of-sample evaluation this project had was a universe-wide sweep
(scripts/run_signal_study.py, removed with the backtest on 2026-10-15). A
single-ticker analysis on the previous LLM layer took 1141 seconds across ~33
sequential provider calls, which put a sweep out of reach arithmetically -- so
the qualitative layer could never be validated, only asserted. Three things fix
that, and all three live here:

  1. TIERING -- retired 2026-10-06. Most steps ran on a cheap tier (Haiku) and
     every call at low effort, on the theory that most steps check a computed
     value rather than judge. The 2026-10-06 Lockheed run refuted it: all five
     steps that misread a correct input were Haiku answers. Every step now runs
     on Opus at extra-high effort (cli_config); STEP_TIERS still names each
     step's intensity, but every tier resolves to the same model and effort.

  2. SESSION REUSE. Steps that reason over the SAME document should not each pay
     to re-send it. `cli_resume` continues a session without re-sending the
     system prompt or payload, so Factor 6's barrier-to-entry read costs roughly
     a follow-up message on top of Factor 13's 10-K read rather than a second
     full call. STEP_SESSION_PARENT declares those pairs.

  3. CACHING. Keyed on (ticker, as_of_date, step, sha256(payload + model +
     effort)), so a sweep
     pays once per ticker-date and replays free, and so a rebuild of one step
     does not invalidate the other 29. The payload hash is part of the key
     precisely so that editing a rubric DOES invalidate that step -- silently
     serving a stale answer for a changed prompt would be worse than no cache.

WHAT IS DELIBERATELY NOT HERE
No reference score. The single largest defect in the previous layer was that
nine rubrics ended "Deterministic reference score ... Defend why score is exactly
N", which made the model reproduce the deterministic answer in 9 of 9 measured
cases. Nothing in this module may pass a baseline score into a prompt.
"""

import functools
import hashlib
import os
import json
import logging
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

from . import cli_config

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CACHE_DIR = PROJECT_ROOT / "_cache" / "llm_steps"

# --------------------------------------------------------------------------
# TIER POLICY
#
# "cheap"   -- short, structured, largely extractive. Needs care, not depth.
# "default" -- real judgment over supplied evidence.
# "deep"    -- the hardest qualitative reads, where a ratio provably fails.
#
# Steps absent from this table take the default tier. Only the steps the
# per-step audit identified as genuinely qualitative are raised above cheap:
# Factor 13 (moat), Factor 6's non-commodity branch, Factor 16 (catalysts),
# Point 24 (catalyst timing) and Point 29 (information edge). Everything else
# is a computation whose LLM pass is a sanity check on a real number, not the
# source of the number.
# --------------------------------------------------------------------------
TIER_CHEAP = "cheap"
TIER_DEFAULT = "default"
TIER_DEEP = "deep"

STEP_TIERS: Dict[str, str] = {
    # Macro -- all driven by real fetched series; the model is checking a
    # computed value against its stated convention, not sourcing evidence.
    "Factor 1": TIER_CHEAP,
    "Factor 2": TIER_CHEAP,
    "Factor 3": TIER_CHEAP,
    "Factor 4": TIER_CHEAP,
    "Factor 5": TIER_CHEAP,
    "Factor 6": TIER_DEFAULT,   # non-commodity branch is a barrier-to-entry read
    "Factor 7": TIER_DEFAULT,   # probability-weighting a payoff is judgment
    "Factor 8": TIER_CHEAP,
    "Factor 9": TIER_CHEAP,
    "Factor 10": TIER_CHEAP,
    # Micro
    "Factor 11": TIER_CHEAP,
    "Factor 12": TIER_CHEAP,
    "Factor 13": TIER_DEEP,     # moat: Porter, switching costs, contract structure
    "Factor 14": TIER_CHEAP,
    "Factor 15": TIER_CHEAP,
    "Factor 16": TIER_DEFAULT,  # discrete forward catalysts from filings
    "Factor 17": TIER_DEFAULT,  # whole-company durability judgment
    "Factor 18": TIER_CHEAP,
    "Factor 19": TIER_CHEAP,
    "Factor 20": TIER_CHEAP,
    # Verification points -- advisory, excluded from the total (pipeline.py).
    # None of them earns a deep tier; two earn the default.
    "Point 21": TIER_CHEAP,
    "Point 22": TIER_CHEAP,
    "Point 23": TIER_CHEAP,
    "Point 24": TIER_DEFAULT,   # catalyst delivery window
    "Point 25": TIER_CHEAP,
    "Point 26": TIER_CHEAP,
    "Point 27": TIER_CHEAP,
    "Point 28": TIER_CHEAP,
    "Point 29": TIER_DEFAULT,   # what proprietary information do we actually have
    "Point 30": TIER_CHEAP,
}

# Steps that reason over the same underlying document as an earlier step, and
# may therefore continue its session rather than re-sending the payload.
STEP_SESSION_PARENT: Dict[str, str] = {
    "Factor 6": "Factor 13",    # both read the competitive position section
    "Point 24": "Factor 16",    # timing of the catalyst F16 just identified
}


def tier_for(step_id: str) -> str:
    return STEP_TIERS.get(step_id, TIER_DEFAULT)


def parent_step(step_id: str) -> Optional[str]:
    return STEP_SESSION_PARENT.get(step_id)


@functools.lru_cache(maxsize=1)
def cli_version() -> str:
    """`claude --version`, read once per process. The model a CLI alias names
    depends on it: on 2026-10-12, `opus` was claude-opus-4-7 under CLI 2.1.123
    and claude-opus-5-5 under 2.1.296 -- and the native CLI updates itself."""
    exe = shutil.which("claude")
    if not exe:
        return "no-cli"
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
        return out or "unknown"
    except Exception:  # noqa: BLE001 -- an unreadable version keys as unknown, never as another version
        return "unknown"


def cache_skipped(step_id: str) -> bool:
    """HOMM_LLM_STEP_CACHE_SKIP="Factor 15": these steps -- with their check,
    redo and recheck calls -- neither read nor write the step cache, while the
    rest of the run replays. A measurement switch (2026-10-18) for one step's
    run-to-run variance: HOMM_LLM_STEP_CACHE=0 re-asks every prerequisite too,
    which adds their variance and their calls, and a skipped step's fresh
    answers never replace what the cache holds for later runs."""
    names = {s.strip().lower() for s in os.environ.get("HOMM_LLM_STEP_CACHE_SKIP", "").split(",") if s.strip()}
    sid = step_id.strip().lower()
    return any(sid == n or sid.startswith(n + " ") for n in names)


class LLMStepCache:
    """Disk cache for one analysis run's LLM step results.

    Scoped by (ticker, as_of_date) so a signal-study sweep over many dates does
    not collide, and by a hash of the exact prompt so a changed rubric misses
    rather than silently serving the previous wording's answer.
    """

    def __init__(self, enabled: bool = True, cache_dir: Optional[Path] = None):
        # HOMM_LLM_STEP_CACHE=0 forces every step to call the model again.
        # Needed because the cache keys on a hash of the exact prompt, so
        # repeating a run with an UNCHANGED prompt is served from disk and comes
        # back byte-identical. That is correct for normal work and fatal for the
        # one question it hides: how much a step's answer varies between calls
        # when nothing changed. Without this, measuring that variance returns
        # zero as an artefact of the measurement.
        if os.environ.get("HOMM_LLM_STEP_CACHE", "").strip() in ("0", "false", "off", "no"):
            enabled = False
        self.enabled = enabled
        self.dir = Path(cache_dir) if cache_dir else CACHE_DIR
        self.hits = 0
        self.misses = 0

    @staticmethod
    def _key(ticker: str, as_of_date: Optional[str], step_id: str, payload: str) -> str:
        # The model and effort are part of what was asked: until 2026-10-06 the
        # key held the prompt alone, so switching the model would have replayed
        # the old model's answer to an identical prompt. The alias alone is not
        # the model: the CLI version decides what `opus` names (2026-10-12), so
        # it is part of the key too, and a CLI update asks again.
        signature = f"{cli_config.CLAUDE_CLI_MODEL}|{cli_config.CLAUDE_CLI_EFFORT}|{cli_version()}"
        h = hashlib.sha256(f"{payload}\n{signature}".encode("utf-8")).hexdigest()[:16]
        safe = f"{ticker}_{as_of_date or 'live'}_{step_id}".replace(" ", "").replace("/", "-")
        return f"{safe}_{h}.json"

    def get(self, ticker: str, as_of_date: Optional[str], step_id: str, payload: str) -> Optional[Dict[str, Any]]:
        if not self.enabled or cache_skipped(step_id):
            return None
        path = self.dir / self._key(ticker, as_of_date, step_id, payload)
        if not path.exists():
            self.misses += 1
            return None
        try:
            data = json.loads(path.read_text())
            self.hits += 1
            return data
        except (json.JSONDecodeError, OSError) as exc:
            # A corrupt cache entry must never be worse than no cache entry.
            logger.debug("llm step cache unreadable at %s: %s", path, exc)
            self.misses += 1
            return None

    def put(self, ticker: str, as_of_date: Optional[str], step_id: str, payload: str, value: Dict[str, Any]) -> None:
        if not self.enabled or value is None or cache_skipped(step_id):
            return
        try:
            self.dir.mkdir(parents=True, exist_ok=True)
            path = self.dir / self._key(ticker, as_of_date, step_id, payload)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(value, indent=1, default=str))
            tmp.replace(path)   # atomic, so a concurrent sweep never reads a half-written entry
            # Keep the prompt beside the response. A cache keyed on a hash of
            # the prompt is silent about WHY a run missed: four distinct
            # entries appeared for LMT Factor 1 in one evening and there was no
            # way to tell an intended prompt edit from a volatile value leaking
            # into the dossier. With the sidecar, a miss is a diff.
            path.with_suffix(".prompt.txt").write_text(payload)
        except OSError as exc:
            logger.debug("could not write llm step cache: %s", exc)

    def stats(self) -> Dict[str, int]:
        return {"hits": self.hits, "misses": self.misses}
