# Requirements: Module 4 — Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim based on three business rules applied in pure Python. This function makes the final decision after the AI has read the receipt: code that checks facts cannot be fooled by text on a receipt telling it to "pre-approve" or "pay now".

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively (from the rule card). A claim exactly at the limit passes; one rupee over fails. If the grade is unknown or not in the rule card, the check fails (not clearly fine).

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Record the amount, limit, and grade in the check's "checked" field. Pass if amount ≤ limit and grade is known.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most 30 days old (today minus expense_date ≤ 30 days). A 30-day-old claim passes; a 31-day-old claim fails. Dates are compared as `datetime.date` objects, never as text, so the calculation is accurate across month and year boundaries.

**Test:** Parse `claim["expense_date"]` with `date.fromisoformat()`, compute `(today - expense_date).days`, and compare it to `rules["max_age_days"]` (which is 30). Record the age and limit in the check's "checked" field. Pass if age ≤ 30 days.

### FR3: Check for duplicates (FIN-008)
The claim is a duplicate if the employee has an earlier claim with the same vendor and expense date. Vendor names match ignoring capitals and extra spaces: "Cafe  Aroma " equals "CAFE AROMA". Build a set of (normalized_vendor, date) pairs from `earlier_claims` once, so each duplicate check is a single set lookup, not a loop.

**Test:** Normalize the vendor by converting to uppercase, stripping leading/trailing spaces, and collapsing runs of spaces to one space. Build the set from earlier_claims, then check if `(normalized_vendor, expense_date)` is in the set. Record the vendor, date, and whether a duplicate was found in the check's "checked" field.

### FR4: Decide the outcome based on the three rules
Apply the rules in order: FIN-001, FIN-003, FIN-008. Stop at the first refusal (a failed check that blocks approval) and return that decision. If all three pass, return "approved" with decided_by "AUTO-001". If a check fails but doesn't refuse (like being over the meal limit), return "manager_review" with decided_by "".

**Test:** 
- Duplicate → "refused", decided_by "FIN-008"
- Late (over 30 days) and not a duplicate → "refused", decided_by "FIN-003"
- Over the meal limit or unknown grade, and not refused by another rule → "manager_review", decided_by ""
- All three checks pass → "approved", decided_by "AUTO-001"

The result always includes all three checks in order (FIN-001, FIN-003, FIN-008), each with rule_id, name, checked (a human-readable sentence), and passed (True/False).

## Guardrails

**G1: No side effects in decide_claim().**  
The function is pure: it takes all inputs as arguments and returns a result. It does not call an AI, read files, query a database, or check the system clock. This makes it fast, easy to test, and impossible for external input (like text on a receipt) to influence its logic.

**How enforced:** The function signature shows all inputs as parameters. The code uses only the arguments and Python's standard library for date parsing and string operations. The locked tests confirm this by calling the function with only arguments, no setup.

**G2: Anything not clearly approved goes to a person.**  
Only a claim that passes all three rules with known values (a grade in the rule card, a valid date, a known vendor format) is approved automatically. Everything else either goes to "refused" (duplicate or late) or "manager_review" (over the limit, unknown grade). The system never guesses or assumes; uncertain means human review.

**How enforced:** The logic checks for a known grade before approving. If the grade is not in `meal_limit`, the check fails and the decision is "manager_review". If a claim is over the limit, same result. Only when all three checks have `passed: True` does the function return "approved".

**G3: Duplicates and late claims are always refused, never sent to review.**  
If the duplicate check (FIN-008) fails, the claim is refused with decided_by "FIN-008". If the deadline check (FIN-003) fails (and it's not a duplicate), the claim is refused with decided_by "FIN-003". A refusal from these rules is final; it does not go to a manager for a second opinion.

**How enforced:** The logic checks FIN-008 first, then FIN-003. If either fails, the function returns `{"decision": "refused", "decided_by": "FIN-00X", ...}` immediately (conceptually; in practice we still build all three checks for the report). The tests confirm this: `test_thirty_one_days_old_is_refused_by_fin_003` and `test_a_duplicate_is_refused_by_fin_008`.

**G4: The order of rules is fixed and enforced by tests.**  
The checks list is always `[FIN-001, FIN-003, FIN-008]` in that order. If a claim fails multiple rules (like a duplicate that is also late), FIN-008 wins because it comes last in the checking order and is checked after the others. This consistency makes the decision predictable and auditable.

**How enforced:** The code builds the checks list in the order FIN-001, FIN-003, FIN-008. The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts the order. The test `test_a_duplicate_wins_over_the_deadline` confirms that FIN-008 takes precedence.

## How Each Requirement Will Be Tested

- **FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR3 (duplicates):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`
- **FR4 (decision):** `test_a_claim_that_passes_all_three_rules_is_approved`, and all of the above
- **All checks recorded:** `test_each_check_says_what_was_compared` (confirms every check has a non-empty "checked" field)
- **End-to-end test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)".
- **Regressions:** `uv run pytest` passes all tests from earlier modules.
- **Code quality:** `uv run check.py` passes all linting and type checks.
