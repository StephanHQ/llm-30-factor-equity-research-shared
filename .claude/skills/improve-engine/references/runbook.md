# Runbook: commands, switches, the usage guard, parallel runs

Paths are relative to the repo root. `SKILL=.claude/skills/improve-engine`.

## Runs

| What | Command |
|---|---|
| One case, full bundle | `.venv/bin/python main.py LMT:XNYS --date 2021-02-11` -> `reports/LMT_2021-02-11/` (full_report.md, report_data.json, run_manifest.json, PDF); Factors 1-20, add `--points` for Points 21-30 |
| One step (F1-20) | `PYTHONPATH=. .venv/bin/python scripts/run_step.py --step "Factor 6" --variant factor6_x_lmt --only LMT` |
| A whole capture | `PYTHONPATH=. .venv/bin/python scripts/step_harness.py capture --variant v1 --only LMT` (Factors 1-20; `--points` adds Points 21-30) |
| Two captures, step by step | `PYTHONPATH=. .venv/bin/python scripts/step_harness.py diff v1 v2` |
| A step beside Homm's section | `PYTHONPATH=. .venv/bin/python scripts/compare_step_reasoning.py --step "Factor 6" --variant v1 --case LMT [--full]` |
| Two arms side by side | `.venv/bin/python $SKILL/scripts/pair.py factor6_on_lmt factor6_off_lmt LMT` |
| What a step would be told, without a model call | `PYTHONPATH=. .venv/bin/python reports/measure_2026-11-01/tools/dry_dossier.py "Factor 9" LMT out.json` (local file; Factors 1, 2, 6, 7, 9 and 16). Look at it before paying for arms, or run it from two trees to compare them |

Cases, listings and dates: `tests/data/homm_case_studies.json` -- never from
memory. Captures land in `reports/harness/`; `run_step.py` also stores the exact
prompt it sent (`prompt_sent`) -- read it when an input seems not to arrive.

`main.py` masks the company by default (`--unmask` shows it); `run_step.py`
does not. Their prompts differ, so a step run never replays a full run's cached
step: a step's baseline is another `run_step.py` arm, never a bundle. Measured
2026-10-16: Lockheed's Factors 9 and 10 had been run only by `main.py`, so
their baselines cost a fresh call each, where Factors 1 and 6 replayed.

## Tests

| Tier | Command | When |
|---|---|---|
| Offline | `.venv/bin/python -m pytest tests/ -q -m "not live and not slow"` | before every commit (seconds) |
| Types | `.venv/bin/pyright` | before every commit; must be 0 errors |
| Live | `.venv/bin/python -m pytest tests/ -q -m "not slow"` | after any behaviour change, once the user agrees (~50 min, run in the background) |

A cluster of unrelated live failures is usually a provider outage: rerun before
calling it a regression. A live test pinned to a published figure reads FRED as
published (ALFRED) and needs `FRED_API_KEY`.

## Switches

All 30 and their defaults are in `CLAUDE.md`. This table adds detail on most of them.

