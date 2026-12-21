# Engine notes

Findings and decisions that cost real time to learn, by topic. They stood in `CLAUDE.md` until 2026-12-19 and were
moved here word for word. Read the matching section before changing what it covers. Add a new finding to its topic,
with its date. Most files named under `reports/` exist only on the owner's disk.

- [Valuation and prices](#valuation-and-prices)
- [Macro data](#macro-data)
- [Filings, peers and funds](#filings-peers-and-funds)
- [Step tools and fetched evidence](#step-tools-and-fetched-evidence)
- [What a step is asked and shown](#what-a-step-is-asked-and-shown)
- [Switches: what was measured and decided](#switches-what-was-measured-and-decided)
- [Corrections from the case readings](#corrections-from-the-case-readings)

## Valuation and prices

- **Cached prices are split-adjusted to the day they were fetched** -- the
  last day the price store holds for a ticker (one ten-year fetch, never
  re-adjusted); a live fetch is adjusted to today. A filed per-share figure is
  on the share basis of its filing day, so it is divided -- and a share count
  multiplied -- by every split in between (`fundamentals_history`, "THE PRICE
  BASIS"; `_split_factor`, `price_basis_date`). Yahoo records spin-offs as
  splits (GE 2023/2024, Honeywell 2025/2026). Until 2026-10-07 any later
  split dropped the data instead. Since 2026-10-25 the dossier says so beside
  the price when a split followed the analysis date (`share_basis_note`, a
  "SHARE BASIS" line with the price on the date's own basis): Oatly's 2021 close
  read USD 312.60 after its 1:20 reverse split of 2025, USD 15.63 on the day.
- **Filed amounts and prices can be in different currencies.** Statements are in the filer's reporting currency (Cameco: CAD) and prices in the
  listing's trading currency. `data_fetcher.fetch_financial_statements` converts the
  statement *amounts* into the trading currency (`fundamentals_history.
  convert_statement_currency`, FRED H.10 rates: flows at the period average,
  balance items at their own date); ratios stay as filed. Anything that sets an
  amount against a price checks `target_price.same_currency` first, and every
  printed amount carries its currency code (`fx.money`), never a bare `$`. The
  SEC-derived multiple series (P/E, P/B, dividend yield, P/S, EV/EBITDA) keep the
  filed figures and convert the day's USD close into the filer's currency instead.
- **The CAPM's market risk premium is measured**, as course-pdf-11 S6.1
  defines it: the S&P composite's average total return since 1871 (Shiller's
  workbook, the CAPE's source) less the day's 10-year yield -- not a fixed
  number. Each WACC carries a one-line `wacc_basis` saying how it was built.
- **The DCF forecasts `HOMM_DCF_FORECAST_YEARS` years** (`dcf_engine.
  dcf_forecast_years`, 2026-10-16; default 10): his theory recommends "eine
  mittlere Frist (circa drei bis fuenf Jahre)" (course-pdf-11 p.7). The starting
  growth is the filer's last three years of revenue growth, faded to the
  terminal rate over the horizon -- engineering judgment, not his rule: the
  sentences once cited for it occur only in one held-out case. Factor 15 sees
  the schedule's own assumption line (`DCF_MODEL`, carried on the Step 1 thesis
  as `target_price_basis`), or why there is no DCF ("DCF_MODEL: UNAVAILABLE --
  <the first input missing>", `target_price.dcf_operating_inputs_or_reason`).
  The tax rate is the effective one, else the statutory rate the tax note
  states (`compute_point_in_time_tax_rate`, his course-pdf-11 p.9: after a loss,
  a tax recovery, or untagged lines); the gross margin is display only. A
  missing WACC names its missing input in every dossier
  (`wacc_unavailable_reason`). Since 2026-10-17 the schedule projects
  operating working capital (current assets less cash and short-term
  investments, less current liabilities other than current debt), deducts
  short-term investments in the bridge, and in the terminal year raises capex
  to the year's depreciation (D&A less the amortization of acquired
  intangibles) where it is below it.
- **The DCF's bridge and inputs** (2026-11-13, `target_price.dcf_bridge`):
  non-current marketable securities count with the cash (liquid by
  course-pdf-11 p.14's definition; Apple's USD 134.5bn were left out),
  preferred stock and minority interests with the debt, each only where
  tagged at the bridge's balance-sheet date. A year with no combined D&A tag
  takes depreciation plus the amortization of intangibles (Microsoft, Intel);
  a tax note that states the statutory tax only as an amount gives the rate
  as that amount over pre-tax income (Duke, Chevron, AT&T).
- **Total debt is read at one balance-sheet date, by what each tag is**
  (`fundamentals_history._point_in_time_total_debt`, 2026-10-16): the latest
  date a long-term debt figure is tagged, LongTermDebtNoncurrent + DebtCurrent
  (or its parts), LongTermDebt (which includes current maturities) + only the
  borrowings outside it. Each part used to be the first tag with any fact,
  however old: a 2018 short-term tag hid Microsoft's debt, and Home Depot's
  2021 WACC ran on its 2011 debt. Every other balance-sheet figure followed
  the same rule until 2026-10-17 (3M's 2021 cash was its 2017 figure); each is
  now its tags' latest fact by the date, none older than 456 days
  (`_extract_point_in_time_fact`). Since 2026-11-13 (`_compose_debt`, also
  for both debt histories) finance leases count as debt (user decision), a
  filer's own debt-and-lease line or combined debt total composes where the
  plain tags do not (Home Depot, Boeing, AT&T, Oracle had none), commercial
  paper tagged apart counts (Apple's USD 5bn), and maturities not tagged as a
  total are never zero: LongTermDebt less its noncurrent part, or at a fiscal
  year's end the maturity table's year-one principal (Caterpillar's USD
  9.1bn), else unknown. Still out of reach without the face of the balance
  sheet: maturities tagged only per segment in a quarter, short-term loans
  under a long-term element (Coca-Cola), extension lines.

## Macro data

- **Macro series are read as they had been published on the date** (ALFRED,
  2026-10-14): `macro_regime.fred_series_as_of` asks ALFRED for the series'
  vintage of that day -- no figure released after it, no revision made since.
  January 2021's CPI came out on 2021-02-10; on 2021-02-11 the World Bank's
  market-cap-to-GDP series had been published through 2017, where today's file
  gives 2019 -- since 2026-10-25 the Buffett ratio is the Fed's Z1 equities over
  GDP instead (`build_buffett_ratio_series`, quarterly, 176.6% for 2020-Q3 on
  that day), each series converted by its own vintage's units. Where ALFRED has
  no vintage of a series on that day (the ECB deposit rate; anything before its
  first vintage) the reader takes today's file under the period-end rule, and
  the dossier and `run_manifest.json` (`fred_series_basis`) say which.
- **Every country of the exchange table reads its own economy** (2026-10-25, Rule 6):
  `FRED_SERIES_IDS_BY_COUNTRY` fills the country-scoped fields for 19 more countries by the
  OECD's, Eurostat's and the IMF's own codes on FRED (LRHUTTTT{cc}M156S, {ccc}CPIALLMINMEI,
  IRLTLT01{cc}M156N, CSCICP03{cc}M665S, CLVMNACSCAB1GQ{cc} / NGDPRSAXDC{cc}Q ...), a rule applied to
  every country and kept where FRED has the series (probed: vintages from 2019 or earlier, the IMF's
  GDP from 2021-06); a euro country takes the ECB's rate, balance sheet and M3. Hong Kong and
  Singapore have none: UNAVAILABLE. Outside the US the confidence series is the OECD's index (100 = its
  long-run average), and Factor 1 says so instead of applying the Michigan index's bands to it.
- **The issuer's home country beside the listing's** (`HOMM_HOME_COUNTRY`, on since 2026-11-14, user
  decision "both"; `=0` turns it off): where the business address on the issuer's own latest SEC filing
  by the date (its header as filed, `src/dal/home_country.py`, SEC's state and country codes -- "CA" is
  California, "Q8" Norway) names another country than the listing's, Factors 1, 8 and 9 also read that
  economy (`macro_regime.home_country_facts`: phase, central bank, leading indicators; prices and wages;
  the state's finances). Cameco reads Canada beside the US, Oatly Sweden. An issuer filing nothing
  with SEC has no dated address here and keeps the listing's country alone.
- **The US recession test reads the real-time probability, not NBER's dating**
  (2026-10-15): the Chauvet-Piger smoothed probability (RECPROUSM156N) as
  published, recession when it is >= 50%. NBER's flag (USREC) lags turning points
  by months -- as published it stayed 1 until the 2020 trough was announced on
  2021-07-19 -- so it stays in the rationale only. Other countries keep their
  own indicator.
- **Macro inputs added 2026-10-15**, each as published on the date: the credit
  cycle for Factor 1 (SLOOS DRTSCILM, BAA10Y, NFCI), the US federal deficit for
  Factor 9 (12 months of MTSDS133FMS against GDP, FYFSGDA188S), and for a defence
  company world, US, Chinese and Russian military expenditure (SIPRI via the
  World Bank, the latest year published by the date) for Factors 2 and 6.
  Factor 8's wage term is the listing country's wage index like every level
  series (`COUNTRY_SCOPED_FIELDS`, 2026-10-25): the ECI in the US, OECD hourly
  earnings (DEUHOUREAQISMEI) in Germany, UNAVAILABLE where the table has none --
  until then every company read the US ECI. Its financing term names the policy
  rate it read (ECBDFR for Germany), which the line used to call FEDFUNDS.
- **Factor 1 answers two more of his questions from measurements** (2026-10-25): "Wie entwickeln sich
  die Profitmargen der Unternehmen?" -- US corporate profits after tax over GDP, as published
  (`corporate_profit_share_fact`; `CP` had sat unread in the map) -- and the central banks' conduct
  -- the FOMC's median projections as published (`central_bank_projections_fact`; ALFRED's
  `projection_as_of` keeps the projected years after the day). US only; elsewhere UNAVAILABLE.

## Filings, peers and funds

- **SEC's submissions "recent" holds a filer's latest 1,000 filings only**;
  older ones are on paged files (`SECTextFetcher.filing_columns` reads them --
  Huntington Ingalls' 2021 10-K was invisible before). A reader that wants a
  form passes it (`forms=`): reaching the date is not enough, Microsoft's
  "recent" (Form 4s) began after its 10-K and JPMorgan's ran through note
  prospectuses, so neither had an annual report at 2021-02-11 until 2026-10-08.
  The latest annual report on or before the date is read, asked once more when
  SEC is slow or busy, and otherwise its text is UNAVAILABLE -- never an older
  report's (2026-10-25: a timeout on Cameco's FY2018 40-F made a run read the
  FY2017 one and call itself COMPLETE). A 40-F whose exhibits cannot be read is
  unread too; its cover page is not the report.
- **SEC's company-facts API has no dimensional fact**, so no business segment
  figure. Those come from the annual report's own XBRL instance
  (`src/dal/sec_segments.py`), beside the consolidated figure in every step's
  dossier: an outlook given for the segments is not comparable with the
  consolidated margin.
- **An analysis finds its peers at its date** (`src/dal/peer_discovery.py`,
  2026-10-08): the competitors the company's own latest filing names, read by
  code against SEC's register of filers under their names of the day; then
  Yahoo's industry members, first those whose own filings name the company,
  then by revenue with those in the company's SEC industry groups first (the
  code's first two digits, from the filing header as filed). No industry has
  a hand-made list any more -- five of the seven that had one were the cases'.
  Yahoo's members are today's: they put GE (36) and Howmet (33) into
  Lockheed's 2021 group (peer P/E 25.4x for 15.75x); Boeing and Northrop name
  Lockheed and sit in 37 and 38, so the defense primes fill the group first.
  SEC's codes alone are too coarse to make a group (six codes for the primes).
  The pipeline calls `DataFetcher.with_discovered_peers`; `fetch_market_data`
  alone (the screener) uses the sector lists. Since 2026-10-16 the peers are
  also compared one by one: Factor 20 sees each one's operating margin as
  filed, for a fiscal year within six months of the company's
  (`data_fetcher._peer_operating_margins`), and Factor 18 looks for its hedge
  among them and the comparison ETF by price correlation
  (`step_18._factor18_peer_and_index_search`), the sector lists only where no
  peers were found.
- **An analysis reads its federal regulators from its own filing**
  (`src/dal/federal_exposure.py`, 2026-10-08): the agencies the Federal
  Register lists that the latest annual report names most, and the federal
  government as a customer where the 10-K's XBRL tags it at 10%+ of revenue
  (ASC 280's major-customer line) -- else where USAspending's contracts to the
  company (its exact parent recipient, never a text search) reach 10% of its
  revenue; the payer is the agency that funded the most. The hand-made
  industry table it replaced covered five industries -- five of the six
  cases' -- and read a railroad against the Department of Defense.
  `DataFetcher.with_policy_exposure`, like the peers, runs for an analysis only.
- **Money flows are read from the funds' own filings** (`src/dal/fund_flows.py`,
  2026-10-15): Factor 3 gets the comparison ETF's net flow (sales + reinvested
  distributions - redemptions) over its latest quarter public on the date, from
  SEC Form N-PORT, and its rank among the 22 sector and industry ETFs the engine
  maps. A price return is not a flow; it stays beside it as price performance. A
  European UCITS fund or a unit trust (SPY) files no N-PORT, and public filings
  begin in 2019: UNAVAILABLE, with the reason. A redemption is money going out
  whatever sign its filer gives it (`fund_flows.month_net_flow`, 2026-10-16):
  Global X, U.S. Global and, in 2019, VanEck enter them as negative numbers, and
  until then their outflows read as inflows.

## Step tools and fetched evidence

- **A step can fetch the evidence it asks for** (`HOMM_STEP_TOOLS="Factor 6"` or `all`;
  `src/router/step_tools.py`, 2026-10-15; by default only Factor 15 has them, and a value names
  the steps instead of the default, so keep `Factor 15` in a list): eight date-locked tools
  (FRED's catalogue as of the date -- `fred_search` -- and any series as published, World Bank, any
  filer's annual-report section, any filer's annual figures, EDGAR full-text search, N-PORT flows, any
  security's or index's prices to the date -- `market_prices`) served to the step's `claude -p` call over
  MCP. No tool takes a date; every call and its whole result is logged, cached with the answer, read by
  the check, and a fetched filing section is quotable under its own filer and date. The check itself gets
  no tools. A call that uses every tool round (`MAX_TURNS`) without answering is not run again -- that
  repeated every fetch -- but resumed once, without tools, for the answer (`ClaudeCLIMaxTurns`). Rule 6
  (2026-10-25) makes fetching the direction for Factors 1-20; until that is measured, the default still
  names Factor 15 alone.
- **The CLI withholds a tool result above its token limit, and the call log does not show it**
  (2026-10-25): above `MAX_MCP_OUTPUT_TOKENS` (default 25,000, counted exactly; unset, a remote setting
  can move it) the model gets one error line in place of the result, while the server logs the result as
  served. 21 filing sections were withheld so in one afternoon's tests. The client pins the limit
  (`step_tools.RESULT_TOKEN_LIMIT`) and the server serves any longer answer in parts of at most
  `PART_CHARS` (40,000 characters; a 10-K's financial statements measured 0.36 tokens a character). What
  the model received is in the CLI's own session transcript (`~/.claude/projects/<cli cwd>/<session>.jsonl`),
  not in the call log -- read that before calling a fetch delivered.
- **Factor 15 runs the DCF on its own assumptions** (2026-10-17; on by default since 2026-10-18,
  `HOMM_STEP_TOOLS` names Factor 15 when unset, `HOMM_STEP_TOOLS=0` turns every step tool off):
  the tool `dcf_valuation` (`router/step_tools.py`) is the
  engine's schedule on the company's measured inputs, bound by the step
  (`bind_valuation`) so the model never names the company; what it sets is
  listed in every answer, which is a scenario, never a measurement. The
  engine's measured DCF sets Step 1's thesis target and CRV; with
  carry-forward (below) the scenario Factor 15 names becomes the target the
  later steps verify.

## What a step is asked and shown

- **Step 1 classifies into his investment categories** (2026-11-25; course-pdf-32 S3-4, the overview
  table p.30): the eight long and four short the screener uses, his currencies column left out (a
  currency position is not a company), each described in the prompt as his table describes it; the
  category decides the direction. It had offered "12 Florian Homm Archetypes", three in no chapter of
  his course (a government contractor -- one held-out case's business --, a conglomerate, a margin
  squeeze), without his interest substitutes; and eleven "Florian Homm patterns" in none either, which
  every step's dossier printed. The offline fallback reads measured figures only (no industry rule).
- **What Step 1 is shown beyond its figures waits behind a switch** (2026-11-25, `HOMM_STEP1_EVIDENCE`):
  `figures` (unset) as before; `filing` -- the dossier's own document (`dal.dossier.company_filing`), read
  once before Step 1 and handed to the dossier, masked as the dossier is, so the system prompt is the
  thirty steps' own; `tools` -- the date-locked tools, with the company's own filing bound to
  `annual_report_section` (also a report outside SEC). Where the data layer measured no figure, Step 1
  had classified blind. Measured once on the six cases and three companies outside them (record:
  `reports/eval_2026-11-24/ENGINE_CHANGES_2026-11-25.md`, "Evening"); the default is undecided.
- **A step sees only the parts of the Step 1 thesis its question is about**
  (`_step_kit.VALUATION_STEPS` / `THESIS_STEPS`, 2026-10-15): target, stop and
  CRV for the valuation steps; the classifier's catalyst and kill-factor
  hypotheses for Factor 16 and Points 22, 24, 26, 27. Every verification point
  carries `homm_method.POINT_SCOPE`, and `POINT_FILING_SCOPE` (2026-10-16): the
  factors already weighed the filing, so a filing fact enters a point only where
  the point's own question turns on it (`HOMM_POINT_FILING_SCOPE=0` asks without
  it). `HOMM_TOP_DOWN_FILING=0` withholds the
  filings from Factors 1-10 (a measurement switch; default on).
- **The macro steps are asked about the economy, the market and the industry**
  (2026-10-16, on by default after Lockheed and Cameco were measured both
  ways): Factors 1-10 are told their subject, the company one member of its
  industry (`homm_method.TOP_DOWN_SCOPE`, course-pdf-34 S4.1.7), and each
  premise explains how its fact moves them rather than the company's margins
  (`prompts.TOP_DOWN_DOSSIER_LINES`). `HOMM_TOP_DOWN_LENS=0` asks the old way,
  byte-identical to before, so the cached answers of earlier runs replay.
- **The analysis carries itself forward** (`src/router/carry_forward.py`, 2026-10-17; on by default
  since 2026-10-18, measured on both cases, [research handoff](../research/2026-11/README.md#retained-lens-decisions); `HOMM_CARRY_FORWARD=0` turns it off). Until then no step saw what an earlier step concluded: the points
  verified Step 1's thesis, written before any factor ran. With it on, Factors 11-20 are shown the
  bottom lines of Factors 1-10, Points 21-30 those of Factors 1-20 (Point 27 also the points before
  it; his S4.3.7), and every step from Factor 11 on can call `earlier_step` for any earlier step in
  full -- premises, figures, measured inputs, the check's findings, its tool calls. Where Factor 15
  (with its DCF tool) names a `central_scenario`, the engine recomputes it and it becomes the target
  Factor 17 and the points verify, labelled a scenario with the measured DCF beside it; Point 26's
  reverse DCF inverts it -- only where Factor 15 runs with its DCF tool; without it the target stays
  the measured DCF. Off, every prompt is byte-identical to before (verified by a full cache replay).
- **What the step check looks for besides its questions** (`src/router/step_check.py`). Since 2026-11-13 a passage of five or more
  words the answer puts in double quotation marks must occur in what the step
  was given or fetched: the engine lists one that does not to the check, as it
  lists an unmatched figure, and marks it where it stands in the answer kept
  (`step_check.unmatched_quotes`; a step that fetched a long filing in parts
  had quoted parts it never fetched). Single marks count as well, apostrophes and a
  passage marked "(translated)" do not (2026-11-14). The marks, an ellipsis at either end and a
  closing period inside them are not the document's words (2026-11-14: the one
  mark of the 11-13 run, on a 40-F sentence, was false), and the figure matcher
  reads a comma-decimal text's numbers in the inputs ("18,5 Prozent", "1.234,5
  Mio."): 205 of one German company's 312 "unmatched" figures were its own.
- **The audit is a test** (`tests/test_model_text_audit.py`, 2026-11-25): a sentence of the model's
  text naming Homm cites his method or theory or is listed as read in
  `tests/data/reviewed_model_text.json`; src/ cites no held-out case except to record a removal; the
  case industries' words stay where they were read. A case's sentence reworded without any of these
  is for a reader: before each evaluation run, `scripts/audit_model_text.py --since <last reading>`
  lists the model's text added since, to set beside the case sections.

## Switches: what was measured and decided

`CLAUDE.md` lists all 30 with their defaults today. These notes say why.

- **Five elements of his method are on by default since 2026-10-23** (measured in phase 4 on the
  cases and three companies outside them, user decision; [research handoff](../research/2026-11/README.md#retained-lens-decisions); each `=0` turns it off):
  `HOMM_SECTOR_ROTATION` gives Factor 1 his whole sector-rotation table by phase (course-pdf-29
  S5.2-5.3 pp.36-38) in place of the engine's sector bucket; `HOMM_PAIR_TRADE_RULE` gives Factor 18
  the pair short's two functions (course-pdf-31 p.9) and the peers' operating margins as filed;
  `HOMM_CURRENCY_MOMENTUM` gives Factor 6 the BIS broad effective exchange rate of the reporting
  currency, as published (his category "Währung", course-pdf-34 S4.1.6 p.13), or of the currency
  Yahoo states where no statement was read; `HOMM_INSIDER_REGISTERS` gives Factor 19 the insider
  register of the listing's country outside SEC Form 4 (`src/dal/insider_registers.py`):
  Finansinspektionen for Sweden (any date), BaFin for Germany (only an analysis dated today -- it
  keeps 12 months), SEDI for Canada (refuses automated access: UNAVAILABLE);
  `HOMM_ETF_BY_HOLDINGS` chooses the fund Factors 3, 4 and 18 read the industry through from the
  funds' own holdings as N-PORT had made them public on the date, in place of the hand-made
  industry table (`src/dal/fund_holdings.py`, SEC's quarterly N-PORT data sets, from October
  2019): the exchange-traded fund holding the company that has the largest share of its net assets
  in the companies of its Yahoo industry, else the sector ETF; the fund's return and betas are
  measured again on it, and Factor 3 ranks its flow among the sector ETFs only. A fund with no
  public N-PORT before the date cannot be chosen: public filings start in late 2019, and some funds
  filed their first after the earliest analysis dates.
- **Factor 9 reads the state's finances by default since 2026-11-11** (measured on the six cases and
  LVS, CNP, PSA, `reports/harness/f9bis_*`; user decision): `HOMM_GOVERNMENT_FINANCE` gives it his
  fiscal questions' measurable parts for the listing's country (course-pdf-34 S4.1.9 pp.15-16):
  general government gross debt and net lending as the IMF published them (ALFRED; without a
  vintage, today's file, labelled), the World
  Bank's government-finance series by year, the BIS's credit to the state and to the private sector
  by quarter, the other states his theory names beside them and his Maastricht limits
  (course-pdf-28 pp.47-48). The regulation classification becomes labelled context. `=0` asks the
  old way. Its facts are fetched in every run and kept out of the dossier's series count, so the
  switch changes Factor 9's prompt alone (`macro_regime._switched_step_facts`).
- **Factor 1 reads his leading indicators by default since 2026-11-12** (measured on the six cases
  and LVS, CNP at their dates and at the 2009 and 2020 market lows,
  `reports/measure_2026-11-11/READING.md`; user decision): `HOMM_LEADING_INDICATORS` gives it each
  indicator as a two-year path as published (course-pdf-28 S5.1 pp.24-28), for his question whether
  the indicators point to a change of phase. `=0` asks the old way. Its six-month direction line ends
  at the reading published by the date (2026-11-12; it used to end at the month-end before the date,
  which left the latest published month out). Factor 7's market indicators sat
  behind the same switch until then and now have their own, off: `HOMM_MARKET_INDICATORS=1` (the
  funds' weekly betas, the valuation bands' z-scores, the paths, a drawdown history, the market's
  risk-adjusted CRV). With them the market's CRV came out lower at every date measured, the market
  lows included, so the measurement does not credit them with better evidence.
- **Two elements on by default since 2026-11-13** (measured that day, `reports/measure_2026-11-13/READING.md`;
  user decision; each `=0` turns it off):
  - `HOMM_BETA_BASIS` measures every beta -- the dossier's, Factor 7's, the WACC's -- against the listing
    country's home index (`listings.HOME_INDEX_BY_COUNTRY`; his rule, "auf einen Index ..., in dem die Aktie
    tatsächlich gelistet ist", course-pdf-16 p.14) over the year of daily returns, and names the basis.
    US listings read exactly what they read before (their home index is SPY). In the four listings it
    changes (Ströer, blockescence, Siemens, Shopify) no conclusion moved, and the beta agrees with each
    step's own evidence where the SPY beta contradicted it. Two years of weekly returns, tried first, held
    the March 2020 crash at mid-2021 dates (CNP 1.55 for 0.75). Off: one year daily against SPY. Either
    way a daily beta needs 200 returns (Oatly's read -0.38 from 64).
  - `HOMM_MARKET_DRAWDOWN` gives Factor 7 the listing's home index on the date and its fall from its
    52-week and five-year highs, for his "wie hoch ist der mögliche Drawdown?" (S4.1.7): at 2020-03-23
    its monthly valuation averages still read February's level after a fall of a third. Mildly toward
    his reading in three cases, slightly away in one, not more bearish at the 2009 and 2020 lows.
    In the six-case run of 2026-11-13 Factor 7 moved toward him in four cases and away in two
    (Lockheed; Oatly borderline); Cameco, also at a market high, moved toward.
- **Three candidates wait behind switches, off**: `HOMM_MARKET_INDICATORS=1` (above),
  `HOMM_CATALYST_SEPARATE=1` (Factor 16 asks his internal and his external catalyst question apart;
  measured 2026-11-12, a small effect), `HOMM_INDUSTRY_EVIDENCE=1` (Factors 2 and 6 test the
  company's framing of its industry against independent evidence, with the step tools; measured
  2026-11-12, more errors and a check that did not converge). `reports/plan_2026-11-01_factors_1-20.md`.
- **Two more wait behind switches, off until measured in full runs**: `HOMM_CATEGORY_CONDITIONS=1`
  gives Point 24 the buy and close conditions his theory states for the investment category the
  engine classifies the position into (course-pdf-32 S3.10 p.30; the short categories' overview,
  S4.5, is unreadable in this copy); `HOMM_SCENARIO_RANGE=1` shows the points every scenario Factor
  15 ran with its DCF tool, each recomputed, beside the central one. Off, every prompt is the one
  asked before.
- **Two more wait behind switches, off until measured** (2026-11-25): `HOMM_US_AS_GLOBAL=1` gives
  Factors 1 and 8 the US economy beside a listing whose country and issuer's home country are both
  outside it -- his questions ask about the global economy too (S4.1.1 "sowohl in der regionalen als
  auch globalen Weltwirtschaft", S4.1.8 "globaler Trend"); the US standing for it is engineering
  judgment (`macro_regime.global_reference_facts`). `HOMM_GOVERNMENT_EFFECTIVENESS=1` gives Factor 10
  the World Bank's governance indicators (government effectiveness, regulatory quality; source 3,
  today's revised file, a year counted from the end of October after it) for the listing's and the
  issuer's home country, for his second question (`macro_regime.government_effectiveness_fact`).
- **Three hand-made selections by industry wait behind switches, off until measured** (2026-11-25):
  `HOMM_DEMAND_FROM_TOOLS=1` -- no industry word chooses Factor 2's demand driver or Factor 6's world
  demand (the defence bucket: US defence outlays, SIPRI), and Factors 2 and 6 get the date-locked tools;
  `HOMM_FILING_TEXT_BY_REQUEST=1` -- discovery reads a filing request in its own words, not by a
  five-row vocabulary three of whose rows are one case's words each; `HOMM_REGULATION_FROM_FILING=1` --
  Factor 9 gives no industry keyword tier and points to the company's own filing for the state's part.

## Corrections from the case readings

- **Corrections of 2026-11-14, from the six-case reading** (`reports/full_2026-11-13/READING.md`):
  - A NEUTRAL_MARKET_PERFORMER class carries no thesis direction (`is_long_candidate` None,
    `archetype.thesis_direction_label`): its yes/no field said "not long", and Factors 4, 7, 15, 17
    and 18 and the carry-forward read a short thesis in three of the six cases. It keeps the measured
    target, with no stop and no CRV.
  - US real GDP growth is GDPC1 on the year, like every country's level series; it was the quarter's
    annualised rate (A191RL1Q225SBEA, still Factor 4's driver) printed as "YoY": 4.0% at 2021-02-11
    for -2.5%. STAGFLATION needs a stagnating economy beside CPI above 4% -- real GDP not above the
    quarter before or the year before (his definition, course-pdf-28 p.13; p.45 reads the quarter);
    CPI alone named it at 12% growth.
  - The dossier's macro block names each line's country and series (`macro_line_labels`): a German
    listing's ECB rate printed as "Fed Funds Rate", its 10-year less 3-month spread as "10Y-2Y",
    euro M3 as "M2". "Beta" is the regression slope (it said "Asset Beta"); margin medians name the
    fiscal years they cover ("10Y" over three); the central-bank line gives the year and the latest
    three months, no verdict; Factor 2's World Bank citations name the country read.
  - Premises are numbered by their place in the answer, as the check counts them (a step's fixed IDs
    took the first three, and a fourth and fifth repeated P4 and P5).
  - Under masking a tool step can ask for TARGET_EQUITY: the tools read the company and mask its name
    and ticker in what they return (`step_tools.bind_target`).
- **Corrections of 2026-11-14, from the three-case reading** (`reports/full_2026-11-14/READING.md`):
  - The check's second request shows the first answer without its tool log -- the calls are listed, the
    tools are offered again, and the recheck still reads what the first answer fetched. With every fetch's
    text in it, one step's second request reached 2.64M characters and was refused four times, so its first
    answer stood with the findings in it. A JSON answer after a sentence is an answer (`cli_client` took it
    for a truncated capture and asked again, every fetch included), and only the last attempt's fetches stay
    on the answer (the tool server writes a start line; `step_tools.read_calls`).
  - One Beneish threshold, his: "Ein Beneish M-Score von über -2,22 deutet auf eine mögliche Manipulation"
    (course-pdf-30 p.87; course-pdf-11 p.42; `schemas.screening.BENEISH_MANIPULATION_THRESHOLD`). The dossier,
    Step 1, the forensic audit, the screener and the category table used -1.78; Point 27 still does (Points
    21-30 are left as they are).
  - Factor 5's policy-rate band is the listing country's rate and its own z-score (a German listing's ECB
    rate stood beside the US Fed funds z-score). The six-month direction line names where the window's high
    and low were read when the series turned inside it. The price tool says which share basis its closes are
    on when a split followed the date. The home-country line gives the country's GDP and unemployment, the
    regime rationales name the VIX and CAPE as the US market's, and Factor 9 names an IMF series that came
    back empty.
  - The quote check reads single quotation marks too (every quotation of the three runs was in single
    marks), not apostrophes; a passage the answer marks "(translated)" is its own rendering, and the step
    prompt asks for the mark.
- **Corrections of 2026-11-25, from the two-reader evaluation** (`reports/eval_2026-11-24/REPORT.md`):
  - Case readings out of the model's text (Rule 2), each stated as a rule or attributed to Homm and
    passed by every name, score and quotation scan: Factor 12's "Value Preserver / Capital Preservation"
    label for cyclicals picked by the words mining, energy, metal and uranium (now his three classes,
    "lediglich einen realen Werterhalt" for the middle one, S4.2.2 pp.19-20, and no class assigned by
    code); Factor 4's "a weak correlation to a very favourable backdrop leaves the position almost none
    of the tailwind"; Factor 15's pre-profit EV/Sales read against the peers, "the comparison Homm
    himself makes" -- the peer multiple is his Factor 11 (S4.2.1), and his Factor 15 values the company
    "neben dem Vergleich zur Peergroup" (S4.2.5) -- with the short-thesis note added for the same cases'
    scores; Factor 2's example of one case's industry and what he cites in another; "Homm records this
    himself" (Point 29), "Homm records his own gaps" (Step 1) and "recording where his team could not
    reach an operator" (every step's rubric); Factors 12 and 15's focus lines. A test keeps the phrases
    out (`test_no_model_text_carries_a_withdrawn_case_reading`).
  - Factor 10 asks his question (S4.1.10, pp.16-17: ideological ESG objectives and the leading
    government's efficiency). It had asked whether the climate-policy trend helps or hurts the industry,
    handed each industry a tier from a hand-made keyword list (uranium a beneficiary), and quoted the
    engine's own design note as a course note. The carbon price and US power construction stay as context.
  - The company as it was on the date (`src/dal/dated_identity.py`): its name then -- SEC's dated
    formerNames, or the name a symbol change's own source records (`listings.SymbolChange.former_name`)
    -- in the dossier, the report and the answers written back after masking, with every symbol the
    listing traded under masked and the symbol of the date restored (`masking.Mask(as_of_date=)`;
    `listings.symbol_history`). A 2018 analysis of BCK printed its 2025 name and symbol. The dossier says
    what the sector and industry are: Yahoo's profile today, beside the SEC industry code on the latest
    annual report filed by the date; for a listing SEC does not cover whose symbol has changed since the
    date, UNAVAILABLE -- the profile is of the company it became. No line a step reads says what
    happened after the date. Not yet: peers of the date -- a named competitor delisted since is "not in
    the register of listed companies this engine reads prices from" (no price source), and the fill-up
    is today's Yahoo members.
