# Implementation Plan

## Overview

This plan follows the bugfix exploratory workflow:
1. **Explore** — Write property-based tests on unfixed code to surface and document the bug
2. **Preserve** — Capture baseline behavior for non-buggy inputs before touching the code
3. **Implement** — Apply the n-gram typo-expansion fix across `config.py` and `fuzzy_search.py`
4. **Validate** — Re-run both test suites to confirm the fix works and causes no regressions

## Task Dependency Graph

```json
{
  "waves": [
    { "wave": 1, "tasks": ["1", "2"] },
    { "wave": 2, "tasks": ["3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8"] },
    { "wave": 3, "tasks": ["3.2 (re-verify)", "3.3 (re-verify)", "4.1", "4.2", "4.3", "4.4"] },
    { "wave": 4, "tasks": ["5"] }
  ]
}
```

- Tasks 1 and 2 are independent and can be written in parallel; both must run on unfixed code before task 3 begins
- Task 3 sub-tasks 3.1 → 3.2 → 3.3 → 3.4 → 3.5 → 3.6 → 3.7 → 3.8 are sequential (each builds on the previous)
- Tasks 3.2 and 3.3 (re-verification) depend on task 3.6 (the fix) being complete
- Task 4 (PBTs) depends on task 3.6 being complete
- Task 5 (Checkpoint) depends on all of tasks 1–4 being complete

## Tasks

- [ ] 1. Write bug condition exploration test
  - **Property 1: Bug Condition** - Typo Queries Return Empty Results (Pre-Fix)
  - **CRITICAL**: This test MUST FAIL on unfixed code — failure confirms the bug exists
  - **DO NOT attempt to fix the test or the code when it fails**
  - **NOTE**: This test encodes the expected behavior — it will validate the fix when it passes after implementation
  - **GOAL**: Surface counterexamples that demonstrate that typo queries silently return zero results
  - **Scoped PBT Approach**: Scope the property to concrete failing cases: single-char substitution (`"grider"`), deletion (`"samsng"`), insertion (`"grinnder"`), and transposition (`"ligthr"`) against a controlled test index containing `"Grinder Metal 4-Part"`, `"Samsung Galaxy Tab"`, and `"Lighter Windproof Torch"`
  - Build a `FuzzySearchEngine` on the existing `populated_engine` fixture (or a minimal controlled fixture) — the index already includes `"Grinder Metal 4-Part"` and `"Lighter Windproof Torch"`
  - For each typo query, assert `len(results) > 0` AND assert the matching product appears in results (blend_score against the correct product is above `FUZZY_MIN_THRESHOLD` = 50.0, per Bug Condition in design)
  - Use `hypothesis` `@given` with `st.sampled_from` over the four representative typo queries to run as a property-based test:
    - `search("grider")` should return products including `"Grinder Metal 4-Part"` (substitution — missing "n")
    - `search("samsng")` should return products including a "Samsung"-like product (deletion — missing "u" and "a")
    - `search("grinnder")` should return products including `"Grinder Metal 4-Part"` (insertion — extra "n")
    - `search("ligthr")` should return products including `"Lighter Windproof Torch"` (transposition/deletion)
  - Run test on UNFIXED code (before any changes to `fuzzy_search.py` or `config.py`)
  - **EXPECTED OUTCOME**: Test FAILS — each `search()` call returns `[]` because `_prefilter_indices` is empty for typo tokens; this proves the bug exists
  - Document counterexamples found, e.g.: `"search('grider') → [] on unfixed code; _prefilter_key='grider', _prefilter_indices=[]"`
  - Add tests to `tests/unit/test_fuzzy_search.py` under a new class `TestBugConditionTypoExpansion`
  - Mark task complete when test is written, run on unfixed code, and failure is documented
  - _Requirements: 1.1, 1.2, 1.3_

