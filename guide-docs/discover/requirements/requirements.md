# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure MCP tool that returns an employee's own expense claims. The tool enforces data privacy: employees see only their own claims, never another person's data.

## Functional Requirements

**FR1: Personal claims retrieval**
The tool `get_my_expense_claims` returns all expense claims belonging to the employee who is asking, sorted by expense date, newest first.

**How tested:** Call the tool as E017; verify it returns only EXP-0033. Call as E012; verify it returns EXP-0031 and EXP-0027 in that order.

**FR2: Complete claim data**
Each claim includes 8 fields: claim_id, employee_id, expense_date, vendor, category, amount, status, and submitted_on. Dates are formatted as YYYY-MM-DD. Amounts are integers in rupees.

**How tested:** Inspect one returned claim; verify all 8 fields are present and expense_date matches the YYYY-MM-DD format.

**FR3: No model-controlled input**
The tool accepts no input parameters. The AI model cannot specify which employee's claims to fetch; that comes from the system's request metadata only.

**How tested:** Check the tool's input schema; verify it has no properties.

**FR4: Unknown employees handled**
If the asker_id doesn't match any employee in the system, return an empty list.

**How tested:** Call the tool as E999; verify it returns `[]`.

## Guardrails

**G1: Asker identification is mandatory**
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr()`, not from the tool's arguments. If no asker_id is present, the tool raises a RuntimeError with a message containing the word "asker".

**How enforced:** Every tool call reads the asker with `getattr(ctx.request_context.meta, "asker_id", None)` and checks if it's None before processing.

**How tested:** Call the tool without setting request metadata; verify it raises an error and the message includes "asker".

**G2: Data isolation**
The tool filters claims by matching employee_id to the asker_id. No query parameter or model instruction can override this filter.

**How enforced:** The tool has no input fields (enforced by an empty Pydantic model), and the SQL-like filter `claim["employee_id"] == asker_id` runs in Python code the model cannot modify.

**How tested:** The tool returns only claims where employee_id equals the asker_id from metadata.

**G3: Output channel integrity**
The MCP server uses standard output for protocol messages. All logging goes to standard error only, so no log line can corrupt the connection.

**How enforced:** Use `logger.info()` and `logger.error()`, never `print()`. The logger is configured to write to stderr.

**How tested:** Run the tool via the MCP protocol; verify the connection stays open and returns valid JSON.
