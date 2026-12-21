---
name: step-alignment
description: Judge whether one step's analysis reasons the way Homm reasons in his own worked example - same decisive driver, comparable depth. The engine grades nothing, so this content comparison is the only measure. Use when auditing a step against the case studies, after changing a step, or when asking "is this step really implementing his method".
---

# Auditing a step against Homm's own analysis

**The content is the only axis** (user decision 2026-10-15: the engine grades
nothing, and is compared with Homm's own analysis by its content). When steps
still carried numbers, an audit of all 180 (case, step) cells found **70 of
120** scored cells landing Homm's number from a different measurement entirely
-- a matching number was frequently two compensating errors. What this skill
measures: **did the engine decide on the fact Homm decided on, and did it do the
work he did?**

## Get both sides, in this order

**Homm's side first — always before reading the engine's output.** An auditor
who knows the engine's claim finds agreement with it; the adversarial pass in
the last re-audit overturned **29 of 117** checked cells (25%) for exactly this.

The step file's `[homm-links: …]` docstring block names the page of each case
PDF where he works this step (see `course-source`). The case sections are
**3.N for Factors 1–10, 4.N for 11–20, 5.N for Points 21–30** — Factor 6 is
section 3.6 in all six. Read the prose, not the number:

```bash
python scripts/extract_homm_case_text.py       # -> reports/homm_case_text/<CASE>.txt, <CASE>_pages/
```

These PDFs carry **his analysis**, which is the only thing this audit can be
run against (`tests/data/homm_case_studies.json` names the case and its PDF).
Write down, in one sentence per case, the fact he made decisive.

**Then the engine's side.** The prompt carries no bands and no rating
vocabulary, and the step returns analysis only. This is not cosmetic: with the
bands in the prompt the model wrote its premises to defend a grade, and measured
on Factor 6, taking them away is what finally produced his own argument (NATO's
2% floor and allied FMS demand) instead of a restatement of the company's
margin.

| want | do |
|---|---|
| a macro step (Factors 1–10), fresh | `PYTHONPATH=. .venv/bin/python scripts/run_step.py --step "Factor 6"` |
| a micro step or a verification point | `step_harness.py capture` — they need the completed upstream contexts (`run_step.py` refuses them by design) |
| a cheap start, any step | `reports/audit_slices/<CASE>_{macro,micro,points}.txt` — premises, floor and ceiling per step, already captured |

`run_step.py` also writes **the exact prompt the model was sent**. Read it. The
last Factor 1 finding was a prompt defect — the measured cycle phase never
reached the model — and that is invisible in the output alone. The audit slices
are a prior capture: check their vintage before treating them as current.

## Reading the two side by side

```bash
PYTHONPATH=. .venv/bin/python scripts/compare_step_reasoning.py \
    --step "Factor 6" --variant <variant> [--case LMT] [--full]
```

Prints his section against the engine's premises and **no score on either
side** — his own Punktevergabe number is redacted so his reasoning survives
while the number does not.

Under his text it lists **his figures** in that section: the rendered page of
each chart and table, with its caption. **Open them before judging.** About 390
of his charts and tables are images (Factor 1 about 100, Factor 4 about 50,
Factor 2 about 47, Factor 5 about 34, Factor 15 about 33; none in the points),
and the text keeps only their captions. Lockheed's whole DCF model is one image
(p.39). In Ströer's Factor 9 the text gives one figure (euro-area debt at 80%
against the 60% limit), while his German government debt, household credit and
euro-area debt series are charts. Until 2026-11-01 this tool showed only the
captions.

## Measure with repeats, not one run

A step's conclusion is not reproducible enough for a single run to be a
measurement, and the step cache hides this: it keys on a hash of the exact
prompt, so repeating an unchanged run replays from disk and comes back
byte-identical. Force real calls:

```bash
HOMM_LLM_STEP_CACHE=0 PYTHONPATH=. .venv/bin/python scripts/run_step.py --step "Factor 6"
```

Measured on Factor 6 over three to four samples of identical code: **LMT, CCJ,
M8G and ATEC are stable; SAX and OTLY flip** (2:1 and 1:2). So a single run is
evidence for four of the six and not for the other two — treat a lone SAX or
OTLY movement as noise until a majority of three says otherwise. Before this was
measured, several confident attributions of a flip to a specific change turned
out to be unsupported, in both directions.

Budget for failures: on that run **6 of 18 case-runs failed outright** — a Step 1
`QualitativeLayerFailed`, CLI `ConnectionRefused` retries, and one 6,890-second
prerequisite stall. A missing case in a variant file is usually that, not a
finding.

## Check the step's inputs before its output

