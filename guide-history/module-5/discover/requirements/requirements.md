# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that enable the manager to approve or reject expense claims through tamper-proof signed links, ensuring only the first decision is recorded even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign(payload, key)` function creates a cryptographic signature:
- Takes a payload string and a secret key (bytes)
- Returns HMAC-SHA256 of the payload encoded as UTF-8
- Returns the signature as 64 lowercase hexadecimal characters
- Uses Python's `hmac` and `hashlib` modules

**Test:** `sign("EXP-0035.approve.1800172800", KEY)` returns exactly `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Different payloads or keys produce different signatures.

---

### FR2: Token Creation
The `make_token(claim_id, decision, expires_at, key)` function builds a signed token:
- Combines claim_id, decision, and expires_at with dots: `"EXP-0035.approve.1800172800"`
- Calls `sign()` on this payload with the key
- Returns the payload with the signature appended: `"EXP-0035.approve.1800172800.c4cc7040..."`
- Token structure: `claim_id.decision.expires_at.signature` (four parts separated by dots)

**Test:** `make_token("EXP-0035", "approve", LATER, KEY)` returns a string with exactly 3 dots, starting with `"EXP-0035.approve."`.

---

### FR3: Token Validation and Verification
The `check_token(token, key, now)` function validates a token and checks its expiry:

**Input validation (returns "invalid" if any fails):**
- Token has exactly 4 parts when split by "."
- Claim ID matches pattern `EXP-` followed by one or more digits
- Decision is exactly "approve" or "reject" (lowercase only)
- Expiry is a valid non-negative integer (Unix timestamp)
- Signature is exactly 64 lowercase hexadecimal characters

**Signature verification:**
- Rebuilds the payload from the first three parts: `f"{claim_id}.{decision}.{expires_at}"`
- Computes the expected signature using `sign(payload, key)`
- Compares signatures using `hmac.compare_digest()` (never `==`) to prevent timing attacks
- Returns "invalid" if signatures don't match

**Expiry check (after signature validates):**
- If `now >= expires_at`, returns `("expired", claim_id, decision)`
- If `now < expires_at`, returns `("ok", claim_id, decision)`

**Edge cases:**
- Empty or whitespace-only tokens return `("invalid", "", "")`
- Malformed tokens (wrong number of parts, invalid fields) return `("invalid", "", "")`
- Tokens signed with a different key return `("invalid", "", "")`

**Test:** A valid token with correct signature returns "ok". Changing any single character returns "invalid". A token where `now == expires_at` returns "expired".

---

### FR4: First Click Wins Decision Recording
The `record_decision(conn, claim_id, new_status)` function records the manager's decision atomically:

**Single guarded UPDATE:**
- Executes one SQL UPDATE statement
- Sets `status = new_status` and `decided_by = 'manager'`
- WHERE clause: `claim_id = ? AND status = 'manager_review'`
- The WHERE clause ensures only waiting claims are updated

**Return value:**
- Returns `True` if exactly 1 row was updated (this click was first)
- Returns `False` if 0 rows were updated (claim already decided or not waiting)

**Transaction handling:**
- Does NOT call `conn.commit()` - the caller owns the transaction
- Lets any database exceptions propagate to the caller

**Concurrency guarantee:**
- Two simultaneous clicks with the same claim_id both execute the UPDATE
- Only one UPDATE finds `status = 'manager_review'` and changes it
- The other finds the status already changed and updates 0 rows
- Result: exactly one decision is recorded, determined by database lock order

**Test:** First call with a waiting claim returns `True` and updates the row. Second call with same claim returns `False` and changes nothing. Calling on a claim that's already refused/approved returns `False`.

---

## Guardrails

### G1: Tamper-Proof Links
**Requirement:** Any modification to a token makes it invalid.

**How enforced:**
- HMAC-SHA256 signature covers claim_id, decision, and expiry
- Changing a single character in any of these three parts produces a different payload
- Computing `sign(changed_payload, key)` produces a different signature
- The original signature no longer matches, so `hmac.compare_digest()` returns False
- `check_token()` returns "invalid"

**Why this matters:** A manager can't be tricked by a forged link claiming to approve a different claim, or changing a Reject link to Approve.

**Test method:** Create a valid token. Change one character in the claim_id, decision, expiry, or signature. Call `check_token()` - must return "invalid" for each change.

---

### G2: Timing Attack Resistance
**Requirement:** Signature comparison must not reveal how much of a forged signature matched.

**How enforced:**
- Use `hmac.compare_digest(expected_sig, provided_sig)` instead of `==`
- This function takes constant time regardless of where the difference is
- An attacker timing the comparison learns nothing about the correct signature

**Why this matters:** Without constant-time comparison, an attacker could forge signatures byte-by-byte by measuring response times.

**Test method:** Code review confirms `hmac.compare_digest()` is used. The test suite checks that different keys produce invalid results.

---

### G3: Race Condition Safety
**Requirement:** If two managers click at exactly the same moment, only one decision is recorded.

**How enforced:**
- Single UPDATE with `WHERE status = 'manager_review'`
- No separate read-then-write (which could race)
- Database lock ensures atomic check-and-update
- Row count tells which click won

**Why this matters:** Without atomic operations, two simultaneous approvals could both see "waiting", both write "approved", and later code might not know which happened first. With atomic UPDATE, the database guarantees exactly one wins.

**Test method:** Database locking happens internally. We test by calling `record_decision()` twice on the same claim - second call must return False and change nothing.

---

### G4: Expired Link Rejection
**Requirement:** Links that have reached their expiry time cannot be used.

**How enforced:**
- `check_token()` compares `now >= expires_at`
- Returns "expired" (not "ok") when time has passed
- Caller (`approvals.py`) refuses to record decisions for expired tokens

**Why this matters:** A link found months later in email shouldn't work. Time-limited links reduce the window for stolen links to be abused.

**Test method:** Create a token with `expires_at = NOW - 1`. Call `check_token(token, key, NOW)` - must return "expired". Also test boundary: `expires_at = NOW` with `now = NOW` returns "expired".

---

## How Requirements Will Be Tested

### Unit Tests (tests/test_module5.py - locked, given)
1. **Signature correctness**: Known input produces known HMAC-SHA256 hex output
2. **Valid token works**: `make_token()` creates token, `check_token()` accepts it
3. **Changed token rejected**: Any character change in claim_id, decision, expiry, or signature returns "invalid"
4. **Wrong key rejected**: Token signed with different key returns "invalid"
5. **Malformed token rejected**: Empty string, wrong structure, bad decision value all return "invalid"
6. **Expired token rejected**: Token with `expires_at < now` or `expires_at == now` returns "expired"
7. **First click records**: `record_decision()` on waiting claim returns True, updates status
8. **Second click blocked**: `record_decision()` again returns False, status unchanged
9. **Non-waiting claim unchanged**: `record_decision()` on refused/approved claim returns False, status unchanged

### Manual Terminal Tests
1. **List waiting claims**: `uv run approvals.py list` shows RC-10 claim with Approve and Reject links
2. **Approve a claim**: `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved"
3. **Duplicate click blocked**: Running the same approve command again prints "Decision already recorded"

### Full Test Suite
1. **No regressions**: `uv run pytest` passes all 43 existing tests from Modules 1-4
2. **Quality checks**: `uv run check.py` passes all 8 setup verification checks

---

## Summary

This module implements two security guarantees in pure Python code:

1. **Links can't be forged** - HMAC-SHA256 signatures make tampering detectable, constant-time comparison prevents timing attacks, and expired links are rejected.

2. **First click wins** - Atomic database UPDATE with status check ensures exactly one decision is recorded, even under concurrent access.

Both guarantees are enforced by code, not by trusting AI or user behavior. The manager can safely click links in email, knowing the system will only act on valid, unexpired links, and will only record the first decision.
