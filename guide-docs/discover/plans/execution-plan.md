# Execution Plan: Module 5 - Signed Links and "First Click Wins"

## Files to change

### 1. `links.py`
Implement four functions that handle signed approval links and atomic decision recording.

**What will be implemented:**

- **`sign(payload: str, key: bytes) -> str`**: Compute HMAC-SHA256 of the payload using the key, return as 64 lowercase hex characters.

- **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**: Build a token in the format `claim_id.decision.expires_at.signature` where signature is the result of `sign()` on the first three parts.

- **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**: Validate a token's form, signature, and expiry. Return `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

- **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**: Execute a guarded UPDATE to change the claim's status only if it's still 'manager_review'. Return True if this was the first click (rowcount == 1), False otherwise.

**Imports needed:**
- `import hmac`
- `import hashlib`
- `import re` (for validating token format)

## Tests to run

### Unit tests
1. `uv run pytest tests/test_module5.py -v`: All 11 locked tests must pass
2. `uv run pytest`: All earlier module tests must still pass

### Integration test
3. `uv run approvals.py list`: Shows a waiting claim with Approve and Reject links (file RC-10 as E013 first if none is waiting)
4. `uv run approvals.py decide "<approve link>"`: First time prints "Decision recorded: approved", second time prints "Decision already recorded"

### Code quality
5. `uv run check.py`: All checks must pass

## What I will not do

- **Not changing any other files**: The given files (`approvals.py`, `approval_pages.py`) remain unchanged.
- **Not modifying locked tests**: `tests/test_module5.py` is locked and will not be edited.
- **Not handling the secret key**: The key is managed by `approvals.py`. My functions receive it as an argument and use it for HMAC computation, but never print, log, or store it.
- **Not committing from record_decision**: The function executes the UPDATE but doesn't commit; `approvals.py` manages the transaction.
- **Not creating user stories**: This module's prompt does not ask for them.

## Implementation notes

**HMAC-SHA256 signature:** Python's `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()` produces a 64-character lowercase hex string.

**Token format validation:** Use regex to check that:
- Claim ID matches `^EXP-\d+$`
- Decision is exactly "approve" or "reject"
- Expiry is 1-12 digits
- Signature is exactly 64 hex characters (0-9a-f)

**Timing-safe comparison:** Always use `hmac.compare_digest(expected, provided)` to compare signatures, never `==`. This prevents timing attacks where an attacker measures how long comparison takes to guess bytes of the signature.

**Guarded UPDATE:** The SQL is `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The `cursor.rowcount` tells us if a row was changed: 1 means first click, 0 means already decided or not in manager_review status.

**Error handling:** Let exceptions propagate. If the UPDATE fails (e.g., database locked), the caller's transaction handling will rollback and retry or report the error.
