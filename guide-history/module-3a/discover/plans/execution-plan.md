# Execution Plan: Module 3a

## Files to Add or Change

**1. `finnacle_mcp_server/server.py`** (modify)
- Add an empty Pydantic input model (no fields) for the new tool
- Add the `@mcp.tool()` function `get_my_expense_claims`
- Read the asker from `ctx.request_context.meta` using `getattr()`
- Raise an error if no asker is present
- Read `data/expense_claims.csv` using Python's `csv.DictReader`
- Filter claims where `employee_id` matches the asker
- Sort filtered claims by `expense_date` in descending order (newest first)
- Convert numeric fields (amount) from strings to numbers
- Return the claims as a JSON string

This is the only application file that changes. All other files (`mcp_runtime.py`, `tests/test_module3a.py`, data files) remain unchanged as specified.

## Tests to Write

No new test files. The locked tests in `tests/test_module3a.py` already cover all requirements:
- Tool exists and is listed
- Tool takes no inputs (schema has no properties)
- Returns only the asker's claims
- Sorts newest first
- Has all required fields
- Rejects calls with no asker
- Handles unknown employees

## What Will Be Tested

**Unit of work 1: Add the tool to server.py**
- Run `uv run pytest tests/test_module3a.py` — all tests pass
- Run `uv run tools_check.py --as E017` — lists EXP-0033 only
- Run `uv run tools_check.py --as E012` — lists EXP-0031 and EXP-0027
- Run `uv run check.py` — all checks pass (lint, format)

## What Will Not Be Done

- Not modifying `mcp_runtime.py`, `handler.py`, or the chat UI (this module adds the tool only; module 3b will connect it to the agent)
- Not adding caching or optimization (read CSV fresh each call, as decided in requirements)
- Not validating employees against `employees.csv` (return empty list for unknown IDs)
- Not adding new test files (the locked tests are complete)
- Not changing date formats or amount precision (use CSV data as-is, except converting amount strings to numbers for JSON)
