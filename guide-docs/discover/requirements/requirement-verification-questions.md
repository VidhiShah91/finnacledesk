# Requirements Verification Questions — Module 4

## Questions

### 1. What should happen when a claim fails multiple rules?
The docstring says a duplicate is refused with FIN-008, and a late claim is refused with FIN-003. But what if a claim is both a duplicate *and* late? The tests show that FIN-008 wins (test_a_duplicate_wins_over_the_deadline), and the docstring says the rules run "in order", but should we stop at the first failure, or check all three and report the first one that fails?

**Options:**
- A. Stop at the first failed rule and report only that one (recommended)
- B. Check all three rules and report the first failure
- C. Check all three rules and report all failures
- D. Other (please describe)

**Recommendation:** A — the docstring's phrase "in order" and the test that expects FIN-008 to win over the deadline suggest we stop at the first refusal. This is simpler and faster.

**[Answer]:** A. Stop at the first failed rule and report only that one

---

### 2. How should we normalize vendor names for duplicate checking?
The task says to compare vendors "without regard to capitals or extra spaces." Should "Cafe  Aroma" match "CAFE AROMA"? What about leading/trailing spaces, or punctuation like "Café Aroma" vs "Cafe Aroma"?

**Options:**
- A. Convert to uppercase and collapse multiple spaces to one, strip leading/trailing spaces (recommended)
- B. Convert to lowercase and collapse spaces
- C. Also remove punctuation and accents
- D. Other (please describe)

**Recommendation:** A — the test shows "Cafe  Aroma " (extra internal and trailing space) matching "CAFE AROMA". Uppercase is conventional for normalization, and collapsing spaces is what the task describes. Removing punctuation would catch more duplicates but might create false positives, and the task doesn't mention it.

**[Answer]:** A. Convert to uppercase and collapse multiple spaces to one, strip leading/trailing spaces 

---

### 3. If the expense_date string is malformed or the grade is not in the meal_limit dictionary, what should decide_claim do?
The function receives expense_date as a string "YYYY-MM-DD" and must compare it as a date. If the string is invalid, should we raise an exception, treat it as failing FIN-003, or send it to manager review?

**Options:**
- A. Raise an exception (let the caller handle it) (recommended)
- B. Treat an invalid date as automatically failing FIN-003 (refused)
- C. Treat an invalid date as uncertain, send to manager review
- D. Other (please describe)

**Recommendation:** A — the function signature says expense_date is a string, and Python's `date.fromisoformat()` will raise `ValueError` if it's malformed. The tests all pass valid dates, so letting the exception propagate is cleaner than inventing behavior for a case that shouldn't happen. For a grade not in the dictionary, the docstring explicitly says "anything not clearly fine goes to manager_review", so that's already clear.

**[Answer]:**  A — the function signature says expense_date is a string, and Python's `date.fromisoformat()` will raise `ValueError` if it's malformed. The tests all pass valid dates, so letting the exception propagate is cleaner than inventing behavior for a case that shouldn't happen. For a grade not in the dictionary, the docstring explicitly says "anything not clearly fine goes to manager_review", so that's already clear.

---

### 4. Should the "checked" field in each check be a human-readable sentence or structured data?
Each check must include "what was compared", but the format is not specified. Should it be a sentence like "₹2600 against limit ₹2500 for grade 3", or structured like "amount=2600, limit=2500, grade=3"?

**Options:**
- A. Human-readable sentence (recommended)
- B. Structured data
- C. Both (sentence with structured data embedded)
- D. Other (please describe)

**Recommendation:** A — the test `test_each_check_says_what_was_compared` only checks that `check["checked"]` is truthy (not empty), and the existing code in `claim_decision.py` writes sentences like "₹1,200 against the limit of ₹2,000". A sentence is easier for a person reviewing the decision to understand.

**[Answer]:** A — the test `test_each_check_says_what_was_compared` only checks that `check["checked"]` is truthy (not empty), and the existing code in `claim_decision.py` writes sentences like "₹1,200 against the limit of ₹2,000". A sentence is easier for a person reviewing the decision to understand.

---

### 5. Should the checks list always contain exactly three items (FIN-001, FIN-003, FIN-008), or only the checks we actually performed before stopping?
If we stop at the first failed rule, do we still record all three checks in the list, or only the ones we ran?

**Options:**
- A. Always three checks, one for each rule, with passed True or False for each (recommended)
- B. Only the checks we ran before stopping (1 to 3 checks)
- C. Other (please describe)

**Recommendation:** A — the test `test_a_claim_that_passes_all_three_rules_is_approved` asserts `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`, which means exactly three checks in that order. Even if we stop early, we should report all three so the caller can see the full picture.

**[Answer]:** A. Always three checks, one for each rule, with passed True or False for each

---

### 6. When a claim goes to manager_review because it's over the limit, should decided_by be "" or "FIN-001"?
The docstring says `decided_by` is "FIN-008" for a duplicate or "FIN-003" for a late claim, and "AUTO-001" if approved. For manager_review (over the limit, or unknown grade), it says `decided_by` is "". Should we report which rule sent it to review, or leave it blank?

**Options:**
- A. Leave decided_by as "" for manager_review (recommended)
- B. Set decided_by to the rule that caused manager_review (e.g., "FIN-001")
- C. Other (please describe)

**Recommendation:** A — the docstring explicitly says "otherwise 'manager_review' with decided_by ''". The test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` confirms `decided_by` is "". This makes sense because manager_review means "we're not sure", not "this rule refused it".

**[Answer]:** A. - Leave decided_by as "" for manager_review

---

## Assumptions

1. **The expense_date string is always in ISO format "YYYY-MM-DD"** — the tests and the existing code all use this format, and Python's `date.fromisoformat()` expects it.

2. **The rules dict always has the keys "meal_limit" and "max_age_days"** — the function signature shows these as required, and the tests always provide them. We will not add error handling for a missing key.

3. **The "meal_limit" sub-dict maps grade strings to floats** — the rule card CSV and tests show grades as "1", "2", "3", and limits as numbers. An empty grade string means unknown.

4. **Each claim in earlier_claims has at least "vendor" and "expense_date" keys** — the docstring says so, and the duplicate check depends on it.

5. **The age of a claim is calculated as (today - expense_date).days** — "30 days passes, 31 fails" means we count the number of days between the dates. A claim from today (0 days old) passes, a claim from 30 days ago passes, a claim from 31 days ago fails.

6. **The function does not validate the amount or vendor** — the docstring doesn't mention rules for these (e.g., negative amounts, empty vendor), so we assume the caller has already validated them.

7. **The order of checks in the list is always FIN-001, FIN-003, FIN-008** — this is the order the docstring lists them, and the test confirms it.

8. **A claim that passes all three rules is approved with decided_by "AUTO-001"** — the docstring and tests confirm this. "AUTO-001" means the system approved it automatically, without a person.
