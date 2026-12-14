# Code Generation Plan: Module 4 — decide_claim()

## Steps

- [x] **Step 1:** Parse the expense_date string to a `datetime.date` object using `date.fromisoformat(claim["expense_date"])`. This converts the "YYYY-MM-DD" string to a date we can do math on.

- [x] **Step 2:** Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for fast duplicate lookup. Normalize each vendor by: stripping leading/trailing spaces, converting to uppercase, and collapsing runs of multiple spaces to one space (using `" ".join(vendor.split())`). Store the result in a variable like `earlier_set`.

- [x] **Step 3:** Implement FIN-001 meal limit check. Look up the limit for the claim's grade in `rules["meal_limit"].get(claim["grade"])`. If the grade is not found (returns `None`), or if the amount is over the limit, the check fails. Build the check dict with rule_id "FIN-001", name "Meal limit for grade", a "checked" sentence showing the amount, limit, and grade, and "passed" True or False.

- [x] **Step 4:** Implement FIN-003 deadline check. Calculate the age in days: `(today - expense_date).days`. Compare it to `rules["max_age_days"]`. If age > max_age_days, the check fails. Build the check dict with rule_id "FIN-003", name "Expense within 30 days", a "checked" sentence showing the age and limit, and "passed" True or False.

- [x] **Step 5:** Implement FIN-008 duplicate check. Normalize the claim's vendor the same way as in Step 2, then check if `(normalized_vendor, claim["expense_date"])` is in `earlier_set`. If it is, the check fails. Build the check dict with rule_id "FIN-008", name "No duplicate claim", a "checked" sentence showing the vendor, date, and whether a duplicate was found, and "passed" True or False.

- [x] **Step 6:** Determine the decision and decided_by. Check the three checks in reverse order (FIN-008, then FIN-003, then FIN-001) to find the first failure. If FIN-008 failed, return "refused" with decided_by "FIN-008". If FIN-003 failed (and FIN-008 passed), return "refused" with decided_by "FIN-003". If FIN-001 failed but FIN-003 and FIN-008 passed, return "manager_review" with decided_by "". If all three passed, return "approved" with decided_by "AUTO-001".

- [x] **Step 7:** Build and return the result dict: `{"decision": decision, "decided_by": decided_by, "checks": [check_001, check_003, check_008]}`. The checks list must be in the order FIN-001, FIN-003, FIN-008 regardless of which one failed.

- [x] **Step 8:** Remove the `raise NotImplementedError(...)` line from the original stub.


## Implementation Notes

**Why we check in reverse order for the decision:** The requirements say duplicates (FIN-008) take precedence over late claims (FIN-003), which take precedence over over-limit claims (FIN-001). By checking FIN-008 first when determining the decision, we ensure a duplicate that is also late is refused with FIN-008, not FIN-003.

**Why we always build all three checks:** Even if we stop at the first failure, the result must include all three checks so the caller (and the person reviewing the decision) can see the full picture. Each check shows what was compared and whether it passed.

**Why we use `" ".join(vendor.split())`:** This is a Python idiom that splits a string on any whitespace (including tabs and multiple spaces), then joins the pieces with single spaces. It strips leading/trailing spaces and collapses internal spaces in one expression. For example, `" Cafe  Aroma ".split()` gives `["Cafe", "Aroma"]`, and `" ".join(...)` gives `"Cafe Aroma"`.

**Why we let date.fromisoformat raise ValueError:** The requirements say to let invalid dates propagate as exceptions. The tests all pass valid dates, and the caller (claim_decision.py) is responsible for ensuring the data is clean before calling decide_claim().
