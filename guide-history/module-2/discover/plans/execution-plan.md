# Execution plan: Module 2

## Files to change

**1. `build_index.py`** - Implement `split_into_rules(text)`

This function takes the cleaned markdown handbook text and returns a list of rule dictionaries. The implementation will:
- Find all rule headings using the given `RULE_ID_PATTERN` regex
- Extract rule_id and title from each heading match
- Slice the text between consecutive headings to get each rule's content
- Strip whitespace and build the full_content field
- Return the list of rule dicts in handbook order

**2. `handbook_search.py`** - Implement `search(question)` and `found_rule_ids(reply, passages)`

**`search(question)`** will:
- Call the given `embed_question(question)` to get the question vector
- Call the given `open_collection()` to get the Chroma collection
- Query the collection with the question embedding to get TOP_K results
- Extract ids, distances, and metadatas from the query result
- Calculate score = 1 - distance for each result, clamped to [0, 1]
- Build and return a list of passage dicts with rule_id, title, text, source, and score

**`found_rule_ids(reply, passages)`** will:
- Use the given `RULE_ID` regex to find all rule IDs mentioned in the reply
- Build a set of rule IDs that exist in the passages list
- Filter the extracted IDs to keep only those in the passages
- Return the filtered list in order of first appearance, with no duplicates

## Tests to verify

No new test files. The module uses the existing locked test file `tests/test_module2.py`, which has:
- 6 unit tests (fake embedder, throwaway Chroma collection)
- 1 live test (skipped unless RUN_LIVE=1)

We'll verify the implementation by running all tests plus the success criteria commands.

## Implementation approach

**Phase 1: split_into_rules()**
- Use `re.finditer()` to find all heading positions with RULE_ID_PATTERN
- Build a list of (position, rule_id, title) tuples
- For each rule, slice text from end of its heading to start of next heading
- Strip whitespace, build full_content, return list of dicts

**Phase 2: search()**
- Call embed_question() and open_collection() (both given)
- Call collection.query() with query_embeddings=[question_vector] and n_results=TOP_K
- Iterate through the results (zip ids, distances, metadatas)
- For each result: calculate score = max(0.0, min(1.0, 1 - distance))
- Build passage dict with all required fields
- Return passages list (already sorted by Chroma, best first)

**Phase 3: found_rule_ids()**
- Use RULE_ID.findall(reply) to extract all mentioned IDs
- Build a set: {p["rule_id"] for p in passages}
- Filter extracted IDs: keep only those in the passages set
- Use a dict to track order and deduplicate: {id: None for id in extracted_ids if id in passages_set}
- Return list(order_dict.keys())

## Verification steps

After implementation:

1. Run `uv run pytest tests/test_module2.py` - expect 6 passed, 1 skipped
2. Run `uv run build_index.py` - expect "Rules indexed: 12" at the end
3. Run `uv run ask.py "What is my meal limit?" --as E012` - expect FIN-001 cited
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - expect NO citation for FIN-099
5. Run `uv run check.py` - expect all checks to pass

## What we will NOT do

- Modify the given helpers: `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()`
- Change `handler.py`, `main.py`, `ask.py`, `check.py`, or the UI
- Change the locked test file `tests/test_module2.py`
- Add caching or incremental index updates
- Add re-ranking logic
- Change the embedding model or Chroma settings (cosine distance, TOP_K=5)
- Add logging of API keys
- Handle multiple handbooks or collections
