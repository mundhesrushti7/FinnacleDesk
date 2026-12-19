# Module 3b: Requirements

## Goal

Add two security-enforced functions to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and an agent that uses LangGraph to decide which tools to call, with a hard limit of 4 AI calls per message to control cost.

## Functional requirements

### FR1: Guard detects and refuses other employees' IDs

The guard examines the message text and refuses it if it names any staff ID other than the asker's own. Staff IDs follow the pattern E### (the letter E followed by three digits), case-insensitive. For example, "Show me E012's claims" asked by E017 is refused; "Show me e017's claims" or "What is my meal limit?" asked by E017 is allowed.

**Test:** `test_the_guard_refuses_another_employees_id` checks E012, e012 (lowercase), and E013 when asked by E017 all return a refusal dict with title and reason. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that messages with no ID, or only the asker's ID, return None.

### FR2: Refused messages make no AI call and no tool call

A refused message never reaches the AI model or any tool. The guard runs first, in `handler.py`, before `run_with_mcp()`.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 and verifies the fake model's call count is 0 and the steps list contains only one step of kind "refusal".

### FR3: Agent is a LangGraph StateGraph with model and tool steps

The agent has two nodes (a model step and a tool step) and a routing edge. After the model step, if the model asked for tools and fewer than MAX_AI_CALLS have been made, the edge routes to the tool step; otherwise it routes to END. After the tool step, the edge always routes back to the model step.

The state tracks: the conversation (list of Gemini Content objects), the tools list, the asker ID, the steps taken, the count of AI calls, the token usage, and the tool results.

**Test:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for tools once, then answers. It checks that the reply exists, ai_calls is 2, and the tool ran for E017 returning EXP-0033.

### FR4: Agent stops after 4 AI calls

The agent never makes more than 4 AI calls for one message. If the 4th call asks for more tools, the agent stops without calling them and returns an empty reply (handler.py substitutes a default message).

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools (never answers). It verifies that the model's call count is at most 4 and the result's ai_calls is at most 4.

### FR5: Steps are returned in the order they happened

Each AI call and each tool call produces a step dict (using `ai_step()` and `tool_step()` from model_tools.py). The steps list in the returned dict shows them in chronological order: AI call 1, tool call, AI call 2, etc.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a single tool-then-answer interaction.

### FR6: Token counts are summed across AI calls

The returned dict includes input_tokens, output_tokens, and total_tokens, summed over all the AI calls made for this message.

**Test:** `test_the_tokens_are_added_up` verifies that two AI calls with 100 input / 20 output each produce totals of 200 input, 40 output, 240 total.

## Guardrails (what must never happen, enforced in code)

### G1: Another employee's data is never accessible through the AI model

The guard refuses questions naming another employee's ID **before any AI call**. The refusal happens in code (a regex match and string comparison), so no prompt injection can bypass it. The AI model never sees the refused message.

**Enforcement:** `guard.refusal_for()` uses `re.findall(r"\bE\d{3}\b", text, re.IGNORECASE)` to find all staff IDs in the message, then checks if any ID other than asker_id appears. If yes, return a refusal dict; otherwise return None. handler.py checks this result before calling the agent.

### G2: The agent never makes more than 4 AI calls per message

A confused or misbehaving model cannot loop indefinitely and spend money. The agent enforces a hard limit of MAX_AI_CALLS = 4.

**Enforcement:** The agent's state has an `ai_calls` counter, incremented in the model step. The routing edge after the model step checks `state["ai_calls"] >= MAX_AI_CALLS`; if true, it routes to END immediately, even if the model asked for tools.

## How each requirement will be tested

- **Unit tests** in `tests/test_module3b.py` cover all six functional requirements, using a fake model to control behavior and verify the guard and agent logic.
- **Integration tests** through ask.py verify the guard refuses E012's claims when asked by E017, and the agent answers handbook questions (citing FIN-001) and claims questions (mentioning EXP-0033).
- **End-to-end test** through the chat page's `/api/chat` route verifies two messages in a row work correctly, each with its own MCP connection.
- **Code quality check** with `uv run check.py` ensures the code follows the project's style and has no issues.
