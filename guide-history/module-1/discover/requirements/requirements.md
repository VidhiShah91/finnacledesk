# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can reliably ask Gemini questions and accurately track the token costs for each answer.

## Functional Requirements

### FR1: Call Gemini with the question and system instruction
The function must create a Gemini client using the API key from the environment variable `GEMINI_API_KEY`, then call `generate_content` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**How tested:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are all passed correctly.

### FR2: Return the response text
Extract the answer from `response.text` and return it in the dict as `reply`. If the text is empty or missing, return an empty string `""`.

**How tested:** `test_it_returns_the_answer` checks that the reply field contains the expected text.

### FR3: Return real token counts from the response
Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata`. Return them in the dict as `usage_metadata` with keys `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or invent these numbers—if they're missing, the function should fail rather than return fake data.

**How tested:** `test_it_returns_the_real_token_counts` checks that the returned counts exactly match the ones in the response's `usage_metadata` (12, 5, 17 in the test).

### FR4: Retry failed calls up to 3 attempts total
If a call to Gemini fails with any exception, automatically retry. Allow at most 3 attempts in total (not 3 retries after the first try). Wait a little longer between each attempt using exponential backoff: start at 1 second, double each time, with a maximum wait of 4 seconds (tenacity's `wait_exponential(multiplier=1, min=1, max=4)`).

**How tested:** 
- `test_a_failure_is_retried` verifies that after one failure, a second attempt succeeds.
- `test_it_gives_up_after_three_attempts` verifies that after 3 failures, the function raises `GeminiAPIError` and does not make a 4th attempt.

### FR5: Raise GeminiAPIError after 3 failed attempts
If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API failed after 3 attempts". The handler will catch this and show a friendly message to the user.

**How tested:** `test_it_gives_up_after_three_attempts` expects `GeminiAPIError` to be raised.

### FR6: Return total elapsed time
Measure and return the total time the function took, from start to finish, including all retry waits. Return it in seconds as `duration` in the result dict.

**How tested:** `test_it_reports_how_long_the_call_took` checks that `duration` is a number >= 0.

## Guardrails

### GR1: Never expose the API key
The key is read from the environment using `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client`. It must never be printed to stdout or stderr, written to any file, or included in log messages.

**How enforced:** 
- The code uses `os.getenv()` and passes the result directly to the client constructor.
- No print, logging, or file write statements include the key variable.
- At Finish stage, the key check (`git diff --cached --name-only | xargs grep -lsE "AIza..."`) must find nothing.

### GR2: Keep the @traceable decorator intact
The `@traceable(run_type="llm", ...)` line above `call_gemini()` must remain exactly as given. It tells LangSmith to track this call as an AI step and read token counts from the `usage_metadata` in the returned dict to calculate costs.

**How enforced:** No changes to the decorator line in the code.

### GR3: No changes to given files
Only `gemini_client.py` may be edited (specifically, only the body of `call_gemini()`). The files `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are given and must not be changed.

**How enforced:** Visual inspection during code review and at commit time.

## Success Criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. `uv run check.py` shows PASS on every line
