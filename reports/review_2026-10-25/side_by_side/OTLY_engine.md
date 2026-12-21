# ENGINE -- Oatly Group AB (OTLY:XNAS), as of 2021-08-21

*The engine's analysis, from its run's own record (`reports/phase4/OTLY_2021-08-21/report_data.json`), laid out step by step like the Homm report beside it (`OTLY_homm.md`): his question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4/OTLY_2021-08-21/`, commit c902c55, COMPLETE, 164 min |
| Model calls | 94 (from the step cache: 0) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype NEUTRAL_MARKET_PERFORMER; long candidate: False |
| Price, target, stop, CRV | USD 312.6; target None (UNAVAILABLE); stop None; CRV None |
| Dominant catalyst (engine's hypothesis) | The company's next scheduled quarterly earnings release. No date is supplied in the inputs. It is the first discrete event that can show whether the price increases packaged-food companies announced in H1 2021 are offsetting the grain, edible-oil, packaging and freight cost inflation that was public |
| Kill factor (engine's hypothesis) | The first measurable filed figures place the company in a short archetype. That means ROIC below WACC, an Altman Z-Score in the distress zone, a Beneish M-Score above the manipulation threshold, or Debt-to-Equity that is not compatible with its USD 9.25B market cap. Anchor: all of these are UNAVAILA |
| The independent check on Factors 1-20 | {'FLAGGED': 12, 'RESOLVED': 8} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The measured STAGFLATION regime holds on the inflation side (CPI 5.3%, commodities +19.8%) but is contradicted on the growth side: GDP is up 6.5%, unemployment is falling, orders are rising and credit is loose. In Homm's table this is a transition from the middle to the late phase. Packaged Foods sits in the lagging, defensive bucket, and the defensive inflow that would favour it is premature with a 0.6% recession probability. The net result is a mild headwind, carried through margins. Freight and container inflation is the macro channel already operating, and ingredient inflation is still to come. Part of the company's own margin decline comes from mix and co-packing, which are company-specific, not macro-driven. A cyclical financing tailwind (spreads 1.98pp, NFCI -0.68) and a reopening tailwind in foodservice partly offset the headwind. Three things remain open: regional European and Asian macro conditions are unmeasured although those regions generate most of the revenue; aggregate corporate margins are unmeasured; and the dossier does not show whether farm and freight inflation are rolling over.

**Evidence it rests on**

- P1: The engine measures STAGFLATION: CPI YoY +5.3%, VIX 18.6, recession probability 0.6% for 2021-06. Six months earlier it read EXPANSION. The growth data contradicts the 'stag' half of that label. Real GDP growth is 6.5%. Over 6m, unemployment fell from 6.3 to 5.9 and new orders rose from 72,386 to 75,742. Business inventories are restocking at +6.6% YoY. The inflation and valuation data supports a late-cycle reading. The commodity input index is +19.8% YoY, Shiller CAPE is 37.4x and the trailing S&P P/E is 34.0x. The 10y-2y spread flattened from 1.30 to 1.05 while the Fed held at 0.10%. In the sector, XLP returned +15.2% over 1Y. The dossier's peer median P/E is 23.7x, but it is not a Packaged Foods median. It covers six names: two beverage companies the 424B4 names as competitors (PEP 26.8x, KO 30.3x) and four Packaged Foods names (KHC 20.7x, GIS 15.9x, CAG 12.7x, HRL 28.6x). PPC had no positive P/E. The four Packaged Foods names alone range from 12.7x to 28.6x.
- P2: The global commodity input index is +19.8% YoY and CPI is +5.3%. PPI Farm Products (WPU01) reads 201.0 and PPI Food Manufacturing (PCU311311) reads 223.3. These are levels only, so the dossier cannot give a YoY pass-through spread. The company's consolidated gross margin fell from 32.6% (FY2019) to 30.7% (FY2020). The 6-K of 2021-08-16 reports Q2 2021 at 26.4% against 32.3% in Q2 2020, both IFRS consolidated. It attributes the decline 'primarily' to several factors: higher logistics expenses in EMEA and the Americas, higher container rates for EMEA-to-Asia shipments, a change in regional, channel and customer mix, a higher share of co-packing production, and a minor negative effect from foreign exchange. The 10-Q of the same date says material cost inflation has so far been limited, except for rapeseed oil.
- P3: Every measured credit and money series is loose. The net share of banks tightening C&I standards is -32.4% (net easing) in the 2021-07 survey, deeper than -15.1% in 2021-04. The Baa-10y spread is 1.98pp, down from 2.65pp a year earlier. NFCI reads -0.68, looser than average. The Fed funds rate is 0.10% and M2 is +12.2% YoY. In this window the company raised about $1,037.3M net in its May 2021 IPO (6-K) and signed a SEK 3.6bn revolving facility. The prospectus guides net capex of $350–400M for 2021.
- P4: Reopening demand is improving. Over 6m, unemployment fell from 6.3 to 5.9 and consumer sentiment rose from 79.0 to 85.5. The engine's point reading of 81.2 sits below the 85.5 endpoint, which suggests a recent pull-back that the dossier does not reconcile. The prospectus expected foodservice to stay significantly depressed in 2021. The 6-K instead shows foodservice rising to 33.2% of Q2 2021 revenue from 21.6% in Q2 2020 as on-premise outlets reopened. Retail fell from 74.5% to 61.5%.
- P5: Industrial production in food manufacturing (IPG311S) is 100.12, flat against its 2019 baseline, so aggregate industry volume is not growing. Plant-based dairy is about $18B, roughly 3% of the global dairy market. The company says it competes 'despite having a higher price point, fewer promotions'. CPI is +5.3% YoY.

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures STAGFLATION: CPI YoY +5.3%, VIX 18.6, recession probability 0.6% for 2021-06. Six months earlier it read EXPANSION. The growth data contradicts the 'stag' half of that label. Real GDP growth is 6.5%. Over 6m, unemployment fell from 6.3 to 5.9 and new orders rose from 72,386 to 75,742. Business inventories are restocking at +6.6% YoY. The inflation and valuation data supports a late-cycle reading. The commodity input index is +19.8% YoY, Shiller CAPE is 37.4x and the trailing S&P P/E is 34.0x. The 10y-2y spread flattened from 1.30 to 1.05 while the Fed held at 0.10%. In the sector, XLP returned +15.2% over 1Y. The dossier's peer median P/E is 23.7x, but it is not a Packaged Foods median. It covers six names: two beverage companies the 424B4 names as competitors (PEP 26.8x, KO 30.3x) and four Packaged Foods names (KHC 20.7x, GIS 15.9x, CAG 12.7x, HRL 28.6x). PPC had no positive P/E. The four Packaged Foods names alone range from 12.7x to 28.6x.
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Euro area, Sweden, UK and China real GDP, CPI and unemployment, plus ECB/Riksbank/BoE/PBoC policy rates, as published on 2021-08-21", "question": "Wie (MISSING)
- {"data": "YoY change of PPI Farm Products (WPU01) and PPI Food Manufacturing (PCU311311), plus a container freight index (e.g. Drewry WCI or Freightos FBX)", "q (MISSING)
- {"data": "Aggregate corporate profit margins (BEA corporate profits / GDP, or S&P 500 and Consumer Staples sector operating margins) as of 2021-Q2", "question": (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Plant-based dairy is in an early growth phase, not a saturated one. It was $18B in 2020, about 3% of a $592B dairy market and about 9% of milk, with US volume penetration, the most mature, at 6%. Euromonitor's regional forecasts imply about 7-8% CAGR against 5.9% for dairy, per-capita dairy milk is declining in developed markets, and the leading supplier reports demand above supply. The secular driver is cohort-led substitution, so the decelerating 0.41% US population proxy is the wrong signal and disagrees with the filing's market data.

The 98-203% oat retail growth rates in the US and UK are share-shift with an arithmetic ceiling: oat already holds 72% of Swedish and about 60% of German plant-based milk, so oat growth must converge toward the category's own rate. The filing gives no measured oat-category growth for those mature markets. In Asia the regional aggregate is forecast to grow only moderately, while China's new-generation segment is growing quickly and is estimated to double by 2025.

Left open:
- Gender, psychological-health and income-distribution evidence, all absent from the dossier.
- The price/volume split of the cited CAGRs, and whether the Consumer Insights growth figure is annual or cumulative.
- Post-COVID retail normalisation.
- Whether the US shelf contraction marks early saturation.

**Evidence it rests on**

- P4: The addressable incumbent market is large and grows far faster than the population proxy.
- Dairy: the filing cites Euromonitor for global dairy retail of $592B in 2020, forecast at $789B by 2025 (5.9% CAGR).
- Milk: the company's core sub-category was $179B, about 30% of dairy, forecast at $247B by 2025 (6.6% CAGR).
- Proxy: the engine's demand driver, US population growth, reads +0.41% a year. It was 0.693 three years ago and 0.798 five years ago, so it is DECELERATING. The 10-year mean is 0.693 and the 20-year mean is 0.807.
- Exposure: the US was $100.0M of $421.4M FY2020 revenue, about 24%.
- P5: Phase (demand against supply): plant-based dairy is early, and penetration is still rising.
- Size and penetration (Euromonitor): global plant-based dairy was $18B in 2020, about 3% of dairy. Plant-based milk was about 9% of the milk category, excluding Chinese soy. Other dairy categories are below 1%. US dairy-milk alternatives, the most mature market, had only 6% volume penetration.
- Regional forecasts: EMEA grows from $4B to $6B by 2025, penetration rising from 1.5% to 1.8% (about 8.4% CAGR). The Americas grow from $5B to $7B, penetration rising from 2.8% to 3.7% (about 7.0% CAGR). Both exceed the 5.9% dairy CAGR.
- Incumbent: the filing says developed-market per-capita dairy milk consumption has been 'steadily declining'.
- Shelf: total dairy-alternative milk selling points rose 21.0% in the UK (331,019 to 400,561) and 16.3% in Germany (567,883 to 660,248). They fell 3.2% in the US (2,376,320 to 2,300,960).
- P6: The oat sub-category's hyper-growth is mostly share-shift inside a plant-based category that grows far more slowly.
- Oat growth (Nielsen/IRI): oatmilk retail sales rose 203% YoY in the US to $267M, second to almond, and 98% in the UK to $181M.
- Oat share: in Germany oat's share of plant-based dairy rose from about 23% (rolling four weeks to January 2018) to about 60%. In Sweden oat holds 72% of plant-based milk.
- Category growth: Consumer Insights projects plant-based milk growth of '20% to 25% over the next three years'; the growth-strategy section gives 19-25% for core markets. The filing does not say whether this is cumulative or annual. Cumulative means about 6.3-7.7% a year, consistent with Euromonitor's roughly 7-8% regional CAGRs.
- Missing endpoint: the filing gives no Swedish or German oat-category retail growth rate.
- Company revenue cannot stand in for it, because the filing states 'To date, our revenue growth has been constrained by limitations in our production capacity'.
- P4: Age cohorts and cultural and physiological drivers:
- Cohort size: Millennials and Gen Z together number about 4.9B people (Bloomberg, end-2019).
- Willingness to pay: a January 2015 Nielsen report found 41% of Gen Z and 32% of Millennials willing to pay a premium for healthier foods.
- Adoption: Consumer Insights reports that 35-40% of adults in the US, UK, Germany, China and Sweden bought plant-based milk in the last three months, and 60-70% of them joined in the last two years. In the US, 32% of consumers reduced or stopped dairy milk intake over three years.
- Physiology: the Lancet estimates that about two-thirds of the global population cannot process cow's milk due to lactose intolerance, which is 'widely present in Asian countries'.
- Asia: soy drinks are more than half of Asian plant-based milk. Euromonitor projects Asia ex-China-soy ($8B, 4.7% of dairy) to grow only 'moderately' by 2025.
- China: penetration of new-generation plant-based milk is 16%. The segment 'has been growing quickly', with 45% of its consumers joining in the last year. The filing states 'China s plant-based dairy market is estimated to double by 2025', about a 14.9% CAGR.
- P5: Income sensitivity: plant-based dairy sells at a premium to dairy into an inflationary input environment. The filing describes the category leader holding share 'despite having a higher price point, fewer promotions'. Macro readings at the date:
- CPI: 5.3% YoY.
- Global commodity input index: +19.8% YoY.
- PPI farm products: 201.0.
- PPI food manufacturing: 223.3.
- Real GDP growth: 6.5%.
- Recession probability: 0.6%.

**Sources**

- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Nielsen/IRI or Euromonitor plant-based milk retail volume (litres) and value by country (US, UK, Germany, Sweden, China), annual 2016-2021 and 2021 ye (MISSING)
- {"data": "Independent (non-company-commissioned) consumer panel demographics of plant-based milk buyers by household income band, age and gender, e.g. Kantar Wo (MISSING)
- {"data": "US dairy-alternative milk total distribution points (TDP), 2021 year-to-date against 2020, from Nielsen", "question": "In welche Phase befindet sich d (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The monetary backdrop is a strong inflow: real liquidity composite +12.14pp, Fed funds 0.10%, M2 +12.2%. That liquidity funded this plant-based challenger's $1.43bn IPO. Within equities, though, money left the industry: XLP's flow was -22.3% of net assets, worst of 11 sectors, and XLP lagged SPY by -18.34pp. That flow quarter is 143 days old, and the outflow had faded to -47.8M by March. The industry's 23.7x median P/E is about 30% below the market's 34.0x, but negative flows and +19.8% commodity-input inflation mean Homm's re-rating condition is not met; de-rating pressure is more likely than an imminent re-rating. The company reintermediates through Starbucks, Chinese e-commerce platforms and consolidating grocers rather than removing intermediaries. Pre-IPO capital entered at about $4.77 per share against the $17.00 IPO price, which makes the lock-up expiry around 2021-11-15 a meaningful supply event. Current-quarter flows, industry M&A volume and sector-wide PE/VC investment are not in the dossier.

**Evidence it rests on**

- P7: Central-bank policy is strongly expansionary. Real M2 grew +12.15% YoY with the Fed funds rate at 0.10%, a real monetary-liquidity composite of +12.14pp [LIQUIDITY_INFLOW]. CPI was 5.3%, so the real policy rate was about -5.2%. Equities are priced richly on that liquidity: S&P 500 trailing P/E 34.0x, Shiller CAPE 37.4x. The same liquidity paid for this industry's newest entrant. The 424B4 records a $1,434.4M IPO at $17.00/ADS dated 2021-05-19 and a Baillie Gifford indication of up to $500M. It also gives 2021 capex guidance of $350-400M, which a company with negative operating cash flow (-$44.3M in FY2020) has to fund externally.
- P8: Money is leaving consumer staples. SEC Form N-PORT (filed 2021-05-28) shows XLP with a net flow of -2,432.2M USD over the quarter to 2021-03-31. That is -22.3% of its 10.93bn net assets and ranks 11th of 11 US sector ETFs; the leaders were XLF +23.9%, XLE +20.3% and XLB +18.2%. The quarter ended 143 days before the analysis date, so the reading is stale. By month the outflow was -901.3M, -1,483.1M and -47.8M, so it had nearly stopped by March. XLP's 1Y price return of +15.16% against SPY's +33.50% (-18.34pp, UNDERPERFORMED_SPY) fits that rotation. Only one exchange-traded fund held the company in the 2021 Q2/Q3 N-PORTs.
- P9: The industry trades below the market. The peer median trailing P/E is 23.71x (PEP 26.8x, KO 30.3x, KHC 20.7x, GIS 15.9x, CAG 12.7x, HRL 28.6x) against an S&P 500 P/E of 34.0x, a discount of about 30%. Input costs are inflating at the same time: the global commodity input index is up +19.8% YoY and CPI is 5.3%. The company's IFRS consolidated gross margin fell from 32.6% in FY2019 to 30.7% in FY2020, and from 32.3% in Q2 2020 to 26.4% in Q2 2021 (6-K). The filing attributes part of the decline to logistics and freight inflation.
- P4: The company does not eliminate intermediaries. It relies on them and is changing which ones it uses. It reaches consumers through 32,200 coffee shops, with Starbucks as exclusive oatmilk provider in China (4,700 stores) and on the US core menu. It sells through about 60,000 retail doors, including Walmart, Target, Kroger and Tesco. It also sells through e-commerce platforms: in China, e-commerce via Tmall.com, JD.com and other mainstream platforms accounted for 21% of 2020 revenue, and the company says it partners with leading third-party platforms rather than selling direct. On the production side it is removing intermediaries: 52% of FY2020 output came from co-packing and complete outsourcing, against a stated long-term goal of mostly end-to-end self-manufacturing. Item 1A warns that the retail intermediary is gaining power.
- P5: Large amounts of private and venture-style capital have gone into this plant-based niche. Before the IPO the company raised about $400M through capital contributions, including a $200M private placement in July 2020. Blackstone (BXG Redhawk) holds 39.8M shares (6.7% post-IPO), and China Resources/Verlinvest, through Nativus, will hold 47.5%. Alongside the IPO, Luxor, Santo Domingo Group and K2 bought $87.0M, $31.0M and $17.0M of ADSs from warrant holders. A large supply event follows: 499,227,805 shares become eligible for sale when the 180-day lock-ups expire, around 2021-11-15. A separate Additional Listing Agreement lets China Resources request a Hong Kong listing.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- Yahoo Finance S&P 500 ETF (SPY) -- DERIVED_METRIC (computed by this engine, not quoted): Money is leaving consumer staples. SEC Form N-PORT (filed 2021-05-28) shows XLP with a net flow of -2,432.2M USD over the quarter to 2021-03-31. That is -22.3% of its 10.93bn net assets and ranks 11th of 11 US sector ETFs; the leaders were XLF +23.9%, XLE +20.3% and XLB +18.2%. The quarter ended 143 days before the analysis date, so the reading is stale. By month the outflow was -901.3M, -1,483.1M and -47.8M, so it had nearly stopped by March. XLP's 1Y price return of +15.16% against SPY's +33.50% (-18.34pp, UNDERPERFORMED_SPY) fits that rotation. Only one exchange-traded fund held the company in the 2021 Q2/Q3 N-PORTs.
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "SEC Form N-PORT net flows for XLP and the other US sector ETFs for the quarter ending 2021-06-30", "question": "Welche Sektoren-ETFs erhalten am meist (MISSING)
- {"data": "M&A deal volume and count in packaged foods and plant-based dairy, 2020 to 2021 (e.g. Refinitiv/Dealogic sector league tables)", "question": "Wie hoch (MISSING)
- {"data": "Industry-wide PE/VC investment into plant-based and alternative-dairy companies, 2019 to 2021 (e.g. PitchBook or GFI state-of-the-industry investment  (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The measured sector correlations are uniformly weak (average |r| 0.090, net +0.007, thesis product +0.003). At the sector level the stagflation backdrop therefore neither helps nor hurts a short, and XLP is useless as a hedge for this name. At the company level, the filing shows macro exposures much stronger than the sector's, several of opposite sign. Input and freight inflation (gross margin down to 26.4% from 32.3% in Q2) and a real-income squeeze on a premium-priced product help the short. Long-duration, cash-burning equity priced at peak liquidity means rising yields would help it too, the opposite of XLP's +0.088. The reopening-driven foodservice rebound, 33.2% of revenue in Q2 2021 against 21.6% in Q2 2020, is the main offset. The likeliest correlation break is the shift from supply-constrained to demand-constrained revenue as leased capacity reaches about 1B liters in 2022. Left open: the stock's own macro correlations, and any relative performance against XLP, cannot be measured on three months of post-IPO trading. No plant-based category or input-price change series was available to quantify the inflation and consumer-demand links directly.

**Evidence it rests on**

- P10: The sector ETF XLP's real 60-month correlations to all five macro drivers are weak: GDP -0.079, M2 +0.153, CPI -0.086, consumer sentiment -0.044 and 10Y yield +0.088. The average |r| is 0.090 and the net signed average is +0.007. Against the STAGFLATION regime (favourability -0.40) and a SHORT thesis, the measured product is +0.003. Only 8.4% of XLP sits in the 38 Packaged Foods names, so it is a loose proxy for plant-based dairy. The stock has traded only since its listing on 20 May 2021, so its 52-week range is a three-month post-IPO range. Price is USD 312.60, 46% below the USD 580.00 high and about 5% above the USD 297.40 low. XLP's +15.2% is a one-year return and covers a different period, so the two cannot be compared as relative performance.
- P11: Headline CPI runs at 5.3% YoY and the global commodity input index at +19.8% YoY, yet XLP's correlation to CPI is only -0.086 (beta -0.366). Consolidated IFRS gross margin fell to 26.4% in Q2 2021 from 32.3% in Q2 2020, on the same basis in the 6-K of 2021-08-16. Management attributed the drop mainly to higher logistics expenses in EMEA and the Americas, higher container rates on EMEA-to-Asia shipments, mix, and a higher share of co-packing. It said rapeseed oil was the one input with material cost inflation. On the same IFRS basis, FY2020 gross margin had already fallen to 30.7% from 32.6% in FY2019. The prospectus concedes the company competes 'despite having a higher price point, fewer promotions'.
- P12: Real GDP grows 6.5% YoY, yet XLP correlates -0.079 with GDP and -0.044 with consumer sentiment, the profile of a defensive basket. The company's demand behaves differently. Measured like for like, foodservice (coffee and tea shops) was 33.2% of revenue in Q2 2021 against 21.6% in Q2 2020, and 31.7% against 21.5% in H1, per the 6-K. Retail fell to 61.5% from 74.5% in Q2. On my computation from those shares, Q2 foodservice revenue rose about 2.4x (≈$48.5M vs ≈$20.6M) while retail grew about 27% (≈$89.9M vs ≈$71.0M). The 6-K attributes the gain to the reopening of on-premise outlets. The prospectus also warns that in downturns consumers move away from plant-based products where animal-based offerings 'generally have lower retail prices'.
- P4: Fed funds sit at 0.10%, M2 grows +12.2% YoY, the Shiller CAPE is 37.4x and the S&P 500 P/E is 34.0x, a peak-liquidity regime. XLP's correlations are +0.153 to M2 and +0.088 to the 10Y yield. The company burns cash: net cash used in operating activities was $44.3M in FY2020 and $72.5M in H1 2021. It guides 2021 capex to the lower end of $350-400M and 2022 capex to $300-400M. It financed itself in this regime with a $200M private placement in July 2020 and $1,037.3M of net IPO proceeds in May 2021. On my computation, the USD 9.25B market cap against trailing IFRS revenue of about $528M (FY2020 $421.4M + H1 2021 $286.2M - H1 2020 $179.6M) is about 17.5x sales.
- P5: Revenue has been constrained by supply rather than demand. Capacity was 350M liters of finished-goods-equivalent oat base in FY2020. The prospectus guides it to about 600M by end-2021, 1.0B by 2022 and 1.4B by 2023, and the 2021-08-16 6-K raised the later targets to 1,075M and 1,475M. Actual output was 196M liters in H1 2021, 106M of them in Q2. 2022 capacity of 1.0-1.075B liters is therefore roughly 2.5-2.7x the H1 2021 annualised output of about 392M liters. The new sites are leased, not owned. The filing says it leases Ogden and Singapore and plans to lease Maanshan and Peterborough. The 6-K shows the Ogden lease extended to 2061, a Peterborough lease with $61.9M of obligations, and $71.8M of committed Peterborough equipment purchases. Construction in progress was $253.3M at 30 June 2021.

**Sources**

- Yahoo Finance Sector ETF Monthly Returns (XLP) -- DERIVED_METRIC (computed by this engine, not quoted): The sector ETF XLP's real 60-month correlations to all five macro drivers are weak: GDP -0.079, M2 +0.153, CPI -0.086, consumer sentiment -0.044 and 10Y yield +0.088. The average |r| is 0.090 and the net signed average is +0.007. Against the STAGFLATION regime (favourability -0.40) and a SHORT thesis, the measured product is +0.003. Only 8.4% of XLP sits in the 38 Packaged Foods names, so it is a loose proxy for plant-based dairy. The stock has traded only since its listing on 20 May 2021, so its 52-week range is a three-month post-IPO range. Price is USD 312.60, 46% below the USD 580.00 high and about 5% above the USD 297.40 low. XLP's +15.2% is a one-year return and covers a different period, so the two cannot be compared as relative performance.
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Daily returns of a listed plant-based peer (e.g. Beyond Meat, BYND) and of this stock regressed on the FRED 10Y TIPS real yield (DFII10) and M2 growth (MISSING)
- {"data": "Monthly Nielsen/IRI plant-based milk category retail dollar and unit sales (US, UK, Germany) against University of Michigan sentiment and real disposa (MISSING)
- {"data": "YoY changes in CBOT oats futures, rapeseed oil prices and the Drewry World Container Index; the PPI Farm Products (WPU01) and PPI Food Manufacturing ( (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Four of Homm's five market bandranges show a richly valued market, with a composite z of +2.071. The Shiller CAPE (37.44x, z=+2.89) and the Q-ratio (1.72x, z=+2.81) are at genuine near-3-sigma extremes. The dividend yield (1.34%, z=-1.32) is rich but less extreme. The Fed funds rate (0.10%) sits at a hard floor from which the only reversion is upward, and 5.3% CPI is building the trigger. Factor 5 therefore reads WEAK: there is no mean-reversion buy setup, and the reversion risk most plausibly bites over a multi-year horizon starting from the first Fed tightening signal. The industry's P/S (1.88x, 33rd percentile of a 6-year band) is already compressed and partly insulated. The rising commodity basket is a macro risk to any re-rating, but the company's own filing shows limited materials inflation so far, and its margin fall stems mainly from freight, mix and co-packing. Left open: the Buffett ratio is unavailable; the dossier cannot confirm whether CAPE and Q are at all-time maxima; the conventional peer P/S band does not represent the plant-based growth sub-industry; and it is unresolved whether the commodity rise is lagging into food producers' costs.

**Evidence it rests on**

- P13: The broad market sits at a genuine valuation extreme, not merely an elevated one. The Shiller CAPE is 37.44x (z=+2.89 against its own historical mean). The Q-ratio is 1.72x (z=+2.81), well above the 1.0 overvaluation line. The S&P 500 trailing P/E is 34.0x. The signed composite z is +2.071 (RICHLY_VALUED, 4 of 5 inputs real; the Buffett ratio is UNAVAILABLE). VIX is only 18.6.
- P14: The Fed funds rate is 0.10% (z=-1.26), effectively at the zero lower bound. CPI inflation is 5.3% YoY, which puts the real policy rate at about -5.2pp. M2 is growing +12.2% YoY and real GDP +6.5%. The 10Y-2Y spread is +1.03% and the recession probability is 0.6%. In this window the company raised roughly $1.04bn of primary equity at its May 2021 IPO.
- P15: The S&P 500 dividend yield is 1.34% (z=-1.32 against its last 30 years). That is on the rich side of its band but not at the near-3-sigma extreme of CAPE or Q. The company pays no dividend and intends to pay none for the foreseeable future.
- P4: The peer set's median P/S is 1.88x for fiscal 2021, at the 33rd percentile of its own 6-year range (low 1.71x, high 3.21x). By fiscal year: 3.21x (2016), 2.40x (2017), 1.94x (2018), 1.71x (2019), 1.90x (2020), 1.88x (2021). The peer set is conventional packaged foods and beverages (PEP, KO, KHC, GIS, PPC, CAG, HRL). The filing sizes plant-based dairy at only about 3% of global dairy.
- P5: The macro input-cost series point upward: the global commodity input index is +19.8% YoY and CPI is +5.3%. PPI Farm Products stands at 201.0 and PPI Food Manufacturing at 223.3, but only levels are given, so neither can be placed in its own band. The company's August 2021 10-Q reports limited material cost inflation so far, with rapeseed oil the stated exception and a minor part of cost of goods sold, and cites rising freight costs. Its consolidated IFRS gross margin fell to 26.4% in Q2 2021 from 32.3% in Q2 2020, on the same basis. The 6-K attributes this primarily to higher logistics expenses and container rates, a change in regional, channel and customer mix, a higher share of co-packing production, and a minor negative FX effect.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): The broad market sits at a genuine valuation extreme, not merely an elevated one. The Shiller CAPE is 37.44x (z=+2.89 against its own historical mean). The Q-ratio is 1.72x (z=+2.81), well above the 1.0 overvaluation line. The S&P 500 trailing P/E is 34.0x. The signed composite z is +2.071 (RICHLY_VALUED, 4 of 5 inputs real; the Buffett ratio is UNAVAILABLE). VIX is only 18.6.
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Buffett ratio (US total equity market capitalisation / GDP, e.g. Wilshire 5000 or Fed Z.1 corporate equities over nominal GDP) as of August 2021, with (UNAVAILABLE)
- {"data": "Historical maximum and minimum of the Shiller CAPE and Q-ratio series and the dates of those extremes", "question": "Sind diese Kennzahlen an ihren je (MISSING)
- {"data": "Price-to-sales history (10+ years) for a plant-based/high-growth food peer set, and a longer (20-year) P/S history for the conventional packaged-foods (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Across Homm's five categories, the industry's core success factors are capacity and supply (decisive), substitution of dairy occasions through foodservice-led distribution, and logistics and input cost. Demand momentum is positive: a category at about 3% penetration grows at triple digits inside a flat or decelerating dairy and packaged-food pool, and foodservice is rebounding on reopening. Cost momentum is negative: Q2 gross margin fell to 26.4% from 32.3% in Q2 2020 (FY2019 to FY2020: 32.6% to 30.7%), and FX-adjusted revenue per liter was flat against +19.8% commodity inflation. Currency adds about 10pp to reported growth but does not help margin. Labeling politics and the China-shareholder channel are unresolved tail risks.

On timing, the industry is in Homm's 'strong success factors' state on demand. The 2021-22 capacity wave, from this company, competitors and private label, marks the short-to-medium-term point where scarcity can turn into price competition. That stays open until 2021 category scan data, the Maanshan and Ogden ramp, and the EU and FDA labeling outcomes are known.

**Evidence it rests on**

- P16: Category versus pool. The 424B4 puts 2020 global plant-based dairy retail sales at $18B. That is about 3% of a $592B global dairy retail market, which Euromonitor projects to grow at a 5.9% CAGR to $789B by 2025. Nielsen puts 2020 US oatmilk retail sales growth at +203%. The company's own 2020 retail sales grew 99% in the UK, 199% in Germany and 182% in the US. The pool around the category is flat or slowing. FRED industrial production for food manufacturing reads 100.12 against its 2019 baseline. The engine's packaged-food and beverage peer set shows median revenue growth of +2.8%, down from +4.3% the prior year (-1.5pp), and KO is at -11.4% after away-from-home sales collapsed. None of those seven peers is a plant-based dairy business. The relevant rivals are Danone (Alpro/Silk), Califia, Ripple and Blue Diamond, and none of them is US-listed. The measured sector figure therefore describes the incumbent pool this industry takes share from, not the industry itself.
- P17: The binding success factor is supply, not demand. 2020 production capacity was 350M liters of finished-goods-equivalent oat base. The targets are about 600M liters by end-2021, 1.0bn in 2022 (raised to 1,075M in the 16 Aug 2021 6-K) and about 1.4bn in 2023. Q2 2021 production was 106M liters against 74M (+43.2%). The 6-K attributes about $12-14M of lost Q2 sales to COVID and start-up manufacturing delays. Own end-to-end manufacturing fell to 20% of output in Q2 2021 from 24% in 2020, with co-packing at 53%. Distribution is still thin. US selling points were 28,027 of 2,300,960 dairy-alternative selling points (1.2%), against 10.6% in the UK and 9.9% in Germany. The filing names PepsiCo, Coca-Cola, Chobani, Danone, Califia and private label as competitors.
- P18: Cost momentum is negative. The FRED global commodity input index is +19.8% YoY and CPI is +5.3%. The farm-products and food-manufacturing PPI are supplied only as levels (201.0 and 223.3), so their momentum cannot be computed. Consolidated IFRS gross margin was 32.6% in FY2019 and 30.7% in FY2020; 29.9% in Q1 2021; and 26.4% in Q2 2021 against 32.3% in Q2 2020. The 6-K attributes the decline mainly to higher logistics costs in EMEA and the Americas, higher container rates from EMEA to Asia, mix, and more co-packing. The company currently imports all products into China and the UK. A rough check: Q2 revenue over Q2 produced liters gives about $1.38 per liter against $1.29, or about $1.28 after removing the stated ~$10.2M FX benefit, which is flat against inflation. This is approximate because produced volume is not sold volume.
- P4: Politics. The filing's main policy risk is labeling. In the EU, Amendment 171 would bar dairy terms and evocations such as 'style' or 'substitute'. In the US, the FDA has been reexamining its standard of identity for milk since 2018. The engine shows FDA binding rulemaking down to 26 rules from 49 (-46.9%) and FTC rulemaking up to 7 from 5 (+40.0%). None of the named recent rules touches plant-based dairy labeling: they are 'Intended Uses', the FTC 'Rules of Practice', and an animal-feed additive. The US has unified Democratic control until at least the 2022-11-08 midterm. The company's own wording has shifted: the 424B4 calls it 'the world's original and largest oatmilk company', while the 16 Aug 2021 6-K calls it the 'largest oat drink company' and its products 'alternatives to milks'.

A second political channel is China. The largest shareholder, Nativus, holds 45.9% after the over-allotment option was exercised in full. Nativus is wholly owned by China Resources Verlinvest Health Investment, a 50/50 joint venture of Belgium's Verlinvest S.A. and Blossom Key Holdings. Only the Blossom Key half traces through CR Holdings to China Resources Company Limited, for which SASAC performs the investor duty as to 90.0222%. Under the Additional Listing Agreement, the company must promptly seek a Hong Kong listing only on China Resources' written request. That request can follow a defined material adverse effect from US measures tied to the shareholder's state affiliation, or, from the second anniversary of the IPO, Asia-Pacific revenue above 25% for two consecutive quarters. The obligation lapses if China Resources falls below 15%, falls below Verlinvest, or the board determines a listing would materially harm valuation or operations. The filing also flags US-China trade tension. Asia was 18.0% of Q2 2021 revenue.
- P5: Currency. The BIS broad USD effective exchange rate (NBUSBIS) was 119.75 in July 2021 against 126.13 in July 2020 (-5.06%), so the USD is weaker. The company reports in USD. Its production cost base is split. Landskrona (SEK) and Vlissingen (EUR) supply EMEA and the imported UK and China volume. Millville, New Jersey and Ogden, Utah carry USD costs against the US sales they supply. Sales are in EUR, GBP, USD and CNY, and EMEA was 63.5% of 2020 revenue. The 6-K estimates the FX benefit to revenue at about $10.2M in Q2 2021 and $19.4M in H1. Removing it, Q2 growth falls from a reported +53.3% to about +42.6% (about $136.0M vs $95.3M), and H1 growth falls from +59.4% to about +48.6%. The company calls the FX effect on gross margin 'minor negative'.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Nielsen/IRI 2021 year-to-date retail scan data for plant-based milk and the oat sub-category in the US, UK and Germany (value growth, private-label sh (MISSING)
- {"data": "Final adopted text of the EU CAP common-market-organisation amending regulation (fate of Amendment 171) and any FDA draft guidance on naming plant-bas (MISSING)
- {"data": "Year-over-year change in container freight rates (e.g. Drewry WCI Rotterdam-Shanghai) and YoY change of PPI series WPU01 and PCU311311 (only levels we (MISSING)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Top-down, the market is expensive (CAPE 37.4x, P/E 34.0x) but sends no near-term crash signal: VIX is 18.6, the curve is positive at +1.03%, recession probability is 0.6%, and liquidity is abundant. The probability-weighted index move is about -2.25%, with downside outweighing upside roughly 1.4:1. That asymmetry is modest and supports the engine's +0.40 for the SHORT only moderately. Two industry-level channels carry most of that support. The first is input-cost and freight inflation (CPI 5.3%, commodities +19.8%, company gross margin down to 26.4% in Q2 2021); the company's new Singapore plant, producing since July 2021, has begun to shorten its EMEA-to-Asia route, so part of this leg may fade on company action. The second is the stock's offensive, long-duration character inside a defensive sector, which leaves it exposed when tightening comes. The 'stagflation' label overstates the demand side given 6.5% GDP growth. Market beta cannot be measured from about three months of trading history, and the -0.38 feed figure is an artefact, so the stock's share of a market move remains unanswered.

**Evidence it rests on**

- P19: The market indicators disagree with each other. Valuation is extreme: Shiller CAPE is 37.4x and the S&P 500 trailing P/E is 34.0x (July 2021 average price over four quarters of reported earnings to March 2021). The short-term danger gauges are calm. CBOE VIX is 18.6 (LOW_DANGER), the 10Y-2Y curve is positive at +1.03%, and recession probability is 0.6%. Liquidity and fiscal support are very large: Fed Funds 0.10%, M2 +12.2% YoY, government spending 31.8% of GDP, real GDP +6.5%.
- P20: The engine labels the regime STAGFLATION (favourability -0.40). The data supports only the inflation half of that label. CPI is +5.3% YoY and the global commodity input index is +19.8% YoY. With the policy rate at 0.10%, the real policy rate is about -5.2%. Real GDP of +6.5% and recession probability of 0.6% contradict the 'stagnation' half. For packaged foods, the input side shows in PPI Farm Products at 201.0 against PPI Food Manufacturing at 223.3. These are levels only; the dossier has no prior-period values, so their YoY change and their spread cannot be computed. The company's filing names the transmission risk directly.
- P21: The logistics part of the inflation shock is already reaching this industry member. The company reports higher freight costs and container rates. Its August 2021 6-K attributes the Q2 2021 gross-margin decline primarily to higher logistics expenses in EMEA and the Americas and to higher container rates for shipments from EMEA to Asia. IFRS consolidated gross margin fell from 32.6% (FY2019) to 30.7% (FY2020), then to 29.9% in Q1 2021 (vs 32.4% in Q1 2020) and 26.4% in Q2 2021 (vs 32.3% in Q2 2020), all on the same basis. Localisation has started. The 6-K reports that commercial production began at the Singapore (hybrid) facility in July 2021, estimated at 75 million liters a year at full production. The Maanshan, China facility is tracking for end-2021, and the Ogden, Utah end-to-end facility opened in Q2 2021. The UK is still supplied entirely by imports; the Peterborough production equipment is due for delivery in 2022. Industry volume gives no offset: Industrial Production for Food Manufacturing is 100.12 against its 2019 baseline, so sector output is flat.
- P4: The sector and industry are defensive. Packaged Foods sits in Consumer Defensive. XLP returned +15.2% over one year, the peer median P/E is 23.7x (PEP 26.8x, KO 30.3x, KHC 20.7x, GIS 15.9x, CAG 12.7x, HRL 28.6x), and sector volume is flat at 100.12 vs 2019. The company itself behaves offensively. It has no positive earnings to compare with the 23.7x peer median. Foodservice was 25% of 2020 revenue across more than 32,200 locations and 33.2% of Q2 2021 revenue per the 6-K. The filing says its premium substitute loses volume to cheaper dairy in downturns.
- P5: The engine's point-in-time beta is UNAVAILABLE. The market feed separately shows an 'Asset Beta' of -0.38. That figure contradicts the UNAVAILABLE reading, so I am naming it rather than using it. The ADSs began trading only on May 20, 2021, about three months before the analysis date. Over that window the quoted price of USD 312.60 sits 46.1% below the 52-week high (USD 580.00) and 5.1% above the low (USD 297.40), during a calm tape (VIX 18.6). The quoted price level does not fit the USD 9.25B market cap and 591.8M shares outstanding, which imply about USD 15.6 per ADS. Only the ratios are used here.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): The market indicators disagree with each other. Valuation is extreme: Shiller CAPE is 37.4x and the S&P 500 trailing P/E is 34.0x (July 2021 average price over four quarters of reported earnings to March 2021). The short-term danger gauges are calm. CBOE VIX is 18.6 (LOW_DANGER), the 10Y-2Y curve is positive at +1.03%, and recession probability is 0.6%. Liquidity and fiscal support are very large: Fed Funds 0.10%, M2 +12.2% YoY, government spending 31.8% of GDP, real GDP +6.5%.
- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Point-in-time weekly beta of OTLY against the S&P 500 over at least 52 weeks, or a proxy beta from a listed plant-based peer (e.g. BYND) if the histor (UNAVAILABLE)
- {"data": "Fed Funds futures implied policy-rate path for 2021-2022 (CME FedWatch) and the 10-year real yield (FRED DFII10) at the analysis date", "question": "B (MISSING)
- {"data": "Year-earlier values of FRED WPU01 (PPI Farm Products) and PCU311311 (PPI Food Manufacturing), to compute their YoY change and the input-to-output pric (MISSING)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The macro trend is vicious and turning:
- real policy rates are near -5.2% while asset purchases keep expanding;
- money supply is up 12.2% and commodity inputs are up 19.8%;
- CPI at 5.3% blocks further easing.

Over the coming year that points to higher input costs and the start of tightening, so the trend is global, not local. For this company the strongest channel is freight, logistics and co-packing, not raw materials or rates. It reports limited material inflation except rapeseed oil, and it is net cash after the IPO. Its consolidated IFRS gross margin fell from 32.4% (Q1 2020) to 26.4% (Q2 2021) with no disclosed price increase, so pass-through has so far been weak.

Several questions stay open:
- the COGS split and customer pricing terms;
- the price terms of the five oat supply agreements, whose durations range from six months' notice to locked until 2026;
- Swedish wage data and ECB/Riksbank readings, since the cycle readings are US-only;
- the share of zombie firms, for which the dossier has no data;
- the weighted input-cost composite, which is unavailable;
- the industry's output-versus-input price spread, which cannot be measured because the food-PPI levels came without YoY changes.

**Evidence it rests on**

- P22: The US monetary cycle is still in heavy intervention while inflation runs above the policy rate. The Fed funds rate is 0.10% and CPI is +5.28% YoY, which puts the real policy rate near -5.2%. M2 is growing +12.15% YoY and central-bank total assets +19.91% YoY. Government spending is 31.8% of GDP. The global commodity input index is +19.8% YoY. The company has almost no rate exposure today: at 30 June 2021 it held cash and short-term investments of $846.9m against $7.0m owed to credit institutions (6-K, 2021-08-16). Its future borrowing is floating-rate, though. Its undrawn $418.9m facility floats, and it guides capex of $350-400m (2021), $300-400m (2022) and $100-200m (2023).
- P23: The engine's materials term (PPIACO) reads +19.79% YoY. The company's cost of goods sold is oats and other raw materials, packaging, co-manufacturing fees, direct labour, overhead and depreciation. It buys oats from five suppliers, and their agreements differ:
- Belgium, Malaysia and the United States: three-year terms beginning 1 Jan 2019, 1 Jan 2021 and 1 Oct 2019 respectively, each renewing automatically for two more years.
- One Swedish supplier: an open-ended framework agreement from 9 Feb 2018 that either party may end on six months' notice.
- The other Swedish supplier: runs until either party gives at least 24 months' notice, and cannot be terminated before the fifth anniversary of production, which began 3 Feb 2021.

The filing does not disclose price terms for any of them. In its Q2 2021 MD&A the company reports that the commodity spike has barely reached its raw-material bill so far. The exception is rapeseed oil, which it calls a minor portion of COGS.
- P24: The company's consolidated IFRS gross margin (same basis throughout) fell over six quarters:
- Q1 2020: 32.4%
- Q2 2020: 32.3%
- Q3 2020: 31.3%
- Q4 2020: 27.7%
- Q1 2021: 29.9%
- Q2 2021: 26.4%

The company attributes the 590bp decline in Q2 2021 primarily to higher logistics expenses in EMEA and the Americas, higher container rates on EMEA-to-Asia shipments, mix, and a higher share of co-packing. Customer distribution costs in SG&A rose from 6.3% to 7.3% of revenue. Co-packing or full outsourcing produced 52% of 2020 output and 53% of H1 2021 output. All product sold in China and the UK is imported.
- P4: The engine has no contract mix (CONTRACT_MIX: UNAVAILABLE). The filing says customers generally buy under purchase orders without long-term agreements. It warns that consolidating retailers 'are able to resist price increases' and are putting more weight on private label. It describes the company as holding category leadership 'despite having a higher price point, fewer promotions'. Neither the 424B4 nor the August 2021 6-K reports a price increase taken to offset the 2020-21 cost rise.
- P5: US wage costs (ECIALLCIV) are +2.84% YoY. The company's headcount rose from 568 (June 2020) to 1,478 (June 2021). Of its 792 employees at end-2020, 553 were in EMEA, 163 in the United States and 76 in Asia. The filing says the majority of the EMEA employees are in Sweden. Q2 2021 SG&A employee-related expenses rose $22.3m, including a $4.0m non-cash LTIP charge. On currency, the principal exposure is SEK, EUR and GBP. FX added roughly $10.2m to Q2 2021 revenue and had a 'minor negative effect' on gross margin. Full-year guidance assumes a single-digit FX tailwind in H2 2021.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 6-K filed 2021-08-16, 6-K
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Breakdown of the company's IFRS cost of goods sold by component (oats, rapeseed oil, packaging, co-packing fees, freight and warehousing, direct labou (MISSING)
- {"data": "Share of sales under contracts with price-adjustment clauses, and any list-price increases taken in 2021 (CONTRACT_MIX)", "question": "Entsteht ein Dr (UNAVAILABLE)
- {"data": "Global container freight rate index YoY (e.g. Drewry World Container Index or Freightos Baltic Index) and PPI series for rapeseed oil and paperboard,  (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Government involvement in the plant-based dairy segment of packaged foods is small in volume but negative in direction. There is no procurement, no material subsidy (only a EUR 7.5m EIF-guaranteed loan) and no state monopoly, and Sweden is lowering corporate tax. Where the state does act, through 'milk' naming rules (Regulation 1308/2013, pending Amendment 171, the FDA standard-of-identity review) and sugar-labelling definitions, it protects incumbent dairy. That contradicts any comfort drawn from the engine's LOW regulation classification. On the macro side, the US state is large (31.8% of GDP spending, 124.5% debt, a 12.6%-of-GDP deficit), but with a 0.10% policy rate it has funded rather than crowded out private growth capital; 5.3% inflation signals reversal risk. The PRC state's indirect roughly 23% look-through stake adds a geopolitical tail risk. A Hong Kong listing is only a conditional option, triggered by a China Resources request and subject to a board valuation veto, not an automatic outcome. Open questions are the post-May 2021 fate of Amendment 171, the size of dairy subsidies, and fiscal data for Sweden, the EU and China.

**Evidence it rests on**

- P25: The state's direct lever on the plant-based dairy category is the legal definition of dairy words. EU Regulation (EU) No 1308/2013 already limits 'milk' to mammary secretion. The prospectus records Amendment 171 as still under consideration as of 19 May 2021, and the FDA's 2018 plan to reexamine its enforcement of the milk standard of identity. A Swedish court has already banned several of the company's advertising expressions under a penalty of SEK 2 million per expression. Oatmilk was about 90% of 2020 revenue of USD 421.4m. Three EU markets (Sweden, Finland, Germany) were USD 134.1m, or 31.8% of that revenue, and the US was USD 100.0m, or 23.7%. The filing itself calls oat drinks 'a new type of food that lacks the well-established regulations comparable to other types of food'. That cuts against reading the engine's LOW regulation intensity for Packaged Foods as low regulatory risk for this sub-industry.
- P26: The state also shapes how the population judges the product, through nutrition-labelling definitions. This answers Homm's question 'Wie stark prägt der Staat die Bevölkerung?'. The US 'added sugars' and UK 'free sugars' definitions count sugars produced by the company's own enzymatic oat-base process. The US (USD 100.0m) and the UK (USD 92.8m) were 45.7% of 2020 revenue. The EU additionally mandates nutrition declarations (Regulation (EU) No 1169/2011) and allows only pre-authorised health claims (Regulation (EU) No 1924/2006).
- P27: The state's macro footprint in the US is large. Government spending is 31.8% of GDP and debt is 124.5% of GDP. The federal deficit over the 12 months to July 2021 was USD 2,864.7bn, or 12.6% of GDP, after 15.0% of GDP in fiscal 2020. Over the same period the Fed funds rate was 0.10%, M2 grew 12.2% YoY and the 10Y-2Y spread was +1.03%. Private capital was not crowded out. The company raised USD 1,037.3m net in its May 2021 IPO, signed a SEK 3.6bn sustainable revolving credit facility, and held USD 846.9m of cash and short-term investments at 30 June 2021 (consolidated IFRS). The same policy mix coincides with CPI at 5.3%, the global commodity input index at +19.8% YoY and PPI farm products at 201.0. Food-manufacturing output (IPG311S) is 100.12, flat against its 2019 baseline.
- P4: On Homm's tax and subsidy questions, the home-country state is cutting corporate tax, not raising it: from 22.0% to 21.4%, then to 20.6% for financial years after 31 December 2020. The only public support instrument in the filing is a European Investment Fund-guaranteed EUR 7.5m term loan at EURIBOR + 2.75%, with EUR 6.6m outstanding at end-2020. That is negligible against the USD 1,037.3m IPO raise. The company reports no grants or subsidies. It carries USD 152.5m of tax-loss carry-forwards, of which USD 136.8m are unrecognised Swedish losses.
- P5: The largest shareholder carries foreign-state involvement. Nativus Company Limited holds 271.4m shares, 45.9% of the company after full over-allotment exercise. Nativus is owned by a 50/50 joint venture of Verlinvest and a China Resources entity, which gives the PRC state an indirect look-through economic interest of roughly 23%. SASAC holds 90.0222% of the investor duty for China Resources. China Resources executives sit on the board, including the CFO of China Resources Beer.

The Additional Listing Agreement obliges the company to 'promptly seek' an additional Hong Kong listing, but only upon a written request from China Resources or its affiliates, and only under one of two triggers:
(i) the US listing results in a material adverse effect because shareholders are affiliated with a foreign state, government or political party. This is defined to include restricted information to China Resources directors, a US requirement to divest, trading suspension, an investment prohibition, or disqualification of China Resources-appointed directors.
(ii) after the second anniversary of the IPO, Asia-Pacific exceeds 25% of revenue for two consecutive quarters.

The company is not required to pursue the listing if China Resources' voting power falls below 15% or below Verlinvest's, or if the board determines it would materially hurt valuation or operations. The company says it is aware of no existing or contemplated law that would cause such an effect. Asia was 17.9% of H1 2021 revenue and 12.7% of FY2020 revenue, below the 25% trigger.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- Government Dependence Direction Rule (course-pdf-34.pdf S4.1) -- DERIVED_METRIC (computed by this engine, not quoted): The state's macro footprint in the US is large. Government spending is 31.8% of GDP and debt is 124.5% of GDP. The federal deficit over the 12 months to July 2021 was USD 2,864.7bn, or 12.6% of GDP, after 15.0% of GDP in fiscal 2020. Over the same period the Fed funds rate was 0.10%, M2 grew 12.2% YoY and the 10Y-2Y spread was +1.03%. Private capital was not crowded out. The company raised USD 1,037.3m net in its May 2021 IPO, signed a SEK 3.6bn sustainable revolving credit facility, and held USD 846.9m of cash and short-term investments at 30 June 2021 (consolidated IFRS). The same policy mix coincides with CPI at 5.3%, the global commodity input index at +19.8% YoY and PPI farm products at 201.0. Food-manufacturing output (IPG311S) is 100.12, flat against its 2019 baseline.

**It lacked**

- {"data": "Status of Amendment 171 in the EU CAP common-market-organisation (Regulation 1308/2013) trilogue after 19 May 2021, and any FDA standard-of-identity g (MISSING)
- {"data": "EU CAP direct-payment and market-support outlays to dairy and USDA Dairy Margin Coverage payments, 2019-2021", "question": "Wirken sich Subventionen p (MISSING)
- {"data": "General government debt-to-GDP and government expenditure share of GDP for Sweden, the EU and China (World Bank / IMF WEO), where 54% of H1 2021 reven (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The measured policy inputs (carbon +78.23%, green-construction proxy -0.36%, composite +38.94%) transmit only weakly to this company, so the NEUTRAL tier holds. Its emissions advantage sits in agriculture, where the filings show no carbon price, and the ideological tailwind reaches it through consumers rather than through policy. Three ideology effects do bite. First, the dairy lobby's regional regulatory backlash against plant-based labeling and marketing: EU Amendment 171, the FDA milk identity review and the Swedish advertising ban. A competing anti-sugar health ideology in the US and UK adds to it. Second, a theme-stock valuation of about 17.5x trailing sales resting on concentrated ESG-mandate flows, with lock-up expiry around mid-November 2021. Third, a US–China policy risk from a PRC-state-linked holder of about 46%, with a Hong Kong listing that China Resources can request. Three questions remain open: the status of Amendment 171, the factual basis of the July–August 2021 Exchange Act class actions, and whether the category's 2021 consumer momentum is holding. Any of them could move the factor from neutral to clearly negative.

**Evidence it rests on**

- P28: The engine's carbon-price proxy (KRBN) is up +78.23% YoY. Its green-subsidy proxy (FRED TLPWRCONS power construction) is down -0.36% YoY. Together they give a composite policy pressure of +38.94%, and the industry tier for Packaged Foods is NEUTRAL. The filing builds the company's positioning on an emissions gap of around 80% less GHG per liter than cow's milk. That gap sits in agriculture and livestock, and the dossier gives no evidence that agriculture falls inside the priced carbon perimeter KRBN tracks. The only carbon-cost link visible in the filings runs the other way: the company's own processing and freight use a lot of energy. Consolidated IFRS gross margin fell to 26.4% in Q2 2021 from 32.3% in Q2 2020, and the 6-K attributes the drop to logistics, mix and co-packing, not to carbon.
- P29: The ESG campaign against dairy has drawn a regional regulatory backlash, not a global one. In the EU, Amendment 171 under the CAP revision would bar plant-based products from comparative dairy language, building on CJEU Case C-422/16. In the US, the FDA said in 2018 it would re-examine the standard of identity for milk (lacteal secretion). In Sweden, a 2014 dairy-lobby suit ended in a court ban on several of the company's marketing expressions, with liquidated damages of SEK 2 million per expression. The US 'added sugars' and UK 'free sugars' definitions count sugars produced by enzymatic hydrolysis, which the filing says hits its products disproportionately compared with dairy. The filings cite no equivalent labeling restriction for China, where Asia revenue grew 148.6% in Q2 2021. The 6-K of 2021-08-16 calls the company the 'largest oat drink company', while the 424B4 calls it an 'oatmilk company'.
- P30: The company is an ESG theme stock, and its valuation reflects that.
- Baillie Gifford indicated interest in up to $500M of a $1.434B IPO priced at $17.00.
- Market cap at the date is USD 9.25B. On 591,835,216 post-offering shares that implies about $15.6 per share, roughly 8% below the IPO price.
- The dossier's quoted price of USD 312.60 (52W range 297.40–580.00) is inconsistent with that share count and the $17 IPO, so it is not used.
- USD 9.25B equals about 17.5x trailing-twelve-month revenue of about $528M (H2 2020 $241.8M plus H1 2021 $286.2M). It equals about 13.4x the 2021 revenue outlook of more than $690M.
- H1 2021 net loss was $91.4M.
- Packaged-food peers trade on earnings (peer median P/E 23.7x); this company has no figure on that basis.
- 180-day lock-ups from 2021-05-19 cover about 499M shares.
- P4: The largest holder, Nativus, owns about 47.5% after the IPO. Nativus sits under CRVV, a 50/50 China Resources–Verlinvest joint venture. With the over-allotment, which the 6-K says was exercised, the stake is about 45.9%. China Resources is ultimately held by PRC SASAC and the National Council for Social Security Fund (90.0222% and 9.9778%).

Under the Additional Listing Agreement, the company must promptly seek a Hong Kong listing only upon a written request from China Resources or its affiliates, and only if one of two conditions holds:
- US measures tied to holders being owned or controlled by a foreign state produce a defined 'material adverse effect': information restrictions, forced divestment, trading suspension or director disqualification.
- After the second anniversary of the IPO, Asia-Pacific supplies more than 25% of revenue for two consecutive quarters.

The company need not pursue the listing in three cases: China Resources and its affiliates hold below 15% of voting power; their voting power falls below Verlinvest's; or the board determines the listing would reasonably be expected to have a material adverse impact on valuation or operations. Asia was 18.0% of Q2 2021 revenue.
- P5: The company's ESG claims create exposure of their own in two places.

First, the new SEK 3.6B SRCF carries 'non-financial covenants... linked to sustainability measures' (6-K, Note 18). Nothing was drawn at June 30, 2021, against $846.9M of cash plus short-term investments and $418.9M undrawn.

Second, securities class actions were filed in July and August 2021 in S.D.N.Y. against the company and certain officers and directors (6-K, Note 25). The filing gives their legal basis as 'violations of the Securities Act of 1934 and SEC Rule 10b5-1' (the filing's wording). It does not state the factual misstatements alleged, so the inputs cannot show whether the suits concern the sustainability claims.

**Sources**

- 424B4 filed 2021-05-21, Item 1: Business
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Final outcome of EU CAP trilogue on Amendment 171 (plant-based dairy denominations), status as of August 2021", "question": "Führt (zukünftig geplante (MISSING)
- {"data": "Factual allegations in the S.D.N.Y. complaints Jochims v. Oatly (1:21-cv-06360) and Bentley v. Oatly (1:21-cv-06485)", "question": "Führt (zukünftig g (MISSING)
- {"data": "Nielsen/IRI 2021 year-to-date retail value growth of the plant-based milk category vs dairy milk in the US, UK and Germany", "question": "Besitzen gan (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On every classic multiple that can be computed from the filings, the company is far more expensive than the engine's packaged-food peers: P/S 17.5x TTM against 1.88x, P/B 6.6x against 3.22x, EV/Sales about 16.1x. P/E, EV/EBITDA and P/FCF cannot be computed, because TTM net loss is -$138.8M, EBITDA -$98.6M and FCF about -$324M. The industry-specific capacity check takes the full 2023 footprint (1.475B liters at $1.46 per liter), the 20% target EBITDA margin and the peer 14.83x, and supports an EV of only about $6.4B against $8.5B today, while reported margins move away from that target. Against its own short history the stock sits near the bottom of a three-month band (16.7x-32.5x TTM sales), below the 19.1x IPO multiple and about 3.6x the 2020 private-round multiple; a three-month band is too short to give a mean. Three things remain open: the dossier has no listed like-for-like plant-based peer, peer EV/Sales and P/FCF were not measured, and the price feed is inconsistent with the market cap.

**Evidence it rests on**

- P31: The engine has no company multiple: every company line in VALUATION_MATRIX reads UNAVAILABLE. I built the trailing twelve months to 30 June 2021 from the filings (IFRS: FY2020 plus H1 2021 minus H1 2020, using the 424B4 and the 6-K of 2021-08-16). Revenue was $528.0M (421.4 + 286.2 - 179.6). Net loss was -$138.8M (-60.4 - 91.4 + 13.0). EBITDA was -$98.6M (-34.0 - 68.2 + 3.6), and Adjusted EBITDA -$84.1M. Operating cash flow was -$96.7M and capex on PP&E plus intangibles -$227.3M, so free cash flow was about -$324.0M. Gross profit was $151.7M, a 28.7% margin, down from 30.7% in FY2020 and 32.6% in FY2019. The peer medians available for comparison are P/E 23.71x and EV/EBITDA 14.83x.
- P32: Market cap is $9.25B. On 591,835,216 post-IPO shares that is about $15.63 per share. The dossier's $312.60 share price does not fit that share count or the $17 IPO, so I did not use it. On the measures that can be computed:
- P/S is 17.5x TTM revenue of $528.0M, against a peer median of 1.88x, a 9.3x premium. On the guided FY2021 revenue of more than $690M it is 13.4x (guidance basis).
- EV is about $8.48B: the $9.25B market cap, less $524.2M cash and $322.7M short-term investments, plus $7.0M owed to credit institutions and $73.2M of lease liabilities. That puts net cash at about $766.7M. EV/Sales is 16.1x.
- P/B is 6.63x on equity of $1,395.0M, against a peer median of 3.22x, about 2.1x the peers. Tangible P/B is 7.46x on $1,240.2M. On the IPO's as-adjusted net tangible book of $2.22 per share it is about 7.0x.
- About 60.7% of book ($846.9M) is IPO cash and short-term investments.
- P33: The engine's peer set is mature packaged food and beverages: PEP 26.8x, KO 30.3x, KHC 20.7x, GIS 15.9x, CAG 12.7x and HRL 28.6x P/E, with PPC showing no positive P/E. The competitors the filing itself names have no US-listed multiple. Blue Diamond Growers, Califia Farms, Ripple Foods and Ecotone (plant-based) and Lactalis, Fonterra and Arla (dairy) are cooperatives or private companies, and Dean Foods is no longer US-listed. The company grew revenue 106.5% in 2020, 59.4% in H1 2021 and 53.3% in Q2 2021. The dossier has no peer growth rate.
- P4: I ran an industry-specific capacity check. The 424B4 plans 600M liters of capacity in 2021, 1.0B in 2022 and 1.4B in 2023. The 6-K raises 2023 to about 1,475M liters through the Ogden expansion. H1 2021 revenue was $286.2M on 196M liters produced, or $1.46 per liter. At full use, 1,475M liters would bring about $2.15B of revenue. The company's long-term target is an EBITDA margin approaching 20% (6-K). At that margin and the peer EV/EBITDA of 14.83x, the EV comes to about $6.39B, roughly 25% below today's $8.48B. Today's EV equals about $5.75 per liter of 2023 capacity. Guided capex for 2021-23 is $750M-$1.0B. Margins are moving away from the target: gross margin fell from 32.6% (2019) to 30.7% (2020) to 26.4% (Q2 2021), and the H1 2021 Adjusted EBITDA margin was -19.0%.
- P5: The engine's own five-year median is UNAVAILABLE because the shares have traded only since 2021-05-20, about three months. Within that window, all on the same TTM-to-June revenue of $528.0M:
- At the $17 IPO price the market cap was $10.06B, 19.1x sales (21.1x on the $477.2M TTM revenue known at pricing).
- The 52-week range, applied as ratios to the $9.25B market cap, gives a band of $8.80B-$17.16B, or 16.7x-32.5x sales. Today's 17.5x sits about 5% up from the bottom.
- The July 2020 private round raised $200.0M for 46,797,804 B shares, about $4.27 per share, or roughly $2.06B post-money on 481.7M shares. That is 4.9x FY2020 revenue (10.1x FY2019). Those B shares carried a liquidation preference, so this overstates the value of the common.
The band assumes the price feed is scaled the same way for the current price and the range.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "P/S and EV/Sales at 2021-08-21 of listed comparables: Beyond Meat (BYND) as the closest listed plant-based growth name, and Danone (BN.PA) and Nestle  (MISSING)
- {"data": "EV/Sales and P/FCF medians of the engine's peer set (PEP, KO, KHC, GIS, PPC, CAG, HRL) at 2021-08-21", "question": "Ist das Unternehmen in den klassis (MISSING)
- {"data": "Daily share price and market cap series for OTLY from 2021-05-20 to 2021-08-20 on a consistent per-ADS basis (the feed's $312.60 price is inconsistent (MISSING)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's ROIC, CFROI and WACC read UNAVAILABLE, but the filing's IFRS consolidated figures settle the sign. On year-end invested capital, pre-tax operating return moved from about -11.0% (FY2019) to -10.4% (FY2020), or from -11.4% to -10.9% after tax. That is a marginal improvement that stays far below the hurdle of at least 10% implied by the shareholder loan's 10% effective rate, and H1 2021's $76.6M operating loss already exceeds FY2020's. Free cash flow was -$186.0M in FY2020 and -$213.5M in H1 2021, there is no dividend, and repeated raises lifted the share count 45%, with another 11.7% reserved for the incentive plan. The company is therefore a value destroyer on the Trade and medium-term horizons. The destruction comes from the growth phase, not from a cycle. The $846.9M of IPO-funded liquidity covers the remaining $616-816M of guided capex, but if the burn persists the plan needs the undrawn SRCF. The long-term verdict remains open: H1 2021 shows the end-to-end share down to 20% and EMEA segment EBITDA margin halved to 7.4%, so whether the capex wave turns the company into a value creator is unproven.

**Evidence it rests on**

- P34: The engine reads ROIC, CFROI and WACC as UNAVAILABLE, but the filing's IFRS consolidated figures show the sign of the spread. Operating loss was $30.8M in FY2019 and $47.1M in FY2020. In H1 2021 alone it was $76.6M, 163% of the full FY2020 loss. Invested capital at 31 Dec 2020 was $454.2M: equity $326.1M, plus bank debt $97.2M, the 15% shareholder loans $106.1M and leases $30.1M, less cash $105.4M. Built the same way at 31 Dec 2019 it was $279.8M: equity $187.8M, bank debt $73.7M, leases $28.9M, less cash $10.6M. On year-end invested capital, pre-tax operating return was about -11.0% in FY2019 and -10.4% in FY2020. After deducting income tax expense ($1.3M and $2.4M), it was about -11.4% and -10.9%. On a like-for-like basis the return therefore improved by about half a point but stayed deeply negative. The FY2020 figure is also flattered, because year-end capital includes the $200M private placement of July 2020. Cash-flow return is negative too: Adjusted EBITDA (non-IFRS) was -$32.3M in FY2020 and -$54.4M in H1 2021. The filing also gives a proxy for the hurdle rate. The company booked the 15% nominal shareholder bridge loan at a 10% market-effective rate, and an equity claim has to cost more than a subordinated loan.
- P35: There is no dividend and none is planned. The new SRCF facility restricts dividends until the company exercises its covenant conversion right, which it cannot do before 31 Dec 2023. Operating cash flow was negative in every period: -$39.1M in FY2019, -$44.3M in FY2020 and -$72.5M in H1 2021, against -$20.1M in H1 2020. Free cash flow (operating cash flow less purchases of PP&E and intangibles) was -$95.7M in FY2019, -$186.0M in FY2020 and -$213.5M in H1 2021 alone. On the $9.25B market cap, FY2020 FCF yield is -2.0% and the annualised H1 2021 rate is about -4.6%. The feed's $312.60 price does not match that market cap: 591.8M shares imply about $15.6 per share. Market cap is used here.
- P36: Growth has been funded by repeated equity raises, not internally:
- about $400M of capital contributions since Nov 2016
- $42.0M in 2019
- a $200M private placement in July 2020
- IPO net proceeds of $1,037.3M
- $38.5M from warrant exercise
- $104.1M of bridge loans converted into 6,124,004 shares
The share count rose from 407.3M (2019 weighted average) to 591.8M after the IPO, an increase of 45%. Another 69,496,515 shares, 11.7% of the post-IPO count, are reserved for the 2021 incentive plan. Existing holders paid an average of $0.95 per share against the $17.00 IPO price, and the dilution to new investors is $14.78 per ADS.
- P4: The new projects are core capacity, not diworsification: oatmilk was about 90% of FY2020 revenue. Guided net capex is $350-400M for 2021 (now guided to the low end), $300-400M for 2022 and $100-200M for 2023. That totals $750M-$1.0B, against FY2020 revenue of $421.4M. The profitability case rests on the claim that end-to-end manufacturing in Sweden improves margins. The H1 2021 evidence points the other way:
- End-to-end production fell to 20% of output in H1 2021 from 24% in FY2020. Co-packing rose to 53% from 52%, and hybrid to 27% from 24%.
- EMEA is the mature region that contains the end-to-end plant. Its segment EBITDA margin, measured before corporate costs, fell from 14.2% in H1 2020 ($18.3M on $129.2M) to 7.4% in H1 2021 ($14.5M on $196.3M). Its FY2020 margin was 13.0%.
These segment margins cannot be compared with consolidated figures, because they exclude corporate overhead of -$46.2M in FY2020. H1 2021 already includes the start of the Ogden ramp. Ogden opened in March 2021 and produced oat base in Q1 for a co-packer, then started in-house filling in Q2. The company attributes $12-14M of lost Q2 sales to COVID-19 and start-up related manufacturing delays.
- P5: The balance sheet was weak before the IPO and is very strong after it. At 31 Dec 2020, debt including leases and the 15% shareholder loans was $233.4M, against cash of $105.4M (cash/debt 0.45x) and equity of $326.1M (D/E about 0.72x). At 30 Jun 2021 the company held $524.2M of cash plus $322.7M of short-term investments, $846.9M in total, against $7.0M of bank debt and $73.2M of leases. Equity was $1,395.0M, giving D/E of about 0.06x and liquidity/debt of about 10.6x. Undrawn facilities add $418.9M. Interest coverage is negative and not meaningful: the FY2020 operating loss of -$47.1M against $11.4M of finance expense gives about -4.1x. Of the $750M-$1.0B of capex guided for 2021-2023, $134.4M of PP&E was spent in H1 2021. With 2021 guided to the low end, about $616-816M remains. The company states that its liquidity is sufficient for at least 12 months.

**Sources**

- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Plant-level unit economics: gross margin or cost per liter for the Landskrona end-to-end plant against the co-packing and hybrid models, plus Ogden an (MISSING)
- {"data": "Invested capital and capex by segment (EMEA, Americas, Asia) to compute segment ROIC", "question": "Wie steht der ROIC/ROCE zu den WACC?", "status": " (MISSING)
- {"data": "WACC using a company beta from at least 2 years of trading, the Swedish risk-free rate and an equity risk premium, plus the engine's ROIC and CFROI se (UNAVAILABLE)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The company stands out on about one and a half to two of Porter's five forces. Brand and first-mover status give it category leadership in Sweden (53%), Germany and the UK, though not a monopoly of the oat segment. Buyer power is held in check for now by low customer concentration (no customer at 10% or more in 2020), a fragmented foodservice base and supply scarcity. Elsewhere it is exposed. Rivalry is intense: in the US, its largest revenue market, other brands, incumbents included, captured 87% of 2020 category growth. Close substitutes exist (cheaper dairy, almond and soy, private label). Switching costs are low and nothing is under contract. Suppliers have leverage through a single enzyme source and a co-packed share that rose to 53% in H1 2021. Pricing power is not shown: gross margin fell from 32.6% to 26.4% with no disclosed price increase, primarily on logistics and freight, mix and co-packing, and Q2 ex-FX revenue per produced liter was flat during scarcity. The moat is brand plus scarcity, not intangibles, switching costs or network effects. The Swedish cost advantage is asserted but not measured. Left open: independent verification of the brand claims, 2021 share and price data, customer and enzyme contract terms, and whether the brand survives the 2022 capacity wave.

**Evidence it rests on**

- P37: The company holds a high market share only in Europe; in the US it is a small player. Sweden: 53% of 2020 alternative-dairy (non-milk based) sales (Nielsen). Share of total oat-category distribution points (TDP): UK 40%, Germany 32%, US 13%. Share of all dairy-alternative milk selling points in 2020, from the filing's footnote counts: UK 42,463 of 400,561 = 10.6% (7.1% in 2019); Germany 65,160 of 660,248 = 9.9% (5.8% in 2019); US 28,027 of 2,300,960 = 1.2% (0.8% in 2019). The US category's own selling points fell 3.2%, from 2,376,320. Share of 2020 plant-based milk growth captured: 49% UK, 43% Germany, 13% US. In Germany, oat's share of plant-based milk rose from about 23% (January 2018) to about 60%. The US was the company's largest single-country revenue market in 2020 ($99,988K of $421,351K = 23.7%). It is not the largest plant-based dairy market: the filing names Asia (about $8B against about $5B for the Americas).
- P38: The evidence does not meet Homm's pricing-power test (raise price without losing revenue). The company admits to 'a higher price point' and 'fewer promotions', yet IFRS gross margin fell from 32.6% (FY2019) to 30.7% (FY2020) and to 26.4% in Q2 2021 (32.3% in Q2 2020). No price increase is disclosed. Revenue per produced liter: Q2 2020 = $95.3M/74M L = $1.29. Q2 2021 = $146.2M/106M L = $1.38 reported, or $1.28 after removing the $10.2M FX benefit, which is flat. This is a computed proxy: produced liters stand in for sold liters, and channel mix shifted. The filing says demand has 'significantly outpaced our supply'. The engine reports gross margin as UNAVAILABLE, but the 424B4 IFRS statements do report gross profit ($129,244K on $421,351K revenue for FY2020).
- P39: Customers' bargaining power is latent rather than current. Switching costs are low: customers buy under purchase orders with no long-term commitments, and the filing names retailer private label as a competitor. At company level, customer concentration is low and falling. ICA took about 10% of 2019 revenue, and in 2020 'no customer accounted for 10% or more of revenue'. Foodservice (22% of revenue in 2019, 25% in 2020, 33.2% in Q2 2021) is built on independent specialty coffee shops reached through 'fragmented and opaque distribution networks'. Starbucks, the exclusive oatmilk partner, accounted for about 8,000 of 32,200 coffee-shop doors at end-2020, before the March 2021 addition to the US core menu, and was below 10% of 2020 revenue. Consolidation among retail customers is a stated industry risk: consolidated retailers are 'able to resist price increases' and place more emphasis on private label. Large named grocers include Walmart, Target, Kroger, Whole Foods and Tesco. Revenue is reported net of rebates, slotting and trade promotions.
- P4: Suppliers hold real bargaining power, and the intellectual-property moat is thin. Oats come from five suppliers. A single supplier provides an enzyme used for Barista Edition, the 'best-selling product globally'. In 2020, 52% of output was co-packed or fully outsourced, 24% hybrid and 24% self-manufactured. In Q2 and H1 2021 the mix moved further toward outsourcing: 53% co-packed, 27% hybrid, 20% self-manufactured. The Q2 2021 gross-margin decline was attributed 'primarily' to higher logistics expenses in EMEA and the US and higher EMEA-to-Asia container rates, then to segment, channel and customer mix, a higher share of co-packing production and, to a lesser extent, FX. The FY2020 decline was attributed to channel mix, greater reliance on co-packer production and logistics costs. The filing says 'some of our formulations have been developed by or with our suppliers and co-manufacturers' and that it 'may not be able to prevent others from using similar formulations'. Patents: two issued and three pending in the US, more than 90 issued or pending globally. Enforcement 'depends on our ability to detect infringement, especially process patents'.
- P5: The filing asserts an end-to-end cost advantage in Sweden but does not measure it separately. There are no network effects, and only the company's own sources were available. The filing gives no plant-level or production-model margin. The nearest figure is segment EBITDA (not IFRS, includes intersegment revenue), and EMEA's segment mixes the Landskrona end-to-end plant, the hybrid Vlissingen plant and co-packed volume: only 24% of 2020 output was self-manufactured, while EMEA was 63.5% of revenue. On that mixed basis, FY2020 EMEA earned $39.5M on $302.9M = 13.0%, Americas lost $25.1M on $100.2M (-25.1%) and Asia lost $2.1M on $53.7M (-4.0%). EMEA fell to $14.5M on $196.3M = 7.4% in H1 2021 (14.2% in H1 2020), while Vlissingen's capacity was being doubled. The filing describes no network effect or customer switching cost. Brand and market evidence comes from Consumer Insights, a survey the company commissioned, and from Nielsen/IRI cuts the company selected. The dossier has no independent competitor or customer statements.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Nielsen/IRI 2021 year-to-date brand-level value share, average price per liter and private-label share in the oat and plant-based milk categories for  (MISSING)
- {"data": "Gross-to-net revenue bridge (rebates, slotting, trade promotion as % of gross sales), revenue share of the largest grocers and of Starbucks, and the t (MISSING)
- {"data": "Independent competitor and channel evidence: competitor disclosures on their oat-milk launches and capacity (e.g. PepsiCo/Quaker, Danone/Silk, Califia (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- NOT_COMPUTABLE; the independent check: FLAGGED

**Conclusion**

The PEG cannot be computed. IFRS EPS is negative and getting worse (-$0.09, -$0.13, then -$0.18 in H1 2021), so the engine's UNAVAILABLE P/E reflects the company's results, not a missing source.

Revenue growth is real but volume-only: about 43-49% FX-neutral, with flat price per liter. Gross margin was lower year over year in every period, from 32.6% (FY2019) to 26.4% (Q2 2021), though not in a straight line, since it recovered from 27.7% in Q4 2020 to 29.9% in Q1 2021. FY2020 showed genuine operating leverage: the operating margin improved from -15.1% to -11.2% and Adjusted EBITDA margin from -10.2% to -7.7%. H1 2021 reversed it, with Adjusted EBITDA at -19.0% against -1.4%. That puts the company back in Homm's warning case of growth with shrinking margins.

Earnings growth depends on the capex-led shift to self-manufacturing cutting cost per liter, but the self-manufactured share fell from 24% to 20% in H1 2021. Revenue grew through the 2020 bad year only because supply was scarce. Even on a highly speculative 45-55% revenue CAGR for 2021-23, no positive EPS appears inside the three-year window. On a fully ramped, target-margin 2024+ state the stock trades at about 35-42x, so the growth is already in the price.

Still open: consensus forecasts, plant-level unit economics, and the SRCF covenant thresholds that decide whether the loss-funded growth can be financed.

**Evidence it rests on**

- P40: Earnings are negative in every reported period, and the loss widened while revenue grew. IFRS loss per share was -$0.09 in FY2019, -$0.13 in FY2020 and -$0.18 in H1 2021 (Q2 2021 alone -$0.11). Net loss went from $35.6M (FY2019) to $60.4M (FY2020), then to $91.4M in H1 2021 against $13.0M in H1 2020. Factor 11 puts the trailing net loss to June 2021 at -$138.8M. Over the same span revenue grew 106.5% in FY2020 and 59.4% in H1 2021.

Gross margin was lower year over year in every comparable period: 32.6% (FY2019), then 30.7% (FY2020); Q1 2021 29.9% against 32.4% in Q1 2020; Q2 2021 26.4% against 32.3% in Q2 2020. It did not fall in a straight line, though. The filing's quarterly table shows 32.4%, 32.3%, 31.3% and 27.7% through 2020, a recovery to 29.9% in Q1 2021, then a fall to 26.4% in Q2 2021.

The margin record has two phases. In FY2020 the operating margin improved from -15.1% to -11.2%. The company's own non-IFRS Adjusted EBITDA, which strips out IPO costs and share-based pay, also improved, from -10.2% of revenue (-$20.7M on $204.0M) to -7.7% (-$32.3M on $421.4M). In H1 2021 both measures deteriorated: the operating margin fell to -26.8% (H1 2020: -5.3%), and Adjusted EBITDA, even after excluding $9.3M of IPO costs and $4.5M of share-based pay, fell to -19.0% of revenue (H1 2020: -1.4%).

The engine reads P/E, 3Y EPS CAGR and PEG as UNAVAILABLE and labels this a 'data gap'. The filing shows the missing P/E is a finding about the company, not a missing source: there is no positive EPS to divide by.
- P41: The company works at its operational limit in production terms. It sells everything it produces, and its growth is volume only. Produced liters rose 43.2% in Q2 2021 (106M against 74M) and 45.2% in H1 2021 (196M against 135M). Ex-FX revenue per produced liter was flat: $1.29 in Q2 2020 and $1.28 in Q2 2021 (Factor 13). FX added $19.4M, about 10.8pp of H1's 59.4% reported growth (roughly 48.6% FX-neutral), and $10.2M in Q2 (53.3% reported, about 42.7% ex-FX). The production mix moved away from the model the margin case depends on: end-to-end self-manufacturing fell from 24% of output in FY2020 to 20% in H1 2021, and co-packing rose from 52% to 53%. EMEA, the only segment with positive EBITDA, fell from 14.2% segment EBITDA margin in H1 2020 to 7.4% in H1 2021.
- P42: Homm's bad-year test, using 2020 as the stress year. Revenue grew 106.5% through the COVID foodservice shutdown because retail volumes made up the loss: retail was 74.5% of revenue in Q2 2020 and foodservice fell to 21.6%. In that stress quarter Adjusted EBITDA was close to breakeven at -$1.2M (-1.3% of revenue), and SG&A was 35.0% of revenue. A year later, with foodservice back to 33.2% of revenue, Q2 2021 Adjusted EBITDA was -$31.9M (-21.8%) and SG&A 56.9%. The company also states that it sells everything its facilities produce, and that $12-14M of Q2 2021 sales were lost to COVID-19 and start-up manufacturing delays, not to weak demand.
- P4: Forward three-year estimate. The engine reads LATEST_EARNINGS_RELEASE_OUTLOOK as UNAVAILABLE because it looks only for an 8-K. As a foreign private issuer the company reports on Form 6-K, and its 2021-08-16 release guides FY2021 revenue above $690M (+64%). Capacity rises from 600M liters (end-2021) to about 1,075M (end-2022) and 1,475M (end-2023), on capex of $350-400M in 2021 (low end), $300-400M in 2022 and $100-200M in 2023. The long-term targets, gross margin above 40% and EBITDA margin 'approaching 20%', carry no date and are non-IFRS.

I take 2021-23 revenue growth at about 45-55% a year from FY2020's $421M (about 37-52% from the 2021 guide), which implies about $1.3-1.6B of revenue in 2023. That estimate is derived from capacity and is highly speculative: it assumes four plants ramp on schedule, demand absorbs a footprint 2.5x larger, and revenue per liter holds at about $1.40-1.46. No year in that window has guided or plausible positive EPS, so 3-year EPS growth, and with it the PEG, cannot be set.

As the nearest substitute I ran an illustrative steady state:
- 1,475M liters × $1.46 = $2.15B revenue
- 20% EBITDA margin = $431M
- less an assumed $100-150M of D&A on a $1.2-1.5B asset base
- less 20.6% Swedish tax
- = about $222-262M of net income, or $0.37-0.44 per share on 599.9M fully diluted shares

Against the $9.25B market cap that is 35-42x undiscounted 2024+ earnings, compared with a peer median of 23.7x and a market P/E of 34.0x. The feed's $312.60 price is inconsistent with a $9.25B market cap over 591.8M shares (about $15.63 per share), so I use the market cap.
- P5: The per-share lever works against earnings growth, and the loss path has a financing limit. Shares outstanding rose from 434.9M at 31 Dec 2019 (433.5M A plus 1.4M G) to 481.7M at 31 Dec 2020 and 591.8M at 30 Jun 2021, up 36% in 18 months. The company reports 599.9M fully diluted shares, and another 69,496,515 shares (11.7%) are reserved for the 2021 incentive plan. Share-based expense in Q2 2021 was $4.5M. Liquidity is $846.9M ($524.2M cash plus $322.7M short-term investments), against about $616-816M of remaining guided capex. H1 2021 operating cash flow was -$72.5M, so if the burn persists the plan depends on the $418.9M undrawn SRCF (Factor 12). The SRCF carries a minimum-EBITDA covenant, while H1 2021 EBITDA was -$68.2M (Adjusted -$54.4M). The covenant levels are not disclosed.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Consensus analyst EPS and Adjusted EBITDA estimates for OTLY for FY2021-FY2024 as of 2021-08-21, or a dated management path to IFRS breakeven", "quest (MISSING)
- {"data": "Unit economics by production model: gross margin or cost per liter for Landskrona end-to-end against hybrid (Vlissingen, Singapore) and co-packed volu (MISSING)
- {"data": "SRCF Agreement (14 April 2021) covenant schedule: minimum EBITDA, tangible solvency and liquidity thresholds by test date", "question": "Ist auch währ (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company has no profit yet: LTM EBITDA is −$98.6M and FCF about −$324M. The engine's DCF reads UNAVAILABLE because its price is on a ×20 per-unit basis ($312.60 against the $15.63 implied by the $9.25B market cap), not because of currency, since the statements are in USD. A DCF built on the company's own funded plan (1,475M liters by 2023, management's roughly 20% EBITDA target) gives about $3.7B of equity ($6.1 per share). Generous inputs give $6.6B, a beta of 1.0 gives about $6.2B, and conservative inputs about $1.0B; none leaves a margin of safety at the $9.25B market cap. The dossier's −0.38 asset beta was set aside: it comes from about 65 post-IPO sessions and would put the cost of equity below the risk-free rate. The SOTP and the July 2020 private round ($4.27 per share, about 3.9x the same $528M of revenue now valued at 17.5x) point the same way. Corporate costs (−$85.4M LTM, about −$75.5M excluding roughly $10.0M of IPO costs) more than consume EMEA's positive EBITDA, so the EV of about $8.5B is option value on the loss-making Americas and Asia segments. To justify today's price, revenue would need to reach roughly $5.5B by 2030 (about 29% CAGR), 2.5–3x the funded footprint, at a 20% EBITDA margin. Still open: a measured beta and WACC, plant-based peer multiples, precedent M&A terms, and whether the unrecorded brand can deliver the 42-point margin swing.

**Evidence it rests on**

- P43: The company has no profit yet. LTM to June 2021 (FY2020 + H1 2021 − H1 2020, IFRS, presented in USD): revenue $528.0M, IFRS EBITDA −$98.6M, operating cash flow −$96.7M, PP&E capex −$216.7M. The engine's DCF reads UNAVAILABLE and blames a currency mismatch, but the 6-K says the statements are in thousands of U.S. dollars. The mismatch is in the price unit. $9.25B market cap ÷ 591,835,216 shares = $15.63 per ADS. The engine's USD 312.60 is 20.0x that, and its 297.40–580.00 range is likewise 20x a range around the $17 IPO price.

I built a DCF from the company's own plan:
- Capex guidance of $750M–$1,000M for 2021–23.
- Oat-base capacity of 1,475M liters by end-2023. At Q2 2021 revenue of $1.379 per liter ($146.2M / 106M liters), revenue tops out at about $2.03B in 2024.
- Management's long-term target of an 'EBITDA margin approaching 20%' granted from 2024 (about $406M), with D&A at 5% of revenue and tax at 21%.
- Risk-free rate: 10Y UST at 1.24% (FRED DGS10, 2021-08-19).

Beta: the dossier's market feed gives an asset beta of −0.38. I name it and set it aside, for three reasons:
- It rests on about 65 sessions since the 2021-05-20 listing. Factor 7 found that in this window the stock de-rated about 46% from its high while the index rose, so the figure is an artefact of one stock-specific repricing, not of co-movement with the market.
- In CAPM, with an equity risk premium of 5–6%, it gives a cost of equity of −0.7% to −1.0%. That is below the 1.24% risk-free rate and below any positive terminal growth rate, so the terminal value is undefined and no DCF can be built on it.
- The company holds net cash ($846.9M against $7.0M of debt and $73.2M of leases), so no leverage adjustment can change the sign.

Instead I assume a beta of 1.2–1.5, my own assumption for a long-duration, loss-making growth equity. With an ERP of 5–6% that gives a WACC of 8.5%. Terminal growth is 4% at a 20% return on new investment. Free cash flow from H2'21 through 2024 has a PV of about −$490M.

Result:
- EV about $2.9B, plus $846.9M of cash and short-term investments, less $7.0M debt and $73.2M leases, gives equity of about $3.7B.
- That is about $6.1 per fully diluted share (599.9M), roughly 40% of the market cap.

Sensitivities:
- Beta 1.0 (WACC about 6.7%): about $6.2B, or $10.3 per share.
- Generous (WACC 7.5%, g 5%, 25% return on new investment): about $6.6B, or $11.1.
- Homm's conservative case (12% EBITDA margin, WACC 10%): about $1.0B, close to net cash.
- P44: Capital cost per unit of capacity: capacity grows from 350M liters (FY2020) to 1,475M liters (end-2023), an increase of 1,125M liters. Guided capex of $750M–$1,000M works out to $0.67–0.89 per liter of annual capacity, against revenue of $1.379 per liter. That is before the new leases (Ogden, Fort Worth, Peterborough at $61.9M). At management's 20% EBITDA margin a liter earns about $0.28, which pays back the capex in 2.4–3.2 years pre-tax.

Today's starting point is far from that:
- Q2 2021 consolidated IFRS gross margin was 26.4%, against a long-term target above 40%.
- Adjusted EBITDA (non-IFRS) was −$31.9M, a −21.8% margin; IFRS EBITDA was −$43.5M, or −29.7%.
- Revenue per liter excluding currency ($146.2M − $10.2M FX, over 106M liters = $1.28) was flat against Q2 2020 ($95.3M / 74M = $1.29).
- P45: Sum of the parts, on the segment EBITDA the CEO uses (LTM to June 2021 = FY2020 + H1 2021 − H1 2020):
- EMEA: +$35.6M EBITDA on $309.1M of external revenue, the only profitable segment.
- Americas: −$44.4M on $129.5M.
- Asia: −$4.4M on $89.4M.
- Unallocated corporate: −$85.4M. This includes about $10.0M of IPO preparation and transaction costs, with periods matched: FY2020 $0.7M + H1 2021 $9.3M − H1 2020 nil. It also includes $2.3M of share-based compensation. Excluding the IPO costs, recurring corporate cost is about −$75.5M.

The segments sum to the consolidated −$98.6M. EV is $8.48B ($9.25B − $846.9M + $7.0M debt + $73.2M leases). All goodwill ($138.3M) is allocated to EMEA.
- P4: No precedent M&A transaction for a plant-based dairy business could be found; the EDGAR search returned no plant-based milk brand deal with terms. The filing does contain one arm's-length valuation of the whole company. In July 2020 a private placement raised $200M for 46,797,804 class B shares on today's share basis, or $4.27 per share. Across 481,705,893 shares that is a post-money value of about $2.06B. The class B shares carried a liquidation preference of SEK 39.77 per share, so the value it implies for the common equity was lower still. On the same revenue base ($528.0M, July 2020 to June 2021, the revenue that round was underwriting), the private price was 3.9x sales; today's $9.25B is 17.5x. After removing the roughly $1.04B of IPO cash, the operating business is valued at about 4x the July 2020 round. Existing holders' average cost is $0.95 per share (dilution table).
- P5: June 30, 2021 balance sheet. Total assets $1,656.4M, of which:
- cash and short-term investments: $846.9M (51% of assets; 9.2% of market cap)
- PP&E: $373.1M
- right-of-use assets: $82.8M
- intangibles: $154.8M (goodwill of $138.3M, all from the 2016 acquisition of Cereal Base CEBA AB)

Equity is $1,395.0M, so P/B is 6.6x. Tangible book is $1,240.2M (P/TBV 7.5x), which leaves about 87% of the market cap ($8.0B) unexplained by recorded tangible assets. The brand is not on the balance sheet. IP protection is 2 issued US patents plus more than 90 issued or pending globally. Customers mostly buy on purchase orders with no long-term commitments. A key enzyme for the Barista Edition comes from a single supplier.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 6-K filed 2021-08-16, EX-99.1

**It lacked**

- {"data": "Market capitalisation and EV on 2021-08-20 for listed plant-based growth peers (e.g. Beyond Meat: price × shares outstanding; its FY2020 revenue of $4 (MISSING)
- {"data": "Deal terms (EV/Sales, EV/EBITDA) of precedent plant-based dairy transactions, e.g. Danone's 2017 acquisition of WhiteWave (Silk/Alpro), from the White (MISSING)
- {"data": "WACC inputs: an equity beta measured over at least 2 years of weekly returns, or a proxy beta from a listed plant-based peer such as BYND, plus a Swed (UNAVAILABLE)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

There is a significant sign of an emerging catalyst. It is internal, has a date and points down: the 180-day lock-up expires around 2021-11-15 and releases about 487M shares, about 5x the 97M-ADS float and about $7.6B at the implied $15.63. It falls in the same mid-November window as the Q3 report, which tests whether the company can deliver its FY guidance of more than $690M. That guidance needs H2 production about 41% above H1, at a time when the end-to-end share has fallen to 20% and gross margin to 26.4%. The external events are either undated or outside the window: the July–August 2021 S.D.N.Y. class actions, EU Amendment 171, and freight inflation. The Hong Kong listing's revenue route opens 2023-05-24 at the earliest; its policy route has no time bar but no visible trigger. The company is no ten-bagger from USD 9.25B, since a tenfold value needs about 2.5x the revenue its 2023 capacity plan supports. The engine's dividend, buyback and pantry-loading hypotheses do not fit a company that pays no dividend, sells everything it makes, and holds $846.9M of cash and short-term investments. Still open: the exact Q3 date, short interest and ownership, holders' selling intentions, and the facts behind the class actions.

**Evidence it rests on**

- P46: The 424B4 says 499,227,805 shares become eligible for sale when the 180-day lock-ups expire. The prospectus is dated 2021-05-19, so the restricted period ends around 2021-11-15, the date Factor 3 also found. The 6-K says the 12,656,400-ADS over-allotment was exercised, so the dilution section's full-exercise figure applies: 486,670,021 shares held by existing holders. The public float is about 97.0M ADSs (64,688,000 new plus 32,344,400 secondary). The locked block is therefore about 5.0x the float and about 82% of the 591,835,216 shares outstanding. The dossier's USD 312.60 price does not reconcile with that share count, so it is not used. USD 9.25B over 591.8M shares implies about $15.63 per share, which puts the locked block at about $7.6B. After full exercise, Nativus holds 271,389,240 shares. Without it, about 215M locked shares remain, roughly 2.2x the float and about $3.4B. They sit mainly with BXG Redhawk (39,778,182), Öste Ventures (25,808,364), Gullspång (21,884,095), Östersjöstiftelsen (16,245,366), Bank von Roll (15,511,526) and Industrifonden (10,045,976). The buyers in the concurrent placements hold about 7.9M ADSs ($135M at $17), also locked for 180 days.
- P47: The 2021-08-16 6-K guides FY2021 revenue to more than $690M. H1 2021 revenue was $286.2M, so H2 must exceed $403.8M. That is +67.0% on H2 2020's $241.8M (Q3 $114.7M plus Q4 $127.1M), faster than H1's +59.4%, and more than $201.9M a quarter, or +38% on Q2's $146.2M. The company sells all it produces, so revenue follows production. H1 produced 196M liters (Q2: 106M), about $1.46 of revenue per liter produced. At that rate H2 needs about 277M liters, +41% on H1, or about 138M liters a quarter. Year-end capacity is about 600M liters a year, roughly 150M a quarter, so H2 needs about 92% of the year-end run-rate across the whole half. At the same time Ogden is still ramping through Q3 and Q4, the outlook assumes very little from Maanshan, and Q2 already lost $12-14M of sales to COVID and start-up manufacturing delays.
- P48: FY2020 output came 52% from co-packing and complete outsourcing, 24% from the hybrid model and 24% from the company's own end-to-end plants. The 6-K gives H1 2021 as 53% / 27% / 20%, so the end-to-end share fell. On the same consolidated IFRS basis, gross margin was 26.4% in Q2 2021 against 32.3% in Q2 2020, and 28.1% in H1 2021 against 32.4% in H1 2020. Adjusted EBITDA was -$31.9M in Q2 2021 against -$1.2M in Q2 2020. The long-term target of more than 40% gross margin and an EBITDA margin approaching 20% carries no date.
- P4: The Additional Listing Agreement gives China Resources two routes to request a Hong Kong listing.
- Revenue route: opens only after the second anniversary of the offering's completion (2021-05-24, so 2023-05-24), and needs Asia-Pacific to exceed 25% of revenue for two consecutive quarters. The 6-K shows the 'Asia' segment, which may not be on the same basis as 'Asia-Pacific', at 18.0% of Q2 2021 revenue and 17.9% of H1.
- Policy route: can be triggered at any time while a defined material adverse effect from US measures against foreign-state-affiliated holders persists. The prospectus says the company is aware of no such law existing or contemplated.
Both routes need a written request from China Resources, and both are subject to the board's valuation carve-out.
- P5: A tenfold rise from the USD 9.25B market cap means USD 92.5B. Trailing revenue (H2 2020 $241.8M plus H1 2021 $286.2M) is about $528M, so the company already trades at about 17.5x sales. The 2023 capacity plan is 1.4B liters, raised to about 1,475M by the Ogden expansion in the 6-K. At H1's roughly $1.46 per liter produced (a rough proxy that includes FX), that capacity supports about $2.0-2.2B of revenue. The filing's $18B for global plant-based dairy in 2020 is retail sales value. That is a different basis from company net revenue, which includes foodservice and is recorded at the company's selling prices, so the company's share of the category cannot be computed from it.

**Sources**

- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Confirmed date of the Q3 2021 earnings release (company IR calendar / 6-K announcement)", "question": "Tritt der Katalysator in einem angemessenen Zei (MISSING)
- {"data": "Short interest as % of float, borrow cost, and institutional ownership of the ADS as of August 2021", "question": "Welchen Effekt wird der Katalysator (UNAVAILABLE)
- {"data": "Any demand registration or secondary-offering filing under the Registration Rights Agreement, or new lock-up undertakings, by Nativus, BXG Redhawk, Ös (MISSING)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Oatly fails the Buffett test at this price, though the business itself is understandable and not average: it has a distinctive brand, foodservice-led distribution and 53% Q2 growth. It is not a blue chip. At about $9.25B (about 17.5x trailing sales, about −$324M TTM free cash flow), the company would still trade at about 20x EBITDA even if every planned 2023 liter sold at today's realization and earned the 20% target EBITDA margin, so the safety margin is zero or negative. Margins are moving away from the target (Q2 2021 gross margin 26.4% against 32.6% in FY2019). The 6-K blames freight, mix and co-packing rather than raw materials, and realized price per liter has not risen to offset them. If the exchange closed, the build-out would depend on a revolver with a minimum-EBITDA covenant. A PRC-state-linked JV vehicle of about 46% would keep significant influence over board elections and significant transactions without majority control, and its parents nominated 8 of 13 directors. That supports a short of the whole company, on price and margin rather than a failing business, sized small because only about 16% of the shares trade freely before the lock-up expires in mid-November 2021. Still open: own-plant unit economics, the covenant thresholds, and whether the brand shows pricing power in 2021 scan data, especially once material inflation reaches more than rapeseed oil.

**Evidence it rests on**

- P49: The engine's valuation fields read UNAVAILABLE, so this premise uses figures from the company's own filings plus the measured USD 9.25B market cap. The quoted price of USD 312.60 does not reconcile with 591.8M shares and a $17.00 IPO. The market cap implies about $15.6 per share, so the quoted price is not used. Trailing-twelve-month revenue is $528.0M (FY2020 $421.4M − H1 2020 $179.6M + H1 2021 $286.2M), which puts the market cap at about 17.5x sales. Enterprise value is about $8.48B: $9.25B, less cash of $524.2M and short-term investments of $322.7M, plus $7.0M of bank debt and $73.2M of leases. That is about 16.1x sales. The same TTM window shows a net loss of −$138.8M, operating cash flow of −$96.7M, capex including intangibles of $227.3M and free cash flow of about −$324M. The filing targets 1.4B liters of capacity by 2023, which the 6-K raises to about 1,475M. At H1 2021 revenue per produced liter ($286.2M / 196M L = $1.46), full use of that capacity gives about $2.15B of revenue. At the 6-K's long-term EBITDA margin of 'approaching 20%', that is about $431M of EBITDA, or about 19.7x on today's EV. It is about 21.5x if the $0.85B of cash is counted as spent on building that capacity.
- P50: Consolidated IFRS gross margin, as reported, has moved away from the 6-K's long-term target of more than 40%: 32.6% in FY2019, 30.7% in FY2020, 27.7% in Q4 2020, 29.9% in Q1 2021 and 26.4% in Q2 2021. H1 2021 Adjusted EBITDA was −$54.4M, or −19.0% of revenue, against a target of about +20%, a gap of about 39pp. EMEA is the most mature segment and includes the self-manufacturing Landskrona plant. In FY2020 its segment EBITDA was $39.5M on $302.9M of segment revenue (13.0%), while unallocated corporate costs were $46.2M, or 11.0% of group revenue. In Q2 2021 EMEA Adjusted EBITDA was $6.7M on $101.7M (6.6%). Segment EBITDA excludes corporate costs, so it is not on the same basis as the consolidated target; it is an upper bound on what the region contributes. The filing does not report Sweden on its own.
- P51: The closed-exchange test assumes no new equity for ten years. At June 30, 2021 the company held $846.9M of liquidity ($524.2M cash plus $322.7M short-term investments) and $418.9M of undrawn bank facilities. Capex guidance is the low end of $350–400M for 2021 (H1 cash capex was already $140.9M), $300–400M for 2022 and $100–200M for 2023. That leaves about $609–809M still to spend through 2023. H1 2021 operating cash flow was −$72.5M, about −$145M annualized. Planned spending plus continued burn through 2023 therefore comes to roughly $0.97–1.17B, against $846.9M of liquid funds. The revolver that would close the gap, the SEK 3.6B SRCF, carries a minimum-EBITDA covenant, and Adjusted EBITDA is currently negative. The covenant thresholds are not disclosed.
- P4: The business model is understandable: a patented enzymatic oat base, foodservice-led market entry (exclusive with Starbucks in China across 4,700 stores, and on the US core menu), and an H1 2021 production mix of 53% co-packing, 27% hybrid and 20% own end-to-end manufacturing. Oatmilk was about 90% of FY2020 revenue. The filing names a single supplier for an enzyme used in its best-selling Barista Edition, and says some formulations were co-developed with suppliers and co-manufacturers. Pricing power is not yet demonstrated. Revenue per produced liter was about $1.33 in H1 2020 ($179.6M / 135M L) and about $1.36 in H1 2021 after removing the $19.4M FX benefit ($266.8M / 196M L), roughly +2%. Gross margin fell about 4pp over the same period, from 32.4% to 28.1%. Produced liters are not sold liters, but the basis is the same in both periods. The cost side of that margin fall is not broad raw-material inflation. The 6-K says the company has 'experienced limited material cost inflation compared to prior year... except for rapeseed oil', and attributes the decline to higher freight and logistics costs (including EMEA-to-Asia container rates), regional, channel and customer mix, and a higher share of co-packing.
- P5: Ownership fails the 'whole owner' question in two ways.
- Influence: Nativus is a vehicle of the China Resources–Verlinvest JV, and PRC SASAC and NCSSF stand ultimately behind China Resources. It holds about 47.5% after the IPO, or about 45.9% with the over-allotment the 6-K says was exercised. The filing says this does not amount to majority control. It describes 'significant influence over certain corporate matters requiring shareholder approval under Swedish law, including the election and removal of directors and the size of our board... and any approval of significant corporate transactions', 'despite not controlling a majority of our outstanding ordinary shares'. The JV's two parents nominated 8 of the 13 current directors (four each). Under the articles, each may appoint up to three directors while holding at least 15%. China Resources can also request a Hong Kong listing under the Additional Listing Agreement. The filing further discloses three material weaknesses in internal control, and class actions were filed in S.D.N.Y. in July–August 2021.
- Float: with full over-allotment, existing holders keep 486,670,021 shares (82.2%). Of the roughly 105M shares outside that group, only the 97,032,400 IPO ADSs (16.4%) are freely tradable today. The remainder roughly matches the ~7.9M ADSs bought in the concurrent private placements ($135M at $17), which are locked for 180 days. Baillie Gifford indicated interest in up to $500M, about 29.4M ADSs or up to about 30% of the tradable float. The 180-day lock-up from 2021-05-19 expires around 2021-11-15.

**Sources**

- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Gross margin and unit cost per liter for the self-manufactured Landskrona (Sweden) volume, separate from the EMEA segment's co-packed and hybrid volum (MISSING)
- {"data": "Covenant thresholds (minimum EBITDA, tangible solvency, liquidity) in the April 14, 2021 SRCF Agreement exhibit to the F-1", "question": "„Wären Sie d (MISSING)
- {"data": "Nielsen/IRI 2021 YTD oat-drink retail data for the US, UK and Germany: the company's price per liter and share against private label and PepsiCo/Choba (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Homm's hedge search was run across 7 peers, XLP and 50 cross-sector names, and found no index or comparable-company counter-position for this short. The peers and XLP all sit at or below |0.18| on about 64 post-IPO daily returns, which is statistically zero, and the best of them would remove only about 3.2% of variance. The cross-sector names are known only to be below 0.6, and the directly competing plant-based brands are not listed. The pair trade's two functions therefore separate: the company's own margins (26.4% against 32.3% gross) make it the short leg, but no long leg hedges it. Protection has to come from:
- position size (no more than about 2.5% of NAV);
- derivatives;
- timing around the roughly 2021-11-15 lock-up release of about 486.6M shares, about 5.0x the tradable float on a like-for-like basis;
- possibly an FX overlay.
The cost of derivatives and of the borrow is unknown because implied volatility, borrow fee and short interest read UNAVAILABLE. The position's fit with an actual book can only be inferred.

**Evidence it rests on**

- P52: The engine searched for a correlated counter-position and found none. Over the window to 2021-08-21, the stock's correlation with every peer and the sector ETF was below 0.6: PEP -0.18, KO -0.08, KHC +0.18, GIS +0.05, PPC -0.02, CAG +0.14, HRL -0.10, XLP -0.12. A cross-sector scan of 50 names in 10 other sectors found nothing at 0.6 or above (1 name had no cached price history). The window is labelled 252 trading days, but the ADSs have traded only since listing on 20 May 2021. It therefore holds about 65 trading days, or about 64 daily returns. On my computation the standard error of r at that sample size is about 1/√64 = 0.125, so a correlation needs to exceed about 0.245 to be significant at 5%. Every coefficient reported for the seven peers and XLP is statistically indistinguishable from zero. The best hedge among them, at ρ = 0.18, would remove only about 3.2% of the short's variance (0.18²). The 50 cross-sector names are reported only as below 0.6, with no individual coefficients. A cross-sector name between 0.245 and 0.6 therefore cannot be ruled out, and one near 0.59 could remove up to about 35% of variance (0.59²). Such a name would still not be the comparable company or index Homm's question asks for. Factor 4 had already concluded that 'XLP is useless as a hedge for this name.'
- P53: The filing names the plant-based competitors closest to the company's oat drinks as Blue Diamond Growers, Califia Farms, Ripple Foods and Ecotone. None of them is in the measured peer set. The only listed comparables the engine could test were PepsiCo and Coca-Cola, which the 424B4 names as consumer-packaged-goods competitors, and the large Packaged Foods incumbents KHC, GIS, PPC, CAG and HRL. Nestlé and Danone are named as dairy competitors but were not measured. Peer operating margins read UNAVAILABLE. The company's own figures are deteriorating. Consolidated IFRS gross margin was 26.4% in Q2 2021 against 32.3% in Q2 2020, and H1 2021 EBITDA was -$68.2M on $286.2M of revenue (6-K, 2021-08-16).
- P54: The float that can be borrowed is narrow. With the over-allotment exercised, existing holders keep 486,670,021 shares (82.2%). Nativus, the China Resources–Verlinvest vehicle, holds about 45.9–47.5%. Only the 97,032,400 offered ADSs (about 16.4%) trade freely, and the ADSs from the concurrent private placements are locked for 180 days. Baillie Gifford indicated interest in up to $500M. On my computation that is about 29.4M ADSs at $17.00, or about 30% of the tradable float. Short interest as a % of float, borrow fee and option implied volatility all read UNAVAILABLE.
- P4: The 424B4 says 499,227,805 shares become eligible for sale when the 180-day lock-ups from 19 May 2021 expire, around 2021-11-15. That figure assumes no exercise of the underwriters' option. The 6-K of 2021-08-16 confirms the 12,656,400-ADS over-allotment was sold by the selling shareholders out of their locked holdings. On the same basis as today's 97,032,400 tradable ADSs, the locked count is therefore about 486.6M (499,227,805 − 12,656,400 = 486,571,405), which matches the 486,670,021 shares existing holders keep at full exercise. On my computation that is about 5.0 times the tradable float. The representatives may release locked shares early 'in whole or in part at any time.' BXG Redhawk (Blackstone, 6.7%) is entitled to a pro-rata concurrent release if any 5% holder is released early. Factor 3 put the July 2020 B-round entry at about $4.27–4.77 per share against the $17.00 IPO price.
- P5: The ADS is priced in USD, but the business earns mainly in SEK, EUR and GBP, with a growing share in CNY. The 6-K of 2021-08-16 reports a foreign-exchange benefit to Q2 2021 revenue of about $10.2M, against total Q2 revenue growth of $50.8M (to $146.2M from $95.3M). On my computation that is about 20% of the increase. FX-neutral growth would have been about +42.6% (($146.2M - $10.2M) / $95.3M), against +53.3% reported. In H1 the FX benefit was about $19.4M.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Listed option chain for the ADSs as of 2021-08-20: implied volatility, strikes and open interest for expiries after 2021-11-15", "question": "Kann die (UNAVAILABLE)
- {"data": "Securities-lending data for the ADS (borrow fee, utilisation, lendable supply) and FINRA short interest as % of float, August 2021", "question": "Kann (UNAVAILABLE)
- {"data": "The individual daily-return correlations behind the 50-name cross-sector scan, which are reported only as 'below 0.6', plus correlations of the ADS si (MISSING)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Insiders hold real stakes: the CEO keeps 1.5%, about $147M at the IPO price. At the IPO, though, the officers and the controlling holder only sold. On the full over-allotment basis the officer and director group fell to 22,495,158 shares and Nativus sold a net 25.6M. The CEO and CFO each sold a mechanical 12.97% to fund warrant exercise and taxes, so their sales carry little signal. As a foreign private issuer the company will never file Form 4s, so insider behaviour after the lock-up ends around 15 Nov 2021 can only be read from 13D/G filings and the 20-F.

Accounting quality is weak but shows no sign of manipulation. The company admits three material weaknesses and has no auditor attestation. The prospectus misstated cash at 31 Mar 2020 and has internally inconsistent ownership figures. Drafting errors continue into the post-IPO 6-K: an option fair value labelled SEK that should read USD, and a prior-year comparison labelled 'second quarter of 2022'.

Pay is discretionary or time-vested, not tied to margins or returns, and is set by a committee of large-holder representatives. Culture can be read only from the company's own surveys, so Homm's culture question stays open.

**Evidence it rests on**

- P55: The only insider transactions in the dossier are sales at the IPO. In the Concurrent Private Placements at $17.00, the CEO sold 1,290,181 of his 9,948,987 warrant shares (about $21.9M) and the CFO sold 125,786 of his 969,975. Each sold exactly 12.97% of his warrant shares. The stated uses of the proceeds are the warrant exercise price, $3.0M of employee loan and interest repayments, and the related taxes.

The Q2 6-K confirms that the underwriters exercised the over-allotment in full: 32,344,400 ADSs were sold by selling shareholders, including 12,656,400 under the option. So the ownership table's full-exercise column is the right basis for every holder.

On that basis:
- Officers and directors as a group fell from 24,190,191 shares (4.6%) to 22,495,158 (3.8%).
- Row by row, the fall is the CEO's 1,290,181, plus the CFO's 125,786, plus 278,433 for co-founder and director Björn Öste. The 278,433 is his half of the 556,866 shares Öste Ventures sold, including the over-allotment.
- Those three sales total 1,694,400. The individual rows add up to 22,495,791, which is 633 shares more than the table's own group total, so the table is internally inconsistent.
- No officer or director bought.

The controlling holder, Nativus, held 291,408,543 shares and received 5,563,925 more from the bridge-loan conversion. It ended at 271,389,240, a net sale of about 25.6M shares, or roughly $414M at the $16.19 net price.

The CEO keeps 8,658,806 shares, worth about $147M at $17. That is about 96 times the $1.54M paid in 2020 to all executive officers and board members combined.
- P56: The engine's INSIDER_ACTIVITY reads UNAVAILABLE because Form 4 data does not exist for this company and never will. It reports as a foreign private issuer and is exempt from Section 16. Only holders above 5% report, under Section 13 (Schedules 13D/G), and officer ownership appears once a year in the Form 20-F. The CEO's post-IPO stake is 1.5%.

Executives, directors and holders of substantially all shares are locked up for 180 days from 19 May 2021. One carve-out lets the CEO transfer 1/30th of the exercised shares he did not sell, about 288,627, to repay the loan that financed the exercise.

The company also uses home-country exemptions from Nasdaq's quorum rule and from its rule on executive sessions of independent directors.
- P57: The company admits three material weaknesses:
- IT access and change control;
- undocumented procedures, with no evidence that controls are performed;
- inadequate segregation of duties.

As an emerging growth company it gets no auditor attestation, and management's first Section 404 certification is not due until the FY2022 20-F.

The filings contain errors, each checked here:
(a) The MD&A gives cash of $105.4M 'as of March 31, 2020'. The interim cash-flow statement shows $55.2M (55,163k). $105.4M is the 31 Dec 2020 balance.
(b) The ownership table lists RI Investments at 3,509,838 shares, but footnote 12 says 2,339,901. Öste's footnote says 801,000 warrants will be exercised into 30,000 shares, which contradicts the stated 27:1 ratio.
(c) The post-IPO Q2 2021 6-K gives the grant-date option fair value as 'SEK 6.24'. Black-Scholes on the disclosed inputs (strike and spot $17, 33% volatility, 6-8 years, rates of about 1.1-1.4%) gives about $6.2. Under an approximation of annual graded vesting, $6.24 together with the RSUs reproduces the reported $4.47M of Q2 share-based expense at about $4.4M. SEK 6.24 (about $0.75) would give only about $1.9M. The label should read USD.
(d) The growth charts include 2018 revenue and gross profit that are unaudited management estimates converted from Swedish GAAP.
- P4: Executive bonuses follow no formula; the board sets them at its sole discretion. The 2021 Plan reserves 69,496,515 shares, 11.7% of the 591,835,216 shares outstanding after the IPO.

In Q2 2021 the company granted 6,867,649 options at $17.00, of which 5,750,002 went to key management, plus 1,257,127 RSUs. All of them vest on continued service only, and no operating hurdle is disclosed.

The remuneration committee has three members, whom the board nonetheless expects to classify as Nasdaq-independent:
- Mattias Klintemar, Investment Director of Östersjöstiftelsen, which sold 951,674 shares in the IPO;
- Eric Melloul, Managing Director of Verlinvest;
- Yawen Wu, CEO of China Resources Verlinvest Health Investment, the parent of Nativus.

Before the IPO the company lent employees money to buy warrants. Key management owed $3.3M at Dec 2020 and repaid it at the IPO. In 2020 the company paid $10.0M to redeem 123,667 warrants without naming the counterparties. In the same year it borrowed $87.8M from its majority shareholders at 15%.
- P5: The only culture evidence is the company's own survey:
- 'Committed Coworkers' at 88% in 2020, against 80% in 2017;
- 81% saying sustainability was a reason they applied;
- 91% saying the company should be a global sustainability example.

The dossier has no Glassdoor or Kununu data.

Headcount went from 290 (2018) to 520, then 792 (Dec 2020), then 1,478 (June 2021, per the 6-K). That is +87% in six months, so more than half the staff joined within roughly a year. 333 of the 792 employees are reported only as 'Other'.

The same habit of self-measurement runs through the prospectus. The key demand claims rest on a 'Consumer Insights' survey the company commissioned, which the company itself says has not been verified by any independent source.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Schedule 13D/13G amendments by Nativus Company Limited, BXG Redhawk S.à r.l. and Östersjöstiftelsen after 15 Nov 2021, and the share-ownership table i (MISSING)
- {"data": "FY2021 Form 20-F Item 15 (controls and procedures): remediation status of the three material weaknesses, plus any restatement or change of auditor", " (MISSING)
- {"data": "Glassdoor and Kununu rating history for the company and its Swedish, US and Chinese subsidiaries, 2018-2021", "question": "Sind Arbeitnehmer zufrieden (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The engine measured no margin figures, but the company's consolidated IFRS statements show margins at the low point of every reported period. On like-for-like periods, gross margin fell from 32.6% (FY2019) to 30.7% (FY2020) and from 32.3% (Q2'20) to 26.4% (Q2'21); H1'21 was 28.1% against H1'20's 32.4%. Operating margin fell from -4.6% to -32.9% between Q2'20 and Q2'21, and is still about -25% excluding IPO costs and share-based compensation, so most of the fall comes from an opex base built ahead of capacity. This is a structural, investment-phase trough driven by co-packing (53% of output), freight, ramp costs and fixed-cost build-up, not a cyclical high. In the short term the evidence points to flat or further compression: commodity inputs are up 19.8%, rapeseed oil is rising, the flagship product depends on a single enzyme supplier, and the end-to-end share has fallen. Long-term expansion toward the >40% gross / ~20% EBITDA targets depends on the move to owned plants and is not demonstrated. Consolidated EBITDA margin has never been positive (best -1.3% in Q2'20, -29.7% in Q2'21), and on its own segment basis the EMEA proof case fell from 13.2% to 5.9% between Q2'20 and Q2'21. The filing admits dairy incumbents may have higher gross margins, and the power to squeeze sits with them, with private label and with consolidating retailers, not with the company. Not answered: a quantified comparison with competitors (peer margins UNAVAILABLE), a 10-year margin median, and the industry's output-versus-input price spread.

**Evidence it rests on**

- P58: The engine's operating margin, 10-year median and cycle position all read UNAVAILABLE / INSUFFICIENT_REAL_MARGIN_HISTORY. The company's own consolidated IFRS statements fill the gap, but only from FY2019. FY2018 figures are unaudited Swedish-GAAP estimates, so no 10-year median can be built. Gross margin: FY2019 32.6%, FY2020 30.7%. By quarter: Q1'20 32.4%, Q2'20 32.3%, Q3'20 31.3%, Q4'20 27.7%, Q1'21 29.9%, Q2'21 26.4%. H1'21 was 28.1% against H1'20 32.4%. Operating margin, from the reported operating loss over revenue: FY2019 -15.1%, FY2020 -11.2%. By quarter: Q1'20 -6.1%, Q2'20 -4.6%, Q3'20 -6.9%, Q4'20 -23.4%, Q1'21 -20.4%, Q2'21 -32.9% (-48,104/146,151). For Q2'21 the company blames higher logistics costs in EMEA and the Americas, container rates on EMEA-to-Asia routes, segment, channel and customer mix, and more co-packing.
- P59: Most of the operating-margin collapse comes from operating expenses, not gross margin. From Q2'20 to Q2'21, gross margin fell 5.9pp (32.3% to 26.4%) while operating margin fell 28.3pp (-4.6% to -32.9%). SG&A went from 35.0% to 56.9% of revenue, and R&D from 1.4% to 2.7%. Q2'21 carried $7.065m of non-recurring IPO costs (4.8% of revenue) and $4.466m of share-based compensation (3.1%). Excluding both, the operating margin is about -25.0% (-36,573/146,151, my calculation on the IFRS operating loss), still about 20pp worse than Q2'20. Headcount rose from 568 to 1,478 (+160%) while revenue rose 53.3%. On the non-IFRS basis, Adjusted EBITDA margin was -21.8% in Q2'21 against -1.3% in Q2'20.
- P60: The structural lever for margin expansion is the production model. In FY2020, 52% of products came from co-packing or full outsourcing, 24% from a hybrid model and 24% from own end-to-end plants. In H1'21 the split moved the wrong way: 53% co-packing, 27% hybrid, 20% end-to-end. Capacity of 350m liters (FY2020) is planned to reach about 600m by end-2021, 1,075m by end-2022 and 1,475m by end-2023. The long-term targets in the 6-K of 16 Aug 2021 are gross margin above 40% and EBITDA margin approaching 20%. Both are company-wide.

On the same consolidated basis:
- Gross margin: the best audited figure is 32.6% (FY2019).
- EBITDA margin: negative in every period reported. FY2019 -11.1% (-22,665/204,047), FY2020 -8.1% (-33,975/421,351), best quarter Q2'20 -1.3% (-1,234/95,309), Q2'21 -29.7% (-43,462/146,151).

On the segment basis (excludes unallocated corporate overhead, includes intersegment sales): EMEA, the region whose Swedish end-to-end plant the company cites as proof of the model, peaked at 15.2% segment EBITDA margin in Q1'20 (9,487/62,343). It was 13.2% in Q2'20, 13.0% in FY2020 and 5.9% in Q2'21 (5,998/101,725).
- P4: The engine reports PEER_OPERATING_MARGINS as UNAVAILABLE, so a quantified comparison with competitors cannot be made. The listed peers it named (PEP, KO, KHC, GIS, CAG, HRL) are not plant-based dairy businesses in any case. The plant-based rivals (Danone's Alpro/Silk, Califia, Ripple, Blue Diamond) are not US-listed.

Qualitatively, the filing concedes that conventional dairy incumbents may have lower operating costs and higher gross margins. It states that the company holds category leadership 'despite having a higher price point, fewer promotions, limited distribution'. Its FY2020 IFRS gross margin was 30.7%, and its operating margin has been negative in every period. It also warns that consolidating retailers can resist price increases and push private label, and that multinationals can respond by 'reducing prices or increasing promotional activities'.
- P5: There are supply-side squeeze points beyond freight. Barista Edition is the company's best-selling product globally, and the filing says it depends on a single supplier for an enzyme that gives it its characteristics. Oats come from five suppliers whose price terms are undisclosed. The 6-K reports limited material-cost inflation so far, except for rapeseed oil. On the macro side, the global commodity input index is +19.8% YoY and CPI is +5.3% (S4). The food-manufacturing PPI (223.3) and farm-products PPI (201.0) were supplied only as levels, so the industry's output-versus-input price spread cannot be computed.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- Operating Leverage & Margin Trajectory Engine -- DERIVED_METRIC (computed by this engine, not quoted): The structural lever for margin expansion is the production model. In FY2020, 52% of products came from co-packing or full outsourcing, 24% from a hybrid model and 24% from own end-to-end plants. In H1'21 the split moved the wrong way: 53% co-packing, 27% hybrid, 20% end-to-end. Capacity of 350m liters (FY2020) is planned to reach about 600m by end-2021, 1,075m by end-2022 and 1,475m by end-2023. The long-term targets in the 6-K of 16 Aug 2021 are gross margin above 40% and EBITDA margin approaching 20%. Both are company-wide.

On the same consolidated basis:
- Gross margin: the best audited figure is 32.6% (FY2019).
- EBITDA margin: negative in every period reported. FY2019 -11.1% (-22,665/204,047), FY2020 -8.1% (-33,975/421,351), best quarter Q2'20 -1.3% (-1,234/95,309), Q2'21 -29.7% (-43,462/146,151).

On the segment basis (excludes unallocated corporate overhead, includes intersegment sales): EMEA, the region whose Swedish end-to-end plant the company cites as proof of the model, peaked at 15.2% segment EBITDA margin in Q1'20 (9,487/62,343). It was 13.2% in Q2'20, 13.0% in FY2020 and 5.9% in Q2'21 (5,998/101,725).

**It lacked**

- {"data": "Gross and operating margins of the named peers (PEP, KO, KHC, GIS, CAG, HRL), plus segment margins of Danone's plant-based business (Alpro/Silk) and t (UNAVAILABLE)
- {"data": "Company gross margin by production model (end-to-end vs hybrid vs co-packing) and by segment for FY2020 and H1 2021", "question": "Wie werden sich die (MISSING)
- {"data": "YoY change in container freight rates (Drewry WCI Rotterdam-Shanghai, Freightos Baltic Index), YoY change of PPI series WPU01 and PCU311311, and rapes (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

The engine's CRV is UNAVAILABLE. Rebuilt on the per-ADS basis, with entry at $15.63 (USD 9.25B / 591.8M shares) and a stop at the $17 IPO price, the short shows 7.0:1 to Factor 15's $6.1 DCF base and 3.9:1 even to the beta-1.0 value of $10.3, but only 2.6:1 to Factor 11's capacity-check value of about $12.1. That stop lies inside a three-month range of $14.87–$29.00 in a 16.4% float that could be squeezed. With a stop consistent with that volatility, at the $21.94 midpoint, the CRV falls to about 1.4–1.5:1 to the $6–7 targets and below 1:1 to the near-term value zone. Homm's risk-adjusted 3:1 is therefore not robustly met at today's entry next to the post-IPO low. That supports a starter short of at most about 2.5% of NAV, re-assessed after the lock-up and the Q3 print around 2021-11-15. Left open: the borrow cost and option-implied volatility, a measured volatility-based stop, and the portfolio-level CRV distribution, for which no book exists.

**Evidence it rests on**

- P61: The engine's target, stop and CRV all read UNAVAILABLE. Its price feed is on a ×20 basis: USD 312.60 against the USD 9.25B market cap divided by 591,835,216 post-IPO shares, which gives $15.63 per ADS. On the same conversion its 52-week range of 297.40–580.00 becomes $14.87–$29.00 per ADS. The ADS has traded only since 20 May 2021, so this 'year' is the post-IPO path. The filing offers one structural price anchor, the $17.00 IPO price, which sits 8.8% above $15.63. Factor 11 and Factor 16 both named a sustained close above $17 as the short's stop.
- P62: The reward side has to be built from the earlier steps, because the engine resolved no fair value. Factor 15's DCF uses the funded plan (capacity raised to 1,475M liters by end-2023) and management's long-term EBITDA margin of 'approaching 20%'. It gives $6.1 per diluted share in the base case, $10.3 at beta 1.0, $11.1 on generous inputs and about $1.7 on conservative inputs ($1.0B). Factor 11's capacity check gives an EV of about $6.39B; adding about $766.7M of net cash ($524.2M cash plus $322.7M short-term investments, less $7.0M bank debt and $73.2M leases) gives about $7.16B, or about $12.1 per share. Factor 17's cover zone is about $7 (about $4.3B). Measured from $15.63, the reward is 22% to $12.1, 34% to $10.3, 55% to $7 and 61% to $6.1.
- P63: With a stop at the $17 IPO price, the risk is $1.37. The CRV is then 7.0:1 to $6.1, 6.3:1 to $7, 3.9:1 to $10.3 and 2.6:1 to $12.1. That stop, however, sits inside a three-month path in which the ADS reached $29.00, 70.6% above the IPO price.

The tradable float is only the 97,032,400 offered ADSs (about 16.4%). Baillie Gifford indicated interest in up to $500M, about 29.4M ADSs or roughly 30% of that float.

With a stop at the post-IPO midpoint of $21.94 (+40.3%), the CRV falls to 1.5:1 to $6.1, 1.4:1 to $7, 0.85:1 to $10.3 and 0.56:1 to $12.1. Against the $29.00 high (+85.5%) it is 0.71:1. Moving the entry up to $17 with the midpoint stop gives only 2.2:1 to $6.1.
- P4: About 499.2M shares become eligible for sale when the 180-day lock-up expires around 2021-11-15. On the full over-allotment basis that is about 486.6M, about 5.0x the tradable float, and it falls in the same window as the Q3 report. Borrow fee, short interest and option implied volatility all read UNAVAILABLE. Factor 18 measured the correlation with PEP, KO, KHC, GIS, PPC, CAG, HRL and XLP at |r| ≤ 0.18 on about 64 returns, which is statistically zero. Factor 7 put the top-down asymmetry at only about 1.4:1 (downside to upside), supporting the short moderately. This analysis has no actual book.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 6-K filed 2021-08-16, EX-99.1
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Listed option chain for the ADS as of 2021-08-20 (implied volatility and premiums for calls expiring after 2021-11-15), plus a securities-lending quot (UNAVAILABLE)
- {"data": "Daily closing price series for the ADS on a consistent per-ADS basis from 2021-05-20 to 2021-08-20, to compute realised volatility or ATR and set a vo (MISSING)
- {"data": "The actual portfolio holdings with each position's target, stop, size and asset class", "question": "Wie verteilt sich das CRV innerhalb meines Portfo (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Scenario probabilities can be calculated, but only as stated judgements: the engine's payoff-if-right and payoff-if-wrong both read UNAVAILABLE, and 14 of the 20 factors rested on inputs it could not measure. Conservatively, the short's direction holds by the post-lock-up and Q3 reassessment with about 50% probability (S1 + S2). Full convergence to the $6–7 value within 12 months has about 15%, and a rebound or squeeze about 30%. The adverse paths cluster because a faster ramp would bring the revenue beat and the margin inflection together. On those weights the risk-adjusted CRV is about 1.2:1, and 2.5:1 on generous weights, so Homm's 3:1 is not met. At the $17 stop it holds only if fewer than about 26% of winning paths revisit $17 first, which cannot be measured and is implausible given the stock's path. Three things have to happen for the thesis to work: gross margin does not inflect through the 2021–22 ramp, the November lock-up supply is not absorbed, and the ramp is not faster than planned. Still open: the first-passage probability (from daily prices or option volatility), the borrow cost, and own-plant unit economics.

**Evidence it rests on**

- P64: The engine's THESIS_PAYOFF_IF_RIGHT and THESIS_PAYOFF_IF_WRONG both read UNAVAILABLE, so I rebuilt the payoffs on the per-ADS basis. Entry is $15.63 (USD 9.25B / 591,835,216 shares). The horizon runs to the reassessment after the lock-up and Q3 (about 2021-11-15) plus the two quarters after it. The levels come from Factor 15, Factor 11 and Point 21. The probabilities are my own and are set conservatively for a short:
- S1, full convergence to $6.1–7 (mid $6.5): gain +$9.13 (58%), p = 15%.
- S2, partial convergence to $10.3–12.1 (mid $11.2): gain +$4.43 (28%), p = 35%.
- S3, range-bound at $14–17: about 0, p = 20%.
- S4, rebound to the post-IPO range midpoint of $21.94: loss −$6.31 (40%), p = 22%.
- S5, squeeze to the post-IPO high of $29.00: loss −$13.37 (86%), p = 8%.
Probability-weighted gain is $2.92 and probability-weighted loss is $2.46. That gives a risk-adjusted CRV of 1.19:1 and an expected value of +$0.46 (+3.0%) before the unmeasured borrow cost. A generous set (25/40/15/15/5) gives 2.51:1 and an EV of +$2.44 (+15.6%).
- P65: All margins below are consolidated IFRS. Gross margin was 26.4% in Q2 2021 against 32.3% in Q2 2020, and 28.1% in H1 2021 against 32.4% in H1 2020. The end-to-end self-manufactured share of output fell from 24% in FY2020 to 20% in H1 2021. Ogden keeps ramping through Q3–Q4, and the FY outlook assumes only nominal output from Maanshan. The path is not linear: Q1 2021 gross margin was 29.9%, up from 27.7% in Q4 2020.
- P66: FY2021 guidance is revenue above $690M, which requires H2 revenue above $403.8M. That is +67% on H2 2020's $241.8M, and Factor 16 puts it at about +41% production over H1. Q2 already lost $12–14M of sales to COVID and start-up manufacturing delays. The company states that any upside to the outlook can come only from a faster ramp.
- P4: At 30 June 2021 the company held $524.2M of cash and $322.7M of short-term investments ($846.9M in total) against $7.0M of bank debt, and had $418.9M undrawn on its credit facilities. The company says its liquidity is sufficient for at least 12 months. The measured recession probability is 0.6% (shown as 1% in the engine context). Factor 7 found the top-down downside-to-upside ratio for the index at only about 1.4:1.
- P5: A tight stop at the $17.00 IPO price is 8.8% away (a risk of $1.37). The tradable float is about 97.0M ADSs (about 16.4%), Baillie Gifford indicated interest in up to $500M, and the three-month path ran $14.87–$29.00. I assume that S3 touches $17 half the time, and keep the conservative weights. Then 3:1 at the tight stop holds only if fewer than about 26% of the winning S1/S2 paths revisit $17 first. The break-even solves (1−f)×$2.92 = 3×$1.37×(0.40+0.5f), giving f ≈ 25.6%. That is before gap risk and the borrow cost, and the first-passage probability itself cannot be measured from the dossier.

**Sources**

- Quantitative Macro Sub-Cluster Analysis -- DERIVED_METRIC (computed by this engine, not quoted): The engine's THESIS_PAYOFF_IF_RIGHT and THESIS_PAYOFF_IF_WRONG both read UNAVAILABLE, so I rebuilt the payoffs on the per-ADS basis. Entry is $15.63 (USD 9.25B / 591,835,216 shares). The horizon runs to the reassessment after the lock-up and Q3 (about 2021-11-15) plus the two quarters after it. The levels come from Factor 15, Factor 11 and Point 21. The probabilities are my own and are set conservatively for a short:
- S1, full convergence to $6.1–7 (mid $6.5): gain +$9.13 (58%), p = 15%.
- S2, partial convergence to $10.3–12.1 (mid $11.2): gain +$4.43 (28%), p = 35%.
- S3, range-bound at $14–17: about 0, p = 20%.
- S4, rebound to the post-IPO range midpoint of $21.94: loss −$6.31 (40%), p = 22%.
- S5, squeeze to the post-IPO high of $29.00: loss −$13.37 (86%), p = 8%.
Probability-weighted gain is $2.92 and probability-weighted loss is $2.46. That gives a risk-adjusted CRV of 1.19:1 and an expected value of +$0.46 (+3.0%) before the unmeasured borrow cost. A generous set (25/40/15/15/5) gives 2.51:1 and an EV of +$2.44 (+15.6%).
- 6-K filed 2021-08-16, 6-K
- 6-K filed 2021-08-16, EX-99.1

**It lacked**

- {"data": "Daily closing prices for the ADS on a per-ADS basis, 2021-05-20 to 2021-08-20, for realised volatility and the first-passage probability of revisiting (MISSING)
- {"data": "Listed option chain for the ADS as of 2021-08-20 (implied volatility and skew for expiries after 2021-11-15), plus securities-lending borrow fee and s (UNAVAILABLE)
- {"data": "Gross margin on end-to-end self-manufactured volume (Landskrona, Ogden) compared with co-packed volume, from company disclosure or management commenta (MISSING)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

Built from the filing's IFRS statements, which overturns the engine's 'UNAVAILABLE', the Magic Formula fails on both legs, and fails by sign. ROC is -28.5% (about -25% with every add-back) and EY is -1.35% on an EV of $8.48B. On the like-for-like net-earnings basis the company ranks below all six positive-earning peers. The Greenblatt check therefore does not support a long and is consistent with the short, and that result holds even with the 20x distortion in the $312.60 feed price. The screen cannot see the planned end state. Credited with its target margins, the company could pass the quality leg (about 24-33% ROC), but its EY would still be only about 3-3.9%, undiscounted, from 2024 onward. Price, not business quality, is the binding failure, and the 15.3% incremental gross margin shows the trajectory moving away from that end state. Still open: no independent AI and no published analysis was available, the internal checker is circular, and the peers' ROC ranks were not measured.

**Evidence it rests on**

- P67: Greenblatt's return on capital can be built from the filing's own IFRS statements, although the engine reads it UNAVAILABLE. The engine's reason, 'NET_FIXED_ASSETS UNAVAILABLE for this filer', is a gap in its sources: the 30 Jun 2021 balance sheet reports net PP&E of $373.1M. Trailing-twelve-month EBIT (consolidated operating loss) to June 2021 is -$114.2M: Q3'20 -$7.9M, Q4'20 -$29.7M, Q1'21 -$28.5M, Q2'21 -$48.1M. FY2020's -$47.1M minus H1'20's -$9.5M plus H1'21's -$76.6M gives the same total. Capital employed is net working capital plus net PP&E. Net working capital is $27.5M: operating current assets of $197.9M (inventories $57.1M, trade receivables $82.5M, other receivables $31.2M, prepaid $26.9M, tax $0.2M), excluding $524.2M of cash and $322.7M of short-term investments, less $170.4M of non-interest-bearing current liabilities (payables $64.3M, accrued $84.7M, other $20.6M, tax $0.8M). Capital employed is therefore $400.6M and ROC is -28.5%. With the $82.8M right-of-use assets included, ROC is -23.6%. Adding back every TTM IPO cost ($9.3M in H1'21 and $0.7M in FY2020) and share-based pay ($4.5M) gives EBIT of -$99.8M and ROC of about -25%.
- P68: Earnings-yield leg. EV is $8.48B: the dossier's $9.25B market cap, plus $80.3M of interest-bearing debt (bank $7.0M, leases $73.2M), less $846.9M of cash and short-term investments. EY is -$114.2M / $8.48B = -1.35%. The dossier gives peer earnings only on a net-earnings (P/E) basis, so on that same basis: the company's TTM net loss of -$138.8M against $9.25B gives -1.5%. The six peers with a positive trailing P/E yield 3.3% (KO 30.3x) to 7.9% (CAG 12.7x); PPC has no positive P/E. That places the company last. The engine's GREENBLATT_PEER_RANK is UNAVAILABLE (only 4 of 8 inputs), but a negative yield ranks below every positive one, so the gap cannot change the order. Separately, the feed price of $312.60 times 591.8M shares gives $185.0B, 20x the $9.25B market cap. ADSs are 1:1 with ordinary shares, so this is not a ratio effect.
- P69: What the trailing screen cannot see: the planned end state, and the direction margins are moving now. At the company's own target state (2023 capacity of about 1.4-1.475B liters, 20% EBITDA margin), Factor 14's illustrative bridge gives $431M of EBITDA. Less $100-150M of D&A, that is $281-331M of EBIT. On roughly $1.0-1.2B of capital ($373.1M PP&E plus $616-816M of remaining capex, before depreciation), ROC would be about 24-33%, which passes the quality leg. EY would be only about 3.0-3.9%, 2024+ and undiscounted (EV $8.48-9.33B, depending on how much cash has been spent). On the peer comparison's net-earnings basis, Factor 14's $222-262M is 2.4-2.9% of $9.25B, below every positive-P/E peer's trailing 3.3-7.9%; the periods differ, forward undiscounted against trailing. The current trajectory moves away from that end state. Q2'21 against Q2'20, consolidated IFRS, incremental gross margin was ($38.6M - $30.8M) / ($146.2M - $95.3M) = 15.3%, against the 26.4% average and 32.6% for FY2019.
- P4: No independent cross-check is available. The dossier contains no published analyses, no consensus EBIT or EPS (Factor 14 records it as MISSING) and no output from an outside AI. The prospectus-delivery period ran 'through and including June 13, 2021'; syndicate research from the nine joint bookrunners would customarily follow it, and none is in the dossier. The only AI check is this engine's own independent checker, which reads the same data. Where it flagged earlier steps, the errors were of basis, not of direction: Factor 12's 45% share-count rise compared a weighted average with an outstanding count (about 36% like for like); Factor 14's '26.4 cents per extra dollar' is 15.3 cents on an incremental basis; Factor 12's 10% hurdle overlooked the 8% effective rate on the USD tranche. None of these reversed the sign of a conclusion, and the largest one argues against a long.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 6-K filed 2021-08-16, EX-99.1

**It lacked**

- {"data": "Sell-side initiation reports and consensus EBIT/EPS for FY2021-FY2023 on OTLY published after the 13 June 2021 quiet period (Morgan Stanley, J.P. Morg (MISSING)
- {"data": "TTM EBIT, net working capital and net fixed assets at 2021-08-21 for PEP, KO, KHC, GIS, CAG, HRL and PPC, to rank the ROC leg on Greenblatt's own defi (UNAVAILABLE)
- {"data": "Reconciled Nasdaq closing price of the ADS on 2021-08-20, to resolve the $312.60 feed price against the $9.25B market cap (about $15.63 per share)", " (MISSING)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The thesis runs on two horizons. The actionable part is short-horizon, about 3 months: the lock-up expires around 15 Nov 2021 (and can be released earlier at the underwriters' discretion), alongside a Q3 print that tests FY guidance. That fits a tactical, event-driven short with a time stop shortly after mid-November. The structural verdict on own-plant margins, value creation and funding resolves only over 2022-2023, with no dated negative catalyst in between, because liquidity of $846.9M covers the plan until the funding question reopens in 2023. So neither a long nor a multi-year structural short fits a short or medium holding period. Macro neither speeds up nor derails the short window: recession probability is 0.6% and liquidity abundant. Rate normalization under 5.3% CPI is a longer-horizon force that cannot be dated. Still open: the exact Q3 date, the cost of holding the short (borrow and implied volatility are unavailable), the undisclosed covenant thresholds, and Fed timing.

**Evidence it rests on**

- P70: The prospectus is dated 19 May 2021. Its lock-up covers the company, the Selling Shareholders, officers, directors and holders of substantially all shares, and runs '180 days after the date of this prospectus'. That ends on about 15 Nov 2021, 86 days after the 21 Aug 2021 analysis date. The filing says 499,227,805 shares become eligible when it expires. Factor 16 restated this as about 486.7M shares after the full over-allotment, roughly 5x the ~97M-ADS float. Q2 2021 results came out on 16 Aug 2021, 47 days after quarter-end. On that cadence Q3 lands in the same mid-November window. It is the first test of the >$690M FY2021 revenue guidance, which needs H2 production about 41% above H1.
- P71: The structural part of the thesis turns on whether the company's own plants lift margins enough to create value. That can only be settled over 2022-2023. Capacity is planned at about 600M liters by end-2021, 1B by 2022 and 1.4B by 2023 (about 1,475M after the Ogden expansion in the 6-K). Net capex is guided at $350-400M for 2021, $300-400M for 2022 and $100-200M for 2023. The 6-K's targets of >40% gross margin and EBITDA approaching 20% carry no date. The latest data points away from them. The end-to-end share of output fell to 20% in H1 2021 from 24% in FY2020. Gross margin was 26.4% in Q2 2021 against 32.3% in Q2 2020. Factor 12 found pre-tax operating return of about -10.4% on invested capital in FY2020.
- P72: At 30 Jun 2021 the company held $524.2M of cash plus $322.7M of short-term investments, $846.9M in total, against $7.0M of bank debt (6-K). It states its liquidity is sufficient for at least 12 months. Factor 12 put the remaining guided capex at about $616-816M. The SRCF carries tangible-solvency, minimum-EBITDA and liquidity covenants. These are replaced by a net leverage test only when the conversion right is exercised, which is possible from 31 Dec 2023. The covenant thresholds are not disclosed.
- P4: Measured macro: recession probability 0.6% (rounded to about 1% in the measured horizon line), Fed funds 0.10%, CPI 5.3% YoY, M2 +12.2% YoY, 10Y-2Y spread +1.03%, VIX 18.6, Shiller CAPE 37.4x. Factor 5 placed the CAPE/Q-ratio reversion risk on a multi-year horizon starting from the first Fed tightening signal. Factor 12 classed the equity as a long-duration asset, because the company has negative FCF and no dividend.
- P5: 15 Nov 2021 is an outer bound, not a fixed date. The underwriters may release locked shares 'in whole or in part at any time'. BXG Redhawk (39,778,182 shares) is entitled to a concurrent pro-rata release if any holder of 5% or more is released early. Releases for officers or directors must be announced by press release at least two business days before they take effect. The representatives state they have 'no present intent or arrangement' to release.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Confirmed Q3 2021 earnings release date (company IR calendar or 6-K announcement) and the FY2021 report date", "question": "Ist die Investmentthese au (MISSING)
- {"data": "Borrow fee, short interest as % of float and options implied volatility on the ADS as of August 2021", "question": "Passt der Zeitraum zu meiner Portf (UNAVAILABLE)
- {"data": "FOMC taper/tightening path as priced on 2021-08-21 (fed funds futures, Jackson Hole 2021 guidance)", "question": "Passt der Zeitraum zur makroökonomis (MISSING)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

The engine's quadrant reads UNRESOLVED. The filing's figures resolve it as Homm's 'great company, bad long investment', with one qualification. The franchise is great: 53% share in Sweden, 106.5% FY2020 growth, demand ahead of supply. The economics are not yet great: operating return about -10% and gross margin down from 32.3% to 26.4% between Q2 2020 and Q2 2021. Whatever the quality, intrinsic value does not justify a long: Factor 15's base value of about $6.1/ADS against $15.63, and even generous inputs leave no margin of safety. The mirror case also holds: this is not a bad company, so the short is a valuation trade, and a roughly 11-16% float can squeeze it before the ~2021-11-15 lock-up. Left open: short interest and borrow, Baillie Gifford's real allocation, and whether plant-level unit economics can deliver the margin swing that would make the company great on economics as well as brand.

**Evidence it rests on**

- P73: The franchise half of the quality question passes. The company holds 53% of Swedish non-milk dairy-alternative sales and is the top-selling oat brand in the US, UK, Germany and Sweden. Revenue grew 106.5% in FY2020 ($204.0M to $421.4M; the FX share of that growth is not disclosed). In H1 2021 it grew 59.4%, or about 48.6% excluding the disclosed $19.4M FX benefit. Management states that demand has outpaced supply. Starbucks made the brand its exclusive oatmilk on the core US menu in March 2021, and its Starbucks China stores (over 4,700) are exclusive to the brand.
- P74: The economic half of the quality question fails. The engine's ROIC-WACC spread reads UNAVAILABLE. From the filing's IFRS figures, Factor 12 found a pre-tax operating return on year-end invested capital of about -11.0% in FY2019 and -10.4% in FY2020, against a hurdle of at least 10%. Consolidated IFRS gross margin fell from 32.6% (FY2019) to 30.7% (FY2020), and from 32.3% (Q2 2020) to 26.4% (Q2 2021). The H1 2021 operating loss of $76.6M already exceeds the full FY2020 loss of $47.1M. The filing says incumbent dairy rivals 'may also have lower operational costs and higher gross margins'.
- P75: Leaving quality aside, intrinsic value does not justify a long at the price. The market cap is $9.25B: on 591.8M shares that is $15.63 per ADS, 8% below the $17.00 IPO price. The engine's USD 312.60 is on a ×20 unit basis, and its PRICE_VS_VALUATION reads UNAVAILABLE. Factor 15's DCF uses the company's own funded plan: capacity of 1.4B liters by 2023, now 1,475M after the Ogden expansion, at $1.379 per liter, which caps revenue at about $2.03B. It grants the ~20% EBITDA target from 2024. The result is about $3.7B of equity ($6.1/share). A beta of 1.0 gives $10.3 and generous inputs give $11.1. The July 2020 private round priced the company at $4.27/share, 3.9x sales, against 17.5x now.
- P4: The mirror quadrant reverses. This is not a bad company, so a short premised on business failure would be a bad short, and the stock's float makes even a valuation short dangerous before the lock-up ends. The IPO put 97,032,400 ADSs in public hands (84,376,000 plus the 12,656,400 over-allotment), 16.4% of 591.8M shares. Baillie Gifford indicated interest in up to $500M at $17.00, about 29.4M ADSs or 30% of that float. If it was allocated in full and holds long term, about 67.6M ADSs (11.4% of shares, about $1.06B at $15.63) actually trade. Shares from the $135M concurrent private placements are locked up for 180 days. Short interest and borrow cost read UNAVAILABLE. The company holds $846.9M of liquidity, so no solvency catalyst exists.

**Sources**

- 424B4 filed 2021-05-21, Item 1: Business
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Short interest as % of float, borrow fee and options implied volatility for OTLY on 2021-08-20", "question": "Bezieht sich die Analyse auf ein ... sch (UNAVAILABLE)
- {"data": "Baillie Gifford's actual IPO allocation in OTLY ADSs (Schedule 13G or 13F after the 2021-05-24 settlement)", "question": "schlechte Long-Investition o (MISSING)
- {"data": "Plant-level gross margin or cost per liter, Landskrona end-to-end against the co-packed and hybrid models, plus Ogden and Singapore utilisation in Q3/ (MISSING)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

The price already reflects the first margin disappointment: the stock sits about 46% below its post-IPO high, below the $17 IPO price, at 17.5x trailing sales. It also prices the bull case beyond the funded plan. Even undiscounted, and at the peer multiple and management's 20% EBITDA target, today's ~$8.48B EV needs about 1,960M liters sold, about 33% above the funded 1,475M-liter footprint. That is on top of a ~50-point margin swing from Q2's −29.7% EBITDA margin. The near-term bar is the >$690M FY2021 guide, which needs H2 revenue 41% above H1, so Q3 liters (about 138M per quarter needed) are the test. A thin and possibly Baillie Gifford-concentrated float of roughly 11–16% means news in either direction can move the stock sharply until the ~2021-11-15 lock-up. Left open: whether the street sits above or below the guide (consensus is not in the dossier), and the cost and crowding of the short (implied volatility, short interest and borrow fee all read UNAVAILABLE).

**Evidence it rests on**

- P76: The engine's PRICED_IN_GROWTH reads UNAVAILABLE, so I worked backwards from the filings. Enterprise value is about $8.48B. That is the $9.25B market cap, less $524.2M of cash and $322.7M of short-term investments, plus $7.0M of credit-institution debt and $73.2M of leases (balance sheet at 30 June 2021, as in Factor 11).

Step 1: required EBITDA. At the peer median EV/EBITDA of 14.83x, today's EV needs about $572M of EBITDA.
Step 2: required revenue. At management's long-term target of 'EBITDA margin approaching 20%', that is about $2.86B of revenue.
Step 3: what the funded plan delivers. The 6-K caps funded capacity at 1,475M liters by end-2023. At H1 2021 realization of $1.46 per liter ($286.2M revenue / 196M liters produced, FX-inclusive), that footprint yields about $2.15B. At 20% margin and 14.83x it supports an EV of about $6.4B.
Step 4: the gap. Even undiscounted, and as if the 2023 footprint were already mature today, the price implies about 1,960M liters sold. That is about 33% more than the funded footprint.

On top of that, the margin would have to swing about 50 points. Q2 2021 EBITDA was −29.7% of revenue; the 6-K labels EBITDA itself a non-IFRS measure. Factor 15 discounted the same gap and arrived at about $5.5B of revenue by 2030 (about a 29% CAGR).

Bases differ: the peer multiple prices mature US-GAAP packaged-food cash generators, and the company figures are IFRS in USD.
- P77: The near-term expectation embedded in the price is management's own FY2021 guide of more than $690M. The market cap is 13.4x that figure, against 17.5x TTM revenue of $528.0M.

Meeting it requires H2 2021 revenue of at least $403.8M:
- 41% above H1 2021's $286.2M;
- 67% above H2 2020's $241.8M (Q3 2020 $114.7M + Q4 2020 $127.1M).
For comparison, H1 2021 grew 59.4%, of which about $19.4M was FX benefit.

At H1 realization of $1.46 per liter, H2 needs about 277M liters, against 196M in H1. That is an average of about 138M liters a quarter, about 30% above Q2's 106M. Q2 already lost an estimated $12–14M of sales to COVID-19 and start-up manufacturing delays.

The company says any upside depends only on ramping production faster than planned. Sell-side consensus is not in the dossier, and the engine's quarterly momentum series reads UNAVAILABLE. Whether the street sits above or below the guide therefore cannot be established.
- P78: Much of the margin-disappointment short thesis is already in the price.

Price level:
- On a per-ADS basis ($9.25B / 591,835,216 shares), the stock trades at about $15.63, 8% below the $17.00 IPO price.
- The engine's ×20 feed range ($297.40–$580.00) converts to about $14.87–$29.00 per ADS. The stock is therefore about 46% below its post-IPO high and about 5% above its low.

Multiple: Factor 11 found that trailing P/S has compressed from about 32.5x at the high to 17.5x, against 19.1x at the IPO.

Timing: The Q2 6-K showing 26.4% gross margin (32.3% a year earlier) and −$31.9M Adjusted EBITDA was published on 2021-08-16, five days before the analysis date. The S.D.N.Y. class actions were filed in July and August 2021, so before that release. That shows the de-rating was already underway before the margin print.
- P4: Homm's third question asks whether news can already move the stock to extremes. It can, in both directions.

Range: in about three months of trading, the high ($29.00 per ADS) sat 95% above the low ($14.87).

Float: the IPO put 97,032,400 ADSs into the market, including the full over-allotment. That is 16.4% of 591,835,216 shares.

Baillie Gifford: it indicated an interest in up to $500M at $17, about 29.4M ADSs, or 30% of the IPO float. The filing warns that if it holds long term, the available public float shrinks. The actual allocation is not disclosed. If the full amount was allotted and held, the effective free float would be about 67.6M ADSs: about 11.4% of shares, or about $1.06B at $15.63.

Also locked up for 180 days: the $135M of concurrent private placements to Luxor, Santo Domingo and K2.

Implied volatility, short interest and borrow cost all read UNAVAILABLE.

**Sources**

- 6-K filed 2021-08-16, EX-99.1
- 6-K filed 2021-08-16, 6-K

**It lacked**

- {"data": "Sell-side consensus estimates for OTLY as of 2021-08-20 (FY2021 and FY2022 revenue, gross margin and EBITDA; e.g. I/B/E/S or Refinitiv mean and disper (MISSING)
- {"data": "Options implied volatility, short interest as a percentage of float, and borrow fee for OTLY as of 2021-08-20", "question": "Für sehr teuer (günstig)  (UNAVAILABLE)
- {"data": "Daily per-ADS closing prices for OTLY from 2021-05-20 to 2021-08-20 on a basis consistent with the 591.8M share count, including the move on and after (MISSING)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The audit finds four distortions that inflate conviction in the short. None of them reverses its direction:
- Industry and size bias: today's EV is ~19.7x the funded plan's target EBITDA, not the 14.83x peer multiple that makes the stock look 33% over-priced.
- Recency: the thesis extrapolates Q2's 26.4% gross margin, although the company reports ~$12-14M of temporarily lost Q2 sales and record June-July production.
- Lock-up anchoring: the 5x-float headline is the maximum, and ~2.2x is the realistic non-Nativus supply.
- Currency: a ±10-12% USD translation effect could falsely confirm or falsely refute the thesis.
The short survives falsification only as a bet that the ~50-point EBITDA margin swing will not materialise, not as a peer-relative overvaluation call. That justifies at most a ≤2.5% NAV defined-risk starter, exited or reassessed on Q3 liters and gross margin around mid-November. Three things stay open: how crowded the short is (short interest, borrow and IV are unavailable), what Q3 production actually was, and the valuation level a plant-based peer multiple would give.

**Evidence it rests on**

- P79: Industry and size bias in the valuation verdict. The engine classified the company as Consumer Defensive / Packaged Foods and benchmarked it against PEP, KO, KHC, GIS, CAG and HRL: mature cash generators that are mostly many times its USD 9.25B market cap, which has only a 16.4% float. The peer median is 23.7x P/E. Point 26 used the peer EV/EBITDA of 14.83x and concluded that today's ~$8.48B EV needs ~1,960M liters, 33% more than the funded 1,475M. The same funded footprint gives ~$2.15B of revenue at H1 2021's $1.46 per liter, or ~$431M of EBITDA at management's 20% target. On that EBITDA, today's EV is 19.7x, the same ~20x Factor 17 found. Factor 15's DCF holds revenue at the 2024 cap and then grows it at 4%, and found that today's price needs ~$5.5B of revenue by 2030, a ~29% CAGR. FX-neutral growth is currently 42.6% (Q2) and 48.6% (H1). No listed plant-based peer is in the dossier.
- P80: Counter-case and recency check. Item 1A says capacity, not demand, is the binding constraint. The 6-K says Q2 sales lost ~$12-14M to COVID and start-up delays, which puts Q2 revenue at ~$158-160M without the delays (+66-68% YoY instead of +53.3%). Its headline reports June and July 2021 as the company's highest consecutive production months. Funded capacity rises from 350M liters (FY2020) to ~600M (end-2021) and 1,075M (end-2022), which the company calls a >200% output increase. Gross margin has not moved in one direction: 27.7% in Q4 2020, 29.9% in Q1 2021, 26.4% in Q2 2021. The company names logistics, container rates, mix, co-packing (53% of H1 volume) and minor FX as the causes, all of which belong to the ramp phase. $846.9M of liquidity leaves no funding catalyst before 2023.
- P81: Currency bias. The statements are presented in USD, but the operating exposure is to SEK, EUR, GBP and CNY. FX added ~$10.2M to Q2 revenue, 10.7pp of the 53.3% growth (FX-neutral 42.6%), and ~$19.4M to H1, 10.8pp of 59.4% (FX-neutral 48.6%). Revenue per liter is $1.46 including FX at H1 2021 rates, against an FX-adjusted $1.28 in Q2 2021 and $1.29 in Q2 2020. The gross margin decline included a 'minor negative effect from foreign exchange'. Separately, the engine's price feed ($312.60, range $297.40-580.00) is 20x the per-ADS basis implied by the $9.25B market cap ($15.63, range $14.87-29.00).
- P4: Anchoring on the lock-up supply. Factors 16, 18 and Point 26 headline 'about 487M shares, about 5x the 97M-ADS float' released around 2021-11-15. Of the 486,670,021 locked shares, 271,389,240 (55.8%) sit with Nativus, the China Resources and Verlinvest JV. Excluding Nativus, ~215.3M remain, 2.2x the float, spread across a fund (BXG Redhawk 39.8M), the founders' vehicle (Öste Ventures 25.8M, partly pledged) and foundations (Östersjöstiftelsen 16.2M, Industrifonden 10.0M). China Resources' Hong Kong listing right lapses below 15% voting power. Board appointment rights step down at the 15%, 10% and 5% thresholds. Nativus did sell 15.6M shares in the base deal and more in the over-allotment, and it also received 5.56M shares from converting the bridge loan at $17.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 6-K filed 2021-08-16, EX-99.1
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Short interest as % of float, borrow fee and options implied volatility for OTLY ADS as of 2021-08-20, plus Baillie Gifford's 13F/13G position", "ques (UNAVAILABLE)
- {"data": "Q3 2021 liters produced and consolidated IFRS gross margin, or any company statement of July-August 2021 production volumes behind the 'record June an (MISSING)
- {"data": "Market cap, EV and EV/Sales on 2021-08-20 for a listed plant-based growth peer (e.g. Beyond Meat), to replace the packaged-food 14.83x EV/EBITDA bench (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

The evidence shows that a short here would earn alpha in kind, not index-tracking return. The stock has no measurable co-movement with XLP or its peers (|r| ≤ 0.18 on about 64 returns). It also has two stock-specific drivers: a lock-up release of about 5 times the float around 2021-11-15, and gross margin down to 26.4% against a valuation of about 17.5 times sales. The evidence does not support Homm's 'lower volatility' condition. The post-IPO range implies roughly 4 times the index's volatility, the float is 16.4% with up to about 30% of it in one holder, losses on a borrowed short are unbounded, and currency translation and possible guidance beats add variance unrelated to the thesis. Whether the alpha is highly probable stays open: the engine has no target price, beta or implied volatility, so the excess return and the return per unit of risk cannot be measured. The answer to Homm's question is that alpha is possible but not at lower volatility, and that calls for a small, defined-risk position rather than a core short.

**Evidence it rests on**

- P82: The stock does not move with the market or its peers. Over the roughly 64 daily returns since the ADSs listed on 20 May 2021, its correlation with XLP is -0.12 and with the seven measured peers runs from -0.18 (PEP) to +0.18 (KHC). Factor 18 found every one of these below the significance bar of about 0.245 for that sample. The engine reports NO_REAL_BETA. The feed's -0.38 asset beta comes from about 65 sessions in a calm market (VIX 18.6), during which the stock fell 46.1% from its high. Factor 7 judged that beta an artefact.
- P83: The whole quoted 52-week range, 297.40 to 580.00, falls after the IPO, and the current 312.60 is 46.1% below the high. On my computation the high-to-low log range is ln(580.00/297.40) = 0.668, covering about 66 sessions (about 0.26 years). An asset with the index's 18.6% implied volatility would have an expected range of about 1.6 × 18.6% × √0.26 ≈ 15% over that span. The observed range is about 4.4 times that. The float is thin. Only the 97,032,400 offered ADSs (about 16.4% of shares) trade freely. Baillie Gifford indicated interest of up to $500M, about 29.4M ADSs at $17.00, or roughly 30% of that float.
- P84: The filing gives a stock-specific reason for the price to diverge from the index: 499,227,805 shares become eligible for sale when the lock-ups expire, more than 180 days after 19 May 2021, so around 2021-11-15. Factor 18 restated this on the same basis as the tradable float as about 486.6M shares, about 5.0 times the float. Factor 3 put the pre-IPO entry at about $4.27-4.77 per share, against the $17.00 IPO price and the implied price of about $15.63 today. The representatives may release locked shares early, and BXG Redhawk is entitled to a pro-rata release alongside any 5% holder released early.
- P4: The second stock-specific driver cuts both ways. The 6-K of 2021-08-16 reports Q2 2021 revenue up 53.3% to $146.2M and FY2021 guidance above $690M. On the same consolidated IFRS basis, gross margin fell to 26.4% from 32.3%, and Adjusted EBITDA was -$31.9M against -$1.2M. About $10.2M of the $50.8M revenue increase, roughly 20%, came from currency translation. The prospectus admits price increases may not cover costs. Factor 11 put the stock at about 17.5 times trailing sales.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "Daily total returns of the OTLY ADS from 2021-05-20 to 2021-08-20 against the S&P 500, for realized volatility, a regression beta and a downside beta" (UNAVAILABLE)
- {"data": "Listed option chain for the ADSs as of 2021-08-20: implied volatility and premiums for puts and put spreads expiring after 2021-11-15, plus the securi (UNAVAILABLE)
- {"data": "A resolved 12-month target price or consensus estimate for OTLY at 2021-08-21, giving the engine's EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKE (UNAVAILABLE)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

There is no legal information edge here. This was a heavily marketed $1.43bn IPO with 23 underwriters and informed anchor and pre-IPO buyers (Baillie Gifford up to $500M; Luxor, Santo Domingo and K2). Under the foreign-issuer exemptions from Reg FD and Section 16, and with nominees of the controlling holders on the board under contractually protected information rights, the information advantage sits with insiders, not with outsiders. The company's voluntary quarterly 6-Ks keep the public baseline reasonably accessible. Every finding this analysis produced comes from management's own filings and can be recomputed by any reader: flat ex-FX revenue per liter, the falling self-manufactured share, the lock-up overhang, and a small unreconciled inconsistency in the oat-supplier map. No Competitive Verification with suppliers, co-packers, customers, employees or unions was done, so any position should carry no conviction premium and stay small. Left open: whether consensus has already priced these points, because analyst coverage, consensus and short interest are absent from the dossier, and whether channel checks would produce a genuine edge.

**Evidence it rests on**

- P85: The information field is crowded. The base offering raised $1,434,392,000 through 23 underwriters. Nine were joint book-runners: Morgan Stanley, J.P. Morgan, Credit Suisse, Barclays, Jefferies, BNP Paribas, BofA, Piper Sandler and RBC. Baillie Gifford indicated up to $500M, about 35% of the base offering. Three existing holders bought $135.0M in concurrent private placements, about 7.94M ADSs at $17: Luxor $87.0M, Santo Domingo Group $31.0M and K2 $17.0M. Blackstone (BXG Redhawk) holds 6.7% after the offering. Market cap at the date is $9.25B. The dossier holds no analyst count, no consensus estimates and no short-interest figure (UNAVAILABLE).
- P86: Information is accessible, but the best of it is not available to everyone. As a foreign private issuer the company is exempt from Regulation FD, and also from Section 16, as Factor 19 found. Its board includes affiliates of the controlling holder. China Resources and Verlinvest nominated 8 of the 13 directors, and Blackstone nominated a ninth. The Additional Listing Agreement defines a material adverse effect to include any 'restriction on the ability of any director appointed or nominated by China Resources to receive information otherwise available to our other directors, or share such information with China Resources or its affiliates'. Against this, the company voluntarily filed a full Q2 IFRS interim report with MD&A and a press release on 16 Aug 2021, 47 days after quarter end, and holds earnings calls.
- P87: The filing names every party Homm's Competitive Verification would question:
- five oat suppliers, by country;
- one enzyme supplier for the best-selling Barista Edition;
- unnamed co-packers, which produced 53% of H1 2021 output (6-K);
- named customers: Starbucks, Walmart, Target, Kroger, Whole Foods, Tesco and ICA;
- 1,478 employees at 30 June 2021, up from 568 a year earlier;
- union relationships.
This analysis contacted none of them. The only third-party demand evidence is Nielsen/IRI data selected by the company and a Consumer Insights survey the company commissioned. The company says its internal research 'has not been verified by any independent source'.
- P4: The prospectus describes the oat supply chain differently in two places. Item 1A says oats come from 'farmers in Sweden, Canada, the Baltic states Malaysia, and Finland through millers in Sweden, Denmark, the United States and Belgium'. The Business section says the five suppliers are 'one supplier in Belgium, one in Malaysia, two in Sweden and one in the United States'. Denmark appears only in the first account and a Malaysian supplier only in the second. The Malaysian agreement began 1 January 2021, and the second Swedish supplier started production on 3 February 2021. The filing does not reconcile the two accounts or say which millers supply the new Singapore (opened July 2021) and Maanshan plants.
- P5: The sharpest findings of this analysis are arithmetic on public documents. Q2 revenue per produced liter was $95.3M/74M = $1.29 in 2020 and ($146.2M − $10.2M FX)/106M = $1.28 in 2021, so flat ex-FX; produced liters stand in for sold liters. The self-manufactured share fell from 24% (FY2020) to 20% (H1 2021). About 487M locked-up shares compare with a float of about 97M ADSs. None of it required non-public data. This engine's own price feed ($312.60) is on a different basis from the $9.25B market cap ($15.63 per share across 591.8M shares), as Factor 15 found. The market's data is therefore cleaner than this engine's.

**Sources**

- 424B4 filed 2021-05-21, Filing text
- 424B4 filed 2021-05-21, Item 1A: Risk Factors

**It lacked**

- {"data": "Sell-side coverage list and consensus estimates as of 2021-08-21: number of covering analysts, initiation dates, and consensus FY2021/FY2022 revenue,  (MISSING)
- {"data": "Short interest as % of float, borrow fee, and 13F/13G institutional ownership changes for the ADSs, June-August 2021", "question": "Werden diese Infor (UNAVAILABLE)
- {"data": "Competitive-verification channel checks: interviews with the co-packers, the five oat millers (incl. the Malaysian supplier serving Asia), the Barista (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

The short fits the portfolio only as a small satellite, at no more than about 2.5% of NAV and below Homm's 5% core floor. Its beta cannot be measured and its correlations with staples peers and XLP are statistically zero, so it should be booked as gross idiosyncratic risk, in the growth/duration and FX buckets, and not counted toward the portfolio's macro short ratio. Because a short grows when it goes wrong, a 2.5% position would drift to about 4.7% of NAV if the stock returned to its post-IPO high. That requires a written trim rule. It also argues for staging the position around the lock-up expiry (about 2021-11-15, roughly 486.6M shares, about 5x the float), when borrow and a usable return history become available. This step leaves open the actual book, the stock's beta, volatility and FX beta, the cost of borrow and options, and its stress correlation with other China-linked names, so whether it diversifies or concentrates a real portfolio can be inferred but not measured.

**Evidence it rests on**

- P88: The engine has no point-in-time beta for this ticker (PORTFOLIO_BETA_CONTRIBUTION and MARKET_CRASH_CORRELATION both read UNAVAILABLE). The market feed's -0.38 'asset beta' rests on about 65 sessions since the ADSs listed on 2021-05-20, a window in which the stock de-rated while the index rose. Factor 7 set that figure aside as an artefact. Factor 18 measured the stock's correlations with the packaged-food peers and XLP at -0.18 to +0.18: PEP -0.18, KO -0.08, KHC +0.18, GIS +0.05, PPC -0.02, CAG +0.14, HRL -0.10, XLP -0.12. On about 64 daily returns, a coefficient must exceed roughly 0.245 to be significant at 5%. None of the 50 cross-sector names reached 0.6. The macro backdrop for the book's overall short ratio: VIX 18.6, recession probability 0.6%, Fed funds 0.10%, M2 +12.2%, against a CAPE of 37.4x. Factor 7's probability-weighted index move is only about -2.25%.
- P89: Factor 18 capped the short at no more than about 2.5% of NAV, and Factor 17 at half normal size before the lock-up. Homm's own rule is that core positions hold at least 5% and lower-conviction positions clearly less. The quoted post-IPO range is USD 297.40-580.00 against USD 312.60 today. That price does not reconcile with the USD 9.25B market cap (about $15.63 per share), so only ratios are used. My computation: a move back to the high is +85.5% (580/312.6 = 1.855). A 2.5% short then grows to 4.64% of starting NAV and loses about 2.14% of NAV, so it is about 4.74% of the reduced NAV. The tradable float is only 97,032,400 ADSs (about 16.4%). Baillie Gifford indicated up to $500M, about 29.4M ADSs at $17, or about 30% of that float.
- P90: The 424B4 makes 499,227,805 shares eligible for sale when the 180-day lock-up from 2021-05-19 expires, around 2021-11-15. Factor 18 restated this on the same basis as the tradable float (net of the 12,656,400-ADS over-allotment): about 486.6M shares, roughly 5.0x the 97.0M ADSs trading today. Factor 16 places the Q3 report in the same mid-November window, though the exact date is open. Factor 18 also found that at least 126 post-IPO sessions are needed before a beta or correlation can be re-estimated with any reliability, which is roughly the same date.
- P4: The ADS is quoted in USD, but the company earns mainly in SEK, EUR and GBP, with a growing share in CNY. The 6-K of 2021-08-16 puts the FX benefit to Q2 2021 revenue at about $10.2M, which is about 20% of the $50.8M increase (my computation), and at about $19.4M in H1. Factors 4 and 7 found the company's exposure to yields and to growth/reopening running opposite in sign to XLP's (XLP +0.088 to the 10Y yield), with foodservice at 33.2% of Q2 2021 revenue. Those two steps classify it as a long-duration growth/ESG asset sitting inside a defensive sector label. These are relationships derived from how the business works, not measured stock betas.
- P5: Nativus holds about 47.5% after the offering, or about 45.9% with the over-allotment exercised. It is wholly owned by China Resources Verlinvest Health Investment Ltd. On the China Resources side, the ultimate investors are SASAC (90.0222%) and NCSSF (9.9778%) of China Resources Company Limited. Under the Additional Listing Agreement, a 'material adverse effect' arising from that state-linked ownership includes '(iii) suspension of trading of our shares'. Such an effect lets China Resources request a Hong Kong listing. The company states it is not aware of any law or policy likely to cause one. The engine did not measure the stock's correlation with other US-listed China-linked names.

**Sources**

- 424B4 filed 2021-05-21, Item 1A: Risk Factors
- 424B4 filed 2021-05-21, Filing text

**It lacked**

- {"data": "The actual portfolio: current holdings with weights, net and gross short ratio, the target number of positions, and the factor tags of existing positi (MISSING)
- {"data": "Daily return series of the ADS since 2021-05-20, regressed on the S&P 500, the Russell 1000 Growth index and EURUSD/SEKUSD, giving beta, realized vola (UNAVAILABLE)
- {"data": "ADS option implied volatility for expiries after 2021-11-15, plus securities-lending borrow fee, utilisation and FINRA short interest as % of float (A (UNAVAILABLE)
