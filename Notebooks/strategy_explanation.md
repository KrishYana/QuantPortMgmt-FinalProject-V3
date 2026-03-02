# How This Strategy Works — A Plain-English Walkthrough

## The One-Sentence Version

This code builds a stock portfolio by watching what U.S. Congress members buy, finding similar companies using AI, adding safety nets, and then figuring out the best way to split your money across all of them.

---

## The Full Story

### Step 1: Start With a Hint — What Is Congress Buying?

Members of the U.S. Congress are required by law to disclose their stock trades. The idea behind this strategy is simple: these people sit on committees that regulate industries, approve government contracts, and shape economic policy. They sometimes trade stocks in areas they have insider knowledge about. Whether or not that is ethical is debatable — but the data is public, and it is a signal.

The code connects to a service called Quiver Quant, which collects these congressional trading disclosures and makes them available through an API. It pulls all trades from the last 30 days and looks for tickers where at least one congress member bought shares and no congress member sold shares. These are the "seed" picks — the starting point for the portfolio.

If the Quiver API is down or the key is invalid, the code falls back to the five largest U.S. companies (Apple, Microsoft, Nvidia, Amazon, Meta) so the rest of the pipeline still runs. This is a safety net, not a real signal.

---

### Step 2: Expand the Signal — This Is Where the Semantic Search Happens

This is the core innovation of the notebook. Here is how it works, step by step:

**The problem:** Congress members might buy stock in, say, Lockheed Martin. That is one company. But maybe the reason they are buying is because they know a big defense spending bill is coming — something that would benefit the entire defense sector, not just Lockheed. How do we find those related companies automatically, without hardcoding sector labels?

**The solution: Semantic similarity via AI embeddings.**

Every publicly traded company has a business description — a paragraph explaining what the company does. Apple's says something like "designs, manufactures, and markets smartphones, personal computers, tablets..." and Microsoft's says "develops and supports software, services, devices, and solutions worldwide..."

The code fetches these descriptions from Yahoo Finance for every ticker in the universe (the top 50 U.S. large-cap stocks) and for every seed pick from Congress.

Then it sends all of these descriptions to Google's Gemini AI, specifically to an "embedding" model. An embedding model does not generate text — instead, it converts text into a list of 3,072 numbers. Think of these numbers as coordinates in a very high-dimensional space. The key property is: **texts that mean similar things end up close together in this space, and texts that mean different things end up far apart.**

So "designs and manufactures smartphones" and "develops consumer electronics and software" would produce similar number-lists (they are close together), while "designs and manufactures smartphones" and "extracts and refines crude oil" would produce very different number-lists (they are far apart).

Once every company has been converted to a point in this 3,072-dimensional space, the code computes **cosine similarity** between each seed pick and every company in the universe. Cosine similarity is just a way of measuring the angle between two points — if they point in the same direction, the similarity is close to 1.0; if they point in completely different directions, it is close to 0.0.

For each seed, the code picks the 3 most similar companies from the universe and adds them to the portfolio. So if Congress bought Apple, and the AI finds that Microsoft, Google, and Adobe have the most similar business descriptions, all four end up in the portfolio.

The result: a starting list of ~9 congressional picks expands to ~18 tickers that are semantically related to the original signal.

**Why this matters:** Traditional approaches would use sector labels (e.g., "Technology") or SIC codes, which are coarse and often wrong. A company like Amazon is labeled "Retail" but is really a cloud computing giant. Semantic embeddings capture what a company *actually does* based on its own description, not a bureaucratic label assigned decades ago.

---

### Step 3: Add Safety Nets — Semantic Hedging

The expanded portfolio from Step 2 is a concentrated bet on a cluster of similar companies. If the AI found that all the congressional picks are tech companies, the portfolio is heavily exposed to tech risk. If tech crashes, everything crashes together.

The code addresses this by finding **hedges** — assets that behave differently from the portfolio. It does this in two stages:

**Stage A: Semantic dissimilarity.** The code takes a pool of 40 ETFs (exchange-traded funds) covering bonds, gold, energy, real estate, international stocks, and other themes. It embeds their descriptions using the same Gemini AI, then looks for the ETFs whose descriptions are **least** similar to the portfolio's descriptions. If the portfolio is all tech, the AI will flag things like Treasury bonds (TLT), gold (GLD), or energy ETFs (XLE) as the most different.

**Stage B: Statistical validation.** Semantic dissimilarity does not guarantee financial dissimilarity. Two companies could do completely different things but still move together in the stock market. So the code downloads 2 years of price history and computes the actual historical covariance between each candidate hedge ETF and the portfolio stocks. It only keeps ETFs whose average covariance with the portfolio is lower than the portfolio's internal covariance — meaning they genuinely move independently (or oppositely) in practice, not just on paper.

The result: 2-5 ETFs that are both semantically and statistically different from the core portfolio.

---

### Step 4: Optimize — How Much to Put in Each?

Now we have a final list of ~20 tickers: the expanded congressional picks plus the hedge ETFs. The question is: how much money should go into each one?

The code uses **Modern Portfolio Theory** (the same framework that won Harry Markowitz the Nobel Prize in Economics). It downloads 2 years of daily prices for all tickers and computes two things:

1. **Expected return (μ):** How much each stock has historically returned, annualised. A stock that went up 1% per month would have an annualised return of about 12%.

2. **Covariance matrix (Σ):** How much each pair of stocks moves together. If Apple and Microsoft tend to go up and down on the same days, their covariance is high. If gold tends to go up when stocks go down, their covariance is negative.

It then runs **Max-Sharpe optimization**, which finds the combination of weights (what percentage of money goes into each stock) that maximises the **Sharpe ratio** — the ratio of return to risk. A Sharpe ratio of 2.0 means you are getting 2 units of return for every 1 unit of risk you take on. Higher is better.

The optimizer will naturally put more weight on stocks with high returns and low correlation to each other, and zero weight on stocks that do not contribute to the portfolio's risk-return profile.

---

### Step 5: Report the Results

The code prints:
- **Portfolio weights:** How much to invest in each stock (e.g., "JNJ: 55%, GOOG: 25%, CSCO: 11%, NVDA: 9%")
- **Annualised return:** What the portfolio would have earned per year historically
- **Annualised volatility:** How much the portfolio's value would have fluctuated per year
- **Sharpe ratio:** The return-to-risk ratio (above 1.0 is good, above 2.0 is excellent)

---

## What Makes This Different From a Normal Stock Screener?

| Traditional Approach | This Strategy |
|---|---|
| Use sector labels (Technology, Healthcare) | Use AI to understand what companies *actually do* from their own descriptions |
| Pick similar stocks by industry code | Find similar stocks by meaning — catches cross-sector overlaps |
| Hedge by manually choosing bonds or gold | Let AI find the most semantically different assets, then validate with real price data |
| Equal-weight or market-cap-weight | Mathematically optimise weights for the best risk-return tradeoff |
| Static universe | Signal-driven: starts from what Congress is actually trading right now |

---

## The Key Insight

The semantic search is not replacing financial analysis — it is **augmenting a trading signal**. Congress gives us a hint ("buy this stock"), and the AI asks "what other companies look like this one?" and "what assets look nothing like this one?" Those two questions — similarity and dissimilarity — are both answered by the same underlying technology (text embeddings), just used in opposite directions. Similarity expands the bet; dissimilarity hedges it.
