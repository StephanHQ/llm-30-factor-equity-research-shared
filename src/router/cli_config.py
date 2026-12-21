"""
src/router/cli_config.py -- Claude Code CLI settings for the qualitative layer.

Split out from cli_client.py so the ported transport stays byte-identical in
behaviour to the sibling project's proven version and only its configuration
lives here.

MODEL PINNING -- read before changing CLAUDE_CLI_MODEL.
The previous LLM layer in this repo died because both provider model IDs were
hardcoded and later retired (`llama-3.3-70b-versatile`, `gemini-2.5-flash`,
both returning 404). The sibling project hit the same class of failure from the
other direction: a dated API snapshot string (`claude-sonnet-4-20250514`) was
rejected outright by the CLI as unrecognized. The conclusion from both is the
same -- do not pin a dated model ID. A model is named by CLI ALIAS ("opus"),
which follows the latest release and cannot go stale.

EVERY STEP ON OPUS AT EXTRA-HIGH EFFORT (user decision 2026-10-06). Until then
two thirds of the steps ran on a cheap tier ("haiku") and every call at "low"
effort -- the tier table's "medium" never reached the CLI, because the transport
always sent CLAUDE_CLI_EFFORT. In the 2026-10-06 Lockheed run 24 of 34 calls
were answered by Haiku 4.5, and all five steps that misread a correct input
were among them. The model is named explicitly rather than left to the CLI's
default, so a change of that default cannot move the analysis to another model.
"""

from typing import Optional

# --------------------------------------------------------------------------
# Model tiers. Aliases or None only -- never a dated snapshot ID.
# --------------------------------------------------------------------------
CLAUDE_CLI_MODEL: Optional[str] = "opus"     # an alias, never a dated ID

# --------------------------------------------------------------------------
# Effort, one level for every step (`claude --effort`: low, medium, high, xhigh,
# max). Hardcoded rather than read from an ambient CLAUDE_EFFORT env var, so a
# developer's shell setting cannot silently change scoring behaviour.
# --------------------------------------------------------------------------
CLAUDE_CLI_EFFORT: str = "xhigh"

# --------------------------------------------------------------------------
# Retry / timeout. Subscription plans share a rolling usage cap, so rate-limit
# hits are normal operation and back off far harder than a transient failure.
# --------------------------------------------------------------------------
CLI_TIMEOUT_SECONDS: int = 900
CLI_MAX_RETRIES: int = 3
CLI_RETRY_BASE_DELAY: int = 15
CLI_RATE_LIMIT_BACKOFF_MULTIPLIER: int = 8

# --------------------------------------------------------------------------
# Bounded JSON-schema correction rounds, run over `cli_resume` so the payload
# is not re-sent. Mirrors the sibling project's MAX_STEP_SCHEMA_CORRECTIONS.
# --------------------------------------------------------------------------
MAX_SCHEMA_CORRECTIONS: int = 1

# --------------------------------------------------------------------------
# Cost accounting. Subscription runs are not billed per token, but the CLI
# still reports usage, and recording it is how a step's real intensity gets
# measured rather than guessed. Rates are the published per-1M list prices for
# Opus (4.5 onward); they price the *equivalent* API spend, not the actual bill.
# --------------------------------------------------------------------------
PRICE_INPUT: float = 5.0
PRICE_OUTPUT: float = 25.0
PRICE_CACHE_WRITE: float = PRICE_INPUT * 1.25
PRICE_CACHE_READ: float = PRICE_INPUT * 0.1
