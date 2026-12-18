# Requirements verification questions: Module 1

## Question 1: What should happen when Gemini's response has no text?

The response object might have an empty or missing `.text` field. Should we:

**A. Return an empty string "" for the reply field (recommended)**
**B. Raise GeminiAPIError**
C. Return a default message like "No response available"
D. Other (please describe)

**Why A is recommended:** An empty response is a valid API result, not a failure. `handler.py` can handle an empty reply gracefully, and the retry logic should only trigger on actual errors.

[Answer]:A

---

## Question 2: What exceptions should trigger a retry?

When calling Gemini, various exceptions might occur. Should we retry on:

**A. All exceptions (recommended)**
**B. Only network-related exceptions (like ConnectionError, Timeout)
C. Only exceptions with "503" or "overloaded" in their message
D. Other (please describe)

**Why A is recommended:** The tests show a generic `RuntimeError("503 The model is overloaded")`, and real API issues can appear as various exception types. Retrying all exceptions (up to the 3-attempt limit) gives the best reliability without risk of infinite loops.

[Answer]:A

---

## Question 3: Should we validate the system_instruction parameter?

The function receives a `system_instruction` string. Should we:

A. Use it as-is, even if it's empty or None (recommended)
**B. Raise ValueError if it's empty or None**
C. Use a default instruction if it's empty
D. Other (please describe)

**Why A is recommended:** The caller (`handler.py`) is responsible for providing a valid instruction. The function's job is to pass it to Gemini, not to validate business logic. An empty instruction is valid API input.

[Answer]:A

---

## Question 4: How should we measure duration for the response?

The function must return how long the call took. Should we:

**A. Measure from just before the first attempt to just after the successful attempt, including all retry waits (recommended)**
B. Measure only the successful API call, excluding retry time
C. Measure the total function execution time, including result construction
D. Other (please describe)

**Why A is recommended:** The caller wants to know the total time the desk waited for Gemini, including retries. This matches real-world performance monitoring and cost analysis.

[Answer]:A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The response always has usage_metadata:** Gemini's response will always include `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count`. (The tests confirm this structure.)

2. **The tenacity decorator handles the retry logic:** We'll use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` on the actual API call, which automatically retries and waits.

3. **GeminiAPIError message should be brief:** When all retries fail, the exception message should be short and user-facing, like "Gemini API unavailable after 3 attempts" (not a technical stack trace).

4. **Environment variable is always present:** The calling code and tests manage the GEMINI_API_KEY environment variable; we don't need to check if it exists.

5. **The @traceable decorator stays untouched:** The existing `@traceable` line above the function definition will not be changed, and LangSmith will read tokens from the `usage_metadata` key in our returned dict.

Please fill in your answer (A, B, C, or D) on the `[Answer]:` line under each question. If you have any concerns about the assumptions, let me know.
