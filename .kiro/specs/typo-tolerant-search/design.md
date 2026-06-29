# Typo-Tolerant Search Bugfix Design

## Overview

The fuzzy search engine uses a two-stage pipeline: a C-level literal substring pre-filter (Stage 1) followed by rapidfuzz blend scoring (Stage 2). When a user submits a mistyped query token (e.g. `"zappo"`, `"grider"`, `"samsng"`), Stage 1 finds zero candidates because the typo is never a literal substring of any correct product name. With an empty candidate set, Stage 2 never runs, producing zero results even though multiple products would score above `FUZZY_MIN_THRESHOLD` if they were evaluated.

The fix adds a **typo-expansion fallback path** inside `FuzzySearchEngine.search()` that activates only when the literal substring pre-filter returns an empty candidate set. The expansion uses a **character n-gram inverted index** (`self._ngram_index`) built at `rebuild()` time to retrieve candidate indices in O(K × bucket_size) time, then feeds those candidates into the existing Pass 2 blend-score pipeline unchanged. Normal (correctly-spelled) queries whose pre-filter returns a non-empty set never touch this path, preserving all existing performance and result quality.

---

## Glossary

- **Bug_Condition (C)**: The pre-filter produces zero candidate indices for the query token — `len(_prefilter_indices) == 0`.
- **Property (P)**: For any query where C holds and at least one product's `blend_score` exceeds `FUZZY_MIN_THRESHOLD`, the fixed `search()` SHALL return those products in the result set.
- **Preservation**: Every search where C does NOT hold (pre-filter returns ≥ 1 candidate) must produce identical results before and after the fix.
- **`_prefilter_key`**: The longest normalized token from the query (length ≥ 3) used as the literal substring probe in Stage 1.
- **`_prefilter_indices`**: The list of product indices whose normalized name contains `_prefilter_key` as an exact substring.
- **`_ngram_index`**: A character trigram → `set[int]` inverted index stored on the engine instance, mapping each trigram to the set of product indices that contain it.
- **`NGRAM_SIZE`**: Length of each character n-gram used in the index (proposed constant: `3`).
- **`TYPO_NGRAM_UNION_THRESHOLD`**: Minimum number of matching n-gram buckets (out of total query n-grams) required before a candidate index is included via the typo path (proposed constant: `2`).
- **`FUZZY_MIN_THRESHOLD`**: Existing constant (`50.0`) — the minimum `blend_score` a candidate must reach to appear in results.
- **`_MAX_PREFILTER`**: `_index_size * 30 // 100` — existing 30% cap on the pre-filter candidate set.
- **`FuzzySearchEngine.search()`**: The main search entry-point in `modules/fuzzy_search.py`, lines ≈1290–1500.
- **`FuzzySearchEngine.rebuild()`**: Rebuilds the in-memory product index from SQLite; the proposed insertion point for `_ngram_index` construction.

---

## Bug Details

### Bug Condition

The bug manifests when a user's query token is not a literal substring of any product's normalized name. The `search()` method computes `_prefilter_key` (the longest normalized query token of length ≥ 3), then scans `f_norm_strs` for exact substring containment. Typo tokens (`"zappo"`, `"grider"`, `"samsng"`) are not substrings of their intended targets, so `_prefilter_indices` is empty. The existing code branches immediately to `process.extract()` on the empty sub-list, yielding zero `fast_matches`, and `candidates` is empty — Pass 2 never runs.

**Formal Specification:**

```
FUNCTION isBugCondition(query_token, f_norm_strs)
  INPUT: query_token  — the longest normalized token from the user query (len >= 3)
         f_norm_strs  — list of normalized product name strings in the index
  OUTPUT: boolean

  prefilter_hits ← COUNT(s IN f_norm_strs WHERE query_token IN s)
  RETURN prefilter_hits = 0
END FUNCTION
```

### Examples

