# Portfolio Construction & Factor Exposure Report

**Generated (UTC):** 2026-03-03T02:06:50.727781+00:00

> This report summarizes pipeline execution quality, portfolio construction logic, diversification outcomes, and the next-step enhancements for econometric factor attribution.

## Executive Summary

| Metric | Value |
|---|---|
| Data Mode | Fallback (simulated continuity mode) |
| Runtime Gate (S1) | PASS |
| Diversified Equity Count | 20 (target >= 20) |
| Equity Sector Coverage | 10 (target >= 10) |
| Total Portfolio Holdings | 23 |
| Expected Annual Return | 0.0653 |
| Annual Volatility | 0.0263 |
| Sharpe Ratio | 1.7210 |

## Pipeline Stage Results

| Stage | Outcome Snapshot |
|---|---|
| S1 Runtime & Guardrails | env_loaded=True, deps_ok=True, loc_check=disabled |
| S2 Signal Ingestion | raw_rows=5, recent_rows=4, seed_count=3 |
| S3 Semantic Expansion | top_k=3, expanded_count=20, sector_count=10 |
| S4 Hedge Selection | semantic_candidates=5, validated_hedges=3 |
| S5 Optimization | holdings=23, rf=0.02, sharpe=1.7210 |

## Portfolio Composition

### Final Holdings & Weights

| # | Ticker | Bucket / Sector | Weight |
|---|---|---|---|
| 1 | NEE | Utilities | 8.55% |
| 2 | XLF | XLF ETF | 8.06% |
| 3 | MCD | Consumer Discretionary | 7.51% |
| 4 | AMZN | Consumer Discretionary | 7.38% |
| 5 | VNQ | VNQ ETF | 6.99% |
| 6 | ABT | Health Care | 6.64% |
| 7 | IBM | Information Technology | 6.61% |
| 8 | AMD | Information Technology | 6.14% |
| 9 | NEM | Materials | 4.97% |
| 10 | NVDA | Information Technology | 4.90% |
| 11 | CAT | Industrials | 4.85% |
| 12 | JNJ | Health Care | 4.82% |
| 13 | EFA | EFA ETF | 3.82% |
| 14 | GOOG | Communication Services | 3.17% |
| 15 | O | Real Estate | 3.16% |
| 16 | TMO | Health Care | 2.72% |
| 17 | PG | Consumer Staples | 2.51% |
| 18 | WFC | Financials | 2.26% |
| 19 | LLY | Health Care | 2.03% |
| 20 | MSFT | Information Technology | 1.63% |
| 21 | ADBE | Information Technology | 1.03% |
| 22 | CRM | Information Technology | 0.21% |
| 23 | ORCL | Information Technology | 0.03% |

### Sector / Bucket Allocation

| Sector / Exposure Bucket | Portfolio Weight |
|---|---|
| Information Technology | 20.55% |
| Health Care | 16.21% |
| Consumer Discretionary | 14.89% |
| Utilities | 8.55% |
| XLF ETF | 8.06% |
| VNQ ETF | 6.99% |
| Materials | 4.97% |
| Industrials | 4.85% |
| EFA ETF | 3.82% |
| Communication Services | 3.17% |
| Real Estate | 3.16% |
| Consumer Staples | 2.51% |
| Financials | 2.26% |

## Factor Regression Analysis Context

> Current pipeline output is regression-ready but still uses proxy factor views. The next implementation step is a full FF5 + MOM + QMJ OLS regression on portfolio excess returns.

| Improvement Area | Current State | Next Implementation Step | Business Impact |
|---|---|---|---|
| FF5 + MOM + QMJ dataset integration | Not yet wired in runtime path | Ingest Ken French daily factors + AQR QMJ, align trading dates, and persist clean factor matrix | Enables institution-grade style/risk attribution |
| Statistical inference | `statsmodels` now available in semantic-search setup | Fit OLS: `Rp-Rf ~ MktRF+SMB+HML+RMW+CMA+MOM+QMJ`, publish betas, t-stats, p-levels, R², Adj. R² | Supports auditability and PM decision confidence |
| Report beautification | Structured markdown sections and tables are live | Add charts (factor beta bars, residual diagnostics) and highlight significant loadings (`|t| > 2`) | Faster business readouts with clearer risk narratives |
| Governance | Manual report inspection | Add regression quality gate (min obs, no multicollinearity flags, stable coefficients) to CI | Prevents silent degradation in analytics quality |

## Quality Gate Logs

- S2 logs: fallback_used=1 source=fallback_trades reason=RuntimeError
- S3 logs: none
- S4 logs: none
- Weight Sum Check: 0.999900
