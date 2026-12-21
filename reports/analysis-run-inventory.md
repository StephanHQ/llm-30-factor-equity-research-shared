# Stock analysis run inventory

Built on December 18, 2026 from saved reports, manifests, harness captures and stream logs on the SSD.

**71 saved company report runs** comprise 63 runs with manifests and 8 older exports. The appendices list 35 additional launch records and 69 full-case harness records. Some launches resumed the same analysis, and captures without run IDs can overlap with report runs.

- **Run time** gives the execution start in Dubai time (UTC+4) when the manifest records it. **Analysis date** is the requested as-of date for the company and market analysis.
- **Engine commit** is the Git revision recorded by the engine. **+ local edits** means the working tree differed from that revision at execution. The manifest holds the full commit hash and model metadata.
- Copies in worktrees, review bundles and published manifest folders are counted once by run ID. Standalone factor probes, screeners and backtests are outside this full-company inventory.
- Evidence links open reports or manifests tracked in Git. Paths shown as code refer to files on the SSD checkout.

## Runs with manifests

| Run started (Dubai) | Listing | Analysis date | Engine commit | Steps and status | Run group | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-26 11:27:47 | `BCK:XETR` | 2018-06-09 | `7fbe119` | 20 factors, complete | full_2026-11-26 | `reports/full_2026-11-26/VRV.DE_2018-06-09/full_report.md` · [Manifest](../research/2026-11/manifests/november-26/BCK.json) |
| 2026-11-26 09:42:34 | `CCJ:XNYS` | 2019-12-01 | `7fbe119` | 20 factors, complete | full_2026-11-26 | `reports/full_2026-11-26/CCJ_2019-12-01/full_report.md` · [Manifest](../research/2026-11/manifests/november-26/CCJ.json) |
| 2026-11-26 09:42:28 | `LMT:XNYS` | 2021-02-11 | `7fbe119` | 20 factors, complete | full_2026-11-26 | `reports/full_2026-11-26/LMT_2021-02-11/full_report.md` · [Manifest](../research/2026-11/manifests/november-26/LMT.json) |
| 2026-11-26 05:49:44 | `ATEC:XNAS` | 2021-10-20 | `7fbe119` | 20 factors, complete | full_2026-11-26 | `reports/full_2026-11-26/ATEC_2021-10-20/full_report.md` · [Manifest](../research/2026-11/manifests/november-26/ATEC.json) |
| 2026-11-26 03:38:36 | `OTLY:XNAS` | 2021-08-21 | `7fbe119` | 20 factors, complete | full_2026-11-26 | `reports/full_2026-11-26/OTLY_2021-08-21/full_report.md` · [Manifest](../research/2026-11/manifests/november-26/OTLY.json) |
| 2026-11-26 03:38:20 | `SAX:XETR` | 2019-05-28 | `7fbe119` | 20 factors, complete | full_2026-11-26 | `reports/full_2026-11-26/SAX.DE_2019-05-28/full_report.md` · [Manifest](../research/2026-11/manifests/november-26/SAX.json) |
| 2026-11-14 18:22:50 | `SAX:XETR` | 2019-05-28 | `1b92537` | 20 factors, complete | full_2026-11-14 | `reports/full_2026-11-14/SAX.DE_2019-05-28/full_report.md` · [Manifest](../research/2026-11/manifests/audit-inputs/SAX.json) |
| 2026-11-14 18:22:32 | `OTLY:XNAS` | 2021-08-21 | `1b92537` | 20 factors, complete | full_2026-11-14 | `reports/full_2026-11-14/OTLY_2021-08-21/full_report.md` · [Manifest](../research/2026-11/manifests/audit-inputs/OTLY.json) |
| 2026-11-14 15:26:31 | `BCK:XETR` | 2018-06-09 | `1b92537` | 20 factors, complete | full_2026-11-14 | `reports/full_2026-11-14/VRV.DE_2018-06-09/full_report.md` · [Manifest](../research/2026-11/manifests/audit-inputs/BCK.json) |
| 2026-11-14 08:22:38 | `ATEC:XNAS` | 2021-10-20 | `bc43b93` | 20 factors, complete | full_2026-11-13 | `reports/full_2026-11-13/ATEC_2021-10-20/full_report.md` · [Manifest](../research/2026-11/manifests/audit-inputs/ATEC.json) |
| 2026-11-14 08:22:21 | `BCK:XETR` | 2018-06-09 | `bc43b93` | 20 factors, complete | full_2026-11-13 | `reports/full_2026-11-13/VRV.DE_2018-06-09/full_report.md` · `reports/full_2026-11-13/VRV.DE_2018-06-09/run_manifest.json` |
| 2026-11-14 08:22:09 | `OTLY:XNAS` | 2021-08-21 | `bc43b93` | 20 factors, complete | full_2026-11-13 | `reports/full_2026-11-13/OTLY_2021-08-21/full_report.md` · `reports/full_2026-11-13/OTLY_2021-08-21/run_manifest.json` |
| 2026-11-14 03:22:32 | `SAX:XETR` | 2019-05-28 | `bc43b93` | 20 factors, complete | full_2026-11-13 | `reports/full_2026-11-13/SAX.DE_2019-05-28/full_report.md` · `reports/full_2026-11-13/SAX.DE_2019-05-28/run_manifest.json` |
| 2026-11-14 03:22:27 | `LMT:XNYS` | 2021-02-11 | `bc43b93` | 20 factors, complete | full_2026-11-13 | `reports/full_2026-11-13/LMT_2021-02-11/full_report.md` · [Manifest](../research/2026-11/manifests/audit-inputs/LMT.json) |
| 2026-11-13 22:21:39 | `CCJ:XNYS` | 2019-12-01 | `bc43b93` | 20 factors, complete | full_2026-11-13 | `reports/full_2026-11-13/CCJ_2019-12-01/full_report.md` · [Manifest](../research/2026-11/manifests/audit-inputs/CCJ.json) |
| 2026-11-12 04:56:08 | `BCK:XETR` | 2018-06-09 | `b9dba91` | 20 factors, complete | measure_2026-11-11/b_on | `reports/measure_2026-11-11/b_on/VRV.DE_2018-06-09/full_report.md` · `reports/measure_2026-11-11/b_on/VRV.DE_2018-06-09/run_manifest.json` |
| 2026-11-12 04:44:35 | `SAX:XETR` | 2019-05-28 | `b9dba91` | 20 factors, complete | measure_2026-11-11/b_on | `reports/measure_2026-11-11/b_on/SAX.DE_2019-05-28/full_report.md` · `reports/measure_2026-11-11/b_on/SAX.DE_2019-05-28/run_manifest.json` |
| 2026-11-12 04:34:28 | `ATEC:XNAS` | 2021-10-20 | `b9dba91` | 20 factors, complete | measure_2026-11-11/b_on | `reports/measure_2026-11-11/b_on/ATEC_2021-10-20/full_report.md` · `reports/measure_2026-11-11/b_on/ATEC_2021-10-20/run_manifest.json` |
| 2026-11-12 04:23:16 | `OTLY:XNAS` | 2021-08-21 | `b9dba91` | 20 factors, complete | measure_2026-11-11/b_on | `reports/measure_2026-11-11/b_on/OTLY_2021-08-21/full_report.md` · `reports/measure_2026-11-11/b_on/OTLY_2021-08-21/run_manifest.json` |
| 2026-11-12 04:12:27 | `CCJ:XNYS` | 2019-12-01 | `b9dba91` | 20 factors, complete | measure_2026-11-11/b_on | `reports/measure_2026-11-11/b_on/CCJ_2019-12-01/full_report.md` · `reports/measure_2026-11-11/b_on/CCJ_2019-12-01/run_manifest.json` |
| 2026-11-12 03:10:09 | `LMT:XNYS` | 2021-02-11 | `b9dba91` | 20 factors, complete | measure_2026-11-11/b_on | `reports/measure_2026-11-11/b_on/LMT_2021-02-11/full_report.md` · `reports/measure_2026-11-11/b_on/LMT_2021-02-11/run_manifest.json` |
| 2026-11-12 02:54:42 | `CCJ:XNYS` | 2019-12-01 | `eb126de` | 20 factors, complete | measure_2026-11-11/e5 | `reports/measure_2026-11-11/e5/CCJ_2019-12-01/full_report.md` · `reports/measure_2026-11-11/e5/CCJ_2019-12-01/run_manifest.json` |
| 2026-11-11 14:02:20 | `LMT:XNYS` | 2021-02-11 | `b9dba91` | 20 factors, incomplete | measure_2026-11-11/probe/reports | `reports/measure_2026-11-11/probe/reports/LMT_2021-02-11/full_report.md` · `reports/measure_2026-11-11/probe/reports/LMT_2021-02-11/run_manifest.json` |
| 2026-11-11 13:29:19 | `LMT:XNYS` | 2021-02-11 | `eb126de` | 20 factors, complete | measure_2026-11-11/e5 | `reports/measure_2026-11-11/e5/LMT_2021-02-11/full_report.md` · `reports/measure_2026-11-11/e5/LMT_2021-02-11/run_manifest.json` |
| 2026-11-11 05:02:10 | `SAX:XETR` | 2019-05-28 | `eb126de` | 20 factors, complete | baseline_2026-11-01 | `reports/baseline_2026-11-01/SAX.DE_2019-05-28/full_report.md` · `reports/baseline_2026-11-01/SAX.DE_2019-05-28/run_manifest.json` |
| 2026-11-11 03:25:12 | `ATEC:XNAS` | 2021-10-20 | `eb126de` | 20 factors, complete | baseline_2026-11-01 | `reports/baseline_2026-11-01/ATEC_2021-10-20/full_report.md` · `reports/baseline_2026-11-01/ATEC_2021-10-20/run_manifest.json` |
| 2026-11-11 03:14:25 | `OTLY:XNAS` | 2021-08-21 | `eb126de` | 20 factors, complete | baseline_2026-11-01 | `reports/baseline_2026-11-01/OTLY_2021-08-21/full_report.md` · `reports/baseline_2026-11-01/OTLY_2021-08-21/run_manifest.json` |
| 2026-11-11 03:14:10 | `CCJ:XNYS` | 2019-12-01 | `eb126de` | 20 factors, complete | baseline_2026-11-01 | `reports/baseline_2026-11-01/CCJ_2019-12-01/full_report.md` · `reports/baseline_2026-11-01/CCJ_2019-12-01/run_manifest.json` |
| 2026-11-05 05:52:43 | `LMT:XNYS` | 2021-02-11 | `eb126de` | 20 factors, complete | baseline_2026-11-01 | `reports/baseline_2026-11-01/LMT_2021-02-11/full_report.md` · `reports/baseline_2026-11-01/LMT_2021-02-11/run_manifest.json` |
| 2026-11-05 02:43:26 | `BCK:XETR` | 2018-06-09 | `eb126de` | 20 factors, complete | baseline_2026-11-01 | `reports/baseline_2026-11-01/VRV.DE_2018-06-09/full_report.md` · `reports/baseline_2026-11-01/VRV.DE_2018-06-09/run_manifest.json` |
| 2026-10-25 14:32:30 | `CNP:XNYS` | 2021-06-30 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_outside | [Archived report](review_2026-10-25/outside_companies/CNP_2021-06-30/full_report.md) · [Manifest](review_2026-10-25/outside_companies/CNP_2021-06-30/run_manifest.json) |
| 2026-10-25 10:08:36 | `LVS:XNYS` | 2021-06-30 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_outside | [Archived report](review_2026-10-25/outside_companies/LVS_2021-06-30/full_report.md) · [Manifest](review_2026-10-25/outside_companies/LVS_2021-06-30/run_manifest.json) |
| 2026-10-25 09:32:19 | `ATEC:XNAS` | 2021-10-20 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_scenario | `reports/phase4_scenario/ATEC_2021-10-20/full_report.md` · `reports/phase4_scenario/ATEC_2021-10-20/run_manifest.json` |
| 2026-10-25 09:13:07 | `OTLY:XNAS` | 2021-08-21 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_scenario | `reports/phase4_scenario/OTLY_2021-08-21/full_report.md` · `reports/phase4_scenario/OTLY_2021-08-21/run_manifest.json` |
| 2026-10-25 09:11:29 | `SAX:XETR` | 2019-05-28 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_scenario | `reports/phase4_scenario/SAX.DE_2019-05-28/full_report.md` · `reports/phase4_scenario/SAX.DE_2019-05-28/run_manifest.json` |
| 2026-10-25 09:08:18 | `M8G:XETR` | 2021-09-17 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_scenario | `reports/phase4_scenario/VRV.DE_2021-09-17/full_report.md` · `reports/phase4_scenario/VRV.DE_2021-09-17/run_manifest.json` |
| 2026-10-25 06:18:51 | `CCJ:XNYS` | 2019-12-01 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_scenario | `reports/phase4_scenario/CCJ_2019-12-01/full_report.md` · `reports/phase4_scenario/CCJ_2019-12-01/run_manifest.json` |
| 2026-10-25 05:41:45 | `LMT:XNYS` | 2021-02-11 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_scenario | `reports/phase4_scenario/LMT_2021-02-11/full_report.md` · `reports/phase4_scenario/LMT_2021-02-11/run_manifest.json` |
| 2026-10-25 05:32:09 | `ATEC:XNAS` | 2021-10-20 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_category | `reports/phase4_category/ATEC_2021-10-20/full_report.md` · `reports/phase4_category/ATEC_2021-10-20/run_manifest.json` |
| 2026-10-25 05:24:35 | `OTLY:XNAS` | 2021-08-21 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_category | `reports/phase4_category/OTLY_2021-08-21/full_report.md` · `reports/phase4_category/OTLY_2021-08-21/run_manifest.json` |
| 2026-10-25 05:16:05 | `SAX:XETR` | 2019-05-28 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_category | `reports/phase4_category/SAX.DE_2019-05-28/full_report.md` · `reports/phase4_category/SAX.DE_2019-05-28/run_manifest.json` |
| 2026-10-25 05:03:59 | `M8G:XETR` | 2021-09-17 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_category | `reports/phase4_category/VRV.DE_2021-09-17/full_report.md` · `reports/phase4_category/VRV.DE_2021-09-17/run_manifest.json` |
| 2026-10-25 04:56:33 | `CCJ:XNYS` | 2019-12-01 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_category | `reports/phase4_category/CCJ_2019-12-01/full_report.md` · `reports/phase4_category/CCJ_2019-12-01/run_manifest.json` |
| 2026-10-25 04:45:52 | `LMT:XNYS` | 2021-02-11 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4_category | `reports/phase4_category/LMT_2021-02-11/full_report.md` · `reports/phase4_category/LMT_2021-02-11/run_manifest.json` |
| 2026-10-25 01:50:21 | `ATEC:XNAS` | 2021-10-20 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4 | [Archived report](review_2026-10-25/engine_runs/ATEC_2021-10-20/full_report.md) · [Manifest](review_2026-10-25/engine_runs/ATEC_2021-10-20/run_manifest.json) |
| 2026-10-24 23:04:53 | `OTLY:XNAS` | 2021-08-21 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4 | [Archived report](review_2026-10-25/engine_runs/OTLY_2021-08-21/full_report.md) · [Manifest](review_2026-10-25/engine_runs/OTLY_2021-08-21/run_manifest.json) |
| 2026-10-24 19:12:16 | `SAX:XETR` | 2019-05-28 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4 | [Archived report](review_2026-10-25/engine_runs/SAX.DE_2019-05-28/full_report.md) · [Manifest](review_2026-10-25/engine_runs/SAX.DE_2019-05-28/run_manifest.json) |
| 2026-10-24 15:41:44 | `M8G:XETR` | 2021-09-17 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4 | [Archived report](review_2026-10-25/engine_runs/VRV.DE_2021-09-17/full_report.md) · [Manifest](review_2026-10-25/engine_runs/VRV.DE_2021-09-17/run_manifest.json) |
| 2026-10-24 14:27:08 | `CCJ:XNYS` | 2019-12-01 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4 | [Archived report](review_2026-10-25/engine_runs/CCJ_2019-12-01/full_report.md) · [Manifest](review_2026-10-25/engine_runs/CCJ_2019-12-01/run_manifest.json) |
| 2026-10-24 13:54:40 | `LMT:XNYS` | 2021-02-11 | `c902c55` + local edits | 20 factors + 10 points, complete | phase4 | [Archived report](review_2026-10-25/engine_runs/LMT_2021-02-11/full_report.md) · [Manifest](review_2026-10-25/engine_runs/LMT_2021-02-11/run_manifest.json) |
| 2026-10-18 13:11:27 | `CCJ:XNYS` | 2019-12-01 | `29947c0` + local edits | 20 factors + 10 points, complete | carry_forward | `reports/carry_forward/CCJ_2019-12-01/full_report.md` · `reports/carry_forward/CCJ_2019-12-01/run_manifest.json` |
| 2026-10-18 13:11:23 | `LMT:XNYS` | 2021-02-11 | `29947c0` + local edits | 20 factors + 10 points, complete | carry_forward | `reports/carry_forward/LMT_2021-02-11/full_report.md` · `reports/carry_forward/LMT_2021-02-11/run_manifest.json` |
| 2026-10-17 17:22:19 | `LMT:XNYS` | 2021-02-11 | `a63ddea` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/LMT_2021-02-11/full_report.md` · `reports/LMT_2021-02-11/run_manifest.json` |
| 2026-10-17 17:22:03 | `CCJ:XNYS` | 2019-12-01 | `a63ddea` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/CCJ_2019-12-01/full_report.md` · `reports/CCJ_2019-12-01/run_manifest.json` |
| 2026-10-15 23:12:33 | `LMT:XNYS` | 2021-02-11 | `a4bc79b` | 20 factors + 10 points, complete | runs/notools | `reports/runs/notools/LMT_2021-02-11/full_report.md` · `reports/runs/notools/LMT_2021-02-11/run_manifest.json` |
| 2026-10-15 23:12:06 | `LMT:XNYS` | 2021-02-11 | `a4bc79b` | 20 factors + 10 points, complete | runs/tools | `reports/runs/tools/LMT_2021-02-11/full_report.md` · `reports/runs/tools/LMT_2021-02-11/run_manifest.json` |
| 2026-10-15 03:14:02 | `LMT:XNYS` | 2021-02-11 | `4c0d1f8` | 20 factors + 10 points, complete | Standalone export | `reports/LMT_2021-02-11_run_2026-10-15_4c0d1f8/full_report.md` · `reports/LMT_2021-02-11_run_2026-10-15_4c0d1f8/run_manifest.json` |
| 2026-10-15 00:07:56 | `LMT:XNYS` | 2021-02-11 | `e5b2615` | 20 factors + 10 points, complete | Standalone export | `reports/LMT_2021-02-11_graded_ae401ce/full_report.md` · `reports/LMT_2021-02-11_graded_ae401ce/run_manifest.json` |
| 2026-10-07 21:19:49 | `ATEC:XNAS` | 2021-10-20 | `524ae97` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/ATEC_2021-10-20/full_report.md` · `reports/ATEC_2021-10-20/run_manifest.json` |
| 2026-10-07 21:19:44 | `OTLY:XNAS` | 2021-08-21 | `524ae97` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/OTLY_2021-08-21/full_report.md` · `reports/OTLY_2021-08-21/run_manifest.json` |
| 2026-10-07 21:17:05 | `SAX:XETR` | 2019-05-28 | `524ae97` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/SAX.DE_2019-05-28/full_report.md` · `reports/SAX.DE_2019-05-28/run_manifest.json` |
| 2026-10-07 21:16:55 | `M8G:XETR` | 2021-09-17 | `524ae97` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/M8G.DE_2021-09-17/full_report.md` · `reports/M8G.DE_2021-09-17/run_manifest.json` |
| 2026-10-07 21:16:16 | `CCJ:XNYS` | 2019-12-01 | `524ae97` + local edits | 20 factors + 10 points, complete | Standalone export | `reports/CCJ_2019-12-01_run_2026-10-07_524ae97/full_report.md` · `reports/CCJ_2019-12-01_run_2026-10-07_524ae97/run_manifest.json` |

