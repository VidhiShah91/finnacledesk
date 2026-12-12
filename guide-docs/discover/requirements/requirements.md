# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions from the company handbook instead of from Gemini's general knowledge. The desk must show verifiable sources: only rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Parse the handbook into searchable rules
**Requirement:** `split_into_rules(text)` splits the handbook into exactly 12 rules, one passage per rule.

**Details:** Each rule starts with a heading matching the pattern `### **[A-Z]+-\d{3} Title**` (e.g., `### **FIN-001 Meals**`). The function returns a list of dicts in handbook order, each containing:
- `rule_id`: the ID from the heading (e.g., "FIN-001")
- `title`: the title from the heading (e.g., "Meals")
- `text`: the rule's content from the end of its heading to the start of the next heading, with leading/trailing whitespace stripped
- `full_content`: the text that will be embedded, formatted as `"{rule_id} {title}\n\n{text}"`

Headings that don't match the pattern are skipped (they're section markers, not rules).

**How tested:** `test_the_handbook_splits_into_its_12_rules()` checks that exactly 12 rules are found with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003", proving rules don't overlap.

---

### FR2: Find the most relevant handbook passages
**Requirement:** `search(question)` returns the TOP_K (5) handbook passages closest to the question by semantic meaning, best match first.

**Details:** The function:
1. Converts the question to a vector using `embed_question()` (Gemini embeddings with task type RETRIEVAL_QUERY)
2. Opens the ChromaDB collection using `open_collection()`
3. Queries the collection for the TOP_K nearest passages by cosine similarity
4. Returns a list of dicts, each containing the passage's metadata (`rule_id`, `title`, `text`, `source`) plus a `score` field: how close the match is, from 0 (unrelated) to 1 (identical), calculated as `max(0.0, min(1.0, 1 - cosine_distance))`

If the query fails or returns no results, return an empty list.

**How tested:** `test_the_closest_rule_comes_first()` verifies the fake embedder's closest vector (FIN-003) ranks first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores are sorted descending, all in [0, 1], and all required fields are present.

---

### FR3: Filter citations to verified rule IDs only
**Requirement:** `found_rule_ids(reply, passages)` returns the rule IDs mentioned in the reply that the search actually found, in the order the reply first mentions them.

**Details:** The function:
1. Finds all rule IDs in the reply matching the pattern `\b[A-Z]+-\d{3}\b` (e.g., FIN-001, AUTO-001)
2. Keeps only IDs that appear in the `passages` list (in any passage's `rule_id` field)
3. Returns them in the order the reply first mentions them, with duplicates removed

This is plain Python string matching - no AI call. A made-up ID like FIN-099 is never returned, even if the reply mentions it.

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099" is excluded and "FIN-001" is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies end-to-end that FIN-099 doesn't appear in citations even when Gemini mentions it.

---

## Guardrails

### G1: No invented sources
**What must never happen:** A rule ID that the search didn't find must never appear as a citation, even if Gemini mentions it in the reply.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the passages list. `handler.py` builds citations only from the filtered list. The test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies this end-to-end.

---

### G2: Accurate rule boundaries
**What must never happen:** A rule's text must not include the next rule's content, or citations will mix up which rule says what.

**How enforced:** `split_into_rules()` stops each rule's text at the next heading. The regex pattern finds all headings, and we slice the text between consecutive headings. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001's text doesn't contain "FIN-003".

---

### G3: Scores reflect actual similarity
**What must never happen:** Scores outside [0, 1] would confuse confidence calculations. Negative scores or scores > 1 are meaningless.

**How enforced:** `search()` clamps the score to [0.0, 1.0] using `max(0.0, min(1.0, 1 - distance))`. The test `test_passages_are_best_first_with_all_their_fields()` checks `all(0.0 <= s <= 1.0 for s in scores)`.

---

## Success Criteria

1. **Tests pass:** `uv run pytest tests/test_module2.py` - all tests pass (the live test is skipped unless RUN_LIVE=1)
2. **Index builds:** `uv run build_index.py` ends with "Rules indexed: 12"
3. **Real question works:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. **Made-up IDs filtered:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. **Code quality:** `uv run check.py` passes every line
