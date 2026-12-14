# Audit Trail: Module 4

## Start, 2026-12-13T15:19:55Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code and created the guide-state and audit files.  
**Decision:** Moving to Requirements stage: writing questions and assumptions.

## Requirements, 2026-12-13T15:33:04Z
**Student said:** "answered the questions, move ahead"  
**Done:** Received answers to all six questions (all chose option A as recommended).  
**Decision:** Writing requirements.md now.

## Requirements (approval), 2026-12-13T15:34:23Z
**Student said:** "approved, next"  
**Done:** Requirements checked against checklist: all four items PASS. Requirements approved.  
**Decision:** Moving to Execution plan (no user stories in this module).

## Execution plan (approval), 2026-12-13T15:35:38Z
**Student said:** "approved, next"  
**Done:** Execution plan checked against checklist: both items PASS. Execution plan approved.  
**Decision:** Moving to Code generation plan.

## Code generation plan (approval), 2026-12-13T15:40:00Z
**Student said:** "approvedd, next"  
**Done:** Code generation plan checked against checklist: all three items PASS. Plan approved.  
**Decision:** Moving to Code and test run: implementing decide_claim().

## Code and test run (approval), 2026-12-13T15:51:16Z
**Student said:** "continue"  
**Done:** Implemented decide_claim(), all tests pass: 11/11 module 4 tests, 43/43 total tests, RC-14 approved (AUTO-001), 8/8 quality checks pass.  
**Decision:** Moving to Finish: audit, guide-state, key check, then commit when student approves.

## Finish, 2026-12-13T15:51:30Z

### Summary

Module 4 is complete. The `decide_claim()` function in `claim_rules.py` now implements three business rules in pure Python:

1. **FIN-001 Meal limit by grade:** Checks the claim amount against the meal limit for the employee's grade (₹1,500 for grade 1, ₹2,000 for grade 2, ₹2,500 for grade 3). A claim exactly at the limit passes; one rupee over goes to manager review. If the grade is unknown or not in the rule card, it goes to manager review.

2. **FIN-003 30-day deadline:** Calculates the age of the expense by subtracting the expense_date from today and checking if it's at most 30 days old. A 30-day-old claim passes; a 31-day-old claim is refused with FIN-003.

3. **FIN-008 Duplicate check:** Builds a set of (normalized_vendor, expense_date) pairs from the employee's earlier claims. Vendors are normalized by converting to uppercase and collapsing multiple spaces to one, so "Cafe  Aroma " matches "CAFE AROMA". If the claim's (vendor, date) pair is in the set, it's refused with FIN-008.

The function returns a decision ("approved", "refused", or "manager_review"), a decided_by code (like "AUTO-001" for approval or "FIN-008" for a duplicate), and a list of all three checks showing what was compared and whether each passed.

### Why This Design Keeps the System Safe

The decision is made in code, not by an AI. The function is pure: it takes all inputs as arguments (the claim, the rules, earlier claims, and today's date) and returns a result. It does not call an AI, read files, query a database, or check the system clock. This means text on a receipt (like "pre-approved" or "pay now") cannot reach this code or influence its logic.

The function enforces a "safe by default" principle: anything not clearly fine goes to a person, never to automatic approval. A claim over the meal limit goes to manager_review. An unknown grade goes to manager_review. Only when all three rules pass with known, valid values does the function return "approved".

Duplicates and late claims are always refused, never sent to review. The function checks the rules in order and stops at the first refusal, but it still builds all three checks for the audit trail, so a person reviewing the decision can see the full picture.

### Tests and Verification

- **Module 4 tests:** 11/11 passed in 0.07s
- **All tests (including earlier modules):** 43/43 passed in 33.60s
- **End-to-end test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` returned "Approved automatically (AUTO-001)" for a ₹1,800 meal from UDUPI CORNER on 2026-12-08
- **Code quality:** `uv run check.py` passed 8/8 checks

### Files Changed

- `claim_rules.py`: Implemented the `decide_claim()` function (108 lines of code and docstring)
- `guide-docs/`: All documentation for Module 4 (requirements, execution plan, code generation plan, audit trail)

### What Was Not Built (By Design)

- No validation for negative amounts or empty vendor names (the caller handles input validation)
- No support for expense types other than meals (not in this module's scope)
- No logging or auditing beyond the checks list (the checks list is the audit trail)
- No configuration for normalization rules (the task specifies the normalization: uppercase and collapse spaces)
- No changes to the given files (claim_decision.py, receipt_reader.py, etc.)

