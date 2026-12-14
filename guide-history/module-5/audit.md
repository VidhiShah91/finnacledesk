# Module 5 Audit Trail

## Start, 2026-12-14T10:03:39Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read module prompt, given files (links.py, approvals.py, approval_pages.py, tests), checklist, existing claims data. Created guide-docs/ structure for Module 5.

**Decision:** Starting Requirements stage - will write requirement verification questions next.

## Requirements, 2026-12-14T10:10:31Z
**Student said:** "answered , you can go ahead"

**Done:** Student answered all 6 verification questions (all confirmed recommended options A/C). Wrote requirements.md with 4 functional requirements (sign, make_token, check_token, record_decision) and 4 guardrails (tamper-proof links, timing attack resistance, race condition safety, expired link rejection).

**Decision:** Requirements complete. Ready for student approval before moving to Execution Plan.

## Execution Plan, 2026-12-14T10:11:45Z
**Student said:** "approved, continue"

**Done:** Wrote execution-plan.md specifying changes to links.py only (import statements, 4 function implementations, ~30 lines total). Listed 4 test stages (unit tests, full suite, manual terminal tests, quality checks). Specified implementation order and what will NOT be done.

**Decision:** Execution plan complete. Ready for student approval before moving to Code Generation Plan.

## Code Generation Plan, 2026-12-14T10:12:51Z
**Student said:** "approved, continue"

**Done:** Wrote code-generation-plan.md with 12 steps: add imports, implement 4 functions (sign, make_token, check_token with 3 phases, record_decision), run tests (unit, full suite, manual terminal, quality checks). Specified constant-time comparison, atomic UPDATE pattern, no commit in record_decision.

**Decision:** Code generation plan complete. Ready for student approval before writing code.

## Code and Test Run, 2026-12-14T10:23:47Z
**Student said:** "approved, continue"

**Done:** Implemented all four functions in links.py (~60 lines total). Ran all tests: Module 5 unit tests (9 passed in 0.08s), full suite (59 passed in 29.32s), manual terminal tests (list showed EXP-0037 waiting, approve link worked first time and correctly rejected second time), quality checks (9/9 passed). Wrote comprehensive test report in guide-docs/build/test-report.md.

**Decision:** Code and tests complete. All success criteria met. Ready for student to run done checks, then Finish stage.

## Finish, 2026-12-14T10:47:49Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."

**Done:** Updated audit.md with Finish entry and guide-state.md. Staging all files, running key check on staged files, preparing to commit.

**Decision:** Proceeding with staging, key check, and commit.
