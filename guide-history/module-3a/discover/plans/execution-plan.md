# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Import `csv` module and `Path` from pathlib at the top
- Create `GetMyExpenseClaimsInput` Pydantic model with no fields (empty model to validate no input)
- Add `get_my_expense_claims()` function decorated with `@mcp.tool()`
- Inside the function:
  - Read asker_id from context metadata using `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raise RuntimeError if asker_id is None
  - Open and read `data/expense_claims.csv`
  - Filter claims where employee_id matches asker_id
  - Sort by expense_date descending (newest first)
  - Return 8 fields per claim: claim_id, employee_id, expense_date, vendor, category, amount (as int), status, submitted_on
  - Return as JSON string
- Log the call to stderr

## Tests

The locked test file `tests/test_module3a.py` already exists and will verify:
- Tool exists in MCP server
- Returns only the asker's claims
- Claims are sorted newest first
- Each claim has the 8 required fields
- Tool has no input parameters
- Calls without asker are refused
- Unknown employees get empty list

We will also verify with:
- `uv run tools_check.py --as E017` - should list only EXP-0033
- `uv run tools_check.py --as E012` - should list only E012's claims
- `uv run check.py` - all checks pass

## What We Will Not Do

- Not changing `mcp_runtime.py` - it already handles passing asker_id in metadata
- Not changing `handler.py` - module 3b will add agent logic to call this tool
- Not changing `tests/test_module3a.py` - it's locked
- Not reading or validating data from `employees.csv` - the tool simply filters claims by asker_id
- Not adding error handling for missing CSV file - let FileNotFoundError propagate
- Not adding any caching - read the CSV fresh on each call
