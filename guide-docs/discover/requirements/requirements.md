# Requirements: Module 4 - Deciding a Claim in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate expense claims using three business rules, applied in pure Python without AI, files, database or clock. The function takes all needed data as arguments, making it deterministic and easy to test.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Limits are ₹1500 for grade 1, ₹2000 for grade 2, and ₹2500 for grade 3. If the grade is empty or unknown, or if the amount exceeds the limit, send the claim to manager review.

**Test:** A claim for ₹2500 by a grade-3 employee passes. A claim for ₹2501 goes to manager review. An unknown grade goes to manager review.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most 30 calendar days before today (the course date passed as `today`). A claim exactly 30 days old passes; 31 days old is refused with `decided_by` set to "FIN-003". Dates are compared as `datetime.date` objects, never as text.

**Test:** A claim from 30 days ago passes. A claim from 31 days ago is refused by FIN-003.

### FR3: Detect duplicates (FIN-008)
Refuse the claim if the employee already has a claim with the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe Aroma", "CAFE  AROMA", and "cafe aroma" are the same. Build a set of normalised `(vendor, date)` pairs once from `earlier_claims`, so each check is a single lookup. A duplicate is refused with `decided_by` set to "FIN-008".

**Test:** A claim from "Cafe  Aroma " on 2026-12-07 is a duplicate of an earlier claim from "CAFE AROMA" on the same date. The same vendor on a different date is not a duplicate.

### FR4: Return a complete decision with audit trail
Return a dict with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or ""), and `checks` (a list of three check dicts). Each check has `rule_id`, `name`, `checked` (a plain English description of what was compared), and `passed` (boolean). All three checks are run and recorded, even if the claim is refused partway through.

**Test:** The result has three checks in order: FIN-001, FIN-003, FIN-008. Each check says what was compared and whether it passed.

### FR5: Decision logic
- **Approved:** All three checks pass. Return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`.
- **Refused:** A duplicate (FIN-008) or past deadline (FIN-003) is refused. If both fail, FIN-008 wins (it is checked last and is the most specific reason). Return `{"decision": "refused", "decided_by": "FIN-008" or "FIN-003", "checks": [...]}`.
- **Manager review:** Anything not clearly approved goes here: over the meal limit, no limit known for the grade, or any unexpected state. Return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`.

**Test:** A claim passing all three rules is approved with AUTO-001. A duplicate is refused by FIN-008. A claim over the limit goes to manager review.

## Guardrails

**G1: No side effects**  
`decide_claim()` is a pure function: no AI call, no file read, no database query, no clock check. Everything it needs arrives as arguments. This makes the decision deterministic, auditable, and resistant to prompt injection.  
**How enforced:** The function signature takes all needed data (`claim`, `rules`, `earlier_claims`, `today`), and the code performs only computation, returning a result without touching external state.

**G2: Conservative escalation**  
Anything not clearly approved goes to manager review, never to automatic approval. An unknown grade, an over-limit claim, or any ambiguous state is escalated to a human.  
**How enforced:** The decision logic checks for explicit approval conditions (grade in the limits dict, amount at or under limit, all three checks pass). Anything else returns `"manager_review"`.

**G3: Accurate duplicate detection**  
Duplicates are found using a set of normalised `(vendor, date)` pairs, making each check O(1) and ensuring consistent matching with the database.  
**How enforced:** Vendor normalisation converts to lowercase, trims edges, and collapses runs of whitespace to single spaces. The set is built once from `earlier_claims` before any check runs.

## How Each Requirement is Tested

- `tests/test_module4.py` (locked tests):
  - `test_a_claim_that_passes_all_three_rules_is_approved`: verifies FR5 (approval).
  - `test_exactly_at_the_meal_limit_passes` and `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`: verify FR1 (meal limit).
  - `test_the_limit_depends_on_the_grade` and `test_no_known_limit_for_the_grade_goes_to_the_manager`: verify FR1 (grade lookup).
  - `test_thirty_days_old_passes` and `test_thirty_one_days_old_is_refused_by_fin_003`: verify FR2 (deadline).
  - `test_a_duplicate_is_refused_by_fin_008` and `test_same_vendor_on_another_day_is_not_a_duplicate`: verify FR3 (duplicates).
  - `test_a_duplicate_wins_over_the_deadline`: verifies FR5 (refusal priority).
  - `test_each_check_says_what_was_compared`: verifies FR4 (audit trail).

- Integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".

- `uv run check.py` confirms the code meets style and correctness standards.
