# Code generation plan: Module 2

## Steps

- [x] **Step 1:** Implement `split_into_rules(text)` in `build_index.py` - Use `re.finditer(RULE_ID_PATTERN, text)` to find all heading matches, extract positions, rule_ids, and titles.

- [x] **Step 2:** In `split_into_rules()`, build a list of tuples containing (start_position, end_position, rule_id, title) for each rule, where end_position is the start of the next rule or end of text.

- [x] **Step 3:** In `split_into_rules()`, iterate through the tuples, slice text between start and end positions, strip whitespace, and build full_content = f"{rule_id} {title}\n\n{text}".

- [x] **Step 4:** In `split_into_rules()`, return the list of dicts with rule_id, title, text, and full_content fields.

- [x] **Step 5:** Implement `search(question)` in `handbook_search.py` - Call `embed_question(question)` to get the question vector.

- [x] **Step 6:** In `search()`, call `open_collection()` to get the Chroma collection.

- [x] **Step 7:** In `search()`, call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)` to get the search results.

- [x] **Step 8:** In `search()`, iterate through results using `zip(result['ids'][0], result['distances'][0], result['metadatas'][0])` to get id, distance, and metadata for each passage.

- [x] **Step 9:** In `search()`, for each result calculate `score = max(0.0, min(1.0, 1.0 - distance))` to clamp to [0, 1] range.

- [x] **Step 10:** In `search()`, build passage dict with rule_id=metadata["rule_id"], title=metadata["title"], text=metadata["text"], source=metadata["source"], and score=score.

- [x] **Step 11:** In `search()`, return the list of passage dicts (already sorted by Chroma, best first).

- [x] **Step 12:** Implement `found_rule_ids(reply, passages)` in `handbook_search.py` - Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply.

- [x] **Step 13:** In `found_rule_ids()`, build a set of rule IDs from passages: `passage_ids = {p["rule_id"] for p in passages}`.

- [x] **Step 14:** In `found_rule_ids()`, iterate through extracted IDs in order, keep only those in passage_ids, and deduplicate using a dict or seen set.

- [x] **Step 15:** In `found_rule_ids()`, return the filtered list of rule IDs in order of first appearance.

- [x] **Step 16:** Run `uv run pytest tests/test_module2.py` to verify all unit tests pass.

- [x] **Step 17:** Run `uv run build_index.py` to build the index and verify it ends with "Rules indexed: 12".

- [x] **Step 18:** Run `uv run ask.py "What is my meal limit?" --as E012` to test with real Gemini and verify FIN-001 is cited.

- [x] **Step 19:** Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify no citation appears for the hallucinated FIN-099.

- [x] **Step 20:** Run `uv run check.py` to verify all setup checks pass.
