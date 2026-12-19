# Requirements: Module 2 - RAG over the handbook

## Goal

Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company's handbook instead of from Gemini's training data. The system must split the handbook into searchable rules, find the most relevant rules for each question, and ensure only real rule IDs appear as sources (never hallucinated ones like "FIN-099").

## What is RAG and why we need it

Retrieval-augmented generation combines a search system with an AI model. Instead of asking Gemini to recall finance policy from memory (which it doesn't have and would just make up), we:

1. **Split** the handbook into individual rules (like FIN-001 for Meals)
2. **Embed** each rule as a vector (a list of numbers capturing its meaning)
3. **Search** by converting the question to a vector and finding the closest rule vectors
4. **Give** those rule texts to Gemini as context in the prompt
5. **Verify** that citations in the reply match rules the search actually found

This ensures answers are grounded in the real handbook, not hallucinated.

## Functional requirements

**R1: Split the handbook into one passage per rule**

The function `split_into_rules(text)` in `build_index.py` must parse the cleaned markdown handbook and return a list of rule dictionaries, one per rule, in handbook order. Each rule starts with a heading that matches the pattern `### **FIN-001 Meals**` (the given `RULE_ID_PATTERN`). A rule's text runs from the end of its heading to the start of the next rule's heading (or end of handbook), with leading/trailing whitespace stripped. Content before the first rule (title, version info) is ignored.

Each dict has: `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), `text` (the rule's paragraph), and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"` for embedding).

*Test:* The locked test `test_the_handbook_splits_into_its_12_rules()` verifies exactly 12 rules are returned with valid rule IDs. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has the meals text without swallowing FIN-003.

**R2: Search the handbook by semantic similarity**

The function `search(question)` in `handbook_search.py` must find the TOP_K (5) most relevant passages for the question, using vector similarity. It calls the given `embed_question(question)` to convert the question to a vector, calls `open_collection()` to get the Chroma collection, then queries it with the question vector. It returns a list of passage dictionaries, best match first.

Each passage dict has: `rule_id`, `title`, `text`, `source` (copied from Chroma metadata), and `score` (a float from 0 to 1, calculated as `1 - cosine_distance` and clamped to [0, 1]). A score near 1 means the rule closely matches the question's meaning; near 0 means barely related.

*Test:* The locked test `test_the_closest_rule_comes_first(fake_index)` verifies that FIN-003 ranks first when the fake embedder points at it, with a score > 0.99. The test `test_passages_are_best_first_with_all_their_fields(fake_index)` verifies descending score order and all required fields.

**R3: Return only rule IDs the search actually found**

The function `found_rule_ids(reply, passages)` in `handbook_search.py` must extract rule IDs from Gemini's reply text and filter them to only those that appear in the search results. It returns a list of rule ID strings in the order they first appear in the reply, with no duplicates. This prevents hallucinated rule IDs like "FIN-099" from appearing as sources.

The function uses the given `RULE_ID` regex pattern (`r"\b[A-Z]+-\d{3}\b"`) to find all rule IDs in the reply, then keeps only those where `rule_id` appears in one of the `passages` dicts. No AI call is made - this is plain Python string processing.

*Test:* The locked test `test_only_rule_ids_the_search_found_are_kept()` verifies that when the reply mentions FIN-099 (made up) and FIN-001 (real), only FIN-001 is returned. The test `test_a_made_up_rule_is_never_shown_as_a_source()` does an end-to-end check through the handler.

## How the pieces connect

```
User question
    ↓
handler.py calls search(question)
    ↓
handbook_search.py:
  - embed_question() → question vector
  - open_collection() → Chroma index
  - collection.query() → passages with distances
  - Calculate scores (1 - distance)
  - Return TOP_K passages, best first
    ↓
handler.py builds prompt with passages
    ↓
call_gemini(prompt) → reply mentioning rule IDs
    ↓
found_rule_ids(reply, passages) → only real IDs
    ↓
handler.py shows citations for those IDs only
```

## Guardrails

**G1: No rule text is cut off or swallowed**

When `split_into_rules()` parses the handbook, each rule's text must stop at the next heading, not continue into the next rule. This ensures FIN-001 doesn't accidentally include FIN-003's text, which would make the search confusing (one passage talking about multiple unrelated topics).

*Enforcement:* The splitting logic finds all heading positions first, then slices text between consecutive headings. The test `test_each_rule_has_its_id_title_and_text()` verifies "FIN-003" does not appear in FIN-001's text.

**G2: Scores are always in valid range [0, 1]**

The score must be a valid percentage-like number. Chroma's cosine distance is normally [0, 2], giving scores [-1, 1] after `1 - distance`. We clamp to [0, 1] to handle any unexpected edge cases (negative distance, distance > 2).

*Enforcement:* After calculating `score = 1 - distance`, apply `max(0, min(1, score))` to clamp. The test `test_passages_are_best_first_with_all_their_fields()` verifies all scores satisfy `0.0 <= s <= 1.0`.

**G3: Only rule IDs the search found can be cited**

A hallucinated rule ID like "FIN-099" must never appear in the citations list, even if Gemini mentions it in the reply. This guardrail is critical for trust: finance teams must be able to verify every source.

*Enforcement:* `found_rule_ids()` checks each extracted ID against the `passages` list. If the ID isn't in `passages`, it's discarded. The test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies this end-to-end.

**G4: API keys stay in .env**

The embedding calls in `build_index.py` and `embed_question()` read the GEMINI_API_KEY from the environment. The key must never be logged, printed, or written to any file.

*Enforcement:* The key is passed directly to `genai.Client()` with no intermediate logging. The key check at Finish stage scans staged files to ensure no keys leaked into source code.

## Out of scope for this module

- Conversation history (Module 3 will add multi-turn conversations)
- Re-ranking search results with a second model
- Filtering passages by confidence threshold before sending to Gemini
- Updating the index incrementally (we rebuild the whole index each time)
- Multiple handbooks or collections (we have one: Finance Policy)