Factor 6's real defect was structural, and it is worth checking for in any step
that keeps drifting: **does the leading measured input answer the question the
step asks?** Factor 6 asked what the INDUSTRY's success factors are and handed
the model the company's own gross-margin percentile. The one case whose input
was an industry quantity (spot against industry cash cost) is the one that never
drifted; the other five went to the company every time, however the rubric was
worded. A model will not disregard the only numbers in front of it, so the fix
is different numbers rather than firmer instructions.

Known candidates from the same audit, unfixed: **Factor 13** asks Porter's five
forces and measures three margins; **Point 22** asks how probable the thesis is
and measures how large the payoff would be; **Factor 16** asks for a discrete
catalyst and leads with cash runway.

## How to report this

Report the reasoning verdict first, name the fact each side made decisive, and
quote him. There is no score to report. Two habits to avoid, both of which
happened when there was one:

- Do not present a form ratio as the result of a reasoning change. Form and
  judgment move independently — a rebuild once took grounding from 0 to 0.66
  and templating to 1.00 while alignment went 21/120 → 20/120.
- Do not narrate a matching conclusion as evidence. A Factor 6 change once moved
  M8G to his exact number on an argument that was still wrong.

Say plainly when a change did not work. A negative result with the mechanism
named is worth more than an improved headline.

## The judgement

What a cell finds ("engine misses X", "his driver is Y") is evidence for where
to look in his method and theory. It is never a fix to copy into the step: a
case's driver, phrase or figure stays out of every rubric and input (Rule 5,
`.agents/rules/01-architectural-principles.md`).

One axis per cell, the reasoning: **aligned / partial / divergent**. Then,
deliberately:

- **"The engine's evidence is stronger than Homm's" does not count as aligned.**
  21 of 120 cells were judged exactly that, and enforcing the distinction is
  what keeps the audit honest — being better is a different claim from being
  faithful, and only one of them is what was asked.
- **Same rule, opposite classification is the most common real defect.** On LMT
  Factor 1 the engine called the market "unambiguously in a late-expansion/Boom
  phase per Homm's own analytical framework" and used the Boom band (5–6) to
  rule 7–8 out; Homm's text calls the same date *"ein mittlerer expansiver
  Zyklus"* and his own band awards Expansion 7–10. The engine had the rule and
  misapplied it. Check the classification before anything else.
- **Depth is judged against his section, not in the abstract.** He works two to
  three pages per step: named programmes, named competitors, a specific
  cross-sector hedge, a number he modelled himself. Five premises of correctly
  cited macro aggregates are not the same work.

Re-run at scale: the shape that worked is one auditor plus one adversarial
verifier per (case, block), the **verifier overruling the auditor**, and
verifiers deriving Homm's driver before seeing the claim.

## Do not confuse the quality ratios with this

`step_harness.py quality` reports `template`, `circular`, `grounded`,
`llm_authored`. Those measure **form**, and form and judgment moved
independently: the 2026-09-06 rebuild took grounding from 0 to 0.54–0.66 on SEC
filers, the template ratio to 1.00, circular implications to 0.00 and all 30
steps to model-authored — while reasoning alignment went **21/120 → 20/120.
Flat.** Never report a quality-ratio improvement as an alignment improvement.

## The measured baseline

Compare against these rather than re-deriving them:

| | |
|---|---|
| reasoning aligned | **20/120** (2026-09-06), 21/120 (2026-08-31) |
| partial / divergent | 52 / 48 |
| Points 21–30 aligned | 8/60, up from 0/60 |
| best step | **Factor 5**, 4/6 — it reads Homm's own bands off real point-in-time series. Do not "fix" it toward more variance |
| worst | **F15 and F18: 0 aligned, 6 divergent each**; F16, F19, F7 at 0–1 |

## Traps that have wasted a whole audit

- **M8G and OTLY read essentially their whole micro block from
  `HISTORICAL_PRESETS`** — neither can validate micro analysis quality until a
  preset-free run exists.
- **German tickers ground at 0.08–0.12 against 0.54–0.66 for SEC filers**
  because they file no 10-K. That is data coverage, not method quality.
- **A divergence is often an engineering gap, not calibration.** Factor 15 is
  0/6 aligned, but wiring in the DCF the pipeline already builds was measured and
  returns $861/share against LMT's $339 and $0.00 for ATEC — it would make the
  step worse. Factor 18 is 0/6 because the hedge search is same-sector by
  contract while Homm names a cross-sector paired long. Say which kind of gap
  you found.
- **Never close a gap by steering the conclusion toward Homm's** — see
  `step-rubric`. Fix the rule or the source, cite it (`course-source`), then
  re-run the cases and compare again.