| User query | `_prefilter_key` | Pre-filter hits | Expected product | Expected `blend_score` |
|---|---|---|---|---|
| `"zappo"` | `"zappo"` | 0 | `"Zippo Lighter"` | ≈ 80 |
| `"grider"` | `"grider"` | 0 | `"Grinder Metal 4-Part"` | ≈ 72 |
| `"samsng"` | `"samsng"` | 0 | `"Samsung Galaxy"` | ≈ 74 |
| `"iphonn"` | `"iphonn"` | 0 | `"iPhone Case"` | ≈ 70 |
| `"hookah"` | `"hookah"` | ≥ 1 | various hookah products | — (normal path, no bug) |

---

## Expected Behavior

### Preservation Requirements

**Unchanged Behaviors:**

- When a correctly-spelled query produces a non-empty `_prefilter_indices` set, `search()` SHALL continue to use the fast substring-filtered path as the primary candidate source without touching `_ngram_index`.
- When `_prefilter_indices` exceeds `_MAX_PREFILTER`, the existing full `process.extract()` fallback path SHALL remain unchanged.
- When a query token is shorter than 3 characters (no valid `_prefilter_key`), the existing full `process.extract()` path SHALL remain unchanged.
- `apply_synonyms()`, `apply_boost()`, `_composite_score()`, `expand_query()`, and all result-schema fields SHALL continue to behave identically to the pre-fix implementation.
- `FUZZY_MIN_THRESHOLD` (50.0) SHALL continue to gate every candidate regardless of which path sourced it.
- Gibberish queries that genuinely have no matching products SHALL continue to return zero results.

**Scope:**

All queries where `isBugCondition` returns `false` are completely unaffected by this fix. The `_ngram_index` is read-only at query time and never modifies search behavior unless the pre-filter returned exactly zero candidates.

---

## Hypothesized Root Cause

The single root cause is well-understood: the pre-filter gate is a **strict exact-substring test** with no edit-distance tolerance.

1. **Exact substring semantics**: Python's `_prefilter_key in s` requires `_prefilter_key` to appear verbatim inside `s`. A one-character substitution (`"grider"` vs. `"grinder"`) or deletion (`"samsng"` vs. `"samsung"`) defeats it completely.

2. **No fallback for empty pre-filter**: The existing code has two branches — `len(_prefilter_indices) <= _MAX_PREFILTER` (fast path) and the `else` (full-index scan). Neither branch handles the `len(_prefilter_indices) == 0` case specially — the fast path runs `process.extract()` on an empty list, yielding zero `fast_matches`.

3. **Stage 2 gated behind Stage 1**: Because `process.extract()` only runs on the `_prefilter_indices` subset, an empty subset means the `blend_score` function is never called for any product, even those that would score ≥ 50.

4. **No edit-distance signal in the pre-filter**: The pre-filter was designed as a pure performance optimization (C-level `in` operator), not as a recall gate. It implicitly assumes correctly-spelled queries, which is a valid optimization but leaves a correctness gap for typo inputs.

---

## Correctness Properties

Property 1: Bug Condition — Typo Queries Return Matching Products

_For any_ query token where the bug condition holds (`isBugCondition` returns `true`) and at least one product in the index has a `blend_score` ≥ `FUZZY_MIN_THRESHOLD` against that query token, the fixed `search()` function SHALL include at least one matching product in the returned result set.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.7**

Property 2: Preservation — Correctly-Spelled Queries Unchanged

_For any_ query where the bug condition does NOT hold (`isBugCondition` returns `false` — i.e. the literal substring pre-filter produces at least one candidate), the fixed `search()` function SHALL produce results with the same product IDs, scores, and ordering as the original `search()` function, preserving all existing result quality and performance characteristics.

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

Property 3: Threshold Gate Preserved

_For any_ query (typo or correctly-spelled), no product whose `blend_score` falls below `FUZZY_MIN_THRESHOLD` (50.0) SHALL appear in the result set, regardless of whether the product was sourced via the substring pre-filter path or the new n-gram typo-expansion path.

**Validates: Requirements 2.3, 3.6, 3.7**

Property 4: Result Schema Completeness

_For any_ non-empty result set returned by the fixed `search()` function, every result dict SHALL contain the fields `score`, `fuzzy_score`, `popularity_score`, `click_score`, `score_label`, and `expanded_from`, with all values correctly populated.

