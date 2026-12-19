# Requirement Verification Questions - Module 3a

## Q1: Error handling for missing asker
When the tool is called without an asker_id in the request metadata, what error should we raise?

**Options:**
- A) `ValueError` with message "No asker_id in request metadata"
- B) `RuntimeError` with message "Missing asker identification"
- C) **`RuntimeError` with message that includes the word "asker" (Recommended)** - The test checks for "asker" (case-insensitive) in the error message, giving us flexibility in wording
- D) Other (please describe)

**Recommendation:** Option C provides flexibility while meeting the test requirement that the error contains "asker".

[Answer]:C

---

## Q2: Handling unknown employee IDs
When a valid asker_id is provided but no employee exists with that ID in employees.csv (e.g., E999), what should the tool return?

**Options:**
- A) **Empty list `[]` (Recommended)** - The test expects this: an unknown employee gets no claims
- B) An error saying "Employee not found"
- C) `null`
- D) Other (please describe)

**Recommendation:** Option A matches the test expectation and makes sense: someone not in the system has no claims.

[Answer]:A

---

## Q3: Date sorting for "newest first"
Which field should we sort by to return claims "newest first"?

**Options:**
- A) `expense_date` - when the expense occurred
- B) **`submitted_on` (Recommended)** - when the claim was submitted to the system
- C) Either field, they should be similar
- D) Other (please describe)

**Recommendation:** Option B (`submitted_on`) is the more natural meaning of "newest claim" from a system perspective, and looking at the test data, it expects EXP-0031 before EXP-0027 for E012, which sorts correctly by `submitted_on` (2026-12-02 vs 2026-11-21).

[Answer]:A

---

## Q4: Reading the CSV files
Where should we read the expense_claims.csv file from?

**Options:**
- A) **`data/expense_claims.csv` relative to the project root (Recommended)** - Matches the structure shown in the given files
- B) An absolute path
- C) From an environment variable
- D) Other (please describe)

**Recommendation:** Option A keeps it simple and matches the existing project structure where data files are in the `data/` folder.

[Answer]:A

---

## Q5: Amount field format
The claims CSV has amounts like `650` and `4200`. How should we return these in the JSON?

**Options:**
- A) **As integers (Recommended)** - Keeps it simple, the description will say "rupees" so the unit is clear
- B) As floats (650.0, 4200.0)
- C) As strings with currency symbol ("₹650")
- D) Other (please describe)

**Recommendation:** Option A is simplest. The tool description will state amounts are in rupees, and integers match the CSV data format.

[Answer]:A

---

## Q6: Fields to include in the response
The CSV has these fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Which should we return?

**Options:**
- A) **All fields except decided_by (Recommended)** - The test checks for 8 fields including those listed, and decided_by is internal admin data the employee doesn't need
- B) All fields including decided_by
- C) Only claim_id, expense_date, amount, status (the minimum)
- D) Other (please describe)

**Recommendation:** Option A. The test expects 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. The decided_by field is internal and not useful to the employee.

[Answer]:D

---

## Assumptions

1. **CSV parsing:** We'll use Python's `csv` module to read the data files
2. **Logging:** We'll log tool calls to stderr using Python's `logging` module (following the pattern in `search_handbook`)
3. **Empty Pydantic model:** We'll create a model with no fields to validate the (empty) input
4. **Path resolution:** We'll resolve the CSV path relative to the server.py file's location using `Path(__file__).parent.parent`
5. **Error on missing CSV:** If the data file doesn't exist, we'll let the FileNotFoundError propagate (the desk should have the data)
