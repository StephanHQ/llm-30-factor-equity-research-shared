# Non-Negotiable System Architecture & Analysis Rules

## Rule 1: No Hardcoded Shortcuts or Artificial Benchmarks
- **STRICT PROHIBITION ON SHORTCUT FIXES**: The agent must NEVER hardcode a step's findings or conclusions into lookup tables, static fallback dictionaries, or dummy return objects to make the engine read like a historical case study.
- **DYNAMIC ANALYSIS**: All 30 steps are analysed from the underlying financial metrics (`TickerMarketData`, `FinancialStatementData`, `MacroEconomicData`), the filings, mathematical formulas, and LLM reasoning.
- **NATURAL DIFFERENCES ACCEPTED**: Differences between the engine's analysis and Homm's own case studies are authentic and expected. Close a gap by fixing the rule or the source (cite the course), never by steering a step toward his conclusion.

## Rule 2: Strict Object Schemas & No Unconstrained Free Text
- **STRUCTURED OBJECT PIPELINE**: Factor evaluation objects (`FactorEvaluationObject`) must use strictly typed Pydantic sub-objects (`GroundingObject`, `StrictDateObject`, `StrictNumberObject`, `StrictCalculationObject`, `StrictThoughtsObject`).
- **NO FREE TEXT FALLBACKS**: Verification points (Points 21–30) and factor premises must remain structured objects adhering to strict enums and Pydantic constraints.

## Rule 3: The Analysis Alone, the Red Flag & Forensic Accounting
- **NO GRADING** (user decision 2026-10-15). The engine's product is the analysis, and it is compared with Homm's own analysis by its CONTENT, step by step -- never by a grade. There are no numeric scores, weights, subtotals or 0-200 totals (gone 2026-09-27), no step grades or verdicts in words, no overall verdict, and no backtest. No prompt carries any rating language, and no step reads another step's grade.
- **EARNINGS MANIPULATION RED FLAG**: a Beneish M-Score in the manipulator zone evaluated under Factor 19 (trigger: $M > -2.22$) raises `is_red_flag_triggered`, a finding the report prints beside the step. It was the course's only 200% weight -- the only non-1.0 weight anywhere in its material. Implemented at `src/workflows/micro/step_19_insider_transparency.py::evaluate_factor_19_insider_transparency`. (Until 2026-10-15 it vetoed a LONG overall verdict.)
- **FACTOR 12 CARRIES NO RED FLAG** (corrected 2026-09-01). An audit of every weight cell in the course's own 6-case-study workbook found the only non-1.0 weight is the Factor 19 Beneish flag, and course-pdf-34 p.21 maps CFROI-vs-WACC to a plain high / neutral / low band. A negative spread is a finding like any other.
- **NO NEW RED FLAGS** without a cited course source.
- **A STEP THAT CANNOT BE ANSWERED SAYS WHY** (user decision 2026-09-27 (b)). NOT_EVALUABLE -- this engine's sources lack the inputs -- is listed in the run's coverage report; it is a gap, never a finding. NOT_COMPUTABLE -- the company's own figures make the measure impossible -- is a finding about the company. A step the model cannot author after one retry is INCOMPLETE, and so is the run.

## Rule 4: Verification & Audit Trace Integrity
- **SHA-256 CITATION HASHING**: Grounded quotes must contain verbatim text matching source documents with valid SHA-256 hashes.
- **AST MATHEMATICAL VERIFICATION**: Algebraic formulas in `StrictCalculationObject` must pass AST evaluation and tolerance checks.

## Rule 5: Case-agnostic by Construction (user decision 2026-10-18)
- **EVERYTHING STAYS CASE-AGNOSTIC.** Plan, implement, edit and update everything so that it stays case-agnostic: code, rubrics, prompts, data sources, defaults, reports, docs, skills and memory. The six case studies are a held-out test set. A change is justified by Homm's method or theory, or by correctness, and it must hold for every company. Run these nine checks before proposing, building or committing:
  1. **Source of the rule.** Homm's method (`course-pdf-34.pdf`) or his theory chapters, quoted with the page. Never a case study's reasoning, wording, figures or examples. If only a case supports it, drop it, or label it ENGINEERING JUDGMENT and say why it holds for every company.
  2. **The rule's full scope.** Build the whole rule (every phase, every sector, every jurisdiction), not the slice a case needs. A deviation in a case shows where to look. It never sets what to build.
  3. **His theory's wording, not the case's.** A case's phrase, company, figure, conclusion or date never reaches a prompt, a rubric or a measured-inputs block. A paraphrase of what he did in a case is still the case.
  4. **No number read off his answers.** A threshold, window, weight or band is course-cited or labelled engineering judgment. It is never set from what a case answered.
  5. **Selected by a rule.** Sources, peers, series, windows and lists are chosen from the company's own data (its filing, industry code, jurisdiction, currency). Never a hand-made list, and never a source for one case's industry. A source that serves one case comes with its equivalents for the others (a Canadian insider register with the German and Swedish ones), or it does not come.
  6. **The motive.** A change that exists to move one case is case-fitting, however general its mechanism. Code written around a case, such as a docstring that reasons from one company, is a warning sign, not a precedent.
  7. **No case as a design anchor.** Comments, docstrings and docs may record where a change was measured. They never justify a rule by a case.
  8. **Measured beyond the case that prompted it.** Measure every case the change applies to, plus two or three companies outside the case set, before the change becomes a default. Report movements away from Homm like movements toward him.
  9. **Audited in every plan.** A plan carries a "Case-agnostic?" column with the reason. An item that fails is withdrawn, and the plan says so.

## Rule 6: A Step Gets the Evidence Its Question Needs (user decision 2026-10-25)
- **STATIC INPUTS ARE THE FLOOR, NOT THE CEILING.** Every factor starts from a prepared default set of inputs (its dossier). When its own analyst questions (`course-pdf-34.pdf`, the step's section) need evidence the dossier lacks, the step must be able to go and get it, through date-locked tools, instead of reasoning around the gap or concluding without it. A gap a step could have closed from a reachable source is the engine's defect, not a finding about the company.
- **EVERY FETCH KEEPS THE OTHER RULES.** A tool returns only what was public on the analysis date: the vintage of that day where the source keeps vintages; otherwise only figures whose period had ended by the date (the engine's period-end rule on today's file), labelled as such (Rule 1; CLAUDE.md, "as published"). A tool is open to every company under the same rule (Rule 5): it never takes a case's name or a hand-made list, and it never reads the open web, whose pages carry no date and so leak the future. Every call and its whole result is logged, cached with the answer, read by the independent check, and quotable under its own document and date. A failed or empty fetch reads UNAVAILABLE with its reason and is never cached as data.
- **A RECURRING NEED BECOMES A DEFAULT; A PARTICULAR NEED STAYS A FETCH.** What every analysis of a step needs belongs in its default inputs. What only some companies need is reached through a tool. Either way, the fix for missing evidence is to make it reachable, never to word the rubric around its absence.
- **SCOPE.** Built for Factors 1-20 first: the factors are the focus, and Points 21-30 are mainly judgment calls on what the factors found (user decision 2026-10-25).
