# Test report: Module 1

## Test run timestamp
2026-12-18T14:13:00Z

## 1. Unit tests (pytest)

**Command:** `uv run pytest tests/test_module1.py`

**Result:** All tests passed

**Output:**
```
......s                            [100%]
6 passed, 1 skipped in 5.03s
```

**Analysis:** All 6 unit tests passed successfully. The 7th test is marked as `live` and was skipped (runs only with `RUN_LIVE=1`). The tests verified:
- Correct API parameters (model, contents, system_instruction)
- Real token counts returned from response
- Retry behavior on failures (1 retry succeeds)
- Giving up after 3 attempts
- Duration reporting

## 2. Live API test (ask.py)

**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** Success - received reply with accurate token counts

**Output (JSON response):**
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with HR, IT, and internal service desk inquiries. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 3.31,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 3.31
  }
}
```

**Analysis:** The live call to Gemini succeeded. Token counts are real positive numbers (44 input, 38 output, 82 total), proving they're read from the API response rather than estimated. Duration was 3.31 seconds.

## 3. Full setup verification (check.py)

**Command:** `uv run check.py`

**Result:** All 7 checks passed

**Output summary:**
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply

Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** Every verification passed, including the POST /api/chat endpoint which calls `handler.py` → `call_gemini()` → Gemini API and returns a complete response with reply, steps, and usage metadata.

## 4. End-to-end chat route test (TestClient)

**Command:** Direct TestClient POST to /api/chat

**Result:** Success

**Output:**
```
Status: 200
Has reply: True
Has usage: True
Token count: 61
```

**Analysis:** The chat endpoint successfully processes a message through the full stack: FastAPI → handler → gemini_client → Gemini API, returning a 200 response with reply text, usage metadata, and positive token count.

## Summary

All tests pass. The implementation:
- Calls Gemini with correct parameters (model, message, system instruction)
- Returns real token counts read from the API response
- Retries failed calls up to 3 times with exponential backoff
- Raises GeminiAPIError after 3 failures
- Measures duration including retries
- Works end-to-end through the chat page route