**Validates: Requirements 3.8**

---

## Fix Implementation

### Architecture

```
rebuild() time:
  ┌─────────────────────────────────────────────────────┐
  │  For each product i, normalized_string[i]:           │
  │    For each trigram t in sliding_window(norm[i], 3): │
  │      _ngram_index[t].add(i)                          │
  └─────────────────────────────────────────────────────┘

search() time (normal query — pre-filter non-empty):
  ┌────────────────────────────────────┐
  │  Stage 1: substring pre-filter     │  ← unchanged
  │  Stage 2: blend_score (Pass 2)     │  ← unchanged
  └────────────────────────────────────┘

search() time (typo query — pre-filter empty):
  ┌─────────────────────────────────────────────────────┐
  │  Stage 1: substring pre-filter → empty              │
  │  NEW: extract trigrams from query_n                  │
  │       union candidate sets from _ngram_index         │
  │       keep indices with hits >= TYPO_NGRAM_UNION_THRESHOLD
  │  Stage 2: blend_score (Pass 2) — unchanged pipeline │
  └─────────────────────────────────────────────────────┘
```

### Data Structure: `_ngram_index`

```
_ngram_index: Dict[str, Set[int]]

Key:   character trigram string, e.g. "gri", "rin", "ind", "nde", "der"
Value: set of product indices (positions in self._normalized_strings)
       that contain this trigram anywhere in their normalized name.

Example entries for "grinder":
  "gri" → {14, 892, 1203, ...}   (all products with "gri" in normalized name)
  "rin" → {14, 77, 892, ...}
  "ind" → {14, 33, 892, ...}
  "nde" → {14, 892, ...}
  "der" → {14, 55, 892, ...}
```

**Build time**: O(N × L) where N = number of products, L = average normalized string length.  
For N = 40,000 products, L ≈ 30 characters, L − 2 ≈ 28 trigrams per product → ~1.12M trigram insertions. At rebuild time this adds ~50–100ms to a full rebuild.

**Memory estimate**: Trigram vocabulary size ≈ 26³ = 17,576 possible trigrams (alphabet only). With real product names the active vocabulary is ~5,000–8,000 trigrams. Each set holds ~10–500 indices (integers). Total overhead ≈ 5,000 sets × average 50 indices × 28 bytes (CPython int) ≈ **~7 MB** added to engine memory. Acceptable given indexes are typically 40–100 MB already.

**Thread safety**: `_ngram_index` is replaced atomically as a whole reference at the end of `rebuild()` under `self._lock`, matching the existing CoW pattern for `_items`, `_raw_strings`, and `_normalized_strings`. Query-time reads snapshot the reference without holding the lock (same pattern as existing lists).

### New Config Constants (config.py)

```python
# ── Typo-tolerant search (n-gram expansion fallback) ──────────────────────────
# Size of character n-grams used in the inverted index for typo expansion.
# 3 (trigrams) is the standard choice: small enough to match single-char
# substitutions/deletions, large enough to avoid excessive false positives.
NGRAM_SIZE = int(os.getenv("NGRAM_SIZE", "3"))

# Minimum number of query n-gram buckets that must return a hit for a candidate
# to be included in the typo expansion set. Higher = fewer false positives.
# 2 is conservative: a typo token of length 5 has 3 trigrams; requiring 2 hits
# still catches single-char substitutions while excluding noise.
TYPO_NGRAM_UNION_THRESHOLD = int(os.getenv("TYPO_NGRAM_UNION_THRESHOLD", "2"))
```

### Insertion Point in `fuzzy_search.py`

**`rebuild()` method** — after the `normalized_strings` list is fully built, before the atomic CoW swap (approximately line 1260):

