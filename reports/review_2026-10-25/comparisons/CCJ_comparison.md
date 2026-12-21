# Cameco, 2019-12-01, phase-4 defaults: the engine's analysis beside Homm's

**Compared:** the run in `reports/phase4/CCJ_2019-12-01/` (commit c902c55, 2026-10-24; COMPLETE;
the five phase-4 switches on by default; carry-forward and the Factor 15 DCF tool on) against Homm's
case study, `course-pdf-38.pdf`, sections 3.1-5.10, and beside the carry-forward run of 2026-10-18
(`reports/carry_forward/CCJ_2019-12-01/`, 10 aligned / 13 partial / 7 divergent).

**How:** as for Lockheed. Homm's lines are those of the 2026-10-17 comparison. Every engine step was
read again from this run; where a step's reading moved, the 2026-10-18 engine line was checked, so a
move is named only where the engine's answer changed, not only the reader. One reader: indicative.

## Result

| Block | Aligned | Partial | Divergent | Carry-forward 2026-10-18 (a/p/d) |
|---|---|---|---|---|
| Factors 1-10 | 6: F3, F4, F5, F6, F8, F10 | 4: F1, F2, F7, F9 | 0 | 5/5/0 |
| Factors 11-20 | 4: F11, F13, F17, F20 | 5: F12, F14, F16, F18, F19 | 1: F15 | 3/6/1 |
| Points 21-30 | 2: P23, P29 | 2: P24, P30 | 6: P21, P22, P25, P26, P27, P28 | 2/2/6 |
| **All 30** | **12** | **11** | **7** | 10/13/7 |

The bottom line is unchanged: the engine rejects the long (Factor 15's central value USD 4.85
against USD 9.25, -47.6%; at most an option-sized position), where Homm buys a cheap uranium producer
as a hedge with at least 3:1. His DCF (+112%) sets a CAD value per share against the USD price at a 5%
WACC; consistently computed it gives about -12% to -18% (memory
finding-homm-ccj-dcf-currency-wacc-error), so the gap is partly his error. But the engine's central
value lies far below even his consistent model, and that part is the engine's own: a restart of
McArthur River only in 2024 at a 12% normalized margin.

## What moved, and why

1. **F1 now reads the late phase from his table and still diverges in its wind.** "In Homm's
   rotation table that phase would favour commodity sectors, but uranium demand is set by the reactor
   fleet and not by GDP, and the measured capital flows (commodity index -3.0%, NLR -6.7%) show no
   rotation into the sector." He: late cycle lifts energy and raw materials, "so Cameco has a
   tailwind". The engine has his rule now, applies it, and overrides it with the measured flows and
   the industry's own cycle. Partial, as before, for a new reason.
2. **F6, partial to aligned.** The decisive factor is now his: "low-cost tier-one production that
   can outlast a sub-economic price" (his: reliable, low-cost uranium resources are the most important
   success factor), with the curtailments, utilities' return to term contracting and an entry window
   "from now through 2020, ahead of the contracting response". The currency leg the switch added is
   "neutral and second-order", so the move is not the switch's; one answer, possibly sampling. The
   cost evidence he used (60% of production cash-negative) is still missing: no cost curve.
3. **F11, partial to aligned.** P/B 0.97 about 15% below its five-year median, "a modest positive to
   be monitored, not a value trap" -- his "very slightly undervalued, not significantly; no value
   trap". On 2026-10-18 it read "a possible value trap". The deferred-tax asset backed by Canadian
   pre-tax earnings turning positive is the new reasoning.
4. **F3/F4 (the fund switch).** The fund chosen by holdings is NLR, "about 95% non-uranium": URA's
   first public N-PORT is dated 2019-12-26, after the date, so it cannot be chosen. F3 stays aligned
   (low flows into uranium; a re-rating possible but unconfirmed); F4 stays aligned on its conclusion
   (no macro tailwind), with the haven leg he adds missing.
5. **F18 (the pair-trade switch) asks his question:** NXE hedges (0.53), UUUU "is the better
   candidate to fall on its own merits but co-moves only 0.29". His short is a value-destroying miner;
   the engine names one and finds it does not hedge. Partial, as before.
6. **F19 (the register switch) reads SEDI as UNAVAILABLE** (Canada's register refuses automated
   access), so the insider leg he reads as positive (mostly purchases) stays unanswered.

## Causes of the remaining deviations

