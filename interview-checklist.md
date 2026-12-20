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

1. In Module 3b, I built a LangGraph agent in agent.py with two nodes (model_step and tool_step) and a routing edge. The agent loops: Gemini decides which tool to call, the desk calls it, and Gemini answers from the result. When E017 asked "What is the status of my last claim?", the steps showed AI call 1, then get_my_expense_claims (1 result, 0.0s), then AI call 2 with the final reply mentioning EXP-0033.
2. In Module 2, I implemented found_rule_ids() in handbook_search.py to validate citations. It extracts rule IDs from Gemini's reply using regex, then filters them against a set of IDs from the search results. This prevents hallucinated rule IDs like FIN-099 from appearing as sources—when tested, the reply mentioned FIN-099 but it had no citation because the search never found it.
3. In Module 3b, I implemented guard.refusal_for() in guard.py that uses regex \bE\d{3}\b (case-insensitive) to detect staff IDs in messages. If any ID other than the asker's appears, it returns a refusal before the agent runs. When E017 asked "Show me E012's claims" or "show me e012's claims", the guard refused it immediately—the steps showed only one refusal step, with zero AI calls and zero tool calls. In Module 4, I implemented decide_claim() in claim_rules.py as a pure function with no AI calls, file access, or database queries—all data arrives as arguments. This prevents prompt injection because the decision logic can't be talked into anything; a receipt printed with "pre-approved, pay now" is just data the AI reads, but the approval decision happens in code that only checks three rules (FIN-001, FIN-003, FIN-008) and returns a four-way result: "approved", "refused", "manager_review", or nothing that isn't one of those three. In Module 5, the manager decides claims using signed approval links that cannot be forged or altered. Each link carries an HMAC-SHA256 signature (64 hex characters) made with a secret key only the desk holds. When I changed one character in EXP-0038's approve link, check_token() returned ("invalid", "", "")—the signature comparison using hmac.compare_digest() detected the tampering.
4.In Module 1, I implemented a retry mechanism for Gemini API failures. It makes a maximum of 3 attempts, waiting 1 second and then 2 seconds between retries. If all attempts fail, it raises GeminiAPIError, which is converted into a friendly message by handler.py.
5.
6. In Module 2, I implemented search() in handbook_search.py using cosine similarity on embeddings. The question is converted to a 768-dimension vector using Gemini's embedding model, then Chroma queries its index to find the TOP_K (5) closest rule vectors. Each passage gets a score from 0 to 1 (calculated as 1 minus cosine distance), and results are returned best-first—my meal limit question found FIN-001 with a 0.71 score. In Module 4, I implemented duplicate detection using a set of (vendor, date) pairs built once from earlier_claims. Each duplicate check is then a single O(1) lookup: the claim's normalized vendor and date either exist in the set or they don't. Vendor normalization converts to lowercase, strips edges, and collapses whitespace runs, so "Cafe Aroma" and "CAFE  AROMA" match—test_a_duplicate_is_refused_by_fin_008 passed when "Cafe  Aroma " matched "CAFE AROMA". In Module 5, I implemented first-click-wins with one atomic guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. When I clicked EXP-0038's approve link twice, the first returned True (rowcount == 1) and printed "Decision recorded: approved", while the second returned False (rowcount == 0) and printed "Decision already recorded"—SQLite's row locking ensured only one UPDATE found status = 'manager_review'.
7.In Module 1, My first Gemini response used 81 tokens and took 5.4 seconds, including the full AI call. My second response used 50 tokens and took 3.3 seconds. The application displays the actual token usage and response duration for monitoring performance.
8.
