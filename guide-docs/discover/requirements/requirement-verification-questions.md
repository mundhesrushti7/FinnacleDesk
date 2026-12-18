# Requirements verification questions: Module 2

## Question 1: What should split_into_rules() do when the handbook has content before the first rule?

The handbook starts with a title "FinWorks Pvt. Ltd. Finance Policy" and version info before the first rule heading "### **FIN-001 Meals**". Should we:

A. Ignore everything before the first rule (recommended)
**B. Create a special rule with ID "INTRO" containing the introduction**
C. Include the introduction in the first rule's text
D. Other (please describe)

**Why A is recommended:** The intro is not a reimbursement rule - it doesn't have a rule ID pattern match. The tests expect exactly 12 rules (one per rule ID), not 13. Embedding only the actual policy rules keeps the search focused on actionable guidance.

[Answer]:A

---

## Question 2: How should search() handle the case when the index doesn't exist?

When `open_collection()` raises a FileNotFoundError because build_index.py hasn't been run yet, should `search()`:

**A. Let the exception propagate to the caller (recommended)**
B. Catch it and return an empty list
C. Catch it and log a warning, then return an empty list
D. Other (please describe)

**Why A is recommended:** The exception message from `open_collection()` is clear and tells the user to run `build_index.py`. The handler already has fallback logic (it checks `_INDEX_EXISTS` and continues without handbook context if the index is missing). Making `search()` hide the error would make debugging harder.

[Answer]:A

---

## Question 3: Should found_rule_ids() be case-sensitive when matching rule IDs in the reply?

Rule IDs in the handbook are uppercase (FIN-001), but Gemini might write them in different cases. Should we:

A. Match only exact case (FIN-001, not fin-001) (recommended)
**B. Match case-insensitively (FIN-001, fin-001, Fin-001 all match)**
C. Normalize the reply to uppercase before matching
D. Other (please describe)

**Why A is recommended:** The RULE_ID pattern in `handbook_search.py` is `r"\b[A-Z]+-\d{3}\b"`, which requires uppercase letters. Gemini has been instructed to cite rule IDs in their standard format (e.g., "FIN-001"). The tests use standard uppercase IDs. Being strict about case ensures we only match properly-formatted rule IDs.

[Answer]:A

---

## Question 4: When found_rule_ids() sees the same rule ID mentioned multiple times in the reply, should it appear multiple times in the result?

For example, if the reply says "Per FIN-001, meals are covered. See FIN-001 for limits.", should the result be:

**A. ["FIN-001"] - each ID appears once only (recommended)**
B. ["FIN-001", "FIN-001"] - each mention gets an entry
C. Other (please describe)

**Why A is recommended:** The function's docstring says "the rule IDs the reply mentions" (plural IDs, not mentions). The handler uses this list to build citations, and showing the same citation twice would be confusing. The requirement is "in the order the reply first names them", which implies one entry per ID.

[Answer]:A

---

## Question 5: What should happen when Chroma returns a negative distance (which shouldn't happen with cosine distance)?

When calculating score = 1 - distance, if distance is negative, should we:

**A. Clamp the score to [0, 1] range (recommended)**
B. Raise an exception
C. Log a warning and skip that result
D. Other (please describe)

**Why A is recommended:** The requirement says "the score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." The word "kept" suggests clamping. This is defensive programming - cosine distance should be [0, 2], so score should be [-1, 1], but clamping to [0, 1] ensures the score is always valid even if Chroma has a bug or returns unexpected values.

[Answer]:A

---

## Question 6: Should split_into_rules() strip whitespace from rule text?

Each rule's text runs from the end of its heading to the start of the next heading. Should we:

**A. Strip leading and trailing whitespace (recommended)**
B. Keep all whitespace exactly as it appears
C. Normalize internal whitespace (collapse multiple spaces/newlines)
D. Other (please describe)

**Why A is recommended:** The docstring says "with spaces trimmed". This makes the passages cleaner for embedding and display. The semantic meaning is preserved while removing formatting artifacts from the markdown.

[Answer]:A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The handbook has exactly 12 rules:** The test `test_the_handbook_splits_into_its_12_rules()` expects exactly 12 rules. The saved handbook shows rules FIN-001 through FIN-014 (with some numbers skipped), plus AUTO-001.

2. **Rule IDs follow the pattern:** All rule IDs match `r"[A-Z]+-\d{3}\b"` - uppercase letters, hyphen, three digits. The test verifies this pattern.

3. **Chroma query returns dictionaries with 'ids', 'distances', and 'metadatas':** The `query()` method on a Chroma collection returns these fields in its result, which we use to build the passages list.

4. **TOP_K is sufficient:** The constant `TOP_K = 5` in handbook_search.py means we return at most 5 passages. This is enough to give Gemini context without overwhelming the prompt.

5. **The RULE_ID pattern in handbook_search.py is for finding IDs in text:** The constant `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` is meant to be used by `found_rule_ids()` to extract rule IDs from Gemini's reply.

6. **Passages are independent:** Each rule is embedded and searched independently. We don't need to handle relationships between rules or multi-rule context (that's just multiple passages in the search results).

Please fill in your answer (A, B, C, or D) on the `[Answer]:` line under each question. If you have any concerns about the assumptions, let me know.
