# ENGINE -- Alphatec Holdings, Inc. (ATEC:XNAS), as of 2021-10-20

*The engine's analysis, from its run's own record (`reports/phase4/ATEC_2021-10-20/report_data.json`), laid out step by step like the Homm report beside it (`ATEC_homm.md`): his question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4/ATEC_2021-10-20/`, commit c902c55, COMPLETE, 173 min |
| Model calls | 90 (from the step cache: 0) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype VALUE_DESTROYER_ROIC_LESS_WACC; long candidate: False |
| Price, target, stop, CRV | USD 12.26; target None (UNAVAILABLE); stop None; CRV None |
| Dominant catalyst (engine's hypothesis) | External funding event (follow-on equity or convertible offering). Annual FCF is -$69.5M. That equals about 33% of implied book equity (about $214M, from the $1,226.6M market cap divided by 5.74x P/B) and about 5.7% of market cap. Debt is only about $66M (D/E 0.31), and the business generates no int |
| Kill factor (engine's hypothesis) | A strategic takeover bid, 13D filing or announced strategic review. Large medical-device strategics routinely acquire smaller innovators, and a product line earning a 70.8% gross margin is the kind of asset they buy for SG&A synergies. A control premium would gap the stock against a short immediatel |
| The independent check on Factors 1-20 | {'RESOLVED': 6, 'FLAGGED': 12, 'PASSED': 2} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The macro evidence answers most of Homm's questions. GDP is +6.7%, policy is at its loosest (0.08% Fed Funds, M2 +13.2%), inflation is +5.4%, U.S. unemployment is falling, inventories are restocking normally (+7.4%), credit is easing and orders are rising, while sentiment and the yield curve are deteriorating. The growth data contradict the measured STAGFLATION label, which reads better as Homm's transition from the middle to the late phase. For Medical Devices the net wind is a near-term headwind. The dominant channel is COVID-driven deferral of elective spine procedures, reflected in the company's own expectation, not yet a reported result, of a sequential Q3 2021 decline. Inflation adds payor and GPO pricing pressure, and the coming tightening threatens high-multiple device valuations. Loose credit and insulation from commodity inputs offset this only partly. Left open are global and regional unemployment (only U.S. series were supplied), economy-wide and peer profit margins, direct prices for implant materials, and the actual path of procedure recovery and Fed hikes; the dossier measures none of these.

**Evidence it rests on**

- P1: The engine measures the phase as STAGFLATION, triggered by CPI YoY of +5.4%. It was EXPANSION 6 months earlier and STAGFLATION 3 months earlier. Several measured series contradict the 'stagnation' half of that label: real GDP YoY is +6.7%, unemployment fell from 6.0 to 5.2 over 6 months, new orders rose from 73,318 to 76,736, business inventories are up 7.4% YoY (normal restocking) and the real-time recession probability is 1.6%. Policy is still at its loosest: Fed Funds 0.08%, M2 +13.2% YoY. The turning indicators point the other way: consumer sentiment fell from 84.9 to 70.3 and the 10y-2y spread narrowed from 1.49 to 1.24. Valuations are stretched: CAPE 37.6x, S&P 500 trailing P/E 28.0x, VIX 15.5. The industry ETF XHE returned +27.7% over one year.
- P2: The dominant wind for this industry in Q3 2021 is hospital capacity, not the macro cycle. The company's 28 September 2021 business update states that the COVID-19 resurgence pressured spine procedure volumes. It still expects Q3 U.S. spine revenue to grow over 25% year-over-year, but now expects that revenue to be down sequentially from Q2 2021. The 10-K records that after the first wave, 'During the second half of the year, procedural volumes returned to pre-pandemic levels.'
- P3: The engine measures a broad global commodity input index at +20.4% YoY and CPI at +5.4%. The company's market-risk disclosure states that its raw materials (chiefly titanium, stainless steel, cobalt chrome and PEEK) are a small share of cost of revenue. It also states that a 10% change in commodity prices would not have had a material impact on its FY2020 results. FY2020 consolidated GAAP gross margin was 70.8%.
- P4: With CPI at +5.4%, the 10-K describes a buyer side that resists price increases. Payors increasingly challenge prices, and hospital and GPO consolidation is concentrating purchasing power. Most of the company's business runs through GPO and hospital contracts. The filing names Medtronic, J&J (DePuy), Stryker, NuVasive, Zimmer Biomet, Globus and SeaSpine as competitors for the same accounts.
- P5: The credit cycle is in its easing phase, as published on the date. In the July 2021 survey, the net share of banks tightening C&I standards was -32.4%, meaning net easing, deeper than -15.1% in April. The Baa minus 10-year spread was 1.72pp, against 2.61pp a year earlier. The Chicago Fed NFCI was -0.68, looser than average. Within the industry, the company priced $316.25M of convertible notes at 0.75% in August 2021 to retire a term loan priced at LIBOR+8% with a 9% floor.

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures the phase as STAGFLATION, triggered by CPI YoY of +5.4%. It was EXPANSION 6 months earlier and STAGFLATION 3 months earlier. Several measured series contradict the 'stagnation' half of that label: real GDP YoY is +6.7%, unemployment fell from 6.0 to 5.2 over 6 months, new orders rose from 73,318 to 76,736, business inventories are up 7.4% YoY (normal restocking) and the real-time recession probability is 1.6%. Policy is still at its loosest: Fed Funds 0.08%, M2 +13.2% YoY. The turning indicators point the other way: consumer sentiment fell from 84.9 to 70.3 and the 10y-2y spread narrowed from 1.49 to 1.24. Valuations are stretched: CAPE 37.6x, S&P 500 trailing P/E 28.0x, VIX 15.5. The industry ETF XHE returned +27.7% over one year.
- 8-K filed 2021-09-28, EX-99.1
- 10-K filed 2021-03-05, Filing text

**It lacked**

- {"data": "Monthly U.S. elective / spine surgical procedure volume index and HHS hospital COVID-19 inpatient census, Jul-Oct 2021", "question": "Wie entwickelt s (MISSING)
- {"data": "FOMC September 2021 Summary of Economic Projections (dot plot) and fed funds futures implied path", "question": "Wie verhalten sich die Zentralbanken  (MISSING)
- {"data": "Aggregate operating margins of U.S. medical device peers (MDT, SYK, ZBH, GMED, NUVA) for Q2-Q3 2021 versus 2019, plus FRED corporate profit margin ser (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The spine market rides a real but plateaued secular tailwind: the 65+ cohort grows +2.97% a year against 0.41% for the population, a level flat over five years and above its 20-year mean of 2.218, and the company's own filing ties demand to that aging assumption. The market is large ($8B US in 2019) and mature. Demand is still growing and has not been displaced by non-operative care, but supply is ample: two-thirds sits with unnamed 'global consolidators', the 10-K names seven significant competitors plus 'others', and consolidated payers and buyers push prices down, so dollar growth likely trails volume growth. The dossier leaves several questions open. The filing never states the market's CAGR, so the company's 30% cannot be compared with a market rate. It is silent on gender, cultural preference and psychological health. It also leaves open whether the Q3 2021 COVID volume shortfall is deferral or loss.

**Evidence it rests on**

- P4: The engine's demand driver for this industry is the US 65+ cohort, which grew +2.97% YoY (World Bank SP.POP.65UP.TO). Total US population grew 0.41% over the same period, so the over-65 group is growing about 7x faster. The trend is FLAT: 2.97 now, 2.93 three years ago, 2.97 five years ago. The 10-year mean is 2.977 and the 20-year mean is 2.218. The 10-K links its own demand planning directly to this cohort.
- P5: The company's January 2021 investor presentation cites Spine-Market.com and sizes the US spine market at $8B for 2019. It gives 66% share to 'global consolidators', whom the slide does not name or count, and 33% to 'small, mostly private players'. It puts the company's own share at about 1%. Separately, the 10-K names seven significant competitors plus 'others': Medtronic (Sofamor Danek), Johnson & Johnson (DePuy Spine), Stryker, NuVasive, Zimmer Biomet, Globus and SeaSpine. On the same 2019 basis, ATEC's 2019 US product revenue of $108.2M is about 1.4% of $8B. A separate EOS release puts the adjacent imaging opportunity (hips, knees, spine) at '$2 billion annual'.
- P6: The filing gives no growth rate for the US spine market. It says only that the company's 30% 2020 US product revenue growth 'substantially outpaces growth-rates seen in today's U.S. spine market'. On demand against supply, it states that non-operative treatments have not materially reduced demand for surgery. The demand proxy is still growing at +2.97% a year, so the market is not in decline.
- P4: On the income side, the buyer in spine is a payer, not the patient. The 10-K names Medicare as the benchmark payer and describes 2% annual Medicare provider-payment reductions under the Budget Control Act running through 2025. It warns that GPO and hospital consolidation will 'exert further downward pressure on the prices of our products'. It also flags that private payers may stop reimbursing outpatient procedures without further supporting data.
- P5: On 2021-09-28, 22 days before the analysis date, the company disclosed that the COVID resurgence pressured spine procedure volumes through Q3 2021 and that volume was 'overall... lower than expected'. It guided Q3 US spine revenue to more than 25% growth YoY but down sequentially from Q2. Both comparisons are on the same basis (US spine, excluding EOS). Q3 2020 US revenue was $40.1M, so Q3 2021 must exceed about $50.1M. It must also fall below Q2 2021, which the preliminary release put at $55.4M to $56.0M. The implied band therefore runs from about $50.1M to just under the Q2 figure, which could be as high as $56.0M.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-01-12, EX-99.2
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "Spine-Market.com / Orthopedic Network News US spinal implant market size by year 2016-2021 (USD, by segment: fixation, interbody, biologics)", "questi (MISSING)
- {"data": "AHRQ HCUP National Inpatient Sample / CMS MedPAR spinal fusion procedure counts by age band and sex, 2010-2020", "question": "Altersgruppe / Geschlech (MISSING)
- {"data": "CMS average Medicare payment per spinal fusion MS-DRG (453-460) and payer mix (Medicare vs commercial) trend 2015-2021", "question": "Einkommen", "sta (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The monetary backdrop is extremely loose, with the liquidity composite at +13.17pp and the policy rate at 0.08%. Even so, money is flowing past the medical-equipment industry: XHE lost 2.2% of net assets in the quarter to 2021-06-30, ranked 10 of 12 among sector ETFs and lagged SPY by 5.43pp. The industry's peer-median P/E of 42.6x sits far above the market's 28.0x, so Homm's re-rating condition fails on both legs. A de-rating is the likelier direction, reinforced by the COVID-driven drop in spine procedure volumes through September and by tightening risk with CPI at 5.4%. Specialist and convertible capital still funds spine consolidation, and revenue is shifting toward dedicated agents. However, most distributor contracts remain non-exclusive, and GPOs are gaining pricing power. Still unmeasured are industry M&A volume, PE/VC investment, and sector-ETF flows on a common period after 2021-06-30.

**Evidence it rests on**

- P7: Monetary liquidity is very loose, but little of it reached the industry fund. The engine's liquidity composite reads +13.17pp: real M2 YoY +13.16% less a real policy-rate YoY change of -0.01pp, with the Fed funds rate at 0.08%. SEC Form N-PORT shows XHE (SPDR S&P Health Care Equipment ETF) had a net outflow of -17.5M USD in the quarter to 2021-06-30, or -2.2% of its 0.81bn net assets. The outflow came in three near-equal months: -5.9M, -5.9M and -5.6M. XHE ranked 10 of 12 by flow share; six of the eleven funds it was ranked against showed inflows on their own latest public quarter. The broad healthcare fund XLV showed +4.7%, but on its own latest public quarter, which the engine does not establish as the quarter to 2021-06-30. XHE's quarter ended 112 days before the analysis date, and its N-PORT was filed 58 days before it. Over one year XHE returned +27.73% against SPY's +33.16%, a lag of -5.43pp.
- P8: The industry trades at a premium, not a discount. The peer median P/E is 42.58x across seven names:
- MDT 42.6x
- JNJ 24.6x
- SYK 50.1x
- ZBH 34.1x
- ABT 34.7x
- BSX 120.2x
- EW 49.6x

The S&P 500 trailing P/E is 28.0x, also on reported earnings, so the industry median sits about 52% above the market. Only JNJ, a diversified conglomerate, trades below the market multiple. CPI inflation is 5.4% against a 0.08% policy rate.
- P9: The company's 8-K of 2021-09-28 states that the COVID-19 resurgence cut spine surgical procedure volumes in Q3 2021, and that the effect continued into September. The company expects its own Q3 U.S. spine revenue to grow over 25% year-on-year. It also expects that revenue to fall sequentially from Q2 2021.
- P4: While passive ETF money left the sub-industry, active specialist money flowed into this one spine company through direct transactions within ten months:
- a follow-on offering raising $107.7M net at $8.75 (October 2020);
- a $138.0M private placement at $11.11 to fund the EOS imaging tender offer (total purchase price up to ~$116.9M), led by Squadron Capital with Perceptive Advisors, Avidity Partners and First Light Asset Management;
- $316.25M of 0.75% convertible senior notes due 2026, at an initial conversion price of ~$18.34 (August 2021).

The dossier has no industry-wide M&A or PE/VC volume series.
- P5: The company is a producer that depends on intermediaries. Surgeons choose the products, hospitals are billed, and independent distributors and direct representatives are paid commissions.

The Risk Factors state that most of its independent distributor arrangements are still non-exclusive, and that those distributors can carry competing products. Exclusivity is a stated goal, not an achieved state:
- the 10-K says it intends to 'drive toward a fully exclusive network of independent and direct sales agents';
- its January 2021 investor deck puts the walk toward exclusivity at '~30%' complete.

What has changed is the share of U.S. revenue through 'strategic' distributors: about 60% in 2017, 92% in 2020 and 95% in Q1 2021. The company has also committed to exit non-strategic, stocking and physician-owned distributors, which carried more than $30.0M of annualised revenue before 2017. Strategic is not the same as exclusive.

On the buyer side, the Risk Factors state that GPOs, independent delivery networks and large single accounts use their market power to consolidate purchasing and exert downward pressure on prices.

**Sources**

- Yahoo Finance Sector ETF (XHE) -- DERIVED_METRIC (computed by this engine, not quoted): Monetary liquidity is very loose, but little of it reached the industry fund. The engine's liquidity composite reads +13.17pp: real M2 YoY +13.16% less a real policy-rate YoY change of -0.01pp, with the Fed funds rate at 0.08%. SEC Form N-PORT shows XHE (SPDR S&P Health Care Equipment ETF) had a net outflow of -17.5M USD in the quarter to 2021-06-30, or -2.2% of its 0.81bn net assets. The outflow came in three near-equal months: -5.9M, -5.9M and -5.6M. XHE ranked 10 of 12 by flow share; six of the eleven funds it was ranked against showed inflows on their own latest public quarter. The broad healthcare fund XLV showed +4.7%, but on its own latest public quarter, which the engine does not establish as the quarter to 2021-06-30. XHE's quarter ended 112 days before the analysis date, and its N-PORT was filed 58 days before it. Over one year XHE returned +27.73% against SPY's +33.16%, a lag of -5.43pp.
- Yahoo Finance S&P 500 ETF (SPY) -- DERIVED_METRIC (computed by this engine, not quoted): The industry trades at a premium, not a discount. The peer median P/E is 42.58x across seven names:
- MDT 42.6x
- JNJ 24.6x
- SYK 50.1x
- ZBH 34.1x
- ABT 34.7x
- BSX 120.2x
- EW 49.6x

The S&P 500 trailing P/E is 28.0x, also on reported earnings, so the industry median sits about 52% above the market. Only JNJ, a diversified conglomerate, trades below the market multiple. CPI inflation is 5.4% against a 0.08% policy rate.
- 8-K filed 2021-09-28, EX-99.1

**It lacked**

- {"data": "SEC Form N-PORT net flows for the quarter ended 2021-09-30 for XHE (SPDR S&P Health Care Equipment ETF) and all US sector ETFs, on a common period, or (MISSING)
- {"data": "Aggregate disclosed M&A deal value and deal count in medical devices / orthopaedic-spine, 2019 to 2021 YTD", "question": "Wie hoch ist das Volumen der (MISSING)
- {"data": "Private-equity and venture-capital investment in medtech / spine devices (deal value and count, 2019 to 2021 YTD, e.g. NVCA/PitchBook medtech series)" (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The medical-device industry shows weak macro participation: average |correlation| is 0.140 and the measured position effect is +0.005. Macro gives the short neither a tailwind nor a headwind, so sizing must rest on the micro case. CPI at 5.4% against a -0.175 correlation mildly helps the short. M2 growth of +13.2% has already let the company pre-empt a funding squeeze through its 0.75% convertible, which works against the short. The industry's real demand driver is COVID hospital capacity, not GDP or sentiment. Two questions remain open. First, the sign of the sentiment driver, since the dossier has no sentiment level. Second, whether the +0.203 yield correlation turns negative once yields rise on Fed tightening rather than on growth; that is the most likely correlation break and the trigger that would give the short macro support.

**Evidence it rests on**

- P10: The industry ETF XHE barely moves with the macro series. Its scale-invariant correlations over the trailing 60 months are GDP +0.026, M2 +0.155, CPI -0.175, consumer sentiment -0.143 and 10Y yield +0.203. Average absolute correlation is 0.140 and the net signed average is +0.013. The engine labels the regime STAGFLATION (favourability -0.40), yet real GDP growth reads +6.7% and recession probability 1.6%, so the label rests mainly on CPI at +5.4%. The measured product of participation, backdrop and SHORT direction is +0.005.
- P11: Inflation correlation: the XHE/CPI correlation is -0.175 (beta -0.874), the second-strongest of the five drivers. CPI runs +5.4% YoY and the global commodity input index +20.4% YoY. The company's 10-K says payors push back on device pricing. It also says raw materials (titanium, stainless steel, PEEK) are a small part of cost of revenue and that a 10% commodity move would not have had a material impact.
- P12: Demand drivers: XHE's correlations with real GDP (+0.026) and consumer sentiment (-0.143) are close to zero, even with GDP at +6.7%. Spine surgery is paid by Medicare, Medicaid and private insurers, not by consumers out of pocket. The 8-K of 2021-09-28 shows the driver that actually matters. A COVID resurgence pressured U.S. spine procedure volumes and hospital operations in Q3 2021. The company now expects Q3 U.S. spine revenue to fall sequentially from Q2 while still growing over 25% YoY.
- P4: Rates: the 10Y yield is the sector's strongest correlation at +0.203 (beta +5.202). Today it meets a fed funds rate of 0.08%, a 10Y of about 1.65% (the WACC basis), a 10Y-2Y spread of +1.25% and CPI of 5.4%, so the real policy rate is deeply negative.

At the company level, the 10-K quantified the floating-rate exposure on $49.3M of LIBOR-based debt as about $0.5M of pre-tax income per 100bp. The term loan carries LIBOR + 8.0% with a 9.0% floor. The 8-K of 2021-08-10 confirms that $316.25M of 0.75% fixed-rate convertible notes due 2026 were issued. The pricing release says the company 'intends to use approximately $45.2 million of the net proceeds to repay all of the outstanding balance under, and terminate, its term loan'. It also intends to use about $8.2M to repay the inventory financing. No input confirms that either repayment has been completed.
- P5: Money supply: XHE's correlation with M2 is +0.155, and M2 is growing +13.2% YoY. At the company level, the investment depends on capital-market liquidity:
- accumulated deficit of $638.0M;
- a $107.7M net equity offering at $8.75 in October 2020;
- a $138M private placement at $11.11, closed March 2021;
- $316.25M of convertible notes at an $18.34 conversion price with a $27.68 capped call, issued August 2021.
The measured 13.21-month cash runway uses June 30, 2021 cash of $76.6M, before the convertible proceeds. The share price is $12.26 against a 52-week range of $8.27-$19.36.

**Sources**

- Yahoo Finance Sector ETF Monthly Returns (XHE) -- DERIVED_METRIC (computed by this engine, not quoted): The industry ETF XHE barely moves with the macro series. Its scale-invariant correlations over the trailing 60 months are GDP +0.026, M2 +0.155, CPI -0.175, consumer sentiment -0.143 and 10Y yield +0.203. Average absolute correlation is 0.140 and the net signed average is +0.013. The engine labels the regime STAGFLATION (favourability -0.40), yet real GDP growth reads +6.7% and recession probability 1.6%, so the label rests mainly on CPI at +5.4%. The measured product of participation, backdrop and SHORT direction is +0.005.
- 10-K filed 2021-03-05, Item 1: Business
- 8-K filed 2021-09-28, EX-99.1

**It lacked**

- {"data": "University of Michigan Consumer Sentiment index (FRED UMCSENT), level and 6-month change to September/October 2021", "question": "Wie stark korreliert (MISSING)
- {"data": "HHS/CDC U.S. COVID inpatient bed occupancy series and an elective-procedure volume index for spine, monthly 2020-2021", "question": "Wie sehr ist mein (MISSING)
- {"data": "Rolling 24-month XHE correlation with the 10Y Treasury yield, split by periods of Fed tightening (e.g. 2018) versus easing, plus the trailing 6-month  (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: PASSED

**Conclusion**

The macro bands are stretched to the rich side. CAPE (37.62x, z=+2.90) and Q (1.78x, z=+2.94) are genuine extremes. The dividend yield (1.33%, z=-1.32) and the Fed-funds rate (0.08%, z=-1.26) are statistically only elevated, but the policy rate sits at its zero floor against 5.4% CPI. The composite (z=+2.106, RICHLY_VALUED) makes Factor 5 a headwind for this name. The industry's P/S is also at the top of its own six-year band (5.43x, up every year from 3.51x) while spine procedure volumes are pressured, and this company trades above that band (8.47x). Left open: the Buffett ratio is unavailable; the industry band covers only a low-rate era, so its 'maximum' is not confirmed on a longer history; and the timing of reversion depends on a Fed tightening path the dossier does not contain. CAPE/Q reversion is a multi-year force unless rate normalisation brings it into a 6-18 month window.

**Evidence it rests on**

- P13: The broad US market sits at the rich extreme of its own history on the two gauges this engine could measure directly. The Shiller CAPE is 37.62x, z=+2.90 against its own historical mean. The Q-ratio is 1.78x, z=+2.94. The S&P 500 trailing P/E is 28.0x on September 2021 prices over earnings for the four quarters to June 2021. The combined signed composite is z=+2.106 (RICHLY_VALUED) on 4 of 5 real inputs. The Buffett ratio reads UNAVAILABLE.
- P14: The policy-rate band is at its floor while inflation and money growth run hot. The Fed funds rate is 0.08% (z=-1.26), CPI inflation is 5.4% YoY, M2 is +13.2% YoY, the 10-year Treasury yield is 1.65% (the WACC basis) and the 10Y-2Y spread is +1.25%. The implied real policy rate is about -5.3%. Recession probability is 1.6%.
- P15: The S&P 500 dividend yield is 1.33%, z=-1.32 against its last 30 years. The VIX is 15.5.
- P4: The industry's P/S band is at its own ceiling. The peer median (MDT, JNJ, SYK, ZBH, ABT, BSX, EW) rose every year: 3.51x (2016), 4.10x (2017), 4.18x (2018), 4.74x (2019), 5.07x (2020) and 5.43x (2021), the 100th percentile of its 6-year range and up 55% from the low. Industry volumes are not supporting the stretch. The company's 28 September 2021 update says Q3 spine procedure volumes were hurt by COVID, with the impact persisting into the final month of the quarter. ATEC itself trades at 8.47x P/S, above the top of the industry band.
- P5: The rich equity band is the funding channel for loss-making device companies in this industry. ATEC's 10-K states it will seek outside funds. Within the year it raised about $107.7M net in an October 2020 offering and a $138.0M private placement at $11.11 in March 2021. In August 2021 it priced $316.25M of 0.75% convertible notes, including the over-allotment, with an initial conversion price about 32.5% above the $13.84 share price. Its cash runway on trailing FCF burn is 13.21 months.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): The broad US market sits at the rich extreme of its own history on the two gauges this engine could measure directly. The Shiller CAPE is 37.62x, z=+2.90 against its own historical mean. The Q-ratio is 1.78x, z=+2.94. The S&P 500 trailing P/E is 28.0x on September 2021 prices over earnings for the four quarters to June 2021. The combined signed composite is z=+2.106 (RICHLY_VALUED) on 4 of 5 real inputs. The Buffett ratio reads UNAVAILABLE.
- FRED DDDM01USA156NWDB Buffett-Ratio + FRED FEDFUNDS Band -- DERIVED_METRIC (computed by this engine, not quoted): The policy-rate band is at its floor while inflation and money growth run hot. The Fed funds rate is 0.08% (z=-1.26), CPI inflation is 5.4% YoY, M2 is +13.2% YoY, the 10-year Treasury yield is 1.65% (the WACC basis) and the 10Y-2Y spread is +1.25%. The implied real policy rate is about -5.3%. Recession probability is 1.6%.
- Market-Wide Valuation Composite Z-Score Engine -- DERIVED_METRIC (computed by this engine, not quoted): The S&P 500 dividend yield is 1.33%, z=-1.32 against its last 30 years. The VIX is 15.5.

**It lacked**

- {"data": "Buffett indicator: Wilshire 5000 total market capitalisation (or Fed Z.1 nonfinancial corporate equities) divided by US nominal GDP, with its long-run (UNAVAILABLE)
- {"data": "Medical-device industry median P/S over 20+ years (e.g. 1999-2021 for the same peer set or the XHE/IHI constituents), so the 5.43x reading is set agai (MISSING)
- {"data": "Fed funds futures implied policy path and the September 2021 FOMC dot plot as of 2021-10-20", "question": "Auf welchem Level befinden sich die Leitzin (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The spine industry's real success factors are new-product introduction that wins surgeon adoption, control of exclusive independent distribution, and hospital/GPO access under Medicare-benchmarked reimbursement. These operate in a mature US market of about $8B that is in Homm's 'status quo' state: spine-relevant peers grew about -1.5% at the median, and the broad peer set slowed to +0.6%. The decisive category is industry, specifically US elective procedure volume gated by COVID hospital capacity. It turned negative in Q3 2021, with a sequential decline guided, but looks deferred rather than destroyed given 6.7% GDP growth. Distributor consolidation creates positive share-shift momentum for focused challengers. Country momentum is positive US macro, currency is immaterial, and the direction of politics for spine is not settled by rule counts. The company's high margin percentile mainly reflects lower inventory write-downs rather than pricing power. Still open are 2021 like-for-like spine market growth, CMS and FDA policy direction for spine, and the timing of the post-wave volume rebound.

**Evidence it rests on**

- P16: The engine's peer set (filed revenue, latest fiscal year at the date) shows median revenue growth of +0.6%, down from +4.3% the prior year, a deceleration of 3.7pp, with a 20.5pp spread across peers. The 10-K-named peers that actually sell spine implants are ZBH (-12.0%), SYK (-3.6%), JNJ/DePuy Spine (+0.6%) and MDT (+4.2%), with a median of about -1.5%. ABT (+8.5%, carried by COVID diagnostics), EW (+0.9%, structural heart) and BSX (-7.7%) are not spine businesses. On the same consolidated GAAP basis, the company grew +28% in FY2020 ($144.9M vs $113.4M). New products made up about 67% of US revenue in 2020, against 37% in 2019. Product categories per case rose to 1.9 from 1.7, and revenue per case rose 13%. GAAP gross margin of 70.8% sits at the 92nd percentile of the company's own 12-year range. The filing attributes the US margin gain mainly to lower non-cash excess-and-obsolescence expense ($7.0M vs $8.6M), with product mix and SafeOp amortization as partial offsets. On the company's non-GAAP basis excluding E&O, US gross margin fell to 77.5% from 79.3%. R&D is 12.9% of revenue. Like-for-like caveat: the peers are multi-segment and on different fiscal years (MDT's ends in April), so the roughly 30-point growth gap is indicative only.
- P17: The scarce input in spine is the independent sales agent who carries surgeon relationships. Strategic distributors supplied 92% of the company's US revenue in 2020, up from 88% in 2019, 80% in 2018 and about 60% in 2017. Strategic-channel revenue grew 37% in 2020 ($129.9M vs $95.1M), while legacy and terminated revenue fell 15.4%. The company has committed to exit stocking and physician-owned distributors, which represented more than $30.0M of annualized revenue before 2017.
- P18: This is the decisive near-term factor (industry/country): US elective spine procedure volume, gated by hospital capacity. The 10-K reports that after early-pandemic deferrals, procedural volumes 'returned to pre-pandemic levels' in H2 2020. The 28 September 2021 8-K reports that the Q3 2021 COVID resurgence pressured spine procedures into September. It guides US spine revenue up more than 25% year on year but down sequentially from Q2 2021, when organic revenue grew 93% against a depressed Q2 2020. US macro is strong: real GDP +6.7%, recession probability 1.6%, Fed funds 0.08%, M2 +13.2%.
- P4: Politics. CMS, the payment-setting regulator, published 47 binding rules in the 12 months to 2021-10-20, against 31 the year before (+51.6%); the latest is the Hospital Inpatient Prospective Payment System rule. FDA published 32 against 53 (-39.6%). The most recent FDA rule named is 'General and Plastic Surgery Devices; Reclassification of Certain Surgical Staplers' (2021-10-08), which is a device reclassification outside spine. All of the company's US products are Class II 510(k)-cleared devices. The 10-K notes that COVID 'delayed FDA approval with respect some products.' Government is unified Democratic (Biden, a 50-50 Senate with VP tiebreak, Democratic House) at least until the 2022-11-08 midterm. The filing flags that private payers may withdraw coverage if spine procedures move outpatient without supporting data, and that OIG/DOJ scrutiny of physician-owned distributors has risen since 2013.
- P5: Country and currency. The company's spine implant business is confined to the US by contract. Under the 2016 sale of its international business to Globus, it cannot sell spinal implants abroad until two years after the supply agreement ends. The agreement expires in August 2021, which implies roughly August 2023. Q2 2021 international revenue was $2.96M of $62.25M (4.7%), consisting of EOS imaging plus the residual Globus supply. EOS is Paris-based. Its December 2020 slide puts 40% of the installed base in North America, 44% in EMEA and 16% in AsiaPac, so about 60% sits outside North America. The USD broad effective rate weakened 3.36% (120.08 in 2021-08 vs 124.25 in 2020-08). The commodity input index rose 20.4%, but the 10-K states that raw materials are a small portion of cost of revenue.

**Sources**

- 10-K filed 2021-03-05, Item 1: Business
- 8-K filed 2021-09-28, EX-99.1

**It lacked**

- {"data": "Quarterly 2021 US spine segment revenue for the spine pure-plays and spine units (NuVasive, Globus Medical, Medtronic Cranial & Spinal, DePuy Synthes  (MISSING)
- {"data": "HHS/CDC weekly US COVID-19 hospital inpatient occupancy series for Q3 to Q4 2021, alongside elective surgery volume indices", "question": "Timing of t (MISSING)
- {"data": "CMS CY2022 OPPS/ASC final rule provisions on spinal fusion CPT codes (inpatient-only list status, ASC covered procedures list, payment rates), and any (MISSING)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The market is stretched (CAPE 37.6x, S&P 500 at 28.0x trailing) but calm (VIX 15.5). Its main correction risk is a -5.3% real policy rate that must eventually close; no recession or credit trigger is in sight. The spine-implant niche behaves offensively despite the defensive Healthcare label, because elective volumes move with hospital capacity, as the 2021-09-28 pre-announcement shows. At beta 1.17 the stock carries only about 5% a month of index risk at current VIX. The engine's STAGFLATION label is contradicted by 6.7% real growth and a 1.6% recession probability. The commodity-inflation leg barely touches 70%-gross-margin implants, and rate tightening reaches the company mainly through its multiple: the confirmed 0.75% convertible and the disclosed ~$0.5M-per-100bp floating-rate sensitivity limit the funding channel, whether or not the announced term-loan repayment has been carried out. The measured +0.40 favourability for the short is therefore overstated. The probability-weighted top-down payoff is only about +2-4% at 1.3-1.8:1, which supports at most a small short with a stop near $15. Implied volatility, short interest and the Fed path were not available to size the drawdown or squeeze risk precisely.

**Evidence it rests on**

- P19: At 2021-10-20 the market priced at a Shiller CAPE of 37.6x and an S&P 500 trailing P/E of 28.0x. The other readings were CBOE VIX 15.5, M2 money supply +13.2% YoY, Fed funds 0.08%, CPI +5.4% YoY, 10Y-2Y spread +1.25%, real GDP growth +6.7% and a recession probability of 1.6%. The engine labels this regime STAGFLATION (favourability -0.40). Only half of that label fits the data. The inflation side is real: CPI is 5.4% and the commodity input index is up 20.4%. The stagnation side is contradicted: 6.7% real growth with a 1.6% recession probability describes an overheating reflation.
- P20: The company's 8-K of 2021-09-28 says the COVID resurgence cut spine procedure volumes in Q3 2021. It now expects Q3 U.S. spine revenue to fall sequentially from Q2 while still growing more than 25% YoY. Over the same year the Medical Devices industry ETF (XHE) returned +27.7%. ATEC trades at $12.26, below its $13.84 close of August 5, 2021, and 37% below its 52-week high of $19.36.
- P21: Point-in-time beta is 1.17 (MILDLY_OFFENSIVE). A VIX of 15.5 implies a one-month, one-sigma S&P move of about 4.5% (15.5/sqrt(12)). At beta 1.17 that is about 5.2% for this stock, or about 9% over three months. The stock's own 52-week range, $8.27 to $19.36, spans a factor of 2.3. Its industry is anchored by diversified megacaps it names as competitors: Medtronic, Johnson & Johnson (DePuy), Stryker and Zimmer Biomet. The peer median P/E is 42.6x.
- P4: The global commodity input index is up 20.4% YoY and CPI is up 5.4%; this is the inflation half of the engine's stagflation label. The company's 10-K says its titanium and stainless-steel raw materials are a small part of cost of revenue. It also states that a 10% change in commodity prices would not have had a material impact on 2020 results. Consolidated GAAP gross margin was 70.8% in 2020.
- P5: Two things are confirmed. On 2021-08-10 the company issued $316.25M of 0.75% fixed-coupon convertible notes due August 2026, including the fully exercised $41.25M option, with an initial conversion price of about $18.34. It paid about $39.8M for capped calls, which cap dilution at $27.68. Some things are only announced. The press releases say the company intends to use about $45.2M of proceeds to repay and terminate the Squadron term loan and about $25M to repurchase roughly 1.806M shares. No filing up to 2021-10-20 confirms that either was carried out. The term loan stood at $45.0M principal at June 30, 2021, at LIBOR+8% with a 9% floor and 12% ceiling. Cash was $76.6M at that date, before the issue. The company's own sensitivity on its floating-rate debt ($49.3M at year-end 2020) is about $0.5M of pre-tax income per 100bp.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): At 2021-10-20 the market priced at a Shiller CAPE of 37.6x and an S&P 500 trailing P/E of 28.0x. The other readings were CBOE VIX 15.5, M2 money supply +13.2% YoY, Fed funds 0.08%, CPI +5.4% YoY, 10Y-2Y spread +1.25%, real GDP growth +6.7% and a recession probability of 1.6%. The engine labels this regime STAGFLATION (favourability -0.40). Only half of that label fits the data. The inflation side is real: CPI is 5.4% and the commodity input index is up 20.4%. The stagnation side is contradicted: 6.7% real growth with a 1.6% recession probability describes an overheating reflation.
- 8-K filed 2021-09-28, EX-99.1
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "ATEC 30-day and 90-day options implied volatility as of 2021-10-20", "question": "Besteht das Risiko einer Korrektur oder gar eines Crashs? Wenn ja, w (UNAVAILABLE)
- {"data": "ATEC short interest as % of float (exchange settlement data, September-October 2021), including convertible-arbitrage hedge shorts after the August 20 (UNAVAILABLE)
- {"data": "Fed funds futures implied policy-rate path for 2022 as of 2021-10-20", "question": "Besteht das Risiko einer Korrektur oder gar eines Crashs? Wenn ja, (MISSING)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The macro cycle is late-stage easy money turning vicious: CPI is 5.4% with the policy rate at 0.08% and central-bank assets still growing 19.9%, so the next year points to tightening. For ATEC the direct input squeeze is modest. Raw materials are a small part of a cost of revenue at 29% of sales, organic US non-GAAP gross margin held at 77.9% in Q1 2021, and interest is a small line. Interest is not fixed at 0.75%, though: the 6% EOS OCEANEs run to May 2023, the French state-guaranteed loans reprice if extended, and the floored term loan stays until its intended repayment is confirmed. The +6.12pp composite overstates the spine wage exposure through an SG&A proxy that counts commissions and non-cash charges, but EOS adds a euro wage bill (16.7M euros in 2020, about 70% of its revenue) that the 296-person US end-2020 headcount misses. The strongest effects are rates acting on the valuation and funding of a loss-making firm that fails the interest-coverage test, and inflation reaching hospitals as lost procedure volume and price pressure. Still open: the contract mix, the SG&A split, the economy-wide zombie share, whether the term-loan repayment happened, and the price terms of the $28.8M EOS purchase commitment.

**Evidence it rests on**

- P22: US monetary settings on 2021-10-20 are maximal easing against rising inflation. The policy rate is 0.08%, CPI is +5.38% YoY, M2 is +13.16% YoY and central-bank total assets are +19.88% YoY. Real GDP is +6.7%, the 10Y-2Y spread is +1.25%, Shiller CAPE is 37.6x and the S&P trailing P/E is 28.0x. The medical-device ETF XHE returned +27.7% over 1Y and the 7-peer median P/E is 42.6x.
- P23: The dossier holds no economy-wide or industry zombie-share figure, so Homm's zombie question cannot be answered at that level. The company itself was incorporated in March 2005 and has the profile of one. FY2020 operating income was -$58.9M against $12.4M of interest expense, so interest coverage is negative, and the accumulated deficit is $638.0M. Within ten months it was funded by cheap money and state support: a $107.7M net follow-on at $8.75, a $138M PIPE at $11.11 and a $316.25M convert at 0.75%. Its $4.3M PPP loan was forgiven in July 2021, and EOS took 4.7M euros of French COVID loans that are 90% state-guaranteed.
- P24: Rates. The company carried $49.3M of floating debt at FY2020 and again at June 30, 2021. The Squadron term loan ($45.0M) prices at LIBOR+8% with a 9% floor and 12% ceiling. The inventory financing ($7.5M at June 30) is LIBOR+8% with a 9% floor. Item 7A sized a 100bp rise at about $0.5M. In August 2021 the company issued $316.25M of 0.75% fixed convertible notes due August 2026. It stated it intends to use about $45.2M of the proceeds to repay and terminate the term loan and about $8.2M to repay the inventory financing. No filing up to 2021-10-20 confirms either repayment. Interest-bearing debt outside the 0.75% notes: about $15.1M (12.6M euros) of EOS OCEANEs at 6% to May 31, 2023, and EOS state-guaranteed loans of $0.5M and $5.1M that, if extended beyond their 12-month term, carry the banks' refinancing cost. The measured financing term is -0.00% (FEDFUNDS -0.01pt x leverage 0.31x, weight 6%); the 0.31x is a June 30 balance that predates the notes. Currency. The EOS acquisition adds euro costs. The company lost $1.7M on the forward that hedged the 95.6M-euro tender and holds $8.0M of forwards for EOS.
- P4: Material costs. Commodity inputs (PPIACO) are +20.41% YoY at a 20% weight. FY2020 cost of revenue was $42.4M on $144.9M revenue (29%), of which $7.0M was non-cash excess and obsolete charges. The filing states that a 10% commodity move would not have been material. PEEK comes from a single source, Invibio, and third parties make all implants and instruments. Through June 2021 no squeeze is visible on a like-for-like basis. US non-GAAP gross margin was 77.9% in Q1 2021 against 78.0% in Q1 2020. In Q2 2021 cost of revenue excluding EOS rose 77% while organic volume added about 89% to revenue. The Q2 consolidated non-GAAP gross margin of 73.2% (77.5% in Q2 2020) includes EOS from May 13, so it is not a clean read on input costs. EOS also brought a $28.8M minimum purchase commitment running through December 2025.
- P5: Labour costs. Wage costs (ECIALLCIV) are +2.84% at a 75% weight, which drives most of the +6.12pp composite. That weight comes from an SG&A proxy: FY2020 SG&A was $129.2M, or 89% of revenue. Per the filing, SG&A includes sales commissions paid on hospital payment received, $15.0M of stock-based compensation and depreciation of surgical instruments. The filing's headcount of 296 counts U.S. employees at December 31, 2020 (undesired turnover below 3% in 2020), before the EOS acquisition. EOS alone has more than 160 employees across the U.S., France, Canada, Germany and Singapore. Its 2020 payroll was 16.7M euros for 167 average staff against 23.8M euros of revenue. The 10-Q attributes H1 2021 restructuring costs of $1.3M to severance, social plan benefits and related taxes, the Memphis distribution center opening and closing the old headquarters. Pass-through: the contract mix is UNAVAILABLE, and the filing describes GPO and payer pricing pressure. On 2021-09-28 the company said the COVID resurgence pressured spine procedure volumes and guided Q3 US spine revenue down sequentially from Q2.

**Sources**

- FRED St. Louis Fed API (PPIACO) -- DERIVED_METRIC (computed by this engine, not quoted): US monetary settings on 2021-10-20 are maximal easing against rising inflation. The policy rate is 0.08%, CPI is +5.38% YoY, M2 is +13.16% YoY and central-bank total assets are +19.88% YoY. Real GDP is +6.7%, the 10Y-2Y spread is +1.25%, Shiller CAPE is 37.6x and the S&P trailing P/E is 28.0x. The medical-device ETF XHE returned +27.7% over 1Y and the 7-peer median P/E is 42.6x.
- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-08-10, 8-K

**It lacked**

- {"data": "Share of US revenue sold under fixed-price GPO/hospital contracts versus case-priced or escalator contracts, with contract durations", "question": "Ca (UNAVAILABLE)
- {"data": "Breakdown of SG&A into fixed salaries, variable distributor commissions, stock-based compensation and instrument depreciation (10-K/10-Q note or MD&A  (MISSING)
- {"data": "Share of US-listed medical-device firms with EBIT/interest below 1 for three consecutive years (e.g. BIS/OECD zombie-firm series or a computed screen  (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: PASSED

**Conclusion**

Government involvement in US spine devices is high, and its direction differs by channel. Regulation through FDA 510(k) and QSR acts as a protective entry barrier. Payment through Medicare as the price benchmark, the 2% sequester and imaging-center cuts is a negative pricing force, sharpened by 124.5% debt/GDP and a -12.5%-of-GDP deficit. Enforcement under AKS and FCA has cleaned up distribution but leaves tail risk, including the company's own grants of stock to referring surgeons. Public-health policy is again suppressing Q3 2021 volumes, and subsidies (PPP $4.3M, forgiven) are immaterial. There is no state monopoly and no crowding out of private producers or private credit: policy-driven near-zero rates let this loss-maker borrow at 0.75%. That support reverses with monetary tightening. Left open: the government share of health spending, the device-tax status (the filing is stale) and the forward CMS rate path for spinal fusion.

**Evidence it rests on**

- P25: The state is borrowing heavily: the US federal deficit over the 12 months to 2021-08 was -$2,835.2bn, or -12.5% of GDP (fiscal 2020: -15.0%). General government debt is 124.5% of GDP and government spending is 31.8% of GDP. This borrowing is not crowding out private credit. Fed Funds is 0.08%, M2 is growing +13.2% YoY and the 10Y yield is 1.65%. Within this window a company with ROIC of -29% raised $138M in a PIPE at $11.11 (closed 2021-03-01), and then $316.25M of convertible notes at a 0.75% coupon (8-K filed 2021-08-10). Those notes refinance a Squadron term loan priced at LIBOR+8.0% with a 9.0% floor. On a coupon-to-coupon basis that is 0.75% against at least 9.0%. The engine's 18.53% cost of debt is an effective rate that includes amortised warrant discount, so it is not compared here.
- P26: The state is the industry's price-setter. Medicare reimbursement anchors spine-procedure economics, and the filing records standing government cuts. These are the Budget Control Act's 2% per fiscal year reduction to Medicare provider payments, in force through 2025, and the American Taxpayer Relief Act's further cuts to hospitals and imaging centers. Imaging centers are now a customer group through the EOS acquisition. The filing also flags that outpatient migration could cost private-payer coverage absent supporting data. The fiscal backdrop is 124.5% debt/GDP and a -12.5%-of-GDP deficit.
- P27: The state acts as a gatekeeper, not a producer, in this market. All of the company's US products are Class II devices cleared under 510(k). Per the filing, the FDA's goal is 90 days but clearance usually takes 9-12 months; a PMA has a 180-day statutory review that in practice can take years. Quality System Regulation and post-market surveillance apply continuously. The filing notes that COVID-19 diverted FDA resources and delayed some approvals. The company launched 11 products in 2020 and guides to 8-10 launches in 2021. The state holds no monopoly position: there is no state-owned spine-implant producer. Competitors are private: Medtronic, J&J, Stryker, NuVasive, Zimmer Biomet, Globus, SeaSpine.
- P4: Government fraud-and-abuse enforcement has restructured spine distribution. After the OIG's 2013 Special Fraud Alert on physician-owned distributors and later DOJ cases, the company committed to exit non-core, stocking and physician-owned distributors. These represented more than $30.0M of annualized revenue before 2017. Strategic distribution rose to 92% of US revenue in 2020 and 95% in Q1 2021. Residual exposure remains: the filing states that some referring surgeons hold company stock received for services. Separately, the 2017 Development Services Plan authorizes up to 7,000,000 shares for royalty and development payments to third parties, with 6,709,000 granted as of 2021-06-30. False Claims Act liability is up to treble damages plus $10,000-$22,000 per claim.
- P5: Public-health policy is again gating demand. The company's 2021-09-28 8-K guides that Q3 2021 US spine revenue will grow more than 25% YoY against Q3 2020 US products revenue of $40.1M, which implies more than about $50.1M. It also guides that Q3 will be down sequentially from Q2, when preliminary US revenue excluding EOS was $55.4-56.0M. Both figures exclude EOS, and the Q3 number is guidance rather than a result. State relief to the industry was small: the $4.3M PPP loan was forgiven in July 2021. That compares with Q2 2021 SG&A of $60.7M for a single quarter. EOS separately drew French state-guaranteed loans of about EUR 4.7M.

**Sources**

- 8-K filed 2021-08-10, 8-K
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "CMS National Health Expenditure Accounts 2020: share of US health spending financed by Medicare, Medicaid and other public programs", "question": "Wie (MISSING)
- {"data": "Current legal status of the 2.3% medical device excise tax under 26 U.S.C. 4191 (the 10-K describes only the 2016-2017 moratorium)", "question": "Erhö (MISSING)
- {"data": "CMS FY2022 IPPS final rule relative weights and rates for spinal-fusion MS-DRGs 453-460, plus the post-COVID status of the 2% Medicare sequester", "qu (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The measured climate-policy pressure (+52.69% composite, driven by a +104.29% carbon price) does not reach this industry in any material way. Spine implant makers outsource manufacturing, and metal inputs are a 'small portion' of cost behind roughly 70% gross margins, so the NEUTRAL tier holds and green policy is neither a tailwind nor a headwind. The government-policy exposure that matters is health policy, and it is a moderate headwind that varies by region. U.S. Medicare cuts through 2025 and payor price scrutiny weigh on pricing. Anti-kickback and POD enforcement shapes industry channels and leaves this company's existing surgeon stockholdings and surgeon royalty ties as an open regulatory tail. The 6.7M contingent Development Services Plan grants are not equity paid, since none are deemed probable of equity election. COVID-driven restrictions on elective surgery in the U.S. and Europe cut Q3 2021 volumes, partly offset by PPP forgiveness and French state-guaranteed loans. The dossier contains no evidence of ESG campaigns damaging the image of medical devices. Whether theme or meme investing moves the stock cannot be answered, because short interest and flow data are unavailable.

**Evidence it rests on**

- P28: The engine measured the climate-policy channel at +104.29% YoY for the carbon price (KRBN) and only +1.09% YoY for the green-subsidy proxy (FRED TLPWRCONS power construction spending). That gives a composite policy pressure of +52.69%, almost all of it from the carbon price. The engine places Medical Devices in the NEUTRAL tier. The filing lists the principal raw materials as titanium, titanium alloys, stainless steel, cobalt chrome, ceramic, allograft and PEEK, and says all implants and instruments are made by third parties. Item 7A states that a 10% change in commodity prices would not have had a material impact. Consolidated GAAP gross margin was 70.8% in FY2020, against a 10Y median of 66.4%.
- P29: For U.S. spine devices, the policy channel that matters is health policy, not climate policy. The filing records the Budget Control Act of 2011's 2% per-fiscal-year reduction in Medicare payments to providers, in effect through 2025. It records the American Taxpayer Relief Act's further Medicare cuts to hospitals and imaging centers. It notes that third-party payors 'increasingly challenge' procedure and product prices. It also states that political party control of Congress and state elections 'could shift the trajectory of current health policy', including the ACA. Measured government spending is 31.8% of GDP. The filing cites the 2.3% medical device excise tax and a two-year moratorium through 2017, and says nothing about the tax's status after that.
- P30: The regulatory stance in spine has hardened against physician-financial ties. The filing says OIG views physician-owned distributors as 'inherently suspect', and that since 2013 'the OIG has further increased its scrutiny of PODs and the Department of Justice has brought several high-profile cases against physician owners.' It cites False Claims Act exposure of treble damages plus $10,000 to $22,000 per false claim. The filing shows the industry's response: the company cut physician-owned and other non-core distributors that represented more than $30.0M of annualized revenue before 2017, and strategic distribution reached 92% of U.S. revenue in 2020. Physician ties remain, however. The 10-K states that some referring surgeons own company stock received as consideration for services, and that in some instances the company has agreed to pay royalties to surgeons on co-developed products. Separately, the 2017 Development Services Plan authorizes up to 7,000,000 shares to third-party individuals or entities in general, not specifically surgeons. Per the Q2 2021 10-Q, 6,709,000 restricted shares have been granted under it. Those grants are contingent on revenue milestones, settle in cash or shares at the developer's election, and none were deemed probable of equity election as of June 30, 2021.
- P4: The most acute policy shock to the industry in this window comes from public-health measures, and it varies by region. The 10-K states that renewed infection waves in 'the United States and Europe' 'further restricted elective surgeries'. The 2021-09-28 8-K says the COVID-19 resurgence 'pressured surgical procedure volumes in spine' in Q3 2021. Q3 U.S. spine revenue is now expected to grow more than 25% YoY but to fall sequentially from Q2. Government support partly offset the damage. The $4.3M PPP loan was fully forgiven in July 2021. EOS carries French state-guaranteed loans of about EUR4.7M ($5.6M), due in Q1 2022 unless extended. The macro backdrop is strong: real GDP +6.7% and recession probability 1.6%.
- P5: The EOS acquisition adds a second policy jurisdiction, France and Europe. The filing made the deal subject to French state clearance. The AMF cleared the offer on 2021-03-30, and the Minister of the Economy granted foreign-investment authorization under Article L.151-3 of the Monetary and Financial Code the same day. Control passed on 2021-05-13, and the company held 100% of EOS shares by 2021-06-02. EOS contributed $6.1M of post-acquisition revenue in Q2 2021, and management guided about $25M for FY2021. International revenue was $3.0M of Q2's $62.2M consolidated total.

**Sources**

- 10-K filed 2021-03-05, Filing text
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "Short interest as % of float and retail/options flow for ATEC around 2021-10-20", "question": "Gibt es sonstige Ideologien, die sich auf den Markt aus (UNAVAILABLE)
- {"data": "CMS FY2022 IPPS and CY2022 OPPS final-rule payment rates for spinal fusion MS-DRGs 453-460 and outpatient spine procedures", "question": "Wie wirtscha (MISSING)
- {"data": "ESG controversy flags, fund exclusion lists or ESG-index treatment for orthopedic/spinal implant makers (e.g., MSCI or Sustainalytics industry controv (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

ATEC is not cheaper than its peers on any multiple that can be calculated. P/E, EV/EBITDA and P/FCF cannot be calculated because earnings, EBITDA and FCF are all negative, which leaves EV/Sales and EV/gross profit as the deciding measures. The engine's +67% P/S premium is inflated by a FY2020 base that omits EOS and 2021 growth. On like-for-like trailing P/S (TTM 6.4x against the peers' fiscal-2021 5.43x) the premium is about +18%. Counting the 26.6M in-the-money warrants and awards raises it to about +50%. Pro forma for the announced August uses of the convertible, EV/TTM sales is about 6.8x, but no peer EV/Sales was measured to compare it with. Lower-margin EOS revenue (about 34% gross margin on revenue in 2020) makes EV/gross profit worse still. P/B (5.74x; tangible about 16x and shrinking after the capped call and buyback) carries no information. Against its own history the stock trades at about 8x its five-year P/S median, a band set in the distressed microcap years. It also sits roughly 40% below its 52-week peak multiple: a growth multiple partway through de-rating while Q3 sequential revenue is guided down. Two things remain open: the multiples of the true spine pure-play peers (NuVasive, Globus, SeaSpine), and whether the roughly $238M 2021 revenue guide survives the Q3 report, which decides whether the forward multiple converges to peer level.

**Evidence it rests on**

- P31: None of the earnings-based multiples on Homm's list (KGV, EV/EBITDA, K/FCF) can be calculated, because every earnings line is negative. FY2020: net loss $79.0M, GAAP EBITDA -$47.9M (reconciliation in the 8-K of 2021-03-05), adjusted EBITDA -$10.4M, free cash flow -$69.5M. H1 2021 adjusted EBITDA was -$10.7M. Q2 2021 GAAP operating loss was $35.8M on $62.2M of revenue, a -57% margin. The engine's peer medians (P/E 42.58x, EV/EBITDA 41.55x) come from profitable megacaps: MDT, JNJ, SYK, ZBH, ABT, BSX and EW.
- P32: The engine's 8.47x P/S is the $1.23B market cap over FY2020 revenue of $144.9M. That revenue excludes EOS imaging, acquired in May 2021 with the proceeds of 12.4M new shares sold at $11.11, and it excludes H1 2021 growth. TTM revenue to 2021-06-30 is $191.5M (144.9 + 106.4 - 59.7), giving a P/S of about 6.4x. The engine's $1.22B EV uses the June 30 balance sheet. The August 2021 $316.25M convertible was announced with these uses: a $39.8M capped call, a buyback of about $25M, a $45.2M term-loan repayment and an $8.2M inventory-financing repayment. If those were all carried out, net debt rose by about $76M, putting EV near $1.30B, or about 6.8x TTM sales. The peer median of 5.07x matches the industry band's fiscal-2020 value; the band reads 5.43x in fiscal 2021 (Factor 5). On management's 2021 guidance of about $238M, P/S is about 5.2x.
- P33: The measured market cap implies about 100.3M basic shares ($1.23B / $12.26). At 2021-06-30 the company also had:
- 20,525,288 warrants at strikes of $2.00-$5.00, all in the money at $12.26, with total exercise proceeds of about $64.6M;
- 3.6M options (weighted strike about $3.21 at end-2020);
- 8.68M unvested restricted stock awards and units.
Under the treasury-stock method these add about 26.6M shares, roughly 26% of the basic count, for a diluted market cap of about $1.56B. The $316.25M convertible (conversion price $18.34, about 17.2M shares) is out of the money, and a capped call covers it up to $27.68.
- P4: The measured P/B of 5.74x rests on June 30 equity of $213.5M. That equity includes $45.2M of goodwill and $93.0M of intangibles, mostly from EOS, leaving tangible equity of about $75.3M. Price-to-tangible-book (Homm's 'immaterieller K/B') is therefore about 16x. After June 30 the company spent $39.8M on capped calls and announced a buyback of about $25M. The Q2 net loss was $38.2M. The own-history P/B median of 9.36x was set on very small equity bases: $17.6M at end-2018 and $43.6M at end-2019.
- P5: The measured P/S of 8.47x is 684% above the company's own five-year median of 1.08x. That band covers the 2016-2019 turnaround, when the company was exiting non-core distributors that carried more than $30M of annualized revenue. Over the last year the stock has traded between $8.27 and $19.36 and now sits at $12.26, 37% below its high, while TTM revenue grew about 32% (from $144.9M to $191.5M). The trailing multiple has therefore compressed by roughly 40% or more from its 52-week peak, depending on when the peak fell. Factor 5 found the industry P/S at the top of its six-year band (5.43x), with the company priced above that band.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-08-03, EX-99.1
- 10-Q filed 2021-08-03, 10-Q

**It lacked**

- {"data": "Trailing and NTM EV/Sales, P/S and EV/gross profit for the spine pure-play competitors named in the 10-K (NuVasive NUVA, Globus Medical GMED, SeaSpine (MISSING)
- {"data": "ATEC quarterly EV/TTM-revenue and diluted-share P/S series, 2016 to Q3 2021, including the date and level of the 52-week peak ($19.36)", "question": " (MISSING)
- {"data": "Consensus FY2021/FY2022 revenue for ATEC and peers as of 2021-10-20, or ATEC's actual Q3 2021 revenue and updated 2021 guidance", "question": "Ist das (MISSING)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the evidence to 2021-10-20 the company is a value destroyer on all three of Homm's horizons. ROIC of -29.0% and CFROI of -13.9% sit against an 11.4% WACC, there is no dividend, and the free-cash-flow yield is about -5.7%, with the burn roughly doubling to about $142M annualized in H1 2021. In about ten months it raised roughly $546M of net cash (about $569M gross) and turned another $30.0M of debt into shares. The share count is up 89% since 2019, and the loss-making, lower-margin EOS acquisition adds about $100M of mostly intangible capital. The destruction is not cyclical: the losses come from start-up economics (commission-driven SG&A and capital-intensive instrument sets), not from a trough, so the engine's NOT_APPLICABLE value-preservation status is correct, and the Q3 2021 COVID dip is short-term noise on top of it. Three things remain open: whether the 71-73% gross margin can deliver operating leverage, whether EOS delivers adjusted-EBITDA and free-cash-flow accretion by mid-2022, and whether the August 2021 term-loan repayment and buyback were carried out.

**Evidence it rests on**

- P34: The engine measures ROIC at -29.0% and CFROI at -13.9% against a WACC of 11.4%, an economic spread of -40.4pp. In FY2020 the company lost $58.9M at the operating line on $144.9M of revenue, a GAAP operating margin of -40.6%. Operating cash flow was -$46.4M, worse than -$33.1M in FY2019, and free cash flow was -$69.5M. On the $1.23B market cap at $12.26 that is a free-cash-flow yield of about -5.7%. The 10-K says the company has never declared or paid a cash dividend and that the Squadron term loan restricts dividends. The market feed shows the dividend yield as UNAVAILABLE, but the filing makes it zero, not unknown.
- P35: The company keeps adapting and growing its top line. It reports nine straight quarters of double-digit growth, US revenue up 30% in FY2020, new products at 75% of Q4 2020 US revenue, and 11 launches in 2020. The growth has not produced operating leverage. In FY2020 revenue rose $31.4M (+28%) but operating expenses rose $36.5M, and the operating loss widened from -$47.3M to -$58.9M. SG&A was $129.2M, 89% of total revenue, against a US gross margin of 73%. In H1 2021 revenue rose 78% to $106.4M and the GAAP operating loss reached -$54.8M (-51.5%), against -$29.0M (-48.5%) a year earlier. A like-for-like view strips out transaction costs ($5.8M in H1 2021, $4.1M in H1 2020), restructuring ($1.3M) and the whole $7.2M post-acquisition net loss of EOS. On that basis the organic H1 2021 margin is about -40%, against -41.6% a year earlier: roughly 1pp of leverage on about 68% revenue growth. The EOS figure is a net loss, not an operating loss, so the adjustment is approximate. Stock-based compensation doubled from $8.1M to $16.0M.
- P36: Capital raises are coming faster. Over about ten months: 13.14M shares sold at $8.75 in October 2020 ($107.7M net, about $115.0M gross); $30.0M of term debt swapped for 2.70M shares at $11.11 in December 2020, which raised no cash; 12.42M PIPE shares at $11.11 in March 2021 ($131.8M net, $138.0M gross); and a $316.25M 0.75% convertible in August 2021, with estimated net proceeds of about $306.2M, an initial conversion price of $18.34 and up to 22.85M shares at the maximum rate. On a net basis the cash raised is about $546M ($107.7M + $131.8M + ~$306.2M), or about $569M gross, roughly 44-46% of the $1.23B market cap. A further $30.0M of debt became equity on top of that. Weighted shares rose from 52.2M (2019) to 67.0M (2020) and 98.5M (Q2 2021), up 89%. The accumulated deficit grew from $558.9M to $638.0M, then to $699.1M at June 2021. At June 30, 2021, 20.5M warrants were outstanding, struck at $2.00-$5.00. Convertible proceeds paid for a $39.8M capped call and an announced repurchase of about 1.806M shares for about $25.0M, about $13.84 a share. That price is above both 2020-21 issue prices and above today's $12.26. The repurchase is a stated intention and no filing confirms it.
- P4: The company paid $100.0M in total for EOS imaging. The purchase-price allocation books $31.8M of goodwill and $71.5M of intangibles, $103.3M together, more than the consideration. Net tangible assets acquired are therefore about -$3.3M, after taking on $15.3M of OCEANE debt and $21.2M of contract liabilities. EOS's audited 2020 accounts (IFRS, euros) show €23.8M of revenue, a €9.6M operating loss and an €11.2M net loss. Its cost of sales (€11.2M direct plus €4.6M indirect) implies a gross margin of about 34%. That is an IFRS standalone figure on a different basis from the company's 70.8% GAAP margin, so the gap is indicative, not exact. In the seven weeks after closing, EOS added $6.1M of revenue and a $7.2M net loss, and the consolidated GAAP gross margin fell to 66.0% in Q2 2021 from 70.3%. Deal costs were $4.2M in 2020, including a first attempt that was terminated, and $5.8M in H1 2021.
- P5: At June 30, 2021 the balance sheet looks clean: cash $76.6M, total debt $66.8M, cash/debt 1.15, debt/equity 0.31, current ratio 1.92. Interest coverage is negative: FY2020 operating income of -$58.9M against $12.4M of interest expense, about -4.8x. The burn is speeding up. In H1 2021, operating cash flow of -$35.1M plus capex of -$36.0M gave free cash flow of -$71.1M, about $142M annualized and double FY2020's -$69.5M. Most capex went into instrument sets: gross surgical instruments rose $29.8M to $106.5M in six months. At the H1 pace, $76.6M of cash lasts about 6.5 months; the engine's 13.2-month runway uses the FY2020 burn. The August convertible changes the picture: estimated net proceeds of $306.2M, less the $39.8M capped call. If the stated uses are carried out ($45.2M term-loan repayment, $8.2M inventory-financing repayment, about $25.0M of buybacks, none confirmed by a filing, as Factor 8 found), pro forma cash is about $265M against about $338M of gross debt. That is cash/debt of about 0.78, debt/equity of about 1.6x on June equity, and about 22 months of runway at the H1 pace.

**Sources**

- 10-K filed 2021-03-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Form 10-Q for the quarter ended 2021-09-30: confirmation of the term-loan and inventory-financing terminations, the executed share repurchase (shares  (MISSING)
- {"data": "EOS imaging standalone post-acquisition revenue, gross margin, operating income and cash flow (segment or MD&A disclosure)", "question": "Führt das Un (MISSING)
- {"data": "Invested-capital roll-forward and NOPAT basis behind the engine's -29.0% ROIC, including EOS goodwill and intangibles, plus any management target date (MISSING)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company stands out on none of Porter's five forces. It is a newcomer taking share, with about 1.4% of an $8B US spine market dominated by seven better-resourced rivals. GPO and hospital buyers and payers hold the price. Supplier power sits with the licensors behind half of revenue and with non-exclusive sales agents, and the filings disclose no cost advantage or network effect. Its 13% gain in revenue per case comes from more categories per case (1.7 to 1.9), not from price. That leaves only about 1.1% per category, and with no 2020 inflation rate in the dossier this cannot be stated in real terms. Homm's and Buffett's pricing-power tests are not met, and no moat premium is warranted. Still open: whether PTP, SafeOp and the EOS installed base create switching costs the company owns, and the December 2021 NuVasive trial. The dossier's two non-management voices point different ways: a Duke spine surgeon, quoted in the company's own release, endorses EOS's technology, while NuVasive, a competitor and litigant, contests the company's lateral IP. Independent channel checks and the pedicle-screw license terms were not available.

**Evidence it rests on**

- P37: Market share and rivalry. The company's January 2021 presentation (8-K EX-99.2) sizes the US spine market at about $8B on a 2019 basis and says about 66% of it is held by 'global consolidators'. On that same 2019 basis, the company's US revenue of $108.2M is about 1.4% of the market; the slide itself shows 1%. The 10-K names seven significant competitors (Medtronic, J&J DePuy Spine, Stryker, NuVasive, Zimmer Biomet, Globus, SeaSpine) 'and others', 'many of which have substantially greater financial resources'. Item 1A concedes that these competitors have more established relationships, broader product offerings, name recognition, more recognizable trademarks, larger IP portfolios and more regulatory experience. On substitutes, the filing says non-operative treatments 'have not caused a material reduction in the demand for surgical treatment'. On new entrants, all of the company's US products are Class II 510(k) devices, a pathway that 'usually takes from nine to 12 months'.
- P38: Pricing power and buyer power. In FY2020 average revenue per case rose 13%, while average product categories sold per case went from 1.7 to 1.9 (+11.8%). That leaves implied revenue per category per case up only about 1.1% (1.13/1.118). The filing credits the gain to new products and more categories per case, never to price increases. On buyers, surgeons choose the product but the company 'generally bill[s] the hospital', and 'a majority of our business is achieved through' hospital and GPO accounts. No single customer exceeds 10% of revenue. On the company's own non-GAAP basis, excluding excess-and-obsolescence charges, US gross margin was 77.5% in FY2020 against 79.3% in FY2019, and 77.9% in Q1 2021 against 78.0% (8-Ks of 2021-03-04 and 2021-05-06). The consolidated Q2 2021 figures include EOS and cannot be compared with these.
- P39: Supplier power and cost position. Systems that include polyaxial pedicle screws made up about 50% of net sales in both 2019 and 2020. They depend on licensed technology, and 'certain of our licenses contain provisions that allow the licensor to terminate the license upon specific conditions'. An unfavourable dispute 'could lead to an increase in the royalties payable ... or termination of the license'. PEEK comes from a single source, Invibio, 'one of a limited number' of approved suppliers. The company relies 'on third-party suppliers for the manufacture of all our implants and instruments'. Guaranteed minimum royalties were about $4.9M at FY2020 and $3.4M at June 2021. FY2020 SG&A was $129.2M, 89% of total revenue.
- P4: Switching costs and network effects. 'Most of our independent distributor arrangements are non-exclusive', distributors 'can represent competing products', and a new distributor takes 90 to 120 days to reach full effectiveness. Strategic distributors supplied 92% of US revenue in 2020, against 88% in 2019. Strategic partnerships rose more than 27%, surgeon partners more than 10% and revenue per surgeon 15%. The lock-in tools the filing names are the ATEC Experience surgeon training program, procedure-specific systems (the PTP Patient Positioning System, Sigma access) and SafeOp integration. 'Over 1,000 PTP procedures' had been performed when the 10-K was filed. The filing discloses no network effect. Through EOS the company acquired an installed base of more than 380 imaging units, including 20 of the top 25 US hospitals (8-K, 2020-12-16).
- P5: Intangible assets, first-mover advantage and Competitive Verification. The company holds 162 issued US patents, 40 pending US applications and 148 issued or pending foreign patents, and says no single expiry is significant. NuVasive's suit, filed in February 2018, alleges that components of the Battalion Lateral System infringe its patents. In July 2018 the court denied NuVasive a preliminary injunction for failing to establish likelihood of success. In April 2020 it granted NuVasive summary judgment of infringement on the '832 patent. In July 2020 the PTAB held all challenged claims of NuVasive's '156 patent valid and several challenged '334 claims invalid. Trial is set for December 6, 2021 (10-Q filed 2021-08-03), and no accrual has been recorded. The 10-K says PTP 'was designed by the team that created the lateral approach'. The Q3 2020 release credits lateral interbody fusion and AlphaInformatiX for the 13% rise in revenue per case. The December 2020 EOS release quotes Dr. Chris Shaffrey of Duke Spine Center: 'EOS is a game-changing technology that has unquestionably improved the treatment of children, adolescents and adults with spinal deformity'.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 10-K filed 2021-03-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Independent US spine market-share data by company for 2019-2021 (e.g., ORTHOWORLD / SmartTRAK spine segment estimates) on a like-for-like US basis", " (MISSING)
- {"data": "Average selling price per implant category and GPO contract pricing history for ATEC versus NuVasive, Globus and Medtronic spine, separating price fro (MISSING)
- {"data": "Independent channel checks (surgeon, distributor and competitor interviews) plus the outcome of NuVasive v. Alphatec (S.D. Cal. 3:18-cv-00347, trial s (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- NOT_COMPUTABLE; the independent check: FLAGGED

**Conclusion**

Homm's PEG cannot be computed for this company. EPS is negative in every filed period (-$1.09, -$1.18, H1 2021 -$0.66), and the loss per share keeps widening despite an 89% rise in weighted shares since 2019; that is a finding about the company, not a data gap. Revenue grows even in bad periods (U.S. +30% in COVID-hit 2020, Q3 2021 expected >25% year on year), but each extra dollar of sales has enlarged the operating loss (incremental margin -37% in FY2020, -55% in H1 2021). The FY2020 GAAP gross-margin gain came from supply-contract mix and a smaller U.S. write-down rather than pricing, the 2020 relief measures preserved cash rather than earnings, and the Q2 2020 trough-quarter improvement was mostly non-recurring costs falling away: Homm's growth-with-losses pattern. The operating margin sits at the 25th percentile of a 12-year range whose best is +1.0%, so the earnings-growth option rests on management's operating-leverage claim, not on any filed precedent. Still open are whether the Q3 2021 report shows the organic operating loss narrowing despite lower spine revenue, and whether a dated path to profitability emerges that would make a forward PEG definable.

**Evidence it rests on**

- P40: The PEG cannot be computed because earnings per share are negative in every filed period. FY2019 EPS was -$1.09 and FY2020 -$1.18. H1 2020 was -$0.58 and H1 2021 -$0.66. By quarter: Q3 2020 -$0.24, Q4 2020 -$0.35, Q1 2021 -$0.26, Q2 2021 -$0.39. The engine reads ANNUAL_EPS_FILED as UNAVAILABLE, but the filed income statements give these figures, and they confirm its NON_POSITIVE_EARNINGS finding. The loss per share widened even though dilution spread the loss over more shares. In FY2020 the net loss rose 38.6% ($57.0M to $79.0M) while weighted shares rose 28.3% (52.2M to 67.0M). In H1 2021 the net loss rose 67.3% ($36.5M to $61.1M) while weighted shares rose 47.2% (63.1M to 92.9M). The earnings release of 2021-08-03 guides revenue only and gives no EPS or profitability figure.
- P41: Homm requires that growth not come with larger losses. Here it does. In FY2020 revenue rose $31.4M (+28%) and gross profit rose $24.9M, but operating expenses rose $36.5M. The operating loss widened from $47.3M to $58.9M, an incremental operating margin of -36.9% (-11,587/31,434), in line with Factor 12's independent check of about -37%. In H1 2021 revenue rose $46.6M while the operating loss widened $25.8M, an incremental margin of -55.4% (this includes EOS and transaction costs).

On contribution margin, consolidated GAAP gross margin rose from 68.4% to 70.8% in FY2020, on two separate bases:
- About 1.1pp came from the U.S. product margin, which rose from 71.4% to 72.5% (71% to 73% in the 10-K's rounding). The filing attributes that change to lower excess-and-obsolescence charges ($8.6M to $7.0M).
- About 1.3pp was mix. Revenue moved away from the international supply agreement, which earns about 7% gross margin and whose revenue fell from $5.2M to $3.8M.

On the company's own ex-E&O basis, U.S. gross margin fell from 79.3% to 77.5%. On the company's Q2 non-GAAP basis, consolidated gross margin fell to 73.2% in Q2 2021 from 77.5% a year earlier, as lower-margin EOS revenue entered the mix.
- P42: The operating margin is -40.6%, at the 25th percentile of the company's own 12-year filed range (low -130.9%, high +1.0%). The best operating margin in twelve filed years is therefore about breakeven. GAAP operating margin was -41.7% in FY2019 and -40.6% in FY2020. It then worsened to -51.5% in H1 2021 (from -48.5% in H1 2020) and to -57.4% in Q2 2021. Management claims operating leverage on SG&A, which it says runs at 92% of U.S. product revenue. On the company's non-GAAP basis, adjusted EBITDA went from -$11.2M (FY2019) to -$10.4M (FY2020), then to -$10.7M in H1 2021 against -$4.3M in H1 2020.
- P4: On growth in bad years, revenue and earnings diverge.

Revenue held up. U.S. product revenue grew 30% in the 2020 COVID year, and Q2 2020 total revenue ($29.6M) stayed close to Q1 2020 ($30.1M) through the worst of the lockdowns. In the 2021 resurgence the company still expects Q3 U.S. spine revenue to grow more than 25% year on year, though it will fall from Q2.

Earnings did not grow over the bad year. The FY2020 GAAP operating loss widened from $47.3M to $58.9M, and the net loss per share from -$1.09 to -$1.18. Adjusted EBITDA on the company's basis was roughly flat, -$11.2M to -$10.4M.

Within 2020, the Q2 trough quarter's operating loss narrowed to -$11.2M from -$17.8M in Q1. Most of that came from non-recurring lines: transaction-related expense was -$0.2M against $4.3M in Q1, and litigation $1.3M against $2.6M. Non-GAAP operating expenses fell only $2.2M ($28.5M to $26.3M).

Neither 2020 relief measure cushioned GAAP earnings:
- The $4.3M PPP loan was carried as long-term debt through 2020 and forgiven only in July 2021.
- The voluntary salary-to-equity program was settled in RSUs and expensed as a $0.9M stock compensation charge, so it preserved cash, not earnings.
- P5: For the forward three-year rate, the dossier gives management guidance on revenue only. 2021 total revenue guidance was set at about $178M in January and reaffirmed in March. It was then raised twice: to $190M in May and to $238M in August (organic about $212M, EOS about $25M). The September 2021 update warned of a sequential Q3 decline in U.S. spine revenue but did not restate or withdraw the annual figure.

Shares outstanding rose to 100M at 2021-06-30 from 43M at 2018-09-30 (+131.8%). Further dilution is already contracted:
- The August convertible can issue up to 22,850,422 shares at the maximum conversion rate.
- At 2021-06-30 there were 20.5M warrants struck at $2.00-$5.00, 3.6M options and 8.7M unvested awards outstanding.
Factor 11 puts the treasury-method diluted count at about 127M.

I take revenue growth of 25-30% a year for 2022-2024. Q3 2021's expected >25% growth even in a bad quarter supports the lower end. From the $238M guide this gives about $465-523M by 2024. I take GAAP EPS to stay negative through 2024. Both assumptions are highly speculative.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 10-K filed 2021-03-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "ATEC Q3 2021 earnings release and Form 10-Q (quarter ended 2021-09-30): GAAP operating loss, GAAP opex, adjusted EBITDA and EPS against Q2 2021, with  (MISSING)
- {"data": "Consensus FY2022-FY2024 EPS and forward P/E for ATEC as of 2021-10-20, or any management long-range plan giving a date for adjusted-EBITDA or GAAP ope (UNAVAILABLE)
- {"data": "EOS imaging standalone post-acquisition revenue, gross margin and operating income (segment or MD&A disclosure), to separate organic operating leverag (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

With a -40.6% operating margin, there is no intrinsic-value anchor. The measured DCF gives USD 0, the engine treats a DCF as not meaningful for this pre-profit issuer, and its relative read puts EV/Sales at 8.40x against a 5.07x peer median (+65.7%; about +18% on Factor 11's like-for-like trailing P/S, whose bases differ). Run as conditional tests, the DCF scenarios all value the equity below the market cap. The conservative central case (margin ramping to +15% by 2030, post-August net debt) gives USD 0, even at a 9% WACC. A bull case at Globus's 2019 margin gives USD 2-6. The reverse case, which needs revenue above NuVasive's 2019 total and a margin at Globus's 2016 level, still falls about 28% short on basic shares (about USD 7 diluted). The SOTP adds no floor: EOS cost USD 100m (3.6x LTM revenue) and is held largely as intangibles, the NOLs are worth at most about USD 57m, and about 92% of EV sits on the spine core at about 6.8x LTM revenue. Still open: the confirmed post-August net-debt bridge, EOS's standalone cash flow, and peer capex, NWC and transaction multiples that would anchor the terminal assumptions.

**Evidence it rests on**

- P43: The engine's position is that no DCF is meaningful for a company with a -40.6% operating margin, because a pre-profit issuer has no intrinsic-value anchor. Its own measured DCF shows why: holding the margin at -40.6% gives an enterprise value of USD -1,219m, so the equity is worth USD 0.00 against USD 12.26. The engine's main valuation read is therefore relative: EV/Sales of 8.40x against a peer median of 5.07x, a premium of +65.7%. Factor 11 put the like-for-like trailing premium at about +18% (TTM P/S of 6.4x against the peers' fiscal-2021 5.43x), and noted that the periods and price dates behind that comparison differ.

The DCFs I ran are conditional tests of what has to be true, not intrinsic anchors. The central scenario is 'central_conservative_ramp_to_15pct':
- 2021 revenue +55% to USD 224m. That is below the USD 238m guide, because the company warned on 2021-09-28 of a sequential decline in Q3 spine revenue.
- Growth fading to 3% by 2030.
- GAAP operating margin rising from -45% in 2021 through 0% in 2025 to +15% in 2030. Over twelve filed years the best margin has been +1.0%.
- Capex 12% and D&A 8% of revenue. Capex was 16% in FY2020 and 34% in H1 2021.
- Operating NWC 22.9% (as measured), WACC 11.4%, terminal growth 2%.
- Net debt raised by USD 122m (see P4).

Results: EV of USD -162m (PV of ten years of FCFF USD -318m, PV of terminal value USD +156m), so the equity is worth USD 0. At a 9% WACC the EV is still USD -62m. Two upward corrections change nothing. First, the tool runs from 1 January 2021 but the net debt is as of 30 June, so H1 2021 FCF of about USD -71m is counted twice. Second, the tool taxes profits from 2026 without using the USD 273.7m federal NOL, worth at most about USD 57m at 21% before Section 382 limits. Adding both back gives an EV of about USD -34m, still below the USD 112m adjusted net debt.
- P44: This reverse DCF asks what the USD 12.26 price requires. Peer figures are from SEC EDGAR XBRL via company_financials:
- Globus Medical (GMED): operating margin of 31.6% in 2015 (172.2/544.8), 27.3% in 2016 (154.1/564.0), 25.4% in 2017 (161.8/636.0), 23.7% in 2018, 21.9% in 2019 (172.0/785.4), and 14.1% in COVID-hit 2020.
- NuVasive (CIK 1142596; edgar_search lists 'NUVASIVE INC (CIK 0001142596)' with a 10-K filed 2021-02-25): USD 1,168.1m of revenue in 2019 at a 5.6% net margin, and USD 1,050.6m in 2020 at a -3.5% net margin.
- SeaSpine (CIK 1637761, named by edgar_search), the spine pure play closest in size (USD 154.3m of revenue in 2020): negative operating margin every year from 2015 to 2020, ranging from -39.2% to -23.1%, and -28.1% in 2020.

Scenarios run:
- 'bull_guidance_globus_margin': the USD 238m guide, a ramp to Globus's 2019 margin of 22% by 2030, capex 10%, NWC 22.9%. Value USD 1.97 per share.
- 'bull_guidance_globus_margin_low_nwc': the same with NWC at 15% and terminal growth at 3%. Value USD 3.06.
- 'bull_globus_margin_wacc9': the low-NWC case at a 9% WACC with terminal growth at 2%. Value USD 5.69.
- 'reverse_market_implied_nuvasive_scale': revenue reaching USD 1,220m by 2030, which exceeds NuVasive's whole 2019 revenue, with a 27% EBIT margin, capex 9% and NWC 15%. Value USD 8.85, still 27.8% below the price, and on basic shares. The 27% margin is about Globus's 2016 level, below its 2015 level, and above every Globus year from 2017 to 2020.
- P45: Sum of the parts. The company reports a single segment, so EOS is the only part with a value set in a transaction:
- The company paid USD 100.0m for 100% of the EOS shares and 57% of its OCEANEs.
- The December 2020 deal deck priced EOS at an EV of 3.6x LTM revenue.
- The purchase-price allocation books USD 71.5m of intangibles and USD 31.8m of goodwill. Together these exceed the price, so EOS's net tangible assets are about USD -3.3m.
- EOS lost EUR 9.6m at the operating line on EUR 23.8m of revenue in 2020 (IFRS).

The market therefore assigns the spine core the residual. Pro-forma EV is about USD 1,342m (USD 1,230m market cap plus USD 112m adjusted net debt). Less about USD 100m for EOS, that leaves about USD 1,242m for spine. Organic TTM U.S. revenue is about USD 182.6m: Q3'20 40.1, Q4'20 43.1, Q1'21 43.7, plus the midpoint of the preliminary Q2'21 range of USD 55.4-56.0m. That puts the spine core at about 6.8x LTM revenue, against 3.6x LTM for EOS.

Assets Homm asks about:
- Intangibles: goodwill of USD 45.2m and intangibles of USD 93.0m make up 31% of the USD 441.0m of assets.
- Tangible assets: inventory of USD 86.7m net, after a USD 33.4m excess-and-obsolete reserve on USD 120.1m gross; gross surgical instruments of USD 106.5m.
- Tax asset: the USD 273.7m federal NOL is worth at most about USD 57m.
- P4: The engine's net debt of USD -10m (USD 67m of debt less USD 77m of cash) is the 30 June 2021 figure, before the August 2021 convertible. Pro forma, if all the announced uses were carried out:
- Debt: plus USD 316.25m of 0.75% notes, less the term loan (USD 33.1m carrying), inventory financing (USD 7.5m) and the PPP loan (USD 4.3m, forgiven).
- Cash: plus about USD 306.2m of net proceeds, less the USD 39.8m capped call, the USD 25.0m buyback (unconfirmed), and repayments of USD 45.2m and USD 8.2m.
Net debt rises by USD 83.4m. Two further claims rank ahead of common equity: redeemable preferred stock of USD 29.9m, payable at USD 9.00 per share on a change of control, and a net Orthotec settlement obligation of USD 8.8m. Together these raise net debt by USD 122m, the adjustment used in every scenario.
Dilution comes on top: 20.5m warrants with strikes of USD 2.00-5.00, 3.6m options and 8.7m unvested awards. Factor 11 put the treasury-method share count at about 127m, against about 100.3m basic shares.
- P5: Capital intensity and the margin path are the assumptions that decide the DCF:
- Capex was USD 23.1m (16% of revenue) in FY2020 and USD 36.0m on USD 106.4m of revenue (34%) in H1 2021.
- Gross surgical instruments rose from USD 76.7m at end-2020 to USD 106.5m at 2021-06-30.
- The excess-and-obsolete reserve was 39% of gross inventory at end-2020 (USD 29.9m of USD 75.9m) and 28% at June 2021 (USD 33.4m of USD 120.1m).
- Measured operating NWC is 22.9% of revenue.
The central case already assumes capex falls to 12% and the margin climbs 60pp, from -45% to +15%.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-08-03, EX-99.1
- 10-Q filed 2021-08-03, 10-Q

**It lacked**

- {"data": "ATEC Form 10-Q for the quarter ended 2021-09-30: confirmation that the term loan and inventory financing were terminated, the executed buyback (shares (MISSING)
- {"data": "Globus Medical (GMED) and NuVasive (CIK 1142596) FY2019-FY2020 10-K figures for capex, D&A, inventory and receivables as shares of revenue, plus NuVas (MISSING)
- {"data": "Precedent spine M&A transaction multiples (EV/LTM revenue), e.g. Stryker/K2M 2018 and SeaSpine/7D Surgical 2021 (SeaSpine 8-K filed 2021-03-24)", "que (MISSING)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's main catalyst, a dilutive funding raise, is already spent. The $316.25M 0.75% convertible of 10 August 2021, with capped calls to $27.68, covers about 22 months of the H1 2021 burn, which pushes the next raise to late 2022 to H1 2023. It does not meet the 'funding overhang removed' kill-factor, because it is not non-dilutive capital and does not fund the company through breakeven. Two catalysts emerge inside a reasonable window. The first is the Q3 2021 report in early November, an internal event partly priced in by the 28 September pre-announcement, worth about 2-6% of market cap depending on whether the ~$238M guide holds and whether the organic operating loss narrows from Q2's roughly $22-23M on a like-for-like basis. The second is the NuVasive patent trial on 6 December 2021, a competitor-driven binary event against the lateral franchise after about 3.8 years of litigation. It is the strongest catalyst in view but cannot be sized, because neither the damages claimed nor lateral revenue is disclosed. The COVID procedure rebound and Fed tightening are real external forces with no date. There is no evidence for a takeover (Squadron holds about 11.7% directly) or for the ten-bagger/spawner case, which would need about twice NuVasive's 2019 revenue. Still open: the actual Q3 numbers and guide, the pending summary-judgment rulings and NuVasive's damages claim, and short-interest positioning.

**Evidence it rests on**

- P46: The engine's main catalyst, a dilutive funding raise, has already happened. The 8-K of 2021-08-10 confirms $316.25M of 0.75% convertible notes due 1 August 2026, with the $41.25M option fully exercised. Key terms: initial conversion price about $18.34, 50% above the $12.26 share price; capped calls bought for about $39.8M that offset dilution up to $27.68; redemption only after 6 August 2024, and only if the stock trades above 130% of the conversion price (about $23.84). The measured 13.2-month runway divides 30 June 2021 cash of $76.6M, which predates the notes, by FY2020 FCF of -$69.5M. Both inputs are out of date, in opposite directions. The H1 2021 burn was -$71.1M (operating cash flow -$35.1M, capex -$36.0M), about $142M a year. Pro forma cash is about $265M if every announced use was carried out: $76.6M plus $306.2M estimated net proceeds, less the $39.8M capped call, the $25.0M buyback, the $45.2M term-loan payoff and the $8.2M inventory-financing payoff. No filing up to 2021-10-20 confirms the buyback or either payoff. At the H1 pace, $265M lasts about 22 months, to roughly April-May 2023. That is also when the €12.6M ($15.1M) EOS OCEANEs fall due.
- P47: The nearest datable internal catalyst is the Q3 2021 report. Last year's Q3 results 8-K was filed on 2020-11-05, so this one should arrive about two to three weeks after the analysis date. On 2021-08-03 the company guided FY2021 total revenue to about $238M: organic about $212M (+50%), EOS about $25M, supply agreement $1M. H1 2021 organic U.S. revenue was about $99.5M: Q1 $43.7M plus Q2 about $55.8M ($61.9M product revenue less EOS's $6.1M). H2 therefore needs about $112.5M. On 2021-09-28 the company said Q3 U.S. spine revenue will grow more than 25% year on year but fall from Q2. On Q3 2020's $40.05M, that puts Q3 between about $50.1M and $55.8M. A $50.1M Q3 requires a Q4 of about $62.4M, 12% above the Q2 record; a $55M Q3 requires about $57.5M. The stock is at $12.26, 11% below the $13.84 reference price at the convertible's pricing on 5 August and 37% below its $19.36 high.
- P48: The largest datable binary event in the dossier is not among the engine's catalyst hypotheses. It is the NuVasive patent trial (S.D. Cal. 3:18-cv-00347), set to begin on 6 December 2021, about seven weeks after the analysis date. NuVasive seeks 'unspecified monetary damages and an injunction' and alleges that components of the Battalion Lateral System infringe its patents. The record: in 2018 the court denied a preliminary injunction; in April 2020 it granted NuVasive summary judgment of infringement on the '832 surgical-access patent; in July 2020 the PTAB held every challenged claim of the '156 patent valid, and several '334 claims invalid while others stood; the cross-motions on the '156 and '334 implant patents were argued on 29 June 2021 and remain pending; the company has recorded no accrual. Litigation expense was $8.55M in FY2020 and $4.50M in H1 2021. Lateral interbody fusion is one of the two product categories the company credits for its 13% rise in revenue per case (Q3 2020 release). The filings do not break out lateral revenue (2020 interbody revenue was $42.4M across all approaches) and do not say whether PTP or Sigma products are accused.
- P4: Two external, industry-wide catalysts are real, but the dossier gives no date for either. First, the Delta-wave deferral of elective spine surgery: the company says it persisted into September 2021, and it causes the Q3 sequential decline. Second, monetary normalisation: CPI is +5.4% against Fed funds of 0.08%, a real policy rate of about -5.3%, while the stock trades at 8.47x trailing P/S (about 6.4x TTM sales on Factor 11's basis). The company's debt is mostly at fixed coupons. The $316.25M convertible pays 0.75% to 2026, and the €12.6M ($15.1M) EOS OCEANEs pay 6% to May 2023. Floating-rate exposure remains in the LIBOR+8% term loan with a 9% floor ($45.0M at 30 June 2021; its announced repayment is unconfirmed) and the $7.5M inventory financing on similar floored terms. The company's own sensitivity is about $0.5M of pre-tax income per 100bp on its floating debt.
- P5: Ten-bagger, spawner and takeover. A tenfold rise in the $1,227M market cap means about $12.3B. At today's ~5.1x EV to guided sales, that needs about $2.4B of revenue. That is about twice NuVasive's 2019 revenue of $1,168M (Factor 15) and about 30% of the $8B U.S. spine market as the company sizes it on a 2019 basis. The dossier gives no later market size, so the 30% compares a hypothetical revenue level with the 2019 market and serves only as a scale. On the like-for-like 2019 basis the company's U.S. revenue of $108.2M was about 1.4% of that market, against about two-thirds held by 'global consolidators'. The only spawner candidate is EOS imaging, bought for $100.0M: more than 380 units installed, including 20 of the top 25 U.S. orthopaedic hospitals; about $25M of revenue guided for 2021; an operating loss of €9.6M on €23.8M of revenue in 2020 (IFRS); and management's own dated test of accretion to adjusted EBITDA and FCF in the first full year after the May 2021 close. No filing shows a strategic review, a bid or an activist. Squadron Capital LLC has shared voting and dispositive power over 11,395,045 shares, about 11.7% of the 97.0M shares outstanding at the 19 April 2021 record date. The 15.26% in the proxy is the group's beneficial ownership, including Jennifer Pritzker, David Pelizzon and warrant shares. Squadron's 13D was filed on 11 March 2021, ten days after the PIPE it led closed, and its president sits on the board. Officers and directors together hold 34.38%. A change of control would trigger redemption of $29.9M of preferred stock and a fundamental-change put at par on the $316.25M notes.

**Sources**

- 8-K filed 2021-08-10, 8-K
- 8-K filed 2021-09-28, EX-99.1
- 10-Q filed 2021-08-03, 10-Q

**It lacked**

- {"data": "Alphatec Q3 2021 earnings release and Form 10-Q (quarter ended 2021-09-30): actual Q3 organic U.S. spine revenue, whether the ~$238M (organic ~$212M)  (MISSING)
- {"data": "Docket of NuVasive, Inc. v. Alphatec et al., S.D. Cal. 3:18-cv-00347: rulings on the summary-judgment motions on the '156/'334 patents argued 2021-06- (MISSING)
- {"data": "Short interest as % of float, days to cover and borrow cost for ATEC in September-October 2021, including convertible-arbitrage hedge shorts after the (UNAVAILABLE)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company fails the Buffett test. At about USD 1.34B of pro forma EV, or about USD 1.67B on diluted shares, I would not buy it outright and hold it through a ten-year exchange closure. It has burned cash in 11 of 12 filed years and pays no dividend. It relied on roughly USD 546M from three capital-market raises in ten months (one registered offering, one PIPE, one Rule 144A convertible), and all three were priced off the listed share that a closure would remove. Even Factor 15's bull scenario returns only about USD 71M of cumulative free cash flow over the decade. It is not a blue chip: it holds about 1.4% share against better-resourced rivals with name recognition. It is not a bargain either: it trades at about a +18% premium on trailing sales (Factor 11, bases not fully aligned) and at no discount on any basis, and the engine measures no margin of safety. A short on the whole company is admissible on business quality and price, but it must stay small. The growth is real; officers, directors and 5% holders own about 30% (10-K), with Squadron at about 11.7% and on the board; takeover risk and the 6 December 2021 NuVasive trial are binary; and the unmodellable valuation gives the short no measured cushion. Three questions remain open: the terms of the pedicle-screw licenses, NuVasive's damages claim and the accused products, and whether Q3 2021 shows the organic loss narrowing.

**Evidence it rests on**

- P49: The business model can be described from the filing. The company sells spine implants, access systems and biologics. Surgeons choose the products, the company bills the hospital, and independent agents earn commissions on what the hospital pays. Each new launch needs consigned instrument sets. Capex was USD 23.1M in FY2020 (16% of revenue) and USD 36.0M in H1 2021, about 34% of USD 106.4M revenue.

The filings leave four parts of the economics undisclosed, so the model cannot be understood 'komplett':
- About 50% of net sales in both 2019 and 2020 came from systems with polyaxial pedicle screws. These rest on licensed technology whose licensors are not named and whose terms are not disclosed.
- NuVasive's suit seeks 'unspecified monetary damages and an injunction' against components of the Battalion Lateral System. Trial is set for 6 December 2021. The filing does not say whether PTP or Sigma products are accused.
- EOS cost USD 100.0M. After closing it is broken out only for its first seven weeks: USD 6.1M revenue and a USD 7.2M net loss.
- 'Most of our independent distributor arrangements are non-exclusive.'
- P50: Applied literally, Buffett's closed-exchange test removes the funding this company has relied on.
- Free cash flow was positive in only 1 of 12 filed years (measured).
- The 10-K says the company has 'never declared or paid cash dividends'.
- H1 2021 free cash flow was USD -71.1M (operating cash flow -35.1M, capex -36.0M), about USD 142M a year. FY2020 free cash flow was -69.5M.

In about ten months the company raised roughly USD 546M net through three capital-market transactions, only one of them public:
- the registered October 2020 offering at USD 8.75 (107.7M);
- the March 2021 private placement (PIPE) at USD 11.11 (131.8M), whose resale the company agreed to register;
- the August 2021 0.75% convertible, sold privately under Rule 144A (about 306.2M estimated). Its conversion price of USD 18.34 was set at about a 32.5% premium to the USD 13.84 last sale on Nasdaq.

The company also swapped USD 30.0M of term debt for 2.70M shares. Pro forma cash of about USD 265M covers about 22 months at the H1 pace (Factor 16). The USD 316.25M notes fall due in August 2026, and the 6% EOS OCEANEs (EUR 12.6M) in May 2023.
- P51: The engine measures NO_REAL_VALUATION_AVAILABLE as the margin of safety. The DCF puts the equity at USD 0.00 against a price of USD 12.26, and no intrinsic anchor exists at a -40.6% operating margin.

Buying the whole company costs about USD 1,342M of pro forma EV on basic shares: USD 1,230M market cap plus USD 112M adjusted net debt (Factor 15). On Factor 11's treasury-method diluted equity value of about USD 1.56B, which is a market cap and not an EV, adding the same USD 112M gives a diluted EV of about USD 1.67B.

Factor 15's scenarios are not measurements. They show what an owner would collect over ten years:
- Central case: FCFF stays negative through 2026, about USD -443M cumulative before it turns. Undiscounted ten-year cumulative FCFF is about USD -334M.
- Bull case (the USD 238M guide, ramping to Globus's 2019 margin of 22%): undiscounted ten-year cumulative FCFF of about USD +71M, roughly 5% of the basic-share EV.
- Reverse case: matching the price needs about USD 1.22B of revenue by 2030, more than NuVasive's whole 2019 revenue, at a 27% EBIT margin. Even then the value falls short of the price on basic shares.

On relative value, the engine reads EV/Sales of 8.40x against a 5.07x peer median, but on FY2020 revenue that excludes EOS. Factor 11's like-for-like trailing P/S premium is about +18%. Price to tangible book is about 16x (Factor 11).
- P4: The company is neither a blue chip nor a bargain.
- Market share: about 1.4% of an approximately USD 8B US spine market on a 2019 basis (Factor 13). There are seven named rivals, 'many of which have substantially greater financial resources'. Item 1A concedes that they have name recognition and more recognizable trademarks.
- Margins: the 12-year mean operating margin is -27.2%, and the best year was +1.0%.
- Selling cost: SG&A was USD 129.2M in FY2020, 89% of revenue.
- Pricing: revenue per case rose 13%, but categories per case went from 1.7 to 1.9. That leaves about 1.1% per category, which is breadth, not price.
- Bargain test: on trailing sales to June 2021 the shares trade at about 6.4x, against the peer set's fiscal-2021 5.43x, a premium of about +18% (Factor 11). Factor 11 flagged that its periods and price dates are not fully aligned. The engine's 8.47x against a 5.07x peer median (+67%) overstates the premium, because it divides a market cap that includes the shares issued to fund EOS by FY2020 revenue that excludes EOS. On no basis does the stock trade at a discount to peers, and it sits 48% above its 52-week low of USD 8.27.

On product, though, the business is not 'very average'. New products were 84% of Q2 2021 revenue, and on its own release basis the company reports organic revenue growth of 93%.
- P5: A short on the whole company carries hazards of its own.
- Ownership, as two separate measures that cannot be added:
  - The 10-K says executive officers, directors and holders above 5%, with affiliates, own about 30% of outstanding common stock (shares outstanding at 1 March 2021).
  - The proxy says executive officers and directors alone (20 persons) beneficially own 34.38% at 19 April 2021. That figure includes 10,777,637 shares issuable on options or warrants and 1,388,191 RSUs. It also includes Squadron's holding, attributed to its president David Pelizzon, who sits on the board.
  - Squadron Capital itself has shared voting and dispositive power over 11,395,045 shares, about 11.7% of the 97.0M shares outstanding.
- Change of control: it triggers redemption of USD 29.9M of preferred stock at USD 9.00 a share, and a par put on the USD 316.25M notes.
- Takeover appeal: a 70.8% gross margin would interest a scaled acquirer able to remove the opex base.
- Capped calls: they offset convertible dilution between USD 18.34 and USD 27.68, and hedging flows around them can support the stock.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- Real Target-Price Resolver + Altman Z-Score Engineering Adjustment (Margin-of-Safety Pillar) -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures NO_REAL_VALUATION_AVAILABLE as the margin of safety. The DCF puts the equity at USD 0.00 against a price of USD 12.26, and no intrinsic anchor exists at a -40.6% operating margin.

Buying the whole company costs about USD 1,342M of pro forma EV on basic shares: USD 1,230M market cap plus USD 112M adjusted net debt (Factor 15). On Factor 11's treasury-method diluted equity value of about USD 1.56B, which is a market cap and not an EV, adding the same USD 112M gives a diluted EV of about USD 1.67B.

Factor 15's scenarios are not measurements. They show what an owner would collect over ten years:
- Central case: FCFF stays negative through 2026, about USD -443M cumulative before it turns. Undiscounted ten-year cumulative FCFF is about USD -334M.
- Bull case (the USD 238M guide, ramping to Globus's 2019 margin of 22%): undiscounted ten-year cumulative FCFF of about USD +71M, roughly 5% of the basic-share EV.
- Reverse case: matching the price needs about USD 1.22B of revenue by 2030, more than NuVasive's whole 2019 revenue, at a 27% EBIT margin. Even then the value falls short of the price on basic shares.

On relative value, the engine reads EV/Sales of 8.40x against a 5.07x peer median, but on FY2020 revenue that excludes EOS. Factor 11's like-for-like trailing P/S premium is about +18%. Price to tangible book is about 16x (Factor 11).

**It lacked**

- {"data": "The pedicle-screw license agreements behind about 50% of net sales: licensor identities, royalty rates, termination triggers and expiry dates. The mat (MISSING)
- {"data": "Docket of NuVasive, Inc. v. Alphatec (S.D. Cal. 3:18-cv-00347): rulings on the summary-judgment motions on the '156/'334 patents, NuVasive's damages c (MISSING)
- {"data": "Alphatec Form 10-Q and earnings release for the quarter ended 2021-09-30: cash at quarter end; confirmation of the term-loan and inventory-financing p (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: RESOLVED

**Conclusion**

A real hedge search was run: nine at-date peers and ETFs, plus 49 cross-sector names compared (one of the 50 had no price history). None reaches 0.6. The best counter-position, a long in XHE at +0.46, would cut the short's volatility by only about 11%, so this is an almost purely idiosyncratic short that would neither add to nor hedge a book of healthcare longs (no book was supplied to check that directly). The two functions of a pair split across names: EW and SYK give the fundamental contrast against the company's -40.6% margin but correlate only about 0.2, while XHE hedges better but carries no strength thesis. Still open: the closest spine pure plays (GMED, NUVA, SPNE) were never tested, a long NuVasive would double the December 2021 trial risk rather than hedge it, and option IV and borrow cost are unavailable even though the convertible and concentrated ownership point to tight borrow. Run it small with the ~$15 stop, and buy event calls only once they are priced.

**Evidence it rests on**

- P52: The engine tested correlation over the 252 trading days to 2021-10-20 against nine names found at the date. None reached the 0.6 threshold:
- Industry ETF XHE was highest at +0.46.
- Peers ranged from +0.08 to +0.22: ZBH +0.22, EW +0.21, SYK +0.19, MDT +0.18, BSX +0.10, ABT +0.09, JNJ +0.08.
- Sector ETF XLV was +0.18.
The cross-sector search covered 50 names in 10 other sectors. One had no cached price history and was never compared. The other 49 all came in below 0.6.
- P53: On consolidated GAAP fiscal-year figures, the company's operating margin was -40.6% for the year to 2020-12-31. Peers on comparable fiscal years:
- ZBH -1.2%
- BSX -0.8%
- MDT 14.9% (FY to 2021-04-30)
- SYK 15.5%
- ABT 15.5%
- EW 20.5%
JNJ could not be compared because its latest filing was stale. The company sits 39.4pp below the next-weakest peer. Its 10-K names Stryker, Zimmer Biomet and Medtronic among its most significant competitors and says those companies may have more established distribution networks and physician relationships.
- P54: The hedge search left out the closest comparables. The 10-K names NuVasive, Globus and SeaSpine Holdings Corp. as significant competitors. The engine marked NuVasive and SeaSpine 'not listed on a US exchange today' and did not compare them. Globus does not appear in the engine's peer set at all. Yet the 10-K describes NuVasive, at the time of filing, as 'a large, publicly-traded corporation'. NuVasive is also the plaintiff in the patent suit against the company.
- P4: The engine could not measure short interest, borrow fee or option IV. The ownership data point to a tight lendable float:
- The 10-K says officers, directors and 5% holders owned about 30% of shares at March 1, 2021.
- The proxy puts officers and directors as a group at 34.38%. That figure counts exercisable warrants and includes Squadron Capital's 14.8M shares through Pelizzon.
- L-5 Healthcare holds a further 15.13%.
In August 2021 the company issued $316.25M of convertible notes at 54.5316 shares per $1,000, or $18.34 per share. Those notes underlie about 17.25M shares, roughly 17.2% of the 100.1M shares outstanding at July 30, 2021.
- P5: The short carries company-specific upside jump risks that no correlated counter-position covers:
- The NuVasive patent case: the 10-Q states 'Trial has been set to begin December 6, 2021'.
- The Q3 2021 report, already pre-announced as a sequential decline.
- Change-of-control terms, including redemption of the redeemable preferred at $9.00 per share ($29.9M) and the notes' make-whole provision.
The only dealer pricing of the stock's volatility in the dossier is the capped call. It cost $39.8M for about 17.25M underlying shares, about $2.31 per share or 16.7% of the $13.84 reference price. It is a call spread struck from $18.34 to $27.68, running to August 2026.

**Sources**

- Step 1 Archetype Classification (Long/Short Direction Determination) -- DERIVED_METRIC (computed by this engine, not quoted): The engine tested correlation over the 252 trading days to 2021-10-20 against nine names found at the date. None reached the 0.6 threshold:
- Industry ETF XHE was highest at +0.46.
- Peers ranged from +0.08 to +0.22: ZBH +0.22, EW +0.21, SYK +0.19, MDT +0.18, BSX +0.10, ABT +0.09, JNJ +0.08.
- Sector ETF XLV was +0.18.
The cross-sector search covered 50 names in 10 other sectors. One had no cached price history and was never compared. The other 49 all came in below 0.6.
- 10-K filed 2021-03-05, Item 1: Business
- 10-K filed 2021-03-05, Item 1A: Risk Factors

**It lacked**

- {"data": "252-trading-day daily price correlations of ATEC to 2021-10-20 with Globus Medical (GMED), NuVasive (NUVA) and SeaSpine (SPNE)", "question": "Ist es m (MISSING)
- {"data": "ATEC listed option chain at 2021-10-20: implied volatility and open interest for November-December 2021 calls struck $15-$18.34", "question": "Kann di (UNAVAILABLE)
- {"data": "ATEC securities-lending borrow fee, utilisation and short interest as % of float, September-October 2021 (including convertible-arbitrage hedges after (UNAVAILABLE)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Insider ownership is large, and the engine finds no open-market cluster buying or dumping. Officers and directors hold 34.38% on the proxy's beneficial basis, including Squadron; officers, directors and 5% holders hold about 30% on the 10-K's basis. But the most visible insider-linked buy was a director-affiliated lender's discounted, put-protected PIPE, held alongside warrants struck at $2.17-$4.88, so the smart-money signal is weak. On the forensic ratios the accounting is clean (M-score -2.72, Sloan -7.4%), the 2019 material weakness was remediated and the auditor moved to Deloitte. Transparency is the weaker side:
- Non-GAAP figures strip out the auditor's critical-audit-matter inventory charge, recurring litigation, transaction costs and stock compensation running at 12-18% of revenue.
- Guidance was raised days before the $316M convertible priced. Seven weeks later the company pre-announced an unquantified sequential Q3 decline and said nothing on the full-year guide.
- A matched $1.1M officer receivable and accrued tax liability, which the 10-K called remitted, were still on the June 2021 balance sheet.
- The CFO, the auditor and the audit chair all changed in 2021.
Pay rests on price hurdles that are already cleared and undisclosed bonus metrics, and culture is evidenced only by the company's own survey. On balance this is a moderate governance and transparency negative, not a manipulation signal: it supports keeping the short small and rules out a long. Transaction-level Form 4s, outside employee ratings, and what Q3 2021 shows on the receivable pair and the guide remain open.

**Evidence it rests on**

- P55: Insiders own a large stake, but the two filings measure it on different bases, so the figures cannot be added. The 2021 proxy puts officers and directors (20 persons) at 34.38% beneficial ownership. That total includes 10,777,637 option and warrant shares and 1,388,191 RSUs vesting within 60 days. It also includes director Pelizzon's 15.42%, almost all of which is Squadron Capital's 11,395,045 shares plus 3,413,265 warrants. CEO Miles holds 6.40%, of which 1,597,276 are warrants, 604,386 RSUs and 510,845 options. The 10-K uses a different group and basis: about 30% for officers, directors and holders above 5%. The engine reads Form 4 activity as 'neither cluster buying nor dumping'. The most visible purchase by an insider-linked party was not an open-market buy. Squadron, whose president sits on the board, led the $138M PIPE at $11.11 and swapped $30M of its own term loan into 2,700,270 shares at the same $11.11. The 10-K books $3.8M as the gap between the market price and the issue price. That is about $1.41 a share, which implies a market price near $12.52 and a discount of roughly 11%. The PIPE carried a repurchase at price plus 9% if the EOS offer had not closed by 31 July 2021. The lender group also holds 6,759,530 warrants struck at $2.17-$4.88. The August 2021 convertible proceeds were earmarked to repay the $45.2M Squadron term loan. In H1 2021 the equity statement shows $7.4M ($1,717K + $5,687K) of shares retained for tax liability. That is net settlement of vesting awards, not open-market selling.
- P56: At 31 December 2020 the 10-K balance sheet carries a 'Withholding tax receivable from officer' of $1,076K, up from $934K at 30 September 2020. Note 11 calls it a $1.1M officer receivable for a tax liability on RSU vesting. It adds that 'A corresponding liability for the same amount' sits in accrued expenses, and that 'the amounts were remitted' after year-end. Yet the Q1 and Q2 2021 10-Q balance sheets still show the same $1,076K receivable. The June 2021 10-Q note again describes 'a $ 1.1 million officer receivable', 'A corresponding liability for the same amount is also included within accrued expenses'. So the withholding tax remained accrued and unpaid at 30 June 2021, with the officer owing the company the same amount. No filing names the officer or explains why both balances are still open.
- P57: From a first quantified full-year 2021 guide of about $178M total revenue on 12 January, the company raised its outlook four times in under four months:
- 8 April: U.S. growth to exceed 30%.
- 6 May: about $190M total.
- 12 July: U.S. organic growth to exceed 50%.
- 3 August: about $238M total, of which about $212M organic.
On 4 August it launched a convertible. On 5 August it priced $275M, upsized to $316.25M, at an $18.34 conversion price against a $13.84 last sale. On 28 September it said Q3 U.S. spine revenue would grow 'over 25%' year over year but fall sequentially from Q2. It gave no figure for the decline and did not restate the $238M guide.
On a common organic U.S. basis, H1 2021 was about $99.4M: Q1 $43.7M plus about $55.7M in Q2, which excludes EOS's $6.1M. Meeting the $212M guide needs about $112.6M in H2, about $56.3M a quarter.
- P4: The forensic ratios read clean. The Beneish M-score is -2.72, below both the -2.22 threshold in the measured context and the -1.78 in the financial table, and the Sloan accrual ratio is -7.4%. The 2019 material weakness in revenue and inventory controls was declared remediated, and Mayer Hoffman McCann gave unqualified opinions on the 2020 financial statements and internal control.

The auditor's critical audit matter is the inventory reserve: $29.9M, or 39.4% of $75.9M gross inventory. The excess-and-obsolete charge was $7.0M in 2020 and $8.6M in 2019. The headline non-GAAP U.S. gross margin and adjusted EBITDA exclude that charge.

The 2020 reconciliation runs as follows:
- GAAP operating loss: -$58.9M.
- Excluding stock compensation ($17.7M), litigation ($8.6M, the same level as 2019), transaction costs ($4.2M) and the inventory charge ($7.0M) gives an adjusted operating loss of -$21.4M.
- Adding back depreciation ($9.2M) and amortization ($1.8M) on top gives adjusted EBITDA of -$10.4M.

In 2021 three parts of financial oversight changed within four months. The CFO resigned (5 April). Mayer Hoffman McCann was dismissed for Deloitte (27 April), with no disagreements reported. The audit chair resigned (20 July), with no disagreement stated.

The 10-K also contains drafting errors:
- Note 7 says HealthpointCapital's payments reduce equity, while Note 11 and the equity statement show an increase.
- The EOS price is given as $117.9M in Item 1 and $116.9M elsewhere.
- The December 2020 debt-exchange agreement is incorporated by reference to a 10-K filed 03/29/19.
- P5: Pay (DEF 14A):
- Miles' 2020 total pay was $4.68M, against $7.96M in 2019. It included a $990K non-equity incentive in a year with net income of -$79.0M and free cash flow of -$69.5M. The proxy names no bonus metrics beyond 'financial and other performance measures'.
- The disclosed long-term hurdles are stock prices only. Under footnote 5, the 2019 cash award on 312,500 shares pays only if the stock is at or above $6.18 on 13 May 2023. The proxy's footnote marks do not show whether the 937,500 RSUs granted the same day carry that hurdle. The 2020 awards (2 x 437,830, footnote 6) need $7.52 on 22 April 2023.
- No ROIC, cash-flow or margin metric is used. At $12.26 the stock is 98% above $6.18 and 63% above $7.52.
- Under the February 2021 severance agreement Miles receives 2x salary plus target bonus. The new CFO's RSUs vest fully on a change of control.
- Stock compensation was 12.2% of 2020 revenue ($17.7M of $144.9M) and 18.5% in Q2 2021 ($11.5M of $62.2M). Shares outstanding rose 63%, from 61.4M at end-2019 to 100.0M at June 2021.
- Say-on-pay passed with about 94% of votes cast. Lead director Berkowitz drew 15% withheld; he is also a named guarantor under the Orthotec stipulated judgments.

Culture: the only evidence is the company's own December 2020 survey (98% would recommend the company) and 'undesired turnover' below 3%, a measure the company defines itself. The dossier holds no Glassdoor or Kununu data.

**Sources**

- 10-K filed 2021-03-05, Filing text
- 8-K filed 2021-09-28, EX-99.1

**It lacked**

- {"data": "Transaction-level SEC Form 4 filings, January 2020 to October 2021, for Patrick Miles, David Pelizzon/Squadron Capital and all Section 16 officers: op (MISSING)
- {"data": "Glassdoor and Kununu rating history for Alphatec/Alphatec Spine, 2018-2021: overall score, CEO approval, review count and trend", "question": "Sind Ar (MISSING)
- {"data": "Q3 2021 Form 10-Q and earnings release: status of the $1,076K officer withholding-tax receivable and its matching accrued liability, the reported Q3 o (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Gross margin (70.8% GAAP, 92nd percentile of its own range) sits near a high point. Its 2020 rise came from lower inventory write-downs, not pricing; the underlying US margin excluding write-downs slipped from 79.3% to 77.5%; and EOS's roughly 34% IFRS gross margin is pulling consolidated GAAP gross margin down to 66.0% in Q2 2021. The GAAP operating margin (-40.6%, 55.8pp below the 15.2% peer median) is a structural, spend-driven low that is not getting deeper on clean comparisons. Before EOS it moved only from -41.7% to -40.6% between FY2019 and FY2020, and non-GAAP opex went from 92.7% to 90.7% of revenue, then 95.2% in Q1 2021. Reported 2021 margins look worse mainly because of the EOS consolidation and deal costs, while the guided sequential Q3 decline threatens negative leverage. The company cannot squeeze its rivals, but four parties can squeeze it: competitors through distributor commissions, licensors (screw systems are about 50% of sales), NuVasive at the December 6, 2021 trial (a two-sided risk the company rates possible but not probable), and contingent Development Services charges. This supports the small, hedged short sized earlier. Still open: the spine-only Q3 print, peer gross margins, and the size of the royalty and Development Services exposures.

**Evidence it rests on**

- P58: On a like-for-like basis before EOS, the consolidated GAAP operating margin is stuck, not falling. It was -41.7% in FY2019 (-$47.3M on $113.4M) and -40.6% in FY2020 (-$58.9M on $144.9M). Q1 2021 came in at -43.2% against -59.1% in Q1 2020, but most of that gain is lower transaction costs ($1.0M against $4.3M). Non-GAAP opex (excluding stock-based compensation, litigation, transaction and restructuring costs) was 92.7% of revenue in FY2019 and 90.7% in FY2020. In Q1 2021 it was 95.2%, against 94.5% in Q1 2020, while Q1 revenue rose 47%. SG&A was 89.7% of revenue in FY2019 and 89.2% in FY2020: it grew 27% while revenue grew 28%. The engine places the margin 28.0pp below its 10-year median of -12.6%, at the 25th percentile of its 12-year range. The reported H1 2021 margin (-51.5%) and Q2 2021 margin (-57.4%) cannot be compared with earlier periods. They include EOS from May 13 ($6.1M of revenue and a $7.2M net loss) and $5.8M of H1 transaction costs, and H1 2020 has neither. The filing gives no EOS operating loss. Removing EOS's net loss as the nearest proxy puts H1 2021 at about -47.5%, against -48.5% in H1 2020. Fixed spend keeps rising before EOS. Q1 2021 capex was $15.2M (34.5% of revenue, part of it the new headquarters), against 16.0% for FY2020. Q1 2021 depreciation was 7.7% of revenue against 6.7% in Q1 2020, and the filing books depreciation of surgical instruments inside SG&A. On 2021-09-28 the company guided Q3 2021 US spine revenue to more than 25% above last year, which means above $50.1M against $40.1M in Q3 2020. The same guidance put it below Q2 2021's $55.4-56.0M of organic US revenue.
- P59: FY2020 consolidated GAAP gross margin was 70.8%, 4.4pp above its 10-year median of 66.4%. The gross-margin step placed it at the 92nd percentile of its 12-year range. On the 8-K's GAAP figures, US product gross margin rose from 71.4% to 72.5%, and that rise came from lower write-downs. Excess-and-obsolescence expense fell from $8.6M to $7.0M, or from 8.0% to 5.0% of US revenue, worth about 3.0pp. Excluding E&O, the company's non-GAAP US gross margin fell from 79.3% to 77.5%. At December 31, 2020 the inventory reserve was $29.9M against $75.9M of gross inventory, or 39.4%. New products made up 84% of revenue in Q2 2021. There were 11 launches in 2020, and 8-10 are planned for 2021. The consolidated margin is already falling. Q2 2021 GAAP gross margin was 66.0% against 70.3% a year earlier, and non-GAAP was 73.2% against 77.5%. Q2 2021 included a $1.76M EOS inventory step-up. Input costs are not the driver: the commodity index is up 20.4% year on year, but the filing states that raw materials are a small portion of cost of revenue.
- P60: EOS imaging's audited FY2020 IFRS accounts are filed as an exhibit to the 2021-07-23 8-K/A. They show revenue of EUR 23.8M against direct cost of sales of EUR 11.2M and indirect production and service costs of EUR 4.6M, a gross margin of about 33.7%. EOS's operating loss was EUR 9.6M, or -40.2% of revenue. The Q2 2021 10-Q states that from its acquisition on May 13 to June 30, 2021, EOS contributed $6.1M of revenue and a $7.2M net loss. The company guides FY2021 revenue to about $238M, including about $25M from EOS, roughly 10.5% of the total. Blending a ~34% EOS margin into the 72.5% FY2020 US GAAP margin at that weight lowers consolidated gross margin by about 4pp. Basis caveat: the EOS figures are IFRS and before purchase accounting, so they are not a GAAP segment figure. Even so, Q2 2021 GAAP gross margin excluding the $1.76M step-up was about 68.8%, consistent with dilution of that size.
- P4: On a like-for-like consolidated GAAP basis for each company's latest fiscal year, ATEC's operating margin is -40.6% against a peer median of 15.2% across six peers: MDT 14.9%, SYK 15.5%, ABT 15.5%, EW 20.5%, ZBH -1.2% and BSX -0.8%. The gap is 55.8pp. The company's own non-GAAP adjusted operating loss, -14.8% of revenue (-$21.4M), cannot be compared with GAAP peer margins and still sits below every peer. Its January 2021 presentation sizes the US spine market at about $8B on 2019 data and gives the company's share as about 1%. On the same 2019 basis, FY2019 US revenue of $108.2M is about 1.4%. Strategic distribution partnerships rose more than 27% in 2020, and strategic-channel revenue grew 37%. The dossier gives no peer gross margins, so whether ATEC earns more than competitors at the gross level cannot be answered.
- P5: Several contingent costs sit behind cost of revenue. (1) The 2017 Development Services Plan pays developer royalties in cash or restricted shares, at the developer's election. Grants rose from 3,190,000 shares at December 31, 2020 (10-K) to 6,709,000 at June 30, 2021 (Q2 2021 10-Q), out of 7,000,000 authorized. None are yet deemed probable of equity election, and no charge has been booked. For scale only, 6.709M shares at today's $12.26 is about $82M, or 80% of FY2020 gross profit of $102.5M. The filings do not give the fair-value basis of a future charge. (2) Systems that include polyaxial pedicle screws are about 50% of net sales and depend on licenses whose royalties can rise if a dispute goes against the company. (3) NuVasive's patent suit covers lateral access and implants (the Battalion Lateral System), with trial set for December 6, 2021 (Q2 2021 10-Q). The record points both ways. Against the company: in April 2020 the court granted NuVasive summary judgment of infringement on the '832 patent (but not of validity), and the PTAB upheld all challenged '156 claims. For the company: the court denied NuVasive's preliminary injunction because NuVasive had not shown likely success on the merits, dismissed the design-patent claims with prejudice, and the PTAB invalidated several '334 claims. The company judges a liability possible but not probable and has accrued nothing. (4) Guaranteed minimum royalty and milestone obligations total $6.6M.

**Sources**

- 10-K filed 2021-03-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "Q3 2021 Form 10-Q (due early November 2021): consolidated GAAP and non-GAAP gross and operating margin, with a spine vs EOS split of revenue, cost of  (MISSING)
- {"data": "Gross margin and SG&A-to-revenue for the spine units of the named competitors (NuVasive and Globus Medical consolidated figures; Medtronic Cranial & S (MISSING)
- {"data": "Terms of the Development Services Agreements (royalty rates, performance targets, fair-value basis of share-settled royalties), the polyaxial-screw li (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

With no engine target, the short's bottom-up CRV at USD 12.26 against Factor 7's ~USD 15 stop comes to only 0.7-1.9:1 on any target that can be defended: peer-multiple convergence at USD 7.4-10.4, the 52-week low at USD 8.27, or the diluted reverse-DCF value of ~USD 7.0-7.2. Homm's 3:1 would need a target of USD 4.04 (-67%). Only DCF scenarios that the engine itself rejects for this pre-profit issuer produce that, and the August 2021 convertible pushes the distressed-raise path that could deliver it out of a 12-month window. Gap risk around the 6 December 2021 NuVasive trial and an unknown borrow fee cut the ratio further. The short therefore fails the 3:1 test at today's price: do not open it, or hold at most a token position, and wait for a rally into the mid-USD 16s, where a stop above the 52-week high gives about 3:1. Still open: the portfolio distribution question, because no book was supplied; the cost of an event hedge, because IV is unavailable; and the carry cost, because the borrow fee is unavailable.

**Evidence it rests on**

- P61: The engine's CRV, target and stop all read UNAVAILABLE, so every ratio below is my own arithmetic on reference points from the dossier and earlier steps. The short is entered at USD 12.26. The stop is the ~USD 15 that Factor 7 and Factor 18 set (+22.3%), which puts USD 2.74 a share at risk. For Homm's 3:1 the target has to be USD 12.26 - 3 x 2.74 = USD 4.04 or lower, a fall of 67%. The dossier offers four candidate targets: the 52-week low of USD 8.27 gives 3.99/2.74 = 1.46:1. Factor 15's reverse-DCF value of USD 8.85 on basic shares gives 1.24:1, and ~USD 7.0-7.2 on diluted shares gives 1.85-1.92:1. Only Factor 15's DCF scenarios clear 3:1: the central case at USD 0 gives 4.47:1, and the bull cases at USD 1.97-3.06 give 3.4-3.8:1. The engine itself says no DCF is meaningful at a -40.6% operating margin, and that no intrinsic-value anchor exists for a pre-profit issuer.
- P62: For a pre-profit issuer the engine's main read is relative: EV/Sales of 8.40x against a peer median of 5.07x, a +65.7% premium. That ratio uses FY2020 revenue of USD 144.9M, which leaves out EOS and the 2021 growth. If the multiple fell to the peer median on that same base, EV would be about USD 1.22B x 5.07/8.40 = USD 736M, or about USD 7.4 a share on ~100.3M shares, a CRV of 4.82/2.74 = 1.76:1. Factor 11's like-for-like trailing premium is only about +18% (TTM P/S 6.4x against 5.43x). Removing that premium gives 12.26/1.18 = ~USD 10.4, a CRV of 1.87/2.74 = 0.68:1. The company now guides 2021 revenue to ~USD 238M. Factor 15's pro-forma EV is ~USD 1,342M, so EV is about 5.6x that guide. The dossier gives no peer forward multiple on the same basis, so that forward comparison cannot be finished.
- P63: On 10 August 2021 the company issued USD 316.25M of 0.75% convertible notes due August 2026, convertible at ~USD 18.34. It spent USD 39.8M on capped calls that cap dilution up to USD 27.68. That leaves roughly USD 266M of added liquidity on top of the USD 76.6M of cash at 30 June 2021. Factor 16 found this covers about 22 months of the H1 2021 burn and pushes the next raise out to late 2022 to H1 2023.
- P4: The NuVasive patent case goes to trial on 6 December 2021, and the Q3 2021 report is due in early November. The convertible's ~17.25M underlying shares invite convertible-arbitrage shorts. Officers, directors and 5% holders own about 30% of the stock (10-K). Option IV, borrow fee and short interest all read UNAVAILABLE.
- P5: Homm's second question, how the CRV is distributed across a portfolio's asset classes and positions, cannot be answered because no book was supplied. The only proxy is Factor 18's measured 252-day correlations: XHE +0.46, XLV +0.18, single medtech peers +0.08 to +0.22. None of 49 cross-sector names reached 0.6.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-08-03, EX-99.1
- 8-K filed 2021-08-10, 8-K

**It lacked**

- {"data": "ATEC listed option chain at 2021-10-20: 30-90 day implied volatility, plus premiums for November-December 2021 calls struck USD 15-18.34", "question": (UNAVAILABLE)
- {"data": "ATEC securities-lending borrow fee, utilisation and short interest as % of float, September-October 2021", "question": "Beläuft sich mein Chancen-Risi (UNAVAILABLE)
- {"data": "The portfolio's current positions by asset class, each with its target, stop and CRV", "question": "Wie verteilt sich das CRV innerhalb meines Portfol (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Scenario probabilities can be set only partly by evidence. The fair-game base rate for reaching USD 8.27 before the USD 15 stop is 41% (36% for USD 7.4). Above that, the weights are judgment, because option-implied volatility and both engine payoffs read UNAVAILABLE. On conservative weights (30% the thesis plays out to USD 7.4-8.3, 25% flat, 45% stopped out with gap risk), expected value is about -USD 0.14 a share and the risk-adjusted CRV about 0.9:1. Even generous weights reach only about 2:1, and 3:1 would need about a 65-69% probability of hitting the target before the stop. The evidence cannot support that: organic growth was +93% in Q2, the guide was raised to +50% organic, the August 2021 convertible removed the forced-raise trigger, and the 6 December 2021 NuVasive trial points either way and cannot be sized. The short fails Homm's probability-adjusted 3:1 test at USD 12.26. The overvaluation thesis may still be right on a multi-year view. Still open: the market-implied distribution, NuVasive's damages claim, the borrow cost, and whether the Q3 2021 report keeps the ~USD 238M guide.

**Evidence it rests on**

- P64: The engine has no resolved payoff for this trade: both payoff-if-right and payoff-if-wrong read UNAVAILABLE. The figures below are my own arithmetic on reference points from the dossier and Point 21. The short is entered at USD 12.26 with the ~USD 15 stop that Factor 7 and Factor 18 set, so USD 2.74 is at risk. The 52-week range is USD 8.27-19.36. Option-implied volatility reads UNAVAILABLE, so no market-implied probability can be read. The only neutral baseline is the fair-game base rate: the chance that price touches the target before the stop, (stop - price)/(stop - target). That chance is 2.74/6.73 = 41% for the USD 8.27 low, 2.74/7.60 = 36% for the USD 7.4 peer-convergence level and 2.74/10.96 = 25% for the USD 4.04 level that 3:1 would need. For the risk-adjusted CRV to reach 3:1, the probability p of hitting the target before the stop must satisfy p x gain >= 3 x (1-p) x loss. At USD 8.27 with a clean stop fill that means p >= 8.22/12.21 = 67%. At the USD 7.85 mid-target with a gap-adjusted USD 3.24 loss it means p >= 9.72/14.13 = 69%.
- P65: The strongest evidence against the short's probability is the company's growth momentum. Q2 2021 revenue from products and services was USD 61.885M. EOS contributed USD 6.1M after the close, which leaves about USD 55.8M organic against USD 28.834M in Q2 2020, +93%. The company says strategic-distribution revenue grew 106% year on year. On 2021-08-03 it raised FY2021 guidance to about USD 238M, of which about USD 212M is organic (+50%). The 2021-09-28 pre-announcement guided Q3 U.S. spine revenue down sequentially but still up more than 25% year on year, which is above about USD 50.1M on Q3 2020's USD 40.05M. The stock already trades 37% below its USD 19.36 high.
- P66: The only event inside two months that could deliver the bear target quickly is the NuVasive patent trial, set for 6 December 2021. The record so far tilts partly against the company: in April 2020 the court granted NuVasive summary judgment of infringement on the '832 surgical-access patent, and in July 2020 the PTAB held every challenged '156 claim valid. The cross-motions on the '156/'334 implant patents remain pending. NuVasive seeks 'unspecified monetary damages and an injunction'. The company records no accrual and calls a liability 'possible' but 'not probable'. The filings do not disclose lateral revenue. Interbody revenue across all approaches was USD 42.4M in 2020, 30% of U.S. revenue, which caps the revenue directly exposed but cannot size it.
- P4: The USD 316.25M 0.75% convertible of 10 August 2021 has a conversion price of about USD 18.34 and capped calls up to USD 27.68. Factor 16 found it covers about 22 months of the H1 2021 burn, which removes a forced discounted raise as a 12-month event. The macro backdrop offers no recession route to the target: recession probability is 1.6%, VIX is 15.5 and GDP growth is 6.7%. It offers only a rate route, through a real policy rate of about -5.3% (0.08% Fed funds against 5.4% CPI). My 12-month scenarios, with conservative weights: (A) thesis plays out, 30%. The guide is cut, the organic loss widens, rates de-rate the stock or the trial goes adversely, and the stock falls to USD 7.4-8.3 (mid USD 7.85, +USD 4.41). (B) Range-bound, 25%, roughly flat, with an unmeasured borrow cost. (C) Thesis fails, 45%. The stop is hit through a Q4 recapture, the guide holding, a defence verdict or a squeeze. Half of these stop-outs fill at USD 15 and half gap to about USD 16, an average loss of USD 3.24. A drop to USD 4.04 or below within 12 months is given at most 5%, because only the distressed-raise path could produce it, and the convertible moves that path out of the window.

**Sources**

- Quantitative Macro Sub-Cluster Analysis -- DERIVED_METRIC (computed by this engine, not quoted): The engine has no resolved payoff for this trade: both payoff-if-right and payoff-if-wrong read UNAVAILABLE. The figures below are my own arithmetic on reference points from the dossier and Point 21. The short is entered at USD 12.26 with the ~USD 15 stop that Factor 7 and Factor 18 set, so USD 2.74 is at risk. The 52-week range is USD 8.27-19.36. Option-implied volatility reads UNAVAILABLE, so no market-implied probability can be read. The only neutral baseline is the fair-game base rate: the chance that price touches the target before the stop, (stop - price)/(stop - target). That chance is 2.74/6.73 = 41% for the USD 8.27 low, 2.74/7.60 = 36% for the USD 7.4 peer-convergence level and 2.74/10.96 = 25% for the USD 4.04 level that 3:1 would need. For the risk-adjusted CRV to reach 3:1, the probability p of hitting the target before the stop must satisfy p x gain >= 3 x (1-p) x loss. At USD 8.27 with a clean stop fill that means p >= 8.22/12.21 = 67%. At the USD 7.85 mid-target with a gap-adjusted USD 3.24 loss it means p >= 9.72/14.13 = 69%.
- 8-K filed 2021-08-03, EX-99.1
- 10-K filed 2021-03-05, Filing text

**It lacked**

- {"data": "ATEC listed option chain at 2021-10-20: implied volatility and strike-by-strike premiums for November 2021 to March 2022 expiries, from about USD 7.5  (UNAVAILABLE)
- {"data": "Docket of NuVasive, Inc. v. Alphatec et al., S.D. Cal. 3:18-cv-00347: NuVasive's damages expert report and claimed royalty, the accused-product list ( (MISSING)
- {"data": "ATEC securities-lending borrow fee, utilisation and short interest as % of float for September-October 2021, including convertible-arbitrage hedge sho (UNAVAILABLE)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

The Greenblatt check supports the thesis on value. ATEC ranks last of 4 on both legs (ROC -35.7%, EY -4.8%). The verdict hardens on fresher data (trailing-twelve-month EY about -6.9%) and on Greenblatt's stricter tangible-capital definition (FY2020 ROC near -100%). Cross-checking against the only published estimate and the filings turns up no overlooked fact that annuls the bear value case. The check does expose three distortions. The screen's peer set omits the spine pure plays, a survivorship artefact. The screen cannot see the revenue running about 19% above the available consensus or the 0.75% convertible's funding runway, both of which undercut the 'spiral' label and the short's timing. Using the USD 0 DCF as a price target would inflate the CRV. Still open are ATEC's rank against NUVA, GMED and SPNE at the date, analyst views published after the 28 September pre-announcement, and short-interest crowding.

**Evidence it rests on**

- P67: The engine's Greenblatt inputs for ATEC are ROC -35.7% and earnings yield -4.8% (FY2020 GAAP operating loss of USD -58.9M on an EV of USD 1.22B). Its combined rank is 8, last of 4 on both legs, against SYK (ROC 29.6%, EY 2.0%), ABT (28.4%, 2.3%) and ZBH (-2.0%, -0.2%). ZBH, the only other negative name, sits near breakeven. ATEC is the only one of the four with both measures below -2%. The 10-K reports an accumulated deficit of USD 638.0M.
- P68: The engine ran the screen on the FY2020 operating loss, which predates 2021. On the same consolidated GAAP basis, H1 2021's operating loss was USD -54.8M against USD -29.0M in H1 2020, so the trailing-twelve-month figure to 2021-06-30 is about USD -84.7M (-58.9 + 29.0 - 54.8). Excluding transaction and restructuring costs (FY2020 USD 4.2M; H1 2020 USD 4.1M; H1 2021 USD 5.8M + 1.3M), it is about USD -77.4M. On the same USD 1.22B EV, the earnings yield becomes about -6.9% (-6.4% excluding one-offs), against the measured -4.8%. Greenblatt's own capital definition, taken from the 10-K balance sheet, gives non-cash working capital of about USD 22.3M (76.4 - 54.1) plus net PP&E of USD 36.7M, about USD 59.0M. That puts FY2020 ROC near -100%. The measured -35.7% implies a capital base of about USD 165M, and the engine does not state its definition.
- P69: The peer table behind the rank holds SYK, ABT and ZBH, diversified large-cap device makers. The 10-K names the company's most significant competitors as Medtronic, J&J (DePuy Spine), Stryker, NuVasive, Zimmer Biomet, Globus and SeaSpine. The engine dropped NuVasive and SeaSpine as 'not listed on a US exchange today'. Globus appears in no peer set. None of the spine pure plays the company competes with for share and distributors is in the Greenblatt comparison.
- P4: The only published estimate in the dossier is the First Call consensus the company quoted in its December 2020 deal presentation: 2021 revenue of USD 178.7M for ATEC standalone and USD 43.6M for EOS. The 3 August 2021 guide gives about USD 212M organic plus USD 1M from the supply agreement, about USD 213M standalone and about 19% above that consensus. Q2 2021 organic growth was +93%. For EOS, the guide's roughly USD 25M covers about 7.5 months of ownership from 13 May, about USD 40M annualised, roughly 8-10% below the consensus full-year figure. That comparison is approximate because periods and currency translation differ. No analyst view published after the 28 September Q3 pre-announcement is in the dossier.
- P5: Ten weeks before the analysis date, the company sold USD 316.25M of 0.75% convertible notes at an initial conversion price of about USD 18.34, a 32.5% premium to USD 13.84. It bought capped calls up to USD 27.68. Factor 16 found this covers about 22 months of the H1 2021 burn. The dossier still labels the name CAPITAL_DESTROYER_SPIRAL, and its valuation target is Factor 15's central DCF at USD 0.00 a share.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- Enterprise Value & Market Multiples Schedule -- DERIVED_METRIC (computed by this engine, not quoted): The engine ran the screen on the FY2020 operating loss, which predates 2021. On the same consolidated GAAP basis, H1 2021's operating loss was USD -54.8M against USD -29.0M in H1 2020, so the trailing-twelve-month figure to 2021-06-30 is about USD -84.7M (-58.9 + 29.0 - 54.8). Excluding transaction and restructuring costs (FY2020 USD 4.2M; H1 2020 USD 4.1M; H1 2021 USD 5.8M + 1.3M), it is about USD -77.4M. On the same USD 1.22B EV, the earnings yield becomes about -6.9% (-6.4% excluding one-offs), against the measured -4.8%. Greenblatt's own capital definition, taken from the 10-K balance sheet, gives non-cash working capital of about USD 22.3M (76.4 - 54.1) plus net PP&E of USD 36.7M, about USD 59.0M. That puts FY2020 ROC near -100%. The measured -35.7% implies a capital base of about USD 165M, and the engine does not state its definition.
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "Greenblatt ROC (EBIT / (net working capital + net PP&E)) and earnings yield (EBIT/EV) at 2021-10-20 for the spine pure plays NuVasive (NUVA), Globus M (MISSING)
- {"data": "Sell-side consensus revenue, EBIT and EPS for ATEC FY2021-FY2023 and published analyst reports dated after the 2021-09-28 Q3 pre-announcement (e.g. IB (MISSING)
- {"data": "ATEC short interest as % of float and borrow utilisation, September-October 2021", "question": "Verzerrungen in der Investmentthese: whether the bear  (UNAVAILABLE)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The thesis is medium-term. The engine's measured 13.2-month runway is stale. The August 2021 USD 316.25M convertible moves the datable dilution catalyst to a window that opens around Q2 2022 and closes by about Q2 2023, roughly 2-6 quarters out. The only events inside a short horizon are the Q3 print in early November and the 6 December 2021 NuVasive trial; both are small or binary, can go either way, and neither delivers the thesis. The horizon fits the macro only loosely: the 1.6% recession tail gives no route to the target, and rate normalisation, the only macro channel, is undated and works through the multiple alone. It fits badly with the short's own clock: at the +25-50% growth now guided, the ~18% like-for-like premium is absorbed in about 5-9 months, before the funding window opens. Whether it fits the portfolio strategy cannot be answered, because no holding period, book or borrow cost was supplied.

**Evidence it rests on**

- P70: The engine's measured runway of 13.2 months (USD 76.6M cash at 30 June 2021 divided by the FY2020 FCF of -USD 69.5M) predates the 10 August 2021 issue of USD 316.25M of 0.75% convertible notes due 1 August 2026. The notes convert at about USD 18.34, can be redeemed only on or after 6 August 2024, and come with USD 39.8M of capped calls up to USD 27.68. The engine also says 'the cash balance is UNAVAILABLE', but the dossier gives USD 76.6M, so that reading is wrong as well as stale. Factor 16 built a pro forma cash figure of about USD 265M at 30 June 2021, assuming every announced use was carried out; no filing confirms the buyback or the loan repayments. The H1 2021 burn was USD 71.1M (operating cash flow -35.1M, capex -36.0M), about USD 11.85M a month. At that pace, runway drops below 12 months around May 2022 (USD 265M - 142M = 123M, used up in about 10.4 months) and runs out around May 2023, the month the EOS OCEANEs (EUR 12.6M) fall due. The other dated checkpoint, management's EOS accretion test in the first full year after the 13 May 2021 close, also falls in mid-2022 to 2023.
- P71: Only two dated events fall inside a short horizon of under 3 months. The first is the Q3 2021 report, due about 2-3 weeks after 2021-10-20 (last year's Q3 8-K was filed on 2020-11-05). The company already pre-announced on 2021-09-28 that Q3 U.S. spine revenue will be up more than 25% year on year but down from Q2. Factor 16 sized a guide revision at about 2-6% of the USD 1,227M market cap. The second is the NuVasive patent trial (S.D. Cal. 3:18-cv-00347) set for 6 December 2021, about 7 weeks out. It can go either way: summary judgment of infringement was granted on the '832 patent in April 2020; the '156/'334 motions argued on 29 June 2021 are still pending; there is no accrual; and NuVasive's damages claim is not disclosed.
- P72: The company guides FY2021 organic revenue to about USD 212M (+50%), and Q2 2021 organic growth was about +93%. Factor 11 measured a like-for-like trailing premium of about +18% (TTM P/S 6.4x against a peer 5.43x, on bases not fully aligned). If peer multiples stay flat, revenue growth alone closes an 18% premium in ln(1.18)/ln(1.50) = 0.41 years, about 5 months, at +50% a year, or in ln(1.18)/ln(1.25) = 0.74 years, about 9 months, at the +25% year-on-year rate guided for Q3. The dossier gives no growth guide beyond 2021, so these are illustrations, not forecasts.
- P4: The macro inputs offer no recession route inside the window: recession probability is 1.6% (the engine's 2% tail), real GDP growth is 6.7% and VIX is 15.5. The only macro channel toward the target is rate normalisation. The real policy rate is about -5.3% (Fed funds 0.08% against CPI 5.4%), Shiller CAPE is 37.6x, and the industry's P/S sits at the top of its own band (Factor 5). That channel does not reach the company through financing costs: on USD 49.3M of floating-rate debt at end-2020, the company's own sensitivity is about USD 0.5M per 100bp, and the new convertible pays a fixed 0.75%. The dossier contains no Fed path or funds-futures curve, so the timing of normalisation cannot be read from it.

**Sources**

- 8-K filed 2021-08-10, 8-K
- 10-Q filed 2021-08-03, 10-Q
- 8-K filed 2021-08-03, EX-99.1

**It lacked**

- {"data": "Alphatec Form 10-Q for the quarter ended 2021-09-30: cash at 30 September 2021, Q3 operating cash flow and capex, and confirmation of the term-loan an (MISSING)
- {"data": "The portfolio's mandate and intended holding period per position, plus its current book of positions", "question": "Passt der Zeitraum zu meiner Portf (MISSING)
- {"data": "ATEC securities-lending borrow fee, utilisation and short interest as % of float, September-October 2021", "question": "Passt der Zeitraum zu meiner P (UNAVAILABLE)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

ATEC does not sit cleanly in either of Homm's paradox quadrants. By returns it is a bad company (ROIC -29.0% against an 11.4% WACC, best margin in 12 years +1.0%), but the market prices it at a sales premium for share gains that are real. It is a bad long on both counts: quality, and intrinsic value. Homm's third question gets a no, because even Factor 15's reverse-case scenario, which needs NuVasive's scale at Globus's 2016 margin, gives USD 8.85 against USD 12.26. Whether it is also a bad short is the open paradox. The price does not yet reflect the company's poor quality, but the convertible defers the dilution catalyst to late 2022 or H1 2023, convertible-hedge and capped-call flows cushion declines, revenue is still growing more than 25% y/y, and concentrated, board-linked ownership and the 6 December trial create upside jumps. The short is admissible only as a small valuation trade. The engine's quadrant stays UNRESOLVED because it has no measured target; this reading rests on scenario tests, and short interest, the Q3 2021 print and NuVasive's damages claim are still missing.

**Evidence it rests on**

- P73: By returns, ATEC is not a great company. The engine measures ROIC at -29.0% against an 11.4% WACC, a spread of -40.4pp, and sets the value-destroyer flag. The accumulated deficit was $638.0M at 31 December 2020 and $699.1M at 30 June 2021. Across 12 filed years the best operating margin was +1.0% and the mean was -27.2% (Factor 17). Growth has made the losses larger. In FY2020 revenue rose $31.4M (+28%) and the operating loss widened from $47.3M to $58.9M, an incremental operating margin of about -37% (Factor 12's check). The FY2020 GAAP operating margin was -40.6%.
- P74: What looks great about the company is its commercial momentum. The company reports organic revenue growth of 93% in Q2 2021 on its release basis, new products at 84% of revenue, and a full-year 2021 guide of about $238M (+64%). On 28 September 2021 it said Q3 U.S. spine revenue would fall sequentially but still grow more than 25% year on year in a COVID-hit quarter. The price has already come down: $12.26 is about 37% below the 52-week high of $19.36 and about 48% above the low of $8.27.
- P75: Homm's third question asks whether intrinsic value justifies an investment, whatever the company's quality. The engine has no measured intrinsic value: its DCF gives USD 0.00 and it treats a DCF as not meaningful at a -40.6% operating margin. Its relative reading is EV/Sales of 8.40x against a 5.07x peer median. Factor 11 put the like-for-like premium at about +18% (TTM P/S 6.4x vs 5.43x) and noted that the bases differ. Factor 15's conditional scenarios, all on post-August net debt, come out as follows. The central case is USD 0, and still USD 0 at a 9% WACC. Bull cases at Globus's 2019 margin give USD 1.97-5.69. The reverse case needs USD 1,220M of 2030 revenue, more than NuVasive's whole 2019 revenue of USD 1,168.1M, plus a 27% EBIT margin, about Globus's 2016 level. Even that case gives only USD 8.85 on basic shares, so the USD 12.26 price is about 38.5% above it. On diluted shares it gives about USD 7.0-7.2.
- P4: The catalyst a short on a capital destroyer usually counts on, forced dilution at a lower price, has been pushed out. On 10 August 2021 the company issued $316.25M of 0.75% convertible notes due August 2026, with a conversion price of $18.34, about 50% above $12.26. It spent about $39.8M on capped calls that offset dilution up to $27.68, and it said about $25.0M would buy back stock from note purchasers. Factor 16 estimates the proceeds cover about 22 months of the H1 2021 burn, which moves the next raise to late 2022 or H1 2023. In its own announcement the company said these repurchases and the option counterparties' hedging could raise the share price or cushion a fall.
- P5: Two more features make the short harder. Ownership is concentrated: officers, directors and 5% holders own about 30% of the stock (10-K, 1 March 2021), and Squadron Capital holds 11,395,045 shares, about 11.7%, while its president sits on the board. The 70.8% gross margin would interest a larger acquirer that could cut the operating cost base. The NuVasive patent trial is set to begin 6 December 2021, a binary event in either direction. A change of control would trigger redemption of $29.9M of preferred stock at $9.00 a share and a par put on the notes.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-09-28, EX-99.1
- 8-K filed 2021-08-03, EX-99.1

**It lacked**

- {"data": "ATEC short interest as % of float and stock-borrow cost at 2021-10-20, with an estimate of the shares held as convertible-arbitrage delta hedges", "qu (UNAVAILABLE)
- {"data": "ATEC Form 10-Q and earnings release for the quarter ended 2021-09-30: organic operating loss excluding EOS, transaction and restructuring costs; cash; (MISSING)
- {"data": "Docket of NuVasive, Inc. v. Alphatec (S.D. Cal. 3:18-cv-00347): NuVasive's damages claim, the accused products, and the summary-judgment rulings on th (MISSING)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

No revenue-growth rate reproduces the USD 12.26 price. The price is held up instead by an operating-leverage thesis, with margins rising from a best-ever +1.0% to Globus's 2016 level at more than NuVasive's scale, and by a discount rate below the engine's 11.4%. Even Factor 15's reverse case gives only USD 8.85 basic (about USD 7 diluted). The growth the market prices is the guide management raised twice: USD 212M organic, 19% above the December 2020 consensus. After the guided sequential decline in Q3, that guide now needs a record Q4 of USD 56.7-62.4M. The relative de-rating leg of the short is largely priced if the guide is delivered; the unpriced legs are a guide cut, dilution and the absence of any intrinsic floor, and with no floor, news can move the stock sharply in either direction. Still open are the October consensus, how far the price has already absorbed the 28 September warning, and option-implied move sizes; none of these are in the dossier.

**Evidence it rests on**

- P76: The engine finds no revenue-growth rate between -30% and +60% that reproduces the USD 12.26 price. Holding the operating margin at -40.6%, its measured DCF gives an enterprise value of USD -1,219m. Factor 15 also ran a reverse case: revenue reaching USD 1,220m by 2030 (more than NuVasive's whole 2019 revenue of USD 1,168m), a 27% EBIT margin by 2030 (Globus's 2016 level; the company's best year in twelve filed years was +1.0%), capex at 9% and NWC at 15%. At the engine's 11.4% WACC that case is worth USD 8.85 a share on basic shares (-27.8%) and about USD 7.0-7.2 diluted. The discount rate is a large lever. Cutting the WACC to 9% raised Factor 15's low-NWC bull case from USD 3.06 to USD 5.69 (+86%), but the reverse case itself was never run below 11.4%. The engine's EPS growth figure of -3,925% does not match the filed Q2 loss per share (-0.39 vs -0.25), and a growth rate between two negative bases means nothing.
- P77: The company's own deal deck of December 2020 cites First Call consensus of USD 178.7M for 2021 revenue at ATEC standalone. The January 2021 guide matched it: about USD 178M in total and about USD 176M U.S. The guide was raised twice after that. May 2021 took U.S. revenue to about USD 188M. August 2021 took organic revenue to about USD 212M (+50%), which with the USD 1M international supply contract and about USD 25M from EOS gives the USD 238M total. On the same standalone basis (USD 212M + 1M = USD 213M), the guide is 19% above the December 2020 consensus. EOS cannot be compared: its USD 25M covers the period after the May acquisition, while the USD 43.6M consensus is a full year.
- P78: Organic revenue in H1 2021 was USD 99.5M. Q1 U.S. revenue was USD 43.7M, and Q2 products and services revenue of USD 61.9M includes USD 6.1M from EOS, which leaves USD 55.8M organic. The USD 212M organic guide therefore needs USD 112.5M in H2. On 2021-09-28 the company guided Q3 U.S. spine revenue to grow more than 25% year on year, which means above USD 50.1M on Q3 2020's USD 40.05M, while falling sequentially below Q2's USD 55.8M. The guide therefore needs Q4 organic revenue of USD 56.7-62.4M. That would be a record above Q2 and 31-45% above Q4 2020's USD 43.1M. The September release did not restate the USD 238M guide.
- P4: This premise asks how much of the short case is already priced. At the peers' fiscal-2021 P/S of 5.43x (Factor 5 and Factor 11), the USD 1.23B market cap corresponds to about USD 226M of revenue. That is above trailing revenue of USD 191.5M and below the USD 238M 2021 guide. On Factor 11's diluted market cap of about USD 1.56B, which counts the 20.5M in-the-money warrants, options and awards, the same multiple needs about USD 287M, which is above the guide. The peers' share basis is not stated, so this is indicative only. Factor 11 put the like-for-like trailing premium at about +18%. The stock is 37% below its USD 19.36 high. Point 22 found that a short at USD 12.26 has an expected value of about USD -0.14 a share, a risk-adjusted CRV of about 0.9:1.
- P5: This premise addresses whether bad news can move an expensive stock to extremes. Over the past year the stock traded between USD 8.27 and USD 19.36, a high of 2.34 times the low, while revenue grew every quarter: Q2 organic revenue was up 93% and consolidated revenue up 110.1%. No DCF scenario supports the price, so there is no intrinsic floor under it. The 52-week low is 32.5% below USD 12.26 and the high is 57.9% above it. Option-implied volatility and short interest read UNAVAILABLE. Two binary events fall inside about seven weeks: the Q3 report in early November and the NuVasive patent trial on 6 December 2021.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2020-12-17, EX-99.2
- 8-K filed 2021-09-28, EX-99.1

**It lacked**

- {"data": "Sell-side consensus for ATEC FY2021 and FY2022 revenue (organic and EOS) and operating loss as of 2021-10-20 (e.g. Refinitiv/FactSet estimate history  (MISSING)
- {"data": "Daily ATEC closing prices from 2021-08-01 to 2021-10-20, including the date of the USD 19.36 52-week high and the move around the 2021-09-28 pre-annou (MISSING)
- {"data": "ATEC option-implied volatility (Nov 2021-Mar 2022 expiries) and short interest as % of float / borrow utilisation, September-October 2021", "question" (UNAVAILABLE)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The value-destroyer diagnosis survives the counter-case. Organic growth is genuinely strong (+93% in Q2, about $212M organic guided), but opex grows with revenue, and the forensic flags are clean (M-score -2.72), so this is not a fraud short either. The audit does find four structural biases:
- an anchored, mixed-period runway and spiral label that the 0.75% convertible has overtaken;
- the USD 0 DCF used as a target;
- a peer set built with hindsight and a large-cap and industry bias that leaves out the spine pure plays;
- a kill-factor written on revenue that the guide already half-triggers.
Currency is immaterial. Small-cap liquidity, about 30% concentrated ownership and the two-sided December 6 NuVasive trial raise gap risk, so the thesis holds as a long-dated valuation view and fails as a near-term short at $12.26. The analyst's emotional or subconscious bias cannot be measured directly, only these traces of it. The spine-peer multiples, borrow and short interest, and the spine-only Q3 opex ratio remain open.

**Evidence it rests on**

- P79: The engine's 13.21-month runway, its 'CAPITAL_DESTROYER_SPIRAL' pattern and its dominant 'external funding event' catalyst rest on figures from two different periods. The runway divides June 30, 2021 cash ($76.6M, after the PIPE but before the convertible) by the FY2020 free cash flow (-$69.5M). The H1 2021 cash flow statement shows operating cash flow of -$35.1M and capex of -$36.0M, so -$71.1M in six months, about $142M annualised. That H1 figure is not like-for-like with FY2020: it includes EOS from May 13, deal costs and the headquarters fit-out. At the H1 rate, June-30 cash alone covers about 6.5 months. After the August 10, 2021 $316.25M 0.75% convertible (Factor 15's bridge: about +$188.0M net cash, with the term-loan repayment announced but not confirmed) it covers about 22 months. The engine's 13.2 months matches neither the burn before the convertible nor the burn after it.
- P80: The 10-K names seven significant competitors, including the spine pure plays NuVasive, Globus and SeaSpine. Every relative measure the thesis uses (peer median P/E 42.6x, peer operating margin 15.2%, Factor 15's EV/Sales premium of +65.7%) is built from MDT, JNJ, SYK, ZBH, ABT, BSX and EW, all diversified large-caps. NuVasive and SeaSpine were dropped as 'not listed on a US exchange today'. That is a status after the 2021-10-20 analysis date, used to exclude names that were listed at the date. Globus is named in the filing and appears in no peer set.
- P81: Strongest form of the opposite case. US revenue grew 30% in COVID-hit 2020 ($108.2M to $141.1M). Organic US revenue in Q2 2021 was $55.4-56.0M, up 92-94% year on year, and the August 3 guide puts 2021 organic revenue at about $212M (+50% on the company's basis) and total revenue at about $238M. The engine's own kill-factor says close the short if revenue growth closes the roughly 57% gap to breakeven within about two years. At 50% a year, revenue alone covers that gap in about 1.1 years (1.50^1.11 ≈ 1.57). That kill-factor assumes flat opex. On pre-EOS like-for-like bases (Factor 20), opex has not stayed flat: SG&A grew 27% against revenue growth of 28% in FY2020, and non-GAAP opex was 92.7% of revenue in FY2019, 90.7% in FY2020, and 95.2% in Q1 2021 against 94.5% in Q1 2020.
- P4: The Item 1A risks that most damage a short are concentrated ownership and volatility. Officers, directors and 5% holders own about 30% (10-K). Squadron holds about 11.7% and has a board seat, and is also the PIPE lead at $11.11, close to the $12.26 price. Capped-call counterparties hedge up to a $27.68 cap, and the August convertible brings arbitrage holders who short the stock. Short interest, borrow fee and implied volatility are all UNAVAILABLE. The PIPE repurchase protection applied only if the EOS offer failed to close by July 31, 2021. The offer closed on May 13, so 12.4M shares held at $11.11 are now unprotected and registered for resale, which is supply that favours the short.
- P5: Currency and size bias. After the EOS acquisition, international revenue was $2.955M of $62.2M in Q2 2021 (4.7%). Euro exposure sits mostly on the liability side: OCEANEs of about €12.6M ($15.1M) at 6% to May 2023, about €4.7M of French state-guaranteed loans, and a $28.8M EOS purchase commitment. The euro tender-offer forward was settled at a $1.7M loss. On size, the company filed its 10-K as a smaller reporting company, and EOS was excluded from the Q2 2021 controls evaluation. Factor 18 found no hedge correlating above 0.46.

**Sources**

- 10-Q filed 2021-08-03, 10-Q
- 10-K filed 2021-03-05, Item 1: Business

**It lacked**

- {"data": "EV/Sales, P/S and GAAP operating margin at 2021-10-20 for NuVasive (NUVA), Globus Medical (GMED), SeaSpine (SPNE) and Orthofix (OFIX), from point-in-t (MISSING)
- {"data": "ATEC short interest as % of float, borrow fee and utilisation, and option-implied volatility, September-October 2021", "question": "Wurden sämtliche I (UNAVAILABLE)
- {"data": "Q3 2021 Form 10-Q: spine-only revenue, non-GAAP opex ratio and adjusted EBITDA, plus confirmation that the term-loan and inventory-financing repayment (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

The evidence does not support a high probability of beating the market at lower volatility. The lower-volatility condition fails on the measured beta of 1.17 alone, and it fails much more clearly on total risk: an estimated 39-53% annualised against 15.5% for the index, almost all of it company-specific and not hedgeable (the best hedge cuts it only about 11%). The excess return cannot be stated, because the engine resolved no target price. The only estimate is Factor 7's +2-4% absolute short return before an unknown borrow cost, which on this volatility is close to a coin flip. A statable reason for underperformance exists (a value destroyer at a premium multiple), but it has no dated trigger and the company is still guiding >25% growth. Realised volatility against the S&P, borrow cost, implied volatility, the Q3 2021 print and the December 6 trial outcome remain open.

**Evidence it rests on**

- P82: The engine's point-in-time beta for ATEC is 1.17. With the CBOE VIX at 15.5, the market-driven part of the stock's annualised volatility is about 1.17 x 15.5% = 18.1%. That is already above the 15.5% the index itself is priced to move. The company's own Item 1A expects its share price to be 'highly volatile'.
- P83: Beta understates the stock's total risk.
- 52-week range: $8.27 to $19.36, a ratio of 2.34x, or ln 0.85. For a random walk the expected one-year range is about 1.6 sigma, which implies realised volatility near 53%.
- Factor 18 measured a highest correlation of only +0.46, to its industry ETF XHE (XLV +0.18). If its correlation to the market is no higher than that (an assumption, not a measurement), total volatility is at least 18.1% / 0.46, about 39%.
- Volatility therefore sits around 39-53%, about 2.5-3.4x the index's 15.5%.
- Factor 18 found the best hedge, a long XHE, cuts this by only about 11%, so roughly 47% remains.
- A dated binary event sits ahead: the NuVasive patent trial.
- P84: The engine reads EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKET_RISK as UNAVAILABLE, because no target price resolved. Factor 15's central DCF of USD 0 is not a usable target, since the engine itself treats the DCF as not meaningful for this pre-profit company. The only return estimate in the dossier is Factor 7's scenario-weighted 12-month short return: +2.4% unstopped, or about +4.4% with a stop near $15. That figure is absolute, not excess over the market. Borrow cost is not deducted, and the borrow fee is UNAVAILABLE.
- P4: There is a statable reason the stock could underperform rather than track the index. ROIC is -29.0% against an 11.4% WACC (Factor 12), and P/S is 8.47x, a premium to peers. Two things work against it. The company raised its 2021 total revenue guide to about $238M (+64%) on 2021-08-03. On 2021-09-28 it still guided Q3 U.S. spine revenue up more than 25% year on year, while expecting a sequential decline.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 10-Q filed 2021-08-03, 10-Q
- Benchmark Tracking Error Model -- DERIVED_METRIC (computed by this engine, not quoted): The engine reads EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKET_RISK as UNAVAILABLE, because no target price resolved. Factor 15's central DCF of USD 0 is not a usable target, since the engine itself treats the DCF as not meaningful for this pre-profit company. The only return estimate in the dossier is Factor 7's scenario-weighted 12-month short return: +2.4% unstopped, or about +4.4% with a stop near $15. That figure is absolute, not excess over the market. Borrow cost is not deducted, and the borrow fee is UNAVAILABLE.

**It lacked**

- {"data": "ATEC and S&P 500 daily total returns over the 252 trading days to 2021-10-20: realised volatility of each and their correlation", "question": "Werde i (MISSING)
- {"data": "ATEC securities-lending borrow fee, utilisation and short interest as % of float, September-October 2021", "question": "Werde ich mit hoher Wahrschein (UNAVAILABLE)
- {"data": "ATEC listed option chain at 2021-10-20: 30-90 day implied volatility, including November-December 2021 calls struck $15-$18.34", "question": "Werde ic (UNAVAILABLE)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

This analysis has no legal information edge. Point 29 rests on the company's own filings and the engine's measurements, with no input from employees, distributors, hospitals or suppliers. The stock is no longer neglected: in ten months it went through three diligenced financings with specialist healthcare funds and five deal banks. The best information sits with an insider, Squadron, who is lender, warrant holder, PIPE lead and board member. The filings are detailed on management's own KPIs but leave out the items that decide the thesis: the terms of the pedicle-screw licences behind about 50% of sales, NuVasive's damages claim and lateral revenue. The guide arithmetic this work produced can be derived by anyone holding the public 8-Ks. The position therefore gets no conviction premium and stays at the small size the factors set. Two legally available routes to an edge remain open and unused: the NuVasive court docket before December 6, 2021, and independent channel checks. It is also unresolved whether consensus estimates already reflect the Q3 bracket.

**Evidence it rests on**

- P85: The holder base and the deal banks are now the best-informed parties in the stock. On the 10-K cover the non-affiliate market value was about $208.5M at June 30, 2020. The engine now measures a total market cap of $1.23B. The two bases differ (non-affiliate versus total), but even with the roughly 30% that the 10-K attributes to officers, directors and 5% holders removed, the float has grown about fourfold. Within ten months the stock went through four diligenced capital-markets processes. (1) A 13,142,855-share offering at $8.75, underwritten by Morgan Stanley and Cowen, in October 2020. (2) A $138.0M PIPE at $11.11 led by Squadron with named healthcare specialists, in December 2020. (3) A $316.25M convertible, in August 2021. (4) Capped-call hedges on that convertible written by Royal Bank of Canada, Deutsche Bank, JPMorgan, Goldman Sachs and Morgan Stanley. The 10-K's line that analysts 'may not provide research coverage' is boilerplate. The dossier holds no analyst count, and institutional ownership reads UNAVAILABLE.
- P86: The information gap runs against the outside analyst. Squadron holds six positions at once:
- lender under the term loan ($45.0M at June 30, 2021, LIBOR+8% with a 9% floor; the announced repayment from convertible proceeds is unconfirmed in the dossier);
- holder of 6,759,530 warrants struck at $2.17-$4.88;
- lead PIPE investor at $11.11, with a 9% repurchase put had the EOS offer failed by July 31, 2021;
- holder of 11,395,045 shares, about 11.7% of the 97.0M record-date shares;
- the 'strategic investor in a broad range of companies in the orthopedic space' its own release describes;
- through its president David Pelizzon, a seat on the board. Pelizzon also sits on the OrthoPediatrics board.
- P87: The filings say least about the items that decide the thesis.

(a) Polyaxial pedicle-screw systems are about 50% of net sales and rest on licences the licensor can terminate. The 10-K's exhibit index, under 'Agreements with Respect to Product Supply, Collaborations, Licenses', lists the Invibio PEEK supply agreement and the Globus supply agreement. It lists no pedicle-screw licence, and the filing names no licensor, royalty rate or termination trigger.

(b) In the NuVasive case, which goes to trial December 6, 2021, the company states the damages only as 'unspecified', has recorded no accrual, and does not break out lateral revenue. Interbody revenue of $42.4M combines all approaches.

(c) The company files with smaller-reporting-company scaled disclosure. Item 6 is omitted, and the proxy covers three named officers with no compensation discussion and analysis (CD&A).

The engine measured patent citations and clinical trials as UNAVAILABLE. The filing gives only counts: 162 issued U.S. patents, 40 pending, 148 foreign.
- P4: Every operating metric the growth thesis rests on is defined and reported by management:
- new-product share of U.S. revenue, 67% (37% in 2019);
- product categories per case, 1.9 (1.7);
- strategic-distributor share, 92% (88%);
- revenue per surgeon, +15%;
- more than 1,000 PTP procedures performed;
- a December 2020 employee survey in which over 98% would recommend the company.

None of these is audited. Factor 13 found only two outside voices in the dossier: a Duke surgeon quoted in a company-issued release, endorsing the acquired EOS technology rather than the implants, and NuVasive, a litigant contesting the lateral IP. The dossier holds nothing from employees, distributors (whose arrangements are mostly non-exclusive), hospitals or GPOs, or Invibio, the sole-source PEEK supplier.
- P5: The most information-bearing finding in this analysis is arithmetic on public 8-Ks. Factor 16 found the following. Against Q3 2020 U.S. revenue of $40.05M, the September 28 statement ('over 25%' year on year, 'down sequentially' from Q2 at about $55.8M organic) brackets Q3 U.S. spine revenue between about $50.1M and $55.8M. Keeping the ~$212M organic guide then requires a Q4 of roughly $57.5M to $62.4M, against Q4 2020's $43.1M. Factor 19 found the full-year guide was raised on August 3, the convertible priced on August 5, and the September release said nothing about the full-year guide. The stock is at $12.26, 11% below the $13.84 reference price at the convertible's pricing.

**Sources**

- 8-K filed 2020-12-17, EX-99.1
- 10-K filed 2021-03-05, Filing text

**It lacked**

- {"data": "Docket of NuVasive, Inc. v. Alphatec et al., S.D. Cal. Case No. 3:18-cv-00347 (PACER): NuVasive's damages expert report and claimed royalty, the list  (MISSING)
- {"data": "Sell-side coverage as of October 2021: number of covering analysts, consensus Q3 2021 and FY2021 revenue (e.g. I/B/E/S or FactSet), plus 13F instituti (MISSING)
- {"data": "Independent channel checks for Q3 2021: interviews with spine surgeons and strategic distributors, and hospital claims or procedure-volume data on lat (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

On the market-based proxy the engine provides, this short fits the book only as a small satellite position of about 1-2% of NAV and never at Homm's 5% core level. At that size it changes portfolio beta by only about -0.02. More than three-quarters of the variance it adds is idiosyncratic, and its event risk is front-loaded: the December 6, 2021 trial and change-of-control terms. That makes it a diversifier, but not a usable lever for setting the book's short quote to the macro view, which should be done with index futures or XHE. Its true category exposure is the shared growth and elective-volume factor plus crowded-short squeeze risk, so it should be capped together with similar shorts. Because no holdings, short-sleeve correlations, borrow or ADV data were supplied, its actual covariance with the book and its liquidity-based maximum size remain open.

**Evidence it rests on**

- P88: The engine measured a market beta of 1.17 against the market, not against a portfolio, because no holdings set was supplied. Factor 18's 252-day correlations to 2021-10-20 run from +0.08 to +0.22 for the seven peers (MDT, JNJ, SYK, ZBH, ABT, BSX, EW). XLV is +0.18 and the industry ETF XHE is +0.46, the highest of all, which still explains only 21% of the stock's variance. With VIX at 15.5, the systematic volatility is about 1.17 x 15.5% = 18%. The 52-week range of $8.27-$19.36 (ln ratio 0.85) implies, as a rough Brownian-range estimate, a total volatility of about 53% a year (0.85 / 1.6). On that estimate the market explains roughly 12% of the stock's variance. The 10-K calls its own share price 'likely to be highly volatile'.
- P89: On 2021-09-28 the company said the COVID resurgence had pressured spine procedure volumes through the last month of Q3 and guided to a sequential decline in U.S. spine revenue. Factor 7 identified the rate channel acting on the multiple as the main macro transmission into this stock. It set a 25% probability on a liquidity and reopening melt-up (stock about +30%) and 30% on a rate-driven correction (stock about -33%). Earlier steps measured an operating margin of -40.6%, free cash flow of -$69.5M and a P/S of 8.47x.
- P90: Homm sets core positions at no less than 5% of the portfolio and lower-conviction positions clearly below that. The earlier steps support only a small short, with a stop near $15 (+22.3% from $12.26) and a Factor 7 expected return of about +2.4% to +4.4%. The upside risks are gap events that can jump a stop: the NuVasive patent trial set for December 6, 2021; a change of control, under which the redeemable preferred must be redeemed for $29.9M at $9.00; Squadron holding 11,395,045 shares and a board seat (proxy); and officers, directors and 5% holders owning about 30% (10-K). A return to the 52-week high of $19.36 is a +57.9% move.
- P4: The August 2021 convertible ($316.25M at 54.5316 shares per $1,000) underlies about 17.25M shares, roughly 17.2% of the 100,117,176 shares outstanding at July 30, 2021. Make-whole terms can raise that to a maximum of 22,850,422 shares. Insiders and 5% holders hold about 30% (10-K), and the proxy puts officers and directors at 34.38%. Short interest, borrow fee and average daily volume are all UNAVAILABLE. The 10-K warns that holders may have difficulty selling because of trading volumes.

**Sources**

- 10-K filed 2021-03-05, Item 1A: Risk Factors
- 8-K filed 2021-09-28, EX-99.1

**It lacked**

- {"data": "The actual portfolio as of 2021-10-20: long and short holdings with their weights, gross and net exposure, the target short quote, and the minimum and (MISSING)
- {"data": "252-day daily return correlations of ATEC to 2021-10-20 with the names already in the short sleeve, and with GMED, NUVA and SPNE", "question": "Wie ve (MISSING)
- {"data": "ATEC short interest as a % of float, borrow fee and utilisation, and 30-day average daily volume for September-October 2021", "question": "Passt die n (UNAVAILABLE)
