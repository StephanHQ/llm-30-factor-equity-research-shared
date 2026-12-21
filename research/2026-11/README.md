# November 2026 research handoff

The November 24–25 audit compares earlier runs with Homm's worked cases. The November 26 capture measures a newer implementation under a specific Step 1 evidence setting. The two sets answer different questions.

## November 24–25 audit

Two readers independently compared Factors 1–20 across six cases and an adjudicator resolved differences. Lockheed and Ströer received full adjudication. The other cases used full adjudication where readers disagreed and checked the decisive evidence and claimed course errors where they agreed.

| Case | Sound on its evidence, yes / partly / no | Access to Homm's decisive evidence, full / partial / none | Aligned |
| --- | --- | --- | --- |
| Lockheed | 18 / 1 / 1 | 14 / 6 / 0 | 7 |
| Ströer | 16 / 4 / 0 | 9 / 7 / 4 | 4 |
| Cameco | 14 / 6 / 0 | 10 / 8 / 2 | 5 |
| Oatly | 18 / 2 / 0 | 11 / 8 / 1 | 7 |
| Alphatec | 17 / 3 / 0 | 8 / 12 / 0 | 8 |
| blockescence | 13 / 7 / 0 | 2 / 6 / 12 | 2 |
| **Total** | **96 / 23 / 1** | **54 / 47 / 19** | **33** |

The remaining 87 factors were 64 partial and 23 divergent. The adjudicators attributed 23 gaps to public evidence the engine could have obtained and eight to a reasoning or input problem. They attributed 45 to differing judgment, arithmetic or clarity on Homm's side, nine to evidence outside the engine's reach at the date, and two to usable dated evidence the engine supplied that Homm's write-up omitted.

- **Case-specific material reached the model.** Case-derived language or labels appeared in Factors 4, 12 and 15. Commit `29f9892` removed those paths and restored the general method. Commit `7fbe119` added a model-text audit and case-agnostic checks.
- **Historical identity affected evidence selection.** The 2018 blockescence run used the later issuer's name and industry, skewing its peers and other industry inputs. `29f9892` introduced dated identity handling and withholds industry when dated evidence is unavailable.
- **Factor 10 was too narrowly framed.** The audit found the prompt steered toward subsidies and carbon costs. `29f9892` restored the ideology and ESG question and put additional global and governance evidence behind switches pending measurement.
- **Public evidence gaps remain.** Examples include competitor tenders, timely policy changes, insider and voting-rights history, and historical filings for smaller non-US issuers. Repeating the comparison after sourcing changes would measure their effect.

The [audit input manifests](manifests/audit-inputs/) identify the actual November 13 and 14 runs. Their report bundles and the readers' working materials are stored separately.

## November 26 six-case capture

Commit `7fbe119` analysed Factors 1–20 with issuer masking and `HOMM_STEP1_EVIDENCE=filing`. All runs completed. The results here concern Step 1 and coverage. The updated factors still await a full two-reader comparison.

| Listing and date | Evaluated / not evaluable / not computable | Calls / failed calls | Cache hits | Filing used | Manifest |
| --- | --- | --- | --- | --- | --- |
| `OTLY:XNAS`, 2021-08-21 | 19 / 0 / 1 | 70 / 0 | 10 | Prospectus and 6-Ks | [OTLY](manifests/november-26/OTLY.json) |
| `SAX:XETR`, 2019-05-28 | 20 / 0 / 0 | 84 / 2 | 0 | Issuer's 2018 annual report | [SAX](manifests/november-26/SAX.json) |
| `ATEC:XNAS`, 2021-10-20 | 19 / 0 / 1 | 70 / 0 | 0 | 10-K and 8-Ks | [ATEC](manifests/november-26/ATEC.json) |
| `CCJ:XNYS`, 2019-12-01 | 20 / 0 / 0 | 50 / 0 | 30 | 40-F and 6-Ks | [CCJ](manifests/november-26/CCJ.json) |
| `LMT:XNYS`, 2021-02-11 | 20 / 0 / 0 | 78 / 0 | 4 | 10-K and 8-Ks | [LMT](manifests/november-26/LMT.json) |
| `BCK:XETR`, 2018-06-09 | 5 / 15 / 0 | 62 / 0 | 0 | Unavailable at the date | [BCK](manifests/november-26/BCK.json) |

- **Step 1 matched Homm's initial direction in three of six cases and category in one of six.** Oatly changed from a value-destroyer short to an optionality long on identical prompts and with the same cache key. The observed difference between the figures and filing settings is insufficient to establish a better default.
- **Ströer's filing discovery depended on a cached pin.** A worktree without the shared foreign-filing cache initially found only a mirror and rejected it. A later search found the issuer's copy. Retain dated source pins if reproducing the run on a new machine.
- **Blockescence had less coverage after the identity fix.** Five factors previously drew on the present-day industry classification. With that input withheld, coverage fell from 10 to five evaluated factors. Missing dated filings and industry evidence are the next sourcing tasks for that case.

The manifests record versions, input provenance, step-level model activity and output hashes. Their output paths refer to the original run bundles.

## Retained lens decisions

These decisions come from the October lens measurements and remain relevant to the November engine.

- [Carry-forward](../../src/router/carry_forward.py) uses Factor 15's selected central scenario, when present, for the later thesis checks. In the October Lockheed comparison this moved five downstream steps further from Homm because they were now using the same valuation as Factor 15. Check the target feeding a downstream step before attributing a divergence to that step.
- The October measurements led to five defaults. `HOMM_SECTOR_ROTATION`, `HOMM_PAIR_TRADE_RULE`, `HOMM_ETF_BY_HOLDINGS`, `HOMM_INSIDER_REGISTERS` and `HOMM_CURRENCY_MOMENTUM` can each be set to `0` for comparison runs.
- `HOMM_CATEGORY_CONDITIONS` and `HOMM_SCENARIO_RANGE` remain opt-in. Repeat decisive model calls and measure the applicable cases and outside companies before promoting a new default. The [case-agnostic rule](../../.agents/rules/01-architectural-principles.md) gives the criteria.

## Experimental snapshots

Three tags in the private working repository preserve worktree variants from the same historical base, `eb126de`. The tag names match their original worktrees. They aren't part of this public copy.

| Tag | Scope |
| --- | --- |
| `archive/wt-a` | Factor 9 government finance and its tests |
| `archive/wt-a2` | Broader macro and catalyst experiments and their tests |
| `archive/wt-c` | Broader macro and catalyst variant with additional fundamentals and market-risk changes |

Their functions and switches are on `main` in a newer form. Start new work from `main`, and use a tag only to read or replay what was measured.
