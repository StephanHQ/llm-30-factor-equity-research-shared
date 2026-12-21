# AI Stock Analyst — Florian Homm 30-Factor Engine

A point-in-time equity research engine that reproduces Florian Homm's 30-step
method. It analyses a company **as of a historical date**, using only data that
existed on that date, and is set beside six case studies Homm worked by hand in
his course. **The analysis is the product, and only the analysis** (user
decision 2026-10-15: "My goal is to focus solely on the analysis quality and
content. So in the future we also only compare the content of the result and
homms content without his grading"). The engine grades nothing: no step grade or
verdict, no overall verdict, no backtest, and no prompt carries rating
language. A run is compared with Homm's own analysis by its content, step by
step (`scripts/compare_step_reasoning.py` sets his section beside the engine's).
Until 2026-10-15 a graded run (`--rated`) added Homm's grades in words and an
overall LONG / SHORT / NO_POSITION; it and the historical backtest were removed.

**The focus is Factors 1-20** (user decision 2026-10-25). Improvement work aims
at the twenty factors: the evidence each one reads and how it reads it. Points
21-30 are mainly judgment calls on what the factors found; they are left as they
are, and not tuned, until the user says otherwise. **A run is Factors 1-20 by
default** (user decision 2026-11-01): `main.py`, `analyze_ticker` and
`step_harness.py capture` leave the points out unless asked (`--points`,
`include_points=True`), and the report says which steps ran (`steps_run`).
`--factors-only`, which asked for the factors alone until then, still parses
and changes nothing. **A factor gets the evidence
its question needs**: its prepared inputs are a default floor, and it must be
able to fetch, date-locked, what its own questions call for beyond them, rather
than reason around a gap (Rule 6 of the principles file below).

Every step ends in one of four states: EVALUATED; NOT_COMPUTABLE (the company's
own figures make the measure impossible -- a finding); NOT_EVALUABLE (our sources
lack the inputs -- listed in the report's coverage section); INCOMPLETE (the
model could not author it after one retry -- the run gets `run_status`
INCOMPLETE; after 3 INCOMPLETE steps in a row the run stops asking the model at
all). Every step also names the data it lacked
(`data_wanted`, MISSING or UNAVAILABLE), collected in the coverage section.
Missing data never ends a run; only no LLM (or, for an SEC-covered listing, no
SEC contact) at start, a failed Step 1 archetype, and programming errors raise.

Every factor's analysis (Factors 1-20) is read once more by a call that did not
write it (`src/router/step_check.py`): are its figures in its inputs and
compared like with like, does it contradict what its inputs say, in figures or
in words, without saying so. A finding sends the analysis back, asked up to
twice; what a second check still finds is FLAGGED in the report.
`HOMM_STEP_CHECK=0` turns it off. The check also lists
quotations and figures the step was never given ([engine notes](docs/engine-notes.md#what-a-step-is-asked-and-shown)).

## Running things

Python 3.14 in `.venv`. Scripts need the repo root on the path:

```bash
.venv/bin/python -m pytest tests/ -q -m "not slow"        # the suite (live providers, ~50 min): ask the user first
.venv/bin/python -m pytest tests/ -q -m "not live and not slow"  # offline tier, seconds (CI, every push)
.venv/bin/pyright                                          # must stay at 0 errors (CI, every push)
PYTHONPATH=. .venv/bin/python scripts/step_harness.py ...  # scripts/ entry points
.venv/bin/python main.py LMT:XNYS --date 2021-02-11   # Factors 1-20; listing is POSITIONAL, SYMBOL:MIC; no --ticker flag
.venv/bin/python main.py LMT:XNYS --date 2021-02-11 --points   # also Points 21-30, on demand
```

Dependencies are locked: edit `requirements.txt` / `requirements-dev.txt`, then
run `scripts/lock_dependencies.sh` (pins to the versions in `.venv`); install with
`pip install --require-hashes -r requirements-dev.lock`. `tests/test_dependency_lock.py`
fails on an undeclared import or a venv that drifted from the lock.

A test that needs a provider (network, or the warm provider cache) carries
`@pytest.mark.live`. With `AI_STOCK_ANALYST_OFFLINE=1` (`tests/conftest.py`) any
network access fails an unmarked test and names the host -- mark it, never mock.
A test that reads only prices already in the DuckDB cache (the hedge search and
the screener never fetch, by design) also carries `@pytest.mark.warm_cache`: on
a fresh machine run the live tier with `-m "not slow and not warm_cache"`.
CI (`.github/workflows/ci.yml`): pyright + offline tier on every push. The live
suite runs locally only (no nightly run, user decision 2026-10-06): GitHub's
runners are refused by the providers, so it cannot pass there.

`src/config_env.py` loads `.env` from the repo root no matter who imports it —
import it for side effect rather than calling `load_dotenv()` again. `.env` must
hold `AI_STOCK_ANALYST_SEC_CONTACT` (the owner's e-mail, approved 2026-10-06): SEC
asks every client for a reachable contact, `sec_edgar.sec_headers()` sends it to
SEC only, and no SEC request is made without it. CI reads it from the repository
variable of the same name. Never write an address into the code, and never print a value from `.env`. `.env` also
holds `FRED_API_KEY` (free, given 2026-10-14): with it every dated FRED read is
the series as published on the date (ALFRED, `src/dal/alfred.py`); without it,
today's revised file. A test not marked `live` runs with it empty (conftest).

## The three rules that define this project

**1. No fabricated number may reach an analysis.** Every metric carries a
`*_provenance` field. When a real value cannot be obtained the code degrades
honestly (`UNAVAILABLE`, `None`, a sentinel) — it never substitutes a plausible
constant, a ratio-of-a-ratio guess, or a placeholder. A literal like
`total_liabilities = assets * 0.5` or `shares = price * 1e8` is the bug class
this codebase exists to eliminate; roughly a third of all recorded fixes are
this one class. Computing provenance is only half the job — **consumers must
check it**, and several historically did not.

**2. Rubrics state Homm's rules, never his answers.** The six case studies are a
**held-out test set**. Step rubric text may cite Homm's decision rules from
`freehomes/course-pdf-34.pdf` and the theory chapters; it must never contain a
case study's grade, score, conclusion or name as an anchor. Never fix a step by
steering its conclusion toward Homm's — fix the rule or the source, cite the
PDF, then re-run the cases and compare the analysis with his, by its content.

**3. Everything stays case-agnostic** (user decision 2026-10-18). Plan,
implement, edit and update every change -- code, rubrics, prompts, sources,
defaults, docs, skills, memory -- from Homm's method or theory, or from
correctness, at the rule's full scope, selected by a rule, and measured beyond
the case that prompted it. Never shape a change by what one case needs: a
deviation in a case shows where to look, never what to build. Every plan
carries a "Case-agnostic?" column. An item that fails is withdrawn, and the
plan says so.

The three rules, the no-grading rule, and the red flag (Factor 19's Beneish
flag, the course's only one -- a finding printed beside the step) are stated at
[.agents/rules/01-architectural-principles.md](.agents/rules/01-architectural-principles.md);
the nine checks behind rule 3 are its Rule 5, and its Rule 6 says how a step gets
its evidence. Claude Code does not auto-load
that file; read it before touching a rubric, a source or a default.

## The six case studies

`tests/data/homm_case_studies.json` names them: the company, the listing, the
date, and the course PDF that holds Homm's analysis. It holds none of his
scores, totals or directions (removed 2026-10-15 with the grading; the step
files' `[homm-links]` blocks give the page of each case where he works the step).
The comparison is his analysis against the engine's, by content.
`freehomes/homm_6_case_studies_scoring-v3.xlsx` (local, not in git) holds scores
only, and disagrees with the course on 29 of 120 of them; read the PDFs.

| case | listing   | as_of_date | course PDF |
|------|-----------|-----------|------------|
| LMT  | LMT:XNYS  | 2021-02-11 | course-pdf-37.pdf |
| CCJ  | CCJ:XNYS  | 2019-12-01 | course-pdf-38.pdf |
| M8G  | BCK:XETR  | 2018-06-09 | course-pdf-41.pdf |
| SAX  | SAX:XETR  | 2019-05-28 | course-pdf-39.pdf |
| OTLY | OTLY:XNAS | 2021-08-21 | course-pdf-36.pdf |
| ATEC | ATEC:XNAS | 2021-10-20 | course-pdf-40.pdf |

A security is always named as a listing, `SYMBOL:MIC` (ISO 10383 exchange code;
`src/dal/listings.py`). The pipeline never guesses the exchange: country, trading
currency, the Yahoo symbol and SEC coverage are read from the exchange table, and
a bare ticker is rejected. The M8G case is blockescence plc as Homm bought it on
09.06.2018 (his entry sentence; it was analysed at 2021-09-17 until 2026-10-25, a date
his text never uses). On that day it traded on Xetra as BCK, renamed M8G in June 2019
and VRV in 2025: `listings.SYMBOL_CHANGES` follows the chain, reads its prices under
VRV.DE, and refuses a symbol for a date it did not name the company. CCJ is analysed
on the NYSE in USD (user decision, 2026-09-27).

Statements are in the filer's reporting currency and prices in the listing's
trading currency. Check `target_price.same_currency` before setting an amount
against a price, and print every amount with its currency code (`fx.money`),
never a bare `$` ([engine notes](docs/engine-notes.md#valuation-and-prices)).

Those dates are Homm's own stated entry dates, quoted verbatim in the course
("*Unternehmen Cameco wurde am 01.12.2019 … aufgenommen*"). Analysing at any other
date is a measurement error, not a variant — it has silently invalidated whole
audits before.

## Layout

- `src/pipeline.py` — `Homm30FactorPipeline.analyze_ticker(ticker, as_of_date=…)`
- `src/workflows/macro/step_01..10`, `micro/step_11..20`, `verification/step_21..30`
  — one file per method step; shared helpers in `_step_kit.py`
- `src/dal/` — live data access (SEC EDGAR, FRED, Yahoo, World Bank, CBOE) with
  point-in-time gating; `sqlite_cache.py` owns the DuckDB cache
- `src/router/` — the qualitative layer. `llm_router.py` dispatches, `prompts.py`
  builds the dossier, `cli_client.py` is a `claude -p` subprocess wrapper
- `src/run_manifest.py` — what one analysis ran on (commit, lock, each step's
  prompt hash and whether the cache or the model answered, input provenance);
  written last into every bundle as `run_manifest.json`
- `scripts/step_harness.py` — the six-case capture harness (`capture`, `diff`,
  `quality`); `scripts/compare_step_reasoning.py` sets a step beside Homm's own
  section of each case, by content
- `src/screening/` — the universe screener (`main.py --screen`). No universe is
  point-in-time; only `sp500` and `global_4500` are present-day lists, every
  other preset is hand-picked
- `docs/` — `engine-notes.md` (findings and decisions by topic), `follow_ups.md`
  (work that is owed), `SOURCING_PLAN.md` and `FOREIGN_FILING_SOURCING_SPEC.md`
- `freehomes/` — the course PDFs, and `reports/` — the runs: both gitignored and
  local, apart from the October review and the run inventory in `reports/`

## Switches

Thirty environment variables change what a run asks or reads. A default changes
only after a measurement and on the user's word. What was measured is in the
[engine notes](docs/engine-notes.md#switches-what-was-measured-and-decided), how to
use them in a measurement in the [runbook](.claude/skills/improve-engine/references/runbook.md#switches).

| On by default, `=0` turns it off | What it does |
|---|---|
| `HOMM_STEP_CHECK` | every factor is read once more by a call that did not write it |
| `HOMM_CARRY_FORWARD` | later steps see the earlier steps' bottom lines, and Factor 15's scenario becomes the target they verify |
| `HOMM_TOP_DOWN_LENS` | Factors 1-10 are asked about the economy, the market and the industry, not the company's margins |
| `HOMM_TOP_DOWN_FILING` | Factors 1-10 read the company's filings |
| `HOMM_POINT_FILING_SCOPE` | Points 21-30 are told that the factors already weighed the filing |
| `HOMM_SECTOR_ROTATION` | Factor 1: his whole sector-rotation table by phase |
| `HOMM_LEADING_INDICATORS` | Factor 1: each leading indicator as a two-year path |
| `HOMM_HOME_COUNTRY` | Factors 1, 8 and 9 also read the issuer's home economy |
| `HOMM_ETF_BY_HOLDINGS` | Factors 3, 4 and 18: the comparison fund is chosen by its holdings |
| `HOMM_CURRENCY_MOMENTUM` | Factor 6: the exchange rate of the reporting currency |
| `HOMM_MARKET_DRAWDOWN` | Factor 7: the home index and its fall from its highs |
| `HOMM_GOVERNMENT_FINANCE` | Factor 9: the state's finances |
| `HOMM_PAIR_TRADE_RULE` | Factor 18: the pair short's two functions and the peers' margins |
| `HOMM_INSIDER_REGISTERS` | Factor 19: insider registers outside SEC Form 4 |
| `HOMM_BETA_BASIS` | every beta is measured against the listing country's home index |
| `HOMM_LLM_STEP_CACHE` | a cached answer is replayed; `0` asks the model again |

| Off by default, `=1` turns it on | What it does |
|---|---|
| `HOMM_MARKET_INDICATORS` | Factor 7: the funds' weekly betas, valuation z-scores and a drawdown history |
| `HOMM_CATALYST_SEPARATE` | Factor 16: the internal and the external catalyst question asked apart |
| `HOMM_INDUSTRY_EVIDENCE` | Factors 2 and 6 test the company's framing of its industry, with the step tools |
| `HOMM_US_AS_GLOBAL` | Factors 1 and 8: the US economy beside a listing outside it |
| `HOMM_GOVERNMENT_EFFECTIVENESS` | Factor 10: the World Bank's governance indicators |
| `HOMM_DEMAND_FROM_TOOLS` | Factors 2 and 6: no industry keyword chooses the demand driver |
| `HOMM_REGULATION_FROM_FILING` | Factor 9: no industry keyword tier for regulation |
| `HOMM_FILING_TEXT_BY_REQUEST` | discovery reads a filing request in its own words |
| `HOMM_CATEGORY_CONDITIONS` | Point 24: the buy and close conditions of the investment category |
| `HOMM_SCENARIO_RANGE` | the points see every scenario Factor 15 ran |

| Takes a value | Default | What it does |
|---|---|---|
| `HOMM_STEP_TOOLS` | `Factor 15` | the steps that get date-locked tools; a value replaces the default, `all` and `0` work too |
| `HOMM_STEP1_EVIDENCE` | `figures` | what Step 1 sees beyond its figures: `figures`, `filing` or `tools` |
| `HOMM_DCF_FORECAST_YEARS` | `10` | the DCF's forecast horizon in years, 2 to 30 |
| `HOMM_LLM_STEP_CACHE_SKIP` | unset | steps that are asked afresh while the rest replays |

## Read before you change it

[docs/engine-notes.md](docs/engine-notes.md) holds what cost real time to learn, by
topic. It is not loaded into a session: open the matching section first.

| Before changing | Read |
|---|---|
| prices, share counts, currencies, WACC, DCF or debt | [Valuation and prices](docs/engine-notes.md#valuation-and-prices) |
| a macro series, a country or the recession test | [Macro data](docs/engine-notes.md#macro-data) |
| a filing reader, peers, regulators or fund flows | [Filings, peers and funds](docs/engine-notes.md#filings-peers-and-funds) |
| a step's tools or the DCF tool | [Step tools and fetched evidence](docs/engine-notes.md#step-tools-and-fetched-evidence) |
| Step 1, the thesis a step sees, carry-forward or the step check | [What a step is asked and shown](docs/engine-notes.md#what-a-step-is-asked-and-shown) |
| a switch or its default | [Switches](docs/engine-notes.md#switches-what-was-measured-and-decided) |
| any text the model reads | [Corrections from the case readings](docs/engine-notes.md#corrections-from-the-case-readings) |

## Facts every session needs

- **`main.py` masks the company by default; `scripts/run_step.py` does not.**
  Their prompts differ, so a step run never replays a full run's cached answer
  (or the reverse): set a step's arms beside each other, never beside a bundle.
- A cold six-case LLM capture is **4–12 hours**; a cache-warm rerun is minutes.
  Keep `_cache/llm_steps/` intact.
- LLM model IDs are deliberately **not pinned** — the CLI rejects dated IDs. See
  `src/router/cli_config.py`. Every step runs on the `opus` alias at `xhigh`
  effort (user decision 2026-10-06); the step cache keys on model, effort and
  the `claude` CLI's version, so changing any of them re-asks rather than
  replaying another model's answer. What the alias names depends on the CLI:
  `claude-opus-4-7` under 2.1.123, `claude-opus-5-5` under 2.1.296 (updated
  2026-10-12, user decision). The native CLI updates itself; each call's JSON
  names the model that answered (`modelUsage`).
- **Processes take turns with the DuckDB caches** (`src/dal/duckdb_shared.py`,
  2026-10-06). DuckDB lets one process at a time open a file for writing; each
  cache now holds its file only while in use (released after 2 s idle), and a
  process that finds it held waits up to 10 minutes. A process started before
  this change holds its file to the end -- isolate the cache from it with
  `AI_STOCK_ANALYST_CACHE_DIR=/tmp/xyz`.
- The cache lives on an external SSD by default; `AI_STOCK_ANALYST_SSD` or
  `AI_STOCK_ANALYST_CACHE_DIR` override the location.
- Reports, bundles and charts go to `reports/` under the working directory, or
  to `AI_STOCK_ANALYST_REPORTS_DIR` (`src/report_paths.py`). The test suite
  sets a temporary one: it used to write its test doubles' reports over a real
  run's bundle.
- Logs: `AI_STOCK_ANALYST_LOG_FORMAT=json` writes one JSON object per line with
  the run id, listing and step; `AI_STOCK_ANALYST_LOG_LEVEL` sets the level
  (default WARNING) -- `src/logging_setup.py`.
- A provider that fails 5 requests in a row is not asked again for 5 minutes
  (`src/dal/http_breaker.py`); its fetches read UNAVAILABLE and the run
  manifest lists the outage.
- `pytest -m "not slow"` is about 1,400 tests and takes **~50 minutes**. It hits live
  providers **by design** — that is what catches fabrication and look-ahead
  bugs, which mocks cannot. Do not "speed it up" by mocking. The offline tier is
  about 1,140 of them.
- Baseline: **0 failures** in the offline tier (2026-12-19). Any failure is worth reading.
- A provider outage (FRED especially) produces a cluster of unrelated-looking
  failures. Re-run before calling any of them a regression.

## Commits

Conventional-commit subject, lowercase, stating the behaviour change in plain
language rather than the mechanism: `fix(method): score the company's own
economy, and take the answers out of the rubrics`. Bodies are long and
evidentiary — what was measured before, what changed, what was caught while
wiring it, and what was deliberately left alone. Match that register.
