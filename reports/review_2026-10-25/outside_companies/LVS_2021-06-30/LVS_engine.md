# ENGINE -- Las Vegas Sands Corp. (LVS:XNYS), as of 2021-06-30

*The engine's analysis, from its run's own record (`reports/phase4_outside/LVS_2021-06-30/report_data.json`), laid out step by step in the layout of the case reports (a company outside the six cases: there is no Homm report to set it beside): Homm's question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4_outside/LVS_2021-06-30/`, commit c902c55, COMPLETE, 179 min |
| Model calls | 92 (from the step cache: 0) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype COMMODITY_CYCLICAL; long candidate: True |
| Price, target, stop, CRV | USD 52.69; target None (UNAVAILABLE); stop None; CRV None |
| Dominant catalyst (engine's hypothesis) | The next quarterly report covering the period to 2021-06-30 (usually released about 4-6 weeks after quarter-end, so late July to mid-August 2021). This is the first print that can show the operating margin narrowing from the -46.7% baseline and the cash burn shrinking from the -USD 2.642bn FCF figur |
| Kill factor (engine's hypothesis) | Closures, capacity caps or border and quarantine rules are reimposed in the company's core markets. Partial reopenings were reversed repeatedly through 2020-21, as was publicly visible by 2021-06-30. If that happens, the operating margin stays near or below -46.7% for two consecutive quarterly print |
| The independent check on Factors 1-20 | {'RESOLVED': 6, 'FLAGGED': 13, 'PASSED': 1} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The US macro evidence describes Homm's early phase rather than the measured stagflation label. GDP growth of 6.4%, unemployment falling from 6.7% to 5.8%, easing credit, a steepening curve and loose policy all point that way; CPI at 4.9% is the only late-phase feature, and equity valuations (CAPE 36.5x) are already at their limit. For Resorts & Casinos the wind is split: US-domestic operators have a reopening tailwind that capital flows already reflect (GENZ +49.6%), while Macao and Singapore face a policy-driven headwind that is easing but far from lifted. The largest Macao operator's Macao adjusted property EBITDA recovered sequentially from -$312M in Q2 2020 to $47M in Q4 2020 and $100M in Q1 2021, against $811M in Q4 2019. Year-on-year Q1 2021 mainland-China visitation to Macao was still -31.8%, measured against a base that included a casino closure, and total Singapore visitation was -97.4%; these two figures are on different bases and are not directly comparable. For this company the Asian wind drives operating earnings after the pending Las Vegas sale, but the US wind still matters on the downside through support payments of up to $250M a year through 2023 and the $1.2B seller loan. Left open: the timing of Asian border reopening, Q2 2021 Macao GGR, regional unemployment and aggregate profit margins, the 2022 Macao concession terms, and whether persistent inflation pulls the US into a late phase before Asian demand returns.

**Evidence it rests on**

- P1: The engine labels the phase STAGFLATION. That label rests on one input: CPI YoY at +4.9%. The growth half of the same dossier is not stagnant. Real GDP growth printed 6.4%; the dossier tags it YoY, but it cannot be confirmed here whether that is year-on-year or an annualized quarterly rate. Over 6 months, US unemployment fell from 6.7% to 5.8%, new orders rose from 71,619 to 75,195, UMCSENT rose from 80.7 to 85.5 and the 10y-2y spread widened from 1.0pp to 1.2pp. The real-time recession probability is 0.9%. Policy is maximally loose: Fed funds at 0.06% and M2 at +13.8% YoY. Credit is easing. Banks were net easing C&I standards at -15.1% in the 2021-04 survey, after net tightening of +5.5% in 2021-01. The Baa-Treasury spread was 1.87pp against 2.94pp a year earlier, and the NFCI stood at -0.72. Inventories are normal at +1.3% YoY. The regime path ran CRISIS (6m ago), then EXPANSION (3m ago), then STAGFLATION now. Market valuation stands at CAPE 36.5x and S&P trailing P/E 32.5x, with VIX at 15.8.
- P2: Macao is the world's largest gaming market, and its 2020 gross gaming revenue fell 79.3%. By the latest filed data a sequential recovery had begun, from a very low level. The largest Macao operator's own Macao adjusted property EBITDA was:
- Q2 2020: -$312M
- Q3 2020: -$233M
- Q4 2020: +$47M
- Q1 2021: +$100M
On the same basis it was $811M in Q4 2019. The proxy states that visitation to its Macao and Singapore properties 'began to recover' as restrictions eased. Year-on-year Q1 2021 figures cannot show this trend. Mainland-China visitation to Macao fell 31.8% and Macao GGR fell 22.5% against Q1 2020, but that base quarter already included the casino suspension of 5-20 February 2020 (Q1 2020 Macao adjusted property EBITDA was $67M). Hong Kong-Macao ferry service remains suspended. Quarantine-free entry is limited to mainland visitors who hold a negative test and a green health code.
- P3: The industry wind is split by geography.
- US: Nevada set a goal of 100% capacity by 1 June 2021, and the Resorts & Casinos industry ETF (GENZ) returned +49.6% over one year. Las Vegas Operating Properties still posted Q1 2021 adjusted property EBITDA of -$47M against +$88M in Q1 2020, with no MICE events.
- Singapore: total visitation fell 97.4% in Q1 2021 against Q1 2020. Marina Bay Sands' adjusted property EBITDA fell to $144M from $282M on the same basis.
- Earnings: five of seven large US industry peers (MGM, CZR, WYNN, RRR, HGV) had no positive trailing P/E at the date, so industry earnings are still at a trough.
- Price: Las Vegas Sands trades at $52.69, about 21% below its 52-week high of $66.77. Its own 1Y return is not in the dossier, so it cannot be compared directly with GENZ.
- Retained Las Vegas exposure: once the sale closes, the company keeps Las Vegas risk in two forms. It may owe monthly support payments through 2023, capped at $250M a year, if the Las Vegas operations miss EBITDAR benchmarks of $286M for 2021 and $500M for 2022 and 2023. It also lends the buyer $1.2B in seller financing at 1.50% through 2023, with a payment-in-kind option. The Q1 2021 Las Vegas figure (-$47M) is adjusted property EBITDA, not the agreement's EBITDAR, so the expected shortfall cannot be computed from the dossier.
- P4: CPI YoY is +4.9% and the global commodity input index is +19.0% YoY. The industry is in a heavy build cycle. The Londoner Macao conversion plus the Grand Suites cost about $2.2bn. The Marina Bay Sands expansion has a total project cost of SGD 4.5bn, and its construction cost estimate and schedule were due by 30 June 2021, the analysis date. Margins sit at the trough: consolidated GAAP operating margin was -46.7% in FY2020 against a 10Y median of 24.5%, both on a consolidated GAAP basis. The filing names fixed property costs, construction labor and supply-chain delays as limits on mitigation.
- P5: All six Macao gaming concessions and subconcessions are authorized only through 26 June 2022, about 12 months after the analysis date. Without an extension, casinos and gaming equipment revert to the Macao government without compensation. The credit cycle meanwhile is loose: Baa spread 1.87pp, NFCI -0.72, net easing of C&I standards at -15.1%. The industry has used that access. SCL issued $1.50bn of senior notes in June 2020. Lenders waived leverage and interest-coverage covenants through 1 January 2022 (SCL) and 31 December 2021 (MBS and LVSC).

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The engine labels the phase STAGFLATION. That label rests on one input: CPI YoY at +4.9%. The growth half of the same dossier is not stagnant. Real GDP growth printed 6.4%; the dossier tags it YoY, but it cannot be confirmed here whether that is year-on-year or an annualized quarterly rate. Over 6 months, US unemployment fell from 6.7% to 5.8%, new orders rose from 71,619 to 75,195, UMCSENT rose from 80.7 to 85.5 and the 10y-2y spread widened from 1.0pp to 1.2pp. The real-time recession probability is 0.9%. Policy is maximally loose: Fed funds at 0.06% and M2 at +13.8% YoY. Credit is easing. Banks were net easing C&I standards at -15.1% in the 2021-04 survey, after net tightening of +5.5% in 2021-01. The Baa-Treasury spread was 1.87pp against 2.94pp a year earlier, and the NFCI stood at -0.72. Inventories are normal at +1.3% YoY. The regime path ran CRISIS (6m ago), then EXPANSION (3m ago), then STAGFLATION now. Market valuation stands at CAPE 36.5x and S&P trailing P/E 32.5x, with VIX at 15.8.
- 10-K filed 2021-02-05, Item 1: Business
- 10-Q filed 2021-04-23, 10-Q

**It lacked**

- {"data": "Macao DICJ monthly gross gaming revenue and DSEC monthly visitor arrivals, April-June 2021", "question": "Bietet das aktuelle Marktumfeld Rückenwind o (MISSING)
- {"data": "Regional labour and growth series: Macao (DSEC) and Singapore (MOM) unemployment rates and China real GDP / retail sales, Q1-Q2 2021", "question": "Wi (MISSING)
- {"data": "Aggregate corporate profit margins: BEA corporate profits after tax as % of GDP, or S&P 500 operating margin, through Q1 2021", "question": "Wie entwi (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: RESOLVED

**Conclusion**

What the evidence establishes:
- **Market:** the company's relevant market is Asian destination gaming, not the US. Macao is the world's largest gaming market, with GGR of about $36.6B in 2019 and $7.57B in 2020.
- **Phase:** pre-COVID occupancy of 91.3-99.8% across the Macao resorts, and 97.6% at Marina Bay Sands, shows a structurally undersupplied growth market behind concession and license caps. It is temporarily in demand < supply because of border closures, not saturation.
- **US proxy:** the decelerating US population driver (+0.41% vs 0.80% five years ago) is the wrong demographic for the core business. After the sale, Las Vegas leaves the operating end market, but its demand still reaches the company through 2023 via capped Support Payments of up to $250M a year and the $1.2B seller loan.
- **Demand drivers:** Chinese urbanization, middle-class income and outbound travel.
- **Mass vs VIP:** the mass segment, at about four times VIP margin with a 30% SCL share, is the structurally favored one.

What it leaves open:
- **Growth rate:** a measured multi-year market CAGR, and independent confirmation of the secular trend.
- **Singapore:** the market size, which the regulator does not publish.
- **Las Vegas liability:** the shortfall against the agreement's EBITDAR benchmark, which is on a different basis from reported figures.
- **Demographics:** age, gender and psychological-health profiles of the customer base, which the filing does not address beyond smoking bans and responsible-gaming programs.

**Evidence it rests on**

- P4: The relevant market is Macao, which the filing calls 'the largest gaming market in the world'.
- **GGR:** 60.44 billion patacas (about $7.57B) in 2020, down 79.3%. That implies roughly 292 billion patacas (about $36.6B) in 2019.
- **Visitation:** about 39 million visitors to Macao in 2019 and about 6 million in 2020 (Item 1). Mainland-China visitation fell 83.0% in 2020 (Item 7).
- **Occupancy:** in 2019 the company's Macao hotels ran at 91.3% (The Plaza Macao and Four Seasons) to 99.8% (Sands Macao); the other three were 95.9-97.2%. In 2020 the range was 18.3% (The Londoner Macao) to 39.4% (Sands Macao); Venetian Macao went from 95.9% to 27.2%.
- **Q1 2021 (10-Q):** mainland visitation was still down 31.8% and Macao GGR down 22.5% year on year. The comparison quarter contained a pre-COVID January.
- P5: The engine's driver is US population growth: +0.41% now, against 0.693% three years ago and 0.798% five years ago. Its 10-year mean is 0.693% and its 20-year mean 0.807%.

This is the wrong demographic for this company:
- **Customer origin:** the filing says customers 'typically come from nearby destinations in Asia, including mainland China, Hong Kong, South Korea and Japan'.
- **Profit mix:** Macao and Singapore delivered 55% and 35% of five-year adjusted property EBITDA; the US delivered 10%.
- **Las Vegas sale:** on March 2, 2021 the company agreed to sell its Las Vegas business for $6.25B. It is now reported as a discontinued operation.

The sale does not end the company's exposure to Las Vegas demand. Under the 10-Q's terms the company enters a Contingent Lease Support Agreement through December 31, 2023. It may owe monthly Support Payments if Las Vegas performance falls short of an EBITDAR benchmark of $286M for 2021 and $500M for 2022 and 2023. Payments are capped at $250M a year, prorated by closing date. The company also extends $1.2B of six-year seller financing to the buyer of the operations. For reference, Las Vegas adjusted property EBITDA was -$124M in 2020 and -$47M in Q1 2021. That is a different basis from the agreement's EBITDAR definition, so the shortfall against the benchmark cannot be computed from the dossier.
- P6: The filing names the secular demand drivers but quantifies none of them:
- urbanization of Chinese citizens;
- growth of Chinese outbound tourism;
- new transport links, such as the Hong Kong-Zhuhai-Macao Bridge, which cut Hong Kong-Macao travel from one hour by ferry to about 45 minutes;
- rising hotel inventory in Macao and on Hengqin.

The filing gives no multi-year market CAGR, no addressable-market size beyond annual GGR, and no forecast.
- P4: Income segmentation decides the quality of demand:
- **Mass share:** SCL averaged about 30% of Macao mass tables-and-slots gaming win over five years.
- **Mass margin:** management estimates mass table gross margin at about four times VIP margin.
- **Credit play:** credit-based wagering was 24.0% of Macao table drop in 2020.
- **Cultural preference:** Baccarat is 'the most popular game' in Asia, in both VIP and mass segments.
- **Rolling chip collapse:** rolling chip volume at Venetian Macao fell 85.3% in 2020, from $25.7B to $3.8B.
- **VIP constraints:** the VIP segment depends on gaming promoters and on renminbi remittance.
- **Wagering currency:** the company is 'currently prohibited from accepting wagers in renminbi'.
- P5: The size of Singapore's casino market cannot be determined from the dossier, because the regulator publishes no gaming revenue. The only market-level figures are:
- **Visitors:** about 4 million international visitors in the 12 months to November 30, 2020, down 76.6%.
- **Tourism receipts:** SGD 27.7B (about $20.9B) in 2019.
- **Licenses:** no more than two casino licenses until January 1, 2031.

For the company itself, Marina Bay Sands casino revenue was $2.17B in 2019 and $872M in 2020. Its hotel occupancy was 97.6% in 2019 and 69.1% in 2020.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Item 1A: Risk Factors

**It lacked**

- {"data": "DICJ monthly Macao gross gaming revenue series 2010-June 2021, split by VIP (rolling chip) and mass", "question": "Wie hoch ist die durchschnittliche  (MISSING)
- {"data": "China National Bureau of Statistics urbanization rate and per-capita disposable income series, plus mainland outbound tourist trips to Macao/Hong Kong (MISSING)
- {"data": "Singapore casino market gross gaming revenue (the two-operator total), or a reliable estimate of it", "question": "Wie groß ist der adressierbare Mark (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Money is flowing towards the industry, against a very loose backdrop (M2 +13.8%, Fed Funds 0.06%). The gaming ETF GENZ ranked first of 12 sector ETFs with +43.0% of net assets in Q1 2021, and private and REIT capital (Apollo/VICI, $6.25bn) is entering through a PropCo/OpCo reintermediation of Strip real estate. Homm's second condition is not met. The trailing peer P/E of 77.66x, about 2.4x the S&P 500's 32.5x, rests on only 2 of 7 profitable peers, so any rise in price is a bet on earnings recovery rather than a low-multiple re-rating. The private-market mark is also partly propped up by seller financing and rent support. In Macao, the VIP junket channel is shrinking (Rolling Chip volume down 80-97% in 2020 across the three properties cited) in favour of direct, higher-margin mass business. Still open: the scale and persistence of the flows (one small fund, one quarter, 91 days old), forward and normalised multiples, industry-wide deal volume, and the Macao concession renewal due in June 2022, which is the central re-rating or de-rating event.

**Evidence it rests on**

- P7: The central-bank backdrop was very loose. Real M2 grew +13.84% YoY, the Fed Funds rate was 0.06%, and the engine's liquidity composite read +13.83pp [LIQUIDITY_INFLOW]. CPI was already 4.9% YoY. Into that liquidity, the gaming ETF GENZ took in a net +$67.0M in the quarter to 2021-03-31, equal to +43.0% of its $0.16bn net assets. The inflow rose each month: +$17.7M, +$23.5M, +$25.7M. GENZ ranked 1 of 12 against the US sector ETFs (XLF +23.9%, XLY only +0.5%, XLP -22.3%). The data is aged: the quarter ended 91 days before the analysis date, and its N-PORT was filed 33 days before it. GENZ's 1Y price return of +49.63% beat SPY's +39.41% by +10.22pp, but that is performance, not flow.
- P8: The industry's trailing P/E median of 77.66x rests on only 2 of 7 peers. Only PENN (94.4x) and BYD (60.9x) had positive trailing earnings. MGM, CZR, WYNN, RRR and HGV had no positive trailing P/E on the day. For comparison, the S&P 500 trailed at 32.5x and the Shiller CAPE stood at 36.5x.
- P9: The VIP channel in Macao runs through intermediaries, and it collapsed. Rolling Chip volume (the VIP/promoter segment) fell in 2020 against 2019 at every property:
- The Venetian Macao: $3,775M vs $25,715M (-85.3%)
- The Londoner Macao: $167M vs $5,364M (-96.9%)
- The Parisian Macao: $3,141M vs $16,121M (-80.5%)
The decline did not reverse in early 2021. On a separate Q1 basis, The Parisian Macao's Rolling Chip volume was $114M in Q1 2021 against $1,890M in Q1 2020 (-94.0%). The filing estimates that mass-market table revenue earns roughly four times the gross margin of VIP table revenue in Macao.
- P4: The industry's corporate-transaction and private-capital flows show up in the company's $6.25bn OpCo/PropCo sale of its Las Vegas business. Apollo funds buy the operations for about $1.05bn in cash plus $1.2bn of seller financing. The gaming REIT VICI buys the real estate for about $4.0bn in cash. The seller loan carries 1.50% interest for 2021-2023. The seller also enters a contingent lease support agreement, capped at $250M a year through 2023, against benchmark EBITDAR of $286M for 2021 and $500M for 2022-2023. The Las Vegas segment's adjusted property EBITDA was $487M in 2019 and -$124M in 2020, which puts the price at about 12.8x 2019 segment adjusted property EBITDA. That multiple is uncertain on basis, because the 2019 segment figures included intercompany royalties ($206M of intersegment revenue in 2019) that the Q1 2021 release says stay with the seller.
- P5: The Macao gaming industry runs on six licences: three concessions and three subconcessions, one of which is the company's. Its subconcession expires on June 26, 2022, and the Macao corporate-income-tax exemption on gaming profits expires the same day. If the subconcession is not extended, the casinos and gaming equipment transfer to the government without compensation. Macao conditions remain depressed: Q1 2021 GGR was -22.5% and mainland visitation -31.8% year on year.

**Sources**

- Yahoo Finance Sector ETF (GENZ) -- DERIVED_METRIC (computed by this engine, not quoted): The central-bank backdrop was very loose. Real M2 grew +13.84% YoY, the Fed Funds rate was 0.06%, and the engine's liquidity composite read +13.83pp [LIQUIDITY_INFLOW]. CPI was already 4.9% YoY. Into that liquidity, the gaming ETF GENZ took in a net +$67.0M in the quarter to 2021-03-31, equal to +43.0% of its $0.16bn net assets. The inflow rose each month: +$17.7M, +$23.5M, +$25.7M. GENZ ranked 1 of 12 against the US sector ETFs (XLF +23.9%, XLY only +0.5%, XLP -22.3%). The data is aged: the quarter ended 91 days before the analysis date, and its N-PORT was filed 33 days before it. GENZ's 1Y price return of +49.63% beat SPY's +39.41% by +10.22pp, but that is performance, not flow.
- Yahoo Finance S&P 500 ETF (SPY) -- DERIVED_METRIC (computed by this engine, not quoted): The industry's trailing P/E median of 77.66x rests on only 2 of 7 peers. Only PENN (94.4x) and BYD (60.9x) had positive trailing earnings. MGM, CZR, WYNN, RRR and HGV had no positive trailing P/E on the day. For comparison, the S&P 500 trailed at 32.5x and the Shiller CAPE stood at 36.5x.
- 10-K filed 2021-02-05, Item 1A: Risk Factors

**It lacked**

- {"data": "SEC Form N-PORT net flows for GENZ (and XLY) for the quarter ending 2021-06-30", "question": "Welche Sektoren-ETFs erhalten am meisten Zu- und Abflüss (MISSING)
- {"data": "Forward (2022E) P/E and EV/EBITDA for Resorts & Casinos peers (MGM, CZR, WYNN, PENN, BYD) as of 2021-06-30", "question": "Steht ein De- bzw. Re-Rating (UNAVAILABLE)
- {"data": "Aggregate casino/gaming M&A and private-equity deal volume, 2020 to H1 2021", "question": "Wie hoch ist das Volumen der Unternehmenstransaktionen? / W (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The gaming industry's measured links to US macro drivers are weak and net to zero (avg |r| 0.240, net +0.003, product -0.001), so the US reopening boom gives this LONG essentially no macro tailwind. The industry's real driver is Chinese and Singaporean border policy, which the US series do not capture; this is why the GDP correlation (-0.027) and sentiment correlation (-0.273) carry little or the wrong signal. The main break risk is that the positive 10Y-yield correlation (+0.357) inverts into the negative CPI channel (-0.291) if yields start rising on inflation rather than reopening, with Fed tightening imported into Macao through the HKD peg. The evidence leaves open how strongly the industry correlates with Chinese GDP, Chinese money supply and HIBOR. The engine's STAGFLATION regime label is not supported by US growth data (GDP +6.4%, recession probability 0.9%).

**Evidence it rests on**

- P10: Over a trailing 60-month window, the engine's five scale-invariant correlations for the industry ETF GENZ are: GDP -0.027, M2 +0.250, CPI -0.291, consumer sentiment -0.273 and 10Y yield +0.357. The average |r| is 0.240 and the net signed average is +0.003. For a LONG, the participation x backdrop x direction product is -0.001. The filing says demand is 'particularly sensitive to downturns in the economy', yet the measured link to US real GDP is essentially zero, even with US real GDP growing 6.4% YoY. The engine labels the regime STAGFLATION (favourability -0.40). US data contradict the stagnation half of that label: GDP is +6.4% and recession probability is 0.9%. Only the inflation half holds, with CPI at 4.9% and commodity inputs at +19.0% YoY.
- P11: Industry demand stayed depressed:
- Full-year 2020 (10-K): Macao gross gaming revenue fell 79.3% to 60.44B patacas, and mainland-China visitation to Macao fell 83.0%.
- Q1 2021 vs Q1 2020 (10-Q): mainland visitation fell a further 31.8%, Macao GGR fell 22.5% and Singapore visitation fell 97.4%.
- Q1 2021 company result (8-K, 21 April 2021): net revenue fell 15.6% YoY to $1.20B, on a continuing-operations basis that excludes Las Vegas in both quarters.

These are 2020 and Q1 2021 figures. The US macro readings in the dossier, M2 +13.8% YoY and real GDP +6.4% YoY, are point-in-time readings as of the 30 June 2021 analysis date. They do not cover the same period, so the figures cannot be set against each other as concurrent rates. What the dossier does show is that US liquidity and growth were strong around the analysis date while the latest available Macao and Singapore demand data were still contracting.
- P12: The 10Y yield is GENZ's strongest correlation (+0.357), and its sign helps a long when yields rise. Fed funds are 0.06% and the 10Y-2Y spread is +1.20%. The direct cash exposure is small. The filing states that 100bp on SOR changes annual interest cost by about $31M, and 100bp on market rates changes the fair value of long-term debt (contractual value $14.12B) by $557M. Most of the debt is fixed-rate senior notes. Maturities then step up to $1.86B in 2023, $1.89B in 2024 and $3.36B in 2025.
- P4: CPI inflation is 4.9% YoY, and GENZ's CPI correlation is -0.291, which hurts a long. Its 10Y correlation is +0.357, which helps a long, so the two signs are opposite. Fed funds stand at 0.06% against 4.9% CPI. The filing confirms the pataca is pegged to the HKD and the HKD to the USD.
- P5: Global commodity input prices are up 19.0% YoY, and the industry is in a heavy expansion-capex phase:
- The company plans about $2.2B for The Londoner Macao and Grand Suites.
- The MBS Expansion has a stated total project cost of about SGD 4.5B (~$3.4B).
- The MBS construction cost estimate and schedule are due to lenders on 30 June 2021, which is the analysis date.
- Q1 2021 capex was $291M.

**Sources**

- 10-K filed 2021-02-05, Item 1A: Risk Factors
- 10-K filed 2021-02-05, Filing text

**It lacked**

- {"data": "Monthly Macao visitor arrivals from mainland China (DSEC) and monthly DICJ gross gaming revenue, 2016-2021, regressed against GENZ returns", "question (MISSING)
- {"data": "China real GDP growth, PBoC M2 growth and China retail sales series over the same 60-month window", "question": "Wie stark korreliert die Branche mit  (MISSING)
- {"data": "3-month HIBOR and the HKMA base rate, plus the regression specification (levels vs. changes) behind the engine's five GENZ betas", "question": "Wie st (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On Homm's rule the top-down valuation backdrop is WEAK. The market-wide composite is +2.02 sigma rich, with the CAPE (+2.78) and the Q-ratio (+2.81) at genuine extremes. Fed funds sits at a zero-bound floor that, with 4.9% CPI and 13.8% M2 growth, can only revert upward. The dividend yield is low but only about 1.2 sigma below its 30-year mean, and the industry member examined has suspended, not eliminated, its payout. The industry P/S is at the 100th percentile of its 5-year range, but mainly because sales collapsed (Macao GGR -79.3%), so it may revert through recovering revenue rather than falling prices. Three things remain open: the Buffett ratio is unavailable, the z-scores do not show whether these readings are absolute record highs, and the timing of reversion probably hinges on the Fed's exit from zero rather than on the slow-moving CAPE and Q signals.

**Evidence it rests on**

- P13: Two of the four measured market-wide gauges sit at genuine extremes. The Shiller CAPE is 36.55x, a z-score of +2.78 against its own historical mean. The Q-ratio is 1.72x, a z-score of +2.81. Both are more than 2.5 standard deviations rich, and a Q-ratio above 1 is an overvaluation on Homm's reading. The engine could not resolve the Buffett ratio. The signed composite is +2.023 (RICHLY_VALUED, 4 of 5 inputs), and every available input points the same way.
- P14: The policy rate is at its floor rather than merely low. Fed funds is 0.06%, z = -1.28. CPI inflation is 4.9% YoY, M2 is +13.8% YoY and real GDP growth is 6.4%, which puts the real policy rate at about -4.8%. The 10Y-2Y spread is +1.20%. The industry is debt-funded and exposed to floating rates, and this member's 10-K quantifies the rate sensitivity of its capital structure.
- P15: The S&P 500 dividend yield is 1.39%, a z-score of -1.22 against its last 30 years. That is low and on the rich side of the band, but it is elevated rather than at a 2-sigma extreme. At the industry level, this member suspended its quarterly dividend in April 2020 because of the pandemic. The suspension was still in place at the analysis date: the Q1 2021 10-Q shows no dividend declared, and its subsidiary Sands China announced it would not pay a final dividend for 2020. The filing describes this as a suspension, not a permanent elimination.
- P4: The industry's P/S is at the top of its own range. The peer-set median was 3.39x in fiscal 2020, the 100th percentile of its 5-year range of 1.04x to 3.39x. By year it ran 1.04x (2016), 1.73x (2017), 1.17x (2018), 1.45x (2019) and 3.39x (2020), a 2.3-fold rise in one year. That jump coincided with an industry-wide collapse in the sales denominator, which the 10-K discloses.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): Two of the four measured market-wide gauges sit at genuine extremes. The Shiller CAPE is 36.55x, a z-score of +2.78 against its own historical mean. The Q-ratio is 1.72x, a z-score of +2.81. Both are more than 2.5 standard deviations rich, and a Q-ratio above 1 is an overvaluation on Homm's reading. The engine could not resolve the Buffett ratio. The signed composite is +2.023 (RICHLY_VALUED, 4 of 5 inputs), and every available input points the same way.
- 10-K filed 2021-02-05, Filing text
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Buffett indicator (total US equity market capitalisation / GDP, e.g. FRED Wilshire 5000 or Z.1 equity value over nominal GDP) as of 2021-06-30, with i (UNAVAILABLE)
- {"data": "Full-history maxima and minima (not only z-scores) of the Shiller CAPE, the Q-ratio and the S&P 500 dividend yield", "question": "Sind diese Kennzahle (MISSING)
- {"data": "Peer-set (MGM, PENN, CZR, BYD, WYNN, RRR, HGV) market capitalisation at 2021-06-30 divided by fiscal 2019 revenue, i.e. industry P/S on pre-pandemic n (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The evidence establishes two core success factors for this industry: cross-border visitation from mainland China, and government-granted licence scarcity.

Momentum is negative in the decisive country categories:
- Macao mainland visitation fell 83.0% in 2020 and a further 31.8% in Q1 2021.
- Singapore visitors fell 97.4% in Q1 2021.
- Annualised Q1 2021 segment EBITDA is about 12.5% of 2019 in Macao and about 35% in Singapore. Fixed staffing costs make that loss severe even though the GGR-based gaming tax falls with revenue: roughly half of Macao's 2020 revenue loss reached EBITDA.

The US macro tailwind (GDP +6.4%, M2 +13.8%) is real, but it is being sold with Las Vegas. What remains is a capped downside support obligation whose benchmark cannot be compared on a like-for-like basis with pre-pandemic results. Currency is weakly positive and not decisive, because of the HKD and pataca peg.

Politics is the decisive category. The 26 June 2022 expiry of the Macao subconcession and tax exemption can either keep the six-licence moat or 'destroy' it within Homm's short-to-medium horizon, and its direction is not in the evidence.

In his terms, the industry has strong structural success factors held down by closed borders and faces a dated political risk of destruction. The investable window opens after border reopening and a clear renewal framework, neither of which is visible at 30 June 2021. The engine's commodity cost-position test is unavailable, and in any case does not fit an industry whose supply is fixed by licence rather than by a cost curve.

**Evidence it rests on**

- P16: The industry's first success factor is cross-border visitation, and its momentum in the decisive market is negative. Macao is the only legal casino market in China. Mainland visitation to Macao fell 83.0% in 2020, and Macao gross gaming revenue fell 79.3% to MOP 60.44bn. The Q1 2021 10-Q reports mainland visitation down a further 31.8% and GGR down 22.5% against Q1 2020, a quarter that already included the mandated casino closure of 5 to 20 February. The company's Macao segments earned USD 100m of adjusted property EBITDA in Q1 2021, against USD 3,189m for full-year 2019. Annualised, that is about 12.5% of the 2019 level, comparing segment adjusted EBITDA with segment adjusted EBITDA; the annualisation of a single quarter is approximate.
- P17: Politics is the decisive category, and its decisive date is 26 June 2022. Licence scarcity is the industry's structural success factor: Macao has six operators (three concessionaires and three subconcessionaires), and no new concession has been granted since 2002.

Three things expire on the same day:
- the company's 20-year subconcession;
- its exemption from Macao's 12% corporate tax on gaming profits;
- its MOP 38m annual payment in place of the 12% dividend tax.

The 10-K states only that the company 'intends to request extensions', with 'no assurance'. Under the 2002 regime, if there is no extension, the casinos and gaming equipment revert to the government without compensation.
- P18: In Singapore, the political structure supports the industry while country momentum does not.
- **Licensing:** the duopoly is protected by statute to 1 January 2031.
- **Casino tax:** frozen until 1 March 2022, then moving to a tiered schedule under the Second Development Agreement.
- **Border:** international visitors fell 76.6% in the 12 months to November 2020, and the Q1 2021 10-Q reports a further 97.4% fall in Q1 2021.
- **Earnings:** Marina Bay Sands adjusted property EBITDA was USD 144m in Q1 2021, against USD 282m in Q1 2020 and USD 1,661m for full-year 2019. Annualised, Q1 2021 is about 35% of 2019, on the same segment basis.
- P4: Currency momentum is weakly positive and not decisive. The USD broad effective rate (BIS NBUSBIS) stood at 117.91 in May 2021 against 129.97 in May 2020, a fall of 9.28%.

The Macao pataca is pegged to the HKD, which is pegged to the USD. The 10-K estimates the transaction sensitivity at about USD 23m for a 10% weakening of USD/SGD and about USD 67m for a 1% weakening of USD/pataca.

The company states that it does not hedge HKD, renminbi or pataca exposure, and that it is prohibited from accepting wagers in renminbi.
- P5: The US sector and country are where industry momentum is most positive. The company is selling out of them while keeping one-sided exposure.
- **Momentum:** US GDP +6.4%, M2 +13.8%, Nevada targeting 100% capacity by 1 June 2021, and the industry ETF GENZ up 49.6% over one year.
- **Sale:** on 2 March 2021 the company agreed to sell its Las Vegas operations for USD 6.25bn. That is USD 4.0bn in cash from VICI, plus USD 1.05bn in cash and USD 1.2bn of seller financing from the Apollo-affiliated OpCo buyer.
- **Las Vegas results:** adjusted property EBITDA was minus USD 124m in 2020 on the 10-K segment basis, which included USD 66m of intersegment revenue. It was minus USD 47m in Q1 2021 on the discontinued-operations basis, which excludes intercompany royalties. The two figures are not on the same basis. No MICE event has been held since reopening on 4 June 2020.
- **Retained exposure:** a Contingent Lease Support Agreement obliges the company to make monthly payments through 2023 if Las Vegas falls short of EBITDAR benchmarks of USD 286m for 2021 and USD 500m for 2022 and 2023. Payments are capped at USD 250m a year, prorated from closing.
- **US federal politics:** the 10-K names no federal regulator often enough to measure. Unified Democratic control is not a channel this industry carries.

**Sources**

- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Monthly DICJ Macao gross gaming revenue (mass versus VIP split) and Macao Statistics and Census Service mainland visitor arrivals, April to June 2021" (MISSING)
- {"data": "Macao SAR government statements, legislative proposals or consultation documents on the renewal or re-tender of the gaming concessions expiring 26 Jun (MISSING)
- {"data": "USD/CNY and USD/SGD spot series (or CNY nominal effective exchange rate), June 2020 to June 2021", "question": "Wird ein positives oder negatives Mome (MISSING)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: PASSED

**Conclusion**

The evidence shows a low-stress but richly valued US market (VIX 15.8, CAPE 36.5x, CPI 4.9% against Fed Funds 0.06%), where the main danger is a correction driven by tightening, not recession. The engine's STAGFLATION label is contradicted by 6.4% GDP growth. The industry is offensive and discretionary, has already rallied +49.6%, and is still capped by Asian border policy. The measured 0.93 beta understates the stock's real exposure, which is mainland-China travel policy plus a Macao concession cliff on 2022-06-26. My conservatively weighted scenarios give a top-down CRV of only about 1.1:1 (expected value about +0.7%, downside to $42.58 or lower), which justifies at most a small, stop-protected long. Still open: the April-June 2021 Macao recovery data, China travel-policy direction, the terms of the concession renewal, and a beta measured against Asian rather than US benchmarks.

**Evidence it rests on**

- P19: On 2021-06-30 the US market indicators point two ways. Stress is low and policy is loose: CBOE VIX 15.8 (LOW_DANGER), Fed Funds 0.06%, M2 +13.8% YoY, 10Y-2Y spread +1.20%, government spending 31.8% of GDP, recession probability 0.9%, real GDP +6.4% YoY. Valuation and inflation are stretched: Shiller CAPE 36.5x, S&P 500 trailing P/E 32.5x, CPI +4.9% YoY, commodity inputs +19.0% YoY. The engine labels the regime STAGFLATION (favourability -0.40). With growth at 6.4% this is not stagnation; the real tension is overheating and inflation against a near-zero policy rate.
- P20: The sector is offensive. The company sits in Consumer Cyclical / Resorts & Casinos, and its 10-K states its demand is tied to discretionary consumer and corporate spending. The industry ETF (GENZ) has already returned +49.6% over one year on the reopening trade. Industry earnings are still depressed: only 2 of 7 large peers (PENN 94.4x, BYD 60.9x) showed a positive trailing P/E on the date, giving a peer median of 77.7x.
- P21: The measured point-in-time beta is 0.93 (MARKET_NEUTRAL_STANCE). The company's demand base is in Asia, not the US. The 10-K says Macao, Singapore and the U.S. contributed 55%, 35% and 10% of adjusted property EBITDA over the previous five years. On 2021-03-02 the company agreed to sell its Las Vegas operations for about $6.25B, which leaves an almost pure Macao/Singapore business.
- P4: Industry recovery in the company's markets lagged far behind the US reopening as of the last filed quarter. Macao reported mainland-China visitation down 31.8% and gross gaming revenue down 22.5% in Q1 2021 versus Q1 2020, and Q1 2020 was itself already hit by the February 2020 casino closure. Macao annual GGR fell 79.3% in 2020 versus 2019. Singapore reported visitation down about 97.4% in Q1 2021. Las Vegas Strip GGR fell 43.8% (January) and 41.6% (February) year on year.
- P5: An industry-wide regulatory cliff falls inside a 12-month horizon: every Macao concession and subconcession is authorised only through 2022-06-26. Price is $52.69 against a 52-week range of $42.58 to $66.77, which is -19.2% to the low and +26.7% to the high.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): On 2021-06-30 the US market indicators point two ways. Stress is low and policy is loose: CBOE VIX 15.8 (LOW_DANGER), Fed Funds 0.06%, M2 +13.8% YoY, 10Y-2Y spread +1.20%, government spending 31.8% of GDP, recession probability 0.9%, real GDP +6.4% YoY. Valuation and inflation are stretched: Shiller CAPE 36.5x, S&P 500 trailing P/E 32.5x, CPI +4.9% YoY, commodity inputs +19.0% YoY. The engine labels the regime STAGFLATION (favourability -0.40). With growth at 6.4% this is not stagnation; the real tension is overheating and inflation against a near-zero policy rate.
- 10-K filed 2021-02-05, Item 1A: Risk Factors

**It lacked**

- {"data": "Monthly Macao DICJ gross gaming revenue and mainland-China visitor arrivals for April-June 2021, plus status of the China Individual Visit Scheme and  (MISSING)
- {"data": "The stock's beta and correlation versus the Hang Seng / MSCI China index, and its historical peak-to-trough drawdowns (2008, 2015, 2020)", "question": (MISSING)
- {"data": "Options implied volatility and skew for the stock at 2021-06-30", "question": "Besteht das Risiko einer Korrektur oder gar eines Crashs? Wenn ja, wie  (UNAVAILABLE)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The macro backdrop is reflationary and heavily state-managed: policy rate 0.06%, Fed assets +14.2%, M2 +13.8%, CPI +4.9%, PPI +19%. Over the next year it points to higher input costs and higher rates, a vicious tendency on the cost side. For Las Vegas Sands that squeeze is second-order.
- Its largest cost is revenue-linked gaming tax.
- About 78% of its debt is fixed, so 100bp costs about $31M a year.
- The binding pressure is fixed labour against visitation set by local Macao and Singapore travel policy, so the industry is driven locally rather than globally.
The strongest cost effects are:
- materials, through the MBS Expansion and Londoner capex, with the cost estimate due 30 June 2021;
- Singapore's tiered casino tax from March 2022;
- the covenant and refinancing cliff at end-2021;
- the Las Vegas contingent support.
On balance the cost trend is neutral to mildly vicious, and reopening, not costs, decides the direction. Left open: the zombie-firm share, Macao and Singapore wage and construction indices, the company's total payroll, its contract mix, and the engine's weighted composite, which was UNAVAILABLE.

**Evidence it rests on**

- P22: US monetary policy is fully accommodative and has no easing room left. Fed funds stand at 0.06%, central-bank total assets are +14.2% YoY and M2 is +13.8% YoY, while CPI is +4.9% YoY, real GDP is +6.4% and the 10Y-2Y spread is +1.20% (S4). Las Vegas Sands's direct rate exposure is narrow. At end-2020 long-term debt was $14.01B net. Of the $14.12B contractual principal, $11.0B (about 78%) is fixed-coupon: the LVSC notes at 2.900%-3.900% and the SCL notes at 3.800%-5.400%. The floating part is mainly the 2012 Singapore Credit Facility, $3.07B at SOR plus margin, about 2.0% at year-end. The 10-K puts the cost of a 100bp move at $31M a year. In 2020 interest expense was $536M on $13.41B average debt at a 4.1% weighted rate. Consolidated adjusted property EBITDA (non-GAAP) was -$172M in the same year. In Q1 2021, adjusted property EBITDA from continuing operations was $244M against interest expense of $154M, both on the 10-Q continuing basis.
- P23: The industry's largest cost is not a commodity or a wage. It is a gaming tax levied as a share of revenue. Consolidated gaming taxes fell from $3.98B in 2019, 39.6% of $10.04B operating expenses, to $834M in 2020, 15.7% of $5.30B. Casino expenses fell $3.55B in total. In Macao the operator pays a 35% special gaming tax plus a 4% contribution on gross gaming revenue. In Singapore it pays 7% GST plus a 15% casino tax (5% for premium players). The 10-K names one scheduled step-up: Singapore casino tax rates 'will increase and move to a tiered structure on March 1, 2022'. The tier rates are not disclosed.
- P24: The measured materials term, US PPIACO, is +18.98% YoY, and the global commodity input index is +19.0% (S4). This coincides with Las Vegas Sands's heaviest construction phase. The Londoner Macao and Grand Suites programme totals about $2.2B; Londoner capex was $739M in 2020 and $238M in Q1 2021. The MBS Expansion has a total project cost of about SGD 4.5B ($3.4B), fixed in the April 2019 development agreement, before the commodity surge. Its construction cost estimate and schedule are due to lenders by 30 June 2021, the analysis date. The 10-K cites limits on 'construction labor due to immigration restrictions or construction materials due to vendor supply chain delays'. In operations, 2020 food and beverage expense ($371M) exceeded food and beverage revenue ($283M).
- P4: Las Vegas Sands kept about 46,000 employees (44,500 full-time) on payroll with no furloughs or layoffs. The 2020 payroll bill was cushioned in three ways:
- $109M from Singapore's Job Support Scheme;
- the US CARES Act Employee Retention Credit, included in that $109M;
- bonus and incentive expense cut by $262M.
In Macao, dealer roles are restricted to residents. The 10-Q notes that foreign nationals holding temporary work permits were still barred from entry. The engine's labour term is US ECI only, +2.72% YoY (S4); no Macao or Singapore wage series was available.
- P5: The $6.25B Las Vegas sale, agreed on 2 March 2021, keeps Las Vegas Sands exposed to US costs in two ways.
- A contingent lease support agreement requires monthly payments through 2023 if Las Vegas EBITDAR falls below benchmarks of $286M for 2021 and $500M for 2022 and 2023. Payments are capped at $250M a year, prorated by closing date.
- Las Vegas Sands provides $1.2B of seller financing at 1.50% through 2023 and 4.25% thereafter.
The Las Vegas Operating Properties reported adjusted property EBITDA of $487M in 2019, -$124M in 2020 and -$47M in Q1 2021. That measure is on a different basis from the agreement-defined EBITDAR, so the shortfall cannot be computed exactly.

**Sources**

- 10-K filed 2021-02-05, Filing text
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Las Vegas Sands total payroll and benefits cost by jurisdiction (Macao, Singapore) plus Macao DSEC and Singapore MOM average wage indices", "question" (MISSING)
- {"data": "The MBS Expansion construction cost estimate delivered to lenders by 30 June 2021, and the Singapore BCA construction tender price index", "question": (MISSING)
- {"data": "Share of zombie firms (interest coverage below 1x for three consecutive years) in the US and Hong Kong/Macao listed universe, and among casino peers ( (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Government involvement is the defining feature of this industry, and the filing contradicts the engine's LOW regulation classification. Macao (six licences; casinos and gaming equipment revert without compensation at the June 26, 2022 expiry) and Singapore (a duopoly locked until 2031) are rent markets granted by the state. The state takes about 39% of Macao gross gaming revenue and 15% plus 7% GST in Singapore. In 2020-21, closures and China's exit-visa policy, not consumer demand, set the industry's volume. The direction is mixed: strongly positive as a barrier to entry, negative through tax extraction, mandated capex and a binary renewal risk. The no-impairment result rests on undisclosed scenario weights rather than an assumed renewal. The offsets are small. Payroll subsidies were about USD 109M in 2020, with no expiry stated. The Macao corporate tax exemption was worth USD 200M in 2019 and USD 184M in 2018, gave nothing in 2020, and ends with the subconcession on June 26, 2022. US fiscal expansion (debt 124.5% of GDP, deficit 15.0% of GDP) shows no crowding out at a 0.06% policy rate and matters less once Las Vegas is sold. Still open: the Macao and Singapore fiscal positions, the Macao re-tender terms and the Singapore tiered tax rates, none of which are in the dossier.

**Evidence it rests on**

- P25: The Macao state is the sole licensor of the industry and controls its exit. Macao gaming runs on three concessions and three subconcessions, and no new concession has been granted since 2002. The company's subconcession expires on June 26, 2022. Macao produced 55% of the company's adjusted property EBITDA over the previous five years, and USD 3,189M of USD 5,389M in 2019 (adjusted, non-GAAP segment basis). Casino revenue was USD 7,018M of Macao's USD 8,834M 2019 net revenue. The filing contradicts the engine's REGULATION_INTENSITY_CLASSIFICATION of LOW. The Singapore Act allows a penalty of up to 10% of annual gross gaming revenue for a serious breach. The Nevada Commission can appoint a supervisor. The Macao government can terminate the subconcession, or redeem it from December 26, 2017 on one year's notice with fair compensation. Even so, the 10-K recorded no impairment on USD 15.11B of PP&E, 72.6% of total assets. The test estimated undiscounted cash flows over the remaining useful life of the primary asset. Buildings are depreciated over 10 to 50 years and Macao land concessions over 50 years, so that life extends well beyond June 2022. The filing says those cash flows probability-weight 'all potential cash flows scenarios'. It does not disclose the weights.
- P26: The state takes far more from the industry than it gives back. Macao levies a 35% special gaming tax plus a 4% contribution on gross gaming revenue, which the contractual-obligations note calls a combined 39% gross gaming win tax. The tax allows no deduction for credit losses, so the company pays tax on winnings it cannot collect. Casino credit-loss provisions rose to 58.3% of gross casino receivables at December 31, 2020, from 32.3% a year earlier. Consolidated gaming taxes were USD 4.09B in 2018, USD 3.98B in 2019 and USD 834M in 2020. The relief is much smaller. The Macao 12% corporate tax exemption on gaming profits added USD 200M to net income attributable to the company in 2019 (USD 0.26 per share) and USD 184M in 2018 (USD 0.23). It gave no benefit in 2020, because VML's gaming losses are not subject to tax. Singapore's Job Support Scheme and the US CARES Employee Retention Credit together cut 2020 payroll costs by USD 109M. The corporate tax exemption and the 38M pataca annual payment that replaces the dividend tax both end on June 26, 2022. The company says there is no assurance either will be extended.
- P27: Singapore runs the industry as a legislated duopoly in exchange for investment. Only Marina Bay Sands and Resorts World Sentosa hold licences, and the CRA must keep the number at two until January 1, 2031. A 7% GST applies to gross gaming revenue. Casino tax is then 15% of gross gaming revenue net of GST, or 5% for premium players. The rates are frozen until March 1, 2022. After that a tiered structure applies, capped for at least 10 years. In return, the Second Development Agreement requires a project costing about SGD 4.5B (about USD 3.4B), to be completed within eight years. SGD 1.54B of land premium, fees and taxes was paid in April 2019. The state also shapes local demand. For five years the entry levy on Singapore citizens and permanent residents may not exceed SGD 150 per 24 hours, and MBS may not extend casino credit to them except to premium players. On the adjusted, non-GAAP segment basis, MBS earned USD 1,661M at a 53.6% margin in 2019, USD 383M at 30.4% in 2020, and USD 144M at 33.8% in Q1 2021.
- P4: Government policy, not consumer demand, set the industry's revenue in 2020-21. The Macao government suspended all gaming from February 5 to February 20, 2020. Singapore closed all of Marina Bay Sands from April 7, 2020, and Nevada closed the Las Vegas properties from March 18 to June 4, 2020. In 2020, visitation from mainland China to Macao fell 83.0% and Macao gross gaming revenue fell 79.3%. In Q1 2021 they fell a further 31.8% and 22.5% year on year. Singapore visitation fell 76.6% in the twelve months to November 2020 and 97.4% in Q1 2021. Consolidated revenue fell 73.7% to USD 3.61B. The GAAP operating margin was -46.7%, against a 10-year median of 24.5%. Both governments also used the company's hotels for quarantine: about 2,000 rooms at the Sheraton Grand Macao, and all three MBS towers in mid-2020.
- P5: US fiscal involvement is large but is not crowding out private credit, and it is becoming irrelevant to this company. US government debt is 124.5% of GDP (World Bank). The federal deficit was USD 3,315.5bn over the 12 months to May 2021, or 15.0% of GDP, against 14.9% in FY2020. Government spending is 31.8% of GDP. Monetary conditions are loose: the Fed funds rate is 0.06%, M2 is growing 13.8% and the 10Y-2Y spread is +1.20%. Private issuers still borrowed freely. SCL placed USD 1.50B of senior notes in June 2020, and all three lender groups granted covenant waivers. The US fiscal transfer reached the company directly through the CARES Employee Retention Credit, part of the USD 109M payroll offset. But the US contributed only 10% of five-year adjusted property EBITDA. Under the March 2, 2021 agreements, the Las Vegas operations are being sold for about USD 6.25B and are now reported as discontinued operations.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Macao SAR government fiscal accounts: gaming tax receipts as a share of total government revenue, fiscal reserves, and government spending as a share  (MISSING)
- {"data": "Macao gaming law revision and concession re-tender terms for post-June 2022: number of concessions, gaming tax rate, non-gaming investment obligations (MISSING)
- {"data": "Singapore tiered casino tax schedule effective March 1, 2022 under the Second Development Agreement, plus Singapore government debt/GDP and expenditur (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

For Resorts & Casinos the climate and green-policy channel is muted. The measured composite is -6.37% and the carbon proxy is unavailable, so neither moves the thesis. The binding ideology-and-leadership variables are regional government choices, and they appear through the design of each reopening rather than its speed. Singapore closed its casino for about 12 weeks (Macao: about 15 days) and kept its borders tighter (Q1 2021 arrivals -97.4% against Macao mainland visitation -31.8%). Yet MBS stayed positive in 2020 (+$383M against Macao's -$431M, same segment basis), because Singapore admitted a resident customer base and Macao's open channel ran only through mainland visitors. Forward policy risk is concentrated in 2022: Macao's discretionary concession reset on 26 June 2022, and Singapore's contracted but rising tiered casino tax from 1 March 2022 under a duopoly protected to 2031. The pending Las Vegas sale leaves the company wholly in these two regimes. Still open: the size of the Singapore tax step, the Macao re-tender terms, any industry-wide sin-stock ESG discount, and whether theme or meme positioning moves the stock (short interest and implied volatility unavailable).

**Evidence it rests on**

- P28: This engine classifies Resorts & Casinos as policy-exposure tier NEUTRAL. The green-subsidy proxy (FRED TLPWRCONS power construction spending) is -6.37% YoY. The carbon-price proxy (KRBN) is UNAVAILABLE, so the composite policy pressure of -6.37% rests on that one reading. In the filing, the company's climate exposure appears only as disclosure and operating cost: CDP A List status for Climate Change and Water Security in 2020, the Sands ECO360 programme, and one generic real-property environmental risk factor. The filing names no carbon-pricing charge in Macao, Singapore or Nevada.
- P29: Homm's industry-image question cannot be measured directly: the dossier holds no ESG-fund holdings or exclusion-list data for gambling. The filing does show that this company was the only U.S. casino operator in the 2020 DJSI World and North America indices. That excludes listed peers such as MGM, CZR, WYNN, PENN and BYD, which suggests the industry as a whole does not pass these screens. The governance pillar points the other way. At the 13 May 2021 AGM, say-on-pay received 484,783,707 votes for and 203,413,833 against, and 193,219,880 votes were withheld from director Koppelman. The Adelson family holds 433,055,268 shares (56.6%), and the proxy states it would vote with the board. On that basis, roughly 80% of the ~255M votes cast outside the family opposed say-on-pay.
- P30: In this industry, government border and closure policy set demand.

Macao (government data in the filing):
- 2020 gross gaming revenue was 60.44 billion patacas, down 79.3%;
- mainland-Chinese visitation fell 83.0%;
- casinos were suspended for about 15 days (5-20 February 2020; 27 February at The Londoner);
- from 21 December 2020, arrivals from Hong Kong and overseas face a 21-day designated quarantine, while mainland arrivals from low-risk cities enter without quarantine.

Singapore:
- the government suspended the casino from 7 April 2020 and reopened it on 1 July 2020, about 12 weeks;
- entry was first limited to annual levy holders and certain Sands Rewards Club members, and opened to the public on 23 October 2020;
- visitor arrivals fell 76.6% in the 12 months to November 2020 and 97.4% in Q1 2021. Macao's mainland visitation fell only 31.8% in Q1 2021.

Segment adjusted property EBITDA, same basis for both:
- 2020: Macao segments -$431M (2019: $3,189M); Marina Bay Sands +$383M (2019: $1,661M);
- Q1 2021: Macao $100M (Q1 2020: $67M); MBS $144M (Q1 2020: $282M).

MBS slot handle fell only 37.1% in 2020 and rose 30.5% to $3,745M in Q1 2021 despite near-closed borders. Slot handle at the Macao properties fell between 73.7% and 92.9% in 2020.
- P4: Macao is the only market in China with legalized casino gaming. All six Macao concessions and subconcessions run only to 26 June 2022. The company's exemption from Macao gaming income tax expires on the same date; without it, 2019 net income attributable to LVSC would have been $200M lower. Gaming is taxed at 35% of GGR plus a 4% contribution. Beijing controls exit visas to Macao and renminbi remittance, and wagers in renminbi are prohibited. In 2019, Macao produced $3,189M of $5,389M consolidated adjusted property EBITDA, or 59%.
- P5: On 2 March 2021 the company agreed to sell its Las Vegas real property and operations for about $6.25B. The Q1 2021 10-Q reports Las Vegas as a discontinued operation held for sale. After closing, operating cash flow comes only from Macao and Singapore. Residual Las Vegas exposure remains through a $1.2B seller loan and contingent lease support capped at $250M a year through 2023.

Singapore's policy terms are set by statute and contract:
- no more than two casino licences until 1 January 2031;
- casino tax is currently 15% of GGR after the 7% GST (5% for premium players), unchanged until 1 March 2022;
- on that date the tax will increase and move to a tiered structure;
- the Second Development Agreement caps the tiered rate at specified levels for at least 10 years. That cap is tied to the SGD 4.5B (about $3.4B) MBS Expansion Project, whose construction-cost estimate deadline was extended to 30 June 2021.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Macao government draft revision of the gaming law and the terms of the 2022 concession re-tender (number of licences, tax rate, investment and VIP/pro (MISSING)
- {"data": "The specified tiered casino-tax schedule applying to Marina Bay Sands from 1 March 2022 under the Second Development Agreement", "question": "Wie wirt (MISSING)
- {"data": "ESG-fund ownership and exclusion-list coverage of gaming stocks as of mid-2021 (share of Las Vegas Sands, MGM, WYNN held by ESG-labelled funds; MSCI/S (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the measured trailing multiples the company looks expensive. P/S is 11.14x (+229% against peers, +190% against its own median) and P/B is 15.06x (+193%, +81%). P/E, EV/EBITDA and P/FCF are undefined because of the 2020 losses, and the peer P/E rests on two US regional operators rather than the Macao and Singapore competitors the filing names. The premiums are mostly artifacts of shrunken denominators: revenue fell 73.7%, and book value was hollowed out by $4.48B of buybacks, the 2020-21 losses and an unbooked gain of about $3.8B on the Las Vegas sale. On normalised bases the stock sits below its own history: P/S is 2.93x on 2019 revenue against a 3.84x median, and pro-forma P/B is about 6.2-7.1x against 8.32x. The residual Asian EV of about 9.7x 2019 property EBITDA, a lower bound, is also below the 12.8x price paid for Las Vegas. The dossier does not allow a like-for-like comparison with Asian peers or with the company's own EV/EBITDA history. The normalised discount is plausibly the price of the June 2022 Macao concession binary, so valuation supports only a small long conditional on recovery and renewal, not a relative-value case.

**Evidence it rests on**

- P31: The classic earnings multiples can't be computed for this company. The 2020 net loss attributable to the company was -$1,685M and Q1 2021 added -$278M. Consolidated adjusted property EBITDA was -$172M in 2020. Operating cash flow was -$1.31B and free cash flow -$2.64B. P/E, EV/EBITDA and P/FCF are therefore negative or undefined, and the engine reads P/E and EV/EBITDA as UNAVAILABLE. The peer median P/E of 77.66x comes from only 2 of 7 peers: PENN at 94.4x and BYD at 60.9x. Both are US-domestic operators. The two peers in the set with Macao exposure, WYNN and MGM, had no positive trailing P/E. Most of the competitors the filing itself names are not in the measured peer set. In Macao these are Galaxy, SJM, Wynn Macau, MGM Grand Paradise and Melco; in Singapore it is Genting Singapore / Resorts World Sentosa.
- P32: P/S is 11.14x. The peer median is 3.39x (+228.6%) and the company's own 5-year median is 3.84x (+190.1%). The denominator is 2020 net revenue of $3.61B, down 73.7% from $13.74B in 2019. On 2019 revenue the same $40.26B market cap gives 40.26 / 13.739 = 2.93x, about 24% below the company's own 5-year median. Factor 5 measured the peer-median P/S by fiscal year as 1.04x / 1.73x / 1.17x / 1.45x / 3.39x for 2016-2020, a median of about 1.45x. Historically the company traded at about 3.84 / 1.45 = 2.6x that band; today it trades at 11.14 / 3.39 = 3.3x. The two medians are built differently (trailing values at dates against fiscal-year values), so the ratio is approximate. Margins can be compared on the same basis: 2019 consolidated GAAP operating income was $3,698M on $13,739M net revenue, an operating margin of 26.9%. The company's own 10-year median GAAP operating margin is 24.5%. The dossier gives no peer margin on any basis.
- P33: The measured P/B of 15.06x is the $40.26B market cap over $2,673M of stockholders' equity at 31 March 2021. Equity was $5,187M at end-2019. Since then it has been reduced by the 2020 loss of -$1,685M, the Q1 2021 loss of -$278M and the $603M Q1 2020 dividend. It also carries $4,481M of treasury stock from past buybacks. Intangibles are only $20M, so tangible book is essentially the same as book. At today's price, P/B on end-2019 book would be 7.76x. The entire move from there to 15.06x comes from the shrinking denominator. The pending Las Vegas sale is priced at $6.25B, against held-for-sale net assets of $3,193M - $771M = $2,422M. That implies a pre-tax gain of about $3.83B before transaction costs, the fair-value discount on the 1.5% seller loan and any contingent-lease-support liability. My pro-forma book is $5.7-6.5B (with 21% tax or no tax), so P/B would be about 6.2-7.1x. That is about 15-26% below the own 5-year median of 8.32x and about 20-38% above the peer median of 5.14x.
- P4: The industry's own multiple is EV over adjusted property EBITDA, and the company says it uses this measure to compare itself with competitors. The engine reads EV as UNAVAILABLE, so I built it from the 10-Q: $40.26B market cap + $14.56B contractual debt - $2.13B total cash (continuing $2,074M + restricted $16M + Las Vegas $35M) + $0.50B non-controlling interest at book = about $53.2B. Deducting the $6.25B Las Vegas sale value leaves about $46.9B for Macao, Singapore and corporate. On 2019 adjusted property EBITDA for Macao and Singapore ($3,189M + $1,661M = $4,850M), that is about 9.7x. The Las Vegas sale itself is 12.8x that segment's 2019 EBITDA of $487M (Factor 3). That basis is uncertain, because intercompany royalties sat in the Las Vegas segment. On the Q1 2021 run-rate ($244M x 4 = $976M) the Asian multiple is about 48x. The peer median of 27.69x is trailing EV/EBITDA, a different basis from both. The company's own historical EV/EBITDA band is UNAVAILABLE.
- P5: The normalised discount rests on a licence that expires on 26 June 2022. Macao produced $3,189M of the $4,850M in 2019 Asian property EBITDA (about 66%), and the company owns 69.9% of it through Sands China. If the subconcession is not extended, the casinos and gaming equipment revert to the government without compensation. Covenant waivers run only to 31 December 2021 for LVSC and MBS and to 1 January 2022 for Sands China. The LVSC amendment bars dividends through end-2021 unless pro-forma liquidity exceeds $1.0B. The measured 1.50% dividend yield is the single $0.79 payment of March 2020 (0.79 / 52.69). The dividend has been suspended since April 2020, so the forward yield is 0%. The 2019 dividend of $3.08 would be 5.85% at today's price.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-Q filed 2021-04-23, 10-Q

**It lacked**

- {"data": "EV/EBITDA on 2019 actuals and on consensus 2022E, P/S on 2019 revenue, and 2019 GAAP operating and adjusted property EBITDA margins for the named Asia (MISSING)
- {"data": "The company's own 5-year EV/EBITDA band (UNAVAILABLE in the engine), with the Sands China minority at market value (needs SCL market capitalisation at (UNAVAILABLE)
- {"data": "Consensus forward EPS and EBITDA for 2022E-2023E for the company and peers (Forward P/E reads UNAVAILABLE)", "question": "Ist das Unternehmen in den k (UNAVAILABLE)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

As a trade the company is currently a value destroyer: CFROI is -7.3%, 2020 free cash flow was -$2.64B (-6.6% yield), the forward dividend yield is 0%, about $3.3B of book equity was lost in 15 months, EBIT no longer covers interest, and debt/equity is 4.55x. Over the long term it created value through 2019. By my computation the pre-tax operating return on assets was 12-17% in 2016-2019. In 2019 it was 15.9% on assets and about 25% on invested capital, against that year's 4.5% weighted average interest rate (the filing gives no same-year rate for 2016-2018). Pre-pandemic payouts of 116-135% of net income were partly debt-funded, and no equity was issued. The ROIC-WACC spread itself remains unmeasured because WACC is unavailable. The medium-term verdict turns on three dated events: the SCL covenant waiver lapsing on 1 January 2022 (Macao EBITDA needs roughly 4.7x its Q1 2021 run-rate); the Macao concession expiring on 26 June 2022, which decides whether the $2.2B Macao capex creates or destroys value; and the closing of the Las Vegas sale, which crystallizes value net of about 9% leakage.

**Evidence it rests on**

- P34: The engine's 1.50% dividend yield equals the single $0.79 payment of March 2020 divided by $52.69. Factor 11 found the same. The quarterly program has been suspended since April 2020, and SCL skipped its 2019 and 2020 final dividends, so the forward yield is 0%. Before the pandemic the dividend grew slowly, from $2.88 (2016) to $3.08 (2019), about 2.3% a year. In those years total payouts exceeded earnings. 2018: dividends $2,352M plus buybacks $905M = $3,257M, against net income attributable of $2,413M (135%). 2019: $2,367M plus $754M = $3,121M, against $2,698M (116%), and the 2019 figure includes the $556M pre-tax Bethlehem gain. Over the same years long-term debt rose from $9,344M (2017) to $12,422M (2019) and then $13,931M (2020). The company raised no equity. Shares outstanding fell from 789.5M (1 Jan 2018) to 763.8M (31 Dec 2020). The crisis was funded with debt: $1.5B of SCL notes in June 2020 and a $505M SCL revolver draw in Q1 2021.
- P35: The engine could not measure ROIC or WACC (both UNAVAILABLE) and measured CFROI at -7.3%. I computed returns from the consolidated GAAP Item 6 data.
- GAAP operating income over year-end total assets: 12.2% (2016, $2,502M/$20,469M), 16.7% (2017), 16.6% (2018), 15.9% (2019, $3,698M/$23,199M), -8.1% (2020, -$1,688M/$20,807M).
- Pre-tax operating income over year-end invested capital (total equity + debt - cash): 2019 $3,698M/($6,507M+$12,492M-$4,226M) = 25.0%; 2020 -$1,688M/($3,538M+$14,007M-$2,121M) = -10.9%.
- Weighted average interest rate: 4.5% in 2019 and 4.1% in 2020. The filing gives no rate for 2016-2018.
- The engine's 10-year median operating margin is 24.5%, against -46.7% in 2020.
- Revenue grew from $11,271M (2016) to $13,739M (2019), a 6.8% CAGR, but rose only 0.1% in 2019.
- Total equity fell from $6,507M (end-2019) to $3,538M (end-2020) and $3,177M (Q1 2021).
- P36: Cash flow and runway:
- Operating cash flow was $4,701M in 2018, $3,038M in 2019 (after a $969M MBS land premium recorded in operating activities) and -$1,312M in 2020.
- 2020 free cash flow of -$2.64B is a -6.6% yield on the $40.26B market cap.
- In Q1 2021, continuing operating cash flow of -$188M and capex of $291M gave -$479M for the quarter (Q1 2020: -$678M).
- At that rate, $2.07B of cash lasts about 4.3 quarters on its own. The engine's 3.14 quarters uses the 2020 burn. $3.94B of revolvers is also undrawn.

The engine reads total debt, debt/equity and cash/debt as UNAVAILABLE, so I took them from the filing:
- Cash/debt: $2.12B of cash against $14.01B of debt net gives 0.15 (Q1 2021: 0.14).
- Total debt/total equity: 3.96x (end-2019: 1.92x; Q1 2021: 4.55x).
- EBIT interest coverage: 6.7x in 2019, -3.1x in 2020.

Covenants:
- SCL debt is about $7.5B ($7.0B of notes plus about $0.5B of revolver). At the 4.0x covenant it needs about $1.88B of EBITDA. That is 59% of Macao's 2019 adjusted property EBITDA of $3,189M, against a Q1 2021 run-rate of $400M.
- MBS has about $3.05B of debt. At its 4.5x covenant it needs about $0.68B, against a $576M run-rate.
- P4: The Londoner and Grand Suites programme totals $2.2B. 2020 Macao capex was $1.06B, including $739M for the Londoner, and Q1 2021 added $238M more.

Return by segment in 2019, measured as adjusted property EBITDA over segment long-lived assets (non-GAAP, pre-D&A, same basis for each):
- Londoner: $726M/$3,591M = 20.2%
- Parisian: $544M/$2,203M = 24.7%
- Plaza/Four Seasons: $345M/$1,112M = 31.0%
- Venetian: $1,407M/$1,740M = 80.9%

In Q1 2021 the Plaza/Four Seasons made $70M on $170M of revenue (41.2%); this includes the Grand Suites, opened in October 2020. The Londoner made -$23M on $137M.

The Macao subconcession expires on 26 June 2022, less than 12 months after the analysis date. By contrast, the SGD 4.5B MBS Expansion sits under a concession that runs to 2036, with a duopoly protected until 2031.
- P5: The Las Vegas business is being sold for $6.25B: $4.0B in cash from VICI, $1.05B in cash from OpCo and a $1.2B seller loan.

On the same 2019 segment basis, Las Vegas earned $487M/$2,805M = 17.4%, against Macao $3,189M/$8,937M = 35.7% and MBS $1,661M/$5,063M = 32.8%. The Las Vegas segment also carried $206M of 2019 intersegment revenue, mostly royalties, which flatters its EBITDA.

The seller loan pays 1.50% for 2021-23, against the company's own weighted average borrowing cost of 4.4% in Q1 2021. The company also owes contingent support of up to $250M a year through 2023. Las Vegas adjusted property EBITDA was -$124M in 2020 and -$47M in Q1 2021.

**Sources**

- 10-K filed 2021-02-05, Filing text
- WACC Hurdle Rate Financial Model -- DERIVED_METRIC (computed by this engine, not quoted): The engine could not measure ROIC or WACC (both UNAVAILABLE) and measured CFROI at -7.3%. I computed returns from the consolidated GAAP Item 6 data.
- GAAP operating income over year-end total assets: 12.2% (2016, $2,502M/$20,469M), 16.7% (2017), 16.6% (2018), 15.9% (2019, $3,698M/$23,199M), -8.1% (2020, -$1,688M/$20,807M).
- Pre-tax operating income over year-end invested capital (total equity + debt - cash): 2019 $3,698M/($6,507M+$12,492M-$4,226M) = 25.0%; 2020 -$1,688M/($3,538M+$14,007M-$2,121M) = -10.9%.
- Weighted average interest rate: 4.5% in 2019 and 4.1% in 2020. The filing gives no rate for 2016-2018.
- The engine's 10-year median operating margin is 24.5%, against -46.7% in 2020.
- Revenue grew from $11,271M (2016) to $13,739M (2019), a 6.8% CAGR, but rose only 0.1% in 2019.
- Total equity fell from $6,507M (end-2019) to $3,538M (end-2020) and $3,177M (Q1 2021).
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Cost-of-equity inputs at 2021-06-30, needed to compute a WACC: equity beta against Hang Seng and STI benchmarks, the US 10-year Treasury yield, and ma (UNAVAILABLE)
- {"data": "Macao government re-tender framework or draft amendment to the gaming law: number of licences, concession tenure, asset-reversion and compensation ter (MISSING)
- {"data": "SCL covenant-defined consolidated adjusted EBITDA and leverage for Q2 2021, and the terms of any waiver extension beyond 1 January 2022", "question":  (MISSING)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Of Porter's five forces, the company stands out clearly on one: barriers to entry. Macao is a legal six-operator oligopoly, and Singapore is a licence duopoly to 2031. It stands out partly on a second, substitutes, because Macao is China's only legal casino market. Rivalry is oligopolistic and plays out through capex rather than price. The first-mover Cotai land, the connected-property cluster and a mass share of about 30% (claimed by management) all point to leadership, but none of these could be checked against other market participants. Mass customers have little bargaining power, while VIP promoters and premium credit players have some. The supplier is the licensing state, and its power is near-total: it takes about 39% of Macao GGR and can reprice on 26 June 2022. In normal conditions the company holds a strong pricing-power position, but the government grants it, shares it and has not yet shown it to be durable. When border access closed in 2020-21, room rates were cut by 9-45%, mall tenants got $272M of rent concessions, and the GAAP operating margin fell to -46.73%. Still open: operator-level confirmation of market share, a multi-year price history, and the Macao re-tender terms, which decide whether the moat is 'langlebig'.

**Evidence it rests on**

- P37: The law closes entry in both of the company's remaining markets. In Macao there are six operators: three concessionaires and three subconcessionaires, including the company. No new concession has been granted since 2002. In Singapore the CRA must keep the number of casino licences at two or fewer until 1 January 2031. MBS's gaming area is capped at 15,000 m2 (about 161,000 sq ft) and its machines at 2,500. It has been granted 500 of a further 1,000 machines. The filing calls Macao 'the only market in China to offer legalized casino gaming'. The subconcession excludes 'interactive gaming'. The substitutes the filing names are other casinos in South Korea, Malaysia, the Philippines, Australia and Cambodia, online gaming and cruise ships. It adds that Japan, Taiwan, Thailand and Vietnam may legalise gaming later. In 2019 occupancy was 91.3% to 99.8% across the five Macao properties and 97.6% at MBS. The barrier has an end date. The subconcession expires on 26 June 2022. Unless it is extended, the casinos and gaming equipment pass to the Macao government without compensation.
- P38: Market share, first-mover position and brand rest on management's word alone. Management claims SCL led the Macao operators in mass gaming win, with a five-year average share of about 30%. It also estimates that in Macao mass table revenue earns about four times the gross margin of VIP table revenue. As evidence of first-mover advantage, the filing says Sands Macao was 'the first U.S. operated Las Vegas-style casino in Macao' and that The Venetian Macao 'provided the foundation and cornerstone for the Cotai Strip'. The Venetian sits within a master-planned development of about 140 acres. The Parisian is physically connected to The Venetian and to The Plaza/Four Seasons. The Shoppes at Four Seasons connect to the Shoppes at Venetian. The dossier does not allow the share claim to be recomputed. Macao GGR was 60.44bn patacas (about $7.57B) in 2020, down 79.3%. The company reports only net casino revenue, which comes after commissions, discounts and complimentary allocations: $1,169M across the five Macao properties against $7,018M in 2019 (-83.3%). Gross and net figures are on different bases, so the share cannot be compared. The 10-Q adds that, under the sale agreements, the Las Vegas buyer will operate under the Venetian and Palazzo brands licensed to it.
- P39: In 2020-21 the company cut prices and still lost revenue. Hotel ADR in 2020 against 2019: MBS $313 vs $450 (-30.4%), Venetian Macao $197 vs $227 (-13.2%), Parisian $145 vs $159 (-8.8%), Sands Macao $157 vs $175 (-10.3%). Only Plaza/Four Seasons (+18.7%, including the Grand Suites opened in October 2020) and the Londoner (+2.5%) rose. Q1 2021 against Q1 2020: MBS $228 vs $417 (-45.3%), Venetian $157 vs $238 (-34.0%), Parisian $118 vs $169 (-30.2%). Mall tenants received $272M of rent concessions in 2020. At the Shoppes at Venetian, contractual base rent per sq ft rose to $302 from $277 (+9.0%), while trailing tenant sales per sq ft fell to $794 from $1,709 (-53.5%). Base rent therefore went from about 16% of tenant sales (277/1,709) to about 38% (302/794). Occupancy fell to 83.8% from 91.4%, and to 79.9% at March 2021. Rent concessions fell to $20M in Q1 2021 from $59M in Q1 2020. The engine measured a consolidated GAAP operating margin of -46.73%, against a 10-year median of 24.5%.
- P4: Customer bargaining power differs by channel. Mass players are fragmented individuals. VIP play reaches the company partly through gaming promoters. Commissions rebated to promoters reduce casino revenue, and the filing warns that promoters may negotiate higher commissions. In 2020, 24.0% of Macao table drop and 14.6% of MBS table drop was on credit. The consolidated provision for casino credit losses rose to 58.3% of gross casino receivables, from 32.3% in 2019; this covers all casino receivables, Las Vegas included. The filing attributes the higher provision to 'the aging of receivables for premium players at our Macao properties and Marina Bay Sands during 2020, as travel restrictions have limited the ability for patrons to redeem markers'. It adds that credit extended to promoters 'can be offset by the commissions payable to said gaming promoters'. The VIP channel shrank: 2020 Rolling Chip volume fell 85.3% at the Venetian, 96.9% at the Londoner, 80.5% at the Parisian, 72.7% at the Plaza, 70.4% at Sands Macao and 67.8% at MBS. Switching costs look thin: the loyalty-program liability was $68M at end-2020, about 0.5% of 2019 net revenue of $13.74B. Ultimately Beijing sets customer access: 'Policies and measures adopted from time to time by the Chinese government include restrictions imposed on exit visas granted to residents of mainland China for travel to Macao and Hong Kong.'
- P5: The government supplies the inputs the company cannot replace: the right to operate, the land and the dealer labour pool. In Macao the company pays a 35% special gaming tax and a 4% contribution on gross gaming revenue, both with no deduction for credit losses. On top comes an annual premium: 30M patacas fixed, plus 300,000 or 150,000 patacas per table and 1,000 patacas per machine, with a 45M-pataca minimum. Singapore levies a 15% casino tax (5% on premium players) plus 7% GST, moving to a tiered structure from 1 March 2022. Consolidated gaming taxes across all jurisdictions were $834M in 2020 and $3.98B in 2019. Macao land is held under concession, with rent the government may revise every five years. The filing requires that dealers be Macao residents. All six operators draw on that same pool, and the company kept its full staff through 2020.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "DICJ / operator-reported Macao GGR by concessionaire, split mass versus VIP, 2016 to Q2 2021 (Sands China, Galaxy, Wynn Macau, MGM China, Melco, SJM)" (MISSING)
- {"data": "Macao government gaming-law amendment or re-tender framework for the post-26 June 2022 concessions: licence count, tenure, gaming tax rate, asset-reve (MISSING)
- {"data": "Multi-year (2014-2019) ADR, RevPAR and mall base-rent history for the Cotai properties and MBS, with the same measures for Galaxy Macau and Resorts Wo (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- NOT_COMPUTABLE; the independent check: FLAGGED

**Conclusion**

The PEG cannot be computed. EPS was -$2.21 in 2020 and -$0.36 in Q1 2021, and there is neither consensus nor guidance, so the ratio does not exist. That is a finding about the company, not a data gap. The company has large earnings recovery potential: its operating margin sits at the 8th percentile of its own range, and Asian EBITDA runs at about 20% of 2019. Earnings cannot grow in bad years, though. In 2020 about 53% of the revenue loss reached operating income, because staffing and depreciation stayed while gaming tax, room, F&B and bonus costs fell. Before COVID the business was already at its operational limit, with Asian property EBITDA up only 1.7% in 2019 on near-full hotels. Beyond the recovery I take structural growth of 0-4% a year, and that rate is highly speculative. Inside the window it faces the lapse of the $0.26 tax exemption, Las Vegas support payments of up to $250M a year, higher interest and the June 2022 concession binary. On 2019 adjusted EPS the stock trades at 16.2x, and a PEG of 1 would need about 16% growth a year, so there is no PEG case for a long. What remains open is the timing of the recovery, its level relative to 2019, and the Macao renewal terms, which decide whether there is any growth at all.

**Evidence it rests on**

- P40: Diluted EPS was -$2.21 in 2020, against $3.50 in 2019. It was -$0.36 in Q1 2021 (-$0.28 from continuing operations). The four quarters Q2 2020 to Q1 2021 sum to about -$2.56 (-1.07, -0.74, -0.39, -0.36). The engine reads P/E, trailing 3-year EPS CAGR and PEG as UNAVAILABLE and flags NON_POSITIVE_EARNINGS. Forward P/E is UNAVAILABLE, and the Q1 2021 earnings release (8-K, 21 Apr 2021) gives no per-share outlook. The only positive per-share anchor in the dossier is 2019 adjusted EPS of $3.26. That figure is non-GAAP and includes Las Vegas and five months of Bethlehem. At $52.69 the stock trades at 16.2x it (52.69/3.26).
- P41: Before COVID the Asian assets ran at the operational limit. 2019 hotel occupancy was 95.9% at the Venetian, 96.8% at the Londoner, 97.2% at the Parisian, 91.3% at Plaza/Four Seasons, 99.8% at Sands Macao and 97.6% at MBS. Asian adjusted property EBITDA (segment, non-GAAP, same basis in both years) grew only from $4,769M in 2018 to $4,850M in 2019, +1.7%: Macao went from $3,079M to $3,189M (+3.6%) and MBS from $1,690M to $1,661M (-1.7%). Consolidated GAAP operating margin rose with sales, from 22.2% in 2016 to 27.2% in 2017 and 27.3% in 2018, then levelled off at 26.9% in 2019. Revenue grew at a 6.8% CAGR over 2016-2019, helped by the Parisian opening in September 2016. Two capacity projects remain. The first is the Londoner programme, $2.2B including the Grand Suites (289 suites, opened in October 2020). It comprises 600 Londoner Hotel suites opened in January 2021, 370 Londoner Court suites to open in 2021, and retail GLA rising from 525k toward about 600k sq ft. The second is the MBS Expansion (SGD 4.5B), which must be completed within eight years of April 2019; its construction-cost estimate is due 30 June 2021. On the same segment basis, Londoner adjusted property EBITDA was $726M in 2019 against -$184M in 2020, and $180M in Q4 2019 against -$34M in Q4 2020. In Q1 2021 it was -$23M, against roughly zero in Q1 2020, a quarter that included the property's casino closure from 5 to 26 February 2020.
- P42: In the 2020 bad year net revenue fell $10.13B (-73.7%), from $13.74B to $3.61B. Operating expenses fell only $4.74B (-47.2%), from $10.04B to $5.30B, and GAAP operating income went from $3,698M to -$1,688M. About 53% of the revenue loss reached operating income. In Macao, revenue fell $7.12B and adjusted property EBITDA $3.62B (about 51%). Part of the cost base did move with revenue. Gaming taxes fell $3.06B. Room expenses fell $173M and food and beverage expenses $331M, which the filing calls consistent with the fall in those revenues. Bonus and incentive expense fell $262M, and Singapore and US payroll subsidies cut payroll by $109M. Other parts did not move: staffing was held whole, and consolidated depreciation and amortization, Las Vegas included, was $1,160M against $1,165M (-0.4%). The dossier gives no total labour cost. Macao adjusted property EBITDA by quarter was -$312M in Q2 2020, -$233M in Q3, +$47M in Q4 and +$100M in Q1 2021, against $811M in Q4 2019. MBS earned $144M in Q1 2021, against $282M in Q1 2020. Annualised, Q1 2021 Asian property EBITDA ($244M x 4 = $976M) is about 20% of 2019's $4,850M. In Q1 2021 Macao earned $100M on $777M of revenue, against $67M on $814M in Q1 2020. That Q1 2020 base includes the 5-20 February 2020 casino closure and larger mall rent concessions, so the comparison is not clean.
- P4: Several per-share headwinds fall inside the three-year window:
- The Macao gaming income tax exemption ends with the subconcession on 26 June 2022. Per Note 10 it was worth $200M, or $0.26 per diluted share, in 2019.
- Singapore's casino tax moves to a tiered structure on 1 March 2022.
- Under the Las Vegas sale, the company owes contingent lease support of up to $250M a year through 2023, about $0.33 per share pre-tax at the cap. The $1.2B seller loan pays 1.50% for 2021-23.
- Q1 2021 interest cost was $158M, against $132M in Q1 2020, with weighted average debt of $14.34B against $12.48B.
- Unless the subconcession is extended, the casinos and gaming equipment revert to the government without compensation. Macao produced about 66% of 2019 Asian property EBITDA ($3,189M of $4,850M).
- P5: The share count fell 3.0%, from 788M in June 2018 to 764M in March 2021, through buybacks of $905M in 2018 and $754M in 2019, or about 1.1% a year. No shares were repurchased in 2020. The $916M remaining authorisation has been extended to November 2022. The LVSC revolver amendment limits dividends and other distributions through 2021 unless pro forma liquidity exceeds $1.0B. The SCL covenant waiver runs to 1 January 2022, and the dividend has been suspended since April 2020. The Las Vegas sale would bring about $5.05B in cash, with closing expected in Q4 2021.

**Sources**

- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Consensus diluted EPS for 2022E-2024E for the company, as of 2021-06-30 (Forward P/E reads UNAVAILABLE)", "question": "Welche PEG-Ratio (mit Wachstum  (UNAVAILABLE)
- {"data": "Macao gaming-law amendment or re-tender framework for the post-26 June 2022 concessions (licence count, tenure, gaming tax, asset reversion), and any  (MISSING)
- {"data": "Annual filed diluted EPS and Macao/MBS segment adjusted property EBITDA for 2009-2016, covering the 2014-2016 Macao GGR downturn", "question": "Ist au (UNAVAILABLE)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's fair value and DCF remain UNAVAILABLE. Using the debt the filing does disclose ($14.56B contractual), and proportionate net debt of $10.23-10.62B (the range reflects SCL's undisclosed share of the $1.30B non-U.S. cash), my assumption-based DCF gives about $45-61 per share. The $52.69 price is reached at a discount rate of about 7.7-7.75%. That price requires a full recovery to 2019 EBITDA by 2023, a Macao renewal on current terms and almost no risk premium. The SOTP agrees. Net of Las Vegas at its $6.25B mark (effectively about $5.6-6.25B after the seller-loan subsidy and the lease support), the market pays about 12x proportionate 2019 peak EBITDA after corporate cost (about 11.4x before it). That is the top of the company's own deal multiples (Bethlehem 10x, Las Vegas 12.5x on its contract benchmark), with no time discount and about 67x the Q1 2021 run-rate. The implied value is therefore not above the market cap, and there is no margin of safety in Homm's sense. Still open: the market value of the SCL stake and its cash, the Macao renewal terms that carry about $20-21B (roughly half) of equity value, normalized maintenance capex, and the timing of the recovery.

**Evidence it rests on**

- P43: DCF. The engine produced no DCF because 'total debt was not measured', but the Q1 2021 10-Q discloses the debt. Contractual long-term debt is $14.56B at a weighted-average interest rate of 4.4%. Continuing-operations unrestricted cash is $2.07B, of which $1.30B sits in non-U.S. subsidiaries (SCL and MBS). Of the debt, $7.505B sits in SCL, the 69.9%-owned subsidiary: $7.0B of senior notes plus $505M drawn on its revolver.

On a consistent proportionate basis, proportionate net debt is $14.56B minus the minority's 30.1% of SCL debt ($2.26B), minus the cash attributable to the company. The filing does not split SCL's cash from MBS's. The minority's share of SCL cash is therefore between zero and 0.301 × $1.30B = $0.39B, which puts proportionate net debt between about $10.23B and $10.62B. I use the conservative $10.62B and show the range.

Other inputs: market cap $40.26B at $52.69, about 764M shares; 10Y Treasury 1.49% on 2021-06-29 (FRED DGS10); asset beta 0.93.

The DCF is on a proportionate, continuing-operations basis. Assumptions:
- Macao and Singapore return to 2019 segment adjusted property EBITDA in 2023. That is MBS $1,661M plus 69.9% of Macao's $3,189M, less about $217M of recurring corporate cost (2019's $313M less the $96M nonrecurring legal settlement), or about $3.67B.
- Cash tax is about $250M, close to 2019 foreign current tax of $245M.
- Recurring capex is about $550M, from 2018 Macao and MBS capex on the same proportionate basis.
- Unlevered FCF is about $2.87B a year from 2023, growing 2% after that.
- 2021-22 FCF is about zero: Q1 2021 consolidated EBITDA was $244M against capex of $291M.
- The MBS Expansion and the rest of The Londoner are NPV-neutral.
- Las Vegas is valued at about $6.0B.

Results:
- At a mechanical WACC of about 7.1%, value is about $60-61 per share. That WACC uses an equity beta of 1.23 (0.93 relevered at gross D/E of 0.36), a 5.5% equity risk premium (my assumption), Ke of 8.3%, after-tax Kd of about 4.0% and E/V of 73%.
- At a risk-adjusted 8.5%, value is about $45-46.
- The $52.69 price is reached at a discount rate of about 7.7-7.75%.
- P44: M&A marks for the segments. Two of the company's own transactions price parts of the business.

Las Vegas, signed 2 March 2021:
- Headline price $6.25B: $4.0B cash from VICI, $1.05B cash from the Apollo-affiliated OpCo and a $1.2B seller loan.
- The seller loan bears 1.50% for 2021-2023. The parent's own senior notes range from 2.900% (2025) to 3.900% (2029).
- The company also writes Contingent Lease Support of up to $250M a year through 2023, against an EBITDAR benchmark of $286M for 2021 and $500M for 2022-23.
- The headline is 12.5x the $500M benchmark.

Sands Bethlehem, sold May 2019: net proceeds of $1,161M against 2018 Bethlehem adjusted property EBITDA of $116M, about 10.0x.

As Factor 6 found, the 2019 Las Vegas segment EBITDA of $487M included $206M of intersegment revenue. It is not on the benchmark's basis, so I do not compute a multiple on it.
- P45: SOTP and the multiple the market implies. Proportionate enterprise value is $40.26B market cap plus $10.23-10.62B proportionate net debt, or $50.49-50.88B. Taking out Las Vegas at its $6.25B headline leaves about $44.2-44.6B for Macao (at 69.9%), Marina Bay Sands and corporate. Against that:
- 2019 proportionate EBITDA after recurring corporate cost (about $3.67B) gives about 12.0-12.2x.
- 2019 proportionate segment EBITDA before corporate cost ($3.89B) gives about 11.4-11.5x.
- Q1 2021 annualized proportionate EBITDA gives about 67x. That is MBS $144M plus 69.9% of Macao's $100M, less $49M of corporate cost, or about $165M a quarter ($660M a year).

Applying the precedent multiples to 2019 post-corporate EBITDA, before any discount for recovery time:
- Bethlehem's 10x gives about $42.3-42.8 per share ($36.7B + $6.25B − $10.23-10.62B = $32.3-32.7B of equity).
- Las Vegas's 12.5x gives about $54.3-54.8 per share.
- P4: Intangible value off the balance sheet. The asset that carries the most value, the Macao gaming subconcession expiring 26 June 2022, is not on the balance sheet. Recorded intangible assets are only $25M (the Marina Bay Sands gaming licence). Net PP&E is $15.11B (72.6% of total assets) and leasehold interests in land are $2.26B.

Macao is 57% of proportionate 2019 segment EBITDA ($2,229M of $3,890M). To keep the bases matched, I value it with the multiple implied on segment EBITDA before corporate cost, 11.4-11.5x. That is the same as the ~12.1x post-corporate multiple applied to Macao EBITDA after its pro-rata 57% share (about $124M) of recurring corporate cost. The result is about $25.4-25.6B of EV.

Less the company's 69.9% share of SCL's $7.5B of debt ($5.25B), that leaves about $20.1-20.4B. The company's share of SCL's undisclosed cash adds at most about $0.9B, since SCL's cash is bounded by the $1.30B held in non-U.S. subsidiaries. Macao equity is therefore about $20-21B, or 50-53% of the $40.26B market cap. The 12% Macao gaming-profit tax exemption, which expires on the same date, was worth $200M of 2019 net income.
- P5: Asian malls. Retail is the most resilient asset in the SOTP that can be identified separately. Q1 2021 mall operating profit was $141M: Venetian $42M, Four Seasons $37M, Londoner $12M, Parisian $9M and MBS $41M. That includes a $6M Singapore grant and is net of $19M of rent concessions.
- Annualized, $564M is about 90% of the 2019 Asian mall NOI of $626M ($712M of mall revenue less $86M of mall-related expenses).
- Proportionate and annualized, it is about $444M: ((100 × 0.699) + 41) × 4.
- TTM tenant sales per square foot at Shoppes at Venetian were $940, against $1,709 in 2019.

**Sources**

- 10-Q filed 2021-04-23, 10-Q
- 8-K filed 2021-03-03, 8-K
- 10-K filed 2021-02-05, Item 1A: Risk Factors

**It lacked**

- {"data": "Sands China Ltd. (HKEX: 1928) market capitalisation at 2021-06-30 and SCL's standalone cash balance at 2021-03-31", "question": "Können einzelne Spart (MISSING)
- {"data": "Macao SAR government's renewal or re-tender framework for the gaming concessions expiring 2022-06-26: number of licences, gaming tax and contribution  (MISSING)
- {"data": "Engine DCF inputs (measured total debt and WACC), plus a company-disclosed split of capex into maintenance and growth and the remaining spend on the M (UNAVAILABLE)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

There are significant emerging catalysts, all within about 12 months, but the strongest one cuts both ways. The 26 June 2022 expiry of the Macao subconcession, whose renewal framework is still unpublished, carries roughly half the equity value (about $20-21B). The Las Vegas closing in Q4 2021 brings $5.05B of cash (12.5% of the market cap); it is already announced and removes the funding overhang rather than adding upside. Reopening is the positive external driver, but it is undated, and Factor 15's DCF band of $45-61 suggests it mainly defends the current price. Two dated negatives sit alongside: the covenant-waiver expiry at end-2021 (SCL run-rate leverage about 18.8x against a 4.0x covenant) and the AAEC trial ($12.04B claim, about 30% of the market cap, trial set from 16 June 2021). The engine's Q2-earnings catalyst must be judged against Q1 2021 continuing operations (-8.0% operating margin, $244M EBITDA), not FY2020's -46.7%. Dividend resumption is a board decision that the covenants allow, not a dated event. The company has no ten-bagger or spawner potential. Still open: the direction and date of the Macao framework, Q2 2021 visitation, the timing of an AAEC ruling and who bears it, ownership positioning, and the MBS Expansion cost estimate that fell due on the analysis date itself.

**Evidence it rests on**

- P46: The closing of the Las Vegas sale is the internal catalyst that already has a date. On 2 March 2021 the company agreed to sell The Venetian Resort and the Sands Expo for $6.25B in total: $4.0B in cash from VICI, $1.05B in cash from the Apollo-affiliated OpCo, and a $1.2B seller loan. The 10-Q expects closing in Q4 2021. The outside date is 2 December 2021, with two possible three-month extensions. In defined cases each purchaser owes a $150M termination fee.

Scaled against the company:
- The $5.05B cash leg is 12.5% of the $40.26B market cap and 2.4x the $2,074M of unrestricted cash in continuing operations.
- The full $6.25B price is 15.5% of the market cap.
- Held-for-sale net assets are $3,193M less $771M, or $2,422M. That implies a pre-tax gain of about $3.83B, before costs and before the fair value of the support agreement. Las Vegas Sands stockholders' equity is $2,673M.

The burn this cash would cover: Q1 2021 free cash flow was -$479M for continuing operations (operating cash flow -$188M, capex $291M) and -$22M for discontinued operations, about -$501M in total. That is roughly 24% below the ~$660M a quarter implied by the FY2020 figure of -$2.642B that the engine uses.
- P47: The strongest catalyst is external and has a date, but its direction is open. The Macao gaming subconcession expires on 26 June 2022, 361 days after the analysis date. The 12% Macao gaming-profit tax exemption and the dividend-tax substitution agreement end the same day.

The filing discloses the geographic mix the engine's hypotheses said was missing:
- Macao produced $3,189M of the $4,850M of 2019 Asian adjusted property EBITDA (65.8%). Marina Bay Sands produced $1,661M.
- Factor 15 put Macao equity at about $20-21B, or 50-53% of the market cap.
- The tax exemption was worth $200M of 2019 net income, about $5 a share in the DCF.

Unless the subconcession is extended, the casinos and gaming equipment pass to the government without compensation.
- P48: The engine's dominant catalyst, the Q2 2021 report due late July to mid-August 2021, is anchored on the wrong basis. The -46.7% GAAP operating margin is FY2020 and consolidated, and it includes both Las Vegas and the Q2 2020 shutdowns. The same-basis anchor is Q1 2021 continuing operations: an operating loss of $96M on net revenue of $1,196M (-8.0%), and adjusted property EBITDA of $244M.

The external driver behind that figure is still far from normal:
- Q1 2021 mainland visitation to Macao was -31.8% year on year, against a Q1 2020 that already contained a casino closure.
- Singapore arrivals were -97.4%.
- Macao adjusted property EBITDA was $100M against $811M in Q4 2019 (12%). MBS was $144M against $457M (32%).
- Continuing EBITDA runs at about 20% of the 2019 Asian quarterly average of about $1,213M.

Q2 2020 consolidated revenue was only $98M, so the year-on-year comparisons in the Q2 print will say little.
- P4: The covenant-waiver expiry is a dated event with a negative skew. The waivers run to 31 December 2021 for LVSC and MBS and to 1 January 2022 for SCL. On Q1 2021 run-rates, all three would breach their maximum leverage ratios. The ratios below use segment adjusted property EBITDA rather than each facility's defined EBITDA, so they are approximate.

| Entity | Debt | Q1 2021 EBITDA x 4 | Run-rate leverage | Covenant |
|---|---|---|---|---|
| SCL | $7.505B ($7.0B notes + $505M revolver draw) | $400M (Macao) | ~18.8x | 4.0x |
| MBS | ~$3.0B term + delayed draw | $576M | ~5.2x | 4.5x |
| Consolidated | $14.56B contractual | $976M | ~14.9x | -- |

The dividend is suspended, but neither credit agreement blocks a payment outright:
- The LVSC amendment permits distributions through end-2021 if pro-forma liquidity exceeds $1.0B.
- The SCL restriction applies while commitments exceed $2.0B (they do after the January 2021 increase) and leverage exceeds 4.0x. It lifts if, after the payment, SCL's cash plus undrawn facilities exceed $2.0B. At 31 March 2021 SCL had $2.0B undrawn before counting its own cash, which the filing does not split out of the $1.30B held by non-U.S. subsidiaries. The covenant headroom for an SCL dividend is therefore roughly SCL's own cash balance.

SCL nonetheless announced in February 2021 that it would not pay a final 2020 dividend. The 2019 dividend of $3.08 would yield 5.85% at $52.69.
- P5: The engine did not list the AAEC trial, but it is a dated legal catalyst. The Macao Judicial Court rescheduled the trial to begin on 16 June 2021, two weeks before the analysis date. AAEC raised its claim to 96.45 billion patacas, about $12.04B, which is 29.9% of the $40.26B market cap. The claim is against Las Vegas Sands (Nevada), LVSLLC and Venetian Casino Resort, LLC. Management says it is 'currently unable to determine the probability of the outcome of this matter or the range of reasonably possible loss', and no accrual is disclosed.

Points against the claim: the earlier US action was dismissed in 2010, and VML was removed as a party (AAEC's appeal of that is pending). The appeal against the court allowing the increased claim is also still pending.

**Sources**

- 10-Q filed 2021-04-23, 10-Q
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Macao SAR government's draft gaming-law amendment or re-tender framework for the concessions expiring 2022-06-26, with its scheduled publication date: (MISSING)
- {"data": "DICJ monthly Macao gross gaming revenue and DSEC mainland visitor arrivals for April-June 2021, Singapore Tourism Board visitor arrivals for Q2 2021,  (MISSING)
- {"data": "Institutional ownership and short interest as % of float at 2021-06-30, plus any disclosed intentions of the Adelson estate (56.6% holder) for its sta (UNAVAILABLE)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The business is understandable and high-quality. It leads Macao mass gaming, holds a protected Singapore duopoly to 2031, and earned property margins of about 40% before the pandemic on its retained Asian perimeter. It still fails Homm's Buffett test at this date. About 55% of historical EBITDA depends on a Macao subconcession that expires without compensation on June 26, 2022. The measured margin and FCF volatility (CV 1.25 and 8.06) rule out a predictable compounder, the remaining growth capex is concentrated in the not-yet-costed MBS Expansion, and at $52.69, about 16x peak 2019 adjusted EPS, there is no margin of safety or bargain price. On ownership, this is not a whole-company long, at most a small, stop-protected contrarian trade. A renewal-linked refinancing risk on about $7.1B of 2023-2025 maturities follows the 2022 expiry. Still open: the re-tender terms, a real post-sale valuation including the SCL minority, and Singapore's tax and capex figures, any of which could make this a long-term buy at a lower price or after a favourable renewal.

**Evidence it rests on**

- P49: From 2016 to 2020, Macao produced 55% of total adjusted property EBITDA, Singapore 35% and the U.S. 10%. The Macao gaming right is a subconcession that expires on June 26, 2022, less than 12 months after the analysis date of 2021-06-30. If it is not extended, the casinos and gaming equipment pass to the Macao government without compensation. Factor 9 found that the terms of the re-tender are not in the dossier.
- P50: The business is understandable, and its quality before the pandemic was real.
- Over the past five years SCL averaged about a 30% share of Macao mass table and slot win.
- Management estimates that mass tables earn about 4x the gross margin of VIP tables.
- Singapore is a legal duopoly: the CRA may not allow more than two casino licences before January 1, 2031.
- In 2019, consolidated adjusted property EBITDA was $5,389M on $13,739M of net revenue, a 39.2% margin. That figure is non-GAAP, on the 2019 segment basis, and includes Las Vegas and Bethlehem.
- For the business that remains after the sale, the 2019 segment figures are Macao $3,189M on $8,834M and MBS $1,661M on $3,101M. That is $4,850M on $11,935M, about 40.6%, on segment revenue before intersegment eliminations.
- Non-gaming draws in the retained Asian perimeter: about 2.7M sq ft of gross retail space once The Londoner is complete, and about 2.8M sq ft of Asian MICE and meeting space. The MICE total is my sum of The Venetian Macao (~1.2M), The Londoner (~369k), The Parisian (~63k) and Marina Bay Sands (~1.2M). The company-wide 5.2M sq ft figure includes about 2.3M sq ft in Las Vegas, which is being sold.
- P51: The engine measured extreme volatility in earnings and cash flow.
- Margin durability reads EXTREME_MARGIN_VOLATILITY (CV=1.25 over 12 years).
- The 2020 consolidated GAAP operating margin was -46.7%, against a 10-year median of 24.5%.
- Free cash flow reads HIGHLY_VOLATILE (CV=8.06; positive in 7 of 10 years), and 2020 FCF was -$2.64B.
- Capex kept running through the trough: $1.33B in 2020 and $291M in Q1 2021.
- The ~$2.2B anticipated total for The Londoner plus the already-completed Grand Suites at Four Seasons is a total project cost, and most of it has been spent. Capex at the Londoner and Four Seasons segments was $580M in 2019, $896M in 2020 and $243M in Q1 2021, about $1.72B in all. The forward Macao amount is therefore a fraction of $2.2B and is not disclosed.
- The large forward commitment is the MBS Expansion, with a project cost of about SGD 4.5B (about $3.3-3.4B). That cost is still being finalized, and the estimate is due to lenders by June 30, 2021.
- Q1 2021 adjusted property EBITDA from continuing operations was $244M. Annualized, that is about 20% of the 2019 Macao plus MBS figure of $4,850M, on the same segment basis.
- P4: The price already assumes full recovery.
- At $52.69 the stock has a market cap of $40.26B, a P/B of 15.06x and a P/S of 11.14x.
- On 2019 adjusted EPS of $3.26 (non-GAAP, from the January 2021 8-K, including Las Vegas), the stock trades at about 16.2x a pre-pandemic peak year.
- That 2019 EPS includes $0.26 per share from the Macao income-tax exemption, which ends with the subconcession.
- My own rough enterprise value is about $52.6B: $40.26B equity plus $14.45B debt (Q1 2021 carrying value) minus $2.07B cash. Less the $6.25B Las Vegas consideration ($5.05B cash plus a $1.2B note), that leaves about $46.4B.
- Against 2019 Macao plus MBS adjusted property EBITDA of $4,850M, that is about 9.6x. This is before corporate expense and excludes the market value of the 30.1% SCL minority, so the true attributable multiple is higher.
- The engine's margin of safety reads NO_REAL_VALUATION_AVAILABLE, and EV and forward P/E read UNAVAILABLE.
- P5: The engine's Altman Z is 1.53, in the Distress Zone, and cash runway at 2020 FCF burn is 3.14 quarters. Near-term default is still not the issue the Z-score suggests.
- At year-end 2020 the company had $2.12B of cash and $3.96B of revolver capacity. It also had $2.79B of delayed-draw capacity, usable only for MBS capex.
- The Las Vegas sale adds $5.05B of cash at closing.

The real exposure is the sequence of events.
- Within about 12 months of the analysis date, the covenant waivers end (December 31, 2021 for LVSC and MBS; January 1, 2022 for SCL) and the subconcession expires (June 26, 2022).
- The 2018 SCL credit facility has events of default tied to SCL's gaming operations.
- The maturity wall comes afterwards, over 2023-2025: $63M in 2022, then $1.86B in 2023 (mostly the $1.8B SCL notes due August 2023, about 14 months after expiry), $1.89B in 2024 and $3.36B in 2025. That is about $7.1B in total.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "The Macao government's framework for re-tendering the gaming concessions: amendments to Law 16/2001 covering the number of concessions, the gaming tax (MISSING)
- {"data": "A real point-in-time valuation: enterprise value including the market value of the 30.1% SCL minority, forward and normalized post-sale (ex-Las Vegas) (UNAVAILABLE)
- {"data": "Singapore's tiered casino tax schedule effective March 1, 2022; the MBS Expansion construction cost estimate and schedule due to lenders by June 30, 2 (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

A closely correlated counter-position exists. WYNN, at +0.84, explains about 71% of the stock's variance and faces the same June 26, 2022 Macao licence cliff, so it hedges the concession and China-policy risk that XLY cannot: XLY at +0.40 leaves about 92% of volatility unhedged, and the S&P correlation was not measured. Among the qualifying peers with a measured margin, WYNN alone was weaker in 2020 (-58.8% vs -46.7%; HGV unmeasured). It can therefore serve both of Homm's pair functions if Macao stalls, but in a reopening rally its higher operating leverage works against the short. MGM (-12.4%) is a poor short. Three things stay open. Correlation with a real book cannot be answered without the book; by proxy, the long diversifies US consumer holdings and concentrates Macao ones. Derivative hedges cannot be priced because IV and borrow are UNAVAILABLE. Singapore, about 35% of EBITDA, cannot be hedged with the measured peers, since only two Singapore licences exist and GENZ's mix is unknown, while the most precise candidates (Sands China, Genting Singapore, Galaxy) were never searched. Until these gaps close, the operative protection is small sizing and the stop below $42.58, and correlations must be re-estimated once the Las Vegas sale closes.

**Evidence it rests on**

- P52: No portfolio was supplied, so the correlation with other holdings can only be estimated from the engine's 252-day price correlations to 2021-06-30. Measured values: the consumer-discretionary sector ETF XLY +0.40; US regional operators PENN +0.32, CZR +0.54, BYD +0.54 and RRR +0.57; the gaming ETF GENZ +0.74; Macao-licensed peers WYNN +0.84 and MGM +0.74. The square of a correlation gives the share of the stock's return variance that name explains. XLY explains 0.40^2 = 16%, which leaves sqrt(1-0.16) = about 92% of the stock's standalone volatility after an XLY hedge. GENZ explains 0.74^2 = 55%. The stock's correlation with the S&P 500 was not measured, so how much an S&P hedge would remove cannot be computed here. Factor 4's measured inputs show this company is itself 6.99% of GENZ's net assets.
- P53: WYNN is the best-correlated counter-position at +0.84. It explains 0.84^2 = 71% of the stock's variance and leaves sqrt(1-0.7056) = about 54% of standalone volatility. The 10-K names Wynn Resorts (Macau) and MGM Grand Paradise among the six concession and subconcession holders, all of which are authorised only through June 26, 2022. The 252-day window still includes this company's Las Vegas operations. Under the 2 March 2021 agreements Las Vegas is being sold, with closing expected in Q4 2021. After the sale, US exposure shrinks to contingent support payments capped at $250M a year through 2023 plus the $1.2B seller loan, a maximum of about $1.7-1.8B, or about 4% of the $40.26B market cap.
- P54: FY2020 consolidated GAAP operating margins, all for fiscal years to 2020-12-31 and on the same basis:
- the company -46.7% (operating loss $1.69B on revenue of $3.61B, Las Vegas included)
- WYNN -58.8%
- MGM -12.4%
- CZR -12.6%
- PENN -11.5%
- BYD +0.7%
- RRR +7.5%
HGV, a qualifying name at +0.60, has no measured margin, because its SEC filings at the date carried no annual operating income and revenue. Of the four qualifying names, GENZ is an ETF, and WYNN and MGM are the only peers with a comparable margin. The dossier holds no peer balance sheets and no peer Q1 2021 Macao results.
- P4: The hedge search covered seven US-listed peers and two US ETFs. Singapore supplied 35% of adjusted property EBITDA over the previous five years, and Factor 10 found MBS at +$383M in 2020 against Macao's -$431M on the same segment basis. The 10-K states that Singapore has only two casino licences, held by this company and Resorts World Sentosa (Genting Singapore). None of the seven peer operators holds a Singapore casino licence. GENZ's geographic mix beyond the 6.99% in this company and the 19.0% in six other Resorts & Casinos names cannot be established, so whether it holds Genting Singapore is unknown. Sands China (69.9% owned, Hong Kong-listed) and Galaxy were not searched.
- P5: Options implied volatility, short interest % of float and borrow fee all read UNAVAILABLE. The engine has no option, borrow or short-interest data for the stock or for any peer. The VIX of 15.8 prices S&P 500 options, not this stock's or XLY's. The binding events are dated:
- covenant waivers end December 31, 2021 for LVSC and MBS, and January 1, 2022 for SCL;
- the subconcession expires June 26, 2022.
The company held no derivatives at year-end 2020; its $5.50B of interest-rate swaps expired in August 2020.

**Sources**

- Step 1 Archetype Classification (Long/Short Direction Determination) -- DERIVED_METRIC (computed by this engine, not quoted): No portfolio was supplied, so the correlation with other holdings can only be estimated from the engine's 252-day price correlations to 2021-06-30. Measured values: the consumer-discretionary sector ETF XLY +0.40; US regional operators PENN +0.32, CZR +0.54, BYD +0.54 and RRR +0.57; the gaming ETF GENZ +0.74; Macao-licensed peers WYNN +0.84 and MGM +0.74. The square of a correlation gives the share of the stock's return variance that name explains. XLY explains 0.40^2 = 16%, which leaves sqrt(1-0.16) = about 92% of the stock's standalone volatility after an XLY hedge. GENZ explains 0.74^2 = 55%. The stock's correlation with the S&P 500 was not measured, so how much an S&P hedge would remove cannot be computed here. Factor 4's measured inputs show this company is itself 6.99% of GENZ's net assets.
- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Option implied-volatility term structure and skew for the stock (and WYNN) for expiries past June 26, 2022, plus stock-borrow fees and short interest  (UNAVAILABLE)
- {"data": "252-day price correlation, borrow availability and liquidity of Sands China (1928.HK), Galaxy Entertainment (0027.HK), Genting Singapore (G13.SI) and  (MISSING)
- {"data": "Wynn Resorts' Q1 2021 Macao segment adjusted property EBITDA, net debt and liquidity runway, its Macao vs US segment mix, and HGV's FY2020 operating i (MISSING)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Owner alignment sits almost entirely with the controlling Adelson family (about 57%; $342M of the $603M 2020 dividend). The hired executives own only about 0.1% outright and hold near-the-money options, and Form 4 data show neither buying nor dumping, so there is no smart-money signal. The accounts look consistent and conservative: clean Deloitte audit and ICFR opinions, a Sloan ratio of -1.8%, and 58.3% of gross casino receivables reserved. The cautions are that reserve releases will flatter recovery EBITDA, that the MD&A claims no derivative use while the notes disclose $5.50B of hedges that cut 2020 interest by $53M, and that Beneish is unavailable. The real concerns are governance and transparency. The 2021 pay redesign raises the at-risk share and removes walk-rights, but it also roughly doubles target pay, quadruples severance and keeps gross-ups. Outside holders appear to have rejected the disclosed pay by about 4:1, which a controlled company can ignore. A class action alleges Singapore-compliance misstatements at MBS, the largest earnings contributor ($144M of $244M in Q1 2021), ahead of the April 2022 licence renewal, and the filing does not describe the underlying matter. Still open: the insiders' and the estate's trading and intentions, the substance of the MBS allegation, the undisclosed 2021 pay thresholds, and independent employee ratings.

**Evidence it rests on**

- P55: The Adelson family (the Principal Stockholders) owned about 57% of the common stock at 31 Dec 2020. The proxy gives 433,055,268 shares (56.6%) on 15 Mar 2021, after the founder died on 11 Jan 2021. Of this, the founder's estate held 67,246,625 shares (8.8%), and Dr. Miriam Adelson, appointed the estate's Special Administrator, held 43.3%. Of the $603M common dividend paid on 26 Mar 2020, $342M (56.7%) went to the family. The 12 current executives and directors together report 4,013,499 shares (<1%). That count includes 3,251,567 options exercisable within 60 days and 15,323 unvested restricted shares, so they own only about 0.75M shares outright (about 0.1%, about $39M at $52.69). CEO Goldstein holds 137,057 shares and 4.75M options: 2.25M at $56.11, out of the money at $52.69, and 2.5M granted in Nov 2018 at $50.33. The engine's Form 4 read finds neither cluster buying nor dumping. The company bought back no shares in 2020, although $916M of authorisation remained and was extended to Nov 2022. Related-party flows are small. In 2020 the company paid $5M for use of the principal stockholder's aircraft and yacht and charged him $18M for his personal use of company aviation. MBS paid $3.1M for use of a family-owned luxury ship.
- P56: No NEO received a 2020 cash bonus. The EBITDA target was $4.66B and actual consolidated adjusted property EBITDA was -$172M. Founder-CEO Adelson's 2020 total was $11.34M: $5.0M salary, $1.0M options, $4.11M security and $0.70M medical support.

The March 2021 agreements run to 1 Mar 2026. The proxy says they shift pay mix:
- Goldstein's salary falls from $4.5M to $3.0M.
- Target bonus rises from 100% to 200% of salary ($6.0M).
- A new target annual RSU award of 325% ($9.75M) starts in 2022, based on the prior year's criteria and vesting over three years.
- A one-time grant of 150,000 RSUs is added.
- At-risk pay at target rises from about 50% of target pay ($9.0M) to about 84% ($15.75M of $18.75M).
- Metrics are expanded to include ESG as well as financial performance.
- Walk-rights are removed, and change-in-control severance is now double-trigger.

Other terms rise or stay generous:
- Target pay was benchmarked against the 75th peer percentile.
- The bonus pays 85% of target at threshold and is capped at 115%. The 2021 metrics and thresholds are not disclosed.
- Severance without cause rises from 12 months' salary ($4.5M) to 2x salary plus target bonus ($18.0M) plus accelerated vesting. For Dumont it rises from $1.2M to $7.5M.
- Goldstein's equity vests in full on any termination after the term ends. This term is new.
- Income-tax gross-ups are not new for Goldstein: he received tax reimbursement for personal aircraft use ($60,001 in 2020). They now also cover security and first-class travel, and are newly granted to Dumont.

At the 13 May 2021 meeting, say-on-pay passed with 484,783,707 votes for and 203,413,833 against. The compensation committee members drew heavy withhold votes: Koppelman 193,219,880, Levi 186,611,945 and Chau 154,817,497, against 3,129,920 for Jamieson. The family said it would vote with the Board. If its 433,055,268 shares were all voted for, unaffiliated support was about 20% for say-on-pay (51.7M for, 203.4M against). Unaffiliated support for the directors was about 24% for Koppelman, 27% for Levi and 39% for Chau.
- P57: Deloitte (auditor since 2013) issued unqualified opinions on the 2020 statements and on ICFR on 5 Feb 2021. The only critical audit matter was the valuation of casino receivables. The casino credit-loss provision rose to 58.3% of gross casino receivables from 32.3%. Gross casino receivables were $527M and the total provision $314M; credit-loss expense was $99M against $30M in 2019. The engine's Sloan accrual ratio is -1.8% (Normal), and the Beneish M-Score is UNAVAILABLE. No restatement is disclosed.

The filing contradicts itself on derivatives. The MD&A's off-balance-sheet paragraph states that the company has not engaged in any derivative transactions. Note 2, however, discloses $5.50B notional of interest-rate swaps designated as fair-value hedges of the SCL notes. These ran until August 2020 and reduced interest expense by $53M in 2020 ($23M in 2019). The Q2 2020 earnings release credited them for cutting the borrowing cost to 3.6% from 4.7%.

In Q1 2021, continuing-operations credit-loss expense fell to $4M from $14M, which the 10-Q attributes to collection of previously reserved patron balances. Adjusted property EBITDA keeps the same definition and is reconciled to net loss each period. Prior-year hold-normalized and discontinued-operations figures were recast. Mall base rent per sq ft is stated excluding rent concessions, but the $272M of 2020 concessions is disclosed mall by mall.
- P4: A securities class action was filed on 22 Oct 2020; Goldstein was added in the amended complaint of March 2021. It alleges misleading statements about MBS operations, Singapore compliance and disclosure controls from 27 Feb 2016 to 15 Sep 2020. A stayed derivative suit names 11 current and former directors and officers. In both, management says it cannot determine the probability or the range of loss. Neither the 10-K nor the Q1 2021 10-Q describes the Singapore matter underlying the allegation. The company's history includes an SEC civil settlement on 7 Apr 2016 and a DOJ non-prosecution agreement on 19 Jan 2017, with reporting obligations to Jan 2020. Under the Singapore Act, the regulator can fine an operator up to 10% of the prior year's gross gaming revenue for a serious breach. The MBS casino licence term expires in April 2022. MBS was the largest earnings contributor in 2020: $383M of adjusted property EBITDA. The only other positive segment was The Plaza Macao and Four Seasons at $33M; the Macao total was -$431M. In Q1 2021, MBS supplied $144M (59%) of the $244M; The Venetian Macao ($82M) and The Plaza ($70M) were also positive.
- P5: The company employs about 46,000 people, 44,500 of them full time. It kept staffing through 2020 without furloughs or layoffs. Payroll was offset by $109M of Singapore Job Support Scheme and US CARES Act credits, and bonus and incentive expense fell by $262M. The Macao government requires certain casino roles, including dealers, to be filled by Macao residents. The 10-K reports that certain unions have used confrontational and obstructive tactics at some properties. The culture evidence in the dossier is self-reported (employer awards and ESG rankings cited in the proxy). No Glassdoor, Kununu or other employee-rating data is present, so the consistency of ratings over time cannot be checked.

**Sources**

- 10-K filed 2021-02-05, Item 1A: Risk Factors
- DEF 14A filed 2021-03-31, DEF 14A
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Transaction-level SEC Form 4 filings, Jan 2020 to Jun 2021, for Goldstein, Dumont, Hyzak, Hudson, the directors, the Estate of Sheldon G. Adelson and  (MISSING)
- {"data": "Singapore Casino Regulatory Authority disciplinary records for Marina Bay Sands 2016-2021, the event behind the 15 Sep 2020 end of the class period, a (MISSING)
- {"data": "Glassdoor or Kununu employee rating history 2016-2021 for Las Vegas Sands, Sands China and Marina Bay Sands (overall rating, CEO approval, review coun (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The margin is at a cyclical, policy-induced low (Tiefpunkt), not a peak. The FY2020 GAAP margin of -46.7%, against a 24.5% 10-year median, is operating leverage on a partly fixed cost base. Gaming tax, room, F&B and G&A costs flexed, but less than revenue, while staffing and roughly $1.16B of D&A did not, so about 53% of lost revenue reached operating income. About $371M of bonus cuts and wage subsidies flattered that margin and will reverse. Macao plus MBS segment margin recovered to 20.3% by Q1 2021, but on a hold-normalized basis it slipped from 20.2% to 17.0%. Structurally, the Las Vegas sale, the VIP-to-mass shift and mall rents help only modestly on a like-for-like basis (40.6% against 39.2% 2019 adjusted EBITDA). The GAAP recovery anchor is therefore the roughly 27% earned in 2018-2019, reduced for higher D&A and two government squeeze triggers: Singapore's tiered tax from 1 March 2022 and the Macao concession reset on 26 June 2022. Left open: whether the company has better normalized margins than its Asian peers (its FY2020 rank of sixth of seven reflects geography) and what the post-sale GAAP margin history looks like.

**Evidence it rests on**

- P58: The margin is at a cyclical trough (Tiefpunkt). On a luck-adjusted basis, the recovery stalled between Q4 2020 and Q1 2021.

GAAP, consolidated, including Las Vegas:
- FY2020 operating margin: -46.7% (operating loss $1,688M on revenue of $3,612M).
- 2019: 26.9% ($3,698M / $13,739M). 2018: 27.3%. Engine 10-year median: 24.5%.
- Revenue fell $10,127M from 2019 to 2020; this includes $227M from the sale of Sands Bethlehem. Operating expenses fell $4,741M. Operating income fell $5,386M, so about 53% of each lost revenue dollar reached GAAP operating income.

Which costs flexed:
- Gaming taxes: -$3.06B.
- Room expense: -$173M (-39.0%), against room revenue -71.6%.
- F&B expense: -$331M (-47.2%), against F&B revenue -68.5%.
- Convention, retail and other: -$155M.
- G&A: -$409M.
- D&A did not flex: $1,160M in 2020 against $1,165M in 2019, i.e. 32.1% of revenue against 8.5%.

Quarterly path, Macao plus Marina Bay Sands segment adjusted property EBITDA (non-GAAP, same basis each quarter):
- Q2 2020: -$425M on $70M of revenue.
- Q3 2020: -36.1% (-$163M on $452M).
- Q4 2020: 18.7% ($191M on $1,020M).
- Q1 2021: 20.3% ($244M on $1,203M).

Hold-normalized, using the 8-K reconciliations: the margin fell from 20.2% in Q4 2020 ($216M on about $1,067M) to 17.0% in Q1 2021 ($191M on about $1,123M). Here I assume the hold revenue adjustment applies to segment revenue. Marina Bay Sands alone fell from 42.0% to 29.6% on the same basis, and the filings give no reason for the drop.

Q1 2021 Rolling Chip win rates were above the 3.15-3.45% expected range: 4.43% at The Venetian Macao, 5.93% at the Plaza and 5.59% at MBS. That luck added $53M of the $244M.

The Q1 2021 continuing-operations GAAP operating margin was -8.0% (-$96M on $1,196M). It excludes Las Vegas and covers one quarter, so it cannot be compared with the engine's -46.7%.
- P59: About $371M of the 2020 cost base was one-off relief that reverses in a recovery:
- Bonus and incentive expense fell $262M because performance criteria were missed.
- The Singapore Job Support Scheme and the US CARES Act Employee Retention Credit together reduced 2020 payroll by $109M. The filing does not split this between Singapore (continuing) and the US (being sold).

The $371M equals about 10.3pp of 2020 revenue of $3,612M. Without it, the -46.7% GAAP margin would have been about -57%.

The March 2021 employment agreements reset executive targets upward. Goldstein's target bonus is 200% of a $3.0M base, with an RSU opportunity of 325%. Dumont's is 200% plus 200%.
- P60: On a like-for-like basis, the post-sale mix lifts the margin only modestly.

2019 segment adjusted property EBITDA margins (non-GAAP):
- Macao: 36.1% ($3,189M / $8,834M).
- Marina Bay Sands: 53.6% ($1,661M / $3,101M).
- Las Vegas: 26.8% ($487M / $1,818M). This overstates Las Vegas's stand-alone margin because it includes $206M of intersegment revenue.

Macao plus MBS together earned 40.6% ($4,850M / $11,935M), against 39.2% consolidated on the same basis ($5,389M / $13,739M). Removing Las Vegas is worth about +1.4pp on that measure.

The filing warns that adjusted property EBITDA is not a substitute for operating income. The 2019 gap between the two was 12.3pp: 39.2% against a 26.9% GAAP margin, or $1,691M. It is made up of:
- D&A: $1,165M (8.5% of revenue).
- Corporate: $313M (2.3%).
- Loss on disposal: $90M.
- Leasehold amortization: $51M.
- Pre-opening: $34M.
- Development: $24M.
- Stock compensation: $14M.

Within the remaining business:
- Management estimates that mass tables earn about four times the VIP gross margin.
- VIP is shrinking relative to mass. In Q1 2021 against Q1 2020, Rolling Chip volume fell 45.8% at The Venetian Macao, 94.0% at the Parisian and 77.2% at MBS, while Venetian Non-Rolling Chip drop rose 11.1%.
- Malls held up better: 2020 mall revenue fell 46.8% against a 76.9% fall in casino revenue. In Q1 2021 the malls produced $156M of revenue (13.0% of the total), at a 90.4% mall operating profit margin per the 8-K. That margin is on a mall-NOI basis, which excludes D&A and G&A.
- Rent concessions fell to $20M in Q1 2021 from $59M in Q1 2020 (10-Q lessor table). Future minimum mall rents are $1,940M.
- P4: The strongest party able to trigger a margin squeeze is the government, and both governments have dated triggers in 2022.
- **Singapore:** casino tax rates are frozen only until 1 March 2022. They then move to a tiered structure whose rates the dossier does not give. They fall on MBS, the highest-margin asset at a 53.6% segment margin in 2019.
- **Macao:** the subconcession and the 12% corporate-tax exemption on gaming profits both expire on 26 June 2022. Under the 2002 regime, casinos and gaming equipment revert without compensation if there is no extension. The filing also says the 4% contribution on GGR 'may be subject to change in the future'. The tax exemption was worth $200M of net income in 2019 and $184M in 2018. It affects net margin, not operating margin.
- **Input costs:** a weaker squeeze lever. Factor 8 found that gaming tax was 39.6% of 2019 operating expenses, while the commodity input index (+19.0% YoY) reaches the company mainly through capex.
- P5: Against peers, the company's FY2020 consolidated GAAP operating margin of -46.7% ranks sixth of seven, against a peer median of -12.0%.
- Only WYNN, the other operator heavily exposed to Macao, was worse, at -58.8%.
- The US regional operators did far better: RRR +7.5%, BYD +0.7%, PENN -11.5%, MGM -12.4%, CZR -12.6%.
- The dossier gives no pre-pandemic peer margins and no Macao or Singapore operators other than WYNN.

Price competition for scarce visitors shows in Q1 2021 ADR against Q1 2020:
- **The Venetian Macao:** $157 against $238 (-34.0%), with occupancy up to 47.2% from 39.2%.
- **The Parisian Macao:** $118 against $169 (-30.2%), with occupancy up to 46.7% from 40.3%.
- **Marina Bay Sands:** $228 against $417 (-45.3%).
- **Plaza and Four Seasons:** $432 against $329, as the luxury suites held rate.

ADR includes complimentary rooms, so these declines combine discounting with comping.

Capacity is growing on all sides. The company is adding 600 Londoner suites, about 370 Londoner Court suites and 289 Grand Suites, and competitors have announced new Cotai capacity. Liquidity at 31 March 2021 was $2.07B of cash plus $3.94B of undrawn revolvers.

**Sources**

- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "FY2019 GAAP operating margins and adjusted property EBITDA margins for the Macao and Singapore peers: Galaxy Entertainment, Melco Resorts, SJM Holding (MISSING)
- {"data": "Singapore tiered casino tax schedule effective 1 March 2022 under the Second Development Agreement, and the Macao SAR concession re-tender terms (tax  (MISSING)
- {"data": "Segment-level depreciation and a 2011-2020 continuing-operations (ex Las Vegas) GAAP operating margin history, plus Q2 2021 Macao and MBS hold-normali (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

The engine's CRV is UNAVAILABLE. From the evidence, at $52.69 with a stop at $42.00 the bottom-up CRV is about 0.7-0.8:1 to Factor 15's best-case $60-61 DCF and only 1.3:1 to the $66.77 52-week high. A 3:1 would need $84.76, about 18.7x peak 2019 EBITDA against precedents of 10-12.5x, so Homm's threshold is not met. Gap risk from the AAEC ruling (trial set from June 16, 2021) and the June 26, 2022 concession expiry makes the real downside larger than the stop implies. The only route to 3:1 is an entry near $46.50-46.75 with renewal terms not turning adverse. Homm's second question, how the CRV is spread across the portfolio, cannot be answered because no portfolio is in the evidence.

**Evidence it rests on**

- P61: The engine's target, stop and CRV all read UNAVAILABLE, so the ratio below is my own, built from earlier steps' evidence. Price is $52.69 and the 52-week range is $42.58-$66.77. The stop is $42.00, just below the 52-week low. That level is also where Factor 15's 10x Bethlehem precedent puts value ($42.3-42.8). It risks $10.69 a share, or 20.3%. The highest value any earlier step built from evidence is Factor 15's DCF of $60-61 at a 7.1% WACC. That DCF assumes 2019 EBITDA returns in full by 2023 and the Macao subconcession renews on current terms. Reward to $61 is $8.31, which gives 0.78:1 (0.68:1 to $60). Taking the 52-week high of $66.77 as the target instead gives $14.08 of reward and still only 1.32:1. A 3:1 with this stop needs $84.76, a 61% gain. That price means about $64.8B of equity, $75.0-75.4B of proportionate EV, and $68.7-69.1B left for the Asian assets after Las Vegas at $6.25B. That is about 18.7-18.8x 2019 proportionate post-corporate EBITDA ($3.67B), against the company's own deal multiples of 10x (Bethlehem) and 12.5x (Las Vegas).
- P62: Tightening the stop does not fix the ratio. A 3:1 to the 52-week high of $66.77 needs a stop at $48.00: risk $4.69 (8.9%) against reward $14.08. A 3:1 to the $61 DCF top needs a stop at $49.92 (-5.3%). Inside the past year the stock traded across a $24.19 range, 46% of the current price. At $66.77 the market priced the Asian business at about 15.0-15.1x 2019 proportionate post-corporate EBITDA ($51.0B of equity, plus $10.23-10.62B of proportionate net debt, less Las Vegas at $6.25B, gives $55.0-55.4B). That is above both the 10x and 12.5x precedents and above Factor 15's DCF band of $45-61.
- P63: The AAEC case raised its claim to 96.45 billion patacas, $12.08B at the 10-K date and $12.04B in the Q1 2021 10-Q. That is about $15.76 a share, or 30% of market cap. The trial was set to begin on June 16, 2021, 14 days before the analysis date. Management states it is 'unable to determine the probability of the outcome of this matter or the range of reasonably possible loss'. Factor 7's tail scenario, a market crash combined with adverse concession terms or an adverse ruling, puts the stock near $34.
- P4: With the $42.00 stop held fixed, a 3:1 to the $61 DCF top needs an entry of $46.75 (61 - 46.75 = 14.25 = 3 x 4.75). To the $60 DCF value it needs $46.50. That is about 11-12% below the current price, near the bottom of Factor 15's band ($45-46 at an 8.5% discount rate). The $60-61 target itself depends on the subconcession renewing on current terms. Factor 15 put about $20-21B, roughly $26-27 a share, of equity value on that subconcession. Under the 2002 regime the casinos revert without compensation if it is not extended on June 26, 2022.

**Sources**

- Yahoo Finance Real-Time Quote / Market Price -- DERIVED_METRIC (computed by this engine, not quoted): The engine's target, stop and CRV all read UNAVAILABLE, so the ratio below is my own, built from earlier steps' evidence. Price is $52.69 and the 52-week range is $42.58-$66.77. The stop is $42.00, just below the 52-week low. That level is also where Factor 15's 10x Bethlehem precedent puts value ($42.3-42.8). It risks $10.69 a share, or 20.3%. The highest value any earlier step built from evidence is Factor 15's DCF of $60-61 at a 7.1% WACC. That DCF assumes 2019 EBITDA returns in full by 2023 and the Macao subconcession renews on current terms. Reward to $61 is $8.31, which gives 0.78:1 (0.68:1 to $60). Taking the 52-week high of $66.77 as the target instead gives $14.08 of reward and still only 1.32:1. A 3:1 with this stop needs $84.76, a 61% gain. That price means about $64.8B of equity, $75.0-75.4B of proportionate EV, and $68.7-69.1B left for the Asian assets after Las Vegas at $6.25B. That is about 18.7-18.8x 2019 proportionate post-corporate EBITDA ($3.67B), against the company's own deal multiples of 10x (Bethlehem) and 12.5x (Las Vegas).
- Discounted Cash Flow Intrinsic Value Schedule -- DERIVED_METRIC (computed by this engine, not quoted): Tightening the stop does not fix the ratio. A 3:1 to the 52-week high of $66.77 needs a stop at $48.00: risk $4.69 (8.9%) against reward $14.08. A 3:1 to the $61 DCF top needs a stop at $49.92 (-5.3%). Inside the past year the stock traded across a $24.19 range, 46% of the current price. At $66.77 the market priced the Asian business at about 15.0-15.1x 2019 proportionate post-corporate EBITDA ($51.0B of equity, plus $10.23-10.62B of proportionate net debt, less Las Vegas at $6.25B, gives $55.0-55.4B). That is above both the 10x and 12.5x precedents and above Factor 15's DCF band of $45-61.
- Institutional Risk-Reward Payoff Engine -- DERIVED_METRIC (computed by this engine, not quoted): The AAEC case raised its claim to 96.45 billion patacas, $12.08B at the 10-K date and $12.04B in the Q1 2021 10-Q. That is about $15.76 a share, or 30% of market cap. The trial was set to begin on June 16, 2021, 14 days before the analysis date. Management states it is 'unable to determine the probability of the outcome of this matter or the range of reasonably possible loss'. Factor 7's tail scenario, a market crash combined with adverse concession terms or an adverse ruling, puts the stock near $34.

**It lacked**

- {"data": "The investor's portfolio holdings, asset-class weights and the CRV and stop of each position", "question": "Wie verteilt sich das CRV innerhalb meines (MISSING)
- {"data": "Options implied volatility, skew and put-spread prices on the stock at 2021-06-30", "question": "Beläuft sich mein Chancen-Risiko-Verhältnis in Angesi (UNAVAILABLE)
- {"data": "Macao SAR renewal or re-tender framework for the gaming concessions expiring 2022-06-26 (number of licences, gaming levy, 12% tax exemption, investmen (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Scenario probabilities can be stated but not calculated. The scenario values can be built from the filing (DCF $45-61, the 10x Bethlehem floor of $42.3-42.8, the AAEC claim at about $15.76 a share). The weights cannot, because the engine's payoffs, implied volatility and the Macao framework are all unavailable, and management itself gives no AAEC probability. The thesis works only if renewal comes on near-current terms (about 55%) and EBITDA recovers to 2019 levels by 2023 (about 45%), which gives a joint probability of about 25%. Hold-normalized EBITDA fell from $216M to $191M between Q4 2020 and Q1 2021, so the recovery has no date. Weighted conservatively, the risk-adjusted CRV is about 0.3:1 (expected value -9%, about $47.92), and even a generous weighting gives only about 1.9:1. At $52.69, 3:1 would need a 70-87% probability of success, so Homm's threshold fails. Still open: the renewal terms, Q2 2021 visitation, the AAEC ruling, and market-implied probabilities. Together with a $46.75 entry, these would decide whether the 50% hurdle at that price can be cleared.

**Evidence it rests on**

- P64: The thesis works only if two state decisions go right at the same time. Factor 15 found that $52.69 is reached only if three things hold together: 2019 EBITDA returns by 2023, the Macao subconcession is renewed on current terms, and the discount rate is about 7.7%. On renewal, the filing shows a record of cooperation. In August 2018 the Macao government extended the 12% gaming-profit tax exemption to 26 June 2022, and in April 2019 it signed the dividend-tax substitution agreement (38 million patacas a year) to the same date. It collects a 35% special gaming tax plus 4% contributions. Market GGR was 60.44bn patacas ($7.57B) in 2020, down 79.3%, which puts 2019 at about $36.6B, so the public take at the 2019 level is about $14.3B a year. Against renewal: the company 'cannot assure' renewal 'on terms favorable to us or at all'; if the subconcession is not extended, the casinos revert without compensation; and the dossier contains no renewal framework 361 days before expiry.
- P65: On a hold-normalized basis, the recovery leg shows no momentum. Reported Macao adjusted property EBITDA rose from $47M in Q4 2020 to $100M in Q1 2021. Hold-normalized, it moved only from $70M to $75M, because Q1 rested on a 5.93% Rolling Chip win at The Plaza Macao and Four Seasons Macao against the 3.15-3.45% the company expects. Marina Bay Sands went from $146M to $116M hold-normalized, so continuing hold-normalized EBITDA fell from $216M to $191M. That is 15.8% of the 2019 Asian quarterly average of $1,212.5M ($3,189M plus $1,661M, divided by four). In Q1 2021, mainland visitation to Macao was still down 31.8% and Singapore visitation was down 97.4%.
- P66: The engine's payoff-if-right and payoff-if-wrong both read UNAVAILABLE, so I built scenario values from earlier steps' evidence, measured from $52.69.
(1) Bull, 25%: renewal close to current terms and 2019 EBITDA by 2023. Value $61, Factor 15's DCF at 7.1%: +15.8%.
(2) Base, 35%: one leg falls short. Either the exemption is lost or obligations rise, or recovery slips into 2024. Value about $48, between Factor 15's $45-46 at 8.5%, its time-discounted 12.5x case of about $46, and the roughly -$5 cost of losing the exemption: -8.9%.
(3) Bear, 28%: materially worse terms or a recovery that stalls through 2022. Value $42.50, at the 10x Bethlehem SOTP of $42.3-42.8 and the 52-week low of $42.58: -19.3%.
(4) Tail, 12%: non-extension, an unstayed adverse ruling in the AAEC case ($12.04B claim, about $15.76 a share, trial set to start 16 June 2021), or renewed closures. Value $33: -37.4%.
Weighted upside is 3.95 points. Weighted downside is 3.12 + 5.40 + 4.49 = 13.01 points. Expected value is -9.1%, or about $47.92. For the AAEC tail weight, management itself gives no probability.
- P4: Break-even probabilities for a risk-adjusted 3:1, using a two-state model with Point 21's $42.00 stop (risk $10.69, 20.3%):
- At $52.69 with a $61 target (reward $8.31), success needs p >= 3 x 10.69 / (8.31 + 3 x 10.69) = 79.4%.
- With the $66.77 52-week high as target (reward $14.08), it needs 69.5%.
- If an AAEC or concession gap takes the stock through the stop to about $34 (loss $18.69), it needs 87.1%.
- At Point 21's entry of $46.75 (risk $4.75, reward $14.25 to $61), it needs p >= 50%.
At my ~25% estimate, the two-state risk-adjusted CRV is 0.26:1 at $52.69 and 1.0:1 at $46.75. If renewal were confirmed benign and the recovery leg alone remained at 45%, the $46.75 entry would give 0.45 x 14.25 / (0.55 x 4.75) = 2.45:1.

**Sources**

- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 8-K filed 2020-07-22, EX-99.1
- 10-K filed 2021-02-05, Filing text

**It lacked**

- {"data": "Macao SAR government's renewal or re-tender framework for the gaming concessions expiring 2022-06-26: number of licences, special gaming tax and contr (MISSING)
- {"data": "DICJ monthly Macao gross gaming revenue and DSEC mainland visitor arrivals for April-June 2021, Singapore Tourism Board arrivals for Q2 2021, and any  (MISSING)
- {"data": "Options implied volatility, put skew and the risk-neutral distribution for the stock at 2021-06-30", "question": "Beläuft sich mein risikoadjustiertes (UNAVAILABLE)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

**Greenblatt check.** It does not support a long. On the company's own trailing figures, EBIT is negative: FY2020 earnings yield is about -3.2% and ROC about -10.8%, and the twelve months to Q1 2021 are worse. A Magic Formula screen therefore ranks it at the bottom. On a normalised 2019 base the formula shows a high-return franchise (ROC 21.6-24.6%) at only a fair price: a 7.0% earnings yield, which is an upper bound because the SCL minority is missing from EV. That matches the factors' finding of no margin of safety.

**Distortions found.** The screen's verdict flips with the base year. The dossier mixes FY2020 and Q1 2021 bases. Part of the ROC is cyclical customer float. Neither reading can see the 26 June 2022 subconcession reversion, which decides whether the 2019 returns exist at all.

**AI cross-check.** This engine's cross-check supports only the bounded thesis, a small, stop-protected recovery option. It does not support a value long.

**Left open.** I could not answer the cross-check against published analyses or consensus, because none are in the evidence. A peer ranking against the relevant Asian operators also remains a data gap.

**Evidence it rests on**

- P67: On trailing figures the Greenblatt inputs are negative. The engine shows ROC and EY as UNAVAILABLE, but both can be computed from the filing. FY2020 operating income (EBIT) was -$1,688M. Enterprise value is the $40.26B market cap plus $14.56B contractual debt (10-Q) less $2.07B cash, or about $52.75B, so the earnings yield is -3.2%. Greenblatt's tangible capital at FY2020 year-end is $17,365M of long-lived assets plus net working capital of -$1,726M: non-cash current assets of $507M against non-debt current liabilities of $2,233M. That totals $15,639M, so ROC is -10.8% (-9.7% if working capital is floored at zero). On a trailing twelve months to Q1 2021 the loss is wider. Take -$1,688M, remove Q1 2020's $55M and add Q1 2021's -$96M continuing plus -$74M discontinued operating loss: about -$1,913M, an earnings yield of about -3.6%.
- P68: On the pre-pandemic base the screen passes on quality but not on price. 2019 EBIT was $3,698M. Tangible capital at 2019 year-end was $17,116M of long-lived assets plus net working capital of -$2,091M ($1,063M of non-cash current assets less $3,154M of non-debt current liabilities), giving ROC of 24.6%, or 21.6% with working capital floored at zero. That is top-tier and agrees with Factor 12's 25.0% on invested capital. At today's EV of about $52.75B, the same 2019 EBIT gives an earnings yield of only 7.0%. On equity, 2019 adjusted EPS of $3.26 against $52.69 is a 6.2% yield. Even at the $42.58 52-week low (about $32.5B market cap, EV of about $45.0B), the yield on 2019 EBIT is only about 8.2%.
- P69: The variable the screen cannot see is the life of the asset that earns the 2019 ROC. The Macao subconcession expires on 26 June 2022. If it is not extended, the casinos and gaming equipment revert to the government without compensation. Factor 15 put about $20-21B, roughly half of equity value, on the Macao business. The engine's peer screen is also unusable for this point. GREENBLATT_PEER_RANK is UNAVAILABLE, 5 of the 7 largest industry peers had no positive trailing P/E at the date, and the relevant Asian competitors (Galaxy, Melco, Wynn Macau, Genting Singapore) are not in the measured peer set.
- P4: Part of the normalised ROC is customer float. 2019 net working capital of -$2,091M included the outstanding chip liability ($540M) and customer deposits ($582M), together $1,122M. Negative working capital lifts 2019 ROC from 21.6% to 24.6%. Under the pandemic the chip float unwound: on a continuing-operations basis the outstanding chip liability fell from $510M (1 January 2020) to $197M (1 January 2021) and $153M (31 March 2021), a fall of about $357M.

**Sources**

- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1A: Risk Factors
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Sell-side consensus EBIT/EBITDA and EPS estimates for FY2021-FY2023 and published broker analyses on Las Vegas Sands as of 2021-06-30", "question": "U (MISSING)
- {"data": "Greenblatt inputs (TTM EBIT, enterprise value, net fixed assets, net working capital) at 2021-06-30 for Sands China, Galaxy Entertainment, Melco Resor (UNAVAILABLE)
- {"data": "Sands China Ltd. (HKEX: 1928) market capitalisation at 2021-06-30, to add the 30.1% minority to enterprise value", "question": "Verzerrungen in der In (MISSING)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The risk in this thesis resolves on a medium-term clock, but the payoff needs a long-term one. The state decisions that carry about half of equity value all land within four quarters: the Singapore tiered tax in March 2022, the MBS licence in April 2022 and the Macao subconcession on 26 June 2022. The hold-normalized recovery to 2019 EBITDA has no date, and on the reported trend it arrives around mid-2024, later than the 2023 the price assumes. A position therefore needs a holding period of at least 12 months, with checkpoints at the Q2 print around 21 July 2021 (judged against Q1 2021 continuing operations, not -46.7%) and at the end-2021 covenant-waiver expiry. Funding does not shorten that horizon if the Las Vegas sale closes, and the US macro picture (0.9% recession probability) fits it, though the macro that actually binds is Asian border policy, which the dossier cannot date. Two things stay open: whether this suits the reader's portfolio strategy, since no holding period or mandate is given, and when the Macao framework will be published.

**Evidence it rests on**

- P70: The Macao gaming subconcession expires on 26 June 2022, 361 days after the analysis date. The Macao 12% gaming-profit tax exemption and the dividend-tax substitution agreement end on the same day. Two Singapore events fall in the same months: the tiered casino tax starts on 1 March 2022, and the three-year MBS casino licence expires in April 2022. Factor 16 found that Macao produced $3,189M of the $4,850M of 2019 Asian adjusted property EBITDA (65.8%). Factor 15 put the Macao business at about $20-21B of equity value, which is 50-53% of the $40.26B market cap.
- P71: The recovery leg of the thesis has no date. Reported Macao adjusted property EBITDA went from $47M in Q4 2020 to $100M in Q1 2021. Hold-normalized, it went only from $70M to $75M. Continuing hold-normalized EBITDA fell from $216M to $191M, which is about 15.8% of the 2019 Asian quarterly average of $1,212.5M. In Q1 2021, mainland visitation to Macao was down 31.8% and Singapore visitation was down 97.4%. Point 22 extrapolated the reported Macao trend of +$53M a quarter and reached 2019 levels in about 13 quarters, around mid-2024. The hold-normalized trend gives no date at all. Factor 15 found that $52.69 requires 2019 EBITDA to return by 2023.
- P72: Two dated checkpoints fall inside the next six months.
(1) The Q2 2021 earnings release. The company released its last four quarters on 22 July 2020, 21 October 2020, 27 January 2021 and 21 April 2021, each 21-27 days after quarter-end. That points to around 21 July 2021, earlier than the 4-6 weeks the engine assumed. The like-for-like anchor is Q1 2021 continuing operations: an operating loss of $96M on revenue of $1,196M (-8.0%) and $244M of adjusted property EBITDA ($191M hold-normalized). The -46.7% figure is FY2020 and consolidated, including Las Vegas and the Q2 2020 closures, so it is the wrong basis. Q2 2020 revenue of $98M also makes year-on-year comparisons uninformative.
(2) The covenant waivers expire on 31 December 2021 for LVSC and MBS and on 1 January 2022 for SCL. Factor 16 put SCL's run-rate leverage at about 18.8x against a 4.0x covenant.
- P4: The engine's 3.14-quarter runway uses FY2020 free cash flow of -$2.642B, which includes the Q2 2020 shutdowns and Las Vegas. Q1 2021 continuing free cash flow was -$479M (operating cash flow -$188M, capex $291M), plus -$22M from discontinued operations, about -$501M in total.
- Cash of $2,074M alone covers about 4.1 quarters.
- Adding the $3.94B of undrawn revolvers ($1.50B LVSC, $2.0B SCL, $440M Singapore) gives about 12 quarters.
- The Las Vegas closing, expected in Q4 2021, adds $5.05B in cash ($1.05B plus $4.0B). Pro-forma cash of about $7.1B, before tax and costs, covers about 14 quarters.
The outside date for the sale is 2 December 2021, with two three-month extensions. Support Payments of up to $250M a year run through 31 December 2023.
- P5: The US macro picture over a 12-month window is benign: recession probability 0.9%, real GDP +6.4% and VIX 15.8. CPI of 4.9% against Fed Funds of 0.06%, with M2 up 13.8%, points to policy normalisation starting inside the window, and through the HKD peg that would reach HIBOR. The company's rate sensitivity is about $30M of annual interest per 100bp, about 3.1% of the ~$976M annualised Q1 2021 continuing EBITDA. Factor 4 found the industry's US macro correlations net to roughly zero (average |r| 0.240, net +0.003). Factor 5 found CAPE at 36.5x, +2.02 sigma rich on the market composite.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-Q filed 2021-04-23, 10-Q

**It lacked**

- {"data": "Macao SAR re-tender or concession-renewal framework for the gaming concessions expiring 2022-06-26, with its scheduled publication date (licence count (MISSING)
- {"data": "The investor's stated portfolio strategy: intended holding period for contrarian/event positions, risk budget per position, and tolerance for holding  (MISSING)
- {"data": "DICJ monthly Macao GGR and DSEC mainland visitor arrivals for April-June 2021, Singapore Tourism Board Q2 2021 arrivals, and any announced dates for w (MISSING)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

The engine left the quadrant UNRESOLVED. The filing and the earlier valuation work resolve it as Homm's 'great company, bad long investment', not 'bad company, bad short'. The franchise is structurally excellent: a 40.6% 2019 property margin on the retained Macao plus MBS operations, about 30% of Macao mass gaming win, and a Singapore duopoly to 2031. It currently earns about 20% of its 2019 property EBITDA, yet the $52.69 price already pays about 16-18x peak 2019 EPS and about 12x peak EBITDA. Intrinsic value ($45-61, breakeven at a 7.7% discount rate) therefore does not justify a long, and fixed-cost operating leverage plus the incoming Las Vegas cash make a short just as poor. Three things stay open. The engine's ROIC-WACC and fair value are UNAVAILABLE, so both halves rest on filing data and Factor 15's assumption-based valuation. The other two are the Macao re-tender terms and the price: only published terms preserving current economics, or an entry near $42-46, would turn this into a good investment.

**Evidence it rests on**

- P73: The business half of the paradox is a great company, judged on its structure. In 2019 the operations the company is keeping (Macao plus Marina Bay Sands) earned $4,850M of segment adjusted property EBITDA on $11,935M of segment revenue, a 40.6% margin. That is my sum of Macao's $3,189M on $8,834M and MBS's $1,661M on $3,101M, non-GAAP and before intersegment eliminations. The 2019 consolidated GAAP operating margin was 26.9% ($3,698M on $13,739M). SCL held about 30% of Macao mass gaming win over five years, and Singapore cannot have more than two casino licences before 1 January 2031. Current earnings are a different picture. The FY2020 consolidated GAAP operating margin was -46.7%. In Q1 2021 continuing operations lost $96M on $1,196M of revenue (-8.0%), and their $244M of adjusted property EBITDA annualizes to about 20% of the 2019 Macao plus MBS level on the same segment basis. The engine's ROIC-WACC spread reads UNAVAILABLE. Factor 12's figure of about 25% pre-tax return on invested capital in 2019 was set against the 4.5% weighted average interest rate, not against a WACC.
- P74: The price half already pays for a full restoration. At $52.69 the stock trades at about 16.2x 2019 adjusted EPS of $3.26. That EPS is non-GAAP and pre-sale, so it includes Las Vegas. Without the $0.26 per share from the Macao income-tax exemption, which ends with the subconcession, the multiple is about 17.6x ($3.00). The engine's fair value is UNAVAILABLE. Factor 15's assumption-based DCF gives $45-61 per share. The price is reached at a discount rate of about 7.7-7.75%, and only if 2019 EBITDA fully returns by 2023 and Macao renews on current terms. At a risk-adjusted 8.5% the value is about $45-46. On the SOTP, the market pays about 12x proportionate 2019 peak EBITDA after corporate cost, and about 67x the Q1 2021 run-rate. The measured trailing P/S is 11.14x and P/B is 15.06x.
- P75: The company's greatness rests on a licence whose terms reset within 12 months. The Macao subconcession expires on 26 June 2022. If it is not extended, the casinos and gaming equipment pass to the government without compensation. Factor 15 values the Macao part at about $20-21B of equity, or 50-53% of the $40.26B market cap. The re-tender terms are not in the dossier: number of licences, tax rate, term length and investment obligations.
- P4: The mirror case, 'bad company, bad short', does not apply either. In 2020 revenue fell $10.13B ($13,739M to $3,612M) and operating income fell $5.39B ($3,698M to -$1,688M), so about 53% of the lost revenue reached operating income, because staffing levels were kept. Macao adjusted property EBITDA has since recovered from -$312M in Q2 2020 to +$100M in Q1 2021. Factor 16 found that the pending Las Vegas sale brings $5.05B of cash at closing. Short interest and implied volatility are UNAVAILABLE.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- 10-K filed 2021-02-05, Filing text

**It lacked**

- {"data": "Engine-measured ROIC and WACC for the post-sale continuing perimeter (requires measured total debt; the filing gives $14.56B contractual long-term deb (UNAVAILABLE)
- {"data": "Macao SAR gaming concession re-tender framework for the 2022-06-26 expiry (amendments to Law 16/2001: number of licences, gaming tax and contribution  (MISSING)
- {"data": "Point-in-time consensus forward EPS and adjusted property EBITDA for 2022-2023, plus the Sands China Ltd. (HKEX:1928) market capitalisation at 2021-06 (MISSING)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

The engine's priced-in-growth measure is UNAVAILABLE. Factor 15's inversion, using the $14.56B of debt the filing discloses, takes its place. At $52.69 most of the trough-recovery thesis is already priced: a full return to 2019 proportionate EBITDA by 2023, discounted at only ~7.7% and valued at ~11.4x, the top of the company's own deal precedents. Renewal of the Macao concession on current terms, continuation of the 12% tax exemption, an unchanged Singapore tax take and the Las Vegas headline value are priced in as well, while the measured YoY momentum is a base artifact that carries no information about expectations. The skew is negative. Good news reaches only about +16-27%, while a hostile Macao framework, an adverse AAEC ruling or a renewed closure could move the stock by several times that. Three things stay open: sell-side consensus, so the skew here is measured against a reverse DCF rather than published expectations; the options market's pricing of these events (IV and short interest UNAVAILABLE); and the market's separate value for the Macao business (SCL market cap missing).

**Evidence it rests on**

- P76: The engine's PRICED_IN_GROWTH reads UNAVAILABLE ('insufficient real inputs to invert the DCF'). The 10-Q supplies the missing input: contractual long-term debt of $14.56B. Factor 15 used it to invert the DCF on a proportionate continuing-operations basis. Its assumptions are: Macao (69.9%) plus MBS EBITDA returns to the 2019 level of about $3.67B after recurring corporate cost in 2023, then grows 2% a year, and 2021-22 FCF is about zero. On those assumptions the $52.69 price (market cap $40.26B) clears at a discount rate of about 7.7-7.75%. Factor 15's mechanical WACC is 7.1%. On the SOTP, proportionate EV is $50.49-50.88B. Taking out Las Vegas at its $6.25B headline leaves $44.2-44.6B for Asia and corporate. That is 11.4-11.5x proportionate 2019 segment EBITDA ($3.89B), about 12x after corporate cost, and about 67x the annualized Q1 2021 proportionate run-rate of about $660M. Factor 11's lower 9.7x is not on a matched basis: it carries the 30.1% SCL minority at its $0.5B book value while counting 100% of Macao EBITDA. The proportionate 11.4x is the basis-matched figure, and it sits above the ~10x the company received for Sands Bethlehem ($1,161M against $116M of 2018 property EBITDA).
- P77: The measured revenue YoY of -15.6% is the 10-Q's like-for-like continuing-operations comparison: $1,196M in Q1 2021 against $1,417M in Q1 2020. The Q1 2020 base already includes the government-mandated Macao casino suspension from 5 to 20 February 2020. The measured +66.4pp acceleration is -15.6% minus -82.0%. That -82.0% is Q3 2020's consolidated YoY ($586M against $3,250M in the October 2020 release), not Q4 2020's -67.3% ($1,146M against $3,509M). The signal therefore sets a continuing-operations quarter against a non-adjacent consolidated quarter that includes Las Vegas. The next base is weaker still: Q2 2020 consolidated net revenue was $98M. In level terms, Q1 2021 continuing revenue is about 40% of the continuing businesses' 2019 quarterly run-rate of about $3.0B (Factor 11). Continuing EBITDA of $244M is about 20% of the 2019 Asian quarterly average of about $1,213M (Factor 16).
- P78: The 12% Macao gaming-profit tax exemption runs only to 26 June 2022, the date the subconcession expires, and the company states there is no assurance of an extension. The exemption was worth $200M of 2019 net income ($0.26 of diluted EPS). Factor 15 puts that at about $5 per share in the DCF, or about 9.5% of the price. Separately, Singapore casino tax rates 'will increase and move to a tiered structure on March 1, 2022'. Management estimates that mass table revenues earn a gross margin about four times that of VIP in Macao, and Factor 3 found Rolling Chip volume down 80-97%. Even so, Factor 15's breakeven case capitalizes 2019 proportionate EBITDA unchanged. That case includes Macao equity of about $20-21B, which is 50-53% of the market cap or roughly $26-27.5 per share. It also includes Las Vegas at its $6.25B headline, although effective consideration is about $5.6-6.25B after the 1.5% seller loan and up to $250M a year of contingent lease support.
- P4: On trailing measures the stock reads as very expensive: P/S 11.14x, P/B 15.06x, with P/E and EV/EBITDA undefined. On normalized measures it is priced at the top of its own precedents (P1). Factor 15's DCF moves by about ±$8 per share for each point of discount rate, about 15% of $52.69. The 52-week high of $66.77 is 57% above the low of $42.58, and the price sits 21.1% below the high and 23.7% above the low. Two binary events fall within about 12 months. The first is the Macao framework, on which about $26-27.5 per share of value rests. The second is the AAEC action, a claim of 96.45 billion patacas (about $12.04B, 29.9% of the market cap). Its trial was rescheduled to begin on 16 June 2021, management cannot estimate the probability or range of loss, and no accrual is disclosed. Options implied volatility and short interest both read UNAVAILABLE.

**Sources**

- 10-Q filed 2021-04-23, 10-Q
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Sell-side consensus forward EPS and adjusted property EBITDA for FY2021E-FY2023E for Las Vegas Sands and Sands China as of 2021-06-30 (e.g. I/B/E/S or (UNAVAILABLE)
- {"data": "Options implied volatility term structure and 25-delta put/call skew to mid-2022, plus short interest as % of float, at 2021-06-30", "question": "Für  (UNAVAILABLE)
- {"data": "Sands China Ltd. (HKEX: 1928) market capitalisation at 2021-06-30 and SCL standalone cash at 2021-03-31", "question": "Welche anderen Thesen sind bere (MISSING)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The engine's framing leaned toward the long. It anchored on a -46.7% FY2020 margin that includes discontinued Las Vegas, which makes the kill condition impossible to trigger and overstates funding stress. It also used a commodity-trough heuristic and US macro data for an Asian policy-driven business. The factor work largely corrected these tilts. Residual biases remain. Q1 2021's reported EBITDA improvement is hold luck: reported +27.7%, hold-normalized -11.6%. The industry and home bias runs through US reopening flows. Most verification points share one DCF input set, so their agreement is less independent than it looks, though correcting it does not get anywhere near a 3:1 CRV. The strongest Item 1A counter-case defeats a whole-company long at $52.69: uncompensated reversion of about half the equity value, China travel policy, and the live AAEC trial. Only a small, hedged reopening option survives. Still open: an external consensus or SCL market mark to test the internal cascade, the Macao renewal framework, and Q2 2021 hold-normalized data.

**Evidence it rests on**

- P79: The engine's dominant catalyst and primary kill-factor are both anchored on FY2020 consolidated figures: a GAAP operating margin of -46.7% and FCF of -USD 2.642bn. Both include Las Vegas, which the Q1 2021 10-Q has since reclassified as a discontinued operation. On the continuing perimeter, Q1 2021 shows an operating loss of -$96M on $1,196M of revenue, or -8.0%. Las Vegas lost -$74M on $139M of revenue in the same quarter. The 24.5% 10-year median margin also covers a perimeter that includes Las Vegas and Bethlehem, which are now sold or being sold. The engine's 3.14-quarter cash runway uses the same stale base. On Q1 2021 continuing burn (operating cash flow -$188M, capex -$291M, so -$479M a quarter), the $2.07B of cash alone lasts about 4.3 quarters. Adding the undrawn SCL ($2.0B) and MBS ($0.44B) revolvers stretches that to about 9.4 quarters, before the $5.05B of Las Vegas sale cash. The $1.50B LVSC revolver is excluded because its Core Facilities covenant bars the Las Vegas disposal.
- P80: The 'recovery is underway' narrative relies partly on luck. On a reported basis, continuing adjusted property EBITDA rose from $191M in Q4 2020 (Macao $47M plus MBS $144M) to $244M in Q1 2021, up 27.7%. Hold-normalized, it fell from $216M to $191M, down 11.6%, as Point 22 found. Q1 2021 Rolling Chip win was 5.93% at The Plaza Macao and Four Seasons Macao, 5.59% at Marina Bay Sands and 4.43% at The Venetian Macao, all above the 3.15-3.45% the company expects. The provision for credit losses also fell from $14M to $4M, 'primarily due to the collection of previously reserved patron balances'.
- P81: Home, industry and currency bias. The macro dossier is entirely US data: GDP +6.4%, recession probability 0.9%, and the gaming ETF GENZ at +49.6%. Factor 4 measured the industry's correlation with these US drivers as weak and netting to zero (average |r| 0.240). Once the Las Vegas sale closes, every remaining operating dollar is Macao or Singapore; over five years Macao contributed 55% of adjusted property EBITDA and Singapore 35%. The Macao and HKD currencies are pegged to the USD, and the company does not hedge them. The 10-K sensitivities are about a $23M loss for a 10% SGD move and about a $67M loss for a 1% pataca move. The large-cap halo is also present: a USD 40.26B market cap, a self-described 'Fortune 500 company', and a 57% controlling family stake.
- P4: The analysis carries a single-source cascade bias. Points 21, 22, 25 and 26 and Factor 17 all reach their 'no margin of safety' verdict from one input set: Factor 15's assumption-based DCF ($45-61, breakeven discount rate about 7.7%). That DCF assumes:
- a return to 2019 EBITDA by 2023;
- $550M of recurring capex;
- an equity risk premium of 5.5%, which is Factor 15's own assumption;
- that the $2.2B Londoner and Grand Suites programme and the MBS Expansion are NPV-neutral.

Their agreement is one finding repeated, not five independent confirmations. Its tilts run both ways:
- Pessimistic: 2019 is treated as a ceiling even though about 1,260 new suites have been added (600 Londoner Hotel, 370 Londoner Court, 289 Grand Suites).
- Optimistic: renewal on current terms and full recovery by 2023 are assumed.

As a test, assume (my assumption) that the $2.2B earns 12% and add it. That is about $264M of EBITDA, about $185M at the 69.9% SCL stake, or about $2.2B (roughly $2.90 a share) at 12x.
- P5: The falsification test, built from the company's own Item 1A, has three parts.
- Concession: the Macao subconcession expires on June 26, 2022, and unless it is extended the casinos and gaming equipment revert 'without compensation'. Factor 15 puts the Macao equity it carries at about $20-21B, or 50-53% of the USD 40.26B market cap.
- China access: 'changes of China's current restrictions on travel and currency movements could further disrupt the number of visitors from mainland China'. Q1 2021 mainland visitation to Macao was down 31.8% and Singapore visitation was down 97.4%.
- Litigation: the AAEC trial on the 96.45bn-pataca claim (about $12.04B, roughly 30% of the market cap) was rescheduled to begin on June 16, 2021, 14 days before the analysis date, with no outcome in the dossier.

**Sources**

- 10-Q filed 2021-04-23, 10-Q
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1A: Risk Factors

**It lacked**

- {"data": "Sell-side consensus EPS and EBITDA estimates for FY2021-FY2023 and published third-party research on the company at 2021-06-30, plus Sands China Ltd.  (MISSING)
- {"data": "Macao SAR government's renewal or re-tender framework for the gaming concessions expiring 2022-06-26: number of licences, gaming tax and contribution  (MISSING)
- {"data": "DICJ monthly Macao gross gaming revenue and DSEC mainland visitor arrivals for April-June 2021, Singapore Tourism Board Q2 2021 arrivals, and the comp (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

The evidence does not support a high probability of beating the market at lower volatility. Expected returns built in earlier steps (-9.1% conservative, +0.7% in Factor 7, +5.0% generous) sit near or below zero even against a zero market return, because the reopening is already priced in. Forward carry is 0%, and the measured 1.50% yield is a stale March 2020 payment. The 0.93 beta measures only co-movement: at correlations below 0.93 the stock's total volatility exceeds the index's, and the June 2022 concession and the AAEC claim are gap risks that no beta captures. The only statable reason for alpha at reduced volatility is a relative one, Sands' Singapore duopoly against Macao-only Wynn in a beta-weighted pair. That pair, the stock's realized volatility, its S&P correlation and the renewal terms all remain unmeasured.

**Evidence it rests on**

- P82: The engine labels the stock INDEX_LIKE_VOLATILITY on a measured beta of 0.93. A beta, however, measures only co-movement with the market: beta = rho x sigma_stock / sigma_market. The stock's correlation with the S&P 500 was not measured. Its 252-day correlations with the two US equity funds that were measured are XLY +0.40 and GENZ +0.74 (Factor 18), both below 0.93. If the stock's correlation with the market is also below 0.93, its total volatility is above the index's. At an XLY-like rho of 0.40 it would be 0.93/0.40, or about 2.3x the index. Three other facts point the same way. The 52-week range of $42.58-$66.77 spans $24.19, which is 46% of the $52.69 price. The beta window still includes Las Vegas, which is being sold. Two dated gap events sit outside any beta: the subconcession expiry on 26 June 2022 with uncompensated reversion, and the AAEC claim of 96.45 billion patacas (about $12.04B, about 30% of market cap), whose trial was set to start on 16 June 2021.
- P83: The engine's EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKET_RISK both read UNAVAILABLE. The earlier steps built expected returns of their own from $52.69:
- Point 22, conservative weights: -9.1% (about $47.92)
- Point 22, generous weights: +5.0%
- Factor 7: +0.7%
Divided by the 0.93 beta, these give about -9.8%, +5.4% and +0.8% per unit of market risk. All three are absolute returns, not excess returns. Point 26 found that the price already discounts a full return to 2019 EBITDA by 2023 at a discount rate of only about 7.7%. Even at Point 21's lower entry of $46.75, Point 22's scenario values (0.25 x $61 + 0.35 x $48 + 0.28 x $42.50 + 0.12 x $33 = $47.91) give only about +2.5%.
- P84: The measured dividend yield of 1.50% equals the $0.79 quarterly dividend paid on 26 March 2020 divided by $52.69 (0.79 / 52.69 = 1.50%). That payment falls 15 months before the analysis date. No dividend has been paid or declared since: the Q1 2021 condensed statements show $0 declared, and SCL announced it would not pay a final 2020 dividend. Until 31 December 2021 the LVSC revolver amendment blocks any distribution unless liquidity is above $1.0B pro forma, so the stock's forward carry is 0%.
- P4: There is a real, statable reason the stock does not track the index. Factor 4 found that the industry's net link to US macro drivers is about zero (net +0.003). The 10-K places demand in mainland China: Q1 2021 mainland visitation to Macao was -31.8% and Singapore visitation -97.4%. That reason is pointing the wrong way. Hold-normalized continuing EBITDA fell from $216M in Q4 2020 to $191M in Q1 2021 (Point 22). Point 26 found the equity's value is almost entirely terminal value from 2023 onward. Factor 7 found the market's main danger is a rate-driven repricing, with CPI at 4.9% against a policy rate of 0.06%.
- P5: Volatility below the stock's own level can only be built with a hedge. WYNN correlates at +0.84, so a correctly weighted WYNN short would leave sqrt(1 - 0.84^2), about 54%, of the stock's standalone volatility (Factor 18). The relative hedge ratio, WYNN borrow and implied volatility are all UNAVAILABLE. The pair has one statable edge over Macao-only peers: Singapore. Singapore supplied 35% of adjusted property EBITDA over five years. MBS earned +$383M of adjusted property EBITDA in 2020 against Macao's -$431M on the same segment basis. The licence is protected as a duopoly to 2031. WYNN's 2020 GAAP operating margin was -58.8%, against this company's -46.7%.

**Sources**

- 10-K filed 2021-02-05, Item 1: Business
- Alpha and idiosyncratic volatility, computed from Yahoo prices -- DERIVED_METRIC (computed by this engine, not quoted): The engine's EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKET_RISK both read UNAVAILABLE. The earlier steps built expected returns of their own from $52.69:
- Point 22, conservative weights: -9.1% (about $47.92)
- Point 22, generous weights: +5.0%
- Factor 7: +0.7%
Divided by the 0.93 beta, these give about -9.8%, +5.4% and +0.8% per unit of market risk. All three are absolute returns, not excess returns. Point 26 found that the price already discounts a full return to 2019 EBITDA by 2023 at a discount rate of only about 7.7%. Even at Point 21's lower entry of $46.75, Point 22's scenario values (0.25 x $61 + 0.35 x $48 + 0.28 x $42.50 + 0.12 x $33 = $47.91) give only about +2.5%.
- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Daily total returns for the stock and the S&P 500 (and WYNN, SCL 1928.HK) over the 252 trading days to 2021-06-30: realized volatility of each, the st (MISSING)
- {"data": "A resolved 12-month target or sell-side consensus price and adjusted property EBITDA FY2021E-FY2023E for the company at 2021-06-30, plus an equity-mar (UNAVAILABLE)
- {"data": "Macao SAR renewal/re-tender framework for concessions expiring 2022-06-26 (licence count, gaming levy, 12% exemption, reversion terms) and options imp (MISSING)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

I have no legal information edge here. The company is a heavily covered, dual-listed $40B large cap. Its main driver, Macao GGR, is published monthly by the DICJ, and it already discloses property-level statistics in great detail, so anything in the filings is priced. This analysis had only the US filings: no SCL Hong Kong reports, no call transcripts and no competitive verification. Its one independent check, gross-win share of about 23.7% in 2019 and about 19.8% in 2020, neither confirms nor refutes management's 30% mass-share claim. Where information is opaque (Singapore market GGR, the substance of the MBS compliance allegation, the Macao re-tender terms), this analysis is on the uninformed side. Filing candour is adequate but not flawless: Factor 19 found the MD&A denying derivatives that Note 2 discloses. So no conviction premium applies to sizing. Still open: how deep analyst coverage and crowding are, what SCL's own disclosures add, and whether operator-level data or channel checks would support the moat claims.

**Evidence it rests on**

- P85: This is one of the most heavily watched stocks in its industry. Market cap is USD 40.26B (S3) on 763,842,938 shares. Non-affiliate market value was $15,059,203,280 at 30 June 2020. It trades on the NYSE, and its 69.9% Macao subsidiary SCL is separately listed in Hong Kong. Every quarter the company publishes property-by-property adjusted and hold-normalized EBITDA, Rolling and Non-Rolling Chip volume, win rates, ADR, occupancy and mall statistics. Its own filing says analysts track its headline metric. The dossier has no analyst-count, consensus, short-interest or implied-volatility data. Short interest and IV read UNAVAILABLE, so how crowded the stock is cannot be measured directly. The engine's patent and clinical-trial counts read UNAVAILABLE. That is a data gap, and those counts would not answer this question anyway.
- P86: The thesis's main driver is fully public and close to real time. Macao GGR is published monthly by the DICJ: MOP 60.44B (about $7.57B) in 2020, down 79.3%. The Q1 2021 10-Q also gives the government's -31.8% mainland visitation and -22.5% GGR for the quarter. What decides the recovery and roughly half the equity value (Factor 15/16: about $20-21B) is not public data. It is policy: China IVS and exit-visa rules, border quarantine, and the terms of the re-tender after the 26 June 2022 subconcession expiry. No filing contains these, and no market participant can legally know them in advance.
- P87: Homm's competitive verification (employees, suppliers, customers, unions) was not done. The only test of the moat claim available is a computation from public data. I summed the five Macao properties' pre-discount gross win (Non-Rolling drop x win%, Rolling volume x win%, slot handle x hold%). 2019: about $8.66B, against market GGR of about $36.6B ($7.57B / (1 - 0.793)), a total share of about 23.7%. 2020: about $1.50B against $7.57B, about 19.8%, of which about $1.21B (81%) was mass. Management's figure is a five-year average share of 'approximately 30%' in mass tables and slots. It cannot be checked, because the dossier has no mass/VIP split of market GGR. The 2019 market figure is derived and converted at the year-end 2020 rate. Pataca/HKD/USD pegs keep the FX error small, and DICJ GGR and the company's pre-discount win are on a comparable gross basis.
- P4: The least transparent part of the business is also its largest earnings source. MBS supplied $144M of $244M Q1 2021 adjusted property EBITDA (8-K, 21 April 2021) and $383M in 2020, against -$431M for Macao. Singapore's regulator publishes no market GGR. A pending class action alleges misstatements about MBS operations, Singapore compliance and disclosure controls from 27 February 2016 to 15 September 2020. Neither the 10-K nor the 10-Q describes the underlying matter. The MBS gaming licence term expires in April 2022.
- P5: The company names its investor-relations website, company website, investor events, conference calls and webcasts as channels for material financial information. It also posts SCL information that could be deemed material. SCL files its own reports in Hong Kong. This dossier has the US filings (10-K, 10-Q, 8-Ks, proxy) but no SCL annual or interim report, no HKEX announcements and no call transcripts.

**Sources**

- 10-K filed 2021-02-05, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-02-05, Item 1: Business

**It lacked**

- {"data": "Sell-side coverage count, consensus EPS/EBITDA estimates (e.g., I/B/E/S) and aggregate 13F institutional ownership for Las Vegas Sands and Sands China (MISSING)
- {"data": "Sands China Ltd. 2020 annual report, Q1 2021 HKEX announcements, and the Las Vegas Sands Q1 2021 earnings-call transcript", "question": "Werden diese  (MISSING)
- {"data": "Operator-level Macao GGR split mass/VIP (Sands China, Galaxy, Wynn Macau, MGM China, Melco, SJM) for 2016 to Q2 2021, and Singapore CRA disciplinary r (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

The position does not fit as a core holding. Its expected return is about zero (Factor 7: EV about +0.7%, CRV about 1.1:1) and it pays no dividend. A 0.93 beta paired with a +0.40 correlation to XLY means its risk is mostly a non-US Macao/Singapore policy factor, not a variance dampener. Its loss risk is concentrated in a licence binary on 26 June 2022 that would gap through the stop. On this evidence it belongs in a single capped 'Asian gaming' bucket with WYNN, MGM and GENZ, at a starter weight of about 1-2% sized by gap loss rather than stop distance, paired with an index or WYNN short so net exposure does not rise in a market that is +2.02 sigma rich. Still open: no portfolio was supplied, so fit with actual holdings can only be inferred by proxy. The stock's own volatility and its S&P correlation were not measured, so the marginal variance contribution cannot be computed. All covariances must be re-estimated after the Las Vegas sale closes.

**Evidence it rests on**

- P88: The engine measured a beta of 0.93 against the market. No portfolio was supplied. Factor 18's 252-day correlations to 2021-06-30 are +0.40 with XLY (16% of variance), +0.84 with WYNN and +0.74 with MGM. Factor 4 found the industry's net link to US macro drivers at about zero (+0.003). Neither the stock's realized volatility nor its correlation with the S&P 500 was measured.
- P89: The 10-K splits five-year adjusted property EBITDA 55% Macao, 35% Singapore and 10% U.S. Under the 2 March 2021 agreements Las Vegas is sold, with closing expected in Q4 2021. That leaves two Asian licence regimes: about 61% Macao and 39% Singapore on the five-year split. In Q1 2021, on the same adjusted property EBITDA basis, Macao earned $100M and Marina Bay Sands $144M of $244M, so Singapore was 59%. Factor 18 measured WYNN at +0.84, MGM at +0.74 and GENZ at +0.74, and this company is 6.99% of GENZ.
- P90: The risk events fall within about six months of each other:
- covenant waivers end on 31 Dec 2021 (MBS, LVSC) and on 1 Jan 2022 (SCL);
- Singapore casino tax rates are fixed only until 1 March 2022;
- the MBS gaming licence term ends in April 2022;
- the Macao subconcession expires on 26 June 2022.
Factor 15 put about $20-21B on the Macao renewal, roughly 50-52% of the $40.26B market cap. Factor 7 set the stop just below the $42.58 52-week low, 19.2% under the $52.69 price.
- P4: Factor 7's conservative scenarios give an expected value of about +0.7% and a top-down CRV of about 1.1:1. Factor 15's assumption-based DCF of about $45-61 a share brackets the $52.69 price with no margin of safety, and Factor 17 rejected a whole-company long. The dossier's 1.50% dividend yield is trailing. The 10-K records that the quarterly dividend was suspended in April 2020, and the 10-Q records that SCL will not pay a final 2020 dividend.
- P5: Macro on the date:
- Shiller CAPE 36.5x (Factor 5: market-wide composite +2.02 sigma rich);
- Fed funds 0.06% against CPI of 4.9%;
- VIX 15.8.
The long adds about 0.93 x w of market beta: +0.019 at a 2% weight. That beta is measured over a 252-day window that still includes the Las Vegas operations. At closing the company receives about $5.05B in cash, 12.5% of its market cap (Factor 16). Its US exposure then shrinks to support payments capped at $250M a year through 2023 plus the $1.2B seller loan.

**Sources**

- 10-K filed 2021-02-05, Item 1A: Risk Factors

**It lacked**

- {"data": "The actual portfolio: holdings and weights, the target structure (minimum and maximum number of positions, category caps) and the current short quota" (MISSING)
- {"data": "The stock's 252-day realized volatility, and its correlations with the S&P 500, Hang Seng and MSCI China, to 2021-06-30", "question": "Wie verändert s (MISSING)
- {"data": "The stock's options implied-volatility term structure and skew for expiries after 26 June 2022", "question": "Passt die neue Investmentposition in die (UNAVAILABLE)
