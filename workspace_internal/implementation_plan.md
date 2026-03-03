# Implementation Plan (Spec-Gated)

## Objective
Rewrite the strategy workflow and docs so each code segment is explicit about:
- what it does,
- what it outputs,
- what each output means,
- how each output is derived (with equations where relevant).

This plan is executed only through ordered specs defined in `specs.md`.

## Hard Limits
- Total executable code lines in the rewritten implementation must be `<= 250`.
- Specs are processed in order `S1 -> S8`.
- Work only on the first spec whose status is `not passed`.
- A spec can move to `pass` only when all acceptance criteria are satisfied with evidence.
- `implementation_plan.md`, `specs.md`, and `prompt.md` must stay congruent.

## Spec Order
| Order | Spec ID | Segment | Primary Deliverable |
|---|---|---|---|
| 1 | S1 | Runtime and code budget guardrails | Stable setup + line-count guard |
| 2 | S2 | Signal ingestion and normalization | Clean, deterministic seed picks |
| 3 | S3 | Semantic expansion | Similarity-based expansion without self-match |
| 4 | S4 | Semantic hedge selection | Dissimilarity + covariance validated hedges |
| 5 | S5 | Optimization and risk metrics | Robust Max-Sharpe outputs |
| 6 | S6 | Structured run output | Segment-by-segment report schema |
| 7 | S7 | Markdown explanations | Equation-backed segment documentation |
| 8 | S8 | Validation and completion gate | Final status audit and sign-off |

## Segment Design and Output Contract

### Segment S1: Runtime and Limits
What it does:
- loads config and keys,
- validates required dependencies and env vars,
- enforces total code line budget.

Output:
- `runtime_status` object with keys:
  - `env_loaded` (bool),
  - `deps_ok` (bool),
  - `code_loc_total` (int),
  - `loc_budget_ok` (bool).

Meaning:
- if `loc_budget_ok` is `false`, execution is blocked before later segments.

Derivation:
- `code_loc_total = sum(executable_nonblank_lines across strategy files)`
- `loc_budget_ok = (code_loc_total <= 250)`

### Segment S2: Congressional Signal
What it does:
- fetches Quiver trades,
- normalizes schema,
- computes net-buy seeds in the last 30 days,
- normalizes ticker formatting and applies deterministic ordering.

Output:
- `signal_status` object with:
  - `raw_rows`,
  - `recent_rows`,
  - `buy_count`,
  - `sell_count`,
  - `seed_count`,
  - `seeds`.

Meaning:
- `seeds` is the canonical set used for expansion.

Derivation:
- `recent = trades[Date >= now - 30d]`
- `buys = unique(ticker where Transaction contains "Purchase")`
- `sells = unique(ticker where Transaction contains "Sale")`
- `seeds = sort(buys - sells)`

### Segment S3: Semantic Expansion
What it does:
- fetches descriptions for seeds and universe,
- embeds descriptions,
- computes cosine similarity,
- selects `top_k` non-self matches per seed.

Output:
- `expansion_status` object with:
  - `seed_with_desc`,
  - `universe_with_desc`,
  - `top_k`,
  - `expanded_count`,
  - `expanded`.

Meaning:
- `expanded` is seeds plus semantically related equities.

Derivation:
- `U = norm(embed(universe_desc))`
- `S = norm(embed(seed_desc))`
- `sim = S @ U^T`
- `top_k_non_self(seed_i) = argmax_k(sim_i, exclude seed_i ticker)`
- `expanded = ordered_unique(seeds + matches)`

### Segment S4: Semantic Hedge Selection
What it does:
- embeds portfolio and ETF descriptions,
- ranks ETFs by lowest semantic similarity,
- validates candidates by realized covariance.

Output:
- `hedge_status` object with:
  - `semantic_candidates`,
  - `validated_hedges`,
  - `internal_cov_baseline`,
  - `hedge_count`,
  - `hedges`.

Meaning:
- `hedges` are ETFs that are both semantically and statistically diversifying.

Derivation:
- `avg_sim[e] = mean(sim(portfolio, e))`
- `candidate = lowest_k(avg_sim)`
- `cov = cov(returns(portfolio + candidate))`
- `baseline = mean(cov[p_i, p_j], i < j)`
- `valid = {e: mean(cov[e, portfolio]) < baseline}`

### Segment S5: Optimization and Metrics
What it does:
- optimizes weights with Max-Sharpe,
- computes annualized return, vol, and Sharpe robustly.

Output:
- `optimization_status` object with:
  - `weights`,
  - `ann_return`,
  - `ann_vol`,
  - `sharpe`,
  - `rf_assumption`.

Meaning:
- `weights` are actionable allocations on cleaned tickers.

Derivation:
- objective:
  - `w* = argmax ((w·mu - rf) / sqrt(w·Sigma·w))`
  - subject to `sum(w)=1`, `w>=0` (long-only unless changed by spec).
- metrics:
  - `ann_return = mean(daily_ret) * 252`
  - `ann_vol = std(daily_ret) * sqrt(252)`
  - `sharpe = ann_return / ann_vol` (guard `ann_vol > 0`)

### Segment S6: Structured Output
What it does:
- produces a single standard markdown report with one section per segment.

Output:
- `run_report.md` structure:
  - `## S1 Runtime and Limits`
  - `## S2 Congressional Signal`
  - `## S3 Semantic Expansion`
  - `## S4 Semantic Hedges`
  - `## S5 Optimization`
  - `## Final Portfolio Summary`

Meaning:
- each section must include:
  - `what was done`,
  - `inputs used`,
  - `output values`,
  - `how values were derived`.

### Segment S7: Explanation Markdown
What it does:
- updates strategy explanation docs so each segment maps to equations and outputs.

Output:
- revised markdown with explicit:
  - segment purpose,
  - formula block,
  - interpretation block,
  - assumptions/limitations block.

### Segment S8: Final Validation
What it does:
- checks spec statuses and prevents completion if any earlier spec is not passed.

Output:
- completion audit:
  - all spec IDs,
  - status for each (`pass` or `not passed`),
  - blocking reason if any spec remains `not passed`.

## Execution Workflow
1. Open `specs.md`.
2. Select first spec in order with status `not passed`.
3. Implement only that spec.
4. Collect evidence against acceptance criteria.
5. Mark spec `pass` only if all criteria are satisfied, else keep `not passed`.
6. Repeat from Step 1.

## Done Condition
Project is complete only when:
- every spec `S1..S8` is `pass`,
- total code LOC remains `<= 250`,
- structured outputs and markdown explanations are present and aligned with equations.
