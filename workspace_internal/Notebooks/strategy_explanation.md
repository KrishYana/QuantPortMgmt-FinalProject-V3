# Semantic-Search Portfolio Pipeline Explanation

## Review-Based Status Update (2026-03-02)
Current functionality status from code review:
- Happy-path execution works end-to-end (`pipeline.py` and `--final-audit` pass in current environment).
- Hardening updates applied in current implementation:
1. S1 gate now checks `env_keys_ok` (required keys present) instead of requiring `.env` to exist (`pipeline.py:45-47`, `pipeline.py:211`).
2. S3 now validates `TOP_K` as an integer `>= 1` and fails fast with actionable errors (`pipeline.py:125-128`).
3. S5 now safely handles empty universes by returning a deterministic zero-allocation result (`pipeline.py:176-177`).

## S1 Runtime and Code Budget Guardrails
what this segment does:
- Loads `.env` keys into process environment.
- Verifies required keys (`QUIVER_API_KEY`, `GEMINI_API_KEY`) exist before running downstream logic.
- Verifies runtime dependencies and Python version.
- Enforces executable LOC budget before allowing later segments.

what this segment outputs:
- `env_loaded`, `env_keys_ok`, `deps_ok`, `code_loc_total`, `loc_budget_ok`.

what the outputs mean:
- `env_loaded`: `.env` file was found and parsed.
- `env_keys_ok`: required keys are available (from `.env` and/or shell environment).
- `deps_ok`: dependency checks passed.
- `code_loc_total`: total executable nonblank non-comment LOC.
- `loc_budget_ok`: hard gate for `code_loc_total <= 250`.

how output is derived:
```text
code_loc_total = sum(executable_nonblank_noncomment_lines)
loc_budget_ok = (code_loc_total <= 250)
```

limitations:
- Dependency checks validate runtime modules and Python version, not optional package ecosystems.

## S2 Signal Ingestion and Normalization
what this segment does:
- Attempts Quiver fetch (network optional).
- Falls back deterministically to local synthetic rows if fetch fails.
- Normalizes schema to `Ticker`, `Transaction`, `Date`.
- Applies ticker hygiene and 30-day filter.
- Computes deterministic net-buy seeds.

what this segment outputs:
- `raw_rows`, `recent_rows`, `buy_count`, `sell_count`, `seed_count`, `seeds`.

what the outputs mean:
- `raw_rows`: normalized rows retained after schema cleaning.
- `recent_rows`: rows in the last 30 days.
- `buy_count` and `sell_count`: unique ticker counts by transaction type.
- `seeds`: sorted net buys (`buys - sells`) used for semantic expansion.

how output is derived:
```text
recent = rows[Date >= today - 30 days]
buys = unique(Ticker where "purchase" in Transaction)
sells = unique(Ticker where "sale" in Transaction)
seeds = sort(buys - sells)
```

limitations:
- If Quiver is unavailable, fallback data is a deterministic continuity path, not live market truth.

## S3 Semantic Expansion
what this segment does:
- Builds deterministic text embeddings for seed and universe descriptions.
- L2-normalizes embeddings and computes cosine similarity.
- Selects top-k non-self matches per seed.
- Uses ordered deduplication for stable expansion order.
- Logs empty descriptions and retries simulated rate-limit failures.

what this segment outputs:
- `seed_with_desc`, `universe_with_desc`, `top_k`, `expanded_count`, `expanded`.

what the outputs mean:
- `seed_with_desc`: number of seed tickers with usable descriptions.
- `universe_with_desc`: universe size available for similarity comparisons.
- `expanded`: seeds plus semantically related tickers in deterministic order.

how output is derived:
```text
v = embed(description)
v_norm = v / ||v||_2
sim(seed_i, stock_j) = v_norm(seed_i) dot v_norm(stock_j)
top_k_i = argmax_k sim(seed_i, stock_j), excluding stock_j == seed_i
expanded = ordered_unique(seeds + all top_k_i)
```

limitations:
- Embeddings are deterministic hash-based vectors, not external model embeddings.

## S4 Semantic Hedge Selection
what this segment does:
- Scores ETF candidates by lowest average semantic similarity to the portfolio.
- Computes internal portfolio covariance baseline.
- Keeps ETFs with lower average covariance to portfolio than that baseline.
- Applies deterministic fallback hedge list when covariance filter yields none.

what this segment outputs:
- `semantic_candidates`, `validated_hedges`, `internal_cov_baseline`, `hedge_count`, `hedges`.

what the outputs mean:
- `semantic_candidates`: ETFs with lowest semantic overlap.
- `validated_hedges`: candidates surviving covariance validation.
- `internal_cov_baseline`: benchmark covariance among portfolio constituents.
- `hedges`: final deterministic hedge list.

how output is derived:
```text
avg_sim[e] = mean(sim(e, p_i)) over portfolio tickers p_i
semantic_candidates = lowest_k(avg_sim)
internal_cov_baseline = mean(cov(p_i, p_j), i < j)
valid(e) iff mean(cov(e, p_i)) < internal_cov_baseline
hedges = ordered_unique(validated_hedges) or deterministic fallback
```

limitations:
- Covariance uses deterministic synthetic return series in this implementation.

## S5 Optimization and Metrics
what this segment does:
- Solves long-only max-Sharpe allocation by deterministic random search.
- Cleans weights by removing tiny positions and renormalizing.
- Computes annualized return, volatility, and Sharpe with zero-volatility guard.

what this segment outputs:
- `weights`, `ann_return`, `ann_vol`, `sharpe`, `rf_assumption`.

what the outputs mean:
- `weights`: actionable normalized allocations for final assets.
- `ann_return`: annualized expected portfolio return from daily series.
- `ann_vol`: annualized volatility from daily series.
- `sharpe`: risk-adjusted return metric.
- `rf_assumption`: explicit risk-free rate used in Sharpe.

how output is derived:
```text
maximize_w  (ann_return(w) - rf) / ann_vol(w)
subject to  sum(w) = 1, w_i >= 0

ann_return = mean(daily_portfolio_returns) * 252
ann_vol = std(daily_portfolio_returns) * sqrt(252)
sharpe = (ann_return - rf) / ann_vol, with sharpe = 0 when ann_vol = 0
```

limitations:
- Optimization is approximate (random search), not convex-program exact.

## Cross-Check Table
| Segment ID | Explanation Heading | Implementation Function | Output Object in Run Output |
|---|---|---|---|
| S1 | `S1 Runtime and Code Budget Guardrails` | `segment_s1` | `runtime_status` |
| S2 | `S2 Signal Ingestion and Normalization` | `segment_s2` | `signal_status` |
| S3 | `S3 Semantic Expansion` | `segment_s3` | `expansion_status` |
| S4 | `S4 Semantic Hedge Selection` | `segment_s4` | `hedge_status` |
| S5 | `S5 Optimization and Metrics` | `segment_s5` | `optimization_status` |

## Hardening Changes Implemented
1. S1 gate condition uses `env_keys_ok` for execution blocking logic.
2. S3 validates `TOP_K` before similarity ranking.
3. S5 short-circuits safely on empty ticker universe.
