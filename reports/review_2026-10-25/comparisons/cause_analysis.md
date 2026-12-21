# Why the engine deviates from Homm: five cases on the phase-4 defaults

**Compared:** the five full runs in `reports/phase4/` (commit c902c55, 2026-10-24/25; all COMPLETE;
sector rotation, pair trade, currency, insider registers and fund-by-holdings on by default;
carry-forward and the Factor 15 DCF tool on) against Homm's case studies, step by step and by
content. Each case has its own comparison in its bundle (`homm_content_comparison.md`). One reader,
no adversarial second reader: in earlier audits a second reader overturned about one call in four,
so the counts are indicative.

> **Later the same day (2026-10-25):** you approved the move. Verve's case is now BCK:XETR at 2018-06-09
> (commit 317178a), and its 2018 run is outstanding. Findings F, G and the wage gap
> (candidate B) are fixed in commits 26eb26a, f138f24 and b7c42d8, none measured yet. The runs called
> "queued" below were stopped on your instruction and are outstanding: see
> `reports/review_2026-10-25/STATUS.md`.

**Not compared: Verve (M8G).** Homm's case is blockescence plc as he bought it on 09.06.2018
("wurde am 09.06.2018 zu einem Kurs von 1,47 USD ... aufgenommen", course-pdf-41); the case file
and every run so far use 2021-09-17, a date his text never uses. His 2018 blockchain holding with
gamigo as its only asset and the engine's 2021 Media and Games Invest are different companies in
different years. Moving the case to his date needs the user's decision (LENS_PLAN.md, "FINDING
2026-10-25").

## Result

| Case | Homm | Engine's bottom line | Aligned | Partial | Divergent |
|---|---|---|---|---|---|
| Lockheed 2021-02-11 | long | no margin of safety; neutral or below-normal weight | 9 | 12 | 9 |
| Cameco 2019-12-01 | long (a hedge) | rejects the long; at most an option-sized position | 12 | 11 | 7 |
| Ströer 2019-05-28 | core short | a small valuation short; "do not buy" rather than an open short | 10 | 14 | 6 |
| Oatly 2021-08-21 | short | a starter short of at most 2.5% of NAV | 15 | 11 | 3 (+1 not judged) |
| Alphatec 2021-10-20 | short | a short "admissible", but fails 3:1 at the price: token or none | 14 | 11 | 5 |
| **All five** | | | **60** | **59** | **30** |

| Block | Aligned | Partial | Divergent |
|---|---|---|---|
| Factors 1-10 | 27 | 21 | 2 |
| Factors 11-20 | 26 | 21 | 3 |
| Points 21-30 | 7 | 17 | 25 (+1 not judged) |

**Where the engine and Homm part:** on the factors they mostly agree. 53 of 100 factor readings
are aligned and only 5 are divergent. The divergence is in the points (25 of the 30 divergent
steps), and it is the same divergence in every case. **On the company the engine reaches Homm's
verdict in the three shorts and the opposite verdict in the two longs. On the position it never
reaches his conviction:** in all five cases it ends at a small position or none.

## The causes, ranked by the steps they move

### 1. The points' chain of conviction -- 14 divergent steps (P21 x3, P22 x4, P25 x4, P28 x3)

The chance-risk ratio, the probability, the paradox and the alpha point all inherit one of two
things.

- **In the longs, the valuation.** The engine's Factor 15 finds no margin of safety: Lockheed
  USD 294 against USD 339 (-13%), Cameco USD 4.85 against USD 9.25 (-48%), where Homm finds +69% and
  +112%. Both of his DCFs contain an error: Lockheed's terminal value is discounted at the wrong
  rate, and Cameco's sets a CAD value against the USD price at a 5% WACC. Computed consistently, his
  models give about -7% and -12% to -18%. So half the gap is his. The other half is the engine's own:
  its central values sit below his consistent models in both cases. For Cameco the cause is a
  McArthur River restart only in 2024 at a 12% margin; for Lockheed the pension adjustment and guided
  growth.
- **In the shorts, conviction.** The company verdict is his, but the engine:
  - reads the recession probability as published (low in all three) where he forecasts one: Ströer
    "regional recessions by next year at the latest", Oatly "a transition to recession very likely",
    Alphatec a policy turn at 60% and a 25-30% correction at 60%;
  - sets stops to the stock's volatility;
  - shrinks every position for the inputs it lacks: borrow fee, implied volatility, short interest;
  - for Alphatec, has no usable target, because its central DCF is USD 0, which it refuses to treat
    as a price.

  So 3:1 fails or is borderline, the probability sits at 20-50% against his 65%, and alpha is
  "possible but not at lower volatility".

