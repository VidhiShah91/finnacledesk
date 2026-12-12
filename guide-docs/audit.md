# Audit Trail - Module 1: The Gemini Call

## Start, 2026-12-12T12:19:07Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how an application talks to an AI model, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`, which asks Gemini through `call_gemini()` in `gemini_client.py` and shows the reply with its token counts.

Everything works except the one piece that talks to Gemini: `call_gemini()` is empty. A real service desk must answer reliably and know what each answer costs, so the call has to retry when Gemini is busy and report the real token counts that Gemini charges for.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `gemini_client.py`: the imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` line above `call_gemini()`, which sends each call to LangSmith with its tokens and cost. Only the body of `call_gemini()` is yours.

- `handler.py`, `main.py`, `ask.py`, `check.py` and `ui/`: the desk, the chat page's server, the terminal command and the setup check. `handler.py` turns a `GeminiAPIError` into a friendly reply.

- `tests/test_module1.py`: the tests your work must pass. They use a fake Gemini, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`, as its docstring describes.

</task>

<rules>

- Call Gemini with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

- Read the token counts from the response's `usage_metadata` `prompt_token_count`, `candidates_token_count`, `total_token_count`). Never estimate or invent them: LangSmith's cost comes from these numbers.

- Try at most 3 times in all, waiting a little longer each time (tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`), then raise `GeminiAPIError` with a short message.

- The key stays in `.env`. Never print it, log it, or write it into any file.

- Keep the `@traceable` line and the library versions in `pyproject.toml` as they are. If you think a version is wrong, check PyPI rather than your memory.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module1.py` passes (the live test is skipped).

2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply, and its usage shows real token counts above zero.

3. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `call_gemini()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the G.U.I.D.E. workflow, all given files (`gemini_client.py`, `handler.py`, `ask.py`, `check.py`, `tests/test_module1.py`, `pyproject.toml`), and the module checklist. Created `guide-docs/` structure and state file.

**Decision:** Starting Requirements stage. Will prepare questions for the student.

## Requirements, 2026-12-12T12:54:25Z
**Student said:** "proceed"

**Done:** Wrote requirements document covering 6 functional requirements (call Gemini, return text, return real token counts, retry up to 3 times, raise error after failures, track duration) and 3 guardrails (never expose key, keep @traceable intact, no changes to given files).

**Decision:** Requirements approved. Moving to Execution Plan stage.

## Execution Plan, 2026-12-12T13:02:25Z
**Student said:** "proceed"

**Done:** Wrote execution plan specifying only `gemini_client.py` changes, tests to run (unit, CLI, integration check), and what we will not do (no changes to given files, no key exposure).

**Decision:** Execution plan approved. Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-12T13:06:08Z
**Student said:** "go ahead"

**Done:** Wrote code generation plan with 6 steps: define helper function, add retry logic with tenacity, implement timing, extract response data, return result dict, handle failures. Each step has checkboxes and explanations.

**Decision:** Code generation plan approved. Moving to Code and Test Run stage.

## Code and Test Run, 2026-12-12T13:23:25Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 1: the Gemini call"."

**Done:** Implemented `call_gemini()` with helper function, retry logic (tenacity: 3 attempts, exponential backoff), timing measurement, token extraction, and error handling. All tests passed: pytest (6 passed, 1 skipped), CLI test (reply with token counts: 44 input, 42 output, 86 total), check.py (7/7 PASS), and POST /api/chat endpoint test.

**Decision:** Code and test run complete. Moving to Finish stage.

## Finish, 2026-12-12T13:23:44Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 1: the Gemini call"."

**Done:** Updated guide-state.md (stage: Finish) and audit.md. Ready to stage files and check for keys.

**Decision:** Proceeding with git add, key check, and commit as requested.
