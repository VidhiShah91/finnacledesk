# Requirements - Module 3b: Guard and Agent

## Goal

Add an agent loop to FinnacleDesk so the AI model can decide which tools to call, and add a guard that refuses questions about other employees' claims before any AI call happens. The agent runs up to 4 AI calls per message, calling tools as the model requests, then returns the answer with all the steps that happened.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard checks the message text for staff IDs (letter + three digits, like E012 or e012). If the message names any staff ID except the asker's own, the guard returns a refusal. Otherwise it returns None and the message continues to the agent.

**How tested:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` with messages like "Show me E012's claims" from E017, and `uv run ask.py "Show me E012's claims" --as E017` shows a refusal step with no AI call and no tool call.

### FR2: Agent loop with LangGraph
The agent is a LangGraph `StateGraph` with two nodes (model step, tool step) and one conditional edge after the model step. The model step calls the AI with the conversation and the available tools. If the AI asks for tools and fewer than 4 calls have been made, the edge routes to the tool step, which calls each tool and appends the results to the conversation. After the tool step, the edge always goes back to the model step. If the AI returns text (no tool requests) or if 4 AI calls have been made, the edge ends the loop.

**How tested:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` runs the agent with a fake model that asks for tools once, then answers. The test checks that 2 AI calls happened, the tool ran, and the reply is correct.

### FR3: Maximum 4 AI calls per message
The state tracks how many AI calls have been made. The routing edge checks this count and ends the loop after the 4th call, even if the model keeps asking for tools. If the loop stops at the limit, the reply is an empty string, which `handler.py` turns into "Please contact the Finance team."

**How tested:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools (never stops). The test checks that the agent made at most 4 AI calls.

### FR4: Steps returned in order
The agent returns a list of steps, each showing one AI call or one tool call, in the order they happened. This lets the chat page show what the agent did.

**How tested:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` checks that the steps are `["ai", "tool", "ai"]` for a model that asks for tools once.

## Guardrails (what must never happen, enforced in code)

### G1: No AI call for another employee's claims
A question about another employee's staff ID must never reach the AI model. The guard checks the text in code (a regex for staff IDs) and refuses before `agent.answer()` is called, so the model never sees the question.

**How enforced:** `guard.refusal_for()` uses a regex with word boundaries (`\b[A-Za-z]\d{3}\b`) to find staff IDs, converts them to uppercase, and returns a refusal dict (title: "Only your own claims", reason: "You can only see your own expense claims. Other employees' claims are private.") if any ID except the asker's is found.

**How tested:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count is 0 when a message is refused, and the steps contain only `["refusal"]`.

### G2: Agent cannot loop forever
The agent must stop after 4 AI calls to prevent a confused model from spending money. The state's `ai_calls` field is incremented in the model step, and the routing edge checks it before routing to the tool step.

**How enforced:** The model step does `state["ai_calls"] += 1`, and the routing function returns `END` if `state["ai_calls"] >= MAX_AI_CALLS or not state["last_tool_calls"]`.

**How tested:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` and manual check with `uv run ask.py` to see that the agent never makes more than 4 AI calls.

## Success Criteria

1. All tests in `tests/test_module3b.py` pass.
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (the handbook search works).
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (the claims tool works).
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call and no tool call.
5. `uv run check.py` passes every line.
