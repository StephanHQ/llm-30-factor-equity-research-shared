# ENGINE -- Cameco Corporation (CCJ:XNYS), as of 2019-12-01

*The engine's analysis, from its run's own record (`reports/phase4/CCJ_2019-12-01/report_data.json`), laid out step by step like the Homm report beside it (`CCJ_homm.md`): his question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4/CCJ_2019-12-01/`, commit c902c55, COMPLETE, 73 min |
| Model calls | 31 (from the step cache: 59) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype COMMODITY_CYCLICAL; long candidate: True |
| Price, target, stop, CRV | USD 9.25; target 3.77 (DCF); stop 8.32; CRV -5.89 |
| Dominant catalyst (engine's hypothesis) | Release of the U.S. Nuclear Fuel Working Group recommendations. The group was created by the July 2019 Section 232 decision, which imposed no import quota, and its output was still outstanding as of 2019-12-01. Utilities have deferred term contracting while the policy is unresolved. A discrete, data |
| Kill factor (engine's hypothesis) | Failure of primary-supply discipline, combined with uranium prices breaking below the mid-$20s/lb spot range seen through 2019. That combination would show current results are not trough earnings. The 29.3x forward P/E would then be an expensive multiple on structurally impaired economics, and the - |
| The independent check on Factors 1-20 | {'PASSED': 2, 'FLAGGED': 12, 'RESOLVED': 6} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: PASSED

**Conclusion**

The economy is in a measured expansion with late-cycle features: CAPE 29.8x, a 10y-2y spread of only +0.17, falling new orders and sentiment, and tightening bank credit standards. In Homm's rotation table that phase would favour commodity sectors, but uranium demand is set by the reactor fleet and not by GDP, and the measured capital flows (commodity index -3.0%, NLR -6.7%) show no rotation into the sector. The industry's wind is therefore its own. In the near term it is a headwind: spot at about $25/lb is below the incentive price, spot buying lacks fundamental demand, and term contracting is still below consumption. A medium-term tailwind is building from supply cuts and reactor growth, but its timing depends on Kazatomprom's discipline and the NFWG trade outcome. Aggregate corporate margins and regional/global unemployment could not be assessed from the dossier.

**Evidence it rests on**

- P1: The measured phase is EXPANSION. Real GDP is growing 2.1% YoY, CPI 1.8%, US unemployment 3.5% (improving from 3.6% over 6m), VIX 12.6 and the real-time recession probability 2.8%. Several readings are late-cycle. Shiller CAPE is 29.8x against a trailing S&P P/E of 22.9x. Over 6m the 10y-2y spread narrowed from +0.25 to +0.17, new orders fell from 68,794 to 68,562, and UMCSENT dropped from 100.0 to 95.5 (current reading 96.8). Banks moved from net easing C&I standards (-2.8%, Jul-2019 survey) to net tightening (+5.4%, Oct-2019). Business inventories grow at a normal 3.7% YoY.
- P2: Financial conditions are loose: the Chicago Fed NFCI is -0.78, the Baa-10y spread is 2.11pp (2.26pp a year earlier), the Fed funds rate is 1.83% and M2 is growing 6.7% YoY. The 2018 filing records non-utility spot buying of uranium by financial vehicles. The Q2/Q3 2019 MD&A warns that this material will eventually return to the market.
- P3: The late-phase rotation into commodities that Homm's table would predict has not happened. The global commodity input index is -3.0% YoY and the nuclear/uranium ETF NLR returned -6.7% over 1 year. The IMF uranium price is $24.92/lb, and the reported spot price at end-Q3 2019 was $25.68/lb against a long-term price of $31.50/lb. At the leading producer, the uranium segment's 9M 2019 gross profit was CAD 17M on CAD 748M revenue (about 2%), against CAD 89M on CAD 1,014M (about 9%) in 9M 2018, on the same segment basis and period.
- P4: On the supply side, the filing estimates world mine production at about 135M lb in 2018, down from 152M lb in 2017. McArthur River/Key Lake (18M lb/yr at 100%) is suspended indefinitely. Kazatomprom is extending its 20% cut through 2021. The Q3 2019 MD&A reports that Ranger will close in January 2021, Cominak will close in March 2021, and nearly 80% of primary production is held by state-owned enterprises.
- P5: The industry's order book is still short of consumption. UxC long-term contracting was about 68M lb in 9M 2019 versus 58M lb in 9M 2018. Over five years, 396M lb were contracted against 831M lb consumed. Cumulative uncovered requirements are about 1.9bn lb to 2035. Roughly 50 reactors are under construction. Spot volumes stay largely discretionary because of high utility inventory levels. On trade policy, Section 232 ended on 12 July 2019 without new import restrictions, but the US Nuclear Fuel Working Group report was extended by 30 days beyond 10 October 2019, and the Russian Suspension Agreement expires in 2020.

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The measured phase is EXPANSION. Real GDP is growing 2.1% YoY, CPI 1.8%, US unemployment 3.5% (improving from 3.6% over 6m), VIX 12.6 and the real-time recession probability 2.8%. Several readings are late-cycle. Shiller CAPE is 29.8x against a trailing S&P P/E of 22.9x. Over 6m the 10y-2y spread narrowed from +0.25 to +0.17, new orders fell from 68,794 to 68,562, and UMCSENT dropped from 100.0 to 95.5 (current reading 96.8). Banks moved from net easing C&I standards (-2.8%, Jul-2019 survey) to net tightening (+5.4%, Oct-2019). Business inventories grow at a normal 3.7% YoY.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Aggregate corporate profit margins (e.g. FRED corporate profits after tax as % of GDP, or S&P 500 operating margin series) as of late 2019", "question (MISSING)
- {"data": "Unemployment rates for Canada, Kazakhstan and a global/OECD aggregate as of late 2019", "question": "Wie entwickelt sich die Arbeitslosenquote sowohl  (MISSING)
- {"data": "Monthly fund flows into uranium/nuclear ETFs (URA, NLR) and energy-sector ETFs over 2019", "question": "Bietet das aktuelle Marktumfeld Rückenwind ode (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The relevant market is about 166 Mlb of U3O8 a year, roughly $4-5B at 2018-2019 prices, sold to a few dozen utilities. Its demand is driven by reactor build in Asia and the Middle East and by decarbonization policy, not by consumer demographics. Demand already exceeds primary production of about 135 Mlb, but inventories, secondary supply and idle capacity still cover the gap. That keeps price (about $25 spot, $31.50 long-term, within a 2017-2019 long-term range of $29-33) below incentive levels. The market is in a destocking trough on top of a slow secular uptrend, not saturated. The engine's US population proxy (+0.59%, decelerating) reflects the stagnating US fleet but understates global demand. Three things remain open: the filing gives no market CAGR, and neither the inventory overhang nor the timing of conversion of the 1.9 billion lb uncovered requirement could be measured here.

**Evidence it rests on**

- P4: UxC data quoted in the filing put reactor consumption at more than 831 million lb U3O8 over the five years to 2018, about 166 Mlb a year. Long-term contracts locked up only 396 Mlb over the same period. The filing estimates 2018 world mine production at about 135 Mlb, down from 152 Mlb in 2017, so primary supply covered roughly 81% of annual consumption and left a gap of about 31 Mlb (~19%). Prices stayed weak regardless: the 2018 average spot price was $24.59/lb, the average long-term indicator fell from $31.92 (2017) to $30.38 (2018), and FRED/IMF still showed $24.92/lb in November 2019. In the filing's term-price table the long-term range ran from a $29.00 low (2018) to a $33.00 high (2017), and the indicator sat at $31.50-32.00 through 2019 quarter-ends. At those prices the addressable U3O8 market is roughly $4.1B a year at spot (166 Mlb x $24.59) and about $5.0B at the long-term price. Cameco produced about 9% of world supply (13 Mlb) in 2018.
- P5: Demand here is driven by reactor count and electricity use, not by consumer demographics. The filing cites eight new reactors entering commercial operation in 2018 and 50 under construction. The Q3 2019 MD&A adds four more start-ups in 2019 and about 50 still under construction. Chinese approvals for two new reactor complexes followed a pause of more than three years. The buyers are utilities: 33 customers hold the U3O8 commitments, and the five largest account for 56%. Income, age group and gender therefore have no direct bearing on this market. The engine's sector proxy, US population growth, reads +0.59% and is decelerating from 0.798 three years ago, against a 10-year mean of 0.773 and a 20-year mean of 0.874. That points the opposite way from the filing's global growth story.
- P6: UxC puts cumulative uncovered utility requirements at about 1.9 billion lb through 2035. Spread over the 17 years from 2019 to 2035, that is about 112 Mlb a year, roughly two-thirds of current annual consumption of about 166 Mlb. The filing states no market CAGR. The Q3 2019 MD&A cites the World Nuclear Association's 2019 report, which finds that primary production must at least double by 2040 under all demand scenarios. Management describes the long-term fundamentals as 'driven by increasing population, electricity demand and clean air concerns'.
- P4: Public acceptance of nuclear power is this market's cultural-preference and psychological variable. Germany had shut 8 of its 17 reactors by end-2018 and plans to close the rest by 2022. Japan had 54 reactors before Fukushima, 12% of global nuclear capacity; only nine were operating at end-2018, with 18 more in restart approval. The Q3 2019 MD&A reports that Kyushu expects to temporarily shut its operating Sendai units in 2020 to finish anti-terrorism retrofits. France plans to cut nuclear to 50% of its mix by 2035, which implies 14 closures. Against this, Taiwan's November 2018 referendum rejected the nuclear phase-out, and both the IEA (May 2019) and the IAEA (October 2019) described nuclear as necessary for climate goals.
- P5: The supply side is concentrated and increasingly state-controlled. Kazakhstan produced 42% of 2018 world output, and four countries produced more than 75%. Almost 90% of primary production comes from countries that consume little or no uranium. The 40-F (March 2019) put the state-owned share of primary production at 'nearly 70%'; the Q3 2019 MD&A raises it to 'Nearly 80%' as commercial producers kept cutting. Kazatomprom has extended its 20% production cut through 2021. The US declined Section 232 import restrictions in July 2019 but set up a Nuclear Fuel Working Group, whose report is still pending.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Global annual reactor uranium requirements and operable reactor count 2009-2019 with forecast to 2035 (WNA Nuclear Fuel Report reference scenario / IA (MISSING)
- {"data": "Total global uranium inventories (utility, government, financial players) and annual secondary supply volumes (UxC/TradeTech)", "question": "In welche (MISSING)
- {"data": "UxC annual long-term contracting volumes 2010-2019 versus annual consumption", "question": "Wie ist die aktuelle Lage der Branche?", "status": "MISSIN (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The central-bank backdrop is easing: the real liquidity composite reads +7.02pp and Fed funds are 1.83%. That money went to defensive sectors, not uranium. The only industry fund, NLR, had +0.0M of net flow in the quarter to 2019-09-30, ranked 8 of 12 and trailed SPY by 23pp, and it barely holds uranium producers in any case. On intermediation, financial vehicles and short producers, the company among them, are the new intermediaries in physical spot uranium. Spot trading is being disintermediated toward direct producer-utility term contracts, and the inventory held in funds is a reversible overhang. A sector re-rating is in prospect, with the conversion market as precedent and the term pipeline at its best since 2011. It is not confirmed by term prices (the TradeTech/UxC average at $31.50 and UxC's indicator flat at $32.00 through 2019) or by flows. The industry P/E is UNAVAILABLE and PE/VC activity is absent from the dossier, so the low-multiple leg of Homm's test and the private-capital question remain unanswered.

**Evidence it rests on**

- P7: Easy money is not reaching uranium. The real monetary-liquidity composite reads +7.02pp [LIQUIDITY_INFLOW]: M2 grew +6.66% YoY, the real policy rate fell 0.36pp, and Fed funds stood at 1.83%. The industry fund NLR, however, recorded a net flow of +0.0M USD in each of the three months of the quarter to 2019-09-30, on only 0.02bn of net assets. That quarter ended 62 days before the analysis date, and its N-PORT was filed 2019-11-21. NLR ranks 8 of 12 among the US sector ETFs. New money went to defensives: XLRE +10.8%, XLP +10.0% and XLU +4.0% of net assets. The energy ETF XLE lost the most, -12.1%. Over one year NLR returned -6.7% against +16.3% for SPY, a gap of -23.02pp. NLR is also a poor uranium gauge: only 0.7% of its net assets sit in uranium peers, against 4.27% in the company, and XLE holds 0.0% in them.
- P8: Intermediation ("Drängen sich Intermediäre in den Markt?"): new holders have entered the physical uranium market rather than the equities. In 2018, financial vehicles, including the Yellow Cake plc IPO, bought about 14.5M lb on the spot market. Producers bought over 11M lb in the spot market the same year, triple the 2017 volume. The company is one of those producer-buyers: its 2019 outlook calls for 21-23M lb of purchases against 9.0M lb of its own production, so it acts as an intermediary on its own contract book. The company also states the reverse risk: "And over time, as the financial players meet investment targets, we believe some of the material currently sequestered in these funds will make its way back into the market." In late March 2019 it reported motivated selling by such participants.
- P9: The spot market is being disintermediated and direct producer-utility contracting reintermediated. Spot volume in Q3 2019 was over 13M lb, down from 35M lb in Q3 2018, and the company calls most of the activity churn, "the same material changing hands many times." Long-term contracting in the first nine months of 2019 was about 68M lb, up from about 58M lb a year earlier. Over five years only 396M lb were locked up long-term while 831M lb were consumed, about 166M lb a year of consumption. Utilities are moving to bilateral, off-market talks with producers. The company states: "We have not seen the current level of prospective business in our pipeline since before 2011." Term prices have barely moved. The average of TradeTech's and UxC's long-term prices went from $31.00 (Dec 31, 2017) to $31.50 (Sep 30, 2019), after $32.00 at Dec 31, 2018 and Mar 31, 2019. UxC's own long-term indicator stood at $32.00 on September 30, 2019, the same level it showed at each 2019 outlook date (Jan 28, Mar 25, Jun 24).
- P4: Corporate transactions are divestitures and recapitalizations, not growth M&A, and state capital is absorbing the industry. Rio Tinto agreed to sell its entire 68.62% share of Rossing to China National Uranium Corporation. Paladin was recapitalized and put Langer-Heinrich on care and maintenance. Kazatomprom IPO'd and in Q3 2019 lifted its publicly traded share capital from 15% to 18.8%. The company swapped its Wheeler River interest for 24.6M Denison shares. The company states: "Nearly 80% of primary production is in the hands of state-owned enterprises, after taking into account the cuts to primary production that have occurred over the last several years." The dossier contains no PE or VC investment data for the industry.
- P5: A re-rating is in prospect, but Homm's two conditions are not yet met. The adjacent conversion market has already repriced after capacity exits. On the TradeTech/UxC average, spot UF6 (North America) rose from $5.80/kgU at Dec 31, 2017 to $20.25 at Sep 30, 2019, and long-term UF6 from $13.00 to $17.88. Uranium has not followed: on the same basis spot went from $23.75 to $25.68, and the IMF price reads $24.92/lb. This is despite real supply cuts: McArthur River's 18M lb/yr is idle, Kazatomprom has extended its 20% production cut through 2021, and Ranger and Cominak close in 2021. The company states: "Today s uranium prices are not high enough to incent new mine production and not high enough to keep some current mines in operation." The industry peer-median P/E is UNAVAILABLE.

**Sources**

- Yahoo Finance Sector ETF (NLR) -- DERIVED_METRIC (computed by this engine, not quoted): Easy money is not reaching uranium. The real monetary-liquidity composite reads +7.02pp [LIQUIDITY_INFLOW]: M2 grew +6.66% YoY, the real policy rate fell 0.36pp, and Fed funds stood at 1.83%. The industry fund NLR, however, recorded a net flow of +0.0M USD in each of the three months of the quarter to 2019-09-30, on only 0.02bn of net assets. That quarter ended 62 days before the analysis date, and its N-PORT was filed 2019-11-21. NLR ranks 8 of 12 among the US sector ETFs. New money went to defensives: XLRE +10.8%, XLP +10.0% and XLU +4.0% of net assets. The energy ETF XLE lost the most, -12.1%. Over one year NLR returned -6.7% against +16.3% for SPY, a gap of -23.02pp. NLR is also a poor uranium gauge: only 0.7% of its net assets sit in uranium peers, against 4.27% in the company, and XLE holds 0.0% in them.
- 40-F filed 2019-03-29, Filing text
- 6-K filed 2019-11-01, EX-99.2

**It lacked**

- {"data": "Peer-median trailing and forward P/E (and EV/EBITDA) of listed uranium producers and developers at 2019-12-01", "question": "Steht ein De- bzw. Re-Rat (UNAVAILABLE)
- {"data": "Quarterly net creations/redemptions of uranium-miner-specific vehicles (e.g. the Global X Uranium ETF N-PORT) and physical-uranium fund holdings for 2 (MISSING)
- {"data": "Private-equity and venture investment and M&A deal value in uranium mining and fuel cycle, 2017-2019", "question": "Wie entwickeln sich PE- und VC-Inv (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The measured macro correlations are weak (average |r| 0.126, net -0.013), and the comparison fund is about 95% non-uranium. The favourable expansion backdrop therefore gives this long essentially no tailwind (-0.008). The correlations that drive the industry are uranium-specific: reactor-driven term demand, supply curtailments and trade policy. USD/CAD is the most material macro-adjacent link. CPI escalators and low rates are minor positives, and the company's own rate channel has shrunk to a $150M swap since the Series D was retired. A correlation break is already under way. With McArthur River idle the company is a net buyer, and its sensitivity to a $5/lb rise in spot and term prices together moved from +C$29M adjusted net earnings in the February outlook to -C$4M for the remaining Q4. The NFWG outcome and the end-2020 expiry of the Russian quotas could also split US pricing from world pricing. Open questions remain: a direct macro regression on the uranium price or the company, the effect of a spot-only move, the unreconciled 25% vs 36% US share of volume, and whether rising term contracting will lift the long-term price.

**Evidence it rests on**

- P10: NLR, the comparison fund, holds 4.27% of its net assets in the company and 0.7% in two other uranium names. Roughly 95% of the fund behind these measurements is therefore not uranium mining. Over the trailing 60 months its correlations with all five FRED drivers are weak: GDP -0.213, M2 +0.029, CPI +0.141, sentiment +0.114, 10Y yield -0.135. Average |r| is 0.126 and the net signed average is -0.013. The regime is EXPANSION (favourability +0.60) and the thesis is LONG, so macro's measured contribution to the position is -0.008, which is effectively zero.
- P11: Industry demand is reactor fuel demand. Eight reactors began commercial operation in 2018 and 50 are under construction. UxC reports that the long-term market contracted only 396 million lbs over the last five years while 831 million lbs were consumed. It puts cumulative uncovered requirements at about 1.9 billion lbs to 2035. Over the same window the sector's GDP correlation was -0.213 (beta -0.712) and its sentiment correlation +0.114. US real GDP grew 2.1% YoY while spot uranium fell from a 2014 high of $39.50 to a 2018 low of $21.00. The IMF uranium price is now $24.92/lb.
- P12: CPI inflation is 1.8% YoY and the sector's CPI correlation is +0.141 (beta +0.490). The global commodity input index is down 3.0% YoY. The company targets 40% fixed-price and 60% market-related pricing in its long-term contracts, and fixed prices escalate over the contract term. Sales are mostly in USD and production costs mostly in CAD. USD/CAD moved from 1.36 at end-2018 to 1.32 at 2019-09-30. 63% of the 2019 net USD exposure is hedged at 1.26-1.28. The Q3 MD&A says a one-cent fall in the CAD adds about C$3M to 2019 adjusted net earnings.
- P4: The Fed funds rate is 1.83%, the 10Y Treasury yield 1.78% and the 10Y-2Y spread +0.17%. M2 is growing 6.7% YoY. The sector's correlation with the 10Y yield is -0.135 (beta -2.121) and with M2 +0.029. Financial players bought about 14.5 million lbs on the spot market in 2018, roughly 11% of estimated 2018 world mine production of 135 million lbs. The company's fixed-to-floating swaps covered $350M of the Series D and $150M of the Series E debentures. The Series D swaps terminated on September 2, 2019, and the $500M 5.67% Series D was retired that month, cutting long-term debt to about C$997M. Only the $150M Series E swap remains: it pays three-month CDOR plus an average 1.2% and receives 3.75%. It was carried as a C$3.9M derivative asset at 2019-09-30. Reclamation provisions are discounted at a risk-free rate, and provision adjustments flowed C$29M through IFRS earnings over the first nine months of 2019.
- P5: With McArthur River/Key Lake idle, the company plans 9.0 million lbs of 2019 production against 30-32 million lbs of deliveries and 21-23 million lbs of purchases. Its sensitivity tables assume the UxC spot price and the UxC long-term indicator both rise by $5/lb. On that basis the February 2019 outlook gave +C$102M revenue, +C$29M adjusted net earnings and +C$24M cash flow for 2019. The Q3 outlook, covering mainly the remaining fourth quarter, gives +C$9M revenue, -C$4M adjusted net earnings and -C$18M cash flow. The filings give no spot-only sensitivity. The US is the company's largest market by country, but the filings disagree on its share of 2018 sales volume. The AIF says approximately 36%, while the 6-K of July 13, 2019 says about 25% of total sales by volume, and neither explains the difference. The Section 232 review ended with no new restrictions, but the US Nuclear Fuel Working Group report is still pending. The quotas on Russian uranium imports into the US expire at the end of 2020. Almost 90% of primary production comes from countries that consume little or no uranium.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Monthly IMF uranium price (FRED PURANUSDM) and the company's monthly total returns, regressed on real GDP, M2, CPI, UMCSENT and DGS10 over 2014-12 to  (MISSING)
- {"data": "NLR holdings breakdown by sub-industry (nuclear utilities vs. equipment vs. uranium miners) from its N-PORT at 2019-09-30", "question": "Wie stark kor (MISSING)
- {"data": "Monthly UxC/TradeTech long-term uranium price and term contracting volumes for 2019, plus the company's sensitivity to a spot-only price move", "quest (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The market is richly valued, with a composite z of +1.359. The Q-ratio (z=+2.15) is at a genuine extreme and the CAPE (z=+1.88) is close to one. The Buffett ratio (+1.58) is elevated but not extreme, and Fed funds (z=-0.82) and the S&P dividend yield (z=-0.36) are within one standard deviation of their means. Under Homm's rule this reads as WEAK for the factor. At the industry level over the same fiscal years 2016-2018, peer median P/S roughly tripled from 2.09x to 6.32x, the top of its 3-year range. Over those years spot lows rose only about 17% ($18.00 to $21.00) and the term price fell (highs from $44 to $32), leaving the term price ($31.50 at September 2019) near the bottom of its 2016-2018 range. That gap has to close, through a term-price recovery or through multiple compression. Still open: the direction of the market gauges, the composition and longer history of the industry P/S band, and when reversion would bite. Absent a recession signal, it more plausibly shows up as low forward returns over 2-5 years than as an imminent drawdown.

**Evidence it rests on**

- P13: Two of the five market gauges sit at genuine extremes relative to their own historical means. The Q-ratio is 1.81x (z=+2.15), more than two standard deviations above its mean. The Shiller CAPE is 29.84x (z=+1.88), just short of +2 SD. The Buffett ratio is 153.21% (z=+1.58), elevated but further from the extreme. The other two gauges are within one standard deviation of their means: Fed funds at 1.83% (z=-0.82) and the S&P 500 dividend yield at 1.86% (z=-0.36 against its last 30 years). With the rate and yield z-scores sign-inverted, the signed composite is z=+1.359 (RICHLY_VALUED, 5 of 5 real inputs). The trailing S&P 500 P/E is 22.9x.
- P14: Policy rates are below their historical mean but not at an extreme: Fed funds 1.83% (z=-0.82), CPI 1.8% YoY, M2 +6.7% YoY, and a 10Y-2Y spread of only +0.17%. In the uranium industry a rate-sensitive buyer class has appeared. The company's filing reports that financial vehicles bought about 14.5 Mlb of spot uranium in 2018. Estimated world mine production that year was about 135 Mlb.
- P15: The industry's P/S is at the top of its own range, while the commodity price over the same fiscal years has barely moved and the term price has fallen. The uranium peer set's median P/S was 2.09x in fiscal 2016, 3.21x in 2017 and 6.32x in 2018, the 100th percentile of its 3-year range, which is roughly a tripling. The filing's price table for the same three years shows: spot lows of $18.00 (2016), $19.60 (2017) and $21.00 (2018), up about 17%; spot highs of $34.70, $24.50 and $29.10; term highs of $44.00, $33.00 and $32.00; term lows of $30.00, $30.00 and $29.00. The MD A puts the average annual spot price at $21.78 in 2017 and $24.59 in 2018, up 13%. After the band's last fiscal year, the term price stood at $31.50 at September 30, 2019 (Q3-2019 report), near the bottom of its 2016-2018 range of $29-$44. Spot stood at $25.68, mid-range within $18.00-$34.70. FRED/IMF gives $24.92/lb.
- P4: The filing shows the fundamentals behind a possible upward reversion of the commodity band. Estimated world mine production fell from 152 Mlb in 2017 to about 135 Mlb in 2018. UxC data cited in the filing show only 396 Mlb locked up under long-term contracts over five years, against more than 831 Mlb consumed in reactors over the same period. The spot price ended 2018 up almost 17% year on year but remains at roughly $25/lb.
- P5: No near-term trigger for market-wide mean reversion is visible. Real GDP growth is 2.1%, the recession probability is 2.8%, the VIX is 12.6, the 10Y-2Y spread is positive at +0.17%, and the global commodity input index is down 3.0% YoY. The industry ETF NLR is down 6.7% over one year, so the industry has already lagged while market multiples stretched.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): Two of the five market gauges sit at genuine extremes relative to their own historical means. The Q-ratio is 1.81x (z=+2.15), more than two standard deviations above its mean. The Shiller CAPE is 29.84x (z=+1.88), just short of +2 SD. The Buffett ratio is 153.21% (z=+1.58), elevated but further from the extreme. The other two gauges are within one standard deviation of their means: Fed funds at 1.83% (z=-0.82) and the S&P 500 dividend yield at 1.86% (z=-0.36 against its last 30 years). With the rate and yield z-scores sign-inverted, the signed composite is z=+1.359 (RICHLY_VALUED, 5 of 5 real inputs). The trailing S&P 500 P/E is 22.9x.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Monthly history of Shiller CAPE, Tobin's Q (Z.1 nonfinancial corporate equity / net worth) and the Buffett ratio for the 24 months to November 2019",  (MISSING)
- {"data": "Constituent list and 10+ year fiscal-year history of the uranium peer set's median P/S (e.g. Kazatomprom, NexGen, Denison, Energy Fuels, Uranium Energ (MISSING)
- {"data": "Long-run monthly UxC/TradeTech long-term uranium price indicator, 1990-2019, to place the $31.50 term price within its full historical band", "questio (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Uranium's core success factors are low-cost tier-one production that can outlast a sub-economic price, and utilities' eventual return to long-term contracting. In 2019 the supply side has positive momentum. In the industry category, curtailments (including the McArthur River/Key Lake suspension from early 2018 and Kazatomprom's cut) brought world output down from 152 Mlb in 2017 to ~135 Mlb in 2018, and further closures are scheduled (Ranger January 2021, Cominak March 2021). In the country category, Kazatomprom has extended its 20% cut through 2021. Contracting volume is turning up (68 vs 58 Mlb in 9M), but price remains in Homm's status-quo state, with spot ~US$25/lb and term flat at US$31.50, because US trade policy keeps US utilities on the sidelines. Section 232 was resolved without restrictions, but the NFWG report and the end-2020 expiry of the Russian Suspension Agreement remain open, which makes politics the decisive category for timing; currency is neutral and second-order. Three questions remain open: whether spot is truly 20% or more below industry cost (the cost curve is unavailable), what the NFWG recommends, and whether curtailed tier-one capacity restarts before the term price moves. That capacity includes McArthur River/Key Lake's 18 Mlb/yr on a 100% basis, of which the issuer's 69.805% share is about 12.6 Mlb. The favourable entry window runs from now through 2020, ahead of the contracting response, with confirmation expected within the 2020-2021 horizon.

**Evidence it rests on**

- P16: The engine measures the IMF global uranium price at US$24.92/lb (FRED PURANUSDM). The Q3 2019 MD&A puts the end-September spot price at US$25.68/lb and the long-term indicator at US$31.50/lb. The 40-F says current prices are too low to keep some existing mines running. World mine output fell to about 135 Mlb in 2018 from 152 Mlb in 2017. The 2019 filings record further supply exits: McArthur River/Key Lake (18 Mlb/yr, 100% basis) suspended for an indeterminate duration, Paladin's Langer-Heinrich on care and maintenance, Ranger to shut in January 2021 and Cominak in March 2021. Homm's 20%-below-cost test needs the industry-average cash cost, and that reads UNAVAILABLE here. The only cost points in the dossier belong to one producer: Cigar Lake life-of-mine CAD 15.91/lb and Inkai CAD 8.65/lb, both 100% basis.
- P17: UxC data cited in the 40-F show only 396 Mlb placed under long-term contract over five years, against more than 831 Mlb consumed in reactors. Cumulative uncovered requirements are about 1.9 bn lb to 2035. Term contracting in 9M 2019 was about 68 Mlb, against about 58 Mlb in 9M 2018 (+17%); full-year 2018 was about 89.9 Mlb. The term indicator nonetheless stayed at US$31.50 at 30 Sep 2019, against US$32.00 at end-2018. About 50 reactors are under construction, and 4 entered commercial operation in 2019. Producers bought more than 11 Mlb on the spot market in 2018, triple the 2017 volume, and financial players bought about 14.5 Mlb. The uranium ETF NLR returned -6.7% over the year.
- P18: The US runs the world's largest reactor fleet and is the issuer's largest customer country. The issuer's two disclosures of the US share of 2018 sales volume differ: the 40-F AIF says about 36% of sales by volume went to US-based customers, while the July 2019 Section 232 release says about 25% of total sales by volume. The dossier does not reconcile the two bases.
US trade and policy developments in 2019:
- 12 Jul 2019: the Section 232 finding said imports pose no national-security threat and imposed no new restrictions.
- A Nuclear Fuel Working Group (NFWG) was set up. Its report, due 10 Oct 2019, was extended by 30 days, and its outcome is not in the dossier.
- The Russian Suspension Agreement, which caps Russian imports at 20% of US demand, expires at end-2020.
- 14 Aug 2019: the US sanctioned CGN and three subsidiaries.
- DOE excess-uranium sales were suspended through FY2019 (about 3 Mlb).
The Q3 MD&A attributes weak spot demand primarily to purchasing decisions deferred because of market-access and trade-policy uncertainty. The engine measures the NRC at 34 binding rules versus 18 in the prior year (+88.9%). The rule titles available do not show whether that tightens or eases conditions for the US fleet, so its direction is undetermined. Government is divided, and the next election is on 3 Nov 2020.
- P4: Kazakhstan supplied 42% of 2018 world mine production, against 14% for Canada, 12% for Australia and 8% for Namibia. According to the Q3 MD&A, nearly 80% of primary production is now controlled by state-owned enterprises. Kazatomprom has extended its 20% cut from planned volumes across all its assets through 2021, after targeting about 56 Mlb for 2018 (about 8% below 2017). In Q3 2019 it raised its free float from 15% to 18.8%, and at its IPO it stated a shift to market-centric operation. President Nazarbayev resigned on 20 Mar 2019 and a snap election was called for 9 Jun 2019. Inkai, the issuer's 40% joint venture, produced 6.0 Mlb (100% basis) in 9M 2019.
- P5: The engine measures the BIS broad effective CAD index (NBCABIS) at 84.55 in Oct 2019 against 85.10 in Oct 2018, -0.65%. Against the US dollar, the currency uranium is priced in, the CAD moved from 1.36 per USD at 31 Dec 2018 to 1.33 at 31 Mar, 1.31 at 30 Jun and 1.32 at 30 Sep 2019, slightly stronger over the year to date. The issuer's Q3 sensitivity shows a one-cent weaker CAD adding about $6M of revenue and $3M of adjusted net earnings over the rest of 2019. Its hedge book covered about 63% of 2019 net exposure at the start of the year.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "UxC or TradeTech 2019 global uranium production cost curve: industry-average and marginal all-in cash cost per lb U3O8", "question": "Industrie / Bran (UNAVAILABLE)
- {"data": "Text of the US Nuclear Fuel Working Group report to the President (deadline extended ~30 days from 10 Oct 2019) and the US Commerce position on renewi (MISSING)
- {"data": "Kazatomprom 2020 production guidance (100% basis) against its subsoil-use-contract volumes", "question": "Land: does Kazakhstan's supply discipline ho (MISSING)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The market indicators show a calm tape with monetary support (VIX 12.6, recession probability 2.8%) but a stretched valuation (CAPE 29.8x, 10Y-2Y +0.17%), so crash risk is low and the risk of a 10-20% correction is material. Uranium is defensive in demand and supply-cyclical in price. At a beta of 0.79 the stock carries about 79% of a market move, roughly -16 percentage points of a 20% drop. Its larger risk is the uranium price, now $24.92/lb, about 28% above the 2016 floor of $18, with upside capped by idle capacity that can restart quickly. A conservative 25/55/20 scenario weighting gives an expected return of about +3.9% with weighted asymmetry of roughly 1.4:1, so the top-down setup favours the long, but only thinly. Still unresolved are the stock's realised drawdown behaviour in past corrections, its options-implied risk, and the outcome of the pending NFWG trade-policy report.

**Evidence it rests on**

- P19: On 2019-12-01 the macro tape is calm but expensive. CBOE VIX is 12.6 (LOW_DANGER), the engine's recession probability is 2.8%, real GDP is growing 2.1% YoY, M2 is up 6.7% YoY and Fed Funds sits at 1.83%. Against that, the Shiller CAPE is 29.8x, the S&P 500 trailing P/E is 22.9x and the 10Y-2Y spread is only +0.17%.
- P20: On the offensive-or-defensive question: the industry sells to baseload nuclear utilities under long-term contracts, not on an exchange. The filing says 'Uranium is not traded in meaningful quantities on a commodity exchange.' The measured point-in-time beta is 0.79 (MARKET_NEUTRAL_STANCE), and the uranium industry ETF NLR returned -6.7% over the past year.
- P21: The IMF/FRED uranium price (PURANUSDM) is $24.92/lb. The filing's price history shows spot lows of $18.00 in 2016, $19.60 in 2017 and $21.00 in 2018, against a 2014 high of $39.50. The term indicator was $31.50 at end-Q3 2019. The filing says the price is below incentive levels: 'Today s uranium prices are not high enough to incent new mine production and not high enough to keep some current mines in operation.'
- P4: The industry's price tailwind does not reach this company's near-term earnings in a straight line. With McArthur River/Key Lake on care and maintenance, the Q3 2019 outlook has 9.0M lbs of own production against 21-23M lbs of purchases and 30-32M lbs of deliveries. Purchases from all sources (JV Inkai, NUKEM, long-term contracts and spot) therefore cover roughly 70% of deliveries. In Q1 the company said that 'About 60% of these volumes are expected to come from the spot market.' That figure referred to the then-guided 19-21M lbs. Applied to 21-23M lbs it would be about 12.6-13.8M lbs, roughly 40-45% of deliveries, which is less than half. Per the Q3 sensitivity, a +$5/lb price move changes adjusted net earnings by -$4M and cash flow by -$18M. The filing states: 'In the fourth quarter, our adjusted net earnings and cash flow is expected to move in the opposite direction from price.'
- P5: Drawdown inputs. The stock trades at $9.25 against a 52-week range of $8.03-$13.04. A 20% market correction at beta 0.79 implies about -16%. The industry also carries a tail risk unrelated to the market, which the filing records: 'The effect of the 2011 accident at the Fukushima-Daiichi nuclear power plant on the uranium market has had a material and adverse effect on our earnings, cash flows, financial condition, results of operations and prospects.' Trade policy is unresolved. 36% of 2018 volume was sold to US customers, and the deadline for the US Nuclear Fuel Working Group report was extended by 30 days from 2019-10-10.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): On 2019-12-01 the macro tape is calm but expensive. CBOE VIX is 12.6 (LOW_DANGER), the engine's recession probability is 2.8%, real GDP is growing 2.1% YoY, M2 is up 6.7% YoY and Fed Funds sits at 1.83%. Against that, the Shiller CAPE is 29.8x, the S&P 500 trailing P/E is 22.9x and the 10Y-2Y spread is only +0.17%.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Daily price history for CCJ, NLR and the S&P 500 over 2010-2019, to measure the stock's realised maximum drawdown and downside beta in past correction (MISSING)
- {"data": "Options implied volatility and short interest (% of float) for CCJ as of 2019-12-01", "question": "Wie interpretiere ich die Marktindikatoren?", "stat (UNAVAILABLE)
- {"data": "Content of the US Nuclear Fuel Working Group report to the President (deadline extended 30 days past 2019-10-10) and the status of the Russian Suspens (MISSING)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The macro cycle is easing and virtuous, and the broad cost terms point to relief over the coming year: PPIACO -2.98%, ECI +2.76% (mild against a CPI-escalated fixed-price book), and a negligible financing term. For this company those terms are not decisive. Its main input is spot-priced purchased uranium plus fixed care-and-maintenance costs. That combination cut the uranium segment margin to 2.3% in 9M 2019 from 8.7% in 9M 2018, and the segment ran gross losses in Q1 and Q3 2019, so the squeeze is already present rather than a risk ahead. A weak CAD is the strongest helpful macro effect, with the hedge band bottom at C$1.26, while falling rates raise reclamation provisions. At industry level the trend is neutral-to-vicious until supply discipline by state producers lifts the term price above its 2019 US$31.5-32 band. Several questions remain open: Canadian wage pressure, the share of zombie firms, reagent and energy input prices, and the conflicting 36% versus 25% US sales share. The note 17 split of revenue by contract type, which the engine marked unavailable, is in the filing and has been used.

**Evidence it rests on**

- P22: For this company the dominant input is purchased uranium, not the broad commodity basket the engine weighted at 86%. In the first nine months of 2019 the uranium segment bought 14.6M lbs at C$35.58/lb (US$26.67) and produced 6.3M lbs at C$31.38/lb (Q3 2019 MD&A). Purchases were about 70% of the 20.9M lbs supplied and roughly C$520M of the C$614.3M in segment cash operating costs. The 2019 outlook calls for 21-23M lbs of purchases. On the same IFRS segment basis, uranium gross margin fell from 8.7% in 9M 2018 (C$88.6M on C$1,014.3M) to 2.3% in 9M 2019 (C$17.2M on C$747.7M). Over that period the average realized price fell from C$45.08 to C$42.72/lb, and unit cost of sales rose from C$41.14 to C$41.74/lb. The 9M 2019 spread is therefore C$0.98/lb, and two of the three 2019 quarters already show unit cost above realized price. In Q1 2019 unit cost was C$43.44 against a realized C$42.80, a segment gross loss of about C$3.1M. In Q3 2019 it was C$41.42 against C$40.91, a gross loss of about C$3.1M. Only Q2 (C$40.78 against C$44.31) was positive. Over the same span PPIACO fell 2.98%, and the IMF uranium price stood at US$24.92/lb.
- P23: Most remaining costs are fixed and do not respond to the macro cost terms. The company guides C$130M-C$160M of 2019 care-and-maintenance costs for the idled McArthur River/Key Lake, Rabbit Lake and US ISR operations. That equals 8-10% of the C$1,650M-C$1,800M original 2019 revenue outlook. The McArthur River/Key Lake suspension alone is guided at C$7M-C$9M a month. Consolidated gross margin is 14.1%, against a 10-year median of 19.1%. In 2018, wages and salaries were C$305.4M and total employee benefit expense was C$395.2M, about 19% of C$2,091.7M revenue. That share is well above the 11% labour weight in the engine's composite, although part of the expense is capitalized.
- P24: Labour is the largest cost in fuel services, and its contracts pass on only consumer-price inflation. The filing states that labour was about 52% of fuel services operating costs in 2018. Contrary to the engine's CONTRACT_MIX = UNAVAILABLE, note 17 of the 2018 financial statements discloses revenue by contract type. Fuel services revenue was C$293.4M fixed-price against C$20.6M market-related, or 93% fixed. Consolidated revenue was C$954.2M fixed (46%) against C$1,137.4M market-related (54%), and uranium revenue was 34% fixed. Fixed-price contracts escalate by a consumer price index. US CPI is +1.77% YoY while ECI wage costs are +2.76% YoY. On the same segment basis, fuel services gross margin nonetheless rose from 17.6% in 9M 2018 to 20.0% in 9M 2019. Over the same period the North American UF6 spot conversion price rose from US$13.08 to US$20.25/kgU and the long-term price from US$15.75 to US$17.88.
- P4: Currency is the strongest macro channel, and it works in the company's favour. Sales are in US dollars and costs are mostly in Canadian dollars. The rate was US$1 = C$1.32 at 30 Sep 2019 and C$1.36 at end-2018. Compared with 9M 2018, the foreign-exchange effect on realized uranium prices added C$27M to 9M 2019 gross profit. However, US$420M of 2019 exposure (a 63% hedge ratio) is locked at an effective C$1.26-1.28, and the company guides a C$5M-C$15M loss on derivatives (ANE basis) for 2019. The Q3 sensitivity shows that a CAD one cent weaker adds about C$3M to remaining-2019 adjusted earnings.
- P5: Relief on interest cost from easing is small, and falling rates raise decommissioning liabilities. The financing term is only -0.11pp. The company retired its C$500M 5.67% Series D debenture in September 2019, and quarterly interest on long-term debt fell from C$18.3M to C$15.6M. Reclamation provisions are discounted at a current pre-tax risk-free rate. Undiscounted decommissioning costs are C$1.16B, against a C$1.05B provision at end-2018. In 9M 2019, changes in estimates and discount rates added C$144.0M to capitalized provisions and C$29.3M to expense for the impaired Rabbit Lake and US sites (Q3 2019 interim note 8). Over the same period the 10-year Treasury yield fell to 1.78%.
- P6: The macro cycle is easing and benign: Fed funds 1.83%, CPI +1.77%, M2 +6.66%, VIX 12.6, recession probability 2.8%. The uranium industry's own cycle is vicious and policy-driven. State-owned enterprises hold nearly 70% of primary production according to the 2018 MD&A, and nearly 80% after recent cuts according to the Q3 2019 MD&A. The company describes industry supply as staying in the market longer than economics justify. Kazatomprom has extended a 20% production cut through 2021. At 30 Sep 2019 the spot price was US$25.68/lb against a long-term price of US$31.50. The long-term price held in a narrow US$31.5-32.0 band over 2019, with quarter-end readings of US$32.00, 32.00, 31.50 and 31.50 from Dec 2018 to Sep 2019, and 2019 contracting is still below consumption. Section 232 ended in July 2019 with no new import restrictions, and the US Nuclear Fuel Working Group report is pending. The filings disagree on how large the US exposure is. The AIF states that about 36% of 2018 sales by volume went to US-based customers. The July 2019 news release says the US accounted for about 25% of total 2018 sales by volume. Both name the US as the largest customer country, and the dossier gives no basis to reconcile the two figures.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Statistics Canada average hourly earnings for mining and manufacturing (Saskatchewan and Ontario), and the wage-escalation terms of the 2019 Port Hope (MISSING)
- {"data": "Share of listed non-financial firms with interest coverage below 1 for three consecutive years (BIS/OECD zombie-firm measure) for the US and Canada",  (MISSING)
- {"data": "Bank of Canada overnight rate and USD/CAD forward curve, plus delivered prices for sulfuric acid, propane, zirconium and anhydrous hydrogen fluoride", (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Government involvement in uranium is extreme and currently runs net positive for the industry, in supply rather than in subsidy. State-owned enterprises control about 70-80% of primary output. Kazakhstan's subsoil code reserves mining to a state national company, shutting out private entry in about 42% of world supply. Its 20% curtailment through 2021, together with the DOE's suspended stockpile sales, withholds supply from a weak market.

The negatives are equally state-driven:
- Saskatchewan levies take about 24% of pre-royalty cash flow at McArthur River and about 22% of each incremental dollar of price.
- The CRA dispute ties up CAD 781M.
- The US Nuclear Fuel Working Group's recommendations, past their extended deadline but unpublished in the dossier, and the 2020 expiry of the Russian Suspension Agreement remain open policy events.

The evidence does not answer Canada's and Kazakhstan's own debt and government spending ratios, nor how strongly the state shapes the population. The rates evidence shows no US crowding out. Kazakhstan's 2018 Tax Code would lower the uranium tax burden only if the authorities accept the company's reading that uranium is a 'solid mineral'; the dossier shows no tax rises for social programmes.

**Evidence it rests on**

- P25: The state is the dominant producer in this industry. Cameco's 2018 AIF states that nearly 70% of primary uranium production is held by state-owned enterprises. Its Q3 2019 MD&A (6-K filed 2019-11-01) raises that to 'Nearly 80%'. Kazakhstan produced 42% of the estimated 135M lb 2018 world output. Its state-majority national company Kazatomprom announced it will extend its current production limits (20% below planned volumes) across all its assets through 2021. The AIF also notes Kazatomprom's stated intent, at its IPO, to become a 'market-centric operator, as opposed to a production-led operator'.
- P26: In the largest producing country the state holds a legal monopoly over who may mine uranium. Kazakhstan's 2018 subsoil code grants uranium deposits for mining only to a uranium national company controlled by the state. Any transfer may go only to subsidiaries more than 50% owned by that company. All uranium deposits are declared strategic, with state pre-emptive and consent rights, and the national-security exception is 'applied broadly'. Cameco's Inkai stake was cut from 60% to 40% on 1 January 2018. Its partner is majority state-owned, and Cameco buys its share at the spot price less 5% under a Kazakh government pricing resolution.

On the fiscal side, the 2018 Tax Code kept the mineral extraction tax at 18.5% and corporate tax at 20%. It also abolished the excess profits tax for solid-mineral contracts. The company believes that abolition covers uranium, but the filing adds: 'However, there is a risk that the tax authorities may hold the opposite view.'
- P27: US trade policy and US government stockpiles both act directly on the market.
- **Exposure:** The AIF reports about 36% of Cameco's 2018 sales by volume went to US customers. Its July 2019 Section 232 press release says 'about 25%'. The two bases are not stated and cannot be reconciled from the dossier.
- **Section 232:** On 12 July 2019 the President found that uranium imports are not a national security threat and imposed no quota or tariff. He set up a Nuclear Fuel Working Group. Its report was due 10 October 2019, and the 30-day extension moved the deadline to about 9 November 2019. The dossier contains no record of the report's findings or publication.
- **Russian Suspension Agreement:** Its quotas of 20% of US reactor demand expire at end-2020.
- **DOE stockpile:** The DOE holds about 100M lb U3O8-equivalent of excess inventory. It suspended sales in March 2018, removing about 1.6M lb, and legislation extends the suspension through FY2019, removing about 3M lb.
- P4: In Canada the state takes a large and price-escalating share of uranium economics through three levies:
- a basic royalty of 5% of gross sales less a 0.75% resource credit;
- a profit royalty of 10%, rising to 15% on profit above $23.29/kg U3O8;
- a resource surcharge of 3% of sales.

In the McArthur River technical report's economic table (Cameco share, constant 2018 CAD, 2019-2042), the three levies total CAD 2,582.5M (655.1 + 462.4 + 1,465.0). That is 16.8% of CAD 15,413.2M sales revenue, or 24.2% of CAD 10,675.4M pre-royalty, pre-tax cash flow, before any income tax.

Separately, the federal tax authority (CRA) has reassessed Cameco for 2003-2012. Cameco reports CAD 562M in cash taxes and transfer-pricing penalties plus CAD 219M in interest and instalment penalties already paid or secured. It estimates a total of CAD 970M-1,070M in cash taxes and transfer-pricing penalties if CRA reassesses all years through 2018.
- P5: US fiscal and monetary measures:
- US debt-to-GDP is 98.6% (World Bank).
- The federal deficit widened to -1,018.4bn USD (-4.7% of GDP) over the 12 months to October 2019, from -816.3bn a year earlier and -3.8% of GDP in FY2018.
- Government spending is 22.2% of GDP.
- The 10-year Treasury yields 1.78%, the Fed Funds rate is 1.83% and the 10Y-2Y spread is +0.17%.

On the demand side, the support comes from states rather than Washington. The filing records zero-emission incentives for existing reactors in Illinois, New York, New Jersey and Connecticut. The Q3 MD&A adds Ohio for Perry and Davis-Besse, with Pennsylvania pending. Abroad, state policy cuts both ways:
- France plans to reduce nuclear to 50% of its electricity mix by 2035, shutting 14 reactors.
- South Korea cancelled four new units.
- China approved new Hualong One builds, and India targets nine reactors by 2025.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Canada and Kazakhstan general government gross debt (% of GDP) and general government expenditure (% of GDP), World Bank / IMF WEO, 2018-2019", "quest (MISSING)
- {"data": "Kazakhstan state budget revenue from uranium (mineral extraction tax plus Samruk-Kazyna dividends from Kazatomprom), Kazatomprom's post-IPO dividend p (MISSING)
- {"data": "Text of the US Nuclear Fuel Working Group recommendations to the President (extended deadline about 9 November 2019; no publication recorded in the do (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

For uranium, the ideological climate is a long-dated tailwind but a current headwind.
- Climate bodies such as the IPCC and UNECE now name nuclear as necessary. The engine's policy composite is nonetheless flat to falling (-0.38% YoY, carbon price unavailable). Uranium sits near 25 USD/lb spot and 31.50-32.00 USD/lb long-term, against a 44 USD/lb reserve price.
- The industry still carries a negative image: NGO opposition, the history of the Western Australia mining ban, and the post-Fukushima phase-outs. That image hurts the industry regionally (Germany, France, Belgium, Switzerland, South Korea), not globally, because Asia and the Middle East keep building. The filings say the post-2011 demand gap has already been filled. The phase-outs act through uncertainty about future fleets and delayed long-term contracting. The low price itself reflects supply overhang and surplus spot disposal.
- Two further ideologies move the market. Trade nationalism (Section 232, the Working Group, Russian quotas, state-owned supply) is the larger near-term driver. Theme buying of physical uranium lifts spot prices, which hurts Cameco in the near term while it is a net buyer.

The evidence cannot answer how economically efficient the leading governments are. Nothing in the dossier measures Canadian or Kazakh government efficiency, and the 22.2% government-spending-to-GDP figure does not speak to it. Whether any ESG framework actively excludes nuclear also cannot be verified from the dossier.

**Evidence it rests on**

- P28: The 40-F records that the IPCC special report called nuclear a necessary part of the global climate response, and that the UNECE put nuclear on its annual conference agenda for the first time. The engine's measured policy signals show none of that support being paid for yet:
- The green-subsidy proxy (FRED TLPWRCONS, power construction spending) is -0.38% YoY.
- The carbon-price proxy (KRBN) is UNAVAILABLE.
- The IMF uranium price (PURANUSDM) is 24.92 USD/lb.

At 30 Sep 2019, the Q3 2019 MD&A puts the long-term price, averaged across TradeTech and UxC, at 31.50 USD/lb, and the UxC long-term indicator alone at 32.00 USD/lb. The filing estimates reserves at 44 USD/lb.
- P29: The turns against nuclear policy are concentrated in particular regions:
- Germany had shut 8 of its 17 reactors by end-2018, with the rest due to close by 2022.
- France plans to cut nuclear to 50% of its energy mix by 2035, with the eventual shutdown of 14 reactors.
- South Korea retired one reactor early and cancelled four planned units.
- Belgium and Switzerland have announced phase-outs.

Growth is elsewhere:
- 50 reactors are under construction worldwide.
- 8 reactors entered commercial operation in 2018, 6 of them in China, although Chinese construction starts have slowed.
- Japan has 9 reactors operating and 18 more in the restart process.
- India has 9 reactors under construction.
- The UAE, Belarus, Bangladesh, Turkey and Saudi Arabia are building or planning reactors.

The filings do not describe a present demand shortfall:
- The 40-F says annual consumption has returned to pre-2011 levels.
- The Q3 2019 MD&A says the demand gap left by post-2011 shut-downs has been filled, and attributes weak long-term contracting to 'uncertainty regarding the future of some reactor fleets and complacency due to low uranium prices'.
- The Q2 2019 release says the uranium price 'reflects surplus disposal in the spot market'.
- The 40-F says only 396M lbs were locked up in long-term contracts over five years, against 831M lbs consumed.

Cameco's 2018 uranium revenue of CAD 1,684.1M split: Americas CAD 695.7M (41%), Asia CAD 713.3M (42%), Europe CAD 275.1M (16%).
- P30: The filing documents organised opposition to the industry:
- Some NGOs oppose nuclear energy and resource development outright.
- Fukushima triggered phase-out announcements in Germany, Switzerland and Belgium.
- Western Australia banned uranium mining from 2002 to 2008.

Cameco's undeveloped Yeelirrie (128.1M lbs measured and indicated) and Kintyre (53.5M lbs indicated, Cameco share) deposits are in Western Australia, and no work is planned at either in 2019. The industry ETF NLR returned -6.7% over the past year.
- P4: US policy pulls in two directions.

Support and supply-side measures:
- Illinois, New York, New Jersey and Connecticut enacted incentives to keep existing nuclear plants running. The Q3 2019 MD&A adds Ohio.
- DOE suspended its excess uranium sales through fiscal 2019, about 3M lbs of secondary supply.
- The Russian Suspension Agreement quotas expire at end-2020.

Trade nationalism:
- A Section 232 petition sought to reserve 25% of the US market for domestic uranium and a Buy-American policy. On 12 July 2019 the President imposed no new import restrictions and created a Nuclear Fuel Working Group, whose report deadline was extended by 30 days.
- Q3 2019 spot volume was just over 13M lbs, against 35M lbs in Q3 2018.
- State-owned enterprises hold nearly 70% of primary production according to the 40-F, and nearly 80% according to the Q3 2019 MD&A.

The US took about 36% of Cameco's 2018 sales by volume according to the 40-F. A July 2019 release says about 25%.
- P5: Buying driven by investment themes entered the physical market in 2018. Financial players bought about 14.5M lbs of spot uranium, including through the Yellow Cake plc IPO, and producers bought over 11M lbs.

Cameco's 2019 outlook has it purchasing 21-23M lbs against 9.0M lbs of its own production. Its Q3 2019 sensitivity table shows what a USD 5/lb rise in spot and term prices would do to 2019 results:
- revenue: up CAD 9M;
- adjusted net earnings: down CAD 4M;
- cash flow: down CAD 18M.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Carbon-price series as of 2019-12-01 (KraneShares KRBN proxy, or the EU ETS allowance price directly)", "question": "Führt (zukünftig geplante) ESG-Pr (UNAVAILABLE)
- {"data": "Text and recommendations of the US Nuclear Fuel Working Group report to the President (due late 2019, deadline extended 30 days)", "question": "Gibt e (MISSING)
- {"data": "Region-level schedule of reactor retirements versus additions and uncovered uranium requirements 2020-2030 (WNA 2019 Nuclear Fuel Report regional tabl (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the measured multiples the stock screens cheap against peers (P/S -64%, P/B -55%). The dossier names neither the peer set nor peer margins, so the discount cannot be put down either to mispricing or to who the peers are. P/S is in any case a weak signal: the FY2018 revenue behind the 2.27x carried a 14.1% gross margin and was lifted by a one-off inventory drawdown of about 11.9 Mlb. P/E is meaningless, because FY2018 earnings are full of one-offs and 9M 2019 is a loss. Against its own history, P/B of 0.97x sits about 15% below its 5-year median and in the lowest quartile of its 52-week band. About a fifth of book is a deferred tax asset that management judges probable of realization. Canadian pre-tax earnings turning to CAD +64.1M in 9M 2019 are consistent with that judgment, so the discount reads as a modest positive to be monitored, not a value trap on present evidence. The engine's EV omits CAD 391M of short-term investments, and its 7.7x P/FCF reflects the 2018 inventory release; on a trailing-twelve-month basis P/FCF is about 20x. Still open: the peer constituents, peer P/E, EV/EBITDA, EV/gross profit, EV/lb and P/NAV, and the company's own P/S and EV/EBITDA history. Without them the peer and industry-specific comparisons cannot be completed.

**Evidence it rests on**

- P31: P/E cannot be used here. The engine's trailing P/E of 29.27x rests on FY2018 net earnings attributable of CAD 166.3M (USD 128.4M). That year included several items that will not recur: the CAD 61M reversal of the CRA tax provision, a CAD 48.6M gain on the JV Inkai restructuring, CAD 25.0M from the sale of exploration interests (CAD 17.2M of it the Wheeler River gain) and CAD 6.2M from a contract restructuring. The current run-rate is a loss. Net loss attributable for 9M 2019 is CAD -54.4M (adjusted -53M), and that loss already includes the CAD 52.8M TEPCO arbitration award. Trailing twelve months to Q3 2019 is Q4-2018 CAD 160M plus 9M-2019 CAD -54.4M, about CAD 106M. Against a CAD market cap of about 4.83B (USD 3.66B at the 1.32 rate stated in the Q3 MD&A), that is a P/E of about 46x. The feed's forward P/E of 29.3x is identical to the trailing figure, and no 2019 result supports it. The own 5-year P/E median of 30.57x comes from a band that includes loss years: 2016 CAD -62M and 2017 CAD -205M. The peer P/E is UNAVAILABLE.
- P32: P/S is 2.27x against a peer median of 6.32x, a 64.1% discount. Both figures are on a fiscal-2018 basis: the company's USD 1.62B is FY2018 revenue of CAD 2,091.7M. EV/Sales, which the engine did not measure against peers, is 2.62x (USD 4.24B / USD 1.62B).

FY2018 revenue base:
- The uranium segment sold 35.1 Mlb. Against that it produced 9.2 Mlb and bought 14.0 Mlb in the year, so about 11.9 Mlb came out of inventory. Product inventories fell 51%, from CAD 950M to CAD 468M.
- FY2018 gross margins: uranium segment 15.9% (CAD 268M on CAD 1,684M), fuel services 18.7%, consolidated 14.1%.
- On the same FY2018 gross profit (USD 228.4M), EV/gross profit is about 18.6x.

Peers: the dossier does not list the peer set's constituents. Factor 3 identifies them only as the companies Yahoo files under 'Uranium'. No peer gross margin or EV/gross profit is measured.

Separately, and on a later period: the uranium segment's gross margin in 9M 2019 was 2.3% (CAD 17.2M on CAD 747.7M). Trailing revenue to Q3 2019 is about CAD 1,820M (Q4-2018 CAD 831.3M + 9M-2019 CAD 988.5M), which gives a P/S of about 2.65x on the CAD 4.83B market cap. That figure is not on the same basis as the FY2018 peer median and cannot be compared with it.
- P33: Of the measured classic multiples, P/B is the most meaningful for an asset-heavy producer with depressed earnings. At 0.97x it is 55.1% below the peer median of 2.16x and 14.9% below the company's own 5-year median of 1.14x. Holding current book per share fixed, the 52-week price range (USD 8.03-13.04) corresponds to a P/B of about 0.84x-1.37x, and the current reading sits about 24% of the way up that range.

Quality of the book, Homm's '(immaterieller) K/B':
- At YE2018, equity attributable was CAD 4,993M. It includes a net deferred tax asset (DTA) of CAD 1,006M and intangibles of CAD 65.6M. Separately, CAD 303M is receivable in the CRA dispute.
- Excluding the DTA and intangibles leaves about CAD 3,922M, a P/B of about 1.23x on the CAD 4.83B market cap. That figure is not on the same basis as the 1.14x historical median, which uses reported book.

Management's position on the DTA:
- Management judges realization of the DTA probable on its projections of future taxable income.
- It has already left CAD 433M of deferred tax assets unrecognized, CAD 270M of it on tax losses.
- Canadian pre-tax earnings were CAD -257.3M in FY2018 and CAD +64.1M in 9M 2019.
- The company expects more income to be earned in Canada as the intercompany purchase and sale arrangements expire. These arrangements predate the 2017 consolidation of marketing in Canada.
- P4: The engine's EV and FCF figures distort the cash-flow multiples in opposite directions.
(a) EV of USD 4.24B uses YE2018 debt of USD 1.10B less only cash and equivalents of USD 521.5M (CAD 711.5M). It omits CAD 391.0M of short-term investments. YE2018 net debt including those investments was CAD 393M, about USD 288M, giving an EV of about USD 3.95B. On the same FY2018 EBITDA of about USD 307M (CAD 70.2M operating earnings + CAD 328.0M D&A), EV/EBITDA is then about 12.8x, not 13.78x. By Q3 2019 net debt had fallen to CAD 133M after the Series D was retired.
(b) P/FCF, which Homm asks for and the engine did not measure, is 7.7x on FY2018 FCF of USD 472.7M (CAD 612M). That FCF came from the 2018 inventory drawdown. Trailing twelve months to Q3 2019, FCF is about CAD 245M: Q4-2018 CAD 47M (OCF CAD 57.4M less capex CAD 10.0M) plus 9M-2019 CAD 197M (OCF CAD 252.8M less capex CAD 55.4M). That gives P/FCF of about 20x. The 3.68 FCF-to-net-income ratio is equally flattered by the drawdown.
- P5: Industry-specific multiples can be computed for the company but not compared with peers.
- EV per pound of attributable P&P reserves (467.1 Mlb): about USD 8.5/lb on the corrected EV of USD 3.95B (USD 9.1/lb on the engine's EV). Adding exclusive M&I resources (422.8 Mlb) gives about USD 4.4/lb.
- P/NAV is only partly visible. McArthur River's pre-tax NPV8 (company share, from January 1, 2019) is CAD 2.97B with a 2020 restart, CAD 2.76B with a 2021 restart, CAD 2.01B with a 2025 restart and CAD 1.21B with a 2030 restart. That analysis assumes a realized price of CAD 56.39/lb.
- JV Inkai's after-tax NPV12 is CAD 2.2B at 100%, about CAD 0.88B at the company's 40%.
- Cigar Lake (88.3 Mlb attributable) and fuel services have no disclosed NPV.
- The reserves themselves were estimated at USD 44/lb, against USD 24.92/lb spot (IMF) today.
Peer EV/lb and P/NAV are not in the dossier.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Constituent list of the uranium peer set at 2019-12-01, with each peer's EV per lb of attributable P&P reserves and P/NAV (e.g. Kazatomprom, NexGen, D (MISSING)
- {"data": "Peer median trailing P/E, EV/EBITDA, EV/Sales, EV/gross profit, gross margin and P/FCF for the same peer set at 2019-12-01, on a fiscal-2018 basis", " (UNAVAILABLE)
- {"data": "The company's own 5-10 year history of P/S, EV/EBITDA and EV/lb of reserves (fiscal 2009-2018 and quarterly 2019)", "question": "Wo befinden sich die  (UNAVAILABLE)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

At this trough Cameco destroys value on an accounting basis.
- The measured ROIC is 3.4% against a 7.1% WACC. Removing the FY2018 one-offs leaves about 1.2-1.7%.
- Trailing twelve months to Q3 2019 give about 2.7%, or about 1.5% without the TEPCO award and the Wheeler River gain. That is positive but well below the cost of capital, and the nine months of 2019 alone are loss-making.

The CAPITAL_PRESERVATION status on CFROI (9.3%) holds only in harvest mode:
- Capex is 17% of D&A.
- FY2018 cash flow included a CAD 183M working-capital release.
- Operating cash flow before working capital fell 20% in 9M 2019.
- The real cash-flow yield is about 5-8%, against a headline 12.9%.

Capital discipline is sound: no dilution, the dividend cut to CAD 0.08 (about 0.66% yield), and net debt down to CAD 133M. Against that, operating earnings cover interest less than 1x, and CAD 1.22B of closure provisions plus the CRA exposure sit outside the 0.30 D/E.

Of about CAD 482M written off in 2016-2017, only about CAD 119M (NUKEM, UFP patents) is diworsification. The rest was mining investment, including the tier-one Key Lake calciner, that low prices made uneconomic.

On Homm's three horizons the company destroys value over the trade horizon, preserves it in the medium term and could create it in the long term. Creation depends on a term price near USD 45, the assumption behind McArthur River's 11.6% pre-tax IRR and close to the USD 44 reserve price behind Inkai's 27.1%, so it remains an option, not a finding.

Still open: the CFROI construction, the multi-year ROIC history and the path of the term price.

**Evidence it rests on**

- P34: The engine measures ROIC at 3.4% against a WACC of 7.1%, a spread of -3.7%.

Reproducing the 3.4% (FY2018):
- Numerator: net earnings attributable of CAD 166.3M plus after-tax interest on long-term debt of CAD 53.4M (CAD 73.0M x (1 - 0.269)).
- Denominator: equity of CAD 4,993.6M plus debt of CAD 1,495.7M.
- Result: 3.39%.

FY2018 one-offs:
- The year includes four items that will not recur: the CAD 61M reversal of the CRA tax provision, a CAD 48.6M gain on the JV Inkai restructuring, CAD 25.0M from the sale of exploration interests and CAD 6.2M from a contract restructuring.
- Pre-tax earnings were only CAD 39.9M, and the year closed with a CAD 126.3M tax recovery.
- Removing the first two items gives an ROIC of about 1.7%. Removing all four gives about 1.2%. Both are before any tax effect on those items.

Trailing twelve months to Q3 2019:
- Net earnings attributable are about CAD +106M: Q4 2018 CAD 160M plus 9M 2019 CAD -54.4M.
- After-tax interest is about CAD 51.6M: Q4 2018 CAD 18.1M plus 9M 2019 CAD 52.6M, i.e. CAD 70.6M x 0.731.
- September 2019 capital is CAD 5,900.6M: equity CAD 4,904.0M plus debt CAD 996.6M.
- Trailing ROIC is about 2.7%. That is positive, but well below WACC.
- The figure still contains the CAD 52.8M pre-tax TEPCO award and the CAD 17.2M Q4 2018 Wheeler River gain. Without them it is about 1.5%, before tax effects.
- Only the nine months of 2019 on their own are loss-making.

The P/B is 0.97x against an FY2018 ROE of about 3.3% and a cost of equity of 8.09%.
- P35: The engine measures CFROI at 9.3% against a WACC of 7.1% and labels the company CAPITAL_PRESERVATION.

FY2018 operating cash flow:
- The engine's USD 515.4M equals the reported CAD 667.5M.
- That figure includes CAD 183.1M from the 'other operating items' line. The line holds working-capital changes, with inventory alone releasing CAD 241.5M, less reclamation payments.
- Before that line, operating cash flow was CAD 484.4M, about CAD 25M less than 2017.

Investment:
- Capex was CAD 55.4M against D&A of CAD 328.0M, or 17% of D&A.
- The 2019 capex outlook is CAD 95M.

9M 2019:
- Before 'other operating items', operating cash flow fell to CAD 181.2M from CAD 227.4M in 9M 2018, a drop of 20%.
- The 9M 2019 figure still includes the CAD 52.8M TEPCO award. The Q3 cash-flow statement adjusts only the CAD 8.1M FX gain out of other income, so the award stays in operating cash flow.

Cash-flow yield on market cap:
- Headline FY2018 FCF of USD 472.7M gives 12.9%.
- Trailing-twelve-month reported FCF to Q3 2019 is about CAD 245M (USD ~186M), a yield of about 5.1%.
- Trailing-twelve-month FCF before 'other operating items' is about CAD 373M, a yield of about 7.7%.
- P36: Balance-sheet quality against Homm's three tests.

Debt-to-equity:
- 0.30 (YE2018 debt CAD 1,495.7M against equity CAD 4,993.6M).

Cash/debt:
- The engine's 0.48 leaves out CAD 391.0M of short-term investments.
- Including them, cash/debt was 0.74 at YE2018.
- After the CAD 500M 5.67% Series D was retired in September 2019, it was 0.87 (CAD 864.4M against CAD 996.6M), leaving net debt of CAD 133M.

Interest coverage:
- FY2018 earnings from operations of CAD 70.2M covered interest on long-term debt of CAD 73.0M only 0.96x.
- In 9M 2019 there was an operating loss of CAD -78.1M against CAD 52.6M of interest, so coverage was negative.
- FY2018 EBITDA coverage was about 5.5x (CAD 398.2M against CAD 73.0M).
- The remaining notes (CAD 400M at 3.75%, CAD 100M at 5.09%, CAD 500M at 4.19%) carry about CAD 41M of annual coupon.

Debt-like items outside the D/E:
- Decommissioning and waste provisions were CAD 1,063.4M at YE2018. They rose to CAD 1,224.8M by 30 September 2019 after CAD 144.0M was capitalized for changes in estimates and discount rates.
- Including the provisions, D/E is about 0.51 at YE2018 and 0.45 at September 2019.

CRA dispute:
- CAD 562M of cash taxes and transfer pricing penalties has been paid or secured.
- If CRA keeps reassessing, the requirement on that same basis rises to CAD 970M-1,070M, i.e. a further CAD 410M-510M.
- Related interest and instalment penalties come on top: CAD 221M paid or secured so far, for a CAD 783M total to date.

Credit rating:
- S&P cut the company to BBB- in March 2019.
- P4: No capital raises: common shares outstanding were 395,792,522 at the start of 2017 and 395,792,732 at YE2018. Option exercises added only 210 shares in 2017 and 5,000 in 2019.

Dividend:
- CAD 0.40 per share in 2016 and 2017, cut by 80% to CAD 0.08 from 2018.
- The 2019 dividend of CAD 0.08 was declared on 1 November 2019, payable 13 December.
- The engine's dividend yield reads UNAVAILABLE. At USD 9.25, roughly CAD 12.2 at the 1.32 rate in the Q3 MD&A, the yield is about 0.66%.
- The annual cost, about CAD 31.7M, is about 13% of trailing-twelve-month reported FCF of about CAD 245M.

Deleveraging:
- In 2019 debt fell by CAD 500M, paid from cash.
- The JV Inkai loan was repaid in full (USD 42.2M received in Q3 2019).
- P5: Diversification versus core projects.

Write-downs in 2016-2017 total about CAD 482M, in three groups:
- CAD 308M on tier-two uranium mines that the filing lists outside the tier-one portfolio: Rabbit Lake CAD 124M (2016) and the US ISR assets CAD 184M (2017).
- CAD 118.6M on non-mining diversification: NUKEM goodwill CAD 111.4M (all of it, 2017) and UFP patents CAD 7.2M (2017). The NUKEM-related Other segment still showed a gross loss of CAD -31.0M (-33.1%) in FY2018.
- CAD 55.3M inside the tier-one core: the Key Lake calciner, a capacity project written off in 2017 when the McArthur River/Key Lake suspension was announced.

The core's project returns rest on reserve-price economics, not on today's price:
- JV Inkai has a 27.1% after-tax IRR (payback reached in 2015). Reserves are reported at an average uranium price of USD 44/lb, and Inkai's cash-flow table implies revenue per pound rising from about CAD 40 in 2019 to about CAD 65 in 2022.
- McArthur River has an 11.6% pre-tax IRR on all capital invested and an NPV8 of CAD 2.97B. It assumes an average realized price of CAD 56.39/lb (about USD 45) for 2020-2042.
- Spot today is USD 24.92 (IMF), and the long-term price indicator is USD 31.50.

Trough-period evidence for Inkai comes only from its own accounts: net earnings of CAD 56.0M (100% basis) in 9M 2019 on net assets of CAD 455.2M, an annualized book return of about 16%. That is measured on depreciated book after payback, not on invested capital.

A rough like-for-like hurdle: grossing the 8.09% cost of equity up at 26.9% gives a pre-tax WACC of about 9.7%. McArthur's 11.6% clears it by only about 1.9pp, and only at the assumed price.

Cyclicality:
- Reported net earnings ran CAD -62M (2016), -205M (2017), +166M (2018) and -54M (9M 2019).
- The 10-year median operating margin is -5.8%, against 3.4% now.

Growth:
- Revenue fell from CAD 2,431M to 2,157M and then 2,092M. The 2019 outlook is CAD 1,770-1,920M.
- Realized price fell from USD 37.01 in 2018 to USD 32.05 in 9M 2019.
- The company's sensitivity table puts 2020-2023 realized prices at USD 27-30/lb with spot at USD 20, and USD 40-41 with spot at USD 40.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "The engine's CFROI construction for CCJ at 2019-12-01: the gross cash flow definition (reported operating cash flow vs. before working-capital changes (MISSING)
- {"data": "Ten-year history (FY2009-FY2018) of the company's ROIC, CFROI, invested capital, capex and D&A from its 40-F filings", "question": "Ist die Wertschöpf (MISSING)
- {"data": "Consensus forward long-term uranium price path 2020-2025 (UxC/TradeTech long-term price indicator forecasts) and the industry cost curve", "question": (MISSING)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The evidence shows a durable cost moat in uranium, built on tier-one grades at 100 times the world average, life-of-mine costs of C$9-16/lb and entry barriers of 7-10 years, and a real oligopoly position in conversion, where the company holds 25% of capacity as one of five primary converters; it does not show pricing power in uranium. Buyers are concentrated (the top five hold 56% of commitments), the product is fungible, state-owned rivals and idle capacity cap the price, the above-market realized price is contract lag that the company's own sensitivity table shows fading, and enforcement against TEPCO recovered about 6% of the claim. On Homm's tally the company stands out on entry barriers and, in conversion, on supplier concentration, and otherwise competes on equal terms; its cost advantage sits idle while about 70% of supply is purchased (about 60% of it on the spot market, Inkai's pounds at spot less 5%), leaving gross margin at 14.1% against a 19.1% median and ROIC at 3.4% against a 7.1% WACC, and even conversion has not yet repriced, its realized price having fallen in 9M 2019 on lower UF6 sale prices. Brand and network effects do not apply, first-mover status is plain incumbency, and Homm's competitive verification could not be done, because the dossier gives only management's account plus the UxC/TradeTech prices it cites, which show the term price flat at US$31.50 while management calls its contracting pipeline the best since 2011.

**Evidence it rests on**

- P37: The company's one structural moat is its cost position. Ore grades are 6.91% U3O8 at McArthur River (273.6 Mlb, company share) and 14.48% at Cigar Lake (88.3 Mlb), and the filing puts both at 100 times the world average. Life-of-mine operating costs are:
- McArthur River/Key Lake: C$14.97/lb (March 2019 technical report, joint-venture basis)
- Cigar Lake: C$15.91/lb (100% basis)
- Inkai: C$8.65/lb (100% basis)

Spot is US$24.92/lb (FRED PURANUSDM), about C$33 at 1.32. The company's own 9M 2019 purchase cost was C$35.58/lb. In 9M 2019 it bought 14.6 Mlb, about 70% of the 20.9 Mlb it supplied. The Q1 2019 MD&A expected about 60% of 2019 purchase volumes to come from the spot market. Applied to the 9M volumes, that guided share is roughly 42% of supply. The remaining purchases come from long-term purchase contracts, JV Inkai (bought at spot less 5%) and NUKEM's excess inventory.

The cost gap does not reach returns:
- Consolidated GAAP gross margin is 14.14%, against a 10-year median of 19.1%.
- Operating margin is 3.36%, so only 23.8% of gross margin converts.
- ROIC is 3.4%, against a WACC of 7.1%.

The technical report's C$2.97B pre-tax NPV assumes an average realized price of C$56.39/lb. The 9M 2019 realized price was C$42.72.
- P38: Buyers are concentrated and the product is fungible:
- The five largest customers hold 56% of U3O8 commitments and 61% of UF6 conversion commitments.
- One customer accounted for C$205M, 10% of 2018 uranium and conversion revenue.
- Commitments were over 125 Mlb with 33 customers at end-2018, and about 150 Mlb after Q1 2019 contracting.

The realized price sat well above the market:
- 2018: US$37.01/lb against an average spot of US$24.59 (+51%).
- 9M 2019: US$32.05 against US$25.83 (+24%).

The Q3 2019 sensitivity table shows 2021 realized prices of US$27 at a US$20 spot and US$40 at a US$40 spot.

TEPCO gave notice of termination in January 2017, alleging force majeure. That removed about 9.3 Mlb through 2028, worth about C$1.3B. The company claimed about US$700M; the July 2019 award was US$40.3M plus about US$5M of costs and interest.
- P39: Industry structure and supply:
- Concentration: Kazakhstan mined 42% of the ~135 Mlb produced in 2018, four producers about 55%, and state-owned enterprises nearly 70% (about 80% after cuts, per the Q3 2019 MD&A).
- The company's share: 9% (13 Mlb), although it describes its capacity as among the world's largest.
- Rivals are also partners: Orano holds 30.195% of McArthur River and 37.1% of Cigar Lake and operates the McClean Lake mill; Kazatomprom holds 60% of Inkai.
- Entry barriers: production takes 7-10 years to bring on; non-resident ownership of Canadian uranium properties has a basic 49% cap; the Kazakh subsoil code grants uranium deposits only to a state national company.
- Idle and substitute supply: the filing cites plenty of idle tier-one and tier-two capacity. Outside the producers sit a DOE excess inventory of about 100 Mlb and financial players, who bought about 14.5 Mlb in 2018.
- P4: Fuel services is the company's oligopoly segment. The company controls about 25% of world primary UF6 conversion capacity and is one of five primary commercial converters. Port Hope is the only conversion facility in Canada, and Blind River is the world's largest commercial refinery.

North American UF6 prices from end-2017 to 30 Sep 2019:
- spot: US$5.80/kgU to US$20.25;
- long-term: US$13.00 to US$17.88.

Segment gross margin:
- 2018: 18.7%, against 15.9% for uranium;
- 9M 2019: about 20% (C$44M on C$219M), against 2.3% for uranium.
The segment is guided at 38% of 2019 gross profit.

The realized price nonetheless fell from C$29.25 to C$27.46/kgU between 9M 2018 and 9M 2019. The Q3 2019 MD&A attributes the decline mainly to decreased prices on the sale of UF6. The segment's revenue is almost all fixed-price: C$205.0M of C$218.5M in 9M 2019 (about 94%) and about 93% in 2018. The filing says fixed-price fuel services contracts reflect the market at the time the contract is accepted.
- P5: The company is now a large buyer of its own product and depends on a third-party mill. In 9M 2019 it bought 14.6 Mlb against 6.3 Mlb produced, at a cash cost of C$35.58/lb, and it guides 21-23 Mlb of purchases for 2019. Inkai pounds are bought at spot less 5% under a Kazakh government pricing resolution.

Cigar Lake is its only controlled producing mine (9 Mlb company share in 2019). Its ore is milled only at Orano's McClean Lake mill, under the JEB toll-milling agreement. The mill's union contract expired on 31 May 2019. After a tentative agreement was rejected, the parties applied for conciliation on 15 October 2019. Sixty days of conciliation plus a 21-day cooling-off period put the earliest legal work stoppage around early January 2020, unless the period is extended.

The company has more than one supplier of anhydrous hydrofluoric acid (AHF), but in some cases relies on a single contractor for reagents.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "UxC or TradeTech 2019 global uranium production cost curve and producer-level market shares (all-in cash cost per lb and 2019 output by producer)", "q (MISSING)
- {"data": "EIA 2019 Uranium Marketing Annual Report (prices paid by US reactor owners by contract type and origin) plus Kazatomprom and Orano 2019 annual reports (MISSING)
- {"data": "Schedule of the company's long-term sales portfolio by delivery year: volumes under fixed-price, floor and ceiling terms and their price levels, for u (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company has earnings-growth potential, but as an option rather than a trend. It is far from its operational limit: McArthur River/Key Lake, Rabbit Lake and the US ISR operations are idle and together carry C$130-160M of 2019 care and maintenance. McArthur River/Key Lake's own share is about C$72M in the technical report's Year 0, and its restart has been deferred until prices justify it. With spot flat, the contract book takes realized prices to about US$31 by 2021-2022, which is inside the current unit cost. Base-case three-year EPS growth from FY2018's C$0.42 is therefore negative and the PEG is not meaningful. The 0.80 trailing IFRS PEG comes from a weak 2015 base and FY2018 one-offs. Earnings have not grown in bad years: adjusted earnings fell from C$344M to C$59M over 2015-2017. Fuel services, Inkai and the Series D retirement grew, but they are too small to carry EPS. A PEG near 1 needs about 29.3% a year (C$0.91 by FY2021), which takes both a restart and a spot price well above US$40, a highly speculative case. Consensus forward EPS, the delivery-year contract schedule and FY2019 actuals are not available.

**Evidence it rests on**

- P40: The engine has no trailing growth figure, but the 40-F's earnings reconciliation supplies the inputs for one. Net earnings attributable were C$65M (2015), C$-62M (2016), C$-205M (2017) and C$166.3M (2018). The share count barely moved: 395,792,522 at the start of 2017, 395,792,732 at YE2018 and 395,797,732 in October 2019; the filing does not state the 2015 count. On the same IFRS basis as the 29.3x P/E, EPS growth over 2015-2018 is (166.3/65)^(1/3)-1 = +36.8% a year, which gives a trailing PEG of 29.3/36.8 = 0.80. On the company's adjusted basis (C$344M in 2015, C$211M in 2018) the same period shows -15.0% a year. FY2018 IFRS earnings include about C$141M of gains that will not recur: the C$61M CRA provision reversal, C$48.6M from the JV Inkai restructuring, C$25.0M from exploration sales and C$6.2M from a contract restructuring. About 11.9 Mlb of 2018 sales came out of inventory (35.1 Mlb sold against 9.2 Mlb produced and 14.0 Mlb bought). Adjusted EPS for 9M 2019 is C$-0.13, and that figure includes the TEPCO award. The award is C$52.8M pre-tax, or C$0.13/share, and the filing does not state its tax effect. If it bore tax at the 26.9% statutory rate it would be about C$38.6M after tax (C$0.10/share), and 9M 2019 adjusted EPS without it would be about C$-0.23. That figure is an estimate on a stated tax assumption, not a reported number. The Q3 2019 outlook (uranium revenue C$1,340-1,430M on 30-32 Mlb at a unit cost of C$39.50-41.50, with uranium 62% of gross profit) implies consolidated 2019 gross profit of about C$210M at the midpoints. That is down about 29% from C$296M in 2018.
- P41: This is Homm's warning case: revenue up while margins fall. In 2018 uranium revenue rose 7% (C$1,574M to C$1,684M) while uranium gross profit fell 32% (C$395M to C$268M). The segment margin went from 25% to 16% as unit cost of sales rose 15% to C$40.33/lb. Behind that, supply shifted from own production (2018 cash cost C$15.31/lb) to purchases (14.0 Mlb at C$36.01/lb), and C$212.5M of care-and-maintenance cost was added. In 9M 2019 uranium revenue fell 26% and gross profit fell 81% (C$89M to C$17M), leaving a margin of 2.3% against 8.7%. Purchases of 14.6 Mlb were more than twice the 6.3 Mlb produced.
- P42: Uranium sales commitments average about 20 Mlb a year in the February 2019 portfolio and 22 Mlb by Q3, with 2019-2020 heavier than 2021-2023. The Q3 sensitivity table gives 2021-2023 realized prices of US$27-28/lb at a US$20 spot and US$40-41 at a US$40 spot. Interpolating at the Q3 spot of US$25.68 gives about US$32.8 for 2020, US$30.7 for 2021-2022 and US$31.7 for 2023. The 2019 outlook is about US$33.9 (C$44.70 at 1.32). US$30.7 is about C$40.5, which sits inside the 2019 unit-cost guidance of C$39.50-41.50. The contracts signed in 2019 also reduced upside leverage. Between the February and Q3 tables, the 2021 realized price at a US$100 spot fell from 70 to 65 and at US$140 from 80 to 73, and the 2023 price at US$140 fell from 84 to 72. The US$20 floor row did not change.
- P4: In volume terms the company is far from its operational limit. McArthur River/Key Lake is licensed for 25 Mlb a year and planned at 18 Mlb (about 12.6 Mlb company share), but it is idle, as are Rabbit Lake and the US ISR operations. Only Cigar Lake (9 Mlb company share) is running. In the AIF economic analysis, the company's share of costs in Year 2, the first full year, is C$291.9M: operating C$171.1M, capital C$36.7M, and royalties plus surcharge C$84.1M, on 12.508 Mlb. That is about C$23.3/lb all-in cash at a realized price of about C$45.75. The 9M 2019 purchase cash cost was C$35.58/lb. The company's Year 0 care-and-maintenance cash outlay at McArthur River/Key Lake is C$71.9M (operating plus capital). A restart needs at least 9 months of preparation. On margins, the engine puts the 3.4% operating margin at the top of its 3-year range, but 9M 2019 earnings from operations were C$-78.1M on revenue of C$988.5M (-7.9%), already below that range's -5.9% low.
- P5: Earnings did not grow through the bad years: adjusted net earnings fell from C$344M (2015) to C$143M (2016) and C$59M (2017). Some parts did grow in the trough. Fuel services gross profit in 9M 2019 was C$43.8M against C$34.1M (+29%), on volume up 21% and unit cost down 9%, while the realized price fell 6% to C$27.46/kgU. North American UF6 moved from US$5.80 spot and US$13.00 term (YE2017) to US$20.25 spot and US$17.88 term (September 2019). JV Inkai equity earnings in 9M 2019 were C$26.4M against C$6.1M. Retiring the C$500M 5.67% Series D removes about C$28M a year of coupon. On capacity, fuel services plans 12-13M kgU in 2019 against licences of 12.5M kgU UF6 plus 2.8M kgU UO2 at Port Hope. Kazatomprom's 20% cut through 2021 keeps Inkai near 8.3 Mlb against its 10.4 Mlb right; that the cut applies to Inkai is an inference. There is no buyback lever: the share count is flat and 8.72M options are outstanding.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Analyst consensus FY2019-FY2022 EPS estimates for CCJ (I/B/E/S or FactSet) as of 2019-12-01", "question": "Welche PEG-Ratio (mit Wachstum über 3 Jahre (MISSING)
- {"data": "Delivery-year schedule of uranium and UF6 sales commitments for 2020-2023 (volumes, fixed versus market-related shares, floor and ceiling levels) with (MISSING)
- {"data": "Cameco FY2019 annual results and 2020 outlook (due 7 February 2020): FY2019 IFRS and adjusted EPS, the tax effect of the TEPCO award, and any McArthur (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Both the measured DCF (USD 3.77) and the corrected central case (USD 4.85) put intrinsic value at roughly 40-52% of the USD 9.25 price, an implied equity of about USD 1.5-1.9B against a USD 3.66B market cap. The central case assumes McArthur River produces from 2024 at a 12% normalized margin, and it brings reclamation and Inkai onto the balance sheet; on that construction economic EV is about USD 4.14B against a central DCF EV of USD 2.40B. The sum of the parts shows no margin of safety either. On the company's own recovery price decks, McArthur after tax (C$2.2-3.0bn) plus Inkai (about C$0.88bn) covers only about 63-80% of market cap before reclamation, net debt and overhead, and the transaction record (resource-stage sales, an undisclosed Kintyre price, the NUKEM goodwill impairment) gives no reserve-stage comparator. The price requires roughly a 2021 restart and about 19% margins on USD 2.1B of revenue, while the status quo is worth under USD 1. Still open: values for Cigar Lake and fuel services, McArthur's tax pools, the timing of decommissioning spend, the CRA appeal (+USD 0.56/share if won, far more at risk if lost) and a historical calibration of the normalized margin.

**Evidence it rests on**

- P43: The engine's measured DCF gives USD 3.77 against a USD 9.25 price (-59.2%). It extrapolates FY2018 as follows:
- the 3.4% operating margin is held for ten years and in perpetuity;
- D&A runs at 15.7% of revenue against capex at 2.6%;
- capex is raised to 15.7% only in the terminal year.
So 87% of its USD 1,779m EV is the 10-year PV of FCFF (USD 1,541m) and only USD 238m is terminal value. In effect it values a ten-year run-off of depreciation.

FY2018 was not a normal year. Operating earnings of C$70.2M on C$2,091.7M of revenue carried C$212.5M of care and maintenance on the idle McArthur River/Key Lake, Rabbit Lake and US ISR operations, including C$32.1M of severance. The year also had a 51% inventory drawdown.

2019 is running below 2018:
- 9M loss from operations: C$78.1M on C$988.5M of revenue;
- full-year revenue guidance: C$1,770-1,920M, about -12%;
- capex guidance: C$95M, about 5% of revenue rather than 2.6%;
- 9M D&A: C$169.8M.
- P44: McArthur River decides the valuation: a 69.805% share and 273.6 Mlb of reserves. Its technical report gives the company's share a pre-tax NPV8 of C$2.97bn, assuming work restarts on January 1, 2020 and an average realized price of C$56.39/lb over 2020-2042. The same report's restart-year table gives C$2.76bn for a 2021 restart, C$2.01bn for 2025 and C$1.21bn for 2030.

The current term price of US$31.50 is about C$41.6 at 1.32, 26% below that price deck. A restart needs at least 9 months of preparation, and management ties it to long-term contracts at an acceptable return. In Year 2 the company's share of net pre-tax cash flow is C$280.2M on 12.5 Mlb. For comparison, the 9M 2019 purchase cash cost was C$35.58/lb.
- P45: The measured net debt (debt USD 1,096m less cash USD 521m and short-term investments USD 287m) leaves out material balance-sheet items:
- reclamation provision C$1,053.9M at YE2018, the present value of C$1.16bn undiscounted; C$1,214.6M at Q3 2019 on the same reclamation-only basis (total provisions including waste disposal went from C$1,063.4M to C$1,224.8M);
- pension and post-retirement liability C$68.3M;
- JV Inkai equity carrying value C$230.5M;
- Inkai shareholder loan US$91.3M, repaid in 2019;
- Orano product loan C$176.9M (5.4 Mlb repayable in kind by 2023);
- equity securities C$28.9M.

At 1.364, with reclamation and pension taken after 26.9% tax, the adjustments are +USD 565m and +USD 37m, less USD 169m, USD 91m, USD 130m and USD 21m: a net +USD 191m of debt.

Two items stay out of the central case. The CRA receivable of C$303.2M (about USD 0.56/share) is excluded because the same dispute carries remittances of C$970M-1.07bn and a tax expense of about C$2.5-2.6bn if CRA wins. The C$1,006M deferred tax asset is excluded because the DCF already taxes at 26.9%.
- P4: Sum of the parts: only two segments have disclosed values, and on different bases.
- McArthur River: C$2.97bn pre-tax NPV8 from January 1, 2019, which the report computes with income taxes excluded, on a 2020 restart and a C$56.39 deck.
- JV Inkai: 40% of a C$2.2bn after-tax NPV12 from January 1, 2018, about C$0.88bn. Its deck is rich, with 2021 revenue of C$642.1M on 10.399 Mlb, about C$61.7/lb. The carrying value is C$230.5M (C$250.7M at Q3 2019), 9M 2019 equity earnings were C$26.4M, and Kazatomprom's 20% cut runs through 2021.
- Cigar Lake (88.3 Mlb, life to 2029, C$15.91/lb operating cost) and fuel services (2018 gross profit C$58.8M on C$314M) have no disclosed NPV.

The transaction record:
- 2018 sales of exploration interests: C$25.0M of gains, of which C$17.2M was Wheeler River, sold for 24,615,000 Denison shares carried at C$15.5M at YE2018. That sale gave up 18.7 Mlb indicated and 11.8 Mlb inferred resources.
- Kintyre stake raised from 70% to 100% in 2018, adding 16.1 Mlb indicated and 1.8 Mlb inferred; the filing does not disclose the consideration.
- NUKEM goodwill of C$111.4M fully impaired in 2017; NUKEM itself continues within the Other segment.
- C$48.6M gain on the 2018 Inkai restructuring.
- P5: Reverse check on the same balance-sheet basis:
- Upside (output from 2021-22, revenue USD 1.97bn by 2028, 16% margin): USD 8.62 (-6.8%).
- What the price needs (restart 2021, revenue USD 2.14bn by 2028, 19% margin): USD 10.98.
- Status quo (no restart, 1.5% margin on purchased supply): USD 0.87.
The price therefore implies margins of about 18% from about 2023, on revenue well above FY2018.

The contract book caps how far realized prices can rise. The December 2018 sensitivity table gives realized prices of US$40 (2021-2022) and US$42 (2023) at a US$40 spot, and US$55-56 at a US$60 spot. The Q3 2019 table cut the 2021 figure at a US$60 spot to US$53. Spot is US$24.92 (FRED) and the term price US$31.50.

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Updated Cigar Lake NI 43-101 economic analysis (company-share NPV and annual cash flows) and fuel services segment cash flow / EBITDA, plus McArthur R (MISSING)
- {"data": "Company FY2009-FY2018 filed annual revenue, operating income and segment gross margins, to calibrate a normalized margin at restart prices (company_fi (UNAVAILABLE)
- {"data": "Decommissioning cash-flow schedule by site and year behind the C$1.16bn undiscounted estimate, with the discount and inflation rates used", "question" (MISSING)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

There is a significant sign of an emerging external catalyst: US policy resolution (the NFWG report, overdue since about 9 November 2019, and the Russian quotas expiring at end-2020) together with continuing supply cuts. Its effect on this company is indirect and, in the near term, negative for earnings. As a net buyer of 21-23 Mlb against 9 Mlb of its own production, a US$5 price rise cuts Q4 2019 adjusted earnings by C$4M and cash flow by C$18M, so the engine's spot-low kill-factor should become a term-indicator stop at US$29.00.

The only internal catalyst that turns price into earnings is a McArthur River restart. Its company-share NPV is C$1.21-2.97bn pre-tax, about C$0.89-2.97bn after tax, depending on the decision year. The price already assumes about a 2021 restart, so the catalyst is a change in timing: 2021 against 2025 is worth C$0.55-0.75bn after tax, 11-16% of market cap. No decision is in an appropriate timeframe, and a restart would itself bring back about 13% of world supply.

Three events are dated within a year: a possible McClean Lake stoppage (earliest about 4 January 2020), the 7 February 2020 results, and the CRA Federal Court of Appeal ruling (about late 2020). That ruling covers only 2003, 2005 and 2006, with about C$5.5M directly at stake, and it releases none of the C$783M, which stays tied up until all years are resolved. A CRA win would raise the odds of the all-years claim, which leaves C$1.39-1.59bn (29-33% of market cap) not yet paid or secured.

There is no ten-bagger, spawner or takeover path, and the deleveraging candidate is already spent. Still open: the NFWG content, ownership and short-interest positioning, and the 2020 purchase mix.

**Evidence it rests on**

- P46: The July 2019 Section 232 decision imposed no import restriction. Instead it created the US Nuclear Fuel Working Group (NFWG), whose report was due 10 October 2019. That deadline was extended by 30 days, to about 9 November 2019, and nothing in the dossier shows the report published by 2019-12-01. The Q3 2019 MD&A blames a 'lack of fundamental demand' in spot uranium on purchasing decisions delayed by 'ongoing market access and trade policy issues'. Spot volume was just over 13 Mlb in Q3 2019, against 35 Mlb in Q3 2018. The term indicator stood at US$31.50 on 30 September 2019, against US$32.00 at end-2018. A second dated policy gate comes later: the Russian Suspension Agreement quotas, set at 20% of US reactor demand, expire at the end of 2020. The company gives two figures for the US share of its 2018 sales volume: about 25% in the July 2019 release and about 36% in the AIF. Applied to the C$1,340-1,430M 2019 uranium revenue guidance, that is roughly C$345-500M. This is only an approximation, because it applies a 2018 volume share to 2019 revenue.
- P47: The Q3 2019 sensitivity covers the rest of 2019 and assumes spot and term prices move together. A US$5/lb rise changes revenue by +C$9M, adjusted net earnings by -C$4M and cash flow by -C$18M. A US$5/lb fall changes revenue by -C$7M, adjusted net earnings by +C$5M and cash flow by +C$19M. In the February 2019 outlook, the same +US$5 move gave revenue +C$102M, adjusted net earnings +C$29M and cash flow +C$24M. Guided 2019 purchases are 21-23 Mlb, against 9.0 Mlb of the company's own production. The Q3 realized-price table gives about US$27 for 2021 at a US$20 spot price and US$40 at a US$40 spot price. Net loss attributable for 9M 2019 was C$-54.4M. The engine's forward P/E of 29.3x equals its trailing P/E, and no consensus estimate stands behind it.
- P48: In July 2019 management said there is 'still a long way to go' before a McArthur River/Key Lake restart decision. The technical report puts the time from decision to restart at 9 months or more. Its NPV by restart-decision year is C$2,973M for 2020, C$2,761M for 2021, C$2,012M for 2025 and C$1,211M for 2030. These are pre-tax figures (income taxes excluded) at an 8% discount rate for the company's share, on a C$56.39/lb deck (about US$43 at 1.32) against a US$31.50 term price. Market cap is after-tax equity, so the NPVs have to be put on an after-tax basis. The tax pools are undisclosed, so this uses Factor 15's bracket: taxing the cash flows at the 26.9% statutory rate with no shield (x0.731) gives the floor, and a fully shielded case leaves the pre-tax figure. On that basis the restart is worth about C$0.89-2.97bn after tax, depending on the decision year. The operation produces 18 Mlb/yr at 100% (about 12.6 Mlb company share), roughly 13% of the ~135 Mlb of world mine output in 2018.

Ten-bagger and spawner check: 10x the market cap is USD 36.6B. The best case, McArthur River after tax (C$2.17-2.97bn) plus 40% of Inkai's after-tax NPV (C$0.88bn), is C$3.05-3.85bn, about USD 2.3-2.9bn, which is below the current market cap. GLE (24%) is 'currently undergoing restructuring', and no work is planned at Millennium, Yeelirrie or Kintyre. On ownership, the ENL Reorganization Act caps any holder at 25% of votes, so a change of control would need an act of Parliament.
- P4: CRA filed its appeal of the September 2018 Tax Court win on 25 October 2018. The company expects a Federal Court of Appeal decision about two years after the appeal started, so around late 2020. The appeal covers only the 2003, 2005 and 2006 tax years. The tax reassessed for those years was C$11M, half of it remitted, and the company expects refunds of about C$5.5M plus interest. Either party can seek leave to appeal to the Supreme Court within 60 days; a Supreme Court hearing would take about two more years. Actions on 2007-2012 are expected to stay suspended until the three years are finally resolved.

At Q3 2019 the company had paid or secured C$783M: C$303M in cash and C$480M in letters of credit. That breaks down into C$562M of cash taxes and transfer-pricing penalties plus C$221M of interest and instalment penalties. The company expects this to stay tied up until the dispute is resolved for all years. If CRA reassesses every year to 2018 on its methodology, its claim totals C$1.95-2.15bn of cash taxes and transfer-pricing penalties. The C$562M is already paid or secured, which leaves C$1.39-1.59bn before further interest and instalment penalties. The Tax Court cost award was C$10.25M of legal fees plus disbursements of up to C$17.9M, still to be set; CRA has asked for it to be overturned if its appeal succeeds.

The engine's 'deleveraging or capital return' catalyst has already happened. The C$500M 5.67% Series D was retired at its September 2019 maturity, leaving C$996.6M of debt and Q3 net debt of about C$132M (cash C$819.6M, short-term investments C$44.8M). A C$0.08 dividend (about C$31.7M, a 0.66% yield on C$12.21) was declared on 1 November 2019 for payment on 13 December 2019.
- P5: Cigar Lake is the only producing mine the company controls: 9 Mlb company share, 18 Mlb at 100%. Its ore is milled at Orano's McClean Lake mill, whose collective agreement expired on 31 May 2019. The parties applied for conciliation on 15 October 2019. The 60-day conciliation period runs to about 14 December 2019 and is followed by a 21-day cooling-off period, so unless the parties extend, the earliest legal work stoppage is about 4 January 2020. Own-production cash cost in 9M 2019 was C$15.05/lb, against a purchase cash cost of C$35.58/lb. The company will release its FY2019 results and 2020 outlook before the market opens on 7 February 2020.

**Sources**

- 6-K filed 2019-11-01, EX-99.2
- 6-K filed 2019-07-25, EX-99.1

**It lacked**

- {"data": "The US Nuclear Fuel Working Group's published recommendations to the President (extended deadline about 9 November 2019), and the US Commerce position (MISSING)
- {"data": "Institutional ownership % and short interest % of float for CCJ on NYSE and TSX at 2019-12-01, with the 12-month change", "question": "The under-/over (UNAVAILABLE)
- {"data": "The 2020 uranium supply and delivery plan in the FY2019 results due 7 February 2020: committed and required purchase volumes, the share priced at spot (MISSING)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The business half of Homm's test partly passes. The model is understandable, the reserves are irreplaceable and low-cost with lives running from 2029 to 2045, and the company is solvent. It is still a brandless commodity price-taker earning 1-3% on capital against a 7.1% WACC, with chronically negative operating margins and harvest-mode FCF, so it is not a blue chip. The price half fails outright. The margin of safety is -47.6% against the central value of USD 4.85, and even the 2021-restart upside case sits below USD 9.25: the price needs roughly 16-17% margins on about USD 2.0B of revenue. The law also forbids anyone from becoming whole owner, so there is no takeover floor. On the Buffett question: no, I would not buy the whole company at today's price if the exchange closed for ten years. I would reconsider near the central value or after a contract-backed restart decision. The asset quality argues against a structural short held for a decade. Still open: the full-cycle 10-year margin history, the industry cost curve, the after-tax values of Cigar Lake and McArthur, and the outcome of the CRA appeal.

**Evidence it rests on**

- P49: The assets are tier-one and the business is easy to understand. McArthur River (69.805% share) holds 273.6 Mlb of company-share reserves at 6.91% U3O8, with a 23-year mine life and a technical-report operating cost of C$14.97/lb. Cigar Lake holds 88.3 Mlb at 14.48%, at a life-of-mine cash cost of C$15-16/lb, and runs to 2029. Total proven and probable reserves are 467.1 Mlb. The Inkai licence runs to 2045. The company also controls about 25% of world primary UF6 conversion capacity. Against that, it sells a fungible commodity on bilateral contracts and has no brand. Its five largest uranium customers hold 56% of commitments. With McArthur idle it buys most of what it sells; the purchase cash cost in 9M 2019 was C$35.58/lb (Factor 14).
- P50: Owner economics at the trough are weak.
- The engine measures CHRONIC_NEGATIVE_OPERATING_MARGINS: a 3-year mean of -2.8%, a 3-year range of -5.9% to 3.4%, and a 10-year median operating margin of -5.8%.
- ROIC is 3.4% against a 7.1% WACC. Factor 12 puts it at about 1-3% once one-offs are removed.
- Uranium segment gross margin was 2.3% in 9M 2019, against 8.7% in 9M 2018.
- Net earnings attributable were C$-62M (2016), C$-205M (2017), C$+166.3M (2018) and C$-54.4M (9M 2019). The dividend was cut 80% to C$0.08.
- The engine rates FCF as PREDICTABLE (CV 0.58, 3 of 3 years positive). FY2018 operating cash flow of C$667.5M, however, included C$183.1M of working-capital release, C$241.5M of it from inventory. Capex was C$55.4M against D&A of C$328.0M.
- P51: There is no margin of safety. The measured margin of safety is SEVERE_OVERVALUATION, -47.6%: Factor 15's central case values the shares at USD 4.85 against a USD 9.25 price, assuming a delayed restart with first output in 2024 and a 12% normalized margin. The measured DCF gives USD 3.77 (-59.2%) and the status-quo case USD 0.87. The upside case (restart 2021, 16% margin, revenue about USD 1.97B by 2028) gives only USD 8.62 (-6.8%). The 19% margin case on USD 2.14B of revenue gives USD 10.98 (+18.7%). Interpolating between the two, the price needs roughly a 2021 restart and operating margins of about 16-17% on about USD 2.0B of revenue. The 10-year median operating margin is -5.8%. McArthur's pre-tax NPV8 is C$2.97bn for a 2020 restart on a C$56.39/lb deck (about US$43). It falls to C$2.76bn for a 2021 restart, C$2.01bn for 2025 and C$1.21bn for 2030. Market cap is USD 3.66B (about C$4.83B). P/B is 0.97x against an FY2018 ROE of about 3.3%.
- P4: Homm's 'Gesamteigentümer' question cannot be taken literally here. Under the Eldorado Nuclear Limited Reorganization and Divestiture Act and the company's articles:
- no Canadian resident may control more than 25% of the votes;
- no non-resident may control more than 15%;
- non-resident votes cast at a meeting are pro-rated so they never exceed 25% of the total;
- the registered office and head office must stay in Saskatchewan, and the Province holds a Class B share with a class veto over that requirement.
Factor 16 found that a change of control would need an act of Parliament.
- P5: The ten-year tail risks are concentrated, and they are legal or political. On the CRA dispute, C$783M is paid or secured (C$303M cash, C$480M in letters of credit). If CRA applies its method to 2003-2018, its claim is C$1.95-2.15bn of cash taxes and transfer-pricing penalties, of which C$562M is already paid or secured. That leaves C$1.39-1.59bn, about 29-33% of the C$4.83B market cap, before interest. The Federal Court of Appeal decision is expected about two years from October 2018. The reclamation provision rose from C$1,053.9M at YE2018 to C$1,214.6M at Q3 2019. The company carries no political-risk insurance on JV Inkai, and Kazakhstan's president resigned on 20 March 2019. Solvency is adequate: after the Series D was retired, cash plus short-term investments were C$864.4M against C$996.6M of debt, and S&P rates the company BBB-. Altman Z is 1.96, in the grey zone (an engineering addition, not a course input).

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "The company's FY2009-FY2018 annual consolidated operating income, segment gross margins and ROIC as filed in its 40-F filings. company_financials retu (UNAVAILABLE)
- {"data": "Global uranium production cost curve and incentive price (UxC/TradeTech or WNA 2019), showing which cost quartile McArthur River, Cigar Lake and Inkai (MISSING)
- {"data": "Updated Cigar Lake NI 43-101 economic analysis (company-share NPV), and McArthur River's remaining tax pools or after-tax NPV", "question": "Ist eine  (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: RESOLVED

**Conclusion**

A thorough hedge search found no peer, industry or sector fund, or cross-sector name correlating at 0.6 or more. The best candidate, NXE at 0.53, would remove at most 28% of the variance, so no efficient pair or index hedge exists. The two functions of Homm's pair trade also split: NXE serves the hedge, while UUUU is the better candidate to fall on its own merits but co-moves only 0.29 and would double the exposure to the pending NFWG decision. The long's real protection is internal: floor-price contracts that held the US-dollar realized price up 3% while spot fell 4% and keep it near $27-30 at $20 spot, a net-buyer position that turns falls in spot into cash, and C$864M of cash. On top of that come moderate sizing and the roughly $8.00 stop. The CRA, Kazakhstan and flood risks cannot be hedged. Three things stay open: the cost of options and borrow (UNAVAILABLE), the position's correlation with an actual book (only proxied here), and its correlation with the uranium price itself.

**Evidence it rests on**

- P52: The hedge search was run. Over the 252 trading days to 2019-12-01, no peer and no fund reached the 0.6 correlation threshold: NXE +0.53, XLE +0.50, NLR +0.35, UUUU +0.29, UEC +0.24, LEU +0.16, URG +0.13. A cross-sector search of 50 names in 10 other sectors also found none that qualified, and one of those names had no price history to test. At the best hedge ratio, a counter-position can remove at most rho-squared of the stock's variance: 28% for NXE (0.53^2), 25% for XLE, 12% for NLR, 8% for UUUU, and under 6% each for UEC, LEU and URG. Even with the best candidate, residual volatility stays at about 85% of the unhedged level (sqrt(1-0.28) = 0.848). Factor 4's holdings check found that XLE holds 0.0% in the uranium names. NLR holds 4.27% of its assets in the company and is otherwise about 95% non-uranium.
- P53: The filing says uranium is not traded on a commodity exchange. The company's own uranium hedges are OTC price swaps valued off Numerco forward curves, carried as a C$7.0M liability at 2019-09-30. Its FX book held US$770M of USD/CAD contracts at end-2018. Those covered 63% of 2019 net exposure at effective rates of 1.26-1.28 but only 8% of exposure after 2019. Options implied volatility, short float and borrow fee for CCJ are all UNAVAILABLE.
- P54: Much of the company's fundamental downside protection sits inside its contracts. In Q3 2019 the average spot price fell 4% year on year in US dollars ($25.45 vs $26.53). On the same US-dollar basis the company's realized price rose 3% ($30.94 vs $30.18). The MD&A cites +4%, which is the Canadian-dollar figure (C$40.91 vs C$39.49). The company attributes the gap 'primarily' to floor prices in its market-related contracts. Its Q3 sensitivity table shows that a $20/lb spot price still yields realized prices of $30 in 2020, $27 in 2021 and 2022, and $28 in 2023. The Q4 outlook says a $5/lb fall in prices cuts revenue by C$7M but adds C$5M to adjusted net earnings and C$19M to cash flow, because the company is a net buyer of market-priced uranium. After the $500M Series D was retired, cash and short-term investments stood at C$864M against C$1.0B of debt. P/B is 0.97x.
- P4: FY2018 operating margins as filed: UUUU -67.2%, LEU -47.9% (an enrichment business, not a miner), URG +5.6%, the company +3.4%. NXE has no revenue to compare, and UEC's latest annual filing is from 2015, too old to use. Correlations with the company are UUUU 0.29, LEU 0.16, URG 0.13 and NXE 0.53. The filing says US producers supply less than 5% of US requirements. The Section 232 review ended with no import restrictions. At the analysis date the NFWG report was still pending after a 30-day extension from 2019-10-10. Earlier steps put the company's US share of volume at 25-36%, a range they could not reconcile.
- P5: The largest company-specific risks cannot be hedged with any peer or index. On the CRA dispute, C$783M has already been paid or secured: $562M of cash taxes and transfer pricing penalties plus $221M of interest and instalment penalties. If CRA reassesses 2013-2018 the same way, the filing's table puts total 50% security for 2003-2018 cash taxes and penalties at C$970M-1.07B. That total includes the $562M already given, so the further post-2018 security is C$410-510M plus related interest and instalment penalties. The related tax expense would be about C$2.6B (Q3 2019 MD&A; the AIF says C$2.5B). At 1.32 USD/CAD that is about US$1.97B, roughly 54% of the US$3.66B market cap. A Federal Court of Appeal ruling is expected about two years after CRA's notice of 2018-10-25. In Kazakhstan, JV Inkai is carried at C$250.7M at 2019-09-30 with no political-risk insurance, and Nazarbayev resigned on 2019-03-20. The filing also says floods and water inflows are generally not insurable.

**Sources**

- Step 1 Archetype Classification (Long/Short Direction Determination) -- DERIVED_METRIC (computed by this engine, not quoted): The hedge search was run. Over the 252 trading days to 2019-12-01, no peer and no fund reached the 0.6 correlation threshold: NXE +0.53, XLE +0.50, NLR +0.35, UUUU +0.29, UEC +0.24, LEU +0.16, URG +0.13. A cross-sector search of 50 names in 10 other sectors also found none that qualified, and one of those names had no price history to test. At the best hedge ratio, a counter-position can remove at most rho-squared of the stock's variance: 28% for NXE (0.53^2), 25% for XLE, 12% for NLR, 8% for UUUU, and under 6% each for UEC, LEU and URG. Even with the best candidate, residual volatility stays at about 85% of the unhedged level (sqrt(1-0.28) = 0.848). Factor 4's holdings check found that XLE holds 0.0% in the uranium names. NLR holds 4.27% of its assets in the company and is otherwise about 95% non-uranium.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Listed option chain for CCJ at 2019-12-01: implied volatility and put premiums for 3-month, 12-month and LEAPS expiries", "question": "Kann die Positi (UNAVAILABLE)
- {"data": "Stock-borrow fee and short interest (% of float) for NXE, UUUU, URG and UEC at 2019-12-01", "question": "Ist es möglich, die Position über eine eng ko (MISSING)
- {"data": "Holdings and daily returns of the portfolio this position would join, plus CCJ's 252-day correlation with the UxC spot and long-term uranium price ind (MISSING)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: PASSED

**Conclusion**

The accounts are of sound quality: the Beneish score of -2.38 clears the trigger, the Sloan ratio is -6.2%, KPMG gave unqualified opinions, and the adjusted net earnings metric is symmetric and fully reconciled. Disclosure is candid on the big risks, but the US sales share (36% vs 25%) and the CRA all-years scenario (C$2.5B vs C$2.6B of tax) are inconsistent across documents. That is a lapse in precision, not concealment. Insiders own only about 0.15% of the shares, and the year-end holdings show no discretionary buying or selling. Alignment rests on pay: PSUs tied to TSR and cost paid at 57% of grant value in a poor stretch, which is appropriate, while the annual bonus's earnings target was set below the prior year and paid maximum. Still open: actual insider transactions, since SEDI is not covered and Form 4 is not filed, and employee-rated culture, which matters for restart staffing after about 670 job cuts.

**Evidence it rests on**

- P55: Directors and executive officers as a group owned or controlled 606,681 common shares at March 3, 2019. That is 0.15% of the 395,792,732 shares outstanding, about US$5.6M at US$9.25 against a market cap of US$3.66B. Directors also held 528,483 notional DSUs at end-2018. These pay cash on retirement and are not shares bought in the market. The proxy shows directors' directly held share counts unchanged from 2017 to 2018: Bruce 75,000, Gignac 15,000, Gowans 9,000, McLellan 100. Jackson went from 90 to 0. This was a year when the TSX monthly low reached C$10.50 (February 2018). CEO Gitzel went from 256,638 to 299,594 shares (+42,956). Under the plan, PSU awards pay out in shares bought on the market, so this fits PSU settlement rather than a discretionary purchase. The filing states that 'None of the named executives have exercised options in each of the last three years.' The engine's insider activity reads UNAVAILABLE. Canadian insiders of this MJDS filer report on SEDI, not on SEC Form 4, so the gap is structural.
- P56: CEO total direct compensation was C$6,447,516 in 2018 against C$5,955,525 in 2017. About 83% is at risk. LTI is 60% PSUs and 40% options. The PSU metrics are realized uranium price relative to EIA/ESA benchmarks (30%), all-in sustaining cash cost (30%) and three-year TSR relative to the TSX 60 (40%). There are clawback and anti-hedging policies. The 2016 PSU grant vested at 61.1% of units, 57.0% of grant value, with relative TSR at the 20th percentile paying 0%. The annual bonus is set up differently. The 2018 adjusted-net-earnings leg (25% weight) had a threshold of C$30M, a target of C$45M and a maximum of C$60M. That target sits below the comp-basis 2017 actual of about C$74M (C$171M minus the stated C$97M increase). Actual comp-basis earnings were C$171M, so the leg paid 200%, and the corporate multiplier was 145%. The CEO's STI rose to C$1,784,000 from C$1,292,000. The C$171M is the MD&A adjusted figure of C$211M, adjusted for FX against budget, and it includes the C$61M reversal of the CRA tax provision. Excluding that reversal, earnings were still about C$110M, which is above the maximum.
- P57: The measured forensics are clean. The Beneish M-Score of -2.38 is below both the -2.22 trigger and the -1.78 threshold cited elsewhere in the dossier. The Sloan accrual ratio is -6.2%, so cash earnings exceed accruals. KPMG issued unqualified opinions on the 2018 statements and on internal control over financial reporting, and has audited the company since 1988 (31 years). Audit fees were 92.4% of 2018 fees, and tax fees of C$197,100 included transfer-pricing advisory work. Adjusted net earnings are reconciled every quarter and the adjustments run both ways. Reclamation-provision changes at impaired Rabbit Lake and US were removed as a C$34M gain in 2016, netted to zero in 2017 (Q1 +6, Q2 -12, Q3 -9, Q4 +15), and added back as charges of C$60M in 2018 and C$29M in 9M 2019. The C$49M JV Inkai gain was also removed. Over the same period the total reclamation provision rose from C$1,053.9M to C$1,214.6M in nine months. The FCF/NI ratio of 3.68 is partly a one-off inventory drawdown in 2018.
- P4: Management's disclosure is largely candid. It publishes a worst-case CRA table with C$1.95-2.15B of cash taxes and penalties under an all-years scenario. It excluded the TEPCO contract from its outlook until the arbitration award. It warned ahead of time that 2019 gross profit would be weaker. It disclosed in Q3 2019 that adjusted net earnings now move opposite to the uranium price. Two key risk-sizing figures are nonetheless inconsistent across documents for the same period. First, the AIF puts the US at about 36% of 2018 sales by volume, while the July 13, 2019 6-K says the US accounted for 'about 25% of our total sales by volume in 2018'. Second, the AIF and the annual MD&A give the CRA all-years scenario as C$8.4B of reassessed income and C$2.5B of tax. Audited note 21, released a day earlier than the MD&A, and the 2019 quarterly MD&As give C$8.7B and C$2.6B.
- P5: No employer-rating data (Glassdoor or Kununu) is in the dossier, so employee satisfaction cannot be read directly. The filings give proxies. About 520 McArthur River/Key Lake site employees were permanently laid off, with about 175 kept for care and maintenance and about C$29M of severance. The corporate office cut about 150 positions, with about C$14M of severance. Headcount was 1,897 at end-2018, of whom 435 were unionized. Collective agreements were renewed without a stoppage at McArthur River/Key Lake (to December 31, 2022), Port Hope (to July 1, 2022) and CFM (to May 2021). Safety was the best in the company's history, though TRIR only met its threshold. The share of Residents of Saskatchewan's North among northern employees held at 49.7%. The executive team has been stable, with the CEO, CFO and CCO in place since 2011. The restart plan states that 'It is currently assumed that a sufficient number of experienced workers can be recruited in order to minimize operational training requirements and timelines.'

**Sources**

- 40-F filed 2019-03-29, Item 15: Exhibits and Material Contracts
- 6-K filed 2019-04-05, EX-99.3
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "SEDI insider transaction reports for Cameco directors and officers, January 2018 to November 2019 (open-market buys and sells, PSU settlements, DSU gr (UNAVAILABLE)
- {"data": "Glassdoor and Indeed employer rating history for Cameco, 2015-2019, split into Saskatchewan operations and corporate office", "question": "Sind Arbeit (MISSING)
- {"data": "Company reconciliation of the 2018 US sales share (36% in the AIF vs 25% in the July 13, 2019 6-K) and of the CRA all-years scenario (C$8.4B/C$2.5B in (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's CYCLICAL_PEAK reading ranks FY2018 within a three-year range whose other two years carried impairments of C$362M (FY2016) and C$358M (FY2017), so it is a base effect. On gross margin, FY2018 is the low of the same window (19.0% FY2016, 20.2% FY2017, 14.1% FY2018) and 9M 2019 is lower again at 5.8%. FY2018's 3.4% operating margin is also below FY2017's 10.7% before impairments. Consolidated margins therefore sit at or near a cyclical trough and stay squeezed in the near term. About 70% of supply is bought at spot-linked cost, care and maintenance runs C$130-160M, the contract premium over the term price has shrunk to about 1%, and the company is net short spot in Q4 2019. Fuel services is the only leg already expanding (20.0% against 17.6%) as conversion prices reprice into new contracts. Longer-term expansion depends on a lift in the term price and a McArthur River restart, while Kazatomprom holds the main squeeze lever. Three things remain open: FY2016's exact operating margin, Kazatomprom's all-in breakeven, and a like-for-like margin comparison with the competitors the filing names.

**Evidence it rests on**

- P58: The engine reads the FY2018 consolidated GAAP operating margin of 3.4% (C$70.2M on C$2,091.7M) as CYCLICAL_PEAK: the 100th percentile of its own three-year range (FY2016-FY2018), against a 10Y median of -5.8%. The other two years in that range both carried large impairments. FY2017's -5.9% (C$-127.7M on C$2,156.9M) included C$358.3M: NUKEM goodwill C$111.4M, US assets C$184.4M, the Key Lake calciner C$55.3M and patents C$7.2M. Excluding those charges, FY2017 operating income was C$230.6M, or 10.7%. FY2016 carried C$362M of impairments (the 2018 MD&A adjusted-net-earnings reconciliation), including Rabbit Lake at C$124M. That equals about 78% of FY2016 gross profit of C$463M. The dossier gives no FY2016 operating income, so its GAAP operating margin cannot be stated. Gross margin, which impairments do not touch, ranks FY2018 lowest in the same three-year window: 19.0% in FY2016 (C$463M on C$2,431M), 20.2% in FY2017, 14.1% in FY2018 (10Y median 19.1%). It then fell further to 5.8% in 9M 2019 (C$57.3M on C$988.5M). 9M 2019 shows a loss from operations of C$78.1M (-7.9%). The trailing twelve months to 30 Sep 2019 still show about 4.2% (C$75.9M on C$1,819.8M), but only because Q4 2018 (C$154.0M on C$831.3M, 18.5%) remains in the window. There is also a like-for-like break: since 1 Jan 2018 Inkai has been equity-accounted below the operating line (C$32.3M in FY2018). Adding that back takes FY2018 to about 4.9%, still well below FY2017's 10.7% before impairments.
- P59: Supply mix is the structural driver of margins. The 2019 outlook has 21-23 Mlb of purchases against 9.0 Mlb of own production. In 9M 2019 purchased material cost C$35.58/lb, against a produced cash cost of C$15.05/lb, and Cigar Lake's life-of-mine cash cost is C$15-16/lb. Care-and-maintenance costs are guided at C$130-160M for 2019 (C$112.7M in 9M). On the same IFRS segment basis, uranium gross margin fell from 8.7% in 9M 2018 to 2.3% in 9M 2019. Adding back care and maintenance, it still fell, from 24.5% (C$88.6M + C$160.4M on C$1,014.3M) to 17.4% (C$17.2M + C$112.7M on C$747.7M). Unit cost exceeded realized price in Q1 2019 (C$43.44 vs C$42.80) and in Q3 2019 (C$41.42 vs C$40.91).
- P60: The premium the contract portfolio earns is eroding. In 2018 the average realized price was US$37.01/lb, against average spot of US$24.59 (+51%) and an average long-term price of US$30.38 (+22%). In 9M 2019 it was US$32.05, against spot of US$25.83 (+24%) and a long-term price of US$31.61 (+1%). In Q3 2019 it was US$30.94, against spot of US$25.45. The IMF spot price now reads US$24.92/lb. The Q4 2019 sensitivity shows that a US$5/lb rise in both spot and term prices adds C$9M of revenue but lowers adjusted net earnings by C$4M and cash flow by C$18M. The Q3 price table shows a 2020 realized price of US$30 at US$20 spot and US$40 at US$40 spot.
- P4: Fuel services margins are already expanding. On the IFRS segment basis, 9M gross margin rose from 17.6% (C$34.1M on C$193.7M) to 20.0% (C$43.8M on C$218.5M). The North American UF6 spot conversion price rose from US$5.80/kgU (Dec 2017) to US$20.25 (Sep 2019), and the long-term price from US$13.00 to US$17.88. The segment's expected share of 2019 gross profit rose from 30% in the February outlook to 38%, and the delivery outlook was raised to 14-15M kgU. The company controls about 25% of world primary UF6 conversion capacity and competes with four other primary suppliers. Labour is about 52% of the segment's operating costs, which are mainly fixed.
- P5: The main power to set off a margin squeeze sits with Kazatomprom. Kazakhstan produced 42% of world output in 2018, and state-owned enterprises now hold nearly 80% of primary production. Kazatomprom has extended its 20% cut through 2021. The only Kazakh cost in the dossier is Inkai's life-of-mine average operating cost of C$8.65/lb (100% JV basis), against C$15.91/lb at Cigar Lake and C$14.97/lb at McArthur River. That figure excludes Inkai's C$794.3M of life-of-mine capital; adding it gives about C$12.1/lb (C$1,902.3M + C$794.3M over 222.5 Mlb). It also excludes the 18.5% mineral extraction tax and 20% corporate income tax, and it covers one JV, not Kazatomprom's whole asset base. Cameco holds the other large lever: idle McArthur River capacity of 18 Mlb/yr (100% basis). On the engine's like-basis peer set (consolidated GAAP, FY2018), CCJ's 3.4% beats the peer median of -47.9% (LEU -47.9%, UUUU -67.2%) but trails URG at 5.6%. Those peers are US ISR producers and an enrichment company, not the competitors the filing names, and the dossier has no margins for Kazatomprom or Orano. There is also an internal squeeze risk: the McClean Lake mill labour agreement went to conciliation on 15 Oct 2019.

**Sources**

- 40-F filed 2019-03-29, Filing text
- 6-K filed 2019-11-01, EX-99.2

**It lacked**

- {"data": "Kazatomprom and Orano Mining 2018 and 9M 2019 segment gross and operating margins, and all-in sustaining cash cost per lb U3O8 (from their annual repo (MISSING)
- {"data": "2019 uranium industry production cost curve (UxC or TradeTech all-in cost by mine), placing spot of US$25 and term of US$31.50 against marginal cost", (MISSING)
- {"data": "Cameco FY2016 consolidated operating income (2016 annual report), plus 2020-2023 committed delivery volumes split by fixed-price vs market-related wit (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

The bottom-up CRV is -4.7:1. The central value of USD 4.85 is below both the USD 9.25 price and the USD 8.32 stop, so the long has no reward to set against its risk and fails Homm's 3:1 test on sign. No fundamental scenario fixes this. Factor 15's most optimistic case (2021 restart, 19% margins) reaches only 1.86:1, and 3:1 would need USD 12.04. With the stop placed outside a beta-scaled market correction (about USD 7.79), even the 52-week high gives only 2.6:1, and the CRA and Inkai gap risk makes every stop-based ratio an upper bound. The inverse short is not a 4.7:1 trade either: a 3:1 short needs a buy-stop at USD 10.72, inside last year's range and exposed to the overdue NFWG report. Homm's second question, how the CRV is distributed across a portfolio, cannot be answered because no book was supplied; option-implied volatility, borrow cost and realized volatility for a better-placed stop are also missing.

**Evidence it rests on**

- P61: The engine measures a CRV of -4.7:1. The target is USD 4.85, Factor 15's central scenario: a delayed McArthur River restart with first output in 2024 and a 12% normalized operating margin. The price is USD 9.25 and the stop USD 8.32. Reward is 4.85 - 9.25 = -4.40 (-47.6%). Risk is 9.25 - 8.32 = 0.93 (-10.1%). The ratio is -4.40 / 0.93 = -4.73. The other value estimates are lower still: the measured DCF gives USD 3.77 and Factor 15's status-quo case gives USD 0.87.
- P62: Factor 15's most favourable fundamental scenarios still fall short against the USD 8.32 stop:
- Upside case (restart 2021, 16% margin, about USD 1.97B revenue by 2028): USD 8.62, a CRV of (8.62 - 9.25) / 0.93 = -0.68:1.
- Reverse check (restart 2021, 19% margin, USD 2.14B revenue): USD 10.98, a CRV of 1.73 / 0.93 = 1.86:1.

A 3:1 ratio needs a target of 9.25 + 3 x 0.93 = USD 12.04 (+30.2%), above every DCF case built. The scenarios rest on the technical report's C$56.39/lb price deck. The term price of US$31.50 is about C$41.6 at 1.32, roughly 26% below that deck. The engine's 10-year median operating margin is -5.8%.
- P63: The USD 8.32 stop is 10.1% below the price and only 3.6% above the 52-week low of USD 8.03, a level the stock has traded at within the year. The filing's CRA scenario applies CRA's method to 2003-2018: about C$8.4B of additional Canadian taxable income and a related tax expense of about C$2.5B (C$2.6B in the Q3 2019 MD&A). That is roughly USD 1.8-2.0B, about half the USD 3.66B market cap. C$783M of it is already paid or secured. The Federal Court of Appeal ruling is expected around late 2020. JV Inkai, carried at C$250.7M, has no political-risk insurance.
- P4: Read in reverse, the engine's figures do not make a 4.7:1 short. Its stop (USD 8.32) is below the price, so it cannot stop a short. A short at USD 9.25 with the USD 4.85 target has 4.40 of reward. A 3:1 ratio requires a buy-stop at or below 9.25 + 4.40 / 3 = USD 10.72 (+15.9%). That level is inside the past year's range (high USD 13.04) and below the price-needs scenario of USD 10.98. With the stop at the 52-week high, the short CRV is 4.40 / 3.79 = 1.16:1. Borrow fee and short interest are UNAVAILABLE. The NFWG report was due on 10 October 2019, was extended by 30 days, and was unpublished at the analysis date. A McClean Lake work stoppage is legally possible from about 4 January 2020 (Factor 16).
- P5: The macro inputs are a CAPE of 29.8x, a 10Y-2Y spread of +0.17%, VIX at 12.6 and a stock beta of 0.79. A 20% market correction at beta 0.79 implies about -15.8% for the stock, or about USD 7.79, below the USD 8.32 stop. Factor 7's bear scenario puts the stock near USD 7.00 (-24%), and its top-down asymmetry was only about 1.4:1.

**Sources**

- Yahoo Finance Real-Time Quote / Market Price -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures a CRV of -4.7:1. The target is USD 4.85, Factor 15's central scenario: a delayed McArthur River restart with first output in 2024 and a 12% normalized operating margin. The price is USD 9.25 and the stop USD 8.32. Reward is 4.85 - 9.25 = -4.40 (-47.6%). Risk is 9.25 - 8.32 = 0.93 (-10.1%). The ratio is -4.40 / 0.93 = -4.73. The other value estimates are lower still: the measured DCF gives USD 3.77 and Factor 15's status-quo case gives USD 0.87.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Holdings, position weights and per-position target and stop levels of the portfolio this position would join", "question": "Wie verteilt sich das CRV  (MISSING)
- {"data": "CCJ listed option chain at 2019-12-01 (implied volatility, 3- and 12-month put premiums) plus stock borrow fee and short interest as % of float", "que (UNAVAILABLE)
- {"data": "Daily NYSE/TSX price history of CCJ for 2018-2019 (realized volatility, average true range, support levels)", "question": "Beläuft sich mein Chancen-R (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Probabilities can be put on Factor 15's four scenarios. On conservative weights (7.5% / 5% / 62.5% / 25% on USD 10.98 / 8.62 / 4.85 / 0.87), the stock is worth USD 4.50 (-51%). Doubling the odds of a 2021 restart only raises that to about USD 5.55 (-40%). The price is reached only if at least 27% of the weight sits on the 19%-margin 2021 restart and none on any delayed outcome. The chain behind today's price runs: term price to about US$40-43, then contracts, then a 2020 restart decision, then ~17-19% margins. I put it at about 5-10%, because management ties any restart to contracts and repeatedly calls it a long way off. The risk-adjusted ratio reaches no more than about 1:1 for an option-sized restart long and about 1:1 for the inverse short at a judged 25% hit probability, so neither side meets 3:1. Still open: every probability here is judgment, because there is no options-implied distribution, no term-price forecast and no NFWG content, and the CRA appeal (a decision is expected about two years from the October 2018 appeal) remains a gap risk outside these weights.

**Evidence it rests on**

- P64: The engine's payoff for this thesis is -47.6% if it plays out (target USD 4.85 against a USD 9.25 price) and -10.1% if it fails (stop USD 8.32). Both branches lose money. Factor 15 built four scenarios on the same balance sheet: price-needs (restart 2021, ~19% margin) USD 10.98; upside (restart 2021, 16% margin) USD 8.62; central (first output 2024, 12% margin) USD 4.85; status quo or restart deferred past 2025 USD 0.87. I weight them conservatively at 7.5% / 5% / 62.5% / 25%. That gives 0.824 + 0.431 + 3.031 + 0.218 = USD 4.50, which is -51.3% from the price. Doubling the odds of a 2021 restart (15% / 10% / 60% / 15%) still gives 1.647 + 0.862 + 2.910 + 0.131 = USD 5.55, or -40%. A probability-weighted value reaches USD 9.25 only if 26.7% of the weight sits on the USD 10.98 case and every remaining point sits on the USD 8.62 case, with nothing on the central or deferred outcomes: 10.98p + 8.62(1-p) = 9.25 gives p = 0.267.
- P65: For the price to be justified, four things must happen in sequence. (1) The term indicator, which stood at US$31.50 at the end of Q3 2019 and was unchanged from Q2, must rise to about US$40-43. The technical report's C$56.39 deck is about US$42.7 at 1.32, +36% from the current term price. Q3 newly contracted volume (68 Mlb in 9M against 58 Mlb a year earlier) still ran below consumption. (2) New long-term contracts must be signed at an acceptable return. (3) A restart decision must follow. The AIF projects a minimum of 9 months from decision to restart, so a 2021 start needs a decision in 2020. (4) Margins must rise to about 17-19%. Restarting McArthur River/Key Lake brings back 18 Mlb a year on a 100% basis, about 13% of world mine supply, and the company itself warns that 'even the promise of new supply' depresses prices.
- P66: An option-sized restart long held against the USD 8.32 stop, the most the earlier factors allowed, does not reach 3:1 after risk adjustment. To the price-needs value (USD 10.98, +1.73) at 7.5% probability: 0.075 x 1.73 = 0.13 of weighted reward against 0.925 x 0.93 = 0.86 of weighted risk, about 0.15:1. To the 52-week high (USD 13.04, +3.79) at Factor 7's 20% bull weight: 0.758 against 0.80 x 0.93 = 0.744, about 1.02:1. With the stop moved below about USD 8.00 (risk 1.25), that falls to 0.758 against 1.00, or 0.76:1. Management repeated in both its May and July 2019 releases that a restart is far off.
- P4: The inverse short fails the risk-adjusted test as well. Point 21 showed that a raw 3:1 short to USD 4.85 (+4.40 of reward) needs a buy-stop at USD 10.72 (risk 1.47), inside a 52-week range of USD 8.03-13.04. The short reaches 3:1 after risk adjustment only if p x 4.40 ≥ 3 x (1-p) x 1.47, which requires p ≥ 50% that the stock reaches USD 4.85 before it touches USD 10.72. With the stop at the 52-week high (risk 3.79), the requirement rises to p ≥ 72%. Several factors point the other way in the near term. Recession probability is 2.8%. A 20% correction at beta 0.79 maps to about USD 7.79, not USD 4.85. The NFWG report was overdue at the analysis date. Q3 2019 management described its contracting pipeline as the strongest since before 2011.

**Sources**

- Quantitative Macro Sub-Cluster Analysis -- DERIVED_METRIC (computed by this engine, not quoted): The engine's payoff for this thesis is -47.6% if it plays out (target USD 4.85 against a USD 9.25 price) and -10.1% if it fails (stop USD 8.32). Both branches lose money. Factor 15 built four scenarios on the same balance sheet: price-needs (restart 2021, ~19% margin) USD 10.98; upside (restart 2021, 16% margin) USD 8.62; central (first output 2024, 12% margin) USD 4.85; status quo or restart deferred past 2025 USD 0.87. I weight them conservatively at 7.5% / 5% / 62.5% / 25%. That gives 0.824 + 0.431 + 3.031 + 0.218 = USD 4.50, which is -51.3% from the price. Doubling the odds of a 2021 restart (15% / 10% / 60% / 15%) still gives 1.647 + 0.862 + 2.910 + 0.131 = USD 5.55, or -40%. A probability-weighted value reaches USD 9.25 only if 26.7% of the weight sits on the USD 10.98 case and every remaining point sits on the USD 8.62 case, with nothing on the central or deferred outcomes: 10.98p + 8.62(1-p) = 9.25 gives p = 0.267.
- 40-F filed 2019-03-29, Filing text
- 6-K filed 2019-07-25, EX-99.1

**It lacked**

- {"data": "CCJ listed option chain and 12-month realized daily volatility at 2019-12-01 (implied volatility surface, put/call skew)", "question": "Ist es möglich (UNAVAILABLE)
- {"data": "UxC / TradeTech long-term uranium price forecast distribution for 2020-2022, plus any company guidance on McArthur River restart-decision criteria (co (MISSING)
- {"data": "Content of the US Nuclear Fuel Working Group report to the President (deadline extended 30 days past 2019-10-10) and status of the Russian Suspension  (MISSING)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

The Greenblatt check does not support a long. EY is 1.3%, below the 10-year Treasury, and ROC is 1.5%, so the stock fails both legs of the formula. Updating to Q3 2019 figures (EY about 1.5%) or adding back Inkai earnings and the reclamation charge (about 3.4%) leaves it far from qualifying. The screen does remove a real distortion: the 29.3x P/E and the 12.9% FCF yield are flattered by a CAD 126.3M tax recovery and a CAD 241.5M inventory release. The AI cross-check sides with Factors 15 and 17 against the contrarian label, so any long is a speculative option on the term price and a restart, not a value position. The screen cannot see the restart option, Inkai's below-EBIT earnings, the CAD 1.22B closure liability or the CRA tail, and these largely offset. Still unknown: the market-wide Magic Formula percentile, the peer rank (only 2 of 6 peers had data), and any published sell-side analysis to check against.

**Evidence it rests on**

- P67: The engine measures Greenblatt's two inputs at ROC 1.5% and EY 1.3%. The figures are consistent: 1.3% of the USD 4.24B EV is about USD 55M, which matches FY2018 operating income of USD 54.2M (CAD 70.2M earnings from operations), and 1.5% ROC implies a capital base of about USD 3.6B. Updating to the last twelve months does not change the result. Trailing EBIT to Q3 2019 is about CAD 75.9M (Q4 2018 CAD 154.0M plus 9M 2019 CAD -78.1M). The EV at Q3 2019 is about USD 3.76B (market cap USD 3.66B plus net debt of CAD 132M after the Series D was retired). That gives an EY of about 1.5%. The EY is below the 1.78% 10-year Treasury yield used in the WACC build. Only 2 of 6 peers had usable inputs, so the peer rank is UNAVAILABLE.
- P68: The trailing P/E of 29.3x implies an earnings yield of about 3.4%, more than twice the EBIT-based 1.3%. FY2018 net earnings were CAD 166.2M, but pre-tax earnings were only CAD 39.9M. The gap is a CAD 126.3M income tax recovery, of which CAD 61M reverses the CRA transfer-pricing provision. Other income also held a CAD 48.6M gain on the JV Inkai restructuring. The 'forward' P/E of 29.3x equals the trailing one, so no consensus forward estimate stands behind it. The FCF of USD 472.7M (3.68x net income) includes a CAD 241.5M inventory drawdown.
- P69: The screen has structural blind spots on the upside, and none of them rescues the stock.
- The idle McArthur River/Key Lake, Rabbit Lake and US ISR assets remain in the capital base. Their upkeep is expensed through cost of sales: CAD 212.5M in FY2018, about CAD 165M over the trailing twelve months, and CAD 130-160M guided for 2019.
- JV Inkai is equity-accounted, so its earnings sit below EBIT: CAD 32.3M in FY2018 and about CAD 52.7M over the trailing twelve months.
- The CAD 59.6M FY2018 reclamation charge at impaired sites is non-cash, and the trailing-twelve-month figure is about CAD 39.4M.
Adding Inkai earnings and the reclamation charge back to trailing EBIT gives about CAD 168M, or roughly USD 127M. That is still only about 3.4% of a USD 3.76B EV.
- P4: The screen also has downside blind spots. The EV of USD 4.24B counts only financial debt. Decommissioning and reclamation provisions were CAD 1.05B at YE2018 (undiscounted CAD 1.16B) and CAD 1.22B at Q3 2019, and the screen excludes them. Factor 15 treated about USD 565M of after-tax reclamation as debt. On that EV, about USD 4.8B, the EBIT yield falls to about 1.15%. The CRA scenario, which would require a further CAD 410-510M of security plus interest, is not in the EV either.
- P5: Homm asks for a check against published analyses. The only published analysis in the dossier is management's own, which expects its actions to 'reward shareholders'. No sell-side ratings, target prices or consensus forward EBIT are available. As an AI cross-check, I find the thesis inconsistent with itself. Factor 18 frames it as a LONG with a stop near $8.00 under a CONTRARIAN_PARADOX_SETUP label. Factor 15, however, puts central value at USD 4.85 (-47.6%), and Factor 17 would not buy the whole company at USD 9.25. The Greenblatt readings (EY 1.3%, ROC 1.5%) agree with Factors 15 and 17, not with the contrarian label.

**Sources**

- SEC EDGAR Operating Income Statements -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures Greenblatt's two inputs at ROC 1.5% and EY 1.3%. The figures are consistent: 1.3% of the USD 4.24B EV is about USD 55M, which matches FY2018 operating income of USD 54.2M (CAD 70.2M earnings from operations), and 1.5% ROC implies a capital base of about USD 3.6B. Updating to the last twelve months does not change the result. Trailing EBIT to Q3 2019 is about CAD 75.9M (Q4 2018 CAD 154.0M plus 9M 2019 CAD -78.1M). The EV at Q3 2019 is about USD 3.76B (market cap USD 3.66B plus net debt of CAD 132M after the Series D was retired). That gives an EY of about 1.5%. The EY is below the 1.78% 10-year Treasury yield used in the WACC build. Only 2 of 6 peers had usable inputs, so the peer rank is UNAVAILABLE.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Market-wide Magic Formula ranking at 2019-12-01: EBIT/EV and EBIT/(net working capital + net fixed assets) for the US/Canadian investable universe (e. (MISSING)
- {"data": "Greenblatt inputs (EBIT, EV, net working capital, net fixed assets) for the four peers without provenanced data (NXE, UEC, LEU, UUUU), needed for GREE (UNAVAILABLE)
- {"data": "Published sell-side research on the company at 2019-12-01: ratings, target prices, and consensus EBIT/EPS for FY2019-FY2021 and assumed restart year", (MISSING)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

This is a medium-to-long-horizon thesis of about 2-4 years, or 8-16 quarters, from 2019-12-01. The near-term events are the overdue NFWG report, a possible McClean Lake stoppage from about January 2020, the 7 February 2020 results and the late-2020 CRA ruling. They are gates, not the payoff. Value only arrives once term contracts deliver, two to three years after signing with the bulk after 2023, and once McArthur River restarts, which takes at least 9 months from a decision not yet signalled and which the price already assumes for about 2021. Because the company is a net buyer, a price rise in the near term lowers earnings, so the thesis does not suit a short-horizon holding. It suits an option-sized position in a long-horizon contrarian cyclical portfolio. That position needs a time stop at the FY2021 results, when Kazatomprom's cut through 2021 lapses, alongside the US$29.00 term-price stop, and each year of delay costs about 2.4-4.4% of market cap. The macro backdrop is benign and largely beside the point for reactor-driven demand, but the 2.8% recession reading does not cover the 2021-2024 payoff period. Three things remain open: what the NFWG recommends, the 2020 purchase and contract schedule, and the investor's own holding-period mandate, which is not in the evidence.

**Evidence it rests on**

- P70: The Q1 2019 MD&A adds about 25 Mlb of new long-term uranium sales, taking total commitments to about 150 Mlb including 2019 deliveries. It says deliveries under long-term agreements generally start two to three years after signing, so the bulk of the new volume is delivered after 2023. The Q3 2019 MD&A says long-term contracts usually begin delivering more than two years after they are finalized. The Q3 realized-price table shows how far the existing book follows the market. At a US$20 spot price it yields about US$27/lb in 2021-2022. At US$40 it yields US$40, and at US$60 it yields US$53 in 2021.
- P71: In July 2019 management said there is 'still a long way to go' before a McArthur River/Key Lake restart decision. The AIF puts the restart lead time at a minimum of 9 months after the decision. The technical report assumes 4 Mlb packaged in the restart year on a 100% basis, or 2,788 klb as the company's share, and 18 Mlb a year after that. Factor 15 found the share price already requires about a 2021 restart. Factor 16 found that each year of delay costs about C$120-210M after tax, 2.4-4.4% of market cap. Care and maintenance runs C$130-160M in 2019, of which the company's share at McArthur River/Key Lake is C$7-9M a month.
- P72: Guided 2019 uranium purchases are 21-23 Mlb, against 9.0 Mlb of the company's own production. In the Q3 2019 outlook a US$5/lb rise in spot and term prices moves Q4 revenue by +C$9M, adjusted net earnings by -C$4M and cash flow by -C$18M. In the February 2019 outlook the same rise gave +C$29M of adjusted net earnings.
- P4: The supply and policy supports behind the thesis have dates that cluster in 2020-2021. Kazatomprom's 20% cut is extended only 'through 2021'. The Russian Suspension Agreement quotas expire at the end of 2020. Ranger shuts in January 2021 and Cominak in March 2021. McArthur River/Key Lake's new collective agreement runs to 31 December 2022. Kazakhstan supplied 42% of 2018 world mine output.
- P5: The measured macro readings are real GDP +2.1%, recession probability 2.8%, VIX 12.6, Fed funds 1.83% and CPI 1.8%. Against those, the Shiller CAPE is 29.8x and the 10Y-2Y spread is only +0.17%. The stock's asset beta is 0.79. The filing says the company's customers 'continue to need uranium even during weak economic conditions'. It also expects material held by financial players to 'make its way back into the market' over time.

**Sources**

- 6-K filed 2019-05-01, EX-99.2
- 40-F filed 2019-03-29, Filing text
- 6-K filed 2019-11-01, EX-99.2

**It lacked**

- {"data": "Text of the US Nuclear Fuel Working Group's recommendations to the President (extended deadline about 9 November 2019) and the US Commerce position on (MISSING)
- {"data": "Cameco FY2019 results and 2020 outlook (due 7 February 2020): 2020 purchase volume, share priced at spot, new long-term contract volumes and delivery  (MISSING)
- {"data": "The investor's own portfolio mandate: target holding period, tolerance for a 2-4 year catalyst horizon, and position-size limits for option-type commo (MISSING)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

Neither of Homm's paradoxes applies in pure form. The company combines a great asset base (ore grades 100 times the world average, C$15-16/lb cost) with a weak business today (ROIC 3.4% against a 7.1% WACC, a 2.3% uranium gross margin, mostly purchased supply). The price capitalizes the assets' recovery rather than the business's weakness, so 'great company, bad long' fits only on the asset reading, and 'bad company, bad short' fails because the bad news is not in a price that sits above even the 2021-restart upside case. Whatever the quality, intrinsic value (USD 3.77 measured, USD 4.85 central, USD 8.62 upside) does not justify an investment at USD 9.25. The engine's NO_PARADOX label holds on owner economics, and the dossier's CONTRARIAN_PARADOX_SETUP pattern label is not supported. Still open: short-side crowding and borrow cost, where the assets sit on the industry cost curve, and full-cycle ROIC.

**Evidence it rests on**

- P73: The assets meet the 'great company' bar. McArthur River ore grades are 100 times the world average. The company's 69.805% share holds 273.6 Mlb of reserves at 6.91% U3O8 over a 23-year mine life, at a technical-report operating cost of C$14.97/lb. Cigar Lake holds 88.3 Mlb at 14.48% at C$15-16/lb. Total company-share proven and probable reserves are 467.1 Mlb, and the company controls about 25% of world UF6 primary conversion capacity.
- P74: The operating business is weak today. Measured ROIC is 3.4% against a 7.1% WACC, a spread of -3.7%, and the engine flags the company as a value destroyer. Uranium segment gross margin was 2.3% in 9M 2019 (C$17M gross profit on C$748M of revenue). The 2019 outlook has the company buying 21-23 Mlb against 9.0 Mlb of its own production. Care and maintenance on the idle mines costs C$130-160M, and that cost already sits inside the guided unit cost of C$39.50-41.50/lb, which leaves a spread of about C$3-5/lb against a C$44.70 realized price.
- P75: P/B of 0.97x makes the stock look like a 'bad company already priced cheap'. Book does not support that reading. FY2018 ROE was about 3.3% (C$166.3M on C$4,993.6M of equity) against an 8.09% cost of equity. About 20% of book (C$1,006.0M of C$4,993.6M) is a net deferred tax asset, which is worth something only if future Canadian taxable income materializes.
- P4: Whatever the quality, intrinsic value does not justify the price. Factor 15's central case, with a McArthur restart from 2024 at a 12% margin, gives USD 4.85 against USD 9.25 (-47.6%), and the measured DCF gives USD 3.77. Even the upside case (restart 2021, 16% margin, about USD 1.97B revenue) gives only USD 8.62 (-6.8%). By interpolation the price needs margins of about 16-17% on about USD 2.0B of revenue, against a 10-year median operating margin of -5.8%. The company's share of McArthur's pre-tax NPV8 is C$2.97bn for a 2020 restart and falls to C$1.21bn for a 2030 restart, and no restart decision has been made.
- P5: The usual danger in shorting an asset-rich miner is a takeover bid, and the law removes it. Under the ENL Reorganization Act and the articles, no non-resident may control more than 15% of the votes and no resident more than 25%; Factor 16 found a change of control would need an act of Parliament. The remaining upside risk for a short is repricing: the scenarios that reach or exceed the price (USD 8.62-10.98) all need an early, contract-backed restart. Short interest is UNAVAILABLE, and Factor 18 found no hedge correlating at 0.6 or more (best NXE 0.53).

**Sources**

- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Short interest as % of float and stock borrow fee for the shares (NYSE/TSX), late 2019", "question": "Bezieht sich die Analyse auf ein ... schlechtes  (UNAVAILABLE)
- {"data": "2019 global uranium production cost curve and incentive price (UxC/TradeTech or WNA), with the cost quartile of McArthur River, Cigar Lake and Inkai", (MISSING)
- {"data": "Company FY2009-FY2018 annual operating income and ROIC as filed in its 40-F filings, including the 2007-2011 high-price years", "question": "Ungeachte (UNAVAILABLE)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

The price already holds more than the recovery thesis. USD 9.25 equals +11.31% revenue growth in the schedule's first year, against the company's guided 2019 decline of about -12% and a contract book that shrinks in 2021-2023. On margins, that is equivalent to a restart around 2021 at roughly 17-19% margins, earlier than management's indeterminate suspension implies. Two further theses are also priced: a full CRA win, and book values that assume a restart. Because of that, good news has limited upside below a term price of about US$40, while restart deferral or a CRA setback could remove 11-50% of market cap. Still open: there is no analyst consensus, quarterly momentum, implied volatility or short interest, so the skew is read from the price inversion and the filings, not from estimate revisions or positioning.

**Evidence it rests on**

- P76: The engine inverted Factor 15's central DCF. The USD 9.25 price equals +11.31% revenue growth in year 1 of the schedule (2019), fading to +2.00% by year 10, with Factor 15's central margin path held (1.5% rising to 12%). Factor 15 itself puts year 1 at -13% and values the stock at USD 4.85. The company guides 2019 consolidated revenue to C$1,770-1,920M, against FY2018 consolidated revenue of C$2,091.7M. That is -8.2% to -15.4%, or -11.8% at the midpoint. Nine-month 2019 revenue was C$988.5M against C$1,260.3M, -21.6%. Both comparisons are consolidated IFRS revenue on the same basis. If the fade runs in a straight line (my assumption; the engine does not state the shape), the priced path compounds to roughly 1.9x the base by 2028, about USD 3.1B, against USD 1.61B in Factor 15's central case.
- P77: The contract book shrinks after 2020. Average uranium commitments are about 20 Mlb a year in the 40-F and 22 Mlb by Q3 2019, and 2019-2020 volumes are higher than 2021-2023. In the Q3 2019 sensitivity table, the 2021 realized price is US$27 at a US$20 spot price, US$40 at US$40 and US$53 at US$60. At the Q3 spot of US$25.68, Factor 14 interpolated about US$30.7 for 2021-2022, which is roughly C$40.5 at 1.32 and inside the 2019 unit-cost guide of C$39.50-41.50/lb. The term indicator is US$31.50. McArthur River/Key Lake is suspended for an indeterminate duration with no start-up date, and a restart needs at least 9 months of preparation. Factor 15/16 found that the price needs a restart around 2021.
- P78: A second thesis is also in the price: that the company wins its CRA dispute for all years. The company had paid or secured C$781M at YE2018 and C$783M at Q3 2019. If CRA applies its 2003-2012 methodology to every year through 2018, the 40-F estimates C$970M-1.07bn of required remittance or security, of which C$410-510M is still to come, and a related tax expense of about C$2.5bn. That is roughly 52% of the C$4.83bn market cap, undiscounted and before any treaty relief against the ~C$321M already paid abroad. Management expects to recover everything. The stock trades at 1.9x Factor 15's central value, and that value already leaves out both the C$303M CRA receivable (about USD 0.56/share) and any CRA loss.
- P4: The measured P/B of 0.97 looks undemanding, but the book it is measured against already assumes recovery. Q3 2019 equity of C$4,904.3M includes C$999.6M of deferred tax assets (20%), whose realization depends on future taxable income. At YE2018 the proportionate total assets of McArthur River (69.81%) and Key Lake (83.33%) were C$1,065.6M and C$537.2M, together C$1,602.8M or about 32% of YE2018 equity of C$4,993.6M. Both operations are idle. The suspensions that came before set a precedent: Rabbit Lake was written off in full (C$124M) in 2016 on its suspension, and the US assets were written down by C$184M in 2017. Against book excluding the deferred tax asset, the C$4.83bn market cap is about 1.24x (4,830 / 3,904.7).
- P5: On earnings the stock is expensive: trailing P/E 29.3x, EV/EBITDA 13.8x and a 9M 2019 net loss of C$54.4M. About USD 4.40 a share (48% of the price) sits above Factor 15's central value as option value. Even the upside case with a 2021 restart (USD 8.62) is below USD 9.25. The price is 15% above its 52-week low of USD 8.03 and 29% below its 52-week high of USD 13.04. For the rest of 2019, a US$5/lb rise in spot and term prices together changes revenue by +C$9M, adjusted net earnings by -C$4M and cash flow by -C$18M. In the February 2019 outlook the same move gave +C$29M of adjusted net earnings. Options-implied volatility and short interest are UNAVAILABLE.

**Sources**

- 6-K filed 2019-11-01, EX-99.2
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "I/B/E/S or FactSet consensus FY2019-FY2021 revenue and EPS estimates and analyst target prices for CCJ as of 2019-12-01, with 3-month revision history (MISSING)
- {"data": "Options implied volatility (30/90-day) and short interest % of float for CCJ on NYSE and TSX at 2019-12-01", "question": "Für sehr teuer (günstig) bew (UNAVAILABLE)
- {"data": "Delivery-year schedule of uranium sales commitments 2020-2023 (volumes, fixed vs market-related shares, floors and ceilings) and the 2020 purchase pla (MISSING)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The audit finds the strongest biases on the bullish side of the dossier's framing. The contrarian label and its catalysts rest on stale FY2018 data flattered by a 51% inventory release and a tax recovery. The P/B 'below book' signal is an FX-translation artefact (about 1.0 on consistent-date rates). The spot-price kill-factor has the wrong sign for a net buyer, and the sector inputs are measured on a fund that is about 95% non-uranium. Under the company's own CRA and price risk factors the long does not survive falsification, because both hit a price that already discounts a restart around 2021 and a CRA win. De-biasing the bear side (trough margins, about USD 0.6/share of omitted tax-loss shield, the CRA receivable) lifts the central value only to about USD 5.45-6.0, so the rejection of the long holds while the case for a short weakens. Still open: the NFWG content, market positioning and consensus, the tax-pool utilization schedule, and insider transactions (SEDI not covered).

**Evidence it rests on**

- P79: The figures behind the bullish framing all come from FY2018: the 40-F covers the period to 2018-12-31 and was filed 247 days before the analysis date. FY2018 FCF was USD 472.7M, 3.68x net income (measured). Inventories fell 51% to C$468M that year, and the tax line was a C$126.3M recovery that included the C$61M reversal of the CRA provision. The 9M 2019 interim accounts tell a different story: a net loss of C$54.4M, operating cash flow of C$252.8M against C$610.1M in 9M 2018, and a uranium segment gross margin of 2.3%. The engine flags the case as 'bullish call vs real ROIC<WACC value-destroyer flag' (ROIC 3.4% vs WACC 7.1%, is_value_destroyer=True). Beneish at -2.38 clears both the -1.78 and the -2.22 cut-offs that the dossier uses in different places.
- P80: For 2019 the company plans 9.0 Mlb of own production against 30-32 Mlb of deliveries and 21-23 Mlb of purchases. Its sensitivity to a +$5/lb move in spot and the term price together has changed sign over the year. The February outlook gave +C$102M revenue, +C$29M adjusted net earnings and +C$24M cash flow. The Q3 outlook for the remaining quarter gives +C$9M revenue, -C$4M adjusted net earnings and -C$18M cash flow. The engine's sector benchmark, NLR, holds 4.27% in the company and 0.7% in two other uranium names, so about 95% of it is not uranium mining (Factor 4). The engine's 'sector 1Y return -6.7%' and its macro correlations are measured on that fund.
- P81: Two management base cases anchor the valuation. (1) The McArthur River NPV of C$2.97bn uses a realized price of C$56.39/lb over 2020-2042, about US$42.7 at 1.32. That is 36% above the US$31.50 term indicator and 71% above the US$24.92 IMF spot (S3/FRED). (2) The AIF's material assumptions include that 'the Tax Court ruling will be upheld on appeal'. Under the CRA all-years scenario the company would owe C$970M-1.07bn in remittances, against C$783M already paid or secured. Factor 16 puts C$1.39-1.59bn outside what is paid or secured, which is 29-33% of the market cap of about C$4.83B. The company's own risk factor on this point is quoted below.
- P4: Revenue is mostly in USD and costs are mostly in CAD. The Q3 sensitivity: a one-cent weaker CAD adds about C$6M of revenue, C$3M of adjusted net earnings and C$3M of cash flow, and 2019 is hedged at 1.26-1.28. The stock is quoted in USD at 9.25 (market cap USD 3.66B), but the accounts are in CAD. YE2018 equity of C$4,993.6M at the YE2018 rate of about 1.36 is about USD 3.67B, a P/B of about 1.00. Q3 2019 equity of C$4,904.3M at 1.32 is USD 3.72B, a P/B of about 0.99. The engine's P/B of 0.97 only results from translating YE2018 book at about 1.32. About 20% of book (C$1,006M) is a deferred tax asset. On governance, non-resident votes are capped at 25% of votes cast. At the 2019 AGM about 215.1M votes were cast before the reduction and 79.3M were counted after it. On a reading where the cap binds exactly, non-residents cast about 72% of the votes and each non-resident share counted as about 0.13 of a vote.
- P5: This premise tests the bearish verdict itself. Tax losses carried forward total C$2,809.9M: Canada C$1,436.9M (expiring 2030-2038), US C$271.5M and other C$1,101.5M; C$987.6M of the total carries no recognized benefit. The deferred tax asset is C$1,006.0M, of which C$499.2M relates to losses and C$245.2M to PP&E. Factor 15's central DCF taxes all EBIT at the 26.9% statutory rate and excludes the deferred tax asset and the C$303.2M CRA receivable. The central case's 10-year EBIT sums to about USD 900M (USD 21-194M a year). The tax on that EBIT, discounted at 7.1%, is about USD 144M, or about USD 0.36 a share on 395.8M shares. The remaining Canadian losses plus the PP&E tax pool would shelter about four more years of the terminal EBIT of about USD 200M, worth about USD 0.25 a share. The bull counter-case from the filings: about 150 Mlb of sales commitments (+25 Mlb in 2019), the best contracting pipeline 'since before 2011', UxC's 1.9 billion lb of uncovered requirements to 2035, Kazatomprom's cut through 2021, and the closures of Ranger and Cominak in 2021.

**Sources**

- 40-F filed 2019-03-29, Filing text
- 6-K filed 2019-11-01, EX-99.2

**It lacked**

- {"data": "Content of the US Nuclear Fuel Working Group report to the President (deadline extended past 2019-11-09), and the status of renewal of the Russian Sus (MISSING)
- {"data": "Short interest as % of float, cost to borrow, and sell-side consensus EPS/target distribution for CCJ at 2019-12-01", "question": "Wurden sämtliche In (UNAVAILABLE)
- {"data": "Canadian taxable-income forecast and loss/tax-pool utilization schedule by jurisdiction (behind the C$1,006M deferred tax asset and the C$1,436.9M of  (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

The evidence answers Homm's question with no. At USD 9.25 the long's expected return is negative before any hurdle (-47.6% to USD 4.85; -40% to -51% probability-weighted). That works out to a Jensen's alpha of about -14 to -20pp a year against the 8.09% CAPM return if convergence takes 5-10 years. The 0.79 beta shows only that most of the risk is idiosyncratic. It does not show lower volatility: with no index correlation measured above 0.50, total volatility is likely about 1.6x the market's or more, and CRA, Inkai and flood gap risk sit outside it. The only possible source of alpha, the restart option, is already in the price. The inverse short has positive alpha on value but is neither high-probability (about 25%) nor low-volatility. Still open are the stock's measured realized volatility and S&P correlation, its implied volatility, borrow cost, and how long the value gap would take to close.

**Evidence it rests on**

- P82: The engine measures an expected return of -47.6% to the resolved target (USD 4.85 against USD 9.25). Point 22's probability-weighted values of USD 4.50-5.55 imply -51% to -40%. The required return for a 0.79-beta stock is 8.09% a year: 1.78% + 0.79 x 7.95%, taken from the engine's WACC basis. Annualizing the gap to USD 4.85 gives -12.1% a year if it closes over 5 years and -6.25% a year over 10 years ((4.85/9.25)^(1/5) and ^(1/10)). Adding the CAD 0.08 dividend, about 0.66% on a C$12.21 price at 1.32, leaves Jensen's alpha at about -19.5pp a year over 5 years (-11.4% - 8.09%) and -13.7pp a year over 10 years (-5.6% - 8.09%). Factor 7's best top-down case of +3.9% used the 52-week high as its bull target rather than a value, and even that falls 4.2pp short of the 8.09% hurdle.
- P83: The engine's label LOWER_VOLATILITY_THAN_MARKET rests on beta (0.79), and beta measures only systematic co-movement. The highest correlation measured with any index is XLE at 0.50, with NLR at 0.35; the stock's correlation with the S&P 500 itself was not measured. Since beta = rho x sigma_stock / sigma_market, the stock's volatility is (0.79 / rho) x market volatility. If its S&P correlation is no higher than 0.50 (an assumption, not a measurement), its volatility is at least 1.58x the market's. The 52-week range of USD 8.03-13.04 has the high 62% above the low, a span equal to 54% of the current price. Factor 18 found that even the best hedge candidate, NXE at 0.53, leaves about 85% of the stock's volatility in place. The filing describes the commodity as volatile.
- P84: Beta does not cover three jump risks. (1) The filing's CRA all-years scenario: about C$8.4B of reassessed income and a tax expense of about C$2.5B (C$2.6B in the Q3 2019 MD&A), roughly USD 1.9-2.0B at 1.32 and about half of the USD 3.66B market cap; C$783M of it is already paid or secured, and the Federal Court of Appeal ruling is expected around late 2020. (2) JV Inkai, carried at C$250.7M with no political-risk insurance. (3) Water inflows at McArthur River and Cigar Lake, which the filing calls generally not insurable. Point 26 found that a full CRA win is already in the price.
- P4: The only identifiable reason the long could beat the index is the McArthur River/Key Lake restart option. Point 26 puts about USD 4.40 a share, 48% of the price, above Factor 15's central value as option value. The price already corresponds to a restart around 2021 at roughly 17-19% margins, and Point 22 puts the chain behind it at about 5-10%. Management says a restart is far off. With 9.0 Mlb of own production against 21-23 Mlb of purchases, the Q4 2019 outlook says adjusted net earnings and cash flow move opposite to the uranium price. A US$5/lb rise changes adjusted net earnings by -C$4M and cash flow by -C$18M.
- P5: Read in reverse, the value gap gives the inverse short positive expected alpha, roughly +13.7 to +19.5pp a year if the stock converges to USD 4.85 over 5-10 years. Point 22 puts the probability of reaching USD 4.85 before a 3:1 buy-stop at USD 10.72 at about 25%, a risk-adjusted ratio of about 1.0:1. That buy-stop sits inside the 52-week range (high USD 13.04). The NFWG report was overdue at the analysis date, and a McClean Lake stoppage is possible from about January 2020. Borrow fee and short interest are UNAVAILABLE. Management reports its strongest contracting pipeline since before 2011, and Factor 18 found contract floors holding the US-dollar realized price up 3% while spot fell 4%.

**Sources**

- Active Share & Factor Tilts Engine -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures an expected return of -47.6% to the resolved target (USD 4.85 against USD 9.25). Point 22's probability-weighted values of USD 4.50-5.55 imply -51% to -40%. The required return for a 0.79-beta stock is 8.09% a year: 1.78% + 0.79 x 7.95%, taken from the engine's WACC basis. Annualizing the gap to USD 4.85 gives -12.1% a year if it closes over 5 years and -6.25% a year over 10 years ((4.85/9.25)^(1/5) and ^(1/10)). Adding the CAD 0.08 dividend, about 0.66% on a C$12.21 price at 1.32, leaves Jensen's alpha at about -19.5pp a year over 5 years (-11.4% - 8.09%) and -13.7pp a year over 10 years (-5.6% - 8.09%). Factor 7's best top-down case of +3.9% used the 52-week high as its bull target rather than a value, and even that falls 4.2pp short of the 8.09% hurdle.
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Daily total returns of CCJ (NYSE) and the S&P 500 over the 252 trading days to 2019-12-01, giving the stock's realized volatility and its correlation  (MISSING)
- {"data": "CCJ listed option chain at 2019-12-01: 3-month and 12-month implied volatility and put/call skew", "question": "Werde ich mit hoher Wahrscheinlichkeit (UNAVAILABLE)
- {"data": "Stock borrow fee and short interest (% of float) for CCJ at 2019-12-01", "question": "Werde ich mit hoher Wahrscheinlichkeit ein Alpha gegenüber dem b (UNAVAILABLE)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

I have no legal information edge. Cameco is a US$3.66B large cap listed on the TSX and NYSE, with two credit ratings, quarterly public calls and technical reports on its material assets, so everything in its filings is already priced. Disclosure is candid on the risks the company chooses to quantify, but the decisive variable, the confidential contract book, is visible only to management, customers and the rating agencies, and industry prices reach outside investors only through management's citations of UxC and TradeTech. The analysis's distinctive findings (net-buyer earnings that move against price, the cross-document inconsistencies) come from closer reading of public documents, not from new information. Whether the market has missed them cannot be tested without coverage and positioning data, and no competitive verification with unions, utilities or policymakers was done. Following Homm's link between edge and size, any position stays at most at starter size.

**Evidence it rests on**

- P85: Cameco is a widely followed company. The engine measures a US$3.66B market cap on 395.8M shares. The stock is listed on both the TSX and the NYSE. DBRS and S&P both rate its debt. Every quarter it runs an earnings call open to all investors and the media. In the 12 months to the analysis date it put out a 40-F, 12 6-Ks with four full quarterly MD&As, a proxy circular, and NI 43-101 technical reports for McArthur River (March 2019) and Inkai (January 2018). The dossier does not give the number of sell-side analysts, consensus estimates, short interest or options-implied volatility (all MISSING or UNAVAILABLE).
- P86: The variable that matters most for valuation is the contract book: how fast the realized price, US$32.05/lb in 9M 2019 against US$25.83 average spot, falls back toward market, and where the floors and ceilings sit. That book is hidden by design. The technical report says the commercial terms of the sales contracts are confidential. The TEPCO arbitration ran under a confidentiality order, and the award was US$40.3M against a claim of about US$700M. The AIF also states that DBRS and S&P receive 'confidential, in-depth information' for their ratings. Outside investors see the book only through the realized-price sensitivity table, which the company itself says 'is not a forecast'.
- P87: No exchange sets the uranium price. The industry prices this dossier relies on (spot US$25.68, term US$31.50, term volume 68 Mlb in 9M 2019 against 58 Mlb a year earlier) are UxC and TradeTech figures quoted by the company. The only independent price series the engine has is the IMF monthly price on FRED (PURANUSDM), at US$24.92/lb. Management says its own trading 'gives us insight into underlying market fundamentals', and in Q3 2019 it said it had not seen this level of prospective business 'since before 2011'. Over the same period the term price was flat at US$31.50.
- P4: This analysis did not do Homm's competitive verification: no contact with employees, suppliers, customers, unions or anyone else outside management. The gap matters most in three places in the next six months. First, the McClean Lake mill, the only mill for Cigar Lake, which is the company's only controlled producing mine at 9 Mlb a year. Its union rejected a tentative agreement and went to conciliation on 15 October 2019, so a legal stoppage is possible from about early January 2020. Second, the NFWG trade report, now past its extended deadline. Third, utilities' contracting intentions.
- P5: This analysis did surface some less obvious points. With McArthur River idle, the company is a net buyer, guiding 21-23 Mlb of purchases against 9 Mlb of production, so in Q4 2019 its earnings move against the uranium price. A US$5/lb rise is guided at -C$4M of adjusted net earnings and -C$18M of cash flow. There are also unreconciled figures across documents: US sales of 36% of volume in the AIF against 25% in the July 2019 6-K, and a CRA all-years tax figure of C$2.5B in the AIF against C$2.6B in note 21. And the price implicitly assumes a restart around 2021. All of these come from the company's own published documents.

**Sources**

- 40-F filed 2019-03-29, Item 15: Exhibits and Material Contracts
- 6-K filed 2019-04-01, EX-2
- 40-F filed 2019-03-29, Filing text

**It lacked**

- {"data": "Sell-side analyst coverage count, consensus EPS and target-price estimates (I/B/E/S or equivalent) and institutional ownership for Cameco at November  (MISSING)
- {"data": "Independent term-contracting evidence: EIA 2019 Uranium Marketing Annual Report and UxC/TradeTech term-contract volume and price reports, plus legally (MISSING)
- {"data": "Status of the McClean Lake mill collective bargaining (Orano and the bargaining unit) and of the NFWG report, from parties other than Cameco managemen (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

No: at USD 9.25 the position does not fit a core-position structure. Systematically it is small. Beta 0.79 adds only about 0.04 to portfolio beta at a 5% weight, and no related name correlates above 0.53. Its risk contribution is dominated by uninsured, company-specific jump risk: the CRA all-years scenario is about half the market cap, and JV Inkai has no political-risk insurance. Its probability-weighted return of -40% to -51%, and even Factor 7's +3.9%, fall short of the 6.3% excess-return hurdle its beta implies, so the low-beta diversification lowers rather than raises the book's risk-adjusted return. The structure should therefore hold 0%, or at most about 1% as a documented satellite sized on the gap loss, and the name serves neither as a short-quote instrument nor as a clean uranium sleeve. Still open: the actual book, its target structure and short quota, the stock's total volatility and its correlations with real holdings and with the uranium price; the beta used here is only a market proxy.

**Evidence it rests on**

- P88: The engine measures a beta of 0.79 against the market, not against a real book. Factor 18's 252-day search found no peer or fund at a correlation of 0.6 or more with the stock: NXE +0.53, XLE +0.50, NLR +0.35, UUUU +0.29, UEC +0.24, LEU +0.16, URG +0.13. The filing calls the company a single-industry business: Cigar Lake is its only controlled mine in production, and its 2019 share is 9 Mlb. At Homm's 5% core weight the position would add 0.79 x 5% = 0.040 to portfolio beta. If it replaced a beta-1.0 holding of the same size, book beta would change by 0.05 x (0.79 - 1.00) = -0.011.
- P89: The engine's own CAPM inputs put the required return at 8.09%: the 10-year Treasury at 1.78% plus beta 0.79 x a market risk premium of 7.95%. That is a 6.28% excess-return hurdle for an asset with this beta. Expected returns from earlier steps: Point 22's probability-weighted value is USD 4.50 (-51%) on conservative weights and USD 5.55 (-40%) with doubled restart odds. Factor 7's top-down scenario return is +3.9%, about 2.1% above the 10-year yield. If the forward market premium were half the historical 7.95%, which Factor 5's CAPE of 29.8x would justify, the hurdle would still be 0.79 x 3.98% = 3.1%.
- P90: The filing's CRA scenario is a related tax expense of about C$2.5B (C$2.6B in the Q3 2019 MD&A). At 1.32 USD/CAD that is about USD 1.89-1.97B, or 52-54% of the USD 3.66B market cap. Against that, about C$321M has already been paid abroad and C$783M paid or secured with CRA. The Federal Court of Appeal ruling is expected around late 2020. JV Inkai, carried at C$250.7M, has no political-risk insurance. The engine's stop is 10.1% below the price (USD 8.32).
- P4: The macro inputs (CAPE 29.8x, 10Y-2Y +0.17%, VIX 12.6) are the kind of late-cycle setting in which Homm would raise a total-return book's short quota. As a short, though, the stock offsets only 0.79 of market exposure per dollar. Point 22 found the inverse short reaches only about 1:1 risk-adjusted, needs a buy-stop at USD 10.72 inside the USD 8.03-13.04 range, and has no borrow cost available. Its link to the commodity is also inverted in the near term: for Q4 2019 a +$5/lb move in spot and term prices gives +C$9M revenue but -C$4M adjusted net earnings and -C$18M cash flow, because purchases of 21-23 Mlb far exceed own production of 9 Mlb.

**Sources**

- 40-F filed 2019-03-29, Filing text
- Stress-Testing & Value-at-Risk Engine -- DERIVED_METRIC (computed by this engine, not quoted): The engine's own CAPM inputs put the required return at 8.09%: the 10-year Treasury at 1.78% plus beta 0.79 x a market risk premium of 7.95%. That is a 6.28% excess-return hurdle for an asset with this beta. Expected returns from earlier steps: Point 22's probability-weighted value is USD 4.50 (-51%) on conservative weights and USD 5.55 (-40%) with doubled restart odds. Factor 7's top-down scenario return is +3.9%, about 2.1% above the 10-year yield. If the forward market premium were half the historical 7.95%, which Factor 5's CAPE of 29.8x would justify, the hurdle would still be 0.79 x 3.98% = 3.1%.

**It lacked**

- {"data": "Holdings, weights, daily returns, current short quota and target position-count limits of the portfolio this position would join", "question": "Passt  (MISSING)
- {"data": "CCJ 252-day realized daily volatility and its correlations with the S&P 500 and with the UxC spot and long-term uranium price indicators to 2019-12-01 (MISSING)
- {"data": "CCJ listed option chain at 2019-12-01: implied volatility and put premiums for expiries after the NFWG publication and the late-2020 Federal Court of  (UNAVAILABLE)