- [ ] 2. Write preservation property tests (BEFORE implementing fix)
  - **Property 2: Preservation** - Correctly-Spelled Queries Produce Unchanged Results (Pre-Fix Baseline)
  - **IMPORTANT**: Follow observation-first methodology — run UNFIXED code first to establish the baseline
  - Observe behavior on UNFIXED code for non-buggy inputs (queries where `isBugCondition` returns false, i.e., the literal substring pre-filter finds ≥ 1 candidate):
    - Observe: `search("hookah")` → record result IDs, scores, and ordering
    - Observe: `search("grinder")` → record result IDs, scores, and ordering
    - Observe: `search("lighter")` → record result IDs, scores, and ordering
    - Observe: `search("charcoal")` → record result IDs, scores, and ordering
  - Write property-based test using `hypothesis` `@given`:
    - `st.sampled_from` over known product name substrings that are guaranteed to be in `_prefilter_indices` (e.g. substrings of product names in `SAMPLE_PRODUCTS` with length ≥ 3, such as `"hook"`, `"grind"`, `"light"`, `"tobacco"`, `"vape"`, `"glass"`)
    - For each generated query, assert `NOT isBugCondition(normalize(q), norm_strs)` holds (pre-filter is non-empty), then assert results match the pre-recorded baseline
  - Write a second `hypothesis` property that generates random substrings of normalized product names (`st.text` filtered to substrings of actual names in the engine's `_normalized_strings`), verifying the pre-filter is non-empty for each, then asserting result IDs and ordering are unchanged
  - Verify ALL preservation tests PASS on UNFIXED code before implementing the fix (this confirms the baseline)
  - Add tests to `tests/unit/test_fuzzy_search.py` under a new class `TestPreservationPropertyTypoExpansion`
  - Mark task complete when tests are written, run on unfixed code, and all tests PASS (baseline confirmed)
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [ ] 3. Fix for typo-tolerant search — n-gram expansion fallback

  - [ ] 3.1 Add `NGRAM_SIZE` and `TYPO_NGRAM_UNION_THRESHOLD` constants to `config.py`
    - Insert after the existing `FULL_REBUILD_AFTER_N_INCREMENTALS` block or the `SEARCH_SOURCE_PRIORITY` block, under a new section comment `# ── Typo-tolerant search (n-gram expansion fallback) ──`
    - Add `NGRAM_SIZE = int(os.getenv("NGRAM_SIZE", "3"))` — character n-gram size; 3 (trigrams) is standard for single-char edit detection
    - Add `TYPO_NGRAM_UNION_THRESHOLD = int(os.getenv("TYPO_NGRAM_UNION_THRESHOLD", "2"))` — minimum matching n-gram buckets for a candidate to qualify; 2 is conservative for a 5-char query (3 trigrams, require 2 hits)
    - _Bug_Condition: isBugCondition(query_token, f_norm_strs) where prefilter_hits = 0_
    - _Requirements: 2.2_

  - [ ] 3.2 Initialize `_ngram_index` in `FuzzySearchEngine.__init__()`
    - Add `from config import NGRAM_SIZE, TYPO_NGRAM_UNION_THRESHOLD` to the existing `from config import (...)` block in `fuzzy_search.py`
    - In `__init__()`, add `self._ngram_index: Dict[str, Set[int]] = {}` alongside the existing `self._items`, `self._raw_strings`, and `self._normalized_strings` initializations
    - Import `Set` from `typing` if not already imported (check existing imports)
    - _Requirements: 2.2_

  - [ ] 3.3 Build `_ngram_index` in `FuzzySearchEngine.rebuild()`
    - After the `normalized_strings` list is fully constructed (before the CoW lock swap), add the n-gram index construction loop:
      ```python
      ngram_index: Dict[str, Set[int]] = {}
      for idx, norm_str in enumerate(normalized_strings):
          for j in range(len(norm_str) - NGRAM_SIZE + 1):
              gram = norm_str[j:j + NGRAM_SIZE]
              if gram not in ngram_index:
                  ngram_index[gram] = set()
              ngram_index[gram].add(idx)
      ```
    - Inside the `with self._lock:` CoW swap block, add `self._ngram_index = ngram_index` alongside the existing `self._items`, `self._raw_strings`, `self._normalized_strings`, and `self._last_built` assignments
    - _Bug_Condition: isBugCondition(query_token, f_norm_strs) where prefilter_hits = 0_
    - _Expected_Behavior: self._ngram_index maps each trigram to the set of product indices containing that trigram in their normalized name_
    - _Requirements: 2.2, 2.5_

  - [ ] 3.4 Rebuild `_ngram_index` in `FuzzySearchEngine.update_products_incremental()`
    - After the CoW swap in `update_products_incremental()`, rebuild `_ngram_index` from scratch on the merged corpus (same construction loop as in `rebuild()`)
    - Assign `self._ngram_index = ngram_index` under the lock alongside existing field updates
    - This keeps `_ngram_index` consistent with the live `_normalized_strings` after incremental updates
    - _Preservation: _ngram_index must remain consistent with _normalized_strings after incremental updates_
    - _Requirements: 2.6_

  - [ ] 3.5 Add module-level helper function `_ngram_expand()` to `fuzzy_search.py`
    - Add the function at module level (outside the class), before `FuzzySearchEngine` or near `blend_score` / `apply_boost`
    - Signature: `def _ngram_expand(query_n: str, ngram_index: Dict[str, Set[int]], ngram_size: int, min_hits: int) -> List[int]:`
    - Implementation (from design pseudocode):
      ```python
      from collections import defaultdict
      hit_counts: Dict[int, int] = defaultdict(int)
      for j in range(len(query_n) - ngram_size + 1):
          gram = query_n[j:j + ngram_size]
          for idx in ngram_index.get(gram, set()):
              hit_counts[idx] += 1
      return [idx for idx, count in hit_counts.items() if count >= min_hits]
      ```
    - Returns `[]` if `query_n` is too short to produce any n-grams (i.e., `len(query_n) < ngram_size`)
    - _Bug_Condition: isBugCondition(query_token, f_norm_strs) where prefilter_hits = 0_
    - _Expected_Behavior: returns candidate indices with >= min_hits matching trigrams to the query token_
    - _Requirements: 2.2, 2.5, 2.7_

  - [ ] 3.6 Insert typo fallback into `FuzzySearchEngine.search()`
    - Locate the existing block inside the `for term in query_terms:` loop:
      ```python
      if _prefilter_key and _index_size > 0:
          _prefilter_indices = [i for i, s in enumerate(f_norm_strs) if _prefilter_key in s]
          if len(_prefilter_indices) <= _MAX_PREFILTER:
              ...
      ```
    - Insert the typo fallback IMMEDIATELY after `_prefilter_indices` is computed (after the list comprehension, before the `<= _MAX_PREFILTER` check):
      ```python
      if len(_prefilter_indices) == 0:
          _prefilter_indices = _ngram_expand(
              query_n, self._ngram_index, NGRAM_SIZE, TYPO_NGRAM_UNION_THRESHOLD
          )
      ```
    - The expansion indices then flow naturally into the existing `if len(_prefilter_indices) <= _MAX_PREFILTER:` branch (fast path) or the `else:` branch (full scan, if expansion returns > 30% of index)
    - Do NOT modify the `<= _MAX_PREFILTER` branch, the `else` full-scan branch, or any other part of `search()`
    - Take a local snapshot of `self._ngram_index` at the top of `search()` alongside the existing snapshots of `self._items`, `self._raw_strings`, `self._normalized_strings` (for thread safety, matching the existing CoW pattern)
    - _Bug_Condition: isBugCondition(query_token, f_norm_strs) — len(_prefilter_indices) == 0_
    - _Expected_Behavior: for all inputs where isBugCondition holds and blend_score >= FUZZY_MIN_THRESHOLD, search() returns those products_
    - _Preservation: when isBugCondition returns false (pre-filter non-empty), search() is completely unaffected — the new branch is never entered_
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.6, 2.7, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8_

  - [ ] 3.7 Add unit tests for `_ngram_expand()` standalone and `rebuild()` n-gram index population
    - Test `_ngram_expand()` with a known `ngram_index` dict:
      - Build a minimal `ngram_index` manually for `"grinder"` → trigrams `{"gri": {0}, "rin": {0}, "ind": {0}, "nde": {0}, "der": {0}}`
      - Assert `_ngram_expand("grider", ngram_index, 3, 2)` returns `[0]` (4 of 4 query trigrams: `"gri"`, `"rid"` → miss, `"ide"` → miss, `"der"` → hit; must get ≥ 2 hits — check against actual trigrams of `"grider"`)
      - Assert `_ngram_expand("xzq", ngram_index, 3, 2)` returns `[]` (no matching trigrams)
      - Assert `_ngram_expand("ab", ngram_index, 3, 2)` returns `[]` (query too short for any trigram)
    - Test `rebuild()` populates `self._ngram_index` correctly:
      - After calling `engine.rebuild()` on the `fresh_engine` fixture, assert `engine._ngram_index` is not empty
      - Assert that `"hoo"` (from `"hookah"`) is a key in `engine._ngram_index`
      - Assert that `"gri"` (from `"grinder"`) is a key in `engine._ngram_index`
      - Assert that product index for `"Grinder Metal 4-Part"` appears in `engine._ngram_index["gri"]`
    - Test gibberish queries still return empty results after fix:
      - Assert `engine.search("xzqmwvb123")` returns `[]`
    - Add these tests to `tests/unit/test_fuzzy_search.py` under new classes `TestNgramExpand` and `TestRebuildNgramIndex`
    - _Requirements: 2.2, 2.5, 3.7_

  - [ ] 3.8 Add unit tests for typo query result recovery and all four edit types
    - Test typo queries return non-empty results on the FIXED engine:
      - Substitution: `engine.search("grider")` returns results including `"Grinder Metal 4-Part"` (missing `"n"`)
      - Deletion: `engine.search("lightr")` returns results including `"Lighter Windproof Torch"` (missing `"e"`)
      - Insertion: `engine.search("grinnder")` returns results including `"Grinder Metal 4-Part"` (extra `"n"`)
      - Transposition: `engine.search("hookha")` returns results including a hookah product (transposed `"a"` and `"h"`)
    - For each test, assert `len(results) > 0` and assert `result["fuzzy_score"] >= 50.0` for all returned results (threshold gate preserved)
    - Add tests to `tests/unit/test_fuzzy_search.py` under class `TestTypoRecoveryAfterFix`
    - _Bug_Condition: isBugCondition(query_token, f_norm_strs) — len(_prefilter_indices) == 0_
    - _Expected_Behavior: results contain the intended product with blend_score >= FUZZY_MIN_THRESHOLD (50.0)_
    - _Requirements: 2.1, 2.3, 2.4, 2.7_

  - [ ] 3.2 Verify bug condition exploration test now passes
    - **Property 1: Expected Behavior** - Typo Queries Return Matching Products (Post-Fix)
    - **IMPORTANT**: Re-run the SAME test from task 1 — do NOT write a new test
    - The test from task 1 encodes the expected behavior: `search(typo_query)` must return non-empty results for queries where a matching product exists with `blend_score >= 50.0`
    - When this test passes, it confirms the typo expansion path is working correctly
    - Run bug condition exploration test from step 1 on the FIXED code
    - **EXPECTED OUTCOME**: Test PASSES — `search("grider")`, `search("samsng")`, `search("grinnder")`, and `search("ligthr")` each return ≥ 1 result containing the intended matching product
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.7_

  - [ ] 3.3 Verify preservation tests still pass
    - **Property 2: Preservation** - Correctly-Spelled Queries Produce Identical Results (Post-Fix)
    - **IMPORTANT**: Re-run the SAME tests from task 2 — do NOT write new tests
    - Run ALL preservation property tests from step 2 on the FIXED code
    - **EXPECTED OUTCOME**: All preservation tests PASS — correctly-spelled queries (`"hookah"`, `"grinder"`, `"lighter"`, `"charcoal"`) produce results with the same product IDs, scores, and ordering as the pre-fix baseline
    - Confirm that `self._ngram_index` is never read when `_prefilter_indices` is non-empty (the new `if len(_prefilter_indices) == 0:` branch is never entered for normal queries)
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [ ] 4. Add property-based tests using `hypothesis`

  - [ ] 4.1 Fix property (PBT) — random single-char edits return the original product
    - **Property 1: Bug Condition** - Single-Char Edit Typos Recover the Original Product
    - Use `hypothesis` `@given` with a strategy that generates (product_name, edit_type, position) from the engine's known product list and applies a random single-char substitution, deletion, insertion, or transposition at a random position
    - Strategy: `st.sampled_from(engine._raw_strings)` combined with `st.sampled_from(["substitution", "deletion", "insertion", "transposition"])` and `st.integers(min_value=0)` for position
    - For each generated typo, assert that:
      1. `isBugCondition(normalize(typo), engine._normalized_strings)` is `True` (the typo actually triggers the bug condition — pre-filter finds 0 candidates)
      2. `len(engine.search(typo)) > 0` (the fixed engine returns results)
    - Note: not every single-char edit of a product name will score above threshold; the property should be conditioned on `blend_score(normalize(typo), normalize(product_name), product_name) >= FUZZY_MIN_THRESHOLD`; use `hypothesis.assume()` to skip cases below threshold
    - Add to `tests/unit/test_fuzzy_search.py` under class `TestPropertyBasedTypoFix`
    - _Requirements: 2.1, 2.2, 2.4, 2.7_

  - [ ] 4.2 Preservation property (PBT) — correctly-spelled substrings produce unchanged results
    - **Property 2: Preservation** - Correctly-Spelled Substrings Produce Identical Results
    - Use `hypothesis` `@given` with a strategy that generates a random substring of a product's normalized name (length ≥ 3), guaranteeing `isBugCondition` returns `false`
    - Strategy: `st.sampled_from(engine._normalized_strings)` then slice a substring of length `st.integers(min_value=3, max_value=len(name))`
    - For each generated correctly-spelled query:
      1. Verify `NOT isBugCondition(query, engine._normalized_strings)` — pre-filter is non-empty
      2. Assert results from the fixed engine have the same IDs and ordering as a reference snapshot taken on unfixed code (or compare against a re-call with the same query to verify idempotency)
    - Add to `tests/unit/test_fuzzy_search.py` under class `TestPropertyBasedPreservation`
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [ ] 4.3 Threshold property (PBT) — all results have `fuzzy_score >= FUZZY_MIN_THRESHOLD`
    - Use `hypothesis` `@given` with `st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=("Ll",)))` to generate arbitrary lowercase query strings
    - For each query, run `engine.search(query)` and assert that for ALL results `r`, `r["fuzzy_score"] >= 50.0`
    - This covers both the typo path and the normal path
    - Add to `tests/unit/test_fuzzy_search.py` under class `TestPropertyBasedThreshold`
    - _Requirements: 2.3, 3.6, 3.7_

  - [ ] 4.4 Schema property (PBT) — all result dicts contain required fields
    - Use `hypothesis` `@given` with `st.text(min_size=1, max_size=30)` for arbitrary queries
    - For each query, run `engine.search(query)` and assert that for ALL results `r`:
      - `"score"` in `r` and `r["score"]` is not None
      - `"fuzzy_score"` in `r` and `r["fuzzy_score"]` is not None
      - `"popularity_score"` in `r` and `r["popularity_score"]` is not None
      - `"click_score"` in `r` and `r["click_score"]` is not None
      - `"score_label"` in `r` and `r["score_label"]` is not None
      - `"expanded_from"` in `r` (value may be None — but key must be present)
    - Add to `tests/unit/test_fuzzy_search.py` under class `TestPropertyBasedSchema`
    - _Requirements: 3.8_

- [ ] 5. Checkpoint — Ensure all tests pass
  - Run the full unit test suite: `pytest tests/unit/test_fuzzy_search.py -v`
  - Confirm ALL of the following pass:
    - `TestBugConditionTypoExpansion` — the exploration tests from task 1 (now pass on fixed code)
    - `TestPreservationPropertyTypoExpansion` — preservation tests from task 2 (still pass)
    - `TestNgramExpand` — standalone `_ngram_expand()` unit tests
    - `TestRebuildNgramIndex` — `rebuild()` populates `_ngram_index` correctly
    - `TestTypoRecoveryAfterFix` — all four edit types (substitution, deletion, insertion, transposition) return non-empty results
    - `TestPropertyBasedTypoFix` — PBT fix property
    - `TestPropertyBasedPreservation` — PBT preservation property
    - `TestPropertyBasedThreshold` — PBT threshold gate property
    - `TestPropertyBasedSchema` — PBT result schema property
    - All pre-existing tests (`TestNormalize`, `TestBlendScore`, `TestApplyBoost`, `TestFuzzySearchEngineSearch`, `TestFuzzySearchEngineRebuild`, `TestCopyOnWrite`, `TestIncrementalUpdate`, etc.) still pass
  - Run integration tests to verify end-to-end behavior: `pytest tests/integration/ -v`
  - Ensure all tests pass; ask the user if questions arise

## Notes

- `hypothesis` must be available in the test environment (`pip install hypothesis`). Check `requirements.txt` and add it if missing.
- The `SAMPLE_PRODUCTS` fixture in `tests/conftest.py` includes `"Grinder Metal 4-Part"` (id 5) and `"Lighter Windproof Torch"` (id 6), which are the primary targets for typo queries in the exploration tests. It does not include a Samsung product — for the `"samsng"` test case, either add a Samsung product to the conftest fixture or use `"grider"` / `"ligthr"` as the representative test pair.
- Task 3 sub-steps 3.2 and 3.3 reuse the **same** test methods written in tasks 1 and 2 respectively — they are re-runs, not new tests.
- The `isBugCondition` helper used in PBTs should be implemented inline in tests as: `not any(query_token in s for s in engine._normalized_strings)`.
- Thread-safety for `_ngram_index` follows the existing CoW pattern: snapshot the reference at the top of `search()` before the lock is released, exactly like `f_items`, `f_norm_strs`, and `f_raw_strs` are already snapshotted.
