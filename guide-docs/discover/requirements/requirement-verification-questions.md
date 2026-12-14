# Requirement Verification Questions - Module 5

## Questions for the Student

Before writing the requirements, I need to clarify these points:

### 1. Token format validation strictness
When validating a token, should I accept any format for claim_id (e.g., EXP-99999, EXP-0001) or only validate that it matches the pattern `EXP-\d+`?

**Options:**
- A) Accept any claim_id that starts with "EXP-" followed by one or more digits
- B) Require exactly the format EXP-NNNN (four digits)
- C) **[Recommended]** Accept pattern from option A (the tests use EXP-0035, but the code should work for any EXP-\d+ pattern)
- D) Other (please describe)

**Reason:** The test file uses `EXP-0035` but doesn't specify if the format must be exactly four digits. Option C is most flexible and matches what the docstring says ("claim IDs look like EXP-0035").

**[Answer]:**  C - Accept pattern from option A (the tests use EXP-0035, but the code should work for any EXP-\d+ pattern)

---

### 2. Expiry time boundary behavior
When `now` equals `expires_at` exactly, should the token be considered expired?

**Options:**
- A) **[Recommended]** Yes - expired (the token is no longer valid at the exact moment it expires)
- B) No - still valid (only expired when now > expires_at)
- C) Other (please describe)

**Reason:** The test file explicitly checks this case: `assert check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`. When now equals the expiry time, it should return "expired".

**[Answer]:** A - Yes - expired (the token is no longer valid at the exact moment it expires)

---

### 3. Database error handling in record_decision
If the UPDATE statement in `record_decision()` fails for a reason other than "claim already decided" (e.g., database locked, constraint violation), should the function:

**Options:**
- A) **[Recommended]** Let the exception propagate (approvals.py will roll back the transaction)
- B) Return False (treat it as "not first")
- C) Return a third value to distinguish errors from "already decided"
- D) Other (please describe)

**Reason:** The function signature returns bool, so option C is not possible. The docstring says "approvals.py runs this inside its own transaction" and the given code in approvals.py has try/except that rolls back on any exception, so option A lets the existing error handling work.

**[Answer]:** A - Let the exception propagate (approvals.py will roll back the transaction)

---

### 4. Invalid signature format
If a token has the right structure (claim.decision.expiry.something) but the signature part contains non-hex characters or is not exactly 64 characters, should it be:

**Options:**
- A) **[Recommended]** Treated as "invalid" (wrong form or bad signature)
- B) Checked anyway (compare whatever is there)
- C) Other (please describe)

**Reason:** The docstring says "the signature is 64 hex characters" and test_a_badly_formed_token_is_refused checks various malformed inputs. We should validate the signature format before comparing it.

**[Answer]:** A - Treated as "invalid" (wrong form or bad signature)

---

### 5. Empty or whitespace-only token
Should `check_token()` handle empty strings or whitespace-only strings gracefully?

**Options:**
- A) **[Recommended]** Return ("invalid", "", "") - treat as malformed
- B) Raise an exception
- C) Other (please describe)

**Reason:** The test file has `check_token("", KEY, NOW)` in test_a_badly_formed_token_is_refused, expecting ("invalid", "", ""). Option A is correct.

**[Answer]:** A - Return ("invalid", "", "") - treat as malformed

---

### 6. Case sensitivity for decision
Should the decision be validated case-sensitively?

**Options:**
- A) **[Recommended]** Yes - only "approve" and "reject" (lowercase) are valid
- B) No - accept "Approve", "APPROVE", etc.
- C) Other (please describe)

**Reason:** The docstring specifies "the decision is approve or reject" (lowercase), and the given code in approvals.py uses `DECISIONS = {"approve": "approved", "reject": "rejected"}` with lowercase keys. Option A matches the specification.

**[Answer]:** A - Yes - only "approve" and "reject" (lowercase) are valid

---

## Assumptions I'm Making

Based on the given files and tests, here are my assumptions:

1. **HMAC encoding**: The payload string will be encoded to UTF-8 bytes before creating the HMAC signature.

2. **Signature format**: The signature will be lowercase hexadecimal (the test expects "c4cc7040..." not "C4CC7040...").

3. **Token parsing**: I'll split the token by "." and expect exactly 4 parts (claim_id, decision, expiry, signature).

4. **Claim ID pattern**: Format is `EXP-` followed by digits (e.g., EXP-0035, EXP-123).

5. **Expiry validation**: The expiry part must be a valid non-negative integer representing Unix timestamp.

6. **Database operation atomicity**: The UPDATE in record_decision() is atomic - its rowcount will be either 0 or 1, never more.

7. **No logging in links.py**: Since the given code puts all logging in approvals.py, I won't add any logging to links.py.

8. **Decision validation**: Only "approve" and "reject" are valid decision values (lowercase only).

Please review these questions and assumptions. I'll wait for your answers before writing the requirements document.
