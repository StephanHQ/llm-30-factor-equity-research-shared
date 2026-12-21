# Where the engine stands -- 2026-10-25

This folder holds everything from phase 4 for you to inspect later:
- the six case runs on the new defaults;
- the engine's analysis and Homm's own analysis, laid out the same way so you can read them side by side;
- the step-by-step comparisons with Homm, and why the engine deviates;
- what is still outstanding.

CenterPoint (CNP), the second company outside the case set, finished at 13:17 and is included. No new run was
started after it.

## 1. In one paragraph

On the five cases that can be compared, the engine agrees with Homm on most factors and parts from him on the
points:
- 53 of 100 factor readings are aligned and 5 are divergent. Only 7 of 50 point readings are aligned, and 25
  are divergent.
- On the company it reaches his verdict in his three shorts (Ströer, Oatly, Alphatec). In his two longs
  (Lockheed, Cameco) it reaches the opposite: no margin of safety.
- On the position it never reaches his conviction. All five end at a small position or none, and so do the two
  companies outside the cases run so far (Las Vegas Sands, CenterPoint).
- Verve (M8G) cannot be compared yet. The case was analysed at the wrong date; the fix is committed (317178a)
  and the run at Homm's date is outstanding.
- Three engine defects found while measuring are fixed in commits pushed on 2026-10-25, not yet measured:
  - Factor 8 read US wages for every company;
  - a failed SEC read silently took the previous year's annual report;
  - a price after a later split carried no label.

## 2. Current performance

### The five comparable cases

The comparison is by content, step by step: Homm's section read first, then the engine's step. One reader
(Claude), with no adversarial second reader. In earlier audits a second reader overturned about one call in
four, so treat the counts as indicative.

| Case (date) | Homm | The engine's bottom line | Aligned | Partial | Divergent |
|---|---|---|---|---|---|
| Lockheed (2021-02-11) | long, a cheap quality cyclical | no margin of safety; neutral or below-normal weight | 9 | 12 | 9 |
| Cameco (2019-12-01) | long, a commodity hedge | rejects the long; at most an option-sized position | 12 | 11 | 7 |
| Ströer (2019-05-28) | core short, a value destroyer | a small valuation short; "do not buy" rather than an open short | 10 | 14 | 6 |
| Oatly (2021-08-21) | short, a value destroyer | a starter short of at most 2.5% of NAV | 15 | 11 | 3 (+1 not judged) |
| Alphatec (2021-10-20) | short, valuation / value destroyer | a short "admissible", but fails 3:1 at the price: token or none | 14 | 11 | 5 |
| Verve (M8G) | long, an optionality (2018-06-09) | **not compared: the run is dated 2021-09-17** | -- | -- | -- |
| **All five** | | | **60** | **59** | **30** |

| Block | Aligned | Partial | Divergent |
|---|---|---|---|
| Factors 1-10 (macro) | 27 | 21 | 2 |
| Factors 11-20 (company) | 26 | 21 | 3 |
| Points 21-30 (verification) | 7 | 17 | 25 (+1 not judged) |

Against the run before phase 4, only Lockheed and Cameco were compared the same way before (the carry-forward
runs of 2026-10-18):
- Lockheed moved from 8 / 14 / 8 to 9 / 12 / 9.
- Cameco moved from 10 / 13 / 7 to 12 / 11 / 7.

What moved and why is in `comparisons/LMT_comparison.md` and `CCJ_comparison.md`.

### The runs themselves

