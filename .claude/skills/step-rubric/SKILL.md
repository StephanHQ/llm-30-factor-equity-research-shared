---
name: step-rubric
description: Edit a step of the 30-step Homm method - its rubric text, measured inputs, or evaluator - without leaking case-study answers or fitting to the test set. Use when changing any src/workflows/{macro,micro,verification}/step_*.py file, src/router/data/homm_method_spec.json, or a step's measured-inputs block.
---

# Changing a method step

## Two files, two different rules

**`src/router/data/homm_method_spec.json` is what actually runs.** It holds each
step's `analyst_questions_de` (and, where his section opens with one,
`context_de`), and `src/router/homm_method.py::build_method_rubric` feeds it to
the model. His grading bands are not in it: the engine grades nothing (user
decision 2026-10-15).

**The step file's docstring is provenance for human readers** and never reaches
the model. It carries the same questions translated into English and names the
course pages (bare file name and page, no path) -- including, in its
`[homm-links]` block, the page of each case study where Homm works the step, so
a reader can set the engine's analysis beside his. It lists none of his scores
(removed 2026-10-15). Everything in a step file is
English -- comments, docstrings and prompt text, Homm quoted in translation
(user decision 2026-10-09); only the JSON keeps his German.

If the two disagree, the JSON is what ran. Change both, and say which one
changed the behaviour.

## THE RULE: rubrics state Homm's rules, never his answers

The six case studies are a **held-out test set**. Text that reaches the
model — the JSON spec, prompt text, the measured-inputs block — must never
contain a case study's score, or a company named as a calibration anchor.

Rewrite the anchor as the rule it encodes:

> ~~"Lockheed 8/10 because military spending is rising"~~
> → "a real, durable industry tailwind counts in the industry's favour even
> when its timing is unknowable"

Homm's own reasoning, cited to his text, no number given away.

**Why this is enforced rather than preferred.** Measured before it was fixed: 20
of 30 step files cited case scores in live rubric text, and the company being
scored saw its own answer in CCJ 6 steps, LMT 5, ATEC 5, SAX 5, M8G 2, OTLY 1.
Any agreement on a contaminated step is uninterpretable. Worse, it induced
**calibration by analogy** — the engine reading the answer key's other rows
instead of the company in front of it: *"mirrors Homm's Cameco-neutral logic"*,
*"closer to Lockheed's 5/10"*, *"between Oatly floor and Cameco neutral"*.
Leave-one-out does not fix that; it leaves the analogy behaviour intact.

Three passes were needed to clear it, because each caught a class the last one
missed: scores written as "N/10", then rules that described a case's exact
profile without naming it, then names in other phrasings. Expect to miss some
on the first read.

Audit your own edit before finishing:

```bash
grep -rniE "lockheed|cameco|oatly|str(ö|oe)er|alphatec|blockescence|\bLMT\b|\bCCJ\b|\bOTLY\b|\bSAX\b|\bATEC\b|\bM8G\b" \
  src/router/data/homm_method_spec.json src/router/prompts.py src/workflows/measured.py
```

## Never fix a step by steering its conclusion toward Homm's

That is fitting to the test set, and it is the one shortcut this project
forbids by name (`.agents/rules/01-architectural-principles.md`, Rule 1). The
legitimate sequence is:

1. Identify the decision rule the step is supposed to apply.
2. Cite it — `freehomes/course-pdf-34.pdf` for the method, the theory chapters
   for the reasoning. A fix that cannot be traced to a course source is a
   shortcut. `course-source` says which PDF holds what and how to quote it.
3. Change the rule.
4. Re-run the cases and compare the analysis with his, by its content
   (see `case-eval` and `step-alignment`).

If the conclusion moves away from Homm's but the reasoning is now correct, that
is a real result. Report it as one. Homm judges the **direction of travel**, not
the measured phase — a correction that made a measured label binding on the
step's conclusion has made things worse before, even though it looked like a
fix.

## Case-agnostic in every edit (Rule 5, user decision 2026-10-18)

Every rubric line, measured input, evaluator branch and comment has to hold for
every company (`.agents/rules/01-architectural-principles.md`, Rule 5; the
checks with worked examples are in `improve-engine/references/verify.md`,
section 5). For a step edit that means:

- **His theory's wording.** Quote the method or theory page. A case's phrase
  ("a qualitatively worse company") or a paraphrase of what he did in a case is
  still the case.
- **The rule's full scope.** If the rule is a table (cycle phases by sector), the
  step gets the whole table, not the row one case needs.
- **No number from his answers.** A band, window or threshold is cited or
  labelled ENGINEERING JUDGMENT. It is never set from what a case answered.
- **Inputs chosen by a rule.** A measured-inputs block draws on the company's own
  data (filing, industry code, jurisdiction, currency), never a list for one
  case's industry.
- **No case as the reason in the code.** A docstring may say where a change was
  measured. It never reasons from one company to justify the rule.

## Constraints on the evaluator itself

- **No grades, no scores** (user decision 2026-10-15), and no hardcoded
  findings, lookup tables or static fallback dictionaries. A step's analysis
  comes from `TickerMarketData`, `FinancialStatementData`, `MacroEconomicData`,
  the filings and the model's reasoning.
- **"Not computable" is a finding** -- when the *company itself* makes the step
  impossible. A gap in *our sources* is different (user decision 2026-09-27):
  not evaluable, and listed in the coverage report -- Homm had that data and we
  do not.
- **Factor 19's Beneish flag is the only red flag in the system** (the course's
  only 200% weight), printed beside the step. Adding another needs a cited
  course source.
- The `computed_inputs` block must contain **no grade** and no grading
  arithmetic (tilts, adjustments, base grades). `src/workflows/measured.py::format_measured_inputs`
  builds it.
- A decision implication must say what to **do**, not restate a grade. The
  `circular` ratio in `step_harness.py quality` measures exactly this; the
  target is 0.00.

## Scope of a step change

Only Factors 1–10 are individually runnable via `scripts/run_step.py`; micro and
verification steps need the completed upstream contexts and go through
`step_harness.py`. Plan the validation cost before starting — a full six-case
capture is 4–12 hours cold.
