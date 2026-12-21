---
name: case-eval
description: Run the six case studies (step_harness.py / run_step.py / main.py) and compare the engine's analysis with Homm's own, by content. Use when measuring a change to a step or a source, auditing one step across the cases, comparing two captured variants, or reading the grounded/template/circular quality ratios.
---

# Evaluating against the six case studies

## What is compared, and what is not

**A deviation shows where to look, never what to build** (Rule 5, user decision
2026-10-18). A gap found in one case is investigated in his method and theory.
A fix is built at the rule's full scope and measured on every case it applies
to, plus two or three companies outside the case set, before it becomes a
default. A movement away from Homm is reported like a movement toward him.

**The analysis, by its content** (user decision 2026-10-15: "we also only
compare the content of the result and homms content without his grading"). The
engine grades nothing -- no step grade, no verdict, no overall verdict -- and
the case file holds none of Homm's scores, totals or directions. Do not
reintroduce them as a yardstick: not in a script, not in a report, not as "a
quick check". A matching number was right-number-wrong-reason in 70 of 120 cells
when numbers existed; the content is the only thing worth comparing.

**The cases are `tests/data/homm_case_studies.json`**: listing, date, company,
and the course PDF holding his analysis. The dates are his own stated entry
dates, quoted verbatim in his text. Analysing at any other date has silently
invalidated whole audits before. Always take the date from the file, never from
memory or a script's hardcoded list.

**Only one process at a time writes a DuckDB cache** (processes take turns,
`src/dal/duckdb_shared.py`). Check for a running capture before starting one:

```bash
pgrep -fl "step_harness|run_step|main.py|pytest"
```

## Which tool

| Need | Tool |
|---|---|
| One case, the full report bundle | `.venv/bin/python main.py LMT:XNYS --date 2021-02-11` (Factors 1-20; `--points` adds Points 21-30) |
| One macro step (Factor 1-10) across the cases | `scripts/run_step.py` |
| Whole-run capture of the six cases (Factors 1-20; `--points` for all 30) | `scripts/step_harness.py capture` |
| Two captures, step by step: did the basis move? | `scripts/step_harness.py diff` |
| A step beside Homm's own section of each case | `scripts/compare_step_reasoning.py` |
| Homm's case text and figure pages | `scripts/extract_homm_case_text.py` -> `reports/homm_case_text/<CASE>.txt`, `<CASE>_pages/`. His charts and tables are images: open the pages `compare_step_reasoning.py` lists |

```bash
PYTHONPATH=. .venv/bin/python scripts/run_step.py --step "Factor 6" --only LMT,CCJ
PYTHONPATH=. .venv/bin/python scripts/step_harness.py capture --variant before
PYTHONPATH=. .venv/bin/python scripts/step_harness.py diff before after
PYTHONPATH=. .venv/bin/python scripts/step_harness.py quality after
PYTHONPATH=. .venv/bin/python scripts/compare_step_reasoning.py --step "Factor 6" --variant after
```

`run_step.py` writes **the exact prompt the model was sent** -- a measured value
that never reached the model is invisible in the output alone. Captures land in
`reports/harness/<variant>.json`.

## Long runs

A cold six-case capture is **4-12 hours**; a cache-warm rerun is minutes --
**keep `_cache/llm_steps/` intact**. Run captures in the background and wait on
them, rather than polling a six-hour job every minute.

## Reading the result

Read **his section first, then the engine's** (see `step-alignment`): an
auditor who knows the engine's claim finds agreement with it. Name the fact
each side made decisive, and quote him.

`diff` answers: **did the reasoning basis move** -- the conclusion and the facts
the premises rest on -- and did a step change state (EVALUATED / NOT_COMPUTABLE /
NOT_EVALUABLE / INCOMPLETE)?

`quality` reports four reasoning-depth proxies. They measure FORM; form and
judgment move independently (a rebuild once took grounding from 0 to 0.66 while
reasoning alignment stayed flat).

| ratio | meaning | target |
|---|---|---|
| `template` | share of premises not mail-merged from a shared skeleton | high |
| `circular` | share of decision implications that restate a grade or score | **0.00** |
| `grounded` | share of citations carrying a real document locator | high |
| `llm_authored` | share of steps the model actually wrote | ceiling on the other three |

## Known measurement traps

- **Grounding splits on data coverage, not method quality.** SEC filers ground
  far better than the German listings (M8G, SAX), which file no 10-K.
- **A step's conclusion is not reproducible from one run.** The step cache
  replays an unchanged prompt byte for byte; force real calls
  (`HOMM_LLM_STEP_CACHE=0`) and take several before calling a movement real.
- If two identical runs disagree on their inputs, suspect an uncached live
  series before suspecting the change under test.
