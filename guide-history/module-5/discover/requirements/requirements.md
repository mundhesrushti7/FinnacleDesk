# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` to create and validate cryptographically signed approval links, and to record manager decisions atomically. The manager decides a claim by clicking Approve or Reject; the link carries a signature that makes forgery impossible, and only the first click counts even if two arrive simultaneously.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures (sign function)
Compute the HMAC-SHA256 signature of a payload string using a secret key. The signature is returned as 64 lowercase hexadecimal characters. HMAC (Hash-based Message Authentication Code) proves that only someone holding the secret key could have created this signature for this exact payload.

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns a specific 64-character hex string. Changing the payload or the key produces a different signature. All characters are in the range 0-9a-f.

### FR2: Create signed tokens (make_token function)
Build a token in the format `claim_id.decision.expiry.signature`, where the signature is the HMAC-SHA256 (from FR1) of the first three parts joined by dots. The decision is "approve" or "reject", and expiry is a Unix timestamp (integer seconds since 1970, UTC).

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string starting with "EXP-0035.approve." and containing exactly three dots. The last part (after the third dot) is the signature.

### FR3: Validate tokens (check_token function)
Check a token's form, signature, and expiry. Return `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired". Validation happens in this order:

1. **Form**: The token has four parts separated by dots. The claim_id matches `EXP-\d+`, the decision is exactly "approve" or "reject", the expiry is 1-12 digits, and the signature is exactly 64 hex characters (0-9a-f). If any of these fail, return `("invalid", "", "")`.

2. **Signature**: Recompute the signature of the first three parts and compare it to the provided signature using `hmac.compare_digest()` (never `==`, to prevent timing attacks). If they don't match, return `("invalid", "", "")`.

3. **Expiry**: If `now` (the current time as a Unix timestamp) is at or after the expiry time, return `("expired", claim_id, decision)`. Note: expired tokens still return the claim_id and decision so the UI can show "this link for claim X has expired".

4. If all checks pass, return `("ok", claim_id, decision)`.

**Test:** A good token passes all checks. Changing any character (in the signature, decision, claim_id, or expiry) makes it invalid. A token signed with a different key is invalid. A token where `now >= expiry` is expired (even when `now == expiry`). Malformed tokens are invalid.

### FR4: Record manager decisions atomically (record_decision function)
Update the claim's status and decided_by in one atomic operation, but only if the claim's current status is 'manager_review'. Return True if this click was the first (the UPDATE changed a row), False if the claim was already decided (the UPDATE changed nothing). This implements "first click wins": if two clicks arrive simultaneously, SQLite's row-level locking ensures only one UPDATE finds `status = 'manager_review'`.

**SQL**: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells us if the UPDATE succeeded.

**Transaction**: The function does not commit. `approvals.py` runs it inside a transaction and commits only if this was the first click.

**Test:** The first call to `record_decision()` returns True and updates the status and decided_by. A second call with a different status returns False and changes nothing. A claim that is not in 'manager_review' status is never changed.

## Guardrails

**G1: Unforgeable links**  
Each link carries an HMAC-SHA256 signature computed with a secret key known only to the desk. Changing even one character in the claim_id, decision, or expiry breaks the signature, so the link is rejected. An attacker without the key cannot create a valid link, and cannot modify an existing link.  
**How enforced:** `sign()` uses Python's `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, which is timing-safe (the comparison time doesn't leak how many bytes matched, preventing byte-by-byte guessing).

**G2: Only the first decision counts**  
If the manager clicks Approve twice, or Approve then Reject, or if two people click different links at the same moment, only the first click records a decision. The second (and any subsequent) click changes nothing.  
**How enforced:** `record_decision()` uses a guarded UPDATE: `... WHERE claim_id = ? AND status = 'manager_review'`. After the first click changes the status to "approved" or "rejected", the WHERE clause no longer matches, so the UPDATE row count is 0. SQLite's locking ensures that two simultaneous UPDATEs cannot both see `status = 'manager_review'`.

**G3: Expired links are refused**  
Each link has an expiry time (48 hours after issue, using the real clock, not the course date). Once expired, the link is rejected even if the signature is valid.  
**How enforced:** `check_token()` compares `now >= expiry` and returns "expired" if true. The UI shows "this link has expired" but records nothing.

**G4: The secret key never leaves the desk**  
The key is generated once by `approvals.py` and stored in `data/approval.key` with owner-only permissions (mode 0o600). It is never printed, logged, committed to git (`.gitignore` lists it), or sent over the network.  
**How enforced:** The key is loaded by `approvals.py` and passed as a `bytes` argument to the `links.py` functions. Those functions never print, log, or store it—they only use it for HMAC computation and then discard it.

## How Each Requirement is Tested

- `tests/test_module5.py` (locked tests):
  - `test_the_signature_is_hmac_sha256_in_hex`: verifies FR1 (signature format and correctness).
  - `test_a_good_link_works`: verifies FR2 (token creation) and FR3 (validation of a good token).
  - `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`: verify FR3 (signature and form validation).
  - `test_an_expired_link_is_refused`: verifies FR3 (expiry check).
  - `test_the_first_click_records_the_decision`: verifies FR4 (first click updates the database).
  - `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`: verify FR4 (subsequent clicks and wrong status are no-ops).

- Integration test: `uv run approvals.py list` shows a waiting claim with Approve and Reject links. `uv run approvals.py decide "<link>"` prints "Decision recorded: approved" the first time and "Decision already recorded" the second time.

- `uv run check.py` confirms the code meets style and correctness standards.
