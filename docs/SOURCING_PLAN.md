# Sourcing plan: more and better evidence for every step

Status on 2026-12-19: **partly built.** Written 2026-10-09 from a review of the
data layer, the step prompts, Homm's six case studies and the terms of the
candidate sources. The text below is kept as written; this table says what exists.

| Part | Built | Not built |
|---|---|---|
| Phase 0 | filing lengths measured (2026-10-12) | the coverage tally, put off the same day (user decision) |
| Phase 1 | all of it (2026-10-12) | |
| Phase 2 | 8-K and 6-K, 10-Q, DEF 14A and ALFRED (2026-10-14); N-PORT fund flows (2026-10-15, `src/dal/fund_flows.py`); peers' operating margins as filed (2026-10-16); IMF government debt and net lending through ALFRED (2026-11-11) | the text of the peers' filings as a step's input; Form D and SEC comment letters; the ECB and Bundesbank APIs; the IMF's World Economic Outlook editions; CBO and Census; openFDA and ClinicalTrials.gov; PatentsView; EUR-Lex and the Bundestag's DIP |
| Phase 3 | insider registers (2026-10-18, `src/dal/insider_registers.py`): Sweden for any date, Germany only for an analysis dated today; Canada's SEDI refuses automated access | the industry statistics registry; FINRA Reg SHO; SEC fails-to-deliver |
| Phase 4 | | all of it |
| Phase 5 | | all of it: the foreign-filing fetcher still searches through DuckDuckGo |
| Track B | the today-only tag and its guard (item 1.6) | the snapshots, the daily job and the new sources |

One premise has changed since: a step can be given date-locked tools
(2026-10-15, `src/router/step_tools.py`). By default only Factor 15 has them.

## Why

The step model cannot look anything up: every step runs with `--tools ""`
(`src/router/cli_client.py:98`). It knows the dossier and its own memory. For a
historical run that memory contains the future; for a live run it ends at the
model's training cutoff. Either way, every dated document the dossier gains is
evidence the model no longer has to supply from memory.

What Homm himself reads, counted from the six case-study extracts in
`reports/homm_case_text/`: 328 figure and table credits, 30 of them his own
calculations, naming 42 outside sources; his prose names 11 more, 53 in all.
Bloomberg (87 credits), GuruFocus (74) and FRED (58) carry three quarters of the
outside credits (219 of 298) and are the only sources used in all six cases.
Everything else is industry-specific and appears in one or two cases. The engine
already reproduces most of his FRED panel and his market valuation bands. The
gaps are company events, interim reports, ownership, insiders and policy outside
the US, macro vintages, and industry statistics.

## Two tracks

| | Track A: historical runs (`--date`) | Track B: live runs (no date) |
|---|---|---|
| A source may be used if | its publication date is established in code and is on or before the analysis date | it is free and its terms allow this use, dated or not |
| Validated by | the six case studies (`case-eval` skill) | a prospective log only (see Track B) |
| Web search | discovery only, fixed query templates | discovery and news, model-chosen queries allowed |

Every Track A source is usable live. The reverse never holds.

## Rules every source must meet

1. **Free and permitted.** No cost, and its terms and robots.txt allow automated
   retrieval and analysis by an AI model. Checked before building and recorded in
   the module docstring with the date checked. No crawler that evades bot
   protection, in either track.
2. **Dated (Track A).** The publication date comes from the document or its
   publisher: never a period end, a URL folder, a search result's `page_age` or a
   last-modified header. A document whose date cannot be established is
   unusable, not "probably fine" (`FOREIGN_FILING_SOURCING_SPEC.md`).
3. **Its own provenance tag**, checked by every consumer; an unknown tag reads as
   UNAVAILABLE (`fabrication-audit` skill, step 4).
4. **Stored and pinned.** The fetched bytes are cached with a ledger entry and a
   pin, the foreign-filing fetcher's pattern (`LEDGER_PATH`, `PINS_PATH`,
   `record_document_use` in `src/dal/foreign_filing_fetcher.py`), so quotes can
   be verified and runs repeat. Each source is recorded in `run_manifest.json`.
