"""
modules/autocomplete.py
-----------------------
Fast SQLite-backed autocomplete / search suggestions.

Ranking tiers (lower = better, sorted ascending)
-------------------------------------------------
1  product   — name starts with the full query      ("lap"     → "Laptop")
2  brand     — brand name starts with the query
3  category  — category name starts with the query
4  product   — any word in the name starts with the query  ("glass" → "Hookah Glass")
5  product   — name contains the query anywhere            ("lap"   → "Flip Laptop")

Within each tier results are ordered by name length (shorter first),
then alphabetically — so the most specific / shortest match surfaces first.

Cache backend
-------------
Redis is used when REDIS_URL is configured and reachable.
Falls back to in-memory OrderedDict (LRU + TTL) when Redis is unavailable.
Both backends expose the same _cache_get / _cache_put / invalidate interface
so the rest of the module is unaffected by which backend is active.

Redis key format:
    {REDIS_KEY_PREFIX}ac:{source_db_id}:{limit}:{normalized_query}
    e.g.  fzsearch:ac:1:10:hook
          fzsearch:ac:global:10:hook   (source_db_id=None)

TTL: 30 seconds (SETEX — Redis handles expiry natively).

In-memory fallback:
    OrderedDict with monotonic-clock TTL and LRU eviction.
    _CACHE_MAX entries max (default 500).
"""

import json
import re
import sys
import os
import threading
import time
from collections import OrderedDict
from typing import List, Dict, Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.database import get_connection

try:
    from rapidfuzz import fuzz, process as rf_process
    _RAPIDFUZZ_OK = True
except ImportError:
    _RAPIDFUZZ_OK = False

# ── Cache TTL and size limits ──────────────────────────────────────────────────
_CACHE_TTL: int = 30   # seconds

try:
    from config import MAX_AUTOCOMPLETE_CACHE_ENTRIES as _CACHE_MAX
except (ImportError, AttributeError):
    _CACHE_MAX = 500

# ── Redis setup ────────────────────────────────────────────────────────────────

try:
    import redis as _redis_lib
    _REDIS_AVAILABLE = True
except ImportError:
    _REDIS_AVAILABLE = False


