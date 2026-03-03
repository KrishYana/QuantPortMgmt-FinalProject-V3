# Business Test Readout

Generated UTC: 2026-03-03T02:06:49.462334+00:00

## Executive Decision
- Release Status: `PASS`
- Decision: `GO`
- Data Mode: `Fallback (simulated continuity mode)`
- Hedge Mode: `Covariance-validated hedges`

## Business KPIs
- Seed Signals Identified: `3`
- Diversified Equity Count: `20` (target >= 20)
- Equity Sector Coverage: `10` (target >= 10)
- Hedges Selected: `3`
- Portfolio Asset Count: `23`
- Expected Annual Return: `0.065277`
- Annual Volatility: `0.026309`
- Sharpe Ratio: `1.720973`

## Quality Gates
- Unit Tests: `PASS` (ran=4, failures=0, errors=0)
- S1 Runtime Gate: `PASS`
- Spec Audit S1-S8: `PASS`
- LOC Policy Check: `BYPASSED` (pipeline.py LOC=279)

## Segment Snapshot
- S1: `{"code_loc_total": 279, "deps_ok": true, "env_keys_ok": true, "env_loaded": true, "loc_budget_ok": true}`
- S2: `{"buy_count": 3, "raw_rows": 5, "recent_rows": 4, "seed_count": 3, "seeds": ["GOOG", "MSFT", "NVDA"], "sell_count": 1}`
- S3: `{"expanded": ["GOOG", "MSFT", "NVDA", "JNJ", "ABT", "LLY", "ORCL", "CRM", "TMO", "AMD", "NEM", "CAT", "MCD", "WFC", "O", "PG", "NEE", "IBM", "ADBE", "AMZN"], "expanded_count": 20, "max_stocks_target": 30, "min_sectors_target": 10, "min_stocks_target": 20, "preliminary_expanded_count": 12, "sector_count": 10, "seed_top_matches": {"GOOG": ["JNJ", "ABT", "LLY"], "MSFT": ["ORCL", "CRM", "TMO"], "NVDA": ["AMD", "NEM", "CAT"]}, "seed_with_desc": 3, "selected_sectors": ["Communication Services", "Consumer Discretionary", "Consumer Staples", "Financials", "Health Care", "Industrials", "Information Technology", "Materials", "Real Estate", "Utilities"], "top_k": 3, "universe_with_desc": 74}`
- S4: `{"hedge_count": 3, "hedges": ["EFA", "VNQ", "XLF"], "internal_cov_baseline": 4.8e-07, "semantic_candidates": ["XLE", "EFA", "XLU", "VNQ", "XLF"], "validated_hedges": ["EFA", "VNQ", "XLF"]}`
- S5: `{"ann_return": 0.065277, "ann_vol": 0.026309, "rf_assumption": 0.02, "sharpe": 1.720973, "weights": {"ABT": 0.0664, "ADBE": 0.0103, "AMD": 0.0614, "AMZN": 0.0738, "CAT": 0.0485, "CRM": 0.0021, "EFA": 0.0382, "GOOG": 0.0317, "IBM": 0.0661, "JNJ": 0.0482, "LLY": 0.0203, "MCD": 0.0751, "MSFT": 0.0163, "NEE": 0.0855, "NEM": 0.0497, "NVDA": 0.049, "O": 0.0316, "ORCL": 0.0003, "PG": 0.0251, "TMO": 0.0272, "VNQ": 0.0699, "WFC": 0.0226, "XLF": 0.0806}}`

## Risk Notes
- No blocking failures detected.

## Unit Test Output
```text
test_pipeline_segments_produce_consistent_outputs (test_pipeline.TestPipeline.test_pipeline_segments_produce_consistent_outputs) ... ok
test_s1_accepts_shell_keys_without_dotenv_file (test_pipeline.TestPipeline.test_s1_accepts_shell_keys_without_dotenv_file) ... ok
test_s3_rejects_invalid_top_k_values (test_pipeline.TestPipeline.test_s3_rejects_invalid_top_k_values) ... ok
test_s5_handles_empty_universe_safely (test_pipeline.TestPipeline.test_s5_handles_empty_universe_safely) ... ok

----------------------------------------------------------------------
Ran 4 tests in 1.249s

OK
```
