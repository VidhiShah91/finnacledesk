# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill in `call_gemini()` function body
**What changes:** Replace the `raise NotImplementedError(...)` line with the full implementation.

**Why:** This is the only deliverable for Module 1. The function signature, imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` decorator are already in place.

**Implementation approach:**
- Create an inner helper function `_make_api_call()` that creates the Gemini client and calls `generate_content`
- Decorate the helper with tenacity's `@retry` to handle the retry logic
- In `call_gemini()`, record the start time, call the helper, record the end time, extract the response data, and return the dict

## Tests to Write
No new test files needed. The existing `tests/test_module1.py` has 7 tests (6 run automatically, 1 live test skipped). These tests are locked and define the contract.

## Tests to Run
1. **Unit tests:** `uv run pytest tests/test_module1.py` - should pass 6 tests, skip 1 live test
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - should print a reply with token counts
3. **Integration check:** `uv run check.py` - should show PASS on all 7 checks

## What We Will NOT Do
- Change any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`)
- Add logging or print statements that expose the API key
- Modify the `@traceable` decorator
- Change the function signature of `call_gemini()`
- Add extra features beyond what the requirements specify
- Create additional retry logic outside of tenacity's decorator

## Order of Work
1. Implement `call_gemini()` in `gemini_client.py`
2. Run unit tests to verify correctness
3. Run CLI test to verify real Gemini integration
4. Run full integration check
5. Fix any failures and re-test
