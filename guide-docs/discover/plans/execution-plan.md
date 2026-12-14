# Execution Plan: Module 5 - Signed Links and First Click Wins

## Files to Change

### `links.py` (the only file changing in this module)

**Current state:** Four empty function stubs with docstrings

**Changes to make:**

1. **Import statements** - Add at the top:
   - `import hmac` - for HMAC signature creation and constant-time comparison
   - `import hashlib` - for SHA256 hash algorithm
   - `import re` - for validating claim_id and signature patterns
   - Keep existing `import sqlite3`

2. **`sign()` function** (lines ~15-17)
   - Encode payload string to UTF-8 bytes
   - Create HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
   - Return hexdigest (lowercase hex string)
   - About 2 lines of code

3. **`make_token()` function** (lines ~20-22)
   - Build payload by joining claim_id, decision, expires_at with dots
   - Call `sign(payload, key)` to get signature
   - Return payload + "." + signature
   - About 3 lines of code

4. **`check_token()` function** (lines ~25-35)
   - Split token by "." into parts
   - Validate: exactly 4 parts, claim_id matches `EXP-\d+`, decision in {"approve", "reject"}, expiry is numeric, signature is 64 hex chars
   - If validation fails, return `("invalid", "", "")`
   - Rebuild payload and compute expected signature
   - Compare with `hmac.compare_digest()` (not `==`)
   - If mismatch, return `("invalid", "", "")`
   - Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`
   - About 20 lines of code

5. **`record_decision()` function** (lines ~38-47)
   - Execute UPDATE with WHERE clause checking `status = 'manager_review'`
   - Get rowcount from cursor
   - Return `rowcount == 1`
   - About 3 lines of code

**Total changes:** About 30 lines of implementation code (the file already has ~50 lines with docstrings and structure)

---

## Tests to Run

### 1. Module 5 unit tests (locked, given)
**Command:** `uv run pytest tests/test_module5.py -v`

**What it tests:**
- 11 test functions covering all four functions
- Signature correctness with known inputs
- Valid tokens accepted, invalid tokens rejected
- Changed character detection
- Wrong key detection
- Malformed token handling
- Expiry boundary behavior
- First click records, second click blocked
- Non-waiting claims unchanged

**Expected result:** All 11 tests pass

---

### 2. Full test suite (no regressions)
**Command:** `uv run pytest`

**What it tests:**
- All 43 existing tests from Modules 1-4
- Ensures links.py changes don't break anything

**Expected result:** 54 tests pass (43 existing + 11 new)

---

### 3. Manual approval flow test
**Commands:**
```bash
# Check if RC-10 claim is waiting (filed in Module 4 done checks)
uv run approvals.py list

# If no claim is waiting, file RC-10 as E013:
uv run ask.py --receipt receipts/RC-10.png --as E013
uv run ask.py "Yes, file it" --as E013

# Then list again to get the approve link
uv run approvals.py list

# Copy the Approve link from output and decide:
uv run approvals.py decide "<approve-link-here>"

# Try again to verify "already recorded":
uv run approvals.py decide "<same-approve-link>"
```

**Expected results:**
- `list` shows RC-10 waiting with Approve and Reject links (or shows the claim already decided if tested earlier)
- First `decide` prints "Decision recorded: approved"
- Second `decide` prints "Decision already recorded"

---

### 4. Quality verification
**Command:** `uv run check.py`

**What it tests:**
- 8 setup checks: .env exists, routes work, Gemini API, LangSmith, handbook index, database, MCP server, tools

**Expected result:** All 8 checks pass

---

## What This Module Will NOT Do

1. **No changes to approvals.py** - Already complete and handles key management, transaction control, logging
2. **No changes to approval_pages.py** - Already complete with /manager and /approve routes
3. **No changes to test files** - tests/test_module5.py is locked, we won't add extra tests
4. **No web UI testing** - Terminal commands (`approvals.py list` and `decide`) provide full verification without opening a browser
5. **No key generation** - approvals.py creates data/approval.key automatically on first use
6. **No logging in links.py** - All logging happens in approvals.py which calls these functions
7. **No database schema changes** - approval_requests table already exists (created by approvals.py)
8. **No new dependencies** - hmac, hashlib, re, sqlite3 are all Python standard library

---

## Order of Implementation

This is a simple module with one file and clear dependencies between functions:

1. **First: `sign()`** - Foundation for everything else; can test immediately with known inputs
2. **Second: `make_token()`** - Calls `sign()`, very simple
3. **Third: `check_token()`** - Most complex; validates, verifies signature, checks expiry
4. **Fourth: `record_decision()`** - Independent of the other three; pure database operation

After implementing all four, run all tests in order:
1. Unit tests (tests/test_module5.py)
2. Full suite (all modules)
3. Manual terminal tests (list and decide)
4. Quality checks (check.py)

---

## Summary

This is a focused module: **four functions in one file, about 30 lines of code.** The given files provide all the infrastructure (key management, database, web pages, testing commands). We just fill in the cryptographic signature logic and the atomic database update.

The implementation is straightforward Python using standard library modules. The complexity is in getting the details right: constant-time comparison, exact token format, proper validation, and the atomic UPDATE pattern.