```python
# Build character n-gram inverted index for typo-tolerant candidate expansion.
# Replaces the old reference atomically together with items/raw/norm strings.
ngram_index: Dict[str, Set[int]] = {}
ngram_size = NGRAM_SIZE  # imported from config
for idx, norm_str in enumerate(normalized_strings):
    for j in range(len(norm_str) - ngram_size + 1):
        gram = norm_str[j:j + ngram_size]
        if gram not in ngram_index:
            ngram_index[gram] = set()
        ngram_index[gram].add(idx)

# CoW swap — add ngram_index alongside existing fields
with self._lock:
    self._items              = items
    self._raw_strings        = raw_strings
    self._normalized_strings = normalized_strings
    self._ngram_index        = ngram_index       # NEW
    self._last_built         = now
    self._incremental_update_count = 0
```

Also initialize `self._ngram_index: Dict[str, Set[int]] = {}` in `__init__`.

**`update_products_incremental()`** — rebuild `_ngram_index` from scratch on the merged corpus after the CoW swap. This keeps the index consistent after incremental updates. Since incremental updates are infrequent and bounded, this is acceptable.

**`search()` method — typo fallback insertion point** (inside the `for term in query_terms:` loop, after the existing `if _prefilter_key and _index_size > 0:` block):

```
CURRENT STRUCTURE:
  if _prefilter_key and _index_size > 0:
      _prefilter_indices = [i for i, s in enumerate(f_norm_strs) if _prefilter_key in s]
      if len(_prefilter_indices) <= _MAX_PREFILTER:
          _scan_strs = [f_norm_strs[i] for i in _prefilter_indices]
          _raw_matches = process.extract(...)      ← BUG: empty when _prefilter_indices == []
          fast_matches = [...]
      else:
          fast_matches = process.extract(...)      ← full scan
  else:
      fast_matches = process.extract(...)          ← short query full scan

AFTER FIX:
  if _prefilter_key and _index_size > 0:
      _prefilter_indices = [i for i, s in enumerate(f_norm_strs) if _prefilter_key in s]
      if len(_prefilter_indices) == 0:
          # ── NEW: typo expansion via n-gram index ──────────────────────────
          _prefilter_indices = _ngram_expand(query_n, self._ngram_index,
                                             NGRAM_SIZE, TYPO_NGRAM_UNION_THRESHOLD)
          # Fall through to the existing <= _MAX_PREFILTER branch below.
      if len(_prefilter_indices) <= _MAX_PREFILTER:
          ...  ← unchanged
      else:
          ...  ← unchanged (full scan if expansion returns > 30%)
  else:
      ...  ← unchanged
```

The typo expansion returns an index list that then flows naturally into the existing `<= _MAX_PREFILTER` check. If the expansion returns more than 30% of the index (extremely broad query), it falls through to the existing full-scan path — an additional safety net.

### Helper Function: `_ngram_expand`

```python
def _ngram_expand(
    query_n: str,
    ngram_index: Dict[str, Set[int]],
    ngram_size: int,
    min_hits: int,
) -> List[int]:
    """
    Return candidate product indices whose normalized name shares at least
    min_hits character n-grams with query_n.

    Algorithm (pseudocode):
      hit_counts ← defaultdict(int)
      FOR each n-gram gram IN sliding_window(query_n, ngram_size):
          FOR each index IN ngram_index.get(gram, empty_set):
              hit_counts[index] += 1
      RETURN [idx FOR idx, count IN hit_counts WHERE count >= min_hits]

    Complexity: O(K × B) where K = number of query n-grams ≈ len(query_n) - 2,
    B = average bucket size (number of products per trigram).
    For a 6-char query: K = 4 grams. Average bucket ≈ 50–200 products.
    Total: ~200–800 dict increments — negligible.
    """
```

### Algorithm Pseudocode (Full Typo Path)

