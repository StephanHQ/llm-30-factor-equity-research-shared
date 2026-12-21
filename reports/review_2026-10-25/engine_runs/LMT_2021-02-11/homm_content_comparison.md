# Lockheed Martin, 2021-02-11, phase-4 defaults: the engine's analysis beside Homm's

**Compared:** the run in `reports/phase4/LMT_2021-02-11/` (commit c902c55, 2026-10-24; COMPLETE;
the five phase-4 switches on by default: sector rotation F1, pair trade F18, currency F6, insider
registers F19, fund by holdings F3/F4; carry-forward and the Factor 15 DCF tool on) against Homm's
case study, `course-pdf-37.pdf`, sections 3.1-5.10, and beside the carry-forward run of 2026-10-18
(`reports/carry_forward/LMT_2021-02-11/`, 8 aligned / 14 partial / 8 divergent).

**How:** by content only. Homm's lines are those of the 2026-10-17 and 2026-10-18 comparisons
(read from his sections then). Each engine step was read again from this run's conclusion. One
reader, no adversarial second reader: in earlier audits a second reader overturned about one call
in four, so the counts are indicative and a one-step move is noise unless its cause is named.

## Result

| Block | Aligned | Partial | Divergent | Carry-forward 2026-10-18 (a/p/d) |
|---|---|---|---|---|
| Factors 1-10 | 6: F2, F4, F5, F6, F7, F8 | 3: F1, F9, F10 | 1: F3 | 5/4/1 |
| Factors 11-20 | 2: F12, F14 | 6: F11, F16, F17, F18, F19, F20 | 2: F13, F15 | 2/6/2 |
| Points 21-30 | 1: P28 | 3: P23, P27, P30 | 6: P21, P22, P24, P25, P26, P29 | 1/4/5 |
| **All 30** | **9** | **12** | **9** | 8/14/8 |

The bottom line is unchanged: "no margin of safety, neutral or below-normal weight" where Homm goes
long on a cheap, high-quality cyclical lifted by central-bank liquidity. Factor 15's corrected
central value is USD 294.16 (-13.3%; USD 273.49 on 2026-10-18). Homm's DCF says +69%, but its
terminal value is discounted at the wrong rate; at his own 10% his model gives about USD 313 (-7%).

## What moved, and why

1. **F6, partial to aligned (the currency switch).** The step now reads three of Homm's four drivers:
   party politics on the budget (the FY2022 request under unified Democratic control), the dollar
   (a weaker dollar, a mild tailwind -- his mechanism read the other way round: a strong dollar
   pushes swing buyers to Russian arms), and the Gulf as an export market (the arms-sales review of
   Saudi Arabia and the UAE). His fourth, China and Russia uniting both parties on spending, sits in
   F2 and F10, not in F6.
2. **F1 uses his rotation table and stays partial.** Early phase (he says mid-expansion carried by
   policy), with defense a relative headwind through capital flows. That is close to his
   "only aerospace is hurt"; the market's strong policy tailwind, his lead sentence, is not the
   step's lead.
3. **F18 now weighs both functions of the short (the pair-trade switch) and stays partial.** NOC is
   a pure hedge; the fundamentally weak names (BA, RTX) do not correlate enough; LHX's possible
   double role turns on a margin the engine could not compare. His instrument is "a qualitatively
   worse, overvalued listed defense name that should fall harder"; the engine now asks his question
   and finds no name that does both jobs.
4. **P24, partial to divergent (downstream of F15).** His horizon is about a year, the time for the
   re-rating he expects. With no margin of safety there is no re-rating to wait for, so the engine
   calls it a long-horizon defensive holding and "not a 12-24 month re-rating bet".
5. **F3 is still divergent; F4 unchanged (the fund switch chose ITA, as the table did).** ITA lost
   14.2% of net assets in the quarter to 2020-09-30, 11th of 12 sector funds; Homm ranks the industry
   8th of 75 by ETF inflows over a window he does not state. N-PORT makes a quarter public 60 days
   after it ends, so the engine's flow is 134 days old.
6. **F19's register switch does not apply** (a US filer reads SEC Form 4); the insider leg still reads
   tax withholding as neutral where Homm reads net selling as negative.

## Causes of the remaining deviations

| Cause | Steps | Kind |
|---|---|---|
| The valuation: the engine's DCF on corrected inputs (pension adjustment, guided growth) against his DCF with a terminal-value error | F15, and downstream F17, P21, P22, P24, P25, P26 | his calculation error + a defensible engine model -- not a defect to fix toward him |
| Buyer power: the engine reads the single government buyer pricing at cost as decisive; he calls customer power "surprisingly low" | F13 | judgment against his rule (course-pdf-34 p.9); open |
| Flow data's age and source (N-PORT quarter to 2020-09-30 against his ETFDB ranking) | F3 | data |
| His own information edge (military experts) | P29 | his proprietary source; not reproducible |
| Peer set: his averages (P/E 24.3) include higher-multiple names; the engine's peers are the defense primes | F11 | peer selection |
| The insider leg: Form 4 transfers read as tax withholding (neutral) against his "mainly sales" (negative) | F19 | the engine's finer reading |

