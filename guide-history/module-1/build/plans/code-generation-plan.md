# Code generation plan: Module 1

## Steps

- [x] **Step 1:** Create the inner helper function `_make_api_call(message_text, system_instruction)` that creates a Gemini client and calls `generate_content()` with the correct parameters.

- [x] **Step 2:** Add the `@retry` decorator to `_make_api_call()` with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)` from tenacity.

- [x] **Step 3:** Implement the main `call_gemini()` function body: record start time with `time.time()`, wrap the helper call in a try-except block.

- [x] **Step 4:** In the try block, call `_make_api_call()`, extract the response text (using `getattr(response, 'text', '')` to handle missing text), and read the three token counts from `response.usage_metadata`.

- [x] **Step 5:** Calculate duration as `time.time() - start_time`, and return the dictionary with `reply`, `usage_metadata` (with keys `input_tokens`, `output_tokens`, `total_tokens`), and `duration`.

- [x] **Step 6:** In the except block, catch `tenacity.RetryError` and raise `GeminiAPIError` with a brief message.

- [x] **Step 7:** Run `uv run pytest tests/test_module1.py` to verify all 6 non-live tests pass.

- [x] **Step 8:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with the real API and verify token counts appear.

- [x] **Step 9:** Run `uv run check.py` to verify all setup checks pass.

- [x] **Step 10:** Create a TestClient test for the POST /api/chat endpoint to verify end-to-end flow through handler.py.
