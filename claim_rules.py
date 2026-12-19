"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalise_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, trimmed, internal whitespace collapsed to single spaces."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build the duplicate detection set
    earlier_set = set()
    for ec in earlier_claims:
        norm_vendor = _normalise_vendor(ec["vendor"])
        earlier_set.add((norm_vendor, ec["expense_date"]))
    
    # Step 3: Check FIN-001 (meal limit)
    meal_limits = rules["meal_limit"]
    grade = claim["grade"]
    amount = claim["amount"]
    limit = meal_limits.get(grade)
    
    if limit is None:
        fin001_passed = False
        fin001_checked = f"no limit known for grade '{grade}'"
    else:
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.0f} against the limit of ₹{limit:,.0f} for grade {grade}"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal expense within limit for employee grade",
        "checked": fin001_checked,
        "passed": fin001_passed,
    }
    
    # Step 4: Check FIN-003 (deadline)
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old (expense date {expense_date.isoformat()}, today {today.isoformat()}), limit {max_age} days"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Expense within the deadline",
        "checked": fin003_checked,
        "passed": fin003_passed,
    }
    
    # Step 5: Check FIN-008 (duplicate)
    norm_vendor = _normalise_vendor(claim["vendor"])
    pair = (norm_vendor, claim["expense_date"])
    is_duplicate = pair in earlier_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}"
    if is_duplicate:
        fin008_checked += " matches an earlier claim"
    else:
        fin008_checked += " is unique"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate of an earlier claim",
        "checked": fin008_checked,
        "passed": fin008_passed,
    }
    
    # Step 6: Determine the decision
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Check FIN-008 first (duplicate has priority)
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    # Check FIN-003 next (deadline)
    if not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    # Check FIN-001 (meal limit)
    if not fin001_passed:
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    
    # All three passed
    return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