## Older exported reports

These bundles predate the run manifest. The registry supplies an execution timestamp written during export. The exact start and engine commit are unrecorded. The ticker appears as stored in the report.

| Registry time (Dubai) | Symbol | Analysis date | Engine commit | Evidence |
| --- | --- | --- | --- | --- |
| 2026-08-22 19:18:04 | `SAX.DE` | 2021-10-18 | Unrecorded | `reports/SAX.DE_2021-10-18/full_report.md` · `reports/SAX.DE_2021-10-18/fetched_api_data/index.md:6` |
| 2026-08-22 04:34:28 | `CCJ` | 2021-08-11 | Unrecorded | `reports/CCJ_2021-08-11/full_report.md` · `reports/CCJ_2021-08-11/fetched_api_data/index.md:6` |
| 2026-08-18 19:56:17 | `CCJ` | 2026-08-14 | Unrecorded | `reports/CCJ_2026-08-14/full_report.md` · `reports/CCJ_2026-08-14/fetched_api_data/index.md:6` |
| 2026-08-18 19:56:15 | `LMT` | 2026-08-14 | Unrecorded | `reports/LMT_2026-08-14/full_report.md` · `reports/LMT_2026-08-14/fetched_api_data/index.md:6` |
| 2026-08-18 19:56:13 | `ATEC` | 2026-08-14 | Unrecorded | `reports/ATEC_2026-08-14/full_report.md` · `reports/ATEC_2026-08-14/fetched_api_data/index.md:6` |
| 2026-08-18 19:56:11 | `OTLY` | 2026-08-14 | Unrecorded | `reports/OTLY_2026-08-14/full_report.md` · `reports/OTLY_2026-08-14/fetched_api_data/index.md:6` |
| 2026-08-15 15:47:57 | `BHP` | 2026-08-14 | Unrecorded | `reports/BHP_2026-08-14/full_report.md` · `reports/BHP_2026-08-14/fetched_api_data/index.md:6` |
| 2026-08-15 15:47:48 | `CAT` | 2026-08-14 | Unrecorded | `reports/CAT_2026-08-14/full_report.md` · `reports/CAT_2026-08-14/fetched_api_data/index.md:6` |

