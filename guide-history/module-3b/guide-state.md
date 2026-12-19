# Module 3b: The guard and the agent

**Current stage:** Complete
**Stages done:** Start, Requirements, Execution plan, Code generation plan, Code and test run, Finish

## Stages
1. Start - done
2. Requirements - done
3. Execution plan - done
4. Code generation plan - done
5. Code and test run - done
6. Finish - done

## Summary

Built two security-enforced functions for FinnacleDesk:

1. **guard.refusal_for()** - Detects staff IDs (pattern E\d{3}, case-insensitive) in messages and refuses any question about another employee's data before any AI call. Uses regex matching and string comparison that cannot be bypassed by prompt injection.

2. **agent.answer()** - A LangGraph StateGraph with model_step and tool_step nodes. The model decides which tools to call, the desk calls them, and the model answers from the results. Enforces a hard limit of 4 AI calls per message to control cost. Steps are returned in chronological order.

All tests pass, all success criteria met. Committed as "Module 3b: the guard and the agent".
