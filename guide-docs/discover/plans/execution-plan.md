# Execution Plan - Module 2: RAG over the Handbook

## Overview

Fill three functions in two files to enable retrieval-augmented generation over the finance handbook. No changes to the given infrastructure (handlers, embeddings, ChromaDB setup, or tests).

## Files to Change

### 1. `build_index.py` - Add rule parsing logic
**Function:** `split_into_rules(text)`

**What:** Parse the cleaned handbook markdown into 12 rule passages, each with rule_id, title, text, and full_content.

**How:** 
- Use `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
- For each match, extract the rule_id (group 1) and title (group 2)
- Slice the text from the end of this heading to the start of the next heading (or end of file for the last rule)
- Strip leading/trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts in handbook order

**Dependencies:** Uses the given `RULE_ID_PATTERN` regex

---

### 2. `handbook_search.py` - Add search and filtering logic
**Function:** `search(question)`

**What:** Find the TOP_K (5) closest handbook passages to the question, best first, with similarity scores.

**How:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from ChromaDB's response (ids, metadatas, distances)
- For each result, build a dict with metadata fields plus score = `max(0.0, min(1.0, 1 - distance))`
- Return the list (already sorted by distance, best first)

**Dependencies:** Uses given `embed_question()` and `open_collection()`

---

**Function:** `found_rule_ids(reply, passages)`

**What:** Extract rule IDs from the reply that the search actually found, in order of first mention.

**How:**
- Use `re.findall(RULE_ID, reply)` to find all rule IDs in the reply
- Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- Iterate through found IDs, keeping only those in the valid set
- Track seen IDs to avoid duplicates
- Return the filtered list in order of first appearance

**Dependencies:** Uses the given `RULE_ID` regex pattern

---

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - Tests use fake embedder and throwaway collection, no API key needed
   - Expects all tests to pass except the live test (which is skipped)

2. **Build index:** `uv run build_index.py`
   - Should end with "Rules indexed: 12"
   - Requires GEMINI_API_KEY in .env

3. **Real queries:** 
   - `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099

4. **Code quality:** `uv run check.py`
   - All lines must pass

---

## What We Will NOT Do

- ❌ Change the given helpers: `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()`
- ❌ Modify `handler.py` or how it uses the search functions
- ❌ Change `tests/test_module2.py` (it's locked)
- ❌ Adjust ChromaDB version (1.5.9 is correct per PyPI)
- ❌ Add new dependencies or configuration
- ❌ Create new files except for optional extra tests

---

## Implementation Order

1. **Split rules first** (`split_into_rules()`)
   - Most foundational - the index can't be built without it
   - Can test immediately with `test_the_handbook_splits_into_its_12_rules()`

2. **Search next** (`search()`)
   - Depends on having an index, but tests use fake collection
   - Can test with `test_the_closest_rule_comes_first()`

3. **Filter last** (`found_rule_ids()`)
   - Simplest function, pure string processing
   - Tests verify the end-to-end flow

4. **Verify everything**
   - Run all tests
   - Build real index
   - Test with real queries
   - Run check.py

---

## Estimated Work

- Three small functions (10-20 lines each)
- Total implementation: ~50 lines of code
- Testing and verification: 5 commands to run
