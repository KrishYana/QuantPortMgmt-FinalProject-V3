# Specifications (Spec-Gated)

## Status Rules
- Allowed success values for every spec: `pass` or `not passed`.
- Initial value for all specs in this file: `not passed`.
- Specs are ordered and blocking.
- If any earlier spec is `not passed`, later specs cannot be executed.

## Spec S1: Runtime and Code Budget Guardrails
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Required environment keys are validated before pipeline execution.
2. Dependency checks are explicit and failure messages are actionable.
3. A line-count check enforces total executable code LOC `<= 250`.
4. If LOC exceeds 250, execution halts before downstream segments.
- Evidence Required:
1. Run log showing LOC computation and pass/fail result.
2. Snippet or report field proving guardrail behavior.

## Spec S2: Signal Ingestion and Normalization
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Quiver response schema normalization is deterministic (`Ticker`, `Transaction`, `Date`).
2. 30-day filter logic is explicit and reproducible.
3. Net signal formula is implemented as `seeds = sort(buys - sells)`.
4. Tickers are normalized (trim/case/symbol hygiene) before downstream use.
5. Fallback behavior is explicit and logged.
- Evidence Required:
1. Segment output fields: `raw_rows`, `recent_rows`, `buy_count`, `sell_count`, `seed_count`, `seeds`.
2. Example run output showing deterministic ordering.

## Spec S3: Semantic Expansion
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Cosine similarity is computed from L2-normalized embeddings.
2. Seed self-match is excluded from each seed's top-k match set.
3. Expansion ordering is deterministic (`ordered_unique`, no unordered set output).
4. Empty-description handling is explicit and logged.
5. Retry logic for embedding rate limits is documented and testable.
- Evidence Required:
1. Segment output fields: `seed_with_desc`, `universe_with_desc`, `top_k`, `expanded_count`, `expanded`.
2. One sample proving no self-match appears in top-k for any seed.

## Spec S4: Semantic Hedge Selection
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Hedge candidates are selected by lowest average semantic similarity.
2. Covariance validation compares ETF-to-portfolio covariance vs internal portfolio baseline.
3. Fallback hedge logic is deterministic and logged.
4. Final hedge list order is deterministic.
- Evidence Required:
1. Segment output fields: `semantic_candidates`, `validated_hedges`, `internal_cov_baseline`, `hedge_count`, `hedges`.
2. Reported equation blocks for semantic and covariance filters.

## Spec S5: Optimization and Metrics
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Optimization objective is documented with constraints.
2. Risk-free-rate assumption is explicit in output.
3. Sharpe computation handles zero-volatility edge cases safely.
4. Weight output is cleaned, normalized, and interpretable.
- Evidence Required:
1. Segment output fields: `weights`, `ann_return`, `ann_vol`, `sharpe`, `rf_assumption`.
2. Run log showing no divide-by-zero/NaN in normal execution.

## Spec S6: Structured Run Output
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Output report has one markdown section per segment (`S1` to `S5`) plus final summary.
2. Every section includes: what was done, input set, output values, derivation notes.
3. Output labels are stable and parseable across runs.
- Evidence Required:
1. Generated `run_report.md` that follows required section template.
2. One full run example with all sections populated.

## Spec S7: Explanation Markdown Quality
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Explanation markdown maps 1:1 to segment IDs (`S1` to `S5`).
2. Each segment includes at least one equation or formula block where applicable.
3. Each segment explains output meaning, derivation, and limitations.
4. Wording is consistent with implementation (no contradictory claims).
- Evidence Required:
1. Updated explanation markdown sections with formulas and interpretation notes.
2. Cross-check table linking explanation headings to implementation segments.

## Spec S8: Final Validation and Completion Gate
- Success Criteria: `pass` or `not passed`
- Current Status: `pass`
- Acceptance Criteria:
1. Completion process halts if any spec remains `not passed`.
2. Final audit lists all spec IDs and statuses.
3. `implementation_plan.md`, `specs.md`, and `prompt.md` remain congruent.
4. Code LOC cap (`<=250`) is re-verified at final gate.
- Evidence Required:
1. Final audit block with all specs marked `pass`.
2. Final LOC check output.

## Ordered Execution List
1. S1
2. S2
3. S3
4. S4
5. S5
6. S6
7. S7
8. S8

## Improvement Roadmap

| Improvement Area | Next Step | Business Impact |
|---|---|---|
| Live factors | Integrate Ken French FF5 + MOM and AQR QMJ daily files aligned to portfolio dates | Produces institution-grade factor attribution |
| Statistical diagnostics | Add residual checks, VIF/multicollinearity checks, and minimum-observation gate | Improves model stability and governance |
| Report UX | Add factor loading bar chart and significance highlighting for \|t\| > 2 | Faster business review cycles |
