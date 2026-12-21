# ENGINE -- CenterPoint Energy, Inc. (CNP:XNYS), as of 2021-06-30

*The engine's analysis, from its run's own record (`reports/phase4_outside/CNP_2021-06-30/report_data.json`), laid out step by step in the layout of the case reports (a company outside the six cases: there is no Homm report to set it beside): Homm's question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4_outside/CNP_2021-06-30/`, commit c902c55, COMPLETE, 105 min |
| Model calls | 44 (from the step cache: 42) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype NEUTRAL_MARKET_PERFORMER; long candidate: False |
| Price, target, stop, CRV | USD 24.52; target 25.14 (HISTORICAL_PE_BAND); stop 26.97; CRV -0.25 |
| Dominant catalyst (engine's hypothesis) | The next state general rate case order or settlement. The docket date is not in the input and must be verified. Book equity is about USD 8.73B (USD 13.53B market cap / 1.55x P/B). At 20.3x forward P/E, forward earnings are about USD 667M, an implied forward ROE of about 7.6%. Published 2020 rate-cas |
| Kill factor (engine's hypothesis) | An adverse rate order that locks in under-earning, such as an allowed-ROE cut, a material capex disallowance or a rate freeze, combined with a forced equity issuance. Consolidated ROIC is already only 5.8%, FCF is -USD 601M and D/E is 1.61. Under those conditions new equity would be issued against s |
| The independent check on Factors 1-20 | {'PASSED': 4, 'RESOLVED': 3, 'FLAGGED': 13} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: PASSED

**Conclusion**

The engine labels the regime STAGFLATION on the strength of CPI +4.9%. The growth indicators contradict the stagnation half: GDP +6.4%, unemployment falling from 6.7 to 5.8, and rising orders, sentiment and curve spread. The trajectory reads as Homm's early-to-middle upswing just past a trough, with inflation arriving early. In that phase utilities lag, so the industry faces a relative headwind from sector rotation and from the inflation and discount-rate channel. Two tailwinds partly offset it: very loose credit (Baa-10Y spread 1.87pp vs 2.94pp a year earlier, banks easing) that cheaply funds capex-driven rate-base growth, and commodity-driven reflation of the Gulf Coast economy. The evidence leaves open how large the relative lag is, since no S&P comparison or regional unemployment data are available, and how Texas resolves its post-storm reform and securitization questions, which matter more for this industry's regional wind than the macro cycle does.

**Evidence it rests on**

- P1: The engine measures the regime as STAGFLATION. That label rests on CPI YoY of +4.9%. Over six months the regime moved from CRISIS to EXPANSION (3 months ago) to STAGFLATION, and every leading series improved: unemployment fell from 6.7 to 5.8, new orders rose from 71,619 to 75,195, UMCSENT rose from 80.7 to 85.5, and the 10y-2y spread widened from 1.0 to 1.2pp. Real GDP growth reads +6.4%, the recession probability is 0.9%, business inventories are up a normal 1.3% YoY, VIX is 15.8 and the Fed funds rate is 0.06%. NBER had dated the contraction from 2020-03 and had not yet dated its trough. The sector ETF (XLU) returned +7.0% over one year. The dossier gives no S&P 500 return for the same window, so XLU's performance relative to the market cannot be measured here.
- P2: CPI inflation is +4.9% YoY and the global commodity input index is +19.0% YoY. The Fed funds rate is still at 0.06%, M2 is up 13.8% and the yield curve has steepened to +1.20pp. The Moody's Baa yield stands at 3.36%. The industry's revenues are set by regulators on test-year cost analyses, and the filing itself warns of the mismatch.
- P3: The credit cycle is loose and still loosening. Banks were net easing C&I lending standards at -15.1% in the 2021-04 survey, after net tightening of +5.5% in 2021-01. The Baa-10Y spread is 1.87pp on 2021-06-29, against 2.94pp a year earlier. The Chicago Fed NFCI is -0.72, looser than average. The industry is highly capital intensive. This company alone has $13.4B of debt outstanding and a 2021-2025 capex plan that its own estimates put at $3.0-3.8B per year.
- P4: The global commodity input index is up 19.0% YoY. The filing ties its Houston service territory's growth to energy prices and notes that Houston has an above-average share of energy-sector employment. Management guides to approximately 2% residential meter growth for Houston Electric. However, Houston Electric's Q1 2021 throughput was 19,739 GWh against 20,102 GWh a year earlier (-2%). Residential throughput rose 7% (5,701 vs 5,351 GWh), so non-residential load fell by about 5%. The filing attributes C&I demand weakness to COVID-19, and the February storm imposed ERCOT-mandated outages in the same quarter.
- P5: The February 2021 winter storm was an industry-wide shock to the regional gas and power markets. Wholesale electricity prices hit their maximum allowed limit in ERCOT. The filing reports an incremental $2.5B gas spend over plan between February 12 and 22, inclusive of $2.3B at CERC. The 10-Q later revised this to about $2.2B. The filing also records calls to reform the Texas electric market, including whether it should remain governed by ERCOT. The 10-Q shows securitization bills passed in Arkansas and Oklahoma and one progressing in Texas.

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures the regime as STAGFLATION. That label rests on CPI YoY of +4.9%. Over six months the regime moved from CRISIS to EXPANSION (3 months ago) to STAGFLATION, and every leading series improved: unemployment fell from 6.7 to 5.8, new orders rose from 71,619 to 75,195, UMCSENT rose from 80.7 to 85.5, and the 10y-2y spread widened from 1.0 to 1.2pp. Real GDP growth reads +6.4%, the recession probability is 0.9%, business inventories are up a normal 1.3% YoY, VIX is 15.8 and the Fed funds rate is 0.06%. NBER had dated the contraction from 2020-03 and had not yet dated its trough. The sector ETF (XLU) returned +7.0% over one year. The dossier gives no S&P 500 return for the same window, so XLU's performance relative to the market cannot be measured here.
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Texas and Houston-MSA unemployment rate (BLS LAUS) and the global unemployment rate, point-in-time to 2021-06-30", "question": "Wie entwickelt sich di (MISSING)
- {"data": "S&P 500 one-year total return and sector-ETF fund flows (XLU versus cyclical sector ETFs) to 2021-06-30", "question": "Bietet das aktuelle Marktumfeld (MISSING)
- {"data": "US corporate profits after tax as a share of GDP or national income (FRED/NIPA), latest vintage as of 2021-06-30", "question": "Wie entwickeln sich di (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The relevant market is not the US population. It is a fixed-territory regulated franchise: about 2.6 million Houston electric meters growing about 2.5% a year, and about 4.7 million gas customers growing about 1-1.7% a year, both well above the decelerating 0.41% national proxy. Network demand roughly equals supply, and growth rests on regional migration and housing. The filing describes long-run per-customer use as flat to slowly declining, but 2020's per-customer drop cannot be read as proof of saturation, because a mild winter (HDD 72% vs 96%) and COVID (-$31M at Houston Electric) drove it. The secular trend is decarbonization: a transmission tailwind for electric from solar interconnections, and a headwind for gas from city bans led by Minneapolis. The February 2021 storm exposed a supply shortfall in ERCOT, which is a reform and counterparty risk rather than a demand problem. Left open: the filing says nothing about the customer base's age, gender or psychological health. Without weather-normalized usage, metro migration data or ERCOT's load forecast, neither the long-run growth rate nor the degree of per-customer saturation can be verified independently of management's 2% trend statement.

**Evidence it rests on**

- P4: The company's core market is the Houston/Galveston transmission and distribution franchise, and it is growing much faster than the national population proxy. Houston Electric's metered customers rose from 2,534,286 to 2,599,827 in 2020 (+2.6%). Residential meters rose from 2,243,188 to 2,303,315 (+2.7%). The 10-Q shows the pace held: 2,615,917 metered customers at 2021-03-31 against 2,552,739 a year earlier (+2.5%). The engine's US population driver reads +0.41%, down from 0.80% five years ago, with a 10-year mean of 0.69%. The addressable market is the certificated territory itself: about 2.6 million metered customers served through about 64 REPs.
- P5: Houston Electric's 2020 throughput rose 1.7% (93,768 vs 92,180 GWh), below its 2.6% customer growth. Delivered energy per metered customer therefore fell about 0.8%, from roughly 36.4 to 36.1 MWh. This one-year figure does not isolate an efficiency trend, for three reasons. (1) Weather cut both ways: the winter was mild (heating degree days at 72% of normal vs 96% in 2019) while the summer was slightly hotter (cooling degree days at 110% vs 106%). (2) The filing books net unfavourable Houston Electric revenue variances of -$7M for 'Weather impacts and other usage' and -$31M for 'Impacts of COVID-19'. (3) Residential use per residential meter was about flat (≈13.56 vs 13.52 MWh; residential GWh +3.0% against meters +2.7%), so the per-customer decline sits in the non-residential classes, the ones COVID hit. Gas shows the same confound. CERC throughput fell 11% (427 vs 480 Bcf) with heating degree days at 91% of normal vs 101%, yet CERC books +$2M for 'Weather and usage' margin against -$22M for COVID. The filing's long-term statement is that national per-customer consumption has declined but that 'the trend toward lower usage has slowed'. For the Indiana and Ohio gas utilities it says average consumption has tended to decline as efficient appliances and conservation programs spread. The filing gives no weather-normalized usage series.
- P6: In February 2021, demand exceeded supply in the Texas wholesale market. ERCOT serves about 90% of Texas power demand. During the winter storm, generation fell short of demand and ERCOT ordered controlled outages. On some days more than a million residents in Houston Electric's territory were without power. Wholesale prices hit their cap, putting stress on the REPs that pay Houston Electric. Of Houston Electric's $210M of billed REP receivables at year-end 2020, 31% was owed by NRG affiliates and 16% by Vistra affiliates. Indiana's market is the opposite case: Indiana Electric showed 1,243 MW of supply against a 984 MW summer peak, a 26% reserve margin, with 730 MW of coal slated for replacement.
- P4: Decarbonization is the industry's secular trend, and it pulls the electric and gas markets in opposite directions. It is also the nearest the filing comes to Homm's 'cultural preferences' question. On the electric side it is a tailwind: in December 2020 Houston Electric applied to build a 345 kV line to the planned 610 MW Space City Solar facility, estimated at $23M-71M. On the gas side it is a headwind: cities in the gas footprint are adopting bans on new gas facilities, and Minneapolis has set goals to reduce reliance on fossil gas. Minnesota has 890,674 gas customers, 19% of the 4,678,332 total and the second-largest gas jurisdiction after Texas. The filing adds that Minnesota cities may seek authority to set enhanced energy standards.
- P5: The demographic driver the filing can actually evidence is income and employment, and in Houston both are concentrated in the energy sector. In Q1 2021, Houston Electric's residential throughput rose 7% (5,701 vs 5,351 GWh) while total throughput fell 2% (19,739 vs 20,102 GWh). The filing quantifies a -$12M COVID usage drag for the Electric segment in that quarter. Part of the residential rise is weather: Houston heating degree days were 104% of normal vs 68% a year earlier, a period that included the February storm, and Houston Electric books +$6M for 'Weather impacts and other usage'. For full-year 2020, COVID impacts were -$40M for Electric and -$25M for Natural Gas. At the analysis date the macro backdrop is supportive: real GDP +6.4% YoY and the commodity input index +19% YoY.

**Sources**

- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Census Bureau Houston-The Woodlands-Sugar Land MSA (and Minneapolis MSA) annual population growth and net domestic migration, 2010-2021", "question":  (MISSING)
- {"data": "ERCOT Capacity, Demand and Reserves (CDR) report: 10-year peak load forecast and planning reserve margin as of May 2021", "question": "In welche Phase (MISSING)
- {"data": "Weather-normalized throughput per customer by segment and customer class (Houston Electric, CERC gas jurisdictions), 5-10 year history", "question": " (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Central banks were flooding the system with liquidity (Fed funds 0.06%, M2 +13.8%, composite +13.83pp), but that money rotated into cyclicals and out of utilities: XLU lost -1.9% of net assets (rank 7 of 11) and trailed SPY by -32.4pp. The industry's trailing peer-median P/E of 34.7x is above the 32.5x market multiple. With negative flows and a multiple that is not low, Homm's condition for counting a re-rating in the industry's favour is not met, and an earnings yield below the Baa yield points to de-rating risk instead. Private transaction marks, notably the gas LDC sale at 2.5x rate base, offer a counterweight on asset value. The company is a franchise-protected wires intermediary with no significant disintermediation to date, but post-storm regulatory restructuring in Texas is the open reintermediation risk. Still unanswered are April to June 2021 flows, industry-wide deal and PE volume, and peer forward multiples.

**Evidence it rests on**

- P7: The Fed held the funds rate at 0.06% while M2 grew +13.8% YoY, giving a real monetary-liquidity composite of +13.83pp (LIQUIDITY_INFLOW). That money did not reach utilities. XLU had a net outflow of -224.3M USD in the quarter to 2021-03-31, equal to -1.9% of its 11.96bn net assets. By month the flow was +114.2M, -647.2M and +308.7M. XLU ranked 7 of 11 US sector ETFs. The leaders were cyclicals: XLF +23.9%, XLE +20.3%, XLB +18.2% and XLI +10.5%. Over one year XLU returned +7.0% against +39.4% for SPY, a gap of -32.37pp. CPI ran at 4.9% YoY and the 10Y-2Y curve was +1.20%. The N-PORT quarter is 91 days old on the analysis date (filed 2021-05-28), so April to June flows are not observed.
- P8: The industry's trailing P/E is not low. The Utilities - Regulated Electric peer median is 34.7x across five peers: EXC 39.9x, SO 19.0x, NEE 34.7x, D 73.6x and EIX 26.8x. DUK and PCG had no positive trailing P/E and are excluded. That median is above the S&P 500 trailing P/E of 32.5x, with CAPE at 36.5x. The implied peer earnings yield is about 2.9% (1/34.7x), below the Moody's Baa corporate yield of 3.36%. Two of seven large peers had no positive earnings, and D at 73.6x is an outlier, so the median rests on depressed or distorted 2020 earnings. No peer forward P/E is available.
- P9: Private and transaction money is pricing regulated utility assets well above where public flows suggest. On 2021-04-29 the company agreed to sell its Arkansas and Oklahoma gas LDCs to Summit Utilities for $2.15B gross, or $1.725B net of about $425M of storm gas costs. Management's investor slides put this at 2.5x 2020 rate base and 38.0x 2020 earnings. Other deals in the window: Infrastructure Services sold for $850M to PowerTeam Services; Energy Services sold for about $365M to a subsidiary of Energy Capital Partners, LLC; and the Energy Transfer–Enable merger was signed. In May 2020, Elliott International/Elliott Associates and BEP Special Situations took $724M of Series C preferred (convertible at $15.31) and $673M of common at $16.08 in private placements. The 2.5x rate-base multiple is an enterprise-level measure and cannot be set against the company's equity P/B of 1.55x. The dossier has no industry-wide deal volume figure.
- P4: Capital is being withheld from coal-exposed utility balance sheets and directed into renewable generation that connects to the wires network. Indiana Electric has 1,167 MW of installed generating capacity, of which 1,000 MW (about 86%) is coal-fired, 163 MW gas-fired and 4 MW solar. The 10-K states that some lenders refuse to finance the company because that generation relies substantially on coal. The same filing reports Minneapolis-area initiatives against new gas service. Meanwhile third-party capital is funding renewables that need the company's wires. EDF Renewables' planned 610 MW Space City Solar facility requires a new Houston Electric 345 kV line ($23M-$71M). A Capital Dynamics/Tenaska 300 MW Posey County solar array is to be sold to Indiana Electric under a February 2021 BTA.
- P5: The company is itself the intermediary in its value chain. Houston Electric owns no generation and makes no energy sales. It carries power from third-party generators to about 64 REPs, which serve 2.6 million metered customers. The 10-K says there are no other T&D utilities in its service area. It also says distributed generation 'has not been a significant factor to date,' though gas marketers on interstate pipelines may bypass the gas LDC facilities to reach commercial and industrial customers. After the February 2021 storm, officials called for restructuring of the Texas market, including how roles are divided among generators, TDUs and REPs. Within months all three PUCT commissioners and the ERCOT CEO had left.

**Sources**

- Yahoo Finance Sector ETF (XLU) -- DERIVED_METRIC (computed by this engine, not quoted): The Fed held the funds rate at 0.06% while M2 grew +13.8% YoY, giving a real monetary-liquidity composite of +13.83pp (LIQUIDITY_INFLOW). That money did not reach utilities. XLU had a net outflow of -224.3M USD in the quarter to 2021-03-31, equal to -1.9% of its 11.96bn net assets. By month the flow was +114.2M, -647.2M and +308.7M. XLU ranked 7 of 11 US sector ETFs. The leaders were cyclicals: XLF +23.9%, XLE +20.3%, XLB +18.2% and XLI +10.5%. Over one year XLU returned +7.0% against +39.4% for SPY, a gap of -32.37pp. CPI ran at 4.9% YoY and the 10Y-2Y curve was +1.20%. The N-PORT quarter is 91 days old on the analysis date (filed 2021-05-28), so April to June flows are not observed.
- Yahoo Finance S&P 500 ETF (SPY) -- DERIVED_METRIC (computed by this engine, not quoted): The industry's trailing P/E is not low. The Utilities - Regulated Electric peer median is 34.7x across five peers: EXC 39.9x, SO 19.0x, NEE 34.7x, D 73.6x and EIX 26.8x. DUK and PCG had no positive trailing P/E and are excluded. That median is above the S&P 500 trailing P/E of 32.5x, with CAPE at 36.5x. The implied peer earnings yield is about 2.9% (1/34.7x), below the Moody's Baa corporate yield of 3.36%. Two of seven large peers had no positive earnings, and D at 73.6x is an outlier, so the median rests on depressed or distorted 2020 earnings. No peer forward P/E is available.
- 8-K filed 2021-05-06, EX-99.2

**It lacked**

- {"data": "SEC Form N-PORT net flows for XLU and the 10 other US sector ETFs for the quarter ended 2021-06-30", "question": "Welche Sektoren-ETFs erhalten am mei (MISSING)
- {"data": "Industry-wide US regulated utility M&A deal volume and private-equity/infrastructure-fund investment in regulated utilities, 2019-2021 (e.g., S&P Glob (MISSING)
- {"data": "Consensus forward (2021E) P/E for the Utilities - Regulated Electric peer set (EXC, DUK, SO, PCG, NEE, D, EIX)", "question": "Steht ein De- bzw. Re-Ra (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

All five measured sector correlations are weak: average |r| is 0.058, and the strongest is CPI at -0.132. The stagflationary backdrop (favourability -0.40) therefore passes almost nothing to the SHORT, as the measured product of -0.005 shows. Inflation and yields lean slightly in the short's favour and M2 slightly against, and none of them is a basis for sizing. The correlations that matter are driven by events. The February 2021 gas-price shock (about $2.2B incremental on the 10-Q's revised preliminary estimate) and the outcome of Texas market reform and securitization could cut either way. The Enable/Energy Transfer commodity link is currently a tailwind against the short. Two questions remain open: whether yield and inflation correlations estimated in a low-inflation 60-month window will hold with CPI at 4.9%, and what the consumer-sentiment level is, which the dossier does not give.

**Evidence it rests on**

- P10: Monetary conditions at 2021-06-30 are very loose. The Fed Funds rate is 0.06% against CPI of 4.9%, which puts the real policy rate near -4.8%. The 10Y-2Y spread is +1.20%, the Moody's Baa yield is 3.36% and M2 is growing +13.8% YoY. Over the trailing 60 months the sector ETF XLU barely moved with these drivers. Its 10Y-yield beta is -0.546, but the scale-free correlation is only -0.027 (r² ≈ 0.07%). The M2 correlation is +0.064 (r² ≈ 0.4%). The company's direct rate exposure is mostly fixed. At 2020 year-end it had $11.1B of fixed-rate debt against $2.4B floating. The 10-Q shows floating debt rising to $3.4B at 2021-03-31 after CERC's LIBOR+0.5% notes. The filing's own 10% relative rate shock costs only about $1M a year.
- P11: Inflation is the strongest of the five measured drivers, and its sign works against the sector. XLU's CPI beta is -0.710 and its correlation -0.132 (r² ≈ 1.7%). Current CPI is 4.9% YoY and the global commodity input index is up 19.0% YoY. Henry Hub is at $2.89. Houston Electric's base rates were reset by the PUCT's order of 2020-03-09, and its next general case is due within four years. Its interim trackers (TCOS, DCRF) recover capital, but the filing states that certain of these mechanisms do not cover O&M.
- P12: Real GDP is growing 6.4% YoY and the recession probability is 0.9%. XLU's correlations with both drivers are essentially zero: -0.017 with GDP and +0.053 with consumer sentiment. In 2020, COVID reduced the Electric segment's revenue less fuel by $40M, but rate increases, customer growth and transmission recovery more than offset it. Management expects Houston residential meter growth to stay at its long-term trend of about 2% a year.
- P4: The February 2021 winter storm broke the usual near-zero link between spot gas prices and utility cash. The 10-K's preliminary estimate was about $2.5B of incremental gas spend over the ten days, including $2.3B at CERC. The 10-Q revised this to about $2.2B, including $2.1B at CERC, as a preliminary estimate as of April 29, 2021 that is still subject to final settlement. On the revised figure the spend equals about 1.1x 2020 consolidated operating cash flow of $2.00B and about 16% of the $13.53B market cap (computed). In the 10-Q the company carried about $2.19B of gas-cost regulatory assets, of which $1.105B is in Texas. CERC funded the gap with $1.7B of new notes. Arkansas and Oklahoma have passed securitization bills. The Texas bill was still pending when the 10-Q was filed.
- P5: The company's one material commodity-cycle correlation is its 53.7% stake in the midstream MLP Enable: about 233.9M common units plus $363M of preferred units. In 2020 the stake produced a $1,541M impairment and a 50% distribution cut. In Q1 2021 it swung to $108M of equity earnings, while the commodity input index was up 19.0% YoY. At Enable's close of $6.48 on 2021-03-31 the common stake is worth about $1.52B, roughly 11% of the $13.53B market cap (computed). It is due to convert into Energy Transfer units at 0.8595x in 2H 2021.

**Sources**

- 10-K filed 2021-02-25, Filing text
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Rolling 24- and 60-month correlations of XLU monthly returns with changes in the 10-year Treasury yield and CPI, split by inflation regime (CPI above  (MISSING)
- {"data": "University of Michigan Consumer Sentiment index level and 12-month change at 2021-06 (FRED UMCSENT)", "question": "Wie stark korreliert die Branche mi (MISSING)
- {"data": "Final outcome of the 2021 Texas legislative session on ERCOT/PUCT reform and gas-utility winter-storm cost securitization (enrolled bill texts and sta (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Under Homm's rule the top-down picture is WEAK: the market is stretched rich, policy rates are at their floor, and the industry multiple sits at the top of its 5-year range.
- The market composite is z=+2.02. CAPE (36.55x, z=+2.78) and the Q-ratio (1.72x, z=+2.81) are genuine extremes, not merely elevated readings.
- Fed funds at 0.06% sits at the zero floor with CPI at 4.9%, so it can only mean-revert upward.
- The S&P dividend yield of 1.39% (z=-1.22) is rich but less extreme than CAPE or Q.
- For regulated utilities the binding risk is the rate reversal, likely triggered by a taper or hike within 6-24 months. Higher rates would compress bond-proxy multiples and squeeze earned returns before locked-in ROEs, such as 9.4%, are reset.
- Peer P/S has run from 1.67x in 2017 to 3.00x in 2020, the 100th percentile of its 5-year range. That leaves about 23% de-rating risk to its mean.
- Pension sensitivity gives a partial balance-sheet offset to higher rates. Its near-term cash effect is muted, because ARPA relief is already reducing the 2021 minimum contribution.
- CAPE/Q mean reversion works over several years.

Still open: the Buffett ratio is unavailable, the industry P/S is judged only on a 5-year window rather than a long history, and the 10-year yield level was not supplied. The exact timing of reversion therefore cannot be fixed.

**Evidence it rests on**

- P13: Both measurable market-wide valuation gauges sit far above their own historical means. The Shiller CAPE is 36.55x (z=+2.78) and the Q-ratio is 1.72x (z=+2.81). The signed composite is z=+2.023, flagged RICHLY_VALUED, on 4 of 5 inputs. The fifth input, the Buffett ratio, is UNAVAILABLE and is not in the composite.
- P14: The policy rate is at its floor while the other macro series point away from it:
- Fed funds is 0.06% (z=-1.28 against its own history).
- CPI inflation is 4.9% YoY, so the real policy rate is about -4.84%.
- Real GDP is growing 6.4%, M2 is up 13.8% YoY, and the 10Y-2Y spread is +1.20%.
- The filing states: 'Interest rate risk primarily results from exposures to changes in the level of borrowings and changes in interest rates.'
- P15: The S&P 500 dividend yield is 1.39% (z=-1.22 against its last 30 years). Over the same years the utility industry's peer median P/S rose about 80% from its 2017 low:

| Fiscal year | Peer median P/S |
|---|---|
| 2016 | 2.19x |
| 2017 | 1.67x |
| 2018 | 1.92x |
| 2019 | 2.75x |
| 2020 | 3.00x |

The 2020 value sits at the 100th percentile of its own 5-year range. The sector ETF XLU returned only +7.0% over the past year.
- P4: Allowed returns in the industry were reset in the zero-rate regime and are now locked in. The Houston Electric settlement approved in March 2020 set a 9.4% ROE on a 57.5% debt / 42.5% equity structure. The next general rate case is required within 48 months. Moody's Baa corporate yield is 3.36%. The filing warns: 'Houston Electric and Indiana Electric can make no assurance that their respective base rate proceedings will result in favorable adjustments to their rates, in full cost recovery or approval of other requested items, including, among other things, capital structure and ROE.'
- P5: The low-rate extreme has also inflated long-dated liabilities.
- The pension discount rate fell to 2.45% from 3.20%, and the plans are $372M underfunded.
- The 10-K quantifies the sensitivity: 'If the discount rate were lowered by 0.50% from 2.45% to 1.95%, the assumption change would increase CenterPoint Energy s projected benefit obligation by approximately $145 million and decrease its 2021 pension cost by approximately $4 million.'
- The 10-K states that the fair value of $11.1bn of fixed-rate debt would rise by about $288M if rates fell 10%.
- The 10-K expected a minimum 2021 pension contribution of about $61M. The later Q1 2021 10-Q supersedes that figure: after ARPA, 'the expected minimum contribution to pension plans for 2021 as disclosed is likely to be significantly reduced', and the reduction cannot yet be quantified.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): Both measurable market-wide valuation gauges sit far above their own historical means. The Shiller CAPE is 36.55x (z=+2.78) and the Q-ratio is 1.72x (z=+2.81). The signed composite is z=+2.023, flagged RICHLY_VALUED, on 4 of 5 inputs. The fifth input, the Buffett ratio, is UNAVAILABLE and is not in the composite.
- 10-K filed 2021-02-25, Filing text
- Market-Wide Valuation Composite Z-Score Engine -- DERIVED_METRIC (computed by this engine, not quoted): The S&P 500 dividend yield is 1.39% (z=-1.22 against its last 30 years). Over the same years the utility industry's peer median P/S rose about 80% from its 2017 low:

| Fiscal year | Peer median P/S |
|---|---|
| 2016 | 2.19x |
| 2017 | 1.67x |
| 2018 | 1.92x |
| 2019 | 2.75x |
| 2020 | 3.00x |

The 2020 value sits at the 100th percentile of its own 5-year range. The sector ETF XLU returned only +7.0% over the past year.

**It lacked**

- {"data": "Buffett ratio (Wilshire 5000 total market capitalisation / US GDP), current level and long-run history to 2021-06-30", "question": "Wie entwickelt sic (UNAVAILABLE)
- {"data": "Long-history (20-30 year) median P/S and dividend yield of the US regulated electric/gas utility peer group, plus the utility dividend yield spread ov (MISSING)
- {"data": "10-year US Treasury yield level and its historical band (FRED DGS10) at 2021-06-30", "question": "Auf welchem Level befinden sich die Leitzinsen im Ve (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The industry has three core success factors. The decisive one is constructive state rate regulation with capital trackers (politics). The second is rate-base growth driven by customer additions and by decarbonization and resiliency capex (industry and country). The third is a wide gap between allowed ROE and cost of capital (country/monetary). Profit or revenue growth is only a symptom: peer revenue fell -2.9%, largely on fuel pass-through and COVID demand, while CERC's like-for-like margin still rose. Capex and federal climate policy have positive momentum over 2021-2025, and Houston customer growth is positive. Currency is neutral: a 9.28% weaker USD reaches this all-domestic, mostly rate-regulated business only through imported solar inputs. Texas politics after the February 2021 storm is negative and unresolved. About $2.2B of incremental gas cost was incurred company-wide. Recovery has begun in Arkansas and was approved for North Louisiana, but the roughly $1.1B Texas share still awaits a securitization path. The PUCT has also turned over and there are calls for ERCOT/FERC restructuring. Rates at 0.06% against 4.9% CPI, with floating-rate debt up to $3.4B, mark a late, turning monetary arc. The industry is therefore in the 'strong success factors' state for electric T&D, with a short-term risk that Texas regulation 'destroys' part of that success. The favourable entry point is after Texas securitization passes and the new PUCT's recovery stance is visible, likely within 6-12 months; the dossier does not show whether that has happened.

**Evidence it rests on**

- P16: The decisive success factor for regulated wires and gas utilities is how constructively state commissions set rates, and the filing shows how hard they negotiate. Houston Electric asked the PUCT for about $194M of new revenue. In January 2020 it settled for about $13M, a 9.4% ROE and a 42.5% equity ratio. It also has to refund $105M of unprotected EDIT and wrote off about $12M of rate-case expenses. The engine's peer screen shows median peer revenue growth of -2.9%, against +2.2% the year before. The spread across peers is regulatory, not operational. EIX (+10.0%) and PCG (+7.8%) are driven by California's wildfire-related rate increases. DUK (-3.6%), SO (-4.9%) and D (-1.6%) carry the T&D-plus-gas-LDC mix closest to this company, and for that mix revenue mostly reflects fuel pass-through and 2020 COVID demand. CERC owned the same businesses in both years, so its figures compare like for like: revenue fell to $2,763M from $3,018M while revenue less cost of revenues rose to $1,646M from $1,588M. In the consolidated Natural Gas segment, margin rose $175M to $2,273M. $65M of that rise comes only from 2020 holding twelve months of the Vectren LDCs against eleven in 2019; rate increases contributed $108M.
- P17: Extreme weather can overwhelm the regulatory compact. In the 10-K the company estimated it spent about $2.5B more on natural gas than planned during the February 2021 Winter Storm Event, $2.3B of it at CERC. The 10-Q revised that estimate as of April 29, 2021 to about $2.2B, $2.1B of it at CERC, still subject to final settlement. That is roughly a sixth of the $13.53B market cap. Regulatory assets for incremental gas cost total $2,189M. Texas is $1,105M, recorded under the Railroad Commission's February 13, 2021 authorization 'subject to recovery in future proceedings'. Minnesota is $470M, Arkansas $343M, Oklahoma $79M and Louisiana $75M; the two Indiana LDCs and Mississippi make up the rest. ERCOT-ordered load shed left more than a million Houston Electric customers without power on some days. The filing records public calls to move ERCOT under FERC jurisdiction and to revisit how the Texas market is divided among generators, TDUs and REPs. Houston Electric's $210M of billed REP receivables are concentrated: 31% from NRG affiliates and 16% from Vistra affiliates.
- P18: Federal climate policy has turned in favour of decarbonization capex. The US government is unified Democratic until at least the 2022-11-08 midterm: President Biden, a 50-50 Senate with the VP tiebreak, and a Democratic House. The administration rejoined the Paris Agreement, and the D.C. Circuit struck down the ACE Rule on January 19, 2021. EPA's binding-rule volume fell 6.1% (478 vs 509) while FERC's rose 13.6% (25 vs 22). DOT's +28% (799 vs 624) is dominated by FAA airspace rules, such as the Class E airspace items dated 2021-06-30. Of DOT's rules, only PHMSA's January 2021 pipeline-safety amendments bear on this industry, and they are under review. The company's own capex reflects the policy. Indiana Electric's 2019/2020 IRP replaces 730 MW of coal mainly with solar, wind and gas turbines. Houston Electric filed a CCN for a 345 kV line to connect the 610 MW Space City Solar plant.
- P4: Customer growth in the service territory is positive momentum for the country category. Real GDP is growing 6.4% YoY. The global commodity input index is up 19.0% YoY, which matters to a Houston economy that the filing says has 'a higher percentage of employment tied to the energy sector'. Houston Electric's metered customers rose to 2,599,827 from 2,534,286 (+2.6%). Residential growth exceeded the 2% long-term trend in 2019-2020. CERC's gas customer growth was 1.7%, against a typical 1%.
- P5: Capital is cheap now, but the monetary cycle is turning. The Fed funds rate is 0.06% and the Moody's Baa corporate yield is 3.36%, against Houston Electric's allowed 9.4% ROE. CPI inflation is 4.9% YoY and the 10Y-2Y spread has steepened to +1.20%. At March 31, 2021 the company carried about $14.05B of long-term debt (net), and its floating-rate obligations totalled $3.4B on the same date, up from $2.4B at December 31, 2020. In February-March 2021 it raised $2.8B of new debt: CERC $1.7B, including $1.0B of floating-rate notes, and Houston Electric $1.1B. On currency, the USD broad effective rate (BIS NBUSBIS) fell 9.28% (117.91 vs 129.97).

**Sources**

- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-25, Item 1: Business

**It lacked**

- {"data": "Industry-wide authorized ROE and equity-ratio trend from state commission rate decisions (e.g. RRA quarterly averages for electric and gas, 2019-2021) (MISSING)
- {"data": "Final text, vote outcome and PUCT/Railroad Commission financing-order timetable of the 2021 Texas legislative securitization bills for February 2021 W (MISSING)
- {"data": "Aggregate US investor-owned utility capex and rate-base growth projections for 2021-2025 (e.g. EEI industry capital expenditure survey), split into T& (MISSING)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: PASSED

**Conclusion**

The top-down picture is a richly valued market (CAPE 36.5x) without a near-term crash signal (VIX 15.8, recession probability 0.9%), sitting on 4.9% inflation and zero policy rates. For a 0.75-beta regulated utility whose 3.57% yield is only about 21bp above Baa credit, the main risk is a rate shock rather than a market crash; a 25-30% market correction would translate to roughly 19-22% for this stock. The engine's STAGFLATION label is contradicted by 6.4% GDP growth, but the inflation and rates channel still points against utilities, so the +0.40 short tilt holds in direction. Two things offset it: the Enable/Energy Transfer stake is an embedded long on the reflation trade, and a short pays the 3.57% dividend, which together leave only about +0.5% of probability-weighted net edge. Left open: the actual 10Y yield path and the stock's realized crash beta, neither of which was in the inputs.

**Evidence it rests on**

- P19: The market is expensive but nothing signals an imminent break. Shiller CAPE is 36.5x and the S&P 500 trailing P/E is 32.5x. Against that, CBOE VIX is 15.8 (LOW_DANGER), the recession probability is 0.9%, real GDP is growing 6.4% YoY, the Fed Funds rate is 0.06%, M2 is up 13.8% YoY and government spending is 31.8% of GDP. The engine labels the regime STAGFLATION (favourability -0.40). The 6.4% growth and 0.9% recession probability contradict that label; the tape reads as liquidity-fed reflation with an inflation overshoot.
- P20: The rates backdrop is unfavourable for a bond-proxy sector. CPI inflation is 4.9% YoY, the 10Y-2Y curve is +1.20% and Fed Funds is 0.06%, so real policy rates are deeply negative and tightening is the asymmetric risk. The company's 3.57% dividend yield sits only ~0.21pp above Moody's Baa corporate yield of 3.36%. The sector ETF XLU returned just +7.0% over the year in a 6.4% real-growth economy. The filing states that regulated rates lag costs, and the Houston Electric settlement fixed an ROE of 9.4%.
- P21: The company is not a pure defensive. It holds 53.7% of Enable's common units, an energy-cyclical asset that cost it a $1,428M loss in 2020 when commodity prices collapsed. Under the Enable Merger those units convert into Energy Transfer common units at 0.8595x, with closing expected in 2H 2021. The global commodity input index is now up 19.0% YoY.
- P4: The core service territory is cyclically tied to energy. The filing says Houston has a higher share of energy-sector employment than other regions, and management expects Houston Electric residential meter growth of about 2%. Macro inputs at the date show 6.4% real GDP growth and commodity prices up 19.0% YoY.
- P5: Inputs for the probability-weighted 12-month payoff: price USD 24.52, 52W range 18.40-26.18 (a fall to the low is -25.0%, a rise to the high is +6.8%), beta 0.75, dividend yield 3.57%. The engine measures a top-down payoff of +0.40 for the SHORT thesis.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): The market is expensive but nothing signals an imminent break. Shiller CAPE is 36.5x and the S&P 500 trailing P/E is 32.5x. Against that, CBOE VIX is 15.8 (LOW_DANGER), the recession probability is 0.9%, real GDP is growing 6.4% YoY, the Fed Funds rate is 0.06%, M2 is up 13.8% YoY and government spending is 31.8% of GDP. The engine labels the regime STAGFLATION (favourability -0.40). The 6.4% growth and 0.9% recession probability contradict that label; the tape reads as liquidity-fed reflation with an inflation overshoot.
- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "FRED DGS10 (10-year Treasury constant maturity yield) level and 6-month change at 2021-06-30", "question": "Wie interpretiere ich die Marktindikatoren (MISSING)
- {"data": "Daily price history of CNP and S&P 500 over Feb-Mar 2020 to measure the stock's realized crash drawdown and downside beta", "question": "Wie hoch ist  (MISSING)
- {"data": "Options implied volatility and short interest % of float for CNP", "question": "Besteht das Risiko einer Korrektur oder gar eines Crashs? (stock-speci (UNAVAILABLE)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: PASSED

**Conclusion**

The macro backdrop is central-bank-managed and turning vicious. The policy rate is at its 0.06% floor and asset purchases are still running while CPI is +4.9% and producer prices +19%, so the next move in rates is up, and currency pressure is absent for this purely domestic utility. For CNP, commodity inflation (gas, coal, purchased power) is largely passed through by tariff mechanisms. The real squeeze comes through two channels the trackers do not cover: (a) financing, through about $3.4B of floating debt, negative free cash flow and a debt-funded February 2021 gas spike of about $2.2B awaiting recovery orders; and (b) labour/O&M inflation of 2.7-4.9% against a plan to cut O&M 1-2%. The resulting trend for the regulated-utility industry is neutral-to-negative. It remains open what share of firms are zombies, how labour cost splits within O&M (the weighted composite is unavailable), and whether regulators grant full, timely recovery of the storm costs.

**Evidence it rests on**

- P22: US monetary readings at 2021-06-30: policy rate 0.06%, CPI +4.93% YoY, M2 +13.84% YoY, central-bank total assets +14.2% YoY, PPIACO all-commodity producer prices +18.98% YoY, ECI civilian compensation +2.72% YoY, 10Y-2Y spread +1.20%, Moody's Baa yield 3.36%. The Fed is holding its rate at the floor and still expanding its balance sheet while consumer inflation runs near 5%. All of the company's operations are in the US: Texas, Indiana, Ohio, Minnesota, Arkansas, Louisiana, Mississippi and Oklahoma.
- P23: The February 2021 Winter Storm was a regional shock rather than a global one, and it produced a gas-cost spike of about $2.5 billion in ten days. That is roughly 1.7x the full-year 2020 consolidated 'Utility natural gas, fuel and purchased power' expense of $1,488 million. The Q1 2021 10-Q revised the estimate to about $2.2 billion ($2.1 billion at CERC), carried as regulatory assets of $462 million current and $1.7 billion non-current. CERC funded it with $1.7 billion of new senior notes in March 2021, $1.0 billion of them floating-rate. Henry Hub has since normalised to $2.89.
- P24: From the 2020 consolidated GAAP income statement: utility natural gas, fuel and purchased power of $1,488M plus non-utility cost of revenues of $257M total $1,745M, which is 23.5% of $7,418M revenue. In the Natural Gas segment, cost of revenues is $1,358M on $3,631M revenue. Indiana Electric bought about 2.0 million tons of coal at $50.73/ton, roughly $101M, almost entirely from one supplier. The filing gives no share of sales by contract type.
- P4: 2020 operation and maintenance expense was $2,744M, 37% of revenue and the largest cost line. The company had 9,541 employees, about 36% under collective bargaining; the OPEIU Local 12 and Mankato contracts expire in May and March 2021. ECI is running +2.72% YoY and CPI +4.93% YoY, while management targets a 1-2% annual O&M reduction. Houston Electric's base rates were reset in March 2020 at a 9.4% ROE and cannot be re-filed on demand.
- P5: 2020 interest expense was $501M plus $28M on securitization bonds, $529M in total, against operating income of $1,039M, giving interest coverage of about 2.0x. Floating-rate obligations were $2.4B at December 2020 and $3.4B at March 2021 (10-Q). Debt maturing in 2021 is $1,669M plus $211M of securitization bonds. Free cash flow was -$601M (operating cash flow $1,995M less capex $2,596M), and the 2021 capex plan is $3,379M. The engine's financing term measures +0.02% only because the policy rate barely moved over the year.

**Sources**

- FRED St. Louis Fed API (PPIACO) -- DERIVED_METRIC (computed by this engine, not quoted): US monetary readings at 2021-06-30: policy rate 0.06%, CPI +4.93% YoY, M2 +13.84% YoY, central-bank total assets +14.2% YoY, PPIACO all-commodity producer prices +18.98% YoY, ECI civilian compensation +2.72% YoY, 10Y-2Y spread +1.20%, Moody's Baa yield 3.36%. The Fed is holding its rate at the floor and still expanding its balance sheet while consumer inflation runs near 5%. All of the company's operations are in the US: Texas, Indiana, Ohio, Minnesota, Arkansas, Louisiana, Mississippi and Oklahoma.
- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-K filed 2021-02-25, Item 1: Business

**It lacked**

- {"data": "Share of US non-financial zombie firms (e.g., BIS or Fed estimate of listed firms with interest coverage below 1 for three consecutive years) at mid-2 (MISSING)
- {"data": "Company cost-structure exposure: total payroll and benefits expense and contract-services spend within the $2,744M O&M, used to weight the materials/l (UNAVAILABLE)
- {"data": "Share of revenue under cost-pass-through tariffs (PGA/fuel clauses) versus base rates by jurisdiction, and final regulatory orders on recovery period  (UNAVAILABLE)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: PASSED

**Conclusion**

In this industry the state does not crowd out private firms. It grants them protected monopolies, sets both price and allowed return (Houston Electric received $13 million of a $194 million request at a 9.4% ROE), mandates capex that enters rate base, and in the February 2021 storm acted as both cause (ERCOT market design, mandated outages, disconnect moratorium) and backstop (regulatory-asset deferral, securitization bills). On balance this is a positive, durability-enhancing involvement with capped upside. Sovereign debt of 124.5% of GDP and a deficit of -15.0% of GDP have not crowded out private utility credit at a 0.06% policy rate and a 3.36% Baa yield, but they leave the sector exposed to a rate reversal. Still open: the Texas securitization outcome for about $1.1 billion of storm gas costs; whether ERCOT reform will reshape the TDU/REP model; whether federal taxes will actually rise; the Staatsquote of the focused market; and the population-shaping question, which the dossier cannot answer.

**Evidence it rests on**

- P25: The US state is borrowing at a very high rate, but private utility credit is not being crowded out at this date. US federal debt stands at 124.5% of GDP (World Bank, point-in-time). The 12-month federal deficit to 2021-05 was -3,315.5bn USD, or -15.0% of GDP, against -2,126.1bn USD in the prior 12 months. Government spending is 31.8% of GDP. Monetary conditions offset this: Fed Funds is 0.06%, M2 is +13.8% YoY and the Moody's Baa corporate yield is 3.36%. The company itself borrowed cheaply in this window. Houston Electric sold 30-year bonds at 2.90% in June 2020. The 10-Q shows CERC sold 0.70% notes due 2023 in March 2021. The PUCT's March 2020 order set Houston Electric's allowed ROE at 9.4% on 42.5% equity.
- P26: The state does not operate this industry. It grants and polices private monopolies. A rival wires utility in Houston Electric's area would need a PUCT certificate of convenience and necessity, and the filing states there are no other T&D utilities in the service area. The PUCT and municipalities set both rates and terms. Houston Electric asked for about $194 million of revenue increases in April 2019 and settled for about $13 million, an ROE of 9.4% and a 57.5% debt / 42.5% equity structure. It also agreed to ring-fencing measures. The filing warns that further ring-fencing could be imposed by legislation or PUCT order.
- P27: In Texas the state also designs the wholesale market, and in February 2021 that design failed. ERCOT directed TDUs including Houston Electric to impose controlled outages, on some days leaving over a million residents without power. On February 21, 2021 the PUCT barred REPs from requesting disconnections for non-payment. On February 18, 2021 the Governor asked the Legislature to mandate winterization of the power system, possibly including TDUs. The 10-Q adds that five unaffiliated ERCOT directors and all three PUCT commissioners resigned or announced resignations, and that legislation would expand the PUCT to five commissioners. Houston Electric's billed receivables from REPs were $210 million at 2020 year-end, 31% of them owed by NRG affiliates and 16% by Vistra affiliates. As of April 29, 2021 the company and Houston Electric had been named in about 60 storm lawsuits.
- P4: The 10-K estimated about $2.5 billion of incremental storm gas cost ($2.3 billion at CERC), payable at end-March 2021. The 10-Q revised this to about $2.2 billion ($2.1 billion at CERC), carried as regulatory assets of $462 million current and $1.7 billion non-current. Recovery runs entirely through state action, jurisdiction by jurisdiction, per the 10-Q table:
- Texas ($1,105 million, 53% of CERC's $2,075 million): deferred, recovery method pending; a securitization bill is still pending.
- Arkansas ($343 million): a securitization bill has passed.
- Oklahoma ($79 million): a securitization bill has passed.
- Minnesota ($470 million): a two-year recovery request is pending.
CERC raised $1.7 billion of notes in March 2021 to bridge the gap, and Moody's outlook on CERC is Negative. The April 2021 sale of the Arkansas/Oklahoma LDCs prices in $425 million of storm-cost recovery.
- P5: Environmental regulation compels capital spending in this industry, and the state also controls whether that spending is approved. EPA ELG and CCR rules force Indiana Electric to retrofit or replace coal plants. The IURC denied the proposed ~$900 million gas combined-cycle plant in April 2019. The 2019/2020 IRP plans to replace 730 MW of coal with renewables and gas turbines. The 10-Q records a February 2021 CPCN filing to acquire a 300 MW Posey County solar array. The federal government has recommitted to the Paris Agreement. On the other side, local initiatives such as Minneapolis carbon goals target new gas service. The filing also flags possible federal tax increases and changes to depreciation and interest deductions.

**Sources**

- 10-K filed 2021-02-25, Filing text
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Final outcome of the 2021 Texas legislative gas-cost securitization bill, plus Railroad Commission and PUCT orders on recovery of the February 2021 st (MISSING)
- {"data": "Share of US electricity and gas distribution served by publicly owned utilities (municipal, cooperative, federal power), plus the government's share o (MISSING)
- {"data": "US federal debt and interest outlays as a percentage of federal revenue at the date, plus the 10-year Treasury yield", "question": "Wie viel Prozent d (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The evidence supports a split, net-neutral policy exposure, consistent with the NEUTRAL tier: ESG ideology raises the whole company's financing cost through lender exclusions triggered by the coal-based Indiana generation, and city electrification campaigns such as Minneapolis's are a regional, long-horizon headwind for the gas LDCs, the larger segment by revenue. Policy favours the Texas wires business, which connects new utility-scale solar. The regional government record is mixed: Texas grid governance failed in February 2021, but regulators deferred about USD 2.2B of storm gas cost within days and several states moved to securitize it. Three questions stay open: the measured series give no clear direction (federal rhetoric is rising while power construction spending fell 6.37% YoY, and the carbon-price proxy is unavailable), the dossier holds no evidence of theme or meme ideologies affecting regulated utilities, and the outcome of Texas market reform and securitization is not yet known.

**Evidence it rests on**

- P28: The 10-K says some financial institutions decline to take part in CenterPoint Energy's financing arrangements because Indiana Electric's generation relies substantially on coal. These are the parent company's financing arrangements, not only the Indiana subsidiary's. Indiana Electric runs 1,000 MW of coal-fired, 163 MW of gas-fired and 4 MW of solar generation, so coal is about 86% of its 1,167 MW installed capacity. Its 2019/2020 IRP plans to replace 730 MW of that coal. The December 2020 Investor Day plan still shows 305 MW of coal in 2025.
- P29: The gas LDC business is the larger segment by revenue. FY2020 Natural Gas revenue was USD 3,631M against Electric at USD 3,470M, both GAAP segment figures from the same 10-K. Minnesota is CERC's second-largest gas state with 890,674 customers, behind Texas at 1,808,129. The filing says Minneapolis has adopted goals to reduce reliance on fossil gas. It also says some cities in the footprint have adopted initiatives to prohibit new gas facilities and focus on electrification.
- P30: The filing records that the US federal government has rejoined the Paris Agreement and expects tighter GHG rules for the energy sector. It also notes that the ACE Rule was struck down on 19 January 2021, which leaves the federal rule for power plants undefined. The engine's measured green-investment proxy points the other way: FRED Power Construction Spending (TLPWRCONS) fell 6.37% YoY. The carbon-price proxy (KRBN) reads UNAVAILABLE, so composite measured policy pressure is -6.37%.
- P4: Houston Electric is a wires-only utility. It serves about 2.6M metered customers through about 64 REPs and owns no generation. In December 2020 it filed for a 345 kV line to connect the third-party 610 MW Space City Solar facility, at an estimated cost of USD 23M-71M. After the February 2021 storm, officials called for restructuring the Texas market. The options named include moving from ERCOT to FERC jurisdiction and changing the split between generators, TDUs and REPs.
- P5: The 10-K's preliminary estimate put the extra gas purchases from the 12-22 February 2021 storm at about USD 2.5B, of which USD 2.3B was at CERC. The 10-Q filed 2021-05-06 revised this to about USD 2.2B in total and USD 2.1B at CERC. Its state table puts the deferred incremental gas cost at USD 2,189M for the company and USD 2,075M for CERC, with Texas at USD 1,105M. All three of those figures come from the same 10-Q. CERC first obtained USD 1.7B of 364-day term-loan commitments. In March 2021 it issued USD 1.7B of senior notes due 2023 (USD 700M at 0.70% and USD 1.0B floating) and terminated all the term-loan commitments. The Texas Railroad Commission authorized deferral into a regulatory asset on 13 February 2021. The 10-Q records that Arkansas and Oklahoma passed securitization bills, while a Texas securitization bill was still progressing. ERCOT's generation shortfall forced controlled outages that left over a million residents without power on some days.

**Sources**

- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-K filed 2021-02-25, Item 1: Business

**It lacked**

- {"data": "KraneShares Global Carbon ETF (KRBN) total return for the 12 months to 2021-06-30", "question": "Führt (zukünftig geplante) ESG-Propaganda zu negative (UNAVAILABLE)
- {"data": "Count and scope of enacted municipal gas-hookup bans or electrification ordinances in Minnesota, Texas, Indiana and Ohio as of mid-2021", "question":  (MISSING)
- {"data": "Enacted outcome of the 2021 Texas legislative session on ERCOT/PUCT governance reform and on securitization of winter-storm gas costs", "question": "W (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the multiples that matter for a regulated utility, CNP is roughly fairly valued against its peers, with at most a modest EV/EBITDA discount:
- P/E: the -41.7% gap is a peer-denominator artifact. At 20.26x the stock is above SO's 19.0x and at its own 20.77x median.
- P/B: at parity with peers on the engine's basis (1.55x vs 1.58x), and about 5% above on the share count at the date (1.67x). Its 30% discount to its own history mostly reflects preferred entering the denominator after 2018, while common book per share stayed at about $10.9.
- EV/EBITDA: 9-13% below peers on the engine's basis. The company-specific adjustments cannot be set against peer figures measured on another basis.
- P/S, EV/Sales and P/FCF are distorted by the 20.1% gas and fuel pass-through and by capex-driven negative FCF.
The only value signal is a public EV/rate base of about 1.7-1.8x against the 2.5x private gas-LDC mark. That is a catalyst-dependent sum-of-parts gap, and whether it is real value or a trap depends on Texas storm-cost recovery. Peer forward earnings, peer EV components and rate-base multiples, consistent-basis own history, and a dividend yield matching the $0.64 annual rate (2.61%, not the 3.57% shown) are all still unmeasured.

**Evidence it rests on**

- P31: The engine's trailing P/E of 20.26x can be rebuilt from trailing GAAP EPS of $1.21: the FY2020 diluted loss of -$1.79, less the Q1 2020 loss of -$2.44, plus Q1 2021 earnings of $0.56. $24.52 / $1.21 = 20.26x. That is level with the company's own 5-year median of 20.77x (-2.5%).

The peer median of 34.73x is a weak yardstick for three reasons:
- It rests on 5 of 7 peers, because DUK and PCG had no positive trailing P/E.
- D (73.6x) and EXC (39.9x) sit well above the rest.
- The cleanest single comparator, SO, trades at 19.0x. Against SO, CNP is 6.6% more expensive, not 41.7% cheaper.

On the company's own non-GAAP basis, trailing EPS is $1.42 ($0.20 + $0.34 + $0.29 + $0.59), which gives 17.3x. No peer figure on that basis was measured.
- P32: On the engine's basis (market cap over total shareholders' equity), P/B is 1.55x against a peer median of 1.58x (-1.9%). The engine's $13.53B market cap uses the 551.9M shares outstanding at 31 March 2021. Series C conversions then added 26.1M shares (5 April) and 2.4M shares (16 April), bringing the total to 580.5M on 29 April. The mandatory 7 May conversion was to add a further 12.2M, for about 592.7M. At that count, on the same definition, P/B is $14.53B / $8,716M = 1.67x, 5.5% above the peer median. This assumes the engine measured peers on their own shares outstanding at the date; their share basis is not shown.

History: the $8,716M of equity includes $2,363M of preferred (Series A $790M, Series B $950M, Series C $623M). Series A was issued in August 2018 and Series B in October 2018. Preferred therefore sits in the denominator for roughly the last three of the five years behind the own-history median.

Common book per share barely moved over that period:
- End-2017: $4,688M of equity, no preferred, 431M shares = $10.88.
- End-2020: ($8,348M - $2,363M) / 551.4M shares = $10.85.

Goodwill of $4,697M is 54% of total equity. Tangible P/B on the engine's basis is therefore about 3.4x (3.7x on the date share count). No peer or own-history figure was measured on a tangible or common-equity basis.
- P33: The engine's EV/EBITDA of 12.31x divides EV of $27.43B ($13.53B market cap + $14.05B debt - $0.146B cash) by FY2020 EBITDA of $2,228M (operating income $1,039M + D&A $1,189M). It is 12.6% below the 14.09x peer median. With the share count at the date (about 592.7M, see premise 2) and otherwise the same definition, EV is $28.43B and the multiple is 12.76x, 9.4% below peers.

The company's EV contains two items, neither of which produced any of the FY2020 EBITDA:
- About $2.19B of storm gas-cost regulatory assets, funded partly by the $1.7B of CERC notes issued in March 2021.
- The Enable stake: 233.9M units at the 31 March price of $6.48, plus $363M of Enable Series A preferred, about $1.88B.

The engine's $14.05B debt equals long-term debt alone. It leaves out $1,788M of current maturities and the $790M Series A preferred.

Against its own history: amortisation of securitised assets was $531M in 2018, $271M in 2019 and $155M in 2020, against $747M of Bond Company debt at end-2020. End-2018 cash of $4,278M had been raised to pre-fund the February 2019 Vectren purchase.
- P4: P/S is 1.82x, 39.3% below the 3.00x peer median and 13.0% above the company's own 1.61x median. Of FY2020 revenue of $7,418M, $1,488M (20.1%) is utility natural gas, fuel and purchased power, which tariff mechanisms pass through. The Natural Gas segment's cost of revenues of $1,358M is 37.4% of its $3,631M revenue. The segment makes up 49% of company revenue, while every company in the peer set is an electric utility.

The separate $257M of non-utility cost of revenues is not commodity pass-through. Only $17M of it sits at CERC; the rest is mostly ESG's energy-performance-contracting costs in Corporate and Other. Before its divestiture, the Energy Services business recorded $3,767M of revenue in 2019.

On the two other multiples Homm's list asks for:
- EV/Sales is 27.43 / 7.418 = 3.70x (3.83x with the share count at the date), but no peer value was measured.
- P/FCF cannot be computed. FCF was -$601M (operating cash flow $1,995M less capex $2,596M), and Q1 2021 operating cash flow was -$1,681M because of the storm.
- P5: EV/rate base, the industry-specific measure, is about 1.73x: the engine's EV of $27.43B over management's 2020E rate base of about $15.9B ($8.8B electric + $7.1B gas). With the share count at the date it is about 1.79x ($28.43B). Both EV figures still contain the non-rate-base Enable stake (about $1.88B) and the storm-cost asset (about $2.19B). Netting them out would lower the multiple further.

The April 2021 sale of the Arkansas and Oklahoma gas LDCs priced those assets at 2.5x 2020 rate base ($1,725M net of $425M storm gas costs). The public multiple is therefore 28-31% below this private mark.

Dividend yield, the second industry-specific measure, does not reconcile. The dossier's 3.57% cannot be reproduced from the dividend rate. The $0.16 quarterly dividend (cut from $0.29 in April 2020) annualises to $0.64, or 2.61%, which is 75bp below the 3.36% Moody's Baa yield.

**Sources**

- 8-K filed 2021-05-06, EX-99.1
- 10-K filed 2021-02-25, Filing text
- 10-Q filed 2021-05-06, 10-Q

**It lacked**

- {"data": "Consensus forward (2021E/2022E) EPS and P/E for CNP and the peer set (EXC, DUK, SO, PCG, NEE, D, EIX), plus a regulated gas-LDC peer set (e.g. NiSourc (MISSING)
- {"data": "Peer EV components at 2021-06-30 (current debt, preferred, equity-method investments, shares outstanding), peer common-equity and tangible book values (MISSING)
- {"data": "CNP's own 5-10 year multiple series on a consistent basis: P/B on common equity excluding preferred, EV/EBITDA excluding the Bond Companies' securitis (MISSING)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The regulated core is a value preserver.
- ROIC (5.8%) sits below the one authorized after-tax overall return in the dossier (Minnesota, 6.86%) and level with Indiana South's pending 5.78% settlement, with CFROI (6.3%) in between. The bases are not confirmed to match.
- Returns beat WACC only if the cost of equity is below about 8.8-9.1%. Value creation therefore rests on a thin equity-level spread from 9.4-10.15% allowed ROEs on a rate base growing about 10% a year, with Houston T&D the strongest part.

At the consolidated level, 2019-2020 destroyed value:
- The Vectren premium left most of the $4.7B of goodwill, which earns no allowed return.
- An acquired non-regulated unit and a legacy marketing unit were sold at a loss, and Enable lost $1.5B.
- Preferred stock costs 6.1-7.0% against a 5.8% ROIC.
- About 45% share dilution pushed utility EPS down while utility income rose.
- The dividend was cut 45% and yields 2.61%, not 3.57%.
- FCF is negative, and the balance sheet carries about 2x interest cover with a current ratio of 0.61-0.74.

The cyclicality is in Midstream, not the utility. Still open: a measured WACC, earned versus allowed ROE by jurisdiction, approval of the pending Indiana orders, and whether Texas storm-cost securitization and the LDC and Energy Transfer exits turn the repair into lasting value creation.

**Evidence it rests on**

- P34: The engine measures ROIC at 5.8% and CFROI at 6.3%; WACC reads UNAVAILABLE. The dossier gives these after-tax overall returns on rate base:
- Minnesota gas: 6.86%, authorized in the MPUC's final order of 1 March 2021.
- Indiana South: a 9.7% ROE and 5.78% overall after-tax return. This is a settlement filed on 23 April 2021 against 5.99% requested. It is not yet authorized: the hearing is set for 24 June 2021 and the order is expected in the second half of 2021.
- Indiana North: 6.32% requested.
Houston Electric's March 2020 order allowed a 9.4% ROE on 57.5% debt / 42.5% equity.

My own breakeven uses the filing's 21% federal statutory rate. After-tax cost of debt is 2.65% at the 3.36% Moody's Baa yield. At the embedded rate it is 2.93%: 2020 interest of $529M ($501M plus $28M securitization) over average debt of about $14.28B is roughly 3.7% pre-tax. Debt is about 51% of capital ($14.05B debt / $27.58B debt plus market cap). On these inputs, ROIC exceeds WACC only if the cost of equity is below about 8.8-9.1%.

2020 GAAP book ROEs: Houston Electric about 10.5% ($334M on average equity of about $3.18B, helped by $42M of EDIT tax amortization); CERC continuing operations about 5.6% ($147M on about $2.60B, an equity base that carries $757M of goodwill). These book ROEs are not on the same basis as the regulatory ROEs.
- P35: CNP paid about $6B in cash for Vectren on 1 February 2019 and booked $4,339M of goodwill. Within 14 months it had sold one acquired business and written down another:
- Infrastructure Services, which came with Vectren and was sold through VUSI, went for $854M including the working-capital adjustment. Before the sale it took an $82M goodwill impairment and a $14M cost to sell, and the closing added a $6M net loss.
- Indiana Electric goodwill was impaired by $185M. That reporting unit consists entirely of businesses acquired in the merger.

Separately, two legacy assets that did not come with Vectren were also impaired or sold:
- Energy Services (CES), a CERC subsidiary, was sold for about $365M after a $62M goodwill impairment and a $31M held-for-sale loss.
- The Enable stake was impaired by $1,541M after Enable halved its distribution, which cut cash to CNP by about $155M a year.

Results: Midstream net income went from +$131M (2019) to -$1,116M (2020). Utility operations went from $670M to $508M, or $693M before the $185M impairment. Discontinued operations lost $182M. Goodwill of $4,697M remains, against $8,348M of total equity.
- P36: The company has raised equity repeatedly:
- 2018: $1,844M of common and $1,740M of preferred. Series A carries a 6.125% fixed coupon (LIBOR+3.27% from September 2023). Series B carries 7.00% and converts mandatorily on 1 September 2021 into about 29.9-35.9M shares.
- May 2020: 41,977,612 common shares placed at $16.08 (net $673M), plus $723M net of Series C convertible at $15.31.

Common shares outstanding went from 431M at end-2017 to 551M at end-2020 and 580.5M on 29 April 2021. They reach about 593M after the 7 May Series C conversion and about 623-629M once Series B converts, roughly +45% since 2018. Q1 2021 diluted weighted shares were 631M.

On the company's own non-GAAP basis (February 2021 release), utility income rose from $654M (2019) to $662M (2020), while utility EPS fell from $1.31 to $1.17. The 2020 preferred dividend requirement was $144M, plus $32M of beneficial-conversion amortization.
- P4: 2020 cash flow: operating cash flow of $1,995M and capex of $2,596M (2.18x the $1,189M of D&A) gave free cash flow of -$601M. That is an FCF yield of about -4.4% and an OCF yield of about 14.7% on the $13.53B market cap. Dividends of $392M on common and $137M on preferred were funded externally. Q1 2021 operating cash flow was -$1,681M after a $2,297M build in regulatory assets, mainly storm gas costs.

The common dividend was cut from $0.29 to $0.15 a quarter in April 2020 and later raised to $0.16. Dividends paid per share fell from $1.15 (2019) to $0.74 (2020). The current run rate is $0.64, a 2.61% yield on $24.52. That does not reconcile with the measured 3.57% (Factor 11 found the same) and sits below the 3.36% Baa yield.

Storm cost recovery: Arkansas was approved to begin recovery in May 2021 over five years, North Louisiana over three years, and Minnesota requested two years. Recovery of the roughly $1.1B Texas share ($1,105M) depends on securitization. Management's estimate of $500-600M still unrecovered 12 months after the storm assumes current mechanisms plus Texas securitization.

The auxiliary capex figure of $253M contradicts the cash flow statement's $2,596M (and $594M in Q1 2021 alone) and is not used.
- P5: At 31 December 2020, consolidated debt was $13.4B, including $747M of non-recourse securitization bonds, against $147M of cash. The current ratio was 0.61 ($2,920M / $4,825M).

The engine's ratios are measured at 31 March 2021:
- cash/debt 0.01 ($146M / $14,048M of long-term debt)
- debt/equity 1.61 ($14,048M / $8,716M)
- current ratio 0.74 ($3,219M / $4,326M)

FY2020 EBIT interest cover was 1.96x ($1,039M / $529M; 1.89x in 2019) and EBITDA cover about 4.2x. By 31 March 2021, long-term debt was $14,048M, plus $1,775M of current maturities ($212M securitization and $1,563M other). The quarter's two bond issues had different purposes:
- CERC issued $1.7B of notes, after cancelling a $1.7B bridge facility, to fund the working capital consumed by the roughly $2.1B of incremental storm gas cost it bore.
- Houston Electric issued $1.1B of bonds for general purposes, capex, repayment of maturing bonds ($102M in March, $300M called for 1 May) and money-pool borrowings.

Ratings: CenterPoint Energy is Baa2/BBB/BBB, stable. CERC is A3 on negative outlook at Moody's, and a downgrade below the threshold would require up to $162M of collateral.

**Sources**

- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Cost-of-equity inputs at 2021-06-30: the 10-year US Treasury yield (FRED DGS10), a market equity risk premium and CNP's regression equity beta. Combin (UNAVAILABLE)
- {"data": "Jurisdiction-level 2020 rate base and earned versus allowed regulatory ROE: the PUCT earnings monitoring report for Houston Electric and the state com (MISSING)
- {"data": "The final Texas securitization statute and the Railroad Commission order on recovery and carrying costs for the roughly $1.1B Texas share of the Febru (MISSING)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: RESOLVED

**Conclusion**

CenterPoint Energy has a durable moat but no pricing power. It stands out on two of Porter's five forces, threat of entry and rivalry, through Houston Electric's CCN-protected monopoly: there is no other T&D utility in its area, and network density economics deter any duplicate grid. On customer power it is weak, because the regulator sets price. Houston was granted $13M of a $194M request at a 9.4% ROE, and Minnesota was approved at $38.5M of $62M. The Indiana South settlement recommends $20.5M of $29M at a 9.7% ROE but is still pending IURC approval. Buffett's no-price-regulation criterion therefore fails, which puts the company economically in Homm's middle case: a protected position with returns capped near the cost of capital. Concentrated REP buyers (NRG and Vistra, 39.6% of Houston revenue) bring credit risk, not price leverage. Gas faces substitution and bypass, but an outside buyer's offer of about 2.5x rate base for the AR/OK LDCs verifies franchise value. Supplier power is passed through at the margin but lands on the balance sheet: about $2.2B of storm gas costs await recovery, and the carrying charges, including Arkansas's final rate after its August true-up, are undecided. Left open: no third-party market-share, customer or competitor testimony exists, so only management and regulators are heard; the Texas market-reform and securitization outcome; and whether brand matters at all for a regulated wires provider, since the dossier holds only management's own satisfaction claims.

**Evidence it rests on**

- P37: Item 1 says Houston Electric has no competing transmission and distribution utility in its territory. A new entrant would need a certificate of convenience and necessity from the PUCT and, depending on location, municipal franchises. Houston Electric serves 'nearly all of the Houston/Galveston metropolitan area': 2,599,827 metered customers at YE2020, up 2.59% from 2,534,286. Its network is 3,805 overhead circuit miles of transmission, 29,525 overhead and 26,520 underground miles of distribution, and 239 major substation sites. Franchise terms 'typically range from 30 to 40 years'. Distributed generation 'has not been a significant factor to date'.
- P38: In every one of the three rate cases a third party sets the price, and the outcomes fall short of the requests. (1) Houston Electric asked the PUCT for about $194M and settled for about $13M at a 9.4% ROE on 57.5% debt / 42.5% equity, plus a $105M unprotected-EDIT refund. The PUCT issued its final order on March 9, 2020, and Factor 9 found the same 13-of-194 outcome. (2) CERC Minnesota asked for about $62M at a 10.15% ROE. The MPUC's March 1, 2021 written order approved a $38.5M increase on a 6.86% overall after-tax return and specifies no ROE. (3) Indiana South asked for about $29M at 10.15%. The April 23, 2021 Stipulation and Settlement recommends $20.5M at a 9.7% ROE. This is a recommendation, not an award: the 10-Q says a settlement hearing is set for June 24, 2021 and a final IURC order is expected in the second half of 2021. Houston Electric's 2020 variance table shows 'Customer rates and impact of the change in rate design $(298)' million, partly offset by +$364M of transmission revenue, which includes the rate-design shift into TCRF. Houston Electric revenue fell 2.6% ($2,990M to $2,911M) while customers grew 2.6%. The engine measures consolidated GAAP operating margin at 14.0%, against a 10Y median of 13.6%.
- P39: Houston Electric's direct customers are about 64 REPs. Of the $210M of billed REP receivables at 12/31/2020, about 31% was owed by NRG affiliates and 16% by Vistra affiliates. Segment Note 18 shows 2020 revenue of $749M from NRG affiliates and $404M from Vistra affiliates, $1,153M in total, or 39.6% of Houston Electric's $2,911M revenue. Item 1 states that 'All REPs in Houston Electric s service area pay the same rates and other charges'. Item 1A states that PUCT regulations 'significantly limit the extent to which Houston Electric can apply normal commercial terms or otherwise seek credit protection'. At Q1 2021 the company booked a $14M regulatory asset for storm-related REP bad debts, measured 'net of collateral' (10-Q Note 6).
- P4: Natural Gas is the larger business by revenue: $3,631M against Electric's $3,470M in 2020. It 'competes primarily with alternate energy sources such as electricity'. Its franchises are, 'in most cases', not exclusive. Marketers can bypass its facilities to serve commercial and industrial customers; commercial, industrial and transportation customers were about 65% of CenterPoint Energy's gas throughput in 2020. Item 1A notes that Minneapolis has adopted carbon goals to reduce reliance on fossil gas and that Minnesota cities may seek authority for enhanced energy standards. Minnesota's 890,674 customers are 19.0% of CenterPoint Energy's 4,678,332 gas customers. As outside evidence, in April 2021 CERC agreed to sell its Arkansas and Oklahoma LDCs for $2.15B, including about $425M of storm gas costs (10-Q). Management's May 2021 deck puts the net $1.725B at 2.5x 2020 rate base and 38.0x 2020 earnings.
- P5: In 2020 CenterPoint Energy bought 47% of its gas from three suppliers (Macquarie 20%, Exelon 16%, BP 11%). Indiana Electric has bought 'substantially all of its coal from Sunrise Coal, LLC' since 2014. Purchased-gas adjustment tariffs pass cost changes through to customers. For the February 2021 storm, management estimated about $2.5B of incremental gas spend in the 10-K, revised to about $2.2B in the 10-Q. At 3/31/2021 this was carried as $462M of current and $1.7B of non-current regulatory assets, about 26% of the $8.35B YE2020 shareholders' equity at the $2.2B figure. CERC funded it with $1.7B of 2023 notes: $700M at 0.70% fixed and $1.0B floating at three-month LIBOR+0.5%. Texas accounts for about $1,105M and had no recovery path set at the 10-Q date. In Arkansas (about $343M), the APSC on April 28, 2021 approved recovery starting May 2021 at a 0.8% customer-deposit interest rate over five years. That rate is interim: the order is subject to a true-up once the APSC determines allocation, length of recovery and carrying charge, with a hearing scheduled for August 2021.

**Sources**

- 10-K filed 2021-02-25, Item 1: Business
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Final PUCT, MPUC and IURC rate-case orders (including the IURC order on the Indiana South settlement after the June 24, 2021 hearing) together with na (MISSING)
- {"data": "Texas 87th Legislature enacted bills on ERCOT governance, weatherization and gas-utility storm-cost securitization, with their terms as of 2021-06-30, (MISSING)
- {"data": "ERCOT load share by TDU, PUCT REP default and bad-debt filings after February 2021, and third-party customer-satisfaction surveys (J.D. Power electric (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company has a real, capital-driven opportunity to grow profit: about $16.7B of 2021-2025 capex, a ~10% rate-base CAGR and 6-8% guided Utility EPS growth. The guided 2021 step from the 2020 $1.17 crosses a change in definition, because Enable preferred income moves to Midstream, but the 2021 base and the multi-year rate are consistent with each other. The engine's trailing three-year EPS growth reads UNAVAILABLE, and I accept its classification as a data gap: TTM GAAP EPS is positive at $1.21, but the dossier lacks the mid-2018 TTM EPS needed to compute it. The PEG therefore rests on guidance. At 6% a year for the next three years (moderately speculative) and the $1.25 midpoint, the PEG is about 3.3 (about 2.9 net of the ~$3/share midstream stake, range about 2.2-4.9), which is not a PEG opportunity. In the 2020 bad year profit dollars and like-for-like CERC gas margin grew, but EPS fell 10.7% on 13% dilution, and consolidated EPS will stay roughly flat through the midstream exit. Still open: consensus forecasts, the trailing growth figure, earned-ROE data, and the Texas securitization, LDC-close and 2024 Houston rate-case outcomes on which a durable conversion of rate-base growth into EPS depends.

**Evidence it rests on**

- P40: Management guides 2021 non-GAAP Utility EPS to $1.24-$1.26 and targets 6-8% a year for 2021E-2025E, on a ~10% rate-base CAGR from 2020 to 2025E. The 10-K capex table funds that plan with $3,379M + $3,142M + $3,792M + $3,361M + $3,054M = $16.7B over 2021-2025, and the Investor Day deck says 76% of electric and 76% of gas capex is recovered through capital trackers. The same deck bridges ~10% rate-base growth down to 6-8% EPS growth by deducting about 1.5% for additional shares, 0.5% for parent-level interest, 0.5% for regulatory lag and 0.5% other. Measured from the 2020 utility figure of $1.17, the guidance looks like +6.0% to +7.7%, but the two figures are defined differently. In 2020, Utility EPS carried an allocation of corporate overhead that included 'income on Enable preferred units'. The 2021 guidance moves that income to Midstream ('ENBL Preferred units to Midstream' is a separate item in the bridge). The 2020-to-2021 step therefore crosses a change of definition. My own estimate of the size: the ~$36M annual distribution, taxed at ~24% and allocated ~88% to Utility, is at most about $0.04 per share before the debt interest that moves with it. On a consistent definition the 2020 base sits below $1.17 and the step is larger than the headline. At $24.52 the stock trades at 19.6x the $1.25 guidance midpoint. The engine's trailing 20.3x is a different basis: GAAP TTM EPS of $1.21 (FY2020 -$1.79, less Q1 2020 -$2.44, plus Q1 2021 $0.56).
- P41: 2020 was a bad year. COVID cost Electric $40M and Natural Gas $25M of margin. Electric heating degree days were 85% of normal (96% in 2019) and gas heating degree days 91% (101%). Non-GAAP utility income still rose from $654M to $662M (+1.2%). GAAP Natural Gas net income rose from $251M to $278M. Electric net income before the $185M Indiana Electric goodwill impairment was $415M, against $419M in 2019. On the same basis Utility EPS fell from $1.31 to $1.17 (-10.7%). The implied share count ($654M/$1.31 vs $662M/$1.17) rose from about 499M to 566M (+13%), driven by the May 2020 placements: 42.0M common shares at $16.08 and Series C convertible preferred at $15.31. Q1 2021 utility EPS of $0.47 compares with $0.50 a year earlier. That comparison also crosses the Enable-preferred reallocation, and management credits +$0.09 to growth drivers against -$0.12 from the 2020 equity issuance and the one-time CARES Act benefit.
- P42: Consolidated 2020 non-GAAP EPS of $1.40 splits into $1.17 from Utility Operations and $0.23 from Midstream Investments. In Q1 2021, Midstream contributed $0.12 of $0.59, and under the 2021 definition that figure includes the Enable preferred-unit income. Consolidated non-GAAP EPS has fallen two years in a row: $1.60 in 2019, $1.40 in 2020, and $0.59 in Q1 2021 against $0.60. Management intends to eliminate its midstream exposure after the Enable/Energy Transfer merger, expected to close in 2H 2021. At Enable's 3/31/2021 close of $6.48, the 233.9M common units held plus the $363M of Series A preferred units are worth about $1.88B, roughly $2.98 per diluted share on 631M shares. The 10-K carries a $624M deferred tax liability on investment in unconsolidated affiliates.
- P4: The engine measures the consolidated GAAP operating margin at 14.0%, at the 79th percentile of its own 14-year filed range (10.1%-15.4%). That GAAP figure already absorbs the $185M Indiana Electric goodwill impairment. A margin excluding the impairment would sit on a different basis from the filed GAAP range and cannot be placed in it. Revenue includes $1,488M of pass-through utility gas, fuel and purchased power. The like-for-like gas comparison is CERC, whose perimeter is the same in both years. Its revenue fell 8.4% ($3,018M to $2,763M) while revenue less cost of revenues rose 3.7% ($1,588M to $1,646M) and operating income rose 16.8% ($310M to $362M). The Natural Gas segment totals (margin $2,098M to $2,273M, operating income $402M to $550M) are not like-for-like: 2019 includes only eleven months of the acquired Indiana and Ohio LDCs, and the extra month alone accounts for $65M of the $175M margin increase. Growth consumes capital. 2020 capex was $2,596M against operating cash flow of $1,995M and D&A of $1,189M, giving FCF of -$601M. ROIC is 5.8% against a 3.36% Baa yield. The share count rose 27.9%, from 432M (mid-2018) to 552M (Q1 2021), and Series C conversions in April and May 2021 added about 41M more.
- P5: Four company-specific items inside or near the three-year window weigh on growth. (1) Houston Electric's allowed equity return on securitized balances, recognized in income, fell from $74M (2018) to $45M (2019) to $31M (2020). The remaining unrecognized $137M (YE2020; $130M at 3/31/2021) is recognized only through 2024. (2) Houston Electric's last case granted about $13M of a $194M request at a 9.4% ROE. The next base-rate application is due within four years of the March 9, 2020 order, so by March 2024, before a PUCT whose commissioners have all left or announced their resignation since the storm. (3) CERC funded the storm gas costs with $1.7B of 2023 notes ($700M at 0.70%, $1.0B at LIBOR + 0.5%), and the 10-Q warns it 'may not earn a return on all amounts deferred'. (4) The Arkansas/Oklahoma LDC sale removes about $36M of 2020 earnings, roughly $0.06 per diluted share, until the ~$1.325B of net proceeds is reinvested in rate base.

**Sources**

- 8-K filed 2021-02-25, EX-99.1

**It lacked**

- {"data": "Consensus (I/B/E/S or FactSet) EPS estimates for CNP for 2021E-2024E at 2021-06-30, split into utility and consolidated, plus consensus EPS growth and (MISSING)
- {"data": "Trailing three-year GAAP EPS growth: the TTM diluted EPS at 2018-06-30 (quarterly GAAP diluted EPS Q2 2017-Q1 2018), to set against the current positi (UNAVAILABLE)
- {"data": "The final Texas 87th Legislature gas-utility storm-cost securitization statute and the Railroad Commission recovery and carrying-cost order for the ~$ (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's DCF was unavailable. I rebuilt it with the filing's 24% blended tax rate, treated the engine's 0.75 correctly as an asset beta (WACC ≈5.2% at a 5.5% ERP, ≈5.7% with a zero debt beta), and set it against the measured 5.8% ROIC. That gives only ≈$7.5-13 per diluted share; $24.52 requires a ≈4.5% WACC, which for that beta means an ERP of ≈4.6%. An SOTP on 628.6M common-equivalent shares values the regulated business at ≈1.74x 2020 rate base, against an after-tax AR/OK private mark of 1.89x (2.5x headline), so a full breakup is worth at most ~$28 (+14%). The price therefore sits inside the $21-28 SOTP band but above the conservative DCF, which fits the engine's +2.5% P/E-band value: fair valuation, no relevant margin of safety. Still open: whether 0.75 really is an asset beta (it implies an equity beta of ≈1.2-1.3, unusual for a regulated franchise), the June-30 ENBL/ET prices, peer EV/rate-base multiples for the electric half, and how much of the $2.19B storm asset Texas and Minnesota allow.

**Evidence it rests on**

- P43: The engine's market cap ($13.53B) uses 551.87M shares, the count at 2021-03-31. The common-equivalent count is higher. There were 580,495,853 shares outstanding at 2021-04-29. The last 187,500 Series C shares converted into 12,246,897 shares on 2021-05-07. The 977,400 Series B shares convert on 2021-09-01 at the maximum 36.698 ratio as long as the price stays below $27.2494, which adds 35.87M shares. That makes 628.6M common-equivalent shares, worth $15.41B at $24.52 (+$1.88B). The engine's EV ($27.43B = $13.53B + $14.05B long-term debt − $0.146B cash) also leaves out $1.79B of current debt (current long-term debt $1,563M, current securitization $212M, ZENS debt $13M) and the $800M Series A perpetual preferred. On the 10-Q balance sheet (debt $15,836M, cash $146M) the claims-based EV is about $31.9B, 16% above the engine's figure. On the engine's own 2020 EBITDA (~$2.23B) that is 14.3x rather than 12.3x. Diluted P/B is about 1.94x ($15.41B over $7.93B of common-equivalent book excluding Series A), not 1.55x. The 10-Q's own Q1 diluted weighted count of 631.4M confirms the denominator.
- P44: SOTP transaction mark: the Arkansas/Oklahoma LDCs are being sold for $2.15B gross. That is $1.725B net of $425M of storm gas costs, or 2.5x their ~$700M 2020 year-end rate base per the Q1 2021 slides. Management's own bridge takes off ~$400M of taxes and costs, leaving $1.325B net proceeds, so the after-tax multiple on the same 2020 rate base is 1.89x. The SOTP bridge at the 2020 year-end balance sheet has these parts. Debt excluding the $747M non-recourse securitization is $12.69B. Add Series A $0.80B, the ZENS derivative net of the related securities $0.08B, and a PV of ~$0.37B for the $471M ZENS deferred tax; together these claims are $13.94B. Non-core assets: AR/OK $1.325B after tax, Enable/ET ~$1.08B after tax, ESG ~$0.45B (its $438M Corporate & Other goodwill used as a proxy). On those inputs, the $15.41B fully diluted equity value implies 1.74x EV on the remaining ~$15.2B of 2020 regulated rate base. That base is the Investor Day $15.9B ($8.8B electric + $7.1B gas) less AR/OK. Applying the 1.89x after-tax private mark to the whole remaining rate base gives ~$28.1/share (+14%). The 2.5x pre-tax headline would give ~$42.8, but that ignores the tax leakage the company itself discloses. Each 0.1x of multiple is about $2.4/share. The purchase price also adjusts for capex at closing (year-end 2021), so the multiple on the rate base actually handed over is lower than 2.5x/1.89x by an amount the dossier does not give.
- P45: Midstream part: 233,856,623 Enable common units at $6.48 (the 2021-03-31 close per the 10-Q) are worth $1.515B and convert into ~201.0M Energy Transfer units at 0.8595. Add ~$385M of ET Series G preferred received for the $363M of Enable Series A preferred and $5M cash for the GP interest, and subtract the $30M payment to OGE: ~$1.875B pre-tax, or ~$2.98 per diluted share. Book carrying values are $852M (common) plus $363M (preferred). The 10-K carries a $624M deferred tax liability on the investment in unconsolidated affiliates. At the 24% blended rate, a sale at market would crystallize roughly $0.80B of tax ($624M plus 24% of the ~$0.73B excess over book), leaving ~$1.08B, or ~$1.71/share. The merger is designed to be tax-free to Enable holders, so tax arises only when ET units are sold. Using the after-tax value, the market pays ~18.2x for 2021 utility EPS guidance of $1.24-1.26 ((24.52 − 1.71)/1.25).
- P4: The engine's DCF is UNAVAILABLE for lack of a tax rate. The filings supply one: the 21% federal statutory rate in Note 15 and the 24% blended rate in the Q1 2021 slides. The engine's 0.75 is an asset (unlevered) beta, so it prices the operating assets directly. Unlevered cost of capital = 1.49% (FRED DGS10, 2021-06-29) + 0.75 × 5.5% ERP = 5.62%. Leverage is held at market weights: E 48% / P 2.5% / D 49%, using $15.41B diluted equity, $0.80B Series A and $15.84B of 10-Q debt. With the 24% tax shield on Baa debt at 3.36% (FRED DBAA), WACC = 5.62% − 0.24 × 0.49 × 3.36% ≈ 5.2%. That is equivalent to a levered equity beta of ≈1.17 and a cost of equity of ≈7.9%. Re-levering with a zero debt beta (Hamada) instead gives an equity beta of ≈1.34, a cost of equity of ≈8.8% and a WACC of ≈5.7%. The measured 5.8% ROIC is therefore only ~0.6pp above a 5.2% WACC. Two-stage value-driver DCF on regulated rate base excluding AR/OK: $15.2B (2020) grows to $25.2B (2025E, Investor Day), funded by the $16.7B 2021-25 capex plan. NOPAT is 5.8% of opening rate base. 2021-25 FCFF sums to ≈ −$4.4B undiscounted. Terminal value = 25.2 × (5.8% − 2.0%)/(WACC − 2.0%). Regulated EV comes to $19.4B at 5.2% WACC and $15.8B at 5.7%, or ≈$13.2 and ≈$7.5 per diluted share after the premise-2 bridge. The $24.52 price requires a WACC of ≈4.5% (EV ≈$26.5B). For a 0.75 asset beta that means an ERP of only ≈4.6%; at a 5.5% ERP it means an asset beta of ≈0.62. Each 0.1pp of WACC is worth ≈$1.3/share at 5.2% and ≈$2.1/share near 4.5%. Each +0.5pp of return on rate base adds ≈$5.5-7.1/share. Allowed ROEs: approved at 9.4% for Houston Electric and 9.65% in the Beaumont/East Texas settlement; 9.7% in the Indiana South settlement, still pending; 10.15% requested in the Indiana North, Indiana South and Minnesota gas cases. The company's own March 2020 impairment test shows the discount-rate sensitivity: higher discount rates alone took Indiana Electric's fair value down to carrying value, a $185M goodwill impairment. Goodwill of $4.70B is 13% of total assets and ~30% of the fully diluted equity value.
- P5: Two balance-sheet items outside 'Total Debt' move the bridge. First, ZENS. At 2021-03-31 the indexed-debt derivative was $927M against $848M of ZENS-related securities. Deferred taxes due on retirement were about $471M at year-end 2020 and ~$490M at 2021-03-31. That is a cash claim due by the 2029 maturity at the latest, worth ~$0.37B or ~$0.60/share at present value, and it does not appear in the engine's debt. Second, storm gas costs. The February 2021 storm created ~$2.19B of gas-cost regulatory assets: CERC $2.075B, including Texas $1.105B, Minnesota $470M and Arkansas $343M; Indiana adds $114M. These were funded by $1.7B of new CERC notes in March 2021, which raises 3/31 debt without adding rate base. Recovery is approved or under way in Arkansas (5 years) and North Louisiana, and pending in Texas (securitization) and Minnesota. All of it is subject to prudency review. Each 10% disallowance is ~$0.22B, about $0.35/share. The AR/OK buyer takes over ~$0.42B of that exposure.

**Sources**

- 10-K filed 2021-02-25, Filing text
- 8-K filed 2021-04-29, 8-K
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "CNP's regression equity beta against the S&P 500 (e.g. 60-month), the leverage and debt-beta assumptions behind the engine's 0.75 'Asset Beta', and as (MISSING)
- {"data": "Closing prices of Enable Midstream (ENBL) common units and Energy Transfer (ET) common units on 2021-06-30, and the tax basis of the company's Enable  (MISSING)
- {"data": "Public-market EV/rate base and forward P/E for pure-play regulated electric T&D and gas LDC peers, plus recent electric T&D transaction marks with dis (MISSING)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Yes, there is a significant sign of emerging catalysts. Two signed transactions, both driven by the company, fall due in 2H 2021. The first is the Enable/Energy Transfer exchange, worth about $1.9B at the 2021-03-31 Enable price, with unitholder consents in hand and HSR clearance outstanding. The second is the $2.15B sale of the Arkansas and Oklahoma LDCs at 2.5x rate base, against roughly 1.4-1.6x implied by the company's own EV. A third catalyst is external and two-sided: recovery of about $2.2B of storm gas cost, of which Texas's $1.1B still awaits a securitization law. Together they move about $4B, roughly 26-30% of market value, within about six months, which is an appropriate time frame. The likely effect is a moderate re-rating and balance-sheet repair, which Homm would class as small price jumps, not a tenfold move. The company has no ten-bagger or spawner profile: it is a regulated utility selling businesses rather than spawning them, with 6-8% guided growth and allowed ROEs of about 9.3-10.0% across its jurisdictions (9.4% at Houston Electric, 9.5% in Arkansas, 9.65% in Beaumont/East Texas, 9.7% in the Indiana South settlement, 9.95% in Louisiana, 10% in Oklahoma, and 9.292% in Mississippi, with 9.81% in its pending RRA). The engine's federal-legislation and FOMC candidates are not counted, because no figure in the dossier supports them. Still open are the ET unit price at closing, whether Texas enacted securitization by 2021-06-30, and who owns the stock. These decide how much of the effect is already priced.

**Evidence it rests on**

- P46: Enable/Energy Transfer merger. This is an internal, structural, positive catalyst. The agreement was signed 2021-02-16. The 10-Q records that CenterPoint Energy and OGE, who own 79.2% of Enable's common units, have already delivered written consents. What remains is Hart-Scott-Rodino (HSR) clearance and other customary conditions. Closing is guided to 2H 2021, and either party may walk away if it has not closed by 2021-11-30. The consideration has three parts: (1) 233,856,623 Enable units x 0.8595, about 201.0M Energy Transfer (ET) common units; (2) $5M cash for the GP interest; (3) ET Series G preferred units with about $385M liquidation preference, in exchange for the $363M of Enable Series A. At Enable's 2021-03-31 close of $6.48, the common stake marks at about $1,515M. With the preferred and cash, the total is about $1.9B, roughly 14% of the engine's $13.53B market cap. Carrying value is $852M + $363M = $1,215M. Enable currently pays Target about $48M a quarter ($39M on common units plus about $9M on the preferred).
- P47: Sale of the Arkansas and Oklahoma gas LDCs. This is an internal, positive catalyst and the largest single value event. The Asset Purchase Agreement was signed 2021-04-29 for $2.15B in cash, which includes about $425M of storm gas cost; the net price is $1.725B. The Q1 2021 investor deck puts this at 2.5x 2020 rate base (about $700M) and 38.0x 2020 standalone earnings of $36M, after an assumed $343M of regulatory debt. It also gives about $1,325M of net proceeds, about $300M more after tax than the Investor Day plan. The deal is to close by the end of 2021 and needs HSR, APSC and OCC approval. Either side may terminate if it has not closed within 12 months, or within 15 months if only regulatory approval remains. Scale: $2.15B is 15.9% of the $13.53B market cap. The $36M of earnings given up is about 5% of the roughly $667M forward earnings.
- P48: Recovery of the February 2021 storm costs. This catalyst is external, set by legislatures and regulators, and can cut either way. About $2.2B of incremental February 2021 gas cost (company estimate; $2.1B at CERC) sits in regulatory assets. Q1 2021 operating cash flow was -$1,681M, and CERC funded the cost with $1.7B of notes, including $1.0B floating at three-month LIBOR plus 0.5%. Status by state, per the 10-Q:
- Arkansas: $343M, recovery from May 2021.
- North Louisiana: recovery approved.
- Minnesota: a two-year recovery request for $470M is pending.
- Oklahoma: securitization bill passed ($79M).
- Texas: $1,105M awaits a securitization bill. The 8-K of 2021-05-06 records that the bill passed the House and was pending in the Senate.
The 10-Q ratings table shows Moody's outlook on CERC as Negative; the 10-K table dated 2021-02-22 showed it as Stable. By 2021-04-29, about 60 storm lawsuits named Target and Houston Electric; none is quantified.
- P4: Scheduled share conversions. This is an internal, mechanical event. The remaining 187,500 Series C shares converted into 12,246,897 common shares on 2021-05-07, after 28.6M shares were issued in April. That takes common shares from 551.9M at 2021-03-31 to about 592.7M. The 977,400 Series B shares convert on 2021-09-01 at 30.582-36.698 common shares each. At $24.52, below the $27.2494 initial price, conversion is at the maximum rate, about 35.9M shares. The engine's $13.53B market cap is $24.52 x 551.9M shares. On about 592.7M shares it is about $14.5B, and about $15.4B after the Series B converts. The Series B carries a $68M a year dividend requirement that ends at conversion.
- P5: The rate cases on the 2021 calendar are small:
- Indiana South settled at a $20.5M increase on a 9.7% ROE. The settlement hearing was 2021-06-24 and the order is expected in 2H 2021.
- Indiana North asks for $21M, with an order expected around October 2021.
- Minnesota's final $38.5M increase (MPUC order 2021-03-01, rates proposed for June 1) is below the $53M of interim rates collected since 2020, which implies a refund.
Together these are about $80M of revenue, about 1.1% of $7,418M. Houston Electric settled its case in March 2020 at a 9.4% ROE and does not have to file again until four years after that order.

**Sources**

- 10-Q filed 2021-05-06, 10-Q

**It lacked**

- {"data": "Energy Transfer LP common unit closing price and ET Series G preferred terms as of 2021-06-30, and at the Enable merger closing", "question": "Welchen (MISSING)
- {"data": "Texas Legislature 2021 regular session: final status of the gas-utility storm-cost securitization bill (Senate passage and Governor signature) and any (MISSING)
- {"data": "Institutional ownership and 13F/13D holdings, including Elliott's current position after the Series C conversions, plus short interest as % of float", (UNAVAILABLE)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The business half of Homm's test partly passes. The Houston wires franchise is a CCN monopoly with 30-40-year franchises and 14 years of highly consistent margins (CV 0.10), which rules out a structural long-term short. It is not a blue chip, though. Prices are regulated (Houston was awarded $13M of a $194M request at a 9.4% ROE), there is no consumer brand, the quarterly dividend was cut about 48% in April 2020 ($0.29 to $0.15), and capital allocation destroyed value. Behind the regulated core sit midstream, ESG guarantees, the ZENS tax and post-storm Texas risk, none of which the dossier explains fully. The price half fails. The margin of safety is +2.5%, the conservative DCF of about $7.5-13 is below the price, the price sits inside the $21-28 SOTP band, and the guided earnings yield is about 5.1% against 4.9% CPI. So I would not buy the whole company at $24.52 if the exchange closed for ten years. I would consider it at about $21 or below, after Texas storm-cost securitization is enacted. Still open: the Texas outcome, a measured WACC, and earned versus allowed ROE by jurisdiction.

**Evidence it rests on**

- P49: The core of the business is a legal monopoly built to last decades. Item 1 says there is no competing transmission and distribution utility in Houston Electric's area, and any entrant would need a PUCT certificate of convenience and necessity. At YE2020 it served 2,599,827 metered customers (2,615,917 at 3/31/2021 per the 10-Q) over 3,805 circuit miles of overhead transmission and 56,045 miles of distribution line. Its municipal franchises 'typically range from 30 to 40 years'. The engine rates margin durability HIGHLY_CONSISTENT_MARGINS: 14 years of real history, CV 0.10, and a consolidated GAAP operating margin of 14.0% against a 10-year median of 13.6%. In April 2021 an outside buyer agreed to pay $1.725B net for a slice of the gas business, the Arkansas and Oklahoma LDCs. The Q1 2021 deck puts that at 2.5x 2020 rate base.
- P50: The franchise is durable, but it is not a blue chip in Homm's sense, and it operates 'in a very average way'. Houston Electric asked for about $194M in its last case and settled for about $13M at a 9.4% ROE on a 42.5% equity ratio. The MPUC approved $38.5M of a $62M Minnesota request, and Item 1A warns that recoveries can fall below the national average. Houston Electric's direct customers are about 64 REPs, not consumers, so there is no consumer brand. NRG and Vistra affiliates paid $1,153M of its $2,911M revenue. The engine measures consolidated ROIC at 5.8%. The company cut its common dividend from $0.29 to $0.15 a quarter in April 2020 and reported a 2020 GAAP net loss of -$773M.
- P51: A whole-company owner would have to keep feeding the business capital. 2020 operating cash flow was $1,995M against capex of $2,596M, leaving FCF of -$601M, so common dividends ($392M) and preferred dividends ($137M) were funded externally. The engine measures cash-flow predictability as HIGHLY_VOLATILE_FCF: 12 years of real history, CV 4.83, positive in only 6 of 12 years. Q1 2021 operating cash flow was -$1,681M after a storm gas build of about $2.2B. The 2021-2025 capex plan in the 10-K table totals about $16.7B. Capital allocation has been poor:
- About $6B paid for Vectren in February 2019 added $4,339M of goodwill. A $185M Indiana Electric goodwill impairment followed, and the acquired Infrastructure Services business was sold within about 14 months.
- Enable was impaired by $1,541M.
- Common shares grew from 431M at end-2017 to about 592.7M after the May 2021 Series C conversion, and will reach about 628.6M once Series B converts on 9/1/2021.
- Item 1A notes that some lenders refuse to finance Target because of its coal generation.
- P4: There is no margin of safety at $24.52. The engine reads NO_REAL_MARGIN_OF_SAFETY at +2.5% (HISTORICAL_PE_BAND fair value $25.14). Factor 15 gives a conservative DCF of about $7.5-13 per diluted share, using an asset beta of 0.75 and a 5.5% ERP; the current price needs a WACC of about 4.5%. Factor 15's sum-of-the-parts band is $21-28, built on the after-tax LDC private mark of 1.89x rate base. Buying the whole company means paying about $15.4B of fully diluted equity (about 628.6M common-equivalent shares × $24.52), plus about $15.8B of 3/31/2021 debt and the $0.8B Series A preferred, for roughly $32B of claims in total. On the company's non-GAAP 2021 utility EPS guidance of $1.24-1.26, the earnings yield is about 5.1% ($1.25/$24.52). That is guidance, not a GAAP result, and compares with a Baa yield of 3.36% and CPI of 4.9%. The engine's trailing P/E of 20.3x sits at the company's own five-year median of 20.8x (Factor 11).
- P5: An owner of the whole company inherits claims that sit outside the headline debt, and the solvency reading needs interpreting.
- The engine's Altman Z is 0.56, 'Distress Zone' (an engineering addition). A reconstruction from the 3/31/2021 balance sheet gives about 0.55. Its components: sales/assets 0.21 (7,418/35,906); market equity/liabilities 0.50 × 0.6 = 0.30; EBIT/assets 0.029 × 3.3 = 0.10; working capital/assets -0.031 × 1.2 = -0.04; retained earnings/assets -0.013 × 1.4 = -0.02 (accumulated deficit -$482M).
- The credit ratings contradict a literal distress reading. CenterPoint Energy senior unsecured is rated Baa2/BBB/BBB, stable. CERC is A3 on negative outlook at Moody's, with up to $162M of collateral at risk if it falls below the threshold.
- The ZENS deferred tax sits outside the headline debt: about $471M at YE2020 and about $490M at 3/31/2021, payable on redemption or exchange.
- Parent guarantees of ESG obligations carry about $518M of maximum estimable exposure, alongside 61 open surety bonds with an aggregate face of about $610M.
- There is the roughly $2.2B storm gas regulatory asset, on which the 10-Q says the company 'may not earn a return on all amounts deferred', and about 60 storm lawsuits that are not quantified.

**Sources**

- 10-K filed 2021-02-25, Item 1: Business
- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Texas 87th Legislature: final enacted text and status, as of 2021-06-30, of the gas-utility storm-cost securitization bill, plus any Railroad Commissi (MISSING)
- {"data": "Measured WACC inputs at 2021-06-30: CNP 60-month regression equity beta vs S&P 500 and the leverage/debt-beta assumption behind the engine's 0.75 asse (UNAVAILABLE)
- {"data": "Jurisdiction-level 2020 rate base and earned vs allowed ROE (PUCT earnings monitoring report for Houston Electric; state commission earnings reports f (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The short can be hedged against the sector factor. Long XLU (ρ +0.69) is the main counter-position, and EXC (+0.61) is the only qualifying peer. A long ENBL/ET leg of about 11% of notional removes the embedded midstream stake. About 72% of the stock's volatility still stays unhedged, because Texas storm-cost securitization, the LDC sale mark, Elliott's board influence and CERC's Negative outlook are risks specific to the company. Hedging with XLU also cancels the rate-shock edge Factor 7 found, which leaves this NEUTRAL_MARKET_PERFORMER little alpha to collect.

Homm's two pair-trade functions point to different names. EXC correlates best but makes a poor long: it has the lowest margin of the eight (8.5%) and the second-richest positive P/E (39.9x, behind D at 73.6x). SO (19.0x, 24.0% margin, ρ 0.58) is the better long leg. The search covered peers and the sector ETF. Still unknown: the hedge's cost (IV, borrow, the long leg's yield), the exact hedge ratios, and correlation to a real portfolio, since none was supplied.

**Evidence it rests on**

- P52: Over the 252 trading days to 2021-06-30, CNP's price correlation with the sector ETF XLU was +0.69 and with EXC +0.61. Every other peer was below the 0.6 bar: SO +0.58, EIX +0.57, DUK +0.52, D +0.46, NEE +0.35, PCG +0.31. Computed from these figures, R² is 0.476 for XLU and 0.372 for EXC. Even an ideal minimum-variance hedge would leave about √(1−0.476) = 72% of CNP's stand-alone volatility with XLU, or about 79% with EXC. No portfolio was supplied, so correlation to an actual book could not be measured. XLU is the only proxy available.
- P53: Homm's pair trade needs a profit leg and a hedge leg. No single peer supplies both.

- CNP trades at 20.3x trailing P/E against a peer median of 34.7x, a 41.5% discount (computed).
- Its FY2020 GAAP operating margin of 14.0% ranks 5th of 8: NEE 30.1%, SO 24.0%, DUK 19.4%, D 14.5%, CNP 14.0%, PCG 9.5%, EIX 9.0%, EXC 8.5%.
- The 14.0% already absorbs a $185M goodwill impairment. Without it the margin is about 16.5% (computed). That figure cannot be compared with peers unless their one-offs are also stripped, so the GAAP-to-GAAP ranking is used here.
- EXC has the best peer correlation (0.61) but the lowest operating margin of the eight (8.5%). Its 39.9x trailing P/E is the second-highest positive P/E among peers, after D at 73.6x. DUK and PCG had no positive trailing P/E on the day. EXC is therefore the weakest peer on margin, but not on multiple.
- SO correlates at 0.58, just under the bar. It is cheaper than CNP (19.0x) and has a higher margin (24.0%).
- NEE has the strongest margin (30.1%) but correlates at only 0.35.
- P54: CNP holds 233,856,623 Enable common units (53.7%) and 14,520,000 Enable Series A preferred units, carried at $363M. Under the Enable Merger these become about 201.0M Energy Transfer common units (233,856,623 × 0.8595, computed) plus about $385M of ET Series G preferred. Closing is expected in 2H 2021. At Enable's $6.48 close on 2021-03-31 the common stake was worth about $1.52B, roughly 11% of the $13.53B market cap (computed). The dossier does not give Enable's price on 2021-06-30.
- P4: The largest upside jump risks for the short are specific to the company, and no index hedge covers them:

- (a) The Arkansas/Oklahoma LDC sale: $2.15B gross, $1.725B net of $425M of storm gas costs. The company's own 8-K slides put this at 2.5x 2020 rate base and 38.0x 2020 earnings. These are asset-level multiples. They are not on the same basis as the stock's 1.55x P/B or 20.3x P/E, which measure holding-company equity, so the two cannot be set against each other.
- (b) About $1.105B of Texas storm gas cost still has no securitization path.
- (c) A governance agreement with Elliott (May 2020) put two directors on the board and onto the Business Review and Evaluation Committee.

On the downside, Moody's rates CERC A3 with a Negative outlook. A downgrade below threshold could require up to $162M of collateral.
- P5: Options implied volatility, short float and borrow fee are all UNAVAILABLE. The short pays the 3.57% dividend yield. Share supply is rising:

- Shares outstanding went from 551.4M at year-end 2020 to 580.5M on 2021-04-29 after the Series C conversions. Another ~12.2M Series C shares convert on 2021-05-07.
- The 977,400 Series B preferred convert on 2021-09-01. With the stock at $24.52, below the $27.2494 initial price, they convert at the maximum 36.698 shares each, about 35.9M shares (computed).
- Fully converted, the count is about 628.6M shares, roughly +14% from year-end (computed).

**Sources**

- Step 1 Archetype Classification (Long/Short Direction Determination) -- DERIVED_METRIC (computed by this engine, not quoted): Over the 252 trading days to 2021-06-30, CNP's price correlation with the sector ETF XLU was +0.69 and with EXC +0.61. Every other peer was below the 0.6 bar: SO +0.58, EIX +0.57, DUK +0.52, D +0.46, NEE +0.35, PCG +0.31. Computed from these figures, R² is 0.476 for XLU and 0.372 for EXC. Even an ideal minimum-variance hedge would leave about √(1−0.476) = 72% of CNP's stand-alone volatility with XLU, or about 79% with EXC. No portfolio was supplied, so correlation to an actual book could not be measured. XLU is the only proxy available.
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Daily return volatilities of CNP, XLU, EXC, SO and ENBL over the 252 trading days to 2021-06-30, their pairwise correlation matrix, and ENBL's closing (MISSING)
- {"data": "CNP and XLU listed option implied volatility, open interest and bid-ask by strike/expiry at 2021-06-30", "question": "Kann die Position über verschied (UNAVAILABLE)
- {"data": "CNP stock borrow fee, utilization and short interest % of float at 2021-06-30", "question": "Wurde ein genauer Analyseprozess über potenzielle Hedges  (UNAVAILABLE)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Accounting quality is the strongest of the four legs. Deloitte gave clean opinions on the statements and ICFR, the 2020 impairments were booked promptly, the Sloan ratio is -7.7%, and no restatement is disclosed.
The other three legs are weaker:
- Insider alignment: insiders own about 0.12% of the company. The CEO's progress toward his ownership guideline (roughly 60-68% on the guideline's own basis) rests mostly on unvested grants. The engine's cluster buying is plausible from the holdings but cannot be sized without Form 4s.
- Pay: it leans on management-defined adjusted earnings and on discretionary awards. The STI paid 146% in a year with a GAAP loss and TSR below the PSU threshold (18th position, 0% on that leg). Say-on-pay support went from 57% to 79.9%.
- Board independence: the Executive Chairman has two prior board ties to the CEO, which the proxy does not flag.
Transparency is reconciled but promotional. The 10-K's credit assurance was overtaken within two months by Moody's negative outlook on CERC.
Culture cannot be judged without employee-rating data. The filing's signals lean negative: safety slipped, and CEO and CFO turnover began before Elliott's May 2020 entry.
Net, this factor reads neutral to slightly negative: no governance premium, and a mild discount.

**Evidence it rests on**

- P55: The DEF 14A gives holdings as of 2021-03-05. The 19 executive officers and directors together hold 672,209 shares. That is about 0.12% of the 551.58M shares outstanding, or about USD 16.5M at USD 24.52, against a USD 13.53B market cap.
- CEO Lesar beneficially owns 25,420 shares, about USD 0.62M.
- His ownership guideline is 5x his USD 1.35M salary, or USD 6.75M. The guideline counts unvested stock awards, and he held 161,183 unvested RSUs at 2020 year-end. On the guideline's own basis that is 186,603 shares: about USD 4.58M at USD 24.52 (about 68%), or about 60% at the year-end price of USD 21.64. New officers get a reasonable period to comply, and any February 2021 grant is not in the dossier.
- New CFO Wells beneficially owns 0 shares. His 78,207 unvested RSUs (about USD 1.92M) count for roughly 98% of his USD 1.95M guideline (3x salary).
Three directors hold more than their only disclosed grants:
- Lesar: 25,420 against an 8,310-share director grant, 17,110 more.
- Smitherman: 36,310 against 8,310, 28,000 more.
- Cummings: 7,987 against 6,487, 1,500 more.
This fits the engine's 'Cluster Buying' read. But the dossier has no Form 4 log with dates, prices, transaction codes or dollar amounts, so the purchases cannot be sized or timed.
- P56: The 2020 STI funded at 146% of target. Its largest metric, Overall Company Core Net Income (35% weight), paid 200%: USD 592M against a USD 534M target. That metric excludes midstream results and goodwill impairments. Under GAAP the company lost USD 949M to common shareholders (-USD 1.79/share).
The 2018-2020 PSUs vested at only 58%. Their TSR leg paid 0% because the company ranked 18th, below the 14th-position threshold. The cumulative net income leg paid 135%.
Several payments went beyond the plan formula:
- Lesar received a full-year STIP of USD 2,463,750 for six months' service. His 2020 summary compensation was USD 11.95M.
- Executive Chairman Carroll was not STIP-eligible. He received USD 500,000 cash, a fully vested USD 1.5M stock award, and a further USD 881,475 described as what he would have received under the STIP.
- Former CEO Prochazka received a USD 7,348,584 lump sum when he left.
Say-on-pay support was 57% in 2020 and 79.9% in April 2021 (334.9M for, 84.3M against).
- P57: Executive Chairman Carroll has been a director since 1992. He has two prior board ties to CEO Lesar:
- He has sat on Halliburton's board since 2006. Lesar was Halliburton's Chairman/CEO from 2000 to 2017 and Executive Chairman until December 2018.
- He has chaired Health Care Service Corporation since 2002. Lesar was its interim CEO from July 2019 to June 2020 and a director from 2018 to July 2020.
The proxy pays Carroll for 'identifying and selecting a new Chief Executive Officer': USD 500,000 cash plus a fully vested USD 1.5M equity award 'granted in July 2020 upon the appointment of Mr. Lesar'. Its description of the CEO search does not flag these two relationships. In 2021 Carroll drew the most 'against' votes of any nominee: 49.4M, or 11.8% of votes cast, against 1.0% for Lesar.
- P4: The booked accounting is clean and conservative:
- Deloitte, the auditor since 1932, gave unqualified opinions on both the statements and ICFR. Its critical audit matters were goodwill, the Enable impairment and rate regulation.
- No restatement is disclosed.
- The USD 1,541M Enable and USD 185M Indiana goodwill impairments were taken in Q1 2020, not deferred.
- The Sloan accrual ratio is -7.7%: OCF was USD 1,995M against a USD 773M net loss. The Beneish M-Score is UNAVAILABLE.
The presentation is more promotional:
- Headlines lead with 'guidance basis' EPS of USD 1.40 against a GAAP -USD 1.79. The bridge is reconciled in each release.
- Midstream EPS guidance was dropped for 2021.
- The 10-K put storm gas cost at a preliminary USD 2.5B (revised to USD 2.2B in the 10-Q) and said the company did not expect meaningful long-term changes to its credit ratings. By 2021-04-29, Moody's had moved CERC's A3 outlook from Stable (the 10-K's 2021-02-22 table) to Negative.
- P5: The dossier has no Glassdoor or Kununu data, so Homm's employee-rating test cannot be run. The filing's evidence on culture is mixed:
- Safety: the 2020 safety composite paid 24% after the Compensation Committee halved it for a serious work-related incident. The preventable vehicle incident rate was 2.11 against a 1.90 threshold (0% payout). DART was 0.98 against a 0.75 target.
- Customers: survey scores beat target, at 4.07 vs 3.96 for Houston Electric and 4.55 vs 4.47 for gas.
- Labour: 3,443 of 9,541 employees (36%) are unionized. The OPEIU Local 12 and Mankato contracts expire in 2021.
- Leadership: the CEO and CFO both turned over in 2020, and the turnover began before Elliott's entry. CEO Prochazka left on 2020-02-19, after the board decided in February that it was time for new leadership. CFO Liu resigned on 2020-04-01 after one year. Both dates fall before the 2020-05-06 Elliott governance agreement. Interim officers filled both roles until Elliott-seated director Lesar became CEO in July and Wells became CFO in September. A new general counsel, CHRO and customer EVP also arrived in July and August. Wells came from PG&E, whose Chapter 11 the filing discloses.

**Sources**

- DEF 14A filed 2021-03-12, DEF 14A
- 10-K filed 2021-02-25, Filing text
- 10-K filed 2021-02-25, Item 1: Business

**It lacked**

- {"data": "SEC Form 4 filings for all CNP officers and directors, 2020-05-06 to 2021-06-30 (transaction dates, open-market vs. grant codes, share counts, prices) (MISSING)
- {"data": "Glassdoor/Indeed employee rating time series for CenterPoint Energy 2016-2021 (overall rating, CEO approval, recommend-to-friend share)", "question":  (MISSING)
- {"data": "Beneish M-Score inputs for FY2019-FY2020 (receivables, gross margin, SG&A, depreciation, total accruals)", "question": "Ist die Accounting-Qualität de (UNAVAILABLE)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Margins are mid-range, at neither a cyclical high nor a low: 14.0% GAAP against a 13.6% 10-year median, at the 71st percentile of the company's own range. Dollar margin is expanding modestly on gas rate relief, merger integration, transmission trackers and flat O&M. The reported percentage is distorted by the $185M impairment and by gas-cost pass-through, and storm-cost recovery will compress it mechanically in 2021-2023 without a real squeeze. On the same consolidated GAAP basis, CNP is 0.5pp below the 14.5% peer median. Its ~49% gas-LDC mix is the likely cause, but without peer segment margins the gap cannot be split into mix and efficiency, so whether its margins beat comparable competitors remains open. No competitor can trigger a squeeze. Regulators can, through capped formula-rate bands, the roll-off of securitization equity return by 2024, the 2024 Houston rate case under a reconstituted PUCT, and prudence review of storm costs. Still open are the segment-level peer comparison, the final storm-recovery orders, and the margin-mix effect of the Arkansas/Oklahoma sale.

**Evidence it rests on**

- P58: Consolidated GAAP operating margin was 14.0% in 2020 ($1,039M on $7,418M), 14.2% in 2019 ($1,071M on $7,564M) and 13.8% in 2018 ($868M on $6,277M). The engine's 10-year median is 13.6%, which places 2020 at the 71st percentile of the company's own 14-year range. The 2020 figure is after a $185M non-cash goodwill impairment at Indiana Electric. Excluding it, 2020 would be 16.5% ($1,224M), a derived figure on a different basis from the GAAP history above. Revenue less cost of revenues ($7,418M − $1,488M utility gas, fuel and purchased power − $257M non-utility cost) was $5,673M, or 76.5% of revenue, against $5,545M (73.3%) in 2019. Revenue fell 1.9% while that dollar spread rose 2.3%. The Q1 2021 10-Q shows a GAAP operating margin of 17.8% ($453M on $2,547M), against 10.0% in Q1 2020 ($217M on $2,167M, which includes the $185M impairment).
- P59: The two segments diverged. Natural Gas segment GAAP operating margin was 8.5% in 2018 ($259M/$3,031M), 10.7% in 2019 ($402M/$3,750M) and 15.1% in 2020 ($550M/$3,631M). The filing attributes the 2020 change to rate increases (+$108M), twelve rather than eleven months of the Vectren LDCs (+$65M) and $40M lower merger-related O&M, partly offset by COVID (−$25M). The Electric segment margin was 14.5% in 2020 ($503M/$3,470M, after the $185M impairment) against 20.3% in 2019 ($714M/$3,519M). On the same segment basis before the impairment, 2020 was 19.8%. Houston Electric's own margin moved from 20.7% in 2019 to 19.8% in 2020 ($576M/$2,911M). Gas rate relief is in the pipeline. Minnesota approved +$38.5M against $53M of interim rates collected since January 2020. The 10-Q reports an Indiana South settlement of $20.5M at a 9.7% ROE, and Indiana North has requested $21M. Consolidated O&M was $2,744M in 2020 against $2,775M in 2019, and $669M in Q1 2021 against $674M in Q1 2020.
- P60: Gas cost is passed through, and the Q1 2021 10-Q shows the denominator effect directly. Natural Gas segment revenue rose $342M, cost of revenues rose $313M and operating income rose $27M (+9.3%), yet the segment's GAAP operating margin fell from 22.0% to 19.1% ($291M/$1,321M to $318M/$1,663M). The February 2021 storm added about $2.2B of incremental gas cost, carried as regulatory assets of $462M current and $1.7B non-current. That is about 1.6x the segment's entire 2020 cost of revenues of $1,358M. Recovery runs through gas-cost riders: Minnesota $470M over 2 years (requested), Arkansas $343M over 5 years, Indiana $114M over about 12 months and North Louisiana $75M over 3 years. Texas ($1,105M) awaits securitization. Commodity input prices are +19.0% YoY, and Henry Hub is at $2.89.
- P4: Peer consolidated GAAP operating margins for FY2020 range from 8.5% to 30.1%: NEE 30.1%, SO 24.0%, DUK 19.4%, D 14.5%, PCG 9.5%, EIX 9.0% and EXC 8.5%, a median of 14.5% across 7 companies. CNP is at 14.0% on the same consolidated GAAP basis. The peer set is the largest regulated-electric companies, most of which own generation. Gas LDC revenue, which includes gas cost passed through, makes up 48.9% of CNP's revenue ($3,631M of $7,418M). The dossier gives no segment-level or subsidiary-level margins for any peer. Houston Electric's own GAAP margin (20.7% in 2019, 19.8% in 2020) therefore has no peer figure on the same basis to compare against. Houston Electric faces no competing wires utility in its territory. An entrant would need a PUCT certificate of convenience and necessity, and distributed generation 'has not been a significant factor to date.'
- P5: Regulators can squeeze margins, and part of the squeeze is already scheduled. The Houston Electric rate case granted +$13M against $194M requested, at a 9.4% ROE and 42.5% equity, with a $105M unprotected EDIT refund over 30-36 months. In the 2020 variance this appears as customer rates −$298M, offset by transmission +$364M, with EDIT refunds of −$32M. Formula rate plans automatically claw back over-earning. Arkansas allows a 9.5% ROE with a ±50bp band, and earning 11.79% produced a −$12M rate reduction. Oklahoma allows 10% with a ±50bp band, and earning 15.37% produced a −$2M credit. Securitization equity return recognized at Houston Electric fell from $74M (2018) to $45M (2019) to $31M (2020), and the remaining $137M runs off through 2024. The next Houston general rate case is due within 48 months of the March 9, 2020 order, so by about March 2024. According to the 10-Q, all three PUCT commissioners have resigned or announced their resignation since the storm.

**Sources**

- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-25, Item 1: Business

**It lacked**

- {"data": "FY2020 segment-level GAAP operating margins for peer pure transmission & distribution wires utilities (e.g. Oncor, AEP Texas) and gas LDCs (e.g. Atmos (MISSING)
- {"data": "Final regulatory orders on recovery period, carrying-cost treatment and Texas securitization for the ~$2.2B February 2021 gas-cost regulatory asset, p (MISSING)
- {"data": "Jurisdiction-level revenue and operating income for the Arkansas and Oklahoma gas LDCs being sold under the April 29, 2021 Asset Purchase Agreement",  (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

Neither direction reaches Homm's 3:1 at USD 24.52. The engine's short is −0.25:1 (−0.51:1 after the dividend it must pay), because its own P/E-band target of USD 25.14 lies above the price. A 3:1 short with this stop would need USD 17.17, below the 52-week low, the SOTP floor and the private LDC mark, and even Factor 7's rate-shock and crash scenarios reach only 0.94-1.64:1. A long is 0.36-1.2:1 today and reaches about 3:1 only from an entry near USD 21, targeting the about USD 28 breakup value with a stop below USD 18.40, provided the LDC sale closes. The stop distance roughly equals the USD 2.51 per share of storm costs still pending in Texas and Minnesota, so those regulatory orders, not price levels, are the real stop triggers. The portfolio-level distribution of CRV, Homm's second question, cannot be answered because no portfolio was supplied.

**Evidence it rests on**

- P61: The engine's setup is a short, and its own target sits above the price. Price is USD 24.52. The target is USD 25.14, taken from the stock's own 5-year median P/E of 20.77x against the current 20.26x (Factor 11). The stop is USD 26.97, which is +10.0% from the price and 3.0% above the 52-week high of 26.18. That makes the short's reward 24.52 − 25.14 = −USD 0.62 against a risk of 26.97 − 24.52 = USD 2.45, or −0.25:1. The engine rounds this to −0.2:1. A short also pays the dividend for as long as it is held. At the current USD 0.16 quarterly rate that is USD 0.64 a year, which turns the 12-month reward into −USD 1.26 and the ratio into −0.51:1. On the engine's 3.57% yield the carry would be USD 0.875 and the ratio worse still. Read as a long, the same numbers offer only +USD 0.62 (+2.5%), and the stop as given sits above the price, so the long has no valid stop.
- P62: With the stop at USD 26.97, a 3:1 short needs a target of 24.52 − 3 × 2.45 = USD 17.17 (−30%). Including the USD 0.64 dividend carry it needs USD 16.53. That level is below the 52-week low of USD 18.40 and below Factor 15's SOTP floor of USD 21. It is also inconsistent with the private-market mark from the Arkansas/Oklahoma LDC sale: 2.5x 2020 rate base, or 1.89x after tax. Factor 7's macro scenarios do not get there either. A rate shock of −12% (to USD 21.58) gives (2.94 − 0.64) / 2.45 = 0.94:1. A −19% valuation crash (to USD 19.86) gives 1.64:1. A move all the way to the 52-week low gives 2.24:1. The only support for a sub-USD 17 value is Factor 15's conservative DCF of about USD 7.5-13. Factor 15 itself says that figure rests on a beta/ERP assumption which the private marks contradict.
- P63: The long side also fails at USD 24.52. To the P/E-band target, 12-month reward is USD 0.62 plus USD 0.64 dividend, or USD 1.26. Against a stop at the SOTP floor of USD 21 (risk USD 3.52) that is 0.36:1. Even to Factor 15's full after-tax breakup of about USD 28.1 (+3.58 plus 0.64 carry = USD 4.22), the ratio is 1.2:1 with that stop. A 3:1 long to USD 28.1 would need a stop no lower than USD 23.11 (−5.7%), and the stock's 52-week range spans 31.7% of the price. Entering at about USD 21 instead, with USD 28.1 as the target and the 52-week low of USD 18.40 as the stop, gives (7.10 + 0.64) / 2.60 = 2.98:1. Without the carry it is 2.73:1. To the P/E-band target from USD 21 the ratio is only 1.84:1.
- P4: Storm gas costs are still pending in Texas (USD 1,105M, awaiting a securitization path) and Minnesota (USD 470M, a two-year recovery request filed 2021-03-15). Together that is USD 1,575M, or about USD 2.51 per share on Factor 15's 628.6M common-equivalent shares, roughly 10.2% of the price. The engine's stop distance is USD 2.45 (+10.0%). Factor 15 values each 10% disallowance of the full USD 2.19B storm asset at about USD 0.35 per share.

**Sources**

- Yahoo Finance Real-Time Quote / Market Price -- DERIVED_METRIC (computed by this engine, not quoted): The engine's setup is a short, and its own target sits above the price. Price is USD 24.52. The target is USD 25.14, taken from the stock's own 5-year median P/E of 20.77x against the current 20.26x (Factor 11). The stop is USD 26.97, which is +10.0% from the price and 3.0% above the 52-week high of 26.18. That makes the short's reward 24.52 − 25.14 = −USD 0.62 against a risk of 26.97 − 24.52 = USD 2.45, or −0.25:1. The engine rounds this to −0.2:1. A short also pays the dividend for as long as it is held. At the current USD 0.16 quarterly rate that is USD 0.64 a year, which turns the 12-month reward into −USD 1.26 and the ratio into −0.51:1. On the engine's 3.57% yield the carry would be USD 0.875 and the ratio worse still. Read as a long, the same numbers offer only +USD 0.62 (+2.5%), and the stop as given sits above the price, so the long has no valid stop.
- 8-K filed 2021-04-29, 8-K

**It lacked**

- {"data": "The investor's current portfolio: positions, asset-class weights and each position's target/stop CRV", "question": "Wie verteilt sich das CRV innerhal (MISSING)
- {"data": "CNP options implied volatility and 60-day realized daily volatility at 2021-06-30, plus short interest and borrow cost", "question": "Beläuft sich mei (UNAVAILABLE)
- {"data": "Status at 2021-06-30 of the Texas gas-utility storm-cost securitization legislation and any Railroad Commission financing order for CERC's USD 1,105M, (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Probabilities can be calculated for this thesis because its drivers are dated binaries with disclosed conditions. The ENBL/ET closing is about 85% likely, the AR/OK sale about 75% and Texas storm securitization about 65%, and Factor 7's macro scenarios cover the rest. They are judgment-set, though, not market-calibrated, since implied volatility is unavailable. At the engine's own target the short's probability of success is 0%. On a four-scenario weighting that is generous to it, the success probability is at most about 40% and lower once path dependence is counted. Its risk-adjusted CRV is about 1.1:1 net of carry (1.8:1 gross). A long at USD 24.52 weighs out at about 1.2:1, so neither direction reaches Homm's 3:1. The only route to 3:1 is a long near USD 21 after the AR/OK approvals and Texas enactment. That route needs a success probability of at least 50%, against a joint probability of about 49% today. It is open whether Texas enacted securitization by 2021-06-30, and that is the fact most likely to move this verdict.

**Evidence it rests on**

- P64: The first scenario driver is the Enable/Energy Transfer exchange. It is a dated binary event whose vote risk has already been removed. Holders of 79.2% of Enable's common units, CenterPoint Energy and OGE, have delivered written consents. The 10-Q says closing is expected in 2H 2021 'subject to customary closing conditions, including Hart-Scott-Rodino antitrust clearance', and Factor 16 records an outside date of 2021-11-30. Factor 15 values the consideration at about USD 1.875B pre-tax, roughly USD 2.98 per share on 628.6M common-equivalent shares, and USD 1.71 per share after tax. That is about 12% of the USD 24.52 price on the pre-tax basis. I put the probability of closing inside the window at 85%. I set it conservatively below 90% because the outcome of the HSR review is not in the dossier.
- P65: The largest uncertain driver is the Texas storm-gas-cost recovery of USD 1,105M, about USD 1.76 per share on 628.6M shares. Together with Minnesota's pending USD 470M it comes to USD 1,575M, or USD 2.51 per share. Point 21 found this roughly equals the USD 2.45 stop distance. The 10-Q says a securitization bill 'is progressing'. The 2021-05-06 earnings slides say it passed the House and was pending in the Senate. Whether it was enacted by 2021-06-30 is not in the dossier. Two neighbouring jurisdictions support recovery: Oklahoma passed securitization, and the APSC allowed Arkansas recovery from May 2021. I put the probability of enactment plus a Railroad Commission financing order at 65%. I put Minnesota's recovery at about 80%.
- P66: The engine measures the payoff as +2.5% if right (target USD 25.14) and +10.0% if wrong (stop USD 26.97). For the short, the 'right' outcome therefore lies above the USD 24.52 price, so the probability of success at the engine's own target is 0%. I weight four 12-month scenarios instead, building on Factor 7's set:
(A) Clean execution: ENBL closes, the AR/OK sale closes and Texas recovers, with benign rates. Price USD 27.50, probability 25%. That is the ~41% joint catalyst probability (0.85 × 0.75 × 0.65) times about 60% for no rate shock.
(B) Execution offset by a rate headwind. Price USD 25.14, probability 35%.
(C) Rate/taper shock. Price USD 21.58 (−12%), probability 22%. This is trimmed from Factor 7's 25% because the 10Y fell from 1.69% on 2021-05-12 to 1.49% on 2021-06-29, but CPI is still 4.9%.
(D) Market correction or severe company-specific failure. Price USD 19.86 (−19%), probability 18%. That is Factor 7's 10%, held low by VIX 15.8 and a 0.9% recession probability, plus about 8% for an idiosyncratic break.
The expected price is USD 24.00 (−2.1%). For the short, with the stop at 26.97 hit in A, the probability-weighted gain is 0.22×2.94 + 0.18×4.66 = 1.49 and the probability-weighted loss is 0.25×2.45 + 0.35×0.62 = 0.83, giving 1.79:1 gross. Net of the USD 0.64 dividend carry (about USD 0.32 for the half-year before the stop in A), the figures are 1.23 against 1.13, giving 1.08:1 and an expected value of about +USD 0.10 (+0.4%).
- P4: The long side does not reach 3:1 either.
- At USD 24.52, with a stop at the SOTP floor of USD 21 and the same four scenarios including the dividend, the long's probability-weighted gain is 0.25×3.62 + 0.35×1.26 = 1.35 against a loss of 0.22×2.30 + 0.18×3.20 = 1.08, about 1.24:1.
- Point 21's setup enters at USD 21, targets the ~USD 28.1 after-tax breakup and stops at USD 18.40. Unweighted it pays 7.74 against 2.60 (2.98:1). Probability-weighted it reaches 3:1 only if p × 7.74 ≥ 3 × (1−p) × 2.60, which needs a probability of reaching the target of at least 50.2%.
- The USD 28.1 target needs the AR/OK sale to close (75%) and Texas to recover (65%). Treated as independent, the joint probability is about 49%.
- The sale needs HSR, APSC and OCC approval and can be terminated after 12 months, or 15 months if only regulatory approval remains.

**Sources**

- 10-Q filed 2021-05-06, 10-Q
- Monte Carlo Win Probability Simulator -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures the payoff as +2.5% if right (target USD 25.14) and +10.0% if wrong (stop USD 26.97). For the short, the 'right' outcome therefore lies above the USD 24.52 price, so the probability of success at the engine's own target is 0%. I weight four 12-month scenarios instead, building on Factor 7's set:
(A) Clean execution: ENBL closes, the AR/OK sale closes and Texas recovers, with benign rates. Price USD 27.50, probability 25%. That is the ~41% joint catalyst probability (0.85 × 0.75 × 0.65) times about 60% for no rate shock.
(B) Execution offset by a rate headwind. Price USD 25.14, probability 35%.
(C) Rate/taper shock. Price USD 21.58 (−12%), probability 22%. This is trimmed from Factor 7's 25% because the 10Y fell from 1.69% on 2021-05-12 to 1.49% on 2021-06-29, but CPI is still 4.9%.
(D) Market correction or severe company-specific failure. Price USD 19.86 (−19%), probability 18%. That is Factor 7's 10%, held low by VIX 15.8 and a 0.9% recession probability, plus about 8% for an idiosyncratic break.
The expected price is USD 24.00 (−2.1%). For the short, with the stop at 26.97 hit in A, the probability-weighted gain is 0.22×2.94 + 0.18×4.66 = 1.49 and the probability-weighted loss is 0.25×2.45 + 0.35×0.62 = 0.83, giving 1.79:1 gross. Net of the USD 0.64 dividend carry (about USD 0.32 for the half-year before the stop in A), the figures are 1.23 against 1.13, giving 1.08:1 and an expected value of about +USD 0.10 (+0.4%).

**It lacked**

- {"data": "Final status as of 2021-06-30 of the Texas gas-utility storm-cost securitization bill (Senate passage, Governor signature) and any Railroad Commission (MISSING)
- {"data": "CNP listed-options implied volatility and option-implied price distribution (skew across strikes) at 2021-06-30", "question": "Ist es möglich Wahrsche (UNAVAILABLE)
- {"data": "APSC and OCC procedural schedules for the AR/OK LDC sale, and HSR status (any second request) for the Enable-Energy Transfer merger", "question": "Bel (MISSING)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

The Greenblatt check does not support a long. On every basis CNP's earnings yield (3.8-4.7%) and ROC (4.8-5.5%) sit far below Greenblatt's 6% floor, and his own screen excludes utilities. The engine's #1-of-6 rank is therefore a within-industry relative reading that matches Factor 11's modest discount, and the floor-implied value of about USD 12-13 per share matches Factor 15's conservative DCF. As this analysis's AI cross-check, it supports the neutral, no-long thesis. It catches one fauxpas: Factor 18's hedged short sells the peer table's top-ranked name against lower-ranked EXC or XLU. The screen cannot see storm-cost recovery, the LDC sale mark or the Enable exit. The only published analyses available for comparison are the FactSet consensus quoted in the company's February 2021 slides (2020 consensus USD 1.34 against USD 1.40 guidance-basis EPS) and the rating outlooks (CERC Negative at Moody's).

**Evidence it rests on**

- P67: The engine measured ROC at 4.8% and earnings yield at 3.8%, the latter being about USD 1,039M of FY2020 EBIT over a USD 27.43B EV. It ranks CNP #1 of 6, but only against regulated-electric peers: a combined score of 3 against 6 for EXC and DUK and 7 for NEE. Greenblatt's own screen ranks the whole market and leaves utilities and financials out. In The Little Book he also sets 6% as the minimum earnings yield to accept when bond yields are lower. Measured against that floor, CNP's 3.8% is 2.2pp short. It is only 0.44pp above the 3.36% Moody's Baa yield. The filing says rates are set on invested capital, and the most recent Houston order allowed a 9.4% ROE on a 42.5% equity layer.
- P68: The measured 3.8% EY divides FY2020 GAAP operating income of USD 1,039M by an EV built on mismatched periods. The income figure absorbs the USD 185M Indiana Electric goodwill impairment booked in Q1 2020. The EV's USD 14.05B debt is the 2021-03-31 long-term balance, which already includes the March storm financings. Trailing EBIT matched to 2021-03-31 is USD 1,039M - 217M (Q1 2020) + 453M (Q1 2021) = USD 1,275M, which excludes the impairment. The yield under four bases, all computed:
- Engine EV: 4.65%.
- Adding the omitted USD 1,788M current debt, the USD 1,777M Series A/B preferred and the 40.8M Series C conversion shares (about USD 1.0B at USD 24.52), for an EV of about USD 32.0B: 3.98%.
- Additionally netting the Enable stake (233.9M units at USD 6.48 plus USD 363M preferred units, about USD 1.88B) and the USD 2,189M storm regulatory asset, for an EV of about USD 27.9B: 4.57%.
ROC on the 3/31/21 tangible base is about 5.5%. A 6% EY on USD 1,275M implies an EV of USD 21.25B. That equals about USD 12.4-13.2 per share on 592.7M shares, 46-49% below USD 24.52.
- P69: Long-term debt rose from USD 11,521M at 2020-12-31 to USD 14,048M at 2021-03-31, including USD 1.7B of CERC notes issued in March 2021 to fund working capital after the storm. Against that debt sit USD 2,189M of storm gas-cost regulatory assets. Of these, about USD 1.7B is non-current, which puts it outside Greenblatt's capital base of net working capital plus net fixed assets. The 10-Q warns the company may not earn a return on all of it. Recovery is uneven: Arkansas began collecting in May 2021, USD 425M flows through the price of the Arkansas/Oklahoma LDC sale, and Texas's USD 1,105M still awaits a securitization law.
- P4: In the engine's peer table, EXC ranks below CNP on both Greenblatt legs:
- ROC: EXC 3.4% (#4) against CNP's 4.8% (#2).
- EY: EXC 3.5% (#2) against 3.8% (#1).
- Combined score: EXC 6 against CNP's 3.
NEE's 2.7% EY ranks last. Factor 18 named long XLU (correlation +0.69) as the main hedge for a short CNP position and EXC (+0.61) as the only qualifying peer. Its preferred single-name long, SO, does not appear in the Greenblatt peer table.

**Sources**

- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis
- 10-Q filed 2021-05-06, 10-Q

**It lacked**

- {"data": "Full-market Magic Formula ranking at 2021-06-30 (US stocks above a market-cap floor, utilities included for this test): CNP's ROC and EY percentiles a (MISSING)
- {"data": "Peer EBIT and EV components on one stated basis (current debt, preferred, equity-method investments, shares at date) for EXC, DUK, NEE, PCG, EIX, plus (MISSING)
- {"data": "Published sell-side research and consensus at 2021-06-30: 2021-2022 EPS estimates, ratings and price targets for CNP", "question": "Unterstützt ein KI (MISSING)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The thesis runs on two clocks. The event leg is the Enable/Energy Transfer close (walk-away 2021-11-30) and the Arkansas/Oklahoma LDC sale (expected by end-2021, termination 2022-04-29 or 2022-07-29). It needs 2-4 quarters and fits the macro well, with recession probability at 0.9% and GDP at +6.4%. The fundamental leg is rate-base compounding through the 2021-2025 plan, storm-cost recovery running from Q1 2022 at earliest to five years, and Houston's next rate filing in roughly 2024. It needs 3-5 years and runs straight through the expected rate reversal, with 0.06% Fed funds against 4.9% CPI and $3.4B of floating debt, at a fair-valued price. The engine's 'next rate case order' is therefore not a near-term catalyst: the 2021 Indiana orders total only about $42M. The timeframe fits a modestly sized medium-horizon event position. A long-horizon hold fits only with a lower entry and a resolved Texas recovery. Two things stay open: whether the timeframe matches the investor's own portfolio strategy, because no holding window or strategy was given, and the Texas securitization outcome as of the analysis date.

**Evidence it rests on**

- P70: Both company-driven catalysts carry dated deadlines that fall within about 13 months of the analysis date.
- Enable/Energy Transfer exchange: closing is guided to 2H 2021. Either party may walk away if it has not closed by 2021-11-30, which is 153 days (about 5 months) after 2021-06-30.
- Arkansas/Oklahoma LDC sale ($2.15B gross, $1.725B net of storm gas cost): signed 2021-04-29. The 10-Q says it is 'anticipated to close by the end of 2021'. Either side may terminate after 12 months (2022-04-29, about 10 months out), or after 15 months (2022-07-29, about 13 months out) if regulatory approval is the only open condition.
Factor 16 sized the two deals at about $4B, roughly 26-30% of market value, with the Enable leg already public since 2021-02-16.
- P71: The balance-sheet repair after the storm takes 1-5 years.
- Status as of 2021-03-31: of the roughly $2.2B of storm gas cost, $462M sits in current and $1.7B in non-current regulatory assets.
- Texas ($1,105M): recovery cannot start before Q1 2022, and only if securitization is enacted. The 2021-05-06 deck records the bill as passed by the House and pending in the Senate.
- Minnesota ($470M): two-year recovery requested.
- Arkansas ($343M): five-year recovery.
- North Louisiana: three-year recovery.
- The 10-Q warns that the company 'may not earn a return on all amounts deferred'.
- P72: The engine's dominant catalyst, 'the next state general rate case order', is not a single datable event. The orders on the 2021 calendar are small:
- Indiana South: settled at $20.5M on a 9.7% ROE; hearing 2021-06-24, order in 2H 2021.
- Indiana North: $21M requested, order expected about October 2021.
Together that is about $42M, roughly 0.6% of $7,418M revenue. The material order is Houston Electric's, and its next filing is required only four years after the PUCT's 2020-03-09 final order, so by about March 2024. Factor 16 also found the engine's 7.6% implied-ROE gap is not like for like, because book equity includes $2.363B of preferred stock and $4.697B of goodwill.
- P4: The macro backdrop does not threaten the short window, but it lies across the long one.
- Cycle: the measured recession probability is 0.9% and real GDP is +6.4%.
- Rates: Fed funds is 0.06% against 4.9% CPI. Factor 5 placed the rate reversal 6-24 months out.
- Floating debt: rose to $3.4B at 2021-03-31 from $2.4B at year-end 2020. The 10-Q's own shock is a 10% relative rise, which adds only $1.7M a year because base rates are near zero. A 100bp absolute rise on $3.4B instead adds about $34M pre-tax, roughly $26M after the 24% blended rate, or about 3.9% of the engine's ~$667M forward earnings.
- Locked allowed returns: Houston's 9.4% ROE stays fixed until the roughly 2024 refiling.
- P5: On the long horizon the payoff is roughly 'earn the plan'. Management guides 6-8% annual Utility EPS growth on a 10% rate-base CAGR from a $16B five-year plan. The dividend is $0.16 a quarter ($0.64 a year), a 2.61% yield at $24.52; the dossier's 3.57% does not match the current rate. That gives about 9-11% nominal total return before any re-rating, against 4.9% CPI. Factors 15 and 17 put the price inside a $21-28 SOTP band, with a conservative DCF of about $7.5-13 and a +2.5% margin of safety. Factor 17 named about $21 as the level for a ten-year buy.

**Sources**

- 10-K filed 2021-02-25, Item 1A: Risk Factors
- 10-Q filed 2021-05-06, 10-Q
- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Final status as of 2021-06-30 of the Texas 2021 regular-session gas-utility storm-cost securitization bill (Senate passage, Governor signature), plus  (MISSING)
- {"data": "The investor's intended holding period and portfolio orientation (event-driven vs. long-term income/core allocation), including any benchmark or rate- (MISSING)
- {"data": "10-year US Treasury yield (FRED DGS10) at 2021-06-30, plus fed funds futures / FOMC dot-plot path for 2021-2023", "question": "Passt der Zeitraum zur  (MISSING)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

Neither textbook paradox fits cleanly. The Houston T&D franchise is a great business, but regulation caps its returns: ROIC of 5.8% sits near any plausible WACC and below the one authorized 6.86% overall return. The consolidated company destroyed value in 2019-2020 through the Enable loss, the Vectren goodwill impairment, the dividend cut and about 45% dilution. CNP is therefore no 'great company, bad long'. Its quality is too modest to be the trap. It does fit 'mediocre company, bad short', because the regulated monopoly, the 2.5x private mark on the AR/OK LDCs and regulatory-asset treatment of the storm costs anchor a $21-28 SOTP band around the $24.52 price. Intrinsic value does not justify a long either: +2.5% to the P/E-band target, below a conservative DCF, about 19.6x guided non-GAAP utility EPS. The stance is neutral, with a long considered only near $21 after Texas securitization. Still open: a measured WACC and earned versus allowed ROEs, which would settle the quality half the engine left UNRESOLVED; the Texas and Minnesota storm-cost outcomes; and the AR/OK closing.

**Evidence it rests on**

- P73: The best asset is a genuine franchise. Houston Electric operates under a PUCT certificate of convenience and necessity with no competing T&D utility in its area. It had 2,599,827 metered customers at year-end 2020, against 2,534,286 a year earlier (+2.6%), and its municipal franchises typically run 30-40 years. Price is not its to set: it asked for about $194M of revenue increases in April 2019 and the settlement gave it about $13M at a 9.4% ROE on 42.5% equity.
- P74: The engine measures ROIC at 5.8%. Its ROIC-WACC spread is UNAVAILABLE because no WACC was measured, which is why the engine's paradox quadrant reads UNRESOLVED. The only authorized overall after-tax return in the filings is Minnesota's 6.86% (MPUC order, March 2021). Indiana South's pending settlement is at 5.78%. Factor 15 rebuilt a WACC of about 5.2-5.7% from the engine's 0.75 asset beta and a 5.5% ERP, which puts the spread at about 0.1-0.6pp. These bases are not confirmed to be the same.
- P75: At the consolidated level 2019-2020 looks like a bad company. The 2020 GAAP net loss was $773M. The causes were a $1,428M loss on Enable (including a $1,541M impairment), a $185M goodwill impairment on the Indiana Electric unit bought with Vectren, and $182M of losses from discontinued operations. The quarterly dividend was cut from $0.29 to $0.15 in April 2020; the run rate of $0.64 implies a yield of about 2.61% at $24.52, not the measured 3.57%. Common shares grew from about 431M at end-2017 to 551,355,861 at end-2020 and 580,495,853 at 2021-04-29. On a fully diluted basis they reach about 628.6M once the Series B shares convert on 1 September 2021.
- P4: Private buyers are paying a premium for CNP's gas LDCs, the part with the secular headwind (city electrification bans, gas bypass). The Arkansas/Oklahoma LDCs sell for $2.15B gross, which is $1.725B net of $425M of storm gas costs: 2.5x their roughly $700M rate base, or about 1.89x after management's roughly $400M of taxes and costs. Factor 15 found the public price implies about 1.74x on the remaining regulated rate base. Its SOTP band of about $21-28 per share brackets the $24.52 price. The 10-Q states that the roughly $2.2B of storm gas cost is in regulatory assets and is 'probable of recovery'.
- P5: Taking quality out of the question, the intrinsic value checks do not justify a long:
- The engine's historical-P/E-band target is $25.14 against the $24.52 price, or +2.5%.
- Factor 15's conservative DCF gives about $7.5-13 per diluted share, and the price requires a WACC of about 4.5%.
- The SOTP band is about $21-28.
- On the company's non-GAAP 2021 utility EPS guidance of $1.24-1.26 the price is about 19.6x, an earnings yield of about 5.1%, against 4.9% CPI and a 3.36% Baa yield. Trailing GAAP P/E is 20.3x, on a different basis.
- The apparent discount to the 34.7x peer median P/E is, per Factor 11, an artifact of the peer set.

**Sources**

- 10-K filed 2021-02-25, Item 1: Business
- 10-K filed 2021-02-25, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "A measured WACC for CNP at 2021-06-30: a 60-month regression equity beta against the S&P 500, an equity risk premium and the leverage behind the engin (UNAVAILABLE)
- {"data": "Earned versus allowed regulatory ROE by jurisdiction for 2020: the PUCT earnings monitoring report for Houston Electric and the state commission earni (MISSING)
- {"data": "Short interest as % of float for CNP at 2021-06-30", "question": "Schlechtes Unternehmen - schlechte Short-Investition? (whether the market crowd is a (UNAVAILABLE)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

At $24.52 the price already embeds most of the thesis. On the guided $1.25 utility EPS and the $0.64 dividend (yield 2.61%, not 3.57%), it implies about 5-6% perpetual growth. That is the low end of the 6-8% target, it exceeds the roughly 4.6-4.9% that retained earnings can fund, and it requires a WACC of about 4.5%. The other theses are largely priced too: the LDC private mark (1.74x public against 1.89x after-tax private), the Enable exit and substantial storm-cost recovery, with the stock at 79% of its 52-week range. The engine's measured +123% EPS and +17.5% revenue momentum are base effects and gas pass-through, not growth. Valuation is fair rather than extreme, so company news should move the price by 5-14% per event, while rate news carries outsized leverage. Without consensus estimates, options skew or event-study prices, the consensus skew itself cannot be measured.

**Evidence it rests on**

- P76: The engine reports EPS growth of +123% and revenue growth of +17.5% for Q1 2021, and calls this a confirming signal. Neither figure is underlying growth. The EPS number compares diluted EPS of $0.56 with -$2.44, and the -$2.44 carried the Q1 2020 Enable impairment of $1,541M. My arithmetic: (0.56 + 2.44) / 2.44 = +123%. On the company's non-GAAP basis Q1 EPS was $0.59 against $0.60 (-1.7%), and utility EPS was $0.47 against $0.50 (-6%). On revenue, total rose from $2,167M to $2,547M (+$380M). Of that, $326M came from utility natural gas, fuel and purchased power, which rose from $609M to $935M. After deducting pass-through costs, revenue rose from $1,494M to $1,572M (+5.2%), which reflects the storm-month gas cost and weather.
- P77: The engine's PRICED_IN_GROWTH reads UNAVAILABLE, so I inverted the price myself. Inputs: $24.52 price; 2021 utility EPS guidance of $1.24-1.26 (19.6x on the $1.25 midpoint); the quarterly dividend of $0.16 declared on 2021-04-23. The $0.64 annual rate yields 2.61%, not the screen's 3.57%, which is 75bp below the 3.36% Baa yield. Factor 15 put the cost of equity at about 7.9-8.8%. Gordon inversion: g = r - D/P = 7.9% - 2.61% = 5.3% to 8.8% - 2.61% = 6.2%. Netting out the after-tax midstream stake of about $1.71 per share (price $22.81, D/P 2.81%) gives 5.1-6.0%. Internally funded growth is retention of 49% (payout 0.64/1.25 = 51%) times the 9.4-10% allowed ROEs, or about 4.6-4.9%. Factor 15 reached the same result from the other side: $24.52 requires a WACC of about 4.5%.
- P78: Three other theses are largely priced in already.
(a) LDC sale. On 2021-04-29 the company sold its Arkansas/Oklahoma LDCs for $2.15B, or 2.5x rate base headline. Factor 15 puts that at 1.89x after tax. Its SOTP, on 628.6M common-equivalent shares, shows the public market already paying about 1.74x for the remaining regulated rate base. The residual gap is about 0.15x, roughly $28 per share or +14%.
(b) Enable/Energy Transfer exchange. This has been public since 2021-02-16, and holders of 79.2% of the units have already consented.
(c) Storm-cost recovery. About $2.19B of the cost remains in regulatory assets. Texas's $1,105M (about $1.76 per share pre-tax) still awaited a Senate vote as of the filing.
The stock sits at 79% of its 52-week range ($18.40-26.18; (24.52-18.40)/7.78).
- P4: The stock is neither very expensive nor very cheap. Factor 15 found a +2.5% P/E-band margin against an SOTP band of $21-28. Factor 11 found the P/E discount to the 34.7x peer median to be an artifact of the peer denominator. Price sensitivity runs through two channels.
(1) Company news. Each event is worth about 5-14% of the price: a full Texas disallowance is about $1.34 per share after tax (5.5%), the whole storm asset about $3.48 pre-tax (14%), the residual LDC mark about +14%.
(2) Rates. With a market-implied WACC near 4.5%, Factor 15's model gives about $2.1 per share (8.6%) for each 0.1pp of WACC, and a 10% disallowance about $0.35 per share. The company's own March 2020 impairment test traced Indiana Electric's fair-value loss mainly to higher discount rates. Fed funds is 0.06% against 4.9% CPI.

**Sources**

- 10-Q filed 2021-05-06, 10-Q
- 8-K filed 2021-02-25, EX-99.1
- 8-K filed 2021-05-06, EX-99.2

**It lacked**

- {"data": "I/B/E/S or FactSet consensus EPS for CNP, FY2021-FY2023, as of 2021-06-30, with the estimate dispersion (high/low/standard deviation) and the consensu (MISSING)
- {"data": "CNP options implied volatility term structure and 25-delta put/call skew, plus short interest as % of float, as of 2021-06-30", "question": "Kann eine (UNAVAILABLE)
- {"data": "Daily CNP closing prices around 2021-02-16 (Enable/ET merger), 2021-04-29 (AR/OK LDC sale) and the Texas storm-securitization bill votes, together wit (MISSING)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The audit finds no bias in the later reasoning, but the engine's framing does carry anchors. The SHORT direction is contradicted by its own above-price target, and the regime label does not match GDP. The 'earned-versus-allowed ROE gap' it relies on compares consolidated equity, 54% of it goodwill and counted on a stale share count, with rate-base allowed returns. The input errors cut both ways. Using the correct 2.61% yield instead of the 3.57% Factor 7 used makes the rate-shock short somewhat stronger (about +1.5% net edge instead of +0.5%), while the stale share count and the electric-only peer set make the stock look cheaper than it is. Falsifying against Item 1A removes the short's liquidity leg, since March 2021 debt markets funded the storm costs, and leaves a single regulatory binary: Texas and Minnesota recovery. Three points stay open: whether Texas enacted securitization by 2021-06-30, earned ROE by jurisdiction, and the investor's currency and portfolio context. The conditional long near USD 21 from Points 21-22 also needs the price to fall about 14% just as the gating catalysts turn positive. Those two conditions work against each other, so that long should be treated as no position rather than as a long held in reserve.

**Evidence it rests on**

- P79: Three of the engine's own labels contradict its other figures. (1) The thesis is SHORT, yet the engine's target of USD 25.14 sits above the USD 24.52 price. Point 21 measured the short at -0.25:1 (-0.51:1 after the dividend), and Point 22 found a 0% chance of success at the engine's own target. (2) The regime is labelled STAGFLATION, but real GDP is +6.4% and the recession probability is 0.9%. Factors 1 and 7 both rejected that label. (3) The forward P/E (20.3x) is identical to the trailing P/E (20.3x). Factor 11 rebuilt the trailing figure from GAAP EPS of USD 1.21, so the 'forward' input is not a consensus estimate. On the guided USD 1.25 utility EPS the stock trades at about 19.6x.
- P80: A wrong input went uncorrected inside a step that passed its independent check. The dossier's dividend yield of 3.57% cannot be reproduced. The current USD 0.16 quarterly dividend annualises to USD 0.64, a 2.61% yield (Factor 11). Factor 7 (check PASSED) still built its rate case on 3.57%, calling the yield 'only about 21bp above Baa'. It also used 3.57% as the short's carry and so reached a net edge of only about +0.5% (a -4.1% expected move less 3.57%). On 2.61%, the yield sits 75bp below the 3.36% Moody's Baa yield, and Factor 7's net short edge is about +1.5% (4.1 - 2.61). A second input conflicts with the filing in the same way. The auxiliary 'Capital Expenditures' figure is USD 253M, while the cash-flow statement shows USD 2,596M, the number the -USD 601M FCF (1,995 - 2,596) is derived from.
- P81: The engine's dominant catalyst and primary kill-factor rest on an 'implied forward ROE of about 7.6%' (USD 667M on USD 8.73B of book equity) set against an average allowed ROE of 9.4%. The two figures are on different bases. The USD 8.73B (USD 8,716M at 2021-03-31) is total equity. It includes USD 2,363M of preferred and USD 4,697M of goodwill, which is 54% of the total and does not enter rate base. The numerator is trailing EPS on a stale share count. The engine's USD 13.53B market cap uses 551.6M shares, but the 10-Q shows 580,495,853 at 2021-04-29. Another 12,246,897 were due on 2021-05-07, taking the count to about 592.7M (USD 14.53B, +7.4%). Series B adds 29.9-35.9M more on 2021-09-01, for a total of about 622.6-628.6M (USD 15.3-15.4B).
- P4: The strongest case for the short in the company's own Item 1A is the February 2021 storm. Management estimated about USD 2.5B of incremental gas cost and said that recovery's amount and timing are uncertain and that interim financing 'may not be available on favorable terms or at all'. That last risk did not materialise. In March 2021, CERC issued USD 1.7B of senior notes (USD 700M at 0.70% and USD 1.0B at 3M LIBOR + 0.5%), Houston Electric issued USD 1.1B of general mortgage bonds, and the USD 1.7B bridge was terminated undrawn. The 10-Q books USD 2.19B of storm regulatory assets as 'probable of recovery'. The AR/OK buyer is paying USD 425M of storm costs in cash. One part of the risk did materialise: Moody's now shows CERC's outlook as Negative. The open exposure is Texas (USD 1,105M) and Minnesota (USD 470M).
- P5: Homm's structural biases, checked one by one. Currency: all operations are in eight US states, so a USD investor bears no translation risk. A non-USD investor bears dollar risk, and Factor 6 measured the USD at 9.28% weaker. Size: the market cap is USD 13.5-14.5B, a liquid large cap with no small-cap illiquidity premium to mislead. Industry: the engine files the company under 'Utilities - Regulated Electric' and benchmarks it against seven electric utilities. Yet the Natural Gas segment brought in USD 3,631M of FY2020 revenue (48.9%) against USD 3,470M for Electric (46.8%).

**Sources**

- Behavioral Bias Falsification Audit Log -- DERIVED_METRIC (computed by this engine, not quoted): Three of the engine's own labels contradict its other figures. (1) The thesis is SHORT, yet the engine's target of USD 25.14 sits above the USD 24.52 price. Point 21 measured the short at -0.25:1 (-0.51:1 after the dividend), and Point 22 found a 0% chance of success at the engine's own target. (2) The regime is labelled STAGFLATION, but real GDP is +6.4% and the recession probability is 0.9%. Factors 1 and 7 both rejected that label. (3) The forward P/E (20.3x) is identical to the trailing P/E (20.3x). Factor 11 rebuilt the trailing figure from GAAP EPS of USD 1.21, so the 'forward' input is not a consensus estimate. On the guided USD 1.25 utility EPS the stock trades at about 19.6x.
- Pre-Mortem Failure Mode Stress Model -- DERIVED_METRIC (computed by this engine, not quoted): A wrong input went uncorrected inside a step that passed its independent check. The dossier's dividend yield of 3.57% cannot be reproduced. The current USD 0.16 quarterly dividend annualises to USD 0.64, a 2.61% yield (Factor 11). Factor 7 (check PASSED) still built its rate case on 3.57%, calling the yield 'only about 21bp above Baa'. It also used 3.57% as the short's carry and so reached a net edge of only about +0.5% (a -4.1% expected move less 3.57%). On 2.61%, the yield sits 75bp below the 3.36% Moody's Baa yield, and Factor 7's net short edge is about +1.5% (4.1 - 2.61). A second input conflicts with the filing in the same way. The auxiliary 'Capital Expenditures' figure is USD 253M, while the cash-flow statement shows USD 2,596M, the number the -USD 601M FCF (1,995 - 2,596) is derived from.
- 10-K filed 2021-02-25, Filing text

**It lacked**

- {"data": "Status at 2021-06-30 of the Texas gas-utility storm-cost securitization bill (Senate passage, Governor signature), any Railroad Commission financing o (MISSING)
- {"data": "Earned versus authorized ROE by jurisdiction (Houston Electric, Indiana Electric, each gas LDC) on regulatory equity, from FERC Form 1, state earnings (MISSING)
- {"data": "The investor's base currency and current portfolio weights by sector and market-cap band", "question": "Kommt es durch die Investition zu unbewussten  (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

No: the evidence does not show a high probability of beating the market at lower volatility. The engine's +2.5% is upside to a target, not excess return. With the correct 2.61% dividend, the 12-month total return is about 5.1% to the P/E band and about 0.5% probability-weighted, so the position beats a 0.75-beta benchmark only if the index returns less than roughly 6.8% or 0.6%. That is a market call made in an upswing in which XLU trailed SPY by 32.4pp, and the company-specific catalysts are mostly priced in and cut both ways. The engine's short has a negative expected excess return at its own target. The lower-volatility half is not established either: the dossier labels the 0.75 an asset beta (equity beta about 1.17-1.34 per Factor 15), about 72% of variance is idiosyncratic, and the dominant systematic risk is interest rates, not the equity market. Still open: a regression equity beta and realized volatility, the Texas securitization outcome, and any forecast of the market's forward return. A real alpha setup exists only near USD 21, after Texas enacts securitization and the AR/OK sale is approved.

**Evidence it rests on**

- P82: The engine's 'expected excess return' of +2.5% is the price upside to its P/E-band target ((25.14 − 24.52)/24.52). It is not a return in excess of the market, because no market return has been subtracted. Factor 11 and Point 26 put the dividend at USD 0.64 a year (USD 0.16 quarterly), a 2.61% yield, not the 3.57% on the screen. That makes the 12-month total return (0.62 + 0.64)/24.52 = 5.14% to the target. Point 22's four-scenario expected price is USD 24.00, which gives a total return of (24.00 + 0.64 − 24.52)/24.52 = 0.49%. Under CAPM, with a risk-free rate of 0.06% (Fed funds) and beta 0.75, alpha is zero when the market returns 0.06 + (5.14 − 0.06)/0.75 = 6.83% on the target path, or 0.06 + (0.49 − 0.06)/0.75 = 0.63% on the scenario path. The engine's figure of +3.3pp per unit of beta leaves out the dividend; including it gives 6.85pp. For scale over the trailing year: XLU returned +7.0% and trailed SPY by 32.4pp (Factor 3), so SPY returned about +39.4%, and a 0.75-beta position would have needed about +29.6% just to reach zero alpha.
- P83: The dossier's market feed labels the 0.75 as 'Asset Beta: 0.75'. This step's measured block treats the same number as 'real beta 0.75' and on that basis states LOWER_VOLATILITY_THAN_MARKET. Factor 15 read 0.75 as unlevered and re-levered it at market weights (E 48% / D 49%; book D/E is 1.61). That gives an equity beta of about 1.17 under Harris-Pringle and about 1.34 under Hamada with a zero debt beta. At those betas the zero-alpha market return on the 5.14% target path drops to 0.06 + 5.08/1.17 = 4.40% and 0.06 + 5.08/1.34 = 3.85%. The measures of total risk point the same way. Over 252 days R² against XLU was only 0.476, which leaves about 72% of the stock's volatility idiosyncratic (Factor 18). The 52-week range of USD 18.40-26.18 equals 31.7% of the price. Realized volatility and option implied volatility are UNAVAILABLE.
- P84: The return drivers specific to this stock are two-sided and mostly priced in already. Texas storm gas costs of USD 1,105M and Minnesota's USD 470M are still pending. Together that is USD 1,575M, about USD 2.51 per share on 628.6M common-equivalent shares, or 10.2% of the price. Point 26 estimated the AR/OK LDC mark (1.74x public against 1.89x after-tax private) and the ENBL/ET exchange at about 85-90% priced, with single events moving the stock 5-14% each. Point 22 found that the ~USD 28.1 breakup value (+14%) requires about a 49% joint probability (AR/OK sale closing at 75% and Texas recovery at 65%). It also found a probability-weighted expected price of USD 24.00 (−2.1%).
- P4: The company's own impairment test traced the March 2020 loss of value at Indiana Electric primarily to higher discount rates. Point 26 measured that each 0.1pp change in market-implied WACC is worth about USD 2.1 per share (8.6%) near the ~4.5% WACC the current price implies. Fed funds is 0.06% while CPI runs at 4.9%. Factor 7 weighted a rate or taper shock (stock −12%) at 25%, trimmed to 22% in Point 22. It weighted a market correction at 10% and a disinflationary growth scare, the only scenario in which utilities are bid, at 15%. Factor 1 placed the cycle in an early-to-middle upswing in which utilities lag.

**Sources**

- Active Share & Factor Tilts Engine -- DERIVED_METRIC (computed by this engine, not quoted): The engine's 'expected excess return' of +2.5% is the price upside to its P/E-band target ((25.14 − 24.52)/24.52). It is not a return in excess of the market, because no market return has been subtracted. Factor 11 and Point 26 put the dividend at USD 0.64 a year (USD 0.16 quarterly), a 2.61% yield, not the 3.57% on the screen. That makes the 12-month total return (0.62 + 0.64)/24.52 = 5.14% to the target. Point 22's four-scenario expected price is USD 24.00, which gives a total return of (24.00 + 0.64 − 24.52)/24.52 = 0.49%. Under CAPM, with a risk-free rate of 0.06% (Fed funds) and beta 0.75, alpha is zero when the market returns 0.06 + (5.14 − 0.06)/0.75 = 6.83% on the target path, or 0.06 + (0.49 − 0.06)/0.75 = 0.63% on the scenario path. The engine's figure of +3.3pp per unit of beta leaves out the dividend; including it gives 6.85pp. For scale over the trailing year: XLU returned +7.0% and trailed SPY by 32.4pp (Factor 3), so SPY returned about +39.4%, and a 0.75-beta position would have needed about +29.6% just to reach zero alpha.
- Alpha and idiosyncratic volatility, computed from Yahoo prices -- DERIVED_METRIC (computed by this engine, not quoted): The dossier's market feed labels the 0.75 as 'Asset Beta: 0.75'. This step's measured block treats the same number as 'real beta 0.75' and on that basis states LOWER_VOLATILITY_THAN_MARKET. Factor 15 read 0.75 as unlevered and re-levered it at market weights (E 48% / D 49%; book D/E is 1.61). That gives an equity beta of about 1.17 under Harris-Pringle and about 1.34 under Hamada with a zero debt beta. At those betas the zero-alpha market return on the 5.14% target path drops to 0.06 + 5.08/1.17 = 4.40% and 0.06 + 5.08/1.34 = 3.85%. The measures of total risk point the same way. Over 252 days R² against XLU was only 0.476, which leaves about 72% of the stock's volatility idiosyncratic (Factor 18). The 52-week range of USD 18.40-26.18 equals 31.7% of the price. Realized volatility and option implied volatility are UNAVAILABLE.
- 10-Q filed 2021-05-06, 10-Q

**It lacked**

- {"data": "CNP 60-month regression equity beta against the S&P 500, together with the 252-day realized daily volatility of CNP and of the S&P 500 at 2021-06-30", (MISSING)
- {"data": "CNP listed-option implied volatility (at-the-money, 3-12 month tenors) at 2021-06-30, compared with VIX", "question": "Werde ich ... bei geringerer Vo (UNAVAILABLE)
- {"data": "Status at 2021-06-30 of the Texas gas-utility storm-cost securitization bill (Senate passage, governor's signature) and any Railroad Commission financ (MISSING)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

There is no legal information edge here. CNP is a heavily held USD 13.5B large cap: about 36.8% sits with five large institutions, and an activist, Elliott, has board seats and so better access than any outside reader. The company discloses through public channels, and the relevant regulatory dockets are public, so the information is transparent and accessible but also shared by everyone. This analysis did no Competitive Verification with REPs, suppliers, unions or regulators. Patent and trial counts are UNAVAILABLE and irrelevant for a regulated utility. The one under-weighted observation is Houston Electric parking bond proceeds in the parent money pool while ring-fencing risk rises at a reconstituted PUCT, and it rests on public 10-Q data. Whether the market overlooks it cannot be verified without coverage data, so it supports no conviction premium and no size beyond standard-to-half weight.

**Evidence it rests on**

- P85: This is a USD 13.53B large cap with 26,409 shareholders of record. The DEF 14A lists five institutions above 5%: Vanguard 11.91%, BlackRock 8.4%, FMR 5.785%, Capital International 5.4% and State Street 5.27%, about 36.8% in total. Elliott holds a governance agreement that seated Lesar (now CEO) and Smitherman on the board and the Business Review and Evaluation Committee, and it also bought Series C preferred. Factor 19 measured insider ownership at about 0.12%.
- P86: The company states that it releases material information only through public channels: SEC filings, press releases, conference calls and its IR website. In the 12 months to the analysis date it filed 25 documents. Among them are a 10-Q table splitting the roughly USD 2.2B storm gas cost by state (Texas USD 1,105M, Minnesota USD 470M, Arkansas USD 343M), a December 2020 investor day, and the AR/OK sale terms with management's 2.5x rate-base multiple. Rate cases and storm-cost recovery run through public dockets in eight jurisdictions. The figure that matters most is a management estimate that has already moved: USD 2.5B in the 10-K became USD 2.2B in the 10-Q, both labelled 'preliminary' and 'subject to final settlement'.
- P87: The filing itself names the parties Homm's Competitive Verification would question. REPs: NRG affiliates owed 31% and Vistra affiliates 16% of USD 210M of billed receivables, with about 64 REPs in total. The sole coal supplier is Sunrise Coal. Gas suppliers include Macquarie at 20% and Exelon at 16%. Unions include IBEW Local 66, covering 53% of Houston Electric staff, plus the OPEIU Local 12 and Mankato contracts expiring in 2021. Regulators are spread across eight states. This analysis has no word from any of them. Factor 13 confirmed that only management and regulators were heard, and Factor 19 had no employee-rating data.
- P4: The closest thing this analysis found to an under-weighted item comes from public filings. Houston Electric issued USD 400M of 2.35% and USD 700M of 3.35% general mortgage bonds in March 2021, and at 31 March 2021 it held USD 665M of investments in the parent money pool earning 0.21%. That fell to USD 569M at 29 April. Part of it pre-funded the USD 300M redemption of 1.85% bonds on 1 May. Meanwhile the PUCT is being reconstituted after the storm. In 2020 it declined to impose a dividend restriction, and the 10-K flags that further ring-fencing could be imposed. Other candidates reduce to known items: the 2.5x AR/OK multiple is management's own published figure, and the feed's 3.57% dividend yield misstates the 2.61% on the USD 0.64 annual rate, which is a data error rather than a market blind spot.

**Sources**

- DEF 14A filed 2021-03-12, DEF 14A
- 10-K filed 2021-02-25, Item 1: Business
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "Sell-side analyst count and consensus EPS/target dispersion for CNP at 2021-06-30 (I/B/E/S or FactSet), plus 13F institutional ownership as of 2021-03 (MISSING)
- {"data": "Primary competitive-verification evidence: PUCT REP default and bad-debt filings after February 2021, ERCOT REP exits, union negotiation status for OP (MISSING)
- {"data": "Texas 87th Legislature enacted gas-utility storm-cost securitization terms and APSC/MPUC final carrying-charge orders as of 2021-06-30, compared again (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

The position fits a total-return book only as a low-conviction satellite short of about 1-2% of NAV, well below Homm's 5% core floor. Its expected edge is about 1.5 points a year before an unknown borrow cost, using the $0.64 run-rate dividend rather than the engine's 3.57%. At its 0.75 beta it is an inefficient crash hedge. Its risk splits roughly 48% into a rates and bond-proxy factor and 52% into binary company-specific events (Texas securitization, the LDC and Enable closings, the September 2021 Series B conversion). It also carries a hidden short in midstream equity equal to about 11% of its notional. Whether it diversifies or concentrates the book depends on the book's existing rate and reflation exposure, and that cannot be determined: no holdings were supplied, beta is measured only against the market, and correlation only against XLU. Homm's second question, how the portfolio structure changes, therefore stays unanswered.

**Evidence it rests on**

- P88: The engine measured beta at 0.75, against the market only; no holdings were supplied. Factor 7 put the expected 12-month stock move at about -4.1%. After paying the dividend, its probability-weighted net edge for a short was about +0.5%. That figure used the engine's 3.57% dividend yield. The current dividend is $0.16 per quarter (paid March 2021, declared April 2021), or $0.64 a year, which is 2.61% at $24.52. On that run-rate the net edge is about +1.5% before borrow, and the borrow fee is UNAVAILABLE. Computed effect of the short on the portfolio: at 2% of NAV it lowers net beta by 0.015 (0.75 x 2%). In Factor 7's 10%-weight scenario of a -25% market, the stock falls about 18.75%, so the short earns about 0.375% of NAV. At a 5% core weight the figures are a 0.0375 beta reduction and about 0.94% of NAV.
- P89: Over 252 trading days to 2021-06-30, the stock's correlation with XLU was +0.69 (Factor 18). That gives an R² of 0.476: about 48% of its return variance is the shared regulated-utility and rates factor, and about 52% is specific to the company. Factor 7 sets out the payoff by macro scenario. In a rate or taper shock (25% weight) the stock falls 12%. In a disinflationary growth scare with falling yields (15% weight) it rises 12%. The macro backdrop is CPI 4.9%, Fed funds 0.06%, GDP +6.4% and M2 +13.8%.
- P90: The company holds 233,856,623 Enable common units (53.7%) and 14,520,000 Enable Series A preferred units, which are carried at $363M. Under the Enable Merger the common units convert at 0.8595 into about 201.0M Energy Transfer units (computed), and the merger is expected to close in 2H 2021. At Enable's $6.48 close on 2021-03-31 the common stake was worth about $1.52B, roughly 11% of the $13.53B market cap (computed). Enable's June 30 price is not in the dossier.
- P4: The roughly 52% of variance that is specific to the company is driven by events with fixed timing, not by a continuous drift. As of the 10-Q, $2,189M of storm gas costs sat in regulatory assets, of which Texas accounts for $1,105M. The May 6 deck lists the Texas securitization bill as passed in the House and pending in the Senate. The $2.15B sale of the AR/OK LDCs, at 2.5x rate base, is expected to close by end-2021. About 35.9M Series B shares convert on 2021-09-01 (Factor 18, computed). The stock trades at $24.52 against a 52-week range of $18.40-$26.18. No volatility series for the stock was supplied.

**Sources**

- Portfolio Beta & Covariance Risk Model -- DERIVED_METRIC (computed by this engine, not quoted): The engine measured beta at 0.75, against the market only; no holdings were supplied. Factor 7 put the expected 12-month stock move at about -4.1%. After paying the dividend, its probability-weighted net edge for a short was about +0.5%. That figure used the engine's 3.57% dividend yield. The current dividend is $0.16 per quarter (paid March 2021, declared April 2021), or $0.64 a year, which is 2.61% at $24.52. On that run-rate the net edge is about +1.5% before borrow, and the borrow fee is UNAVAILABLE. Computed effect of the short on the portfolio: at 2% of NAV it lowers net beta by 0.015 (0.75 x 2%). In Factor 7's 10%-weight scenario of a -25% market, the stock falls about 18.75%, so the short earns about 0.375% of NAV. At a 5% core weight the figures are a 0.0375 beta reduction and about 0.94% of NAV.
- 10-K filed 2021-02-25, Item 1A: Risk Factors

**It lacked**

- {"data": "The actual portfolio holdings with weights, current gross and net exposure, short quota, and factor tilts (rates duration, energy, cyclicals) at 2021- (MISSING)
- {"data": "Daily return series for CNP over the 252 trading days to 2021-06-30 (realized volatility), and its covariance matrix with each portfolio holding", "qu (MISSING)
- {"data": "CNP stock borrow fee and short interest % of float at 2021-06-30", "question": "Passt die neue Investmentposition in die angestrebte Portfoliostruktur (UNAVAILABLE)