The export at `reports/ANALYZE_2021-02-11/full_report.md` used a placeholder in place of a listing. Its registry time was 2026-09-16 19:48:21 Dubai and its analysis date was 2021-02-11. It is excluded from the company-report count.

## Log-only launches

The stream logs record these starts without a matching report start within two minutes in the same batch. This includes interrupted launches and restarts. Times were converted from the runner’s local time (Europe/Berlin) to Dubai time. The engine is the batch revision, where recorded. It does not establish whether an individual attempt had local edits.

| Launcher start (Dubai) | Listing | Analysis date | Batch engine commit | Batch | Evidence |
| --- | --- | --- | --- | --- | --- |
| 2026-11-26 08:02:56 | `LMT:XNYS` | 2021-02-11 | `7fbe119` | full_2026-11-26 | `reports/full_2026-11-26/logs/stream_1.log:264` |
| 2026-11-26 07:29:10 | `CCJ:XNYS` | 2019-12-01 | `7fbe119` | full_2026-11-26 | `reports/full_2026-11-26/logs/stream_2.log:229` |
| 2026-11-26 03:23:25 | `SAX:XETR` | 2019-05-28 | `7fbe119` | full_2026-11-26 | `reports/full_2026-11-26/logs/stream_2.log:2` |
| 2026-11-26 03:23:24 | `OTLY:XNAS` | 2021-08-21 | `7fbe119` | full_2026-11-26 | `reports/full_2026-11-26/logs/stream_1.log:2` |
| 2026-11-18 18:53:19 | `BCK:XETR` | 2018-06-09 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_BCK.log:2` |
| 2026-11-18 18:53:18 | `SAX:XETR` | 2019-05-28 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_SAX.log:54` |
| 2026-11-18 18:53:18 | `OTLY:XNAS` | 2021-08-21 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_OTL.log:2` |
| 2026-11-18 18:53:18 | `LMT:XNYS` | 2021-02-11 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_LMT.log:54` |
| 2026-11-18 18:53:18 | `CCJ:XNYS` | 2019-12-01 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_CCJ.log:54` |
| 2026-11-18 18:53:18 | `ATEC:XNAS` | 2021-10-20 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_ATE.log:2` |
| 2026-11-15 04:25:42 | `SAX:XETR` | 2019-05-28 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_SAX.log:43` |
| 2026-11-15 04:25:41 | `CCJ:XNYS` | 2019-12-01 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_CCJ.log:43` |
| 2026-11-15 04:25:40 | `LMT:XNYS` | 2021-02-11 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_LMT.log:43` |
| 2026-11-14 23:29:34 | `SAX:XETR` | 2019-05-28 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_SAX.log:2` |
| 2026-11-14 23:29:34 | `LMT:XNYS` | 2021-02-11 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_LMT.log:2` |
| 2026-11-14 23:29:34 | `CCJ:XNYS` | 2019-12-01 | `1c48951` | full_2026-11-19 | `reports/full_2026-11-19/logs/stream_CCJ.log:2` |
| 2026-11-14 15:26:21 | `OTLY:XNAS` | 2021-08-21 | `1b92537` | full_2026-11-14 | `reports/full_2026-11-14/logs/stream_OTL.log:2` |
| 2026-11-14 15:26:20 | `SAX:XETR` | 2019-05-28 | `1b92537` | full_2026-11-14 | `reports/full_2026-11-14/logs/stream_SAX.log:2` |
| 2026-11-14 04:22:04 | `BCK:XETR` | 2018-06-09 | `bc43b93` | full_2026-11-13 | `reports/full_2026-11-13/logs/stream_SAX.log:64` |
| 2026-11-14 03:39:26 | `OTLY:XNAS` | 2021-08-21 | `bc43b93` | full_2026-11-13 | `reports/full_2026-11-13/logs/stream_LMT.log:50` |
| 2026-11-14 03:22:25 | `ATEC:XNAS` | 2021-10-20 | `bc43b93` | full_2026-11-13 | `reports/full_2026-11-13/logs/stream_CCJ.log:46` |
| 2026-11-14 00:12:21 | `ATEC:XNAS` | 2021-10-20 | `bc43b93` | full_2026-11-13 | `reports/full_2026-11-13/logs/stream_CCJ.log:40` |
| 2026-11-13 22:21:09 | `SAX:XETR` | 2019-05-28 | `bc43b93` | full_2026-11-13 | `reports/full_2026-11-13/logs/stream_SAX.log:2` |
| 2026-11-13 22:21:09 | `LMT:XNYS` | 2021-02-11 | `bc43b93` | full_2026-11-13 | `reports/full_2026-11-13/logs/stream_LMT.log:2` |
| 2026-11-12 03:20:42 | `CCJ:XNYS` | 2019-12-01 | `b9dba91` | measure_2026-11-11 | `reports/measure_2026-11-11/logs/b_on.log:9` |
| 2026-11-11 13:54:35 | `CCJ:XNYS` | 2019-12-01 | `eb126de` | measure_2026-11-11 | `reports/measure_2026-11-11/logs/e5.log:16` |
| 2026-11-05 10:52:27 | `SAX:XETR` | 2019-05-28 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_1.log:70` |
| 2026-11-05 10:52:27 | `CCJ:XNYS` | 2019-12-01 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_2.log:63` |
| 2026-11-05 10:52:26 | `OTLY:XNAS` | 2021-08-21 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_3.log:63` |
| 2026-11-05 07:05:14 | `SAX:XETR` | 2019-05-28 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_1.log:61` |
| 2026-11-05 05:52:13 | `OTLY:XNAS` | 2021-08-21 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_3.log:33` |
| 2026-11-05 05:52:13 | `CCJ:XNYS` | 2019-12-01 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_2.log:33` |
| 2026-11-05 02:47:57 | `LMT:XNYS` | 2021-02-11 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_1.log:5` |
| 2026-11-05 02:43:29 | `OTLY:XNAS` | 2021-08-21 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_3.log:2` |
| 2026-11-05 02:43:26 | `CCJ:XNYS` | 2019-12-01 | `eb126de` | baseline_2026-11-01 | `reports/baseline_2026-11-01/logs/stream_2.log:2` |

## Full-case harness captures

These experimental records contain step results without a run manifest. Dates from filenames are capture labels. Modes reflect the saved setting. An LLM-requested capture could still use a fallback in versions that supported it.

| Capture | Symbol | Analysis date | Run date evidence | Engine commit | Steps and status | Mode |
| --- | --- | --- | --- | --- | --- | --- |
| `reports/harness/final.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/final.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/final.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/final.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/final.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/final.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/grounded.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/grounded2.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/grounded3.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/lmt_2026-10-06.json` | `LMT` | 2021-02-11 | 2026-10-06 (filename label) | Unrecorded | 20 factors + 10 points, complete | Unrecorded |
| `reports/harness/lmt_checked_2026-10-06.json` | `LMT` | 2021-02-11 | 2026-10-06 (filename label) | Unrecorded | 20 factors + 10 points, complete | Unrecorded |
| `reports/harness/lmt_fixed_2026-10-07.json` | `LMT` | 2021-02-11 | 2026-10-07 (filename label) | Unrecorded | 20 factors + 10 points, complete | Unrecorded |
| `reports/harness/lmt_masked_2026-10-07.json` | `LMT` | 2021-02-11 | 2026-10-07 (filename label) | Unrecorded | 20 factors + 10 points, complete | Unrecorded |
| `reports/harness/lmt_unrated_2026-10-07.json` | `LMT` | 2021-02-11 | 2026-10-07 (filename label) | Unrecorded | 20 factors + 10 points, complete | Unrecorded |
| `reports/harness/lmt_unrated_fixed_2026-10-07.json` | `LMT` | 2021-02-11 | 2026-10-07 (filename label) | Unrecorded | 20 factors + 10 points, complete | Unrecorded |
| `reports/harness/method_all.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/method_all.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/method_all.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/method_all.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/method_all.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/method_all.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/method_llm.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/nofixture.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/nofixture.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/nofixture.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/nofixture.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/nofixture.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/nofixture.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/p3_rebuilt.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/p3_rebuilt.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/p3_rebuilt.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/p3_rebuilt.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/p3_rebuilt.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/p3_rebuilt.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_det.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_det.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_det.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_det.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_det.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_det.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/quality_llm.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | LLM requested |
| `reports/harness/tier1.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier1.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier1.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier1.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier1.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier1.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier2.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier2.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier2.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier2.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier2.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier2.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier3.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier3.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier3.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier3.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier3.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier3.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier4b.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier4b.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier4b.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier4b.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier_sotp.json` | `LMT` | 2021-02-11 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier_sotp.json` | `CCJ` | 2019-12-01 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier_sotp.json` | `M8G.DE` | 2021-09-17 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier_sotp.json` | `SAX.DE` | 2019-05-28 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier_sotp.json` | `OTLY` | 2021-08-21 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
| `reports/harness/tier_sotp.json` | `ATEC` | 2021-10-20 | Unrecorded | Unrecorded | 20 factors + 10 points | Deterministic setting |
