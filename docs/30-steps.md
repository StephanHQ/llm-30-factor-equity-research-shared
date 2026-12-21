# The 30 steps in detail

This page goes through every step the tool runs, in Homm's order. For each step it shows:

- **Homm's question and his sub-questions.** This is what Claude is asked. The tool sends them in Homm's original German, word for word from his method manual (`course-pdf-34.pdf`). The English here is this project's translation. The German text is in [homm_method_spec.json](../src/router/data/homm_method_spec.json).
- **Measured first.** The figures the engine works out for the company at the analysis date and puts into the prompt. A figure it could not get is marked `UNAVAILABLE`, and Claude is told to treat it as unknown rather than fill the gap.
- **Where Claude has to judge.** The part of the question that no figure answers. The prompt names it, so Claude spends its effort there.
- **Homm's worked examples.** The pages where Homm answers the same step in each of his six case studies.

[How every step is asked](#how-every-step-is-asked) · [Factors 1–10: economy, market and industry](#factors-110-economy-market-and-industry) · [Factors 11–20: the company and its valuation](#factors-1120-the-company-and-its-valuation) · [Points 21–30: checking the thesis](#points-2130-checking-the-thesis)

## How every step is asked

Before the steps run, the engine collects dated prices, filings, fundamentals and macro data into a research dossier. A first model call proposes the investment category, the direction, the catalysts, the conditions that would end the thesis, and an initial target, stop and reward-to-risk ratio. Every step then reads that dossier.

Each step's prompt has the same five parts:

1. **Homm's question and sub-questions.** Claude works through the ones the evidence can support and says plainly which it could not answer, and why.
2. **The step's subject.** Factors 1–10 are about the economy, the market and the industry. The company enters as one member of its industry, and directly only where Homm's question names it. Points 21–30 each put one question to the thesis and leave the others to their own points.
3. **The values the engine measured**, listed under each step below.
4. **Where judgment is needed**, also listed below.
5. **Two rules.** Every premise must rest on a specific fact: a filing sentence, a contract term, a named competitor or a measured figure. A premise that would read the same for any company in the sector does not count. And figures are compared only on the same basis: segment with segment, reported with reported, result with result, the same period and currency.

Each answer is a short chain of premises. Every premise gives a fact, the economic mechanism behind it and what it means for the investment. Then comes a conclusion, a status (`EVALUATED`, `NOT_COMPUTABLE` or `NOT_EVALUABLE`) and a list of the data the step lacked. No step gives a score or a grade.

A second model call checks Factors 1–20: the evidence, the figures and the reasoning. Where it finds a problem, the step revises its answer once, and anything still open is marked `FLAGGED`. Points 21–30 run only with `--points` and are outside that check. Factor 15 is the only step that can fetch evidence and run the DCF calculator itself by default (`HOMM_STEP_TOOLS`). Its central valuation scenario carries forward to Factor 17 and to the points.

### Homm's six worked cases

| Case | Company | Analysis date | Homm's case study |
| --- | --- | --- | --- |
| LMT | Lockheed Martin | 2021-02-11 | `course-pdf-37.pdf` |
| CCJ | Cameco | 2019-12-01 | `course-pdf-38.pdf` |
| M8G | blockescence (later Verve) | 2018-06-09 | `course-pdf-41.pdf` |
| SAX | Ströer | 2019-05-28 | `course-pdf-39.pdf` |
| OTLY | Oatly | 2021-08-21 | `course-pdf-36.pdf` |
| ATEC | Alphatec | 2021-10-20 | `course-pdf-40.pdf` |

The case studies are Homm's course material, so they aren't part of this repository. The [README](../README.md#reproducing-the-case-comparison) says where licensed copies come from. The page numbers below are the PDF's own page numbers.

## Factors 1–10: economy, market and industry

### Factor 1: Sector wind and market environment

**Homm asks:** What is the current market environment, and does it give the industry a tailwind or a headwind?

- How is GDP developing?
- How are the central banks acting on policy-rate decisions and the money supply?
- How is inflation developing?
- How is the unemployment rate developing, in the regional as well as the global economy?
- How are companies' inventories developing?
- How are companies' profit margins developing?
- What phase is the credit cycle in?
- How are companies' order books developing?
- How are consumer expectations developing?
- Can I classify the current phase as expansion, boom, recession, depression or stagflation?
- Do indicators point to a change of cycle phase, in the short, medium or long term?
- Does the current market environment offer a tailwind, or a threat, for the industry in question?

**Measured first:** the economic phase the engine reads from central-bank and statistics data (expansion, boom, stagflation, recession or crisis) and how it changed in the months before. Homm's leading indicators over two years: unemployment, new orders, consumer sentiment and the yield curve. The policy rate, money supply, inflation, credit conditions and business inventories. The company's sector and industry, and Homm's table of which sectors lead and which lag in each phase.

**Where Claude has to judge:** whether the phase is a tailwind or a headwind for this industry in particular, not for the market as a whole, and through which channel it reaches the industry.

**Homm's worked examples** (section 3.1 of each case): LMT p. 8 · CCJ p. 8 · M8G p. 8 · SAX p. 9 · OTLY p. 8 · ATEC p. 8. Code: [step_01_sector_wind.py](../src/workflows/macro/step_01_sector_wind.py)

### Factor 2: Market demographics

**Homm asks:** What are the demographics of the relevant market, and how do they affect demand?

- What is the industry's current situation?
- What phase are the industry and the market in? Is demand greater than, equal to or less than supply?
- How large is the addressable market, and which factors play a role: income, age group, gender, cultural preferences, psychological health, other?
- Is the industry riding a secular trend?
- What is the average annual growth rate?

**Measured first:** one demand series matched to the industry, with its trend up to the date. Healthcare gets the growth of the population over 65, defence gets US defence spending and world military spending, technology gets internet use, and consumer and other industries get population growth.

**Where Claude has to judge:** the size and growth of the industry's addressable market, which demographic drivers really move its demand, and whether it rides a secular trend. Population growth is only a stand-in.

**Homm's worked examples** (section 3.2): LMT p. 12 · CCJ p. 12 · M8G p. 12 · SAX p. 14 · OTLY p. 11 · ATEC p. 12. Code: [step_02_demographics.py](../src/workflows/macro/step_02_demographics.py)

### Factor 3: Money flows and valuation multiples

**Homm asks:** Where is money flowing now and in the near future?

- How are the central banks acting on the money supply?
- Which sector ETFs see the largest inflows and outflows?
- How large is the volume of corporate transactions?
- How are private equity and venture capital investments in this industry developing?
- Are intermediaries pushing into the market (intermediation)?
- Are intermediaries being eliminated altogether (disintermediation)?
- Are old intermediaries being displaced by new ones, or brought back (reintermediation)?
- Is a de-rating or a re-rating ahead?

**Measured first:** the sector ETF's one-year return against the S&P 500, a reading of money supply and liquidity, and the median P/E of the company's peers.

**Where Claude has to judge:** intermediation and disintermediation, and whether a sector-wide re-rating or de-rating is in prospect. Homm counts flows in the industry's favour only when they are favourable and multiples are low enough to re-rate.

**Homm's worked examples** (section 3.3): LMT p. 14 · CCJ p. 16 · M8G p. 15 · SAX p. 14 · OTLY p. 15 · ATEC p. 15. Code: [step_03_money_flows.py](../src/workflows/macro/step_03_money_flows.py)

### Factor 4: Key macro correlations

**Homm asks:** What are the industry's core correlations, and how do they affect my investment?

- How strongly does the industry correlate with the money supply in the market?
- How dependent is my industry on real economic growth?
- How strongly is the industry affected by the inflation rate?
- How strongly does the industry correlate with consumer demand?
- How strongly does the industry correlate with policy rates?
- Could a correlation that matters a great deal to the industry or the company break soon?

**Measured first:** how strongly the sector's returns moved with GDP, the money supply, inflation, consumer sentiment and the 10-year bond yield, as a beta and a correlation for each.

**Where Claude has to judge:** whether each correlation helps or hurts this position, and whether a long-standing correlation is about to break. The sign and the direction of the thesis matter more than the size.

**Homm's worked examples** (section 3.4): LMT p. 16 · CCJ p. 18 · M8G p. 18 · SAX p. 17 · OTLY p. 17 · ATEC p. 17. Code: [step_04_correlations.py](../src/workflows/macro/step_04_correlations.py)

### Factor 5: Market bands and mean reversion

**Homm asks:** Where do the core macroeconomic band ranges stand, and how do they affect my industry?

- Where are policy rates compared with their historical range and their mean?
- How pronounced is the Q ratio for the market as a whole?
- How is the Buffett ratio developing?
- How is the Shiller P/E ratio developing?
- How is the industry's price-to-sales ratio developing?
- How is the dividend yield developing?
- Are these ratios at their highs or their lows?

**Measured first:** the market's valuation bands and how far each sits from its long-run average: the Shiller P/E, Tobin's Q, the Buffett ratio (stock market value to GDP), the policy rate and the dividend yield. Also the peers' median price-to-sales ratio against its own history.

**Where Claude has to judge:** which bands are at true extremes rather than merely high, and over what horizon a return to the mean would plausibly bite.

**Homm's worked examples** (section 3.5): LMT p. 19 · CCJ p. 21 · M8G p. 21 · SAX p. 20 · OTLY p. 20 · ATEC p. 20. Code: [step_05_bandranges.py](../src/workflows/macro/step_05_bandranges.py)

### Factor 6: Industry success factors

**Homm asks:** What are the real core success factors of the industry, the sector or the local economy?

This is the one step where the tool also sends Homm's opening paragraph. In short, profit development is one success factor and the lesser one. What matters more is each industry's own success factors, whether sectors, industries, countries and currencies have positive or negative momentum, and when it is most favourable to invest in the industry.

- Is positive or negative momentum being created by one of these factors: sector, industry, country, politics, currency?

**Measured first:** for most industries, the operating momentum of the company's peers from their filings, and the momentum of US federal policy for the industry. Defence also gets world military spending. The company's own gross-margin history and research spending come only as a cross-check. For commodity producers, the step gets where the spot price stands against the industry's cost of production.

**Where Claude has to judge:** the industry's real success factors, whether their momentum is positive or negative in each of Homm's five categories, and when in the industry's cycle it pays to invest. A company's margin is a symptom, not the industry's success factor.

**Homm's worked examples** (section 3.6): LMT p. 22 · CCJ p. 24 · M8G p. 23 · SAX p. 24 · OTLY p. 23 · ATEC p. 23. Code: [step_06_industry_success.py](../src/workflows/macro/step_06_industry_success.py)

### Factor 7: Macro reward to risk

**Homm asks:** How high is my reward-to-risk ratio on a top-down basis?

- How do I interpret the market indicators?
- Are the company's sector and industry offensive or defensive?
- How high is the market beta?
- Is there a risk of a correction or even a crash? If so, how large could the drawdown be?

**Measured first:** market volatility (the VIX), the company's beta, the market's valuation against its history, the leading indicators, past drawdowns and how far the market has already fallen. Also a top-down payoff from the economic phase, set against the direction of the thesis.

**Where Claude has to judge:** the probability-weighted top-down payoff: each scenario's move times its probability, downside against upside. Claude states its scenarios, its probabilities and its reasons.

**Homm's worked examples** (section 3.7): LMT p. 27 · CCJ p. 27 · M8G p. 25 · SAX p. 24 · OTLY p. 24 · ATEC p. 23. Code: [step_07_macro_crv.py](../src/workflows/macro/step_07_macro_crv.py)

### Factor 8: Global input cost trends

**Homm asks:** What is the current macroeconomic trend, and how does it affect my industry?

- Is the economy being manipulated by central banks or high political bodies?
- How large is the share of zombie companies in the economy?
- Is the industry influenced by local or global developments?
- Is pressure building from interest, currency or inflation costs?
- How strongly are the industry and the company affected by material costs?
- How strongly are the industry and the company affected by labour costs?
- How strongly are the industry and the company affected by other input costs?
- Do these developments lead to a virtuous (positive), a vicious (negative) or a neutral global trend?

**Measured first:** the trend in material prices (the producer price index), labour costs and financing costs (the change in rates, weighted by the company's debt). Where the interest-rate cycle stands. The company's mix of fixed-price and cost-plus contracts, where its filing states it.

**Where Claude has to judge:** whether the macro trend is a virtuous or a vicious cycle, how it reaches the industry's interest, labour, material and other costs, and which of those costs this company bears and can pass on.

**Homm's worked examples** (section 3.8): LMT p. 28 · CCJ p. 28 · M8G p. 27 · SAX p. 25 · OTLY p. 25 · ATEC p. 25. Code: [step_08_cost_trends.py](../src/workflows/macro/step_08_cost_trends.py)

### Factor 9: Government involvement

**Homm asks:** How heavily is the government involved in the market, and is that good or bad for the industry?

- Is a country's government borrowing more and crowding out private credit?
- What percentage of GDP, or of government revenue, does the government's debt amount to?
- How high is government spending as a share of GDP in the market in focus?
- Is the state visibly crowding out certain private-sector industries?
- Is the state raising taxes to fund social projects that the private sector could take on just as well?
- Does the state hold a monopoly in certain industries that keeps private companies out?
- Do subsidies have a positive effect on an industry?
- How strongly does the state shape the population?

**Measured first:** government debt as a share of GDP and the state of government finances in the listing's country, and how heavily the industry is regulated.

**Where Claude has to judge:** what the government's role really is (dependence, subsidy, regulation, procurement) and whether it helps or hurts this industry.

**Homm's worked examples** (section 3.9): LMT p. 29 · CCJ p. 29 · M8G p. 29 · SAX p. 27 · OTLY p. 27 · ATEC p. 26. Code: [step_09_government.py](../src/workflows/macro/step_09_government.py)

### Factor 10: Ideology, leadership and ESG

**Homm asks:** How do ideological ESG goals affect a region's economy, and how efficiently does the region's government run its economy?

- Does ESG propaganda, including what is planned for the future, have negative economic consequences?
- Do whole industries carry an (unjustly) negative image because of ill-considered ESG campaigns?
- Are industries affected only regionally, or globally as well?
- Are other ideologies affecting the market, as with theme and meme stocks?

**Measured first:** the price trend of carbon emission allowances and US construction spending on power plants and grids.

**Where Claude has to judge:** how ESG goals act on the region's economy and on this industry (reporting costs, over-regulation, subsidies, an unfairly negative image), whether regionally or globally, which other ideologies move the market, and how efficiently the region's government acts.

**Homm's worked examples** (section 3.10): LMT p. 30 · CCJ p. 30 · M8G p. 30 · SAX p. 28 · OTLY p. 29 · ATEC p. 27. Code: [step_10_ideology_esg.py](../src/workflows/macro/step_10_ideology_esg.py)

## Factors 11–20: the company and its valuation

### Factor 11: Peer valuation

**Homm asks:** How is the company valued against its peer group, and against its own historical ranges?

- Is the company more attractively valued than its competitors on the classic ratios: P/E, price-to-sales, price-to-book (including intangibles), EV to sales or price to free cash flow?
- Is it more attractively valued than its competitors on ratios specific to its industry?
- Where do the company's relative ratios stand against their historical range?

**Measured first:** the company's P/E, price-to-sales, price-to-book and EV/EBITDA against peers found at the analysis date, and against its own history. Also Homm's instruction to choose the multiples that matter most for the industry.

**Where Claude has to judge:** which multiples are the right ones for this industry, whether cheapness is a value trap, and where the company sits against its own history, not only against the peer median.

**Homm's worked examples** (section 4.1): LMT p. 31 · CCJ p. 31 · M8G p. 32 · SAX p. 29 · OTLY p. 30 · ATEC p. 28. Code: [step_11_peer_valuation.py](../src/workflows/micro/step_11_peer_valuation.py)

### Factor 12: Value creation or destruction

**Homm asks:** Is the company a value destroyer, a value preserver or a value creator, for a trade, the medium term and the long term?

- How high is the dividend yield, and how is it developing?
- How does the return on invested or employed capital compare with the cost of capital (WACC)?
- Is the cash flow return on investment above the WACC?
- Does the company generate a lasting, rising and positive cash flow, and how high is the cash-flow yield?
- Can the company adapt to the market and grow steadily?
- Is the company raising more and more new capital?
- Are its new projects profitable, or is this "diworsification"?
- Does it have a high-quality balance sheet: cash to debt, debt to equity, interest cover?
- Does its value creation differ with the period considered, because the business is cyclical?

**Measured first:** the return on invested capital, the cost of capital, the gap between the two, and the cash flow return on investment.

**Where Claude has to judge:** which of Homm's three classes the company belongs to, and whether that changes with the horizon because the business is cyclical.

**Homm's worked examples** (section 4.2): LMT p. 32 · CCJ p. 32 · M8G p. 33 · SAX p. 31 · OTLY p. 31 · ATEC p. 29. Code: [step_12_value_creator.py](../src/workflows/micro/step_12_value_creator.py)

### Factor 13: Pricing power and moat

**Homm asks:** How strong is the company's pricing power? He uses Porter's five forces plus five forces of his own.

- How large is the company's market share?
- Does the company have a strong brand?
- Does it have a solid and durable business model?
- Does it have a first-mover advantage?
- Is there a threat from new entrants?
- Is there rivalry among the existing competitors?
- Is there a threat from substitutes?
- Do customers have bargaining power over the company?
- Do suppliers have bargaining power over the company?
- Does the company have solid moats: intangible assets, customer switching costs, network effects, cost advantages?
- Does what other market participants say match what management says? Homm calls this competitive verification.

**Measured first:** the gross margin, the operating margin, and how much of the gross profit reaches operating profit. The rest is read from the filings.

**Where Claude has to judge:** Porter's forces and Homm's additions. This is a question for the documents, and no margin ratio answers it.

**Homm's worked examples** (section 4.3): LMT p. 35 · CCJ p. 34 · M8G p. 35 · SAX p. 34 · OTLY p. 33 · ATEC p. 31. Code: [step_13_moat_margins.py](../src/workflows/micro/step_13_moat_margins.py)

### Factor 14: PEG opportunities

**Homm asks:** Does the company offer price-earnings-growth opportunities?

- Does the company have growth opportunities in its earnings?
- Is growth possible even in bad years?
- What is its PEG ratio, with growth measured over three years?

**Measured first:** the PEG ratio, the operating margin against the company's own history, the share count over three years, and the outlook from the latest earnings release.

**Where Claude has to judge:** whether the growth rate in the PEG will last, and whether the earnings base is cyclically low or high.

**Homm's worked examples** (section 4.4): LMT p. 37 · CCJ p. 36 · M8G p. 37 · SAX p. 37 · OTLY p. 35 · ATEC p. 34. Code: [step_14_peg_ratio.py](../src/workflows/micro/step_14_peg_ratio.py)

### Factor 15: DCF and sum-of-the-parts valuation

**Homm asks:** What are the company's net present value and its sum of the parts?

- What valuation does the DCF model give?
- Can single divisions be valued through past takeovers or their own cash flows?
- Do certain tangible or intangible assets make up a large part of the company?
- Is the company's implied value higher or lower than its current market value?

**Measured first:** a ten-year discounted cash flow model with its fair value, the market price at the date and the gap between the two. This step can also fetch evidence itself and run the DCF calculator on its own assumptions. The central scenario it picks becomes the revised target that later steps use.

**Where Claude has to judge:** the assumptions the valuation rests on and what must be true for them to hold; whether parts of the company can be valued separately; and whether the implied value is above or below the market value.

**Homm's worked examples** (section 4.5): LMT p. 38 · CCJ p. 37 · M8G p. 38 · SAX p. 38 · OTLY p. 35 · ATEC p. 35. Code: [step_15_dcf_npv.py](../src/workflows/micro/step_15_dcf_npv.py)

### Factor 16: Catalysts

**Homm asks:** Is there a catalyst for my thesis?

- Is there an internal, direct catalyst that could come from the company itself?
- Is there an external, indirect catalyst that acts on the company or its industry?
- Does the company have ten-bagger potential, or could it become a "spawner" company that gives rise to new businesses?
- Will the catalyst occur within a reasonable time?
- What effect will the catalyst have?

**Measured first:** the company's market value as a scale for sizing a catalyst, its cash runway, its institutional ownership and its upcoming debt maturities. Also the catalysts and kill factors from the initial thesis, and what Homm weighs in a catalyst.

**Where Claude has to judge:** the specific future event that would move the price, internal or external, when it would come and what it would do; and the kill factor that would end the thesis.

**Homm's worked examples** (section 4.6): LMT p. 47 · CCJ p. 39 · M8G p. 39 · SAX p. 42 · OTLY p. 38 · ATEC p. 37. Code: [step_16_catalysts.py](../src/workflows/micro/step_16_catalysts.py)

### Factor 17: Long or short the whole company

**Homm asks:** Would you go long or short the whole company, with Buffett's mindset of holding the stock for a long time?

- Do you understand the company's business model completely?
- Would you be comfortable owning the whole company?
- Would you be comfortable owning it for a long time?
- "Would you buy the company if the stock exchange closed tomorrow for 10 years?"
- Is there a solid margin of safety?
- Is the company a blue chip, a great company with a strong brand and very solid prospects, or does a bargain price justify the investment?

**Measured first:** how durable and predictable the cash flows are, the margin of safety and solvency, and the Altman Z-score, which is this project's addition, not Homm's. The valuation from Factor 15 carries forward to this step.

**Where Claude has to judge:** Homm's Buffett test, answered as a judgment about the business and not as a sum of ratios.

**Homm's worked examples** (section 4.7): LMT p. 47 · CCJ p. 40 · M8G p. 40 · SAX p. 43 · OTLY p. 39 · ATEC p. 38. Code: [step_17_whole_company_durability.py](../src/workflows/micro/step_17_whole_company_durability.py)

### Factor 18: Downside protection and hedging

**Homm asks:** What hedging options are there: an index, peers, or uncorrelated shorts and longs?

- Does the position correlate with other positions already in the portfolio?
- Can it be hedged with a closely correlated opposite position in a comparable company or an index?
- Can it be hedged with derivatives?
- Has the search for hedges been thorough?

**Measured first:** the direction of the thesis and a search for hedge candidates among the peers and in other sectors.

**Where Claude has to judge:** how the position would sit in a portfolio: what it moves with, what could hedge it and what the hedge costs.

**Homm's worked examples** (section 4.8): LMT p. 48 · CCJ p. 41 · M8G p. 41 · SAX p. 43 · OTLY p. 39 · ATEC p. 39. Code: [step_18_hedging_quality.py](../src/workflows/micro/step_18_hedging_quality.py)

### Factor 19: Insider action and transparency

**Homm asks:** What do insider trades, accounting quality, transparency and corporate culture say?

- Are insiders buying or selling more and more in the market?
- Is the company's accounting transparent and consistent?
- Are there concerns about the transparency of the company or its management?
- Do the top managers own shares in the company, and is their pay sensibly linked to performance?
- Are employees satisfied with the corporate culture, and are the reviews genuine?

**Measured first:** insider buying and selling (US Form 4 filings, and local insider registers elsewhere), the Beneish M-Score, the Sloan accrual ratio and the dilution from share-based pay. A Beneish M-Score above −2.22 is shown as a red flag for the analyst to review.

**Where Claude has to judge:** accounting quality, transparency, insider alignment and culture. Insider trades are one input. Pay structure, honest disclosure and any history of restated accounts are the rest.

**Homm's worked examples** (section 4.9): LMT p. 48 · CCJ p. 42 · M8G p. 41 · SAX p. 44 · OTLY p. 39 · ATEC p. 39. Code: [step_19_insider_transparency.py](../src/workflows/micro/step_19_insider_transparency.py)

### Factor 20: Margin squeeze or expansion

**Homm asks:** Are margins being squeezed or expanding, and are they at a peak or a trough?

- How will the company's margins develop in the short and the long term under macroeconomic and company-specific influences?
- Does the company report better margins than its competitors?
- How does this affect my investment decision?
- Can the company, or its competitors, trigger a margin squeeze?

**Measured first:** the operating margin against its own cycle, and the peers' operating margins.

**Where Claude has to judge:** whether margins are at a cyclical high or low, and what drives them from here: mix, pricing, input costs and scale.

**Homm's worked examples** (section 4.10): LMT p. 50 · CCJ p. 43 · M8G p. 42 · SAX p. 46 · OTLY p. 40 · ATEC p. 40. Code: [step_20_margin_squeeze.py](../src/workflows/micro/step_20_margin_squeeze.py)

## Points 21–30: checking the thesis

These ten points run only with `--points`. Each one puts a single question to the thesis that Factors 1–20 built.

### Point 21: Bottom-up reward-to-risk ratio

**Homm asks:** How high is the reward-to-risk ratio?

- Given the macroeconomic and the company-specific situation, is my reward-to-risk ratio at least 3:1?
- How is the reward-to-risk ratio spread across the asset classes and positions in my portfolio?

**Measured first:** the target price, the stop and the reward-to-risk ratio. The stop is the larger of three times the 20-day average true range and 10% of the price.

**Where Claude has to judge:** the payoff against a real stop. Homm asks for at least 3:1, adjusted for risk.

**Homm's worked examples** (section 5.1): LMT p. 51 · CCJ p. 44 · M8G p. 43 · SAX p. 47 · OTLY p. 42 · ATEC p. 42. Code: [step_21_crv.py](../src/workflows/verification/step_21_crv.py)

### Point 22: Probability of success

**Homm asks:** How likely is it that my thesis comes true?

- Can probabilities be worked out for different scenarios?
- Adjusted for risk, is my reward-to-risk ratio still at least 3:1?

**Measured first:** the payoff if the thesis is right (to the target) and if it is wrong (to the stop). For short positions the signs of these two figures are a [known open issue](../README.md#open-issues-for-traders).

**Where Claude has to judge:** how likely the thesis is to play out, and what has to happen for it to work.

**Homm's worked examples** (section 5.2): LMT p. 51 · CCJ p. 44 · M8G p. 43 · SAX p. 48 · OTLY p. 42 · ATEC p. 42. Code: [step_22_win_probability.py](../src/workflows/verification/step_22_win_probability.py)

### Point 23: Greenblatt screen

**Homm asks:** Does an AI program or the Greenblatt formula confirm the thesis? His aim is to catch blunders, not to throw out a view that differs from the market.

- Does an AI program support this investment thesis?
- Does the Greenblatt check support it?

**Measured first:** the return on capital, the earnings yield, and the company's rank among its peers on Greenblatt's Magic Formula.

**Where Claude has to judge:** whether a mechanical screen supports or contradicts the thesis, and what the screen cannot see.

**Homm's worked examples** (section 5.3): LMT p. 52 · CCJ p. 45 · M8G p. 44 · SAX p. 48 · OTLY p. 43 · ATEC p. 42. Code: [step_23_greenblatt.py](../src/workflows/verification/step_23_greenblatt.py)

### Point 24: Time horizon and catalyst timing

**Homm asks:** Is the time frame for the thesis to come true appropriate, and does it fit my investment style?

- Is the thesis built for a short, medium or long time frame?
- Does the time frame fit my portfolio strategy?
- Does it fit the macroeconomic situation?

**Measured first:** when the catalyst is expected, the risk of a recession, and Homm's table of investment categories.

**Where Claude has to judge:** whether the catalyst's timing fits the holding period one would actually accept.

**Homm's worked examples** (section 5.4): LMT p. 53 · CCJ p. 45 · M8G p. 44 · SAX p. 49 · OTLY p. 43 · ATEC p. 43. Code: [step_24_time_horizon.py](../src/workflows/verification/step_24_time_horizon.py)

### Point 25: Good business versus good trade

**Homm asks:** Is this a "great company, bad long investment" or a "bad company, bad short investment" situation?

- Is this a very good (or bad) company that is nevertheless a bad investment?
- Whatever the company's current quality, does its intrinsic value justify an investment?

**Measured first:** the quality of the business (return on capital minus cost of capital) against the price relative to the valuation, and which of the two paradoxes, if any, applies.

**Where Claude has to judge:** a great company is not always a great investment, and a bad company can be a good one. These are separate questions.

**Homm's worked examples** (section 5.5): LMT p. 53 · CCJ p. 45 · M8G p. 44 · SAX p. 49 · OTLY p. 44 · ATEC p. 43. Code: [step_25_paradox_setup.py](../src/workflows/verification/step_25_paradox_setup.py)

### Point 26: Expectations priced in

**Homm asks:** What is already in the share price?

- How much of my own thesis is already priced in?
- Which other theses are already priced in?
- For very expensive (or very cheap) companies: could a single piece of bad (or good) news cause extreme price swings?

**Measured first:** quarterly earnings and revenue momentum, and the growth the current price implies (a reverse DCF).

**Where Claude has to judge:** what the consensus already prices in, and where this view really differs from it.

**Homm's worked examples** (section 5.6): LMT p. 53 · CCJ p. 45 · M8G p. 45 · SAX p. 49 · OTLY p. 44 · ATEC p. 43. Code: [step_26_consensus_skew.py](../src/workflows/verification/step_26_consensus_skew.py)

### Point 27: Cognitive-bias check

**Homm asks:** Are inherent biases creeping in?

- Are biases creeping in that come from emotional or subconscious feelings?
- Has all the information, positive and negative, gone into the analysis? (Homm's text says "allocation of points". The tool gives no points, so it asks about the analysis.)
- Have no important hard facts or obvious future developments been overlooked?
- Does the investment bring unconscious biases, such as currency risk, a small- or large-cap bias or an industry bias?

**Measured first:** the case against the thesis built from the earlier steps, and any contradictions the forensic check found.

**Where Claude has to judge:** argue the opposite case as strongly as possible, then say honestly whether the thesis survives. The point is to try to disprove the thesis, not to confirm it.

**Homm's worked examples** (section 5.7): LMT p. 53 · CCJ p. 46 · M8G p. 45 · SAX p. 49 · OTLY p. 44 · ATEC p. 44. Code: [step_27_cognitive_bias.py](../src/workflows/verification/step_27_cognitive_bias.py)

### Point 28: Alpha potential

**Homm asks:** How likely is it that the position earns alpha?

- Will I most likely beat the broad market, with lower volatility?

**Measured first:** the expected return to the target, and that return per unit of market beta.

**Where Claude has to judge:** whether there is a real reason, one that can be stated, why this position beats the index instead of tracking it.

**Homm's worked examples** (section 5.8): LMT p. 53 · CCJ p. 46 · M8G p. 45 · SAX p. 50 · OTLY p. 44 · ATEC p. 44. Code: [step_28_active_share.py](../src/workflows/verification/step_28_active_share.py)

### Point 29: Legal information edge

**Homm asks:** Do I have a legal information edge?

- Do I understand this investment better than others do?
- Have I legally gained information that others do not have?
- Is this information being used as well as it could be?
- How wide is the information coverage in general?
- How transparent and accessible is the information?

**Measured first:** patent and clinical-trial counts where they exist, as a side input only. The main question is how fully the filings were read and whether the company's offer was set against its competitors'.

**Where Claude has to judge:** what one legally knows that the market does not, from customers, suppliers, employees, competitors and others besides management (Homm's competitive verification), and whether there is any such edge at all. The tool has filings and data, not Homm's expert calls and store checks.

**Homm's worked examples** (section 5.9): LMT p. 54 · CCJ p. 46 · M8G p. 45 · SAX p. 50 · OTLY p. 44 · ATEC p. 44. Code: [step_29_legal_info_edge.py](../src/workflows/verification/step_29_legal_info_edge.py)

### Point 30: Portfolio fit and risk contribution

**Homm asks:** What does the position do to the portfolio's structure?

- Does the new position fit the target structure of the portfolio, in risk appetite and expected return over time?
- How does it change the portfolio's structure?

**Measured first:** the company's beta, how it would likely behave in a market crash (beta times recession risk), and its value for diversification. The tool has no real portfolio, so this point works from market beta alone.

**Where Claude has to judge:** what the position does to overall portfolio risk and concentration.

**Homm's worked examples** (section 5.10): LMT p. 54 · CCJ p. 46 · M8G p. 46 · SAX p. 50 · OTLY p. 44 · ATEC p. 44. Code: [step_30_portfolio_covariance.py](../src/workflows/verification/step_30_portfolio_covariance.py)
