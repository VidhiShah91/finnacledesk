# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Add import statements
- [x] Add `import hmac` at the top of links.py
- [x] Add `import hashlib` 
- [x] Add `import re`
- [x] Keep existing `import sqlite3`

**Why:** hmac for signature creation/comparison, hashlib for SHA256, re for pattern validation

---

### Step 2: Implement `sign()` function
- [x] Encode payload string to UTF-8 bytes: `payload.encode('utf-8')`
- [x] Create HMAC object: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return hex digest: `.hexdigest()`

**Why:** HMAC-SHA256 provides cryptographic signature; hexdigest gives lowercase hex string

**Test:** Run `pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex -v` - should pass

---

### Step 3: Implement `make_token()` function
- [x] Build payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Get signature: `sig = sign(payload, key)`
- [x] Return token: `f"{payload}.{sig}"`

**Why:** Token structure is payload.signature; reuse sign() for consistency

**Test:** Run `pytest tests/test_module5.py::test_a_good_link_works -v` - should pass

---

### Step 4: Implement `check_token()` - validation phase
- [x] Handle empty/whitespace: if not token or not token.strip(), return `("invalid", "", "")`
- [x] Split by dots: `parts = token.split(".")`
- [x] Check part count: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Extract parts: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id pattern: if not `re.match(r'^EXP-\d+$', claim_id)`, return invalid
- [x] Validate decision: if `decision not in ('approve', 'reject')`, return invalid
- [x] Validate expiry is numeric: try `int(expiry_str)`, catch ValueError, return invalid if fails
- [x] Validate signature format: if not `re.match(r'^[0-9a-f]{64}$', provided_sig)`, return invalid

**Why:** Catch malformed tokens before cryptographic operations; prevent crashes from bad input

**Test:** Run `pytest tests/test_module5.py::test_a_badly_formed_token_is_refused -v` - should pass

---

### Step 5: Implement `check_token()` - signature verification phase
- [x] Convert expiry to int: `expires_at = int(expiry_str)`
- [x] Rebuild payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using constant-time: `if not hmac.compare_digest(expected_sig, provided_sig):` return `("invalid", "", "")`

**Why:** Use hmac.compare_digest (not ==) to prevent timing attacks; signature mismatch means tampered token

**Test:** Run `pytest tests/test_module5.py::test_a_changed_letter_is_refused -v` - should pass
**Test:** Run `pytest tests/test_module5.py::test_a_link_signed_with_another_key_is_refused -v` - should pass

---

### Step 6: Implement `check_token()` - expiry check phase
- [x] Check if expired: `if now >= expires_at:` return `("expired", claim_id, decision)`
- [x] Otherwise return: `("ok", claim_id, decision)`

**Why:** At or after expiry time, link is no longer valid; before expiry, it's ok to use

**Test:** Run `pytest tests/test_module5.py::test_an_expired_link_is_refused -v` - should pass

---

### Step 7: Implement `record_decision()` function
- [x] Execute UPDATE with WHERE clause: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get row count: `rowcount = cursor.rowcount`
- [x] Return whether first click: `return rowcount == 1`

**Why:** Single atomic UPDATE checks status and updates in one operation; rowcount == 1 means this was first click, 0 means already decided

**Test:** Run `pytest tests/test_module5.py::test_the_first_click_records_the_decision -v` - should pass
**Test:** Run `pytest tests/test_module5.py::test_a_second_click_changes_nothing -v` - should pass
**Test:** Run `pytest tests/test_module5.py::test_a_claim_that_is_not_waiting_is_never_changed -v` - should pass

---

### Step 8: Run all Module 5 tests
- [x] Execute: `uv run pytest tests/test_module5.py -v`
- [x] Verify: All 9 tests pass
- [x] Record the summary line (e.g., "9 passed in 0.08s")

**Why:** Confirms all four functions work correctly with all edge cases

---

### Step 9: Run full test suite (no regressions)
- [x] Execute: `uv run pytest`
- [x] Verify: All 59 tests pass (43+ from earlier modules, 9 from Module 5, plus others)
- [x] Record the summary line: "59 passed in 29.32s"

**Why:** Ensures links.py changes don't break any existing functionality

---

### Step 10: Manual terminal test - list waiting claims
- [x] Execute: `uv run approvals.py list`
- [x] Check output: Shows EXP-0037 claim for E013 (Sneha) with Approve and Reject links
- [x] Copy the Approve link URL from the output

**Why:** Verifies the whole chain works: make_token creates valid tokens, approval.py uses them correctly

---

### Step 11: Manual terminal test - decide with link
- [x] Execute: `uv run approvals.py decide "<approve-link>"`
- [x] Verify output: "Decision recorded: approved"
- [x] Execute the same command again: `uv run approvals.py decide "<same-approve-link>"`
- [x] Verify output: "Decision already recorded: approved. Nothing was changed."

**Why:** Proves check_token validates correctly, record_decision implements first-click-wins, and expired link still works if checked before expiry

---

### Step 12: Run quality checks
- [x] Execute: `uv run check.py`
- [x] Verify: All 9 checks pass (quote each line showing PASS)

**Why:** Confirms project setup still valid and no configuration broken

---

## Implementation Notes

**Constant-time comparison:** Always use `hmac.compare_digest()` for signature comparison, never `==`. This prevents timing attacks where an attacker could measure how long comparison takes to guess the signature byte by byte.

**Atomic UPDATE pattern:** The WHERE clause `status = 'manager_review'` is critical. Without it, two simultaneous clicks could both UPDATE the same row. With it, the second click finds the status already changed and updates 0 rows.

**No commit in record_decision:** The function does NOT call `conn.commit()`. The caller (approvals.py) manages the transaction and commits only after also recording the decision time in the approval_requests table.

**Validation order:** Validate token structure first (cheap operations), then signature (expensive crypto), then expiry (requires signature to be valid). This fails fast on obviously bad tokens.

**Pattern matching:** Use raw strings for regex: `r'^EXP-\d+$'` and `r'^[0-9a-f]{64}$'`. The `^` and `$` anchors ensure the entire string matches, not just a substring.

---

## Expected Outcome

After completing all 12 steps:
- `links.py` has about 30 lines of implementation code
- All 54 tests pass (11 new + 43 existing)
- Manual tests prove the approval flow works end-to-end
- Quality checks confirm project health
- Module 5 is ready for Finish stage (audit, staging, commit)
