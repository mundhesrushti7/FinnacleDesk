"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_calls: list
    tool_results: list[dict]


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Define steps as closures so they can access session
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model with the current conversation and tools."""
        result = await call_model(state["conversation"], state["tools"])
        
        # Append the model's Content to the conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call count
        state["ai_calls"] += 1
        
        # Add token usage
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Record this AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Store tool calls for routing decision
        state["tool_calls"] = result["tool_calls"]
        
        return state
    
    async def tool_step_node(state: AgentState) -> AgentState:
        """Call the tools the model requested."""
        calls_and_results = []
        
        for tool_call in state["tool_calls"]:
            start = time.time()
            
            # Try to call the tool, catch any errors
            try:
                result = await call_tool(session, tool_call.name, tool_call.args, state["asker_id"])
            except Exception as e:
                result = e
            
            elapsed = time.time() - start
            
            # Store for tool_reply
            calls_and_results.append((tool_call, result))
            
            # Record in tool_results
            state["tool_results"].append({"name": tool_call.name, "data": result})
            
            # Record this tool step
            state["steps"].append(tool_step(tool_call.name, result, elapsed))
        
        # Add the tool results to the conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        # Clear tool_calls for next iteration
        state["tool_calls"] = []
        
        return state
    
    def should_continue(state: AgentState) -> str:
        """Route to tool_step if model asked for tools and we're under the limit, else END."""
        if state["tool_calls"] and state["ai_calls"] < MAX_AI_CALLS:
            return "tool_step"
        return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    app = graph.compile()
    
    # Fetch available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_calls": [],
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply from the last model message
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            parts = content.parts or []
            reply = "".join(p.text for p in parts if p.text and not getattr(p, "thought", None)).strip()
            if reply:
                break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
