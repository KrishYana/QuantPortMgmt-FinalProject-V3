# Project Prompt (Spec-First Execution)

## Mission
Implement and document the semantic-search portfolio pipeline under strict spec gating.

## Mandatory Control Rule
At all times:
1. Open `specs.md`.
2. Find the first spec in ordered list with status `not passed`.
3. Stop and work only on that spec.
4. Do not start any later spec until the current blocking spec is moved to `pass`.

## Spec Status Policy
- Allowed status values: `pass`, `not passed`.
- Default status for all specs is `not passed` until fully complete.
- A spec can be set to `pass` only when every acceptance criterion is satisfied and evidence is produced.

## Hard Constraint: Code Size
- Total executable code lines for the implementation must not exceed `250`.
- If LOC exceeds 250, treat it as an immediate blocking failure and continue working on the same spec until compliant.

## Required Output Structure Per Iteration
Each implementation iteration must report:
- `spec_in_focus`: spec ID currently being worked.
- `why_blocked`: which acceptance criterion is not yet met.
- `changes_made`: exact files/sections updated.
- `validation_evidence`: test/run output tied to acceptance criteria.
- `spec_status`: `pass` or `not passed`.

## Documentation Requirement
For each pipeline code segment, provide markdown that states:
- what the segment does,
- what the segment outputs,
- what the output means,
- how the output is derived (equations/formulas where applicable).

## Congruence Requirement
`prompt.md`, `implementation_plan.md`, and `specs.md` must stay aligned on:
- spec IDs,
- execution order,
- status definitions,
- acceptance gates,
- LOC cap (`<=250`).
