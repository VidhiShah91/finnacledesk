# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini fails, should we retry on **all** exceptions, or only specific ones (like network errors, 503 overloaded, rate limits)?

**Options:**
- A. Retry on all exceptions (simplest approach, matches the test's `RuntimeError`)
- B. Retry only on specific error types (429 rate limit, 503 overloaded, network timeouts)
- C. Retry on exceptions but not on authentication errors (401, 403)
- D. Other (please describe)

**Recommended:** A - The test uses a generic `RuntimeError`, and for a learning module, retrying all errors is simpler and safer. If the API key is wrong, we'll fail after 3 attempts anyway.

[Answer]: A - The test uses a generic `RuntimeError`, and for a learning module, retrying all errors is simpler and safer. If the API key is wrong, we'll fail after 3 attempts anyway.

---

## Question 2: What counts as "duration" when retries happen?
If the first call fails at 0.5s, we wait 1s, then the second call takes 0.6s and succeeds, what duration do we report?

**Options:**
- A. Total elapsed time including wait periods (0.5s + 1s wait + 0.6s = 2.1s)
- B. Sum of only the actual API call times (0.5s + 0.6s = 1.1s)
- C. Only the final successful call time (0.6s)
- D. Other (please describe)

**Recommended:** A - Total elapsed time gives an honest picture of how long the user waited. The desk needs to know real latency, including retries.

[Answer]: A - Total elapsed time gives an honest picture of how long the user waited. The desk needs to know real latency, including retries.

---

## Question 3: Empty response text handling
If Gemini returns a response object but `response.text` is empty or missing, what should we return?

**Options:**
- A. Return `reply: ""` (empty string)
- B. Raise `GeminiAPIError` because we got no usable answer
- C. Return a fallback message like "No response received"
- D. Other (please describe)

**Recommended:** A - The docstring says `reply: the answer's text ("" if there is none)`, so an empty string is the documented behavior.

[Answer]: A - The docstring says `reply: the answer's text ("" if there is none)`, so an empty string is the documented behavior.

---

## Question 4: Timing measurement precision
How should we measure the duration?

**Options:**
- A. Use `time.time()` before and after the entire call (including retries)
- B. Use `time.perf_counter()` for more accurate timing
- C. Let tenacity track it (if it provides timing)
- D. Other (please describe)

**Recommended:** A - `time.time()` is simple, well-understood, and sufficient for measuring API call latency. `perf_counter()` adds complexity without meaningful benefit here.

[Answer]: A - `time.time()` is simple, well-understood, and sufficient for measuring API call latency. `perf_counter()` adds complexity without meaningful benefit here.


---

## Question 5: GeminiAPIError message content
When all 3 retries fail, what message should `GeminiAPIError` contain?

**Options:**
- A. Generic: "Gemini API failed after 3 attempts"
- B. Include the last exception's message: f"Gemini API failed after 3 attempts: {last_error}"
- C. Just "API unavailable"
- D. Other (please describe)

**Recommended:** A - The handler shows a friendly message to the user anyway. A simple, consistent error message is easier to test and log. Including the actual error could leak internal details.

[Answer]: A - The handler shows a friendly message to the user anyway. A simple, consistent error message is easier to test and log. Including the actual error could leak internal details.


---

## Question 6: Token count safety
If `usage_metadata` is missing or incomplete on the response, what should we do?

**Options:**
- A. Raise an exception—token counts are critical for LangSmith cost tracking
- B. Return zeros for missing counts
- C. Return None for missing counts
- D. Other (please describe)

**Recommended:** A - The requirement says "never estimate or invent them." If we don't get real counts, something is wrong with the API response. Failing loudly is better than silently logging wrong costs.

[Answer]: A - The requirement says "never estimate or invent them." If we don't get real counts, something is wrong with the API response. Failing loudly is better than silently logging wrong costs.

---

## Assumptions

Based on the given files and rules, I'm assuming:

1. **The tenacity decorator goes on a helper function**, not directly on `call_gemini()`, because `call_gemini()` needs to track total duration including retries and return the dict. I'll define an inner function or separate function that does the actual API call, decorate that with `@retry(...)`, and call it from `call_gemini()`.

2. **We're using the synchronous Gemini client** (`genai.Client`), not an async version, because all the given code (`handler.py`, `ask.py`) is synchronous.

3. **The `@traceable` decorator stays exactly where it is**, above `call_gemini()`, and I won't add any other decorators to that function.

4. **Environment variables are already loaded** by the `load_dotenv()` call at module level, so I just use `os.getenv("GEMINI_API_KEY")` without calling `load_dotenv()` again.

5. **The tests define the contract**: if the tests pass, the implementation is correct. I won't add behavior beyond what the tests verify.

Please answer each question by writing your choice (A, B, C, or D) on the `[Answer]:` line.
