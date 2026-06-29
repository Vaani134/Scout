# Bugfix Requirements Document

## Introduction

The fuzzy search engine uses a two-stage pipeline: a literal substring pre-filter (Stage 1) followed by rapidfuzz scoring (Stage 2). Stage 1 discards every product whose normalized name does not contain the query token as an exact substring. Because a mistyped token (e.g. `"zappo"`, `"grider"`, `"samsng"`) is never a literal substring of the correct product name, those products are silently removed from the candidate set and never reach Stage 2. The fuzzy scorer therefore produces zero results for typo queries even when several products would score well above `FUZZY_MIN_THRESHOLD` (50.0) if they were evaluated.

The fix must widen the candidate set so that products with a high enough edit-distance similarity to the query token are included in Stage 2, without requiring a full O(N) `WRatio` scan on every query and without breaking existing exact/prefix/substring search behaviour.

---

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN a user submits a query whose normalized token is not a literal substring of any product name (e.g. `"zappo"`, `"grider"`, `"samsng"`, `"iphonn"`) THEN the system returns zero results, silently excluding all products that would have scored above `FUZZY_MIN_THRESHOLD` if fuzzy scoring had run.

1.2 WHEN the literal substring pre-filter (`_prefilter_key in s`) produces an empty index set for a typo query THEN the system skips `process.extract()` entirely and `fast_matches` is an empty list, so Pass 2 (blend re-score) is never executed for any product.

1.3 WHEN a typo query produces an empty `fast_matches` list THEN the system returns an empty result set for that query term even though products such as `"Zippo Lighter"` (for query `"zappo"`), `"Grinder Metal 4-Part"` (for query `"grider"`), or `"Samsung Galaxy"` (for query `"samsng"`) would each yield a `blend_score` above 50.0 if reached.

### Expected Behavior (Correct)

2.1 WHEN a user submits a query whose normalized token is not a literal substring of any product name but whose `blend_score` against at least one product exceeds `FUZZY_MIN_THRESHOLD` THEN the system SHALL include those products in the scored result set.

2.2 WHEN the literal substring pre-filter produces an empty (or near-empty) candidate set for a query token THEN the system SHALL apply a secondary edit-distance expansion — identifying candidate products whose normalized name shares sufficient character-level similarity with the query token — and include those candidates in Stage 2 scoring.

2.3 WHEN the secondary expansion produces a candidate set THEN the system SHALL still apply `blend_score` (Pass 2) to each candidate and filter out those that fall below `FUZZY_MIN_THRESHOLD`, preserving the existing threshold gate.

2.4 WHEN the fix is applied THEN the system SHALL return results for the following representative typo queries (blend_score > 50 against the matched product):
- `"zappo"` → products matching `"zippo"` (expected blend_score ≈ 80)
- `"grider"` → products matching `"grinder"` (expected blend_score ≈ 72)
- `"samsng"` → products matching `"samsung"` (expected blend_score ≈ 74)

2.5 WHEN the secondary expansion is triggered THEN the system SHALL NOT require hardcoded product names or manual typo dictionaries; the expansion logic SHALL derive candidates purely from the live in-memory index using generic string-similarity measures.

2.6 WHEN the fix is applied THEN it SHALL work for all engine instances — both per-DB engines and the global engine — because the fix is contained within `FuzzySearchEngine.search()`.

2.7 WHEN a typo involves a single-character substitution, deletion, insertion, or transposition THEN the system SHALL discover the affected product(s) via the expanded candidate set.

### Unchanged Behavior (Regression Prevention)

3.1 WHEN a user submits a query whose token IS already a literal substring of matching product names (normal, correctly-spelled queries such as `"hookah"`, `"grinder"`, `"lighter"`) THEN the system SHALL CONTINUE TO return the same results as before, with scores and ranking unaffected.

3.2 WHEN the literal substring pre-filter produces a non-empty candidate set within the existing `_MAX_PREFILTER` (30 % of index) limit THEN the system SHALL CONTINUE TO use the fast substring-filtered path as the primary candidate source.

3.3 WHEN the pre-filtered candidate set exceeds `_MAX_PREFILTER` (full-index fallback path) THEN the system SHALL CONTINUE TO fall back to a full `process.extract()` scan on the complete normalized string list, unchanged.

3.4 WHEN a query is too short to produce a valid pre-filter token (all tokens < 3 characters) THEN the system SHALL CONTINUE TO use the full `process.extract()` scan path, unchanged.

3.5 WHEN the synonym expansion system, `apply_synonyms()`, query expansion via `expand_query()`, or the `apply_boost()` / `_composite_score()` functions are invoked during a search THEN the system SHALL CONTINUE TO behave identically to the pre-fix implementation.

3.6 WHEN the fix is applied THEN `FUZZY_MIN_THRESHOLD` SHALL CONTINUE TO act as the final gate in Pass 2: any candidate — whether sourced from the substring pre-filter or the new typo expansion — whose `blend_score` falls below 50.0 SHALL be excluded from results.

3.7 WHEN the system processes a search for a query that genuinely has no matching products (e.g. gibberish strings like `"xzqmwvb123"`) THEN the system SHALL CONTINUE TO return zero results.

3.8 WHEN the fix is applied THEN the result schema (fields: `score`, `fuzzy_score`, `popularity_score`, `click_score`, `score_label`, `expanded_from`, optional `field_scores`) SHALL CONTINUE TO be present and correctly populated on every returned result.

---

## Bug Condition Pseudocode

**Bug Condition Function** — identifies queries that trigger the gap:

```pascal
FUNCTION isBugCondition(query_token, f_norm_strs)
  INPUT: query_token  — the longest normalized token from the user query (len >= 3)
         f_norm_strs  — list of normalized product name strings in the index
  OUTPUT: boolean

  // The bug fires when the literal substring pre-filter finds NO candidates
  prefilter_hits ← COUNT(s IN f_norm_strs WHERE query_token IN s)
  RETURN prefilter_hits = 0
END FUNCTION
```

**Property: Fix Checking** — for all buggy inputs, results must now be non-empty when good matches exist:

```pascal
FOR ALL (query, expected_product) WHERE
    isBugCondition(normalize(query), f_norm_strs)
    AND blend_score(normalize(query), normalize(expected_product.name), expected_product.name) >= FUZZY_MIN_THRESHOLD
DO
  results ← search'(query)           // search' = fixed implementation
  ASSERT ANY(r IN results WHERE r.name MATCHES expected_product.name)
END FOR
```

**Property: Preservation Checking** — for all non-buggy inputs, results must be identical:

```pascal
FOR ALL query WHERE NOT isBugCondition(normalize(query), f_norm_strs) DO
  ASSERT search(query) = search'(query)
END FOR
```
