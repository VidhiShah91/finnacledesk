# Requirements Verification Questions: Module 3a

## Question 1: CSV reading approach
Should the tool read `data/expense_claims.csv` directly each time it's called, or should claims be loaded once at server startup?

**Options:**
A. Read the CSV file fresh on each tool call (simple, always current, matches how a real system would query a database)
B. Load claims into memory when the server starts (faster, but won't see file changes without restart)
C. Cache claims with a time-to-live mechanism
D. Other (please describe)

**Recommended:** A — Read fresh each time. This matches the pattern of querying a database and keeps the tool simple. The CSV is small and performance isn't a concern for this module.

**Reason:** Real expense systems query a database; reading the CSV each time simulates that pattern and keeps the code straightforward for learning.

[Answer]:  A — Read fresh each time. This matches the pattern of querying a database and keeps the tool simple. The CSV is small and performance isn't a concern for this module.

---

## Question 2: Error handling for missing data files
What should happen if `data/expense_claims.csv` doesn't exist when the tool is called?

**Options:**
A. Raise an error that tells the user the data file is missing
B. Return an empty list (treat it as "no claims exist")
C. Log the error and return an error message in the tool result
D. Other (please describe)

**Recommended:** A — Raise an error. A missing data file is a configuration problem that should be fixed, not silently ignored.

**Reason:** If the CSV is missing, something is wrong with the deployment. An error surfaces this immediately.

[Answer]: A — Raise an error. A missing data file is a configuration problem that should be fixed, not silently ignored.

---

## Question 3: Sorting "newest first"
The tests expect claims sorted newest first. Should this be by `submitted_on` date, or by `expense_date`?

**Options:**
A. Sort by `submitted_on` (when the employee filed the claim)
B. Sort by `expense_date` (when the expense actually happened)
C. Sort by `claim_id` (assuming higher IDs are newer)
D. Other (please describe)

**Recommended:** A — Sort by `submitted_on`. That's when the claim entered the system, which is what "newest claim" means in a help desk context.

**Reason:** From an employee's perspective, "my recent claims" means claims they recently submitted, not expenses that recently occurred.

[Answer]: Sort by `expense_date` (when the expense actually happened)

---

## Question 4: Date format in the CSV vs output
The CSV dates might be in different formats. Should the tool normalize all dates to YYYY-MM-DD in its output?

**Options:**
A. Yes, parse dates from the CSV and output them as YYYY-MM-DD strings
B. No, return dates exactly as they appear in the CSV
C. Parse dates to validate them, but keep the original format
D. Other (please describe)

**Recommended:** B — Return dates as they appear in the CSV. The test file shows dates are already in YYYY-MM-DD format, and transforming them adds complexity without benefit.

**Reason:** The CSV is controlled data for this project; we can rely on its format being correct.

[Answer]: B — Return dates as they appear in the CSV. The test file shows dates are already in YYYY-MM-DD format, and transforming them adds complexity without benefit.

---

## Question 5: Amount field handling
Should amounts be returned as numbers or strings? The description says "amounts in rupees" but doesn't specify the type.

**Options:**
A. Return amounts as numbers (integers or floats, matching the CSV)
B. Return amounts as strings (preserving any formatting from the CSV)
C. Return amounts as numbers but ensure they're always integers (no decimals for rupees)
D. Other (please describe)

**Recommended:** A — Return amounts as numbers, matching the CSV. JSON supports numbers, and the AI model can work with numeric values directly.

**Reason:** Amounts are numeric data; returning them as numbers is most useful for any logic the model might need.

[Answer]: A — Return amounts as numbers, matching the CSV. JSON supports numbers, and the AI model can work with numeric values directly.

---

## Question 6: Unknown employee handling
If the asker_id doesn't match any employee in `employees.csv`, should the tool check that file, or just return an empty list?

**Options:**
A. Check `employees.csv` and raise an error if the asker isn't a known employee
B. Just return an empty list (the asker might be valid but have no claims)
C. Log a warning but return an empty list
D. Other (please describe)

**Recommended:** B — Return an empty list. The test `test_an_unknown_employee_gets_no_claims` expects this. A valid employee with no claims and an invalid employee ID both get the same result: no claims to show.

**Reason:** The tool's job is returning claims, not validating employees. The desk's authentication layer handles who can ask questions.

[Answer]: B — Return an empty list. The test `test_an_unknown_employee_gets_no_claims` expects this. A valid employee with no claims and an invalid employee ID both get the same result: no claims to show.

---

## Assumptions

1. **CSV format is stable:** The CSV files have headers and use the exact column names shown in the test expectations.

2. **No concurrent modifications:** We don't need to handle the CSV being modified while we're reading it.

3. **All claims fit in memory:** The CSV is small enough to read entirely and filter in Python.

4. **UTF-8 encoding:** The CSV files are UTF-8 encoded (Python's default).

5. **No schema validation beyond Pydantic:** We won't validate that every claim has all required fields; we'll trust the CSV structure.

6. **Logger is already configured:** The server.py file already has `logger = logging.getLogger(__name__)`, so we can use it for logging without additional setup.
