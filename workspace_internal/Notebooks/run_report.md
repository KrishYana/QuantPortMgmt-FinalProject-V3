# Run Report - 2026-03-02 19:32

## S1 Runtime and Environment
**What was done:** Loaded .env keys and validated runtime prerequisites.
**Inputs:** .env at project root/parent.
**Outputs:** env_loaded=True, deps_ok=True
**Derivation:** `env_loaded = bool(GEMINI_API_KEY and QUIVER_API_KEY)`

## S2 Congressional Signal
**What was done:** Fetched Quiver trades, normalised schema, computed net-buy seeds over 30 days.
**Inputs:** Quiver API /beta/live/congresstrading, last 30 days, SP50 universe filter.
**Outputs:** raw_rows=1000, recent_rows=50, buy_count=34, sell_count=12, seed_count=10
**Seeds:** ['AAPL', 'ADBE', 'AMD', 'AMZN', 'CRM', 'GOOGL', 'META', 'MSFT', 'PG', 'V']
**Derivation:** `seeds = sort((buys - sells) & universe)`

## S3 Semantic Expansion
**What was done:** Embedded business descriptions via Gemini, computed cosine similarity, selected top-k non-self matches per seed.
**Inputs:** 10 seed descs, 50 universe descs. Model: gemini-embedding-001.
**Outputs:** top_k=3, expanded_count=21
**Expanded:** ['AAPL', 'ADBE', 'AMD', 'AMZN', 'CRM', 'GOOGL', 'META', 'MSFT', 'PG', 'V', 'INTC', 'CSCO', 'NVDA', 'TXN', 'INTU', 'BRK-B', 'PEP', 'JNJ', 'ABT', 'MA', 'WFC']
**Derivation:** `sim = norm(S_emb) @ norm(U_emb).T`; top-k per row excluding self-match.

## S4 Semantic Hedges
**What was done:** Ranked ETFs by lowest avg semantic similarity; validated by realised covariance vs internal baseline.
**Outputs:** semantic_candidates=['XLK', 'SLV', 'SOXX', 'XLE', 'SPY'], validated_hedges=['SLV', 'XLE'], internal_cov_baseline=9.477e-05, hedge_count=2
**Hedges:** ['SLV', 'XLE']
**Derivation:** `avg_sim[e]=mean(sim(P,e))`; keep where `mean(cov(e,P)) < baseline`.

## S5 Optimization
**What was done:** Max-Sharpe optimisation over expanded equities + validated hedges.
**Inputs:** 20 tickers, 2-year daily prices, rf=0.02.
**Outputs:** ann_return=38.7%, ann_vol=14.3%, sharpe=2.6983, rf_assumption=0.02
**Derivation:** `w* = argmax (w*mu-rf)/sqrt(w*Sigma*w)` s.t. sum(w)=1, w>=0.

## Final Portfolio Summary
| Ticker | Weight |
|--------|--------|
| JNJ | 42.8% |
| GOOGL | 18.9% |
| SLV | 16.9% |
| NVDA | 5.3% |
| CSCO | 3.0% |
| WFC | 0.9% |
| AAPL | 0.9% |
| XLE | 0.9% |
| META | 0.9% |
| TXN | 0.9% |
| BRK-B | 0.9% |
| AMZN | 0.9% |
| V | 0.9% |
| MA | 0.9% |
| PG | 0.9% |
| PEP | 0.9% |
| INTC | 0.9% |
| ABT | 0.9% |
| MSFT | 0.9% |
| AMD | 0.9% |