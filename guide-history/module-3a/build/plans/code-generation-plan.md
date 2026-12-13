# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput` with no fields, following the pattern of `SearchHandbookInput`.

- [x] **Step 2:** Add the `@mcp.tool()` decorator and function signature for `get_my_expense_claims` with `ctx: Context` as the only parameter.

- [x] **Step 3:** Write the docstring for the tool, describing what it returns (a JSON list of expense claims), each field and its format (dates as YYYY-MM-DD, amounts in rupees as numbers), and that it takes no input.

- [x] **Step 4:** Inside the function, read the asker_id using `getattr(ctx.request_context.meta, "asker_id", None)`.

- [x] **Step 5:** If asker_id is None, raise an error with a message that includes the word "asker" (e.g., "No asker_id provided").

- [x] **Step 6:** Log the tool call with `logger.info()` to stderr, including the asker_id.

- [x] **Step 7:** Build the path to `data/expense_claims.csv` relative to the server file's location (using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`).

- [x] **Step 8:** Open and read the CSV file using `csv.DictReader`, letting FileNotFoundError propagate if the file is missing.

- [x] **Step 9:** Filter the claims to keep only rows where `row["employee_id"] == asker_id`.

- [x] **Step 10:** Convert the amount field from string to int for each claim (e.g., `claim["amount"] = int(claim["amount"])`).

- [x] **Step 11:** Sort the filtered claims by `expense_date` in descending order (newest first) using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`.

- [x] **Step 12:** Return the sorted claims as a JSON string using `json.dumps(claims, ensure_ascii=False)`.

- [x] **Step 13:** Add the necessary import at the top of the file: `import csv` and `from pathlib import Path`.

## Notes

- Follow the exact pattern of `search_handbook`: same decorator style, same use of `ctx`, same JSON return format.
- Use `getattr()` on `ctx.request_context.meta` because it's an object, not a dictionary.
- The Pydantic model ensures the tool schema has no input properties.
- All logging goes to `logger.info()` (stderr), never `print()` (stdout).
