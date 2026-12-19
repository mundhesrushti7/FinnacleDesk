# Module 3b: Requirements verification questions

## Question 1: Staff ID pattern matching
The guard must detect staff IDs in messages. Should it:
- **A) Match only the exact pattern E### (letter E, three digits), case-insensitive** ✓ Recommended
- B) Match any letter followed by three digits (e.g., A123, B456)
- C) Match E followed by any number of digits
- D) Other (please describe)

**Why A:** The tests show E012, e012, E013, E017 as the pattern, and the data files use this format.

[Answer]:

---

## Question 2: When the message contains multiple staff IDs
If a message mentions both the asker's own ID and another employee's ID (e.g., "Compare E017's claims to E012's"), should the guard:
- **A) Refuse immediately because it names another employee's ID** ✓ Recommended
- B) Allow it because the asker's own ID is also mentioned
- C) Other (please describe)

**Why A:** The guardrail is "an employee must never see someone else's claims, however the question is worded." Any mention of another ID should be refused.

[Answer]:

---

## Question 3: LangGraph state structure
What fields should the agent's state TypedDict contain?
- **A) conversation (list of Content), tools (list), asker_id (str), steps (list), ai_calls (int), tokens (dict), tool_results (list)** ✓ Recommended
- B) Only conversation and tools, compute everything else at the end
- C) Add a "stop_reason" field to track why the agent stopped
- D) Other (please describe)

**Why A:** The return dict needs reply, steps, ai_calls, tokens, and tool_results. Building these as we go in state makes the nodes simpler and ensures steps stay in order.

[Answer]:

---

## Question 4: When to stop the agent
The agent should stop after the model's answer OR after 4 AI calls. If the 4th AI call returns tool requests (not an answer), should the agent:
- **A) Stop immediately without calling those tools, return empty reply** ✓ Recommended
- B) Call those tools anyway, then stop without another AI call
- C) Other (please describe)

**Why A:** The guardrail is "stops after 4 AI calls" to prevent spending money. If call 4 asks for tools, we've hit the limit and must stop.

[Answer]:

---

## Question 5: Tool call error handling
If a tool call fails (raises an exception), should the agent:
- **A) Pass the error to the model in tool_reply() so it can explain the problem to the user** ✓ Recommended
- B) Stop immediately and return a generic error message
- C) Retry the tool call once
- D) Other (please describe)

**Why A:** `tool_reply()` accepts exceptions and formats them for Gemini. The model can then give a helpful answer like "I couldn't retrieve your claims right now."

[Answer]:

---

## Question 6: LangGraph routing
After the model step, the edge should route to:
- **A) Tool step if tool_calls exist AND ai_calls < MAX_AI_CALLS; otherwise END** ✓ Recommended
- B) Tool step if tool_calls exist (no call limit check in the edge)
- C) END if ai_calls >= MAX_AI_CALLS, regardless of whether we have an answer
- D) Other (please describe)

**Why A:** The edge checks both conditions. The model step has already incremented ai_calls, so if we're at the limit, we must END even if the model asked for tools.

[Answer]:

---

## Assumptions

1. **The guard runs synchronously** (refusal_for is a plain function, not async), because handler.py calls it before run_with_mcp().

2. **The agent runs asynchronously** (answer is async), because it receives a ClientSession and calls async functions like list_tools() and call_model().

3. **Empty reply is acceptable when hitting the limit:** If the agent stops at 4 AI calls without getting a text answer, the handler returns "I couldn't answer that here. Please contact the Finance team." (the FINANCE_TEAM_REPLY constant).

4. **Tools list is fetched once at the start** of the agent, before the first model call, using list_tools(session).

5. **Each Content object from call_model() is appended unchanged** to the conversation, as model_tools.py's docstring says Gemini 3 needs its own reply passed back.

6. **The conversation starts with one user message** containing the employee's question text.
