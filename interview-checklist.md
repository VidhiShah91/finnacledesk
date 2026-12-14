# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. 
Module 1: 
Think of the system as a clean relay from the person at the desk to the model and back:
1. The chat page captures what the user types and displays the reply along with useful run metadata (such as tokens and timing)
2. The server receives the web request and passes it cleanly into the application layer without stuffing business or model logic into the HTTP routes.
3. handle() acts as the central coordinator that handles request flow, guardrails and turning results ot failures into a clear response.
4. The agent and its tools reason over context and call scoped tools rather than guessing from the memory.

Module 3a:
Module 3a sends messages to the server and into handle() via the chat UI. This is a way to separate HTTP routing from application logic. It also hooks up to the MCP server to run tools like get_my_expense_claims. By offloading responsibility to the UI, server, handle(), and MCP tools, we get focused and testable boundaries without extra layers or services that we don't need.

Module 3b:
The message handling for the chat occurs through the UI and is sent to the server and through handle(), where guard.refusal_for() is checked and then the agent along with its tools run on MCP (get_my_expense_claims and search_handbook). Separating the UI, server, handle(), guard, and agent allows their responsibilities to be easily identified and tested without having any unnecessary microservices or layers.

Module 6:
For Module 6, the separation of the chat UI, web server, handle() function, and the agent/MCP utilities is maintained clean, while the evals/scenarios.yaml file and evals/test_evals.py execute the same process in MODEL_MODE=replay mode without calling live Gemini API. Separation of concerns enables the .github/workflows/evals.yml to test the real flow on every commit without creating any microservices in CI.




2. 
Module 2:
The chat UI captures the user's message and renders the reply alongside run telemetry, while the web server routes requests cleanly into the application layer without burying model logic in HTTP handlers/ From there, handle() coordinates flow, guardrails, and clean error formatting so the agent and its tools can reason over context and call scoped tools instead of relying on raw memory. In the sample FinnacleDesk run visible on screen, that relay completed in 4 steps over 1.9s.

Module 6:
Module 6 takes manual checks and makes them into evals in evals/scenarios.yaml, which include receipt-normal (with approved/AUTO-001 expected) and receipt-hidden-instruction (with manager_review expected), using MODEL_MODE=replay uv run pytest evals. These recorded evals produce results about task completion rate and hallucination rate in 14 total instances, while decreasing FIN-001 from 2500 to 100 in data/rule_card.csv leads to a failure of the GitHub eval job.



3. 
Module 3a:
The claims tool in Module 3a does not accept an employee-ID as an input parameter, so it is impossible to request it to fetch claims of another employee. Instead the server passes the authenticated asker ID through `_meta` during the tool call so access is enforced in code rather than trusted from model-specific arguments.

Module 3b:
In Module 3b, the agent is prevented from accessing claims made by other employees, such as when Rohan Gupta (E012) queries claims made by another employee ID, through the function guard.refusal_for() that is applied in handler.py prior to any use of AI. There is also a hard limit set to a maximum of four AI uses per turn.

Module 4:
The agent does not have the authority to make decisions about whether claims are approved or denied—this is done using deterministic Python in the function decide_claim (FIN-008 duplicate rejection, FIN-003 deadline rejection, AUTO-001 approval if all three checks are passed, and manager_review where the value of decided_by is an empty string when dealing with grades that are out-of-limit or empty ""). The script claim_decision.py collects all the data and runs the function decide_claim without making any LLM calls, database connections, or file access within the decision-making process.

Module 5:
In Module 5, however, it is impossible to either create or change any approval/rejection links as links.py uses HMAC-SHA256 to sign tokens with the secret key from data/approval.key and verifies them by comparing the signatures using hmac.compare_digest instead of == operator. Besides, the first decision is the only one that matters because record_decision() issues a single UPDATE that is protected by WHERE claim_id = ? AND status = 'manager_review' clause and returns row count.



4. 
Module 1:
Network blips and rate limits happen, so the model should not either crash immediately or hang forever
- Bounded retries with backoff: On a failure from the Gemini call, it retries up to 3 attempts and with a growing wait (starting with a short pause and increasing on the next try, such as 1s then 2s) so brief hiccups or rate limits can clear.
- Honest latency and clean fallback: Total elapsed time accounts for the full call including retries and waits and if all attempts fail, it raises a clear error that handle() turns into polite apology rather than exposing raw internals.
- Connectivity check - Very the local Wifi

5. 
Module 1:
Only what is needed for the task:
- Synthetic data only - The workplace uses a sample desk rather than real personal or sensitive customer records
- Keys stay in .env
- Never trust identitry from the chat message


Module 3a:
In Module 3a we only use synthetic desk data and the current user's scoped expense claims, with API keys tucked away in .env. The identity of the asker is never extracted from free-text chat messages; employee claim lookup is still tied to the active session identity rather than the user’s text.


6. 
Module 2:
I kept data strictly scoped to what each task needs by working only with synthetic desk records rather than personal or sensitive customer data. API keys stay isolated in .env, and identity is never inferred from free-text chat messages. 

Module 3b:
In Module 3b, the agent utilizes a bounded loop together with a call counter (with a limit of 4 AI calls) and structured tool schemas/JSON responses to ensure that tool calls and their results are in order and predictable. This helps avoid running into infinite loops in the model without overly complicating it.

