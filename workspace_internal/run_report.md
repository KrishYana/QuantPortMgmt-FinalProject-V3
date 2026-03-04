# Congressional Trading Signal - Portfolio Construction & Factor Exposure Report

**Generated (UTC):** 2026-03-04T02:20:44.324921+00:00

---

## 1. What This Report Covers

This report summarizes runtime validation, signal ingestion, semantic expansion, hedge selection, softmax-based portfolio weighting, and factor attribution (FF5 + MOM + QMJ).

## 2. Executive Summary

| Metric | Value |
| --- | --- |
| Data Mode | Fallback (simulated continuity mode) |
| Runtime Gate (S1) | PASS |
| Diversified Equity Count | 20 (target >= 20) |
| Equity Sector Coverage | 10 (target >= 10) |
| Total Portfolio Holdings | 23 |
| Expected Annual Return | 0.1696 (16.96%) |
| Annual Volatility | 0.0531 (5.31%) |
| Sharpe Ratio | 2.8172 |
| Factor Model R-squared | 0.606 |
| Factor Data Source | LIVE |

The Sharpe ratio is above 1.0, which is strong in backtesting terms. Treat this as encouraging but verify with out-of-sample checks and realistic execution assumptions.

---

## 3. Pipeline Stage Walkthrough

Stage S1 validated runtime (env_loaded=True, deps_ok=True).

Stage S2 produced 3 net-buy seeds from 4 recent rows. Fallback data path was used for signal ingestion.

Stage S3 expanded to 20 equities across 10 sectors.

Stage S4 selected 3 hedges with covariance baseline 4.8e-07.

---

## 4. Portfolio Composition

### 4a. Composition Overview

The portfolio holds 23 assets across 13 buckets. Top-5 holdings account for 98.2%. Largest bucket is XLF ETF at 42.9%. Expected annual return=0.1696, volatility=0.0531, Sharpe=2.8172 with rf=2.00%.

### 4b. Full Holdings Table

| # | Ticker | Sector / Bucket | Weight |
| ---: | --- | --- | ---: |
| 1 | XLF | XLF ETF | 42.90% |
| 2 | NEE | Utilities | 30.46% |
| 3 | IBM | Information Technology | 21.55% |
| 4 | ADBE | Information Technology | 2.14% |
| 5 | VNQ | VNQ ETF | 1.19% |
| 6 | MCD | Consumer Discretionary | 0.77% |
| 7 | AMD | Information Technology | 0.66% |
| 8 | NEM | Materials | 0.16% |
| 9 | AMZN | Consumer Discretionary | 0.08% |
| 10 | CAT | Industrials | 0.04% |
| 11 | NVDA | Information Technology | 0.03% |
| 12 | ABT | Health Care | 0.02% |
| 13 | CRM | Information Technology | 0.00% |
| 14 | EFA | EFA ETF | 0.00% |
| 15 | GOOG | Communication Services | 0.00% |
| 16 | JNJ | Health Care | 0.00% |
| 17 | LLY | Health Care | 0.00% |
| 18 | MSFT | Information Technology | 0.00% |
| 19 | O | Real Estate | 0.00% |
| 20 | ORCL | Information Technology | 0.00% |
| 21 | PG | Consumer Staples | 0.00% |
| 22 | TMO | Health Care | 0.00% |
| 23 | WFC | Financials | 0.00% |

*Weights are produced with a softmax transform over risk-adjusted per-asset scores ((mu - rf)/vol). Temperature is controlled by `SOFTMAX_TEMP`.*

### 4c. Sector / Bucket Allocation

| Sector / Exposure Bucket | Portfolio Weight |
| --- | ---: |
| XLF ETF | 42.90% |
| Utilities | 30.46% |
| Information Technology | 24.38% |
| VNQ ETF | 1.19% |
| Consumer Discretionary | 0.85% |
| Materials | 0.16% |
| Industrials | 0.04% |
| Health Care | 0.02% |
| Communication Services | 0.00% |
| Consumer Staples | 0.00% |
| EFA ETF | 0.00% |
| Financials | 0.00% |
| Real Estate | 0.00% |

