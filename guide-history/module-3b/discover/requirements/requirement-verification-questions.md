# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in the guard, should the pattern match only whole words (so "E012" but not "PE012" or "E012X")?

A. Yes, match only whole words with word boundaries (recommended - avoids false positives in codes like "PE012-report")  
B. Match anywhere in the text  
C. Match at word boundaries only at the start (so "E012-" is caught but "PE012" is not)  
D. Other (please describe)

**Recommendation:** A - word boundaries prevent false matches in file names or compound codes.

[Answer]: A - word boundaries prevent false matches in file names or compound codes.

---

## Question 2: Case sensitivity for staff IDs
The tests show both "E012" and "e012". Should the guard treat these as equivalent?

A. Yes, convert to uppercase before checking (recommended - people type IDs casually)  
B. No, only uppercase IDs are staff IDs  
C. Accept both but warn if lowercase  
D. Other (please describe)

**Recommendation:** A - the tests explicitly include lowercase, so the guard must catch both.

[Answer]: A. Yes, convert to uppercase before checking (recommended - people type IDs casually)  

---

## Question 3: Refusal message tone
What tone should the refusal use when someone asks about another employee's claims?

A. Neutral/factual: "I can only show your own expense claims, not those of other employees." (recommended - clear and professional)  
B. Firm/policy: "Access to other employees' claims is not permitted."  
C. Helpful redirect: "For questions about another employee's claims, please contact the Finance team."  
D. Other (please describe)

**Recommendation:** A - matches the help desk's voice and explains the boundary clearly.

[Answer]: The guide requires exact strings: Title: "Only your own claims" and Reason: "You can only see your own expense claims. Other employees' claims are private."

---

## Question 4: Agent loop termination
When the agent hits 4 AI calls without an answer, what should it return?

A. Empty reply "" with all the steps that happened (recommended - the tests expect this, and handler.py turns "" into "contact Finance")  
B. A message like "I need more information than I have access to. Please contact Finance."  
C. The last thing the model said, even if incomplete  
D. Other (please describe)

**Recommendation:** A - `handler.py` already has the fallback message, and the test expects `reply` to be "".

[Answer]: A - `handler.py` already has the fallback message, and the test expects `reply` to be "".

---

## Question 5: LangGraph state structure
What fields should the LangGraph state TypedDict include?

A. conversation (list of Content), ai_calls (int), reply (str), steps (list), input_tokens, output_tokens, total_tokens, tool_results (list) (recommended - covers all return fields)  
B. Only conversation and ai_calls, compute the rest in the final step  
C. All of A plus a "finished" flag  
D. Other (please describe)

**Recommendation:** A - the state needs to accumulate tokens and steps across the loop, and return them all at the end.

[Answer]: A. conversation (list of Content), ai_calls (int), reply (str), steps (list), input_tokens, output_tokens, total_tokens, tool_results (list) (recommended - covers all return fields) 

---

## Question 6: When does the agent stop?
The routing edge decides where to go after each step. When should it end instead of looping back?

A. After an AI call that returns text (not tool requests) OR after 4 AI calls, whichever comes first (recommended - matches the requirements)  
B. Only after 4 AI calls  
C. After an AI call with text, ignoring the call limit  
D. Other (please describe)

**Recommendation:** A - the model may answer in one call, or loop up to 4 times if it keeps asking for tools.

[Answer]: The model step increments the AI call count and the edge right after the model step checks the count and tool requests (going to the tool step only if tools were requested and fewer than 4 calls have been made; after the tool step, always back to the model).

---

## Assumptions

1. **Staff ID format:** All IDs follow the pattern one letter, then three digits (E012, E017, etc.), based on `employees.csv`.

2. **Guard runs once per message:** The guard checks the original text; it doesn't re-check after the AI rephrases anything.

3. **Tool results go into state:** Each tool call's name and data are appended to `tool_results` in the state, so `handler.py` can extract citations from `search_handbook` results.

4. **LangGraph nodes return state updates:** Each node (model_step, tool_step) returns a dict of fields to update, and LangGraph merges them into the state.

5. **The agent is async:** `agent.answer()` is async because `call_model()`, `call_tool()`, and `list_tools()` are all async.

6. **One message, one session:** Each call to `agent.answer()` gets its own MCP session, opened by `handler.py` via `run_with_mcp()`. The agent doesn't open or close sessions.
