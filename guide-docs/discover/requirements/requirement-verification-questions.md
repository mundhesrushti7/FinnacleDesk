# Requirements Verification Questions: Module 4

## Question 1: Duplicate check with normalised vendors
When comparing vendors for duplicates, should "Cafe Aroma", "CAFE  AROMA", and "  cafe aroma  " all be treated as the same vendor?

**Options:**
- A) Yes, normalise by converting to lowercase and collapsing all runs of whitespace to single spaces, trimming edges _(Recommended: matches the test and makes duplicate detection more reliable)_
- B) Exact match only, case-sensitive
- C) Case-insensitive but preserve spacing
- D) Other (please describe)

[Answer]:

## Question 2: When a claim fails multiple rules
If a claim is both over 30 days old AND a duplicate, which `decided_by` should be returned?

**Options:**
- A) FIN-008 (duplicate), because duplicates are checked last in the order _(Recommended: the test expects this, and it's the most specific refusal reason)_
- B) FIN-003 (deadline), because it comes before FIN-008 in the rule order
- C) Both rule IDs separated by a comma
- D) Other (please describe)

[Answer]:

## Question 3: Expense date format
The `expense_date` arrives as a string in YYYY-MM-DD format. Should I convert it to `datetime.date` for the age comparison?

**Options:**
- A) Yes, parse the string to a date object and compare as dates _(Recommended: the rules say "Compare dates as dates (datetime.date), never as text", and this makes the 30-day calculation correct)_
- B) Compare as strings (YYYY-MM-DD format sorts correctly)
- C) Convert to timestamps and compare numbers
- D) Other (please describe)

[Answer]:

## Question 4: Negative or zero amounts
Should `decide_claim()` validate that the amount is positive, or trust that validation happens elsewhere?

**Options:**
- A) Trust the amount is valid; focus only on the three rules (meal limit, deadline, duplicate) _(Recommended: the function's contract describes three rules, and no test covers negative amounts)_
- B) Reject negative or zero amounts as "manager_review"
- C) Raise an exception for invalid amounts
- D) Other (please describe)

[Answer]:

## Question 5: The `checks` list content
Each check should include `rule_id`, `name`, `checked`, and `passed`. What should `checked` contain?

**Options:**
- A) A plain English description of what was compared, like "₹2600 against the limit of ₹2500 for grade 3" _(Recommended: the test checks that `check["checked"]` exists and is truthy, and descriptive text helps with auditing)_
- B) The raw values as a dict, like `{"amount": 2600, "limit": 2500}`
- C) Just "checked" or a boolean
- D) Other (please describe)

[Answer]:

## Question 6: Order of checks in the result
Should the `checks` list always contain FIN-001, then FIN-003, then FIN-008, even if the claim is refused before all checks run?

**Options:**
- A) Yes, run all three checks and return all three in order _(Recommended: gives a complete audit trail and matches the test expectation that checks has three items)_
- B) Stop at the first failure and return only the checks performed
- C) Return only the check that caused a refusal
- D) Other (please describe)

[Answer]:

---

## Assumptions

1. **Pure function:** `decide_claim()` has no side effects and relies only on its arguments, making it deterministic and easy to test.

2. **Earlier claims include all statuses:** The `earlier_claims` list contains claims regardless of their status (approved, refused, manager_review), because a duplicate should be caught even if the original was refused.

3. **The employee's grade may be empty:** An empty or unknown grade means no limit is known, which sends the claim to manager review rather than approval.

4. **Date comparison includes both endpoints:** "30 days old passes, 31 fails" means a claim exactly 30 days old is within the limit.

5. **Vendor normalisation is consistent:** The normalisation function (lowercase, trimmed, collapsed spaces) matches what `claims_store.normalise_vendor()` does, ensuring our duplicate check aligns with the database's view.
