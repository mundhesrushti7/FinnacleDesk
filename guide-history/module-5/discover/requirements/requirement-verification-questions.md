# Requirements Verification Questions: Module 5

## Question 1: HMAC signature format
The signature should be HMAC-SHA256 written as hexadecimal. Should it be lowercase hex?

**Options:**
- A) Yes, lowercase hex (64 characters from 0-9a-f) _(Recommended: the test expects lowercase, and lowercase is standard for hex digests in Python)_
- B) Uppercase hex (64 characters from 0-9A-F)
- C) Either case accepted
- D) Other (please describe)

[Answer]:A

## Question 2: Token validation order
When checking a token, should we validate the form first, then the signature, then the expiry?

**Options:**
- A) Yes, check form → signature → expiry in that order _(Recommended: fails fast on obviously malformed tokens before doing cryptographic work, and the test expects expired tokens to return the claim_id and decision)_
- B) Check signature first to ensure authenticity before anything else
- C) Check expiry first to reject stale tokens quickly
- D) Other (please describe)

[Answer]:A

## Question 3: Expired token return values
When a token is expired, should we return the claim_id and decision even though the token won't be honored?

**Options:**
- A) Yes, return ("expired", claim_id, decision) _(Recommended: the test expects this, and it lets the UI show "this link for claim X has expired")_
- B) No, return ("expired", "", "") like invalid tokens
- C) Return the claim_id but not the decision
- D) Other (please describe)

[Answer]:A

## Question 4: Invalid token return values
When a token is invalid (wrong form, bad signature, etc.), should we always return empty strings for claim_id and decision?

**Options:**
- A) Yes, always return ("invalid", "", "") _(Recommended: the test expects this, and it prevents leaking information about what was in a forged token)_
- B) Return whatever we could parse before detecting the problem
- C) Distinguish between different types of invalidity
- D) Other (please describe)

[Answer]:A

## Question 5: Row count check in record_decision
The guarded UPDATE's row count tells us if this was the first click. Should we return True if rowcount == 1?

**Options:**
- A) Yes, return True if rowcount == 1, False otherwise _(Recommended: the test expects True for first click and False for subsequent clicks)_
- B) Return the rowcount itself as an integer
- C) Return True if rowcount >= 1
- D) Other (please describe)

[Answer]:A

## Question 6: Transaction handling in record_decision
The function should not commit, but should it handle rollback if something goes wrong?

**Options:**
- A) No, just execute the UPDATE and return; let the caller handle commit/rollback _(Recommended: the docstring says "Don't commit: approvals.py runs this inside its own transaction", and raising an exception will trigger the caller's rollback)_
- B) Catch exceptions and rollback before re-raising
- C) Commit if the update succeeded
- D) Other (please describe)

[Answer]:A

---

## Assumptions

1. **HMAC-SHA256 is the standard**: Python's `hmac` module with `hashlib.sha256` produces the signature, and `.hexdigest()` gives us the 64-character hex string.

2. **Timing-safe comparison is mandatory**: Using `hmac.compare_digest()` instead of `==` prevents timing attacks where an attacker measures how long comparison takes to guess the signature byte by byte.

3. **Token parts are separated by dots**: The format is exactly `claim_id.decision.expiry.signature` with three dots, so splitting on "." gives four parts.

4. **Claim IDs match the pattern EXP-\d+**: The validation checks that claim IDs look like "EXP-0035", and decisions are exactly "approve" or "reject".

5. **Expiry is seconds since epoch (UTC)**: The expiry is an integer timestamp (Unix time), and "now" is also provided as an integer for consistent comparison.

6. **The UPDATE is atomic**: SQLite's row-level locking ensures that if two clicks arrive simultaneously, only one UPDATE will find `status = 'manager_review'` and change it.

7. **The key is 32 bytes**: `approvals.py` creates it with `secrets.token_bytes(32)`, giving 256 bits of entropy for HMAC-SHA256.
