# Execution Plan: Module 4 - Deciding a Claim in Code

## Files to change

### 1. `claim_rules.py`
Replace the `NotImplementedError` stub with the implementation of `decide_claim()`.

**What it will do:**
- Normalize vendors from `earlier_claims` to build a set of `(vendor, date)` pairs for duplicate detection
- Check FIN-001: look up the meal limit for the employee's grade and compare the claim amount
- Check FIN-003: parse the expense date and today as `datetime.date`, calculate the age in days
- Check FIN-008: check if the normalized `(vendor, date)` pair exists in the set
- Build three check dicts with `rule_id`, `name`, `checked` (plain English description), and `passed` (boolean)
- Return the decision dict with `decision`, `decided_by`, and `checks`

**Decision logic:**
- If FIN-008 fails (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", ...}`
- Else if FIN-003 fails (past deadline), return `{"decision": "refused", "decided_by": "FIN-003", ...}`
- Else if FIN-001 fails (over limit or no known limit), return `{"decision": "manager_review", "decided_by": "", ...}`
- Else all three pass, return `{"decision": "approved", "decided_by": "AUTO-001", ...}`

## Tests to run

### Unit tests
1. `uv run pytest tests/test_module4.py -v`: All 11 locked tests must pass
2. `uv run pytest`: All earlier module tests must still pass

### Integration test
3. `uv run ask.py --receipt receipts/RC-14.png --as E012`: Read the receipt and show what was found
4. `uv run ask.py "Yes, file it" --as E012`: File the claim and verify it returns "Approved automatically (AUTO-001)"

### Code quality
5. `uv run check.py`: All checks must pass (ruff format, ruff check, mypy)

## What I will not do

- **Not changing any other files**: The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`) remain unchanged.
- **Not modifying locked tests**: `tests/test_module4.py` is locked and will not be edited.
- **Not adding extra validation**: The function focuses on the three rules only. Amount validation, category checks, and other guardrails happen in `claim_decision.py`.
- **Not creating user stories**: This module's prompt does not ask for them.
- **Not optimizing prematurely**: The duplicate set is built once per call, which is sufficient for the expected workload (one employee's claims, typically fewer than 100).

## Implementation notes

**Vendor normalization:** The normalization function will convert to lowercase, strip leading/trailing whitespace, and collapse internal runs of whitespace to single spaces, matching `claims_store.normalise_vendor()`.

**Date parsing:** Use `datetime.date.fromisoformat()` to convert the YYYY-MM-DD string to a date object. The age in days is `(today - expense_date).days`.

**Check descriptions:** Format amounts with the rupee symbol (₹) and thousands separators for readability in the audit trail.
