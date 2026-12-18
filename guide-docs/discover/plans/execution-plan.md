# Execution plan: Module 1

## Files to change

**1. `gemini_client.py`** - Fill in the body of `call_gemini(message_text, system_instruction)`

This is the only file we'll modify. The function already has its signature, docstring, imports, and the `@traceable` decorator. We'll add:

- A helper function decorated with `@retry` that makes the actual API call
- The main function body that measures duration, calls the helper, and formats the result
- Exception handling to catch retry exhaustion and raise `GeminiAPIError`

## Tests to write

No new test files. The module uses the existing locked test file `tests/test_module1.py`, which has:

- 7 tests total (6 unit tests with a fake Gemini client, 1 live test that's skipped by default)
- Tests for correct API parameters, token count accuracy, retry behavior, and duration reporting

We'll verify the implementation by running `uv run pytest tests/test_module1.py` and confirming all non-live tests pass.

## Implementation approach

**Step 1:** Create an inner helper function `_make_api_call()` that creates the Gemini client and calls `generate_content()`. This function will be decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` so tenacity handles the retry logic automatically.

**Step 2:** In the main `call_gemini()` function body, record the start time with `time.time()`, call the helper function inside a try-except block, then calculate the duration.

**Step 3:** Extract the response text (using `.text`, defaulting to empty string if missing), read the three token counts from `response.usage_metadata`, and return the formatted dictionary.

**Step 4:** Catch tenacity's `RetryError` (which wraps the underlying exception after 3 failed attempts), and raise `GeminiAPIError` with a brief message like "Gemini API unavailable after 3 attempts".

## Verification steps

After implementation:

1. Run `uv run pytest tests/test_module1.py` - expect all 6 non-live tests to pass
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect a reply with real token counts
3. Run `uv run check.py` - expect all checks to pass
4. Test the chat route with `TestClient` to confirm end-to-end flow works

## What we will NOT do

- Modify any given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`)
- Change the locked test file `tests/test_module1.py`
- Add logging of the API key
- Add custom timeout handling (use library defaults)
- Validate or transform the system_instruction parameter
- Handle conversation history (that's Module 3)
- Add streaming support or multiple model support