def _init_redis():
    """
    Try to connect to Redis using REDIS_URL from config/env.
    Returns a connected redis.Redis client, or None on any failure.
    """
    if not _REDIS_AVAILABLE:
        print("[Autocomplete] redis-py not installed — using in-memory cache.")
        return None
    try:
        from config import REDIS_URL
    except ImportError:
        REDIS_URL = os.getenv("REDIS_URL", "")

    if not REDIS_URL or not REDIS_URL.strip():
        print("[Autocomplete] REDIS_URL not set — using in-memory cache.")
        return None

    try:
        client = _redis_lib.from_url(
            REDIS_URL.strip(),
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
        client.ping()
        print(f"[Autocomplete] Redis backend connected: {REDIS_URL.strip()}")
        return client
    except Exception as exc:
        print(f"[Autocomplete] Redis unavailable ({exc}) — using in-memory cache.")
        return None


_redis_client = _init_redis()


def _get_prefix() -> str:
    try:
        from config import REDIS_KEY_PREFIX
        return REDIS_KEY_PREFIX
    except (ImportError, AttributeError):
        return os.getenv("REDIS_KEY_PREFIX", "fzsearch:")


def _make_redis_key(key: tuple) -> str:
    """
    Build a namespaced Redis key from (normalized_query, limit, source_db_id).
    Example: fzsearch:ac:1:10:hook
    """
    normalized_query, limit, source_db_id = key
    db_part = str(source_db_id) if source_db_id is not None else "global"
    return f"{_get_prefix()}ac:{db_part}:{limit}:{normalized_query}"


# ── In-memory fallback cache ───────────────────────────────────────────────────
_mem_cache: OrderedDict = OrderedDict()
_mem_lock = threading.Lock()


# ── Unified cache interface ────────────────────────────────────────────────────

def _cache_get(key: tuple) -> Optional[List[Dict]]:
    """Return cached results for *key*, or None on miss / expiry."""
    # ── Redis path ─────────────────────────────────────────────────────────────
    if _redis_client is not None:
        try:
            raw = _redis_client.get(_make_redis_key(key))
            if raw is None:
                return None
            return json.loads(raw)
        except Exception as exc:
            print(f"[Autocomplete] Redis GET error: {exc}")
            return None

    # ── In-memory fallback ─────────────────────────────────────────────────────
    with _mem_lock:
        entry = _mem_cache.get(key)
        if entry is None:
            return None
        results, expiry = entry
        if time.monotonic() > expiry:
            del _mem_cache[key]
            return None
        _mem_cache.move_to_end(key)
        return results


def _cache_put(key: tuple, results: List[Dict]) -> None:
    """Store *results* under *key* with TTL."""
    # ── Redis path ─────────────────────────────────────────────────────────────
    if _redis_client is not None:
        try:
            _redis_client.setex(
                _make_redis_key(key),
                _CACHE_TTL,
                json.dumps(results, ensure_ascii=False),
            )
        except Exception as exc:
            print(f"[Autocomplete] Redis SET error: {exc}")
        return

    # ── In-memory fallback ─────────────────────────────────────────────────────
    expiry = time.monotonic() + _CACHE_TTL
    with _mem_lock:
        if key in _mem_cache:
            _mem_cache.move_to_end(key)
        _mem_cache[key] = (results, expiry)
        while len(_mem_cache) > _CACHE_MAX:
            _mem_cache.popitem(last=False)


def invalidate_autocomplete_cache() -> None:
    """
    Clear all autocomplete cache entries.
    Redis: deletes all keys matching the ac: prefix pattern.
    In-memory: clears the OrderedDict.
    Called after every successful sync.
    """
    if _redis_client is not None:
        try:
            pattern = f"{_get_prefix()}ac:*"
            keys = _redis_client.keys(pattern)
            if keys:
                _redis_client.delete(*keys)
                print(f"[Autocomplete] Redis: cleared {len(keys)} autocomplete key(s).")
        except Exception as exc:
            print(f"[Autocomplete] Redis CLEAR error: {exc}")
        return

    with _mem_lock:
        _mem_cache.clear()


# ── Helpers ────────────────────────────────────────────────────────────────────

def _normalize(text: str) -> str:
    """Lowercase and collapse whitespace."""
    return re.sub(r"\s+", " ", text.lower().strip())


def _word_starts_with(name: str, query_lower: str) -> bool:
    """
    Return True if any word inside *name* starts with *query_lower*
    but the full name does not start with it (that's tier 1 already).
    e.g. name="Hookah Glass", query="glass" → True
         name="Glass Pipe",   query="glass" → False (covered by tier 1)
    """
    name_lower = name.lower()
    # Skip if it's already a full-name prefix match
    if name_lower.startswith(query_lower):
        return False
    # Check each word boundary (space-separated tokens)
    for word in name_lower.split():
        if word.startswith(query_lower):
            return True
    return False


# ── Fetch helpers ──────────────────────────────────────────────────────────────

# How many rows to pull from DB per query before Python-side ranking.
# Over-fetching ensures the best items survive after dedup and re-ranking.
_DB_FETCH_MULTIPLIER = 5


def _fetch_products(conn, q_like: str, source_db_id: Optional[int], fetch_limit: int) -> list:
    """Fetch products whose name matches q_like (prefix or contains pattern)."""
    sql = """
        SELECT id, name, source_db_id
        FROM products
        WHERE name LIKE ? AND is_inactive = 0
    """
    params: list = [q_like]
    if source_db_id is not None:
        sql += " AND source_db_id = ?"
        params.append(int(source_db_id))
    sql += " ORDER BY length(name), name LIMIT ?"
    params.append(fetch_limit)
    return conn.execute(sql, tuple(params)).fetchall()


def _fetch_brands(conn, q_like: str, source_db_id: Optional[int], fetch_limit: int) -> list:
    """Fetch brands whose name matches q_like."""
    sql = """
        SELECT id, name, source_db_id
        FROM brands
        WHERE name LIKE ? AND deleted_at IS NULL
    """
    params: list = [q_like]
    if source_db_id is not None:
        sql += " AND source_db_id = ?"
        params.append(int(source_db_id))
    sql += " ORDER BY length(name), name LIMIT ?"
    params.append(fetch_limit)
    return conn.execute(sql, tuple(params)).fetchall()


def _fetch_categories(conn, q_like: str, source_db_id: Optional[int], fetch_limit: int) -> list:
    """Fetch categories whose name matches q_like."""
    sql = """
        SELECT id, name, source_db_id
        FROM categories
        WHERE name LIKE ? AND deleted_at IS NULL
    """
    params: list = [q_like]
    if source_db_id is not None:
        sql += " AND source_db_id = ?"
        params.append(int(source_db_id))
    sql += " ORDER BY length(name), name LIMIT ?"
    params.append(fetch_limit)
    return conn.execute(sql, tuple(params)).fetchall()


# ── Fuzzy fallback ─────────────────────────────────────────────────────────────

# Minimum WRatio score for a fuzzy fallback suggestion to be included.
_FUZZY_AC_THRESHOLD = 68

# Max product names to load from DB for fuzzy fallback matching.
# Kept small to stay fast; products are ordered by length so shorter/common names come first.
_FUZZY_POOL_LIMIT = 400


def _fetch_fuzzy_fallback(
    conn,
    query: str,
    source_db_id: Optional[int],
    limit: int,
) -> List[Dict]:
    """
    Fuzzy fallback: called when the normal prefix/contains queries return nothing.
    Loads a pool of product names from the DB and scores them with rapidfuzz WRatio.
    Returns up to `limit` results that score above _FUZZY_AC_THRESHOLD.
    """
    if not _RAPIDFUZZ_OK:
        return []

    sql = """
        SELECT id, name, source_db_id
        FROM products
        WHERE is_inactive = 0
    """
    params: list = []
    if source_db_id is not None:
        sql += " AND source_db_id = ?"
        params.append(int(source_db_id))
    sql += " ORDER BY length(name) LIMIT ?"
    params.append(_FUZZY_POOL_LIMIT)

    rows = conn.execute(sql, tuple(params)).fetchall()
    if not rows:
        return []

    query_lower = query.lower().strip()
    candidates  = [r["name"] for r in rows]

    # Use WRatio for typo-tolerant matching
    matches = rf_process.extract(
        query_lower,
        candidates,
        scorer=fuzz.WRatio,
        limit=limit,
        score_cutoff=_FUZZY_AC_THRESHOLD,
    )

    # matches: list of (name, score, index)
    results: List[Dict] = []
    seen: set = set()
    for name, score, idx in matches:
        key = ("product", name.lower())
        if key in seen:
            continue
        seen.add(key)
        row = rows[idx]
        results.append({
            "text": row["name"],
            "type": "product",
            "id":   row["id"],
            "source_db_id": row["source_db_id"],
            "priority": 6,  # below all normal tiers
            "fuzzy_score": round(score, 1),
        })

    # Sort by score descending
    results.sort(key=lambda x: -x.get("fuzzy_score", 0))
    return results[:limit]


# ── Public API ─────────────────────────────────────────────────────────────────

def get_suggestions(query: str, limit: int = 10, source_db_id: Optional[int] = 1) -> List[Dict]:
    """
    Return autocomplete suggestions for `query`.

    Ranking tiers (priority field, ascending = better):
        1 — product name starts with the query           ("lap" → "Laptop")
        2 — brand name starts with the query
        3 — category name starts with the query
        4 — any word in a product name starts with query ("glass" → "Hookah Glass")
        5 — product name contains the query anywhere     ("lap" → "Flip Laptop")

    Within each tier, shorter names rank first, then alphabetically.
    Results are deduplicated by (type, lowercase name) across all tiers.

    Results are served from the cache (Redis or in-memory) when available.
    Cache key: (normalised_query, limit, source_db_id).

    Each suggestion dict:
        text          — display text
        type          — "product" | "brand" | "category"
        id            — record id
        source_db_id  — originating database
        priority      — 1–5 (tier, see above)
    """
    query = query.strip()
    if not query or len(query) < 2:
        return []

    cache_key = (_normalize(query), limit, source_db_id)
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    query_lower     = query.lower()
    q_like_prefix   = query + "%"
    q_like_contains = "%" + query + "%"

    # Over-fetch so Python-side ranking has enough candidates after dedup.
    fetch_limit = limit * _DB_FETCH_MULTIPLIER

    conn = get_connection()
    results: List[Dict] = []
    seen: set = set()          # (type, name_lower) — dedup key

    try:
        # ── Tier 1: product names that start with the query ───────────────────
        for r in _fetch_products(conn, q_like_prefix, source_db_id, fetch_limit):
            key = ("product", r["name"].lower())
            if key not in seen:
                seen.add(key)
                results.append({
                    "text": r["name"], "type": "product",
                    "id": r["id"], "source_db_id": r["source_db_id"],
                    "priority": 1,
                })

        # ── Tier 2: brand names that start with the query ─────────────────────
        for r in _fetch_brands(conn, q_like_prefix, source_db_id, fetch_limit):
            key = ("brand", r["name"].lower())
            if key not in seen:
                seen.add(key)
                results.append({
                    "text": r["name"], "type": "brand",
                    "id": r["id"], "source_db_id": r["source_db_id"],
                    "priority": 2,
                })

        # ── Tier 3: category names that start with the query ──────────────────
        for r in _fetch_categories(conn, q_like_prefix, source_db_id, fetch_limit):
            key = ("category", r["name"].lower())
            if key not in seen:
                seen.add(key)
                results.append({
                    "text": r["name"], "type": "category",
                    "id": r["id"], "source_db_id": r["source_db_id"],
                    "priority": 3,
                })

        # ── Tier 4 & 5: contains matches on products ──────────────────────────
        # Fetch all contains matches (excludes prefix matches via NOT LIKE).
        for r in _fetch_products(conn, q_like_contains, source_db_id, fetch_limit):
            key = ("product", r["name"].lower())
            if key in seen:
                continue
            seen.add(key)
            # Promote to tier 4 if a word boundary starts with the query.
            tier = 4 if _word_starts_with(r["name"], query_lower) else 5
            results.append({
                "text": r["name"], "type": "product",
                "id": r["id"], "source_db_id": r["source_db_id"],
                "priority": tier,
            })

        # ── Tier 6: fuzzy fallback (typo tolerance) ───────────────────────────
        # Only runs when prefix + contains queries produced nothing — i.e. the
        # user typed a misspelling like "iphne" or "grdiner".
        # Uses rapidfuzz WRatio so 1–2 character errors are still caught.
        if not results:
            fuzzy_hits = _fetch_fuzzy_fallback(conn, query, source_db_id, limit)
            results.extend(fuzzy_hits)

    finally:
        conn.close()

    # ── Sort: tier first, then name length (shorter = more specific), then alpha
    results.sort(key=lambda x: (x["priority"], len(x["text"]), x["text"].lower()))

    final = results[:limit]
    _cache_put(cache_key, final)
    return final
