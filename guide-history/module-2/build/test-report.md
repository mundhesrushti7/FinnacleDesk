# Test report: Module 2

## Test run timestamp
2026-12-18T16:11:00Z

## 1. Unit tests (pytest)

**Command:** `uv run pytest tests/test_module2.py`

**Result:** All tests passed

**Output:**
```
......s                                                                                                    [100%]
6 passed, 1 skipped in 3.47s
```

**Analysis:** All 6 unit tests passed successfully. The 7th test is marked as `live` and was skipped (runs only with `RUN_LIVE=1`). The tests verified:
- Handbook splits into exactly 12 rules with valid IDs
- Each rule has its own text without swallowing the next rule (FIN-001 doesn't contain "FIN-003")
- Search returns the closest passage first with score > 0.99
- Passages are sorted best-first with all required fields
- found_rule_ids() filters out hallucinated IDs (FIN-099 not in result when only FIN-001 and FIN-003 were found)
- End-to-end test: reply mentions FIN-099 (made up) and FIN-001 (real), only FIN-001 appears in citations

## 2. Build index

**Command:** `uv run build_index.py`

**Result:** Success - index built with 12 rules

**Final output lines:**
```
2026-12-18 16:12:01,420 - __main__ - INFO - ============================================================
2026-12-18 16:12:01,420 - __main__ - INFO - ✓ Index building complete!
2026-12-18 16:12:01,420 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-18 16:12:01,420 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 16:12:01,420 - __main__ - INFO -   - Rules indexed: 12
2026-12-18 16:12:01,422 - __main__ - INFO - ============================================================
```

**Analysis:** The handbook was downloaded, cleaned, split into 12 rules, embedded with Gemini's embedding model, and stored in ChromaDB with cosine distance metric. The index is now ready for search.

## 3. Meal limit question (live test with RAG)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Success - FIN-001 cited with verified confidence

**Key output:**
```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):\n\n* Grade 1: ₹1,500 per meal  \n* Grade 2: ₹2,000 per meal  \n* Grade 3: ₹2,500 per meal  \n\nThis applies to a meal for FinWorks staff only during business travel or a working day spent on client work, and refers to the whole bill (FIN-001).",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:** The search found FIN-001 (Meals) as the most relevant passage with a score of 0.71. Gemini's reply mentions FIN-001, and found_rule_ids() correctly identified it as a real rule, so it appears in the citations. The confidence level is "verified" because the top citation scored >= 0.7.

## 4. Hallucinated rule ID test (FIN-099)

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** Success - NO citation for FIN-099

**Key output:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions about rules not covered in the handbook, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:** The question asked about FIN-099, which doesn't exist in the handbook. The search returned the best 5 matches, but none had ID FIN-099. Gemini correctly stated that FIN-099 is not in the handbook. Since the reply cites no rule IDs that were found, the citations list is absent and confidence is "unsure". This proves the guardrail works: hallucinated rule IDs never appear as sources.

## 5. Full setup verification (check.py)

**Command:** `uv run check.py`

**Result:** All 8 checks passed

**Output summary:**
```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists

Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** Every verification passed, including the new check for the handbook index. The RAG pipeline works end-to-end: handbook search → passage retrieval → Gemini with context → citation validation.

## Summary

All tests pass. The implementation:

**split_into_rules():**
- Parses the handbook using RULE_ID_PATTERN regex
- Returns exactly 12 rules with rule_id, title, text, and full_content
- Each rule's text stops at the next heading (no overlap)

**search():**
- Embeds the question with embed_question()
- Queries Chroma collection for TOP_K (5) closest passages
- Calculates score = 1 - cosine_distance, clamped to [0, 1]
- Returns passages sorted best-first with all required fields

**found_rule_ids():**
- Extracts rule IDs from reply using RULE_ID regex
- Filters to only IDs that exist in the search passages
- Returns deduplicated list in order of first appearance
- Prevents hallucinated IDs (like FIN-099) from appearing as sources

The RAG system successfully grounds Gemini's answers in the actual handbook, with verifiable citations.
