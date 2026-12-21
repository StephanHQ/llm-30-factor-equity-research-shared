---
name: test-suite
description: Run and interpret this repo's pytest suite. It has a fast offline tier and a slow tier that deliberately hits live data providers. Use before reporting a change done, when triaging failures, when tests hang or fail in clusters, or when running tests while a capture or a case run is active.
---

# Running the tests

| Tier | Command | Size | When |
|---|---|---|---|
| Offline | `AI_STOCK_ANALYST_OFFLINE=1 .venv/bin/python -m pytest tests/ -q -m "not live and not slow"` | about 1,140 tests, about a minute | before every commit; CI runs it on every push |
| Types | `.venv/bin/pyright` | 0 errors | before every commit; CI too |
| Live | `.venv/bin/python -m pytest tests/ -q -m "not slow"` | about 1,400 tests, ~50 minutes | after a behaviour change, once **the user has agreed** |

`AI_STOCK_ANALYST_OFFLINE=1` blocks the network, as CI does: a test that needs a
provider and lacks the `live` marker fails and names the host. CI also starts
from an empty cache. To do the same, set `AI_STOCK_ANALYST_CACHE_DIR` to an empty
folder.

## The live tier

Roughly 90% of it is blocked on network. It hits real providers — FRED, SEC
EDGAR, Yahoo, World Bank, CBOE — rather than mocks. **This is intentional and
correct**: live calls are what catch fabricated values and look-ahead bugs,
which mocks cannot. Do not "fix" the runtime by introducing mocks.

Start it in the background and do other work while it runs; do not sit blocked
on it.

## Baseline

**0 failures.** The eight that used to be accepted (step evaluators called with
`router=None`) were fixed. Every failure is worth reading.

## Triage

**Failures arriving in a cluster usually mean a provider outage, not a
regression.** FRED in particular has returned HTTP 000 from this machine while
SEC and Yahoo answered, taking down five unrelated-looking tests at once. Before
treating any of them as real:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://fred.stlouisfed.org
```

Re-run the failures in isolation. A test that passes alone and fails in the
suite is a different problem — usually shared cache state.

**A hang is almost always an un-timed HTTPS request.** SEC EDGAR has hung the
suite indefinitely. If the run stops producing output, find the process rather
than waiting:

```bash
pgrep -fl pytest
```

## Running tests while something else is running

Processes take turns with the DuckDB caches (`src/dal/duckdb_shared.py`): each
holds a cache file only while it uses it, and one that finds it held waits up to
10 minutes. Tests beside a capture or a case run therefore work, but the two slow
each other down. Check first:

```bash
pgrep -fl "step_harness|run_step|main.py|pytest"
```

To keep them apart, give the test run its own cache instead of stopping the
other job:

```bash
AI_STOCK_ANALYST_CACHE_DIR=/tmp/pytest_cache .venv/bin/python -m pytest tests/ -q -m "not slow"
```

## Markers

`live` means "needs a real provider". `slow` means "hits real network/data
sources and can take minutes". `warm_cache` means "reads only prices already in
this machine's cache", so it fails on a fresh one. Two tests were once inside the
fast lane while making a live `claude -p` call per factor per candidate per
rebalance date — up to 540 calls, ~40 hours. If a test builds its own pipeline
with a live `LLMRouter`, it belongs behind `slow` or should take a
`PipelineRouter()`.

`scratch/` contains throwaway exploration scripts, some named `test_*.py`, that
hit live endpoints and fail at collection. `pytest.ini` restricts `testpaths` to
`tests/` — keep it that way.

## Reporting

State the actual numbers (`736 passed, 5 failed`), name the tier, and read every
failure. Never report a suite as green without having run it, and never describe
a partial or deselected run as a full one.