```
FUNCTION search_typo_path(query_n, ngram_index, f_items, f_norm_strs, f_raw_strs,
                           ngram_size, min_hits, top_k)
  INPUT:  query_n       — normalized query token with typo
          ngram_index   — Dict[trigram → Set[product_index]] (built at rebuild time)
          f_*           — filtered product lists (post category/price filter)
          min_hits      — TYPO_NGRAM_UNION_THRESHOLD (default 2)
  OUTPUT: fast_matches — List[(text, score, index)] as expected by Pass 2

  // Step 1: extract n-grams from the (possibly typo) query token
  query_grams ← [query_n[j:j+ngram_size] FOR j IN range(len(query_n) - ngram_size + 1)]
  IF query_grams is EMPTY:
      RETURN []   // query too short for any n-gram

  // Step 2: count how many query n-grams each candidate index matches
  hit_counts ← defaultdict(int)
  FOR gram IN query_grams:
      FOR idx IN ngram_index.get(gram, {}):
          hit_counts[idx] += 1

  // Step 3: filter to candidates with >= min_hits
  expansion_indices ← [idx FOR idx, cnt IN hit_counts WHERE cnt >= min_hits]

  // Step 4: run partial_ratio pre-score on expansion candidates
  // (same as existing fast path — feeds into unchanged Pass 2)
  _scan_strs ← [f_norm_strs[i] FOR i IN expansion_indices]
  _raw_matches ← process.extract(
      query_n, _scan_strs,
      scorer=fuzz.partial_ratio,
      limit=top_k * 2,
      score_cutoff=FUZZY_MIN_THRESHOLD,
  )
  fast_matches ← [(text, score, expansion_indices[sub_idx])
                  FOR text, score, sub_idx IN _raw_matches]
  RETURN fast_matches

END FUNCTION
```

---

## Performance Analysis

### Normal Queries (pre-filter non-empty)

No change. The `_ngram_index` is not read. The only overhead is the one extra comparison `if len(_prefilter_indices) == 0:` — O(1), unmeasurable.

### Typo Queries (pre-filter empty — bug condition)

| Step | Cost |
|---|---|
| Extract query n-grams | O(Q) where Q = query token length ≈ 5–10 chars → 3–8 trigrams |
| Lookup & count in `_ngram_index` | O(K × B) — K = 3–8 grams, B = avg. bucket ≈ 50–200 → ~150–1,600 dict ops |
| Filter by `min_hits` | O(unique candidates) ≈ O(50–500) |
| `partial_ratio` pre-score | O(C × Q) where C = expansion candidates ≈ 50–500 |
| Pass 2 `blend_score` | O(F × Q) where F = `fast_matches` above threshold, typically < 50 |
| **Total** | **< 5ms estimated** for a 40k-product index |

### Worst Case

If an adversarial query generates many n-gram hits (very common trigrams like `"the"`, `"ing"`), the expansion set may exceed `_MAX_PREFILTER` (30% of index). In that case, the code falls through to the existing full `process.extract()` scan with `score_cutoff` — same cost as the current full-index fallback, already acceptable. The `TYPO_NGRAM_UNION_THRESHOLD = 2` filter reduces noise significantly in practice.

### Rebuild Overhead

N-gram index construction: O(N × L) ≈ O(40,000 × 28) = ~1.1M operations. Estimated ~80ms added to a full rebuild. Acceptable (rebuilds are async background operations).

### Memory

~7 MB additional for `_ngram_index` on a 40k-product index. Negligible relative to the full engine footprint (~50–150 MB).

---

## Testing Strategy

### Validation Approach

The testing strategy follows a two-phase approach: first, surface counterexamples that demonstrate the bug BEFORE implementing the fix (exploratory phase), then verify the fix works correctly (fix checking) and preserves existing behavior (preservation checking).

### Exploratory Bug Condition Checking

**Goal**: Surface counterexamples that demonstrate the bug BEFORE implementing the fix. Confirm the root cause: pre-filter produces zero candidates for typo tokens.

**Test Plan**: Build a `FuzzySearchEngine` on a controlled test index containing products like `"Zippo Lighter"`, `"Grinder Metal 4-Part"`, `"Samsung Galaxy Tab"`. Call `search()` with typo queries on the **unfixed** code and assert the results are empty (confirming the bug fires). Also log the `_prefilter_indices` length to verify it is zero.

**Test Cases**:

1. **Substitution test**: Query `"grider"` on index with `"Grinder Metal 4-Part"` (will return empty on unfixed code)
2. **Deletion test**: Query `"samsng"` on index with `"Samsung Galaxy Tab"` (will return empty on unfixed code)
3. **Transposition test**: Query `"ligthr"` on index with `"Lighter BIC"` (will return empty on unfixed code)
4. **Insertion test**: Query `"grinnder"` on index with `"Grinder Metal 4-Part"` (will return empty on unfixed code)

