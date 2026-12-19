# Module 3b: Code generation plan

## Step 1: Fill guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Use `re.findall(r"\bE\d{3}\b", text, re.IGNORECASE)` to extract all staff IDs from the message
- [x] Convert asker_id to uppercase for comparison
- [x] Loop through each found ID, convert to uppercase, check if it's different from asker_id
- [x] If a different ID is found, return `{"title": "Access denied", "reason": "You can only view your own expense claims and data."}`
- [x] If no different ID is found (empty list or only asker's own), return `None`

## Step 2: Set up agent.answer() structure
- [x] Import necessary modules: `time`, `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph
- [x] Import from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from google.genai for Content and Part
- [x] Define `AgentState` TypedDict with fields: conversation (list), tools (list), asker_id (str), steps (list), ai_calls (int), input_tokens (int), output_tokens (int), total_tokens (int), tool_calls (list), tool_results (list)

## Step 3: Implement model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Call `call_model(state["conversation"], state["tools"])` to get the result
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]`
- [x] Add `result["usage_metadata"]["output_tokens"]` to `state["output_tokens"]`
- [x] Add `result["usage_metadata"]["total_tokens"]` to `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Store `result["tool_calls"]` in `state["tool_calls"]`
- [x] Return updated state

## Step 4: Implement tool_step function
- [x] Define `async def tool_step(state: AgentState) -> AgentState`
- [x] Create empty list `calls_and_results`
- [x] Loop through each tool_call in `state["tool_calls"]`
- [x] For each tool_call, record start time with `time.time()`
- [x] Try to call `call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])`
- [x] Catch exceptions and store the exception as the result
- [x] Calculate elapsed time `time.time() - start`
- [x] Append `(tool_call, result)` to `calls_and_results`
- [x] Append `{"name": tool_call.name, "data": result}` to `state["tool_results"]`
- [x] Append `tool_step(tool_call.name, result, elapsed)` to `state["steps"]`
- [x] After the loop, append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Clear `state["tool_calls"]` to empty list
- [x] Return updated state

## Step 5: Implement routing function
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] Check if `state["tool_calls"]` is not empty AND `state["ai_calls"] < MAX_AI_CALLS`
- [x] If true, return `"tool_step"` (the name of the tool node)
- [x] Otherwise return `END`

## Step 6: Build and compile the LangGraph
- [x] In the answer() function, create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step back to model: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`

## Step 7: Initialize state and run the graph
- [x] Fetch tools with `tools = await list_tools(session)`
- [x] Create initial state dict with: conversation containing user's message, tools, asker_id, empty steps list, ai_calls=0, all token counts=0, empty tool_calls and tool_results
- [x] Note: We can't pass session in state (TypedDict limitation), so we need to refactor tool_step to accept session differently
- [x] **Fix approach:** Define model_step and tool_step as closures inside answer() that capture session from the outer scope
- [x] Run `final_state = await app.ainvoke(initial_state)`

## Step 8: Extract and return the result
- [x] Get the reply text from the last model Content in the conversation (loop backwards to find role="model" with text)
- [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 9: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and verify all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and verify all checks pass