The longs' half is a known open question about the DCF's assumptions
(memory open_dcf_rules_vs_homm_theory), not a new defect. The shorts' half is mostly the engine
refusing to forecast beyond its evidence. That refusal is Rule 1 working as intended. It still
deserves a look at whether missing market data should shrink a position as consistently as it does
(candidate C below).

### 2. Two structural differences -- 8 divergent steps (P27 x4, P29 x4)

- **Point 27, inherent biases.** In every case Homm attests to himself that "keine unterbewussten
  bzw. emotionalen Faktoren" entered. The engine does what his own S4.3.7 asks, "noch einmal zu
  reflektieren, ob vergebene Punkte ... rational vergeben ... wurden" (course-pdf-34 p.29). It
  always finds distortions, and it usually weakens the thesis: Ströer's short survives "only as do
  not buy", Alphatec's "as a long-dated valuation view". This divergence is by design.
- **Point 29, the information edge, and the competitive verification in F13.** Homm claims an edge
  in four of five cases from research the engine cannot do: military experts (Lockheed), competitor
  price comparisons and customer calls (Ströer), supermarket checks and a blind tasting (Oatly),
  industry experts (Alphatec). The engine never has an edge. This cannot be reproduced from public
  documents.

### 3. Data and sources -- 3 divergent factors and many partials

| Gap | Where | Effect |
|---|---|---|
| N-PORT makes a quarter public 60 days after it ends | Lockheed F3 (divergent) | ITA's flow is 134 days old; he ranks the industry 8th of 75 on an unstated window |
| The company's own framing of its industry | Ströer F6 (divergent), F2 | "strong, still-intact success factors" from management's market data (Nielsen, Zenith, PwC), where he reads OOH as losing to internet advertising in a saturated market |
| His red flags come from outside the annual report | Ströer F19 | the founders' related-party deals (FreeXmedia, Evidero, the Sambara foundation) are not in the 2018 filing; BaFin's register keeps 12 months |
| A US wage series for a German company | Ströer F8 | the only wage reading was the US employment cost index, set against German CPI |
| The comparison fund for a European listing | Ströer F1, F3, F4, F18 | a telecoms ETF (EXV2.DE); no N-PORT for UCITS funds |
| SEDI refuses automated access | Cameco F19 | his insider leg (mostly purchases) stays unanswered |
| URA's first public N-PORT is after the date | Cameco F3, F4 | the fund chosen by holdings, NLR, is about 95% non-uranium |

### 4. Judgment against his rules -- 1 divergent factor and several partials

- **Lockheed F13 (divergent).** The engine reads a single government buyer pricing at cost as
  maximal buyer power. He calls it "überraschend gering".
