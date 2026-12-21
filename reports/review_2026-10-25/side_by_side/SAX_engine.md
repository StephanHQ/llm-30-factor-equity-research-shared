# ENGINE -- Ströer SE & Co. KGaA (SAX:XETR), as of 2019-05-28

*The engine's analysis, from its run's own record (`reports/phase4/SAX.DE_2019-05-28/report_data.json`), laid out step by step like the Homm report beside it (`SAX_homm.md`): his question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4/SAX.DE_2019-05-28/`, commit c902c55, COMPLETE, 231 min |
| Model calls | 92 (from the step cache: 0) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype NEUTRAL_MARKET_PERFORMER; long candidate: False |
| Price, target, stop, CRV | EUR 61.8; target None (UNAVAILABLE); stop None; CRV None |
| Dominant catalyst (engine's hypothesis) | Publication of the company's own H1 2019 interim report. This assumes a calendar fiscal year and an EU-regulated listing, where the Transparency Directive 2004/109/EC as amended by 2013/50/EU requires half-yearly reports within three months of period end, so no later than 30 September 2019. Anchor:  |
| Kill factor (engine's hypothesis) | An interim disclosure showing negative organic growth together with operating-margin contraction and FCF that does not cover distributions. That combination would end the neutral stance and reclassify the name as MARGIN_SQUEEZE_DISRUPTOR or VALUE_DESTROYER_ROIC_LESS_WACC on the short side. Anchor: t |
| The independent check on Factors 1-20 | {'FLAGGED': 18, 'RESOLVED': 1, 'PASSED': 1} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: FLAGGED

**Conclusion**

**Phase.** The measured RECESSION label rests on an OECD past-the-peak turning-point indicator, not a dated contraction. The German data show a late-cycle slowdown: real GDP +0.6% YoY, unemployment falling to 3.2%, CPI 1.3% and the ECB deposit rate at -0.40%. Orders, consumer confidence and the term spread are all deteriorating, and there are no trough features.

**Industry wind.** For advertising this is a headwind. The German ad market is structurally flat: Nielsen gross +0.03% and Zenith net +2.0% for 2018, with +1.7% forecast for 2019. Budget cuts reach first the internationally operating advertisers, who track world-economy swings and the weakening industrial orders. National, regional and local advertisers follow the still-solid domestic economy and are less volatile. The 2019 forecasts were formed on a 1.8% GDP assumption the data no longer support. Because the filing states the macro-to-revenue correlation varies greatly year to year, that gap signals revision risk but does not quantify it. Structural share migration toward OOH and digital, plus the domestic shelter, only partly offsets the headwind.

**Left open.** I could not answer the questions on inventories, corporate profit margins and the credit cycle: those inputs are UNAVAILABLE or US-only. Global unemployment was not read; only the German series was available. Sector capital flows could not be read because the ETF proxy is a telecoms fund, not advertising.

**Evidence it rests on**

- P1: The engine measures the German regime as RECESSION, but the signal is the OECD peak-to-trough turning-point indicator (FRED DEUREC). That indicator marks the cycle as past its peak and declining; it does not mark a dated contraction. The other German series do not show a recession in Homm's own sense of two negative GDP quarters:
- Real GDP growth is +0.6% YoY.
- Unemployment improved from 3.3% to 3.2% over six months.
- CPI inflation is 1.3%.
- The deposit rate is the ECB deposit facility rate (ECBDFR) at -0.40%, although the dossier labels it 'Fed Funds Rate'.
The leading series are all weakening: new orders fell from 105.18 to 104.078, consumer sentiment from 101.37 to 101.17, and the DE term spread from 0.718 to 0.319. The regime has not changed in 3 or 6 months. Germany is the relevant economy because the filing names it as the core market.
- P2: The German advertising market had no aggregate growth to distribute in 2018. Nielsen gross ad spend grew +0.03%, and Zenith estimates net ad spend at +2.0%. Zenith forecasts about +1.7% for 2019.

Growth is concentrated in a few segments:
- Zenith puts German digital at +8.8% and print at -5.5% for 2018.
- For 2019, OOH is forecast at +5.2% (PwC) or +2.6% (Zenith).
- For 2019, online is forecast at +7.0% (Zenith) or +6.5% (PwC).
The filing calls the overall market structurally non-growing.
- P3: The macro path behind the filing's 2019 industry outlook has been undercut by measured data. The filing cites a federal government forecast of 1.8% German GDP growth for 2019, and IfW is also cited at 1.8%. The engine measures real GDP growth of +0.6% YoY at the analysis date, with new orders and the yield curve deteriorating over six months.

Basis caveat: 1.8% is a full-year forecast and 0.6% is the latest year-on-year reading, so they are not the same measure. The gap still shows the forecast assumed a growth rate well above the one now observed.

The filing also states that a revenue forecast cannot be derived directly from macroeconomic or industry parameters. Its reason is that their correlation with revenue can differ greatly from year to year.
- P4: The German slowdown is split. Industrial demand is weakening: DE new orders fell from 105.18 to 104.078 over six months. Domestic demand is holding: unemployment improved from 3.3% to 3.2%, and consumer confidence is about 101, above the long-run average of 100 and down only 0.2 points. The engine labels this reading UMCSENT, but its value matches the DE series in the direction block.

The filing separates advertisers by economic orientation:
- Internationally operating advertisers tie ad investment to world-economy swings, and sometimes cut ad spend at short notice to optimise results.
- National, regional and local advertisers orient primarily to the domestic economy, so their budgets are considerably less volatile.
- P5: The industry's order book cannot be read ahead of time. The filing states that bookings across its media have for years been placed at short notice. It adds that real-time bidding, now used for a growing share of transactions, makes bookings more volatile than before. The engine reads Order Backlog as UNAVAILABLE.

Homm's capital-flow indicator also cannot be read for this industry. The sector ETF proxy, EXV2.DE at -9.5% over one year, is a European telecommunications fund. Telecoms is a defensive sector in Homm's recession table, while advertising behaves cyclically despite its Communication Services classification.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Nielsen / ZAW German net and gross advertising expenditure by media, monthly or quarterly for Q1 2019, plus the latest Zenith revision of its German 2 (MISSING)
- {"data": "ECB Bank Lending Survey (Germany / euro area): credit standards and corporate loan demand, Q1 2019, together with MFI loans to non-financial corporati (UNAVAILABLE)
- {"data": "ifo Business Climate Germany, including firms' inventory and order-book assessments, with Destatis corporate profit / gross operating surplus series", (UNAVAILABLE)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The German advertising market carries about 91% of revenue and is saturated in aggregate. Nielsen measures +0.03% gross for 2018; Zenith gives +2.0% net and expects +1.7% for 2019; the filing calls it 'strukturell nicht mehr wachsend'. The flat population proxy agrees with this, although it is labelled US rather than Germany. Inside that market several sub-markets ride secular trends:
- OOH: PwC 4.6% CAGR to €1.4bn by 2022; Zenith only 2.6% for 2019.
- Mobile online: 18.5% CAGR.
- Contact-center services: 8.5% CAGR, where labour supply rather than demand may be the binding limit.
The drivers are urbanisation, mobility, younger cohorts moving away from print and linear TV, and outsourcing, not population. The industry is therefore a share-shift market, and its growth must be taken from other media. Several questions remain open:
- Demand against supply cannot be measured directly without OOH occupancy data.
- Final 2018 net market shares are not yet published.
- The online market's size is only an estimate, because Google, Facebook and Amazon do not report German ad revenue.
- The filing gives no evidence that gender or psychological health drive demand. Cultural specificity shows up only as the German-language, locally fragmented market structure.

**Evidence it rests on**

- P4: Germany carries about 91% of group revenue: the foreign share fell to 8.8% in 2018 from 10.9%. The German advertising market grew only +0.03% gross in 2018 (Nielsen) and +2.0% net (Zenith), and Zenith forecasts +1.7% for 2019. Inside that flat total, the filing says out-of-home (OOH) has roughly doubled its market share over ten years to just under 7%. The filing gives no ten-year figure for the other media. Its only changes by medium are single-year ones: in 2018 alone, Zenith estimates German net spend on print fell 5.5% and digital rose 8.8%. The engine's population proxy reads +0.30% a year and is FLAT over five years (0.273 to 0.301). Its 10-year mean is 0.096% and its 20-year mean 0.052%. The series is labelled US, although the business is about 91% German.
- P5: PwC expects German OOH ad revenue, including digital OOH, to grow 5.2% in 2019. It also expects an average 4.6% a year through 2022, to a total of €1.4bn. Discounting back at 4.6% implies a 2018 base of roughly €1.1-1.2bn, depending on PwC's base year. Zenith is more cautious: +2.6% for German OOH in 2019 and +2.4% for Western European OOH in 2018. The filing ties the trend to urbanisation, mobility and the digitisation of inventory. The company's OOH Media segment (€663.7m) is on a different basis from PwC's market figure. It includes Poland, blowUP and €136.3m of 'Sonstige' (ambient media and production services). It excludes Public Video, which sits in Digital OOH & Content. Its share of the €1.4bn market therefore cannot be computed like-for-like.
- P6: PwC forecasts German mobile online advertising to grow 18.5% a year to 2022, against 3.5% for stationary online. For online overall in 2019, Zenith expects +7.0% and PwC +6.5%. The filing attributes the shift to younger age groups:
- Daily print usage by the younger age segments that matter most to advertisers keeps falling.
- Among younger target groups, radio and linear TV are losing usage intensity to streaming services such as Spotify, Netflix and Amazon.
- The filing expects the more than 220 minutes of average daily TV viewing to be sustained mainly by traditional audiences.
- P4: The regional sales force serves more than 78,000 customers, mostly with under €500,000 of annual ad spend. They come from a pool of more than 2.5 million German SMEs, which is roughly 3% penetration. Household demand behind these budgets was solid in 2018:
- Employment reached a post-reunification record of 44.8m (prior year 44.3m).
- Disposable household income rose 3.2%.
- Real private consumption rose only 1.0%, and the savings rate rose to 10.3%.
The engine's real GDP series reads +0.6% YoY at the analysis date, but the dossier does not label its country. The filing cites 1.8% German growth for 2019.
- P5: PwC expects the German contact-center and CRM-services market to grow at an 8.5% CAGR. It names service-centric business models (e-commerce, digitisation of public administration) and outsourcing under profitability pressure as the drivers. The company's Dialog Marketing product group grew to €262.5m of revenue in 2018 from €51.0m, largely through acquisitions (DV-COM, D+S 360 and C2E in 2018, on top of Avedo and Ranger in 2017). Group headcount rose from 7,536 to 12,514, with the rise concentrated in Direct Media. At the same time, the institute IfW expects noticeable labour-market bottlenecks to persist, and German employment is at a record 44.8m.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "ZAW/Nielsen final German net advertising revenue by medium for 2018 and 2019, including OOH net market share", "question": "In welche Phase befindet s (MISSING)
- {"data": "German OOH inventory supply and occupancy rates by format (number of faces, sold-out/utilisation rate)", "question": "Nachfrage > = < Angebot?", "stat (MISSING)
- {"data": "World Bank SP.POP.GROW for Germany (DEU) plus Destatis age-cohort and urbanisation series", "question": "Altersgruppe / Surft die Branche auf einem sä (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: FLAGGED

**Conclusion**

**What the evidence establishes:**
- **Market size:** the German advertising pool was flat in 2018 (Nielsen +0.03% gross, Zenith +2.0% net). Money moved from print to OOH and online, while the filing sees no clear erosion yet in TV and calls radio stable. OOH share has doubled to just under 7%.
- **2019 forecasts:** on the like-for-like Zenith basis, OOH is forecast at +2.6% against +1.7% for the total market. That is a modest share gain. PwC's +5.2% includes digital OOH and has no PwC total-market counterpart in the filing.
- **Monetary backdrop:** neutral. The ECB deposit rate is -0.40%, unchanged year on year.
- **Sector price performance:** the sector proxy lagged SPY by 12.17pp over 1Y. German media equities fell 23.7% in calendar 2018.
- **Re-rating condition:** industry multiples are low (peer median 17.9x vs S&P 21.9x), but no inflows are measured. Homm's condition is therefore only half met, and no sector-wide re-rating is supported.
- **Intermediation:** the platforms are disintermediating classic marketers. Reintermediation shows up in programmatic infrastructure (TTD 104.7x vs OMC 13.4x) and in outsourcing. The company is the contested intermediary, moving toward the layer the market rewards.

**What the evidence leaves open:**
- Actual fund flows: this UCITS proxy files no N-PORT.
- Euro-area M2.
- Industry-wide M&A and PE/VC volume. The dossier shows only the company's own net acquisitions: €71.6m in 2018 vs €130.4m in 2017.

**Evidence it rests on**

- P7: The monetary backdrop is flat rather than easing. The policy-rate series this engine read (ECBDFR, the ECB deposit facility rate) is -0.40%, a +0.00pp change year on year. Euro M2 YoY is UNAVAILABLE, so the engine's liquidity composite is UNAVAILABLE. Measured real GDP growth is 0.6% YoY, CPI 1.3%, the 10Y-2Y curve +0.27% and Shiller CAPE 30.1x. The filing's macro anchor is the government's October 2018 forecast of 1.8% German growth for 2019. That is a full-year forecast, not a measured quarterly YoY figure, so the two numbers are not on the same basis. They agree only on direction: growth is weaker than planned.
- P8: The total pool of German advertising money did not grow, but money moved within it.
- 2018 gross advertising spend per Nielsen: +0.03%.
- 2018 net advertising spend per Zenith: +2.0%.
- Out-of-home (OOH) share of German advertising has roughly doubled over ten years to just under 7%.

The filing does not describe a broad exit from linear media:
- Print has clearly lost share. Zenith puts its 2018 net spend at -5.5%.
- Radio holds stable advertising levels.
- For TV, the filing says a clear erosion is 'bislang noch nicht auszumachen', even though usage is shifting toward streaming.

2019 forecasts in the filing:
- On the Zenith basis: total German market +1.7%, OOH +2.6%, online +7.0%.
- On the PwC basis: OOH including digital OOH +5.2%, online +6.5%, mobile online 18.5% CAGR to 2022, stationary online 3.5% CAGR to 2022.
- The filing gives no PwC total-market figure. Only Zenith's OOH (+2.6%) and total (+1.7%) figures are like for like.
- P9: Fund flows into the sector cannot be measured. SEC Form N-PORT has no filing for the sector proxy EXV2.DE, which is a European UCITS fund, so actual industry fund flows are UNAVAILABLE.
- Price return only: EXV2.DE returned -9.54% over 1Y against +2.63% for SPY, a gap of -12.17pp (UNDERPERFORMED_SPY).
- EXV2.DE is a broad European Communication Services proxy, not an advertising or OOH fund.
- The filing's benchmarks for calendar 2018 also show German media equities falling: DAXsector All Media -23.7%, SDAX -20.0%, DAX -18.3%.

The company's own share price cannot be set against the ETF's 1Y return. The engine measured no 1Y return for the stock, only a 52-week range of EUR 40.30-63.85 and a price of EUR 61.80. The filing's 2018 close of EUR 42.18 gives a year-to-date window, not a 1Y window.
- P4: The filing describes active disintermediation in digital advertising.
- Marketplaces controlled by Google, Amazon and Facebook set prices and control demand.
- Google, Facebook and Amazon do not report their German advertising revenues to the advertising statistics.

The company sits in the middle as an intermediary in two places:
- In digital, it markets more than 350 of the top 700 German-language websites and holds exclusive mandates for more than 1,000 sites. It books this revenue as principal, gross of publisher fees.
- In OOH, it holds advertising concessions from municipalities, Deutsche Bahn and ECE.

The risk report names the loss of large publisher contracts or concessions, and the rising use of ad blockers.
- P5: The peer multiples show where capital is going inside the industry. On trailing P/E:
- The legacy agency intermediary OMC trades at 13.4x.
- The programmatic intermediary TTD, a demand-side buying platform, trades at 104.7x.
- The peer median is 17.9x, about 18% below the S&P 500's 21.9x.

The peer set is US-listed and USD-reported and contains no European OOH comparators, so it is a read-across, not a like-for-like benchmark.

The company itself has moved toward the new layer:
- It operates its own supply-side platform (SSP).
- It has direct connections to advertisers' demand-side platforms (DSPs) for its Public Video inventory.
- It set up integrated header bidding with the acquired Yieldlove.
- It expanded outsourced dialog marketing. For German contact-centre outsourcing the filing cites PwC's 8.5% CAGR.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Quarterly net fund flows into European media/advertising sector funds (e.g. EPFR or Morningstar UCITS flow data for the iShares STOXX Europe 600 Media (UNAVAILABLE)
- {"data": "Euro-area M2 year-on-year growth (ECB monetary aggregates, April 2019)", "question": "Wie verhalten sich die Zentralbanken bzgl. der Geldmenge?", "sta (UNAVAILABLE)
- {"data": "M&A and PE/VC deal volume in German/European advertising, ad-tech, OOH and contact-centre outsourcing, 2018 vs 2017 (e.g. Mergermarket or PitchBook se (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The measured sector correlations are near zero (average |r| 0.043, product +0.010), so the recessionary backdrop gives the SHORT no measurable tailwind. The measurement also rests on a mismatched proxy: a telecom ETF against FRED series, for a business earning 91% of revenue in Germany. The filing shows the industry segment decoupling from GDP through share gains (7.6% organic growth against 1.5% GDP and 2.0% net ad-market growth), with negligible rate sensitivity (100bp = TEUR 2,481) and inflation exposure running mainly through call-centre wages. The money-supply question cannot be answered: M2 YoY reads UNAVAILABLE and no euro-area aggregate was supplied. The open question is whether the domestic decoupling breaks in H2 2019. That is the one correlation break the short depends on, and the board says it does not see it. The filing describes national, regional and local budgets as much less volatile than international ones, so the break requires a turn in German domestic demand, not just an export slowdown.

**Evidence it rests on**

- P10: The engine regressed the sector fund EXV2.DE on five drivers over a trailing 60-month window. The correlations are GDP +0.032, M2 -0.038, CPI +0.026, sentiment +0.093 and 10Y yield -0.025. Average |r| is 0.043, and even the strongest driver (sentiment) explains under 1% of the fund's variance (0.093^2 = 0.86%). The measured product is +0.010, although the regime reads RECESSION with favourability -0.60. Two basis problems apply. EXV2.DE is a European telecoms basket. The drivers are FRED series, which are most likely US aggregates. Ströer, by contrast, earned TEUR 1,442,871 of TEUR 1,582,459 revenue (91.2%) in Germany, in OOH, digital and dialog marketing. The company's real tie to telecoms runs through its clients. Income from Deutsche Telekom, an 11.42% shareholder, rose from TEUR 18,699 to TEUR 76,921, about 4.9% of group revenue. Avedo's call-centre expertise is concentrated in telecom and energy.
- P11: In 2018 German real GDP grew 1.5% (Statistisches Bundesamt, per the filing). German gross advertising spend grew only 0.03% (Nielsen), and net advertising spend grew 2.0% (Zenith). Ströer reports 7.6% organic growth, on a management basis at constant FX against an adjusted prior-year base of TEUR 1,476,699. The filing states that OOH's share of German advertising has roughly doubled over ten years, to just under 7%. Basis caveat: Zenith's figure is a net market total and the company figure is a company-level organic rate. The filing itself treats the Nielsen gross data as trend indications only, so the roughly 5.6pp gap is indicative, not exact.
- P12: The board guided 2019 to mid-single-digit organic growth. Its stated premises were the Bundesregierung's 1.8% GDP forecast (October 2018) and Zenith's 1.7% forecast for the ad market. The board says it sees no material effect from Brexit or the US-China trade dispute. The dossier's measured real-GDP series reads only 0.6% YoY, and the regime is classed RECESSION. The dossier does not name the economy behind the 0.6%, so the gap to the German 1.8% forecast cannot be measured on a like-for-like basis. The direction, though, is weaker than the guidance base. The filing also states that internationally active advertisers set their ad investment along world-cycle swings and occasionally cut it at short notice to optimise earnings. It states that national, regional and local advertisers follow mainly the domestic economy, so their budgets are much less volatile. Earnings are back-loaded: Q4 2018 Operational EBITDA was EUR 179.4m of EUR 543.4m (33%).
- P4: Of the EUR 495.0m Schuldschein debt, EUR 207.0m carries a fixed rate. The rest, plus EUR 64.2m drawn on the RCF, floats on EURIBOR. Net debt excluding IFRS 16 is EUR 517.7m, with a leverage ratio of 1.43x. The filing's sensitivity table shows a 100bp rise would cut period earnings by TEUR 2,481, and a 10bp fall would add TEUR 248. That is about 2.2% of the TEUR 114,216 continuing net result. IFRS 16 lease liabilities of EUR 1,055.3m were discounted at roughly 1.05% to 2.30% at transition. The ECB deposit rate reads -0.40% and the 10Y-2Y spread +0.27%. The sector's beta to the 10Y yield is -0.646, but r = -0.025.
- P5: CPI in the dossier reads 1.3%, and the sector's CPI correlation is +0.026. The 2019 outlook names inflation-driven salary adjustments as one driver of higher selling and administrative costs. Personnel expense rose from TEUR 260,105 to TEUR 431,310, and headcount from 7,536 to 12,514, mostly through the Dialog Marketing acquisitions. Avedo sells mainly on a cost-per-order basis. Direct Media's Operational EBITDA margin is 14.6%. On the OOH side, municipal concessions mostly carry revenue-linked fees, and variable lease payments outside the lease liability totalled TEUR 92,969. Consumer sentiment has the highest correlation of the five drivers, at +0.093. Consumer-facing Transactional (e-commerce) revenue was EUR 115.2m.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Monthly euro-area M3 YoY, German HICP, German 10Y Bund yield and GfK consumer climate, regressed against a European media/advertising sector index rat (MISSING)
- {"data": "ZAW German net advertising revenue series 2008-2018, with the out-of-home and online sub-series, set against German real GDP", "question": "Wie sehr i (MISSING)
- {"data": "Ströer Q1 2019 quarterly statement (published 14.05.2019) with organic growth by segment", "question": "Kann es bald zum Bruch einer wichtigen Korrela (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the measured US gauges the market is stretched rich (composite z=+1.118). Shiller CAPE (30.13x, z=+1.93) and the Buffett ratio (153.96%, z=+1.60) are genuine extremes, while the Q-ratio (1.04x) is only elevated and the S&P dividend yield (1.91%, z=-0.32) is only mildly below its 30-year mean. The euro policy rate at -0.40% sits at its practical floor, which the company itself confirms by modelling only 10 bp of downside, so further rate moves are skewed upward. The industry's P/S has fallen to the bottom of its 3-year range (1.46x to 1.07x), diverging from the market, but that rests on a US peer set and too short a window to call mean reversion. Factor 5 therefore reads WEAK. Reversion should play out over several years, and the nearer-term trigger is more likely a slowdown in pro-cyclical ad budgets (German ad market +0.03% in 2018) than rising rates; it would reach this industry member mainly through earnings, since its measured asset beta is a low 0.50. Still open are the German-specific bandranges, the trends behind the point-in-time z-scores, a clearly identified German growth series, and a long-run industry P/S history.

**Evidence it rests on**

- P13: The market-wide valuation composite is stretched rich at z=+1.118 (RICHLY_VALUED, 5 of 5 real inputs), but the gauges are not equally extreme. Shiller CAPE is 30.13x at z=+1.93, close to two standard deviations above its own mean, and is the clearest genuine extreme. The Buffett ratio is 153.96% at z=+1.60, also near an extreme. The Q-ratio is 1.04x at z=+1.07: above Homm's 1.0 overvaluation line, but only marginally, so it is elevated rather than extreme. The S&P 500 dividend yield is 1.91% at z=-0.32 against its last 30 years: below its mean, but nowhere near the rich-extreme low. The trailing S&P 500 P/E is 21.9x. The only beta in the dossier is this industry member's asset beta of 0.50, which is low.
- P14: The policy-rate input labelled 'Fed Funds' in this dossier is in fact the ECB deposit facility rate (series ECBDFR). That is the relevant policy rate for a group earning over 90% of its revenue in Germany. It stands at -0.40%, z=-0.66 against its own history. The modest z-score understates how extreme the level is in practice, because a negative nominal rate sits at the effective floor of the band. The company's own risk disclosure confirms this: it models a +100 bp shift (period result TEUR -2,481) but only a -10 bp shift (TEUR +248), because it judges 10 bp to be the maximum downside at the current rate level. The dossier's 10Y-2Y spread is a flat +0.27%.
- P15: The industry's own P/S multiple is moving opposite to the market. The peer set's median P/S fell from 1.46x (fiscal 2016) to 1.10x (2017) and then to 1.07x (2018). The 2018 value sits at the 33rd percentile of a 3-year range of 1.07x–1.46x and is the low point of that range. The peer set consists of the largest US-listed advertising names (OMC, CRTO, STGW, ZD, TTD, NCMI, TSQ), not a German or European out-of-home peer group. The sector ETF referenced (EXV2.DE) returned -9.5% over one year.
- P4: The company's home advertising market has stalled. The filing cites Nielsen gross ad spend in Germany growing only 0.03% in 2018 and describes the market as structurally no longer growing; out-of-home doubled its share to just under 7% over ten years. For 2019 the filing cites Zenith forecasts of +1.7% for the German ad market and +2.6% for out-of-home, and PwC's +5.2% for out-of-home. These sit alongside a German government GDP forecast of 1.8%, made in October 2018, and an IfW assessment, also cited in the filing, that the German upswing is increasingly losing momentum and will slow noticeably in 2020. The dossier's measured 'Real GDP Growth YoY: 0.6%' does not say which economy or which period it measures, so it is not used here to test those German forecasts.
- P5: Apart from the euro policy rate, all five composite gauges are US-market measures (S&P 500, US CAPE, US Buffett and Q ratios). The company, by contrast, earns over 90% of its revenue in Germany, with 8.8% abroad in 2018. The German equity market already sold off hard in 2018: DAX -18.3%, SDAX (the company's index) -20.0%, DAXsector All Media -23.7%.

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): The market-wide valuation composite is stretched rich at z=+1.118 (RICHLY_VALUED, 5 of 5 real inputs), but the gauges are not equally extreme. Shiller CAPE is 30.13x at z=+1.93, close to two standard deviations above its own mean, and is the clearest genuine extreme. The Buffett ratio is 153.96% at z=+1.60, also near an extreme. The Q-ratio is 1.04x at z=+1.07: above Homm's 1.0 overvaluation line, but only marginally, so it is elevated rather than extreme. The S&P 500 dividend yield is 1.91% at z=-0.32 against its last 30 years: below its mean, but nowhere near the rich-extreme low. The trailing S&P 500 P/E is 21.9x. The only beta in the dossier is this industry member's asset beta of 0.50, which is low.
- ANNUAL_REPORT filed 2019-03-25, Filing text
- Market-Wide Valuation Composite Z-Score Engine -- DERIVED_METRIC (computed by this engine, not quoted): The industry's own P/S multiple is moving opposite to the market. The peer set's median P/S fell from 1.46x (fiscal 2016) to 1.10x (2017) and then to 1.07x (2018). The 2018 value sits at the 33rd percentile of a 3-year range of 1.07x–1.46x and is the low point of that range. The peer set consists of the largest US-listed advertising names (OMC, CRTO, STGW, ZD, TTD, NCMI, TSQ), not a German or European out-of-home peer group. The sector ETF referenced (EXV2.DE) returned -9.5% over one year.

**It lacked**

- {"data": "German and European valuation bandranges: Shiller CAPE for the DAX or MSCI Germany, German stock-market capitalisation to GDP, and the DAX dividend yi (MISSING)
- {"data": "A 10-year-plus history, by fiscal year, of the median P/S of a European and US out-of-home and advertising peer set (e.g. JCDecaux, Clear Channel Outd (MISSING)
- {"data": "The full history of the ECB deposit facility rate (ECBDFR) with its minimum, maximum and mean; the 24-month trajectories (not just current z-scores) o (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The evidence shows strong, still-intact industry success factors. Share is shifting from print and linear media to OOH and online inside a German ad market growing only about 0-2%, and the digitisation and programmatic connection of OOH inventory accelerates that shift. Access to municipal concessions is both the political barrier and the main supply-side risk; advertising sites make up about EUR 871m of the EUR 1,041m right-of-use base. Industry is the decisive category, and its momentum is positive over the 2019-2022 horizon. Country momentum is positive but decelerating. The filing's own sources show German growth losing momentum (1.5% in 2018, 1.8% projected for 2019). The short-term risk enters mainly through internationally active advertisers, who follow the world cycle, while national, regional and local budgets follow domestic demand and are much less volatile. The engine's 0.6% GDP reading has no stated basis and cannot be compared with the German forecast. Politics is mixed: ePrivacy is a risk for display and neutral for OOH. Currency carries no relevant success factor after the Turkey exit. Still open: confirmed net share data, a like-for-like European OOH peer read, concession renewal timing, and a German growth figure on a stated basis. The US agency peer median (+3.6%, decelerating) is only partially comparable.

**Evidence it rests on**

- P16: INDUSTRY (Industrie), the decisive category. The German advertising market as a whole is not growing. Nielsen gross ad spend rose only 0.03% in 2018. Zenith puts net growth at 2.0% for 2018 and about 1.7% for 2019, with print at -5.5% and digital at +8.8%. Inside that flat market, out-of-home's share has roughly doubled in ten years to just under 7%. The filing describes OOH as having gained share 'in einem strukturell nicht mehr wachsenden Markt'. For 2019 the forecasts put OOH ahead of the total market: PwC 5.2% and Zenith 2.6%, against about 1.7% overall. PwC projects a 4.6% OOH CAGR to 2022, reaching roughly EUR 1.4bn.
- P17: SECTOR (Branche): digitisation and programmatic buying. The filing names the 'zunehmende Digitalisierung von Werbeanlagen aller Formate' as the defining trend, and inventory has been connected to demand-side platforms. Within the company's segments, the digital and local lines grow faster than the national-campaign lines. Video grew +9.0% (EUR 130.3m) and Großformate +6.9% (EUR 316.6m, driven by local sales). Street Furniture grew +4.0% (EUR 149.7m, national clients) and Transport 0.0% (EUR 61.1m). The engine's peer set is US Advertising Agencies, whose median revenue growth slowed from +9.2% to +3.6% (-5.7pp). The split matters more than the median: the programmatic platform TTD grew +54.9%, while the agency holdcos OMC (+0.1%) and STGW (-2.5%) were flat to negative.
- P18: POLITICS (Politik): municipal concessions and data regulation. Municipalities and private landowners grant the supply of OOH inventory. Under IFRS 16 the group recognises EUR 1,055.3m of total lease liabilities. These are not all advertising-rights contracts: the standard also brings in office buildings, vehicles and equipment. The right-of-use breakdown shows the weight of the concessions. Of EUR 1,041.0m in right-of-use assets, EUR 871.4m (about 84%) are advertising sites (Werbeträger Standorte), EUR 157.5m are Immobilien and EUR 12.1m are equipment and other. A further EUR 93.0m of variable lease payments, across the group, sits outside the liability. The filing explains that municipal concession contracts mostly carry revenue-linked rents, while private-landlord contracts generally carry fixed rents. The precedent for losing a concession is the Istanbul city contract given up in 2017, after which the whole Turkish business was no longer core. On data regulation: the GDPR took effect in May 2018, the EU ePrivacy Regulation remains undefined (cookie rules are unresolved), and management expects neither ePrivacy effects nor a tobacco ad ban within the forecast period.
- P4: COUNTRY (Land). Germany provides over 90% of revenue; foreign revenue was 8.8% (EUR 139.6m), against 10.9% the year before. According to the filing's sources, German GDP grew 1.5% in 2018, below the expectation at the start of the year, in the ninth consecutive year of growth. For 2019 the filing relies on the federal government's October 2018 projection of 1.8%. It also cites IfW: 'verliert der Aufschwung in Deutschland zunehmend an Schwung', with growth dynamics expected to slow noticeably in 2020. The engine measures real GDP growth of 0.6% YoY at the analysis date, but the dossier states neither its geography nor its period. It cannot be set against the 1.8% full-year German forecast. The board 'sieht ... keine Anzeichen für materiellen Einfluss' from Brexit or the US-China trade dispute. Employment reached a record 44.8m, and the Dialog segment names staff recruitment as its revenue driver (group headcount rose from 7,536 to 12,514).
- P5: CURRENCY (Währung). The BIS broad effective exchange rate for the EUR fell from 104.13 (2018-04) to 102.23 (2019-04), -1.82%. The Turkish business, where the lira lost about 28% on annual average, was sold in October 2018. The discontinued operations recorded a loss of EUR 120.0m, mostly accumulated translation losses with no cash effect. The remaining sensitivities are small: a 10% EUR move changes net income by TEUR 406 against PLN, TEUR 283 against USD and TEUR 72 against TRY. GBP was essentially unchanged over the year (0.89 to 0.90). The filing calls transaction-related currency risk insignificant.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "ZAW / Nielsen final net German advertising revenues by medium for 2018 and Q1 2019 (OOH, online, print, TV)", "question": "Wird ein positives oder neg (MISSING)
- {"data": "Revenue growth of European out-of-home peers at the date (JCDecaux street-furniture/billboard Europe, Clear Channel Outdoor International), in place o (MISSING)
- {"data": "Status of the EU ePrivacy Regulation in the Council as of May 2019, and the renewal/tender schedule of the largest German municipal advertising-rights (MISSING)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Top-down, the setup favours the SHORT only modestly. The VIX at 17.5, a positive 10Y-2Y spread and a -0.40% ECB rate show no crash signal. The filing's own figures show German 2018 growth (1.5%) came in below expectations and the IfW sees the upswing losing momentum, while the 2019 guidance rests on a 1.8% projection. The engine's 0.6% GDP series has no stated geography and a different basis, so a measured German deceleration cannot be established. Advertising is an offensive industry, but by the filing's account the cyclical swing comes mainly from international advertisers, while the national, regional and local budgets it has been growing are much less volatile. OOH is further cushioned by structural share gain (Zenith: OOH +2.6% vs market +1.7%). The measured beta of 0.50 understates the risk: in 2018 the stock fell 31.1% against the DAX's 18.3%, so a correction should be sized near -25%, not the -10% beta implies. Weighting 25% correction / 50% flat / 25% up gives about -3.25% for the stock and a roughly 2.1:1 edge for the short, weaker than the engine's +0.60 because neither a recession nor a German deceleration is confirmed. Left open: German 2019 GDP data and recession probability, the Q1 2019 statement and 2019 ad-spend data, and downside beta or implied volatility. The US agency PPI (140.1) and UK consumer confidence (99.63, relevant only to the small UK BlowUP exposure) are single readings without trend, so this step does not interpret them.

**Evidence it rests on**

- P19: On 2019-05-28 the measured market indicators read as follows. CBOE VIX 17.5 (engine band LOW_DANGER). 10Y-2Y spread +0.27%. Policy rate -0.40%: the dossier labels it 'Fed Funds', but its source note is FRED series ECBDFR, which is the ECB deposit facility rate. CPI 1.3% YoY. Shiller CAPE 30.1x and S&P 500 trailing P/E 21.9x. Real GDP growth +0.6% YoY. Recession probability reads UNAVAILABLE.
- P20: The filing reports German real GDP growth of 1.5% for 2018. That was the ninth consecutive year of growth, but less than had been expected at the start of the year. For 2019 it cites the federal government's October 2018 projection of 1.8%, which the IfW shares. The filing adds that, in the IfW's view, the German upswing is increasingly losing momentum and growth dynamics should slow noticeably in 2020. The engine measures real GDP growth of 0.6% YoY at the analysis date, but the series has no stated geography and is a trailing YoY rate. It therefore cannot be set against Germany's calendar-year 1.5% for 2018 or the full-year 1.8% forecast. The dossier holds no German realised growth figure for 2019 on either basis, so a measured German deceleration cannot be established here.
- P21: The German advertising market barely grew in 2018 while GDP still grew 1.5%: gross ad spend +0.03% (Nielsen) and net ad spend +2.0% (Zenith). Zenith forecasts about +1.7% for 2019. The filing states that international advertisers move their ad investment with world-economy swings. It also says booking lead times are short: in OOH they keep shrinking, and online they are sometimes only minutes. The engine's sector ETF proxy (EXV2.DE) returned -9.5% over one year; it is a Communication Services proxy, not an advertising index.
- P4: Within that near-flat market, the 2019 forecasts favour out-of-home. Zenith forecasts German OOH ad spend of +2.6% against +1.7% for the whole market. PwC forecasts +5.2% for OOH including digital OOH. OOH's share of German ad spend has doubled over ten years to just under 7%, while print lost 5.5% in 2018 (Zenith).
- P5: The engine measures beta at 0.50 (DEFENSIVE). The filing records a much larger realised move in 2018. The stock fell from 61.25 to 42.18 EUR over the year (-31.1%), while the DAX fell 18.3%, the SDAX 20.0% and the DAXsector All Media 23.7%. Peak to trough it fell from the 66.40 EUR all-time high (21 Feb 2018) to 41.60 EUR (-37.3%). On 2019-05-28 it trades at 61.80 EUR. That is 46.5% above the 2018 close and 3.2% below the 52-week high of 63.85. Retesting the market feed's 52-week low of 40.30 would mean a 34.8% fall.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): On 2019-05-28 the measured market indicators read as follows. CBOE VIX 17.5 (engine band LOW_DANGER). 10Y-2Y spread +0.27%. Policy rate -0.40%: the dossier labels it 'Fed Funds', but its source note is FRED series ECBDFR, which is the ECB deposit facility rate. CPI 1.3% YoY. Shiller CAPE 30.1x and S&P 500 trailing P/E 21.9x. Real GDP growth +0.6% YoY. Recession probability reads UNAVAILABLE.
- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "German real GDP growth for Q1 2019 from Destatis (YoY and q/q, stated basis), together with a recession probability for Germany / euro area at 2019-05 (UNAVAILABLE)
- {"data": "Ströer Quartalsmitteilung Q1 2019 (published 14.05.2019), giving organic growth by segment (above all OOH Media) and any change to the 2019 outlook, p (MISSING)
- {"data": "Two to three years of daily total-return series for the stock against DAX and SDAX (to compute downside beta and R-squared), the stock's option implie (UNAVAILABLE)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The macro cycle is clearly being set by central-bank policy: the ECB deposit rate is -0.40% and its balance sheet is +2.87% YoY. Inflation is subdued (German CPI +1.26%, US PPI +0.9%), and FX pressure was removed by the sale of the Turkish business, so financing and materials are benign for this almost entirely German company. Labour is the dominant input. Personnel cost reached 27.3% of revenue after the call-centre acquisitions, while measured GDP growth slowed to 0.6% and the German ad market was flat. Electricity is an unmeasured running overhead in OOH. The trend reads neutral, and the risk of it turning vicious sits in labour because of its weight. Several things remain open: the direction of German wages (the only wage reading is a US series and cannot be set against German CPI), whether DV-COM and D+S 360 can pass wage costs on (cost-per-order pricing is stated only for Avedo), the fixed versus revenue-linked rent mix, the size of the energy bill, the share of zombie firms, and the weighted composite, which reads UNAVAILABLE.

**Evidence it rests on**

- P22: Labour is this company's largest controllable input, and its weight rose sharply in 2018. Personnel expense was TEUR 431,310 against TEUR 260,105 in 2017. That is 27.3% of consolidated IFRS revenue (1,582.5m) against 20.3% (1,283.0m), both on the restated continuing-operations basis. Headcount rose from 7,536 to 12,514, driven by the call-centre acquisitions DV-COM and D+S 360. Average personnel cost per head fell from about EUR 48.7k (260.1m / 5,336) to about EUR 36.9k (431.3m / 11,686). The only labour series the engine measured is the US employment cost index at +2.79% YoY. It cannot be set against German CPI (+1.26%), because the two series are from different countries. No German wage series is in the dossier, so the wage-cost drift this company actually faces is unmeasured.
- P23: The second large input, site rents for advertising space, is partly self-adjusting. The filing states that private landlord contracts carry fixed rent, while municipal concessions mostly carry revenue-dependent rent. The 2018 expense for variable lease payments outside the IFRS 16 liability was TEUR 92,969. IFRS 16 lease liabilities are 1,055.3m, with 2018 cash principal of 161.4m and lease interest of 23.4m. The filing gives no share of revenue or rent by contract type (CONTRACT_MIX UNAVAILABLE).
- P24: Monetary policy is clearly being set by the central bank, and the financing input is benign. The engine reads the policy rate at -0.40%, which is the ECB deposit rate. The engine's label says FEDFUNDS, but the series is ECBDFR from today's FRED file. Central-bank total assets are +2.87% YoY. Of the company's 495m in Schuldschein debt, 207.0m is fixed-rate. The variable tranches pay EURIBOR plus margins of 65–110bp. The 600m revolving facility runs to December 2023, with 64.2m drawn. The filing's sensitivity is TEUR -2,481 for +100bp, about 2.2% of continuing net income of 114.2m, and TEUR +248 for -10bp. Leverage is 1.43x. IFRS 16 leases were discounted at 1.05%–2.30%.
- P4: Currency and imported-inflation pressure was largely removed by divestment. In 2018 the lira lost about 28% on average and Turkish CPI was 20.3%. The Turkish OOH business was sold in October 2018. The loss from discontinued operations was -120.0m, which includes 94.6m of previously accumulated FX translation losses recycled through profit and loss. Foreign revenue is now 8.8% of the total, and Germany accounts for 1,442.9m. The filing's sensitivities to a 10% EUR move are TEUR 406 for PLN, 283 for USD and 72 for TRY.
- P5: Materials are a minor input in the P&L: inventories expensed in 2018 were TEUR 8,848. Energy is not minor. The filing lists electricity, together with construction and maintenance costs, among the running overheads it names as a significant cost-side factor in out-of-home advertising ('(u. a. auch Strom-, Bau-, Wartungskosten)'). It also flags possible price increases for components and energy as a procurement risk, rated 'gering'. Planned 2019 capex of about 115m goes mostly into ad structures and digital screens. The engine's commodity and PPI reading is +0.9% YoY, a US series. The dossier has no German electricity price series, and the filing does not state the size of the electricity bill. On the demand side, engine-measured real GDP growth is 0.6% YoY, against the 1.8% the filing cites from the Bundesregierung and IfW. Nielsen gross ad spend grew 0.03% in 2018, and Zenith forecasts +1.7% for 2019. Management guides direct costs up by a single-digit percentage with volume, and overhead growth below organic revenue growth.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "German wage-cost series (Destatis Tarifindex / Arbeitskostenindex) and the 2019–2020 statutory minimum-wage path", "question": "Wie stark ist die Bran (MISSING)
- {"data": "Share of sales and rents by contract type: billing basis of DV-COM and D+S 360 (cost-per-order vs. contact/time-based), and the share of OOH rent that (UNAVAILABLE)
- {"data": "Quartalsmitteilung Q1 2019 (published 14.05.2019): personnel expense, organic growth and Direct Media margin", "question": "Führen diese Entwicklungen (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: FLAGGED

**Conclusion**

In German out-of-home advertising the state is a structural and mostly positive participant. Municipalities, together with Deutsche Bahn and local public-transport operators, control the scarce public-space inventory and license it through concessions with mostly revenue-linked municipal rents. That gates entry and cushions downturns, although the filing does not say how much of the group-wide EUR 93.0m variable lease expense comes from these concessions.

The negatives are regulatory. GDPR and the pending ePrivacy rules bear on individual data-driven business models, most directly Display (EUR 297.2m), not on the full 59.1% of revenue in Digital OOH & Content and Direct Media. A recurring tobacco-ad-ban debate is unquantified, with Street Furniture the group the filing ties to national advertisers. The one clearly adverse state exposure, Turkey, was exited at a EUR 114.8m loss on sale, largely non-cash recycled lira translation losses, within a EUR 120.0m discontinued result.

German debt-to-GDP and the deficit are unavailable and the basis of the 27.4% spending ratio is unverified, so crowding-out can only be judged indirectly: a -0.40% policy rate and ample company financing show no sign of it. There is no evidence of tax increases, subsidies are negligible, and the open state risks are a tax audit of the 16.1% effective rate and the retender of top-city concessions.

**Evidence it rests on**

- P25: OOH Media earned EUR 647.4m of external revenue in 2018, 40.9% of group revenue of EUR 1,582.5m. Its Operational EBITDA of EUR 309.9m is 55.4% of the EUR 559.1m segment total.

The filing calls cities and municipalities the key partners of the outdoor business. It says municipal concession contracts mostly carry revenue-dependent rents, while contracts with private landlords carry fixed rents.

Advertising-site right-of-use assets are EUR 871.4m of the EUR 1,041.0m IFRS 16 total. Of the group's IFRS 16 Operational EBITDA effect of EUR 180.8m, EUR 146.8m (81%) falls in OOH. Most capitalised leases are therefore advertising sites.

The group also expensed EUR 93.0m (TEUR 92,969) of variable lease payments in 2018 that are excluded from the EUR 1,055.3m lease liability. That figure is group-wide. The filing does not split it by asset class or assign it to advertising sites or municipal concessions.

The municipal digital screens also broadcast civil-protection warnings and connect to Katwarn and NINA/MoWas.
- P26: The company gave up the Istanbul city contract in 2017. On 4 October 2018 it sold its Turkish OOH subsidiary for a EUR 13.0m vendor loan plus contingent consideration.

The result from discontinued operations was EUR -120.0m (2017: EUR -17.6m). It splits into two parts:
- the Turkish business's operating result up to disposal: EUR -5.2m;
- the loss on the sale itself: EUR -114.8m (TEUR -114,817). It mainly reflects EUR 94.6m (TEUR 94,613) of accumulated lira translation losses recycled from equity, which the filing says had no cash effect in 2018 and did not reduce equity at disposal.

Turkish inflation was 20.3% in 2018 against 11.2% in 2017, and the lira lost about 28% on its annual average against the euro. Foreign revenue is now 8.8% of the group.

For Germany, the filing lists permit delays, higher building-permit costs and rejected sites by permitting authorities as procurement risks.
- P27: Digital OOH & Content (EUR 557.6m external revenue) and Direct Media (EUR 377.5m) together make up 59.1% of group revenue.

The filing does not treat all of that as exposed to data regulation. It confines the risk to activities where data processing is a central element, and says new data rules affect only individual business models in the portfolio, with large data volumes used mainly in anonymised form. It names online advertising and direct marketing as the areas where GDPR is an influencing factor. It does not size the revenue of the affected business models.

The 59.1% also contains revenue that depends little on personal data: digital OOH/Public Video inside Video (EUR 130.3m, which also includes online video), and Transactional e-commerce (EUR 115.2m). The cookie-based product group most directly exposed is Display (EUR 297.2m, +6.8%, 18.8% of group revenue).

The GDPR has applied since May 2018. The EU ePrivacy regulation, which covers cookies and online marketing, is still pending. The filing says the resulting uncertainty in handling data was felt in 2018 but did not show up in the business. It rates political and regulatory risk 'gering' (low) and expects no effect in the 2019 forecast year.
- P4: The filing names a repeatedly demanded extension of advertising bans, especially on tobacco, as a political risk. It does not expect such a ban to take effect in the 2019 forecast period, and it says dependence on individual advertisers and sectors has fallen sharply.

The filing does not disclose:
- what share of revenue comes from tobacco advertisers;
- which OOH product group carries that advertising.

Among the product groups, the filing describes Street Furniture (EUR 149.7m, +4.0%) as the one aimed in particular at national and international customers. It attributes Großformate growth (EUR 316.6m, +6.9%) partly to robust demand and partly to its strengthened local sales activity.

The regional sales force serves more than 78,000 customers.
- P5: Macro conditions:
- The measured ECB deposit rate is -0.40%, real GDP growth is 0.6% YoY and CPI is 1.3%.
- Government spending is measured at 27.4% of GDP, but the dossier states neither the country nor the definition.
- German debt-to-GDP and the deficit read UNAVAILABLE.

Company credit:
- EUR 624.0m of free financing headroom.
- A EUR 600m revolving credit facility committed to December 2023 at EURIBOR plus 65–160bp.
- EUR 495m of Schuldschein loans.
- Leverage of 1.43x.
- The filing points to bank capital requirements, not state borrowing, as the pressure on credit.

Tax:
- Cash taxes rose EUR 32.0m because the tax administration collected 2017 and 2018 taxes earlier than its past practice.
- That cut the free-cash-flow guidance from EUR 175m to EUR 150m (pre-IFRS 16 basis; actual EUR 151.0m).
- The effective tax rate was 16.1% (EUR 22.0m on EBT of EUR 136.2m) against a 31.72% statutory group rate, mainly because of trade-tax adjustments of EUR -24.9m.

Subsidies:
- Investment grants were TEUR 287 against EUR 117.4m of capex.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text
- ANNUAL_REPORT filed 2019-03-25, Item 1: Business

**It lacked**

- {"data": "Germany general government gross debt and deficit as % of GDP for 2018 (World Bank GC.DOD.TOTL.GD.ZS / Eurostat gov_10dd_edpt1), plus the Destatis Sta (UNAVAILABLE)
- {"data": "Split of OOH revenue, fixed site rents and the TEUR 92,969 variable lease expense between municipal concessions, private landlords and other lease cla (MISSING)
- {"data": "Share of group and OOH Media revenue from tobacco (and alcohol) advertisers, broken down by OOH product group (Großformate, Street Furniture, Transpor (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The evidence confirms the engine's NEUTRAL tier for the German advertising industry. The only measured green-policy input is a US construction proxy (+3.91% YoY) with no demand channel into German ad spend, and the carbon-price input is structurally UNAVAILABLE. The real ideology and policy channels are regional: a German health-policy ban on tobacco advertising and EU-wide data-protection rules (GDPR, ePrivacy). Management rates both low, and neither had a measurable impact in 2018, while a brand-safety and anti-fake-news shift acts as a mild tailwind for OOH and curated content. Exiting Turkey replaced an inefficient-government exposure (20.3% inflation, -28% lira) with near-pure German exposure, where the main policy risk is a cyclical slowdown. Three items could turn this neutral read negative and remain open: the tobacco and alcohol revenue share, the timing of any federal ban, and the final ePrivacy text.

**Evidence it rests on**

- P28: The engine classes Advertising Agencies as NEUTRAL in its policy-exposure map. The carbon-price input (KRBN) reads UNAVAILABLE; the fund listed only in 2020, so the gap is structural rather than a fetch error. The only live green-policy input is US Power Construction Spending (TLPWRCONS) at +3.91% YoY, which is also the composite policy pressure of +3.91%. That series measures the US. The company earns more than 90% of its revenue in Germany, booking EUR 1,442.9M of EUR 1,582.5M revenue domestically in 2018. The filing's only climate-adjacent operating item is R&D on solar-powered advertising structures.
- P29: The ideological pressure that matters most to the German outdoor-advertising industry comes from health policy, not ESG. The filing names a repeatedly demanded extension of advertising bans, especially on tobacco, as a political/regulatory risk. It grades that risk 'gering' (low) in its risk matrix and expects no ban to take effect within the forecast period. The exposed product group is large: OOH segment revenue was EUR 663.7M in 2018, of which Großformate (billboards) contributed EUR 316.6M. The filing does not disclose what share of OOH revenue comes from tobacco or alcohol advertisers.
- P30: Data-protection regulation is the second ideological policy vector, and it covers the whole EU rather than Germany alone. The GDPR (DSGVO) took effect in May 2018, while the planned EU ePrivacy Regulation was still undefined on cookie-setting. The filing states that 2018 data uncertainty did not show up in the business and that it expects no effect on business in the forecast year. The exposed revenue is Digital OOH & Content at EUR 567.0M, including Display at EUR 297.2M (+6.8%). Market forecasts for comparison:
- Zenith estimated German digital net ad spend at +8.8% in 2018.
- Zenith forecasts online at +7.0% for 2019.
- PwC forecasts online at +6.5% for 2019.
- P4: Government efficiency differs sharply between the industry's two former markets.

Turkey, from the filing:
- Inflation was 20.3% in 2018, up from 11.2% in 2017.
- The lira lost about 28% on annual average against the euro.
- The policy rate was left unchanged for a long time despite high inflation.
- The company sold its Turkish OOH business in October 2018 and booked a result from discontinued operations of EUR -120.0M, largely cumulative FX translation losses.

Germany, from the filing:
- Real GDP grew 1.5% in 2018, the ninth consecutive year of growth.
- The federal government and the IfW both forecast 1.8% for 2019.
- The IfW expects momentum to slow noticeably in 2020.

Germany, engine readings:
- Real GDP growth reads 0.6% YoY.
- CPI reads 1.3%.
- Government spending reads 27.4% of GDP.
- The policy rate reads -0.40%; it is labelled Fed Funds but sourced from the ECB deposit facility rate (ECBDFR).

The engine's 0.6% and the filing's 1.5% annual figure for 2018 cover different periods, so they cannot be compared like for like.
- P5: The ideology shaping this market in 2018–19 is the backlash against fake news, platform dominance and brand-unsafe content, not a meme or theme trade. The filing positions OOH as content that cannot be clicked away and is free of fake news, and it frames Google, Amazon and Facebook as Anglo-American price-setting marketplaces. The company also produces political journalism itself:
- t-online.de carried exclusive interviews with leading politicians.
- t-online.de visits grew about 7%.
- A t-online.de investigation into a Russian propaganda centre made international headlines in November 2018.
- Watson covered the Chemnitz demonstrations live.

Market backdrop:
- Nielsen measured the German gross ad market at +0.03% in 2018.
- Zenith estimated net print at -5.5%.
- PwC forecasts German OOH at +5.2% for 2019.

Share price:
- The share closed 2018 at EUR 42.18 (SDAX -20.0%).
- It now trades at EUR 61.80, against a 52-week high of EUR 63.85.
- The sector ETF returned -9.5% over one year.
- 12 of 16 analysts rated it Buy.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Share of the company's OOH segment revenue (and of the German OOH market) attributable to tobacco and alcohol advertisers, 2018", "question": "Besitze (MISSING)
- {"data": "Legislative status as of May 2019 of a German federal tobacco outdoor-advertising ban: Bundestag/cabinet draft, CDU/CSU-SPD coalition position, propos (MISSING)
- {"data": "EU Council general approach / trilogue text of the ePrivacy Regulation as of May 2019, specifically cookie-consent and legitimate-interest provisions  (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine measured none of the company's multiples, so they were computed from the filing and the €3.47bn market cap. On every basis that can be compared like for like, the stock is dearer than the engine's US advertising peers: pre-IFRS 16 EV/EBITDA about 11.0–12.2x vs 7.36x, GAAP continuing P/E 32.7x vs 17.9x, P/S 2.19x vs 1.07x, P/B 5.2x vs 3.78x with negative tangible book. The P/S premium has narrowed since January 2018, mostly because acquired revenue with lower margins enlarged the denominator. Only the adjusted P/E of 18.1x matches peers, and it gets there by adding back about €85m a year of recurring amortisation and exceptionals. P/FCF after lease payments is about 23x (about 19x adjusting for early tax payments), not the 11x the IFRS 16 headline suggests. Against its own 17-month band (about 12x in January 2018, about 8x at the 2018 year-end close, about 7.9x at the €41.60 2018 low) the stock sits in the upper quarter after a 46.5% re-rating. It is therefore not a value trap but a premium name without valuation support, which mildly favours an underweight or short. Still open: real European out-of-home peer multiples, the company's five-year history, and peer P/FCF and EV/Sales.

**Evidence it rests on**

- P31: EV/EBITDA is the multiple that decides this step, and on it the stock trades 48–63% above its peers. The engine measured none of the company's own multiples, so they are computed here from the filing and the engine's €3.47bn market cap (€61.80 × 56,171,871 shares). Enterprise value is about €3,995m: market cap, plus €517.7m covenant net debt (which leaves out IFRS 16 leases and the €75.4m minority put liabilities), plus €5.9m minorities. The covenant leverage of 1.43x excludes IFRS 16 from both net debt and EBITDA. On that pre-IFRS 16 basis, operational EBITDA is about €362.6m (€543.4m less the €180.8m IFRS 16 effect) and reported EBITDA about €333.6m (€514.4m less €180.8m). That gives EV/EBITDA of about 11.0x on operational and 12.0x on reported EBITDA, or 11.2x / 12.2x if the €75.4m put liabilities are counted as debt. The peer median is 7.36x. The IFRS 16 headline looks cheaper at 9.3x ((€3,995m + €1,055.3m lease liabilities) / €543.4m), but it cannot be set against the peers: they report under US GAAP and keep operating-lease cost inside operating expenses. The peer set is also a poor match. OMC is an agency holding company, CRTO and TTD are ad-tech, and only NCMI (cinema advertising) resembles out-of-home. The real out-of-home competitor, Decaux, appears in the filing only as the joint-venture partner in DSMDecaux GmbH. Out-of-home multiples such as EV per advertising face on the 'fast 300.000' faces cannot be compared, because the dossier has no peer figures for them.
- P32: The engine reads trailing P/E as UNAVAILABLE. The filing supports four bases:
(a) Reported total EPS is −€0.25 because of the €120.0m discontinued Turkey result. There is therefore no positive trailing P/E, as with STGW and TSQ in the peer set.
(b) Basic EPS from continuing operations is €1.89, giving 32.7x against the 17.9x peer median, an 83% premium.
(c) The group result from continuing operations before the €7.8m IFRS 16 front-loading effect is €122.0m. Market cap over that gives 28.5x, slightly flattering because the figure includes minorities.
(d) Adjusted EPS of €3.42 gives 18.1x, about level with the peer median.
Adjusted net income of €199.6m is €85.4m (75%) above GAAP continuing net income of €114.2m, and the add-backs recur every year:
- PPA amortisation plus impairments: €68.8m (2017: €64.4m).
- Exceptionals: €28.9m (2017: €15.1m). Of these, reorganisation was €15.6m (2017: €18.7m). The 2017 total was lower only because it included a €12.0m gain on the Vitalsana sale.
- P33: The headline free cash flow before M&A of €306.4m includes IFRS 16 effects. It leaves out about €155.4m of lease principal that IFRS 16 moved into financing cash flow (€159.9m reclassified out of operating cash flow, less €4.5m reclassified in investing). On the like-for-like pre-IFRS 16 basis, free cash flow after lease payments is €151.0m (2017: €145.5m). Against the €3,471m market cap that is about 23.0x P/FCF, a 4.35% yield; the headline figure gives an apparent 11.3x. Two adjustments pull in opposite directions:
- 2018 cash taxes were €32.0m above 2017 (€54.1m paid against €22.1m), mostly because payments for 2017 and 2018 were brought forward from 2019–2020. Adding that back gives about €183m, or roughly 19x.
- €11.2m went to minorities as dividends (€83.8m paid in total, of which €72.5m to the company's own shareholders). That leaves about €139.8m for the parent, or about 24.8x.
The engine did not measure a peer P/FCF.
- P4: P/S and P/B tell the least here, and both still show a premium. P/S is 2.19x (€3,471m / €1,582.5m) against the 1.07x peer median, about 2.05x the peer level; EV/Sales is about 2.52x. The P/S premium has narrowed, not widened. At the start of 2018 the company stood at 2.65x on 2017 revenue against a FY2017 peer median of 1.10x, about 2.4x the peer level. Most of the narrowing came from revenue up 23.3%, largely acquired, while market cap rose only about 2% (€3,403m to €3,471m). The dossier does not say on which price date the peer fiscal-year P/S is struck, so this comparison is approximate. P/B is 5.2x (€3,471m over €663.1m equity attributable to shareholders) against the 3.78x peer median. Tangible book is negative at −€596.6m because intangibles of €1,259.7m, including €907.3m of goodwill, exceed equity, so the 'immaterieller K/B' Homm asks for is not meaningful. Revenue quality has thinned. Dialog Marketing revenue grew from €51.0m to €262.5m. The Direct Media segment as a whole (Dialog Marketing plus Transactional) earned €45.2m of pre-IFRS 16 EBITDA on €377.7m revenue, a 12.0% margin. The other segments, on the same pre-IFRS 16, at-equity basis: OOH earned €163.1m (€168.3m before IFRS 16 and IFRS 11, less the −€5.2m IFRS 11 effect) on €663.7m, 24.6%; Digital OOH & Content earned €180.8m on €567.0m, 31.9%. The filing gives the group's pre-IFRS 16 operational EBITDA margin as 23.2%, down from 25.5% in 2017.
- P5: The engine reads the company's five-year median as UNAVAILABLE for every multiple. Only a 17-month band can be built from price points in the filing and the dossier.
- Start of 2018: €61.25 × 55,557,985 shares = €3,403m. EV (with €463.9m net debt on the IFRS 11 basis and €15.5m minorities) over restated 2017 pre-IFRS 16 operational EBITDA of about €321.7m is about 12.1x. Adjusted P/E is about 20.0x on €3.07; P/S is 2.65x on €1,283.0m.
- 2018 year-end close (28 Dec 2018, €42.18; the filing puts market cap at about €2.37bn): EV/operational EBITDA about 8.0x, close to the 7.36x peer median. Adjusted P/E is 12.3x and P/S 1.50x. This close is not the 2018 low. The filing gives a 2018 low (Tiefstkurs) of €41.60, about 7.9x on 2018 pre-IFRS 16 operational EBITDA. The dossier's 52-week low is €40.30, about 7.7x; the dossier gives neither its date nor its trading venue.
- Now, at €61.80: about 11.0x, 18.1x and 2.19x respectively.
Between the start-2018 point and the year-end close, the stock sits about 73–75% of the way up the band on EV/EBITDA and adjusted P/E. On EV/EBITDA it is about 74% if the €41.60 low is used as the floor instead. On P/S it is about 60%. The share price is up 46.5% since the 2018 year-end close and 3.2% below its €63.85 52-week high, while the sector ETF is down 9.5% over one year.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Trailing and 2019E EV/EBITDA on a pre-IFRS 16 / pre-lease-capitalisation basis, GAAP P/E and P/FCF of listed out-of-home peers (JCDecaux, Clear Channe (MISSING)
- {"data": "The company's own five-year median and range of P/E, P/S, P/B and EV/EBITDA (monthly prices 2014–2019 against annual IFRS figures restated for IFRS 16 (UNAVAILABLE)
- {"data": "Peer-median EV/Sales and P/FCF for the engine's advertising peer set, plus the company's Q1 2019 quarterly statement (14 May 2019) and consensus 2019/ (MISSING)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the filing's own figures the company creates value: 19.3% ROCE against CGU after-tax discount rates of 5.9-8.2%, recurring pre-IFRS 16 FCF of EUR 151.0m (a 4.35% yield, held back in 2018 mainly by early tax payments while working capital improved slightly), a rising dividend (EUR 1.10 to 1.30, a 2.1% yield at EUR 61.80) and only 1.1% option dilution. On a reported after-tax basis the spread narrows to about +1.3 to +4pp (8.6-10.6% vs 6.5-7.3%). The value comes from OOH. The Turkish venture ended in a EUR 114.8m loss on sale. In Dialog, the only disclosed return, the Avedo subgroup's 1.5% on book equity, is stated before eliminations and cannot be taken as the return of the whole debt-funded roll-up, though the 12.0% pre-IFRS 16 segment margin is far below OOH. Goodwill exceeds equity and EUR 1,055m of leases sit outside covenant debt; CFROI, an independent WACC and a through-cycle return history are unavailable, so it remains open whether the spread is durable or cyclical.

**Evidence it rests on**

- P34: The company reports ROCE of 19.3% for 2018, up from 18.2% in 2017, both before IFRS 16. The 2017 figure was not restated for the IFRS 11 change to the four joint ventures, so the 1.1pp gain is only roughly like for like. The company defines ROCE as adjusted EBIT over average capital employed. That measure is pre-tax and excludes PPA amortisation (EUR 61.1m), impairments (EUR 7.7m) and exceptionals (EUR 28.9m). The exceptionals include reorganisation costs of EUR 15.6m, after EUR 18.7m in 2017, so they recur. The only cost-of-capital figures in the filing are the after-tax discount rates from the goodwill impairment test: 6.5% (Ströer Deutschland), 7.1% (Digital OOH & Content), 7.2% (Dialog Marketing), 7.3% (Transactions), 8.2% (Polen) and 5.9% (BlowUP). The engine's ROIC, CFROI and WACC read UNAVAILABLE. A pre-tax 19.3% cannot be set directly against after-tax rates. Taxed at the 31.72% statutory group rate, the headline becomes about 13.2%. I also calculated an unadjusted after-tax return. Reported continuing EBIT excluding IFRS 16 is EUR 159.9m (170.3m less the 10.4m IFRS 16 effect). Taxed at 31.72%, NOPAT is EUR 109.2m; at the 16.1% effective rate it is EUR 134.2m. Year-end invested capital is about EUR 1,270m: equity of 669.0m plus the 7.8m IFRS 16 upfront effect, covenant net debt of 517.7m and put-option liabilities of 75.4m. That gives a return of 8.6% to 10.6%.
- P35: Free cash flow before M&A, before IFRS 16, was EUR 151.0m in 2018 against EUR 145.5m in 2017, up 3.8%. On the same basis Operational EBITDA rose 12.6% (367.8m vs 326.7m). Operating cash flow before IFRS 16 rose only EUR 13.5m, to EUR 259.1m. The filing attributes the offset mainly to EUR 32.0m higher tax payments: 2017 and 2018 taxes were collected earlier than expected. It states that working capital improved slightly, after weighing on cash flow in the prior year. Capex payments rose to EUR 115.5m from EUR 109.1m. FCF guidance was cut from EUR 175m to EUR 150m because of the tax timing. The headline EUR 306.4m leaves out the EUR 159.9m of lease principal that IFRS 16 moves into financing, and management's own 2019 guidance defines FCF as including IFRS 16 principal. At the EUR 3.47bn market capitalisation (EUR 61.80 per share), pre-IFRS 16 FCF is a 4.35% yield, or about 5.0% on the EUR 175m figure before the tax-timing effect. The dividend paid in 2018 was EUR 1.30 per share (EUR 72.5m), against EUR 60.8m in 2017 (about EUR 1.10 on roughly 55.3m shares), so it rose about 18%. That is a 2.10% trailing yield at EUR 61.80 and 3.08% at the EUR 42.18 year-end close. The filing does not contain the FY2018 dividend proposal.
- P36: The Turkish OOH subsidiary was sold on 4 October 2018. The discontinued result was EUR -120.0m: an operating loss of EUR -5.2m and a loss on sale of EUR -114.8m. The loss on sale consists mainly of EUR 94.6m of lira translation losses recycled from equity. Group net income turned to EUR -5.8m (2017: +98.5m). The consideration is essentially a EUR 13.0m vendor loan plus a contingent element, against EUR 28.2m of net assets disposed of. In the parent's HGB accounts, total write-downs on financial assets were EUR 69.1m in 2017. The filing says that figure was marked by considerable write-downs on the Turkish subsidiary but does not state the Turkish amount. In 2018 the parent's other operating expenses rose EUR 45.7m, and the filing attributes EUR 41.1m of that primarily to the loss on selling the Turkish subsidiary. Turkey's discontinued loss was already EUR -17.6m in 2017. The group also exited Vitalsana, Bodychange, t-online shop and stylefruits, and sold twiago and Social Media Interactive.
- P4: The Dialog Marketing acquisitions (Avedo and Ranger in 2017; DV-COM, D+S 360, C2E and optimise-it in 2018) lifted Direct Media revenue to EUR 377.7m. The segment's Operational EBITDA margin is 14.6% (12.0% before IFRS 16), against 46.7% in OOH Media and 34.2% in Digital OOH & Content. The filing discloses figures for the 75%-owned Mercury Beteiligungs GmbH (Avedo) subgroup: 2018 revenue EUR 361.3m, earnings before tax EUR 2.2m (0.6%), finance result EUR -3.8m, and net income EUR 1.8m on equity of EUR 118.6m, a 1.5% return on book equity. The company applies a 7.2% after-tax discount rate to the Dialog Marketing CGU, whose goodwill rose from EUR 75.3m to EUR 121.4m in 2018. The filing describes the subgroup disclosure in two different ways: 'aus Konzernsicht (nach Konsolidierung, jedoch vor Berücksichtigung von Put-Optionen)' and as before eliminations. The subgroup's EUR 361.3m revenue exceeds the EUR 262.5m Dialog Marketing product-group revenue, so the subgroup's basis is not that of the Dialog roll-up as reported. The 2017 subgroup figures cover only five months, so a year-on-year comparison cannot be made.
- P5: Goodwill of EUR 907.3m exceeds group equity of EUR 669.0m. Total intangibles are EUR 1,259.7m, which puts tangible equity at about EUR -590.7m. Covenant net debt is EUR 517.7m (leverage 1.43x) and excludes EUR 1,055.3m of IFRS 16 lease liabilities. Including them, financial liabilities are EUR 1,752.1m. Ratios on each debt definition:
- Debt/equity: 2.62x on all financial liabilities; 0.93x excluding leases and put options (EUR 621.4m).
- Cash/debt (cash EUR 103.7m): 0.06x on all financial liabilities; 0.15x excluding leases only (EUR 696.8m); 0.17x excluding both leases and put options (EUR 621.4m).
- Equity ratio: 22.3%, or 34.5% before IFRS 16.
- Interest coverage (EBIT over interest expense): 5.5x reported (170.3/30.7), or about 17x before IFRS 16 (159.9/9.3).
Financing headroom is EUR 624.0m, with the credit facility committed to December 2023. The only new shares in 2018 were 613,886 from option exercises (1.1%; 2017: 275,486). About 1.47m options remain outstanding (2.6%). Authorised capital of EUR 12.5m, about 22% of shares, runs to 17 June 2019. The last large issuance was 6.41m shares for a contribution in kind in November 2015.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "ROCE, adjusted and unadjusted EBIT, and FCF before M&A on a consistent basis for at least ten years including 2008-2009 (Ströer annual reports 2009-20 (MISSING)
- {"data": "Capital employed and ROCE by segment (OOH Media, Digital OOH & Content, Direct Media/Dialog Marketing), the post-elimination result and equity of the  (MISSING)
- {"data": "An independently computed group WACC and CFROI for Ströer at the analysis date", "question": "Wie steht der ROIC/ROCE zu den WACC? / Ist der CFROI > W (UNAVAILABLE)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: FLAGGED

**Conclusion**

**Where the company stands out.** On Porter's forces the company stands out on one or two, and only in German OOH. Its OOH inventory is almost 300,000 marketable sites in Europe, mostly in Germany. The exclusive municipal, Deutsche Bahn and transit concessions inside that portfolio are a real entry barrier; the portfolio also includes Poland, BlowUP and fixed-rent private-landowner contracts. OOH buyers are fragmented: 78,000 regional customers and no end customer at 10% of revenue. Even here the moat is bound to contracts. Each city is a monopoly supplier that takes a revenue-linked share and re-tenders at expiry, and the Istanbul loss shows the moat can be taken back.

**Where it does not.** Display faces material platform substitution and publishers who can move their mandates. Management argues that curated content is a different product, but desktop display was under general market pressure and growth came from mix, not price. Dialog Marketing (EUR 262.5m, about one-sixth of revenue) is a little-differentiated service sold largely per order to large national customers, with one named anchor customer in France. Both compete on equal or weaker terms, with no moat. Transactional e-commerce (EUR 115.2m) has no buyer-power evidence and gets no moat call. Deutsche Telekom, an 11.42% shareholder, is a group-level related-party concentration: TEUR 76,921 of income, not assigned to any segment.

**Pricing power.** Homm's test is not passed on the evidence.
- The filing does report gross profit (34.7%), contrary to the engine's UNAVAILABLE, but like for like the margin is flat to slightly lower.
- The OOH margin fell from 49.9% to 46.7%.
- Management calls the discount trend unforecastable.

**Left open.**
- The company's German OOH market share and brand standing; the only reach claim is a self-projection from AGOF 2016.
- The concession expiry schedule.
- Product-group EBITDA within Direct Media.
- Any third-party or competitor account; everything here is management's own.

**Evidence it rests on**

- P37: **Fact.** Out-of-home (OOH) inventory comes from concessions and site contracts.
- The filing names German cities and municipalities as the key partners that grant its advertising rights. It also names contracts with Deutsche Bahn, the ECE group and public-transport operators as especially important.
- The portfolio holds almost 300,000 marketable advertising sites in Europe, mostly in Germany. The count covers the whole portfolio, not only municipal and Deutsche Bahn concessions. It also includes Poland, BlowUP and contracts with private landowners.
- Advertising sites (Werbeträger Standorte) account for EUR 871.4m of the EUR 1,041.0m of IFRS 16 right-of-use assets, about 84%.
- Municipal advertising concessions are depreciated over 1–17 years and other concessions over 1–30 years.
- Municipal contracts mostly carry revenue-linked rents. Private-landowner contracts generally carry fixed rents.
- The only concession loss on record is the Istanbul city contract, given up in 2017. The Turkish OOH business was then sold in October 2018 at a EUR 114.8m loss on sale (Factor 9).
- P38: **Fact.** The filing claims the company is the only advertising company in Germany with the required sales infrastructure: more than 100 locations and more than 13,000 employees.
- Year-end headcount was 12,514 (prior year 7,536), below the 13,000 claimed. The claim may refer to a later date.
- The staff chart puts 8,034 of the 12,514 in Direct Media (64.2%). The filing attributes the increase of 4,978 mainly to the call-centre acquisitions D+S 360 and DV-COM.
- The regional sales force serves more than 78,000 customers out of more than 2.5m SMEs, usually with ad budgets under EUR 500,000. That is about 3.1% penetration.
- P39: **Fact.** Buyer structure differs sharply by business.

**OOH and digital.**
- No single end customer reached 10% of group revenue (segment note).
- The regional sales force serves more than 78,000 customers.

**Dialog Marketing.** Product-group revenue was EUR 262.5m, 69.5% of Direct Media's EUR 377.7m segment revenue and roughly 16.6% of consolidated revenue. Direct Media's internal revenue is only TEUR 195, so the two bases nearly coincide.
- The filing says Dialog revenue comes mostly from large national customers, and that changing demand from individual large customers can cause short-term revenue risk.
- Avedo sells mainly on a cost-per-order (CPO) basis.
- Ranger's strong position in France is attributed to one customer, Envie, and was reinforced by the C2E acquisition.

**Transactional.** EUR 115.2m of own-product e-commerce (AsamBeauty, Ströer Products). The filing gives no buyer-concentration information for it.

**Deutsche Telekom.**
- Telekom is an 11.42% shareholder. A managing director of Deutsche Telekom Capital Partners sits on the supervisory board.
- Related-party income (Erträge) from Telekom was TEUR 76,921 in 2018, against TEUR 18,699 in 2017.
- The filing does not assign this income to a segment or split out its revenue component, so its revenue share cannot be stated precisely.

**Segment Operational EBITDA margins before IFRS 16** (non-GAAP, on segment revenue):

| Segment | Calculation | Margin |
|---|---|---|
| Direct Media | 45.2 / 377.7 | 12.0% |
| OOH Media (after IFRS 11) | 163.1 / 663.7 | 24.6% |
| Digital OOH & Content | 180.8 / 567.0 | 31.9% |

The Direct Media figure blends Dialog and Transactional. The filing gives no EBITDA by product group.
- P4: **Fact.** Display revenue grew 6.8% to EUR 297.2m. That is 52.4% of Digital OOH & Content's EUR 567.0m segment revenue, and 18.5% of the EUR 1,608.4m total of segment revenues (all before eliminations). The filing says the growth came from escaping the general market pressure in desktop display through mobile formats and automated (programmatic) selling.

**How the filing splits online advertising.**
- One part is dominated by Google and Facebook and built on non-curated content.
- The other is curated content and services, which the filing says have a different relevance for users. The company says it has focused on this part: owned sites such as t-online.de and Watson, exclusive rights to more than 1,000 websites, and more than 350 of the top 700 German-language sites.

**Elsewhere the filing says:**
- Google, Amazon and Facebook control marketplaces and prices, and do not report their German ad revenue;
- ad blockers remain a persistent risk;
- loss of large publisher mandates is a procurement risk.

**The 'Platz 1' reach claim** (50.35m unique users) rests on the company's own projection from AGOF digital facts 09/2016. It is not a third-party ranking at the analysis date.
- P5: **Fact.** Management says it cannot forecast the discount (Rabatt) trend. Its risk report names lower margins from rising discounts in the media industry. It gives no split of growth into price and volume.

**The engine's gross-margin reading is contradicted by the filing.** The engine reads gross margin as UNAVAILABLE ('no gross profit was filed'). The IFRS income statement reports Bruttoergebnis vom Umsatz of TEUR 549,520 on revenue of TEUR 1,582,459 (34.7%), against TEUR 437,435 on TEUR 1,283,047 (34.1%) in 2017.

**The two years are not on the same basis.** The 2018 figure includes IFRS 16 relief in cost of sales that 2017 does not. On the transition table's pre-new-IFRS figures, 2018 gross margin is TEUR 541,098 on TEUR 1,582,639 = 34.2%. The management report cites a larger IFRS 16 effect of EUR 15.1m, which would give 33.8%. On either figure, gross margin is flat to slightly lower year on year.

**OOH Media margin.** Operational EBITDA margin fell from 49.9% to 46.7% on the filing's own IFRS 16-adjusted basis, and from 26.8% to 24.6% before IFRS 16. Management attributes the fall to lower-margin acquisitions and says the core margin held, without disclosing the split.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Expiry and retender schedule of the largest German municipal, Deutsche Bahn and transit advertising-concession contracts, with the split of the ~300,0 (MISSING)
- {"data": "Third-party German OOH net advertising revenue by vendor for 2018 (FAW / Nielsen net), with the main competitors' own reported German OOH revenue and  (MISSING)
- {"data": "Price/volume split or yield per site for OOH Media, discount levels to agencies, the core-versus-acquired OOH margin split for 2017–2018, and Operatio (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

There is room for earnings growth, but it is mid-single-digit organic growth plus acquisitions that dilute the margin. GAAP continuing EPS fell 7.4% to €1.89 while adjusted EPS rose 11.4% to €3.42. Over the same year the pre-IFRS 16 Operational EBITDA margin fell from 25.5% to 23.2% against a 'nearly unchanged' target: sales up, margins down, the pattern Homm warns about. On a 6% three-year adjusted EPS CAGR (guided for 2019, speculative for 2020–21, range 4–8%), the PEG is about 3.0 on the 18.1x adjusted P/E, about 3.7 with tax normalised, and 5.4 on the 32.7x GAAP P/E. That is no PEG opportunity: a PEG of 2 implies about €41. The filing shows growth through a flat ad market in 2018, but the dossier cannot test EPS through a real downturn, and a trailing three-year PEG cannot be computed, because the filing restates only 2017–2018 and the engine's P/E and EPS read UNAVAILABLE.

**Evidence it rests on**

- P40: The engine reads P/E, filed EPS and trailing 3Y EPS growth as UNAVAILABLE, so the earnings series has to come from the filing. The filing restates only 2017 and 2018 on a continuing-operations basis, after the Turkey disposal. It gives no 2015 or 2016 base, so a trailing three-year CAGR cannot be computed.

**Two-year read, by basis:**
- **GAAP:** basic EPS from continuing operations fell from €2.04 to €1.89 (−7.4%). Continuing net income was €114.2m against €116.0m.
- **Adjusted (non-GAAP, IFRS 16 pro forma in both years per the cover table):** EPS rose from €3.07 to €3.42 (+11.4%). Adjusted net income rose from €172.9m to €199.6m (+15.4%). On the pre-IFRS 11/16 basis it rose from €185.7m to €213.0m (+14.7%).
- **Mixed basis in the filing's own text:** the '+€13.9m to €199.6m' sets the IFRS 16 figure against the pre-IFRS 16 €185.7m.

**Why adjusted EPS grew about 4pp less than adjusted net income:**
- Minorities' share of continuing earnings rose from €3.2m to €8.4m.
- The weighted share count rose 1.0%, from 55.319m to 55.878m.

**Who holds the minority share (2018 figures disclosed for the four material subsidiaries):**
- BHI Gruppe (AsamBeauty), 49% minority, Transactional e-commerce: €5.6m (2017: €4.9m).
- Avedo (Mercury Beteiligungs GmbH), 25% minority, Dialog Marketing: €0.46m (2017: €0.18m, five months).
- UAM Media Gruppe: €0.33m.
- InteractiveMedia: €0.05m (2017: −€0.85m).

**Why GAAP fell while adjusted rose:**
- a €7.8m IFRS 16 front-loading effect;
- exceptionals up from €15.1m to €28.9m;
- a €12.0m gain on the Vitalsana sale in 2017 GAAP.

Reported revenue grew 23.3%. Organic growth was only 7.6%.
- P41: Homm's test asks whether growth comes with rising contribution margins. Here it does not.

**Guidance against outcome (the filing's table is pre-IFRS 16 for both years):**
- Operational EBITDA margin was guided 'nahezu unverändert (2017: 25,5 %)' and came in at 23.2%, a 2.3pp miss.
- Operational EBITDA: €367.8m against €375m guided.
- Adjusted net income: €213.0m against €215m guided.
- FCF guidance was cut from €175m to €150m; the actual was €151.0m.

**Growth without leverage:**
- Revenue grew 23.3%, while pre-IFRS 16 Operational EBITDA grew only 12.6% (€326.7m to €367.8m).
- Gross margin before the new standards was 34.2% against 34.1%, so contribution did not rise.
- The OOH segment's pre-IFRS 16, at-equity margin fell from 26.8% to 24.6% (Factor 13).

Management still says every 2018 target was met. It attributes the OOH dilution to lower-margin acquisitions and says the core margin held, but it does not disclose that split.
- P42: **Guidance for 2019:** mid-single-digit organic revenue growth and mid-single-digit Operational EBITDA growth, with adjusted net income moving in line with Operational EBITDA. M&A is explicitly excluded.

**Share count:**
- +613,886 shares in 2018 (1.1%) and +275,486 in 2017 (0.5%).
- 1,467,620 options remain outstanding (354,700 from the 2013 programme, 1,112,920 from 2015), equal to 2.6% of 56,171,871 shares.

**Cycle:** the IfW expects German momentum to slow noticeably in 2020.

**Build of the three-year growth rate:**
- 2019: adjusted net income about +5%.
- 2020–21: about +4–5% organic.
- Plus about 1–2pp a year from bolt-on M&A at the 2018 pace (€71.6m).
- Less about 0.8pp a year of option dilution.
- Result: adjusted EPS CAGR 2019–21 of about 6% (range 4–8%).

**PEG at €61.80:**
- On the adjusted P/E of 18.1x (€61.80 / €3.42): 3.0 at 6% growth, 2.3 at 8%, 4.5 at 4%.
- On the GAAP continuing P/E of 32.7x: 5.4 at 6%.
- Adding the 2.1% dividend yield (PEGY): 2.2.
- A PEG of 1 would need 18% annual adjusted EPS growth.

**How speculative:** year 1 is low-to-moderate, because it is guided. Years 2–3 are speculative: unguided, late-cycle, dependent on M&A, and exposed to the pending ePrivacy rules.
- P4: **Growth in a weak year is shown.** In 2018 the German ad market grew +0.03% gross (Nielsen) and +2.0% net (Zenith), and the DAX fell 18.3%, yet the company grew 7.6% organically. Over ten years OOH's share of the German ad market has doubled to just under 7%, in a market the filing calls structurally non-growing.

**What cushions earnings:**
- National, regional and local budgets follow the domestic economy and are less volatile.
- Municipal concession rents are mostly revenue-linked.
- Much of the roughly €115m capex has no binding commitment and can be cut.

**What works against resilience:**
- Rents to private landlords are fixed.
- IFRS 16 lease liabilities stand at €1,055.3m.
- 8,034 of 12,514 employees work in labour-intensive Direct Media.
- International advertisers cut budgets at short notice.

The dossier contains no 2008–09 earnings, so EPS through a recession is untested.
- P5: **The earnings base is not depressed.** The effective tax rate on continuing EBT is 16.1% (€22.0m / €136.2m), against a 31.72% group statutory rate:
- Current tax is €35.4m.
- A €13.4m deferred tax credit offsets it; the filing partly ties this to releasing PPA-related deferred tax liabilities.
- The reconciliation shows −€24.9m from trade-tax add-backs and deductions.
- The filing traces the lower tax rate to a legal restructuring in 2015.

Adjusted net income is also taxed at only about 15.8% (€37.5m on €237.1m adjusted EBT). Factor 9 flagged a tax audit of this rate as an open risk.

2018 was also a late-cycle record year: the ninth year of German growth, with record employment.

One item works the other way. GAAP is depressed by the €7.8m IFRS 16 upfront effect and by €61.1m of PPA amortisation.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Q1 2019 quarterly statement (published 14 May 2019): organic growth, Operational EBITDA margin on the IFRS 16 basis, and adjusted EPS", "question": "B (UNAVAILABLE)
- {"data": "Adjusted and GAAP EPS from continuing operations for 2008–2017 on a consistent basis (annual reports 2009–2017), including the 2009 downturn year", "q (UNAVAILABLE)
- {"data": "Consensus adjusted EPS forecasts for 2019–2021 at 2019-05-28", "question": "Welche PEG-Ratio (mit Wachstum über 3 Jahre) weist das Unternehmen auf?",  (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's DCF reads UNAVAILABLE even though the filing reports in EUR, so I built my own from the filing. On pre-IFRS 16 FCF (151.0m reported, about 175-180m normalised for the tax prepayment), 5% growth for five years, 1% terminal growth and the company's own 6.5-7.5% post-tax rates, it gives EUR 39-58 per share (EUR 43-52 at 7%), below the EUR 61.80 price. The price is reached only if the filing's claim that OOH and online are structurally growing holds as 5% growth for ten years on the normalised base (EUR 61.4), or at about 2-2.8% perpetual growth, or at a WACC near 6.3%. There is therefore no margin of safety: the price discounts the bull case rather than a mispricing, and the valuation leg supports the short only modestly. On a consistent post-IFRS 11, pre-IFRS 16 basis, market EV is 11.5x Operational EBITDA of 362.6m, and equity value rests on intangibles (907.3m goodwill, negative tangible equity, the concession portfolio) that no transaction in the filing prices. Still open: peer multiples for a segment SOTP, the 2019 FCF and growth base from the Q1 statement, and the discount rate, since a CAPM-style rate near 3% from the 0.50 beta and the -0.04% Bund would reverse the verdict.

**Evidence it rests on**

- P43: The DCF base is a free cash flow of EUR 151.0m in 2018, before M&A and before IFRS 16. The reconciliation table builds it as operating cash flow of 259.1m, plus disposals of 7.4m, minus capex of 115.5m. That figure is after operating rents and after EUR 7.3m of interest paid. The headline FCF of EUR 306.4m is higher only because IFRS 16 moved the lease principal (161.4m in the cash-flow statement) into financing. The company's net debt of EUR 517.7m (leverage 1.43) leaves out EUR 1,055.3m of IFRS 16 lease liabilities, by covenant definition. Tax prepayments held 2018 FCF down: tax outflows rose by 32.0m because payments for 2017 and 2018 that had been expected in 2019/20 came early. Management therefore cut its original FCF forecast from EUR 175m to EUR 150m. The engine's market cap is EUR 3.47bn (EUR 61.80 x 56.17m shares). Against it, FCF yields 4.4% as reported (P/FCF 23.0x) and 5.0% on the normalised 175m.
- P44: This is my own DCF, built from the filing; the engine did not measure it. The engine reports its DCF as UNAVAILABLE because the statements are 'not in the price's currency', but the filing reports in EUR/TEUR, the same currency as the EUR 61.80 price.

Inputs:
- Unlevered FCF = FCF before M&A plus about 5.1m of after-tax interest.
- Growth of 5% a year for five years, matching the guidance that Operational EBITDA and FCF grow at a mid-single-digit rate.
- Terminal growth of 1%, the company's own impairment-test assumption.
- WACC of 7%, inside the company's own 6.5-7.3% post-tax CGU rates.
- EV-to-equity bridge of 683.6m: net debt 517.7m, put liabilities for minorities 75.4m, pensions 40.5m, and an assumed 50m for minorities not covered by puts (8.4m of 2018 profit went to minorities).

Results:
- Case A, guidance-anchored (FCF1 = 163m): EV 3,112m, equity 2,428m, EUR 43.2 per share.
- Case B, normalised for tax timing (FCF0 = 180m): EV 3,608m, equity 2,924m, EUR 52.1 per share.
- WACC sensitivity at 6.5% / 7.5%: Case A EUR 48.4 / 38.9; Case B EUR 58.0 / 47.0.
- Growth-duration sensitivity at 7% / 1%, with the 5% growth held for ten years before the fade: Case A EV 3,565m, EUR 51.3 per share; Case B EV 4,134m, EUR 61.4 per share.

Against the market:
- On the five-year convention, the EUR 3.47bn market cap is 19-43% above the 7% central cases, and 6.5% above the most optimistic WACC cell.
- Justifying EUR 61.80 on the five-year convention needs perpetual growth of about 2.0% (Case B) to 2.8% (Case A) at 7%, or a WACC of about 6.3% at 1% growth.
- At the 2018 year-end close of EUR 42.18 (market cap about EUR 2.37bn per the filing), the stock traded inside this DCF range. The 46.5% re-rating since then has used up that margin.
- P45: The company's own goodwill test uses post-tax discount rates of 6.5% (Germany), 7.1% (Digital OOH & Content), 7.3% (Transactions), 7.2% (Dialog Marketing), 8.2% (Poland) and 5.9% (BlowUP). Terminal growth is 1% (1.5% for Poland), and headroom is reported as sufficient in every CGU. FRED shows the German 10Y Bund at -0.04% (April 2019), and the engine measures an asset beta of 0.50. A plain CAPM rate on those two inputs, even with an assumed 6% equity premium, comes to only about 3%. Factor 7 found that this beta understates realised risk: the stock fell 31.1% in 2018 while the DAX fell 18.3%.
- P4: SOTP anchors from the company's own transactions.

Dialog Marketing:
- Avedo (2017): EUR 70.4m.
- Ranger (2017): EUR 45.0m.
- DV-COM: EUR 27.2m, for 33.9m of revenue over 10 months.
- D+S 360: EUR 16.9m, for 74.8m of revenue over 10 months (about 0.19x annualised sales).
- C2E: EUR 9.4m plus a 5.6m earn-out.
- Total: about EUR 174.5m, against 2018 Dialog Marketing revenue of EUR 262.5m (about 0.7x).

Turkish OOH: 90% was sold in October 2018, mainly for a EUR 13.0m vendor loan plus a contingent element, with the buyer taking over the bank debt. The unit contributed about 2% of revenue and EBITDA. The sale booked a EUR 114.8m loss, mostly recycled FX.

Segment Operational EBITDA, before IFRS 16 but after IFRS 11. This is the basis of the 517.7m net debt, with the JVs at equity:
- OOH Media: 163.1m (168.3m before IFRS 16 and IFRS 11, less the -5.2m IFRS 11 effect).
- Digital OOH & Content: 180.8m.
- Direct Media: 45.2m.
- Implied central costs: about -26.5m.
- Total group: 362.6m (543.4m less the 180.8m IFRS 16 effect). 517.7 / 362.6 = 1.43 reproduces the reported leverage ratio, which confirms the basis.

Market EV is about EUR 4.155bn (3.471bn + 683.6m bridge), 11.5x that EBITDA. Deducting the EUR 24.2m at-equity stakes, whose earnings (5.1m in 2018) sit outside the post-IFRS 11 EBITDA, gives 11.4x. The pre-IFRS 11 pairing (512.1m net debt with 367.8m EBITDA) gives about 11.3x.
- P5: Intangibles dominate the balance sheet. Goodwill is EUR 907.3m, 30.3% of EUR 2,996.3m total assets. Total intangibles are EUR 1,259.7m, which is EUR 590.7m more than group equity of EUR 669.0m, so tangible equity is negative. Right-of-use assets are EUR 1,041.0m, of which EUR 871.4m are advertising sites. The economic core is a portfolio of almost 300,000 marketable faces plus unrecognised customer relationships. The engine's market cap of EUR 3.47bn is 5.2x book. Adjusted EPS of EUR 3.42 adds back EUR 61.1m of PPA amortisation and EUR 28.9m of exceptionals, giving 18.1x. Reported EPS from continuing operations is EUR 1.89, giving 32.7x. The engine's peer median (US agencies) is 17.9x.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text
- ANNUAL_REPORT filed 2019-03-25, Item 1: Business
- Real Target-Price Resolver (UNAVAILABLE: SOTP/DCF/P-E-band/peer precedence) -- DERIVED_METRIC (computed by this engine, not quoted): The company's own goodwill test uses post-tax discount rates of 6.5% (Germany), 7.1% (Digital OOH & Content), 7.3% (Transactions), 7.2% (Dialog Marketing), 8.2% (Poland) and 5.9% (BlowUP). Terminal growth is 1% (1.5% for Poland), and headroom is reported as sufficient in every CGU. FRED shows the German 10Y Bund at -0.04% (April 2019), and the engine measures an asset beta of 0.50. A plain CAPM rate on those two inputs, even with an assumed 6% equity premium, comes to only about 3%. Factor 7 found that this beta understates realised risk: the stock fell 31.1% in 2018 while the DAX fell 18.3%.

**It lacked**

- {"data": "EV/EBITDA (pre-IFRS 16) at 2019-05-28 for listed OOH pure plays (e.g. JCDecaux, Clear Channel Outdoor) and listed contact-centre/BPO peers, with marke (MISSING)
- {"data": "Ströer Q1 2019 quarterly statement (published 14.05.2019): Free Cash-Flow before M&A including IFRS 16 lease repayments, cash taxes, organic growth an (MISSING)
- {"data": "Engine WACC for SAX at the date (cost of equity, levered beta, cost of debt)", "question": "Ist der implizierte Wert des Unternehmens höher oder niedr (UNAVAILABLE)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The only significant, dated catalyst is internal: the H1 2019 report on 8 August 2019, an appropriate 72 days out. It should be read through the company's own reported organic growth rate (trigger below 4%) and a group margin threshold of about 32.0%, which is the 32.6% H1 2018 base less roughly 0.6pp of dilution from consolidating about EUR 25m of carry-over revenue from DV-COM, D+S 360 and C2E. On earnings alone, a 2pp deviation is worth only about 2.4% of the EUR 3,466m market cap, so any large move must come from the multiple. Of the engine's candidates, the IFRS 16 leverage re-base (already applied in 2018) and the 30 September date fail against the filing. Brexit (31 Oct 2019) survives as a secondary external risk, reaching mainly through international advertisers in Germany and first visible in the 13.11.2019 Q3 statement, and the agency read-across survives as a weak budget signal; neither can be sized from the filing. The AGM, the CFO exit, the expiring authorised capital and the EUR 61.8m of current puts are minor; ePrivacy is a real but undated negative, and there is no ten-bagger or spawner case. Left open: the Q1 2019 figures, the AGM agenda, the CFO succession and any index-promotion timing; beyond the scheduled results there is no significant sign of an emerging catalyst.

**Evidence it rests on**

- P46: The only dated, price-relevant event in view is internal: the H1/Q2 2019 half-year report. The filing's own financial calendar dates it 08.08.2019, 72 days after the analysis date. It follows the Q1 statement of 14.05.2019, which is not in this dossier.

What the report tests is the full-year 2019 guidance: organic revenue growth 'im mittleren einstelligen Prozentbereich', with Operational EBITDA rising 'ebenfalls im mittleren einstelligen Prozentbereich'.

The H1 2018 base as reported, on the IFRS 16 and at-equity basis 2019 will also use:
- revenue EUR 725.9m (Q1 329.1m + Q2 396.8m);
- Operational EBITDA EUR 236.8m (107.6m + 129.2m);
- a 32.6% margin. The full-year 34.3% is higher because Q4 carries the season (Q4 Operational EBITDA EUR 179.4m).

The revenue guidance is organic, so it cannot be applied to reported H1 2018 revenue to get a reported H1 2019 level. Reported H1 2019 revenue will include acquisition carry-over that is not in the 2018 base. On a straight-line estimate:
- DV-COM and D+S 360 were consolidated from 27 Feb 2018 and contributed EUR 33.9m and EUR 74.8m over about ten months. January to February 2019 therefore adds roughly EUR 20m.
- C2E was consolidated from 13 June 2018 and contributed EUR 6.1m. 1 January to 12 June 2019 adds roughly EUR 5m.
- Reported revenue will also lose the revenue of disposals such as Ströer Mobile Performance (sold 25 Jan 2019). The filing does not quantify this.

The filing gives no organic base for H1. Applying 4-6% to H1 Operational EBITDA gives about EUR 246-251m. That figure is indicative only: the guidance is full-year, and the filing does not say whether the EBITDA guidance is organic or reported.

The filing also says sports events such as the 2018 World Cup rarely stimulate OOH and often weigh on it, so Q2 2018 is not a demanding comparison.
- P47: Testing the engine's candidate catalysts against the filing: two fail, and two survive only as weaker external signals than the engine states.

**(a) Date (fails).** The H1 report is dated 08.08.2019 in the company's own calendar, not 'by 30 September 2019'.

**(b) IFRS 16 re-base (fails).** IFRS 16 was applied from 1 January 2018, so EUR 1,055.3m of lease liabilities and EUR 1,041.0m of right-of-use assets are already on the 2018 balance sheet. The facility agreement and the Schuldschein documentation explicitly exclude IFRS 16 leases from net debt, so the 1.43x leverage ratio does not re-base in 2019. IFRS 15 was also adopted in 2018, with no material shift in revenue timing.

**(c) Brexit (survives as a secondary signal).** It has two channels:
- *Direct UK exposure.* The consolidated subsidiaries include BlowUP Media U.K. Ltd. and Statista Ltd., London. Their revenue is not disclosed. Total foreign revenue is EUR 139.6m (8.8%), which also covers Poland, the Benelux, Spain, France, Norway and the US.
- *Macro channel into the German core.* The risk report names Brexit, together with global trade disputes and euro-area financial crises, as a source of slightly elevated macro uncertainty in Germany. The filing says international advertisers move their ad investment with world-economy swings.
- The board nevertheless sees 'keine Anzeichen für materiellen Einfluss' from Brexit. The filing does not split revenue between international and domestic advertisers.

**(d) Agency read-across (survives as a weak signal).** Agencies are a real channel:
- National customers are served together with media and creative agency networks.
- The filing names lower orders from major advertisers or agencies as a marketing risk.
- But the company is a media owner and marketer, not an agency holding like WPP or Publicis. Its revenue mix is OOH from its own concessions (EUR 663.7m); Digital OOH & Content (EUR 567.0m), which combines owned sites with exclusive marketing mandates for more than 1,000 third-party websites; Dialog Marketing services (EUR 262.5m); and Transactional e-commerce (EUR 115.2m).
- P48: Three smaller internal events fall before the H1 report.

**CFO exit.** Dr. Bernd Metzner leaves at the end of Q2 2019 at his own request. His appointment ran to June 2019, and the filing names no successor.

**Authorised capital.** Genehmigtes Kapital 2014 covers 12,525,780 shares, 22.3% of the 56,171,871 outstanding. It expires on 17 June 2019, two days before the AGM on 19.06.2019. The takeover-law disclosures list issuance authorisations but no buyback authorisation.

**Minority put options.** Liabilities to buy out minority holders total EUR 75.4m, of which EUR 61.8m is current (prior year EUR 6.2m). They sit outside the EUR 517.7m net debt.

The founders hold 21.35% and 21.46% of the shares.
- P4: The most specific regulatory catalyst the filing names is the EU ePrivacy Regulation. Two statements in the filing pull in different directions:
- The management report expects considerable changes in the coming year from the new EU ePrivacy rules, and says the rules on cookies and similar technologies are not yet final.
- The risk report expects no effects on the business situation in the forecast year.

Exposure: Display revenue of EUR 297.2m is 52.4% of Digital OOH & Content's EUR 567.0m and 18.5% of the EUR 1,608.4m total of segment revenues.

On a ban on tobacco advertising, management does not expect enactment within the forecast period.
- P5: **Ten-bagger arithmetic.** A tenfold move needs a EUR 34.7bn market cap: 21.9x 2018 revenue of EUR 1,582.5m, against 2.19x today.

**Revenue by geography and segment.**
- Domestic revenue was EUR 1,442.9m (91.2%) across all three segments. That includes Direct Media's dialog and e-commerce revenue (EUR 377.7m segment revenue), which is not German ad-market revenue.
- The ad-market-exposed segments are OOH Media (EUR 663.7m, which includes Poland and BlowUP) and Digital OOH & Content (EUR 567.0m).

**Growth rates the filing gives.**
- The filing calls the total German ad market structurally no longer growing, but names OOH and online as the only structurally growing segments.
- Forecasts it cites: OOH 4.6% CAGR to 2022 (PwC) and 2.6% for 2019 (Zenith); online +7.0% (Zenith) and +6.5% (PwC) for 2019; mobile online 18.5% CAGR to 2022; contact-center/CRM 8.5% CAGR.
- The company's own 2019 guidance is mid-single-digit.

**Spawner candidates.** Statista (81.3% owned), t-online and the Dialog group exist, but the filing discloses no separation plan. Statista's revenue sits inside Digital Marketing Services (EUR 139.4m) together with RegioHelden.

**Ownership and coverage.**
- 12 of 16 covering analysts rate the stock buy and 4 hold (as of 09.01.2019).
- The stock has been in the SDAX since 24 September 2018.
- Free float is 45.77%, about EUR 1.59bn.
- Engine-measured institutional ownership reads UNAVAILABLE.

**Price.** EUR 61.80 is 46.5% above the 2018 close of EUR 42.18 and 3.2% below the 52-week high of EUR 63.85.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Item 1: Business
- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Q1 2019 Quartalsmitteilung (published 14.05.2019): organic growth by segment, Operational EBITDA and margin on the IFRS 16 basis, Display revenue, acq (MISSING)
- {"data": "Invitation and agenda for the AGM of 19.06.2019: dividend proposal, any new authorised capital to replace Genehmigtes Kapital 2014, any buyback author (MISSING)
- {"data": "Deutsche Börse index ranking lists (free-float market cap and order-book turnover ranks) for May-August 2019 and the next regular MDAX/SDAX review dat (MISSING)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the Buffett test, I would not buy the whole company at EUR 61.80 and lock it up for ten years. I would at about EUR 42-45. The OOH concession business is understandable and is the largest player in a medium that doubled its ad-market share over a decade, though the company's own share is undisclosed and its segment margin fell, with management attributing that to acquisitions. Buying the whole company also means taking on a CPO-priced, labour-cost Dialog roll-up, platform-exposed display and a founder-controlled KGaA whose related-party flows are asserted, not shown, to be at market terms. The price needs a bull case to hold: ten years of 5% growth, 2-2.8% perpetual growth or a WACC near 6.3%. With a 4.35% owner FCF yield and a DCF range of EUR 39-58, there is no margin of safety, and the company is neither a blue chip nor a bargain. The business is real, cash-generative and earns a moderate spread over its cost of capital, so a whole-company short is not justified either. The short is a small valuation trade, stopped above EUR 66.40 and covered toward EUR 42-45. Still open: the concession renewal schedule, the company's own OOH share, a through-cycle FCF and margin history (the engine measured neither durability nor predictability), and the Q1 2019 figures.

**Evidence it rests on**

- P49: The part of the company a ten-year owner can understand and would want is the German out-of-home (OOH) concession business. It has almost 300,000 marketable advertising sites in Europe, mostly in Germany, and the filing calls the company by far the largest digital OOH provider in Germany. The filing's ten-year figure describes the medium, not the company: OOH as an advertising medium doubled its share of a structurally non-growing German ad market to just under 7%. The company does not disclose its own share of German OOH, and Factor 13 left that open. On the IFRS 16 basis, OOH Media earned EUR 309.9m of Operational EBITDA (46.7%). On the like-for-like pre-IFRS 16, at-equity basis it earned EUR 163.1m on EUR 663.7m of revenue (24.6%), against 26.8% in 2017 (Factor 13). Management says the core OOH business held or slightly raised its margins, and puts the segment decline down to lower-margin recent acquisitions. UAM and the bolt-ons sit in 'Sonstige', which grew EUR 47.6m. The filing does not split the margin between core and acquired business. Factor 13 found the moat is tied to contracts: each city takes a revenue-linked share and re-tenders the concession when it expires. The company gave up the Istanbul city contract in 2017 and sold the Turkish business in 2018 at a EUR 114.8m loss on sale.
- P50: Buying the whole company also means buying businesses with different economics.
- Direct Media: EUR 377.7m of revenue at a 12.0% pre-IFRS 16 Operational EBITDA margin (45.2/377.7). That margin blends Dialog Marketing and Transactional, and the filing gives no split. The segment employs 8,034 of the group's 12,514 staff (64.2%). Dialog Marketing (EUR 262.5m) sells mostly to large national customers. Avedo prices mainly on a cost-per-order (CPO) basis and Ranger's field sales are performance-driven, so the price is set per result while staff are the main cost. Transactional e-commerce (EUR 115.2m) includes AsamBeauty, where a minority partner holds 49%.
- Display: EUR 297.2m, exposed to the platforms and to the pending ePrivacy rules.
- Against a 'nearly unchanged' target, the group's pre-IFRS 16 Operational EBITDA margin fell from 25.5% to 23.2%. Both figures come from the filing's own forecast table and are on the same basis.
- Recent strategy has involved repeated exits: Turkey (discontinued result EUR -120.0m), Vitalsana, Bodychange, t-online shop and stylefruits.
- Adjusted net income of EUR 199.6m is 75% above GAAP continuing net income of EUR 114.2m (Factor 11).
- P51: The engine resolves no valuation, so it measures no margin of safety. Working from the filing's figures instead:
- At EUR 61.80 (market cap EUR 3.47bn), owner free cash flow after lease payments is EUR 151.0m before IFRS 16. That is a 4.35% yield, or about 5.0% on the EUR 175m originally guided before taxes were paid early.
- Factor 15's DCF uses the company's own 6.5-7.5% discount rates, 1% terminal growth and 5% growth for five years. It gives EUR 39-58 per share. It reaches the price only if one of three bull-case assumptions holds: 5% growth for ten years on the tax-normalised base (EUR 61.4); perpetual growth of about 2.0-2.8% instead of the company's 1%; or a WACC near 6.3%, below the 6.5% the company applies to its core German OOH CGU.
- GAAP continuing P/E is 32.7x, against 18.1x adjusted. PEG is about 3 (Factor 14).
- At the 2018 year-end close the market cap was about EUR 2.37bn, a 6.4% yield on the same EUR 151.0m. The 46.5% re-rating since then has used up that cushion.
- P4: Ownership and control:
- The company is a KGaA. The general partner, Ströer Management SE, holds no capital but runs the business.
- The founders own 42.81%: Udo Müller 21.35% and Dirk Ströer, vice-chair of the supervisory board, 21.46%. Deutsche Telekom holds 11.42% and is represented on the supervisory board through a managing director of Deutsche Telekom Capital Partners. Free float is 45.77%.
- Companies in which Dirk Ströer holds stakes charged the group TEUR 30,688 in 2018 (2017: TEUR 29,808). The charges relate mainly to marketing advertising media, granting advertising rights and renting buildings. The group earned TEUR 6,985 from those companies (2017: TEUR 6,814).
- The group's related-party income from Telekom rose to TEUR 76,921 from TEUR 18,699. Services it received from Telekom were TEUR 7,691.
- The filing states that all related-party transactions were carried out on market terms, as usual with third parties.
- The CFO leaves at the end of Q2 2019 and no successor is named.
- P5: The engine's Altman Z reads UNAVAILABLE. From the filing:
- Covenant net debt is EUR 517.7m, a 1.43x leverage ratio. It excludes EUR 1,055.3m of IFRS 16 lease liabilities. For consistency the ratio also uses pre-IFRS 16 Operational EBITDA (EUR 362.6m on the at-equity basis), in which rents are an operating cost.
- Lease payments in 2018 were EUR 161.4m of principal and EUR 23.4m of interest. Rents to private landlords are generally fixed. Municipal rents are mostly revenue-linked.
- Free financing headroom is EUR 624.0m, with the facility committed to December 2023. Pre-IFRS 16 interest cover is about 17x (Factor 12).
- Goodwill of EUR 907.3m exceeds equity of EUR 669.0m. Intangibles of EUR 1,259.7m make tangible equity negative.
- The dividend paid in 2018 was EUR 1.30 a share (EUR 72.5m), a 2.1% yield at EUR 61.80, and FCF covered it.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Expiry and re-tender schedule of the largest German municipal, Deutsche Bahn and transit advertising-concession contracts, with renewal revenue-share  (MISSING)
- {"data": "Ten-year series (2009-2018, including the 2009 downturn) of FCF before M&A, Operational EBITDA margin and ROCE on a consistent basis from the annual r (UNAVAILABLE)
- {"data": "Q1 2019 quarterly statement (14.05.2019): organic growth, Operational EBITDA margin by segment, FCF including IFRS 16 lease principal", "question": "I (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: PASSED

**Conclusion**

No measured comparable can hedge this short. No peer and no sector ETF reaches 0.6. The best is EXV2.DE at +0.28, a telecoms fund that would remove only 7.8% of variance, and none of 50 cross-sector names qualifies. The short is therefore a stock-specific valuation bet, with risk controlled by size (about one day's Xetra volume, roughly EUR 5.6m) and the hard EUR 66.40 stop, plus about EUR 1.30-1.48 a share of dividend carry over the 19 June AGM. The hedge search was broad but missed the candidates that matter: the stock's own index (SDAX/DAX) and European OOH peers were never tested, and the 0.50 beta against a 1.56x realised 2018 down-move leaves any index hedge ratio unknown. Option IV, borrow fee and short float are UNAVAILABLE, so the cost of a call hedge and the squeeze risk, raised by the 54% founder/Telekom block, cannot be priced, and correlation with an actual book cannot be judged without one.

**Evidence it rests on**

- P52: The engine compared SAX's price moves over the 252 trading days to 2019-05-28 with its measured peers and its sector ETF. None reached the 0.6 correlation threshold:
- Peers: ZD +0.21, CRTO +0.16, OMC +0.14, STGW +0.08, TTD +0.08, NCMI +0.07, TSQ +0.00.
- EXV2.DE: +0.28. Factors 1 and 4 identified this ETF as a telecoms fund, not an advertising proxy.
- A search of 50 names in 10 other sectors also found nothing at or above 0.6.
On the filing's own split, 8.8% of 2018 revenue came from abroad (10.9% in 2017), so about 91% was German.
- P53: The stock has been in the SDAX since 24 September 2018. In calendar 2018:
- The SDAX fell 20.0%, the DAX 18.3% and the DAXsector All Media 23.7%.
- The stock fell from EUR 61.25 to EUR 42.18, a 31.1% drop.
- From the EUR 66.40 all-time high (21 Feb 2018) to the EUR 41.60 low, it fell 37.3%.
The engine's beta is 0.50. Its hedge search did not test the SDAX or the DAX; it tested only EXV2.DE. Since year-end the stock has risen 46.5% to EUR 61.80.
- P54: Average daily Xetra volume in 2018 was a little over 91,000 shares. At EUR 61.80 that is about EUR 5.6m a day.

Ownership:
- Udo Müller holds 21.35%, Dirk Ströer 21.46% and Deutsche Telekom 11.42%, together 54.23%.
- The filing puts free float at about 46% (45.77% in its chart, about 25.7m of 56,171,871 shares).
- That free float includes Allianz Global Investors at 6.05% and Credit Suisse at 3.47%.

Short float, borrow fee and options implied volatility all read UNAVAILABLE. Sell-side ratings at 9 Jan 2019 were 12 Buy, 4 Hold and no Sell.
- P4: Options implied volatility reads UNAVAILABLE, and the filing does not mention listed options on the stock.

The filing marks Credit Suisse's 3.47% stake as notified under § 25 Abs. 1 WpHG. Allianz GI's 6.05% is notified under § 41 Abs. 4f. In the WpHG numbering in force before 2018, § 25 covered holdings of instruments rather than directly held shares. The filing does not say what those instruments are.

The next scheduled events are:
- the AGM on 19 June 2019;
- the CFO's departure at the end of Q2 2019, with no successor named;
- the H1 report on 8 August 2019.
- P5: The company paid a dividend of TEUR 72,545 (EUR 1.30 a share) in 2018. That is a 2.1% yield at EUR 61.80.

Policy: a percentage of adjusted net income within a band.
- The 2018 payout equals about 39% of the restated 2017 adjusted net income of EUR 185.7m (pre-IFRS 16 basis). The original 2017 base may have differed.
- Applying that ratio to 2018's EUR 213.0m gives about EUR 83m, or roughly EUR 1.48 a share. This is an estimate, not a filed proposal.
- The 2019 dividend proposal is not in the dossier.

The AGM falls on 19 June 2019, about three weeks after the analysis date.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "252-day daily return correlation and beta of SAX against the SDAX, the DAX and a European OOH comparable (JCDecaux, Euronext Paris) to 2019-05-28, plu (MISSING)
- {"data": "Eurex listed-option chain and implied volatility for the stock at 2019-05-28, with securities-lending borrow fee, utilisation and short float (e.g. IH (UNAVAILABLE)
- {"data": "The portfolio's current holdings and their daily return series, to compute the short's correlation with the existing book", "question": "Korreliert di (MISSING)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Founder and co-CEO Udo Müller holds 21.35% (about EUR 0.74bn) and deputy supervisory-board chair Dirk Ströer holds 21.46%. The ownership incentive Homm looks for is therefore real at the top, but among managers it rests on Müller alone. Whether insiders bought or sold cannot be determined: the BaFin register and Form 4 both read UNAVAILABLE, and the filing shows only deep-in-the-money exercises of options into 613,886 new shares. The accounts are clean under audit (unqualified EY opinion; prior-year restatements only for IFRS 3 finalisations, the IFRS 5 Turkey discontinuation and segment changes, none for error), but presentation is selective. The report declares 2018 'allesamt erreicht' despite missing guidance on EBITDA (EUR 367.8m vs EUR 375m), on margin (23.2% vs 25.5%) and on adjusted income. Headline growth is fairly stated against IFRS 16-restated prior years, but the EUR 306m free-cash-flow 'record' is an IFRS 16 level that excludes lease principal, and adjusted net income sits 75% above reported. Pay hurdles set at GDP growth and the cost of capital are valued at their caps. The EUR 30.7m related-party flow to an audit-committee member, the unclear external review of the non-financial statement and the CFO's exit add governance doubt. Employee culture could not be judged because no Kununu or Glassdoor data were available.

**Evidence it rests on**

- P55: Ownership: two anchor shareholders hold 42.81% of the 56,171,871 shares. Co-CEO Udo Müller, whom the filing names as the founder, holds 21.35%. Dirk Ströer holds 21.46%, including shares attributed to him under WpHG. He is deputy chair of the supervisory board, not a manager. Deutsche Telekom holds 11.42% and about 46% is free float. At EUR 61.80, Müller's roughly 11.99m shares are worth about EUR 741m. That is about 208x his 2018 granted pay of EUR 3.57m, and his dividend at EUR 1.30 a share comes to about EUR 15.6m. Co-CEO Schmalzl holds about 0.05%: some 28k shares worth about EUR 1.7m, roughly one year of his EUR 1.88m pay. No holding is disclosed for CFO Metzner. Flows: the BaFin register for the 12 months to 28 May 2019 reads UNAVAILABLE, Form 4 coverage reads UNAVAILABLE, and the filing reports no directors' dealings. The only flow it shows is option exercises under the 2013 programme. These created 613,886 new shares in 2018 (2017: 275,486), exercised at a weighted EUR 7.14 when the share price averaged EUR 53.07. The Vorstand received 1,954,700 of that programme's 2,274,700 options. Another 572,781 options lapsed in 2018, and the filing gives no reason.
- P56: The long-term incentive (LTI) hurdles are low. The revenue LTI compares 3-year organic growth with ad-market growth, measured by GDP. The ROCE LTI compares ROCE on adjusted EBIT with the cost of capital. In 2018 the company delivered 7.6% organic growth and 19.3% ROCE. The hurdles on the same bases were German GDP growth of 1.5% and impairment-test discount rates of 5.9-8.2% after tax, about 8.6-12.0% grossed up for the 31.72% tax rate. In the granted-pay table, the values 'nach Wahrscheinlichkeitsszenario' equal the caps (Müller 3x, Schmalzl 2x): ROCE LTI EUR 860,200 against EUR 343k at 100% target, and revenue LTI EUR 961,400 against EUR 384k. The short-term incentive (STI) is tied to operating cash flow, which IFRS 16 lifted mechanically from EUR 259.1m to EUR 419.0m in 2018. The filing does not say whether the STI target was rebased. The short-term expense (EUR 3.686m less EUR 2.896m of fixed pay and benefits) equals the EUR 0.79m target, so there is no sign the reclassification paid out. The stated 'Gesamtvergütung' of EUR 5.98m leaves out the 199,460 options granted at EUR 9.43 each, about EUR 1.88m. The IFRS expense for the Vorstand is EUR 7.76m. Option grants are not broken down by person, and there is no table of actual payouts (Zufluss).
- P57: On the basis the company uses for its own comparison (before IFRS 16 and before the IFRS 11 change), 2018 missed three guided figures:
- Operational EBITDA was EUR 367.8m against guidance of 'Anstieg auf 375 Millionen Euro', a 1.9% miss.
- The Operational EBITDA margin was 23.2% against 'Nahezu unverändert (2017: 25,5 %)', down 2.3pp.
- Adjusted net income was EUR 213.0m against EUR 215m.
Free cash flow before M&A (EUR 151.0m) met guidance only because guidance was cut during the year from EUR 175m to EUR 150m. The report still declares every target achieved. The shareholder letter says the 34.3% margin stayed 'auf dem hohen Niveau der Vorjahre', although the front page's restated prior year is 37.0%, a fall of 2.7pp. The letter's growth claims are made against IFRS 16-restated prior years and are like-for-like:
- Operational EBITDA rose from EUR 475.4m to EUR 543.4m (+14.3%), against +12.6% (EUR 326.7m to EUR 367.8m) before IFRS 16.
- Free cash flow before M&A rose from EUR 285.7m to EUR 306.4m (+7.2%), against +3.8% (EUR 145.5m to EUR 151.0m) before IFRS 16.
IFRS 16 drives the levels, not the growth rates. It adds EUR 180.8m to 2018 Operational EBITDA, and it moves EUR 159.9m of lease principal out of operating cash flow. The letter calls the EUR 306m a 'neuer Höchstwert' without saying that lease principal is left out of it.
- P4: Adjusted net income of EUR 199.6m is 74.8% above reported net income from continuing operations of EUR 114.2m. Reported group net income was EUR -5.8m after the EUR -120.0m Turkey result. Adjusted EPS is EUR 3.42, against reported EPS of EUR 1.89 for continuing operations and EUR -0.25 for the group. The bridge adds back EUR 61.1m of amortisation from purchase-price allocations and EUR 28.9m of exceptionals. The 2017 exceptionals were EUR 15.1m, after netting off a EUR 12.0m disposal gain. Reorganisation costs were EUR 15.6m (2017: EUR 18.7m), and management itself puts them at roughly the prior-year level as part of its growth strategy. 'Sonstige Bereinigungseffekte' rose from EUR 1.1m to EUR 12.5m, described only in generic terms (possible litigation, currency effects). Earn-out releases recur: EUR 6.7m (2017: EUR 5.3m).
- P5: Related party: Dirk Ströer (21.46%) sits on the audit committee and on the supervisory board of the general-partner SE, and the supervisory board itself classes him as not independent. Companies in which he holds stakes billed the group EUR 30.7m in 2018 (2017: EUR 29.8m) for advertising rights and building rents, against EUR 7.0m of income. Payables to them rose from EUR 1.6m to EUR 9.7m, about 5.9x.

Auditor: EY has audited the group continuously since 2002 (17 years). Non-audit fees were EUR 0.39m against EUR 0.83m of audit fees (47%), under a framework contract for non-audit services approved in December 2018.

Non-financial statement: the supervisory board report says two things. At the 13 December 2018 meeting the board approved EY's mandate for a limited-assurance ISAE 3000 review of the non-financial statement. The same report says the board decided to meet its own review duty for the FY2018 non-financial statement itself rather than commission a third party. The filing does not say which year the EY mandate covers.

Restatements: the audit opinion is unqualified. The 2017 comparatives were restated retrospectively for IFRS 3 purchase-price finalisations and for the Turkish OOH business as a discontinued operation under IFRS 5, and the segment figures were restated for the new segmentation and IFRS 11. None is disclosed as a restatement for error.

CFO: Metzner leaves at the end of Q2 2019 at his own request. His 2018 pay was fixed only, and the two pay tables disagree on it: EUR 532,000 against EUR 531,000, and an STI of 0 against a maximum of EUR 160,000.

Pay arithmetic: the share-price LTI of EUR 283k is said to equal 4,588 virtual options at EUR 40.32 each, which works out to about EUR 185k.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "BaFin directors' dealings notifications (MAR Art. 19) for Udo Müller, Dirk Ströer, Christian Schmalzl and Dr. Bernd Metzner, June 2018 to May 2019, in (UNAVAILABLE)
- {"data": "Kununu and Glassdoor employer ratings and review counts, 2016-2019, for the group and for the acquired call-centre units (Avedo, DV-COM, D+S 360), the (MISSING)
- {"data": "Entsprechenserklärung gemäß § 161 AktG of 13 December 2018; the 2018 Vorstand actual-payout (Zufluss) table with the STI operating-cash-flow target an (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Group margins fell in 2018 on every comparable basis the filing gives. Operational EBITDA went from 37.0% to 34.3% post-IFRS 11/16 and from 25.5% to 23.2% on the company's pre-IFRS 16 basis; IFRS EBIT went from 11.2% to 10.1% pre-IFRS 16. On the segment-sum basis, about 267 of 303bp is revenue weight shifting toward the Direct Media segment (14.6% margin, Dialog Marketing plus Transactional), while the OOH add-on dilution (-133bp inside OOH) is mostly offset by margin gains in Direct Media and Digital OOH & Content; with gross margin flat, this is a portfolio effect, not a price squeeze. My judgment: the reported group margin sits on a structurally lower plateau, not at a trough, while the core OOH margin is more likely near a high with downside operating leverage. It has held in Germany's ninth year of growth and carries about 147m of fixed lease cost (all leases, mostly sites) against 168m of pre-IFRS 16 EBITDA. Squeeze power lies with the platforms and publishers in Display and with large national clients such as Telekom in Dialog, while the company holds pricing power in DOOH; the 2019 guidance, set in growth ranges on mixed bases, neither caps nor commits a margin path. Four things stay open: the peer comparison (no competitor margins measured), dating the cycle (no multi-year margin history), a Dialog-only margin, and the Q1 2019 segment figures.

**Evidence it rests on**

- P58: The engine reads the consolidated operating margin as UNAVAILABLE. The filing gives the inputs, so the margins below are computed from it on IFRS. Operational EBITDA margin after IFRS 11/16, with 2017 restated by the company on the same basis, was 34.3% (543.4m on 1,582.5m), down from 37.0% (475.4m on 1,283.0m). That is a fall of about 271bp. Before IFRS 16, the IFRS EBIT margin was 10.1% (159.9m on 1,582.5m) against 11.2% (143.7m on 1,283.0m). Gross margin before the new standards was flat: 34.2% (541.1m on 1,582.6m) against 34.1% (437.4m on 1,283.0m). Direct Media holds both Dialog Marketing and Transactional. Its share of total segment revenue rose from 14.5% (190.1m of 1,308.2m) to 23.5% (377.7m of 1,608.4m). Dialog Marketing grew from 51.0m to 262.5m, mainly through acquisitions, while Transactional fell from 139.1m to 115.2m. Segment margins moved as follows: OOH 49.9% to 46.7%, Digital OOH & Content 33.9% to 34.2%, Direct Media 11.0% to 14.6%. The filing gives no margin for Dialog Marketing alone. On a segment-sum basis, before central costs and consolidation, the margin fell from 37.8% (494.3m on 1,308.2m) to 34.8% (559.1m on 1,608.4m), about 303bp. Holding 2017 segment margins on the 2018 mix gives 35.1%. That splits the 303bp into two parts. About 267bp is the shift of revenue weight away from OOH and Digital OOH & Content toward Direct Media. About 36bp is the net change within segments, each weighted by its 2018 revenue share: OOH -133bp, Direct Media +87bp, Digital OOH & Content +11bp. The group decline (about 271bp) is smaller than the segment-sum decline mainly because implied central costs fell from about 18.9m to 15.7m.
- P59: OOH Media revenue rose 73.7m (+12.5%) to 663.7m, while Operational EBITDA rose only 15.4m to 309.9m. That is an incremental margin of 20.9%, against the segment's 49.9% in 2017, both after IFRS 11/16. Of the revenue gain, the 'Sonstige' product group contributed +47.6m (+53.6%): the UAM ambient business, full-service production of advertising materials and Roadside Screens. Großformate grew +6.9%, Street Furniture +4.0% and Transport 0.0%. The segment's IFRS 16 effect, meaning the non-variable lease payments moved out of EBITDA, was 146.8m. It covers all of the segment's leases, including offices and vehicles, not site rent alone. Group-wide, advertising-site rights are 871.4m of the 1,041.0m right-of-use book value (84%), but the filing does not split the segment's effect. Pre-IFRS 16 Operational EBITDA was 168.3m, so the segment's fixed lease cost equals about 87% of it and 22.1% of segment revenue. Group-wide variable lease expense outside IFRS 16 was 93.0m, and the filing does not say how much of it is OOH. The filing notes Germany has grown for nine consecutive years.
- P60: Digital OOH & Content is the only media segment whose margin expanded: from 33.9% to 34.2%. Operational EBITDA rose 14.8m on 38.9m of revenue growth, an incremental margin of 38.0%. Display grew +6.8% to 297.2m, Video +9.0% to 130.3m and Digital Marketing Services +7.1% to 139.4m. Direct Media's margin rose more (11.0% to 14.6%), but its composition changed at the same time (see P4), so that rise is not like-for-like expansion. Digital revenue is booked gross: publisher payouts are a cost, not a revenue deduction. The filing describes Google, Amazon and Facebook as controlling prices on the online marketplaces and names rising discounts as a margin risk. The Bauer and Motor-Presse mandates were extended in 2018, and the company calls itself by far the largest digital OOH provider in Germany.
- P4: Direct Media holds both Dialog Marketing and Transactional. Its margin rose from 11.0% to 14.6% post-IFRS 16 and from 9.9% to 12.0% pre-IFRS 16, with an incremental margin of 18.3% (34.4m on 187.6m). The segment's composition changed. Dialog Marketing rose from 51.0m to 262.5m, mainly through acquisitions. Transactional fell from 139.1m to 115.2m after the Vitalsana sale and the exit from t-online shop and stylefruits. The filing gives no separate margin for either product group. The 2018 acquisitions contributed 124.0m of revenue and 1.9m of profit after tax since consolidation, after purchase-price amortisation:
- DV-COM: 33.9m revenue, 1.4m profit after tax
- D+S 360: 74.8m revenue, -0.3m
- C2E: 6.1m revenue, 0.7m
Personnel expense rose to 27.3% of group revenue from 20.3%, as Factor 8 found. Personnel within cost of sales was 194.2m against 70.7m. Revenue from Deutsche Telekom AG, an 11.42% shareholder, rose from TEUR 18,699 to TEUR 76,921, equal to 4.9% of group revenue. The filing does not allocate it to a segment. Had all companies acquired in 2018 been consolidated from 1 January, revenue would have been 1,617.5m against the reported 1,582.5m. Continuing profit after tax would have been 112.9m against 114.2m. That gap covers both the Dialog-side acquisitions (DV-COM, D+S 360, C2E, optimise-it) and the OOH acquisitions (Lunenburg, P.O.S. MEDIA, FA Business Solutions, SuperM&N, BIG Poster). The filing gives no margin for it.
- P5: Both the 2018 forecast and the actuals below are the company's own pre-IFRS 16 figures. For 2018, management guided the Operational EBITDA margin 'nahezu unverändert (2017: 25,5 %)'. It came in at 23.2%, 230bp lower. Operational EBITDA was guided up to 375m and came in at 367.8m. Management nevertheless judges every 2018 target as reached. The 2019 guidance names no margin and is set in ranges on different bases:
- organic revenue up by a mid-single-digit percentage
- total Operational EBITDA, measured against the 2018 actual, also up by a mid-single-digit percentage
- direct costs up by a single-digit percentage with volume
- overhead growth below organic revenue growth
The filing does not state whether the EBITDA guidance is pre- or post-IFRS 16. On the post-IFRS 16 quarterly table, the H1 2018 group margin was 32.6% (236.8m on 725.9m) and H2 was 35.8% (306.5m on 856.6m).

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Ströer Quartalsmitteilung Q1 2019 (published 14.05.2019): segment revenue and Operational EBITDA for OOH Media, Digital OOH & Content and Direct Media (MISSING)
- {"data": "FY2018 consolidated EBITDA and EBIT margins of European OOH competitors (JCDecaux SA, Clear Channel Outdoor/Clear Channel International), on a pre-IFR (UNAVAILABLE)
- {"data": "Group and OOH segment Operational EBITDA margin history 2010–2017 on a pre-IFRS 16 basis, plus a separate Dialog Marketing vs Transactional margin spl (UNAVAILABLE)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

No target, stop or CRV was measured, so this answer is my own calculation from earlier steps. With the stop on a close above EUR 66.40 (risk EUR 4.60), the short reaches 3.4:1 to the EUR 45 cover net of the dividend and 4.0:1 to the EUR 42.18 year-end close, but only 2.8:1 to the EUR 47.65 DCF midpoint and 1.8:1 to the tax-normalised EUR 52.1. Homm's 3:1 therefore holds only for targets at or below about EUR 46.6. Reaching that needs either 2019 cash flow tracking guidance rather than the normalised level, or a widening of the equity risk premium that a VIX of 17.5 and falling Bund yields do not show. The ratio survives less than 1% of slippage through the stop, and buying a call to cap that gap brings it down to about 3:1. Risk-adjusted, the setup is borderline at a EUR 61.80 entry and reaches ~4:1 only when sold into strength near EUR 63. The portfolio-distribution question cannot be answered, because this analysis has no book.

**Evidence it rests on**

- P61: The engine measured no target, stop or CRV for this stock, so the figures in this step are my own calculation from earlier steps, not measurements. The stop Factors 7, 17 and 18 set is a close above the EUR 66.40 all-time high of 21 Feb 2018. Against the EUR 61.80 price that is a risk of EUR 4.60 (+7.4%). It sits just above the measured 52-week high of EUR 63.85, which is only 3.3% above the price. Factor 17's independent check found that the valuation argument offered for EUR 65-66.40 does not hold, because the company's 6.5% WACC is crossed near EUR 58. The stop is therefore a price level, not a valuation boundary. On Factor 15's grid, EUR 66.40 lies above every DCF value it computed, including Case B at a 6.0% WACC (EUR 65.1). The realised swings around this band are large: -37.3% (66.40 to 41.60) in 2018, then +46.5% (42.18 to 61.80) in five months.
- P62: Reward targets from earlier steps:
- Factor 17's cover zone of EUR 42-45, anchored on the 2018 year-end close of EUR 42.18 (market cap about EUR 2.37bn).
- Factor 15's DCF: EUR 43.2 (Case A, guidance-anchored FCF, 7% WACC) and EUR 52.1 (Case B, tax-normalised FCF, 7%). Midpoint EUR 47.65.

The short pays the dividend when held over the 19 June 2019 AGM: EUR 1.30 paid in 2018, an estimated EUR 1.48 per Factor 18.

Ratios against the EUR 4.60 risk, net of EUR 1.30:
- to 42.18: 18.32 / 4.60 = 3.98:1
- to 45.00: 15.50 / 4.60 = 3.37:1 (3.33:1 with a EUR 1.48 dividend; 3.65:1 gross). This matches Factor 18's ~3.4:1.
- to 47.65: 12.85 / 4.60 = 2.79:1
- to 52.10: 8.40 / 4.60 = 1.83:1

The target needed for exactly 3:1 is EUR 46.70 (EUR 46.52 with the 1.48 dividend).

A peer multiple cannot anchor the reward. The trailing peer median of 17.9x gives about EUR 33.8 on GAAP continuing EPS of EUR 1.89, but about EUR 61.2 on adjusted EPS of EUR 3.42. That spans everything from twice the reward to none.
- P63: The German 10Y Bund yield fell from 0.66% (Feb 2018, the month of the EUR 66.40 high) to 0.19% (Dec 2018) and to -0.04% (Apr 2019) (FRED IRLTLT01DEM156N, read by Factor 15). The ECB deposit rate is -0.40% and the VIX is 17.5. The board guides Operational EBITDA up by a mid-single-digit percentage for 2019, with FCF moving in line. Interpolating Factor 15's grid, the EUR 46.6 break-even target requires one of two things:
- a discount rate of at least about 6.7% on guidance-anchored Case A (EUR 48.4 at 6.5%, EUR 43.2 at 7.0%), inside the company's own 6.5-7.3% CGU band; or
- about 7.5% on tax-normalised Case B, where today's price implies about 6.3%.
- P4: Udo Müller (21.35%), Dirk Ströer (21.46%) and Deutsche Telekom (11.42%) together hold 54.23%. Free float is about 46%, and average Xetra volume in 2018 was a little over 91,000 shares (about EUR 5.6m a day). Short float, borrow fee and option implied volatility read UNAVAILABLE. Brokers rated the stock 12 Buy, 4 Hold, 0 Sell.

How much the exit can slip past the 66.40 stop before the ratio drops below 3:1:
- With a EUR 45 cover (net of the 1.30 dividend), the effective exit can be no worse than EUR 66.97, only EUR 0.57 (0.9%) beyond the stop.
- With a EUR 42.18 cover, it can be no worse than EUR 67.91 (2.3%).

A protective call near the stop costing 2-3% of notional (Factor 18's threshold, EUR 1.24-1.85) changes the ratios as follows:
- to EUR 45: 2.97-3.10:1
- to EUR 46.70: 2.73:1 at the 2% cost

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text
- ANNUAL_REPORT filed 2019-03-25, Item 1: Business

**It lacked**

- {"data": "Ströer Quartalsmitteilung Q1 2019 (14.05.2019): Free Cash-Flow vor M&A including IFRS 16 lease principal, cash taxes and organic growth; plus the invi (MISSING)
- {"data": "Eurex option chain and implied volatility at 2019-05-28 (calls struck EUR 66-70 expiring after 08.08.2019), securities-lending borrow fee and short fl (UNAVAILABLE)
- {"data": "The portfolio's current holdings and asset-class weights, with each position's own target, stop and CRV", "question": "Wie verteilt sich das CRV inner (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Scenario probabilities can be set only by judgment. The engine measured no payoff, stop, implied volatility or recession probability. The structure still constrains them: with no edge, the short reaches EUR 46.50 before EUR 66.40 on only about 23% of paths. The evidence puts it at about 20-30%: management's met revenue guidance (7.6% organic growth), an H1 miss worth only about 2.4% of market cap, and a path to the cover zone that runs through a market-wide de-rating (Factor 7's 25%) while Bund yields are still falling. Held over the 19.06.2019 AGM with fixed levels, the dividend lowers the payoff ratio itself to 2.4-2.6:1 to EUR 45-46.50. Probability-weighted, the ratio is 0.84-1.41:1, so Homm's risk-adjusted 3:1 fails clearly, and would need about a 45% chance of reaching the target first. Still open: the Q1 2019 figures, the dividend proposal, option-implied hit probabilities and a German recession probability.

**Evidence it rests on**

- P64: The engine resolved no payoff, stop or recession probability. Both THESIS_PAYOFF values read UNAVAILABLE, so every figure here is my own calculation from the filing and earlier steps.

The position: a short at EUR 61.80, stopped on a close above the EUR 66.40 all-time high (risk EUR 4.60) and covered at about EUR 46.50, the target Point 21 recommended. In 15 months the stock fell 37.3% from 66.40 to 41.60, then rose 46.5% from 42.18 to 61.80.

If price moves carried no edge, the chance of reaching 46.50 before 66.40 would be 4.60 / (66.40 − 46.50) = 23%; for a EUR 45 cover it would be 21.5%.

The catalyst is the 8 Aug 2019 H1 report, which falls after the 19.06.2019 AGM. The short therefore pays the dividend: EUR 1.30 last year, an estimated EUR 1.48 per Factor 18. Point 21 deducted it from the reward only. If the stop is hit after the ex-date, the loss is 4.60 + 1.30 = EUR 5.90. With stop and targets held at fixed price levels, the payoff ratios become:
- to EUR 46.50: 14.00 / 5.90 = 2.4:1
- to EUR 45: 15.50 / 5.90 = 2.6:1
- to EUR 42.18: 18.32 / 5.90 = 3.1:1, or 2.98:1 with a EUR 1.48 dividend
- P65: The company's own 2018 forecast-versus-actual table shows how its guidance has held up.

Revenue line, met:
- Organic growth was 7.6%, against a 'mittleren bis oberen einstelligen' target; 2017 was 9.2%.
- FCF before M&A was EUR 151.0m, against the cut target of EUR 150m.

Margin line, missed:
- Operational EBITDA was EUR 367.8m, against a target of EUR 375m (−1.9%).
- The EBITDA margin was 23.2%, against a target of 'nahezu unverändert' on 25.5%.
- Adjusted net income was EUR 213.0m, against EUR 215m.

The 2019 guidance is mid-single-digit for both organic growth and Operational EBITDA, a further slowdown from 9.2% to 7.6%. Factor 16's H1 triggers are organic growth below 4% and a margin below about 32.0%. It also found that a 2pp EBITDA deviation is worth only about 2.4% of the EUR 3,466m market cap.
- P66: In 2018 the stock fell 31.1% (61.25 to 42.18). Over the same year the DAX fell 18.3%, the SDAX 20.0% and the DAXsector All Media 23.7%. Management still declared every target reached, which held on organic growth but not on margin.

The de-rating came while the 10Y Bund fell from 0.66% to 0.19% (FRED, read by Factor 15). By April 2019 it was at −0.04%.

The recession probability reads UNAVAILABLE and the VIX is 17.5. Factor 7 weighted a market correction at 25%, a flat market at 50% and a rise at 25%.
- P4: Facts bearing on the stop:
- The stock trades 3.2% below its 52-week high of EUR 63.85 and 7.4% below the stop, after a 46.5% rise in five months.
- Coverage is 12 Buy, 4 Hold, 0 Sell.
- The 54.23% founder and Telekom block can create upside events: a Statista transaction, index promotion, or a share-financed deal.

My scenario weights, with exit levels held fixed across the ex-date and the flat case assumed to end near EUR 61.80 after paying the EUR 1.30 dividend:
- Conservative (20% target, 50% stop, 30% flat): expected gain 2.80, expected loss 2.95 + 0.39 = 3.34. EV −EUR 0.54 per share; probability-weighted CRV 0.84:1.
- Central (25 / 50 / 25): 3.50 against 3.28. EV +0.23; 1.07:1.
- Thesis-favourable (30 / 45 / 25): 4.20 against 2.98. EV +1.22; 1.41:1.

A 3:1 probability-weighted ratio would need about a 45% chance of reaching the target first against 30% for the stop. Sold into strength at EUR 63 (risk 3.40 + 1.30), the central case gives only 1.42:1.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text
- ANNUAL_REPORT filed 2019-03-25, Item 1: Business

**It lacked**

- {"data": "Ströer Quartalsmitteilung Q1 2019 (14.05.2019): organic growth by segment, Operational EBITDA margin, FCF before M&A including IFRS 16 lease principal (MISSING)
- {"data": "Eurex option chain and implied volatility for SAX at 2019-05-28, and a daily price series to compute realised volatility", "question": "Ist es möglich (UNAVAILABLE)
- {"data": "Recession probability for Germany / euro area at 2019-05-28 (inputs: Destatis Q1 2019 GDP, Ifo business climate, German manufacturing PMI)", "question (UNAVAILABLE)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

The engine's Greenblatt inputs and peer rank read UNAVAILABLE. Computed from the filing, the two legs split: return on capital passes on the comparable pre-IFRS 16 basis (62–229%) but falls to about 15% on the IFRS 16 basis the company adopted a year early, while an earnings yield of 3.4–4.7% fails Greenblatt's 6% floor, which would only be met at about €38–47 a share. The check therefore reads 'good business, not cheap'. That corroborates the valuation leg of the short and the €42–47 cover zone, but a long-only screen failure does not justify the short itself. It also exposes three distortions no mechanical screen sees: the IFRS 16 basis mismatch, goodwill-funded acquisitions earning €1.9m on €124.0m of revenue, and a 12 Buy / 4 Hold consensus set at about €42. Left open: the Q1 2019 statement, current broker targets and a real peer ranking. No independent AI program was run: this engine's own checks flagged 18 of 20 factors, and the two read in full (11 and 16) were corrected for figure and basis errors rather than reversed in direction, which checks method but does not independently confirm the thesis.

**Evidence it rests on**

- P67: The company adopted IFRS 16 on 1 January 2018, one year before it became mandatory. The engine's US peers report under US GAAP, where operating-lease cost stays in operating expenses. The engine's Greenblatt ROC reads UNAVAILABLE because its net fixed assets figure is missing, but the filing contains every input. Net working capital excluding cash: €340.8m current assets less €103.7m cash gives €237.1m. Non-interest-bearing current liabilities are €425.6m (other provisions €50.4m, trade payables €256.8m, other liabilities €87.2m, income tax €31.1m). Net working capital is therefore −€188.5m. Greenblatt ROC = EBIT / (NWC + net fixed assets): (a) Pre-IFRS 16: EBIT €159.9m over (PP&E €258.2m − €188.5m) gives about 229%, or 62% with working capital floored at zero. (b) Post-IFRS 16: EBIT €170.3m over (PP&E €1,299.2m, which includes €1,041.0m of right-of-use assets, − €188.5m) gives 15.3%. The company's own 19.3% ROCE uses adjusted EBIT on capital that includes goodwill and intangibles. It is a different construction and cannot be compared with either figure.
- P68: The engine reads earnings yield and EV as UNAVAILABLE, so they are computed here. Factor 11's pre-IFRS 16 EV is €3,995m: €3,471m market cap at €61.80, plus €517.7m covenant net debt, plus €5.9m minorities. Including the €75.4m of minority put liabilities gives €4,070m. Earnings yield on pre-IFRS 16 EBIT of €159.9m is 4.0% (3.9% with the puts). Adding back the €29.5m of pre-IFRS 16 adjustment items gives 4.7%. On the IFRS 16 basis, €170.3m over an EV of €5,050m (including €1,055.3m of leases) gives 3.4%. EV/EBIT is therefore about 21–30x. At the 2018 closing price of €42.18 (market cap about €2.37bn per the filing), EV was about €2,893m and the earnings yield 5.5%, or 6.5% adjusted. For the yield to reach the 6% floor Greenblatt sets in The Little Book as the minimum for a bond-yield comparison, the share price would have to be about €38–47.
- P69: The 2018 acquisitions carried contractual purchase prices of €78.8m (net cash outflow €70.4m) and added €59.8m of goodwill: DV-COM €23.8m, D+S 360 €8.0m, C2E €12.5m, others €15.6m. Since control was obtained, they contributed €124.0m of revenue but only €1.9m of after-tax profit. D+S 360 lost €0.3m on €74.8m of revenue. Pro forma, full-year inclusion lifts revenue to €1,617.5m (+€35.0m) but lowers continuing after-tax profit to €112.9m from €114.2m. Group goodwill of €907.3m exceeds equity of €669.0m.
- P4: Homm asks for a check against analyses already published. The filing lists 16 covering banks: 12 rate the stock Buy, 4 Hold and none Sell, as of 09.01.2019. On that date the stock was near its €42.18 year-end close; the 2018 low was €41.60. It now trades at €61.80, 46.5% higher and 3.2% below the €63.85 52-week high. The filing gives no price targets.
- P5: The filing's financial calendar dates the Q1 2019 quarterly statement to 14.05.2019, 14 days before the analysis date. It is not in the dossier, and every factor that touched 2019 (11, 15, 16, 17, 20) lists it as missing. The Greenblatt inputs used here are therefore FY2018 annual figures, not trailing twelve months to Q1 2019. The stock rose from €42.18 to €61.80 with no 2019 figure in evidence.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Q1 2019 Quartalsmitteilung (published 14.05.2019): Q1 EBIT on pre- and post-IFRS 16 bases, organic growth, contribution from acquired companies, and a (MISSING)
- {"data": "Greenblatt inputs (EBIT, net working capital, net fixed assets, enterprise value) on a pre-IFRS 16 / pre-lease basis for a ranking universe including  (UNAVAILABLE)
- {"data": "Current broker ratings, price targets and estimate revisions after the Q1 2019 statement for all 16 covering banks, with the earnings basis (GAAP, adj (MISSING)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The dated catalyst is short-horizon: the H1 report on 08.08.2019 is 72 days away. The filing contradicts the engine's 30 September date and IFRS 16 re-base. The catalyst cannot deliver the thesis by itself, because H1 carries only 43.6% of annual Operational EBITDA and a miss is worth about 2.4% of market cap. The thesis is therefore medium-horizon: it is tested at the 13.11.2019 Q3 statement (67% of EBITDA, the first report after the Brexit deadline) and at most by the FY2019 report, inside the dividend-free window that runs to the 2020 AGM. A long horizon does not fit this short. The bull case it disputes is a ten-year claim, and each AGM held over lowers the 3:1 target by at least EUR 1.30. The macro fit is only partial: the forecast slowdown sits in 2020, falling Bund yields work against the multiple now, and recession probability is unavailable. Whether the horizon fits a portfolio strategy cannot be judged, because no portfolio or mandate was given.

**Evidence it rests on**

- P70: The company's own financial calendar sets the dated events. The Q1 2019 statement came out on 14.05.2019; it was already published at the analysis date but is not in this dossier. The AGM is on 19.06.2019, the 'Halbjahresfinanzbericht H1 / Q2 2019' on 08.08.2019 (72 days after 2019-05-28) and the Q3 statement on 13.11.2019 (169 days). The filing contradicts the engine's CATALYST_DELIVERY_WINDOW on two counts. First, the report is dated 8 August, not 'no later than 30 September 2019'. Second, H1 2019 brings no first-time IFRS 16 effect: the group applied IFRS 16 from 1 January 2018, so EUR 1,055.3m of lease liabilities were already on the 2018 balance sheet, and covenant net debt excludes them. Factor 16 found the same. H1 2019 is the first like-for-like IFRS 16 comparison, not a re-base.
- P71: The quarterly tables (2018, IFRS 16 / at-equity basis) show how back-loaded the year is. H1 carried EUR 725.9m of EUR 1,582.5m revenue (45.9%) and EUR 236.8m of EUR 543.4m Operational EBITDA (43.6%). The first nine months carried EUR 363.9m (67.0%), and Q4 alone EUR 179.4m (33.0%). The 2019 guidance is full-year: Operational EBITDA up by a mid-single-digit percentage. The 2018 shortfall against target (EUR 367.8m vs EUR 375m) also only showed in full-year figures. The 2018 annual report was published on 27 March 2019.
- P72: The filing says bookings have run on short lead times for years. Programmatic real-time trading adds to volatility, and short lead times limit the company's own revenue forecasting. The engine's order backlog reads UNAVAILABLE. The board names the threatened Brexit and the US-China trade dispute and sees no sign of material influence on the business. The Article 50 extension runs to 31.10.2019, 13 days before the Q3 statement.
- P4: The macro inputs point in different directions on timing:
- The 2019 outlook rests on 1.8% German growth from the federal government and IfW, and the IfW expects momentum to slow noticeably only in 2020.
- The engine's real GDP reading of +0.6% YoY has no stated geography (flagged in Factors 6 and 7).
- The ECB deposit rate is -0.40%.
- The 10Y Bund fell from 0.66% (Feb 2018) to -0.04% (Apr 2019), as read via FRED in Factor 15 and Point 21.
- The VIX is 17.5.
- MACRO_BUSINESS_CYCLE_RISK and the recession probability are UNAVAILABLE.
- P5: The company paid EUR 1.30 a share (TEUR 72,545) in 2018, a 2.1% yield at EUR 61.80. Policy pays a share of adjusted net income, which is guided to grow. The claim the short disputes runs over a long horizon. Factor 15 showed the price needs one of three things: 5% growth for ten years, 2-2.8% perpetual growth, or a WACC near 6.3%. The filing calls the business 'langfristig strukturell wachsend' and cites PwC's 4.6% OOH CAGR to 2022. Factor 5 expects mean reversion to take several years. The borrow fee is UNAVAILABLE.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Ströer Quartalsmitteilung Q1 2019 (published 14.05.2019): organic growth, Operational EBITDA margin, the quarterly trajectory against the mid-single-d (MISSING)
- {"data": "Recession probability for Germany / euro area at 2019-05-28, from Destatis Q1 2019 GDP, the Ifo business climate and the German manufacturing PMI", "q (UNAVAILABLE)
- {"data": "The portfolio's stated holding-period mandate and short-book rules, plus the securities-lending borrow fee for the stock (e.g. IHS Markit Securities F (MISSING)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

The engine left the quadrant UNRESOLVED because it measured neither ROIC–WACC nor a valuation. The filing supplies both. It shows a good but not great company: after-tax returns of 8.6–10.6% against 6.5–7.3% CGU rates. The great part is confined to the German OOH concessions, which group strategy dilutes with a 12%-margin Dialog and Transactional business. At EUR 61.80 the setup is therefore closest to 'good company, bad long'. Intrinsic value on the company's own discount rates is EUR 39–58, and the 46.5% re-rating since the EUR 42.18 year-end close, when the same EUR 151m cash stream yielded 6.4%, has priced in the bull case. The mirror case does not hold either: the business is not bad (facilities to 2023, 1.43x leverage, FCF covering the dividend), so a fundamental short would be a bad short, and only a small valuation short is defensible. Still open: whether the spread lasts through a downturn, the concession renewal schedule, and the Q1 2019 FCF base.

**Evidence it rests on**

- P73: Quality half. The engine measured no ROIC–WACC spread, so the quadrant reads UNRESOLVED. The filing does give a return measure. ROCE was 19.3% in 2018 (2017: 18.2%), but it is pre-tax, adjusted, and excludes EUR 61.1m of PPA amortisation and EUR 28.9m of recurring exceptionals. Factor 12 re-based it: reported pre-IFRS 16 EBIT of EUR 159.9m, taxed at the 16.1% effective rate or the 31.72% statutory rate, over about EUR 1,270m of invested capital, gives an after-tax return of 8.6–10.6%. The company's own after-tax CGU discount rates for its main units are 6.5–7.3%.
- P74: The great part of the company is narrower than the company. Management says the core OOH business held or slightly raised its margins, while recent acquisitions brought lower margins. OOH Media earns 24.6% pre-IFRS 16 on an at-equity basis (163.1/663.7), or 46.7% on the IFRS 16 basis. Direct Media earns 12.0% pre-IFRS 16 (45.2/377.7) and employs 8,034 of the group's 12,514 staff. The group's pre-IFRS 16 Operational EBITDA margin fell from 25.5% to 23.2%, against a target of 'nearly unchanged'.
- P75: Price half: does intrinsic value justify an investment? At the 28 December 2018 close (EUR 42.18) the market cap was about EUR 2.37bn. At EUR 61.80 it is EUR 3.47bn, a re-rating of 46.5% (61.80/42.18). The 2018 pre-IFRS 16 FCF before M&A was EUR 151.0m, after lease payments. Against that cash flow the owner yield fell from 6.4% to 4.35%. Factor 15's DCF uses the company's own 6.5–7.5% rates, 1% terminal growth and 5% growth for five years, and gives EUR 39–58 a share. It reaches EUR 61.80 only on one of three bull assumptions: ten years of 5% growth, 2.0–2.8% perpetual growth, or a WACC near 6.3%. The engine's own valuation reads UNAVAILABLE, so these figures come from the filing, not from an engine measurement.
- P4: Mirror test ('bad company, bad short'). The business is not bad, so a short built on business quality would be a bad short:
- Facilities are committed to December 2023, with EUR 520.3m of free credit lines and EUR 624.0m of total headroom including cash.
- Covenant leverage is 1.43x on pre-IFRS 16 EBITDA, which already deducts rents.
- Pre-IFRS 16 FCF of EUR 151.0m covered EUR 83.8m of dividends, including minorities.
- The dividend rose from about EUR 1.10 to EUR 1.30.
- The founders (42.81%) and Deutsche Telekom (11.42%) together control about 54% of the shares.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "A ten-year series (2009–2018, covering the 2009 ad-market downturn) of ROCE, reported EBIT and FCF before M&A on a consistent pre-IFRS 16 basis, taken (MISSING)
- {"data": "The expiry and re-tender schedule of the largest German municipal, Deutsche Bahn and ECE advertising concessions, with renewal revenue-share terms and (MISSING)
- {"data": "Ströer Q1 2019 quarterly statement (14.05.2019): organic growth, segment Operational EBITDA margins, FCF including IFRS 16 lease principal", "question (MISSING)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

At EUR 61.80 the market prices the bull case in full. Inverting the price implies perpetual FCF growth of about 2-3%, against the company's own 1% terminal assumption, after a 46.5% re-rating that came with no new reported earnings. It also prices in management's credibility, even though 2018 targets were narrowly missed and still described as met. The sell-side ratings are skewed 12 Buy / 4 Hold / 0 Sell, but they date from 9 January 2019 when the stock was near EUR 42, so they say nothing about support at today's price. The bear thesis is not priced, and the 2018 fall of 31-37% at a similar premium shows one bad print can move the stock 25-30% through the multiple. Still open: consensus estimates and price targets, the Q1 2019 figures, and any market-implied move from options or short interest. All three read UNAVAILABLE or are missing, so how far expectations are skewed can be inferred but not measured.

**Evidence it rests on**

- P76: Sixteen banks cover the stock. On 9 January 2019 the split was 12 'Kaufen', 4 'Halten' and no Sell. Those ratings were set while the stock was near its 2018 year-end close of EUR 42.18, which Factor 11 put at about 8.0x pre-IFRS 16 EV/Operational EBITDA. Since then the stock has risen 46.5% to EUR 61.80, about 11.0x. Neither the filing nor the engine gives broker target prices or 2019 estimates, and the engine's PRICED_IN_GROWTH_EXPECTATIONS reads UNAVAILABLE.
- P77: The engine could not invert a DCF, so I did it myself. Inputs: market cap EUR 3,471m; the EUR 683.6m EV bridge from Factor 15 (net debt 517.7m, minority puts 75.4m, pensions 40.5m, assumed non-put minorities 50m), giving EV of about EUR 4,155m; unlevered pre-IFRS 16 FCF of about EUR 156m reported or about EUR 185m normalised for the EUR 32.0m tax prepayment. At 7% WACC a single-stage Gordon model implies perpetual FCF growth of 2.4% (normalised) to 3.1% (reported); at 6.5% WACC, 2.0% to 2.6%. Factor 15's two-stage version reaches the price only with 5% growth for ten years on the normalised base (EUR 61.4). Benchmarks on the same nominal basis: the company's own impairment-test terminal growth is 1%; Zenith forecasts +1.7% for the total German ad market in 2019 and +2.6% for OOH. 2019 guidance is mid-single-digit organic and Operational EBITDA growth.
- P78: The market is also pricing in management's reliability. The company says all its 2018 targets were met. Against the targets, before IFRS 16: Operational EBITDA was EUR 367.8m against a target of 'Anstieg auf 375 Millionen Euro'. The margin was 23.2% against 'Nahezu unverändert (2017: 25,5 %)'. Adjusted net income was EUR 213.0m against EUR 215m. FCF before M&A was EUR 151.0m against a target cut during the year from EUR 175m to EUR 150m. The stock still re-rated 46.5% after the year-end close. The engine has no figures for 2019, and the Q1 statement of 14 May 2019 is not in the dossier.
- P4: At a comparable premium, bad news has already caused extreme moves. In early 2018 the stock traded at about 12.1x and reached an all-time high of EUR 66.40 on 21 February 2018. It then fell to a 2018 low of EUR 41.60, down 37.3%, and closed the year at EUR 42.18, down 31.1% on the year's opening price. Over the same year the DAX fell 18.3%, the SDAX 20.0% and the DAXsector All Media index 23.7%. Today one turn of pre-IFRS 16 Operational EBITDA (EUR 362.6m) equals about EUR 6.46 a share, or 10.4% of the price. Reverting to 8.0x gives about EUR 42.3 a share (−31.5%) and 8.5x gives about EUR 45.5 (−26%). The all-time high is only 7.4% above the current price. Factor 16 found that a 2pp organic-growth miss is worth only about 2.4% of market cap through earnings alone. Average Xetra volume of about 91,000 shares a day is roughly EUR 5.6m, against a free float of 45.77%.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Broker consensus at 2019-05-28 for the 16 covering banks: 2019/2020 organic growth, Operational EBITDA (pre- and post-IFRS 16), FCF after lease paymen (MISSING)
- {"data": "Ströer Q1 2019 quarterly statement (published 14 May 2019): organic growth, Operational EBITDA, FCF and any guidance change", "question": "Welche ande (MISSING)
- {"data": "Option implied volatility around the 8 August 2019 H1 report, plus short interest and securities-lending utilisation for SAX", "question": "Kann eine  (UNAVAILABLE)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The bias audit finds three distortions that tilt the analysis toward the short: anchoring the re-rating on the stressed EUR 42.18 close of a market-wide sell-off, classifying a German OOH concession owner as an advertising agency and benchmarking it against US agencies, and overprecision in a valuation gap that a 20bp change in WACC closes. It also finds an overlooked hard fact: the FY2018 results and the Q1 2019 statement both came after the trough, so the claim of 'no new earnings' is wrong. Currency risk is negligible for a EUR investor, but the mid-cap ownership structure (54.23% locked up, about EUR 5.6m of daily turnover) adds squeeze risk on the short side specifically. The strongest long case holds up: the stock is back at its 2018 opening level after adjusted EPS rose 11.4% and Bund yields fell about 50bp, and the price is fair at 6.3% WACC. The short therefore survives only as 'do not buy at EUR 61.80', not as an open position. The Q1 2019 figures, European OOH peer multiples and a multi-year multiple history remain open.

**Evidence it rests on**

- P79: Factors 15 and 25 and Point 26 measure the stock's move from the 2018 year-end close of EUR 42.18 (+46.5%) and conclude that it 'used up the margin'. That close is a stressed starting point. The filing puts the 2018 opening price at EUR 61.25 and the all-time high at EUR 66.40 on 21.02.2018. The stock's 31.1% fall to EUR 42.18 happened in a market-wide sell-off: DAX -18.3%, SDAX -20.0%, DAXsector All Media -23.7%. Adjusted EPS, stated on the same post-IFRS 11/16 basis for both years, rose from EUR 3.07 to EUR 3.42 (+11.4%). The 10Y Bund, which Factor 15 read from FRED, fell from 0.47% in January 2018 to -0.04% in April 2019. My calculation: trailing adjusted P/E was 19.9x at the 2018 open (61.25/3.07) and is 18.1x now (61.80/3.42). Point 26 put pre-IFRS 16 EV/EBITDA at about 12.1x in early 2018 against about 11.0x today.
- P80: The engine classifies the company as 'Advertising Agencies'. Its 17.9x peer P/E median mixes a US agency holding company (OMC 13.4x) with ad-tech and digital names (CRTO 14.6x, ZD 29.2x, TTD 104.7x). Its kill-factor list is built on agency economics: client in-housing, consultancies entering marketing services, and WPP's guided like-for-like decline. The filing instead describes a media owner. It holds almost 300,000 marketable advertising faces, mostly in Germany, under municipal, Deutsche Bahn and private concessions. The OOH Media segment had EUR 663.7m of revenue, and Display (EUR 297.2m) and Video (EUR 130.3m) sell owned or mandated inventory rather than earning agency fees. Factor 11's verdict that the stock is 'dearer than peers' (32.7x GAAP P/E vs 17.9x) rests on this peer set.
- P81: Factor 15 values the stock with a DCF at 1% terminal growth. At 7% WACC it gives EUR 43.2 (guidance-anchored FCF) and EUR 52.1 (FCF normalised for tax timing). At the company's own 6.5% German OOH rate it gives EUR 48.4 and EUR 58.0. The EUR 61.80 price is reached at a WACC of about 6.3%, at 2.0-2.8% perpetual growth, or with 5% growth sustained for ten years (EUR 61.4). The company's own CGU rates range from 5.9% (BlowUP) to 8.2% (Poland). The engine measured an asset beta of 0.50 and a Bund yield of -0.04%, which on a CAPM basis gives about 3%. Factor 15 set that aside because of a single year's drawdown (2018: -31.1% vs DAX -18.3%).
- P4: Point 26 says the 46.5% re-rating 'came with no new reported earnings'. That is wrong. The annual report was published on 27.03.2019, after the EUR 42.18 year-end close. It contained 7.6% organic growth, adjusted EPS up from EUR 3.07 to EUR 3.42, and mid-single-digit 2019 guidance for both organic growth and Operational EBITDA. The filing's financial calendar also lists the Q1 2019 statement for 14.05.2019, 14 days before the analysis date. The dossier does not contain that statement, and every engine field for margin, cash flow and quarterly momentum reads UNAVAILABLE. At EUR 61.80 the stock is 3.2% below its 52-week high of EUR 63.85.
- P5: Currency: after the Turkey exit, 8.8% of revenue is earned abroad (EUR 139.6m of EUR 1,582.5m). A 10% move of the euro against PLN, USD and TRY changes the result by TEUR 406, 283 and 72 respectively, together under 1% of the EUR 114.2m continuing net income. US-centric inputs: several market-level inputs the engine relies on are US or UK series, namely Shiller CAPE 30.1x, S&P P/E 21.9x, the US agency PPI of 140.1 and UK consumer confidence of 99.63. Factor 5's 'stretched market' composite (z = +1.118) is built on US gauges. Size: the company is a EUR 3.47bn SDAX mid-cap. Müller (21.35%), Dirk Ströer (21.46%) and Deutsche Telekom (11.42%) together hold 54.23%. About 91,000 shares, roughly EUR 5.6m, trade on Xetra per day. The company has EUR 624.0m of free financing headroom and names further acquisitions as a strategic opportunity.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text
- Independent Quantitative Verification Engine -- DERIVED_METRIC (computed by this engine, not quoted): Factor 15 values the stock with a DCF at 1% terminal growth. At 7% WACC it gives EUR 43.2 (guidance-anchored FCF) and EUR 52.1 (FCF normalised for tax timing). At the company's own 6.5% German OOH rate it gives EUR 48.4 and EUR 58.0. The EUR 61.80 price is reached at a WACC of about 6.3%, at 2.0-2.8% perpetual growth, or with 5% growth sustained for ten years (EUR 61.4). The company's own CGU rates range from 5.9% (BlowUP) to 8.2% (Poland). The engine measured an asset beta of 0.50 and a Bund yield of -0.04%, which on a CAPM basis gives about 3%. Factor 15 set that aside because of a single year's drawdown (2018: -31.1% vs DAX -18.3%).

**It lacked**

- {"data": "Ströer Quartalsmitteilung Q1 2019 (published 14.05.2019): organic growth, Operational EBITDA before and after IFRS 16, FCF before M&A after lease prin (MISSING)
- {"data": "Trailing P/E and pre-IFRS 16 EV/EBITDA at 2019-05-28 for listed European out-of-home media owners (JCDecaux SA, Clear Channel Outdoor Holdings)", "que (MISSING)
- {"data": "SAX daily Xetra price series and trailing adjusted P/E and pre-IFRS 16 EV/EBITDA history, 2014-2019", "question": "Schleichen sich inhärente Verzerrun (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

No. At EUR 61.80 the short meets neither half of Homm's question. The engine measured no expected excess return, and Point 22's own weights put it at about +0.4% (range -0.9% to +2.0%), with the dividend carry against the short. The 0.50 beta measures low co-movement, not low risk: the stock fell 1.56-1.70x as far as its indices in 2018, so the position's volatility looks higher than the market's. The only documented route to the cover zone is a market-wide de-rating, which makes the short's outperformance conditional downside beta, better expressed with an index future than as single-name alpha. The one real company-specific reason to beat the market, OOH share gain, favours the long and is already priced. Still open: realised and implied volatility against the SDAX, and the Q1 2019 figures.

**Evidence it rests on**

- P82: The engine labels the stock LOWER_VOLATILITY_THAN_MARKET on a measured beta of 0.50. The filing records realised moves much larger than the index. In 2018 the stock fell from EUR 61.25 to EUR 42.18 (-31.1%), while the DAX fell 18.3% and the SDAX 20.0%, a ratio of 1.56-1.70x. From the EUR 66.40 high it fell 37.3% to the EUR 41.60 low, and it has since risen 46.5% to EUR 61.80. Factor 18 measured the stock's correlation with every available comparable at 0.28 or below; the 0.28 is against EXV2.DE. No correlation was measured against the SDAX or DAX.
- P83: The engine's EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKET_RISK both read UNAVAILABLE. Point 22's own scenario weights, which are judgment and not measurement, give the following expected values for the short at EUR 61.80 held over the 19.06.2019 AGM:
- central case (25% target / 50% stop / 25% flat): +EUR 0.23 a share, +0.37%;
- conservative case: -EUR 0.54, -0.87%;
- favourable case: +EUR 1.22, +1.97%.
Point 22 puts the chance of reaching the EUR 46.50 cover before the EUR 66.40 stop at about 20-30%. The barrier geometry alone gives 23% with no edge. The short pays the dividend: TEUR 72,545 (EUR 1.30 a share, 2.1%) in 2018.
- P84: The only path from today's price to the EUR 42-47 cover zone that the filing documents is 2018. That year the stock fell 31.1% in a market-wide sell-off: DAX -18.3%, SDAX -20.0%, DAXsector All Media -23.7%. No operating collapse caused it; organic growth that year was 7.6%. Factor 7 weights a market correction at 25%. Point 22 found that the short's probability of success is roughly the probability of that correction.
- P4: There is a company-specific reason the business could beat its market, but it lies on the long side.
- Group organic revenue growth was 7.6% in 2018, while German net ad spend grew 2.0% (Zenith) and gross ad spend 0.03% (Nielsen).
- Adjusted EPS rose from EUR 3.07 to EUR 3.42.
- The comparison is not like for like. The 7.6% includes Dialog Marketing and Transactional revenue, which is not ad spend, and acquired companies count from first consolidation. The cleaner comparison, OOH product groups (Großformate +6.9%, Street Furniture +4.0%) against German OOH market growth for 2018, cannot be made. The filing gives only a 2019 Zenith OOH forecast (+2.6%) and a Western Europe 2018 OOH figure (+2.4%).
- The price (EUR 61.80) is back at the 2018 opening level (EUR 61.25). Point 26 found it implies 2-3% perpetual FCF growth, against the company's own 1%.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Daily Xetra total-return series for SAX and the SDAX/DAX, 2016 to 2019-05-28, to compute realised volatility, correlation and downside beta against th (MISSING)
- {"data": "Eurex option implied volatility for SAX at 2019-05-28 against the VDAX-NEW level on the same date", "question": "Werde ich mit hoher Wahrscheinlichkei (UNAVAILABLE)
- {"data": "Ströer Quartalsmitteilung Q1 2019 (published 14.05.2019): organic growth, Operational EBITDA margin and FCF before M&A after IFRS 16 lease principal", (MISSING)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

This analysis has no legal information edge, and the evidence points to an information disadvantage. The stock is covered by 16 banks, the report is bilingual and reconciles every accounting basis, and the critical findings of the earlier steps (2018 targets missed but declared met, a €306m FCF headline that excludes lease principal, adjusted earnings 75% above reported) are printed in the filing for every reader. The Q1 2019 statement the market received on 14.05.2019 is missing from the dossier. On Homm's link between conviction and size, any position on this name should therefore be minimal and should not rest on any claimed informational edge. Still open: whether consensus models misuse the IFRS 16 figures, what Q1 2019 showed, and whether primary research (municipal re-tenders, Dialog client and staff channel checks) could build an edge, which this work did not attempt.

**Evidence it rests on**

- P85: Coverage is heavy for a stock of this size. Sixteen national and international banks cover it. At 09.01.2019 they rated it 12 'Kaufen', 4 'Halten' and 0 Sell. It sits in the SDAX with a market cap of about €3.47bn at €61.80. The free float is 45.77%, about €1.59bn. Average Xetra turnover was about 91,000 shares a day in 2018, roughly €5.6m at today's price. The report is published in German and English, and management held a Capital Markets Day in London in 2018.
- P86: The filing is candid enough that the earlier critical findings can be read straight off it. The target-versus-actual table states that targets were set before IFRS 16. It prints, side by side, Operational EBITDA of €367.8m against a €375m target, a margin of 23.2% against 'Nahezu unverändert (2017: 25,5 %)', adjusted net income of €213.0m against €215m, and free cash flow of €151.0m against a target cut from €175m to €150m. The cash-flow bridge separates pre-IFRS 16 FCF (€151.0m) from the €306.4m headline. Factor 19's transparency finding (misses declared 'allesamt erreicht', and a €306m 'record' that leaves out lease principal) is a matter of framing over figures the filing discloses in full.
- P87: The company's financial calendar lists the 'Quartalsmitteilung Q1 2019' for 14.05.2019, 14 days before this analysis date. That statement is not in the dossier. The newest document available here is the FY2018 annual report, 64 days old. Every consolidated fundamental the engine tried to measure reads UNAVAILABLE: revenue, margins, ROIC, FCF, debt and trailing P/E. Since the 2018 close of €42.18 the stock has risen 46.5% to €61.80 without any new reported earnings in this dossier.
- P4: The filing leaves out the operating facts on which this business's edge would depend, and this analysis did not obtain them from anyone else. Concession disclosure is qualitative only: no expiry schedule, no top-city renewal dates, no OOH occupancy, no own German OOH market share. Direct Media gives no product-group EBITDA. The parties Homm names for competitive verification were not consulted, and the dossier holds no input from any of them: 12,514 employees (about 8,034 in the Direct Media call centres), more than 78,000 regional customers, the municipalities, Deutsche Bahn and transit grantors, Dialog clients such as Vodafone and Deutsche Telekom (TEUR 76,921 of related-party income), and the ver.di representatives on the supervisory board.
- P5: At industry level, information is opaque in the same way for everyone. The online market has to be estimated because Google, Facebook and Amazon do not report German ad revenue. Nielsen gross data (+0.03% for 2018) serve only as a trend indicator. Final net share figures had not yet been published, and the company itself only assumes that OOH and online gained share.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "Ströer Quartalsmitteilung Q1 2019 (published 14.05.2019): organic growth, Operational EBITDA pre- and post-IFRS 16, segment margins, FCF before M&A af (MISSING)
- {"data": "Broker consensus and models of the 16 covering banks at 28.05.2019: 2019/2020 Operational EBITDA and FCF on pre- and post-IFRS 16 bases, adjusted vs r (MISSING)
- {"data": "Public procurement notices and council decisions on outdoor-advertising concession re-tenders for the largest German cities and Deutsche Bahn station  (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

The position fits only as a small, tactical satellite short of about 1-2% of NAV and at most EUR 5.6m, well below Homm's 5% core threshold. It should not be used to adjust the macro short quote. The measured beta of 0.50 means a 2% short lowers net beta by only about 0.01, while the stock's large realised moves (-31.1% in 2018, 1.56x the SDAX; +46.5% since year-end) and correlations of 0.28 or less with every comparable make its risk mostly idiosyncratic. It therefore adds diversifying but unhedgeable risk to the book, with gap risk concentrated in the 54% founder and Telekom block, a dividend to pay, and a return case tied to the 8 August H1 report. Three things remain open: how the position changes a real book (no holdings were supplied), its correlation with the SDAX or DAX against any German domestic longs, and its crash correlation, because the recession probability is UNAVAILABLE.

**Evidence it rests on**

- P88: The engine measures the stock's beta at 0.50 against the market. There is no actual book behind that number, so it is a proxy. Its own crash-correlation input reads 'Beta 0.50 x recession risk UNAVAILABLE'. A short at portfolio weight w therefore changes the book's net beta by about -0.50 x w. A 2% short lowers net beta by only about 0.01. The one realised down-year in the filing shows a much larger move. In 2018 the stock fell from EUR 61.25 to EUR 42.18 (-31.1%) while the SDAX, the index it sits in, fell 20.0%. That is 1.56x the index. This is a ratio of calendar-year returns, not a beta, so the two figures are on different bases and neither replaces the other. Factor 7 found the same gap.
- P89: Factor 18 measured 252-day correlations. No comparable reached 0.6. The highest were EXV2.DE at +0.28 (a telecoms fund) and ZD at +0.21. OMC was +0.14, and the other US agency and ad-tech peers ranged from +0.00 to +0.16. None of 50 cross-sector names qualified. The filing puts foreign revenue at 8.8% (EUR 139.6m). That leaves about 91% German (EUR 1,442.9m of EUR 1,582.5m).
- P90: Average daily Xetra volume in 2018 was a little over 91,000 shares, about EUR 5.6m at EUR 61.80. Factor 18 capped the short at roughly one day's volume. Factor 7 found a probability-weighted edge of only about 2.1:1, with an expected stock move of about -3.25%, and set size at no more than half a standard position. Factor 17 rejected a short of the whole company and treated the trade as a small valuation bet.
- P4: Free float is about 46% (45.77% in the filing's chart). The other 54.23% sits with the founder Udo Müller (21.35%), Dirk Ströer (21.46%) and Deutsche Telekom (11.42%). The company paid a dividend of EUR 1.30 a share in 2018, 2.1% at EUR 61.80. Factor 18 estimated EUR 1.30-1.48 for the 19 June 2019 AGM. Option implied volatility, borrow fee and short float all read UNAVAILABLE.

**Sources**

- ANNUAL_REPORT filed 2019-03-25, Filing text

**It lacked**

- {"data": "The portfolio's current holdings, weights and daily return series, including gross and net exposure and the current short quote", "question": "Wie ver (MISSING)
- {"data": "252-day daily return correlation, beta and realised volatility of SAX against the SDAX and DAX to 2019-05-28", "question": "Passt die neue Investmentp (MISSING)
- {"data": "Recession probability for Germany or the euro area at 2019-05-28, the input to the engine's MARKET_CRASH_CORRELATION", "question": "Passt die neue Inv (UNAVAILABLE)
