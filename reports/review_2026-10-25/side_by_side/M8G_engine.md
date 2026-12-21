# ENGINE -- Verve Group Media SE (M8G:XETR), as of 2021-09-17

> **WRONG DATE -- NOT COMPARABLE.** This run is dated 2021-09-17; Homm's case is blockescence plc at 2018-06-09 (his entry sentence). The case has been moved to BCK:XETR at 2018-06-09 (commit 317178a) and the 2018 run is outstanding. Kept here for completeness only.

*The engine's analysis, from its run's own record (`reports/phase4/VRV.DE_2021-09-17/report_data.json`), laid out step by step like the Homm report beside it (`M8G_homm.md`): his question, the conclusion, the evidence it rests on, the sources, what it lacked. Nothing here is graded.*

| | |
|---|---|
| Run | `reports/phase4/VRV.DE_2021-09-17/`, commit c902c55, COMPLETE, 210 min |
| Model calls | 94 (from the step cache: 0) |
| Company masked in the prompts | True |
| Step 1 thesis | archetype NEUTRAL_MARKET_PERFORMER; long candidate: False |
| Price, target, stop, CRV | EUR 5.61; target None (UNAVAILABLE); stop None; CRV None |
| Dominant catalyst (engine's hypothesis) | The company's next quarterly filing (date not supplied in the inputs). Anchor: on 2021-09-17 every valuation, margin, ROIC/WACC, leverage, forensic, growth and FCF field is UNAVAILABLE. The first filed set of these figures is the event that decides whether a long or short thesis exists at all. |
| Kill factor (engine's hypothesis) | A Beneish M-Score above -1.78 on first measurement, which is the standard published manipulation threshold. Anchor: the M-Score is UNAVAILABLE at 2021-09-17. If it comes in above -1.78, every other reported figure is untrustworthy and any position must be closed immediately. |
| The independent check on Factors 1-20 | {'FLAGGED': 15, 'RESOLVED': 5} |

## Part 1 -- The ten macro factors (his section 3)

### Factor 1 -- his section 3.1

*Homm's question:* What is the current market environment, and does it give the industry a tailwind or a headwind?

*The engine's step:* Sector Wind / Market Environment -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The measured German EXPANSION is the middle phase in Homm's table: unemployment 3.7%, sentiment 101.2, GDP +9.4% off the trough. For this industry it is a net tailwind. It arrives mainly through recovering consumer-facing ad budgets into programmatic ad-tech, and is amplified by a -1.01% real yield and by open equity and high-yield credit windows that fund consolidation. Much of the reported growth is acquired: Q2 2021 group revenue grew 90% against 36% organic. Segment rates that include acquisitions therefore overstate the industry's organic wind. The wind is late-dated: new orders are slipping, the curve is near zero, CPI is 3.9% with commodities +19.9%, CAPE is ~38 and peer multiples are 51.6x. Homm's late phase, in which IT lags, is the plausible next step, and the cookie/IDFA regulatory shift is a structural headwind no cycle offsets. Left open: inventories, M2, the measured credit cycle, global unemployment, industry order books and a measured ad-spend series were unavailable, so the timing of the turn and the size of the industry's organic tailwind are readings, not measurements.

**Evidence it rests on**

- P1: The engine measures the phase as EXPANSION on the German series. Six months earlier it read RECESSION and three months earlier BOOM, so the regime changed within the window. Real GDP is +9.4% YoY, measured against the 2020 lockdown trough, so it records recovery rather than trend growth. Unemployment improved from 3.9% to 3.7% over 6 months and consumer sentiment rose from 99.211 to 101.243. New orders, however, slipped from 95.463 to 95.162. The term spread moved from 0.096 to 0.093, and the dossier's 10Y-2Y line separately reads +0.01%; the two are on unreconciled bases but both are near flat. VIX is 20.81 and the OECD turning-point indicator DEUREC is not active.
- P2: CPI is 3.9% YoY and the global commodity input index is +19.9% YoY. Monetary policy has not reacted: the policy rate reads -0.50% (labelled 'Fed Funds', but a negative value reads as the euro-area rate on the dossier's DE basis) and the 10-year TIPS real yield is -1.01%. Valuations sit at the top of history. The Shiller CAPE is 37.97x and the S&P trailing P/E 34.7x, while the largest Software - Application peers trade at a median of 51.6x (CRM 105.0x, INTU 74.3x, ADBE 56.8x). The sector ETF EXV3.DE returned +33.3% over one year. The company's floating-rate senior secured bond pays 3M EURIBOR + 5.75%, and the filing assesses the rate exposure as low.
- P3: Digital advertising, the industry's most cycle-sensitive revenue pool, is in a reopening upswing. The H1 2021 report states the mobile ad industry 'is now feeling strong tailwinds'.
- Media segment (programmatic ad-tech): Q2 2021 net revenue was 29.1 mEUR against 11.2 mEUR (+159% YoY). The adjusted EBITDA margin rose to 16% from 11%, both on the same adjusted basis. The growth rate is not organic. Q2 2021 contains businesses that Q2 2020 did not: Platform 161, acquired 13 July 2020, and LKQD, acquired January 2021. The Q2 2020 base was also depressed by the April 2020 ad-budget drop.
- Games segment: +49% (28.0 vs 18.8 mEUR). The filing attributes this to 'several content updates, game launches as well as the KingsIsle acquisition'. Q2 2021 includes KingsIsle and Q2 2020 does not, so this comparison is unlike-for-like as well.
- The only organic figure the dossier gives is at group level: 36% in Q2 2021, against a Q2 2020 the filing calls exceptionally strong because of Covid effects. No segment-level organic split is disclosed.
- The annual report had flagged that budgets from paused verticals such as travel were still to return.
- P4: The engine's credit-cycle reading is UNAVAILABLE because it reads only US series. The filing supplies direct primary-market evidence for European high-yield credit:
- In March 2021 a EUR 40m tap was priced at 100.75% and 'heavily oversubscribed'.
- In Q2 2021 a EUR 150m subsequent issue under the same senior secured floating-rate bond was 'strongly oversubscribed' and priced at 102% of par. This followed bondholder approval to lift the framework from EUR 120m to EUR 350m.
- An unsecured EUR 30m RCF was signed at 3.875% and is undrawn.

The equity window was equally open:
- A EUR 25m directed issue to Oaktree-advised funds at EUR 2.14 accompanied KingsIsle.
- A directed issue of approximately 90 mEUR followed in May 2021.

The bond proceeds 'are still available as cash in the bank'. At 30 June 2021 cash was 246.1 mEUR, net interest-bearing debt 44.1 mEUR and leverage 1.0x.

On the acquisitions: KingsIsle (USD 126m fixed price) closed in Q1 2021. Smaato (EV EUR 140m) had only been signed on 13 July 2021, was expected to close within two months subject to regulatory approvals, and had not yet been funded.
- P5: Alongside the cyclical tailwind, the ad-tech industry faces a structural regulatory shock in 2021-2022. The filing names it as the elimination of third-party browser cookies and identifiers. The H1 2021 report specifies Apple's IDFA deprecation and Google's proposed deprecation of third-party cookies. The annual report frames this as a substantial threat to advertisers relying on third-party data and an edge for first-party data owners. The industry growth forecasts the filing cites (+15% CAGR digital advertising, +8% CAGR games over three years) are management-quoted figures, not measured series.

**Sources**

- FRED-derived Real Macro-Cycle Classification (src/dal/macro_regime.py: VIX/CPI/T10Y2Y/RECPROUSM156N/CAPE) -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures the phase as EXPANSION on the German series. Six months earlier it read RECESSION and three months earlier BOOM, so the regime changed within the window. Real GDP is +9.4% YoY, measured against the 2020 lockdown trough, so it records recovery rather than trend growth. Unemployment improved from 3.9% to 3.7% over 6 months and consumer sentiment rose from 99.211 to 101.243. New orders, however, slipped from 95.463 to 95.162. The term spread moved from 0.096 to 0.093, and the dossier's 10Y-2Y line separately reads +0.01%; the two are on unreconciled bases but both are near flat. VIX is 20.81 and the OECD turning-point indicator DEUREC is not active.
- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Euro-area credit-cycle series: ICE BofA Euro High Yield OAS or iTraxx Crossover spread, plus the ECB Bank Lending Survey credit-standards balance, as  (UNAVAILABLE)
- {"data": "German/euro-area business inventories or inventory-to-sales ratio (e.g. Destatis or Eurostat inventory series, Ifo inventory assessment) as published  (UNAVAILABLE)
- {"data": "Measured industry demand series for digital advertising: quarterly programmatic/digital ad-spend growth (e.g. IAB/PwC Adspend, eMarketer, or the Group (MISSING)

### Factor 2 -- his section 3.2

*Homm's question:* What are the demographics of the relevant market, and how do they affect demand?

*The engine's step:* Demographics of the Market -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Both end-markets are in a growth phase, with demand still outgrowing supply, and are not saturated. The evidence:
- The filing cites forecast CAGRs of 8% for games and 15% for digital advertising.
- The pandemic broadened the gaming population to more women and 45+ players.
- The engine's internet-penetration proxy is accelerating (+6.20 pp against a 3.17 pp 10-year mean).
The secular trend is real, with ad-tech as the faster leg, but ad budgets are partly in a cyclical rebound.

Several questions remain open:
- No absolute addressable-market size and no income or payer breakdown.
- On cultural preferences, only a Western-focused anime/fantasy MMO catalogue.
- The CAGR forecasts are unsourced.
- The proxy is world-level and likely pandemic-inflated, while the group's revenue geography is undisclosed. Games is focused on Europe and North America, and Media also operates in China, India, Brazil, Japan and Korea.
- The effect of cookie/IDFA deprecation on the ad-tech half is unresolved.

Whether the company's 36% Q2 2021 organic growth, which excludes acquisitions, means it is outgrowing its markets cannot be judged from the dossier. The only market figures are forward three-year forecasts, not realised growth on the same basis.

**Evidence it rests on**

- P4: The H1 2021 report gives market growth forecasts of +8% CAGR for Games and +15% CAGR for Digital Advertising over the next 3 years. It names no source, and both are forecasts, not results. The engine's TECH proxy points the same way. World internet penetration rose +6.20 pp YoY at the latest point-in-time reading, flagged ACCELERATING against 2.7 three years ago and 2.5 five years ago, with a 10-year mean of 3.17 pp/yr. The two series cannot be compared numerically: one is a market revenue CAGR, the other a percentage-point change in user penetration. The company's own growth is on a different basis again. FY2020 segment revenue grew 74% in Games (EUR 75.2m vs EUR 43.1m) and 59% in Media (EUR 65.0m vs EUR 40.8m), both including acquisitions. Q2 2021 group organic growth was 36%, a realised one-quarter year-on-year figure that excludes M&A. The filing gives no realised market growth figure for 2020 or 2021 to set against either.
- P5: The annual report says the pandemic accelerated a broadening of gaming demographics, with more women and players aged 45+ entering. It also says games acted as a social platform and community during a heavily restricted social life. The H1 2021 report adds that new gamers from Q2 2020 behaved normally afterwards, which produced a structural revenue uplift in later quarters. Neither report quantifies the age, gender or income mix of players or payers.
- P6: The latest proxy reading (+6.20 pp) is nearly double its 10-year mean (3.17 pp) and more than double the readings from 3 and 5 years ago (2.7 and 2.5). The annual report ties 2020 usage gains to lockdowns and cites time spent with technology and media up 6.5% in 2020, without naming a source. The proxy is a WORLD series, and the group's footprint is only partly Western:
- Games markets to customers 'with the focus being on Europe and North America' and serves Asia only through license partners.
- Of 660 average employees, 472 are in Germany and 108 in North America.
- The Media segment (46% of FY2020 revenue) has subsidiaries in China (PubNative China WFOE, AppLift Shanghai), India, Brazil, Japan and South Korea, with 10, 11, 15, 3 and 1 average employees respectively.
- Media launched operations in Brazil in Q2 2021, citing eMarketer's expectation that LATAM digital ad spend grows 15% in 2021.
The filing gives no revenue by region and states that the Group does not use geographical information for internal controlling.
- P4: The annual report's outlook says 2021-2022 bring material changes to privacy regulation: the elimination of third-party browser cookies and identifiers. The H1 2021 report says the industry is fast adapting to Apple's IDFA deprecation and Google's proposed cookie deprecation. The company's responses are the ATOM launch and the Beemray acquisition. Media was 46% of FY2020 revenue (EUR 65.0m of EUR 140.2m) and 49% of H1 2021 revenue (EUR 53.6m of EUR 109.0m).
- P5: The H1 2021 report says COVID-19 hit the mobile advertising market and that the industry now has tailwinds from reopening and returning marketing budgets. The annual report names travel as a vertical with paused budgets. The macro backdrop at the analysis date is real GDP +9.4% YoY and CPI +3.9% YoY. Media revenue rose 159% YoY in Q2 2021, including the LKQD acquisition, from a depressed Q2 2020 base of EUR 11.2m.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Item 1: Business

**It lacked**

- {"data": "Newzoo Global Games Market Report 2021: games revenue by region (Europe, North America, Asia, Latin America) and by platform (PC, mobile, console), 20 (MISSING)
- {"data": "Digital and programmatic ad spend for Europe, North America and Latin America, including the mobile in-app share, 2018-2024 (IAB Europe AdEx Benchmark (MISSING)
- {"data": "Player demographics for Europe and North America by age, gender and household income, split payer vs non-payer (ISFE Key Facts 2020, ESA Essential Fac (MISSING)

### Factor 3 -- his section 3.3

*Homm's question:* Where is money flowing now and in the near future?

*The engine's step:* Money Flows & Valuation Multiples -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The evidence answers Homm's intermediation and re-rating questions more firmly than his flow questions. Money is demonstrably flowing into this niche's consolidators: an oversubscribed EUR 150m bond tap at 102% of par, Oaktree's ~9% stake, and the Smaato deal at EUR 140m EV. Meanwhile Apple and Google are reintermediating the ad-tech chain, which favours first-party-data owners and squeezes pure middlemen. Industry multiples are high (peer median 51.6x vs S&P 34.7x at a -1.01% real yield), so a sector de-rating is likelier than a re-rating, and Homm's favourable condition fails on the multiple leg. Still open: the sector ETF's actual fund flows (the UCITS fund EXV3.DE files no N-PORT, and only a +9.90pp price lead over SPY is measured), M2 and hence the liquidity composite, and industry-wide M&A and PE/VC volumes, for which the dossier offers only the company's own deals.

**Evidence it rests on**

- P7: The monetary backdrop is accommodative but only half-measured. The dossier's policy-rate reading is -0.50%, with a year-on-year change of +0.00pp. It is labelled Fed Funds, but no US Fed funds setting has been negative, so it is read here only as an unchanged, sub-zero policy rate. The 10Y TIPS real yield is -1.01%, CPI inflation is 3.9% and the commodity input index is +19.9% YoY. M2 YoY reads UNAVAILABLE, so the engine's liquidity composite is UNAVAILABLE. Against this backdrop the industry peer median trailing P/E is 51.62x (CRM 105.0x, INTU 74.3x, ADBE 56.8x, ROP 46.5x, ADP 32.7x, SSNC 26.1x). The S&P 500 trailing P/E is 34.7x on Shiller's basis and the Shiller CAPE is 38.0x. That is a premium of about 49% on two trailing-earnings bases whose periods differ by roughly a quarter. The peer set is US application software. None of the six is an ad-tech platform or a games publisher, the two businesses behind the company's FY2020 revenue (Games 75.2 mEUR, Media 65.0 mEUR).
- P8: Fund flows, the measure Homm's question asks for, are UNAVAILABLE. The sector ETF EXV3.DE is a European UCITS fund and files no SEC Form N-PORT. Neither its latest-quarter inflow or outflow nor its flow rank among sector ETFs can be stated. No flow quarter exists, so its age on the 2021-09-17 analysis date cannot be given either. What is measured is price performance: EXV3.DE returned +33.3% over one year against +23.4% for SPY, an outperformance of +9.90pp.
- P9: Corporate-transaction activity in the company's niche is high, and asset prices are low.
- **Smaato (H1 2021 report):** signed at an agreed Enterprise Value of EUR 140 million, against expected 2021 revenues of EUR 39 million and expected adj. EBITDA of EUR 13 million. That is about 3.6x revenue and 10.8x adj. EBITDA, both forward and adjusted. The seller is a financial investor, Shanghai Qiugu Investment Partnership.
- **LKQD (annual report):** a US video platform reaching over 200 million monthly users, bought from Nexstar for kUSD 3,000 (kUSD 3,789 total consideration in the H1 purchase price allocation).
- **KingsIsle:** a fixed USD 126 million plus up to USD 84 million in earn-outs.
- **Funding:** more than 270 mEUR of equity and debt raised in Q2 2021. This included a strongly oversubscribed EUR 150 million bond tap priced at 102% of par. In January, funds advised by Oaktree took about 9% at EUR 2.14.

The ~10.8x EV/forward adj. EBITDA cannot be set against the listed peers' 51.6x trailing GAAP P/E, because the metric, the period and the earnings basis all differ.
- P4: The Directors' Report dates a structural change in the ad-tech value chain to 2021-2022, with material changes to privacy regulation and the elimination of third-party browser cookies and identifiers. The H1 2021 report records Apple's deprecation of its IDFA identifier, after which iOS publishers need user consent before gathering audience data. The company's response is to pair first-party inventory with privacy-first targeting assets. Its Games segment offers more than 10 MMOs and over 5,000 casual games. In 2021 it bought the Beemray contextual data platform and launched its ATOM on-device targeting technology. The Media segment's adj. EBITDA margin rose to 16% in Q2 2021 from 11% in Q2 2020, on the same segment and adjusted basis.
- P5: In programmatic advertising the intermediary pre-finances the chain. The H1 2021 report states that, in line with market standard, advertisers pay later than the publisher side is paid, and it attributes the group's working-capital drain mainly to Media growth.
- **Media segment:** revenue grew 159% in Q2 2021, from 11.2 to 29.1 mEUR.
- **Consolidated group:** the cash-flow statement covers both Games and Media. Working capital absorbed 8.7 mEUR in Q2 2021 against 2.1 mEUR in Q2 2020, while group revenue rose 90% to 57.1 mEUR. Group operating cash flow fell from 15.9 mEUR before working-capital changes to 7.2 mEUR after, against group adj. EBITDA of 15.3 mEUR. Group trade and other receivables rose from 46.1 mEUR (31 Dec 2020) to 55.3 mEUR (30 Jun 2021).
- **No segment split:** no segment cash flow or receivables split is disclosed. Media's own cash conversion therefore cannot be measured, and only the company's attribution ties the drain to Media.
- **Credit risk:** the annual report shows credit risk also lands on the intermediary. It booked a kEUR 2,090 expected-credit-loss charge in the Media segment for 2020 and raised expected-loss rates in each bucket up to 6 months overdue because of COVID-19.

**Sources**

- Yahoo Finance Sector ETF (EXV3.DE) -- DERIVED_METRIC (computed by this engine, not quoted): The monetary backdrop is accommodative but only half-measured. The dossier's policy-rate reading is -0.50%, with a year-on-year change of +0.00pp. It is labelled Fed Funds, but no US Fed funds setting has been negative, so it is read here only as an unchanged, sub-zero policy rate. The 10Y TIPS real yield is -1.01%, CPI inflation is 3.9% and the commodity input index is +19.9% YoY. M2 YoY reads UNAVAILABLE, so the engine's liquidity composite is UNAVAILABLE. Against this backdrop the industry peer median trailing P/E is 51.62x (CRM 105.0x, INTU 74.3x, ADBE 56.8x, ROP 46.5x, ADP 32.7x, SSNC 26.1x). The S&P 500 trailing P/E is 34.7x on Shiller's basis and the Shiller CAPE is 38.0x. That is a premium of about 49% on two trailing-earnings bases whose periods differ by roughly a quarter. The peer set is US application software. None of the six is an ad-tech platform or a games publisher, the two businesses behind the company's FY2020 revenue (Games 75.2 mEUR, Media 65.0 mEUR).
- Yahoo Finance S&P 500 ETF (SPY) -- DERIVED_METRIC (computed by this engine, not quoted): Fund flows, the measure Homm's question asks for, are UNAVAILABLE. The sector ETF EXV3.DE is a European UCITS fund and files no SEC Form N-PORT. Neither its latest-quarter inflow or outflow nor its flow rank among sector ETFs can be stated. No flow quarter exists, so its age on the 2021-09-17 analysis date cannot be given either. What is measured is price performance: EXV3.DE returned +33.3% over one year against +23.4% for SPY, an outperformance of +9.90pp.
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Quarterly net fund flows (Q2-Q3 2021) for EXV3.DE and the other European sector UCITS ETFs (e.g. issuer or Morningstar/EPFR flow data), with a flow ra (UNAVAILABLE)
- {"data": "Trailing P/E and EV/EBITDA for a listed ad-tech and games-publisher peer set (e.g. The Trade Desk, Magnite, PubMatic, Digital Turbine, Embracer, Still (MISSING)
- {"data": "Industry-wide ad-tech and games M&A, PE and VC deal volume and multiples for 2020-H1 2021 (e.g. PitchBook or LUMA Partners ad-tech market reports)", " (MISSING)

### Factor 4 -- his section 3.4

*Homm's question:* What are the industry's core correlations, and how do they affect my investment?

*The engine's step:* Key Correlations (Macro Drivers) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

EXV3.DE shows weak macro participation (average |corr| 0.171; product -0.019 for the SHORT), so the expansion (favourability +0.60, real GDP +9.4%) is only a faint headwind to a short. Its strongest links, +0.278 to the 10Y yield and -0.288 to consumer sentiment, look like artefacts of the reflation and pandemic window. They are the two correlations most likely to break as real yields (-1.01) and lockdown-driven gaming demand normalise. At company level, its roughly EUR 270m of bonds float at EURIBOR+5.75% and its growth relies on liquidity-funded M&A, so its rate and liquidity exposure exceeds the sector proxy. Its ad-tech half gains from reopening budgets, but in 2020 its media revenue dipped only in April, so a macro downturn is not a dependable way for the short to pay. Four things stay open: current M2 growth, the direction of sentiment, the bond's floor and hedge terms, and whether the share tracks EXV3.DE at all.

**Evidence it rests on**

- P10: Over the trailing 60 months, the engine-measured correlations of the sector ETF EXV3.DE with five macro drivers are all weak: GDP +0.021, M2 +0.206, CPI -0.064, consumer sentiment -0.288 and 10Y yield +0.278. Average absolute correlation is 0.171 and the net signed average is +0.031. The backdrop is favourable but well short of the scale's maximum: the regime reads EXPANSION at +0.60 on a -1..+1 scale, real GDP is +9.4% YoY and CPI is 3.9% YoY. The measured product of participation × backdrop × direction for a SHORT is only -0.019 (WEAK_PARTICIPATION_EITHER_WAY).
- P11: The sector's strongest positive link is to the 10Y yield: correlation +0.278 (beta +6.845). The rate backdrop is very loose but under pressure:
- the 10Y TIPS real yield is -1.01;
- CPI is 3.9%;
- the dossier's policy-rate reading is -0.50%;
- the Shiller CAPE is 38.0x;
- the US Software-Application peer median P/E is 51.6x.

The company's own debt floats. The bond was placed at '3-months-EURIBOR plus 5.75%'. The H1 2021 report shows the bond's framework raised to EUR 350m, with EUR 80m + 40m + 150m now placed, plus the EUR 25m 7% bond. The annual report judged the interest-rate exposure benign.
- P12: The sector's strongest negative link is to consumer sentiment: correlation -0.288 (beta -0.323), so sector returns rose as sentiment fell. The company's filing ties its consumer business to the pandemic. In the H1 2021 report:
- games net revenue rose to 28.0 mEUR in Q2 2021 from 18.8 mEUR in Q2 2020 (+49%), including the acquired KingsIsle;
- group organic growth was 36% in Q2 2021;
- management states the new 2020 gamers 'showed a normal behavior resulting in a structural revenue uplift'.
- P4: About half the company's revenue is advertising technology:
- Media revenue was 65.0 mEUR of 140.2 mEUR in FY2020 (46%).
- In H1 2021 it was 53.6 mEUR of 109.0 mEUR (49%), up from 23.8 mEUR in H1 2020 (+125%).
- In Q2 2021 media revenue rose 159% to 29.1 mEUR.
- The media segment's adjusted EBITDA margin rose to 16% from 11% in Q2 2020, on the same segment-adjusted basis in both periods.

In the one downturn the filing records, the pandemic shock of 2020, media revenue fell only briefly in April 2020. Full-year media revenue then rose to kEUR 65,032 from kEUR 40,761. That growth includes the Verve Group Media Wireless asset deal (January 2020) and Platform 161 (July 2020), and the dossier gives no organic 2020 media figure, so the 2020 resilience cannot be split into organic and acquired parts. The sector ETF's GDP correlation is +0.021.
- P5: The sector's correlation with money supply is +0.206 (beta +0.133). The current M2 growth rate reads UNAVAILABLE in the dossier. The company's buy-and-build model depends on open capital markets. In H1 2021 it:
- placed a EUR 40m bond tap at 100.75% and a EUR 150m tap at 102% of par;
- completed equity issues, including EUR 25m from Oaktree at EUR 2.14 and about 90 mEUR in May;
- signed a EUR 30m RCF.

As a result, cash rose to 246.1 mEUR from 46.3 mEUR, and share capital rose to kEUR 149,680 from kEUR 117,074. These funds back KingsIsle (USD 126m plus up to USD 84m earn-out) and Smaato (EV EUR 140m).

**Sources**

- Yahoo Finance Sector ETF Monthly Returns (EXV3.DE) -- DERIVED_METRIC (computed by this engine, not quoted): Over the trailing 60 months, the engine-measured correlations of the sector ETF EXV3.DE with five macro drivers are all weak: GDP +0.021, M2 +0.206, CPI -0.064, consumer sentiment -0.288 and 10Y yield +0.278. Average absolute correlation is 0.171 and the net signed average is +0.031. The backdrop is favourable but well short of the scale's maximum: the regime reads EXPANSION at +0.60 on a -1..+1 scale, real GDP is +9.4% YoY and CPI is 3.9% YoY. The measured product of participation × backdrop × direction for a SHORT is only -0.019 (WEAK_PARTICIPATION_EITHER_WAY).
- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 1: Business

**It lacked**

- {"data": "M2 money supply YoY at 2021-09-17 (FRED M2SL, or ECB M3 for the euro area)", "question": "Wie stark korreliert die Branche mit der Geldmenge am Markt? (UNAVAILABLE)
- {"data": "Consumer sentiment level and 6-month trend at the analysis date (FRED UMCSENT and EU Commission consumer confidence indicator)", "question": "Kann es  (MISSING)
- {"data": "Terms and conditions of bond SE0015194527 (EURIBOR floor, interest-rate hedges), plus a company-level regression of the share against EXV3.DE and the  (MISSING)

### Factor 5 -- his section 3.5

*Homm's question:* Where do the core macroeconomic band ranges stand, and how do they affect my industry?

*The engine's step:* Key Bandranges & Mean Reversion -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The evidence establishes a WEAK top-down backdrop. Shiller CAPE (37.97x, z +2.96) and Q-ratio (1.72x, z +2.81) are at genuine extremes. With the policy-rate band (z -1.26) and dividend yield (1.32%, z -1.35), which are stretched but less extreme, they produce a signed composite of +2.096 (RICHLY_VALUED, n=4/5). Measured separately from that composite, the industry P/S of 9.75x sits at the maximum of its 6-year range after rising every year since 2016. With CPI at 3.9% and the real 10Y at -1.01%, the rate band is the plausible channel through which mean reversion bites, over roughly 12-24 months. It would hit this industry's debt- and equity-funded, EURIBOR-linked consolidation and its reopening-driven ad demand at the same time, although the company's own +159% Media growth is mostly acquired perimeter and cannot measure that cyclical effect. The step leaves open the Buffett ratio (UNAVAILABLE), the euro policy-rate band relevant to the company, and the P/S range of the actual games and ad-tech industry, since the engine's peer set is US application software.

**Evidence it rests on**

- P13: Two of the market-wide valuation gauges are at genuine extremes rather than merely elevated. Shiller CAPE is 37.97x (z = +2.96) and Tobin's Q is 1.72x (z = +2.81). Both are close to three standard deviations above their own historical means and far outside the +/-1 SD band of the course methodology. The S&P 500 trailing P/E is 34.7x (August 2021 price over as-reported earnings to March 2021). The Buffett ratio is UNAVAILABLE, so only 4 of 5 inputs feed the signed composite z of +2.096 (RICHLY_VALUED).
- P14: The rate and yield bandranges are stretched but not extreme. The engine's FED_FUNDS_BAND reads -0.50% (z = -1.26) and the 10Y TIPS real yield is -1.01% (DFII10). CPI inflation runs at 3.9% YoY, real GDP growth at 9.4%, and the commodity input index at +19.9% YoY. The S&P 500 dividend yield is 1.32%, z = -1.35 against its last 30 years. That is near the low, rich end of its range, but about half as far from the mean as CAPE and Q.
- P15: The industry P/S band is at its maximum. The peer set's median P/S is 9.75x in fiscal 2021, at the 100th percentile of its 6-year range, and it rose in every year: 4.91x (2016), 6.20x, 6.60x, 6.87x, 8.47x (2020), 9.75x (2021). The peer set is US large-cap application software (CRM, ADP, ADBE, UBER, INTU, ROP, SSNC). The company's own cost structure differs: purchased services were kEUR 77,620 against revenue of kEUR 140,220 in FY2020, about 55% of revenue, which reflects pass-through ad-tech and games revenue. Management frames its markets on growth (see quote).
- P4: The low-rate extreme reaches this industry's consolidation as cheap floating-rate debt, and the company's own risk assessment assumes the extreme persists. Its 2020 bond carries a coupon described as '3-months-EURIBOR plus 5.75%'. In H1 2021 it added EUR 40m (March tap, priced at 100.75%) and EUR 150m (June, priced at 102% of par) under its 'senior secured floating rate callable bonds', with the framework raised to EUR 350m. It also raised about EUR 115m in equity: the EUR 25m Oaktree directed issue in January and about EUR 90m in the May directed issue, booked as kEUR 109,338 of capital increases in the H1 statement of changes in equity. It reports more than 270 mEUR of free liquidity to 'execute on our M&A pipeline'. On rate risk, the notes state the quoted judgement.
- P5: The macro demand readings are at a cyclical high: real GDP growth of 9.4% YoY, CPI of 3.9% and a commodity input index up +19.9% YoY. For the digital-advertising industry, the half-year report attributes H1 2021 growth to reopening and returning marketing budgets (see quote). The company's own Media figures cannot isolate that industry effect. Segment revenue rose to 29.1 mEUR in Q2 2021 from 11.2 mEUR in Q2 2020 (+159%), but the Q2 2021 perimeter includes Platform 161 (acquired 13 July 2020) and LKQD (acquired 4 January 2021), neither of which is in the Q2 2020 base. The 36% organic growth is disclosed only for the group, not for the segment. Nor was the base a deep trough. The annual report says Media revenues 'drop only for a short time in April 2020' and since then 'outperformed all forecasts and planning'. On the same segment basis, Q2 2020 (11.2 mEUR) was only about 11% below Q1 2020 (H1 2020 of 23.8 less Q2 gives about 12.6 mEUR).

**Sources**

- Yale/Shiller CAPE Database + FRED Financial Accounts (Z1) Q-Ratio -- DERIVED_METRIC (computed by this engine, not quoted): Two of the market-wide valuation gauges are at genuine extremes rather than merely elevated. Shiller CAPE is 37.97x (z = +2.96) and Tobin's Q is 1.72x (z = +2.81). Both are close to three standard deviations above their own historical means and far outside the +/-1 SD band of the course methodology. The S&P 500 trailing P/E is 34.7x (August 2021 price over as-reported earnings to March 2021). The Buffett ratio is UNAVAILABLE, so only 4 of 5 inputs feed the signed composite z of +2.096 (RICHLY_VALUED).
- FRED DDDM01USA156NWDB Buffett-Ratio + FRED FEDFUNDS Band -- DERIVED_METRIC (computed by this engine, not quoted): The rate and yield bandranges are stretched but not extreme. The engine's FED_FUNDS_BAND reads -0.50% (z = -1.26) and the 10Y TIPS real yield is -1.01% (DFII10). CPI inflation runs at 3.9% YoY, real GDP growth at 9.4%, and the commodity input index at +19.9% YoY. The S&P 500 dividend yield is 1.32%, z = -1.35 against its last 30 years. That is near the low, rich end of its range, but about half as far from the mean as CAPE and Q.
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Buffett indicator: total US equity market capitalisation (e.g. Wilshire 5000 full-cap) divided by nominal GDP from FRED, with its historical mean and  (UNAVAILABLE)
- {"data": "ECB deposit facility rate and 3-month EURIBOR history with long-run mean and standard deviation. The company is euro-domiciled and its bond coupon is  (MISSING)
- {"data": "Filed P/S by fiscal year for listed games publishers and programmatic ad-tech peers (e.g. supply-side and demand-side platforms) over a window longer  (MISSING)

### Factor 6 -- his section 3.6

*Homm's question:* What are the real core success factors of the industry, the sector or the local economy?

*The engine's step:* Key Industry Success Factors -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The decisive industry success factor over Homm's short-to-medium horizon is the cyclical return of advertiser budgets to programmatic channels (industry category, positive). It shows in the 11%-to-16% Media margin expansion, and its next test is the Q3 2021 report. Games carry positive but slower momentum (company-cited +8% vs +15% market CAGR): management reports strong organic games growth in Q2 2021 against the peak COVID comparable, but no segment organic figure verifies it. Privacy-driven identifier loss (politics/regulation) decides who captures ad-tech growth, though its net direction rests on a management claim. The consolidation model runs on low-rate EUR floating funding (3M EURIBOR + 5.75%) that is exposed to an ECB/EURIBOR turn. The weaker EUR (-1.79% broad) is a translation-only tailwind, and a Smaato slip would cost about 14 mEUR of 2021 guidance. Left open: the peer set does not represent games or ad-tech; EU political evidence, the EURIBOR path, the cookie-deprecation date and games segment organic growth are all absent from the dossier.

**Evidence it rests on**

- P16: INDUSTRY (programmatic digital advertising) is the decisive category. The interim report states the industry-level recovery directly: the mobile ad market, hit by COVID-19, is 'feeling strong tailwinds' from reopening and returning marketing budgets. The company is one member of that industry. Its Media segment revenue was 29.1 mEUR in Q2 2021 against 11.2 mEUR in Q2 2020 (+159%), and Media adj. EBITDA margin rose from 11% to 16%. Group organic growth was 36% in Q2 2021. On the consolidated IFRS basis of the annual report, FY2020 Media revenue was kEUR 65,032 against kEUR 40,761 in FY2019 (+59.5%). The Q2 2021 figure includes the January 2021 LKQD acquisition, so segment-level organic growth cannot be separated out.
- P17: POLITICS / REGULATION. The annual report names the 2021-2022 privacy changes as the defining ad-tech development: the elimination of third-party browser cookies and identifiers. Management asserts this threatens advertisers that rely on third-party data and gives 'first-party data owners' an edge. The interim report records two responses. One is the release of the on-device targeting product ATOM after Apple's IDFA deprecation. The other is the acquisition of the Beemray contextual data platform. The Q2 2021 Media margin of 16% was earned after the IDFA changes were introduced. The engine's politics measure reads UNAVAILABLE (US-federal sources only), and the dossier contains no EU regulatory series.
- P18: SECTOR. The engine's 'Software - Application' peer set decelerated: median revenue growth was +3.0% against +23.7% the prior year (-20.7pp), with a 39.8pp spread from INTU +25.4% to UBER -14.3%. None of the seven peers (ADBE, ADP, CRM, INTU, ROP, SSNC, UBER) is a games publisher or a programmatic SSP/DSP operator. UBER's -14.3% reflects pandemic mobility, not software. This median therefore does not represent the business under analysis, and its fiscal-year GAAP growth is not comparable to the company's quarterly organic 36%. The filing gives the two representative sub-industries different forecast growth rates: Games +8% CAGR and Digital Advertising +15% CAGR over three years. FY2020 Games revenue grew +74% (kEUR 75,188 vs 43,132) on the COVID boost. For Q2 2021 the interim report states that 'revenue growth in Q2 benefited from strong organic growth across our portfolio of Games due to game launches and content updates'. It also describes Q2 2020 as having 'exceptionally strong numbers' from COVID, and says the 2020 new gamers produced 'a structural revenue uplift in the quarters thereafter'. Reported Q2 2021 Games revenue rose +49% (28.0 vs 18.8 mEUR), but that figure includes KingsIsle (acquired January 2021) and freenet digital (consolidated from 1 October 2020). No segment-level organic games rate is disclosed.
- P4: COUNTRY / MONETARY. Both industries are consolidating through buy-and-build; the company states it has acquired more than 30 companies and assets in 6 years. That consolidation is financed in EUR on a floating base. The senior secured bond pays 3-months-EURIBOR plus 5.75% and now stands at 270 mEUR nominal (80 + 40 + 150) under a 350 mEUR framework. Its taps were priced above par: 100.75% in March 2021 and 102% in June 2021. An unsecured 30 mEUR RCF carries 3.875%. The filing judges interest risk low 'due to the current low-interest phase'. The dossier holds no EURIBOR series and no euro-area real-rate series. Its only real-rate reading, the 10Y TIPS yield of -1.01% (FRED DFII10), is a US Treasury yield and does not price this EUR funding, so it is not used as evidence here. The Smaato deal is priced at 140 mEUR enterprise value against an expected 13 mEUR 2021 adj. EBITDA (~10.8x). Its closing is subject to 'any regulatory approvals', and the seller is Shanghai-based (Shanghai Qiugu Investment Partnership). The dossier's macro readings show inflation pressure: CPI +3.9% YoY and global commodity inputs +19.9% YoY.
- P5: CURRENCY. The EUR broad effective exchange rate (BIS, NBXMBIS) fell to 107.07 in August 2021 from 109.02 in August 2020 (-1.79%). The company reports in EUR and names the US dollar as its largest translation exposure. Bilaterally, the EUR/USD closing rate moved from 1.1234 at year-end 2019 to 1.2271 at year-end 2020 (EUR +9.2%). In line with that move, FY2020 OCI showed a translation loss of kEUR -3,739; H1 2021 shows a translation gain of kEUR +988. The January 2021 KingsIsle deal carries a USD 126m fixed price plus up to USD 84m in earn-out payments that depend on 2021 revenues. The dossier does not give the bilateral EUR/USD move for August 2020 to August 2021; the BIS broad index is only a proxy for it.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Item 1: Business

**It lacked**

- {"data": "Quarterly global and European programmatic / mobile ad-spend series 2019-2021 (e.g. IAB Europe AdEx or eMarketer programmatic spend), including travel (MISSING)
- {"data": "Point-in-time revenue growth for a representative peer set of programmatic ad-tech (e.g. The Trade Desk, Magnite, PubMatic, Digital Turbine) and games (MISSING)
- {"data": "EU privacy-regulation timeline and enforcement actions on ad-tech (ePrivacy Regulation status, GDPR rulings on consent frameworks) and Google's dated  (UNAVAILABLE)

### Factor 7 -- his section 3.7

*Homm's question:* How high is my risk-reward ratio on a top-down basis?

*The engine's step:* Macro Risk-Reward (CRV-Macro) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Top-down, the evidence shows an expensive market (CAPE 38.0x, trailing P/E 34.7x) in strong expansion (GDP +9.4%), held up by a -1.01% real yield. The VIX at 20.8 signals nervousness, not a crash. Roughly half the company's revenue comes from offensive ad-tech, which the filing shows is riding returning ad budgets, while the company reports a structural uplift rather than a reversal on the Games side. The measured beta of 0.71 therefore understates exposure to a real downturn, but the current regime is a tailwind rather than a headwind. Probability-weighted scenarios give the SHORT a top-down CRV of only about 0.8:1, consistent with the engine's -0.60 payoff. Only a rise in real yields or rates, which now act on about EUR 270 million of floating-rate debt, would make the macro side favour the short. The crash drawdown can be bracketed but not pinned down: from about -14% (beta-driven) to -78% (full retracement to the 52-week low). The dossier lacks euro-area rates, a recession probability and the basis of the beta.

**Evidence it rests on**

- P19: Market indicators at 2021-09-17: Shiller CAPE 38.0x, S&P 500 trailing P/E 34.7x, CBOE VIX 20.8 (engine label ELEVATED_DANGER), 10Y TIPS real yield -1.01%, CPI +3.9% YoY, global commodity input index +19.9% YoY, real GDP +9.4% YoY. The measured 10Y-2Y spread is +0.01%.
- P20: The engine measures beta at 0.71 (DEFENSIVE) for a Technology / Software - Application name. Roughly half the revenue base is advertising, though. In H1 2021 Games net revenue was 55.4 mEUR and Media (ad-tech) net revenue was 53.6 mEUR, both reported at segment level. The annual report records that Media revenue dipped when the 2020 shock hit. Over 52 weeks the share ranged from EUR 1.23 to EUR 6.51, and it now trades at EUR 5.61, about 4.6x its low.
- P21: The half-year report, published 2021-08-31, shows Media segment Q2 2021 net revenue of 29.1 mEUR against 11.2 mEUR in Q2 2020 (+159%, reported, including the LKQD acquisition). Media adjusted EBITDA margin rose to 16% from 11%. Games Q2 2021 net revenue was 28.0 mEUR against 18.8 mEUR (+49%, reported, including KingsIsle). Group organic growth was 36%. The sector ETF EXV3.DE returned +33.3% over one year. The annual report says that for Games, Covid-19 was a true boost. The half-year report says the Covid-era new gamers 'showed a normal behavior resulting in a structural revenue uplift in the quarters thereafter.'
- P4: The 10Y TIPS real yield is -1.01% and CPI is +3.9%. The company's senior secured bond pays 3-months-EURIBOR plus 5.75%. Its size developed as follows:
- EUR 80 million at 31 December 2020.
- EUR 120 million after the EUR 40 million tap of 24 March 2021, before the annual report was approved on 28 April 2021.
- A framework raised to EUR 350 million, with EUR 80 million still available after the June 2021 EUR 150 million tap. That implies about EUR 270 million placed.
The annual report rates interest risk as low. The industry's largest peers trade at a median 51.6x P/E.
- P5: Price is EUR 5.61 against a 52-week range of EUR 1.23 to EUR 6.51. Beta is 0.71, VIX 20.8, CAPE 38.0x, and the macro regime is EXPANSION with favourability +0.60.

**Sources**

- CBOE Volatility Index (^VIX) -- DERIVED_METRIC (computed by this engine, not quoted): Market indicators at 2021-09-17: Shiller CAPE 38.0x, S&P 500 trailing P/E 34.7x, CBOE VIX 20.8 (engine label ELEVATED_DANGER), 10Y TIPS real yield -1.01%, CPI +3.9% YoY, global commodity input index +19.9% YoY, real GDP +9.4% YoY. The measured 10Y-2Y spread is +0.01%.
- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "3-month EURIBOR, euro-area 10Y real yield and euro-area HICP at 2021-09-17", "question": "Wie interpretiere ich die Marktindikatoren? The company is M (MISSING)
- {"data": "Recession probability (e.g. NY Fed yield-curve recession probability) at the analysis date", "question": "Besteht das Risiko einer Korrektur oder gar  (UNAVAILABLE)
- {"data": "The benchmark index, regression window and R-squared behind the measured beta of 0.71, plus the share's 1Y realized volatility", "question": "Wie hoch (MISSING)

### Factor 8 -- his section 3.8

*Homm's question:* What is the current macroeconomic trend, and how does it affect my industry?

*The engine's step:* Global Cost Trends (Input Squeeze) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Central banks clearly shape the macro regime: the policy rate is at -0.50% and asset purchases are still expanding (+27.31% YoY), so further easing can only come through the balance sheet. For this industry that is currently virtuous. It funded EUR 270m of floating-rate bonds priced at or above par, plus equity raises, behind the roll-up (KingsIsle and LKQD closed; Smaato signed, closing pending). The weighted input-cost composite is UNAVAILABLE. The filing shows a cost base of purchased digital services (55.4% of revenue) and labour (28.2%) with no material line, so the +19.87% PPIACO print is largely irrelevant. Rates and financing are the strongest effect. Next come share-price-linked labour cost (phantom shares and an ESOP charge that runs through reported EBITDA but is adjusted out of adj. EBITDA, plus about 10% potential dilution) and the unhedged USD earn-out liability. The filing itself rates the effect of a 10% euro rise on translated profit and equity as not fundamental. Over the coming year, CPI of 3.9% and commodity inflation against a floor policy rate point toward normalisation. The floating EURIBOR coupon, the rising leverage target and the share-price-linked labour cost are the channels through which the trend could turn from virtuous to vicious. Four questions remain unanswered: the zombie-firm share, any EURIBOR floor, the German wage trend and the contractual pass-through share.

**Evidence it rests on**

- P22: Central banks are actively setting the price of money. The dossier labels the DE-series policy rate 'Fed Funds Rate' at -0.50%, but that level is the euro-area deposit rate. Central-bank total assets are up 27.31% YoY, the 10Y TIPS real yield is -1.01, the Shiller CAPE is 38.0x and the Software-Application peer median P/E is 51.6x. The company's own debt cost followed the same path: its weighted average effective interest rate on bonds fell from 10.5% (2019) to 6.1% (2020). The new EUR 80m senior secured bond pays 3-month EURIBOR plus 5.75%. By 30 June 2021 that bond had been tapped to EUR 270m outstanding, leaving EUR 80m of a EUR 350m framework. The June EUR 150m tap priced at 102% of par, and an unsecured EUR 30m RCF was signed at 3.875%. The filing rates its interest-rate risk as low only because rates are low.
- P23: Currency is an unhedged cost channel, but the filing itself rates its effect on profit as not fundamental.

FY2020 figures:
- Currency exchange expenses rose to kEUR 3,827 (2019: kEUR 1,119). The filing attributes the rise to USD/EUR volatility.
- Exchange gains were kEUR 3,180, so the net transaction-FX loss was about kEUR 647, or roughly 2.4% of reported EBITDA of kEUR 26,549.
- Translation of foreign operations went through OCI, not profit: kEUR -3,739, about 2.1% of total equity of kEUR 176,845.
- The EUR/USD closing rate moved from 1.12340 to 1.2271, a euro gain of about 9.2%.

The filing states 'there was no hedging of currency', because the US subsidiaries generate income and expenses in USD. It also states that a 10% euro rise would have no fundamental effect on equity or on profit or loss.

After year-end, USD exposure grew through two closed acquisitions: KingsIsle (USD 126m fixed price plus up to USD 84m earn-out on 2021 revenues) and LKQD (kUSD 3,789). Smaato (EUR 140m enterprise value, San Francisco/Hamburg) was only signed on 13 July 2021. Its closing was still pending and expected within two months, with first-time consolidation planned for 1 October 2021.
- P24: Wage costs are rising, but the series that measures them fits this company poorly. The engine's labour term is US ECI at +2.84% YoY, yet 472 of the company's 660 average employees (about 72%) are in Germany, against 108 in North America, and the dossier has no German wage series.

Personnel cost as a share of revenue:
- FY2020 employee benefits were kEUR 39,572, or 28.2% of revenue (2019: 32.6%).
- On the same interim basis, personnel expense was 24.6% of revenue in H1 2021, against 34.6% in H1 2020.

The board explicitly cites a very competitive labour market as the reason for a 15m-share ESOP. The H1 2021 report states that EBITDA adjustments were made for one-time M&A costs 'as well as the ESOP program'. The ESOP cost is therefore booked as an expense in reported EBITDA and then added back in adj. EBITDA.
- P4: Part of the labour cost moves with the share price and is adjusted out of headline EBITDA. The phantom share program is cash-settled. Its vested amount of kEUR 2,209 at 31 December 2020 was booked as bonus expense, and directors Weitzel and Para each hold 500,000 phantom stock. The share has traded between EUR 1.23 and EUR 6.51 over 52 weeks and stands at EUR 5.61, against the ESOP strike of EUR 2.60. FY2020 adj. EBITDA (29.1 mEUR) exceeds reported EBITDA (26.5 mEUR) by 2.6 mEUR, the same order of magnitude as the phantom charge. The H1 2021 report states that its EBITDA adjustments include 'the ESOP program'.
- P5: The materials term (PPIACO +19.87% YoY; global commodity index +19.9%) has no counterpart in this cost base. The filing reports no material-cost line. The largest input is purchased services: kEUR 77,620, or 55.4% of FY2020 revenue (2019: 54.6%), consisting of revenue shares, ad inventory, royalties and technology. On the same interim basis, services purchased plus other opex were 63.5% of revenue in H1 2021, against 62.1% in H1 2020. The ratio barely moved even though the lower-margin Media segment rose from 42.0% to 49.2% of revenue. Media adj. EBITDA margin rose to 16% in Q2 2021 (Q2 2020: 11%).

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "Terms and conditions of senior secured bond ISIN SE0015194527: whether a 0% floor applies to 3-month EURIBOR, and the hedging position on the EUR 270m (MISSING)
- {"data": "Share of Media revenue booked gross versus net/take-rate, and share of revenue and purchased services by currency (EUR vs USD)", "question": "Wie star (UNAVAILABLE)
- {"data": "Share of zombie firms in the euro area/Germany (e.g. BIS or OECD zombie-firm series), and a German labour cost index to replace US ECI", "question": " (MISSING)

### Factor 9 -- his section 3.9

*Homm's question:* How heavily is the government involved in the market, and does this have positive or negative consequences for the industry?

*The engine's step:* Government Involvement -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Direct state involvement in this games and ad-tech industry is low: the filings show no government customers, subsidies, state ownership or state monopoly, which supports the LOW classification for direct participation. In 2020–21 the state acted indirectly and mostly positively, through two channels. Lockdowns boosted games demand; management calls this a long-term, structural uplift, but the filings give no segment-level organic data to verify that. Negative rates made bond financing cheap, a channel that is reversible through EURIBOR-linked coupons. Privacy rules materially reshape the ad-tech half of revenue, so LOW understates regulatory exposure there, and those rules are set as much by Apple and Google as by EU law. Homm's questions on sovereign debt-to-GDP, the Staatsquote, fiscal crowding-out and how strongly the state shapes the population cannot be answered: German debt and deficit read UNAVAILABLE, and the 32.2% spending figure has no stated basis.

**Evidence it rests on**

- P25: The state is not a customer or financier of either segment. FY2020 revenue of kEUR 140,220 splits into Games kEUR 75,188 (free-to-play items bought by consumers) and Media kEUR 65,032 (advertisers, 'a large number of Fortune 500 customers'). No customer exceeds 10% of group revenue. Other operating income of kEUR 6,272 consists of currency gains kEUR 3,180, earn-out releases kEUR 1,425, reimbursements kEUR 120 and other income kEUR 1,547. No government grant or subsidy line appears anywhere in the statements.
- P26: The pandemic lockdowns were the largest state intervention touching this industry in 2020, and the Directors' Report attributes the games boom directly to populations being at home.
- Games revenue rose from kEUR 43,132 (2019) to kEUR 75,188 (+74%).
- Media revenue rose from kEUR 40,761 to kEUR 65,032 (+60%).
- Both figures include acquisitions (Verve Group Media Wireless assets, Platform 161, freenet digital), and the annual report does not separate them out.

Management explicitly reads the games effect as durable. The annual report says 'the pandemic induced a long-term boost on the games revenues'. The H1 2021 report says the new gamers of Q2 2020 'showed a normal behavior resulting in a structural revenue uplift in the quarters thereafter'. The same H1 report concedes Q2 2020 had 'exceptionally strong numbers driven by positive effects of the Covid-19 pandemic'.

Games Q2 2021 revenue was 28.0 mEUR against 18.8 mEUR (+49%). That figure includes the KingsIsle acquisition, and no games-only organic figure is given; only group organic growth (36%) is reported. On media, the annual report said the post-Covid tailwind from 'currently paused verticals like traveling' was 'still to come', and the H1 2021 report credits media strength to 'the reopening of industries'.
- P27: The Media segment was 46% of FY2020 revenue (kEUR 65,032) and 53.6 of 109.0 mEUR in H1 2021. The annual report says it faces 'material changes to privacy regulations (the keywords being the elimination of third-party browser cookies and identifiers)'. The H1 2021 report, however, names the actual triggers as Apple's IDFA deprecation and Google's proposed cookie deprecation. The only public law the filings cite is GDPR and the EU Whistleblower Directive, in a compliance context.

Media adjusted EBITDA margin was 9% for FY2020. Like-for-like, it rose from 11% (Q2 2020) to 16% (Q2 2021) and from 9% (H1 2020) to 14% (H1 2021).
- P4: The state's tax claim is high, but the filing shows it rising nowhere:
- German group companies pay 32.3%.
- Malta's nominal rate is 35%, imputed or refunded to shareholders at dividend.
- The foreign rate range is unchanged at 12.3%–35.0% versus 2019.
- Group tax was kEUR 1,194 on EBT of kEUR 3,901, about 30.6%.
- German minimum taxation caps loss offsets above EUR 1m at 60%.
- kEUR 60,542 of corporation-tax losses and kEUR 52,504 of trade-tax losses carry no deferred tax asset.

The tax note is internally inconsistent. It states the US federal rate as 28% but the combined US burden as 26.5%. Its reconciliation is computed 'at 28.054%' while the text says 32.3% was applied.
- P5: No crowding-out of private credit is visible for this industry.
- In November 2020, a EUR 80m senior secured bond at 3M EURIBOR + 5.75% replaced the 7.75% gamigo bond.
- The March 2021 EUR 40m tap priced at 100.75%.
- The June 2021 EUR 150m issue priced at 102% of par, taking floating-rate bonds to EUR 270m.
- FY2020 financial expense was kEUR 7,490.
- The filing calls interest risk low 'Due to the current low-interest phase'.
- The dossier's policy rate reads -0.50%. It is labelled Fed Funds, and a negative reading is inconsistent with a US label, so the country basis of the macro block is uncertain.
- The 10Y TIPS real yield is -1.01%.
- The German deficit is UNAVAILABLE, because the engine's deficit series are US.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 1: Business
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "World Bank GC.DOD.TOTL.GD.ZS (or Eurostat gov_10dd_edpt1 general government gross debt % of GDP) for Germany, 2019–2021", "question": "Wie viel Prozen (UNAVAILABLE)
- {"data": "Eurostat gov_10a_main total general government expenditure % of GDP for Germany (the Staatsquote), 2020–2021; the dossier's 'Government Spending % GDP (MISSING)
- {"data": "German general government net borrowing 2020–2021 alongside Bundesbank MFI lending to non-financial corporations", "question": "Nimmt die Regierung ei (MISSING)

### Factor 10 -- his section 3.10

*Homm's question:* How do ideological ESG objectives affect a region's economy, and how economically efficiently does a region's ruling government act?

*The engine's step:* Ideology & Leadership (Policy-Exposure Trend) -- EVALUATED; the independent check: RESOLVED

**Conclusion**

Factor 10 reads neutral to mildly favourable for this games and ad-tech group. The measured climate-policy composite of +41.80% (carbon proxy +82.69%, green-subsidy proxy a flat +0.92%) has almost no transmission to the company: its 4,949t CO2 footprint would need a carbon cost of about EUR 54/t to equal just 1% of FY2020 EBITDA, which confirms the NEUTRAL tier. The ideology that matters is the privacy-first platform policy of Apple and Google. It is global, a headwind for ad tech built on third-party data, and only a conditional tailwind for owners of first-party data. The filing claims that edge but leaves the risk out of its register. The same-period improvement in Media adj. EBITDA margin (Q2 2021 at 16% vs Q2 2020 at 11%; H1 2021 at 14% vs H1 2020 at 9%) is confounded by reopening and M&A. Three questions stay open: whether game item monetisation faces an image-driven regulatory campaign (this cannot be sized without geographic data), the timing of cookie deprecation, and the government-efficiency question for Germany, Malta and the EU, which the dossier's US-only macro series cannot answer.

**Evidence it rests on**

- P28: The ideological and policy force that acts on this industry is privacy-first platform and regulatory policy. Climate policy is not the driver. The H1 2021 report names two such rules: Apple's IDFA deprecation and Google's proposed deprecation of third-party cookies. Both are global platform rules, not regional ones. The Media (ad-tech) segment carries this exposure. It was 46.4% of FY2020 group revenue (kEUR 65,032 of 140,220) and 49.2% of H1 2021 revenue (EUR 53.6m of 109.0m). The company is already operating under the new regime. In Q2 2021 it released ATOM, an on-device, anonymised targeting product, and it acquired the Beemray contextual data platform.
- P29: The annual report's Outlook says the privacy shift poses a substantial threat to advertisers that rely on third-party data. The risk section of the Directors' Report refers to Note 19 and lists only six financial risks: credit, liquidity, market, currency, translation and interest. It names no regulatory, privacy or consumer-protection risk. The claimed first-party edge depends on using gamers' data from the Games segment to target ads. One example is placing Platform161 demand into gamigo's casual-games inventory. The H1 report itself states that iOS publishers now need user consent before they gather audience information.
- P30: The measured climate-policy composite is high, but it barely reaches this company.
- The engine measures the carbon price (KRBN) at +82.69% YoY and the green-subsidy proxy (FRED TLPWRCONS) at +0.92%, which is essentially flat. The composite policy pressure is +41.80%, and the industry exposure tier is NEUTRAL.
- The H1 report states a 2020 footprint of 4,949t CO2. That total includes emissions from MGI's offices, travel, suppliers and its gamers. The report gives no split by source, so it cannot be said which source dominates. The company has offset this footprint voluntarily.
- The sensitivity implied by the filing's own figures is small. Carbon would have to cost about EUR 53.6/t for this footprint to equal 1% of FY2020 reported EBITDA (kEUR 26,549). It would have to cost about EUR 283/t to equal 1% of FY2020 revenue (kEUR 140,220).
- P4: On whether the industry carries a negative image, the filing describes the opposite trend. It says the pandemic acted as a catalyst for more diverse player demographics, with more women and more gamers aged 45+. The company has also made 'Diversity and Fair Play in our Products and Services' a sustainability priority. However, the revenue model such images would target is concentrated. Free-to-play MMOGs, which monetise paid items that 'facilitate faster success', account for the most important share of revenue in the Games segment. That segment produced kEUR 75,188 of FY2020 revenue, or 53.6%, at a 31% adj. EBITDA margin. The filing also states that the group does not use geographical information for internal controlling or management reports.
- P5: The stock trades like a theme stock.
- Price: EUR 5.61, which is 4.56x its 52-week low of EUR 1.23 and 13.8% below its 52-week high of EUR 6.51. A low-to-current multiple is not a one-year return, so it cannot be compared like-for-like with the +33.3% 1Y return of the sector ETF EXV3.DE.
- Flows: the shares joined the MSCI Germany Small Cap Index in May 2021. Swedish retail and pension platforms were among the top holders on the 31.12.2020 register (Avanza Pension 2.1%, Nordnet Pension 1.3%, Futur Pension 0.8%). The share count rose from 117.07m to 149.68m in H1 2021.
- Themes: the company is exposed to two Covid themes. Games is the stay-at-home leg, with revenue up +49% in Q2 2021 including the KingsIsle acquisition. Media is the reopening leg, with revenue up +159% to EUR 29.1m, which the company attributes partly to the 'overall media-friendly market environment post-covid'.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Item 1: Business

**It lacked**

- {"data": "Google Chrome's timeline for deprecating third-party cookies; Apple App Tracking Transparency opt-in rates for the group's iOS inventory; MGI Media se (MISSING)
- {"data": "A log of regulatory actions on game monetisation and protection of minors (e.g. China NPPA playtime rules, EU and national loot-box rulings), plus MGI (MISSING)
- {"data": "Government-efficiency and fiscal series for the company's operating regions: Eurostat general government expenditure as % of GDP and tax-burden data f (MISSING)

## Part 2 -- The ten company factors (his section 4)

### Factor 11 -- his section 4.1

*Homm's question:* Valuation against the peer group (on the basis of core band ranges R2, historical relations)

*The engine's step:* Peer Group Valuation -- EVALUATED; the independent check: RESOLVED

**Conclusion**

The engine measured no company multiple; every figure here is derived from the filing. Against the engine's US application-software peers the picture is mixed:
- GAAP P/E of about 80–107x is above the 51.6x median.
- P/S of about 4.4x and P/B of about 2.9x are below it, but both mislead: half of revenue is ad intermediation booked before publisher payouts, and tangible equity is about −EUR 145m.
- Reported EV/EBITDA of about 21.3x is 42% below the 36.8x median. That discount is the same size as the 45% of EBITDA the group capitalises as development, and the peers' capitalisation is not in the dossier, so whether the discount is real or an accounting difference cannot be decided. The company-only cash-adjusted figure (about 38x) has no peer counterpart and is not compared with 36.8x.
Against its own industry's only priced deal in the dossier (Smaato at about 10.8x forward adj. EBITDA) and its own January 2021 issue price (about 10.7x trailing adj. EBITDA), MGI at about 14x forward and 19.6x trailing is re-rated and trades at a premium. A valuation case for a short therefore rests on its own history and on deal-multiple compression, not on the peer median. Still open:
- multiples for listed games and ad-tech peers
- the peers' capitalised development, which decides whether the EV/EBITDA discount means anything
- a true five-year band of the company's own multiples
- P/FCF, because H1 2021 capex is not split out
- industry KPIs, which the filing does not disclose

**Evidence it rests on**

- P31: The engine measured no company multiple, so the figures here are derived from the filing. Market cap: about EUR 840m, from EUR 5.61 (S3) × 149.68m shares (subscribed capital of kEUR 149,680 at 30 June 2021, EUR 1 par). Twelve months to June 2021 (FY2020 + H1 2021 − H1 2020): revenue EUR 192.7m, net income to the parent EUR 7.85m, parent equity EUR 292.8m. Resulting multiples against the peer medians: GAAP P/E about 107x (about 80x on summed reported EPS of EUR 0.07) vs 51.62x; P/S about 4.4x vs 8.47x; P/B about 2.9x vs 5.27x. The engine's peers (CRM, ADP, ADBE, UBER, INTU, ROP, SSNC) are US application-software companies. Adobe is the only one the filing names, and it appears as a demand-side partner of the acquired LKQD platform, not as a competitor.
- P32: EV is about EUR 883.8m: market cap of about EUR 839.7m plus the company-defined net interest-bearing debt of EUR 44.1m at 30 June 2021. Reported EBITDA for the twelve months to June 2021 is EUR 41.55m (26.55 + 26.63 − 11.63), so EV/EBITDA is about 21.3x. That is 42% below the 36.80x peer median, and it is the only like-for-like comparison available, since both figures are unadjusted. Own work capitalised over the same period was EUR 18.56m (15.99 + 10.56 − 7.99), or 45% of that EBITDA. As a sensitivity on the company alone, EV/(EBITDA − capitalised own work) is about 38.4x. The dossier gives no capitalisation figure for the peers, so this 38.4x has no peer counterpart and is not set against the 36.80x median. The KingsIsle earn-out of up to USD 84m (about EUR 68m at the filing's 1.2271 closing rate) is not interest-bearing, so it plausibly sits outside the EUR 44.1m. Including it would raise EV by up to about 8%.
- P33: At 30 June 2021, intangible assets were EUR 437.5m against parent equity of EUR 292.8m. That puts tangible equity at about −EUR 144.8m, down from about −EUR 96.0m at 31 December 2020 (EUR 176.8m equity vs EUR 272.8m intangibles). Goodwill alone is EUR 285.4m, 97.5% of equity. KingsIsle added goodwill of kUSD 141,387 on a kUSD 177,521 purchase price, about 80% of the price.
- P4: The only priced comparable from the company's own industry in the dossier is its own deal for Smaato, a mobile ad-tech SaaS platform. The EV is EUR 140m against expected 2021 revenue of EUR 39m and expected adj. EBITDA of EUR 13m: about 3.6x EV/sales and 10.8x EV/adj. EBITDA, with a 33% margin and about 20% organic growth. On the same forward, adjusted, management-sourced basis, MGI's EV of about EUR 883.8m against its initial 2021 guidance excluding Smaato (revenue EUR 220–240m, adj. EBITDA EUR 60–65m) gives about 3.8x EV/sales and 14.1x EV/adj. EBITDA at the midpoints.
- P5: The engine's own five-year median is UNAVAILABLE for every multiple. The filing gives two points to compare. Point one: Oaktree subscribed at EUR 2.14 in January 2021. Applied to the 117.07m shares at 31 December 2020 plus EUR 61.6m of net debt, that is an EV of about EUR 312m, about 10.7x FY2020 adj. EBITDA of EUR 29.1m and about 1.8x P/S. Point two: today the figures are about 19.6x the twelve-month adj. EBITDA of EUR 45.1m and about 4.4x P/S. The price is up 162% while adj. EBITDA rose 55% and the share count rose 28%. In its 52-week range of EUR 1.23–6.51, the stock sits at 83% of the band and 13.8% below the high.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Trailing EV/EBITDA, EV/gross profit and P/E at 2021-09-17 for listed games and ad-tech peers (e.g. Stillfront, Embracer, The Trade Desk, Magnite, PubM (MISSING)
- {"data": "Company five-year daily price history combined with the share count over time and trailing fundamentals (own 5-year median P/E, P/S, P/B, EV/EBITDA)", (UNAVAILABLE)
- {"data": "H1 2021 full cash flow statement (payments for intangible assets and PP&E, separate from acquisitions), with purchased services split from other opera (MISSING)

### Factor 12 -- his section 4.2

*Homm's question:* Value destroyer, value preserver, value creator (trade, MT, LT)

*The engine's step:* Value Creator vs. Destroyer -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On the filing's own numbers, the company destroyed value in FY2020: reported EBIT was about 4.6% of closing invested capital (about 3.3% after tax) against its own 6.5-7.9% pre-tax hurdle. In H1 2021 it roughly broke even on that hurdle (about 7.8% pre-tax, annualised), so it does not yet create value. Growth comes from a roll-up that stays in its core businesses rather than diworsifying, but it relies on equity and floating-rate debt. The share count rose about 2.5x since 2019 and there is no dividend. The cash yield after capitalised development is only about 1-2% on an estimated EUR 840m market value (narrower FY2020 FCF: about EUR 6m, 0.7%). Goodwill is about 97% of equity and EBIT covers interest less than 2x. Whether returns above the cost of capital will last is unproven, because the H1 improvement coincides with a cyclical ad-tech recovery and a pandemic-lifted games base. Still open: a market-based WACC and CFROI (engine UNAVAILABLE), the standalone returns of KingsIsle and Smaato, the earn-out fair value, and any through-cycle evidence before 2019.

**Evidence it rests on**

- P34: The engine's ROIC and WACC both read UNAVAILABLE, so this comparison uses only the filing. FY2020 reported EBIT was kEUR 11,041. Closing invested capital on the company's own net-debt definition was about EUR 238.4m: equity of kEUR 176,845 plus net interest-bearing debt of EUR 61.6m. That gives a pre-tax return of about 4.6%, or about 3.3% after tax at the 28.054% reconciliation rate. The company's goodwill impairment test discounts at a pre-tax WACC of 6.5% for Games and 7.9% for Media. Weighted by the goodwill split (EUR 113.7m Games, EUR 50.3m Media), that is about 6.9%. The weighted effective interest rate on its bonds is 6.1%. Adjusted EBIT of EUR 17.5m, which adds back PPA amortisation and one-time costs, returns about 7.3% on the same capital. On the same reported basis, H1 2021 EBIT of kEUR 13,185 annualised, against June-30 capital of about EUR 337.0m (equity kEUR 292,934 plus net debt EUR 44.1m), returns about 7.8% pre-tax.
- P35: KingsIsle was bought for total consideration of kUSD 177,521, of which goodwill is kUSD 141,387 (79.6%). The identified intangibles are much smaller: Game IP of kUSD 40,107, customer-related assets of kUSD 5,252 and technology of kUSD 381. Up to USD 84m more depends on 2021 revenues. Group goodwill rose from kEUR 164,015 (31 Dec 2020) to kEUR 285,424 (30 Jun 2021). Smaato was signed at an enterprise value of EUR 140m on expected 2021 revenue of EUR 39m and adj. EBITDA of EUR 13m. That is about 10.8x, or a 9.3% pre-tax EBITDA yield before D&A, capex and tax. The funding is the senior secured bond at 3M EURIBOR + 5.75%. Earlier deals were near-distressed purchases: Platform 161 had a fixed price of kEUR 4, and 2019 included a kEUR 2,160 bargain-purchase gain.
- P36: The share count went from 59.85m (1 Jan 2019) to 70.02m (Dec 2019), 117.07m (Dec 2020) and 149.68m (30 Jun 2021), about 2.5x in two and a half years. On top of that, 15m ESOP shares are optioned to Bodhivas GmbH at EUR 2.60, about 10% of the June count. In 2020, diluted weighted shares rose 43% (66.754m to 95.638m) while adj. EBITDA rose 61% (EUR 18.1m to 29.1m). Adj. EBITDA per diluted share therefore grew only about 12% (EUR 0.271 to 0.304). For H1 2021 against H1 2020 it rose about 60%, from EUR 0.134 to 0.215, on 133.6m against 94.5m weighted diluted shares.
- P4: No dividends were paid in 2019, 2020 or H1 2021, so the dividend yield is 0% and there is no trend to assess. Operating cash flow rose from kEUR 16,199 (2019) to kEUR 25,203 (2020), and was kEUR 18,450 in H1 2021 (H1 2020: kEUR 10,844). However, own work capitalised was kEUR 15,994 in FY2020, 60% of EBITDA of kEUR 26,549. FY2020 cash paid for intangible and tangible investment was kEUR 17,380 and kEUR 1,718, which leaves pre-acquisition FCF of about EUR 6.1m (2019: about EUR 3.6m). Payments for businesses (kEUR 22,930) and for minorities (kEUR 17,840) took it deeply negative. The half-year report gives only total investing cash flow of kEUR -99,719, which includes acquisitions, so H1 2021 cannot be computed on that cash-capex basis. On one basis available for both periods, OCF minus own work capitalised, the figures are EUR 9.2m for FY2020 (25,203 - 15,994) and EUR 7.9m for H1 2021 (18,450 - 10,560). The engine's market cap reads UNAVAILABLE; my estimate is about EUR 840m (EUR 5.61 x 149.68m June-2021 shares). On that basis, the FY2020 OCF yield is about 3.0%. The cash yield after capitalised development is about 1.1% for FY2020 and about 1.9% for H1 2021 annualised. The narrower FY2020 cash-capex FCF yield is about 0.7%.
- P5: At 31 Dec 2020, cash was kEUR 46,254 against financial liabilities of kEUR 126,013 (cash/debt 0.37x; financial liabilities/equity 0.71x). EBIT covered the net financial result of kEUR 7,140 only 1.55x; the company's adj. EBITDA-based ratio is 4.1x. At 30 Jun 2021, cash was EUR 246.1m and net interest-bearing debt EUR 44.1m, implying about EUR 290m gross. EBIT over the net financial result was 1.97x (13,185/6,699). Total liabilities to equity was 1.60x (469.7/292.9), up from 1.18x at year-end 2020. Intangibles of EUR 437.5m exceed equity of EUR 292.9m, so tangible equity is about EUR -145m, and goodwill equals 97% of equity. Management expects leverage to return to 2-3x after Smaato closes. The 2019 EUR 25m bond requires an equity ratio of at least 25%; it was 38% at June.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "FY2021 audited consolidated statements (or the Q3 2021 interim report) with reported EBIT, net interest-bearing debt, equity and a full cash flow stat (MISSING)
- {"data": "Market-based WACC inputs: the share's equity beta, market capitalisation at 2021-09-17, the 3M EURIBOR fixing and any EURIBOR floor in the SE001519452 (UNAVAILABLE)
- {"data": "KingsIsle standalone 2021 revenue and EBITDA and the carried fair value of the up-to-USD-84m earn-out liability; Smaato's closing balance sheet and ca (MISSING)

### Factor 13 -- his section 4.3

*Homm's question:* The company's pricing power (Porter's 5 forces plus Homm's 5 forces)

*The engine's step:* Pricing Power & Moat -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The company stands out on at most two of Porter's five forces, and both are in Games. Buyer power is low because players are fragmented, and guild communities create switching costs within each title. Owned IP (KingsIsle) now removes some licensor rent, but the cost of keeping that lock-in alive through content updates cannot be separated from group capitalised development. In Media it stands out on none. EY's allocations value the acquired platforms' brand and technology at kUSD 237 to kEUR 3,779. The company pays publishers before its Fortune 500 advertisers pay it. Apple and Google set the identifier rules, and even the jointly run Media-Games Trove campaigns are executed on Google's DV360. On Homm's scale the group competes on roughly equal terms: narrow, title-level pricing power in Games, and in Media no economic advantage beyond scale it has bought. Several questions stay open: (1) market share, since the filing gives only reach (LKQD 200m, Smaato 1.3bn monthly uniques) and an unverified 'leading player' claim; (2) first-mover advantage, which is not evident (legacy titles, programmatic entry by acquisition in 2019-20); (3) take rates, item-price history and licence terms; (4) competitive verification, because only the company's own account was available. The engine's gross and operating margins read UNAVAILABLE because no gross-profit line was filed.

**Evidence it rests on**

- P37: EY's purchase price allocations put very little value on the brand or technology of the ad-tech assets the company bought. (1) Verve Group Media Wireless, January 2020, total price kUSD 6,500. The trademark was valued at kUSD 546 and the technology platform at kUSD 237 (reproduction cost). Vendor contracts were kUSD 12,880. That is 94% of the kUSD 13,663 of identified intangibles excluding goodwill; the trademark is 4%. (2) Platform 161, July 2020. The fixed purchase price was kEUR 4, and total consideration including payments to creditors was kEUR 1,908. Technology was valued at kEUR 3,779 (historical development cost) and customer relationships at kEUR 1,063. (3) LKQD, January 2021. Total consideration was kUSD 3,789 and the technology platform kUSD 630, for a platform the filing says reaches 'over 200 million unique monthly users in the US'. The filing also states: 'Due to the takeover of loss-making companies and assets, litigation regularly arises after a takeover.' By contrast, Smaato (signed July 2021) is priced at a EUR 140m enterprise value against an expected 2021 adj. EBITDA of EUR 13m, about 10.8x.
- P38: Customer bargaining power in Media. The segment is 'characterised by a large number of Fortune 500 customers', and no customer accounts for more than 10% of group revenue. Contracts are short: the group uses the IFRS 15 exemption for remaining performance obligations with an original term of one year or less. Group contract liabilities fell from kEUR 4,806 to kEUR 1,868. In Q2 2021 working capital absorbed 8.7 mEUR, which the company attributes to advertisers paying later than it pays publishers. Media booked an expected credit loss of kEUR 2,090 in FY2020. Trade receivables rose from kEUR 17,047 to kEUR 37,009 (+117%) while revenue grew 67%. Part of the receivables growth comes from acquired companies, so it overstates the underlying change.
- P39: Gatekeeper and supplier power in Media. The interim report records Apple's deprecation of the IDFA. It says iOS publishers 'now need consent from users before they can gather audience information', and it names 'Google´s proposed deprecation of third-party cookies'. Google is also a supplier of buying infrastructure. The filing describes the Trove campaigns as Verve Group Media's programmatic user acquisition 'leveraged by gamigo'. Both segments run them jointly, sharing resources and costs, on Google's DV360 rather than on the in-house demand-side platform Platform 161, and the setup is being extended to more games. Internal synergy also appears outside DV360: 'The Games segment is running the majority of its affiliate-based user acquisition through MGI’s Media segment', and Platform 161 has been added to WildTangent's ad stack. LKQD's named demand partners, 'The Trade Desk, Adobe, and Amobee', are both customers and much larger competitors on the buy side. Factor 10 found that the claimed first-party-data edge is missing from the risk register, which lists only six financial risks.
- P4: Switching costs and network effects in Games. Free-to-play MMOGs are the most important share of Games revenue, and their players are tied together in guilds over months or years. Legacy titles such as Fiesta Online and Shaiya 'have been on the market for many years', and their revenue 'usually shows only slight churn' when they are well supported. Players are fragmented: no customer is above 10% of revenue. On the FY2020 segment note's reported basis, Games EBITDA was kEUR 21,449 on revenue of kEUR 75,188 (28.5%), and Media EBITDA was kEUR 5,100 on kEUR 65,032 (7.8%). Substitutes are plentiful: the group alone offers more than 10 MMOGs and more than 5,000 casual games. The annual report credits 2020's organic growth to 'larger content updates and DLCs' and regular in-game events. Group own work capitalised was kEUR 15,994 in FY2020 (11.4% of group revenue). That figure covers 'the Gaming platform, Demand-Side-platform, Supply-Side-platform and for games', so it includes Media platform development. In Q2 2021 it was 5.5 mEUR (10%), again covering IT platforms in both segments plus game updates such as Shaiya, Trove and Skydome. No Games-segment or title-level split is disclosed.
- P5: Supplier power in Games comes from licensors. 'Games are licensed exclusively, either worldwide or for certain regional territories', and gamigo 'continuously licenses games exclusively from recognized third-party developers'. Purchased services, which include 'revenue shares, technology, direct advertising expenses, royalties', were kEUR 77,620, or 55.4% of FY2020 revenue (group level, both segments). Provisions include 'obligations for license costs and revenue shares, as well as milestone payments for various games'. Q2 2021 Games adj. EBITDA rose 92% to 10.6 mEUR and the margin went from 29% to 38%; management partly attributes this to a larger share of revenue from owned IP, specifically KingsIsle. The KingsIsle purchase price allocation values the Game IP at kUSD 40,107 against goodwill of kUSD 141,387, about 3.5 times as much. Up to USD 84m of earn-out depends on 2021 revenue.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Media take rate: net revenue as a percentage of gross advertiser spend, quarterly 2019-2021, with the gross/net revenue-recognition basis by platform  (MISSING)
- {"data": "Third-party market-share data for programmatic SSP/DSP and in-app video advertising (e.g. Pixalate or AppsFlyer SDK/exchange share rankings), plus com (MISSING)
- {"data": "Games revenue split between owned IP and licensed titles, licence expiry dates and royalty/revenue-share rates for the top licensed MMOs, and Games-se (MISSING)

### Factor 14 -- his section 4.4

*Homm's question:* Price-earnings-growth opportunities

*The engine's step:* PEG Opportunities -- EVALUATED; the independent check: FLAGGED

**Conclusion**

On Homm's first question, the evidence says yes: earnings have room to grow. Compared over like periods, EBIT margin rose from 6.0% (FY2019) to 7.9% (FY2020) and from 8.9% (H1 2020) to 12.1% (H1 2021), a gain of about 2-3 points a year rather than a doubling. The gain came from payroll leverage, not from better contribution per unit of sales, and deploying the EUR 246m already raised mechanically lifts EPS. The engine has no P/E, so I derived a TTM P/E of about 107x from filed EPS. On an assumed three-year EPS CAGR of about 48%, the PEG is about 2.2 (range: about 1.6 to not meaningful). That growth rate is highly speculative because fixed charges take about 70% of EBITDA and the share count rose 150% in 30 months, so this is no PEG opportunity. Growth through a bad year is not shown: 2020 was a tailwind year and FY2019 had a pre-tax loss. Still open: consensus estimates, pre-2019 margin history, the bond's EURIBOR floor and Smaato's amortization.

**Evidence it rests on**

- P40: The engine has no P/E or EPS for this listing, but the filings report earnings, so a PEG can be derived from them. Reported EPS was EUR -0.01 in FY2019 and EUR 0.04 undiluted / 0.03 diluted in FY2020. Earnings attributable to the parent were kEUR 3,059 in FY2020, kEUR 848 in H1 2020 and kEUR 5,643 in H1 2021 (unaudited, reviewed). Trailing-twelve-month (TTM) attributable earnings are kEUR 2,211 (H2 2020) + kEUR 5,643 (H1 2021) = kEUR 7,854. On the 149.68m shares in issue at 30 June 2021 that is EUR 0.052 per share. At the measured price of EUR 5.61 the P/E is about 107x, or about 95x on the H1 2021 weighted average of 133.6m shares. The trailing three-year EPS CAGR cannot be computed: the FY2019 base is negative, which matches the engine's UNAVAILABLE. Forward evidence is limited to two items. Management guides FY2021 adj. EBITDA to EUR 65-70m (FY2020 adj. EBITDA: 29.1m, same basis), and H1 2021 organic growth was 37%. My forward EPS path: (1) 2022 reported EBITDA of about EUR 73m pro forma: guidance midpoint, less Smaato's Q4 2021 contribution, plus a full year of its expected 13m adj. EBITDA, less about 4m of adjustments; (2) D&A of about 32-35m: a 27m run-rate from Q2's 6.7m plus assumed Smaato purchase-price amortization; (3) a coupon of about 17m; (4) a 28% tax rate; (5) 157.7m shares after dilution from the employee option plan. If organic EBITDA then grows +10% a year, EPS reaches about EUR 0.17 by mid-2024: a CAGR of about 48% and a PEG of about 2.2. At +20% a year the CAGR is about 66% and the PEG about 1.6. At -5% a year with EURIBOR 100bp higher, the CAGR is about 2% and the PEG is not meaningful. A PEG of 1 would need EPS growth of 107% a year. That means about EUR 70m of net income on today's share count, as large as the whole FY2021 adj. EBITDA guidance.
- P41: The company is not working at its operational limit. EBIT margin, derived from the filed statements and compared over like periods, rose from 6.0% in FY2019 (4,999/83,893) to 7.9% in FY2020 (11,041/140,220). It rose from 8.9% in H1 2020 (5,046/56,569) to 12.1% in H1 2021 (13,185/109,045), with Q2 2021 at 13.6%. The source of the gain matters. Personnel costs fell from 34.6% of revenue in H1 2020 to 24.6% in H1 2021. Purchased services plus other operating expenses rose from 62.1% to 63.5% over the same halves, and from 66.5% in FY2019 to 68.7% in FY2020. Capitalised own work fell as a share of reported EBITDA on both like-for-like pairs: from 65.5% in FY2019 (10,187/15,542) to 60.2% in FY2020 (15,994/26,549), and from 68.7% in H1 2020 (7,993/11,629) to 39.7% in H1 2021 (10,560/26,631). The engine's OPERATING_MARGIN_POSITION reads UNAVAILABLE. The dossier has only two full filed years plus interims, so this is a trend, not a position within a range.
- P42: EPS is a highly leveraged residual. Gross bonds are about EUR 295m: EUR 270m senior secured at 3M EURIBOR + 5.75% (the 80m issue, a 40m tap and a 150m tap) plus EUR 25m unsecured at 7%. That is a coupon of roughly EUR 16-17m a year. D&A runs at about EUR 27m a year (Q2 2021: 6,746k) before any Smaato amortization. Together these fixed charges take about 70% of my pro-forma 2022 reported EBITDA of about EUR 73m. The base is also temporarily depressed. The H1 2021 net financial result was -6.7m (H1 2020: -3.5m), while EUR 246.1m of cash sat largely undeployed and net interest-bearing debt was only EUR 44.1m. Management expects leverage to return to 2-3x after Smaato.
- P4: The engine's share-count trend is UNAVAILABLE, but the filings show it. Shares in issue went from 59.85m (1 January 2019) to 70.02m (end 2019), 117.07m (end 2020) and 149.68m (30 June 2021): up 150% in 30 months. Weighted average shares were 60.4m in FY2019, 85.5m in FY2020 and 133.6m in H1 2021. So H1 attributable net income rose 565% (848k to 5,643k) but EPS only 300% (0.01 to 0.04). Much of the 2020 issuance paid for the gamigo minority stake: ownership rose from 52.63% to 99.88%, and non-controlling interests fell by kEUR 67,294. In 2019 those minorities took kEUR 1,577 of the kEUR 1,253 net profit. In addition, 15m options granted at EUR 2.60 in January 2021 are in the money at EUR 5.61, worth about 8.0m net shares under the treasury method.
- P5: The filings do not show growth through a genuinely bad year. 2020 was a recession year for the economy but a tailwind for this business. Games revenue rose to EUR 75.2m from 43.1m (FY2020 vs FY2019). Media revenue dipped only briefly in April 2020. Group EBITDA rose from 15.5m to 26.5m. FY2019, the last pre-COVID year, had a pre-tax result of EUR -0.76m. Its net profit of 1.25m came only from a +2.0m tax credit and a 2.16m bargain-purchase gain, and earnings attributable to the parent were -0.32m. FY2020 pre-tax profit of 3.9m included a 1.425m earn-out release. Factor 1 found Q2 2021 group growth of 90% against 36% organic. Factor 7 found Media riding returning ad budgets.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "Consensus or broker EPS forecasts for Media and Games Invest SE, FY2021-FY2023 (e.g. Pareto, Carnegie, Jefferies coverage as of September 2021)", "que (MISSING)
- {"data": "Filed annual reports FY2016-FY2019 giving segment EBIT/EBITDA and organic growth for pre-COVID years, i.e. the operating-margin range the engine reads (UNAVAILABLE)
- {"data": "Bond terms for SE0015194527 (any EURIBOR floor) and the Smaato purchase price allocation with its annual amortization", "question": "Besitzt das Unter (MISSING)

### Factor 15 -- his section 4.5

*Homm's question:* The company's NPV & SOTP

*The engine's step:* NPV & Sum-of-the-Parts (DCF) -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's DCF is UNAVAILABLE, but the filing gives the share count (149.68m; about 157.7m diluted) and the cash flows to build one. On about EUR 40m of pro-forma unlevered FCF after capitalised development, an 8% post-tax WACC, 10% growth for five years and 2% terminal growth, intrinsic value is about EUR 4.90 a share (EUR 4.1-5.8 across the 35-46m base range, 2.8-6.3 across 0-15% growth), and a sum of the parts at Smaato's 10.8x gives EUR 3.65-3.91. That is below the roughly EUR 885m diluted market value, but not decisively: EUR 5.61 is reached at a post-tax rate of about 7.4%, with about 13% annual FCF growth at 8%, or on a base of about EUR 45m that the Q2 2021 run-rate already reaches; the company's 6.5-7.9% impairment rates are pre-tax, cannot be set against this DCF directly, and once roughly converted (about 5% post-tax) would imply about EUR 11, which shows how low its own hurdle is rather than where the stock is fair. In Homm's terms this is a fair-to-full valuation with no safety margin and only a moderate valuation case for the short (CRV about 1.5:1), whose swing factors are the discount rate and whether Q2's cash run-rate holds as Media laps its recovered H2 2020 base; Media can be valued off a transaction and Games cannot, and with goodwill at 97.5% of equity there is no asset floor. Still open: KingsIsle's own earnings and earn-out fair value, a capex split and segment organic growth for H1/Q3 2021, and a market-based WACC including the bond's EURIBOR floor.

**Evidence it rests on**

- P43: The engine reports the DCF as UNAVAILABLE because it has no measured share count, but the filing gives one. Subscribed capital is kEUR 149,680 at EUR 1.00 par, so 149.68m shares. The 15m ESOP options at EUR 2.60 add about 8.05m net shares under the treasury method at EUR 5.61. That gives about 157.7m diluted shares, a diluted equity value of about EUR 885m and a basic one of EUR 840m (S3 price). All figures below are my own calculations from the filing, not the engine's fair value.

Cash-flow base:
- FY2020: operating cash flow of kEUR 25,203, less kEUR 17,380 for intangibles and kEUR 1,718 for PP&E, leaves about EUR 6.1m.
- H1 2021: operating cash flow before working capital was EUR 27.0m and own work capitalised was EUR 10.56m. For Q2 alone the figures were 15.9m and 5.5m.
- Annualised, cash after capitalised development but before working capital is EUR 32.9m on the H1 basis and EUR 41.5m on the Q2 basis.
- I deduct about EUR 3.1m a year of other capex (FY2020: 17,380 + 1,718 - 15,994).
- I add about EUR 7.4m for Smaato: its expected 13m adj. EBITDA at the group's 57% H1 conversion.

The pro-forma unlevered base is about EUR 40m, in a range of 35-46m (about 37m on the H1 basis, about 46m on the Q2 basis).

DCF inputs: 8% post-tax WACC (the cash flows are after taxes paid), 10% growth for five years and 2% terminal growth. That gives an EV of about EUR 957m. Pro-forma net debt is EUR 184.1m (44.1m at 30 June plus Smaato's 140m EV), leaving about EUR 773m of equity, or EUR 4.90 per diluted share.

Sensitivities at 8%:
- Five-year growth of 0% gives EUR 2.78, 5% gives 3.74 and 15% gives 6.27.
- A 35m base gives about EUR 4.1 and a 46m base about 5.8.
- EUR 5.61 is reached on a base of about EUR 45m (44.7m).
- P44: Reverse DCF. At EUR 5.61 the diluted pro-forma EV is about EUR 1,069m (885m + 184.1m). On the EUR 40m base with 2% terminal growth, that price requires unlevered FCF to compound about 8% a year for five years at a 7% post-tax WACC, about 13% at 8% and about 17% at 9%. These are company FCF growth rates over five years.

The growth figures in the filings measure different things:
- The company's market-size forecasts: +8% CAGR for Games and +15% for Digital Advertising over three years, about 11.4% blended on H1 2021 segment revenue (Games 55.4m, Media 53.6m).
- Reported group organic revenue growth: 37% in H1 2021 and 36% in Q2.

Management says the Q2 figure was achieved against Q2 2020, when games activity was 'by far the strongest', and reports a structural revenue uplift since then. No segment split of organic growth is disclosed. Media's H1 2021 comparison base was dented by Covid (H1 2020 Media revenue 23.8m). H2 2020 Media revenue was 41.2m (65.0 - 23.8). Both are reported figures that include acquisitions; Platform 161 was consolidated from July 2020.
- P45: The company's own DCF is its goodwill value-in-use test, prepared with a Big Four adviser. It uses a five-year plan with no growth rate, gross margins above 50% and EBITDA margins above 30%. The discount rates are pre-tax WACCs ('risk-adjusted interest rate before tax'): 6.5% for Games and 7.9% for Media, about 6.9% weighted by goodwill (per Factor 12).

Comparable pre-tax debt costs:
- The senior secured bonds pay 3M EURIBOR + 5.75%. With 3M EURIBOR at -0.548% in August 2021 (S4, FRED IR3TIB01EZM156N), that is 5.20%, or 5.75% if the rate is floored at zero. Any floor is not disclosed.
- The 6.1% weighted effective rate at December 2020 covers all bonds, including the 7% unsecured EUR 25m issue, so it is not the secured cost.

Media's adj. EBITDA margin was 9% in FY2020 and 16% in Q2 2021, and its stated target is 15-20%. The filing does not split the margin assumption by segment.

My base case (10% five-year growth, 2% terminal) discounts cash flows after taxes paid, so its rates are post-tax. Value per share is EUR 6.15 at 7%, 4.90 at 8% and 4.00 at 9%. EUR 5.61 is reached at about 7.4%.
- P4: Media can be valued off a transaction; Games cannot.

Media:
- Smaato's EV of EUR 140m against expected 2021 adj. EBITDA of EUR 13m is 10.8x EBITDA (3.6x sales on 39m revenue).
- Earlier Media assets were bought for token sums: Platform 161 at a fixed price of kEUR 4 (kEUR 1,908 total), Verve Group Media Wireless at kUSD 6,500 and LKQD at kUSD 3,789.

Games: KingsIsle cost USD 126m fixed plus up to USD 84m of earn-out. Its earnings are not disclosed, so no Games multiple can be derived from it.

The sum of the parts applies 10.8x to run-rate segment adj. EBITDA: Media 14.6-18.8m (H1 doubled, or Q2 times four) and Games 42.4-42.8m. Using the Smaato multiple for Games is not like for like; it is simply the only deal multiple available. Smaato is added at its price. Total EV is about EUR 760-801m, or about EUR 576-617m of equity after 184.1m of pro-forma net debt: EUR 3.65-3.91 per diluted share. Segment EBITDA already carries allocated central costs.

Working backwards, with Media and Smaato at deal value, the EUR 5.61 price values Games at about 17-18x its run-rate adj. EBITDA.
- P5: At 30 June 2021, intangible assets were EUR 437.5m, 57% of total assets of EUR 762.6m. Goodwill was EUR 285.4m, 97.5% of total equity of EUR 292.9m, so tangible equity is about -EUR 145m.

KingsIsle: goodwill of kUSD 141,387 on kUSD 177,521 of consideration (79.6%). Identified intangibles were Game IP of kUSD 40,107, customer assets of kUSD 5,252 and technology of kUSD 381.

The technology in the acquired ad-tech businesses was valued at only kUSD 237 (Verve Group Media Wireless), kEUR 3,779 (Platform 161) and kUSD 630 (LKQD).

At December 2020 there were kEUR 21,937 of deferred tax assets on tax losses that can be carried forward indefinitely. A further kEUR 60,542 of corporate-tax losses and kEUR 52,504 of trade-tax losses are not recognised.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "KingsIsle Entertainment standalone 2021 revenue and adj. EBITDA, plus the carried fair value of the up-to-USD-84m earn-out liability (Q3 2021 interim  (MISSING)
- {"data": "Full H1/Q3 2021 consolidated cash flow statement separating payments for intangible assets and PP&E from acquisition payments, with segment-level work (MISSING)
- {"data": "Market-based WACC inputs: the company's equity beta, the SE0015194527 bond terms including any EURIBOR floor, and the company's post-tax impairment-te (UNAVAILABLE)

### Factor 16 -- his section 4.6

*Homm's question:* What about a catalyst for my thesis?

*The engine's step:* Catalysts -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The catalysts the evidence shows all come from the company and are close in time. Smaato is inside its own closing window, which runs to about mid- or late October after the August half-year report, and is already in guidance. It would move the price mainly on the downside, if it slips past 1 October (about 14 mEUR revenue and 5 mEUR adj. EBITDA), and would cost about 10.8x against the group's ~14-15x. The Q3 report is a two-way test that turns on margin. Revenue guidance ex-Smaato is undemanding, but adj. EBITDA guidance needs H2 margins of about 28% against 26.8% in Q2, so the report gives no built-in beat against a short. The October bond call and tap barely move the equity, while a new share issue would be the real dilution signal. The non-obvious item is the KingsIsle earn-out: up to USD 84m that grows with KingsIsle's success and probably falls due in 2022. Outside catalysts are weak or undated: the FOMC acts through the wrong central bank, the cookie and IDFA changes run through 2021-22 with no date in the filing, and there is no significant sign of a catalyst large enough for a tenfold move from my derived EUR 840m market cap. Still open: Smaato's closing status, the Q3 date and seasonality, the earn-out split and timing, and the shareholder register.

**Evidence it rests on**

- P46: The nearest internal catalyst is the Smaato acquisition. MGI signed it on 13 July 2021 at an enterprise value of EUR 140m. The company expects Smaato to deliver EUR 39m revenue and EUR 13m adj. EBITDA in 2021, so the price is about 10.8x expected adj. EBITDA. The closing statement sits in the half-year report, which was approved on 18 August and published on 31 August 2021. It says the deal is 'expected to close within the next two months', which runs to roughly mid- or late October 2021. That fits the report's assumption of 'first-time consolidation on October 1, 2021' and its statement that closing is scheduled for H2 2021. At the 2021-09-17 analysis date the deal is therefore inside the company's own window and not overdue. The dossier contains no closing announcement, so its status is open. The updated guidance adds 14 mEUR revenue (234-254 vs 220-240) and 5 mEUR adj. EBITDA (65-70 vs 60-65); both sides of that comparison are company guidance. Sizing: the engine has market capitalisation as UNAVAILABLE. I derived about EUR 840m from 149.68m shares at 30 June 2021 (common stock kEUR 149,680 at EUR 1.00 par) times EUR 5.61. That ignores any shares issued after June; for reference, the company gave EUR 640m at end-May. On that basis the EV paid is about 17% of market cap. Smaato's full-year expected adj. EBITDA is about 20-22% of MGI's initial 2021 guidance.
- P47: The next internal catalyst is the Q3 2021 report. The dossier gives no date, but the company reports quarterly and published H1 on 2021-08-31. H1 2021 delivered 109.0 mEUR revenue and 28.7 mEUR adj. EBITDA. Remove Smaato's 14/5 mEUR and the initial guidance (220-240 / 60-65) implies H2 2021 of 111-131 mEUR revenue and 31.3-36.3 mEUR adj. EBITDA. Doubling Q2 2021 (57.1 revenue, 15.3 adj. EBITDA, same adjusted basis) gives 114.2 and 30.6. The two lines differ. On revenue, the guidance low end (111) is about 3% below a flat Q2 run-rate. On adj. EBITDA, the low end (31.3) is about 2% above it, and the midpoint (33.8) is about 10% above it. The implied H2 adj. EBITDA margin is about 28% (31.3/111; 33.8/121), against 26.8% in Q2 and 26.3% in H1 2021. Last year's H2 went the other way: adj. EBITDA margin fell from 22.4% in H1 2020 (12.7/56.6) to 19.6% in H2 2020 (16.4/83.6). That comparison is confounded by Platform 161 joining from July and freenet digital from October. The same report tests cash quality. Q2 operating cash flow after working capital was 7.2 mEUR against 15.3 adj. EBITDA (47%). In FY2020 trade receivables rose from 17.0 to 37.0 mEUR (+117%) while revenue rose 67%, a receivables-to-sales index of about 1.30, partly from acquisitions. That index is the only Beneish component the filing lets me estimate; the M-Score itself is UNAVAILABLE.
- P48: Internal financing events land in October 2021. The 7.00% EUR 25m unsecured bond (DE000A2R4KF3) becomes callable at 103%. Pareto has been retained to refinance it through 'non-equity' options, and EUR 80m is still available under the EUR 350m senior secured framework, which pays 3M EURIBOR + 5.75%. FY2020 free cash flow before acquisitions was 6.1 mEUR (25.203 operating cash flow - 17.380 intangibles - 1.718 tangibles), against 22.9 mEUR paid for acquisitions. The share count rose from 70.02m to 117.07m in 2020 and to 149.68m in H1 2021 (+27.9%). On rates, Factor 4 found the sector proxy weakly tied to macro (average |corr| 0.171). Factors 4 and 8 place the rate exposure in about EUR 270m of EURIBOR-linked bonds.
- P4: KingsIsle (closed 29 January 2021) has an earn-out of up to USD 84m that depends on 2021 revenues, on top of the USD 126m fixed price. The H1 purchase price allocation shows total consideration of kUSD 177,521 but does not split it into fixed and contingent parts. In Q2, short-term liabilities rose 'mainly' because of deferred KingsIsle purchase-price payments. The company's policy is to remeasure contingent consideration that is not equity at fair value through profit or loss. In 2020 it booked a 'Release of earn out' of kEUR 1,425 in other operating income, which sits above EBITDA. The H1 2021 report credits KingsIsle's 'strong performance' for adj. EBITDA growing faster than revenue.
- P5: The ownership catalysts have already happened. In May 2021 the company moved from the MSCI Germany Micro Cap to the Small Cap index, at a stated market cap of EUR 640m and about EUR 4.5m daily turnover. Oaktree took 9.1% at EUR 2.14 with a stated 3-5 year horizon. Westermann holds 27.7% of capital and 38.4% of votes. Director lock-ups until March 2022 cover 677,088 shares (Weitzel 333,000 + Para 344,088), or 0.45% of 149.68m. Institutional ownership is UNAVAILABLE, and the company itself says it knows little about holders who settle through Clearstream. The share stands at EUR 5.61 against a 52-week low of EUR 1.23 (4.6x).

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "Smaato closing announcement or regulatory-approval status after the 18/31 August 2021 half-year report (MGI press releases, September-October 2021)",  (MISSING)
- {"data": "MGI financial calendar with the Q3 2021 interim report date, plus quarterly adj. EBITDA history by segment to separate seasonality from acquisition ef (MISSING)
- {"data": "Split of the KingsIsle consideration of kUSD 177,521 into fixed price and fair value of the up to USD 84m earn-out, plus the earn-out payment date", " (MISSING)

### Factor 17 -- his section 4.7

*Homm's question:* Long or short the whole company? (Buffett mindset: holding the stock for a long time)

*The engine's step:* Long or Short the Whole Company? -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The Buffett test fails on both halves.

The business: the model is understandable, but the reported figures can only partly be checked. The Games moat holds only title by title and rests largely on licences. Media has bought reach, but EY's trademark value and the token purchase prices contradict management's 'leading player' description where the brand is concerned. FY2020 cash to equity after interest and leases was about -EUR 2.8m. Value per share depends on issuing listed shares and bonds, which a ten-year closed exchange would stop. And the CEO's vehicle holds 38.4% of the votes plus 15m options at EUR 2.60 on terms that are not fully disclosed.

The price: at a derived ~EUR 840m (about 107x trailing GAAP earnings, tangible equity about -EUR 145m), the stock sits above Factor 15's central value of EUR 4.90 with no asset floor. It is neither a blue chip nor a bargain.

That rules out a whole-company long and points toward the short. But the growth is real (36% organic in Q2 2021), and Factor 7 puts the top-down risk/reward at only about 0.8:1, so only a small short with a stop above EUR 6.51. Still open: the auditor's opinion, who keeps the ESOP spread, the related-party reconciliation, third-party market-share data, pre-2019 and KingsIsle standalone history, and any engine-measured valuation or Altman Z.

**Evidence it rests on**

- P49: The business model is simple to describe: it sells items in free-to-play MMOs and acts as a programmatic advertising intermediary. FY2020 revenue was 140.2 mEUR, of which Games 75.2 and Media 65.0. The reported economics are much harder to verify. The parent controls 42 subsidiaries built from more than 30 acquisitions in six years. It discloses no geographic split, no organic growth by segment and no take rate. The audited FY2020 report also contradicts itself in five places. (1) It puts the US federal rate at 28% and the combined federal-plus-local burden at 26.5%, so the total is smaller than one of its parts. (2) The tax reconciliation is headed 28.054%, while the text says the rate applied is 32.3%. (3) Non-current lease liabilities are kEUR 249 in Note 17 and kEUR 64 in Note 21. (4) Financing cash flow includes a 'Change in currency reserve' of kEUR -3,739 and a hedging line of kEUR +237, which are the same amounts as the non-cash OCI items. (5) The cash-flow statement shows net borrowing flows of +2,525 and -3,945 kEUR, while the Note 17 reconciliation shows loan proceeds of kEUR 17,268. The auditor's report (pp. 96-102) appears in the dossier as page headers only, so RSM Malta's opinion cannot be read.
- P50: The engine's cash-flow predictability reads NO_REAL_CASH_FLOW_DATA_AVAILABLE, so these figures come from the FY2020 filing. Operating cash flow was kEUR 25,203. After intangibles (17,380) and PP&E (1,718), about EUR 6.1m remains. After interest paid of 6,017 (shown in financing) and lease payments of 2,904 (Note 17), about -EUR 2.8m is left for equity before any acquisition. Acquisitions (22,930) and minority buyouts (17,840) were paid for with new equity (26,876) and a bond issue (79,615) that partly refinanced a bond repayment (51,938). The share count went from 59.85m in January 2019 to 149.68m in June 2021, about 2.5x. No dividend has been paid. In 2021 the funding again came from the capital markets: a EUR 40m bond tap in March, a directed share issue of about 90 mEUR in May and a EUR 150m tap at 102% in June.
- P51: The engine's margin durability reads NO_REAL_MARGIN_DATA_AVAILABLE, and only two audited years exist. FY2019 pre-tax result was kEUR -759, and the company calls Covid 'a true boost' for 2020 games. The games portfolio leans on licensed titles and on legacy MMOs such as Fiesta Online and Shaiya, which 'have been on the market for many years'. The company's own IP was bought, not built: KingsIsle's game IP is valued at kUSD 40,107 against goodwill of kUSD 141,387.

On Media, the company describes itself in strong terms. The H1 2021 report says 'Verve Group Media Group has established itself as a leading player in this market, specifically in mobile games'. The annual report calls Platform 161 'a leading demand-side platform (DSP)' and says Verve Group Media Wireless's DSP 'is a high-end platform'.

The independent and arm's-length figures read differently on brand. The Media group was formed only in 2020 and got a new brand identity in Q1 2021. EY valued the acquired Verve Group Media Wireless trademark at kUSD 546 using relief-from-royalty, about 4% of identified intangibles excluding goodwill, and its technology platform at kUSD 237. Platform 161's fixed price was kEUR 4. The filing gives no market-share figure behind 'leading'. What it does give is reach: LKQD 'over 200 million unique monthly users in the US' and Smaato 'over 1.3 billion unique users worldwide every month'.

In FY2020, additions to internally generated intangibles were kEUR 14,877 against amortisation of 3,698. The gap of 11,179 is about the whole of reported EBIT (11,041).
- P4: The engine reads NO_REAL_VALUATION_AVAILABLE, so these figures are derived, not measured. Oaktree bought new shares at EUR 2.14 in January 2021. The price is now EUR 5.61 (S3): 162% above Oaktree's price and 4.6x the 52-week low of EUR 1.23. That gives a market value of about EUR 840m on 149.68m shares. Trailing twelve-month GAAP earnings to the parent were kEUR 7,854, a P/E of about 107x. Tangible equity is about -EUR 145m (intangibles of 437.5 mEUR against equity of 292.9 mEUR). Factor 15's DCF has a central value of EUR 4.90 (EUR 2.78-6.27 across 0-15% growth). Its sum-of-the-parts at Smaato's 10.8x gives EUR 3.65-3.91. The current price implies a post-tax discount rate of about 7.4%.
- P5: Bodhivas GmbH is 90% owned by CEO and chair Westermann through Sarasvati. It held 36.88% of the capital and 50.69% of the votes at December 2020, and 27.7% and 38.4% at June 2021. The filing does not explain why its votes exceed its capital. Bodhivas was granted 15m options at EUR 2.60, exercisable until December 2030, equal to about 10% of the June share count. At EUR 5.61 they are worth about EUR 45m (5.4% of the derived market value). Employee strike prices must be at least 20% above the 5-day average at the time of grant, and the filing does not say who keeps the difference between that strike and Bodhivas's EUR 2.60. Note 40 says the board 'did not receive any remunerations', yet directors Weitzel and Para each hold 500,000 phantom shares (programme expense kEUR 2,209). The liability to Bodhivas at 31 December 2020 is kEUR 0 in the annual report and kEUR 6,707 in the H1 2021 report. The company also bought gamigo AG shares from directors and from a director's relatives without disclosing amounts.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "The text of RSM Malta's independent auditor's report on the FY2020 consolidated statements (pp. 96-102: opinion, key audit matters, any emphasis of ma (MISSING)
- {"data": "The MGI ESOP plan rules of 11 January 2021 (who keeps the spread between Bodhivas GmbH's EUR 2.60 strike and employee strike prices), the voting arran (MISSING)
- {"data": "Third-party market-share rankings for programmatic SSP/DSP and in-app video (e.g. Pixalate or AppsFlyer exchange/SDK rankings) to test the 'leading pl (MISSING)

### Factor 18 -- his section 4.8

*Homm's question:* Hedging options (index, peers, uncorrelated shorts/longs)

*The engine's step:* Downside Protection & Hedging Opportunities -- EVALUATED; the independent check: RESOLVED

**Conclusion**

On index and peer hedging the evidence is clear: no counter-position exists. EXV3.DE at +0.29 would remove at most 8.4% of the variance, and no peer is above +0.17. In the cross-sector search, none of the 49 names that had price history reaches 0.6; 50 were searched, but one had no price history and could not be compared. For this SHORT, no position or index can hedge the main loss paths: a stock-specific rally, an announcement gap around the Smaato closing and guidance, and a squeeze in a share register where 36.8% of the capital sits with controlling or long-horizon holders. That leaves small size and a hard stop above EUR 6.51 as the only protection. Taking the US software majors as a stand-in for the book (correlations 0.00-0.17), the short would not hedge a long software book, so it fails the hedge function Homm gives a short. Still open: the cost of any hedge (options IV, borrow fee and short float are UNAVAILABLE), the actual book, and a targeted search against ad-tech and games comparables. The engine's search was broad but did not cover the company's own industry, so it is not yet the careful hedge search Homm asks for.

**Evidence it rests on**

- P52: Over the 252 trading days to 2021-09-17, every measured candidate correlates with VRV's price far below the 0.6 threshold. The sector ETF EXV3.DE is +0.29. The peers are SSNC +0.17, ROP +0.15, INTU +0.14, ADBE +0.13, CRM +0.08, UBER +0.04 and ADP +0.00. A cross-sector search of 50 names in 10 other sectors (one had no price history) found none at 0.6 or more, so zero counter-positions qualify. At the variance-minimising hedge ratio, a hedge removes rho squared of the position's variance. For EXV3.DE that is 0.29^2 = 8.4%, leaving sqrt(1-0.0841) = 95.7% of the unhedged volatility. For SSNC, the best peer, it is 0.17^2 = 2.9%. The share traded at EUR 5.61 against a 52-week range of EUR 1.23-6.51, about 4.6x its low.
- P53: The engine's peers are the largest US application-software names: CRM, ADP, ADBE, UBER, INTU, ROP and SSNC. The company's chief operating decision maker manages two segments, Gaming and Media. In H1 2021 they produced 55.4 and 53.6 mEUR of 109.0 mEUR net revenue (50.8% and 49.2%). Of the measured peers, only Adobe appears in the filing: it is named, with The Trade Desk and Amobee, as a demand-side platform connected to the acquired LKQD video platform. Adobe's measured correlation is +0.13, and The Trade Desk was not measured. Peer operating margins read UNAVAILABLE, and no portfolio is given.
- P54: At 30 June 2021, Bodhivas GmbH, controlled by CEO and Chairman Remco Westermann, held 27.7% of the shares and 38.4% of the votes. At 31 December 2020 it held 36.88% of the shares and 50.69% of the votes. Oaktree Capital Management holds 9.1% after its January 2021 subscription at EUR 2.14 and has stated a 3-5 year investment horizon. Together, 27.7% + 9.1% = 36.8% of the capital sits with holders who have control or a stated multi-year horizon. Directed issues in H1 2021 raised the share count by 27.9%, from 117,074k to 149,680k. The shares joined the MSCI Germany Small Cap index in May 2021, and the April 2021 EGM approved a new share class. Short float, borrow fee and options IV all read UNAVAILABLE.
- P4: On 13 July 2021 MGI signed the acquisition of Smaato at an enterprise value of EUR 140m, with expected 2021 revenue of EUR 39m and adj. EBITDA of EUR 13m. Closing was expected within two months, subject to regulatory approvals, and the dossier does not show whether it had closed by 2021-09-17. The updated 2021 guidance assumes Smaato is consolidated from 1 October 2021 and calls for 234-254 mEUR revenue and 65-70 mEUR adj. EBITDA. FY2020 was 140.2 mEUR revenue and 29.1 mEUR adj. EBITDA. MGI has EUR 80m left under its EUR 350m senior secured bond framework and says a tap could be considered in the coming months.
- P5: Options implied volatility, short interest and borrow fee all read UNAVAILABLE for the share. The dossier does not establish whether listed single-stock options exist on its Xetra or Nasdaq Stockholm lines. The company itself does not hedge currency. The filing says its US subsidiaries earn and spend in USD, and that a 10% rise of the euro against the dollar would have no fundamental effect on group equity or profit. Its gains/losses on hedging instruments went from kEUR -237 to 0 in 2020. KingsIsle adds USD exposure: a USD 126m fixed price plus up to USD 84m in earn-out.

**Sources**

- Step 1 Archetype Classification (Long/Short Direction Determination) -- DERIVED_METRIC (computed by this engine, not quoted): Over the 252 trading days to 2021-09-17, every measured candidate correlates with VRV's price far below the 0.6 threshold. The sector ETF EXV3.DE is +0.29. The peers are SSNC +0.17, ROP +0.15, INTU +0.14, ADBE +0.13, CRM +0.08, UBER +0.04 and ADP +0.00. A cross-sector search of 50 names in 10 other sectors (one had no price history) found none at 0.6 or more, so zero counter-positions qualify. At the variance-minimising hedge ratio, a hedge removes rho squared of the position's variance. For EXV3.DE that is 0.29^2 = 8.4%, leaving sqrt(1-0.0841) = 95.7% of the unhedged volatility. For SSNC, the best peer, it is 0.17^2 = 2.9%. The share traded at EUR 5.61 against a 52-week range of EUR 1.23-6.51, about 4.6x its low.
- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Listed single-stock option availability and implied volatility, plus the securities-lending borrow fee, utilisation and short float, for the shares on (UNAVAILABLE)
- {"data": "252-day price correlation of VRV with listed ad-tech platforms (The Trade Desk, named in the filing) and listed games publishers, singly and as a roug (MISSING)
- {"data": "The actual portfolio holdings and their 252-day return series, to compute the short's correlation with the book", "question": "Korreliert die Position (MISSING)

### Factor 19 -- his section 4.9

*Homm's question:* Insider action, accounting quality, transparency and corporate culture

*The engine's step:* Insider Action & Transparency -- EVALUATED; the independent check: FLAGGED

**Conclusion**

Insiders are strongly aligned with shareholders. The CEO's vehicle, Bodhivas, holds 27.7% of the capital (worth about EUR 233m) and 38.4% of the votes, down from 50.69% in 2020. But that control sits with one holder, and the source of votes equal to about 16m shares is not explained. Pay is not transparent: no executive pay is disclosed, a 10% ESOP pool runs through the CEO's own vehicle, and share-based pay is removed from adj. EBITDA as 'one-time'. Accounting quality is weak. Capitalised own work is 60% of EBITDA, and goodwill is about 97% of equity. The goodwill test assumes EBITDA margins above 30%, which could mean about twice Media's best quarter (16% adj., Q2 2021). The notes also contain several inconsistencies, including a kEUR 6,707 related-party balance that the two documents report differently. Three things cannot be judged: insider trading (the register and Form 4 data are UNAVAILABLE), employee culture (no Glassdoor or Kununu data), and the auditor's opinion, whose text cannot be read in the dossier.

**Evidence it rests on**

- P55: Note 37 shows that the CEO and Chairman controls the company through Bodhivas GmbH. Bodhivas held 36.88% of the capital but 50.69% of the votes at 31 Dec 2020, and 27.7% of the capital but 38.4% of the votes at 30 Jun 2021 (interim report, Note 13). The company had only one class of ordinary shares in 2020. The extra votes equal about 16.2m shares at 31 Dec 2020 (13.81% x 117.07m) and about 16.0m shares at 30 Jun 2021 (10.7% x 149.68m). Neither document explains where these votes come from. The stake itself is large: about 41.5m shares, or roughly EUR 233m at EUR 5.61 (S3). Westermann's 90% share of Sarasvati, Bodhivas's parent, makes his indirect stake about EUR 209m. The holding also appears to have fallen. 36.88% x 117.07m is about 43.2m shares in December, while 27.7% x 149.68m is about 41.5m in June, a drop of about 1.6–1.8m shares. Rounding and the interim report's confused dating of its shareholder list (labelled 'as per 31.12.2020' but showing Oaktree's January 2021 stake) mean this cannot be confirmed. The only disclosed insider purchase is debt, not equity: Bodhivas bought kEUR 2,000 nominal of the company's senior secured bonds in H1 2021. In 2020 the company bought gamigo AG shares from directors Weitzel and Para and from relatives of Westermann and Para, without disclosing prices. The engine's insider data (Form 4 and the BaFin register) is UNAVAILABLE.
- P56: The ESOP decided on 11 Jan 2021 gives Bodhivas GmbH, the CEO's own vehicle, an option on 15,000,000 new shares at EUR 2.60 until 31 Dec 2030 (Note 16). The stated purpose is to serve the employee programme. For employees, however, the strike must be 'at least 20% over the last 5 days average MGI share closing price' at the time of grant, with EUR 2.60 as the floor. The filing does not say who keeps the difference when an employee is granted options above the EUR 2.60 at which Bodhivas acquires the shares. At EUR 5.61, an employee grant would need a strike of at least about EUR 6.73, roughly EUR 4.13 per share above Bodhivas's strike. The 15m options equal 10.0% of the 149.68m shares in issue. Their intrinsic value at EUR 5.61 is about EUR 45m (3.01 x 15m), 1.55x FY2020 adj. EBITDA of EUR 29.1m. The vesting conditions disclosed are time-based only: a minimum 4-year vesting period plus a 2-year sale block. No revenue, EBITDA or return hurdles are disclosed.
- P57: Note 40 says the Board received no remuneration in the periods presented. Yet directors Weitzel and Para each hold 500,000 phantom shares (Note 37). The phantom programme, classed as a cash-settled share-based payment, booked kEUR 2,209 as bonus expense in 2020 (Note 16). The CEO's pay from any group company is not disclosed anywhere in the annual report. The company's headline KPI is adj. EBITDA of EUR 29.1m, against reported EBITDA of kEUR 26,549. The add-back of about EUR 2.55m (9.6% of reported EBITDA) is described as 'one-time costs', and about 87% of it matches the phantom-share charge. The interim report states that adjustments 'were made for one-time M&A (legal and advisory) related costs as well as the ESOP program'. The company's leverage ratio of 2.1x (net interest-bearing debt EUR 61.6m / adj. EBITDA) would be about 2.32x on reported EBITDA.
- P4: Capitalised own work was kEUR 15,994 in 2020: 11.4% of revenue and 60.2% of EBITDA of kEUR 26,549. Additions to internally generated intangibles (kEUR 14,877) were 4.0x their amortisation (kEUR 3,698). After capex on intangibles (kEUR 17,380) and on property, plant and equipment (kEUR 1,718), operating cash flow of kEUR 25,203 leaves about EUR 6.1m of free cash flow, 23% of EBITDA. Goodwill of kEUR 164,015 was 92.8% of equity attributable to shareholders at 31 Dec 2020, and EUR 285.4m was 97.5% of equity at 30 Jun 2021. The impairment test is not internally consistent. It says cash flows 'do not include a growth rate' and also that revenues 'grow slightly at CAGR'. It assumes EBITDA margins above 30% without naming the segment. That level matches Games, whose FY2020 adj. EBITDA margin was 31%. For Media, the right benchmark is the margin at the test date, 31 Dec 2020: 9% adjusted and 8% reported for FY2020. The interim report, published before the analysis date, shows Media has since improved to a 16% adj. EBITDA margin (15% reported) in Q2 2021 and 14% adj. (13% reported) in H1 2021. That reaches the 15–20% target 'earlier than expected'. So if the 30%+ assumption also applies to Media, it is about 1.9x Media's best reported quarter and 1.5x the top of management's own target, not more than three times its current level. The test discounts at pre-tax rates of 6.5% for Games and 7.9% for Media. The group's weighted effective interest rate on its bonds is 6.1% (Note 17), and the new senior secured bond pays 3-month EURIBOR plus 5.75%.
- P5: The two documents disagree on a related-party balance. The annual report gives liabilities to Bodhivas GmbH at 31 Dec 2020 as kEUR 0, and the balance sheet shows only kEUR 2,500 of related-party liabilities, owed to Jarimovas. The interim report restates the same date as kEUR 6,707 owed to Bodhivas. There are other internal inconsistencies in the audited notes:
- Lease liabilities are kEUR 1,616 in Note 17 (1,367 + 249) but kEUR 1,431 in Note 21 (1,367 + 64).
- The tax reconciliation applies 28.054% while the accompanying text says 32.3%.
- Note 35 puts the US federal rate at 28% but the combined US rate at 26.5%.
- A currency-translation change of -3,739, a non-cash item, appears as a financing cash flow.
- The gamigo summary assigns all of its comprehensive income of 77 to non-controlling interests that own 0.12%.
- The share count used for diluted EPS (95,638k against 85,498k basic) implies about 10.1m dilutive shares, while the only programme described is the cash-settled phantom plan.
- Note 2's fair-value text says the CFO reports to a Supervisory Board, which this one-tier Maltese company does not have.
- Pages 96–102, the independent auditors' report of RSM Malta, contain no readable opinion text in the dossier.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "MAR Art. 19 managers' transaction notifications for Bodhivas GmbH, Remco Westermann, Tobias M. Weitzel and Elizabeth Para, Jan–Sep 2021, from the Fina (UNAVAILABLE)
- {"data": "Full text of RSM Malta's independent auditors' report (FY2020 annual report pp. 96–102) and the 2020 Corporate Governance Report with executive remune (MISSING)
- {"data": "Kununu and Glassdoor rating histories for gamigo AG and Verve Group Media Group (formerly PubNative/AppLift), 2018–2021, with review counts", "questio (MISSING)

### Factor 20 -- his section 4.10

*Homm's question:* Margin squeeze, margin-expansion trends (margin squeeze, margin-expansion trends (peak or trough?))

*The engine's step:* Margin Squeeze & Expansion Trends -- EVALUATED; the independent check: FLAGGED

**Conclusion**

The engine's operating-margin and peer measures read UNAVAILABLE. Computed from the filing's IFRS statements, margins are expanding and show no sign of a peak: EBITDA margin rose from 20.6% in H1 2020 to 24.4% in H1 2021, and EBIT margin from 8.9% to 12.1%. Labour leverage (+10.0pp) drives the whole gain, while the variable payout line rises slightly with the Media mix. The step-up is part structural and part cyclical. The structural part is owned KingsIsle IP in Games and, from Q4, Smaato at 33%. The cyclical part is Media operating leverage on revenue that management itself partly credits to the post-covid ad environment, and it could take the group back toward about 22% EBITDA if budgets roll over. Smaato failing to close would cost only 5 mEUR of guided adj. EBITDA. The FY2020 goodwill test assumes EBITDA margins above 30% and gross margins above 50%, well above realised levels; the margin assumptions are not split by CGU. A squeeze would therefore hit book value as well as earnings. Three questions stay open: whether MGI beats competitors on margin (no like-for-like peer data), how the margin gain splits between cyclical and acquired, and how much of Media's take rate is exposed to identity loss driven by Apple and Google.

**Evidence it rests on**

- P58: The engine did not measure an operating margin. The filing's IFRS consolidated statements let one be computed; these are my calculations, not engine values. EBITDA margin was 18.5% in FY2019 (15,542/83,893) and 18.9% in FY2020 (26,549/140,220). It was 20.6% in H1 2020 (11,629/56,569) and 24.4% in H1 2021 (26,631/109,045). Comparing the same half-year, the +3.9pp rise breaks down as follows. Personnel cost fell from 34.6% to 24.6% of revenue, a gain of 10.0pp: personnel rose +36.9% while revenue rose +92.8%, and Q2 2021 personnel was 13,072 against 9,456. Three items worked against that gain. Own work capitalised fell from 14.1% to 9.7% of revenue (-4.4pp). Purchased services and other opex rose from 62.1% to 63.5% (-1.3pp). Other operating income fell from 3.2% to 2.8% (-0.4pp).
- P59: Capitalised development supports EBITDA heavily, but less each period. Own work capitalised was 15,994 in FY2020, equal to 60.2% of EBITDA (26,549). It was 68.7% of EBITDA in H1 2020 (7,993/11,629) and 39.7% in H1 2021 (10,560/26,631). EBITDA less own work capitalised was 6.4% of revenue in H1 2020 and 14.7% in H1 2021. Below EBITDA, PPA amortisation rose from 3,875 for all of FY2020 to 5,148 in H1 2021 alone. Reported EBIT margin was 6.0% in FY2019 (4,999/83,893), 7.9% in FY2020, 8.9% in H1 2020 and 12.1% in H1 2021.
- P60: The 2021 margin step-up has two drivers: structural mix and cyclical operating leverage. Same-half segment EBITDA margins: Games rose from 30.0% in H1 2020 (9.8/32.7) to 35.4% in H1 2021 (19.6/55.4); Media rose from 7.6% (1.8/23.8) to 13.0% (7.0/53.6). For Games, management credits 'increased revenues, constant fix costs on the existing games business as well as a stronger share of IP owned games revenues – specifically KingsIsle'. For Media, it attributes the +159% Q2 revenue to organic mobile-gaming ad partnerships and 'the overall media-friendly market environment post-covid', and the 11%→16% Q2 adj. EBITDA margin to 'strong underlying organic growth with relatively stable fix costs'. Smaato was not yet consolidated in H1 2021, so none of Media's H1 margin gain comes from it. Smaato is expected to bring EUR 39m of 2021 revenue at a 33% adj. EBITDA margin. Guidance moved from 220–240 / 60–65 mEUR to 234–254 / 65–70 mEUR with Smaato. The updated midpoint implies about a 27.7% adj. EBITDA margin; that is guidance, not a result. The comparable results are 26% adj. in H1 2021 and 20.8% adj. in FY2020 (29.1/140.2).
- P4: The FY2020 goodwill impairment test assumed margins well above anything the group has reported. It assumed gross margins above 50% and EBITDA margins above 30%, discounted at 6.5% (Games) and 7.9% (Media). Realised FY2020 figures: revenue less purchased services was 44.6% of revenue (my proxy; the filing does not define its gross margin). Reported EBITDA margin was 18.9% for the group, 28.5% for Games and 7.8% for Media. Goodwill was 164,015 at FY2020, equal to 92.7% of total equity of 176,845; Media's share was 50,311. By June 2021 goodwill had reached 285,424 against equity of 292,934.
- P5: Who can trigger a squeeze. On the company side, MGI has placed Platform161's DSP straight into WildTangent's casual-games inventory, cutting out intermediaries, and claims 'higher CPMs'. On the platform side, the filing names Apple's IDFA deprecation and the elimination of third-party cookies and identifiers in 2021–22 as 'a substantial threat' to advertisers that rely on third-party data. LKQD's demand partners include The Trade Desk, Adobe and Amobee. No customer accounts for more than 10% of revenue.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- Historical 10-Year Operating Margin Model -- DERIVED_METRIC (computed by this engine, not quoted): Capitalised development supports EBITDA heavily, but less each period. Own work capitalised was 15,994 in FY2020, equal to 60.2% of EBITDA (26,549). It was 68.7% of EBITDA in H1 2020 (7,993/11,629) and 39.7% in H1 2021 (10,560/26,631). EBITDA less own work capitalised was 6.4% of revenue in H1 2020 and 14.7% in H1 2021. Below EBITDA, PPA amortisation rose from 3,875 for all of FY2020 to 5,148 in H1 2021 alone. Reported EBIT margin was 6.0% in FY2019 (4,999/83,893), 7.9% in FY2020, 8.9% in H1 2020 and 12.1% in H1 2021.

**It lacked**

- {"data": "Peer operating and EBITDA margins on a like-for-like revenue basis (gross vs net) for games publishers and SSP/DSP ad-tech peers at 2021-09-17, e.g. f (UNAVAILABLE)
- {"data": "Organic segment revenue and EBITDA for H1 2021: Games excluding KingsIsle and Media excluding LKQD (Q3 2021 interim report or management disclosure)", (MISSING)
- {"data": "Breakdown of purchased services (77,620 kEUR in FY2020) into publisher payouts, revenue shares, royalties, platform fees and technology, plus the Medi (MISSING)

## Part 3 -- The ten verification points (his section 5)

### Point 21 -- his section 5.1

*Homm's question:* How high is the risk-reward ratio?

*The engine's step:* Bottom-Up Risk-Reward Ratio (CRV) -- EVALUATED

**Conclusion**

I could not use the engine's CRV, target or stop, because all three read UNAVAILABLE. Instead I used the measured price of EUR 5.61, a real stop just above the measured EUR 6.51 high, and Factor 15's derived value band of EUR 3.65-4.90. On that basis the short offers only 0.8:1 to 2.2:1, and at most 2.9:1 even after deducting the KingsIsle earn-out on internally inconsistent assumptions; the long offers about 0.1-0.4:1. Neither side meets Homm's 3:1. Getting there would take a zero-growth cover target (about EUR 2.91), a stop inside the range the stock has already traded, or a better short entry at EUR 5.83 or higher. Q2's cash run-rate is already at the DCF break-even, so the Q3 2021 report decides which way the asymmetry tips. Homm's second question, how CRV is spread across a portfolio's asset classes and positions, cannot be answered: no portfolio is in the dossier, and Factor 18 found this position would not hedge a software book.

**Evidence it rests on**

- P61: The engine has no CRV, target or stop for this name: all three read UNAVAILABLE. I built one from inputs the engine did measure (S3): price EUR 5.61 and a 52-week high of EUR 6.51, the nearest stop above prior trading. That stop puts EUR 0.90 per share (16.0%) at risk. The targets come from Factor 15's valuation band, which is its own derived work, not an engine measurement. Its sum of the parts at Smaato's deal multiple (EUR 140m EV on 13m expected adj. EBITDA, about 10.8x) gives EUR 3.65-3.91. Its central DCF value is EUR 4.90. Against the EUR 6.51 stop, the short's CRV is 0.79:1 to EUR 4.90, 1.46:1 to the EUR 4.30 band midpoint, 2.03:1 to EUR 3.78 (the SOTP midpoint) and 2.18:1 to EUR 3.65 (the SOTP low). For 3:1 with this stop, the cover target would have to be EUR 2.91, which is -48%. Factor 15 values the group at EUR 2.78 with zero growth and EUR 3.74 with 5% growth.
- P62: The other way to reach 3:1 is a tighter stop. Keeping today's entry of EUR 5.61, the stop would have to sit at EUR 6.22 (+10.9%) for a EUR 3.78 target, EUR 6.05 (+7.8%) for EUR 4.30, or EUR 5.85 (+4.2%) for EUR 4.90. All three are below the EUR 6.51 52-week high, inside a range the stock has already traded. The share also stands 4.6x above its EUR 1.23 low (S3). Factor 18 found no hedge: no index, peer or cross-sector name correlates at 0.6 or more. Options implied volatility and short interest read UNAVAILABLE. The next dated events are the Smaato closing and the Q3 report, both of which can gap the price (Factor 16).
- P63: The latest reported quarter already backs the bull case on the very measure behind the short's DCF target. In Q2 2021, operating cash flow before working capital was EUR 15.9m and own work capitalised was EUR 5.48m, which leaves EUR 10.4m. Factor 15's break-even is EUR 10.1m a quarter, the level at which its 8%/10%/2% DCF reaches EUR 5.61. Q1 2021 was EUR 6.1m. The long side also falls short of 3:1. Factor 15's highest values are EUR 6.27 (15% growth), EUR 6.15 (7% WACC) and EUR 5.8 (Q2 base of EUR 46m), which is +3% to +12% upside. The downside is EUR 3.78 (-33%), so the long's CRV is about 0.1-0.4:1.
- P4: Factor 15's equity bridge deducted only the EUR 44.1m of net interest-bearing debt plus Smaato's EUR 140m EV. Its independent check flagged this. The KingsIsle earn-out of up to USD 84m (EUR 68.5m at the FY2020 closing rate of 1.2271, about EUR 0.43 per diluted share on 157.7m) is not in that bridge. Nor are the deferred KingsIsle purchase-price payments behind the EUR 31.6m rise in short-term liabilities, which works out to at most EUR 0.20 per share; that rise also includes trade payables and may overlap with the earn-out. Deducting the full earn-out puts the SOTP at EUR 3.22-3.48 and the DCF at EUR 4.47. The short's CRV to the EUR 6.51 stop then becomes 2.66:1 at the SOTP low, 2.51:1 at the midpoint and 1.27:1 at the DCF. Stacking the earn-out, the full liability increase and the lowest SOTP still gives only 2.88:1 (target EUR 3.02).

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- Discounted Cash Flow Intrinsic Value Schedule -- DERIVED_METRIC (computed by this engine, not quoted): The other way to reach 3:1 is a tighter stop. Keeping today's entry of EUR 5.61, the stop would have to sit at EUR 6.22 (+10.9%) for a EUR 3.78 target, EUR 6.05 (+7.8%) for EUR 4.30, or EUR 5.85 (+4.2%) for EUR 4.90. All three are below the EUR 6.51 52-week high, inside a range the stock has already traded. The share also stands 4.6x above its EUR 1.23 low (S3). Factor 18 found no hedge: no index, peer or cross-sector name correlates at 0.6 or more. Options implied volatility and short interest read UNAVAILABLE. The next dated events are the Smaato closing and the Q3 report, both of which can gap the price (Factor 16).

**It lacked**

- {"data": "MGI Q3 2021 interim report: operating cash flow before working capital, own work capitalised, Smaato closing date, and the carried fair value of the K (MISSING)
- {"data": "Securities-lending borrow fee, short interest % of float and listed option implied volatility for Media and Games Invest at 2021-09-17", "question": " (UNAVAILABLE)
- {"data": "The holder's portfolio: positions and asset classes, each with its target, stop and CRV", "question": "Wie verteilt sich das CRV innerhalb meines Port (MISSING)

### Point 22 -- his section 5.2

*Homm's question:* How likely is it that my thesis comes true?

*The engine's step:* Probability of Success -- EVALUATED

**Conclusion**

Probabilities can be stated for the scenarios but not calculated from market data: the engine has no payoffs, recession probability or implied volatility, so they are conservative judgments. Weighted that way, the short thesis has about a 30% chance of reaching either target before a stop above EUR 6.51, which it has about a 45% chance of hitting. That gives a risk-adjusted CRV of about 0.8:1 and an expected value of -1.4%, the same ratio Factor 7 reached with different scenarios. Even generous weights give only 2.1:1, and 3:1 would need about a 60% chance of reaching EUR 3.78 against a 33% no-edge baseline. Point 21's EUR 5.83 entry improves this to only about 1.3:1, so the thesis fails Point 22 and the position should stay flat. Still open: the Q3 cash run-rate, which drives the 40% leg, plus market-implied probabilities and the rate path.

**Evidence it rests on**

- P64: The engine could not measure what the thesis pays if right or wrong, or the recession probability. All three read UNAVAILABLE, so I state the probabilities as judgment. Inputs: the measured price of EUR 5.61 and a stop just above the measured 52-week high of EUR 6.51 (S3), which puts EUR 0.90 at risk. The targets are Factor 15's derived DCF of EUR 4.90 (reward 0.71) and its SOTP midpoint of EUR 3.78 (reward 1.83). Over 6-12 months I weight four scenarios, leaning against the thesis as Homm asks when probabilities are uncertain: (a) the stop is hit, 45%, -0.90; (b) range-bound, closed flat, 25%, 0; (c) the DCF target is reached, 20%, +0.71; (d) the SOTP target is reached, 10%, +1.83. Weighted reward is 0.20 x 0.71 + 0.10 x 1.83 = 0.325. Weighted risk is 0.45 x 0.90 = 0.405. The risk-adjusted CRV is therefore 0.80:1 and the expected value is -EUR 0.08 per share (-1.4%), before borrow costs and any gap through the stop. A deliberately generous set (stop 30%, flat 20%, DCF 30%, SOTP 20%) still gives only 0.579 / 0.27 = 2.14:1.
- P65: For a 3:1 risk-adjusted ratio in a simple two-outcome test against the EUR 6.51 stop, the short needs at least a 60% probability of reaching EUR 3.78 first (1.83p = 3 x 0.90 x (1-p)), at least 67% for EUR 4.30, and at least 79% for EUR 4.90. With no edge, a driftless price path gives about 33% and 56% for the first two; on that baseline any stop and target pair weights to exactly 1:1. The latest quarter already cuts against the short's DCF leg. In Q2 2021, operating cash flow before working capital was 15.9 mEUR and own work capitalised was 5.479 mEUR, which leaves 10.4 mEUR, above Factor 15's break-even of 10.1 mEUR a quarter. Q1 2021 was 6.1 mEUR (11.14 - 5.08). Management's ex-Smaato guidance implies an H2 adj. EBITDA margin of about 28%, against 26.8% in Q2 (Factor 16).
- P66: The company put its end-May 2021 market cap at 640 mEUR. On the 149.68m shares at 30 June that is EUR 4.28 a share. On the pre-placement 128.75m shares it would be about EUR 4.97, and the filing does not say which count it used. The May directed issue raised about 90 mEUR for the roughly 20.93m shares added between January and June (149.68m - 128.75m), so about EUR 4.30 a share gross. Booked net of costs, it was about EUR 4.03. The stock now trades at EUR 5.61 (S3), about 30% above that placement price. Since the placement, the company has reported 36% organic growth for Q2, signed Smaato at about 10.8x, and raised its guidance to 65-70 mEUR adj. EBITDA.
- P4: The company reports more than 270 mEUR of free liquidity after the H1 raises: 246.1 mEUR of cash at 30 June 2021 plus the undrawn 30 mEUR RCF. On the company's own figure, about 130 mEUR remains after Smaato's EUR 140m EV, plus 80 mEUR of untapped bond framework. Smaato is inside its own closing window and already in guidance. Its slip risk is small: 5 mEUR of the 65-70 mEUR adj. EBITDA guidance, about 7% (Factor 16). The negative events that would drive scenarios (c) and (d) are mostly dated late or not dated at all. The FY2021 goodwill test and the earn-out remeasurement come with the annual report (the FY2020 report was approved on 28 April 2021), and cookie deprecation has no date in the filing.

**Sources**

- Quantitative Macro Sub-Cluster Analysis -- DERIVED_METRIC (computed by this engine, not quoted): The engine could not measure what the thesis pays if right or wrong, or the recession probability. All three read UNAVAILABLE, so I state the probabilities as judgment. Inputs: the measured price of EUR 5.61 and a stop just above the measured 52-week high of EUR 6.51 (S3), which puts EUR 0.90 at risk. The targets are Factor 15's derived DCF of EUR 4.90 (reward 0.71) and its SOTP midpoint of EUR 3.78 (reward 1.83). Over 6-12 months I weight four scenarios, leaning against the thesis as Homm asks when probabilities are uncertain: (a) the stop is hit, 45%, -0.90; (b) range-bound, closed flat, 25%, 0; (c) the DCF target is reached, 20%, +0.71; (d) the SOTP target is reached, 10%, +1.83. Weighted reward is 0.20 x 0.71 + 0.10 x 1.83 = 0.325. Weighted risk is 0.45 x 0.90 = 0.405. The risk-adjusted CRV is therefore 0.80:1 and the expected value is -EUR 0.08 per share (-1.4%), before borrow costs and any gap through the stop. A deliberately generous set (stop 30%, flat 20%, DCF 30%, SOTP 20%) still gives only 0.579 / 0.27 = 2.14:1.
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "MGI Q3 2021 interim report: operating cash flow before working capital, own work capitalised, adj. EBITDA by segment, and Smaato closing date", "quest (MISSING)
- {"data": "Options implied volatility (listed or OTC option quotes on Media and Games Invest at 2021-09-17), from which market-implied probabilities of touching  (UNAVAILABLE)
- {"data": "Recession probability at 2021-09-17 (the engine's MACRO_PROBABILITY_BEARING_ON_IT) together with the 3M EURIBOR forward path", "question": "Ist es mög (UNAVAILABLE)

### Point 23 -- his section 5.3

*Homm's question:* Validation with an AI program or the Greenblatt formula

*The engine's step:* Algorithmic Screening & Joel Greenblatt Magic Formula Validation -- EVALUATED

**Conclusion**

I rebuilt the Greenblatt check from the filing because the engine's ROC, EY and rank read UNAVAILABLE. The two legs disagree. EBIT/EV is about 2.2% on trailing reported EBIT and at most about 4.6% on the H1 2021 adjusted run-rate, below the 6.1% the company pays on its own bonds, so the screen would not buy. ROC on Greenblatt's tangible capital cannot be formed because operating working capital was negative (about −EUR 13.1m at December 2020, about zero or below at June 2021), which a screen would read as a top-quality business. The screen and the AI cross-check therefore support 'too expensive to own' and the decision to stay flat. They do not support the short, which survives only as a case about acquisition prices and EV: returns are weak only once goodwill is counted (about 4.2%). The earnings yield would reach the bond cost near EUR 4.2, the cover level that two other methods also reach. Still open: a peer Magic Formula rank, the check against published analyses (none in the dossier), and the June 2021 split of working capital, which is already shrinking as Media grows.

**Evidence it rests on**

- P67: The engine reports EY, EV and the peer rank as UNAVAILABLE, so I rebuilt Greenblatt's earnings yield from the filing. Trailing-twelve-month reported EBIT to June 2021 is kEUR 19,180 (FY2020 11,041 + H1 2021 13,185 − H1 2020 5,046). Factor 11 derived an EV of about EUR 883.8m: EUR 5.61 (S3) × 149.68m shares, plus EUR 44.1m net interest-bearing debt at 30 June 2021. That gives EBIT/EV of about 2.2%. On more generous bases the yield is about 3.4% (TTM adj. EBIT of EUR 30.3m = 17.5 + 20.4 − 7.6) and about 4.6% (H1 2021 adj. EBIT of EUR 20.4m, annualised). Counting the full KingsIsle earn-out (up to about EUR 68.5m) in EV lowers these to about 2.0–4.3%. The filing puts the weighted effective interest rate on the company's own bonds at 6.1% for 2020. Its goodwill test discounts at 6.5% (Games) and 7.9% (Media) pre-tax.
- P68: The engine says NET_FIXED_ASSETS is UNAVAILABLE, but the filing gives property, plant and equipment of kEUR 1,742 at 31 Dec 2020 (kEUR 3,991 at 30 Jun 2021). The return on capital cannot be formed for a different reason: working capital is negative. At 31 Dec 2020, non-cash current assets were kEUR 46,122 (trade receivables 37,009 + other receivables 9,113). Non-interest-bearing current liabilities were kEUR 59,218 (provisions 17,257 + trade payables 30,037 + other non-financial liabilities 11,924). This leaves out the whole kEUR 18,987 of other current financial liabilities. Net working capital is therefore about −EUR 13.1m, and Greenblatt's tangible capital (NWC + PP&E) about −EUR 11.4m. At June 2021 the short-term liabilities are not split. Even if the whole H1 increase of EUR 31.6m is treated as acquisition debt, tangible capital comes out at about zero. Bases compared on FY2020 EBIT of kEUR 11,041: adding capitalised development (kEUR 23,371) gives ROC of about 92%; adding acquired intangibles (84,325 + 1,118) gives about 11%; adding goodwill (kEUR 164,015) gives about 4.2%. Factor 12 found 4.6% on equity plus net debt.
- P69: The negative working capital that makes the ROC leg look unlimited is shrinking. The H1 2021 change in working capital was −kEUR 8,555 (Q2 alone −kEUR 8,678), against +kEUR 570 in H1 2020. Q2 2021 operating cash flow after working capital was EUR 7.2m against adj. EBITDA of EUR 15.3m. Management attributes the outflow to Media growth: Media revenue rose 159% in Q2 2021.
- P4: Homm's check against published analyses cannot be done. The dossier holds no research report and no consensus, and forward P/E reads UNAVAILABLE, even though the filing names Carnegie, Jefferies and Swedbank as ABB managers and says Pareto Securities was retained. As an AI cross-check of the factor chain: Factor 7 (0.8:1 top-down) and Point 22 (0.8:1 probability-weighted) reach the same ratio from different scenarios, and Point 21 finds that neither side reaches 3:1. The errors I found in the filing do not move the screen's inputs. Non-current lease liabilities are kEUR 249 in Note 17 but kEUR 64 in Note 21. The tax reconciliation is headed 28.054% but its text says 32.3%, and pre-tax EBIT is unaffected. The Bodhivas balance at 31 Dec 2020 is kEUR 0 in Note 37 but kEUR 6,707 in the half-year report; counting it as debt would add about 0.8% to EV, or about 0.02pp to EY.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Broker research and consensus EBIT/EBITDA estimates for Media and Games Invest at 2021-09-17 (e.g. Pareto Securities, Carnegie, Jefferies, Swedbank in (MISSING)
- {"data": "Line-item breakdown of the kEUR 109,844 short-term liabilities at 30 June 2021 (trade payables, provisions, deferred KingsIsle purchase price, lease a (MISSING)
- {"data": "Greenblatt EBIT/EV and EBIT/(NWC + net fixed assets) at 2021-09-17 for listed games and ad-tech peers (Stillfront, Embracer, The Trade Desk, Magnite,  (UNAVAILABLE)

### Point 24 -- his section 5.4

*Homm's question:* Is the time frame for my investment thesis to come true appropriate, and does it fit my investment style?

*The engine's step:* Investment Horizon, Catalyst Timeframe & Strategy Fit -- EVALUATED

**Conclusion**

The thesis runs on two clocks. First comes a short-term gate: the Smaato window ends around late October 2021 and the undated Q3 2021 report follows within about 1-3 months. Neither pays a position; they only decide whether a short thesis exists. The payoff is medium-term: the FY2021 report with the earn-out and goodwill test around late April 2022, Media lapping LKQD from Q1 2022, and a rate reversion over 12-24 months. That does not suit a tactical short, because upside M&A gaps can hit any time while the confirming evidence comes late. A long's natural 3-5 year horizon, the same as Oaktree's, runs into the 2024 maturity of about EUR 295m of bonds. On macro, the reopening tailwind works against a short entered now, and the rate channel that would help it acts through the ECB and EURIBOR rather than the FOMC and has no date. The verdict is to stay flat. If Q3 is negative, a short could fit only as a position of at most about 7 months with a time stop at the FY2021 report. Three things remain open: the holder's portfolio strategy (no book or mandate in the dossier), the exact reporting dates, and the recession probability and EURIBOR path.

**Evidence it rests on**

- P70: The only events inside a short horizon of 1-3 months from 2021-09-17 are gates, not payoffs. (1) Smaato closing. The half-year report was approved 18 August and published 31 August 2021. It expects closing 'within the next two months' and assumes consolidation from 1 October 2021, so the window ends around mid- to late October 2021, roughly 4-6 weeks from the analysis date. Smaato is already in the updated guidance (adj. EBITDA 65-70 vs 60-65 mEUR). (2) The Q3 2021 report. Its date is not in the dossier, but the company reports quarterly: there is a Q1 2021 interim report, and H1 was published on 31 August. Point 21 and Point 22 found that neither side reaches 3:1 at EUR 5.61. A short only becomes worth testing if Q3 operating cash flow before working capital, minus own work capitalised, falls below EUR 10.1m. Q2 2021 was 15.864 - 5.479 = EUR 10.4m. The engine's CATALYST_DELIVERY_WINDOW reads every field UNAVAILABLE and calls the next filing 'the first filed set of these figures'. The evidence contradicts this: the H1 2021 report already filed revenue of 109.0 mEUR, adj. EBITDA of 28.7 mEUR and operating cash flow before working capital of 27.0 mEUR. The UNAVAILABLE is a gap in the engine's sources, and the next filing will re-test those figures, not supply them for the first time.
- P71: The events that would actually pay the short come 6-24 months out. (1) The KingsIsle earn-out of up to USD 84m depends on 2021 revenues, so its fair value can only settle after FY2021 closes. Going by the FY2020 report (approved 28 April 2021), the FY2021 annual report should land around late April 2022, about 7 months away. It will carry the earn-out remeasurement and the goodwill test on goodwill that rose to EUR 285.4m at 30 June 2021. (2) LKQD was acquired on 4 January 2021, so Media first compares like for like in the Q1 2022 report (date not in the dossier). Platform 161 laps from Q3 2021. (3) Factor 5 dated the rate-band mean reversion that would de-rate Games toward the 10.8x Smaato multiple at roughly 12-24 months. Meanwhile, upside events run continuously from today. Management reports more than 270 mEUR of free liquidity to 'act fast on M&A', with 80 mEUR of bond framework still untapped. Each deal at about 10.8x, against a group at about 14-15x (Factor 16), can gap the price up through the stop above the EUR 6.51 high, which is 16% away (S3). Factor 18 found no hedge, and the borrow fee is UNAVAILABLE.
- P72: The company's capital structure and anchor investor are set to a 2024-2026 horizon. Oaktree took about 9% at EUR 2.14 in January 2021 with a stated 3-5 year horizon. The senior secured floating bond (3M EURIBOR + 5.75%) now has EUR 270m drawn (80 in November 2020, 40 in March 2021, 150 in June 2021) of a EUR 350m framework, maturing in 2024. The EUR 25m 7.00% unsecured bond runs 'until 11 October 2024 at the latest'. In total about EUR 295m of bonds fall due in 2024, roughly 37 months after the analysis date. Options under the ESOP can be exercised from May 2024 at the earliest. The near events a medium-horizon long could use are already priced: Smaato is in guidance, and MSCI Small Cap inclusion came in May 2021. Factor 16 put the interest cost of +100bp above any floor at about EUR 2.7m a year. The floor is not disclosed.
- P4: The engine's recession probability is UNAVAILABLE, so the macro tail risk cannot be weighted. The observable readings are: real GDP +9.4%, CPI 3.9%, 10Y TIPS real yield -1.01%, 10Y-2Y spread +0.01%, VIX 20.8 and CAPE 38.0x (S4, S6, S8). The only dated macro event inside the gate is the FOMC on 21-22 September 2021. It sets USD rates, while MGI's cost of debt floats on 3M EURIBOR, and the ECB path is not in the dossier. The filing rates interest risk as low because of the low-rate phase. Management dates the cookie and identifier changes only as developments 'throughout 2021 and 2022'. The half-year report credits Media's H1 2021 growth partly to returning, reopening-driven ad budgets.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "MGI financial calendar 2021-2022: publication dates of the Q3 2021 interim report, the FY2021 annual report and the Q1 2022 interim report, plus the K (MISSING)
- {"data": "The holder's portfolio mandate: intended holding period per position type, short-book borrow terms and fee for MGI, and the single-position risk budge (MISSING)
- {"data": "3M EURIBOR forward curve and ECB deposit-rate guidance at 2021-09-17, plus the floor terms of bond SE0015194527, alongside the engine's recession prob (MISSING)

### Point 25 -- his section 5.5

*Homm's question:* Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

*The engine's step:* Paradox Setup (Great Company vs Good Investment) -- EVALUATED

**Conclusion**

The engine leaves the quadrant UNRESOLVED because both business quality and price-vs-valuation read UNAVAILABLE. On figures derived from the filing, the stock fits neither branch of the paradox cleanly.

It is not a great company priced as a bad long. Reported returns (about 4.6% FY2020, about 7.8% annualised H1 2021) have not cleared management's own roughly 6.9% hurdle, and management says returns come second to growth.

It is closest to 'mediocre company, bad short':
- The better business (Games) already carries a premium of about 17-18x.
- The weak business (Media) is in a cyclical upswing.
- The price sits inside the EUR 4.5-5.8 range of cash run-rate values.
- The premium itself funds per-share-accretive deals.

Intrinsic value therefore justifies no long and only a small valuation short with a stop above EUR 6.51. Still open: a market-based WACC, the organic growth split by segment, KingsIsle's own earnings, and borrow cost and short interest, which read UNAVAILABLE.

**Evidence it rests on**

- P73: The engine reports the ROIC-WACC spread as UNAVAILABLE, so the quality half of the paradox has to be derived from the filing. FY2020 reported EBIT was kEUR 11,041. Invested capital was about EUR 238.4m (equity kEUR 176,845 plus net interest-bearing debt of EUR 61.6m), so EBIT returned about 4.6% pre-tax. The company's own pre-tax hurdle, from its goodwill test, is 6.5% for Games and 7.9% for Media, about 6.9% when weighted by goodwill. H1 2021 EBIT of kEUR 13,185, annualised, returns about 7.8% on June capital of about EUR 337.0m, which is inside that band rather than above it. Factor 12 found the same. Management states this priority itself in the capital-management note.
- P74: The two halves of the paradox sit in different segments.

Games is the better business:
- H1 2021 adj. EBITDA of 21.4 mEUR on revenue of 55.4 mEUR (about 39%).
- Owned KingsIsle IP and title-level lock-in through guilds (Factor 13).
- Factor 15's sum of the parts, with Media and Smaato at deal value, implies the market pays about 17-18x Games' run-rate adj. EBITDA. The only deal multiple in the dossier is about 10.8x, for Smaato, an ad-tech asset, so this comparison is not like for like.

Media is the weaker business:
- H1 2021 adj. EBITDA of 7.3 mEUR on revenue of 53.6 mEUR (about 14%).
- EY valued the acquired Verve Group Media Wireless trademark at kUSD 546 and its technology at kUSD 237. Platform 161 cost a fixed kEUR 4.
- Yet Media carries the momentum: Q2 revenue rose 159% to 29.1 mEUR (including LKQD) and the adj. EBITDA margin rose from 11% to 16%.
- P75: Homm's third question asks whether intrinsic value justifies an investment, whatever the company's quality. The engine's price-vs-valuation reading is UNAVAILABLE. Factor 15 builds a DCF from the filing: EUR 4.90 per diluted share (157.7m diluted shares) on a pro-forma unlevered FCF base of about EUR 40m, with an 8% post-tax WACC, 10% growth for five years and 2% terminal growth. That model gives about EUR 23.9 of EV per euro of base and EUR 184.1m of pro-forma net debt.

For the base I take operating cash flow before working capital minus own work capitalised, less about EUR 3.1m of other capex, plus about EUR 7.4m for Smaato.
- H1 2021 run-rate: (27.0 - 10.56) x 2 = 32.9m, so the base is about 37.2m, worth about EUR 4.5 a share.
- Q2 2021 run-rate: (15.86 - 5.48) x 4 = 41.5m, so the base is about 45.8m, worth about EUR 5.8 a share.

The EUR 5.61 price sits between these two values. The sum of the parts at deal multiples gives EUR 3.65-3.91.
- P4: At EUR 5.61 x 149.68m shares (about EUR 840m) plus EUR 184.1m of pro-forma net debt, EV is about EUR 1,024m. That is about 14.6-15.8x the updated FY2021 adj. EBITDA guidance of 65-70 mEUR. Smaato was bought at about 10.8x (EV of EUR 140m on 13 mEUR of expected adj. EBITDA). Equity issue prices have risen through 2021: Oaktree's shares in January at EUR 2.14, and the May issue at roughly EUR 4.3 (about 90 mEUR for about 20.9m new shares, 128.75m to 149.68m). Management says it manages the mix of equity and debt deliberately.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Filing text
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Engine-measured ROIC and market-based WACC for the company at 2021-09-17: equity beta, market capitalisation, and the terms of bond SE0015194527 inclu (UNAVAILABLE)
- {"data": "Engine-resolved fair value / price-vs-valuation for the company (DCF with a measured share count, peer multiples from listed games and ad-tech compani (UNAVAILABLE)
- {"data": "KingsIsle standalone 2021 revenue and adj. EBITDA, the carried fair value of the up-to-USD-84m earn-out, and organic growth by segment (Games vs Media (MISSING)

### Point 26 -- his section 5.6

*Homm's question:* What is already reflected in the share price?

*The engine's step:* Consensus Skew & Priced-in Growth -- EVALUATED

**Conclusion**

Three things are already in the price. First, the good news since late May: the first guidance, Smaato and the H1 beat lifted market value by about EUR 200m from the company's EUR 640m end-May figure. Second, the Q2 2021 cash run-rate, treated as a floor growing about 10-13% a year. Third, a roll-up premium of about EUR 270-310m over Smaato's deal multiple, of which the liquidity already raised explains only about EUR 65-85m. Neither the bull case (36% organic growth sustained) nor the bear case (Media falling back toward its 9% FY2020 margin, with a de-rating to deal multiples) is priced. On a 10% surprise, the fall with de-rating (-33%) is about three times the gain on an in-line beat (+10.5%), so a small short has a favourable skew concentrated in the Q3 report. Still open: there is no analyst consensus, implied volatility, short interest or event-day price data, so management guidance stands in for consensus and the EUR 200m re-rating cannot be split by event.

**Evidence it rests on**

- P76: The company put its market capitalisation at EUR 640m at the XETRA close on 28 May 2021, just after the May MSCI Small Cap inclusion. On the 149.68m shares at 30 June 2021 that is about EUR 4.28 a share. It matches the May placement: 20.93m new shares (149.68m less the 128.75m after the January Oaktree issue) for 'app. 90 mEUR', about EUR 4.30 gross, booked as EUR 84.4m net of costs. At EUR 5.61 (S3) the same share count is worth about EUR 840m, up 31% (about EUR 200m) in under four months. Three things were published in that time: the first 2021 guidance on 30 June (revenue 220-240 mEUR, adj. EBITDA 60-65 mEUR), the Smaato signing on 13 July (EUR 140m EV for 13m of expected adj. EBITDA, adding 14/5 mEUR to 2021 guidance) and the H1 report on 31 August (adj. EBITDA 28.7 mEUR). Oaktree paid EUR 2.14 in January. The 52-week range is EUR 1.23-6.51, so the stock sits 13.8% below its high.
- P77: Factor 15 found that at EUR 5.61 (diluted EV about EUR 1,069m) the price needs the ~EUR 40m pro-forma unlevered FCF base to grow about 13% a year for five years at an 8% post-tax rate. Put another way, it needs a base of about EUR 44.7m growing 10%. On the same definition, Q2 2021 annualised gives about EUR 46m: 15.9m operating cash flow before working capital minus 5.5m own work capitalised, times four, minus 3.1m other capex, plus 7.4m for Smaato. The group reported 36% organic growth in Q2 2021 (37% in H1). Media revenue was 29.1m against 11.2m (+159%, including Platform 161 and LKQD). Media adj. EBITDA margin was 16% in Q2 2021, against 11% in Q2 2020 and 9% in FY2020. Management attributes Media's growth partly to the post-covid ad environment.
- P78: Factor 15's sum of the parts gives EUR 3.65-3.91 per diluted share (157.7m). It values the segments' run-rate adj. EBITDA at Smaato's 10.8x, adds Smaato at its EUR 140m price and deducts EUR 184.1m of pro-forma net debt. EUR 5.61 is EUR 1.70-1.96 above that, about EUR 270-310m or 30-35% of the price. The company reports 'more than 270 mEUR free liquidity': EUR 246.1m cash at 30 June plus the undrawn EUR 30m RCF. Smaato takes EUR 140m of it. The KingsIsle earn-out of up to USD 84m (about EUR 68m at 1.2271) depends on 2021 revenue and has a claim on the rest.
- P4: H1 2021 figures: EBITDA EUR 26.6m, depreciation and amortisation 13.4m (of which PPA 5.1m), financial result -6.7m, EBT 6.5m, net result 5.6m. Trailing GAAP P/E is about 107x (Factors 11 and 14), against the 51.6x peer median and the S&P's 34.7x (S6). EV over ex-Smaato guided adj. EBITDA is about 14.1x, against Smaato's 10.8x. Factor 16 found that the H2 guidance implies an adj. EBITDA margin of about 28%, against 26.8% in Q2. The 52-week range is EUR 1.23-6.51 and asset beta is 0.71. Options implied volatility and short interest are UNAVAILABLE.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "Sell-side consensus estimates at 2021-09-17 for Media and Games Invest SE FY2021-FY2022 revenue, adj. EBITDA and EPS (FactSet/Bloomberg, or the resear (MISSING)
- {"data": "Options implied volatility, short interest and securities-lending borrow fee for MGI shares (XETRA / Nasdaq First North) at 2021-09-17", "question": " (UNAVAILABLE)
- {"data": "Daily MGI closing prices 2021-05-28 to 2021-09-17, including the price reactions to the 30 June 2021 guidance, the 13 July 2021 Smaato signing and the (MISSING)

### Point 27 -- his section 5.7

*Homm's question:* Are inherent biases creeping in?

*The engine's step:* Cognitive Bias Audit -- EVALUATED

**Conclusion**

The biases this audit can find sit in how the evidence was built, not in anyone's emotions. Three of them push the earlier steps toward a short. First, the 'software' label applies US software, US macro and US large-cap benchmarks to a EUR small cap whose earnings are 75% Games, while every measurable lever for the short comes from Media. Second, the downside rests on one deal multiple that MGI negotiated as buyer, so three of the roughly EUR 4 downside markers count as one piece of evidence. Third, the coupon-rate channel was overweighted: it is worth only about EUR 0.15 a share per 100bp. The strongest case against the short stands unrefuted: 37% organic growth at 14.1x versus Smaato's 20% at 10.8x, and a 356% run on only about EUR 4.5m of daily volume. The short survives only as a conditional, token-size idea after a negative Q3 that also reaches Games, and the flat verdict of Points 21-24 is the position after correcting for these biases. Still open: the currency exposure is real but cannot be measured because there is no geographic split, and the filing's risk note offers no test of a short because it rates every financial risk low. The dossier also cannot show the analyst's own emotional bias, the investor's book currency or the cost of borrow.

**Evidence it rests on**

- P79: The dossier calls the priced equity 'Verve Group Media' and classifies it as Software - Application. It benchmarks the company against US application-software peers (CRM, ADP, ADBE, INTU, ROP, SSNC; median P/E 51.6x) and names the FOMC as a catalyst. In the filing, Verve Group Media Group is only the media brand of Media and Games Invest. The issuer is domiciled in Malta, reports in EUR and is listed on Frankfurt Scale and Nasdaq First North. In H1 2021 Games earned 21.4 of 28.7 mEUR of segment adj. EBITDA (75%) on 55.4 of 109.0 mEUR revenue. Media earned 7.3 mEUR (25%) on 53.6 mEUR (49% of revenue). Even with Smaato's 13 mEUR added pro forma, Media would be only about 39% of run-rate adj. EBITDA: (7.3x2+13)/(28.7x2+13) = 27.6/70.4.
- P80: Three of the short's downside markers rest on one input: Smaato's EV of EUR 140m over 13 mEUR of expected 2021 adj. EBITDA (10.8x). They are Factor 11's EUR 4.20 (10.8x on the 62.5 mEUR midpoint of guidance excluding Smaato), Factor 15's sum-of-the-parts range of EUR 3.65-3.91, and Point 26's de-rating case of EUR 3.76. MGI negotiated that price as buyer with a single seller, Shanghai Qiugu Investment Partnership, and the filing says Smaato is expected to grow about 20% organically. MGI itself trades at about 14.1x (EV of about EUR 883.8m over 62.5 mEUR) after 37% organic growth in H1 2021.
- P81: Note 19 rates interest risk as low, while about EUR 270m of senior secured bonds (EUR 350m framework less EUR 80m still available) pay 3M EURIBOR + 5.75%. 3M EURIBOR stood at -0.548% in August 2021 (FRED IR3TIB01EZM156N, fetched by Factor 15). The filing does not say whether the reference rate is floored at zero. Factor 15 found that the discount rate moves value per share from EUR 6.15 (7%) to EUR 4.90 (8%) to EUR 4.00 (9%). The filing has no Item 1A. Its risk note rates credit, liquidity and interest risk all as low, so the company's own risk register contains no item that would falsify a short.
- P4: Note 19 says the group does not hedge currency. It also says a 10% rise of the euro against the dollar would have no fundamental effect on equity or profit, but that was written on the FY2020 base. Since then MGI has bought KingsIsle, which is 'solely focused on the U.S. Video Gaming market', for kUSD 177,521, including kUSD 141,387 of goodwill. At the filing's 1.2271 closing rate that is about EUR 144.7m and EUR 115.2m. The deal carries up to USD 84m (about EUR 68.5m) of earn-out, and MGI also bought the US-based LKQD. The group discloses no revenue or earnings by geography or currency.
- P5: MGI was included in the MSCI Germany Small Cap Index in May 2021, at a stated market cap of EUR 640m. At EUR 5.61 (S3) on 149.68m shares it is now worth about EUR 840m. Average trading in April 2021 was about EUR 4.5m a day across all venues, about 0.54% of market cap. Bodhivas (27.7%) and Oaktree (9.1%, with a 3-5-year horizon) together hold 36.8%, which leaves a float of about EUR 531m outside those two holders. The price is 4.6x the 52-week low of EUR 1.23 and 13.8% below the EUR 6.51 high. Short interest, borrow fee and implied volatility are UNAVAILABLE.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 1: Business
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "EV/EBITDA and organic growth at 2021-09-17 for listed games publishers (Stillfront, Embracer) and ad-tech platforms (Magnite, PubMatic, Digital Turbin (MISSING)
- {"data": "MGI Q3 2021 interim report: Games and Media organic revenue growth, Games adj. EBITDA, KingsIsle standalone revenue and adj. EBITDA, and the carried f (MISSING)
- {"data": "MGI revenue and adj. EBITDA by currency (EUR/USD) or by geography, FY2020 and H1 2021", "question": "Kommt es durch die Investition zu unbewussten Ver (MISSING)

### Point 28 -- his section 5.8

*Homm's question:* Is the probability of generating alpha high?

*The engine's step:* Alpha Potential at Lower Volatility -- EVALUATED

**Conclusion**

At this date the answer to Homm's question is no on both halves. On volatility, the 0.71 beta measures co-movement, not risk. The share correlates at most 0.29 with anything measured and trades at 4.6x its 52-week low, so its own volatility is very probably well above the market's. The engine's LOWER_VOLATILITY_THAN_MARKET label therefore does not carry over to the position. On excess return, nothing can be measured because no target was resolved, and the stand-ins from earlier steps give a short close to zero expected alpha: a valuation band that straddles EUR 5.61, a +1.2% top-down expected move, and organic growth above plan. The one statable reason a short would beat the index is a rate rise that hits a floating-rate, issuance-funded roll-up harder than its beta, and that channel is dormant. Still open: the share's realized volatility and the beta's benchmark, a consensus target, and the borrow cost.

**Evidence it rests on**

- P82: The engine measures a beta of 0.71 and labels the share LOWER_VOLATILITY_THAN_MARKET. The beta's benchmark, window and R-squared are not stated (Factor 7 noted this). Over 252 trading days to 2021-09-17, Factor 18 measured the share's correlation at +0.29 with the sector ETF EXV3.DE, which means they share 8.4% of their variance. Its correlation with any engine peer was at most +0.17, and none of the 49 cross-sector names with price history reached 0.6. The share trades at EUR 5.61 against a 52-week range of EUR 1.23-6.51, about 4.6x its low.
- P83: EXPECTED_EXCESS_RETURN and RETURN_PER_UNIT_OF_MARKET_RISK read UNAVAILABLE because no target price was resolved. The only stand-ins are earlier steps' analysis, not measurements:
- Factor 15's DCF gives a central value of EUR 4.90, 12.7% below EUR 5.61, and EUR 2.8-6.3 across growth assumptions. EUR 5.61 is reached at a 7.4% post-tax discount rate, or on a cash base of about EUR 45m, which the Q2 2021 run-rate already reaches: operating cash flow before working capital of 15.9 mEUR less 5.5 mEUR of own work capitalised gives 10.4 mEUR for the quarter, against a break-even of about 10.1 mEUR.
- Factor 7's probability-weighted scenarios put the stock's expected 6-12 month move at about +1.2%.
- Borrow fee and short float read UNAVAILABLE.
- P84: The half-year report states for Q2 2021:
- organic growth of 36%, 'well above plan', against the strongest pandemic quarter as the comparison base;
- group revenue up 90% to 57.1 mEUR;
- adj. EBITDA up 127% to 15.3 mEUR.
2021 guidance is 220-240 mEUR revenue and 60-65 mEUR adj. EBITDA without Smaato, and 234-254 / 65-70 with it (FY2020: 140.2 / 29.1). The share joined the MSCI Germany Small Cap index in May 2021. It trades at 4.6x its 52-week low. Its exact one-year return is not in the dossier, so it cannot be compared directly with the sector ETF's +33.3%.
- P4: About EUR 270m of senior secured bonds pay 3M EURIBOR + 5.75%. 3M EURIBOR was -0.548% in August 2021 (Factor 15's FRED read), and any floor is undisclosed. The annual report rates interest risk as low 'due to the current low-interest phase'. The half-year report expects leverage (net interest-bearing debt / adj. EBITDA) to return from 1.0x to 2-3x after Smaato. Factor 15 found the discount rate is the valuation's main swing factor: EUR 6.15 a share at 7%, 4.90 at 8% and 4.00 at 9% post-tax, roughly 20% of value per point.

**Sources**

- Active Share & Factor Tilts Engine -- DERIVED_METRIC (computed by this engine, not quoted): The engine measures a beta of 0.71 and labels the share LOWER_VOLATILITY_THAN_MARKET. The beta's benchmark, window and R-squared are not stated (Factor 7 noted this). Over 252 trading days to 2021-09-17, Factor 18 measured the share's correlation at +0.29 with the sector ETF EXV3.DE, which means they share 8.4% of their variance. Its correlation with any engine peer was at most +0.17, and none of the 49 cross-sector names with price history reached 0.6. The share trades at EUR 5.61 against a 52-week range of EUR 1.23-6.51, about 4.6x its low.
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "The share's 252-day realized volatility of daily returns on Xetra, the realized volatility of DAX / STOXX Europe 600 over the same window, and the ben (MISSING)
- {"data": "A resolved target price, or the analyst consensus price target and FY2021/FY2022 EPS estimates for MGI as of 2021-09-17", "question": "Werde ich mit h (UNAVAILABLE)
- {"data": "Securities-lending borrow fee, utilisation and short float for MGI shares on Xetra and Nasdaq Stockholm as of 2021-09-17", "question": "Werde ich mit  (UNAVAILABLE)

### Point 29 -- his section 5.9

*Homm's question:* Do I have a legal information edge?

*The engine's step:* Legal Info Edge & Proprietary Data -- EVALUATED

**Conclusion**

There is no legal information edge. The analysis rests only on the company's own filings and engine data. There was no competitive verification (no employees, publishers, licensors or advertisers), the insider register is UNAVAILABLE, and the variables the bear case turns on (geographic and iOS exposure, segment organic growth, owned-IP share) are hidden from every investor equally. Coverage is rising fast: MSCI Small Cap since May 2021, about 0.7% of the market cap traded daily, three equity bookrunners and Oaktree with management access in 2021, and a price 4.6x its low. The best-informed holders therefore sit on the long side. The only finding that may be under-discussed is that up to about EUR 9.2m owed to the CEO's vehicles at end-2020 sat outside the company's leverage KPI and was reported differently in its two documents. That is a public-document reading, small and now settled to zero, not an edge. By Homm's rule, position size stays minimal. Still unknown: analyst coverage and consensus, short interest, and the primary channel checks that alone could create an edge.

**Evidence it rests on**

- P85: Information coverage is rising quickly, and the people with the best information are on the long side. The company says that in May 2021 it moved from the MSCI Germany Micro Cap Index to the Small Cap Index. It gives its market cap as 640 mEUR at end-May (XETRA price, 28 May 2021) and its April 2021 trading volume as about 4.5 mEUR per day, roughly 0.7% of that cap every day (April volume over the May cap, so approximate). At EUR 5.61 on 149.68m shares the cap is now about EUR 840m (S3 price, interim share count), and the share price is 4.6x its 52-week low of EUR 1.23. Three groups did diligence in H1 2021 with access to management that this analysis does not have: Oaktree, which signed a EUR 25m directed issue at EUR 2.14 and now holds 9.1%; an ABB of about 90 mEUR 'led by Carnegie, Jefferies and Swedbank'; and Pareto Securities, retained for the next bond. The dossier has no analyst count and no consensus estimate, and short interest reads UNAVAILABLE.
- P86: The variables that would decide the thesis are not disclosed to anyone:
- There is no revenue split by geography. Note 5 says the group does not use geographic information and that collecting it 'would result in disproportional costs'. Yet Note 38 reports average headcount for 12 countries (Germany 472, North America 108, Netherlands 18, Turkey 17, Brazil 15, India 11, China 10 and others), and the group has 42 subsidiaries, each tied to a country.
- Organic growth is given only for the group (36% in Q2 2021), not by segment.
- There are no player KPIs, no Media take rate, and no split of games revenue between owned IP and licensed titles.
- The ownership register is opaque even to the issuer. The interim's shareholder note says Clearstream is the custody agent for German-traded shares and that the issuer has 'very limited information' on those holders. The 19 named holders add up to only about 51.7% of the shares.
- P87: The company's own leverage KPI is defined in the interim as 'Net Interest Bearing Debt divided by adj. EBITDA for the past 12 months excluding shareholder and related party loans'. The amounts owed to related parties at 31 Dec 2020 are exactly where the two documents disagree:
- The audited Note 37 gives Bodhivas GmbH, the CEO's vehicle, as kEUR 0 (2019: kEUR 2,162) plus kEUR 2,500 owed to Jarimovas GmbH. Note 37 calls the Jarimovas balance current; the balance sheet shows it as non-current.
- The interim's Note 13 restates the Bodhivas balance at the same date as kEUR 6,707.
Both balances are kEUR 0 at 30 Jun 2021, and the interim does not say how they got there. Up to about EUR 9.2m (6,707 + 2,500) sat outside the 2.1x leverage figure reported for Dec 2020 (net interest-bearing debt 61.6 mEUR). Including it gives about 2.43x on adj. EBITDA of 29.1 mEUR, or about 2.67x on reported EBITDA of 26.5 mEUR.
- P4: This analysis acquired no information beyond public documents. It has no input from employees, publishers (Media's suppliers), licensors (Games' suppliers), advertisers (Media's customers) or unions. The engine reads INSIDER_ACTIVITY as UNAVAILABLE, and Factor 19 found the BaFin managers'-transactions register incomplete for the 12 months before 17 Sep 2021. Factor 19 also lacked Kununu and Glassdoor histories, and Factor 13 lacked any third-party market-share data. PATENT_PORTFOLIO_CITATIONS and CLINICAL_TRIALS_COUNT read UNAVAILABLE. That is a data gap, and it barely matters here: Factor 13 found the acquired ad-tech platforms valued by EY at kUSD 237 to kEUR 3,779 by reproduction or development cost. Every claim about market position ('leading' DSP, the first-party-data edge, 36% organic growth) comes from management. Even EY's purchase price allocations were built on business plans 'provided' by management.

**Sources**

- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis
- ANNUAL_REPORT filed 2021-04-28, Filing text

**It lacked**

- {"data": "Short interest as % of free float and securities-lending utilisation / borrow fee for Media and Games Invest SE shares (XETRA and Nasdaq Stockholm), A (UNAVAILABLE)
- {"data": "Sell-side coverage list and consensus FY2021-2023 revenue, adj. EBITDA and EPS for Media and Games Invest SE as of September 2021 (company IR analyst  (MISSING)
- {"data": "Channel checks with Media-segment publishers and demand partners on take rate and iOS/third-party-cookie revenue share, plus app-intelligence activity (MISSING)

### Point 30 -- his section 5.10

*Homm's question:* Impact on the portfolio structure

*The engine's step:* Portfolio Covariance & Risk Contribution -- EVALUATED

**Conclusion**

The short fits the target structure only as a small, time-limited satellite position: about 1.5% of NAV at most, and EUR 1-2m at most given about 4.5 mEUR of daily turnover. It is neither a core position nor a hedge. The 0.71 beta reflects weak co-movement (sector correlation 0.29, peers 0.17 or less), so about 92% of its risk is stock-specific. Its share of portfolio variance grows with the square of its weight while it barely changes net beta (about -0.011 at 1.5%). It also raises the short quota in an expansion that works against shorts (top-down payoff -0.60) and loses value the longer it is held. Still open: the actual holdings, and therefore its real covariance with the book; realized volatility and the beta's benchmark; current ADV and borrow cost; and how it behaves in a crash, since recession probability is UNAVAILABLE.

**Evidence it rests on**

- P88: The engine measured a beta of 0.71 against the market but did not state which benchmark it used. Factor 7 could not identify it either. Factor 18 measured 252-day price correlations to 2021-09-17: the sector ETF EXV3.DE is +0.29, and the seven US software peers range from +0.00 (ADP) to +0.17 (SSNC). None of the 49 cross-sector names with price history reaches 0.6. The share trades at EUR 5.61 in a 52-week range of EUR 1.23-6.51. The high is 5.3x the low, and the price is 4.6x the low. Recession probability reads UNAVAILABLE, so the engine's MARKET_CRASH_CORRELATION line cannot be computed.
- P89: The earlier steps give this short low conviction:
- Factor 7: top-down CRV of about 0.8:1 (the engine's TOP_DOWN_PAYOFF is -0.60 against the short in an EXPANSION regime, VIX 20.8).
- Factor 15: valuation CRV of about 1.5:1.
- Factor 17: 'only a small short with a stop above EUR 6.51'.
That stop is 16.0% above EUR 5.61 (6.51/5.61 = 1.160). Factor 18 found no counter-position that qualifies. Options IV and the borrow fee read UNAVAILABLE, so no derivative hedge can be costed.
- P90: The half-year report puts average trading volume at about 4.5 mEUR per day across all exchanges in April 2021. It gives a market capitalisation of 640 mEUR at 28 May 2021. Bodhivas holds 27.7% of the 149.68m shares and Oaktree 9.1%, so 36.8% sits with controlling or long-horizon holders. Short float and borrow fee read UNAVAILABLE.
- P4: The macro regime is EXPANSION: real GDP +9.4%, 10Y TIPS real yield -1.01%. The engine scores the top-down payoff for this short at -0.60. Factor 7's probability-weighted scenarios give an expected stock move of about +1.2%. The company reports 36% organic growth in Q2 2021. The borrow fee reads UNAVAILABLE.

**Sources**

- Portfolio Beta & Covariance Risk Model -- DERIVED_METRIC (computed by this engine, not quoted): The engine measured a beta of 0.71 against the market but did not state which benchmark it used. Factor 7 could not identify it either. Factor 18 measured 252-day price correlations to 2021-09-17: the sector ETF EXV3.DE is +0.29, and the seven US software peers range from +0.00 (ADP) to +0.17 (SSNC). None of the 49 cross-sector names with price history reaches 0.6. The share trades at EUR 5.61 in a 52-week range of EUR 1.23-6.51. The high is 5.3x the low, and the price is 4.6x the low. Recession probability reads UNAVAILABLE, so the engine's MARKET_CRASH_CORRELATION line cannot be computed.
- Stress-Testing & Value-at-Risk Engine -- DERIVED_METRIC (computed by this engine, not quoted): The earlier steps give this short low conviction:
- Factor 7: top-down CRV of about 0.8:1 (the engine's TOP_DOWN_PAYOFF is -0.60 against the short in an EXPANSION regime, VIX 20.8).
- Factor 15: valuation CRV of about 1.5:1.
- Factor 17: 'only a small short with a stop above EUR 6.51'.
That stop is 16.0% above EUR 5.61 (6.51/5.61 = 1.160). Factor 18 found no counter-position that qualifies. Options IV and the borrow fee read UNAVAILABLE, so no derivative hedge can be costed.
- ANNUAL_REPORT filed 2021-04-28, Item 7: Management's Discussion and Analysis

**It lacked**

- {"data": "The actual portfolio holdings with weights and their 252-day daily return series, so the short's correlation with the book and its marginal contributi (MISSING)
- {"data": "VRV realized 1-year daily volatility, the benchmark, window and R-squared behind the 0.71 beta, and 20-day average daily traded value on Xetra and Nas (MISSING)
- {"data": "Securities-lending borrow fee, utilisation and short float for the shares at 2021-09-17, plus a recession-probability series to compute crash-state co (UNAVAILABLE)
