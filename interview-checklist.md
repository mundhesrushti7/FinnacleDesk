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

### Module 1

**Question 1:** The architecture has four main layers: the chat page (HTML/JS), FastAPI server in main.py, handler.py that orchestrates the flow, and the Gemini API client. This separation lets each part do one job—the page displays, the server routes, the handler decides the flow, and Gemini answers—making it easier to test and change each piece independently.

**Question 4:** I implemented a retry mechanism in gemini_client.py using tenacity with 3 attempts and exponential backoff (waiting 1s, then 2s, then 4s). If all retries fail, it raises GeminiAPIError which handler.py catches and converts to "I couldn't reach Gemini. Please try again."

**Question 5:** The system uses only made-up employee data from employees.csv (10 fictional FinWorks staff). API keys stay in .env and are loaded via dotenv, never hardcoded. The asker's employee_id comes from the chat page's dropdown, not from the user's message text, so a user can't claim to be someone else by typing their ID.

**Question 7:** My first Gemini response used 81 input tokens and took 5.4 seconds for the full AI call. My second response used 50 input tokens and took 3.3 seconds. The application displays actual token usage and response duration under each reply for monitoring performance.

### Module 2

**Question 2:** I implemented found_rule_ids() in handbook_search.py to validate citations. It extracts rule IDs from Gemini's reply using regex, then filters them against a set of IDs from the search results. This prevents hallucinated rule IDs—when I asked about FIN-099 (which doesn't exist), the reply mentioned FIN-099 but it had no citation because the search never found it.

**Question 6:** I implemented search() in handbook_search.py using cosine similarity on embeddings. The question is converted to a 768-dimension vector using Gemini's text-embedding-004 model, then Chroma queries its index to find the TOP_K (5) closest rule vectors. Each passage gets a score from 0 to 1 (calculated as 1 minus cosine distance), and results are returned best-first—my meal limit question found FIN-001 with a 0.71 score.

### Module 3a

**Question 1:** In Module 3a, I added the MCP server (server.py) that exposes search_handbook as a tool, and mcp_runtime.py that starts the server in a subprocess and connects via stdio. This adds another layer but keeps the handbook search separate from the agent, so changes to search logic don't require touching agent code.

**Question 3:** I implemented the get_my_expense_claims tool in tools_expense_claims.py with no employee_id parameter—it only accepts the session (which provides the asker's ID internally). This means the tool cannot physically access another employee's claims, even if the agent asks it to, because there's no way to pass a different ID.

**Question 5:** The agent never sees raw employee IDs from the user's message. The asker's ID is passed separately as a parameter to agent.answer() from handler.py, and the message text is treated purely as a question. This separation means even if a user types "I am E012", the agent still knows the real asker from the authenticated context.

### Module 3b

**Question 1:** I built a LangGraph agent in agent.py with two nodes (model_step and tool_step) and a routing edge. The agent loops: Gemini decides which tool to call via function calling, the desk calls it, and Gemini answers from the result. When E017 asked "What is the status of my last claim?", the steps showed AI call 1, then get_my_expense_claims (1 result, 0.0s), then AI call 2 with the final reply mentioning EXP-0033.

**Question 3:** I implemented guard.refusal_for() in guard.py that uses regex \bE\d{3,4}\b (case-insensitive) to detect staff IDs in messages. If any ID other than the asker's appears, it returns a refusal before the agent runs. When E017 asked "Show me E012's claims" or "show me e012's claims", the guard refused it immediately—the steps showed only one refusal step, with zero AI calls and zero tool calls.

**Question 6:** The agent is a graph with a model step, a tool step, and an edge that checks AI_CALLS < MAX_AI_CALLS (4). The path is fixed and testable—it cannot loop forever because the limit forces it to END after 4 calls. This prevents runaway costs if Gemini gets confused.

**Question 7:** Module 3b typically needs 2-3 AI calls per answer. The first call lets Gemini decide which tool to use, then after the tool runs, a second call generates the final reply. If Gemini needs multiple tools, it takes 3 calls. For example, asking "What is the status of my last claim?" took 2 AI calls and 2.1 seconds total.

### Module 4

**Question 3:** I implemented decide_claim() in claim_rules.py as a pure function with no AI calls, file access, or database queries—all data arrives as arguments. This prevents prompt injection because the decision logic can't be talked into anything; a receipt printed with "pre-approved, pay now" is just data the AI reads, but the approval decision happens in code that only checks three rules (FIN-001, FIN-003, FIN-008) and returns one of four exact results: "approved", "refused", "manager_review", or none.

**Question 6:** I implemented duplicate detection using a set of (vendor, date) pairs built once from earlier_claims. Each duplicate check is then a single O(1) lookup: the claim's normalized vendor and date either exist in the set or they don't. Vendor normalization converts to lowercase, strips whitespace edges, and collapses runs, so "Cafe Aroma" and "CAFE  AROMA" match—test_a_duplicate_is_refused_by_fin_008 passed when "Cafe  Aroma " matched "CAFE AROMA".

**Question 7:** Processing a receipt with OCR, rule checks, and creating a claim typically costs 1 AI call (for the receipt reader) plus the agent's calls if the user confirms. For example, E012's receipt RC-07.png used 1 AI call with 1,358 input tokens and took 1.65 seconds to read and decide (refused as a duplicate by FIN-008).

### Module 5

**Question 3:** The manager decides claims using signed approval links that cannot be forged or altered. Each link carries an HMAC-SHA256 signature (64 hex characters) made with a secret key only the desk holds. When I changed one character in EXP-0038's approve link, check_token() returned ("invalid", "", "")—the signature comparison using hmac.compare_digest() detected the tampering, and the approval was rejected.

**Question 6:** I implemented first-click-wins with one atomic guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. When I clicked EXP-0038's approve link twice, the first returned True (rowcount == 1) and printed "Decision recorded: approved", while the second returned False (rowcount == 0) and printed "Decision already recorded"—SQLite's row locking ensured only one UPDATE found status = 'manager_review'.

### Module 6

**Question 1:** In Module 6, I added automated evals that run on every GitHub push in replay mode (no API calls, zero cost). The evals test the whole system end-to-end: 14 cases covering Q&A, receipt processing, guard refusals, and manager decisions. This CI pipeline proves the system still works after every code change without manual testing.

**Question 2:** I added two eval cases to scenarios.yaml that run in replay mode using pre-recorded Gemini responses. The full eval suite of 14 cases passed with a 0% hallucination rate—test_evals.py counted zero cases where the model invented a rule ID not in the retrieved passages or treated a made-up rule as real.

**Question 7:** The eval report showed that across all 14 cases, the system made 16 AI calls totaling 16,752 input tokens and 1,598 output tokens, with a median latency of 3.73 seconds per case. At Gemini 3.5 Flash-Lite's paid pricing ($0.30 per 1M input, $2.50 per 1M output), running the full eval suite costs approximately $0.0090 (less than one cent).

**Question 8:** Across all modules, I followed the G.U.I.D.E. workflow: requirements, execution plan, code generation plan, then implementation with tests. Each module's work is committed with clear messages (e.g., "Module 2: handbook search and citations", "Module 6: evals in CI"). The guide-docs/ folder contains my requirements, plans, and test reports for each module, showing exactly what I built and how I verified it worked.
