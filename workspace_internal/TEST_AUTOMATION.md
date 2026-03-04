# Test Automation Process

## Goal
Provide an automated quality check that is readable by both technical and business stakeholders.

## One-Command Run
Run the automation from project root:

```powershell
& .\.venv\Scripts\python.exe workspace_internal\run_business_readout.py
```

## What It Executes
1. Runs unit tests in `workspace_internal/tests/test_pipeline.py`.
2. Executes pipeline segment checks (`S1` through `S5`).
3. Evaluates spec gate status from `workspace_internal/specs.md` (`S1` to `S8`).
4. Validates diversification targets (`MIN_STOCKS`, `MIN_SECTORS`) from `S3`.
5. Produces a business-facing decision (`GO` or `NO-GO`) based on quality gates and KPI thresholds.

## Output Artifacts
1. `workspace_internal/business_test_readout.md`
2. `workspace_internal/business_test_readout.json`

## Business-Facing Readout Includes
1. Executive decision (`GO` / `NO-GO`).
2. Diversified equity count and sector coverage vs target thresholds.
3. Data source mode (live vs fallback).
4. Quality gate status (unit tests, runtime gate, spec audit).
5. Risk notes and raw unit-test output.
