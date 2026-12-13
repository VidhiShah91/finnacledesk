# Test Report - Module 2: RAG over the Handbook

## Summary

All tests pass. The three functions (`split_into_rules`, `search`, and `found_rule_ids`) correctly implement retrieval-augmented generation over the finance handbook.

---

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** 6 passed, 1 skipped (live test)

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Vidhi\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             
collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 1.20s =========================
```

**Tests passed:**
- `test_the_handbook_splits_into_its_12_rules` - Verified 12 rules parsed with valid IDs
- `test_each_rule_has_its_id_title_and_text` - Verified FIN-001 structure and boundaries
- `test_the_closest_rule_comes_first` - Verified closest match (FIN-003) ranks first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` - Verified scores sorted descending, all in [0, 1]
- `test_only_rule_ids_the_search_found_are_kept` - Verified FIN-099 excluded, FIN-001 kept
- `test_a_made_up_rule_is_never_shown_as_a_source` - Verified end-to-end filtering

---

## Index Building

**Command:** `uv run build_index.py`

**Result:** SUCCESS - Rules indexed: 12

```
2026-12-12 16:35:15,416 - __main__ - INFO - ============================================================
2026-12-12 16:35:15,416 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:35:15,416 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:35:15,416 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:35:15,416 - __main__ - INFO -   - Rules indexed: 12
2026-12-12 16:35:15,416 - __main__ - INFO - ============================================================
```

All 12 rules were parsed, embedded with Gemini (embedding-2 model), and stored in ChromaDB with cosine distance.

---

## Real Query Tests

### Test 1: Valid Rule Citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** SUCCESS - FIN-001 cited correctly

```json
{
  "reply": "Based on the handbook, your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The limits per meal (the whole bill) are:\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)\n\nPlease check HR-017 to confirm your specific grade.",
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

**Verification:**
✅ FIN-001 appears in citations
✅ Only FIN-001 is cited (the reply mentions HR-017 but the search didn't find it, so it's correctly excluded)
✅ Confidence level is "verified" (score 0.71 ≥ 0.7)

---

### Test 2: Made-Up Rule Filtered

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** SUCCESS - FIN-099 NOT cited (correctly filtered)

```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Verification:**
✅ No citations appear (FIN-099 doesn't exist in the handbook)
✅ Confidence level is "unsure" because no rule was cited
✅ Reply correctly says the handbook doesn't cover FIN-099

---

## Code Quality Check

**Command:** `uv run check.py`

**Result:** 8/8 checks passed

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

---

## Code Review

### 1. `split_into_rules()` in `build_index.py`

**Implementation:** 35 lines
- Uses `re.finditer()` with the given `RULE_ID_PATTERN` to find all rule headings
- Extracts rule_id and title from regex groups
- Slices text from end of heading to start of next (or EOF for last rule)
- Returns list of dicts with rule_id, title, text, and full_content

**Correctness:** ✅ 
- Parses exactly 12 rules from the handbook
- Each rule's text stops at the next heading (verified by test checking FIN-001 doesn't contain "FIN-003")
- Uses the given pattern exactly as required

---

### 2. `search()` in `handbook_search.py`

**Implementation:** 39 lines
- Calls `embed_question()` to get query vector
- Calls `open_collection()` to get ChromaDB collection
- Queries with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Builds passages with metadata fields plus score = `max(0.0, min(1.0, 1 - distance))`
- Returns passages (already sorted best first by ChromaDB)

**Correctness:** ✅
- Uses the given helpers as required
- Score calculation is correct: 1 - cosine_distance, clamped to [0, 1]
- Returns TOP_K (5) passages best first

---

### 3. `found_rule_ids()` in `handbook_search.py`

**Implementation:** 20 lines
- Builds set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- Uses `re.findall(RULE_ID, reply)` to find all IDs in reply
- Filters to keep only valid IDs, tracking seen IDs to avoid duplicates
- Returns list in order of first appearance

**Correctness:** ✅
- Pure Python, no AI call (as required)
- Only returns IDs that the search found
- Preserves order of first mention
- No duplicates

---

## Changes Made

**Files modified:**
1. `build_index.py` - Filled `split_into_rules()` function
2. `handbook_search.py` - Filled `search()` and `found_rule_ids()` functions

**Files NOT modified (as required):**
- Given helpers: `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()`
- `handler.py` - no changes
- `main.py` - no changes
- `ui/` - no changes
- `tests/test_module2.py` - locked, no changes
- `pyproject.toml` - chromadb version 1.5.9 unchanged

---

## Success Criteria Verification

1. ✅ **`uv run pytest tests/test_module2.py` passes** - 6 passed, 1 skipped
2. ✅ **`uv run build_index.py` ends with "Rules indexed: 12"** - Confirmed
3. ✅ **`uv run ask.py "What is my meal limit?" --as E012` cites FIN-001** - Confirmed, only FIN-001 cited
4. ✅ **`uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099** - Confirmed, no citations
5. ✅ **`uv run check.py` passes every line** - 8/8 checks passed

---

## Conclusion

All three functions are correctly implemented and tested. The RAG system successfully:
- Parses the handbook into 12 searchable rules
- Finds the most relevant passages using semantic search
- Filters citations to show only rules the search actually found, never made-up IDs

The implementation is clean, follows the requirements exactly, and passes all tests.
