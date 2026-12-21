# LLM 30-Factor Equity Research

This equity research tool applies [Florian Homm](https://en.wikipedia.org/wiki/Florian_Homm)’s 30-factor method to one listed stock at a time. Give it an exchange-qualified ticker and, optionally, a historical date. It assembles financial statements, filings, market and macro data, then uses Claude to write a step-by-step thesis with sources, calculations and evidence gaps.

**Status as of December 18, 2026.** This is a research prototype for developing and challenging long and short theses. The default run covers Factors 1–20. Add `--points` for the ten verification questions. A report can contain an indicative direction, price target, volatility-based stop and reward-to-risk ratio. The trader makes the entry and sizing decisions. The application has no automated entry rule, broker connection, portfolio model or active backtesting module.

[Who is Florian Homm?](#who-is-florian-homm) · [Why I built this](#why-i-built-this-and-what-i-learned) · [Quickstart](#quickstart) · [The 30 steps in detail](docs/30-steps.md) · [Reading a report](#reading-a-report) · [Validation and limitations](#validation-and-limitations) · [Comparing with Homm](#reproducing-the-case-comparison)

## Who is Florian Homm?

Florian Homm, born in 1959, is a former German hedge fund manager who now teaches investing. By [his own account](https://investment-master-society.com/en/florian-homm/), his mentor was [Peter Lynch](https://en.wikipedia.org/wiki/Peter_Lynch), the star manager of the Magellan Fund and his boss for three years at Fidelity in Boston. Before that came Merrill Lynch and an MBA at Harvard Business School, where he [worked with](https://www.eurobusinessmedia.com/video/video-q-a-a-chat-with-florian-homm-co-cio-of-absolute-capital-management) the strategy professor [Michael Porter](https://en.wikipedia.org/wiki/Michael_Porter). Both left their mark on the 30 steps: step 14 uses the PEG ratio that Lynch made popular, and step 13 adds five forces of Homm's own to Porter's five.

His hedge fund firm, Absolute Capital Management, collapsed in 2007, and in 2025 a [Swiss appeals court](https://www.swissinfo.ch/eng/various/homm-trial-6-years-and-7-months-for-the-financial-magician/89971134) sentenced him in his absence to six years and seven months in prison for fraud, money laundering and forgery (not final at the time). The first court had given him 36 months and [dropped the fraud charge](https://www.bstger.ch/de/media/comunicati-stampa/2025/2025-09-08/1500.html) for lack of jurisdiction. Homm rejects the verdict. In a [video days later](https://www.youtube.com/watch?v=U1nTs4tSloM&t=15s) he called it absurd, said the Americans had given Switzerland orders, and saw himself punished for speaking out. In an [interview in February 2026](https://www.youtube.com/watch?v=yyv3_xfBZGw&t=3699s) he added that the case had nothing to do with Switzerland, that nothing had changed in the charges the first court dropped, and that personal revenge was very likely behind it. By then, he said, the case was going into its last appeal.

## Why I built this, and what I learned

Florian Homm teaches a very detailed way to analyse a stock. His course explains it in about 40 PDFs, and every analysis goes through the same 30 steps. That makes it a good fit for an LLM, and the approach looks promising. This is what I've found so far:

- **Steps 1–20, the analysis, work well.** Claude explains its reasoning and cites its sources. In the November review of six cases, 96 of 120 answers were judged sound for the data it had. But 87 of the 120 differ from Homm's, at least in part. Sources explain about a third of these: 23 times the tool missed something public, and 9 times it couldn't get what it needed. About half (45) come down to a different judgment, or to unclear points and arithmetic on Homm's side.
- **Steps 21–30, the judgment, need more work.** In the October review of five cases, half of these answers (25 of 50) clearly diverged from Homm's, compared with 5 of 100 in steps 1–20. Missing sources explain little of that. Mostly the tool values the company differently and is more cautious. Missing market data, such as borrowing fees, adds to this in the short cases. Homm also uses his own research, such as talks with industry experts, customer calls and supermarket checks, which the tool can't copy.
- **Many of his sources cost money.** His six worked cases name 53 different sources, and more than half of the credits under his charts and tables go to Bloomberg and GuruFocus. This tool has neither.
- **Is it analysis or memory?** Claude has seen the past in its training. It can recognise a company from its price history and a short description, even with the name hidden. A good result on an old date may therefore be memory, so backtests are only reliable after the model's knowledge cutoff.
- **After the cutoff, there's nothing to compare with.** The only human results I have are Homm's six cases from 2018 to 2021. A forward test is possible, but it takes time and a lot of my Claude usage limit.

## Quickstart

### Install and configure

1. Install Git, Python 3.14 and [Claude Code](https://code.claude.com/docs/en/setup). Sign in to Claude Code using an account with access to Opus and check that `claude --version` works from the terminal.
2. Clone and install the locked dependencies from the repository root. The commands below use a POSIX shell such as Bash or Zsh.

   ```bash
   git clone https://github.com/StephanHQ/llm-30-factor-equity-research-shared.git
   cd llm-30-factor-equity-research-shared
   python3.14 -m venv .venv
   source .venv/bin/activate
   python -m pip install --require-hashes -r requirements.lock
   ```

3. Copy [`.env.example`](.env.example) to `.env` in the repository root and fill in your own values.

   ```dotenv
   AI_STOCK_ANALYST_SEC_CONTACT=you@example.com
   FRED_API_KEY=your_fred_key
   ```

   Use a reachable email for SEC-covered listings. For historical work, get your own [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html) so the engine can request ALFRED vintages. When a vintage is unavailable, the engine can fall back to revised FRED data, including with a configured key. Check the report before treating the run as point-in-time.

| Use | Additional requirements |
| --- | --- |
| Standard stock analysis | Internet access for the data providers and authenticated Claude CLI. The runtime method is included in the repository. |
| PDF report export | A TeX installation with `pdflatex` on `PATH`. Markdown, JSON and Excel are generated independently. |
| Comparison against Homm's original cases | Licensed copies of the six case PDFs, plus Poppler's `pdftotext` and `pdftoppm`. See [the comparison workflow](#reproducing-the-case-comparison). |
| Developer checks | Install `requirements-dev.lock` with `python -m pip install --require-hashes -r requirements-dev.lock`. |

### Run an analysis or screen

```bash
# Historical research with Factors 1–20
python main.py LMT:XNYS --date 2021-02-11

# Same date with all 30 steps
python main.py LMT:XNYS --date 2021-02-11 --points

# Research using today's date
python main.py LMT:XNYS

# Screen a small list, then run a full analysis on a candidate separately
python main.py --screen --tickers LMT:XNYS,AAPL:XNAS,SAX:XETR --top 5
```

The format is `SYMBOL:MIC`, where MIC identifies the exchange. See [supported exchanges and symbol changes](src/dal/listings.py). Historical runs use `YYYY-MM-DD`. The engine sends the dossier and filing excerpts to Claude and tries to mask the issuer by default, although source text can identify it. Use `--unmask` to show the company explicitly. For programmatic analysis of the result, read `report_data.json` from the generated bundle.

The screener ranks candidates on its own inputs and criteria. Preset membership is based on current or curated lists. Historical screens skip listings whose prices are missing from the cache. To populate prices for a preset, run `python scripts/cache_universe.py --universe sp500_sample` from the repository root. Treat a historical screen as research on the given list, since it is missing historical constituent and delisting coverage.

Budget hours for a cold, full case. The pipeline uses Claude's `opus` alias at `xhigh` and draws on the authenticated account's usage limits or billing. Repeating the same inputs can be faster when model responses are cached. Changes to the prompt, CLI version, model or effort can lead to fresh calls. On a fresh machine, the DuckDB data cache starts cold. Set `AI_STOCK_ANALYST_CACHE_DIR` to a writable directory to control where it lives. Set `AI_STOCK_ANALYST_REPORTS_DIR` to keep outputs from distinct runs separate.

## How it works

```mermaid
flowchart TD
    Data["Dated prices, filings, fundamentals and macro releases"] --> Dossier["Research dossier with provenance"]
    Dossier --> Thesis["Initial company category and thesis"]
    Thesis --> Macro["Factors 1–10: macro, market and industry"]
    Macro --> Micro["Factors 11–20: company and valuation"]
    Micro --> Verify["Points 21–30: optional thesis verification"]
    Macro --> Review["Second model call checks Factors 1–20"]
    Micro --> Review
    Micro --> Report["Report, coverage and run manifest"]
    Review --> Report
    Verify --> Report
```

- **Initial thesis.** The classifier proposes an investment category, direction where applicable, catalysts and conditions that would invalidate the thesis. It can include an initial target, stop and CRV, the report's name for the reward-to-risk ratio.
- **Evidence and checks.** Claude writes from a prepared dossier. Each factor records its premises, conclusion and data gaps. Calculations and source references have integrity checks. A second model call reviews the evidence and reasoning for Factors 1–20, with a revision and recheck when warranted. Unresolved findings can stay in a `FLAGGED` answer. Points 21–30 are outside this second review.
- **Valuation and carry-forward.** Factor 15 can call a DCF calculator on its stated assumptions. When it selects a central scenario, that valuation feeds Factor 17 and, when run, the verification points. The report retains the initial thesis as well. Most steps use their prepared inputs. Factor 15 has evidence-fetching tools by default.
- **Forensics.** Factor 19 can surface a Beneish M-Score red flag above −2.22. The flag is one finding in the report. The analyst reviews it with the filing and the rest of the evidence.
- **Method design.** The tracked [method specification](src/router/data/homm_method_spec.json) supplies the rubrics. The six worked cases are used to compare reasoning against Homm. Scores, weights and overall position verdicts were removed in October 2026. The [architecture rules](.agents/rules/01-architectural-principles.md) document how to keep measurements grounded and method changes applicable across companies.

### Homm's 30 steps

The page [The 30 steps in detail](docs/30-steps.md) goes through every step: Homm's questions as Claude receives them, what the engine measures first, where Claude has to judge, and the pages where Homm works the same step in his six cases.

| # | Factor | # | Factor or verification question |
| --- | --- | --- | --- |
| 1 | Sector wind and market environment | 16 | Catalysts |
| 2 | Market demographics | 17 | Long or short the whole company |
| 3 | Money flows and valuation multiples | 18 | Downside protection and hedging |
| 4 | Key macro correlations | 19 | Insider action and transparency |
| 5 | Market bands and mean reversion | 20 | Margin squeeze or expansion |
| 6 | Industry success factors | 21 | Bottom-up reward-to-risk ratio |
| 7 | Macro reward to risk | 22 | Probability of success |
| 8 | Global input cost trends | 23 | Greenblatt screen |
| 9 | Government involvement | 24 | Time horizon and catalyst timing |
| 10 | Ideology, leadership and ESG | 25 | Good business versus good trade |
| 11 | Peer valuation | 26 | Expectations priced in, including reverse DCF |
| 12 | Value creation or destruction | 27 | Cognitive-bias check |
| 13 | Pricing power and moat | 28 | Alpha potential |
| 14 | PEG opportunities | 29 | Legal information edge |
| 15 | DCF and sum-of-the-parts valuation | 30 | Portfolio fit and risk contribution |

## Reading a report

Open `reports/<ticker>_<date>/full_report.md` first. The same folder can contain `report_data.json`, charts, raw data in `fetched_api_data/`, saved source documents, the Excel workbook, a PDF and `run_manifest.json`. The manifest identifies the code version, model, input provenance, step cache use and output hashes.

1. **Check the scope.** Read the listing, date, run status and coverage. Confirm that Points 21–30 are present if you asked for them. A factor-only report may still label Factor 15's revised target as one “the points verified.” Use the presence of the verification sections or the JSON `verification_points` field to confirm what ran.
2. **Read the thesis and review the evidence.** Look at the catalyst and the condition that would invalidate the thesis. In the coverage section, check missing inputs and `FLAGGED` or `NOT_CHECKED` findings. Follow the underlying filings and provider data for the claims the thesis depends on.
3. **Reconcile the valuations.** The initial target can come from the DCF or fall back to a historical or peer P/E multiple. The revised target, when present, is Factor 15's selected scenario. Compare its assumptions with the initial model and other scenarios. The stop uses a default distance of the larger of three times the 20-bar ATR and 10% of the reference price, when ATR is available. The ratio divides the price move to target by the distance to the stop, taking direction into account. Use the same currency and share basis for all three prices.
4. **Read verification as research.** Point 21 examines the payoff ratio. Homm's manual asks whether it reaches 3:1. Point 22 discusses the probability of the thesis, and the remaining questions cover timing, expectations, bias and portfolio fit. The report ends at analysis, including when a ratio clears 3:1.

The [archived Lockheed report](reports/review_2026-10-25/engine_runs/LMT_2021-02-11/full_report.md) shows why the two targets matter. The initial DCF was USD 495.53 with a 4.6:1 ratio. Factor 15 selected USD 294.16 on different assumptions, giving a −1.3:1 ratio for the same long thesis. Read Factor 15's assumptions and then Point 21. This example is from an October 2026 run and illustrates the report format and valuation flow.

| Step status | What it tells you |
| --- | --- |
| `EVALUATED` | The step answered its question. Some supporting inputs may still be missing. |
| `NOT_COMPUTABLE` | The company's figures make that measure inapplicable or impossible to calculate. |
| `NOT_EVALUABLE` | The sources available to this run lack the evidence for an answer. |
| `INCOMPLETE` | The engine could not get a usable answer after retrying. The run is also marked incomplete. |

A run marked `COMPLETE` can contain `NOT_EVALUABLE` steps and unresolved findings. The integrity badge refers to checks on the audit trace. Coverage and evidence quality are reported separately.

## Data coverage and dating

| Source | Used for | Dating or coverage caveat |
| --- | --- | --- |
| SEC EDGAR | Financial statements, annual and interim filings, current reports, insiders, fund holdings and peer discovery | Uses filing dates and available filings. Foreign issuers can have different filing coverage. |
| Company investor relations, ESEF and local filing corpus | Annual reports outside SEC coverage | Coverage depends on finding an issuer-specific document from the relevant period. |
| Yahoo Finance | Daily prices, corporate actions, multiples and market comparisons | Historical prices can reflect splits after the analysis date. Review the share-basis note before comparing them with as-traded prices. |
| FRED and ALFRED | Domestic and foreign macro data, rates and FX | A vintage is used where available. Otherwise the latest file can include revisions and the observation's period end can precede its release. Review `fred_series_basis` in the manifest. |
| World Bank, BIS, CBOE and Shiller data | Demographics, FX, volatility and long-run market history | Release and vintage coverage varies by series. |
| Federal Register and USAspending | US policy and government exposure | Coverage is mainly US. |

Paid feeds such as Bloomberg and GuruFocus are absent. Historical consensus, short interest, options volatility, industry-level demand and costs, and local insider records are uneven. Data gaps tend to be wider for smaller and non-US issuers. The [sourcing plan](docs/SOURCING_PLAN.md) and [foreign filing specification](docs/FOREIGN_FILING_SOURCING_SPEC.md) document the provider work.

## Validation and limitations

### What has been measured

- **Research quality.** The November 24–25 comparison of six historical cases used two readers and adjudication. Of 120 factors, 33 fully aligned with Homm, 64 partially aligned and 23 diverged. The readers judged 96 of 120 sound on the evidence available to the engine. Of the 87 partial or divergent answers, the audit attributed 23 to public evidence the engine missed and eight to a reasoning or input problem. The comparison used earlier November captures.
- **Latest six-case capture.** On November 26, commit `7fbe119` ran Factors 1–20 for all six cases with Step 1's optional filing input enabled. All six runs completed, although the blockescence plc case had 15 factors without enough evidence. Step 1 matched Homm's initial direction in three of six cases and category in one of six. Oatly flipped from short to long across two identical prompts. The full content comparison of those captures is pending.
- **What works best.** The report is useful for locating dated evidence, reviewing calculations, comparing peers and inspecting the DCF assumptions that drive the thesis. Historical case comparisons assess the quality of that reasoning. The tool is built for research and leaves the entry to the trader, so no entry strategy has been backtested.

The [November research handoff](research/2026-11/README.md) includes the audit summary, six-case capture notes, run manifests and links to the tagged experiment snapshots. The [October case review](reports/review_2026-10-25/STATUS.md) documents the earlier baseline. Since that review, the report has gained dated peer rows and the Beneish checks use a single −2.22 threshold. The old signal study and historical backtester were removed in October 2026.

The [run inventory](reports/analysis-run-inventory.md) records the symbol, execution date, analysis date and engine commit for saved company reports, with separate tables for launch logs and experimental captures.

### Open issues for traders

| Issue | Effect on use |
| --- | --- |
| [Point 22 short payoff signs](src/workflows/verification/step_22_win_probability.py#L102) | For a short from 100 with a target of 70 and stop of 110, the model gets −30% if right and +10% if wrong. The short position's payoff is +30% and −10%, before costs. |
| [Factor-only report can imply the points ran](src/pipeline.py#L808) | A Factor 15 target may be labelled as verified even when `--points` was omitted. Check the actual verification sections. |
| [Point 30 uses market beta](src/workflows/verification/step_30_portfolio_covariance.py#L86) | It has no holdings or weights, so it cannot calculate the position's effect on a real portfolio. |
| [DCF scenario selection](src/router/carry_forward.py#L296) | The central scenario is model-selected and can change on repeat runs. It can move the ratio across the hurdle. SOTP remains mainly a research question. The pipeline currently leaves its SOTP schedule empty. |
| [Macro fallback to revised data](src/dal/macro_regime.py#L781) | Period-end fallback can admit a later revision or an observation published after the analysis date. This affects clean historical validation. |

### Work remaining

1. Correct the short-payoff signs and report wording, then validate Points 21–30 independently.
2. Compare the November 26 captures against the course using the updated method. Repeat decisive model calls and test additional companies outside the six cases before changing experimental defaults.
3. Close the largest evidence gaps in dated sector data, foreign issuer filings and insider records, then remeasure the affected factors.
4. Portfolio-aware verification would require actual holdings, weights and a benchmark. An entry workflow would also need explicit timing, sizing and execution rules and a trade-level validation of those rules.

## Reproducing the case comparison

The original [Total Return Academy materials](https://investment-master-society.com/en/total-return-academy/) are obtained through the publisher. Use copies you are licensed to use. Put each original case file under the ignored `freehomes/` directory, retaining these filenames. `course-pdf-34.pdf` is the method manual used for source review. The case extraction workflow uses the six case PDFs below. A standard stock run reads the tracked rubric JSON.

| Case key | Listing | Analysis date | Case file |
| --- | --- | --- | --- |
| LMT | `LMT:XNYS` | 2021-02-11 | `course-pdf-37.pdf` |
| CCJ | `CCJ:XNYS` | 2019-12-01 | `course-pdf-38.pdf` |
| M8G | `BCK:XETR` | 2018-06-09 | `course-pdf-41.pdf` |
| SAX | `SAX:XETR` | 2019-05-28 | `course-pdf-39.pdf` |
| OTLY | `OTLY:XNAS` | 2021-08-21 | `course-pdf-36.pdf` |
| ATEC | `ATEC:XNAS` | 2021-10-20 | `course-pdf-40.pdf` |

```bash
python scripts/extract_homm_case_text.py
PYTHONPATH=. python scripts/step_harness.py capture --variant review --only LMT
PYTHONPATH=. python scripts/compare_step_reasoning.py --variant review --case LMT --step "Factor 15"
```

Add `--points` to `capture` to compare verification questions too. The extractor saves text and page images in `reports/homm_case_text/`, since many of Homm's key charts and tables are images. The comparison displays the corresponding Homm and engine sections. Read the underlying pages for charts, assumptions and currencies.

## Configuration and troubleshooting

| Setting | Default or use |
| --- | --- |
| `HOMM_STEP_CHECK` | On for Factors 1–20. Set to `0` to disable the second reader. |
| `HOMM_CARRY_FORWARD` | On. Set to `0` to disable carry-forward of earlier conclusions and Factor 15's target. |
| `HOMM_STEP_TOOLS` | Factor 15 by default. A list such as `Factor 6,Factor 15` replaces that selection. `all` enables the ordinary tool path across steps. |
| `HOMM_STEP1_EVIDENCE` | In `7fbe119`, defaults to `figures`. Optional `filing` or `tools` variants change how Step 1 reads the annual report. |
| `HOMM_DCF_FORECAST_YEARS` | 10 by default. The baseline uses a defined forecast and growth fade, so check the assumptions printed beside the result. |
| `HOMM_LLM_STEP_CACHE` | On. Set to `0` for fresh model responses, or set `HOMM_LLM_STEP_CACHE_SKIP="Factor 15"` to rerun selected steps. |
| `HOMM_SCENARIO_RANGE`, `HOMM_CATEGORY_CONDITIONS` | Experimental. Off by default. Set to `1` to include multiple Factor 15 scenarios or Point 24 category conditions, respectively. |

- **No qualitative layer or a run is incomplete.** Check that `claude` resolves on `PATH`, the account is signed in, and model usage is available. The report identifies the steps that could not be authored.
- **Sparse data or a thin historical screen.** Check the configured SEC contact, FRED key, data cache and provider status. The report names evidence gaps. A dated screen needs prices in the cache.
- **No report PDF.** Check `pdflatex` and the TeX installation. Use the Markdown or Excel report while diagnosing the export.

## Development

```bash
python -m pytest tests/ -q -m "not live and not slow"
pyright
python -m pytest tests/ -q -m "not slow"
```

CI runs static checking and the offline tier against an empty provider cache. Offline tests set up their own simulated filing contact where needed. The last command also runs live-provider checks and can take considerably longer. These checks cover implementation behavior. The historical case audit covers the model's research content.

| Path | Purpose |
| --- | --- |
| [main.py](main.py) and [pipeline](src/pipeline.py) | CLI and analysis orchestration |
| [Workflows](src/workflows/) | Macro factors, company factors and verification points |
| [Data layer](src/dal/) | Provider access, dating, provenance and DuckDB caches |
| [Router](src/router/) | Rubrics, Claude transport, evidence tools, reviewer and carry-forward |
| [Analytics](src/analytics/) | Valuation, reward to risk, financial schedules and peer analysis |
| [Run manifest](src/run_manifest.py) | Model, version, provenance and artifact records |
| [Scripts](scripts/) and [tests](tests/) | Case comparison, provider tools and test coverage |

[CLAUDE.md](CLAUDE.md) holds the project rules, the run procedures and every switch with its default. The [engine notes](docs/engine-notes.md) record the dated findings and decisions behind them, and the [follow-ups](docs/follow_ups.md) list known gaps. The [architecture rules](.agents/rules/01-architectural-principles.md) define the evidence and measurement standards.

## About this copy

This repository is a public copy of the project as of 21 December 2026, without its change history. Commit numbers mentioned in the documents refer to that history. Homm's course material isn't included: neither his case PDFs nor the English summaries of his six cases.
