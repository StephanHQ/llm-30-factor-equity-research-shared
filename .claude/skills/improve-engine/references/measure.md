# Measuring a change on the case studies

Only after the user's go: every run here spends model calls. Run each under
`scripts/guarded_run.py` (the usage guard).

## Why measure at all

The project's record says a better-looking input does not lift the analysis by
itself:

- The 2026-09-06 rebuild took citation grounding from 0 to 0.66 and every step to
  model-authored, while reasoning alignment with Homm went 21 -> 20 of 120.
- The filing experiment (2026-10-15): withholding the annual report from
  Factors 1-10 pulled Lockheed's Factor 1 back to the economy (1 of 5 premises
  about the company, against 4 of 5 with it) -- and made Cameco's Factor 3
  NOT_EVALUABLE and cost its Factor 6 the supply-side argument Homm's rests on,
  because for Cameco the filing was the only uranium-market source. One case
  alone would have switched the default the wrong way.

## The design

1. **A switch, not a branch.** Put the change behind an environment variable
   (pattern: `HOMM_TOP_DOWN_FILING`, `_step_kit.top_down_filing()`), default to
   the current behaviour, so one commit runs both arms.
2. **The steps it serves, the cases it applies to.** Factors 1-20 run alone with
   `scripts/run_step.py` (the micro steps since `d379758`); the points need the
   upstream contexts -- `scripts/step_harness.py capture --only CASE`, or a full
   `main.py` run.
3. **Name the outputs per arm and per case.** `run_step.py` rewrites
   `reports/harness/<variant>.json` from scratch, so a second case under the same
   variant name erases the first: use `<step>_<arm>_<case>`
   (e.g. `factor6_nofiling_ccj`).
4. **Two cases from different industries** for a first read; a third when they
   disagree. Before a default changes: every case the change applies to, plus
   two or three companies outside the case set (Rule 5, check 8). A change found
   through one case's deviation is never judged on that case alone.
5. **Repeats where conclusions flip.** The step cache replays an unchanged prompt
   byte for byte; `HOMM_LLM_STEP_CACHE=0` forces fresh calls. Measured on Factor
   6: LMT, CCJ, M8G and ATEC are stable from run to run, SAX and OTLY flip -- a
   lone SAX or OTLY movement is noise until two of three runs agree.

## What to read, in this order

1. **Homm's section first** (his case PDF, the step's page from the step file's
   `[homm-links]` block): write down, in one sentence, the fact he made decisive.
2. **Each arm beside it**: `scripts/compare_step_reasoning.py --step "Factor N"
   --variant <variant> --case <CASE>`, or `scripts/pair.py` for the two arms
   side by side. Open the figure pages it lists under his text: his charts and
   tables are images, and the text has only their captions.
3. For each arm, note:
   - the step's state (EVALUATED / NOT_COMPUTABLE / NOT_EVALUABLE / INCOMPLETE);
   - what each premise is about -- the economy, the industry, the company -- and
     where its facts came from (the filing, a measured series, the model's own
     knowledge);
   - whether it reaches his decisive fact, or the rule behind it;
   - the independent check's status (PASSED / FLAGGED) and what it found -- more
     claims give the check more to catch, so FLAGGED is not by itself worse;
   - verbatim quotes and citations.
4. **Judge by content** (step-alignment): aligned / partial / divergent, per
   case, with the reason. "The engine's evidence is stronger than his" is not
   "aligned".

## Deciding

Keep a change when it moves steps toward **his question and his kind of
argument** on more than one case, without pulling a step off its question or
making it unanswerable. Report movements away from Homm as fully as movements
toward him. A rule that is his and holds for every company stays even where it
moves one case away (Rule 5). When it helps one case and hurts another, keep the
switch, leave the default, and say what the cases show about the cause (for the
filing: the top-down steps need industry sources other than the company's own
report).

## Cost and time (2026-10-15, opus at xhigh)

| Run | Time |
|---|---|
| One macro step, one case (`run_step.py`, prerequisites included) | 3-8 min |
| Six arms (3 steps x 2 arms) on one case | 30-40 min |
| One full case (`main.py`), cold | 1.5-3 h |
| Six cases, whole capture, cold | 4-12 h |
| A cache-warm rerun of anything | minutes |
| The live test suite | 30-50 min |

A redo after a FLAGGED check can double a step's time.