| Variable | Effect |
|---|---|
| `HOMM_TOP_DOWN_FILING=0` | withhold the company's filings from Factors 1-10 (measurement switch; default on) |
| `HOMM_TOP_DOWN_LENS=0` | ask Factors 1-10 the old way, through the company's margins, instead of about the economy, the market and the industry (`homm_method.TOP_DOWN_SCOPE`; measurement switch; the lens is on by default since 2026-10-16) |
| `HOMM_POINT_FILING_SCOPE=0` | ask Points 21-30 without the note that the factors already weighed the filing (`homm_method.POINT_FILING_SCOPE`; measurement switch; on by default since 2026-10-16) |
| `HOMM_DCF_FORECAST_YEARS=5` | the DCF's explicit forecast in years, 2-30 (`dcf_engine.dcf_forecast_years`; default 10). It moves the target, so the Step 1 archetype and every step that sees the target are asked again |
| `HOMM_STEP_CHECK=0` | turn off the independent check of Factors 1-20 |
| `HOMM_LLM_STEP_CACHE=0` | ask the model again instead of replaying the step cache |
| `HOMM_STEP_TOOLS="Factor 6,Factor 15"`, `all` or `0` | which steps get their own date-locked tools (`src/router/step_tools.py`). Unset: Factor 15 only (since 2026-10-18); a value replaces that default, so keep `Factor 15` in a list; `0` turns every tool off. Factor 15 also gets `dcf_valuation`, the engine's DCF on its own assumptions |
| `HOMM_SECTOR_ROTATION=0` | Factor 1 without his sector-rotation table (course-pdf-29 S5.2-5.3), with the engine's sector bucket; the table is on by default since 2026-10-23 |
| `HOMM_PAIR_TRADE_RULE=0` | Factor 18 without the pair short's two functions (course-pdf-31 p.9) and the peers' margins; on by default since 2026-10-23 |
| `HOMM_CURRENCY_MOMENTUM=0` | Factor 6 without the reporting currency's BIS broad effective exchange rate; on by default since 2026-10-23 |
| `HOMM_INSIDER_REGISTERS=0` | Factor 19 without the insider register of the listing's country (Finansinspektionen; BaFin, today only; SEDI refuses automated access); on by default since 2026-10-23 |
| `HOMM_CATEGORY_CONDITIONS=1` | Point 24 gets the buy and close conditions of the engine's investment category from his table (course-pdf-32 S3.10 p.30); off by default until measured |
| `HOMM_SCENARIO_RANGE=1` | with carry-forward, the points see every scenario Factor 15 ran, each recomputed, beside the central one; off by default until measured |
| `HOMM_GOVERNMENT_FINANCE=1` | Factor 9 leads with the finances of the listing's country (course-pdf-34 S4.1.9 pp.15-16): the IMF's gross debt and net lending as published, the BIS's credit to the state, the private sector and households by quarter, the other states' debt beside it with the Maastricht limits (course-pdf-28 pp.47-48), and the World Bank's expense, government consumption, tax revenue and subsidies. The regulation classification becomes context. Measured on nine companies 2026-11-01; on by default since 2026-11-11, `=0` asks the old way |
| `HOMM_LEADING_INDICATORS=0` | Factor 1 without his leading indicators as paths over two years (course-pdf-28 S5.1 pp.24-28; a non-US listing has the US lines beside its own); on by default since 2026-11-12. Until then the switch also gave Factor 7 its market indicators, which now have their own |
| `HOMM_BETA_BASIS=0` | On by default since 2026-11-13; `=0` measures against SPY as before. On: every beta (dossier, Factor 7, the WACC) against the listing country's home index (`listings.HOME_INDEX_BY_COUNTRY`, course-pdf-16 p.14), the same year of daily returns, the basis named (US listings unchanged); off: one year of daily returns against SPY, 200 at least (2026-11-13). Measurement: `reports/measure_2026-11-13/run_beta_arms.sh` (Factors 7 and 15) |
| `HOMM_MARKET_DRAWDOWN=0` | On by default since 2026-11-13; `=0` asks the old way. On: Factor 7 sees the listing's home index on the date, its fall from its 52-week and five-year closing highs and its change over one, three and six months (S4.1.7; measured 2026-11-13 at the case dates and the 2009 and 2020 lows) |
| `HOMM_HOME_COUNTRY=0` | On by default since 2026-11-14 (user decision "both"); `=0` reads the listing's country alone. On: where the business address on the issuer's own latest SEC filing by the date names another country, Factors 1, 8 and 9 also read that economy (`src/dal/home_country.py`, `macro_regime.home_country_facts`) |
| `HOMM_MARKET_INDICATORS=1` | Factor 7 reads the leading indicators' paths, the funds' weekly beta against SPY, the valuation bands' z-scores and a drawdown history measured by valuation band, labelled engineering judgment, and states the market's risk-adjusted CRV (S4.1.7, S4.3.2); off: measured 2026-11-12, the market's CRV came out lower with it at every date, the 2009 and 2020 lows included |
| `HOMM_CATALYST_SEPARATE=1` | Factor 16 answers his internal and his external catalyst question each on its own (course-pdf-34 S4.2.6 pp.21-22); off by default until measured |
| `HOMM_STEP1_EVIDENCE=filing` or `tools` | what Step 1 sees beyond its figures: `filing`, the dossier's own document (read once, before Step 1, and handed to the dossier); `tools`, the date-locked tools with the company's own filing bound to `annual_report_section`. Step 1 is not covered by `HOMM_STEP_TOOLS=all`; any other value fails; unset is `figures` |
| `HOMM_INDUSTRY_EVIDENCE=1` | Factors 2 and 6 get the date-locked tools and a line asking them to test the company's framing of its industry against independent evidence; for these two steps it wins over `HOMM_STEP_TOOLS=0`; off by default until measured |
| `HOMM_ETF_BY_HOLDINGS=0` | the comparison fund from the hand-made industry table, not the funds' N-PORT holdings (`src/dal/fund_holdings.py`; first use of a quarter downloads SEC's data set, 240-380 MB, kept as about 25 MB); holdings are the default since 2026-10-23 |
| `HOMM_LLM_STEP_CACHE_SKIP="Factor 15"` | ask the named steps afresh (with their checks) while everything else replays; their answers are not written to the cache |
| `HOMM_CARRY_FORWARD=0` | stop carrying the analysis forward (`src/router/carry_forward.py`; on by default since 2026-10-18): Factors 11-20 see Factors 1-10's bottom lines, Points 21-30 those of Factors 1-20 (Point 27 also the points before it), every step from Factor 11 on gets `earlier_step` (any earlier step in full), and Factor 15's named central scenario becomes the target of Factor 17 and the points. Off, every prompt is byte-identical, so runs made before 2026-10-18 replay from the cache |
| `AI_STOCK_ANALYST_REPORTS_DIR` | where bundles and captures go (default `reports/`) |
| `AI_STOCK_ANALYST_CACHE_DIR` | an isolated data cache (e.g. beside a process that holds the shared one) |
| `AI_STOCK_ANALYST_LOG_LEVEL`, `_LOG_FORMAT=json` | logging |