5. **Labelled for what it is** in the dossier: filing, official statistics,
   forecast by a named firm, news, or today-only snapshot.
6. **Chosen by rule, not by case.** A source is added because a step's analyst
   questions need it for any company, never because a case study needs it or
   because Homm cited it there. The six cases are the held-out test set; copying
   his evidence choices into the engine would leave the validation measuring
   nothing.
7. **Works for any listing**, or degrades to UNAVAILABLE.

## Phase 0: measure first

- **Coverage tally.** Every step records its evaluability and its
  `unavailable_inputs`. Tally them across the six cases (step x case x missing
  input) to rank sources by how many step-case pairs each would unblock. That
  ranking orders Phases 2 to 4. Needs the SSD with the cache mounted; a cold
  six-case run takes 4 to 12 hours.
- **Truncation.** Measure the full length of Items 1, 1A, 7 and 15 against the
  caps for the SEC-covered cases. Needs `.env` with
  `AI_STOCK_ANALYST_SEC_CONTACT`.

### Measured 2026-10-12

Coverage tally: not yet run (user decision 2026-10-12: no six-case run for
now). Truncation: `scripts/measure_filing_truncation.py`, each case's filing on
its own date, the caps in `SECTION_CAPS` (`src/dal/sec_text_fetcher.py`).
BOUNDED sections end at the next heading; WINDOW sections are found by content
and are a fixed length from where they start, so they have no end to measure.

| case | filing | Item 1 | Item 1A | Item 7 | Item 15 |
|---|---|---|---|---|---|
| LMT | 10-K filed 2021-01-28 | 15,000 of 21,867 (69%) | 15,000 of 100,445 (15%) | 20,000 of 149,348 (13%) | 10,000 of 16,668 (60%) |
| ATEC | 10-K filed 2021-03-05 | 15,000 of 89,657 (17%) | 15,000 of 72,601 (21%) | 20,000 of 50,372 (40%) | 10,000 of 106,682 (9%) |
| OTLY | 424B4 filed 2021-05-21 | window 15,164 | 15,051 of 178,523 (8%) | 15,417 (see below) | absent |
| CCJ | 40-F filed 2019-03-29 | window 15,107 | window 15,000 | window 7,972 | window 10,000 |

Two findings beyond the caps. They matter more for 1.4, because they show the
section boundaries cannot be trusted for every genre:

- **CCJ's windows are mostly the wrong text.** "Item 1" is the first 15,000
  characters of the Annual Information Form: its cover and table of contents.
  "Item 1A" is the audit committee's charter ("risk factors. The external
  auditors shall report to the committee ..."), the one place the AIF uses the
  phrase. "Item 7" is the MD&A's last three pages (accounting standards), found
  by its running page header.
- **OTLY's "Item 7" is a risk factor**, the one that names the MD&A ("... and
  Results of Operations -- Liquidity and Capital Resources -- Credit
  Facilities. The ADSs sold in this offering ..."). Its end anchor matches any
  "business " in prose. OTLY's Item 1 starts at the real Business section.

So 1.4 should select each step's passages from the whole filing text, not only
from the parsed sections.

(Superseded by the user's decision the same day: no cut at all -- every step
reads the whole filing, item 1.4 below.)

### Measured 2026-10-12: does the whole filing get read from cache?

Lockheed's whole 10-K (496,662 characters, about 159,000 tokens), `claude -p`
2.1.123 with the router's alias `opus`, one-word answers at low effort, a fresh
nonce per layout so no layout could hit another's cache:

