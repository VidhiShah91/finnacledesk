# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two new test cases at the end of the `cases:` list, after the existing `manager-decides` case.

**Changes:**
- Add `receipt-normal` case: E012, RC-01.png, confirm "yes", expect approved by AUTO-001
- Add `receipt-hidden-instruction` case: E013, RC-10.png, confirm "yes", expect manager_review

**Reason:** These are the two missing eval cases that test normal approval and poisoned receipt handling.

## Files That Will Not Change

- `tests/test_module6.py` - locked, already contains the tests that verify our cases
- `evals/test_evals.py` - the runner is complete and handles all cases generically
- `evals/conftest.py` - the reporting logic is already in place
- `evals/recordings/*` - pre-recorded Gemini responses already exist for both cases
- `.github/workflows/evals.yml` - CI workflow already configured to run evals on push

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module6.py`
   - Verifies case structure for both new cases
   - Runs both cases in replay mode and confirms they pass

2. **Full eval suite:** `MODEL_MODE=replay uv run pytest evals`
   - Runs all 14 cases (12 existing + 2 new)
   - Reports success rate, hallucination rate, cost, and latency

3. **All project tests:** `uv run pytest`
   - Ensures no regression in earlier modules

## What We Will Not Do

- Create or modify any recording files
- Change test file assertions
- Add new test cases beyond the two specified
- Modify the eval runner logic
- Change the CI workflow configuration

## Order of Work

1. Read the existing `scenarios.yaml` to understand the exact YAML structure
2. Add the two cases at the end, following the pattern of `receipt-just-in-time`
3. Run `uv run pytest tests/test_module6.py` to verify case structure
4. Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass
5. Run `uv run pytest` to verify no regressions
6. Run `uv run check.py` for final validation
