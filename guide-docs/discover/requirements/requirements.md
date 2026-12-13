# Requirements: Module 3a — get_my_expense_claims tool

## Goal

Add a tool to the MCP server that returns an employee's own expense claims. The tool enforces privacy: an employee sees only their claims, never another employee's, regardless of how the AI model phrases the request.

## Functional Requirements

**FR1: Return only the asker's claims**
The tool filters `data/expense_claims.csv` to return only rows where `employee_id` matches the asker. The asker's ID comes from `ctx.request_context.meta.asker_id`, set by the desk's runtime, never from the tool's arguments.

*Test:* Call the tool as E017 and verify it returns only EXP-0033. Call as E012 and verify it returns only EXP-0031 and EXP-0027.

**FR2: Sort claims newest first by expense date**
Claims are sorted by `expense_date` in descending order (most recent expense first).

*Test:* Call the tool as E012 and verify the result is `["EXP-0031", "EXP-0027"]` in that order (2026-12-02 before 2026-11-20).

**FR3: Return complete claim data as JSON**
Each claim includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, and `submitted_on`. Dates remain in YYYY-MM-DD format. Amounts are returned as numbers (not strings).

*Test:* Check that the claim returned for E017 includes all eight fields and that `expense_date` is the string "2026-12-07".

**FR4: Accept no inputs**
The tool's Pydantic input model accepts no fields. This prevents the AI model from specifying an employee ID in the tool's arguments.

*Test:* Call `session.list_tools()` and verify the tool's `inputSchema` has no properties.

**FR5: Reject calls with no asker**
If `ctx.request_context.meta` has no `asker_id`, the tool raises an error that includes the word "asker" so the problem is clear.

*Test:* Call the tool with no meta and verify it returns `isError: true` with a message mentioning "asker".

**FR6: Handle unknown employees gracefully**
If the asker_id doesn't appear in any claim, return an empty list. The tool does not validate against `employees.csv`.

*Test:* Call the tool as E999 and verify it returns `[]`.

## Guardrails (what must never happen)

**G1: Never expose another employee's data**
The tool filters by `employee_id` before returning any data. Even if the AI model is tricked into asking for "all claims" or "John's claims," the tool returns only the asker's claims because the asker_id is read from the request's meta, not from the model's arguments.

*Enforcement:* The Pydantic input model has no fields. The asker_id comes from `getattr(ctx.request_context.meta, "asker_id", None)`, which the model cannot see or change.

**G2: Never break the MCP protocol with print statements**
The MCP server communicates over standard output. Any print to stdout breaks the JSON protocol and kills the connection. All logging goes to standard error only.

*Enforcement:* Use `logger.info()` instead of `print()`. The logger is already configured to write to stderr.

**G3: Never fail silently on missing data**
If `data/expense_claims.csv` doesn't exist, the tool raises an error immediately. A missing file is a deployment problem, not a "no claims" situation.

*Enforcement:* Open the file without a try/except for FileNotFoundError. Let the error propagate as a tool failure.

## How Each Requirement Will Be Tested

- **FR1, FR2, FR3, FR6:** `pytest tests/test_module3a.py` runs automated assertions.
- **FR4:** The test `test_the_tool_takes_no_inputs` checks the tool's schema.
- **FR5:** The test `test_a_call_with_no_asker_is_refused` calls the tool with no meta.
- **G1:** The locked tests ensure no cross-employee data leaks. The manual check `uv run tools_check.py --as E017` confirms only EXP-0033 is returned.
- **G2:** If the tool prints to stdout, the MCP connection fails and all tests fail immediately.
- **G3:** Not explicitly tested (the CSV exists in this project), but the code will not catch FileNotFoundError.
- **check.py:** Runs the project's lint and format checks to ensure code quality.