| Run | Status | Minutes | Model calls | Step states | The independent check on Factors 1-20 (after up to two re-asks) |
|---|---|---|---|---|---|
| Lockheed | COMPLETE | 32 | 12 (+76 replayed from the step cache) | 30 evaluated | 12 flagged, 5 resolved, 3 passed |
| Cameco | COMPLETE | 73 | 31 (+59 replayed) | 30 evaluated | 12 flagged, 6 resolved, 2 passed |
| Verve (2021-09-17, wrong date) | COMPLETE | 210 | 94 | 30 evaluated | 15 flagged, 5 resolved |
| Ströer | COMPLETE | 231 | 92 | 30 evaluated | 18 flagged, 1 resolved, 1 passed |
| Oatly | COMPLETE | 164 | 94 | 29 evaluated, 1 not computable (F14, PEG of a loss-maker) | 12 flagged, 8 resolved |
| Alphatec | COMPLETE | 173 | 90 | 29 evaluated, 1 not computable (F14) | 12 flagged, 6 resolved, 2 passed |
| Las Vegas Sands (outside) | COMPLETE | 179 | 92 | 29 evaluated, 1 not computable (F14) | 13 flagged, 6 resolved, 1 passed |
| CenterPoint (outside) | COMPLETE | 189 wall-clock: the usage guard paused it at the 5-hour limit, the resumed run took 105 | 44 after the resume (+42 answered before the pause, replayed) | 30 evaluated | 13 flagged, 3 resolved, 4 passed |

There were no INCOMPLETE or NOT_EVALUABLE steps in any run.

The check leaves 12 to 18 of the 20 factor analyses FLAGGED in every run. That means a figure or a
contradiction it still objects to after the second ask. Nobody has yet read these flags systematically (section 4).

### Each step, each case