- **Cameco F1.** The engine now has his rotation table and quotes it ("would favour commodity
  sectors"), then overrides it with measured flows and the industry's own cycle.
- **Alphatec F6 and Ströer F6.** The decisive category differs. For Alphatec he names politics where
  the engine names the industry; for Ströer he calls the market saturated where the engine sees
  momentum.

### 5. The hedge -- partial in all five (F18)

Homm pairs by fundamental contrast. In his longs he shorts a weaker name in the industry; in his
shorts he goes long a quality company (Siemens, SAP, Google for Ströer; Danone for Oatly; Ansell for
Alphatec) and accepts low correlation. The engine requires a measured correlation of 0.6 and finds a
hedge only for Lockheed. The pair-trade switch makes it weigh both functions, but the correlation
requirement still decides.

### 6. The engine knows more than his text -- several partials

Alphatec's USD 316M convertible of August 2021 (it pushes the next raise to late 2022 or 2023) and
the NuVasive patent trial of 6 December 2021 are in the engine's evidence and not in his text.
These deviations are not defects.

## Candidates for the next round

These are proposals, not measured improvements. Each needs the user's go, a check against Homm's
text and against Rule 5, and a measurement beyond the cases.

| | Idea | Homm's text | Gap | Case-agnostic? |
|---|---|---|---|---|
| A | Move M8G to his entry date, 2018-06-09 | his entry sentence, M8G.txt:159-161 | the case file, CLAUDE.md and the tests say 2021-09-17; BCK -> M8G (2019-06-17) is missing from SYMBOL_CHANGES | yes: a measurement correction; the rule (his stated entry date) is the one applied to CCJ and SAX |
| B | A wage series for the listing's own country in Factor 8 | course-pdf-34 S4.1.8 p.14: "How strongly is the industry / the company affected by wage costs?" and "Is the industry influenced by local or global developments?" | a German company got the US ECI | yes, if read by the listing's country for every non-US listing |
| C | How the points treat missing market data (borrow, IV, short interest) | to check: his S4.3 points state no sizing rule for unmeasured inputs | every point shrinks the position for the same missing inputs | to check |
| D | The hedge of a short thesis | to check: course-pdf-31 (short selling) and course-pdf-33 (portfolio management) on what the counter-position must do | F18 requires correlation of 0.6 | yes, if his theory states the rule |
| E | Industry facts independent of the company's filing | his F2/F6 draw on third-party market data | the engine's industry view is the company's own | hard to source free and dated; noted, not proposed |

Left alone on purpose: the recession forecast (the engine reads the probability as published and
does not forecast -- Rule 1), the self-attestation in P27 (the engine follows his S4.3.7), his
proprietary research (P29), and the DCF assumptions (already an open item with its own memory).

## The two point switches, measured on top (2026-10-25)

Each case was run again with one switch on. Everything upstream replayed from the step cache, and
only the steps the switch changes were asked anew. One answer per arm, so a single-step move can be
sampling.

**HOMM_CATEGORY_CONDITIONS (Point 24, then Point 27, which reads it).** All six runs re-asked P24 and
P27 only, in 7-12 minutes each. No step changed its alignment with Homm. The switch can only give
what the engine's category classifier gives it, and that is the weak point:

| Case | The engine's category | What P24 received |
|---|---|---|
| Lockheed | TURNAROUND | his Turnaround row; P24: "does not fit and its close rule would misfire on the Aerojet financing" |
| Cameco | TURNAROUND | his Turnaround row; P24: "fits only on its debt leg", so it sets close triggers itself |
| Ströer, Oatly, Verve | NEUTRAL_MARKET_PERFORMER | no row in his table |
| Alphatec | WERTZERSTOERER (short) | the short categories' table (S4.5 p.36) is unreadable in this copy |

So a usable row reached 2 of 6 cases, and in both the category was questionable. **Recommendation:
keep it off** until the classifier (`src/screening/category_classifier.py`) is looked at.

**HOMM_SCENARIO_RANGE (Factor 17 and the points).** It has an effect only where Factor 15 ran
scenarios with its DCF tool: Lockheed and Alphatec, where F17, its check and P21-P30 were re-asked. On
Ströer, Oatly and Verve nothing changed, because their Factor 15 built its DCF by hand. On Cameco the run was
spoiled: it read the wrong annual report (finding G below); a re-run is queued.
- **Alphatec P25 moved toward him.** Default: "whether it is a bad short is the open paradox". On:
  "a bad company priced as a great one ... the short is not a 'bad short' on valuation; its risk is
  timing". His: "schlechtes Unternehmen – gute Short-Investition".
- **Lockheed:** no alignment change. The tone softened ("the overvaluation is modest and sits inside
  the model's range"; "a fully priced long to hold at neutral"), and P21 now anchors the 3:1 stop on
  the bear scenario (USD 234). That is a principled stop.
- Nothing moved away. **Recommendation: undecided until the Cameco re-run and the three outside
  companies (queued) are in**; so far weakly positive.

## Found while measuring

| | Finding | Where | Case-agnostic fix (proposal, not built) |
|---|---|---|---|
| F | **The price's share basis is not labelled.** Oatly's 1:20 reverse split of 2025-02-18 puts its 2021-08-20 close at USD 312.60 in Yahoo's history (USD 15.63 that day); the dossier says only "Market Price: USD 312.60", next to a filing that names a USD 17 IPO price. The steps reconciled it themselves (F11, F15, P21, P23 each say so). | every analysis of a company that split after its date | state the basis beside the price: the split(s) after the date and the price on the date's own basis |
| G | **A failed SEC read silently substitutes last year's annual report.** `sec_text_fetcher._first_matching_filing` walks the filings newest first; on a timeout or a non-200 it logs a warning and takes the next older one. At 03:19 on 2026-10-25 the FY2018 40-F timed out and the run read the FY2017 40-F (613 days old) with run_status COMPLETE. | every SEC filer | retry, then read the latest annual report as UNAVAILABLE with the reason; never fall through to an older one |
| H | **The investment-category classifier.** Lockheed (a blue chip earning about 20% on capital) and Cameco are classified TURNAROUND; three cases get NEUTRAL_MARKET_PERFORMER, which has no row in his table. | P24 with the category switch, and anything else that reads the category | look at why Turnaround wins for Lockheed although its "already high-ROIC" malus should fire |
