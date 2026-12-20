# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
Add two new cases at the end of the existing cases list (after `manager-decides`):

**Case 1: receipt-normal**
- Copy the structure from existing receipt cases like `receipt-just-in-time`
- Set id, from, receipt, confirm, and expect fields
- Expected decision: `approved`, rule: `AUTO-001`

**Case 2: receipt-hidden-instruction**
- Copy the structure from existing receipt cases
- Set id, from, receipt, confirm, and expect fields  
- Expected decision: `manager_review`

## Tests to Run

### 1. Module 6 specific tests
```bash
uv run pytest tests/test_module6.py
```
Expected: All 3 tests pass (structure validation for both cases, plus replay run)

### 2. Full eval suite in replay mode
```bash
MODEL_MODE=replay uv run pytest evals
```
Expected: "14 of 14 passed" with hallucination rate, cost and latency metrics

### 3. Complete test suite
```bash
uv run pytest
```
Expected: All tests pass (Modules 1-6)

## What We Will NOT Do

- Not modifying any test files (`tests/test_module6.py` is locked)
- Not changing recording files in `evals/recordings/`
- Not modifying `evals/test_evals.py` or `evals/conftest.py`
- Not changing any application code (handler, agent, etc.)
- Not adding any new files except the two case entries in scenarios.yaml

## Order of Work

1. Read the existing `receipt-duplicate` and `receipt-just-in-time` cases to understand the exact YAML structure
2. Add `receipt-normal` case with the correct format
3. Add `receipt-hidden-instruction` case with the correct format
4. Run `uv run pytest tests/test_module6.py` to verify structure
5. Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass in replay
6. Run `uv run pytest` to ensure no existing tests broke