**Expected Counterexamples**:

- `search("grider")` returns `[]` on unfixed code despite `blend_score("grider", "grinder metal 4 part", ...) ≈ 72`
- Root cause confirmed: `_prefilter_key = "grider"`, `_prefilter_indices = []`

### Fix Checking

**Goal**: Verify that for all inputs where the bug condition holds, the fixed function produces the expected behavior.

**Pseudocode:**

```
FOR ALL (query, expected_product) WHERE
    isBugCondition(normalize(query), f_norm_strs)
    AND blend_score(normalize(query), normalize(expected_product.name), ...) >= FUZZY_MIN_THRESHOLD
DO
  results ← search_fixed(query)
  ASSERT len(results) > 0
  ASSERT ANY(r IN results WHERE normalize(r["name"]) contains key tokens of expected_product.name)
END FOR
```

### Preservation Checking

**Goal**: Verify that for all inputs where the bug condition does NOT hold, the fixed function produces the same result as the original function.

**Pseudocode:**

```
FOR ALL query WHERE NOT isBugCondition(normalize(query), f_norm_strs) DO
  ASSERT search_original(query) = search_fixed(query)
END FOR
```

**Testing Approach**: Property-based testing is recommended for preservation checking because:
- It generates many random correctly-spelled queries automatically
- It catches unexpected regressions across the full input domain
- It provides strong guarantees that the existing fast path is undisturbed

**Test Plan**: For the preservation property, use `hypothesis` to generate arbitrary strings that are substrings of existing product names (guaranteeing `isBugCondition` returns false), then compare fixed vs. original `search()` output.

**Test Cases**:

1. **Exact match preservation**: `search("grinder")` returns same results before and after fix
2. **Prefix match preservation**: `search("grip")` returns same results (if any products start with "grip")
3. **Multi-token preservation**: `search("metal grinder")` returns same results
4. **Short query preservation**: `search("aa")` uses full-scan path unchanged
5. **Broad query preservation**: Query with pre-filter hits > `_MAX_PREFILTER` still uses full scan

### Unit Tests

- Test `_ngram_expand()` standalone: given known `ngram_index`, assert correct expansion indices
- Test `rebuild()` populates `self._ngram_index` with correct trigram buckets
- Test `update_products_incremental()` keeps `_ngram_index` consistent
- Test typo queries (`"zappo"`, `"grider"`, `"samsng"`) return non-empty results on fixed engine
- Test all four edit distance types: substitution, deletion, insertion, transposition
- Test `TYPO_NGRAM_UNION_THRESHOLD`: verify min_hits=2 filters noise for very short queries
- Test gibberish `"xzqmwvb123"` still returns empty results after fix

### Property-Based Tests

- **Fix property (PBT)**: Generate random single-char edits (substitution/deletion/insertion/transposition) of product names from a known test index. Assert `search(typo)` returns the original product (or at least returns non-empty) for each generated typo, given `blend_score >= FUZZY_MIN_THRESHOLD`.
- **Preservation property (PBT)**: Generate random correctly-spelled substrings of product names. Assert `search_fixed(q) == search_original(q)` for all generated queries where `isBugCondition` is false.
- **Threshold property (PBT)**: For any query and any result in `search(query)`, assert `result["fuzzy_score"] >= FUZZY_MIN_THRESHOLD`.
- **Schema property (PBT)**: For any non-empty `search()` result, assert all required fields are present and non-None.

### Integration Tests

- Test full API flow: `GET /api/search?q=grider` returns HTTP 200 with non-empty `results` list after fix deployed
- Test both per-DB engine (`db_id=1`) and global engine (`db_id=all`) return results for typo queries
- Test that `suggestion` field in API response is correctly populated for typo queries (existing `get_query_suggestion` behavior)
- Test that `rebuild` endpoint (`POST /api/search/rebuild`) after fix produces a valid `_ngram_index`
- Test cache invalidation: rebuilt engine with new `_ngram_index` serves typo results correctly after cache clear
