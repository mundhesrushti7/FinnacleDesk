# Requirements: Module 1 - The Gemini call

## Goal

Implement the `call_gemini(message_text, system_instruction)` function in `gemini_client.py` so FinnacleDesk can send employee questions to Google's Gemini API and receive answers with accurate token usage data for cost tracking.

## Functional requirements

**R1: Call Gemini with the question and system instruction**

The function must call Google's Gemini API using the `google-genai` library. It creates a client with the API key from the environment variable `GEMINI_API_KEY`, then calls `generate_content()` with the model name `gemini-3.5-flash-lite`, the user's message text, and a configuration containing the system instruction.

*Test:* The locked test `test_it_sends_the_question_and_the_instruction` verifies the API receives the correct model, message text, and system instruction.

**R2: Return the reply text with real token counts**

The function must return a dictionary with three keys: `reply` (the text from Gemini's response, or an empty string if none), `usage_metadata` (a dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response's `prompt_token_count`, `candidates_token_count`, and `total_token_count`), and `duration` (the seconds the call took).

*Test:* The locked test `test_it_returns_the_real_token_counts` verifies the token counts match the API response exactly, not invented values.

**R3: Retry failed calls up to 3 times with exponential backoff**

When Gemini returns an error (the model is overloaded, network issues, or any other exception), the function must retry the call. It allows at most 3 attempts in total, waiting progressively longer between attempts (1 second, then 2, then 4 seconds maximum). This uses tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

*Test:* The locked test `test_a_failure_is_retried` verifies a single failure triggers a second attempt. The test `test_it_gives_up_after_three_attempts` verifies that after 3 failures, the function raises `GeminiAPIError` and stops trying.

**R4: Measure total duration including retries**

The `duration` field in the returned dictionary must reflect the total time from the start of the first attempt to the completion of the successful attempt, including any retry waits. This gives the desk an accurate picture of how long the employee waited.

*Test:* The locked test `test_it_reports_how_long_the_call_took` verifies the duration is a non-negative number.

## Guardrails

**G1: API key never leaves the environment**

The API key is read from `os.getenv("GEMINI_API_KEY")` and passed directly to the Gemini client. It must never be printed to logs, written to any file, or included in error messages. The key check at Finish stage will search staged files to ensure no key appears in source code.

*Enforcement:* The function reads the key with `os.getenv()` and passes it immediately to `genai.Client()`. No logging or string formatting involves the key variable. The `.env` file itself is never opened by application code.

**G2: Token counts are always read from the API, never estimated**

LangSmith uses the returned `usage_metadata` to calculate cost. These numbers must come directly from Gemini's `usage_metadata` in the response object, not from any calculation, estimate, or default value. This ensures billing accuracy.

*Enforcement:* The function reads `response.usage_metadata.prompt_token_count`, `response.usage_metadata.candidates_token_count`, and `response.usage_metadata.total_token_count` and returns them unchanged. No fallback values are used.

**G3: Respect the retry limit to avoid hammering the API**

The retry logic must stop after exactly 3 attempts, even if Gemini is still failing. This prevents the desk from making endless requests during an API outage.

*Enforcement:* The `@retry(stop=stop_after_attempt(3), ...)` decorator on the internal API call ensures tenacity stops after 3 attempts and allows the exception to propagate, which we catch and re-raise as `GeminiAPIError`.

## Out of scope for this module

- Multi-turn conversation history (Module 3 will add this)
- Image attachments (future module)
- Streaming responses
- Multiple model support
- Custom timeout configuration
