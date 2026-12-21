---
name: improve-engine
description: The loop for improving the Homm engine -- from "what's next", an idea, or a gap in a content comparison, to a change that is checked against Homm's own text, probed, measured on the case studies, tested and committed. Use it whenever the user asks what to do next, proposes or asks for a change to a step, a data source, a valuation model or the method, asks whether an idea is valid or verified, or says "do it", "implement", "measure" or "run" about such a change -- even when the skill is not named. It routes to course-source, step-rubric, fabrication-audit, case-eval, step-alignment, test-suite and gap-memory, and it carries the user's standing directions (verify before proposing, case-agnostic rules, the usage guard on model runs, no subagents unless asked).
---

# Improving the engine

The product is the analysis, compared with Homm's own analysis by its content
(CLAUDE.md). An improvement is a change that makes a step answer **his question**
better **for every company** -- not one that moves one case toward his wording.
This skill is the path from an idea to such a change. It exists because the same
directions kept being given by hand: "is it case-agnostic?", "did you verify
it?", "watch the usage". Following it makes them unnecessary.

## Standing directions (user, 2026-10-15)

- **Verify, then stop with a plan.** Do the cheap checks yourself -- Homm's text,
  the code, a source probe -- and stop with a plan that says what is verified and
  what is not. Model runs, builds and commits wait for the user's go. Reading,
  searching and small HTTP probes need no go.
- **Case-agnostic in everything** (user, 2026-10-18). Plan, implement, edit and
  update so that every change holds for every company: the nine checks of Rule 5,
  `.agents/rules/01-architectural-principles.md` (Stage 3b below). Every plan row
  carries "Case-agnostic?" with the reason. An item that fails is withdrawn, and
  the plan says so.
- **Factors 1-20 are the focus** (user, 2026-10-25). Candidates, builds and
  measurements aim at the twenty factors. Points 21-30 are mainly judgment calls
  on what the factors found: leave them as they are, and propose nothing for
  them, until the user says otherwise.
- **Make evidence reachable, not static** (user, 2026-10-25; Rule 6). Static
  inputs are a default floor. When a factor's own questions need evidence its
  inputs lack, let the step fetch it through a date-locked tool, or add it as a
  default input when every analysis needs it. Never word a rubric around a gap.
- **The usage guard on every model run** (a case, `run_step.py`, a capture): at
  80% of the 5-hour window stop safely and resume after its reset; stop before the
  weekly reset and at 98% weekly. `scripts/guarded_run.py` does all of it;
  `scripts/usage.py` reads the windows.
- **No subagents unless the user asks.** Work in the main session.
- **Parallel only when cache-safe**: separate processes for different cases or
  different steps; never two processes authoring the same step
  (references/runbook.md).
- **One run at a time from the user's side**: when a run ends, report; the next
  case starts on their word.
- Main branch only; a push needs an explicit go-ahead, every time.
- **The user's data.** Never delete it permanently or empty the Trash, and never
  print a value from `.env`. Only the user enters passwords. `LENS_PLAN.md` is
  theirs and stays out of git.
- **The answer key stays out of the engine**: what Homm says about the six cases,
  in the course or in the Börsenbrief, is never an engine input.
- Memory (16 GB) and the internal disk are tight; a full disk has stopped a
  six-case run. Put large files on the SSD.

## Route the request

| The user says | Mode | Do |
|---|---|---|
| "what's next", "what would you improve" | Propose | Stage 0, then 1-3 for each candidate, then the plan |
| an idea: a step, a source, a model | Verify | Stages 1-3, then the plan |
| "do it", "measure it", "implement it" after a plan | Build / Measure | Stages 4-6 |
| "did you verify ...?", "is that really ...?" | Audit your own claim | Stages 1-3 on the claim; say plainly what was not checked, and correct what was overstated |

## Stage 0 -- find candidates (Propose)

Start from evidence, not from a hunch:

- the latest content comparison, `reports/<CASE>_<date>/homm_content_comparison.md`
  (per step: aligned / partial / divergent, "engine misses", "likely cause");
- a run's coverage section (`data_wanted`: MISSING / UNAVAILABLE);
- the open_* entries in MEMORY.md;
- Homm's analyst questions (`src/router/data/homm_method_spec.json`) that a
  step's inputs cannot answer.

Rank by how many steps and cases a candidate serves and by its cost. Prefer
changing a step's **inputs** to firmer wording: a model does not disregard the
only numbers in front of it (step-alignment, "Check the step's inputs"). For an
evidence gap, ask first whether the step could have fetched it (Rule 6): a tool
that does not exist yet, a tool the step was not given, or a default input that
every analysis needs.

## Stage 1 -- is it Homm's rule? (course-source)