## Per step (engine lines from this run; Homm lines as in the earlier comparisons)

| Step | Homm | Engine | Alignment |
|---|---|---|---|
| F1 | Mid-expansion carried by governments and central banks; only aerospace is hurt | Early phase on his table; defense a relative headwind through capital flows; the industry's wind is fiscal | partial |
| F2 | No societal demographics; government demand; secular spending rise, 2-3% a year | Mature but growing; government buyer, consumer questions do not apply; great-power competition | aligned |
| F3 | QE liquidity into equities; industry 8th of 75 by ETF inflows | Liquidity loose but not reaching A&D: ITA -14.2% of net assets (Q3 2020), 11th of 12 | divergent |
| F4 | Weak macro correlations; the cycle favors growth and software more | Weak participation (mean absolute correlation 0.19), almost no tailwind | aligned |
| F5 | Every band beyond its historic high; policy the driver; buy only quality | Q-ratio and CAPE at maxima; market weak; industry P/S at its five-year low favors relative A&D | aligned |
| F6 | Party politics, the dollar, China/Russia, the Gulf | Politics decisive (FY2022 under Democrats), a weaker dollar a mild tailwind, the Gulf arms review | aligned |
| F7 | Liquidity dominates an expensive market; 65% further rise; risk-reward not especially high | Valuation correction the main risk; weighted +1.1% (+4% with dividend); mildly positive, a normal long | aligned |
| F8 | Policy-driven market; inflation expectations up; wage push in a year | Late-virtuous; mild input pressure tilting up on materials and wages | aligned |
| F9 | Strictly regulated, always the risk of regulation; expansive fiscal policy | The state is the whole market, net positive; durability after the BCA caps open | partial |
| F10 | Shielded from ESG; diversity costs; 2024 election | Climate channel muted; remediation costs; the arms-transfer pause | partial |
| F11 | P/E 14.0 and P/S 1.5 far below peers (24.3 / 2.7); re-rating likely | Modestly cheaper on P/E (-11.4%), dearer on P/S; pension-neutral 18.8x; not mispricing | partial |
| F12 | ROIC above WACC; CFROI about 22% | Value creator: adjusted ROIC 19-23%, CFROI 22.2% against 8.4% WACC | aligned |
| F13 | Pricing power very strong; customer power surprisingly low | Customer power at its maximum; durable, but no pricing power | divergent |
| F14 | No organic growth; PEG 2.22 | Growth about 4-5%; PEG about 2.8; no PEG opportunity | aligned |
| F15 | DCF about USD 570 (+69%); SOTP 28% above market cap | Central USD 294 (-13%); no margin of safety; no hidden value in the SOTP | divergent |
| F16 | No spectacular catalyst; monetary policy; the new CEO | The FY2022 budget request, skewed down; no significant positive catalyst | partial |
| F17 | Would gladly own all of it; more than 30% undervalued | The business passes, the price fails; neutral or below-normal weight; buy at USD 250 or less | partial |
| F18 | Short a worse, overvalued defense name | Both functions weighed: NOC a pure hedge, BA/RTX weak but uncorrelated | partial |
| F19 | Insider sales (negative); accounting very good; bad news clean | Accounting passes, candid; no cluster buying or dumping; pay hurdle soft | partial |
| F20 | Margins very stable, at the peak; no squeeze | A regulated plateau, neither high nor low; squeeze risk with the customer | partial |
| P21 | At least 3:1 even on conservative estimates | Fails 3:1 both ways; the long's reward is negative | divergent |
| P22 | Over 60%; the macro leg very likely | A clean long about 25%; the valuation thesis about 35% | divergent |
| P23 | First of 11; the best possible investment | Quality confirmed (#1 ROC); the yield rests on the pension credit | partial |
| P24 | About a year, or until the band is above its mean | Long-horizon defensive holding; not a 12-24 month re-rating bet | divergent |
| P25 | Good company, good long | Great company, bad long at this price | divergent |
| P26 | Budget uncertainty priced in; the idea not yet | The price discounts more than the thesis; no positive mispricing | divergent |
| P27 | No biases (self-attestation) | Bias on both sides: the pension item, and the 8.4% hurdle's counter-bias | partial |
| P28 | Alpha in a blue chip is rare | No high probability of alpha | aligned |
| P29 | Some edge (military experts) | No legal information edge | divergent |
| P30 | A cyclical that benefits until policy tightens; quality diversifies | A low-conviction defensive satellite of 2-3%; concentrates against other primes | partial |