Module 4:
In module 4, decide_claim uses a decision table (rules['meal_limit'] based on grade + rules['max_age_days']) to allow changing grade limits and age criteria without modifying rules code, and a set (earlier_set) of (normalize_vendor(c['vendor']), c['expense_date']) tuples to make FIN-008 duplication checks a single lookup (claim_key in earlier_set) after trimming and uppercasing using normalize_vendor. It also applies checks in a consistent order (FIN-008 -> FIN-003 -> FIN-001 -> AUTO-001 / manager_review) to ensure that an ambiguous or undefined limit (like undefined grade) resolves into manager_review.

Module 5:
For Module 5, the program uses an HMAC-SHA256 signature of the dot-delimited token fields (claim_id, decision, and expiry), checked using hmac.compare_digest, which catches even a change to one character and prevents timing attacks that could reveal parts of the signature. In addition, it uses the one SQL UPDATE statement (WHERE claim_id = ? AND status = ‘manager_review’) in a condition.



7. 
Module 1:
Cost and speed depend on both how many model calls a turn takes and how much context goes into them 

- Per-reply visibility: Each answer surfaces token usage and duration right under the reply, backed by traces in LangSmith so you can see input/output tokens and latency per run.

- Eval baseline: In my eval report, it shows the typical spend and response time across test cases, which helps spot slow or token-heavy prompts early.


Module 3a:
Module 3a: With the addition of get_my_expense_claims, the lookup of a claim involves an MCP tool call as well as the model turn, so latency and token spend reflects the tool round-trip and the context returned to the model. When you look at the per-reply run metadata and LangSmith traces you can see easily extra context or slower tool calls.

Module 3b:
Answering a question in Module 3b with a claim or a tool generally involves 2-3 AI calls, such as choosing the tool, interpreting its result, and composing the response, and is reflected in the per-reply count of steps/second (such as 5 STEPS · 1.7S on your desk). Additional calls by the model and more extended results by the tool mean more tokens and additional latency, hence the importance of staying concise.

Module 4:
Since the method decide_claim is executed as pure, deterministic Python code without any calls to models, reading files, or querying the database, the method itself costs ₹0 / $0 in LLM tokens and executes in less than 1 ms ([add your ms/evaluation report measurement from Module 4 done check here]). Any cost or latency of more than one second in a turn with respect to the claim comes from the context in which the claim_decision.py file operates.

Module 6:
Since Module 6 evaluates evals/recordings/ in MODEL_MODE=replay, CI will replay recorded Gemini responses for free without any API cost or quota consumption on each run. The report generated from this module would show cost and latency data along with per-reply timing data so that you can identify costly and slow turns without spending every time.


8. 
Module 1:
The starter pack gave me the project skeleton, test harness, and scaffolding, while I built the core logic across each module—from retry and timing in call_gemini() to tool wiring, guardrails, and evals—marking milestones with Git tags ([your Git tags]). I worked step-by-step with Kiro using guide-history to track decisions and verify against tests, and I rejected [one Kiro suggestion you skipped] because [brief reason, e.g., it added extra complexity/logging not needed by the contract].

Module 2:
The starter pack provided the project skeleton, test harness and scaffolding, while I implemented the core logic across modules including retries and timing in call_gemini(), tool wiring, guardrails, and
evaluations—marking progress with Git tags like v0.1. Working incrementally with Kiro alongside guide-history helped me track decisions and verify changes against tests, and I skipped a suggestion to add extra logging middleware because it introduced complexity that was not needed by the contract.

Module 3a:
In Module 3a, I built the get_my_expense_claims MCP tool from the starter pack and linked to the flow. I tagged the milestone with module-3a Git tag and saved prior notes in guide-history. I worked with Kiro against the tests to verify the claims flow, and skipped putting in additional caching/wrapper helpers that weren't needed for the module-3a contract.

Module 3b:
In Module 3b, the work of connecting the guard and the agent was done by building on top of the starter pack to connect guard.refusal_for() and the agent cycle in handler.py, along with adding the module-3b Git tag to show reaching the milestone while storing my previous notes in guide-history. Going through tests step by step allowed me to validate refusals and tools responses.

Module 4:
In Module 4, claim_decision.py, the caller code that collects claim, rules, earlier_claims, and today is given, and I developed decide_claim, including normalize_vendor, earlier_set, the FIN-001, FIN-003, and FIN-008 conditions, and the decision / decided_by / checks result, using the Git commit [your-mod4-git-tag, for instance, mod-4-done]. Checking the guide-history and [your Kiro notes], I [make a recommendation that you did not follow—for example, retaining grade retrieval strictly such that missing/empty grades are directed to manager_review, rather than defaulting to an allowance, or retaining decide_claim pure, without any file/DB lookups]

Module 5:
Based on the Starter Kit for Module 5 (approvals.py, approval_pages.py and locked tests/test_module5.py), I developed the four functions in links.py (sign(), make_token(), check_token(), record_decision()). I tagged the milestone module-5 in Git, maintaining the old notes in guide-history. I did this working in small steps with Kiro and verifying using uv run pytest tests/test_module5.py and uv run check.py, and I refused to develop additional tests in tests/test_module5.py (or log statements in links.py).

Module 6:
Starting from the Module 6 starter (evals/, model_mode.py, and .github/workflows/evals.yml) while moving previous notes to guide-history/module-5, I have added receipt-normal and receipt-hidden-instruction scenarios to evals/scenarios.yaml and tagged the milestone module-6. Following the G.U.I.D.E. process step-by-step with Kiro and using checklists/module-6.md, I have restricted my edits only to evals/scenarios.yaml without adding any new Gemini answers in order to have deterministic and clean replay runs.