| Cause | Steps | Kind |
|---|---|---|
| The valuation: his DCF's currency and WACC error, and the engine's own conservative restart (2024, 12% margin) | F15, and downstream P21, P22, P25, P26, P28 | half his error, half an engine judgment that is open |
| The late-cycle rule: commodities lifted late in the cycle and a haven in a crash -- given now (F1), overridden by measured flows; absent from F4 and F7 | F1, F7 (partial) | judgment against his rule |
| The state as supplier (SOEs, Kazakhstan, levies) where he reads the state as nuclear-policy maker (elections, China and India) | F9 | lens |
| SEDI unavailable | F19 | data |
| Return measured on accounting ROIC at the trough where he uses CFROI against HOLT's cost | F12 | measure |
| Growth: base-case EPS growth negative where he takes +15% over three years | F14 | estimate |
| His self-attestation against the engine's audit of its own framing | P27 | method (the engine does the reflection his S4.3.7 asks for) |

## Per step (engine lines from this run; Homm lines as in the earlier comparisons)

| Step | Homm | Engine | Alignment |
|---|---|---|---|
| F1 | Very late expansion; late cycle lifts energy and raw materials: a tailwind | Late-cycle; his table favors commodities, but flows show no rotation; near-term headwind, medium-term tailwind | partial |
| F2 | Demand set by nuclear power; about 3-4% a year to 2025 | About 166 Mlb a year; reactor build in Asia; a destocking trough on a slow secular uptrend | partial |
| F3 | Liquidity into equities; investor flows into uranium low; a re-rating possible | Money went to defensives, not uranium (NLR 0 flow, 8th of 12); re-rating in prospect, unconfirmed | aligned |
| F4 | A defensive value stock; benefits less from money printing; a haven in stagnation | Weak correlations; no macro tailwind; uranium-specific drivers; a correlation break (net buyer) | aligned |
| F5 | Every band above its historic high; only quality longs | Rich market (Q-ratio extreme); WEAK; the industry P/S band must close against the term price | aligned |
| F6 | Reliable low-cost uranium the key factor; supply cuts; ahead of the curve | Low-cost tier-one production that outlasts the trough; curtailments; entry window through 2020 | aligned |
| F7 | Correction outweighs upside; commodities a haven; not necessarily negative for Cameco | Correction risk material; beta 0.79; the top-down setup favors the long, thinly (+3.9%) | partial |
| F8 | Virtuous but close to turning; input costs barely touch Cameco | Easing and virtuous; macro cost terms not decisive; the input is purchased uranium | aligned |
| F9 | Elections, trade war, China and India push nuclear | State control of supply net positive; Saskatchewan levies, CRA, NFWG negative | partial |
| F10 | ESG effects both positive and negative | A long-dated tailwind, a current headwind; regional image; trade nationalism | aligned |
| F11 | P/B 0.98 against 1.55: very slightly, not significantly, cheap; no value trap | P/B 0.97, 15% below its median; a modest positive, not a value trap | aligned |
| F12 | A value preserver now, a creator again once spot improves | Destroys value at the trough on ROIC 3.4% vs 7.1%; preserves medium-term; creation an option | partial |
| F13 | Five forces neutral; no moat beyond the cost of entry | A cost moat and a conversion oligopoly, no pricing power in uranium | aligned |
| F14 | PEG 3.20, bad; explosive if supply and demand turn | Growth an option; base case negative; PEG not meaningful | partial |
| F15 | DCF CAD 19.44, +112% | Central USD 4.85 (-48%); SOTP no margin of safety; the price needs a 2021 restart | divergent |
| F16 | The catalyst is a coming rise in the uranium price; timing unclear | US policy and supply cuts an emerging external catalyst; near-term negative for a net buyer | partial |
| F17 | Not a blue chip; neutral; better industries to own | Not a blue chip; would not buy at the price; no structural short either | aligned |
| F18 | Short a value-destroying uranium miner | No efficient hedge; NXE hedges, UUUU would fall but does not co-move | partial |
| F19 | Insider purchases (positive); transparent; Glassdoor 4 of 5 | Accounts sound; no discretionary trades in holdings; SEDI unavailable | partial |
| F20 | Margins at a trough; upside as the price rises | At or near the trough; squeezed near term; fuel services expanding | aligned |
| P21 | At least 3:1 even conservatively | -4.7:1; the long fails on sign | divergent |
| P22 | Bound to play out sooner or later; over 60% | The chain behind the price about 5-10% | divergent |
| P23 | Fourth of five; not passed | Fails both legs; no long | aligned |
| P24 | Appropriate: a hedge and diversifier | 2-4 years; an option-sized position with a time stop | partial |
| P25 | Good company, good investment | Neither paradox applies; intrinsic value does not justify it | divergent |
| P26 | Oversupply priced in; the idea is not | The price holds more than the recovery thesis | divergent |
| P27 | No biases (self-attestation) | The strongest biases sit on the bullish framing; the rejection holds | divergent |
| P28 | High probability of alpha | No: negative expected return; not lower volatility | divergent |
| P29 | No direct edge, but research anticipates the rise | No legal information edge | aligned |
| P30 | Positive: a non-cyclical diversifier | Does not fit; 0% or at most a 1% satellite | partial |