## The usage guard

```bash
.venv/bin/python $SKILL/scripts/usage.py
.venv/bin/python $SKILL/scripts/guarded_run.py -- \
    .venv/bin/python main.py LMT:XNYS --date 2021-02-11 > <scratchpad>/run.log 2>&1
```

- `usage.py` prints the 5-hour and the weekly utilization with their reset
  times (one tiny model call, made outside the repo).
- `guarded_run.py` starts the command only with room in both windows, checks
  every 3 minutes, stops the run with Ctrl-C semantics at 80% of the 5-hour
  window, waits for the reset and starts it again (the step cache replays every
  finished call), and ends for good at 98% weekly or 10 minutes before the
  weekly reset. It never moves on to another command.
- Start it with the Bash tool's `run_in_background`, and watch its log with a
  Monitor that matches the guard's own lines (`STOP`, `paused`, `exited`), so the
  user hears of a pause or a stop when it happens.

## Parallel runs, cache-safe

- **Different cases**: separate processes, each its own `main.py` or
  `run_step.py --only CASE`. Their prompts differ, so they never author the same
  cached step.
- **Different steps of one case**: run one step first, so the shared
  prerequisites (the Step 1 archetype and the data) are cached, then start the
  others. Two processes that both need an uncached prerequisite both pay for it.
- **Not cache-safe**: two processes on the same step of the same case; a helper
  authoring a step the main run is about to reach. For a whole run split across
  helpers, follow the technique recorded in memory `project_sourcing_plan.md`
  (helpers on the same commit, model off until their prerequisites replay) --
  no script for it was kept.
- DuckDB lets one process write a cache file at a time; the others wait up to 10
  minutes (`src/dal/duckdb_shared.py`). Expect a parallel run to be slower than
  the sum of its parts suggests, and expect "held by another process; waiting"
  from a probe that imports `src.dal` while a run is going.

## Long runs from a worktree

Python imports modules as it reaches them, so editing the tree under a running
case can change what it runs. For anything longer than a step, run from a
detached worktree of the commit under test (no branch is created):

```bash
git worktree add --detach <scratchpad>/wt HEAD
ln -s "$PWD/_cache" <scratchpad>/wt/_cache && ln -s "$PWD/.env" <scratchpad>/wt/.env
cd <scratchpad>/wt && AI_STOCK_ANALYST_REPORTS_DIR=<repo>/reports PYTHONPATH=. ...
git worktree remove --force <scratchpad>/wt      # afterwards; --force because of the links
```

`scripts/snapshot_tree.sh` makes such a worktree beside the repo, with the
uncommitted changes in it. **Remove every snapshot once its results are read and
its changes are committed**; ten had piled up by December 2026. `--force` deletes
the links, not what they point to. If the worktree has a `_cache` folder of its own
instead of a link, move that folder to `archive/` beside the repo first: its model
answers exist nowhere else.

## Traps that have cost time

- `pytest ... | tail -2 && git commit` commits a failing state: `tail` succeeds.
- A wait loop `until ! pgrep -f "pytest tests/"; do sleep 15; done` never ends:
  its own command line contains the pattern, so pgrep always finds itself
  (five such loops were left spinning on 2026-10-16). Wait on the background
  task's own completion, or on a line in its log.
- The Bash tool's shell is zsh, which does not split an unquoted variable into
  words: `pair="2 focus"; set -- $pair` leaves `$1="2 focus"`, and a wave built
  that way asked run_step for step "Factor 2 focus" twelve times (2026-10-16;
  argparse refused each before any model call). Split with
  `${spec%%:*}` / `${spec##*:}`, or run the loop under `bash -c`.
- A `claude -p` run with the repo as its working directory loads CLAUDE.md --
  the answer key's case list included. The router runs outside the repo; any
  ad-hoc call should too.
- A background process ignores Ctrl-C; `guarded_run.py` restores it for the
  child, which is what lets a pause stop the `claude -p` call in flight.
- `reports/` and `freehomes/` are gitignored: a report written there is not
  committed, and the course PDFs exist on this machine only.
