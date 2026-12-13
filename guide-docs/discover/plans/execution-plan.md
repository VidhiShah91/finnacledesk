# Execution Plan: Module 4 — Claim Decision Logic

## Files to Change

### `claim_rules.py` (modify)
Replace the `NotImplementedError` stub in `decide_claim()` with the implementation of the three rules. The function will:
1. Parse the expense_date string to a date object
2. Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for fast duplicate lookup
3. Check FIN-001 (meal limit), building the first check dict
4. Check FIN-003 (deadline), building the second check dict
5. Check FIN-008 (duplicate), building the third check dict
6. Determine the decision ("approved", "refused", or "manager_review") and decided_by based on which checks passed
7. Return the result dict with decision, decided_by, and the list of three checks

The vendor normalization will be a small helper function (or inline expression) that converts to uppercase, strips leading/trailing spaces, and collapses multiple spaces to one.

## Tests to Run

### Existing tests (must all pass)
- `uv run pytest tests/test_module4.py` — the eleven locked tests for this module
- `uv run pytest` — all tests including earlier modules (regression check)

### Manual end-to-end test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` (upload and read the receipt)
- `uv run ask.py "Yes, file it" --as E012` (confirm and file)
- Expected result: "Approved automatically (AUTO-001)"

This tests the full flow from receipt photo through AI reading, employee confirmation, and the new decision logic.

### Code quality check
- `uv run check.py` — linting, type checks, and any project-specific validations

## What We Will Not Do

- **Not changing the given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` are given and work correctly. We will not modify them.

- **Not adding new features:** The scope is exactly the three rules described in the docstring. We will not add:
  - Validation for negative amounts or empty vendor names (the caller handles this)
  - Support for expense types other than meals (not in this module's scope)
  - Logging or auditing beyond the checks list (the checks list is the audit trail)
  - Configuration for the normalization rules (the task specifies the normalization: uppercase and collapse spaces)

- **Not creating new test files:** The locked tests cover the requirements completely. If we wanted to add tests (like edge cases for vendor normalization), we would create `tests/test_module4_extra.py`, but the current eleven tests are sufficient.

- **Not refactoring existing code:** The existing code in `claim_decision.py` works and is not part of this module's scope. We will not change how it loads rules, formats currency, or adds the desk's additional guardrails (AUTO-001).

## Order of Work

1. Write the helper for vendor normalization (or use inline string operations)
2. Implement the three rule checks in order: FIN-001, FIN-003, FIN-008
3. Implement the decision logic (approved/refused/manager_review based on the checks)
4. Run `uv run pytest tests/test_module4.py` and fix any failures
5. Run `uv run pytest` to confirm no regressions
6. Run the manual end-to-end test with RC-14
7. Run `uv run check.py` and fix any linting or type issues
8. Present the results with real output from each test run

This is one unit of work with clear success criteria.
