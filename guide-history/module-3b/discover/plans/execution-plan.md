# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex pattern `\b[A-Za-z]\d{3}\b` to find all staff IDs in the text (case-insensitive)
- Convert found IDs to uppercase and compare with the asker's ID (also uppercase)
- If any ID other than the asker's is found, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import `langgraph`, `TypedDict` for the state, and `END` for the graph
- Define a `State` TypedDict with: `conversation` (list), `ai_calls` (int), `reply` (str), `steps` (list), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `last_tool_calls` (list), `session` (ClientSession), `asker_id` (str)
- Write `model_step(state)`: get tools from `list_tools(session)`, call `call_model(state["conversation"], tools)`, append the model's content to conversation, increment `ai_calls`, update tokens, append an `ai_step()`, store `last_tool_calls`, and set `reply` if text is returned
- Write `tool_step(state)`: for each tool call in `last_tool_calls`, call `call_tool()`, append a `tool_step()` and the tool result to `tool_results`, then append `tool_reply()` to conversation
- Write `route_after_model(state)`: return `END` if `ai_calls >= MAX_AI_CALLS or not last_tool_calls`, else return `"tool_step"`
- Build a `StateGraph` with `model_step` and `tool_step` nodes, set `model_step` as the entry point, add a conditional edge from `model_step` via `route_after_model`, and an edge from `tool_step` back to `model_step`
- Compile the graph and invoke it with the initial state (conversation starts with the user's message)
- Return the final state as a dict with `reply`, `steps`, `ai_calls`, tokens and `tool_results`

## Tests to Run

1. `uv run pytest tests/test_module3b.py` - all tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001 from handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - should be refused with no AI call or tool call
5. `uv run check.py` - all checks must pass

## What We Will Not Do

- **No conversation memory:** Each message is independent; earlier messages are not kept
- **No questions back to the user:** The agent doesn't ask clarifying questions
- **No allow-list:** The guard checks for any other employee's ID; there's no list of allowed exceptions
- **No changes to given files:** `handler.py`, `model_tools.py`, `mcp_runtime.py`, and `tests/test_module3b.py` stay as they are
- **No new dependencies:** Use only the pinned `langgraph` 1.2.16
