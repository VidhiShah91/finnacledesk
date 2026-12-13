# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `re.finditer(RULE_ID_PATTERN, text)`
- [x] Convert matches to a list to get positions of all headings
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of current heading to start of next (or end of file)
- [x] Extract and strip the text for each rule
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with keys: rule_id, title, text, full_content
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules`
- [x] Run test: `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text`

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids[0], metadatas[0], and distances[0] from the result
- [x] Build a list of passage dicts, iterating through the results
- [x] For each passage, copy metadata fields and add score = `max(0.0, min(1.0, 1 - distance))`
- [x] Return the passages list (already sorted best first by ChromaDB)
- [x] Run test: `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first`
- [x] Run test: `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields`

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of valid rule IDs: `{p["rule_id"] for p in passages}`
- [x] Use `re.findall(RULE_ID, reply)` to find all rule IDs in the reply
- [x] Create an empty result list and a seen set
- [x] Iterate through found IDs
- [x] For each ID, if it's valid and not seen yet, add to result and mark as seen
- [x] Return the result list
- [x] Run test: `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept`
- [x] Run test: `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source`

### Step 4: Run all unit tests
- [x] Run: `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] Check the summary line shows "passed"

### Step 5: Build the real index
- [x] Run: `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Confirm no errors during embedding or storage

### Step 6: Test with real queries
- [x] Run: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in the reply are cited
- [x] Run: `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (since it doesn't exist)

### Step 7: Code quality check
- [x] Run: `uv run check.py`
- [x] Verify every line passes

### Step 8: Final verification
- [x] Review all three functions for clarity and correctness
- [x] Confirm no given code was modified
- [x] Confirm all success criteria met
- [x] Update audit trail with test results

## Notes

- Each step includes its verification test
- Run tests incrementally as each function is completed
- If any test fails, debug before moving to next step
- Keep changes minimal - only fill the three functions
- The functions are independent and can be implemented in any order, but split_into_rules() is most foundational