`--` = not compared (Verve's run is at the wrong date). The last column names the main reason where the engine
parts from Homm, from the comparisons and the cause analysis.

| Step | LMT | CCJ | M8G | SAX | OTLY | ATEC | a / p / d (of 5) | Where it parts from Homm |
|---|---|---|---|---|---|---|---|---|
| F1 market environment | partial | partial | -- | aligned | aligned | aligned | 3 / 2 / 0 | reads his rotation table now; for Cameco it overrides "commodities lifted late-cycle" with the measured flows |
| F2 demographics | aligned | partial | -- | partial | aligned | partial | 2 / 3 / 0 | his demand view differs in degree (uranium +3-4% a year; outdoor advertising saturated) |
| F3 money flows | **divergent** | aligned | -- | partial | aligned | aligned | 3 / 1 / 1 | Lockheed: the fund's flow is 134 days old (N-PORT lag) where he ranks the industry 8th of 75; Ströer: no flows for European funds |
| F4 core correlations | aligned | aligned | -- | partial | aligned | partial | 3 / 2 / 0 | the comparison fund is a proxy (Ströer: a telecoms ETF) |
| F5 band ranges | aligned | aligned | -- | aligned | aligned | aligned | 5 / 0 / 0 | -- |
| F6 core success factors | aligned | aligned | -- | **divergent** | partial | partial | 2 / 2 / 1 | Ströer: the industry as management tells it ("structurally growing") where he reads it as losing to the internet |
| F7 top-down CRV | aligned | partial | -- | aligned | partial | partial | 2 / 3 / 0 | his market forecast (a correction, a recession) against the engine's measured probabilities |
| F8 macro trend | aligned | aligned | -- | partial | aligned | aligned | 4 / 1 / 0 | Ströer: the only wage reading was the US employment cost index (fixed in b7c42d8, not yet measured) |
| F9 government | partial | partial | -- | partial | partial | partial | 0 / 5 / 0 | the engine weighs the state's role in the industry more (Lockheed "the whole market", Alphatec "high involvement") where he sees regulation as a minor or a risk-only factor |
| F10 ESG / ideology | partial | aligned | -- | aligned | partial | aligned | 3 / 2 / 0 | -- |
| F11 peer valuation | partial | aligned | -- | aligned | aligned | aligned | 4 / 1 / 0 | -- |
| F12 value creator | aligned | partial | -- | partial | aligned | aligned | 3 / 2 / 0 | business quality measured differently (Ströer: the filing's ROCE against his ROIC about equal to WACC) |
| F13 pricing power | **divergent** | aligned | -- | aligned | aligned | aligned | 4 / 0 / 1 | Lockheed: one government buyer pricing at cost read as maximal buyer power; he calls it "surprisingly low" |
| F14 PEG | aligned | partial | -- | aligned | aligned | aligned | 4 / 1 / 0 | -- |
| F15 NPV / SOTP | **divergent** | **divergent** | -- | aligned | aligned | aligned | 3 / 0 / 2 | the longs: no margin of safety against his +69% / +112%. Both his DCFs contain an error; consistent, his models give -7% and -12% to -18%, and the engine's central values sit lower still |
| F16 catalyst | partial | partial | -- | partial | aligned | partial | 1 / 4 / 0 | the engine names dated filings and events; he names the macro trigger (a recession, the uranium price, a policy turn) |
| F17 own the whole company | partial | aligned | -- | partial | aligned | aligned | 3 / 2 / 0 | follows F15 and F12 |
| F18 hedging | partial | partial | -- | partial | partial | partial | 0 / 5 / 0 | the engine requires a measured correlation of 0.6; he pairs by fundamental contrast and accepts low correlation |
| F19 insiders, accounting | partial | partial | -- | partial | partial | aligned | 1 / 4 / 0 | insider registers missing outside SEC (Canada's SEDI refuses access; BaFin keeps 12 months); his red flags come from outside the filing |
| F20 margins | partial | aligned | -- | partial | aligned | aligned | 3 / 2 / 0 | -- |
| P21 CRV | **divergent** | **divergent** | -- | partial | not judged | **divergent** | 0 / 1 / 3 | 3:1 fails: on valuation in the longs, on conviction in the shorts (stops at the stock's volatility, positions shrunk for missing market data) |
| P22 probability | **divergent** | **divergent** | -- | **divergent** | partial | **divergent** | 0 / 1 / 4 | 20-50% against his 60-65% |
| P23 Greenblatt | partial | aligned | -- | partial | aligned | aligned | 3 / 2 / 0 | -- |
| P24 time frame | **divergent** | partial | -- | aligned | partial | partial | 1 / 3 / 1 | Lockheed: a long-horizon holding where he plans about a year |
| P25 the paradox | **divergent** | **divergent** | -- | **divergent** | **divergent** | partial | 0 / 1 / 4 | follows the chain above: "good company, bad long" or the question left open, where he answers "good company, good long" or "bad company, good short" |
| P26 priced in | **divergent** | **divergent** | -- | aligned | partial | partial | 1 / 2 / 2 | the longs: the price holds more than the thesis (follows F15) |
| P27 biases | partial | **divergent** | -- | **divergent** | **divergent** | **divergent** | 0 / 1 / 4 | by design: the engine audits its own framing as his S4.3.7 asks; he attests to himself that no bias entered |
| P28 alpha | aligned | **divergent** | -- | **divergent** | partial | **divergent** | 1 / 1 / 3 | follows P21-P22 |
| P29 information edge | **divergent** | aligned | -- | **divergent** | **divergent** | **divergent** | 1 / 0 / 4 | his own research (military experts, competitor price checks, supermarket checks and a blind tasting, industry experts); the engine never has an edge |
| P30 portfolio | partial | partial | -- | partial | partial | partial | 0 / 5 / 0 | always a small satellite of 1-2.5%, or none, where he takes a model-portfolio position |

The ranked causes are in `comparisons/cause_analysis.md`:
1. the points' chain of conviction (14 divergent steps);
2. two structural differences: P27 by design, P29 his proprietary research (8);
3. data and sources;
4. judgment against his rules;
5. the hedge rule;
6. evidence the engine has and his text does not.

### The two point switches (measured on top, one answer per arm)

| Switch | Effect | Recommendation |
|---|---|---|
| `HOMM_CATEGORY_CONDITIONS` (Point 24) | No alignment change in six cases. A usable row of his category table reached 2 of 6 cases, both with a questionable category (Lockheed and Cameco classified TURNAROUND) | keep it **off** until the category classifier is looked at (finding H) |
| `HOMM_SCENARIO_RANGE` (Factor 17 and the points) | Alphatec's P25 moved toward him ("a bad company priced as a great one ... its risk is timing"). Lockheed softened in tone, with a principled stop on the bear scenario. Nothing moved away. The Cameco arm was spoiled (finding G) | **undecided**, so far weakly positive; decide after the outstanding arms (section 5) |

## 3. Fixed and pushed, not yet measured

The four commits below were made in a side worktree (`/Volumes/ATM_project/AI_Stock_Analyst/wt_fixes`), so the
running CenterPoint process did not see its source files change under it. They were pushed to GitHub's main on
2026-10-25 together with this folder; the local main followed when CenterPoint ended. Before each commit, the
offline test tier and pyright (0 errors) ran on that commit's own tree. The live suite has not been run on them.

| Commit | What it changes | Measured? |
|---|---|---|
| b7c42d8 | Factor 8 reads the wage term for the **listing's** country: OECD hourly earnings in German manufacturing for a German listing (as published: +2.31% on 2018-06-09, +2.94% on 2019-05-28; the US series read +2.79% on 2019-05-28); the policy-rate label names the series used | no |
| f138f24 | The SEC reader takes the newest annual report or none: a failed read retries once, then reads UNAVAILABLE with the reason; it never falls back to an older report, an amendment or a prospectus. Of the phase-4 runs, only the Cameco scenario arm hit it (no other phase-4 run log shows a failed SEC read) | no |
| 26eb26a | A dated price after a later split is labelled with its share basis. Example: Oatly's USD 312.60 is on the basis after the 1:20 reverse split of 2025; USD 15.63 on the date's own basis. The label is in the dossier and in Factor 15 | no |
| 317178a | Verve's case moves to Homm's own entry date: BCK:XETR at 2018-06-09, under the symbol it traded as then (BCK -> M8G on 2019-06-17 -> VRV on 2025-05-12). The case file, CLAUDE.md, the README and the tests are updated | no (the run is outstanding) |

## 4. What needs evaluation once the runs are in

1. **Verve at Homm's date.** Run BCK:XETR at 2018-06-09 fresh. Then write its comparison: his side is
   ready (`side_by_side/M8G_homm.md`, not part of the public copy). The 2021 run in this folder is not comparable.
2. **The three fixes, in effect:**
   - Factor 8 on Ströer (and on Verve 2018): does the step now set German wages against German prices,
     and does its reading move?
   - The share-basis label on Oatly: do F11, F15, P21 and P23 no longer have to reconcile USD 312.60
     themselves?
   - The SEC fix: the Cameco scenario arm re-run on the right 40-F.
3. **`HOMM_SCENARIO_RANGE`:** decide the default after the Cameco arm and the outside companies' arms.
4. **Does the pattern hold outside the cases?** So far, yes:
   - Las Vegas Sands ends at "at most a small, stop-protected contrarian trade", a 1-2% starter weight
     that fails 3:1.
   - CenterPoint ends at fair value with no margin of safety (+2.5% to its P/E-band value): "neither
     direction reaches Homm's 3:1", at most a 1-2% satellite short.
   - Public Storage (outstanding) is the third. If it ends the same way, "never a full position" is a
     property of the engine rather than of the cases.
5. **The check's flags.** 12-18 of 20 factor analyses per run stay FLAGGED. Read a sample and sort the
   flags: a figure not in the inputs, unlike compared with unlike, a contradiction, or a spurious flag. If
   most flags are spurious, the check is noise. If most are real, the factors carry errors into the points.
6. **Candidates for the next round.** Each one needs his text first, Rule 5, and a measurement beyond the
   cases:
   - C: how the points treat missing market data (borrow, implied volatility, short interest). Every point
     shrinks the position for the same missing inputs.
   - D: the hedge of a short thesis. What do course-pdf-31 and -33 say the counter-position must do?
   - H: the category classifier. Why does Turnaround win for Lockheed?
   - The DCF assumptions for the longs (open item, memory open_dcf_rules_vs_homm_theory).
7. **An observation, not yet a finding.** Step 1 classifies Las Vegas Sands, a casino operator,
   COMMODITY_CYCLICAL. That may be the same weakness as H in the Step 1 archetype classifier. Look at it
   with H.

## 5. Runs outstanding

Measured cost in this session:
- A cold full run takes 2.5-4 hours and about 4-6% of the weekly usage window.
- An arm that re-asks only Factor 17 and the points takes under an hour and about 1%.

Usage at 13:25 today: 5-hour window 47% (resets 16:30), weekly 69% (resets Thu 2026-10-29 10:00). The usage
guard stops a run at 80% of the 5-hour window and at 98% weekly.

| Run | Why | Needs | Cost (estimate) |
|---|---|---|---|
| PSA:XNYS 2021-06-30 | outside company 3 of 3 | your go | ~3 h, ~5% weekly |
| BCK:XETR 2018-06-09 (Verve at his date) | the case moved (317178a) | your go | ~3.5 h, ~5% weekly |
| CCJ with `HOMM_SCENARIO_RANGE=1` | the arm read the FY2017 40-F after a timeout | your go | under 1 h, ~1% |
| LVS, CNP, PSA with `HOMM_SCENARIO_RANGE=1` | the switch beyond the cases; only where Factor 15 ran its DCF tool | PSA's base run, your go | under 1 h each, ~1% each |
| Factor 8 old / new arms (`scripts/run_step.py`, Ströer, later Verve) | measure b7c42d8 | your go | minutes |
| Oatly and Ströer full runs on the fixes | see the share-basis label and the wage term in a full run | your go | ~3 h and ~5% weekly each (the changed dossier re-asks most steps) |
| The live test suite | the four pushed commits have not had it | your go | ~50 min |

Everything listed fits in this week's remaining window, run one at a time. Nothing starts without your word.

## 6. Decisions waiting for you

1. **The live suite** on the four pushed commits. (Pushed on 2026-10-25 on your go: the commits and this
   folder are on GitHub's main, and the local main matches it.)
2. **Factor 8: the listing's country or the company's domicile?** It is built by the listing's country, the
   rule the rest of the macro snapshot uses. A company listed abroad (an ADR, a cross-listing) therefore reads
   the wages of the exchange's country, not its own.
3. **Which outstanding runs, in which order** (section 5).
4. **The next round's candidates** (section 4, item 6): which to verify first against his text.

## 7. What is in this folder

| Path | What |
|---|---|
| `STATUS.md` | this file |
| `side_by_side/<CASE>_engine.md` | the engine's analysis of each case, step by step: Homm's question, the conclusion, the evidence, the sources, what it lacked. Generated from each run's `report_data.json` |
| `side_by_side/<CASE>_homm.md` (not part of the public copy: Homm's course material) | Homm's own analysis of the same case in the same layout: his conclusion, the evidence and figures he uses, his sources (his "Quelle" lines), translated and condensed; his scores left out. Lines marked "Note (not his)" are ours. Both files use the same headings (`### Factor N -- his section x.y`), so they scroll together side by side. The M8G pair does not match: different dates |
| `comparisons/<CASE>_comparison.md` | the step-by-step content comparison of each case, with the causes |
| `comparisons/cause_analysis.md` | the five cases together: the ranked causes, the candidates, the switch measurements, findings F, G and H |
| `engine_runs/<bundle>/` | the six phase-4 run bundles: `full_report.md`, the PDF, `report_data.json`, `run_manifest.json`, charts |
| `outside_companies/LVS_2021-06-30/` | Las Vegas Sands, the first company outside the cases: its bundle, plus `LVS_engine.md` in the same layout (no Homm report exists for it) |
| `outside_companies/CNP_2021-06-30/` | CenterPoint, the second: its bundle, plus `CNP_engine.md` in the same layout |

On GitHub each run bundle leaves out its LaTeX build files and its spreadsheet; the local copy has them.
The running log of the whole phase is `LENS_PLAN.md` in the repository root (sections 15-17, not committed).
Homm's extracted case texts are in `reports/homm_case_text/`.