| layout | 2nd call read from cache | 2nd call written | API-equivalent cost, 1st -> 2nd call |
|---|---|---|---|
| the identical prompt twice | 159,323 | 0 | $1.11 -> $0.19 |
| filing + a different question, one user message (today's layout) | **0** | 159,322 | $1.00 -> $1.00 |
| filing in the system prompt (`--system-prompt-file`), question as the user message | **159,185** | 146 | $1.00 -> $0.08 |

So the steps as they are now reuse nothing; with the filing in a system prompt
that is identical for every step, each step after the first pays about 8 % of
the first. The CLI writes its cache with a one-hour TTL (`ephemeral_1h_input_tokens`),
renewed on every read, so a run's steps stay warm. Two side findings: the alias
`opus` resolves to `claude-opus-4-7` on this CLI version (each call also makes a
small `claude-haiku-4-5` call), and the step cache keys on the alias, not on the
model it resolves to.

## Phase 1: use what is already fetched (no new provider)

| # | Change | Where |
|---|---|---|
| 1.1 | Stop naming sources that are never opened: the prompt's "S7: USPTO Registered Patents Portfolio", and citation labels for 13F, FINRA short interest and USPTO. Connect each or rename it to what is actually read. | `src/router/prompts.py:106` and `:430`; `src/workflows/micro/step_16_catalysts.py:250`; `src/workflows/micro/step_18_hedging_quality.py:430`; `src/workflows/verification/step_29_legal_info_edge.py:152` |
| 1.2 | Verify quotes against document text only, not against the engine's metric lines or the classifier's hypotheses. Take source type, URL and date from the document the quote was found in, instead of labelling every quote `SEC_10K`. | `src/router/llm_router.py:54`; `src/workflows/_step_kit.py:190` |
| 1.3 | Carry form type, period, filing date, URL and age on the analysis date for each filing into `SECFilingSections` and the dossier header. | `src/dal/sec_text_fetcher.py:62-83`; `src/dal/dossier.py:443` |
| 1.4 | ~~Give each step the passages that match its questions, within a budget.~~ Changed by the user (2026-10-12: "I don't want to cap characters because info is lost then"): no cut at all. Every step, the company profile and the forensic auditor read the WHOLE filing text (the interim report too, where one is used); prompts reach the CLI on stdin, since a whole filing exceeds an argument list. Done. Follow-up, to measure before building: put the filing, identical for all 30 steps, where the prompt cache reuses it (the CLI's JSON reports cache reads), since a step prompt grows from about 24k tokens to 125k-575k. | `src/dal/sec_text_fetcher.py`, `src/dal/foreign_filing_fetcher.py`, `src/dal/dossier.py`, `src/router/forensic_auditor.py`, `src/router/cli_client.py` |
| 1.5 | Measure Step 5's two missing bands: S&P 500 dividend yield from the Shiller workbook the engine already downloads, and industry P/S from the peer set's revenue and prices. | `src/workflows/macro/step_05_bandranges.py:11-12` and `:136-138`; `src/dal/macro_regime.py:1477` |
| 1.6 | Separate "fetched from a live provider" from "valid only today". `YFINANCE_LIVE` marks both: the dated sector-ETF return at `src/dal/data_fetcher.py:457` carries it. Give today-only values their own tag family, and make a dated run that meets one raise, since that is a programming error. Track B depends on this. | `src/dal/data_fetcher.py` |
| 1.7 | Mark `FOREIGN_FILING_SOURCING_SPEC.md` as built; it still says "spec, not built". | |

## Phase 2: free, dated sources with an API or bulk files

Ranked by expected reach; Phase 0 may reorder them.

| Source | Gives (steps) | Date to gate on | Notes |
|---|---|---|---|
| SEC 8-K with its EX-99 exhibits; 6-K for foreign filers | guidance, acquisitions, auditor changes, restatements, management changes (12, 14, 16, 19, 26) | EDGAR filing date | **Built 2026-10-14** (`SECTextFetcher.current_reports`): every 8-K, 8-K/A, 6-K and 6-K/A filed in the 365 days up to the date, whole (an 8-K with its exhibits 99, a 6-K with all), printed after the annual filing in the cached block, a copy of text already printed named and reduced to its new sentences; listed in `run_manifest.json`. Measured: LMT 12 reports (285k characters), CCJ 12 (1.26M printed, the 40-F's MD&A and statements on a February 6-K shown as copies), OTLY 2 (its Q2 report), ATEC 20 (a change of auditor). Largest block: CCJ, 2.1M characters, about 530k tokens of the model's 1M |
| SEC 10-Q and interim MD&A text | the narrative between annual reports (11 to 20) | filing date | **Built 2026-10-14**, with the 8-Ks (`SECTextFetcher.current_reports`): every 10-Q for a period that ended after the annual report's, filed in the year up to the date, whole; one the annual report covers is not read. ATEC 2021-10-20: Q1 and Q2 2021 (268k characters); LMT: none (its 2020 10-Qs predate its 10-K) |
| SEC DEF 14A proxy statements | management ownership and pay (19) | filing date | **Built 2026-10-14**, the same way: the latest DEF 14A filed in the year up to the date, whole. LMT 2020-03-11 (414k characters), ATEC 2021-04-29 (154k). A foreign issuer files none; Cameco's circular arrives on a 6-K |
| Peers' filings | what other market participants say: competitive verification (13), margins against competitors (20) | filing date | The same fetchers, run on the existing peer set. Step 6 found that the company's own Competition section "made the company's case louder" (`src/workflows/macro/step_06_industry_success.py:411-423`) |
| SEC Form D; SEC comment letters | private funding by industry (3); the SEC's questions about the accounts (19) | filing date; release date | |
| SEC N-PORT | funds' monthly sales and redemptions, i.e. real fund flows (3) | filing date | Verify the flow fields and coverage first: US funds only, public from 2019 |
| ALFRED (FRED's archive of past releases) | US macro as first published (1 to 10) | vintage date | **Built 2026-10-14** (`src/dal/alfred.py`, `macro_regime.fred_series_as_of`): every dated FRED read is the series' vintage of the analysis date -- nothing released after it, no revision since -- for 32 of the engine's 33 series (not the ECB deposit rate, nor any series before its first vintage: those read today's file, said so in the dossier and `run_manifest.json`). Key in `.env` as `FRED_API_KEY`. Closes the publication-lag residual the period-end rule stated |
| ECB Data Portal and Bundesbank APIs | euro-area M2, German credit (1, 3) | observation and release date | The German series map was built from FRED only, and euro M2 left UNAVAILABLE (`src/dal/macro_regime.py:174-181`) |
| IMF World Economic Outlook editions | GDP, debt and deficits as published each April and October (1, 9) | edition date | The World Bank path has no vintages (`src/dal/macro_regime.py:1042`) |
| CBO reports and data files; US Census API | US debt projections (9); population by age (2) | publication date; projection vintage | US federal works, public domain |
| openFDA; ClinicalTrials.gov | dated product recalls; trials registered by a date (13, 29) | report date; first-posted date, never current status | The old trials query searched the ticker string and was removed (`src/dal/models.py:888`) |
| PatentsView | patents granted by a date (13, 29) | grant date | Needs a free API key; matching company names to assignees is the hard part |
| EUR-Lex; Bundestag DIP | EU and German legislation for issuers outside the US (6, 9, 10) | publication date | `src/dal/policy_momentum.py:40-44` |

## Phase 3: free and dated, but website or PDF only

- **Insider trades where Form 4 does not exist.** Foreign private issuers are
  exempt from Section 16 (`src/dal/sec_form4.py:73`), and issuers outside SEC
  have nothing, so Form 4 covers two of the six cases today. Sources: SEDI for
  Canadian issuers; directors' dealings under MAR Art. 19 through the EQS
  archive for German ones. Check both sites' terms first.
- **Industry statistics registry.** A small hand-maintained map from industry
  code to official publishers (for example IAEA PRIS and the OECD-NEA/IAEA Red
  Book for uranium; EIA, USGS, Eurostat), filled by rule for every industry, not
  for the cases. The uranium cash cost is UNAVAILABLE for lack of any
  machine-readable source (`src/dal/models.py:310`).
- **FINRA Reg SHO daily short-sale volume; SEC fails-to-deliver.** Labelled as
  what they are, never as short interest.

## Phase 4: research library (consultancy and institute reports)

What their terms allow, checked 2026-10-09:

| Publisher | Free to read | Automated retrieval | Use in this engine |
|---|---|---|---|
| McKinsey | most published research | forbidden without written permission; the site blocks scripts | forbidden without permission to "develop any software program, model, algorithm, or other generative AI tool" |
| BCG | yes | not addressed in the terms; bot protection blocked some requests | one copy, for personal, non-commercial use |
| Gartner | no (paywalled) | robots.txt blocks AI crawlers, ClaudeBot among them, from parts of the site | none |
| Deloitte, Bain | yes | robots.txt allows their insight pages | terms not yet checked |

McKinsey's terms are quoted from the search index's copy; the live page did not
load from here.

Design:

- **Discovery is automated**: official feeds (McKinsey publishes RSS at
  `mckinsey.com/insights/rss`; confirm it still updates) and templated,
  site-restricted search.
- **Download is by hand**: the workflow writes a queue (title, date, link), and
  you save each file into a watched folder.
- **Ingest is automated**: the date is read from the document, then the file is
  hashed and given a manifest entry (publisher, title, publication date, URL,
  hash, industry tags, legal basis). Same shape as the local filing corpus
  (`filings/manifest.json`, read by `foreign_filing_fetcher._local_documents`).
- **Legal basis, per publisher**:
  - **Permission.** McKinsey routes requests to reprints@mckinsey.com, or to the
    Copyright Clearance Center for academic institutions. Ask explicitly for
    analysis by an AI model, local storage and short attributed quotes: its
    reprint policy excludes edited excerpts and summaries.
  - **The research exception, for non-commercial research.** §60d UrhG lets
    individual researchers copy lawfully accessible works for text and data
    mining (§44b), and §60g stops website terms from restricting that. It does
    not cover evading bot protection (§60d(6)), and only research
    organisations, not individual researchers, may keep the copies afterwards
    (§60d(5)). Confirm with the university library before relying on it.
- **Dossier label**: "FORECAST by <publisher>, published <date>: not a
  measurement". Consultancy outlooks are often written at the top of a hype
  cycle.
- **Filling rule**: a fixed publisher list x industry tag, applied to every
  company. Never add a report because a case needs it, and never add the
  reports Homm cited in the six cases by hand.
- **Expect gaps**: an industry without a report reads UNAVAILABLE. A step must
  not read better or worse because a consultancy happened to publish.

## Phase 5: web search as the discovery step

Tested 2026-10-09 on six items at the case dates. It found institutional
reports, study press releases and dated data pages. It did not find database
records behind search forms (SEDI, directors' dealings by date range) or
paywalled research, and it returned results from before and after the analysis
date mixed together. The tool has no date filter; its only date, `page_age`,
means "when the site was last updated"; page text comes back encrypted and
citations quote at most 150 characters. It costs $10 per 1,000 searches plus
tokens.

- Replace the DuckDuckGo HTML scrape used as the foreign-filing fetcher's search
  step (`src/dal/foreign_filing_fetcher.py:681`).
- Make it a separate call (the API's web search with `allowed_domains`, or
  `claude -p` with only WebSearch enabled) that returns URLs only, never facts.
- Track A uses fixed query templates (company, document type, year). The model
  knows how each case ended; queries it chose would find the warnings that
  proved right and read like insight with hindsight.
- Track B may let the model choose its queries; there is no future to leak.
- Every hit then goes through Rules 2 to 5. The step model keeps `--tools ""` in
  both tracks.

## Track B: today-only sources for live runs

Already used on an undated run: Yahoo's today-only fields (forward P/E
consensus, PEG, short interest, institutional ownership, beta, live price and
market cap), `src/dal/data_fetcher.py:1123-1172`.

Candidates:

| Source | Gives (steps) | Terms |
|---|---|---|
| Yahoo analyst data through yfinance: price targets, recommendations, analyst count, earnings and growth estimates | consensus skew (26), forward growth for PEG (14), information coverage (29) | same provider as the engine's prices; its terms apply equally |
| Yahoo option chains | implied volatility and skew (18, 26) | as above |
| FINRA short interest (current) | positioning (18, 26) | free |
| ETF issuers' daily fund data (shares outstanding, NAV) | fund flows from now on (3) | per issuer; check |
| Web search for current news | catalysts and risks (16, 27) | Phase 5, Track B rules |
| Manual observations: values you read yourself from sites that forbid automation (Glassdoor or Kununu ratings, GuruFocus, Trading Economics) | employee satisfaction (19), and others | entered by hand with URL, date and recorder, tagged `MANUAL_OBSERVATION` |

Rules:

- The today-only tag family and the guard against dated runs (Phase 1.6).
- Snapshot what was fetched, with its fetch time, into the run bundle, so a live
  run can be repeated after the page has changed.
- A separate dossier section: "TODAY-ONLY DATA (fetched <timestamp>)".
- **Validation.** The six cases cannot test these sources, because they are all
  historical. Run each live analysis twice, on core (Track A) sources and on
  core plus today-only sources. Keep the core analysis as the official one,
  record both, and compare both later against what happened. A today-only
  source earns influence on the official analysis only once that log shows it
  helps.
- **Start the clock.** A daily job that snapshots the permitted today-only
  sources turns them into dated history. A year from now, short interest,
  consensus and fund flows exist as of every day since, and Track A can use
  them.

## Not planned

- **Paid feeds**: Bloomberg, Statista, CEIC, CB Insights, Euromonitor, and
  historical consensus, short-interest and options data. These are purchase
  decisions; Phase 0 shows which one would unblock the most.
- **Automated use of today-only pages whose terms forbid it**: GuruFocus,
  Trading Economics, Investing.com, ETFDB, Crunchbase, Glassdoor, indeed,
  Kununu. Manual observations in Track B only.
- **McKinsey content without permission**, and any crawler that evades bot
  protection.

## Definition of done, per source

- [ ] Terms and robots.txt checked; result and date recorded in the module docstring
- [ ] Provenance tag set, and every consumer gates on it
- [ ] Publication-date rule enforced in code (Track A), or today-only tag plus the dated-run guard (Track B)
- [ ] Fetched bytes cached with a ledger entry and a pin; recorded in `run_manifest.json`
- [ ] Dossier label states what the source is
- [ ] Tests: a document published after the analysis date is excluded (the load-bearing test); no source yields UNAVAILABLE; the provenance tag is correct; network tests carry `@pytest.mark.live`
- [ ] pyright at 0 errors; offline tier green
- [ ] Six-case re-run compared with Homm's analysis by its content, and the coverage change reported. The rule or the source is fixed; nothing is tuned toward Homm's conclusions
- [ ] Reviewed adversarially and recorded (`fabrication-audit` and `gap-memory` skills)

## Decisions needed

1. A free FRED API key (for ALFRED) and a free PatentsView key: add both to `.env`?
2. Is this engine non-commercial research for your thesis? That decides whether
   the §60d route applies and whether the work should run under the university.
3. Send McKinsey a permission request, or go through the Copyright Clearance
   Center?
4. Live runs: keep the official analysis on core sources only until the
   prospective log says otherwise?
5. After Phase 0: buy one paid feed, and if so which?

## Order

Sizes are rough: S is about a day, M a few days, L a week or more.

| Order | Work | Size | Why at this point |
|---|---|---|---|
| 1 | Phase 0 | S (needs the SSD and `.env`) | orders everything after it |
| 2 | Phase 1 | M | helps every step on every case; 1.1, 1.2 and 1.6 are correctness fixes |
| 3 | Phase 2, SEC rows | M | the EDGAR access and filing-date gate already exist; reaches the most steps |
| 4 | Phase 2, macro rows (ALFRED, ECB and Bundesbank, IMF) | M | closes look-ahead residuals the code already states |
| 5 | Track B foundations: tag family, guard, snapshots, daily job | S to M | the clock only starts once the daily job runs |
| 6 | Remaining Phase 2 rows; Phase 3 | M to L | in the order Phase 0 gives |
| 7 | Phase 4 library; Phase 5 search | M | needs answers to decisions 2 and 3 |
