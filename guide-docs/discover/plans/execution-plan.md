# Module 3b: Execution plan

## Files to change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `r"\bE\d{3}\b"` with `re.IGNORECASE` to find all staff IDs in the message
- Compare each found ID (uppercased) against the asker_id (uppercased)
- If any ID doesn't match the asker's, return `{"title": "...", "reason": "..."}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a TypedDict for state with fields: conversation, tools, asker_id, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- Create a `StateGraph` with two nodes: `model_step` and `tool_step`
- **model_step:** Call `call_model()`, append the Content to conversation, increment ai_calls, add tokens, append an ai_step, store tool_calls in state
- **tool_step:** For each tool_call, call `call_tool()` and collect results, append tool_step for each, append `tool_reply()` to conversation
- **Routing edge after model_step:** If tool_calls exist and ai_calls < MAX_AI_CALLS, go to tool_step; else END
- **Edge after tool_step:** Always go back to model_step
- Compile the graph with the initial state (conversation starts with the user's message, tools from `list_tools(session)`)
- Invoke the graph and return the final state as a dict with reply, steps, ai_calls, tokens, tool_results

## Tests to verify

The locked tests in `tests/test_module3b.py` cover:
1. Guard refuses E012, e012, E013 when asked by E017
2. Guard allows no ID or the asker's own ID
3. Refused messages make no AI call and produce only a refusal step
4. Agent calls tools then answers, with correct reply and steps
5. Steps are in chronological order
6. Tokens are summed correctly
7. Agent stops after 4 AI calls
8. Two messages in a row through the chat page route

Integration tests through ask.py:
- `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001
- `uv run ask.py "What is the status of my last claim?" --as E017` should mention EXP-0033
- `uv run ask.py "Show me E012's claims" --as E017` should be refused with no AI or tool call

Code quality:
- `uv run check.py` must pass

## What we will NOT do

As stated in the module prompt, these features are in the full build that the facilitator shows, but are NOT part of this module:
- Conversation memory (keeping history across messages)
- Questions back to the user (asking clarifying questions)
- A YAML allow-list (pre-approved patterns that bypass the guard)
- Any changes to the given files: mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py
- Any new test files (the locked tests are sufficient)
