# Code Generation Plan: Module 5 - Signed Links and "First Click Wins"

## Steps

### Step 1: Add imports
- [x] Import `hmac` for HMAC-SHA256 computation
- [x] Import `hashlib` for the SHA256 hash function
- [x] Import `re` for regex validation of token format

### Step 2: Implement sign() function
- [x] Use `hmac.new(key, payload.encode("utf-8"), hashlib.sha256)` to create the HMAC object
- [x] Call `.hexdigest()` on the HMAC object to get the 64-character lowercase hex string
- [x] Return the hex string

### Step 3: Implement make_token() function
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

### Step 4: Implement check_token() function - Form validation
- [x] Split the token on "." to get parts
- [x] Check that there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract `claim_id`, `decision`, `expiry_str`, `signature` from the parts
- [x] Validate claim_id matches regex `^EXP-\d+$`; if not, return `("invalid", "", "")`
- [x] Validate decision is exactly "approve" or "reject"; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`; if not, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 hex characters using regex `^[0-9a-f]{64}$`; if not, return `("invalid", "", "")`
- [x] Convert expiry_str to an integer: `expiry = int(expiry_str)`

### Step 5: Implement check_token() function - Signature validation
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expiry}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, signature)`
- [x] If they don't match, return `("invalid", "", "")`

### Step 6: Implement check_token() function - Expiry validation
- [x] Check if `now >= expiry`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

### Step 7: Implement record_decision() function
- [x] Execute a guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `rowcount = cursor.rowcount`
- [x] Return `True` if `rowcount == 1`, else `False`
- [x] Do not call `conn.commit()` - let the caller handle the transaction

### Step 8: Verify the implementation
- [x] Run `uv run pytest tests/test_module5.py -v` and confirm all 11 tests pass
- [x] Run `uv run pytest` and confirm all earlier tests still pass
