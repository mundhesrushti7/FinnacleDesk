# Code Generation Plan - Module 3a

## Steps

- [x] **Step 1:** Add imports to `finnacle_mcp_server/server.py`
  - Add `import csv` after the existing imports
  - Add `from pathlib import Path` to the existing imports section

- [x] **Step 2:** Create the empty Pydantic input model
  - After `SearchHandbookInput` class, add `GetMyExpenseClaimsInput` class
  - Make it inherit from `BaseModel` with no fields (empty class body or `pass`)

- [x] **Step 3:** Implement the helper function to read claims CSV
  - Create `_read_expense_claims()` function that:
    - Resolves path to `data/expense_claims.csv` relative to server.py's location
    - Opens and reads the CSV using `csv.DictReader`
    - Returns list of claim dictionaries

- [x] **Step 4:** Implement the tool function `get_my_expense_claims`
  - Add `@mcp.tool()` decorator
  - Function signature: `get_my_expense_claims(ctx: Context) -> str:`
  - Comprehensive docstring describing what it returns, field formats, and that it takes no input

- [x] **Step 5:** Implement asker identification and validation
  - Use `asker_id = asker_id_from(ctx)` to get the asker
  - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
  - If `asker_id is None`, raise `RuntimeError("get_my_expense_claims requires asker identification")`

- [x] **Step 6:** Implement claims filtering and sorting
  - Call `_read_expense_claims()` to get all claims
  - Filter: `my_claims = [c for c in all_claims if c["employee_id"] == asker_id]`
  - Sort by expense_date descending: `sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)`

- [x] **Step 7:** Format and return the result
  - Build result list with 8 fields per claim, converting amount to int
  - Return as JSON string: `json.dumps(result, ensure_ascii=False)`

- [x] **Step 8:** Verify the implementation
  - Run `uv run pytest tests/test_module3a.py` - all tests must pass
  - Run `uv run tools_check.py --as E017` - verify only EXP-0033 is listed
  - Run `uv run tools_check.py --as E012` - verify only E012's claims are listed
  - Run `uv run check.py` - all checks must pass
