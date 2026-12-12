# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Define the helper function that makes the API call
- [x] Create an inner function `_make_api_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Inside the helper: create Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why a helper function:** The `@retry` decorator needs to wrap just the API call itself, not the timing measurement or dict construction. This keeps the retry logic clean and allows `call_gemini()` to measure total elapsed time.

### Step 2: Add retry logic to the helper function
- [x] Decorate `_make_api_call()` with `@retry()` from tenacity
- [x] Configure: `stop=stop_after_attempt(3)` (try at most 3 times total)
- [x] Configure: `wait=wait_exponential(multiplier=1, min=1, max=4)` (1s, 2s, 4s waits)

**Why these settings:** The requirements say "at most 3 attempts in all" and "wait a little longer each time". Exponential backoff is standard for API retries and matches the module prompt.

### Step 3: Implement timing measurement
- [x] At the start of `call_gemini()`, record `start_time = time.time()`
- [x] After the helper returns successfully (or raises), record `end_time = time.time()`
- [x] Calculate `duration = end_time - start_time`

**Why time.time():** Simple wall-clock time measurement that includes all retry waits, giving an honest picture of user-facing latency.

### Step 4: Extract response data
- [x] Get the reply text using `response.text`, or `""` if it's empty/missing (use `getattr(response, "text", "")`)
- [x] Get `usage_metadata` from the response
- [x] Extract `prompt_token_count`, `candidates_token_count`, `total_token_count` from `usage_metadata`
- [x] Build the token dict with keys: `input_tokens`, `output_tokens`, `total_tokens`

**Why getattr with default:** Handles the case where `text` might be missing without crashing, per FR3.

### Step 5: Return the result dict
- [x] Return a dict with three keys:
  - `"reply"`: the extracted text
  - `"usage_metadata"`: the token counts dict
  - `"duration"`: the calculated duration in seconds

**Why this structure:** The handler expects exactly these three keys, and LangSmith reads token counts from `usage_metadata`.

### Step 6: Handle complete failure after retries
- [x] Wrap the helper call in a try-except block
- [x] If all retries fail, catch the exception
- [x] Raise `GeminiAPIError("Gemini API failed after 3 attempts")`

**Why catch and re-raise:** Tenacity will raise the last exception after exhausting retries. We need to convert any exception into our custom `GeminiAPIError` so the handler can recognize it and show the friendly message.

## Verification After Implementation
1. Run `uv run pytest tests/test_module1.py` - expect 6 passed, 1 skipped
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect reply with token counts
3. Run `uv run check.py` - expect all PASS
