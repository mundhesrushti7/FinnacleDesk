# Code Generation Plan: Module 4 - Deciding a Claim in Code

## Steps

### Step 1: Add vendor normalization helper function
- [x] Create `_normalise_vendor(vendor: str) -> str` above `decide_claim()`
- [x] Convert to lowercase with `.lower()`
- [x] Strip edges with `.strip()`
- [x] Collapse internal whitespace runs to single spaces with `re.sub(r"\s+", " ", ...)`
- [x] Import `re` at the top of the file

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set
- [x] Loop through `earlier_claims`
- [x] For each claim, normalize its vendor and add `(normalized_vendor, expense_date)` to the set

### Step 3: Check FIN-001 (meal limit)
- [x] Get the meal limit dict from `rules["meal_limit"]`
- [x] Look up the employee's grade in the dict: `limit = meal_limits.get(claim["grade"])`
- [x] If the grade is not in the dict (limit is None), set `passed = False` (unknown grade goes to manager review)
- [x] Otherwise, compare `claim["amount"] <= limit` and set `passed` accordingly
- [x] Format the `checked` string: "₹{amount:,.0f} against the limit of ₹{limit:,.0f} for grade {grade}" (or "no limit known for grade '{grade}'" if grade not found)
- [x] Store the check dict with `rule_id="FIN-001"`, `name="Meal expense within limit for employee grade"`, `checked`, and `passed`

### Step 4: Check FIN-003 (deadline)
- [x] Import `datetime.date` at the top
- [x] Parse `claim["expense_date"]` to a date: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Get max age from rules: `max_age = rules["max_age_days"]`
- [x] Check if `age_days <= max_age` and set `passed`
- [x] Format the `checked` string: "{age_days} days old (expense date {expense_date.isoformat()}, today {today.isoformat()}), limit {max_age} days"
- [x] Store the check dict with `rule_id="FIN-003"`, `name="Expense within the deadline"`, `checked`, and `passed`

### Step 5: Check FIN-008 (duplicate)
- [x] Normalize the claim's vendor: `norm_vendor = _normalise_vendor(claim["vendor"])`
- [x] Create the pair: `pair = (norm_vendor, claim["expense_date"])`
- [x] Check if `pair in earlier_set` and set `passed` to the opposite (passed if NOT a duplicate)
- [x] Format the `checked` string: "vendor '{claim["vendor"]}' on {claim["expense_date"]}" + (" matches an earlier claim" if not passed else " is unique")
- [x] Store the check dict with `rule_id="FIN-008"`, `name="Not a duplicate of an earlier claim"`, `checked`, and `passed`

### Step 6: Determine the decision
- [x] Create a list of all three checks in order: `[fin001_check, fin003_check, fin008_check]`
- [x] Check FIN-008 first: if it failed, return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Check FIN-003 next: if it failed, return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Check FIN-001: if it failed, return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] If all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

### Step 7: Verify the implementation
- [x] Remove the `NotImplementedError` line
- [x] Run `uv run pytest tests/test_module4.py -v` and confirm all 11 tests pass
- [x] Run `uv run pytest` and confirm all earlier tests still pass
