# Code Generation Plan - Module 3b

## guard.py

- [x] Import `re` for regex pattern matching
- [x] In `refusal_for(text, asker_id)`:
  - [x] Define the staff ID regex pattern: `\b[A-Za-z]\d{3}\b` (word boundaries, one letter, three digits)
  - [x] Find all matches in the text using `re.findall()` with case-insensitive flag
  - [x] Convert all found IDs to uppercase
  - [x] Convert the asker's ID to uppercase for comparison
  - [x] Check if any found ID differs from the asker's ID
  - [x] If yes, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
  - [x] Otherwise return `None`

## agent.py

### Imports and State Definition
- [x] Import `from typing import TypedDict, Annotated`
- [x] Import `from langgraph.graph import StateGraph, END`
- [x] Import `from google.genai import types`
- [x] Import `from mcp import ClientSession`
- [x] Import `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define `State` as a TypedDict with fields:
  - [x] `conversation: list` (list of Content objects)
  - [x] `ai_calls: int` (number of AI calls made)
  - [x] `reply: str` (the final answer text)
  - [x] `steps: list` (the "What I did" steps)
  - [x] `input_tokens: int`, `output_tokens: int`, `total_tokens: int`
  - [x] `tool_results: list` (each has name and data)
  - [x] `last_tool_calls: list` (the tool calls from the last AI response)
  - [x] `session: ClientSession` (the MCP session)
  - [x] `asker_id: str` (who is asking)

### model_step Function
- [x] Define `async def model_step(state: State) -> dict`
- [x] Get tools from `await list_tools(state["session"])`
- [x] Call `await call_model(state["conversation"], tools)`
- [x] Append the returned content to `conversation`
- [x] Increment `ai_calls` by 1
- [x] Add the input/output/total tokens to the state's token counters
- [x] Append `ai_step(state["ai_calls"], result)` to `steps`
- [x] Store `result["tool_calls"]` in `last_tool_calls`
- [x] If `result["text"]` is not empty, set `reply` to it
- [x] Return a dict with the updated fields

### tool_step Function
- [x] Define `async def tool_step(state: State) -> dict`
- [x] Initialize empty lists for `calls_and_results` and new steps
- [x] For each tool call in `state["last_tool_calls"]`:
  - [x] Call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` with timing
  - [x] Append `(call, result)` to `calls_and_results`
  - [x] Append the tool result to `tool_results` as `{"name": call.name, "data": result}`
  - [x] Append `tool_step(call.name, result, seconds)` to steps
- [x] Append `tool_reply(calls_and_results)` to `conversation`
- [x] Return a dict with updated `conversation`, `steps`, and `tool_results`

### Routing Function
- [x] Define `def route_after_model(state: State) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] If `not state["last_tool_calls"]`, return `END` (the model gave an answer, no tools requested)
- [x] Otherwise return `"tool_step"`

### Graph Construction and Execution
- [x] In `answer(session, text, asker_id)`:
  - [x] Create initial state with:
    - [x] `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] `ai_calls` = 0, `reply` = "", `steps` = [], all token counts = 0, `tool_results` = []
    - [x] `last_tool_calls` = [], `session` = session, `asker_id` = asker_id
  - [x] Create `StateGraph(State)`
  - [x] Add node `"model_step"` with `model_step` function
  - [x] Add node `"tool_step"` with `tool_step` function
  - [x] Set entry point to `"model_step"`
  - [x] Add conditional edge from `"model_step"` using `route_after_model`
  - [x] Add edge from `"tool_step"` to `"model_step"`
  - [x] Compile the graph
  - [x] Invoke the graph with the initial state
  - [x] Extract final state and return dict with `reply`, `steps`, `ai_calls`, tokens, and `tool_results`
