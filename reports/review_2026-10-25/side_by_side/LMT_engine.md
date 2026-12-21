# ENGINE -- Lockheed Martin Corporation (LMT:XNYS), as of 2021-02-11

*The engine's analysis, from its run's own record (`reports/phase4/LMT_2021-02-11/report_data.json`), laid out step by step like the Homm report beside it (`LMT_homm.md`): his question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4/LMT_2021-02-11/`, commit c902c55, COMPLETE, 32 min |
| Model calls | 12 (from the step cache: 76) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype GOVERNMENT_B2G_COMPOUNDER; long candidate: True |
| Price, target, stop, CRV | USD 339.14; target 495.53 (DCF); stop 305.23; CRV 4.61 |
| Dominant catalyst (engine's hypothesis) | The new US administration's first defense budget request. The administration was inaugurated 2021-01-20, and the request had not been released as of 2021-02-11. Market concern before release is about flat or cut topline defense spending. A request that keeps procurement and RDT&E broadly flat would  |
| Kill factor (engine's hypothesis) | Backlog stops being refilled. The trigger is a budget request with real-terms cuts to procurement accounts, or reported remaining performance obligations falling below the USD 147.1B baseline (2020-12-31) for two consecutive quarterly reports (book-to-bill below 1.0). Either one breaks the visibilit |
| The independent check on Factors 1-20 | {'FLAGGED': 12, 'PASSED': 3, 'RESOLVED': 5} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The measured regime is EXPANSION in its post-trough form. The engine read recession three months earlier; since then unemployment fell from 10.2% to 6.7%, the yield curve steepened, credit tightening nearly unwound, inventories stayed lean and CPI is 1.4%. This is Homm's Frühphase, in which interest-sensitive and cyclical sectors lead. For defense-weighted Aerospace & Defense it is no tailwind through demand: the $741B FY2021 appropriation insulates demand from the cycle but also caps it, and funded backlog covers about 1.56 years of revenue. On Homm's table it is a relative headwind through capital flows; ITA's -15.3% is consistent with that, but the ETF mixes in commercial-aerospace names, so the rotation effect cannot be isolated. The industry's real wind comes from fiscal policy (expiry of the BCA caps after FY2021, competing COVID spending, the export review) and from the supply side (suppliers shared with commercial aviation). Left open: the basis of the GDP figure, the trend in defense orders, aggregate profit margins and global unemployment, none of which the dossier supplies.

**Evidence it rests on**

- P1: The engine measures the regime as EXPANSION. Three months earlier it read RECESSION, and on the analysis date NBER had dated the contraction from 2020-03 without dating its end. Every US leading indicator improved over six months: unemployment fell from 10.2% to 6.7%, new orders rose from 66,585 to 71,504, consumer sentiment rose from 72.5 to 80.7, and the 10y-2y spread widened from 0.58 to 1.00pp. Policy and credit are loose: fed funds 0.09%, M2 +25.8% YoY, CPI 1.4%. Banks' net tightening of C&I standards fell from +37.7% to +5.5%, and the NFCI is -0.62. Business inventories are -3.3% YoY. Equity valuation is the one indicator already at its limit: Shiller CAPE 34.5x, S&P 500 trailing P/E 38.6x, VIX 21.2. The A&D industry ETF (ITA) returned -15.3% over the year. This company trades at 14.0x trailing against a peer median of 15.8x.
- P2: The FY2021 Consolidated Appropriations Act, signed 2020-12-27, provides $741B in national-defense discretionary funding: $671B base and $69B OCO/emergency. FY2021 is the final year of the Budget Control Act caps as raised by BBA 2019. This member of the industry draws 74% of its $65.4B sales from the U.S. Government, 64% from DoD.

Its backlog rose from $144.0B to $147.1B, about 2.25 years of 2020 revenue. Funded backlog rose from $94.5B to $102.3B, about 1.56 years of 2020 revenue ($102.3B / $65.4B). The company expects to recognize about 39% of total backlog over the next 12 months, roughly $57B. Its 2021 sales outlook is $67.1-68.5B.
- P3: Government spending is 31.8% of GDP and M2 is growing 25.8% YoY, both reflecting deficit-financed pandemic relief. The same appropriations act extended CARES Act Section 3610 contractor reimbursements to 2021-03-31. The filing names COVID spending as a competing claim on the defense budget. It also reports that the Biden administration has paused some pending U.S. defense transfers and sales for review. International customers were 25% of this company's 2020 sales.
- P4: Defense primes share much of their supplier base with commercial aviation, which the pandemic hit far harder. COVID-related supplier delays cut the F-35 production rate and pushed 18 aircraft out of 2020. The U.S. Government responded by raising progress payment rates from 80% to 90%. This company received about $1.2B of net accelerated progress payments and used them, plus cash on hand, to pay $2.1B to suppliers ahead of terms.
- P5: Input costs are currently benign: the global commodity input index is +0.8% YoY, CPI is 1.4% and fed funds 0.09%. Monetary expansion is extreme, with M2 +25.8% YoY. About 60% of this company's 2020 sales were fixed-price ($39,106M of $65,398M) and about 40% cost-reimbursable. The rate environment also reaches the industry through pension plans. The drop in the discount rate from 3.25% to 2.50% raised projected benefit obligations by about $4.9B.

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures the regime as EXPANSION. Three months earlier it read RECESSION, and on the analysis date NBER had dated the contraction from 2020-03 without dating its end. Every US leading indicator improved over six months: unemployment fell from 10.2% to 6.7%, new orders rose from 66,585 to 71,504, consumer sentiment rose from 72.5 to 80.7, and the 10y-2y spread widened from 0.58 to 1.00pp. Policy and credit are loose: fed funds 0.09%, M2 +25.8% YoY, CPI 1.4%. Banks' net tightening of C&I standards fell from +37.7% to +5.5%, and the NFCI is -0.62. Business inventories are -3.3% YoY. Equity valuation is the one indicator already at its limit: Shiller CAPE 34.5x, S&P 500 trailing P/E 38.6x, VIX 21.2. The A&D industry ETF (ITA) returned -15.3% over the year. This company trades at 14.0x trailing against a peer median of 15.8x.
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "FRED GDPC1: the real GDP level for 2020Q4 against 2019Q4, with the basis of the dossier's 4.0% 'YoY' figure stated (year-over-year or annualized quart (MISSING)
- {"data": "FRED ADEFNO (defense capital goods new orders): trailing 3-month and 12-month sums with their prior-year comparisons. The dossier gives only a single  (MISSING)
- {"data": "Aggregate corporate profit margins (FRED CPATAX relative to GDP, or S&P 500 operating margin) and regional and global unemployment rates beyond the US (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: PASSED

**Conclusion**

The defense end market is mature but still growing, not saturated. US defense outlays are rising +3.4% nominal (about 2% real), above the 1.1% 10-year mean but below the 4.4% of three years ago. Global military spending of $1.86tn grew 1.1% a year from 2014 to 2019, the US 2.5% a year and China 5.7% a year. Rising backlog ($147.1bn, implied book-to-bill about 1.06) and F-35 programme headroom show demand at or above supply. The secular trend is great-power competition, which is slow and political. Homm's consumer-demographic questions (income, age group, gender, cultural preferences, psychological health) cannot be answered because the buyer is a government, and population growth of 0.41% does not drive demand. The 10-K also states no addressable-market size or share. Left open: the FY2022+ topline once the BCA caps expire after FY2021, the procurement/RDT&E share of outlays, and international access under the export review.

**Evidence it rests on**

- P4: The demand driver for this market, US federal national-defense outlays (FRED FDEFX, nominal), grew +3.42% YoY. That compares with 4.41% three years ago, 1.07% five years ago, a 10-year mean of 1.094% and a 20-year mean of 4.359%. With CPI at 1.4%, real growth is roughly 2%. The FY2021 Consolidated Appropriations Act set national-defense discretionary funding at $741bn, of which $671bn is base and $69bn is OCO/emergency. DoD itself received $704bn. The industry's sales are concentrated on this one buyer: in this company's case 74% of 2020 net sales came from the U.S. Government and 64% from DoD.
- P5: The statutory cap framework that has governed the defense topline ends with FY2021, the year currently funded. The BBA 2019 raised the BCA limits only for FY2020 and FY2021. The fiscal backdrop is unusual: government spending is 31.8% of GDP and M2 is up +25.8% YoY. The same FY2021 act also carried COVID-19 relief, and the filing warns that COVID-related spending can shift funding priorities.
- P6: SIPRI (via the World Bank) puts world military expenditure at $1,857bn in 2019. That is +2.8% on 2018 but only +1.1% a year since 2014. The US accounted for $734bn, about 39.5% of the world total, up +7.6% in 2019 and +2.5% a year since 2014. China reached $240bn, growing +5.7% a year since 2014, more than twice the US rate. Russia's spending fell -5.1% a year since 2014. In 2020 Taiwan contracted for 66 new F-16 Block 70/72 aircraft, and China twice threatened sanctions on the company over Taiwan FMS notifications.
- P4: Backlog rose to $147.1bn at 2020-12-31 from $144.0bn, even though record sales of $65.4bn were drawn down and $1.0bn was removed for the AWE re-nationalization. That implies 2020 orders of roughly $69.5bn, a book-to-bill of about 1.06. Funded backlog rose from $94.5bn to $102.3bn, and backlog covers about 2.25 years of revenue. The F-35 US inventory objective is 2,456 aircraft. Against it stand 611 production aircraft delivered program-wide, including international, and 356 in backlog. COVID supplier delays cut 2020 F-35 deliveries by 18 aircraft.
- P5: International customers were 25% of 2020 net sales, split 67% FMS and 33% direct commercial sales. Middle East sales were $3,940M, about 6% of the total. The filing states that the new administration is temporarily pausing some pending defense transfers. It names the Kingdom of Saudi Arabia and the United Arab Emirates as customers to which sales could be restricted.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1: Business

**It lacked**

- {"data": "DoD FY2022 President's Budget request and FYDP topline (National Defense Budget Estimates 'Green Book' FY2022), split into procurement and RDT&E", "qu (MISSING)
- {"data": "DoD procurement plus RDT&E budget authority by year, FY2011-FY2021 (DoD Comptroller Green Book Table 6-8), as the contractor-addressable market rather (MISSING)
- {"data": "SIPRI 2020 military expenditure by country (release April 2021) and allied defense budget plans (NATO 2% trajectories, Japan, Taiwan, Gulf states)", " (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Central-bank liquidity is very loose: the real composite is +27.27pp and M2 is up 25.8%. Aerospace & Defense is not receiving that money. ITA lost 14.2% of net assets in the quarter to 2020-09-30, ranked 11 of 12 sector ETFs, and trailed SPY by 34.87pp over one year. The industry's 15.75x peer-median P/E looks low beside the S&P composite's 38.6x, but the two are on different bases (firm median on the date versus aggregate index earnings to September 2020), so the low-multiple half of Homm's re-rating test is met only directionally. Flows fail the other half, so this factor does not count in the industry's favour, and the near-term bias is continued de-rating or a flat multiple. Government money did flow in: the $741 billion FY2021 defense appropriation and progress payments raised to 90%. Value-chain changes favour incumbent primes: vertical integration such as Aerojet is under way, while OTA entrants remain under 2% of backlog. Policy stands in the way through the Biden FMS review and the end of the BCA caps after FY2021. Left open: the flow data is 134 days old, there is no like-for-like market multiple, and there is no industry-wide M&A or PE/VC data to answer those two of Homm's questions.

**Evidence it rests on**

- P7: Monetary liquidity is very loose. The engine's real liquidity composite reads +27.27pp: real M2 YoY of +25.81% less a real policy-rate YoY change of -1.46pp, with Fed Funds at 0.09%. Little of that money reached the industry fund. ITA (iShares U.S. Aerospace & Defense ETF) had net outflows of -367.2M USD in the quarter to 2020-09-30, or -14.2% of its 2.59bn net assets. The outflow came in every month: -154.0M, -99.5M and -113.7M. On that measure ITA ranked 11 of 12 against the US sector ETFs. XLI took +16.5%, XLY +3.7% and XLE +2.4%. The flow quarter is 134 days old on 2021-02-11; the N-PORT was filed 2020-11-25, 78 days before the analysis date. ITA held 18.63% in the company at 2020-09-30, so its pro-rata selling of the company's shares was about 68M USD (367.2M x 0.1863). That is roughly 0.07% of the company's 94.62B market cap.
- P8: The de-rating already shows in price. ITA returned -15.35% over one year against SPY's +19.52%, a gap of -34.87pp. The peer median trailing P/E at the date is 15.75x: NOC 15.8x, GD 14.9x, HII 9.9x, LHX 30.5x, TXT 39.0x. Two of the industry's largest members, BA and RTX, had no positive trailing P/E. The broad market's multiple is far higher: the S&P composite stands at 38.6x and Shiller CAPE at 34.5x. The two figures are not on the same basis. The 38.6x is an aggregate of the January 2021 average price over as-reported earnings for the four quarters to September 2020, and it includes loss-makers. The 15.75x is a median of individual firms' trailing P/Es on 2021-02-11 and excludes BA and RTX. No precise discount can be computed from them; they show only that the industry's multiples sit well below the market's. The company's 10-K locates the stress in commercial aviation rather than defense:
- P9: The industry's main source of money is government, and it flowed strongly in 2020. The FY2021 Consolidated Appropriations Act provides $741 billion for national defense, of which $704 billion goes to DoD. This is the final year of the Bipartisan Budget Act of 2019 caps. In response to COVID-19, DoD raised the progress-payment rate from 80% to 90%, and the company received about $1.2 billion of net accelerated progress payments as a result. It passed the money on to its supply chain:
- P4: The filing shows the industry's value chain changing from two directions. New entrants are coming in through Other Transaction Authority agreements (OTAs), which in certain instances require work by non-traditional defense contractors or co-funding from non-governmental sources. At the same time, primes are absorbing independent suppliers. The company signed to acquire Aerojet Rocketdyne for a transaction value of about $4.4 billion. Per the merger 8-K, about 33% of Aerojet's 2019 net sales went to the company. The 10-K warns of 'vertical integration by tier-1 prime contractors'. On OTAs it states:
- P5: On export sales the U.S. Government is itself the intermediary. International customers made up 25% of 2020 net sales; about 67% of that was Foreign Military Sales contracted through the U.S. Government and about 33% was Direct Commercial Sales. On the analysis date that intermediary was holding back part of the flow:

**Sources**

- Yahoo Finance Sector ETF (ITA) -- DERIVED_METRIC (computed by this engine, not quoted): Monetary liquidity is very loose. The engine's real liquidity composite reads +27.27pp: real M2 YoY of +25.81% less a real policy-rate YoY change of -1.46pp, with Fed Funds at 0.09%. Little of that money reached the industry fund. ITA (iShares U.S. Aerospace & Defense ETF) had net outflows of -367.2M USD in the quarter to 2020-09-30, or -14.2% of its 2.59bn net assets. The outflow came in every month: -154.0M, -99.5M and -113.7M. On that measure ITA ranked 11 of 12 against the US sector ETFs. XLI took +16.5%, XLY +3.7% and XLE +2.4%. The flow quarter is 134 days old on 2021-02-11; the N-PORT was filed 2020-11-25, 78 days before the analysis date. ITA held 18.63% in the company at 2020-09-30, so its pro-rata selling of the company's shares was about 68M USD (367.2M x 0.1863). That is roughly 0.07% of the company's 94.62B market cap.
- 10-K filed 2021-01-28, Item 1A: Risk Factors
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "SEC Form N-PORT for ITA (and PPA, XAR) for the quarter to 2020-12-31, with net flows as a percentage of net assets", "question": "Welche Sektoren-ETFs (MISSING)
- {"data": "S&P 500 median constituent trailing P/E on 2021-02-11, computed the same way as the industry peer median", "question": "Steht ein De- bzw. Re-Rating b (MISSING)
- {"data": "Aggregate announced Aerospace & Defense M&A deal value and count for 2019 and 2020, industry-wide rather than only the company's Aerojet Rocketdyne an (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The industry participates only weakly in the macro cycle. Average absolute correlation across the five drivers is 0.186 and the net signed correlation is +0.002, so the favourable EXPANSION backdrop (+0.60) gives a LONG almost no tailwind (product +0.001). Demand is set by appropriations, not by GDP, money supply or consumers. The 10-year yield (+0.327) is the only driver that currently helps the long. Inflation (-0.181) and sentiment (-0.280) lean against it, and inflation matters because about 60% of company sales are fixed-price. Two questions remain open: whether the fiscal link breaks with the first post-BCA FY2022 budget, competing COVID spending and the foreign-sales review; and how far ITA's commercial-aerospace weighting distorts these betas as a proxy for pure defense.

**Evidence it rests on**

- P10: The industry ETF (ITA) barely moves with growth or money. Its 60-month correlation to real GDP is +0.096 and to M2 is +0.046. This holds while the macro readings are strong: real GDP growth of 4.0%, M2 up 25.8% year on year and an EXPANSION regime scored +0.60. Industry demand is instead set by appropriation. The FY2021 Consolidated Appropriations Act provides $741B for national defense, of which $671B is base funding. The company's own revenue is 74% U.S. Government and 64% DoD.
- P11: The link that matters most for the industry is fiscal, and it is at risk of breaking. FY2021 is the last year of the Budget Control Act framework as extended by BBA 2019. Government spending stands at 31.8% of GDP and M2 is up 25.8% because of COVID stimulus, and the filing names that competing claim directly. The filing also says a new administration is pausing some pending defense sales for review. International customers were 25% of 2020 sales.
- P12: The industry ETF correlates negatively with inflation: CPI correlation -0.181, CPI beta -1.989. CPI is currently low at 1.4% year on year, and the global commodity input index is up only 0.8%. Monetary conditions are extreme, though: M2 +25.8% and Fed Funds at 0.09%. At the company, fixed-price contracts were $39,106M of $65,398M in 2020 sales (59.8%), and cost-reimbursable contracts about 40%.
- P4: The 10-year yield is the industry ETF's strongest and only clearly positive macro link: correlation +0.327, beta +11.317. The 10-year Treasury yields 1.16%, Fed Funds is 0.09%, and the 10Y-2Y spread is +1.05%, a curve steepening from near zero. The company's pension discount rate fell from 3.25% to 2.50% in 2020, adding about $4.9B to the projected benefit obligation. Each 25bp of discount rate is worth about $1.6B of obligation.
- P5: Consumer demand reaches defense through the supply chain, not through end demand. The industry ETF correlates -0.280 with consumer sentiment, and its 1-year return is -15.3%. U.S. commercial and other customers were only 1% of company sales. Even so, COVID supplier delays cut the F-35 production rate. 2020 deliveries were 120, against 134 in 2019, which is 14 fewer. Against the original 2020 plan, the shortfall was 18 aircraft. The filing ties those delays to a supply base shared with commercial aviation.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "DoD FY2022 President's Budget Request topline (base and total national defense, nominal and inflation-adjusted), not yet published as of 2021-02-11",  (MISSING)
- {"data": "Regression of a defense-only basket (e.g. LMT, NOC, GD, HII, LHX) against the same five FRED drivers, excluding the commercial-aerospace names held in (MISSING)
- {"data": "FRED real federal national defense consumption expenditures and gross investment (FDEFX) and its historical correlation with real GDP and total federa (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: PASSED

**Conclusion**

On Homm's market questions: the Q-ratio (2.34x, z = +3.07) and the Shiller P/E (34.51x, z = +2.51) are at genuine maxima. The policy rate (0.09%) is at its physical floor rather than merely below its mean. The S&P dividend yield (1.53%, z = -0.94) is low but inside one standard deviation. The composite z of +1.951 reads WEAK for the market on a 3 to 10 year horizon, with mean reversion most likely triggered when the zero-bound rate band normalizes. The industry's P/S answers the opposite way: at 1.12x it sits at the minimum of its five-year range (2.00x in 2017), a depressed band that favors relative long A&D exposure over outright market exposure. Two things remain open: the Buffett ratio could not be measured, and the five-year P/S band mixes COVID-impaired commercial aerospace with defense, so it cannot show how much of the de-rating is a cyclical discount and how much a structural budget-peak signal ahead of the FY2022 request.

**Evidence it rests on**

- P13: Two of the market's valuation bandranges sit at genuine extremes, more than two standard deviations above their own historical means: the Shiller CAPE at 34.51x (z = +2.51) and the Q-ratio at 2.34x (z = +3.07). The S&P composite's trailing P/E is 38.6x. The four available inputs give a signed composite of z = +1.951 (RICHLY_VALUED, n = 4/5). The Buffett ratio could not be resolved.
- P14: The policy rate sits at its floor, not merely below its mean. Fed funds are 0.09% (z = -1.28), effectively the zero lower bound, so the band cannot move lower. Around it, M2 is growing +25.8% YoY, CPI is 1.4%, the 10Y Treasury is 1.16%, and the 10Y-2Y spread has steepened to +1.05%. The S&P 500 dividend yield of 1.53% (z = -0.94 against its last 30 years) is low but still inside one standard deviation, so it is elevated, not extreme.
- P15: The industry's own multiple has moved opposite to the market. The peer set's median P/S was 1.12x in fiscal 2020, the low of its five-year range (2016 1.65x, 2017 2.00x, 2018 1.32x, 2019 1.71x). That is 44% below the 2017 high and 35% below 2019. The industry ETF ITA returned -15.3% over the last year. The peer set mixes defense primes (NOC, GD, HII, LHX) with commercial-aerospace names hit by COVID (BA and RTX, both without positive trailing earnings, and TXT).
- P4: The industry's demand anchor is set for FY2021 but loses its statutory frame afterwards. The FY2021 appropriations provide $741 billion for national defense, of which $704 billion goes to the DoD. These are the last years under the BCA cap framework. Government spending runs at 31.8% of GDP, raised by COVID relief.
- P5: The rate floor reaches the industry through the large legacy defined-benefit pension plans of the defense primes. Lockheed Martin's discount rate fell to 2.50% from 3.25%, which raised the projected benefit obligation of its qualified plans by about $4.9 billion. The filing quantifies the sensitivity at roughly $1.6 billion of obligation per 25bp move.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): Two of the market's valuation bandranges sit at genuine extremes, more than two standard deviations above their own historical means: the Shiller CAPE at 34.51x (z = +2.51) and the Q-ratio at 2.34x (z = +3.07). The S&P composite's trailing P/E is 38.6x. The four available inputs give a signed composite of z = +1.951 (RICHLY_VALUED, n = 4/5). The Buffett ratio could not be resolved.
- FRED DDDM01USA156NWDB Buffett-Ratio + FRED FEDFUNDS Band -- DERIVED_METRIC (computed by this engine, not quoted): The policy rate sits at its floor, not merely below its mean. Fed funds are 0.09% (z = -1.28), effectively the zero lower bound, so the band cannot move lower. Around it, M2 is growing +25.8% YoY, CPI is 1.4%, the 10Y Treasury is 1.16%, and the 10Y-2Y spread has steepened to +1.05%. The S&P 500 dividend yield of 1.53% (z = -0.94 against its last 30 years) is low but still inside one standard deviation, so it is elevated, not extreme.
- Market-Wide Valuation Composite Z-Score Engine -- DERIVED_METRIC (computed by this engine, not quoted): The industry's own multiple has moved opposite to the market. The peer set's median P/S was 1.12x in fiscal 2020, the low of its five-year range (2016 1.65x, 2017 2.00x, 2018 1.32x, 2019 1.71x). That is 44% below the 2017 high and 35% below 2019. The industry ETF ITA returned -15.3% over the last year. The peer set mixes defense primes (NOC, GD, HII, LHX) with commercial-aerospace names hit by COVID (BA and RTX, both without positive trailing earnings, and TXT).

**It lacked**

- {"data": "Buffett ratio: total US equity market capitalization (Wilshire 5000 or FRED NCBEQLQ027S) divided by nominal GDP, with its historical mean and standard (UNAVAILABLE)
- {"data": "Industry P/S series split into defense-only primes (NOC, GD, HII, LHX, LMT) versus commercial aerospace (BA, RTX, TXT), extended over 15-20 years", "q (MISSING)
- {"data": "FY2022 President's Budget request for national defense (050 topline), published after the analysis date", "question": "Wie entwickelt sich die P/S-Rat (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The industry's core success factor is US Congressional appropriation, which makes POLITICS the decisive category; supply-chain throughput and US approval of foreign arms sales follow from it. After the Trump-era upcycle (FDEFX +21.2%), the FY2021 bill closes the BCA-cap era at USD 704bn for DoD, and FY2022 falls under unified Democratic control with no cap, from a party whose record is flat to down. That political setup, not the peer revenue data, is what places the defense sub-industry late in its arc. Budget-funded peers (NOC, LHX, HII) still grew in 2020 at a median of about +8.7%; the inputs give no prior-year figures for them, so whether they decelerated cannot be established, and on present evidence they fit Homm's 'status quo' state. The company's gross margin at the 86th percentile of its own range is consistent with peak conditions. Currency is a mild tailwind, and world demand grows only about 1-3% a year. Left open: the FY2022 budget request (spring 2021), the outcome of the Biden arms-sales review (Saudi Arabia, UAE), whether DoD keeps the 90% progress-payment rate that supports a commercially stressed supplier base, whether the 2021 F-35 production rate recovers (the filing gives conflicting statements), and whether Congress repeals the 2022 R&D amortization.

**Evidence it rests on**

- P16: POLITICS is the decisive category for this industry. The FY2021 Consolidated Appropriations Act provides USD 741bn for national defense, of which DoD receives USD 704bn. That act is the last one under the Budget Control Act caps, which covered only FY2020 and FY2021, so FY2022 will be the first defense topline set with no statutory cap. Washington is now under unified Democratic control: President Biden, a 50-50 Senate with the VP tiebreak, and a Democratic House. The FRED FDEFX record shows US defense outlays at -6.3% under Obama (D) against +21.2% under Trump (R). The US military budget rose +7.6% in 2019 to USD 734bn (SIPRI/World Bank). The U.S. Government provided 74% of Lockheed Martin's 2020 revenue, 64% of it from DoD.
- P17: SECTOR momentum for the full peer set is decelerating and split. Median revenue growth across the discovered seven-peer set fell to +5.2% from +8.7% the year before (-3.5pp), with a 48.8pp spread between peers. Peers mainly funded by government budgets grew in 2020: NOC +8.7%, LHX +10.3%, HII +5.2%, a median of +8.7%. Peers exposed to commercial aviation contracted: BA -24.0%, TXT -2.5%, GD -3.6%. RTX's +24.8% very likely reflects the 2020 Raytheon-UTC combination rather than organic growth, but this dossier does not establish that. The inputs give no prior-year growth for NOC, LHX or HII individually. The budget-funded group's 2020 median (+8.7%) equals the full set's prior-year median (+8.7%), so these data do not show a slowdown in that group. The industry ETF ITA returned -15.3% over the year. Lockheed Martin takes only 1% of revenue from U.S. commercial and other customers.
- P18: The industry's binding operational success factor is supply-chain throughput. The commercial-aviation collapse (BA -24.0%) reaches it through the supply base the two halves share. Lockheed Martin delivered 120 F-35s in 2020 against 134 in 2019, a drop of 14 aircraft. The filing attributes this to COVID-19's effect on the production rate and says supplier delays left 2020 deliveries 18 aircraft short of plan. DoD raised the progress-payment rate from 80% to 90%, bringing the company about USD 1.2bn of net accelerated payments. The company passed those payments on to suppliers, accelerating USD 2.1bn of payments ahead of their due dates.
- P4: COUNTRY and world demand (BRANCHE) is growing slowly overall, with threat-driven concentrations. World military expenditure was USD 1,857bn in 2019, +2.8% on 2018 but only +1.1% a year since 2014. China grew +5.7% a year since 2014 to USD 240bn. Russia rose +5.7% in 2019 but fell -5.1% a year since 2014. International customers took 25% of the company's 2020 sales, about 67% of that via FMS. 2020 awards included 66 F-16s for Taiwan and 8 for Bulgaria. The filing also reports that the new administration has paused some pending arms transfers, and it names Saudi Arabia and the UAE as customers to whom sales could be restricted.
- P5: CURRENCY (Währung): the BIS broad effective USD index stood at 118.53 in 2020-12 against 122.92 in 2019-12, a fall of 3.57%, so the dollar is weaker against trading partners. Lockheed Martin hedges its transactional exposure, mainly the pound, euro, Canadian and Australian dollars, through USD 3.4bn of foreign-currency hedges. FMS contracts, two-thirds of its international sales, are in USD through the U.S. Government.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- SEC EDGAR XBRL Gross-Margin History (10-K/40-F/20-F GrossProfit/Revenues) -- DERIVED_METRIC (computed by this engine, not quoted): SECTOR momentum for the full peer set is decelerating and split. Median revenue growth across the discovered seven-peer set fell to +5.2% from +8.7% the year before (-3.5pp), with a 48.8pp spread between peers. Peers mainly funded by government budgets grew in 2020: NOC +8.7%, LHX +10.3%, HII +5.2%, a median of +8.7%. Peers exposed to commercial aviation contracted: BA -24.0%, TXT -2.5%, GD -3.6%. RTX's +24.8% very likely reflects the 2020 Raytheon-UTC combination rather than organic growth, but this dossier does not establish that. The inputs give no prior-year growth for NOC, LHX or HII individually. The budget-funded group's 2020 median (+8.7%) equals the full set's prior-year median (+8.7%), so these data do not show a slowdown in that group. The industry ETF ITA returned -15.3% over the year. Lockheed Martin takes only 1% of revenue from U.S. commercial and other customers.
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "FY2022 President's Budget Request DoD topline and procurement/RDT&E split (expected spring 2021), against FY2021 enacted USD 704bn", "question": "Wird (MISSING)
- {"data": "2019 and 2020 organic (ex-M&A) revenue growth for NOC, LHX and HII, and for RTX and the defense segments of GD and Boeing (BDS)", "question": "Wird ei (MISSING)
- {"data": "FRED ADEFNO defense capital goods new orders, given as 3-month and 12-month sums with their prior-year comparisons (the dossier's single 11945.0 value (UNAVAILABLE)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The top-down regime is an expansion with strong monetary and fiscal support: Fed Funds 0.09%, M2 +25.8%, curve +1.05%, recession probability 0.3%. It is priced at CAPE 34.5x and S&P P/E 38.6x with VIX at 21.2, so the market risk is a valuation correction more than a recession crash.

The industry is defensive. Its demand is driven by appropriations, 74% of sales go to the U.S. Government, the backlog stands at $147.1B, and the measured beta is 0.90. Against that, FY2021 is the last year of the raised BBA caps and export sales are under review. The stock's valuation cushion is a modest discount to defense peers (14.0x vs 15.8x). It is not the apparent gap to the S&P's 38.6x, which rests on trough-period index earnings.

Probability-weighting four scenarios gives an expected price move of about +1.1%, or about +4.0% with the 2.89% dividend yield:

| Scenario | Probability | Position move |
|---|---|---|
| Reflation with partial defense re-rating | 35% | +18% |
| Grinding market | 30% | +3% |
| 15% index correction (beta-implied) | 25% | -13.5% |
| 30% index crash or budget/export shock (beta-implied) | 10% | -27% |

A revisit of the 52-week low (-21.5%) serves as the hard-exit marker. The weighted upside against the weighted downside is roughly 1.2:1, so the top-down CRV is mildly positive and supports a normally sized long, not a strong asymmetric one. Three points remain open: whether the stock's realized drawdown exceeded its beta (the band is undated), its implied volatility, and the FY2022 defense topline.

**Evidence it rests on**

- P19: The market indicators point two ways. Liquidity and the cycle are strongly supportive: Fed Funds rate 0.09%, M2 +25.8% YoY, 10Y-2Y spread +1.05% (steepening, not inverted), CPI 1.4%, recession probability 0.3%, real GDP growth reported at 4.0%. Valuation and volatility are stretched: Shiller CAPE 34.5x, S&P 500 trailing P/E 38.6x (an earnings yield of about 2.6% against a 10-year Treasury of 1.16%), and CBOE VIX at 21.2, which the engine classes ELEVATED_DANGER.
- P20: The industry's demand is fiscal and therefore defensive. 74% of the company's 2020 net sales came from the U.S. Government, 64% from the DoD. The FY2021 appropriation provides $741 billion for national defense, and government spending stands at 31.8% of GDP. The filing also states that FY2021 is the last year covered by the raised BBA 2019 caps.
- P21: The measured beta is 0.90 (MARKET_NEUTRAL_STANCE). The 52-week range is USD 266.11-439.29, so high to low spans 39.4% of the high. The current price of USD 339.14 sits 22.8% below the high and 27.4% above the low, which makes a return to the low a -21.5% move from here. The dossier does not date the high or the low, and it does not give the S&P 500's range over the same window. The industry ETF ITA returned -15.3% over one year, but that index contains commercial-aerospace peers (BA, RTX) with no positive trailing P/E on the day. On the engine's same-date trailing basis, the stock trades at 14.0x against an industry peer median of 15.8x (NOC 15.8x, GD 14.9x, HII 9.9x, LHX 30.5x, TXT 39.0x).
- P4: A market crash reaches this holding through a second channel besides price: the pension plans. Qualified plan assets of $38.5B stand against obligations of $51.4B, an unfunded $12.9B, compared with total equity of only $6.0B. The 2020 plan return was 16.5% against a 7.00% assumption. A ±25bp change in the 2.50% discount rate moves the obligation by about $1.6B.
- P5: Industry-level policy risk is active at the analysis date. The new administration has paused some pending defense transfers and sales for review. International customers were 25% of 2020 net sales. The filing names the Kingdom of Saudi Arabia and the United Arab Emirates as customers to whom sales could be restricted.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): The market indicators point two ways. Liquidity and the cycle are strongly supportive: Fed Funds rate 0.09%, M2 +25.8% YoY, 10Y-2Y spread +1.05% (steepening, not inverted), CPI 1.4%, recession probability 0.3%, real GDP growth reported at 4.0%. Valuation and volatility are stretched: Shiller CAPE 34.5x, S&P 500 trailing P/E 38.6x (an earnings yield of about 2.6% against a 10-year Treasury of 1.16%), and CBOE VIX at 21.2, which the engine classes ELEVATED_DANGER.
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- Macro Drawdown Stress Model -- DERIVED_METRIC (computed by this engine, not quoted): The measured beta is 0.90 (MARKET_NEUTRAL_STANCE). The 52-week range is USD 266.11-439.29, so high to low spans 39.4% of the high. The current price of USD 339.14 sits 22.8% below the high and 27.4% above the low, which makes a return to the low a -21.5% move from here. The dossier does not date the high or the low, and it does not give the S&P 500's range over the same window. The industry ETF ITA returned -15.3% over one year, but that index contains commercial-aerospace peers (BA, RTX) with no positive trailing P/E on the day. On the engine's same-date trailing basis, the stock trades at 14.0x against an industry peer median of 15.8x (NOC 15.8x, GD 14.9x, HII 9.9x, LHX 30.5x, TXT 39.0x).

**It lacked**

- {"data": "Daily price history of LMT and the S&P 500 for 2020-02-11 to 2021-02-11, with the dates of the 52-week high (USD 439.29) and low (USD 266.11)", "quest (MISSING)
- {"data": "Options implied volatility for LMT (30- and 90-day ATM) and short interest as % of float", "question": "Wie hoch ist das Marktbeta? / Besteht das Risi (UNAVAILABLE)
- {"data": "FRED ADEFNO (Manufacturers' New Orders: Defense Capital Goods) prior-year trailing 3- and 12-month sums to compare with the reported 11945.0, plus the (MISSING)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The macro cycle is late-virtuous and heavily policy-supported: the Fed funds rate is 0.09%, M2 is up 25.8%, the Fed balance sheet is up 78.6% and defense appropriations are $741B. DoD's progress-payment increase from 80% to 90% worked as a liquidity transfer to the supply base. This company passed on all of it, and more ($2.1B paid early against $1.2B received), so it did not inflate the company's 2020 cash; only the $460M payroll-tax deferral reverses in 2021-2022. Input-cost pressure on the industry is mild today (PPI +0.8%, ECI +2.5%, CPI +1.4%), but it tilts upward over the coming year on materials and especially wages. For this company, labour and bought-in materials on the roughly 60% fixed-price book are the strongest cost channels; rates bear mainly through a $12.9B pension deficit rather than through its fixed-rate debt, and FX is hedged. The roughly 40% cost-reimbursable mix and FAR cost-based repricing give partial, lagged pass-through, so the net trend is neutral-to-virtuous today with a risk of turning vicious if inflation picks up. The zombie-firm share, the company's labour-cost weight and aerospace-specific metal prices remain unmeasured.

**Evidence it rests on**

- P22: Policy is intervening heavily at both the monetary and the fiscal level. The Fed funds rate is 0.09%, M2 is up 25.8% YoY and central-bank total assets are up 78.6% YoY, while CPI runs at only 1.4% (S4). Government spending is 31.8% of GDP (S5). The FY2021 Consolidated Appropriations Act provides $741 billion for national defense, $704 billion of it for DoD (S1, Item 7). The Pentagon also intervened directly in the defense supply chain by raising the progress-payment rate from 80% to 90%. That brought this company about $1.2 billion of net accelerated payments in 2020. It passed all of that on: it used the $1.2 billion plus cash on hand to pay suppliers $2.1 billion early, payments that were due by their terms in future periods. A separate item, $460 million of deferred employer payroll taxes under the CARES Act, did raise 2020 cash from operations and is repaid in 2021 and 2022 (S1, Item 7).
- P23: Material input inflation is currently benign: real PPIACO (all commodities) is up only 0.80% YoY (S4). The company names aluminum, titanium and carbon fiber as important raw materials and says long-term agreements secure aluminum and titanium. It also flags rare earths as largely controlled by China, which in 2020 twice threatened sanctions over Taiwan FMS (S1, Items 1 and 1A). Fixed-price contracts made up $39,106M of $65,398M of 2020 sales, or 59.8%; in Aeronautics the share is 70.3% ($18,477M of $26,266M) (S1, Note 5). Cost of sales absorbs 86.8% of revenue ($56,744M of $65,398M).
- P24: The employment cost index (ECIALLCIV) is up 2.52% YoY (S4). The company employs about 114,000 people, roughly 60,000 of them engineers, scientists and IT professionals; about 20% are covered by collective bargaining agreements; it hired more than 11,000 in 2020 (S1, Item 1). The engine could not weight labour, because all costs including wages sit inside cost of sales: gross profit of $8,654M and operating income of $8,644M differ by under 1% of revenue. The company's labour share is therefore unknown.
- P4: The engine's financing term reads -2.95%: a 1.46-point fall in the Fed funds rate multiplied by leverage of 2.02x. The company's $13.3 billion of debt principal, however, is mainly fixed-rate public notes (S1, Item 7). Interest expense fell only from $653M to $591M, primarily because of the scheduled 2019 repayment. Rates bit instead through the pension plan. The discount rate fell from 3.25% to 2.50%, raising the projected benefit obligation by about $4.9 billion, and the qualified plans are $12.9 billion underfunded. Each 25 basis points of discount-rate change moves the obligation by about $1.6 billion but 2021 FAS expense by only about $15M (S1, Item 7 and Note 12). Transactional FX exposure is substantially hedged (S1, Item 1A).
- P5: About 40% of 2020 sales came from cost-reimbursable contracts, billed as costs are incurred ($26,292M of $65,398M per Note 5). The remaining 59.8% were fixed-price. By segment, Space is 81% cost-reimbursable ($9,633M of $11,880M), while Aeronautics, MFC and RMS are each 67-70% fixed-price (S1, Note 5). Operating purchase obligations total $50.7 billion, of which $26.9 billion falls due within a year and about $46.4 billion is tied to U.S. Government contracts (S1, Item 7).

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1: Business
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "Share of zombie firms in the US economy as of early 2021 (e.g. a BIS or Federal Reserve estimate of listed firms whose interest coverage stayed below  (MISSING)
- {"data": "Company direct-labour cost as a share of cost of sales, or the industry's labour share from the BEA input-output table for aerospace product manufactu (UNAVAILABLE)
- {"data": "Aerospace-specific producer price indices, YoY to January 2021: FRED PPI for aluminum mill shapes, titanium and titanium-base alloy mill shapes, and c (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The state is effectively the entire market for this industry: about 91% of the company's revenue passes through U.S. Government contracting, and at the date that involvement is net positive. FY2021 appropriations provide USD 741B for national defense. COVID-era progress-payment and payroll-tax support was passed in full down the supply chain, and CAS reimburses pension and environmental costs. Despite debt of 124.5% of GDP and a deficit of 16.2% of GDP, a 0.09% policy rate and 1.85% ten-year corporate borrowing show no crowding out of private credit. Several questions remain open: how durable this spending is once the BCA caps lapse after FY2021 with deficits this large; the new administration's arms-sale review; and the state's assertion of power through the AWE re-nationalization, unilateral definitization and the 2022 R&D amortization, which costs about USD 2.0B of cash. The dossier gives no evidence on how strongly the state shapes the population, or on tax increases for social programs.

**Evidence it rests on**

- P25: The state is in effect the whole market. U.S. Government sales were USD 48,468M, 74% of USD 65,398M in 2020, with 64% from the DoD alone. Of the USD 16,386M of international sales, about 67% were FMS contracted through the U.S. Government, roughly USD 11.0B. So about 91% of revenue passes through U.S. Government contracting. The FY2021 Consolidated Appropriations Act, signed 27 Dec 2020, provides USD 741B for national defense (USD 671B base plus USD 69B OCO/emergency). That is about 3.4% of GDP, using the GDP implied by the engine's deficit series (USD 3,478.6bn = 16.2% of GDP, so about USD 21.5T at an annual rate). The bases differ: a fiscal-year appropriation set against calendar annual-rate GDP. Funded backlog rose to USD 102.3B from USD 94.5B, out of a total backlog of USD 147.1B.
- P26: The fiscal position of the paying sovereign has deteriorated sharply. U.S. debt is 124.5% of GDP (World Bank). The federal deficit over the 12 months to Jan 2021 was USD 3,478.6bn, or 16.2% of GDP, against USD 1,063.3bn a year earlier (3.3x); FY2020 was 15.0% of GDP. Government spending is 31.8% of GDP (Staatsquote). The FY2021 defense appropriation adheres to BBA 2019 caps that cover only the final two years of the BCA (FY2020–FY2021), so no statutory defense cap path exists beyond FY2021. Prices show no crowding out of private credit: the Fed funds rate is 0.09%, the 10-year Treasury yields 1.16%, and M2 is growing 25.8% YoY. The company itself borrowed in May 2020 at 1.85% for ten years and 2.80% for thirty years.
- P27: In 2020 the state acted as financier to the defense industrial base. DoD raised the progress-payment rate from 80% to 90%, which gave the company about USD 1.2B of net accelerated progress payments. The CARES Act let it defer USD 460M of employer payroll taxes to 2021–2022, and CARES Sec. 3610 allows reimbursement of COVID paid-leave costs through 31 Mar 2021. DHS designated the Defense Industrial Base as critical infrastructure, which kept plants open. The filing states the company used all of the progress-payment benefit, plus cash on hand, to accelerate USD 2.1B of supplier payments that were due in future periods. On the filing's own figures these timing items net to about USD -0.44B for 2020 operating cash flow: +1.2B progress payments, +0.46B payroll deferral, -2.1B supplier acceleration. In the opposite direction, the TCJA rule requiring five-year amortization of R&D from 2022 would cut cash from operations by about USD 2.0B in 2022 if not repealed. That is about 24% of 2020 operating cash flow of USD 8,183M.
- P4: Government cost-accounting rules produce a large part of reported profit. Consolidated GAAP operating income is USD 8,644M (13.2% margin), against total segment operating profit of USD 7,152M (10.9%). The USD 1,492M gap is driven by the FAS/CAS operating adjustment of USD 1,876M: CAS pension cost of USD 1,977M recovered in contract prices, less FAS service cost of USD 101M. That adjustment equals 21.7% of consolidated operating income. Pension contributions above the CAS recoveries are held as prepayment credits of about USD 8.3B. Separately, substantially all environmental remediation costs are allowable in contract pricing: the environmental liability is USD 789M, of which USD 685M is recorded as recoverable.
- P5: The state uses sovereign power over the industry in several ways. The UK MOD will re-nationalize the AWE nuclear deterrent program on 30 Jun 2021. The company holds 51% of AWE, which generated about USD 1.4B of sales (2.1% of company sales) and about USD 29M of net earnings (0.4% of USD 6,833M); backlog was cut by USD 1.0B as a result. The U.S. Government unilaterally definitized F-35 LRIP 9 in 2016 and two FMS F-16 upgrade proposals in 2020. It holds use rights to IP developed under its contracts and may license that IP to competitors. DoD is expanding OTAs aimed at non-traditional contractors, though these are still below 2% of the company's backlog. The Biden administration has paused some pending defense sales for review, and the filing names Saudi Arabia and the UAE as customers whose sales could be restricted.

**Sources**

- 10-K filed 2021-01-28, Item 1: Business
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "FY2022 President's Budget Request and Future Years Defense Program national defense (budget function 050) topline, nominal and real", "question": "Wie (MISSING)
- {"data": "Private credit and spread series at the date, e.g. FRED BAA10Y corporate spread and TOTCI commercial & industrial loans, alongside Fed holdings of Tre (MISSING)
- {"data": "Status of legislation to repeal TCJA R&D amortization, and the scored corporate tax proposals of the incoming administration", "question": "Erhöht der (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

For Aerospace & Defense the climate-policy demand channel is muted: the -11.07% green-subsidy proxy has no bearing on defense demand, and the carbon-price input is unavailable. Green regulation reaches the industry mainly as remediation cost, about 87% recovered in U.S. Government pricing under the current split. Its size is not bounded, though: the filing expects a material liability increase if perchlorate or chromium standards are tightened, says the expensed portion may be material to a quarter's earnings, and flags PFAS at many sites. The ideology and leadership channels that matter more are the new administration's pause on pending arms transfers, which puts about 6% of revenue (the Middle East) at policy risk, and the uncapped FY2022 budget in a fiscal setting of 31.8% government spending to GDP. Great-power rivalry with China is a net demand tailwind with rare-earth tail risk. Whether the sector discount (ITA -15.3%, 14.0x P/E) reflects ESG exclusion rather than commercial-aerospace weakness cannot be verified without fund-flow data, and the size of the environmental charge cannot be estimated from the dossier.

**Evidence it rests on**

- P28: The engine rates Aerospace & Defense as NEUTRAL on policy exposure. The green-subsidy proxy (FRED TLPWRCONS power construction spending) reads -11.07% YoY and the carbon-price proxy (KRBN) is UNAVAILABLE, so the composite climate-policy pressure of -11.07% rests on one series unrelated to defense demand. Green regulation reaches this industry through cost rather than demand. At 2020-12-31 the filing shows environmental liabilities of $789M against $685M of assets 'probable of future recovery' in U.S. Government pricing, about 87% coverage. The filing's illustration says a $100M liability increase would be about $87M recovered and the rest charged to earnings. That example shows how an increase is split; it does not measure how large an increase could be. For substantially lower perchlorate (California) or hexavalent chromium (California or federal) standards, the filing 'expect[s] a material increase in our estimates for environmental liabilities'. It says the non-recoverable portion would be expensed and 'may have a material effect on our earnings in any particular interim reporting period'. It also says PFAS compounds 'likely exist as contaminants at many of our environmental remediation sites'. The EPA decided in June 2020 not to regulate perchlorate federally, a decision that has been challenged, and is considering hexavalent chromium.
- P29: The change of leadership in Washington has already affected arms-export policy. The 10-K, filed 14 days before the analysis date, discloses a Biden-administration pause on pending defense transfers. It names the Kingdom of Saudi Arabia and the United Arab Emirates as customers to which sales could be prevented or restricted. Middle East net sales were $3,940M in 2020 (Aeronautics $1,344M, MFC $1,749M, RMS $847M), about 6.0% of consolidated net sales of $65,398M and essentially flat against $3,944M in 2019.
- P30: On the government's economic efficiency: the FY2021 Consolidated Appropriations Act provides $741B for national defense, of which $704B goes to DoD. FY2021 is the last year of the Bipartisan Budget Act of 2019 caps, so FY2022 has no statutory cap. Government spending is 31.8% of GDP, M2 is growing +25.8% YoY, and COVID relief competes for discretionary dollars. In 2020 the government protected the industry's cash flow: it raised the progress-payment rate from 80% to 90%, which gave the company about $1.2B of net accelerated payments. Policy friction remains. Tax Cuts and Jobs Act R&D amortization would cut 2022 cash from operations by about $2.0B unless repealed.
- P4: Geopolitical rivalry affects the industry globally, not only in one region. In 2020 the U.S. Government awarded new-production F-16 Block 70/72 contracts for Taiwan (66 aircraft) and Bulgaria (8 aircraft), taking F-16 backlog to 128 aircraft. On 14 July and 26 October 2020 China announced it may sanction the company over Taiwan FMS notifications. The filing says rare earth minerals its products need are 'largely controlled by China'. International customers were 25% of 2020 net sales.
- P5: On ESG image and theme rotation: the industry ETF ITA returned -15.3% over the past year, while the S&P 500 traded at 38.6x trailing earnings and CAPE at 34.5x. The company traded at 14.0x trailing P/E against an industry peer median of 15.8x, despite a measured ROIC of 48.5% against a WACC of 8.4%. It runs a formal sustainability program, and its March 2020 proxy reports Dow Jones Sustainability World Index inclusion. Weapons manufacturers are nonetheless commonly excluded by ESG screens.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "ESG-fund ownership and net fund flows for U.S. Aerospace & Defense equities (share of ESG-labelled fund AUM excluding weapons, 2019-2021), separated f (MISSING)
- {"data": "Company or industry estimate of incremental remediation liability under lower perchlorate / hexavalent chromium / PFAS drinking-water standards, and t (MISSING)
- {"data": "FY2022 President's Budget Request DoD and national-defense topline, compared with FY2021 enacted $704B / $741B", "question": "Wie wirtschaftlich effiz (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On reported classic multiples the company is modestly cheaper than its peers on P/E (-11.4%) and EV/EBITDA (-8.7%) and dearer on P/S (+16%, which its higher margin explains). P/B carries no signal because tangible book is negative. Against the three defense-core peers the P/E discount shrinks to about 6%. About a quarter of pre-tax earnings is the FAS/CAS pension adjustment. On its own EPS the stock trades at about 18.8x pension-neutral against 13.96x reported, a pension effect of 4.8 turns, about 2.7 times the 1.79-turn peer discount. The peers' adjustments were not measured, so the discount survives on a pension-neutral basis only if the median peer's after-tax adjustment exceeds about 16% of its earnings, and it is not confirmed as mispricing. The company sits below its own five-year medians on every multiple. The P/E median is inflated by the TCJA year, so EV/EBITDA at -13.1% is the cleanest read: modestly below its band, not at an extreme. Industry-specific peer comparisons (P/FCF, EV/Sales, EV/backlog) cannot be made, and 2022 R&D amortization would push P/FCF from 14.7x to about 21x. The cheapness reflects low growth and pension-heavy earnings rather than distress: this is not a value trap, but it is not an asymmetric value setup either.

**Evidence it rests on**

- P31: The engine measured trailing P/E at 13.96x against a peer median of 15.75x (-11.4%) and EV/EBITDA at 10.43x against 11.42x (-8.7%). On P/S the company is dearer: 1.45x against 1.25x (+16.0%). The five P/E peers are NOC 15.8x, GD 14.9x, HII 9.9x, LHX 30.5x and TXT 39.0x. BA and RTX had no positive P/E. The two names above 30x set the top of the range. The three defense-core peers alone (NOC, GD, HII) have a median of 14.9x, which shrinks the company's discount to -6.3%. Peer by peer, the company is -11.6% against NOC, -6.3% against GD and +41% against HII. 74% of 2020 sales went to the U.S. Government. The company's consolidated GAAP operating margin is 13.2%.
- P32: The 2020 net FAS/CAS pension adjustment was $2,095M: $1,876M operating plus $219M non-operating. That is 25.4% of pre-tax earnings of $8,235M, up from $902M in 2016. After tax at the 16.4% effective rate it is about $1,751M, or about $6.23 per diluted share (281.2M shares). Taking it out of the $24.30 diluted EPS behind the measured 13.96x leaves about $18.07. On its own earnings, the share therefore trades at about 18.8x pension-neutral against 13.96x reported, so the pension adjustment is worth about 4.8 turns of P/E. The measured peer discount is 1.79 turns (15.75x - 13.96x). On segment profit, EV of $103.63B over segment operating profit of $7,152M plus segment D&A of $1,181M gives 12.4x, against the reported 10.43x. EV also leaves out accrued pension liabilities of $12,874M. CAS pension cost recovered in pricing was $1,977M against $1.0B contributed, and prepayment credits stand at $8.3B.
- P33: Against its own five-year medians, the company trades at P/E 13.96x vs 18.02x (-22.5%), EV/EBITDA 10.43x vs 12.00x (-13.1%), P/S 1.45x vs 1.53x (-5.2%) and P/B 15.73x vs 38.64x (-59.3%). The five-year window includes 2017, when the TCJA charge cut diluted EPS to $6.75. Total equity was -$776M at end-2017 and recovered to $1,449M at end-2018 and $3,171M at end-2019. Tangible book is negative: stockholders' equity of $6,015M less goodwill of $10,806M and intangibles of $3,012M leaves -$7.8B, with AOCL at -$16.1B. Net margin from continuing operations rose from 7.7% in 2016 ($3,661M on $47,290M) to 10.5% in 2020 ($6,888M on $65,398M).
- P4: The engine did not measure EV/Sales or P/FCF, both of which Homm's list asks for, or EV/backlog, a defense-specific multiple, for any peer. Company-only figures from the dossier: P/FCF $94.62B / $6.42B = 14.7x (FCF yield 6.8%), EV/Sales $103.63B / $65.40B = 1.58x, EV/backlog $103.63B / $147.1B = 0.70x. 2020 FCF carries net timing of about -$0.44B: +$1.2B of accelerated progress payments, -$2.1B of early supplier payments and +$0.46B of payroll-tax deferral. From 2022, mandatory R&D amortization cuts operating cash by about $2.0B, which would lower FCF to about $4.4B (P/FCF about 21x, yield about 4.7%). Capital returned in 2020 was $3,864M ($2,764M of dividends plus $1,100M of buybacks), and the Aerojet deal needs about $4.4B.
- P5: The January 26, 2021 8-K guides 2021 diluted EPS to $26.00-26.30. At $339.14 that is about 13.0x on a GAAP-to-GAAP forward basis. The dossier's 'Forward P/E 14.0x' equals the trailing figure and is not based on guidance. Guided growth over 2020 continuing EPS of $24.50 is about 6.7%, which puts PEG at about 2.1x on the trailing P/E. The rise in net FAS/CAS from $2,095M to about $2,330M (+$235M pre-tax) accounts for about $0.70 of the ~$1.65 guided EPS gain. The 10-K guides sales up about 4% and segment margin at about 11.0%, against 10.9% in 2020. Quality indicators are strong: FCF/NI 94%, Sloan accrual -0.027, backlog equal to 2.25 years of revenue, ROIC 48.5%.

**Sources**

- 10-K filed 2021-01-28, Item 1: Business
- 10-K filed 2021-01-28, Filing text

**It lacked**

- {"data": "Net FAS/CAS pension adjustment, unfunded pension deficit and pension-adjusted EV for NOC, GD, LHX and HII for fiscal 2020, from their 10-Ks", "questio (MISSING)
- {"data": "Peer P/FCF, EV/Sales, EV/backlog and dividend yield on 2021-02-11 for NOC, GD, LHX and HII", "question": "Ist das Unternehmen in branchenspezifischen  (MISSING)
- {"data": "Daily five-year trailing P/E and EV/EBITDA series with percentiles for LMT, excluding the TCJA-distorted window (Feb 2018 - Jan 2019)", "question": "W (MISSING)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The company is a Wertschöpfer on every basis available. The headline 48.5% ROIC is inflated by USD 16.1B of pension charges to equity, but pension-adjusted ROIC of about 19-23% and CFROI of 22.2% still exceed the 8.4% WACC by more than 10pp. That spread is backed by an FCF yield of about 6.8%, dividend growth of about 9.7% a year, a falling share count, no capital raises and 14.6x interest coverage. Value creation does not follow the GDP cycle: it rests on government pre-financing of working capital and on cost-based pricing. It is therefore durable while DoD financing and profit policy hold. The real invalidation risk is the DoD policy review, specifically a cut below the pre-COVID 80% rate or a change in profit policy, not the unwinding of the 2020 increase, which the company passed on to suppliers. Two things remain open. First, the return on acquired capital: AMMROC destroyed value through USD 302M of impairments; Aerojet's first-year after-tax return on its roughly USD 4.4B price is below WACC before synergies, and some of those synergies pass to the government; and RMS, home of Sikorsky, has the lowest pre-tax return on segment assets at 9.0%, but that ratio is not on WACC's basis, so whether RMS earns its cost of capital cannot be established. Second, the dossier has no dividend-yield history, no consistent multi-year ROIC series and no figures for Aerojet's own returns.

**Evidence it rests on**

- P34: The engine measures ROIC at 48.5% against a WACC of 8.4%, with CFROI at 22.2% (S1/S3). The ROIC can be rebuilt from the filing at about 48%. GAAP operating income of USD 8,644M taxed at 16.4% gives NOPAT of about USD 7,226M. Invested capital is about USD 15,047M (equity USD 6,038M + debt USD 12,169M - cash USD 3,160M). That capital base is unusually small because an accumulated other comprehensive loss of USD 16,121M has been charged against equity, almost all of it pension remeasurement. Adding that loss back, as the company's own compensation-plan ROIC does ('Average Benefit Plan Adjustments' in the 2020 proxy), raises invested capital to about USD 31.2B and lowers ROIC to about 23%. Using segment operating profit (USD 7,152M) instead, which excludes the USD 1,876M FAS/CAS pension adjustment, gives ROIC of about 19%. The proxy's own adjusted three-year ROIC for 2017-2019 was 17.9%. That figure covers a different period and is not compared with 2020.
- P35: Revenue rose every year from USD 47,290M (2016) to USD 65,398M (2020). GAAP operating margin stayed in a band of 12.5-14.3% over that period (5,888/47,290 in 2016; 13.2% in 2020). Backlog grew to USD 147.1B, or 2.25 years of revenue. The customer finances the low capital base behind the high ROIC. Contract assets of USD 9,545M are stated net of about USD 39.7B of progress, performance-based and advance payments (USD 33.0B in 2019), and contract liabilities add another USD 7,545M. In 2020 DoD raised the progress-payment rate from 80% to 90%, worth about USD 1.2B of net accelerated payments. The filing says the company used all of that, plus cash on hand, to pay USD 2.1B to suppliers ahead of their due dates, and that it will keep accelerating supplier payments only if the current DoD policy continues. The filing also says DoD is reviewing its contract-financing and profit policies after a June 2019 GAO report. It adds that earlier DoD changes proposed in 2018 and later withdrawn 'would have had a negative effect on the timing of our cash flows'.
- P36: The dividend per share rose from USD 6.77 (2016) to USD 7.46, 8.20, 9.00 and 9.80 (2020), a compound annual growth rate of about 9.7%. The quarterly rate was raised to USD 2.60 in Q4 2020, which lifts the trailing 2.89% yield to about 3.07% at the new run-rate (10.40/339.14). Free cash flow was USD 6,417M (operating cash flow USD 8,183M less capex USD 1,766M), a 6.8% FCF yield on the USD 94.62B market cap. Of that, 60% was returned to shareholders: dividends of USD 2,764M plus buybacks of USD 1,100M. Operating cash flow was positive every year but uneven: USD 5,189M (2016), 6,476M, 3,138M (2018, after a USD 5.0B pension contribution), 7,311M and 8,183M. No equity was raised, and shares in equity fell from 289M (2016) to 279M (2020). Two items bear on 2021-2022 cash. The filing flags the 2022 R&D-amortization rule as cutting 2022 operating cash flow by about USD 2.0B, and USD 460M of deferred payroll tax falls due in 2021-22.
- P4: Balance-sheet quality: debt is USD 12,169M, mostly fixed-rate public notes, and USD 11,114M of the USD 13,299M principal matures after five years. Cash is USD 3,160M, so cash/debt is 0.26. Interest coverage is 14.6x (operating income USD 8,644M / interest USD 591M), or 12.1x on segment profit. Net debt/EBITDA is about 0.91x (9,009 / [8,644 + 1,290]). The reported D/E of 2.02 rests on equity depressed by the USD 16.1B AOCL; total equity was negative (USD -776M) as recently as 2017. The qualified pension plans are USD 12,871M underfunded. That is offset by about USD 8.3B of CAS prepayment credits that are recoverable through contract pricing.
- P5: Segment pre-tax operating profit as a share of segment total assets was 28.7% for Aeronautics (2,843/9,903), 31.1% for MFC (1,545/4,966), 17.8% for Space (1,149/6,451) and 9.0% for RMS (1,615/18,035). RMS houses the acquired Sikorsky business and USD 6,768M of goodwill. At the 2020 impairment test, Sikorsky's fair value exceeded its carrying value, which includes USD 2.7B of goodwill, by only about 30%. The AMMROC joint venture produced impairments of USD 64M (2017), USD 110M (2018) and USD 128M (2020) before being sold for USD 307M. The pending Aerojet Rocketdyne deal has a transaction value of about USD 4.4B. The 8-K presentation puts it at about 14.3x 2021 EV/EBITDA on consensus values, a forward multiple. The dossier gives the company's own EV/EBITDA (10.4x) only on trailing 2020 EBITDA and has no 2021 EBITDA for the company, so the two multiples cannot be compared. Management expects the deal to 'reduce the prices paid by the U.S. Government' for systems it buys.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "Aerojet Rocketdyne FY2020 audited operating income, invested capital and goodwill, plus any synergy target disclosed by Lockheed Martin for the merger (MISSING)
- {"data": "A 10-year series of ROIC and CFROI on a consistent pension-adjusted basis (NOPAT on segment profit, invested capital with AOCL added back), e.g. the c (MISSING)
- {"data": "Sikorsky reporting-unit standalone operating profit and invested capital (or RMS segment net operating assets excluding non-interest-bearing liabiliti (MISSING)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: PASSED

**Conclusion**

Of Porter's five forces, the company stands out on two: barriers to entry, and the absence of substitutes within its programs of record (the F-35, with at least 1,845 aircraft still in the U.S. objective; the only U.S. SLBM in production; the only combat-proven hit-to-kill interceptor). Customer power is at its maximum and works against it (74% U.S. Government, mandatory cost disclosure, unilateral definitization). Supplier power is real for single-sourced parts, and the company is addressing it by buying Aerojet. Rivalry is an oligopoly managed by the buyer, which spreads awards. The result is a durable, defensible business with high switching costs but without pricing power in Homm's or Buffett's sense. Segment margin sits at about 10.9-11.0% because the price is in effect regulated, and the 48.5% ROIC reflects customer financing rather than price. Left open: market share (the filing states none), any network effect, and any outside verification, since the only participant whose view is visible is the customer, through GAO and DoD.

**Evidence it rests on**

- P37: The F-35 provided 28% of 2020 consolidated net sales and 69% of Aeronautics sales. The company has delivered 611 production aircraft since inception and holds 356 in backlog, of which 120 were delivered in 2020 (46 to international customers). The U.S. Government's inventory objective is 2,456 aircraft, and seven partner countries and six international customers have also committed. The filing gives no U.S./international split of the 611 deliveries. Even if all 611 went to the U.S., at least 1,845 aircraft (2,456 - 611) would remain in the U.S. objective alone. Sustainment 'provides logistics and training support for the aircraft delivered'. Other programs hold similar sole positions: Trident II D5 is 'the only submarine-launched intercontinental ballistic missile currently in production in the U.S.', and PAC-3 missiles 'are the only combat proven Hit-to-Kill interceptors'. Total backlog of $147.1B covers 2.25 years of revenue.
- P38: Customer bargaining power is close to maximal. The U.S. Government provided 74% of 2020 sales and the DoD alone 64%. About 67% of the 25% international share is FMS contracted through the U.S. Government. The company must disclose estimated total costs, and U.S. Government pricing 'generally allows for recovery of our actual costs plus a reasonable profit margin'. The customer unilaterally definitized F-35 LRIP 9 in 2016 and two FMS F-16 upgrade proposals in 2020. Business segment operating margin was 10.9% in 2020 ($7,152M / $65,398M) against 11.0% in 2019 ($6,574M / $59,812M), and 2021 guidance is about 11.0%. Net profit-booking and other adjustments contributed about $1.8B, roughly a quarter of segment profit. The measured consolidated gross margin of 13.23% sits within 0.1 point of the 13.22% operating margin (99.9% conversion) because company-funded R&D and G&A are allocated to contract costs and recovered. The 13.23% also contains a $1,650M credit from 'other unallocated, net', which is mainly the FAS/CAS pension adjustment. Without that line the 2020 gross margin is about 10.7% ((8,654 - 1,650) / 65,398). The dossier does not give the composition of the 10Y median gross margin of 11.1%, so the gap between 13.2% and 11.1% cannot be attributed to price.
- P39: For specific inputs, both of Homm's conditions for supplier power hold. Suppliers are few: the filing says 'we do not have secondary suppliers for some supplies'. There is no quick substitute: qualifying a new supplier 'can under some circumstances take an extended period of time'. Turkish suppliers still make F-35 parts, 'some of which are single-sourced', and DoD permits that supply only through 2022. Rare earth minerals are 'largely controlled by China'. Supplier delays cut 2020 F-35 deliveries 18 aircraft below plan. The company accelerated $2.1B of supplier payments. It also agreed on Dec 20, 2020 to acquire Aerojet Rocketdyne, its propulsion supplier, for a transaction value of about $4.4B, in order to 'integrate Aerojet Rocketdyne s propulsion systems more effectively into its products'.
- P4: Barriers to entry are high but are being lowered on purpose in new domains. OTAs, which the DoD uses to bring in non-traditional defense contractors, are 'less than 2% of total backlog', but DoD has increased their 'frequency of use and size' and the company expects the trend to continue. The filing warns that 'Shorter life-cycle technologies rather than large platforms could also make our existing portfolio less competitive in the future.' On intangibles, the U.S. Government holds rights in IP developed under its contracts and 'may use or authorize others, including competitors, to use such intellectual property.' On rivalry, the company 'often form[s] teams with our competitors', and the government 'may not award us large competitive contracts that we otherwise might have won in an effort to maintain a broader industrial base.' Supporting the barriers: about 60,000 of the 114,000 employees are engineers, scientists and IT professionals; $1.3B of company-funded R&D in each of 2018-2020 (2.0% of revenue per Factor 6); classified work; security clearances; and government-approved business systems.
- P5: The measured ROIC is 48.5% against a WACC of 8.4%, a spread of +40.1%. The balance sheet shows contract assets reported net of progress, performance-based and advance payments of about $39.7B (2020) against $33.0B (2019). Contract liabilities are $7.5B. Stockholders' equity is reduced by $16.1B of accumulated other comprehensive loss, mainly postretirement plans, leaving total equity of $6.0B. The customer is reviewing exactly this arrangement: DoD 'will conduct a comprehensive assessment of the effect that DoD contract financing and profit policies have on the defense industry'. The filing also states that DoD's 2018 financing proposals, later withdrawn, 'would have had a negative effect on the timing of our cash flows.' For competitive verification, the only account in the dossier is the company's own. The engine found peers (BA, NOC, LHX) whose filings name the company as a competitor, but their statements are not in the dossier. The 2019 win rates in the proxy (100% on key focus programs, 76% overall) are also the company's own claims.

**Sources**

- 10-K filed 2021-01-28, Item 1: Business
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "USAspending FY2020 DoD contract obligations by parent vendor (procurement and RDT&E), giving the company's share and the top-five primes' combined sha (MISSING)
- {"data": "Competition and customer-concentration sections of the 2020 10-Ks of Northrop Grumman, L3Harris and Boeing (defense), together with GAO's F-35 sustain (MISSING)
- {"data": "Negotiated profit/fee rates on recently definitized F-35 lots (Lots 12-14) and the company's win/loss record on competitive recompetes over 2018-2020" (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company can grow earnings, but only modestly and only as fast as sales. Segment margin has held at about 10.9-11.0% for three years and is guided at 11.0%, so earnings growth has two sources: sales growth of about 3-4% and share shrink of about 0.6% a year. The resilience through the 2020 recession is real (EPS +11.6%). The 53.2% trailing rate, however, is a tax-and-pension artefact, and pension accounting also supplies about 57% of the guided 2021 underlying increase. On a moderately speculative forward EPS CAGR of 5%, the PEG is about 2.8 (range 2.3-3.5), so this is not a PEG opportunity. The dossier cannot settle the FY2022 budget, the end-2021 pension remeasurement, the 2021 F-35 production rate, or whether Aerojet closes and adds to earnings.

**Evidence it rests on**

- P40: The 53.2% trailing 3-year EPS growth starts from 2017 EPS of 6.75. That figure includes a one-off $6.77-per-share tax-reform charge. Adding the charge back gives a 2017 base of about 13.52, and 13.52 to 24.30 in 2020 is a 21.6% CAGR. Two one-time steps explain much of that rise. First, the federal statutory rate fell from 35% to 21% in 2018. Second, the net FAS/CAS pension adjustment roughly doubled, from $1.0B in 2018 to $2.1B in 2020, as the salaried pension freeze cut FAS service cost from $630M to $101M. The +$1,093M pretax swing is about $914M after tax at the 16.4% 2020 rate. On 281.2M diluted shares that is about $3.25 per share, roughly half of the +6.71 EPS rise from 2018 (17.59) to 2020 (24.30). The operating business grew more slowly: business-segment operating profit rose from $5,877M to $7,152M (10.3% a year), the same pace as sales ($53,762M to $65,398M, 10.3% a year).
- P41: Business-segment operating margin was 10.93% in 2018 ($5,877M / $53,762M), 10.99% in 2019 and 10.94% in 2020 ($7,152M / $65,398M). Management guides about 11.0% for 2021, and its 2021 ranges (sales $67.1-68.5B, segment operating profit $7,355-7,495M) imply 10.95% at the midpoints. Consolidated operating margin is 13.2%, at the 79th percentile of its 14-year filed range (8.7% to 14.3%). The 2019 consolidated margin was 14.3% (8,545 / 59,812), equal to the top of that range. It includes 2019's $2,049M FAS/CAS operating adjustment; without it, 2019 would have been about 10.9%. About 60% of 2020 sales ($39,106M of $65,398M) came from fixed-price contracts. The rest came from cost-reimbursable contracts with negotiated fees.
- P42: 2021 EPS guidance is $26.00-26.30 (8-K filed 2021-01-26). The $26.15 midpoint is +7.6% on reported 2020 EPS of $24.30 and +6.7% on continuing-operations EPS of $24.50. Adding back 2020's $0.34 AMMROC impairment and $0.08 severance gives an underlying 2020 of about $24.92, and on that base the guidance is +4.9% ($1.23). The guidance raises the net FAS/CAS pension benefit from $2,095M to $2,330M. That +$235M pretax is about +$0.70 per share after tax (16.4% rate, 281.2M diluted shares), about 57% of the $1.23 underlying increase. Underlying operating EPS growth in the 2021 guide is therefore only about 2%. The guide also absorbs the mid-2021 AWE exit and leaves out the pending Aerojet acquisition.
- P4: In the 2020 recession year, sales grew 9.3% to $65,398M and continuing-operations EPS grew 11.6% ($21.95 to $24.50). This happened even though supplier delays left F-35 deliveries 18 aircraft short of the 2020 plan. Backlog is $147.1B, about 2.25 years of revenue. Management expects to recognize about 39% of it within 12 months and about 61% within 24 months. Funded backlog is $102.3B. Part of the 2020 resilience was not organic: the filing credits lower travel and overhead spending, and DoD support such as the 90% progress-payment rate (Factor 9). The 14-year operating-margin low of 8.7% shows that much weaker years have existed. The dossier does not say when they occurred or whether EPS grew through them. Factor 6 found that for this company a bad year means a budget downturn, not a recession: FY2022 is the first topline set without a cap, under unified Democratic control.
- P5: Forward 3-year EPS build, 2020 to 2023:
- 2021: $26.15, the guidance midpoint.
- 2022 and 2023: about +3.5% and +4% a year. Sales grow in the low single digits, held back by the full-year loss of AWE, which had about $1.4B of sales (about 2% of revenue) but only about $29M of net earnings. Segment margin stays flat near 11%. The share count shrinks about 0.6% a year, the 2017-2020 trend of 284M to 279M, because $1.1B a year of buybacks is largely offset by ESOP and stock-plan issuance. The pension benefit is held flat after 2021.
- 2023 result: about $28.15, a CAGR of about 5.0% on reported $24.30 (about 4.1% on the underlying $24.92).
- PEG: 14.0x / 5.0 = 2.8, with a range of 2.3 (6% growth) to 3.5 (4% growth). On guided 2021 EPS the P/E is 13.0x, giving a forward PEG of about 2.6. With the 2.89% dividend yield, the PEGY is about 1.8.
- Not included: the $4.4B Aerojet acquisition. The filing says the 2021 outlook does not incorporate it, and its accretion is undisclosed.

**Sources**

- 10-K filed 2021-01-28, Filing text
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Management long-range plan or analyst consensus EPS for FY2022 and FY2023, with the net FAS/CAS pension adjustment assumed for each year", "question": (MISSING)
- {"data": "Diluted EPS and business-segment operating margin for FY2011-FY2015 (the BCA sequestration years), from the company's 10-K filings for those years", " (MISSING)
- {"data": "FY2022 President's Budget Request: DoD topline and procurement/RDT&E split, including F-35 procurement quantities, against FY2021 enacted $704B", "que (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The measured DCF (USD 495.53, +46%) rests on two inputs that do not hold. Revenue growth starts at 9.4% against about 4% guided for 2021. The 13.2% consolidated margin capitalizes the USD 1.9bn FAS/CAS operating adjustment (USD 2.0bn of CAS pension cost recovered in 2020 less USD 0.1bn of FAS service cost) forever, without deducting about USD 1.0bn a year of contributions or the USD 12.9bn deficit. Correcting both gives USD 294 (central; USD 305 with year 1 calibrated to like-for-like unlevered cash) to USD 329 (deficit as debt), with a bear case of USD 234. Implied equity is about USD 82bn against a USD 94.6bn market cap, so by Homm's test there is no safety margin and the stock is fairly to fully valued, justified only at a WACC of about 7.5%. The SOTP shows no hidden value: ULA, AWE and AMMROC are immaterial, and value sits in backlog contracts rather than assets (tangible book about -USD 7.8bn). Left open: the multi-year path of CAS recovery versus contributions, segment peer multiples for a full SOTP, the R&D amortization effect beyond its first year, and whether Aerojet's price of 18.5x FY2019 EBIT is earned through synergies.

**Evidence it rests on**

- P43: The engine's measured DCF (USD 495.53, +46.1%) starts revenue growth at 9.4%, the 2017-2020 CAGR (USD 49,960m to USD 65,398m), and fades it to 2.0%. The filing guides 2021 growth to about 4%. The 26 Jan 2021 8-K puts 2021 net sales at USD 67,100-68,500m, a midpoint of +3.7%, and that range already includes the UK Ministry of Defence taking AWE back into state ownership on 30 June 2021 (AWE had about USD 1.4bn of sales). Only 39% of the USD 147.1bn backlog converts to revenue within 12 months and 61% within 24 months.
- P44: The measured 13.2% operating margin is consolidated GAAP. It includes the FAS/CAS operating adjustment of USD 1,876m (2.9% of sales): CAS pension cost recovered in pricing (USD 1,977m) less FAS service cost (USD 101m). Total segment operating profit is USD 7,152m, a 10.9% margin. Cash pension contributions were USD 1,025m in 2020 and are guided at USD 1.0bn for 2021, against USD 2.1bn of CAS recovery. CAS prepayment credits are USD 8.3bn and the GAAP deficit of the qualified plans is USD 12.9bn. The measured net debt (USD 9,009m) contains no pension item.
- P45: If the 2017 tax law's R&D amortization rule is not repealed, it cuts cash from operations by about USD 2.0bn in 2022. The filing says the effect shrinks over five years and is immaterial in year six, but it quantifies only the first year. Other debt-like items missing from the measured net debt are the CARES payroll-tax deferral of USD 460m, repayable 2021-22, and the nonqualified pension shortfall (USD 1.4bn of liabilities against USD 877m of trust assets, about USD 410m after tax). The central case adds all three (USD 2,000m + 460m + 410m) and subtracts about USD 1,200m for the PV of CAS prepayment credit recovered after year 8, a net USD 1,670m. On tax, the filing's rate reconciliation bridges the 21.0% statutory rate to the 16.4% effective rate as follows: FDII deduction -2.1pp, R&D credit -1.2pp, tax-deductible dividends -0.8pp, excess benefits on share-based awards -0.6pp, other +0.1pp.
- P4: Sum-of-the-parts and transaction evidence. The only sizeable recent deal is Aerojet Rocketdyne: a transaction value of about USD 4.4bn (Dec 2020) against FY2019 revenue of USD 1,981.5m and FY2019 operating income of USD 238.2m (SEC XBRL, CIK 40888, the latest year filed by the analysis date). That is 2.2x FY2019 sales and 18.5x FY2019 EBIT. On the same FY2019 period, Lockheed Martin's EV of USD 103.63bn (2021-02-11) is 1.73x sales (USD 59,812m), 15.8x segment operating profit (USD 6,574m) and 12.1x consolidated EBIT (USD 8,545m). On FY2020 it is 1.58x, 14.5x and 12.0x. Aerojet's FY2020 figures are not available, so a same-period FY2020 comparison cannot be made.
The smaller parts: the 50% ULA stake is carried at USD 691m, and Space equity earnings, mainly ULA, were about USD 135m. AWE produced USD 1.4bn of sales but only USD 29m of net earnings and is being returned to state ownership. AMMROC was sold for USD 307m. The Sikorsky unit's fair value exceeds its carrying value, which includes USD 2.7bn of goodwill, by about 30%. Goodwill of USD 10,806m and intangibles of USD 3,012m against equity of USD 6,038m leave tangible book at about -USD 7.8bn. F-35 alone is 28% of sales.
- P5: Central implied equity value is USD 82.1bn (EV of USD 92,749m less net debt of USD 9,009m and USD 1,670m of debt-like items), against a market cap of USD 94.62bn, about 13% lower. Sensitivities from the same schedule:

| Scenario | Value per share |
|---|---|
| Bear: flat budget 2022-24, 1-2% growth thereafter, WACC 9.0% | USD 234.11 |
| 21% statutory tax (all credits lost) | USD 273.89 |
| 18.5% tax (FDII lost) | USD 284.81 |
| Central | USD 294.16 |
| Year 1 calibrated to like-for-like cash | USD 304.52 |
| GAAP deficit as debt, 13.2% margin held | USD 328.64 |
| Central at WACC 7.5% | USD 344.26 |
| Measured 13.2% margin, no pension correction | USD 376.57 |

The engine's 8.4% WACC uses an 8.66% market risk premium: the 9.82% long-run S&P total return less today's 1.16% 10-year yield.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "Company multi-year pension outlook: projected CAS pension cost, FAS/CAS operating adjustment and required/planned contributions for 2022-2025 (investo (MISSING)
- {"data": "Segment-level EV/EBIT and EV/sales multiples for defense peers (NOC, GD, LHX, RTX) at 2021-02-11, plus Aerojet Rocketdyne FY2020 revenue and operating (MISSING)
- {"data": "Sikorsky reporting-unit carrying value (or 2015 purchase price allocation) and ULA standalone financials", "question": "Stellen bestimmte (im-)materie (MISSING)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

One external catalyst is in view within an appropriate timeframe: the new administration's FY2022 defense budget request, expected in spring 2021. It cuts both ways: roughly +7-13% re-rating upside if the topline is flat, against 21-31% downside if it is cut. The internal catalysts are each under 5% of the $94.6B market cap. They are the Aerojet closing in 2H21; a $3.0B buyback authorization that has gone unused since fiscal Q4 began on September 28 (repurchases fell from $756M in Q1 to $85M in Q3, before the December 20 Aerojet signing, and the filing gives no reason), with 2021 cash now also funding the deal; and the dividend. The Q1 2021 report (12 weeks against 13) is a scheduled test of a backlog that already fell about $2.3B underlying in Q4. There is no ten-bagger or spawner potential, so by Homm's standard there is no significant sign of an emerging positive catalyst, only a binary budget event that skews to the downside. Left open: the release date and content of the request, how long the arms-sales review lasts, the U.S. Government share of the customer financing under DoD review, and any ownership-driven catalyst, because institutional ownership and short interest are unavailable.

**Evidence it rests on**

- P46: The FY2021 appropriation is the last one under the Budget Control Act framework. It provides $741B for national defense, of which DoD gets $704B. The new administration's first FY2022 request is still pending at 2021-02-11, and the dossier gives no release date for it. FY2022 appropriations are due on 1 October 2021. Only 39% of the $147.1B backlog (about $57.4B) converts to revenue in the next 12 months. The 2021 sales guidance midpoint is $67.8B, so roughly $10.4B (about 15%) of 2021 revenue still has to come from orders not yet in backlog. Sized against the company: a re-rating from 13.96x to the 14.9x median of the defense-core peers is worth about +6.8% (about +$6.4B on the $94.6B market cap), and a re-rating to the 15.75x median of all peers is worth about +12.8% (Factor 11). On the downside, a return to the $266.11 52-week low is -21.5% (about -$20.3B), and Factor 15's flat-budget bear value of $234 is -31%.
- P47: Backlog has already started falling. It was $150,447M at 2020-09-27 (Q3 8-K) and $147,131M at 2020-12-31, a drop of $3,316M. $1.0B of that is the adjustment for the AWE re-nationalization, so the underlying decline is about $2.3B. Q4 sales were $17,032M, which implies Q4 orders of about $13.7B (book-to-bill about 0.81), or about $14.7B (about 0.86) before the AWE adjustment. For the full year, backlog rose $3,150M, which implies book-to-bill of about 1.05-1.06. These ratios are approximate, because backlog also falls when risk retirements lower estimated consideration. The January 26, 2021 8-K shows Q1 2021 has 12 weeks against 13 in Q1 2020. If the business grows at about the guided 4% a year, 12/13 x 1.04 x $15,651M puts Q1 2021 sales near $15.0B, about 4% below Q1 2020 even on plan. That figure is my estimate, not guidance.
- P48: The internal catalysts are small relative to the company. The Aerojet Rocketdyne acquisition (transaction value about $4.4B) is 4.7% of the $94.6B market cap. It is expected to close in 2H 2021, subject to regulatory approval and approval by Aerojet stockholders. The $150M termination fee payable to the company in specified cases is 0.16% of market cap. Year-end cash is $3,160M, and the filing says the deal will be financed with cash plus new debt.

Buybacks were $1.1B in 2020 (1.2% of market cap), and they fell through the year: $756M in Q1 (including the $500M accelerated repurchase), $259M in Q2, and $85M in Q3, of which $26M paid for Q2 shares (2020 8-Ks). The fiscal Q4 repurchase table, which runs from September 28 to December 31, shows no program repurchases at all, only 9,987 shares withheld for taxes. That is despite the board adding $1.3B on 25 September. The filing gives no reason for the slowdown. The remaining $3.0B authorization is 3.2% of market cap.

The dividend was raised to $2.60 a quarter ($10.40 a year, a 3.07% run-rate yield).

My rough 2021 cash estimate: cash from operations of at least $8.3B (after the $1.0B pension contribution), less about $1.8B of capex (not guided; 2020 level), less about $2.9B of dividends, leaves about $3.6B against a cash cost for Aerojet of roughly $4.4B.
- P4: Three external policy events have no timing at all.

(1) The arms-transfer review. Middle East sales were $3,940M in 2020, 6.0% of revenue. Saudi Arabia and the UAE are named as customers at risk, and the filing says 'the duration and results of the review are unknown'.

(2) Repeal of the 2022 R&D-amortization rule. The filing puts the first-year cash effect at about $2.0B, which is 2.1% of market cap and which Factor 15 values at no less than $7 per share.

(3) The DoD assessment of contract-financing and profit policy recommended by GAO. Contract assets are stated net of about $39.7B of progress payments, performance-based payments and advance payments from non-U.S. Government customers. The filing does not split out the U.S. Government portion. A DoD review would govern only that portion, so its exposure is some unquantified part of the $39.7B (at most about 42% of market cap). The review has no date.
- P5: A tenfold rise would take market cap to about $946B. At the current 14.0x P/E that needs about $67.6B of net income, about 103% of 2020 revenue ($65.4B). Revenue is bounded by appropriations (DoD's $704B in FY2021). Business-segment margin has held at 10.9-11.0% for three years and is guided at about 11.0%. Factor 14 put forward EPS growth at about 5% a year.

On spawner potential: the 50% stake in ULA is carried at $691M (0.7% of market cap). The Ventures Fund holds only minority stakes. AWE leaves on 30 June 2021 ($1.4B of sales, $29M of net earnings). No spin-off or separation is disclosed.

On Homm's under-owned/over-owned heading: institutional ownership and short interest both read UNAVAILABLE. The only ownership facts point to a concentrated base. Employees hold about 12% through the savings plans (2020 proxy), and State Street held 15.4% at the 2020 record date, mostly as trustee for those plans.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "FY2022 President's Budget Request: DoD topline, procurement and RDT&E accounts, and F-35 procurement quantity, with release date, against the FY2021 e (MISSING)
- {"data": "Institutional ownership % of shares outstanding and short interest % of float for LMT at 2021-02-11, with Q4 2020 13F changes by large holders", "ques (UNAVAILABLE)
- {"data": "Q4 2020 net orders (book-to-bill) by segment; the U.S. Government share of the ~$39.7B customer-payment offset to contract assets; and the status of p (MISSING)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the business half of Homm's test the company passes. Its economics are understood except for classified programs that the filing says cannot be described. Its cash flows are durable (consistent margins over 14 years, FCF positive in 14 of 14 years, USD 147.1bn of backlog, Altman Z 3.86) because they rest on programs of record that run for decades, and that rules out a short of the whole company. On the price half it fails. Factor 15's corrected central value of USD 294 is 13.3% below USD 339.14, so today's price implies only about a 7.5% annual return for a ten-year owner against the engine's 8.4% WACC. It is a blue chip with regulated returns and no pricing power, not a bargain: hold at neutral or below-normal weight, and buy the whole company only at or below about USD 250. Left open: the pension recovery path after 2021, the FY2022 budget, and whether the peer discount holds once pensions are neutralized.

**Evidence it rests on**

- P49: The business model can be understood, but not completely, and the filing says so itself. Some of the work is classified, and the filing says it 'cannot be specifically described'. Classified work is not a side line. In Aeronautics, 'about $450 million for higher volume on classified development contracts' was the second-largest source of the segment's USD 2.6bn sales increase in 2020. Space and MFC also carry classified programs. Two further items are hard to read through. The F-35 is 28% of consolidated sales. Factor 11 found that the net FAS/CAS pension adjustment of USD 2,095M is 25.4% of 2020 pre-tax earnings of USD 8,235M.
- P50: The business passes the ten-year holding test. The engine measured margin durability as CONSISTENT_MARGINS (14 years of history, CV 0.16) and cash-flow predictability as HIGHLY_PREDICTABLE_FCF (CV 0.34, positive in 14 of 14 years). FCF equals 93.9% of net income. Backlog is USD 147.1bn, 2.25 years of revenue, and Altman Z is 3.86 (Safe Zone). Factor 13 found three program-of-record positions: the F-35, with at least 1,845 aircraft still in the U.S. objective of 2,456 after 611 deliveries; Trident II D5, 'the only submarine-launched intercontinental ballistic missile currently in production in the U.S.'; and PAC-3.
- P51: A buyer of the whole company takes on liabilities that the share price keeps out of view. The qualified pension obligation is USD 51.3bn against plan assets of USD 38.4bn, a USD 12.9bn deficit equal to 13.6% of the USD 94.62bn market cap. A 25bp fall in the 2.50% discount rate adds about USD 1.6bn to the obligation. Tangible book is about -USD 7.8bn: equity of USD 6,015M less goodwill of USD 10,806M and intangibles of USD 3,012M. If the 2022 R&D amortization is not repealed, it cuts cash by about USD 2.0bn. The CARES payroll deferral of USD 460M must be repaid in 2021-22. Environmental liabilities are USD 789M against USD 685M of recovery assets.
- P4: The company is a blue chip by scale and durability: USD 65.4bn of sales, the largest program (F-35), and ROIC of 48.5% against a WACC of 8.4%. It is not a blue chip in Buffett's franchise sense. The U.S. Government took 74% of 2020 sales. It unilaterally definitized F-35 LRIP 9 in 2016 and two FMS F-16 upgrade proposals in 2020, and it is reviewing its contract-financing and profit policies. The UK MoD is taking back AWE on 30 June 2021: about USD 1.4bn of sales and USD 29M of net earnings, with USD 1.0bn removed from backlog. Factor 13 found that the high ROIC reflects customer financing, about USD 39.7bn of payments netted against contract assets, rather than pricing power.
- P5: The price fails Homm's second condition. The engine's margin of safety reads MODEST_OVERVALUATION at -13.3%: Factor 15's central scenario gives USD 294.16 against a price of USD 339.14. Factor 15's other scenarios run from USD 234.11 (bear) to USD 328.64, and every corrected case is below the price. Implied central equity is about USD 82.1bn against a market cap of USD 94.62bn. The same central cash flows are worth USD 344.26 at a 7.5% discount rate, so today's price implies an annual return of roughly 7.5% for a holder, below the engine's 8.4% WACC. Undiscounted central FCFF over 2021-2030 totals about USD 64.9bn against an EV of USD 103.6bn. The run-rate dividend is USD 10.40, a 3.07% yield. The filing guides 2021 sales growth of about 4%. The engine's CRV setup (target USD 294.16, stop USD 305.23) puts the stop above the target, so it does not describe a usable long trade.

**Sources**

- 10-K filed 2021-01-28, Item 1A: Risk Factors
- 10-K filed 2021-01-28, Item 1: Business
- 10-K filed 2021-01-28, Filing text

**It lacked**

- {"data": "Company multi-year pension schedule: projected CAS pension cost recovery, FAS/CAS operating adjustment and planned contributions for 2022-2026", "ques (MISSING)
- {"data": "FY2022 President's Budget Request: DoD topline, procurement and RDT&E accounts, and F-35 procurement quantity, against FY2021 enacted USD 704bn", "que (MISSING)
- {"data": "Net FAS/CAS pension adjustments and pension-neutral P/E for NOC, GD and HII for fiscal 2020", "question": "Ist das Unternehmen ein Blue Chip ... oder  (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

A hedge exists, and the search for one was carried as far as the data allow. For this long, defense-prime shorts in LHX (+0.88) and NOC (+0.87) cancel about half of the position's volatility by offsetting the shared appropriations risk, while ITA and XLI cancel only about a third. ITA also partly shorts the company itself (18.63% weight) and adds a commercial-aerospace short that drifts against the long in the measured expansion. Homm's two jobs for the short pull apart. The fundamentally weak names (BA, RTX) do not correlate enough to hedge. The good hedges show no verified weakness: the company's 13.2% versus NOC's 11.1% GAAP margin cannot be called an operating edge without peer pension and segment data. NOC is therefore a pure hedge, and LHX's possible dual role depends on a margin the engine could not compare. Left open: the cost of any derivative or short hedge (IV, borrow and short float are unavailable), the stability of a correlation measured through the COVID crash, the hedge ratio, and the overlap with an actual book. The F-35 concentration (28% of sales), the Aerojet deal and the Turkey and AWE events stay unhedged under any pair.

**Evidence it rests on**

- P52: Over the 252 trading days to 2021-02-11, LMT's price correlation is +0.88 with LHX and +0.87 with NOC (filed FY2020 GAAP operating margin 11.1%, trailing P/E 15.8x). With the two ETFs it is +0.76 with XLI and +0.75 with ITA. A minimum-variance hedge leaves a residual standard deviation of sqrt(1-ρ²): about 0.48σ for an LHX short, 0.49σ for an NOC short, 0.65σ for XLI and 0.66σ for ITA. A single-name pair therefore removes about half of the position's volatility, while an ETF removes only about a third. The window starts around 2020-02-11, so it includes the COVID sell-off.
- P53: ITA is a poor hedge for this long. Factor 4's measured holdings (N-PORT, holdings at 2020-09-30) put 18.63% of ITA's net assets in the company itself and 62.6% in 15 Aerospace & Defense names. These include BA and RTX, which correlate only +0.58 and +0.59 with the position. Their FY2020 GAAP operating margins were -21.9% and -3.3%, and BA had no positive trailing P/E. ITA returned -15.3% over one year. The regime is EXPANSION, which Factor 1 placed in Homm's early phase, where cyclicals lead.
- P54: The F-35 alone is 28% of consolidated net sales and 69% of Aeronautics sales. 2020 deliveries were 120, against 134 in 2019, and 18 below the original 2020 plan because of supplier delays. Several company-specific events are still open: Turkish single-source suppliers may supply only through 2022; the AWE re-nationalisation on 2021-06-30 removed $1.0B from backlog; and the cash acquisition of Aerojet Rocketdyne (transaction value about $4.4B, awaiting regulatory and stockholder approval, expected to close in the second half of 2021) is pending.
- P4: Homm's pair trade gives the short two jobs. On the first job, falling on its own position, the measured evidence points to BA (-21.9% margin) and RTX (-3.3%), but both correlate below 0.6 with the position and so fail the second job, hedging. Among the high-correlation names, LHX (+0.88) has the richest defense multiple, 30.5x against the company's 14.0x and the 15.8x peer median, but its operating margin could not be compared because its latest filed fiscal year ends 2018-06-29. On the as-filed consolidated GAAP basis the engine compared, the company's FY2020 operating margin is 13.2%, against NOC 11.1% (15.8x), GD 10.9% (14.9x) and HII 8.5% (9.9x). The company's 13.2% includes $1,492M of unallocated items, mainly the $1,876M FAS/CAS operating adjustment. Its 10.9% segment margin is on a different, non-GAAP basis, and the dossier gives no segment margin for any peer.
- P5: Options implied volatility, short float and borrow fee all read UNAVAILABLE. Beta is 0.90. Factor 7 judged the market risk to be a valuation correction (CAPE 34.5x, S&P trailing P/E 38.6x, VIX 21.2), with a beta-implied -27% position move in a -30% crash. Qualified pension assets of $38.5B stand against total equity of $6.0B. The long earns a 2.89% dividend yield.

**Sources**

- 10-K filed 2021-01-28, Item 1A: Risk Factors
- Real Price-Correlation Hedge Search (the peers found at the date and the comparison ETF, or the sector list; src/analytics/pairs_engine.py) -- DERIVED_METRIC (computed by this engine, not quoted): ITA is a poor hedge for this long. Factor 4's measured holdings (N-PORT, holdings at 2020-09-30) put 18.63% of ITA's net assets in the company itself and 62.6% in 15 Aerospace & Defense names. These include BA and RTX, which correlate only +0.58 and +0.59 with the position. Their FY2020 GAAP operating margins were -21.9% and -3.3%, and BA had no positive trailing P/E. ITA returned -15.3% over one year. The regime is EXPANSION, which Factor 1 placed in Homm's early phase, where cyclicals lead.
- 10-K filed 2021-01-28, Item 1: Business

**It lacked**

- {"data": "Daily returns of LMT, NOC, LHX, GD, HII and ITA for 2020-02-11 to 2021-02-11, with return volatilities, regression betas and a rolling 60-day correlat (MISSING)
- {"data": "LMT 30- and 90-day ATM implied volatility and put skew; borrow fee and short float for NOC and LHX", "question": "Kann die Position über verschiedene  (UNAVAILABLE)
- {"data": "FY2020 10-Ks of L3Harris (LHX), Northrop Grumman (NOC) and General Dynamics (GD): segment operating margins and FAS/CAS pension adjustments, plus LHX' (MISSING)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Accounting quality passes. Accruals are negative (Sloan -2.7%), FCF covers 94% of net income, the audit opinions are clean with no restatement, and the roughly $1.8B a year of estimate-driven profit is steady and backed by cash. Disclosure is candid on pension, programme losses, goodwill headroom and cash quality. The headline segment profit sits $1,492M below GAAP on a net basis, though it also leaves out stock compensation and impairments. The exception is the contradictory statements on the 2021 F-35 production rate. The engine's Form 4 read shows neither cluster buying nor dumping. The filing's only employee share flow in Q4 2020 was RSU tax withholding. Without transaction-level detail, individual discretionary trades cannot be ruled out. Insider stakes are small (0.17% for the group); long-tenured executives meet their 3-6x ownership rules, while the new chairman-CEO holds about 0.5x his salary. The pay structure is mostly sensible, but the bonus hurdle equals management's own guidance, which was beaten at the maximum 200% payout in 2019 and beaten again in 2020. Still open: the 2020 payout, transaction-level Form 4 detail, the Beneish score and any external measure of employee culture.

**Evidence it rests on**

- P55: For the period before 2021-02-11, the engine's Form 4 read shows neither cluster buying nor dumping. It does not give transaction-level detail, so no single discretionary trade can be confirmed or ruled out. The filing shows one employee share flow for Q4 2020, and it was not discretionary: all 9,987 shares 'purchased' in the quarter were withheld to pay tax on vesting RSUs, at an average of $366.47. Insider stakes are small relative to the company. The 2020 proxy table gives 467,036 shares plus units for all 22 directors, nominees and executive officers. That is 0.17% of the 281,868,391 shares outstanding, or about $158M at $339.14 (proxy-date holdings at today's price). Hewson holds 158,466 of them, including 82,935 options with an $82.01 strike. On an intrinsic basis her position is worth about $47M, roughly 26x her 2019 salary of $1.798M, against a 6x requirement. Taiclet, CEO since June 2020, held 2,735 shares and units at the proxy date. That is about $0.9M, or roughly 0.5x his new $1.7M salary, and he is inside the five-year window to reach 6x. The broad workforce is the real insider block. Defined-contribution plans held 30.5M shares at year-end 2020, about 11% of the 279M outstanding, down from 31.9M a year earlier (-1.4M, -4.4%), even though the company match is mostly paid in stock.
- P56: The annual bonus is 70% financial: sales 20%, segment operating profit 40%, cash from operations 40%. Its 100% target equals the guidance management itself publishes. In 2019 actuals beat the top of the guided range on every metric: sales $59,812M vs $57,250M (+4.5%), segment operating profit $6,574M vs $6,150M (+6.9%), adjusted cash $8,311M vs $7,400M (+12.3%). All three paid the 200% maximum. The 30% strategic component was also scored at 200%, and the proxy concedes those goals 'are not measured against quantitative performance criteria'. The 2017-2019 LTIP paid 171.9%. In 2020 reported results again beat the top of the January 2020 guidance that served as the bonus target: sales $65,398M vs $64,250M (+1.8%), segment operating profit $7,152M vs $6,950M (+2.9%), cash from operations $8,183M vs $7,600M (+7.7%, before any pension adjustment). The 2020 payout factor has not been disclosed yet. Several design features are sound. Long-term pay is 50% PSUs, 30% RSUs and 20% LTIP, measured on relative TSR (50%, capped at 100% when TSR is negative), ROIC and Performance Cash. Performance Cash was cut by $1,959M and ROIC by 1.34pp to remove the tax-reform windfall. The clawback was widened in February 2019, and hedging and pledging are banned. Say-on-pay passed in 2020 with 94.2% of votes for or against (203.9M for, 12.5M against).
- P57: The engine measures a Sloan accrual ratio of -2.7%, well inside Sloan's 10% flag. FCF covers 93.9% of net income ($6.42B FCF against $6.83B net income). The Beneish M-Score is UNAVAILABLE for lack of XBRL coverage. The judgment-driven part of earnings is large but consistent. Net favourable estimate-at-completion adjustments (risk retirements net of reserves) added about $1.8B to segment operating profit in 2020, about 25% of the $7,152M segment total. In 2019 and 2018 they added $1.9B each. The effect on net earnings was about $1.5B, or $5.33 of the $24.30 diluted EPS. The 2020 net figure includes about $745M of unfavourable items, against $930M in 2019. E&Y's opinions on the statements and on internal control are unqualified, and percentage-of-completion revenue is a critical audit matter. E&Y has audited the company since 1994, 27 years. The filing reports no restatement.
- P4: Disclosure is mostly candid, with specific lapses. On the candid side, the 10-K:
- quantifies the cash that came from policy: $1.2B of accelerated progress payments passed on as $2.1B of early supplier payments, plus a $460M payroll-tax deferral;
- names cumulative programme losses: ground-based radar about $250M, EADGE-T about $260M, Warrior about $140M;
- discloses that Sikorsky goodwill headroom is only about 30%;
- states a cash hit of about $2.0B from R&D amortization and $1.8B of potential offset penalties.
The April 2020 earnings release warned that an AMMROC impairment 'could occur as early as the second quarter', and a $128M charge followed in Q2.
Segment operating profit, the non-GAAP measure management promotes and is paid on, was $7,152M. That is $1,492M below GAAP operating profit of $8,644M. The gap is the net of the unallocated items:
- a favourable FAS/CAS operating adjustment of $1,876M (CAS pension cost of $1,977M recovered in contract pricing, less $101M of FAS service cost; FAS pension income itself was only $118M);
- offset by stock-based compensation of $221M, severance of $27M and other net -$136M, which includes the $128M AMMROC impairment.
On the other side, there are lapses. Item 1 and the MD&A contradict each other on the 2021 F-35 production rate, as Factor 6 found; the MD&A says 'we anticipate resuming a pre-COVID-19 production rate in 2021'. There are editorial errors: 'we repurchased $3.0 million of our common shares' where 3.0 million shares is meant, and the dates in the EPS share-count sentence are reversed. A 2018 Form 3 omitted an RSU grant and was amended in 2020. Classified programmes 'cannot be specifically described'.
- P5: The dossier contains no Glassdoor or Kununu ratings, so Homm's culture question cannot be answered from outside management. The filing offers only management's own view:
- about 114,000 employees, about 60,000 of them engineers, scientists and IT professionals;
- more than 11,000 hired in 2020;
- about 20% covered by collective bargaining agreements, which it says it has historically renewed without material disruption;
- engagement surveys are run, but no results are published;
- the 2019 bonus scorecard claims the company 'exceeded targets for employee engagement' and beat its retention target for top performers, without giving figures;
- safety metrics were 'negatively impacted' in 2020;
- diversity: women are 23% of employees overall and 22% of executives; people of colour are 28% overall but 14% of executives.
Leadership turned over in 2020-21. An outside CEO took over in June 2020. Hewson leaves the board in March 2021. Michele Evans, EVP Aeronautics, died in January 2021. Every named successor is an internal promotion. St. John (COO) and Hill (RMS) both joined in 1987 and have more than 30 years at the company. Ulmer's record in the filing begins in 2014, as VP of Operations at Skunk Works, followed by F-35 production and programme roles from 2016; it does not show his total tenure.

**Sources**

- 10-K filed 2021-01-28, Filing text
- DEF 14A filed 2020-03-11, DEF 14A
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Transaction-level SEC Form 4 filings for all Section 16 officers and directors of the company, 2020-02-11 to 2021-02-11, split by transaction code (P  (MISSING)
- {"data": "2021 DEF 14A Compensation Discussion and Analysis: the 2020 annual-incentive payout factor and the maximum-payout thresholds for sales, segment operat (MISSING)
- {"data": "Glassdoor (and Kununu for European sites) rating history for the company, 2016-2021: overall rating, CEO approval and recommend-to-friend, compared wi (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The contract margin sits on a regulated plateau, neither at a cyclical high nor at a low. Segment operating margin was 10.9-11.0% in 2018-2020 and is guided at about 11.0% for 2021. Within that, MFC and Space are compressing, RMS and Aeronautics are recovering, and about a quarter of segment profit (26% in 2020, 28% in 2019) comes from booking-rate revisions that held roughly flat in dollars. The engine's 13.2% consolidated margin and its 71st-percentile reading include a 2.9pp pension accounting credit. The 1.1pp decline from the 2019 high sits in unallocated items: about half is a smaller pension credit, and about half is 2020's AMMROC impairment and severance against 2019's gains. The guided uptick to about 13.4% for 2021 is those items not recurring, not expansion. On GAAP the company beats NOC, GD and HII. Still open are whether that lead holds ex-pension, how CAS recovery runs after 2021 and how Aerojet affects margins. Because the squeeze risk lies with the customer's post-FY2021 pricing levers, the margin supports only a normal-sized long with no expansion premium.

**Evidence it rests on**

- P58: The engine's 13.2% consolidated GAAP operating margin combines two different things. The 13.2% sits at the 71st percentile of the company's own 14-year range and 1.3pp above the 11.9% 10-year median. The first part is business-segment operating profit of $7,152M, which is 10.9% of $65,398M revenue. That compares with 11.0% in 2019 ($6,574M of $59,812M) and 10.9% in 2018 ($5,877M of $53,762M), and management guides 'approximately 11.0%' for 2021. The second part, about 2.3pp, is unallocated items of $1,492M. The largest of these is the FAS/CAS pension operating adjustment of $1,876M, worth 2.9pp of revenue. That adjustment was $2,049M in 2019 and fell as CAS pension cost dropped from $2,565M to $1,977M. The filing's five-year table gives consolidated operating margins of 12.5% (2016), 13.5% (2017), 13.6% (2018), 14.3% (2019) and 13.2% (2020). 2020 is the second-lowest of the five and 1.1pp below the 2019 high. About 1.0pp of that decline comes from shrinking unallocated items (3.3% to 2.3% of revenue), not from the segments. Without the FAS/CAS adjustment the consolidated margin would have been 10.3% in 2020 and 10.9% in 2019.
- P59: The segment margins diverge beneath the flat total. MFC fell from 14.7% (2018) to 14.2% (2019) to 13.7% (2020), on lower risk retirements on PAC-3 and THAAD and a reduced profit booking rate on the Apache sensors program. Space went from 10.8% to 11.0% to 9.7%, on lower risk retirements on AEHF and equity earnings of $135M (mainly ULA) against $145M the year before. RMS rose from 9.1% to 9.4% to 10.1%, helped because $80M of 2019 army-sustainment charges did not recur. Aeronautics moved from 10.7% to 10.6% to 10.8%. The 10-K says non-volume adjustments, including net profit booking-rate changes, added about $1.8B to segment operating profit in 2020 and $1.9B in 2019 (rounded). The company's 26 January 2021 release puts them at about 26% of segment operating profit in 2020 and 28% in 2019. The segment-level changes in the 10-K (Aeronautics +$90M, MFC -$40M, RMS +$15M, Space -$100M) sum to about -$35M, so net adjustments were roughly flat at about $1.8-1.9B. They include about $745M of unfavorable items in 2020 against $930M in 2019. The favorable risk retirements behind them therefore fell by roughly $0.2B, from about $2.8B to about $2.6B. On the company's percentages, segment profit excluding these adjustments rose from roughly 7.9% of sales in 2019 to 8.1% in 2020.
- P60: Three near-term drivers point flat to down at segment level. (a) Reimbursements under CARES Act Section 3610, extended to 31 March 2021, add sales at no profit or fee. (b) Lower travel and overhead spending under COVID restrictions partly cushioned 2020, and that saving reverses as operations normalise. (c) The mix is drifting toward cost-reimbursable work, whose share of sales rose from 38.2% (2018) to 39.5% (2019) and 40.2% (2020). Space is the most cost-reimbursable segment (81%, $9,633M of $11,880M) and has the lowest margin, 9.7%. It is guided to a lower 2021 margin as hypersonics and Next Gen OPIR development grow and as AWE is re-nationalised on 30 June 2021. For 2021 management guides Aeronautics slightly higher, MFC slightly lower, RMS in line and Space lower. The 26 January 2021 outlook of $7,355-7,495M segment operating profit on $67,100-68,500M sales implies a 10.9-11.0% margin. The consolidated outlook of $9,040-9,180M implies about 13.4%, against 13.2% in 2020. On the macro side, Factor 8 found input-cost pressure mild (PPI +0.8%, ECI +2.5%) on a book that is about 60% fixed-price.
- P4: The engine measures peers on a like-for-like basis: consolidated GAAP operating income over revenue, for fiscal years ending 31 December 2020. On that basis the company's 13.2% is above every measured peer: NOC 11.1%, GD 10.9% and HII 8.5%. The peer median is 8.5% across five companies. BA (-21.9%) and RTX (-3.3%) are depressed by commercial aerospace. The premium over the budget-funded primes is 2.1-4.7pp. However, 2.9pp of the company's 13.2% is its FAS/CAS pension operating adjustment, and the dossier does not give the peers' equivalent items. The filing says its U.S. Government pricing generally allows recovery of actual costs plus a reasonable profit margin.
- P5: The party that can trigger a margin squeeze is the customer, not a competitor. The filing records unilateral definitization by the U.S. Government: the F-35 LRIP 9 contract in 2016 and two FMS F-16 upgrade proposals in 2020. It also warns of three related risks: negotiation offers based on what the customer thinks costs should be, DoD's stated assessment of contract financing and profit policies following the June 2019 GAO report, and fixed-price contracting for development programs. The F-35 program, 28% of sales, lists 'continuing to reduce the unit production costs, and achieving cost targets' among its challenges. Competitive entry is small: OTAs are below 2% of backlog. On the company's own side, it agreed on 20 December 2020 to buy Aerojet Rocketdyne for a transaction value of about $4.4B. Sales to the company were about 33% of Aerojet's 2019 net sales, and Aerojet supplies propulsion for PAC-3, THAAD, ATACMS and Orion. The deal brings that supplier in-house. Management says it will reduce prices paid by the U.S. Government, and the deal is not in the 2021 guidance. The filing also warns that vertical integration by tier-1 primes could limit access to suppliers.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "2020 FAS/CAS pension operating adjustments (or the CAS pension cost and FAS service cost) for Northrop Grumman, General Dynamics and Huntington Ingall (MISSING)
- {"data": "The company's 14-year history of business-segment operating margin and of the FAS/CAS operating adjustment, with the basis of each year's consolidated (MISSING)
- {"data": "Company projection of CAS pension cost recovery for 2022-2025 (beyond the ~$2.1B guided for 2021), and Aerojet Rocketdyne's segment operating margins  (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

The bottom-up CRV fails Homm's 3:1 test in both directions. For a long it is negative (-1.3:1): the corrected central target of USD 294.16 is below the USD 339.14 price, and the mechanical 10% stop at USD 305.23 sits inside the fair-value band rather than at a thesis-invalidation level. The only 3:1+ figure, 4.6:1 on the USD 495.53 DCF, rests on 9.4% growth against the filing's ~4% guide, and the best corrected upside reaches 1.1:1. Neither the ~1.2:1 macro backdrop nor a short (at most 2.8:1 even toward the bear value) changes that. A 3:1 long needs an entry near USD 234 with a stop near USD 211, below Factor 17's USD 250. Homm's second question, the CRV across the portfolio's asset classes and positions, cannot be answered because the dossier contains no portfolio or position data. The 3:1 entry level also stays sensitive to the unmeasured volatility-based stop and to the post-2021 pension path.

**Evidence it rests on**

- P61: The engine's bottom-up CRV is -1.3:1, and the arithmetic holds: (USD 294.16 target - USD 339.14 price) / (USD 339.14 - USD 305.23 stop) = -44.98 / 33.91 = -1.33. The stop is a mechanical 10.0% stop (339.14 x 0.90 = 305.23). It sits above Factor 15's central value of USD 294.16 and also above its cash-calibrated variant of USD 304.52. Factor 7 found the top-down macro CRV only mildly positive at roughly 1.2:1: CAPE 34.5x, VIX 21.2, beta 0.90, and a beta-implied -13.5% in a 15% index correction.
- P62: The only upside figure that clears 3:1 is the engine's measured DCF of USD 495.53, which gives (495.53 - 339.14) / 33.91 = 4.6:1. That model starts revenue growth at 9.4%, the 2017-2020 CAGR, while the filing guides about 4% for 2021. Factor 15 changed only the growth path to follow guidance and kept the 13.2% margin, and the value fell to USD 376.57. Against the same stop that is (376.57 - 339.14) / 33.91 = 1.10:1. Factor 15's WACC-7.5% case of USD 344.26 gives 0.15:1.
- P63: The quarterly dividend was raised to USD 2.60 in Q4 2020, a run-rate of USD 10.40 a year (3.07% at USD 339.14). Take the central target of USD 294.16, add one year's run-rate dividend, and keep the same 10% stop. A 3:1 CRV then needs an entry E where 294.16 + 10.40 - E = 3 x 0.10E, which solves to E = 304.56 / 1.3 = USD 234.28, with the stop at USD 210.85. Without the dividend the entry is USD 226.28. Factor 17's suggested buy level of USD 250 gives (304.56 - 250) / 25 = 2.18:1, or 1.77:1 without the dividend.
- P4: The mirror-image short also fails 3:1. Reward to the central target is 339.14 - 294.16 = 44.98, less USD 10.40 of dividend a short seller pays over a year, which leaves 34.58. A 3:1 short needs a stop no more than USD 11.53 above the price, at USD 350.67 (+3.4%). Factor 15's own WACC-7.5% value of USD 344.26 and its growth-corrected USD 376.57 both sit near or above that level, and the 52-week range spans 39.4% of its high. Even taking the bear value of USD 234.11 as the target with a 10% stop gives (105.03 - 10.40) / 33.91 = 2.79:1. Borrow cost, short interest and implied volatility are UNAVAILABLE.

**Sources**

- Yahoo Finance Real-Time Quote / Market Price -- DERIVED_METRIC (computed by this engine, not quoted): The engine's bottom-up CRV is -1.3:1, and the arithmetic holds: (USD 294.16 target - USD 339.14 price) / (USD 339.14 - USD 305.23 stop) = -44.98 / 33.91 = -1.33. The stop is a mechanical 10.0% stop (339.14 x 0.90 = 305.23). It sits above Factor 15's central value of USD 294.16 and also above its cash-calibrated variant of USD 304.52. Factor 7 found the top-down macro CRV only mildly positive at roughly 1.2:1: CAPE 34.5x, VIX 21.2, beta 0.90, and a beta-implied -13.5% in a 15% index correction.
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Options implied volatility (30/90-day ATM) and daily price history for LMT, 2020-02-11 to 2021-02-11, to set a volatility-based stop instead of the fi (UNAVAILABLE)
- {"data": "Company multi-year pension schedule: projected CAS pension cost recovery, FAS/CAS operating adjustment and planned contributions for 2022-2025", "ques (MISSING)
- {"data": "The portfolio's holdings, with each position's target, stop, weight and asset class", "question": "Wie verteilt sich das CRV innerhalb meines Portfoli (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Scenario probabilities can be calculated. On conservative weights (25% real-growth re-rating to +12.8%, 40% unchanged, 25% de-rating to USD 294, 10% at -27%), the expected 12-month total return at USD 339.14 is about +0.2% and the risk-adjusted CRV is about 1.05:1 long and 0.95:1 short, well short of Homm's 3:1. On the engine's own two-branch framing, a long cannot succeed at all, because the 'right' branch (-13.3%) is itself a loss. A clean long outcome needs a request with nominal growth above 1.4% CPI in procurement and RDT&E, because the flat-nominal relief case triggers the thesis's own real-terms kill-factor. I put the chance of that outcome near 25%; the valuation thesis of USD 294 or below has about a 35% chance. Still open: the content of the FY2022 request, the duration of the arms review, a market-implied check on the weights (implied volatility unavailable), and the pension path that sets the level of scenario C.

**Evidence it rests on**

- P64: The engine gives the thesis a payoff of -13.3% if right (Factor 15's central value, USD 294.16, against USD 339.14) and -10.0% if wrong (the mechanical stop at USD 305.23). For a long position, both branches lose money. The filing's own 2021 outlook (sales about +4%, cash from operations of at least USD 8.3bn) assumes no significant cuts to customer budgets and no extended continuing resolution. FY2021 is the last year under the BCA caps. 39% of the USD 147.1bn backlog turns into revenue within 12 months and 61% within 24 months. The FY2022 request had not been released at 2021-02-11. I replace the two branches with four 12-month scenarios: (A) a request with real growth, re-rating to the 15.75x peer median: 25%, +12.8% (about USD 383; Factor 16's sizing); (B) a flat nominal request with the multiple unchanged: 40%, 0%; (C) a de-rating to the corrected central value: 25%, -13.3% (USD 294); (D) a nominal cut, cancelled arms sales or a market crash: 10%, -27% (the 0.90 beta on a -30% index move, between the 52-week low at -21.5% and Factor 15's bear case at -31%). Probability-weighted price move: 0.25x12.8 + 0.40x0 - 0.25x13.3 - 0.10x27 = -2.8%. With the 3.07% run-rate dividend added to every scenario: +0.2%.
- P65: Risk-adjusted CRV from the four scenarios. Price only: weighted upside 0.25 x 12.8 = 3.20 against weighted downside 0.25 x 13.3 + 0.10 x 27 = 6.03, so 0.53:1. Total return with the 3.07% dividend in every branch: upside 0.25 x 15.87 + 0.40 x 3.07 = 5.20 against downside 0.25 x 10.23 + 0.10 x 23.93 = 4.95, so 1.05:1. The mirror-image short, which pays the dividend in every branch, comes to 4.95 / 5.20 = 0.95:1. The probability that the valuation thesis plays out (price at or below USD 294 within 12 months) is C + D = 35%. For the long to reach 3:1 on price with C at 25% and D at 10%, A would need a probability of 18.08 / 12.8 = 141%. Even with no tail and C halved to 12.5%, A would need 39% with no other downside left.
- P66: The DoD's FY2021 allocation is USD 704bn. CPI inflation is 1.4% year on year. The engine's primary kill-factor is 'a budget request with real-terms cuts to procurement accounts'. Factor 16's exit rule cuts on a nominal topline below USD 704bn or on real-terms cuts to procurement or RDT&E. Its relief catalyst is a request that is 'flat in nominal terms'.
- P4: The review of pending arms transfers has no stated end: the filing says its duration and results are unknown. 2020 Middle East sales were USD 3,940M, 6.0% of USD 65,398M. International customers took 25% of sales, and the filing names Saudi Arabia and the UAE as possible restricted customers. Options implied volatility is UNAVAILABLE, so the scenario weights cannot be checked against market-implied odds.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- Fundamental Micro Sub-Cluster Analysis -- DERIVED_METRIC (computed by this engine, not quoted): Risk-adjusted CRV from the four scenarios. Price only: weighted upside 0.25 x 12.8 = 3.20 against weighted downside 0.25 x 13.3 + 0.10 x 27 = 6.03, so 0.53:1. Total return with the 3.07% dividend in every branch: upside 0.25 x 15.87 + 0.40 x 3.07 = 5.20 against downside 0.25 x 10.23 + 0.10 x 23.93 = 4.95, so 1.05:1. The mirror-image short, which pays the dividend in every branch, comes to 4.95 / 5.20 = 0.95:1. The probability that the valuation thesis plays out (price at or below USD 294 within 12 months) is C + D = 35%. For the long to reach 3:1 on price with C at 25% and D at 10%, A would need a probability of 18.08 / 12.8 = 141%. Even with no tail and C halved to 12.5%, A would need 39% with no other downside left.

**It lacked**

- {"data": "FY2022 President's Budget Request: DoD topline, procurement and RDT&E accounts and F-35 procurement quantity, against the FY2021 enacted USD 704bn", " (MISSING)
- {"data": "LMT options implied volatility (30/90/180-day ATM and skew) at 2021-02-11", "question": "Ist es möglich Wahrscheinlichkeiten für verschiedene Szenarie (UNAVAILABLE)
- {"data": "Company multi-year pension schedule: projected CAS pension recovery, FAS/CAS operating adjustment and planned contributions for 2022-2025", "question" (MISSING)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

The Greenblatt check backs the quality leg of the thesis but not a cheapness case. The #1 ROC (68.3%) survives both pension-neutral EBIT (53.5%) and Greenblatt's stricter capital definition (86.5%), though it reflects DoD pre-financing of about USD 39.7B of working capital. The #1 earnings yield (8.3%) rests on the USD 1,876M FAS/CAS credit, which is larger than the 1.1pp lead over GD, and on an EV that leaves out the USD 12.9B pension deficit. On a consistent basis the yield is about 5.8-6.5%, in line with Factor 15's fair-to-full valuation. The disagreement between screen and thesis is explained by pension accounting and a 2022 cash tax the thesis already prices, so no Fauxpas was found. Still open: a market-wide rank, a pension-neutral comparison with peers, and the check against published analyses, for which the dossier has no material.

**Evidence it rests on**

- P67: The engine ranks the company #1 of 4 on ROC at 68.3%, against GD 38.7%, NOC 31.7% and RTX -8.4%. That figure can be rebuilt from the filing as EBIT of USD 8,644M over USD 12,658M of capital: current assets of 19,378 less current liabilities of 13,933, plus net PP&E of 7,213. Greenblatt's own definition excludes cash (3,160) and current debt (500), which leaves USD 9,998M of capital and an ROC of 86.5%, so the engine's figure is the conservative one. The rank does not depend on the pension credit: taking out the USD 1,876M FAS/CAS operating adjustment still leaves 6,768 / 12,658 = 53.5%. The capital base is small because contract assets of USD 9,545M are stated net of about USD 39.7B of customer progress, performance-based and advance payments, and contract liabilities add another USD 7,545M. Had the customer financed none of that, capital would be about USD 49.7B and ROC about 17%.
- P68: The engine's earnings yield is 8.3%, which is 2020 operating income of USD 8,644M over an EV of USD 103.63B. That EBIT includes the USD 1,876M FAS/CAS operating adjustment, worth 1.81pp of earnings yield on its own. The company's lead over the #2 name, GD at 7.2%, is only about 1.1pp. Without the adjustment EBIT is USD 6,768M and the yield is 6.5%. The EV also leaves out USD 12,874M of accrued pension liabilities. Counting them as debt-like gives an EV of USD 116.5B and a yield of 5.8% on the pension-neutral EBIT.
- P69: The engine ran the screen on 4 names only. One of them, RTX, has negative EBIT (ROC -8.4%, EY -1.4%), so the #1 rank is in practice a ranking against GD and NOC. All three defense primes score high on ROC (31.7-68.3%), as they would under a government-pre-financed working-capital model shared across the industry. No market-wide Magic Formula rank, the universe Greenblatt's construction actually uses, is available at this date.
- P4: The filing states that, unless Congress repeals the provision, mandatory R&D amortization will cut operating cash by about USD 2.0B from 2022. That is a cash-tax effect that EBIT, and therefore EBIT/EV, never registers. Factor 15's central value of USD 294 already adds this USD 2,000M to net debt as the filing's first-year figure. The dossier contains no published third-party analyses or consensus estimates for the company. Its 'Forward P/E 14.0x' equals the trailing 13.96x and does not reflect the company's guided 2021 EPS of USD 26.00-26.30, about 13.0x.

**Sources**

- 10-K filed 2021-01-28, Filing text
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- Joel Greenblatt Magic Formula Screening Engine -- DERIVED_METRIC (computed by this engine, not quoted): The engine ran the screen on 4 names only. One of them, RTX, has negative EBIT (ROC -8.4%, EY -1.4%), so the #1 rank is in practice a ranking against GD and NOC. All three defense primes score high on ROC (31.7-68.3%), as they would under a government-pre-financed working-capital model shared across the industry. No market-wide Magic Formula rank, the universe Greenblatt's construction actually uses, is available at this date.

**It lacked**

- {"data": "Market-wide Magic Formula ranking on 2021-02-11 (Greenblatt universe: US stocks above about USD 1B market cap, excluding financials and utilities), gi (MISSING)
- {"data": "FY2020 FAS/CAS operating adjustment, accrued pension liability and EBIT for GD and NOC from their 10-Ks, to compute pension-neutral EBIT/EV and ROC ra (MISSING)
- {"data": "Published sell-side research at 2021-02-11: consensus 2021-2022 EPS and EBIT, target-price range and rating distribution for LMT", "question": "Unters (MISSING)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The thesis is long-term: it rests on decades-long programmes of record compounding at about 7.5% a year at $339. In front of it sits a short-term catalyst, the FY2022 request, due within 1-3 quarters but undated, with a downside skew of about +7-13% against -21-31%. Its fundamental confirmation is medium-term: only 61% of the $147.1B backlog converts within 24 months, so roughly half of 2022 revenue is still to be booked and the budget's effect shows only in 2022-23 results. That combination fits a long-horizon defensive or income holding at neutral or below-normal weight. It does not fit a short-term event trade or a 12-24 month re-rating bet, because that window holds the AWE exit, CARES repayment, the Aerojet funding and about $2.0B of R&D-amortization cash tax, with no dated positive. Macro-wise, recession risk (0.3%) does not threaten the window, but the fiscal squeeze and early-cycle rotation weigh over the medium term. Left open: whether the timeframe fits the investor's own portfolio (no mandate given), the request's release date and content, and whether the R&D amortization is repealed.

**Evidence it rests on**

- P70: The catalyst comes in two stages, and the dossier dates neither. The new administration's FY2022 defense request had not been released at 2021-02-11. FY2021 ($741B national defense, $704B DoD, signed 2020-12-27) is the last year of the BCA caps, and FY2022 starts on 1 October 2021. Management states that its own 2021 outlook (sales $67.1-68.5B, EPS $26.00-26.30, cash from operations of at least $8.3B) assumes no extended continuing resolution. Factor 16 sized the request's price effect at +6.8% to +12.8% (re-rating to the 14.9x or 15.75x peer medians) against -21.5% to -31% (the $266.11 52-week low, or the $234 bear value).
- P71: The backlog conversion schedule fixes the verification window. Of the $147.1B backlog, 39% (about $57.4B) converts within 12 months and 61% (about $89.7B) within 24 months, so only about $32.4B falls in year two. Set against the 2021 sales midpoint of $67.8B, backlog covers about 85% of 2021 revenue. Set against 2022 revenue, it covers about 48% even if sales stay at the 2021 level, and about 46% with about 4% growth (my estimate). About $57.4B (39%) converts only after 24 months. The engine's 2.25-year coverage ratio therefore overstates how much of the next two years is locked in.
- P72: The 12-24 month window holds several dated headwinds and no dated internal positive. AWE leaves on 30 June 2021 (about $1.4B of sales, about $29M of net earnings, $1.0B already removed from backlog). The $460M CARES payroll-tax deferral is repaid in 2021-22. Aerojet (about $4.4B, financed with cash on hand plus new debt) is expected to close in 2H21; the merger agreement sets an outside date of 21 December 2021, extendable to 21 March 2022. If R&D amortization is not repealed, it removes about $2.0B of cash from operations beginning in 2022. The only offsetting event, a repeal, has no date. My estimate: 2021 FCF of about $6.5B (CFO of at least $8.3B less capex of about $1.8B) falls to about $4.5B in 2022, about 30% below the $6.417B run-rate.
- P4: Business-cycle risk over the window is negligible. Recession probability is 0.3%, real GDP is growing 4.0%, Fed funds are at 0.09%, M2 is up 25.8% and the 10Y-2Y curve is +1.05%. Factor 4 measured the industry's average absolute macro correlation at 0.186. The macro forces that do bear on the timeframe are fiscal: government spending is 31.8% of GDP and Factor 9 found a deficit of 16.2% of GDP. A second force is early-cycle rotation: Factor 1 places the economy in the early phase, ITA is down 15.3% over one year, and Factor 3 found sector ETF outflows. The filing itself names COVID-related spending as competing for defense dollars. About 60% of 2020 sales ($39,106M of $65,398M) were fixed-price.
- P5: The underlying cash stream runs for decades. On the F-35 (28% of sales), 611 aircraft have been delivered against a U.S. inventory objective of 2,456, and 356 are in backlog. Trident II D5 is the only U.S. SLBM in production. Factor 17 found that $339.14 implies about a 7.5% annual return for a ten-year owner, below the 8.4% WACC. Factor 15's central value is $294.16 (-13.3%). Guided 2021 growth is about 4%, and the run-rate dividend is $10.40 (a 3.07% yield). Factor 17's whole-company buy level is about $250 or below.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "FY2022 President's Budget Request: release date, DoD topline, and the procurement, RDT&E and F-35 quantity lines against FY2021 enacted ($704B DoD)",  (MISSING)
- {"data": "The investor's portfolio mandate: planned holding period, turnover target, and the sleeve the position would sit in (event-driven, core quality or inc (MISSING)
- {"data": "Institutional ownership % and short interest % of float for LMT at 2021-02-11, with 13F changes for Q4 2020", "question": "Passt der Zeitraum zur makr (UNAVAILABLE)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

Homm's 'great company, bad long' paradox is present. The business earns well above its cost of capital on every basis: pension-adjusted ROIC of about 19-23% against an 8.4% WACC, and positive FCF in 14 of 14 years. But at USD 339.14 the price sits about 13% above Factor 15's cash-pension central value of USD 294.16. The headline signals that make the stock look both great and cheap (48.5% ROIC, 13.2% margin, 14.0x P/E) all draw on the USD 2.1bn GAAP-vs-CAS pension difference. Regardless of quality, intrinsic value does not justify a long at the engine's WACC; it does only at about a 7.5% discount rate. The paradox therefore argues for neutral or below-normal weight with entry at or below about USD 250, and it does not turn into a short. Still open: the right discount rate for this low-beta government cash stream, the pension recovery path after 2021, the FY2022 budget, and whether the peer discount survives on a pension-neutral basis.

**Evidence it rests on**

- P73: The business is genuinely high-quality, but its returns are set by regulation, not by pricing power. The engine measures ROIC at 48.5% against an 8.4% WACC. Factor 12 rebuilt that figure: it is inflated by USD 16.1bn of pension losses charged against equity. On a pension-adjusted basis, ROIC is about 19-23% and CFROI is 22.2%, still a spread of about 11-15pp over the cost of capital. Segment operating margin was 10.9% in 2020 and 11.0% in 2019. Contract assets are stated net of about USD 39.7bn of customer progress, performance-based and advance payments.
- P74: The net FAS/CAS pension adjustment rose from USD 902m in 2016 to USD 2.1bn in 2020 (USD 2,095m), which is 25.4% of 2020 pre-tax earnings of USD 8,235m. The filing guides it to about USD 2.3bn for 2021. On reported earnings the stock trades at 14.0x, against a 15.8x peer median. Factor 11 put the company's pension-neutral P/E at about 18.8x. The peers' own pension adjustments were not measured, so the peer comparison cannot be redone on a pension-neutral basis.
- P75: Factor 15's central value is USD 294.16 against a price of USD 339.14 (-13.3%). Its corrected scenarios range from USD 234.11 (bear case) to USD 328.64 (GAAP pension deficit treated as debt), and all of them sit below the price. The price is reached only on one of two assumptions: a 7.5% discount rate (USD 344.26), or the 13.2% margin held with no pension correction (USD 376.57). Behind the correction, the filing guides about USD 1.0bn of 2021 contributions against about USD 2.1bn of CAS recovery, a surplus that is not permanent. The engine's CRV setup is -1.3:1, because the USD 305.23 stop sits above the USD 294.16 target.
- P4: For 2021, management guides net sales up about 4%, business segment operating margin of about 11.0% (against 10.9% in 2020), and cash from operations of at least USD 8.3bn after USD 1.0bn of pension contributions. Factor 14 put the forward EPS growth rate at about 5% and the PEG at about 2.8. The price is 1.153x the central value (339.14 / 294.16). At 5% annual growth in value, a flat share price would take about 2.9 years to meet intrinsic value (ln 1.153 / ln 1.05).
- P5: The mirror case does not apply, and a bad long does not imply a good short. 611 F-35s have been delivered against a U.S. inventory objective of 2,456 aircraft. FCF was positive in 14 of 14 years (Factor 17). The dividend yields 2.89%, which a short seller pays, and asset beta is 0.90. The 13.3% overvaluation is smaller than the valuation swing from the discount-rate assumption alone: the central value is USD 344.26 at a 7.5% WACC. Short interest is UNAVAILABLE, so the market's positioning cannot be read.

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Filing text

**It lacked**

- {"data": "Company multi-year pension schedule: projected CAS pension cost recovery, FAS/CAS operating adjustment and planned contributions for 2022-2026", "ques (MISSING)
- {"data": "Fiscal 2020 net FAS/CAS pension adjustments and pension-neutral P/E for NOC, GD, LHX and HII", "question": "Bezieht sich die Analyse auf ein sehr gute (MISSING)
- {"data": "FY2022 President's Budget Request: DoD topline, procurement and RDT&E accounts, and F-35 procurement quantity against the FY2021 enacted USD 704bn", " (MISSING)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

At USD 339.14 the market prices more than the thesis Factors 1-20 built. It pays for about 6.25% revenue growth in year one against management's guided ~3.7% (USD 67.1-68.5bn). The same price can be reached if the market instead discounts at about 7.5% rather than 8.4%, or treats the finite CAS-pension cash surplus and the GAAP margin as permanent. Both also assume the benign FY2022 budget that management's guide takes for granted. The stock looks cheap on P/E (about 13x guided EPS) but is fully valued on cash: good budget news can lift it only to about the peer median (about USD 383, +13%), while bad news has 21-31% downside. So no significant positive mispricing is evident, and a long here is not supported above Factor 15's USD 294. Left open: actual sell-side consensus, options and short-interest positioning, and whether the premium in the price is growth, discount rate or pension, which the inverted DCF alone cannot separate.

**Evidence it rests on**

- P76: The price of USD 339.14 is what the engine's DCF gives at +6.25% revenue growth in year one, fading to +2.00% by year ten, with every other assumption held at Factor 15's central case. Management's own 2021 figures are lower. The 10-K says about +4%. The 26 Jan 2021 8-K range of USD 67,100-68,500m on 2020 sales of USD 65,398m is +2.6% to +4.7%, midpoint +3.7%, and that range already absorbs the AWE exit on 30 June 2021. Growth of 6.25% would mean 2021 sales of about USD 69,485m. That is roughly USD 1.7bn above the guided midpoint and about USD 1.0bn above the top of the range. Backlog covers about USD 57.4bn of 2021 revenue (39% of USD 147.1bn).
- P77: The same price can be reached without extra growth, through either of two other assumptions that may already be priced. (a) Factor 15's central case discounted at 7.5% instead of the engine's 8.4% gives USD 344.26 (+1.5%). (b) The 13.2% GAAP margin held forever, with the pension deficit counted as debt, gives USD 328.64 (-3.1%). That margin includes the FAS/CAS operating adjustment of USD 1,876m, 2.9% of sales. For 2021 the filing guides CAS pension recovery of about USD 2.1bn against contributions of about USD 1.0bn, with USD 8.3bn of CAS prepayment credits outstanding. The 10-year Treasury is at 1.16% and beta is 0.90.
- P78: Management's 2021 outlook assumes no significant cuts to customer budgets and no extended continuing resolution, at a time when the new administration's FY2022 request has not been released and FY2021 is the last year under the BCA caps. On multiples the stock looks cheap: 14.0x trailing and 12.97x on the USD 26.15 guided EPS midpoint, against the S&P at 38.6x and a peer median of 15.75x. Good news has limited room: a re-rating to the 15.75x peer median is about USD 383 (+12.8%). Bad news has more: a return to the 52-week low of USD 266.11 is -21.5%, and Factor 15's flat-budget bear value of USD 234.11 is -31.0%. The 52-week range of USD 266.11-439.29 shows the stock has already moved 65% from trough to peak within a year.
- P4: The engine's momentum reading (revenue +8.7%, down 3.7pp; EPS +6.9%) is Q3 2020. Q4 2020 was reported on 26 Jan 2021. On a like-for-like GAAP basis, Q4 net sales were USD 17,032m against USD 15,878m (+7.3%, a further 1.4pp slowdown from Q3), and diluted EPS was USD 6.38 against 5.29 (+20.6%). Of the USD 355m rise in pre-tax earnings, USD 207m (58%) came from other non-operating items (+47m against -160m, mainly non-service FAS pension). Operating profit added USD 140m and interest USD 8m. Quarterly sales growth through 2020 ran +9.2%, +12.4%, +8.7% and +7.3%. Q1 2021 has 12 weeks against 13 in Q1 2020 (26 Jan 2021 8-K).

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Sell-side consensus revenue and EPS for LMT FY2021-FY2023 at 2021-02-11 (e.g. I/B/E/S or Refinitiv mean and dispersion), with the net FAS/CAS pension  (MISSING)
- {"data": "Options implied volatility (30-90 day, skew around the expected FY2022 budget release) and short interest % of float for LMT at 2021-02-11", "question (UNAVAILABLE)
- {"data": "FY2022 President's Budget Request: DoD topline and procurement/RDT&E accounts, F-35 quantities, against FY2021 enacted USD 704bn", "question": "Welche (MISSING)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The audit finds bias on both sides. One accounting item, the roughly USD 2.1bn gap between GAAP and CAS pension, made the stock look both excellent and cheap. The engine's own catalyst and kill-factors are loosely specified: a 'flat' budget is counted as relief while the kill-factor counts it as a real cut, and the margin trigger sits on the pension-driven 13.2% consolidated line. Later steps corrected the valuation, but the resulting 'fully valued' verdict carries a counter-bias. It rests on an 8.4% hurdle built from a historical return less a record-low yield, and on a guidance midpoint that management has beaten by 3-6% in each of the last two years; at a 7.5% discount rate the price is fair. Against Item 1A's strongest risks, the long at USD 339 fails, the durable business survives, and a short fails. The market-implied hurdle, a pension-neutral peer comparison, the investor's base currency and the FY2022 request remain open.

**Evidence it rests on**

- P79: A single accounting item supplies the 'quality' and the 'cheapness' readings at once. In 2020 the FAS/CAS operating adjustment was USD 1,876M, which is 21.7% of USD 8,644M consolidated operating profit. The net FAS/CAS pension adjustment was USD 2,095M, or 25.4% of USD 8,235M pre-tax earnings. The filing guides about USD 2.3bn for 2021. Of Q4 2020's USD 355M rise in pre-tax earnings, USD 207M (58%) came from non-operating pension items. The engine's label (QUALITY_MOAT_COMPOUNDER, GOVERNMENT_B2G_COMPOUNDER) and its dominant catalyst ('re-rating from 14.0x forward P/E') rest on headline metrics that draw on this item: 48.5% ROIC, 13.2% margin, 14.0x P/E and an 8.3% Greenblatt earnings yield. Excluding pension, Factor 11 found the stock at about 18.8x its own EPS, not 13.96x. Factor 15 found USD 294.16 on a cash-pension basis, against USD 495.53 measured.
- P80: The engine's own thesis controls are loosely specified. (a) The dominant catalyst treats a request that keeps procurement and RDT&E 'broadly flat' as relief that 'would remove the main fear'. The primary kill-factor fires on 'real-terms cuts'. With CPI at 1.4%, a flat nominal request is a real cut of about 1.4%, so the same outcome counts as both catalyst and kill. Point 22 found this conflict. (b) The margin kill-factor is anchored on the 13.2% consolidated line, which moves for reasons unrelated to contract performance. From 2019 to 2020, consolidated operating margin fell 107bp (14.29% to 13.22%) while segment margin moved 5bp (10.99% to 10.94%). 102bp of the fall sat in unallocated items: the FAS/CAS adjustment went from 2,049 to 1,876 and other, net from +111 to -136. In Q2 2020 the consolidated margin fell to 12.9% from 13.9%, mainly from the USD 128M AMMROC impairment, while segment margin rose to 11.0% from 10.8%. (c) The classifier calls gross margin = operating margin 'a cost-classification artifact'. In fact the filing puts G&A inside cost of sales, and other (expense) income was only USD -10M.
- P81: The bearish 'fully valued' verdict carries its own conservatism stack. (1) Hurdle: the 8.4% WACC uses an 8.66% market risk premium, built as the 1871-2021 S&P total return of 9.82% less today's record-low 1.16% 10-year yield. Factor 15 noted this pairing 'leans high'. At 7.5% the same central cash flows give USD 344.26, above the USD 339.14 price. A crude market-implied return from the CAPE (1/34.5 = 2.9% earnings yield plus 1.4% CPI, about 4.3% nominal) is well below the roughly 7.5% a year the stock implies at today's price (Factor 17). (2) Guidance anchor: Factor 15's central case uses the 2021 sales midpoint (+3.7%). Management's bonus targets equal its own public guidance. In 2019 sales beat the guided midpoint by 5.9% (59,812 vs 56,500); in 2020 by 3.0% (65,398 vs 63,500). Factor 19 advised modelling at or above the top of the range. A repeat 3% beat on the USD 67.8bn midpoint gives about +6.8% for 2021, above the +6.25% year-one growth Point 26 found priced in. (3) Factor 15's central year-1 FCFF sits 9-10% below like-for-like guided cash; the cash-calibrated variant gives USD 304.52.
- P4: On Homm's unconscious-bias question. Currency: international sales were USD 16,386M (25%), of which about 67% (about USD 11.0bn) was FMS contracted in USD through the U.S. Government. Direct commercial sales were about USD 5.4bn (8.3% of revenue), and foreign-currency hedges had USD 3.4bn of notional. Large-cap: market cap is USD 94.6bn and beta 0.90, yet the 52-week low of USD 266.11 is 39.4% below the high of USD 439.29 (dates not in the dossier), and the price is 22.8% below that high. Industry: the engine's 15.8x peer median draws on LHX at 30.5x and TXT at 39.0x, while BA and RTX show no positive P/E because of COVID damage to commercial aerospace. The ITA ETF's -15.3% also carries commercial aerospace, whereas this company has 1% U.S. commercial sales. The defense-core median (GD 14.9x, NOC 15.8x, HII 9.9x) is 14.9x, which shrinks the discount to about 6%.
- P5: Falsification test: the strongest case against the long, built from Item 1A. (1) Budget: FY2021 is the last year under BCA caps, the FY2022 request is pending, and Item 1A names COVID-related spending and budget compromises as threats to defense outlays. (2) The DoD review of contract financing and profit policy reaches the contract assets that are stated net of about USD 39.7bn of customer payments (U.S. Government share undisclosed). That financing is the source of the 48.5% ROIC (Factor 13). (3) The F-35 is 28% of sales, and the filing says both that 2021 production will 'continue to be impacted by COVID-19' and that it expects to resume the pre-COVID rate. Items no valuation step priced: offset-penalty exposure of about USD 1.8bn on USD 17.5bn notional running to 2049 (about USD 5.10 a share after 21% tax, which would move the central value to about USD 289), and USD 871M of third-party guarantees. Against these: USD 147.1bn backlog (2.25 years of revenue), 356 F-35s in backlog, FCF positive 14 of 14 years, a run-rate dividend yield of 3.07%, and a short CRV of at most 2.8:1 (Point 21).

**Sources**

- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- DEF 14A filed 2020-03-11, DEF 14A

**It lacked**

- {"data": "Market-implied equity risk premium or implied cost of equity for the S&P 500 at 2021-02-11 (e.g. Damodaran implied ERP, Feb 2021), and implied costs o (MISSING)
- {"data": "Net FAS/CAS pension adjustments and pension-neutral EPS for NOC, GD and HII, fiscal 2020", "question": "Wurden sämtliche Informationen, positive und n (MISSING)
- {"data": "Investor base currency with the matching USD exchange-rate series (e.g. FRED DEXUSEU) at 2021-02-11, plus dated daily LMT closes for the 52-week windo (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

The evidence does not support a high probability of alpha at lower volatility. The engine's -13.3% is an absolute shortfall against an 8.4% hurdle built on the 150-year average market return, not a shortfall against the index. Measured against the forward return a 34.5x CAPE implies, Factor 17's roughly 7.5% implied return leaves about +3pp a year of long-horizon beta-adjusted excess, plus about 1.4pp of dividend carry. That rests on a proxy and on the market actually de-rating. Over the next 12 months, the early-cycle rotation (ITA 34.87pp behind SPY), guided growth of about 4% with a flat margin, buybacks displaced by Aerojet and a downward-skewed FY2022 budget event all argue against outperformance. Lower volatility is confirmed only for beta (0.90), not for total risk. Still open: realized volatility and tracking error, the index's measured forward return, and the FY2022 request.

**Evidence it rests on**

- P82: The engine labels its measured figure an 'expected excess return' of -13.3% (USD 294.16 against USD 339.14). In fact it is an absolute gap to Factor 15's fair value, discounted at an 8.4% WACC. That WACC rests on a cost of equity of 8.93% = 1.16% + 0.90 x 8.66%, and the 8.66% market risk premium is the S&P composite's average total return of 9.82% a year for 1871-2021, less the 10-year yield. The index's forward return is far below that historical figure. The Shiller CAPE of 34.5x gives a cyclically adjusted earnings yield of about 2.9% (1/34.5), and Factor 5 measured an S&P dividend yield of 1.53% and a composite z of +1.95, which reads WEAK for the market over 3-10 years. Factor 17 found that today's price implies about 7.5% a year for a ten-year holder on Factor 15's central cash flows.
- P83: The company guides 2021 sales growth of about 4%, with total business segment operating margin of about 11.0%. Factor 20 found segment margin flat at 10.9-11.0% for 2018-2020. The measured regime is an early-phase EXPANSION. Factor 3 found that ITA trailed SPY by 34.87pp over one year (ITA -15.3%), and Factor 4 found the industry's average absolute correlation to the five macro drivers is only 0.186.
- P84: The stock's dividend yield of 2.89% against the S&P's 1.53% gives about +1.36pp a year of carry, and the run-rate dividend of USD 10.40 after the raise to USD 2.60 a quarter is a 3.07% yield. The buyback half of shareholder yield stopped in Q4 2020: the only shares bought were RSU tax withholding, and USD 3.0bn of authorization went unused. The roughly USD 4.4bn Aerojet transaction is to be paid from cash on hand and new debt. Guided 2021 operating cash flow of at least USD 8.3bn, less about USD 1.8bn of capex (the 2020 level) and about USD 2.9bn of dividends, leaves about USD 3.6bn, which is below the deal value even before any buyback.
- P4: The measured beta of 0.90 puts the stock's market sensitivity only 10% below the index's. Its 52-week range of USD 266.11-439.29 spans 39.4% of the high. The range is undated, and the dossier gives neither the S&P's range over the same window nor any daily return volatility. Factor 18 measured correlations of +0.87 to +0.88 with NOC and LHX, against +0.76 with XLI. Factor 16 sized the FY2022 budget request as a binary event: roughly +7-13% if the topline is flat, against -21% to -31% if it is cut. The filing confirms that FY2021 is the last year of the raised caps.

**Sources**

- Active Share & Factor Tilts Engine -- DERIVED_METRIC (computed by this engine, not quoted): The engine labels its measured figure an 'expected excess return' of -13.3% (USD 294.16 against USD 339.14). In fact it is an absolute gap to Factor 15's fair value, discounted at an 8.4% WACC. That WACC rests on a cost of equity of 8.93% = 1.16% + 0.90 x 8.66%, and the 8.66% market risk premium is the S&P composite's average total return of 9.82% a year for 1871-2021, less the 10-year yield. The index's forward return is far below that historical figure. The Shiller CAPE of 34.5x gives a cyclically adjusted earnings yield of about 2.9% (1/34.5), and Factor 5 measured an S&P dividend yield of 1.53% and a composite z of +1.95, which reads WEAK for the market over 3-10 years. Factor 17 found that today's price implies about 7.5% a year for a ten-year holder on Factor 15's central cash flows.
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Daily total returns of LMT and the S&P 500, 2016-02 to 2021-02: realized volatility, downside beta, tracking error and the dates of the 52-week high a (MISSING)
- {"data": "Consensus S&P 500 forward EPS for 2021-2022, or an implied equity risk premium at 2021-02-11", "question": "Werde ich mit hoher Wahrscheinlichkeit ein (MISSING)
- {"data": "FY2022 President's Budget Request: DoD topline, procurement and RDT&E accounts, and F-35 quantity, against the FY2021 enacted USD 704bn", "question":  (MISSING)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

There is no legal information edge here, and the work did not create one. This is a USD 94.6B index constituent owned mainly by index managers and employee-plan trusts. Its filing is candid and comes with management's own sensitivities. The information that would separate investors is either released to everyone at once (the FY2022 budget request, the arms-sales review) or classified and legally out of reach. The analysis's distinctive findings (pension-neutral P/E of about 18.8x, the unexplained buyback pause since 2020-09-28, the Q4 underlying backlog drift) reinterpret public filings. Whether the market already prices them cannot be tested without consensus or ownership data. No Competitive Verification was done, though the conflicting 2021 F-35 rate statements show exactly where a supplier check could produce an edge. Until then, Homm's link between edge and sizing argues for no more than normal-to-neutral weight and no conviction premium.

**Evidence it rests on**

- P85: The company is among the most widely held and indexed US industrials. Measured market cap is USD 94.62B. The 10-K cover gives the non-affiliate float at about USD 99.3B on 2020-06-26. The stock sits in the S&P Aerospace & Defense Index, and Factor 18 measured it at 18.63% of the ITA ETF. The 2020 proxy lists State Street at 15.4% (mostly as trustee for the employee savings plans), Vanguard at 8.0%, BlackRock at 6.6% and Capital World at 6.0%. Employees hold about 12% through the savings plans. The engine reads institutional ownership, short interest and options implied volatility as UNAVAILABLE. The dossier also has no analyst count and no consensus estimates.
- P86: Management already calculates the sensitivities a differentiated model would need and hands them to every reader:
- a 25bp change in the 2.50% discount rate moves the qualified pension obligation by about USD 1.6B, equity by about USD 1.3B after tax, and 2021 FAS expense by about USD 15M;
- a 25bp change in the 7.00% expected return moves 2021 FAS expense by about USD 80M;
- the 2022 R&D-amortization cash hit is about USD 2.0B;
- offset penalties are about USD 1.8B on USD 17.5B of notional obligations;
- Sikorsky goodwill headroom is about 30%;
- cumulative losses are about USD 250M on the ground-based radar programme, USD 260M on EADGE-T and USD 140M on Warrior.
Factor 19 found the policy cash flows quantified as well (USD 1.2B of accelerated progress payments against USD 2.1B paid early to suppliers, plus the USD 460M payroll-tax deferral). It also found that the AMMROC impairment was flagged in the April 2020 8-K before the USD 128M charge in Q2.
- P87: Genuine information asymmetry exists in this company, but it is classified. The 10-K says part of the business cannot be described. Classified development contracts added about USD 450M of the USD 2.6B rise in Aeronautics sales in 2020 and are named as a 2021 growth driver. MFC and Space also carry classified programmes, and the board oversees them through a Classified Business and Security Committee whose members 'hold high-level security clearances'. The decisive external information is the opposite case. The FY2022 defense budget request (Factor 16's only material catalyst) and the outcome of the arms-transfer review (Middle East sales USD 3,940M, 6.0% of revenue) both reach every investor at the same moment.
- P4: This analysis did none of the Competitive Verification Homm names as the source of an edge (course-pdf-34 S4.3.9): there is no input from employees, suppliers, customers or unions. The filing points to the one question where such work would pay off. The F-35 is 28% of sales. Supplier delays cut 2020 deliveries by 18 aircraft (120 against 134 in 2019). Item 1 says the 2021 production rate will 'continue to be impacted by COVID-19', while the MD&A says the company anticipates 'resuming a pre-COVID-19 production rate in 2021' (the contradiction Factor 19 found). The filing also names thousands of suppliers, single-sourced Turkish parts allowed only through 2022, and about 20% of employees under collective bargaining.
- P5: The factors' less obvious findings all rework public disclosure. Factor 11 put the stock at about 18.8x on pension-neutral EPS, against 13.96x reported, because the USD 2,095M net FAS/CAS adjustment is 25.4% of pre-tax earnings; the filing prints that adjustment year by year in its Selected Financial Data. Factor 16 found no programme buybacks in the Item 5 table from 2020-09-28 to year-end, despite USD 1.3B of added authorization on 2020-09-25, and the filing gives no reason. Factor 16 also derived an underlying Q4 backlog decline of about USD 2.3B from the Q3 8-K and the 10-K. The dossier has no consensus estimates, sell-side commentary or short-interest data (UNAVAILABLE) against which to test whether the market has noticed any of these.

**Sources**

- 10-K filed 2021-01-28, Filing text
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis
- 10-K filed 2021-01-28, Item 1A: Risk Factors

**It lacked**

- {"data": "Sell-side consensus at 2021-02-11 for LMT: number of covering analysts, consensus 2021 EPS and segment margin against the USD 26.00-26.30 guidance, an (MISSING)
- {"data": "Legally conducted supplier and expert-network interviews with F-35 tier-1 and tier-2 component suppliers and Fort Worth production staff on 2021 compo (MISSING)
- {"data": "Institutional ownership % of shares outstanding, Q4 2020 13F changes and short interest % of float for LMT at 2021-02-11", "question": "Wie hoch ist d (UNAVAILABLE)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

The position fits the portfolio structure only as a low-conviction defensive satellite of about 2-3%, not as a core position of 5% or more. Its systematic contribution is close to market weight (0.90 beta, about 4.5% of variance at a 5% weight in a market-like book). It concentrates rather than diversifies against any other defense prime (rho 0.87-0.88), and its pension trusts hold about USD 20.8bn of equity-like assets, roughly 22% of market cap, which raise its covariance with the book in a crash. Its value to the book is a low-macro, yield-bearing factor tilt, worth having in place of another prime but not alongside one. Whether it diversifies or concentrates this particular book cannot be answered without the actual holdings. Its own risk profile changes when Aerojet closes, debt-financed, in 2H21.

**Evidence it rests on**

- P88: The engine measured beta at 0.90. It measured it against the market, not against a real book, because no portfolio was supplied. Its MARKET_CRASH_CORRELATION reads 'Beta 0.90 x 0% real recession risk' (the dossier's recession probability is 0.3%). Factor 7, however, found the real market danger is a valuation correction, not a recession: CAPE 34.5x, S&P trailing P/E 38.6x, VIX 21.2. In that correction it modelled a beta-implied -13.5% for the position on a -15% index move. Factor 18 measured the stock's correlation with XLI at +0.76.
- P89: 74% of 2020 net sales came from the U.S. Government, 64% from the DoD. Factor 18 measured 252-day price correlations of +0.88 with LHX, +0.87 with NOC and +0.75 with GD and HII. ITA holds 18.63% of its net assets in the company itself (N-PORT, holdings at 2020-09-30).
- P90: The pension and retiree trusts hold USD 40,566M of plan assets at fair value. Of that, USD 16,142M is public equity (U.S. 7,535, international 6,844, commingled 1,671 + 92 at NAV) and USD 4,672M is private equity. Together that is USD 20,814M, about 51% of plan assets and about 22% of the USD 94.62bn market cap. The trusts stand against a USD 51.3bn qualified obligation. The 2020 actual return was USD 5.6bn against USD 2.3bn expected. Each 25bp of discount rate moves the obligation by about USD 1.6bn. Each 100bp of return gap moves next-year FAS expense by only about USD 15M.
- P4: Management guides about 11.0% segment margin and at least USD 8.3bn of 2021 cash from operations, after USD 1.0bn of pension contributions. Factor 17 found that at USD 339.14 the price implies about 7.5% a year for a long-term owner, against the 8.4% WACC, and that the stock is 13.3% above Factor 15's central value of USD 294. Factor 7 put the probability-weighted 12-month move at about +4.0% including the 2.89% dividend yield. Factor 4 measured the industry's average absolute macro correlation at 0.186.

**Sources**

- Portfolio Beta & Covariance Risk Model -- DERIVED_METRIC (computed by this engine, not quoted): The engine measured beta at 0.90. It measured it against the market, not against a real book, because no portfolio was supplied. Its MARKET_CRASH_CORRELATION reads 'Beta 0.90 x 0% real recession risk' (the dossier's recession probability is 0.3%). Factor 7, however, found the real market danger is a valuation correction, not a recession: CAPE 34.5x, S&P trailing P/E 38.6x, VIX 21.2. In that correction it modelled a beta-implied -13.5% for the position on a -15% index move. Factor 18 measured the stock's correlation with XLI at +0.76.
- 10-K filed 2021-01-28, Item 1A: Risk Factors
- 10-K filed 2021-01-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "The actual portfolio's holdings, weights, current short quota and category bucket limits as of 2021-02-11", "question": "Passt die neue Investmentposi (MISSING)
- {"data": "Daily returns of LMT, the S&P 500 and a long-duration Treasury proxy (e.g. TLT) for 2020-02-11 to 2021-02-11: return volatility, correlation to the in (MISSING)
- {"data": "Pro-forma debt, financing terms and closing date of the ~USD 4.4bn Aerojet Rocketdyne acquisition", "question": "Passt die neue Investmentposition in  (MISSING)
