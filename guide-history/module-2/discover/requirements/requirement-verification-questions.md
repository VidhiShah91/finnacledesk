# Requirement Verification Questions - Module 2

## Questions

### Q1: How should split_into_rules() handle malformed headings?
The handbook should have exactly 12 rules with the pattern `### **[A-Z]+-\d{3} Title**`. What if a heading is malformed or missing?

**Options:**
- A. Skip malformed headings silently and continue parsing (recommended)
- B. Raise an exception and stop processing
- C. Log a warning but include partial data
- D. Other (please describe)

**Recommendation:** A - The given pattern is strict and the saved handbook is known-good. If the pattern doesn't match, it's not a rule heading, so we skip it. The test expects exactly 12 rules.

[Answer]: A - The given pattern is strict and the saved handbook is known-good. If the pattern doesn't match, it's not a rule heading, so we skip it. The test expects exactly 12 rules.


---

### Q2: What should search() return when the index is empty or the query fails?
If ChromaDB query fails or returns no results, should search() raise an exception or return an empty list?

**Options:**
- A. Return an empty list (recommended)
- B. Raise an exception
- C. Return a list with a placeholder passage
- D. Other (please describe)

**Recommendation:** A - The handler already checks if passages exist and handles empty lists gracefully. This keeps error handling in one place.

[Answer]: A - The handler already checks if passages exist and handles empty lists gracefully. This keeps error handling in one place.

---

### Q3: Should found_rule_ids() be case-sensitive?
The pattern matches uppercase IDs like FIN-001. What if the reply says "fin-001" or "Fin-001"?

**Options:**
- A. Case-sensitive: only match exact uppercase IDs like FIN-001 (recommended)
- B. Case-insensitive: match any case variation
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Recommendation:** A - The given RULE_ID pattern matches uppercase only. Gemini is instructed to cite rule IDs in proper format. The test expects "FIN-001", not "fin-001".

[Answer]: A - The given RULE_ID pattern matches uppercase only. Gemini is instructed to cite rule IDs in proper format. The test expects "FIN-001", not "fin-001".

---

### Q4: How should found_rule_ids() handle repeated rule IDs in the reply?
If the reply mentions "FIN-001" three times, should the returned list include it once or three times?

**Options:**
- A. Include each ID once, in order of first appearance (recommended)
- B. Include duplicates every time the ID appears
- C. Include once, sorted by search score
- D. Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", which implies first appearance only. Citations should list each source once.

[Answer]: A - The docstring says "in the order the reply first names them", which implies first appearance only. Citations should list each source once.

---

### Q5: Should the score ever be negative or exceed 1.0?
Cosine distance is typically 0 to 2. The score is `1 - distance`. Should we clamp it?

**Options:**
- A. Clamp to [0.0, 1.0] range (recommended)
- B. Allow any value that results from 1 - distance
- C. Raise an exception if outside [0.0, 1.0]
- D. Other (please describe)

**Recommendation:** A - The requirement says "score from 0 to 1" and the test checks `assert all(0.0 <= s <= 1.0 for s in scores)`. Clamping ensures this even if ChromaDB returns unexpected distances.

[Answer]: A - The requirement says "score from 0 to 1" and the test checks `assert all(0.0 <= s <= 1.0 for s in scores)`. Clamping ensures this even if ChromaDB returns unexpected distances.

---

### Q6: Should split_into_rules() preserve empty lines within a rule's text?
Between a rule's heading and the next heading, should we keep the original whitespace structure or strip/normalize it?

**Options:**
- A. Keep original whitespace, only strip leading/trailing spaces from the whole text (recommended)
- B. Normalize all whitespace to single spaces
- C. Remove all empty lines
- D. Other (please describe)

**Recommendation:** A - The text is embedded as-is for semantic search. Preserving structure helps the embeddings. We only trim the edges (strip) so rules don't start or end with blank lines.

[Answer]: A - The text is embedded as-is for semantic search. Preserving structure helps the embeddings. We only trim the edges (strip) so rules don't start or end with blank lines.

---

## Assumptions

1. **The saved handbook is well-formed**: It contains exactly 12 rules matching the pattern, as confirmed by the test expectations.

2. **ChromaDB returns cosine distances**: The collection is created with `metadata={"hnsw:space": "cosine"}`, so distances are cosine distances in the range [0, 2].

3. **Gemini embeddings are deterministic enough for testing**: The fake embedder in tests uses fixed vectors. Real embeddings may vary slightly, but TOP_K=5 provides a margin.

4. **Rule text boundaries are well-defined**: Each rule starts with its heading and ends at the next heading (or end of file). No rules are nested or overlap.

5. **The RULE_ID pattern is authoritative**: Only headings matching `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` define rules. Other headings (like `## Expense rules`) are section markers, not rules.

6. **found_rule_ids() receives the same passages that search() returned**: The handler doesn't modify the passages list between calling search() and found_rule_ids().