Find the rule in his **method** (course-pdf-34.pdf, the step's section) or his
**theory** chapters, and quote it. The case-study PDFs (course-pdf-36 to 41) are
the held-out test set: what he did in one case is not a rule, however rule-like
it reads. If a case is the only support, drop the idea or label it engineering
judgment and say why it holds for every company.

What this caught on 2026-10-15: the engine's DCF growth rule ("in line with the
previous annual accounts") was quoted from the Lockheed case, while his theory
says forecast 3-5 years and estimate conservatively; an equity-DCF cross-check
exists only in that case; defence-only sources would help Lockheed and no other
case. A source that answers one of his questions for any company is a rule; a
source "because he used it for Lockheed" fits the engine to the case.

## Stage 2 -- does the gap exist, and what is already there?

Find what the engine does now, at file:line. Look for machinery to reuse -- a
reader, a switch, a model built but never wired (the segment-valuation engine,
2026-10-15). When the idea touches a number, trace its path (fabrication-audit).

## Stage 3 -- probe

**A source** (checklist in references/verify.md): free; dated by publication or
vintage, with the date filter actually tested (EDGAR's answered a repeated query
for one series from another date's list, 7 of 12 back to back); covering the six
cases **and** two or three non-case companies; selected by a rule (industry
code, filing content), never a hand-made list of case industries; a failed or
misdirected read is UNAVAILABLE and never cached.

**A model**: reproduce the numbers by hand -- the engine's and Homm's -- before
judging either. His numbers are not targets: his Lockheed DCF headline rests on a
terminal value computed at the wrong rate (memory
finding-homm-lmt-dcf-terminal-value-error). Separate a calculation error from a
skipped step, an input that matches no filing, a judgment call and a label slip.

## Stage 3b -- case-agnostic audit (Rule 5)

Run the nine checks on every idea before it goes into a plan, and again on the
diff before a commit (references/verify.md, section 5, has them with worked
examples). The ones that caught real items on 2026-10-18:

- **The motive.** An idea that exists to move one case is case-fitting, however
  general its mechanism. Making a normalization fire whose docstring reasons
  from one company was withdrawn on this ground.
- **Selection and parity.** A source for one case's industry is out (a reactor
  database for the uranium case). A source for one jurisdiction comes with the
  equivalents for the others (Canadian insider filings with the German and
  Swedish registers).
- **Wording.** His theory's words, not the case's. "Short the qualitatively worse
  company" is a case's phrasing; the theory's is the pair short's "zwei
  Funktionen" (course-pdf-31 p.9).
- **Scope.** The whole rule: his full phase table, not the one late-phase line a
  case needs.
- **No number from his answers.** No window, threshold or band read off what a
  case answered ("about a year").

## The plan -- where the skill stops

One table, one recommendation, then what needs the user's go:

| Idea | Homm's text | Code | Probe | Case-agnostic? | Measured | Cost |
|---|---|---|---|---|---|---|
| short name | quote + PDF/page, or "case only", or "none" | gap at file:line, or "already there" | ok / failed / n.a. | yes / only if ... / no (withdrawn), with the reason | no (or the result) | minutes, model calls |

"Supported by his text, the gap exists, the probe works, case-agnostic" is the
most a plan can claim. An unmeasured idea is never an improvement yet -- the project's own record
says more evidence does not lift alignment by itself (references/measure.md).

## Stage 4 -- build (after the go)

- A step's rubric or inputs: step-rubric. Any data path: fabrication-audit.
- Re-run Stage 3b on the diff. Check model-facing text for a case's words or
  numbers, comments for a case used as the design reason, and selection code for
  a list where a rule belongs. `tests/test_model_text_audit.py` (offline tier)
  fails on a new credit to Homm without a method or theory citation, a case-study
  citation in src/, and a case industry's words; it cannot see a case's sentence
  reworded without them -- read `scripts/audit_model_text.py --since <rev>`
  beside the case sections for that (2026-11-25).
- Every number carries provenance; a gap reads UNAVAILABLE with its reason.
- A design choice gets a switch (like `HOMM_TOP_DOWN_FILING`) so it can be
  measured both ways and left as a measurement tool if it loses.
- Never cut a document a step reads (memory feedback_no_character_caps).
- Offline tests for the logic, a `live`-marked test for the provider, pyright 0.

## Stage 5 -- measure (after the go)

Run the steps the change serves with and without it, on the cases where it
applies, under `guarded_run.py`, and set each beside Homm's section by content
(references/measure.md). Read his section **first**. Replicate on a second case,
from another industry, before changing a default: the filing switch helped one
case and made the other NOT_EVALUABLE. A change found through one case's
deviation is measured on every case it applies to, and on two or three
companies outside the case set, before it becomes a default (Rule 5, check 8).

## Stage 6 -- close

- Offline tier and pyright before every commit; the live suite after any
  behaviour change, once the user agrees (~50 min, test-suite); read every failure.
- Run the tests, read the result, then commit -- never `pytest | tail && git
  commit` (it committed a failing state once: the tail succeeds).
- Commit on main in the CLAUDE.md style; record the finding (gap-memory); push
  only on the user's go.

## Reporting

- Lead with the answer; then verified vs not verified, in those words.
- Reasoning before any number; name the fact each side made decisive; quote him.
- A change that did not help is a result: say so, with the mechanism.
- When an earlier claim of yours turns out overstated, correct it explicitly.
- Write for the user, who reads the outcome, not the commands: plain words,
  numbers with units, no internal jargon without a gloss.

## Files

- references/verify.md -- the text, code, source and model checks in detail
- references/measure.md -- the with/without design, what to read, cost and stability
- references/runbook.md -- commands, switches, the usage guard, parallel runs, worktrees
- scripts/usage.py -- the current 5-hour and weekly utilization
- scripts/guarded_run.py -- run any command under the usage guard
- scripts/snapshot_tree.sh -- a worktree at HEAD plus the uncommitted changes, so that later edits cannot change a running arm; remove it once its results are read (runbook, "Long runs from a worktree")
- scripts/arms.sh -- one step with a switch off and on, on the six cases and three companies outside them
- scripts/pair.py -- one step's two variants side by side for a case