---

## 5. Factor Regression Analysis

> Data source mode: **LIVE**. Live-only factor regression is enforced; failures raise.

### 5a. Factor Coefficients

| Factor | Beta | t-stat | Significance | Loading Visual |
| --- | ---: | ---: | --- | --- |
| Alpha | +0.0001 | 0.51 | n.s. | `+#` |
| **Mkt-RF** | +0.7426 | 26.89 | p<0.01 | `+##############` |
| **SMB** | -0.1963 | -4.51 | p<0.01 | `-###` |
| **HML** | +0.4883 | 12.27 | p<0.01 | `+#########` |
| **RMW** | -0.2070 | -2.92 | p<0.01 | `-####` |
| **CMA** | +0.1558 | 3.04 | p<0.01 | `+###` |
| **MOM** | -0.1321 | -4.45 | p<0.01 | `-##` |
| QMJ | -5.4499 | -0.87 | n.s. | `-########################` |

R-squared=0.606, Adjusted R-squared=0.602. This is the fraction of daily return variance explained by FF5 + MOM + QMJ.

### 5b. Factor-by-Factor Interpretation

**Alpha (Intercept) (Alpha)** has a positive loading (beta=+0.0001, t=0.51), which is not statistically significant.

**Market Beta (Mkt-RF)** has a positive loading (beta=+0.7426, t=26.89), which is statistically significant.

**Size (SMB)** has a negative loading (beta=-0.1963, t=-4.51), which is statistically significant.

**Value (HML)** has a positive loading (beta=+0.4883, t=12.27), which is statistically significant.

**Profitability (RMW)** has a negative loading (beta=-0.2070, t=-2.92), which is statistically significant.

**Investment (CMA)** has a positive loading (beta=+0.1558, t=3.04), which is statistically significant.

**Momentum (MOM)** has a negative loading (beta=-0.1321, t=-4.45), which is statistically significant.

**Quality (QMJ)** has a negative loading (beta=-5.4499, t=-0.87), which is not statistically significant.

---

## 6. Regression Diagnostics

| Diagnostic | Value |
| --- | --- |
| Observations | 729 |
| Minimum Observation Gate (>=126) | PASS |
| Durbin-Watson | 1.9134535894995461 |
| Jarque-Bera p-value | 2.0975528097508782e-52 |
| Condition Number | 27458.238251292445 |
| Max VIF | 3.6076882257750875 |

- Observations: 729 (PASS for >=126 observation gate).
- Durbin-Watson: 1.9134535894995461.
- Jarque-Bera p-value: 2.0975528097508782e-52.
- Condition Number: 27458.238251292445.
- Max VIF: 3.6076882257750875.

### 6a. VIF by Factor

| Factor | VIF |
| --- | ---: |
| QMJ | 3.61 |
| RMW | 2.88 |
| SMB | 2.01 |
| HML | 1.65 |
| Mkt-RF | 1.41 |
| MOM | 1.30 |
| CMA | 1.14 |

---

## 7. Quality Gate & Diagnostic Logs

- S2 logs: fallback_used=1 source=fallback_trades reason=RuntimeError
- S3 logs: none
- S4 logs: none
- Weight Sum Check: 1.000000

---

## 8. Methodology Notes & Improvement Roadmap

| Improvement Area | Next Step | Business Impact |
| --- | --- | --- |
| Live factor data health monitoring | Add checks on Ken French + AQR freshness and date alignment | Keeps factor attribution trustworthy |
| Enhanced diagnostics | Add HAC/Newey-West and rolling stability checks | Improves inference robustness |
| Embedding upgrade | Use LLM-grade embeddings for semantic expansion | Improves expansion quality |
| Transaction cost modeling | Add turnover and spread-aware performance | Improves live realism |
| Interactive report UX | Generate HTML/plot outputs in addition to markdown | Faster stakeholder review |
