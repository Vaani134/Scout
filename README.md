# Fuzzy Search

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.0%2B-white?logo=flask&logoColor=black)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple?logo=bootstrap&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3.x-lightgrey?logo=sqlite&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0%2B-blue?logo=mysql&logoColor=white)
![RapidFuzz](https://img.shields.io/badge/RapidFuzz-Latest-orange)
![License](https://img.shields.io/badge/License-MIT-green)
![Version](https://img.shields.io/badge/Version-1.0.0-brightgreen)
![Platform](https://img.shields.io/badge/Platform-Windows%2FLinux-lightgrey)
![Dark Mode](https://img.shields.io/badge/Dark_Mode-Supported-black)
![Multi Database](https://img.shields.io/badge/Multi_Database-Success-blue)
![Authentication](https://img.shields.io/badge/Authentication-Enabled-success)

Production-grade fuzzy product search platform built with Flask, SQLite, RapidFuzz, and optional MySQL sync sources.

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Features](#2-features)
3. [Project Architecture](#3-project-architecture)
4. [Folder Structure](#4-folder-structure)
5. [User Roles & Permission Matrix](#5-user-roles--permission-matrix)
6. [Complete Route Documentation](#6-complete-route-documentation)
7. [Authentication Flow](#7-authentication-flow)
8. [Multi-Database Architecture](#8-multi-database-architecture)
9. [Search Engine Internals](#9-search-engine-internals)
10. [Algorithms Used](#10-algorithms-used)
11. [Search Scoring Formula](#11-search-scoring-formula)
12. [Complete Workflow](#12-complete-workflow)
13. [Cache System](#13-cache-system)
14. [Analytics Module](#14-analytics-module)
15. [Activity Logging](#15-activity-logging)
16. [Database Sync Guide](#16-database-sync-guide)
17. [Image System](#17-image-system)
18. [Download Cart](#18-download-cart)
19. [Security](#19-security)
20. [Performance Optimizations](#20-performance-optimizations)
21. [Tech Stack](#21-tech-stack)
22. [Installation](#22-installation)
23. [Configuration](#23-configuration)
24. [Environment Variables](#24-environment-variables)
25. [Screenshots](#25-screenshots)
26. [FAQ](#26-faq)
27. [Troubleshooting](#27-troubleshooting)
28. [Credits](#28-credits)
29. [License](#29-license)
30. [Future Roadmap](#30-future-roadmap)

---

## 1. Project Overview

Most ERP systems are extremely poor at searching large product catalogs.

Scout provides:

- **Typo tolerant search**
- **Multi database search**
- **Analytics**
- **Synchronization**
- **Modern UI**

without requiring modifications to the original ERP databases.

Scout is named after the role of a scout—someone who explores, discovers, and finds exactly what is needed before anyone else. Our application does the same across multiple product databases, intelligently locating the most relevant products in seconds, even when the search query is incomplete or contains typos.

### Project Statistics

| Category | Count | Details |
|----------|-------|---------|
| **Python Modules** | 17 | Core search, sync, cache, analytics, and utility modules |
| **Route Files** | 5 | Auth, search, synonym, image search routes |
| **API Endpoints** | 20+ | RESTful endpoints for search, sync, auth, analytics |
| **Templates** | 15 | HTML templates for UI pages |
| **JavaScript Files** | 2 | Download cart, theme manager |
| **CSS Files** | 1 | Theme customization |
| **Database Tables** | 18 | SQLite schema with indexes |
| **User Roles** | 2 | Admin, User |
| **Search Modes** | 3 | Single-database, Global, Image |
| **Supported Databases** | 2 | MySQL (source), SQLite (cache) |
| **Cache Types** | 3 | Redis (optional), In-memory, Disk cache |
| **Analytics Modules** | 5 | Search history, top queries, zero-result, trending, click tracking |
| **Activity Modules** | 3 | Account, Search, Download logging |
| **Authentication Features** | 4 | Login, Signup, Logout, Session management |
| **Major Project Modules** | 8 | Fuzzy search, Sync manager, Cache manager, Analytics, Image search, Synonym suggester, Metrics, Settings manager |

### Key Capabilities

- **Fuzzy Search**: Advanced string matching using RapidFuzz with composite ranking
- **Multi-Database Support**: Sync multiple MySQL/ERP sources into isolated SQLite indexes
- **Global Search**: Search across all connected databases with source priority boosting
- **Image Search**: Upload images to find visually similar products
- **Synonym Management**: AI-powered synonym suggestions with admin approval workflow
- **Analytics**: Search history, trending queries, zero-result detection
- **Activity Logging**: Comprehensive audit trail for user actions
- **Download Cart**: Bulk product image collection with ZIP export
- **Role-Based Access**: Guest, User, and Admin roles with granular permissions
- **High Performance**: Multi-layer caching (disk, Redis, in-memory) with sub-100ms search latency

### Use Cases

- E-commerce product catalogs with typo-tolerant search
- Multi-warehouse inventory search across distributed databases
- Image-based product discovery
- Search analytics and catalog gap analysis
- Bulk image collection for marketing teams

---

## 2. Features

### Search Features
- **Fuzzy Matching**: Tolerates typos, partial matches, and word order variations
- **Composite Ranking**: Relevance-first scoring with popularity and click-rate signals
- **Autocomplete**: Fast prefix and contains matching with 30-second TTL cache
- **Query Expansion**: Synonym-based query rewriting (e.g., "hooka" → "hookah")
- **Did You Mean**: Automatic suggestions for low-confidence queries
- **Filtering**: Category, price range, and database filters
- **Sorting**: Score-based or alphabetical result ordering
- **Pagination**: Configurable page size (default 20, max 100)

### Multi-Database Features
- **Isolated Engines**: Per-database search indexes with scoped foreign keys
- **Global Search**: Unified search across all connected databases
- **Source Priority**: Boost results from preferred databases in global mode
- **Incremental Sync**: Dual-key cursor for gap-free incremental updates
- **Crash-Resume**: Automatic recovery from interrupted syncs via checkpoints
- **Row-Level Error Isolation**: Individual bad rows logged without aborting sync
- **Graceful Stop**: Clean shutdown via stop_requested flag

### Caching Features
- **Disk Cache**: Persistent gzip+pickle engine cache with 7-gate validation
- **Query Cache**: Redis-backed with automatic in-memory fallback
- **Autocomplete Cache**: TTL-based LRU cache (30 seconds, 500 entries)
- **Atomic Writes**: os.replace() for crash-safe cache file updates
- **Cache Invalidation**: Automatic clearing after successful syncs

### Analytics Features
- **Search History**: Per-query tracking with search_count and last_searched
- **Top Queries**: Most-frequently searched terms
- **Zero-Result Queries**: Catalog gap identification
- **Trending Queries**: Most-searched in rolling time window (default 24 hours)
- **Performance Metrics**: Latency percentiles (P50, P95, P99), cache hit rates

### Admin Features
- **Synonym Management**: Manual add/delete with hot-reload
- **AI Suggester**: Automatic synonym candidate generation from weak queries
- **Approval Workflow**: Pending suggestions review (approve/reject)
- **Database Management**: Add, update, remove MySQL connections
- **Sync Monitoring**: Real-time sync progress, logs, and error tracking
- **Cache Statistics**: Comprehensive cache and engine metrics

### User Features
- **Download Cart**: Client-side localStorage with max 500 items
- **ZIP Export**: Bulk image download with JSZip
- **Image Proxy**: Server-side CORS bypass for remote images
- **Activity History**: Personal search, download, and account activity logs
- **Profile Management**: View and update user information

### Security Features
- **bcrypt Password Hashing**: Secure password storage
- **Session-Based Auth**: Flask session management
- **Role-Based Access Control**: Decorator-based permission checks
- **Activity Audit Logging**: Comprehensive action tracking
- **CORS Protection**: Image proxy with domain allowlist
- **SQL Injection Prevention**: Parameterized queries throughout

---

## 2. Performance & Optimization

Scout implements multiple layers of performance optimization to ensure fast search responses and efficient resource utilization.

### Performance Benchmarks

| Feature | Optimization | Impact |
|---------|-------------|--------|
| **Search Response** | In-memory fuzzy search engine + composite ranking | Sub-100ms response times for typical queries |
| **Search Response** | Synonym caching (O(1) per query, no DB round-trip) | Eliminates database lookups during search |
| **Cold Startup** | Disk cache with gzip+pickle compression | <1s startup vs rebuilding from SQLite |
| **Warm Startup** | 7-gate cache validation (metadata, version, max_age, product_count, checksum) | Instant load when cache is valid |
| **Query Cache** | Redis backend with automatic in-memory fallback | High hit rate for repeated queries |
| **Autocomplete** | TTL-based LRU cache (30 seconds, 500 entries) | Fast suggestions without DB queries |
| **Database Sync** | Batch size of 2000 rows per sync | Reduces connection overhead, prevents timeouts |
| **Database Sync** | Fresh MySQL connection per batch | Avoids WinError 10054 idle-timeout disconnects |
| **Database Sync** | Dual-key cursor (updated_at + id) | Gap-free incremental sync, no missed rows |
| **Search Indexing** | Copy-on-write concurrency model | Thread-safe index updates without blocking reads |
| **Search Indexing** | Background auto-rebuild after 500 incrementals | Reclaims memory fragmentation automatically |
| **Pagination** | Configurable page size (default 20, max 100) | Controlled result sets, predictable performance |
| **Connection Pooling** | SQLite WAL journal mode | Improved concurrent read performance |
| **Image Loading** | CDN base URL + image proxy | Fast image delivery with CORS bypass |
| **Metrics Collection** | Rolling deque windows (P50, P95, P99) | Bounded memory, O(1) append operations |

### Cache Architecture

Scout employs a multi-tier caching strategy:

1. **Engine Disk Cache**: Persistent gzip+pickle serialization of in-memory search indexes
   - Validated against 7 gates before loading
   - Atomic writes using os.replace() for crash safety
   - Per-slot threading locks for thread safety

2. **Query Result Cache**: Redis-backed with in-memory fallback
   - SHA-256 deterministic keys for search parameters
   - Native TTL support in Redis mode
   - LRU eviction in in-memory mode (1000 entries max)

3. **Autocomplete Cache**: TTL-based caching with 30-second expiration
   - Redis or in-memory OrderedDict backend
   - Automatic invalidation after successful syncs

### Search Performance

The fuzzy search engine is optimized for relevance and speed:

- **3-Algorithm Blend**: token_set_ratio (0.5), WRatio (0.3), partial_ratio (0.2)
- **Fuzzy Threshold Gate**: Products below score 70 excluded entirely
- **Composite Ranking**: Relevance-first with popularity/click tie-breaking
- **Score Boosting**: Exact match (+20), starts-with (+10), substring (+10)

### Sync Performance

Multi-database synchronization is optimized for production environments:

- **Batch Processing**: 2000 rows per batch balances throughput and timeout risk
- **Incremental Sync**: Dual-key cursor ensures no rows are missed
- **Error Isolation**: Bad rows logged individually without aborting sync
- **Crash Recovery**: Checkpoint-based resume from last processed position
- **Graceful Stop**: Clean shutdown via stop_requested flag

---

## 3. Engineering Decisions & Technology Choices

This section explains the rationale behind major technology and architectural decisions in Scout.

### Flask

**Problem Solved**
Need a lightweight, flexible web framework to serve both UI pages and RESTful API endpoints for search, sync, and authentication.

**Why Chosen**
- Lightweight and minimal overhead compared to full-stack frameworks
- Blueprint architecture enables clean separation of concerns (auth, search, synonym, image search routes)
- Built-in development server and easy deployment with Gunicorn
- Extensive ecosystem and community support
- Session management built-in for authentication

**Alternatives Considered**
- Django: Too heavyweight for this use case, includes ORM and admin panel not needed
- FastAPI: Excellent for APIs but less mature for server-side rendering with templates
- Express.js: Would require rewriting entire Python backend in JavaScript

**Trade-offs**
- Less built-in features than Django, but more flexibility
- Manual routing and middleware configuration required
- Excellent balance between simplicity and extensibility

### SQLite / MySQL

**Problem Solved**
Need a fast local cache for search operations while maintaining compatibility with existing ERP MySQL databases as data sources.

**Why Chosen**
- **SQLite (Local Cache)**: Embedded, zero-configuration, file-based database ideal for local caching
  - WAL journal mode for better concurrent read performance
  - No external server dependency, simplifies deployment
  - Fast read operations for search queries
- **MySQL (Source)**: Most common database in ERP systems
  - Direct compatibility with existing business systems
  - PyMySQL provides pure Python MySQL client
  - Well-understood replication and backup strategies

**Alternatives Considered**
- PostgreSQL: More advanced features but heavier and less common in legacy ERPs
- MongoDB: No SQL, would require schema migration from existing systems
- Redis as primary database: Not suitable for complex relational queries and joins

**Trade-offs**
- SQLite has limited write concurrency (single writer), but read-heavy workload fits perfectly
- MySQL requires external server maintenance, but unavoidable for ERP integration
- Dual-database architecture adds sync complexity, but provides isolation and performance benefits

### RapidFuzz

**Problem Solved**
Need fast, accurate fuzzy string matching to handle typos, misspellings, and partial matches in product search queries.

**Why Chosen**
- Significantly faster than the original fuzzywuzz library (Rust-based C extensions)
- Lower memory footprint due to optimized algorithms
- Provides multiple scoring algorithms (token_set_ratio, WRatio, partial_ratio) for composite ranking
- Active development and maintenance
- Pure Python fallback when C extensions unavailable

**Alternatives Considered**
- fuzzywuzz: Slower performance, deprecated in favor of RapidFuzz
- Levenshtein distance: Too simplistic, doesn't handle word order or partial matches well
- Elasticsearch: Overkill for single-application search, adds infrastructure complexity

**Trade-offs**
- External dependency adds to deployment complexity
- Requires C compiler for optimal performance (but has pure Python fallback)
- Significant performance gain (10-100x faster) justifies the dependency

### Bootstrap

**Problem Solved**
Need a responsive, modern UI framework that works across devices without requiring a complex build pipeline.

**Why Chosen**
- Widely used with extensive documentation and community resources
- Responsive grid system works out-of-the-box
- Comprehensive component library (modals, dropdowns, forms, cards)
- Bootstrap Icons provide consistent iconography
- CDN-based delivery eliminates build step
- Dark mode support via custom CSS overrides

**Alternatives Considered**
- Tailwind CSS: Requires build pipeline, steeper learning curve
- Material UI: React-specific, would require framework rewrite
- Bulma: Smaller ecosystem, fewer components

**Trade-offs**
- Larger CSS bundle size compared to utility-first frameworks
- Opinionated design system requires overrides for custom styling
- Faster development time outweighs bundle size concerns for this use case

### JavaScript (Vanilla)

**Problem Solved**
Need dynamic client-side functionality (download cart, theme manager) without introducing framework complexity.

**Why Chosen**
- No build step required, works directly in browser
- Universal browser support without transpilation
- Lightweight for specific interactive features
- localStorage API for client-side persistence
- JSZip library for ZIP file generation

**Alternatives Considered**
- React/Vue: Overkill for simple interactive features, requires build pipeline
- TypeScript: Adds type safety but requires compilation step
- jQuery: Legacy, declining usage, larger bundle size

**Trade-offs**
- Less type safety than TypeScript
- Manual DOM manipulation required
- Simplicity and zero build step justify vanilla approach

### Session Authentication

**Problem Solved**
Need secure user authentication with role-based access control without OAuth complexity.

**Why Chosen**
- Flask built-in session management with secure cookie signing
- bcrypt for password hashing (industry standard)
- Session-based auth simpler than JWT for server-rendered apps
- Role-based access control via decorator pattern
- No external authentication service dependency

**Alternatives Considered**
- JWT: Stateless but adds token management complexity
- OAuth 2.0: Overkill for internal application, requires external provider
- HTTP Basic Auth: Insecure, no role-based support

**Trade-offs**
- Session storage scales less horizontally than stateless JWT
- Requires server-side session storage (Flask handles this)
- Simpler implementation and adequate for single-server deployment

### Cache System (Multi-Tier)

**Problem Solved**
Need multiple caching layers to optimize different performance bottlenecks (search results, autocomplete, engine indexes).

**Why Chosen**
- **Engine Disk Cache**: Persistent gzip+pickle serialization for fast cold starts
  - 7-gate validation ensures cache integrity
  - Atomic writes prevent corruption
- **Query Result Cache**: Redis-backed with in-memory fallback
  - SHA-256 deterministic keys for consistent caching
  - Automatic fallback ensures reliability
- **Autocomplete Cache**: TTL-based LRU cache for fast suggestions
  - 30-second TTL balances freshness and performance

**Alternatives Considered**
- Memcached: Similar to Redis but less feature-rich
- Single cache layer: Cannot optimize different use cases effectively
- No caching: Unacceptable performance for production use

**Trade-offs**
- Cache invalidation complexity (automatic after syncs)
- Redis adds infrastructure dependency (but optional with fallback)
- Multi-tier design adds complexity but provides significant performance gains

### Multi-Database Architecture

**Problem Solved**
Need to search across multiple ERP databases while maintaining data isolation and enabling unified global search.

**Why Chosen**
- Per-database search engines with scoped foreign keys prevent ID collisions
- Global search mode with source priority boosting for relevance
- Dual-key cursor (updated_at + id) for gap-free incremental sync
- Checkpoint-based crash recovery for long-running syncs
- Row-level error isolation prevents single bad rows from aborting sync

**Alternatives Considered**
- Single database: Cannot support multiple ERPs
- Federated database: Complex setup, performance issues
- API-based integration: Slower, dependent on external system availability

**Trade-offs**
- Increased sync complexity with multiple databases
- Memory usage scales with number of databases
- Enables core use case (multi-ERP search) justifying complexity

### Pagination

**Problem Solved**
Need to handle large result sets efficiently without overwhelming the UI or database.

**Why Chosen**
- Configurable page size (default 20, max 100) balances UX and performance
- Server-side pagination reduces data transfer
- Consistent with REST API best practices
- Predictable performance regardless of total result count

**Alternatives Considered**
- Infinite scroll: Complex state management, harder to navigate
- Load all results: Unacceptable performance for large catalogs
- Cursor-based pagination: More complex to implement

**Trade-offs**
- Additional round-trips for navigation
- Simpler implementation and better UX than alternatives

### Disk Cache (Engine Persistence)

**Problem Solved**
Need fast application startup without rebuilding search indexes from SQLite on every restart.

**Why Chosen**
- Gzip+pickle compression reduces disk space and load time
- 7-gate validation ensures cache integrity and freshness
- Atomic writes using os.replace() prevent corruption
- Per-slot threading locks for thread safety
- <1s startup vs minutes for full rebuild

**Alternatives Considered**
- No persistence: Unacceptable cold start times
- JSON serialization: Slower, larger files
- Database-backed cache: Adds complexity, slower

**Trade-offs**
- Cache invalidation complexity when schema changes
- Disk space usage (mitigated by compression and size limits)
- Massive performance improvement justifies complexity

### Redis (Optional)

**Problem Solved**
Need a distributed cache backend for horizontal scalability and improved cache hit rates.

**Why Chosen**
- Automatic in-memory fallback ensures reliability
- Native TTL support simplifies cache management
- SHA-256 namespaced keys prevent collisions
- Optional dependency (works without Redis)
- Industry-standard with excellent performance

**Alternatives Considered**
- Memcached: Less feature-rich, no native TTL
- In-memory only: Not scalable across multiple instances
- No caching: Unacceptable performance for production

**Trade-offs**
- Adds infrastructure dependency (but optional)
- Requires network configuration in production
- Automatic fallback makes it a low-risk optimization

---

## 4. Architecture Design Decisions

This section documents the high-level architectural decisions that shape Scout's design, explaining the rationale, benefits, and trade-offs of each choice.

### 1. Multi-Database Architecture

**Decision**
Support multiple independent MySQL/ERP source databases, each synced to isolated SQLite indexes, with optional unified global search across all sources.

**Reason**
Enterprise environments often have product data distributed across multiple ERP systems (e.g., separate databases for different regions, business units, or legacy systems). Users need to search across all sources without requiring database consolidation or migration.

**Benefit**
- Enables search across distributed ERP systems without modifying source databases
- Isolated indexes prevent data corruption between sources
- Per-database sync status and error tracking simplify troubleshooting
- Source priority boosting allows relevance tuning per business needs

**Trade-off**
- Increased sync complexity with multiple database connections
- Memory usage scales linearly with number of databases
- Requires ID scoping to prevent foreign key collisions across sources

### 2. Separate Search Engines Per Database

**Decision**
Maintain independent FuzzySearchEngine instances for each source database, plus a separate global engine for unified search.

**Reason**
Each database may have different product catalogs, schemas, or update frequencies. Separate engines ensure that sync failures, cache invalidations, or rebuilds in one database do not affect search availability for others.

**Benefit**
- Fault isolation: one database's issues don't impact others
- Independent cache invalidation per database
- Per-database rebuild without full system downtime
- Scoped foreign keys prevent ID collisions across databases

**Trade-off**
- Higher memory usage (one engine per database + global engine)
- Increased complexity in engine lifecycle management
- Duplicate indexing overhead for products in multiple sources

### 3. Global Search Engine

**Decision**
Maintain a dedicated global search engine that aggregates products from all connected databases, in addition to per-database engines.

**Reason**
Users often don't know which database contains a specific product. Global search provides a unified experience while maintaining the ability to filter by source when needed.

**Benefit**
- Single search interface for all products across all ERPs
- Source priority boosting enables business-driven relevance tuning
- Simplified user experience without requiring database selection
- Consistent ranking across all sources with composite scoring

**Trade-off**
- Additional memory for global engine index
- Sync complexity: global engine rebuild requires all databases to be synced
- Larger result sets may require more aggressive filtering

### 4. Cache Layer

**Decision**
Implement a multi-tier cache system (engine disk cache, query result cache, autocomplete cache) with Redis backend and automatic in-memory fallback.

**Reason**
Search operations are read-heavy and repetitive. Caching eliminates redundant computation, reduces database load, and provides sub-100ms response times for common queries.

**Benefit**
- Sub-100ms response times for cached queries
- Reduced database load for repeated searches
- Fast cold starts with persistent engine cache (<1s vs minutes)
- Automatic fallback ensures reliability if Redis unavailable

**Trade-off**
- Cache invalidation complexity (automatic after syncs)
- Redis adds infrastructure dependency (optional with fallback)
- Stale cache risk if invalidation logic has bugs

### 5. Session Authentication

**Decision**
Use Flask session-based authentication with secure cookie signing rather than stateless JWT tokens.

**Reason**
Scout is a server-rendered application with traditional page navigation. Session-based auth is simpler to implement, provides built-in CSRF protection, and integrates seamlessly with Flask's template rendering.

**Benefit**
- Simpler implementation than JWT with token refresh logic
- Built-in CSRF protection via Flask session
- Server-side session storage enables immediate revocation
- No client-side token management complexity

**Trade-off**
- Less horizontal scalability than stateless JWT (session storage required)
- Server memory usage scales with active sessions
- Not suitable for distributed multi-server deployments without session sharing

### 6. Role-Based Access Control

**Decision**
Implement role-based access control (RBAC) with two roles (admin, user) using decorator-based permission checks.

**Reason**
Different users need different capabilities: admins require sync management, synonym approval, and analytics access, while regular users only need search and download functionality. RBAC provides a clean separation without complex permission matrices.

**Benefit**
- Clear separation of administrative and user features
- Decorator pattern makes permission checks explicit and maintainable
- Simple to extend with additional roles if needed
- Audit trail via activity logging per role

**Trade-off**
- Limited granularity compared to permission-based systems
- Adding new roles requires code changes (not data-driven)
- Two-role system may be insufficient for complex organizations

### 7. Local Cache Instead of External Search Engine

**Decision**
Build an in-memory fuzzy search engine with SQLite backing instead of using external search engines like Elasticsearch or Solr.

**Reason**
ERP integration requires minimal infrastructure changes. External search engines add deployment complexity, require additional services, and may not integrate cleanly with existing ERP database schemas. Local cache provides sufficient performance for typical catalog sizes.

**Benefit**
- Zero additional infrastructure (no separate search service)
- Simpler deployment and operations
- Direct integration with SQLite sync pipeline
- Sufficient performance for catalogs up to hundreds of thousands of products

**Trade-off**
- Limited scalability compared to distributed search engines
- Single point of failure (no built-in replication)
- Less advanced features (faceting, aggregations, geo-search)
- Memory-bound performance for very large catalogs

### 8. Flask Monolithic Architecture

**Decision**
Deploy Scout as a single monolithic Flask application rather than microservices or serverless functions.

**Reason**
Scout's functionality is cohesive (search, sync, analytics, auth) and doesn't have natural service boundaries. Monolithic architecture simplifies development, testing, and deployment for a small team while providing sufficient performance for the target use case.

**Benefit**
- Simpler development and debugging (single codebase)
- Easier deployment (single artifact, single process)
- No inter-service communication overhead or complexity
- Lower operational overhead (no service mesh, API gateway)

**Trade-off**
- Limited independent scaling per component
- Single point of failure for entire application
- Technology choices apply globally (can't mix frameworks)
- May require refactoring if scaling needs change significantly

---

## 5. Challenges & Solutions

This section documents the real engineering challenges encountered during Scout's development and the solutions implemented to address them.

### 1. Multi-Database Synchronization

**Challenge**
Synchronizing data from multiple independent MySQL/ERP databases into a unified SQLite cache without missing rows, corrupting data, or causing conflicts between sources.

**Problem**
- Single-column cursor (WHERE id > last_id) misses rows that share an updated_at boundary with the resume point
- Long-running syncs encounter WinError 10054 idle-timeout disconnects on Windows
- A single bad row can abort the entire sync operation
- No mechanism to resume from interruption points

**Implementation Solution**
- **Dual-key cursor**: `WHERE (updated_at > %s OR (updated_at = %s AND id > %s)) ORDER BY updated_at, id` ensures gap-free incremental sync
- **Fresh connection per batch**: Opens new MySQL connection every 2000 rows to prevent idle-timeout disconnects
- **Row-level error isolation**: Each row upserted in try/except block, bad rows logged to sync_errors table and skipped
- **Checkpoint-based recovery**: sync_checkpoints table records (updated_at, id) after every batch for crash-resume
- **Graceful stop mechanism**: stop_requested flag checked before each batch, saves checkpoint on exit

**Result**
- Gap-free incremental sync even with millions of rows
- Single bad rows never abort entire sync operation
- Automatic recovery from crashes or graceful stops
- Production-safe syncs with minimal data loss risk

### 2. Maintaining Search Consistency

**Challenge**
Ensuring search results remain consistent across multiple databases and after sync operations, without serving stale or incomplete data.

**Problem**
- Sync operations can leave indexes in inconsistent state if interrupted
- Multiple databases may have overlapping product IDs
- Global search requires consistent ranking across sources
- Cache may serve stale results after data changes

**Implementation Solution**
- **Per-database engines**: Independent FuzzySearchEngine instances with scoped foreign keys prevent cross-database ID collisions
- **ID scoping**: Foreign keys multiplied by 1_000_000_000 + source_db_id to ensure uniqueness
- **Global engine rebuild**: Only triggered after successful full sync completion, never after partial/incremental syncs
- **Automatic cache invalidation**: Search cache cleared after successful syncs
- **7-gate cache validation**: Disk cache validated against metadata, version, max_age, product_count, and checksum before loading

**Result**
- Fault isolation: one database's sync issues don't affect others
- No stale search results after data changes
- Consistent ranking across all sources with priority boosting
- Reliable search availability even during sync operations

### 3. Cache Invalidation

**Challenge**
Ensuring cached search results, autocomplete suggestions, and engine indexes are invalidated when source data changes, without manual intervention.

**Problem**
- Multiple cache layers (engine disk cache, query result cache, autocomplete cache)
- Cache may serve stale results if invalidation logic has bugs
- Manual cache clearing is error-prone and forgettable
- Cache invalidation timing is critical for data consistency

**Implementation Solution**
- **Automatic invalidation after syncs**: Search cache cleared automatically after successful sync completion
- **7-gate validation**: Disk cache validated against metadata.json, cache_version, schema_version, max_age, product_count, file existence, and SHA-256 checksum
- **TTL-based expiration**: Autocomplete cache uses 30-second TTL with LRU eviction
- **Atomic writes**: os.replace() for crash-safe cache file updates prevents partial file corruption
- **Version-based forcing**: CACHE_VERSION increment forces all cached engine indexes to rebuild

**Result**
- Zero manual cache management required
- Stale cache risk eliminated through multi-layer validation
- Crash-safe cache updates prevent corruption
- Automatic cache clearing after data changes

### 4. Duplicate Product Handling

**Challenge**
Handling products that exist in multiple source databases with identical IDs, preventing foreign key collisions and data corruption.

**Problem**
- Same product ID may exist in multiple ERP databases
- Foreign key references become ambiguous across databases
- Product metrics and click tracking need per-database isolation
- Global search requires deduplication while preserving source information

**Implementation Solution**
- **ID scoping multiplier**: Foreign keys transformed as `scoped_id = source_db_id * 1_000_000_000 + original_id`
- **UNIQUE constraints**: `UNIQUE(product_id, source_db_id)` in product_metrics and related tables
- **Source tracking**: All product data includes source_db_id for traceability
- **Scoped foreign keys**: References use scoped IDs to prevent cross-database collisions
- **Global search deduplication**: Results include source_db_id for identification

**Result**
- No foreign key collisions across databases
- Per-database isolation for metrics and analytics
- Clear product provenance in search results
- Safe multi-database operations without data corruption

### 5. Search Ranking

**Challenge**
Balancing fuzzy match relevance with popularity and click-through data to provide the most useful results without allowing popular but irrelevant products to dominate.

**Problem**
- Pure fuzzy matching misses user behavior signals
- Pure popularity ranking returns irrelevant products
- Need to balance relevance with engagement metrics
- Prevent popular-but-less-relevant products from outranking better matches

**Implementation Solution**
- **3-algorithm blend**: token_set_ratio (0.5), WRatio (0.3), partial_ratio (0.2) for comprehensive fuzzy scoring
- **Fuzzy threshold gate**: Products below score 70 excluded entirely before composite ranking
- **Tie-band logic**: When fuzzy scores differ by ≤10 points, apply composite formula: `0.85 × fuzzy + 0.10 × popularity + 0.05 × click_rate`
- **Clear winner rule**: When fuzzy scores differ by >10 points, fuzzy score wins outright (popularity ignored)
- **Score boosting**: Exact match (+20), starts-with (+10), substring (+10) on top of blend score

**Result**
- Irrelevant products never appear regardless of popularity
- Clearly more relevant products always rank above less relevant ones
- Popularity and clicks only break ties between equally relevant products
- Relevance-first ranking aligns with user expectations

### 6. Fuzzy Matching

**Challenge**
Fast, accurate fuzzy string matching that handles typos, misspellings, partial matches, and word order variations without excessive computational overhead.

**Problem**
- Traditional Levenshtein distance too simplistic for product names
- Need to handle word order variations and partial matches
- Performance critical for sub-100ms response times
- Synonym expansion adds complexity to matching logic

**Implementation Solution**
- **RapidFuzz library**: Rust-based C extensions provide 10-100x performance improvement over pure Python
- **3-algorithm blend**: Combines token_set_ratio (word order irrelevant), WRatio (typo tolerance), partial_ratio (short query in long string)
- **Optimization**: Skip raw-text pass when normalized score ≥95 (halves rapidfuzz calls for high-confidence matches)
- **Synonym expansion**: Pre-compiled regex with lookup callback for O(1) synonym replacement
- **Query normalization**: Strips prices, brackets, special characters, collapses whitespace before matching

**Result**
- Sub-100ms fuzzy matching for typical queries
- Handles typos, misspellings, and partial matches effectively
- Synonym expansion without performance penalty
- Word order variations handled correctly

### 7. Image URL Handling

**Challenge**
Handling relative image paths stored in databases, constructing full URLs, and bypassing CORS restrictions for client-side downloads.

**Problem**
- Database stores relative paths (e.g., `/img/product.jpg`)
- Need to construct full URLs with CDN base
- CORS restrictions prevent direct browser downloads from external domains
- Image validation needed to prevent malicious uploads

**Implementation Solution**
- **IMAGE_BASE_URL configuration**: Configurable CDN base URL prepended to relative paths
- **Image proxy endpoint**: `/api/image-proxy?url=` fetches images server-side and streams to client to bypass CORS
- **Domain allowlist**: Proxy only allows whitelisted domains (novxcloud.com, localhost, 127.0.0.1)
- **Magic byte validation**: Image type detected from file signature, not just MIME header
- **Size limit**: 10 MB maximum image upload size enforced

**Result**
- Seamless image loading from CDN
- CORS bypass for client-side downloads
- Secure image proxy with domain allowlist
- Robust image type validation

### 8. Authentication Flow

**Challenge**
Implementing secure user authentication with role-based access control without external OAuth complexity or third-party dependencies.

**Problem**
- Need secure password storage and verification
- Session management for server-rendered application
- Role-based access control for admin vs user features
- Activity logging for audit trail

**Implementation Solution**
- **bcrypt password hashing**: Industry-standard password hashing with salt
- **Flask session management**: Secure cookie signing with SECRET_KEY
- **Role-based decorators**: `@admin_required` decorator for protected routes
- **Session-based auth**: Simpler than JWT for server-rendered app with built-in CSRF protection
- **Activity logging**: log_activity() function records all auth events with IP and user agent

**Result**
- Secure password storage with bcrypt
- Simple session-based authentication
- Clear separation of admin and user features
- Comprehensive audit trail for security

### 9. Activity Logging

**Challenge**
Creating a comprehensive audit trail for user actions across the application without scattered logging logic or performance impact.

**Problem**
- Need to track account, search, and download activities
- Activity-specific data varies by type
- Performance impact must be minimal
- Audit trail must be queryable for reporting

**Implementation Solution**
- **Unified activity_logs table**: Single table for all activity types with activity_type, action, and details_json columns
- **Activity types**: ACCOUNT (login, logout, profile_update), SEARCH (product_search), DOWNLOAD (single_download, multi_download, zip_download)
- **Structured details**: JSON field stores activity-specific data (query, product_id, etc.)
- **Metadata capture**: IP address and user agent recorded for security auditing
- **Foreign key cascade**: Activity logs cascade on user deletion for data consistency

**Result**
- Centralized audit trail for all user actions
- Flexible JSON details for activity-specific data
- Queryable for security and compliance reporting
- Minimal performance impact with indexed columns

### 10. Dark Mode Compatibility

**Challenge**
Supporting dark mode across all UI components without breaking existing styles or requiring extensive CSS duplication.

**Problem**
- Bootstrap components need dark mode overrides
- Custom components must support both themes
- Theme persistence across page loads
- System preference detection for automatic theme selection

**Implementation Solution**
- **CSS custom properties**: All colors defined as CSS variables (--bg, --surface, --text, etc.)
- **Theme classes**: body.theme-dark, body.theme-light, body.theme-system for theme selection
- **System preference detection**: @media (prefers-color-scheme: dark) for automatic theme selection
- **Theme persistence**: localStorage saves user's theme preference
- **Component theming**: All components use CSS variables instead of hardcoded colors

**Result**
- Seamless dark mode across all components
- Automatic theme detection from system preferences
- Theme persistence across sessions
- Minimal CSS duplication with variable-based theming

### 11. Database History Tracking

**Challenge**
Tracking sync history, enabling crash recovery for long-running syncs, and providing visibility into sync operations without manual logging.

**Problem**
- Long-running syncs may be interrupted
- No visibility into sync progress or errors
- Cannot resume from interruption points
- No historical record of sync operations

**Implementation Solution**
- **sync_jobs table**: One row per sync run with status, progress, timestamps, and error messages
- **sync_checkpoints table**: Records (updated_at, id) per (database_id, table_name) for resume capability
- **sync_errors table**: Row-level failure logging with error message, raw payload, and traceback
- **In-memory live logs**: Ring buffer per database for real-time progress streaming
- **Status tracking**: never, running, ok, error, stopped statuses for clear state indication

**Result**
- Automatic crash recovery from last checkpoint
- Real-time sync progress visibility
- Row-level error debugging without re-running sync
- Complete historical record of all sync operations

---

## 6. Project Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        UI[Web UI]
        API[API Clients]
    end
    
    subgraph "Application Layer"
        APP[Flask Application]
        AUTH[Auth Blueprint]
        SEARCH[Search Blueprint]
        SYNONYM[Synonym Blueprint]
        IMG[Image Search Blueprint]
    end
    
    subgraph "Business Logic Layer"
        FUZZY[Fuzzy Search Engine]
        SYNC[Sync Manager]
        ANALYTICS[Analytics Module]
        CACHE[Cache Manager]
        METRICS[Metrics Collector]
        IMG_SEARCH[Image Search]
        SYNONYM_SUG[Synonym Suggester]
    end
    
    subgraph "Data Layer"
        SQLITE[(SQLite Local Cache)]
        MYSQL[(MySQL Source DBs)]
        REDIS[(Redis Optional)]
        DISK_CACHE[(Disk Cache)]
    end
    
    UI --> APP
    API --> APP
    APP --> AUTH
    APP --> SEARCH
    APP --> SYNONYM
    APP --> IMG
    
    SEARCH --> FUZZY
    SEARCH --> CACHE
    SEARCH --> ANALYTICS
    SEARCH --> METRICS
    
    SYNONYM --> SYNONYM_SUG
    SYNONYM --> FUZZY
    
    IMG --> IMG_SEARCH
    IMG_SEARCH --> FUZZY
    
    SYNC --> MYSQL
    SYNC --> SQLITE
    SYNC --> FUZZY
    SYNC --> CACHE
    
    FUZZY --> SQLITE
    FUZZY --> DISK_CACHE
    
    CACHE --> REDIS
    CACHE --> SQLITE
    
    ANALYTICS --> SQLITE
    METRICS --> REDIS
    
    style SQLITE fill:#e1f5ff
    style MYSQL fill:#ffe1e1
    style REDIS fill:#e1ffe1
    style DISK_CACHE fill:#fff4e1
```

---

## 7. Current Limitations

This section documents the current limitations of Scout's architecture and implementation, along with potential future improvements.

### 1. Search Scaling Limitations

**Current Limitation**
The in-memory fuzzy search engine is memory-bound and scales linearly with the number of products. Performance degrades with catalogs exceeding hundreds of thousands of products due to O(n) search complexity across the entire product set.

**Future Improvement**
- Implement sharded search engines across multiple processes/servers
- Add approximate nearest neighbor (ANN) indexing for large catalogs
- Consider Elasticsearch or OpenSearch for catalogs >1M products
- Implement result pagination at the engine level to reduce memory pressure

### 2. Single Server Architecture

**Current Limitation**
Scout is designed as a monolithic application running on a single server. There is no built-in support for horizontal scaling, load balancing, or multi-instance deployment. Session storage is local to a single instance.

**Future Improvement**
- Add Redis session storage for multi-instance deployment
- Implement stateless authentication using JWT tokens
- Containerize application for orchestration platforms
- Add health check endpoints for load balancer integration

### 3. Session-Based Authentication

**Current Limitation**
Authentication relies on Flask server-side sessions, which limits horizontal scalability. Sessions are stored in memory (or signed cookies) and cannot be shared across multiple server instances without additional infrastructure.

**Future Improvement**
- Migrate to JWT-based stateless authentication
- Add refresh token rotation for improved security
- Implement OAuth 2.0 / OpenID Connect for enterprise SSO
- Add multi-factor authentication support

### 4. No Distributed Cache

**Current Limitation**
While Redis is supported as an optional cache backend, there is no built-in support for distributed cache clustering or cache synchronization across multiple instances. Cache invalidation is not broadcast across instances.

**Future Improvement**
- Add Redis Cluster support for distributed caching
- Implement cache invalidation via pub/sub for multi-instance deployments
- Add cache warming strategies for new instances
- Consider Memcached for simpler distributed caching

### 5. Image Dependency on Source URLs

**Current Limitation**
Images are served directly from source CDN URLs. If the source CDN becomes unavailable, images will not load. There is no local image caching or backup mechanism. The image proxy only bypasses CORS, it does not cache images.

**Future Improvement**
- Implement local image caching with TTL
- Add image fallback mechanism for unavailable sources
- Support multiple image sources with failover
- Implement image optimization and resizing on-the-fly

### 6. Database Sync Limitations

**Current Limitation**
Sync operations are synchronous and run on a single thread. Large database syncs can take significant time and block resources. There is no parallel sync across tables or databases. Sync failures require manual intervention for complex error scenarios.

**Future Improvement**
- Implement parallel sync across multiple tables
- Add sync queue system with worker processes
- Implement incremental sync with change data capture (CDC)
- Add automatic retry with exponential backoff for transient failures

### 7. No AI Semantic Search

**Current Limitation**
Search is based on fuzzy string matching and synonym expansion. There is no semantic understanding of queries or products. The system cannot handle concept-based searches or understand user intent beyond literal string matching.

**Future Improvement**
- Integrate vector embeddings for semantic search
- Add transformer-based models for query understanding
- Implement intent recognition for better query routing
- Add natural language query processing

### 8. No Vector Database

**Current Limitation**
Scout does not use vector embeddings or vector databases for similarity search. This limits the ability to find semantically similar products or handle concept-based queries. Image search relies on heuristic label extraction rather than deep learning embeddings.

**Future Improvement**
- Integrate vector databases (Pinecone, Weaviate, Milvus)
- Generate product embeddings using transformer models
- Implement hybrid search combining fuzzy and semantic matching
- Add image embedding generation for visual similarity search

### 9. No Kubernetes Deployment

**Current Limitation**
There are no Kubernetes manifests, Helm charts, or container orchestration configurations. Deployment is manual or platform-specific (e.g., Render, Heroku). There is no built-in support for auto-scaling, rolling updates, or service mesh integration.

**Future Improvement**
- Add Docker containerization with multi-stage builds
- Create Kubernetes Deployment and Service manifests
- Add Helm charts for flexible deployment
- Implement horizontal pod autoscaling based on metrics

---

## 8. Technical Trade-offs

This section explains important engineering trade-offs made during Scout's development, providing rationale for chosen approaches over alternatives.

### Why Not Elasticsearch?

**Chosen Approach**
In-memory fuzzy search engine with SQLite backing and disk cache persistence.

**Reason**
Elasticsearch adds significant infrastructure complexity (separate service, JVM dependency, cluster management). For catalogs up to hundreds of thousands of products, the in-memory engine provides sufficient performance without the operational overhead.

**Advantages**
- Zero additional infrastructure (no separate search service)
- Simpler deployment and operations
- Direct integration with SQLite sync pipeline
- Sufficient performance for target catalog sizes
- Lower resource requirements (no JVM overhead)

**Limitations**
- Memory-bound performance for very large catalogs
- Limited scalability compared to distributed search
- Fewer advanced features (faceting, aggregations)
- Single point of failure (no built-in replication)

**Future Improvement**
- Evaluate Elasticsearch for catalogs >1M products
- Implement hybrid approach (local cache + Elasticsearch for large catalogs)
- Add sharding for horizontal scaling if needed

### Why Not React?

**Chosen Approach**
Server-side rendered HTML templates with vanilla JavaScript for interactive features.

**Reason**
Scout is a traditional web application with page navigation. Server-side rendering provides better SEO, faster initial page loads, and simpler development without a build pipeline. The interactive features (download cart, theme manager) are simple enough for vanilla JS.

**Advantages**
- No build step required
- Faster initial page load (server-rendered HTML)
- Better SEO out of the box
- Simpler development for small team
- Universal browser support without transpilation

**Limitations**
- Less dynamic than single-page applications
- Manual DOM manipulation required
- No component reusability framework
- Client-side state management is manual

**Future Improvement**
- Consider React/Vue for complex interactive features
- Implement progressive enhancement for SPA-like experience
- Add client-side routing for smoother navigation

### Why Flask?

**Chosen Approach**
Flask web framework with Blueprint architecture for modular route organization.

**Reason**
Flask provides the right balance of simplicity and extensibility. It's lightweight compared to Django but more mature for server-side rendering than FastAPI. The Blueprint architecture enables clean separation of concerns without the complexity of full-stack frameworks.

**Advantages**
- Lightweight and minimal overhead
- Blueprint architecture for modular design
- Built-in session management
- Extensive ecosystem and community support
- Easy deployment with Gunicorn

**Limitations**
- Less built-in features than Django
- Manual routing and middleware configuration
- No built-in ORM (using raw SQLite)
- Less opinionated than full-stack frameworks

**Future Improvement**
- Consider FastAPI for API-only deployment
- Add async support for better concurrency
- Implement middleware for common cross-cutting concerns

### Why Session Authentication Instead of JWT?

**Chosen Approach**
Flask session-based authentication with secure cookie signing and bcrypt password hashing.

**Reason**
Session-based auth is simpler to implement for server-rendered applications. It provides built-in CSRF protection, immediate session revocation, and integrates seamlessly with Flask's template rendering. JWT adds token refresh complexity without clear benefits for single-server deployment.

**Advantages**
- Simpler implementation than JWT
- Built-in CSRF protection
- Server-side session storage enables immediate revocation
- No client-side token management complexity
- Integrates with Flask template rendering

**Limitations**
- Less horizontal scalability than stateless JWT
- Server memory usage scales with active sessions
- Not suitable for distributed multi-server deployment
- Requires session storage infrastructure for scaling

**Future Improvement**
- Migrate to JWT for multi-instance deployment
- Add refresh token rotation for improved security
- Implement OAuth 2.0 for enterprise SSO
- Add Redis session storage for horizontal scaling

### Why Local Caching?

**Chosen Approach**
Multi-tier local caching (engine disk cache, query result cache, autocomplete cache) with optional Redis backend.

**Reason**
Local caching provides sufficient performance for single-server deployment without the complexity of distributed cache systems. The multi-tier approach optimizes different use cases (cold starts, query results, autocomplete) with automatic fallback to in-memory if Redis is unavailable.

**Advantages**
- Zero infrastructure dependency for in-memory mode
- Automatic fallback ensures reliability
- Multi-tier optimization for different use cases
- Simple deployment and operations
- Sufficient performance for target scale

**Limitations**
- No cache sharing across multiple instances
- Cache invalidation not broadcast across instances
- Memory-bound cache size limits
- No distributed cache clustering support

**Future Improvement**
- Add Redis Cluster for distributed caching
- Implement cache invalidation via pub/sub
- Add cache warming strategies for new instances
- Consider Memcached for simpler distributed caching

### Why Not Microservices?

**Chosen Approach**
Monolithic Flask application with modular blueprints and clear separation of concerns.

**Reason**
Scout's functionality is cohesive (search, sync, analytics, auth) and doesn't have natural service boundaries. Microservices would add operational complexity (service mesh, API gateway, distributed tracing) without clear benefits for the current scale and team size.

**Advantages**
- Simpler development and debugging (single codebase)
- Easier deployment (single artifact)
- No inter-service communication overhead
- Lower operational overhead
- Faster development cycle

**Limitations**
- Limited independent scaling per component
- Single point of failure for entire application
- Technology choices apply globally
- May require refactoring if scaling needs change

**Future Improvement**
- Extract independent services if clear boundaries emerge
- Implement service-oriented architecture for large teams
- Add API gateway for external integrations
- Consider microservices for specific use cases (e.g., image processing)

### Why Relational Databases?

**Chosen Approach**
SQLite for local cache and MySQL for source ERP databases, both relational SQL databases.

**Reason**
ERP systems traditionally use relational databases, and SQL provides powerful querying capabilities for complex joins and aggregations. SQLite is ideal for local caching (embedded, zero-configuration), while MySQL provides compatibility with existing business systems.

**Advantages**
- Powerful SQL querying with joins and aggregations
- ACID transactions for data integrity
- Mature ecosystem and tooling
- SQLite: zero-configuration, embedded
- MySQL: ERP compatibility and replication support

**Limitations**
- Schema migrations required for changes
- Limited horizontal scalability compared to NoSQL
- Fixed schema limits flexibility
- Vertical scaling constraints

**Future Improvement**
- Consider PostgreSQL for advanced features
- Evaluate NoSQL for specific use cases (analytics)
- Implement read replicas for query scaling
- Add database sharding if needed

### Why RapidFuzz Instead of ML Search?

**Chosen Approach**
RapidFuzz library for fuzzy string matching with 3-algorithm blend scoring.

**Reason**
RapidFuzz provides excellent performance (10-100x faster than pure Python) with sufficient accuracy for product search. ML-based semantic search adds complexity (model training, embeddings, vector databases) without clear benefits for the current use case of typo-tolerant product name matching.

**Advantages**
- Excellent performance (Rust-based C extensions)
- Simple integration (no model training)
- Sufficient accuracy for product search
- Low resource requirements
- Easy to understand and debug

**Limitations**
- No semantic understanding of queries
- Limited to string matching (no concept search)
- Cannot handle intent-based queries
- Performance degrades with very large catalogs

**Future Improvement**
- Add vector embeddings for semantic search
- Implement hybrid search (fuzzy + semantic)
- Integrate transformer models for query understanding
- Add intent recognition for better routing

---

## 9. Project Evolution

This section documents the evolution of Scout from a basic search tool to a comprehensive multi-database product search platform.

### Version History

| Version | Major Feature Added | Description |
|---------|-------------------|-------------|
| **v1.0** | Basic Product Search | Initial release with fuzzy string matching, SQLite caching, and single-database MySQL sync |
| **v1.1** | Fuzzy Autocomplete | Fast autocomplete suggestions with TTL-based caching and ranking tiers |
| **v1.2** | Search Analytics | Search history tracking, top queries, zero-result detection, and trending queries |
| **v1.3** | Synonym Management | Manual synonym management with hot-reload and AI-powered suggestion engine |
| **v1.4** | Image Search | Image-to-text pipeline with MobileNetV2 integration and heuristic fallback |
| **v1.5** | Download Cart | Client-side download cart with localStorage persistence and ZIP export |
| **v2.0** | Multi-Database Sync | Support for multiple MySQL sources with isolated indexes and global search |
| **v2.1** | Enterprise Sync Engine | Dual-key cursor for gap-free incremental sync, row-level error isolation, crash-resume |
| **v2.2** | Authentication System | Session-based authentication with bcrypt password hashing and role-based access control |
| **v2.3** | Activity Logging | Unified audit trail for account, search, and download activities |
| **v2.4** | Cache System | Multi-tier caching with engine disk cache, query result cache, and Redis support |
| **v2.5** | Performance Metrics | Real-time metrics collection with P50/P95/P99 latency tracking and cache hit rates |
| **v3.0** | Dark Mode & Theming | CSS custom properties for theme support with system preference detection |
| **v3.1** | Enterprise UI Improvements | Enhanced dashboard, sync management, and settings pages |
| **v3.2** | Profile Management | User profile viewing and editing with activity history |
| **v3.3** | Admin Activity Dashboard | Comprehensive admin activity logs with filtering and search |
| **v4.0** | Fault-Tolerant Sync | Production-safe sync with checkpoint-based recovery and graceful stop mechanism |

### Current Version: v4.0

The current version represents a production-ready multi-database search platform with enterprise-grade features including fault-tolerant synchronization, comprehensive analytics, and role-based access control.

### Future Roadmap

**v4.1** - Distributed Caching
- Redis Cluster support for multi-instance deployments
- Cache invalidation via pub/sub
- Cache warming strategies

**v4.2** - Semantic Search
- Vector embeddings for product similarity
- Hybrid search combining fuzzy and semantic matching
- Intent recognition for query routing

**v5.0** - Microservices Architecture
- Service extraction for independent scaling
- API gateway for external integrations
- Container orchestration with Kubernetes

---

## 10. Project Architecture

**Data Layer**: SQLite for local cache, MySQL for source databases, Redis for optional distributed caching, and disk cache for persistent engine storage.

### Data Flow

1. **Search Request**: Client → Flask → Search Blueprint → Fuzzy Search Engine → SQLite → Results
2. **Sync Operation**: Admin → Flask → Sync Manager → MySQL → SQLite → Engine Rebuild
3. **Image Search**: Client → Flask → Image Search Module → ML/Heuristic → Fuzzy Search → Results
4. **Analytics**: Search → Analytics Module → SQLite → Dashboard Charts

---

## 4. Folder Structure

```
v8-CWD/
├── app.py                          # Flask application entry point
├── config.py                       # Configuration management
├── requirements.txt                # Python dependencies
├── create_admin.py                # Admin user creation script
├── Procfile                        # Render deployment configuration
├── render.yaml                     # Render service definition
├── pytest.ini                      # Pytest configuration
│
├── db/
│   ├── database.py                 # SQLite connection and migrations
│   ├── schema.sql                  # Database schema definition
│   └── local.db                    # SQLite database (created at runtime)
│
├── modules/
│   ├── __init__.py
│   ├── fuzzy_search.py             # Core fuzzy search engine
│   ├── sync_manager.py             # Multi-database sync engine
│   ├── cache.py                    # Query result cache (Redis/memory)
│   ├── cache_manager.py            # Disk cache for engine persistence
│   ├── autocomplete.py             # Autocomplete with TTL cache
│   ├── analytics.py                # Search history and analytics
│   ├── metrics.py                  # Performance metrics collector
│   ├── image_search.py             # Image-to-text pipeline
│   ├── synonym_suggester.py        # AI synonym suggestion engine
│   ├── db_manager.py               # Database connection management
│   ├── settings_manager.py         # Settings persistence
│   ├── sync.py                     # Legacy sync (deprecated)
│   ├── sync_normalization.py       # Row normalization for sync
│   ├── sync_errors.py              # Row-level error logging
│   ├── sync_live_logs.py           # In-memory log buffer
│   └── sync_checkpoints.py         # Crash-resume checkpoint management
│
├── routes/
│   ├── __init__.py
│   ├── search_routes.py            # Search API endpoints
│   ├── auth_routes.py              # Authentication endpoints
│   ├── synonym_routes.py           # Synonym management endpoints
│   └── image_search_routes.py      # Image search endpoints
│
├── templates/
│   ├── base.html                   # Base template with header/footer
│   ├── index.html                  # Main search page
│   ├── dashboard.html              # Admin dashboard
│   ├── product.html                # Product detail page
│   ├── sync.html                   # Sync management page
│   ├── settings.html               # Database settings page
│   ├── activity.html               # Activity overview page
│   ├── activity_account.html       # Account activity page
│   ├── activity_admin.html         # Admin activity page
│   ├── activity_search.html        # Search activity page
│   ├── activity_downloads.html     # Download activity page
│   ├── search_analytics.html       # Search analytics page
│   ├── profile.html                # User profile page
│   ├── 404.html                    # Custom 404 page
│   └── 500.html                    # Custom 500 page
│
├── static/
│   ├── css/
│   │   └── theme.css                # Theme variables and component styles
│   ├── js/
│   │   ├── download-cart.js        # Download cart implementation
│   │   ├── theme-manager.js         # Theme switcher
│   │   └── ...                      # Other JavaScript files
│   └── ...                          # Other static assets
│
├── cache/
│   ├── global/
│   │   ├── engine.pkl.gz           # Global engine cache
│   │   └── metadata.json            # Cache metadata
│   ├── db_1/
│   │   ├── engine.pkl.gz
│   │   └── metadata.json
│   └── ...                          # Per-database cache slots
│
├── tests/
│   ├── test_fuzzy_search.py        # Search engine tests
│   ├── test_sync.py                # Sync manager tests
│   ├── test_cache.py               # Cache tests
│   └── ...                          # Other test files
│
└── .env.example                     # Environment variables template
```

---

## 5. User Roles & Permission Matrix

### Role Definitions

| Role | Description |
|------|-------------|
| **Guest** | Unauthenticated visitor with public access only |
| **User** | Authenticated user with standard features |
| **Admin** | Authenticated user with full administrative access |

### Permission Matrix

| Feature | Guest | User | Admin |
|---------|-------|------|-------|
| Search products | ✅ | ✅ | ✅ |
| View product details | ✅ | ✅ | ✅ |
| Image search | ✅ | ✅ | ✅ |
| View dashboard | ✅ | ✅ | ✅ |
| Use download cart | ❌ | ✅ | ✅ |
| View activity history | ❌ | ✅ | ✅ |
| View profile | ❌ | ✅ | ✅ |
| Edit profile | ❌ | ✅ | ✅ |
| View analytics | ❌ | ❌ | ✅ |
| Manage sync | ❌ | ❌ | ✅ |
| Manage databases | ❌ | ❌ | ✅ |
| Manage synonyms | ❌ | ❌ | ✅ |
| View all user activities | ❌ | ❌ | ✅ |

### Route Access Control

```mermaid
graph LR
    A[Guest] -->|Public Routes| B[Search, Product Details, Image Search]
    C[User] -->|User Routes| D[Download Cart, Profile, Activity History]
    E[Admin] -->|Admin Routes| F[Analytics, Sync, Settings, Synonyms, All Activities]
    
    B --> G[No Login Required]
    D --> H[Login Required]
    F --> I[Admin Required]
```

### Authentication Decorators

**@login_required**: Requires user authentication. Redirects to login with next parameter for browser requests, returns 401 for API requests.

**@admin_required**: Requires admin role. Returns 403 for non-admin users.

---

## 6. Complete Route Documentation

### UI Routes

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| GET | `/` | No | Dashboard page |
| GET | `/search` | No | Main search interface |
| GET | `/product/<source_db_id>/<product_id>` | No | Product detail page |
| GET | `/sync` | Admin | Sync management page |
| GET | `/settings` | Admin | Database settings page |
| GET | `/analytics` | Admin | Search analytics page |
| GET | `/activity` | Login | Activity overview |
| GET | `/activity/account` | Login | Account activity |
| GET | `/activity/admin` | Admin | Admin activity |
| GET | `/activity/search` | Login | Search activity |
| GET | `/activity/downloads` | Login | Download activity |
| GET | `/profile` | Login | User profile |

### Authentication API

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| POST | `/api/auth/login` | No | User login |
| POST | `/api/auth/signup` | No | User registration |
| POST | `/api/auth/logout` | Login | User logout |
| POST | `/api/auth/log-download` | Login | Log download activity |

### Search API

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| GET | `/api/search` | No | Paginated fuzzy search |
| GET | `/api/search/history` | Admin | Recent search queries |
| GET | `/api/search/top` | Admin | Most-searched queries |
| GET | `/api/search/zero-results` | Admin | Zero-result queries |
| GET | `/api/search/trending` | Admin | Trending queries |
| POST | `/api/search/rebuild` | No | Rebuild search index |
| GET | `/api/autocomplete` | No | Autocomplete suggestions |
| GET | `/api/cache/stats` | No | Cache statistics |
| POST | `/api/cache/clear` | No | Clear search cache |
| GET | `/api/image-proxy` | No | Image CORS proxy |

### Synonym API

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| GET | `/api/synonyms` | Admin | List active synonyms |
| POST | `/api/synonyms/add` | Admin | Add synonym |
| DELETE | `/api/synonyms/<id>` | Admin | Delete synonym |
| POST | `/api/synonyms/suggest` | Admin | Run AI suggester |
| GET | `/api/synonyms/suggestions` | Admin | List pending suggestions |
| GET | `/api/synonyms/suggestions/all` | Admin | List all suggestions |
| POST | `/api/synonyms/approve/<id>` | Admin | Approve suggestion |
| POST | `/api/synonyms/reject/<id>` | Admin | Reject suggestion |

### Image Search API

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| POST | `/api/image-search` | No | Search by uploaded image |

### Multi-Database API

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| GET | `/api/databases` | Admin | List all databases |
| POST | `/api/databases` | Admin | Add new database |
| GET | `/api/database/<id>` | Admin | Get database details |
| PUT | `/api/database/<id>` | Admin | Update database |
| DELETE | `/api/database/<id>` | Admin | Remove database |
| POST | `/api/database/<id>/sync` | Admin | Start sync |
| POST | `/api/database/<id>/stop` | Admin | Stop sync |
| GET | `/api/database/<id>/status` | Admin | Sync status |
| GET | `/api/database/<id>/logs` | Admin | Sync logs |
| GET | `/api/database/<id>/errors` | Admin | Sync errors |
| POST | `/api/database/<id>/test` | Admin | Test connection |

### Legacy API (Deprecated)

| Method | Route | Auth Required | Description |
|--------|-------|---------------|-------------|
| POST | `/api/sync` | Admin | Legacy sync (DB id=1) |
| GET | `/api/sync/live` | Admin | Legacy sync status |
| GET | `/api/sync/history` | Admin | Legacy sync history |
| GET | `/api/sync/status` | Admin | Legacy table status |
| GET | `/api/stats` | No | Legacy stats endpoint |
| GET | `/api/settings` | Admin | Legacy settings get |
| POST | `/api/settings` | Admin | Legacy settings save |
| POST | `/api/settings/test` | Admin | Legacy connection test |
| GET | `/api/product/<id>` | No | Product detail JSON |
| POST | `/api/product/<id>/click` | No | Record product click |

---

## 7. Authentication Flow

### Authentication Architecture

```mermaid
sequenceDiagram
    participant Client
    participant Flask
    participant AuthRoutes
    participant SQLite
    participant Session
    
    Client->>Flask: POST /api/auth/signup
    Flask->>AuthRoutes: signup()
    AuthRoutes->>SQLite: Check existing user
    SQLite-->>AuthRoutes: User not found
    AuthRoutes->>AuthRoutes: bcrypt.hashpw()
    AuthRoutes->>SQLite: INSERT user
    SQLite-->>AuthRoutes: User created
    AuthRoutes->>Session: Create session
    Session-->>Client: {user_id, user_role, username}
    
    Client->>Flask: POST /api/auth/login
    Flask->>AuthRoutes: login()
    AuthRoutes->>SQLite: SELECT user
    SQLite-->>AuthRoutes: User found
    AuthRoutes->>AuthRoutes: bcrypt.checkpw()
    AuthRoutes->>Session: Create session
    Session-->>Client: {user_id, user_role, username}
    
    Client->>Flask: GET /protected-route
    Flask->>Flask: @login_required check
    Flask->>Session: Check user_id
    Session-->>Flask: user_id exists
    Flask-->>Client: Protected content
```

### Password Hashing

**Algorithm**: bcrypt
**Salt**: Generated automatically by bcrypt.gensalt()
**Cost Factor**: Default (12 rounds)
**Implementation**: `modules/auth_routes.py`

```python
password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
```

### Session Management

**Storage**: Flask session (client-side cookie, server-side signed)
**Session Data**:
- `user_id`: Integer user identifier
- `user_role`: String ('admin' or 'user')
- `username`: String username

**Session Lifetime**: Browser session (configurable via Flask SESSION_PERMANENT)

### Access Control Flow

1. **Guest Access**: Routes without decorators are publicly accessible
2. **User Access**: `@login_required` decorator checks for `user_id` in session
3. **Admin Access**: `@admin_required` decorator checks for `user_role == 'admin'`
4. **API Responses**: JSON errors for API requests, redirect for browser requests

### Admin Creation

**Script**: `create_admin.py`
**Process**:
1. Prompts for full name, username, email, password
2. Validates input (non-empty, password ≥ 6 characters)
3. Hashes password with bcrypt
4. Inserts user with `role='admin'`
5. Returns success message

---

## 8. Multi-Database Architecture

### Architecture Diagram

```mermaid
graph TB
    subgraph "MySQL Source Databases"
        DB1[(ERP DB 1)]
        DB2[(ERP DB 2)]
        DB3[(ERP DB 3)]
    end
    
    subgraph "SQLite Local Cache"
        SQLITE[(local.db)]
    end
    
    subgraph "ID Scoping"
        SCOPE[Multiplier: 1,000,000,000]
    end
    
    subgraph "Search Engines"
        ENG1[Engine DB 1]
        ENG2[Engine DB 2]
        ENG3[Engine DB 3]
        ENG_GLOBAL[Global Engine]
    end
    
    DB1 -->|Sync Manager| SQLITE
    DB2 -->|Sync Manager| SQLITE
    DB3 -->|Sync Manager| SQLITE
    
    SQLITE -->|Scoped IDs| ENG1
    SQLITE -->|Scoped IDs| ENG2
    SQLITE -->|Scoped IDs| ENG3
    SQLITE -->|All Data| ENG_GLOBAL
    
    SCOPE --> ENG1
    SCOPE --> ENG2
    SCOPE --> ENG3
```

### ID Scoping Strategy

**Problem**: MySQL databases may have overlapping primary keys (e.g., both have product id=1).

**Solution**: Multiply source IDs by 1,000,000,000 to create globally unique SQLite IDs.

**Formula**: `scoped_id = source_db_id × 1,000,000,000 + source_id`

**Example**:
- DB 1, product 100 → scoped_id = 1,000,000,100
- DB 2, product 100 → scoped_id = 2,000,000,100

**Implementation**: `modules/sync_manager.py::_scoped_id()`

### Foreign Key Scoping

Foreign keys are also scoped to maintain referential integrity:

```python
def _scope_foreign_keys(table: str, clean_row: dict, source_db_id: int) -> dict:
    scoped = dict(clean_row)
    if table == "products":
        for fk_col in ("brand_id", "category_id", "sub_category_id", "product_group_id"):
            if scoped.get(fk_col) is not None:
                scoped[fk_col] = _scoped_id(source_db_id, scoped[fk_col])
    return scoped
```

### Sync Modes

**Full Sync** (`full=True`):
- Deletes all existing rows for the database
- Re-imports everything from MySQL
- Used for first sync or complete refresh

**Incremental Sync** (`full=False`):
- Uses dual-key cursor: `WHERE (updated_at > %s OR (updated_at = %s AND id > %s))`
- Only fetches rows newer than last sync point
- Gap-free: handles rows sharing updated_at boundary

**Auto-Detect** (`full=None`):
- Full sync if never synced before
- Incremental sync if last_sync_at exists

### Dual-Key Cursor

**Why Single-Key Fails**: `WHERE id > last_id` misses rows with the same updated_at as the resume point.

**Dual-Key Solution**:
```sql
WHERE (updated_at > ? OR (updated_at = ? AND id > ?))
ORDER BY updated_at, id
LIMIT ?
```

**Advantages**:
- Gap-free: No rows missed at updated_at boundaries
- Ordered: Consistent pagination
- Efficient: Uses indexes on (updated_at, id)

**Implementation**: `modules/sync_manager.py`

### Crash-Resume Mechanism

**Checkpoint Table**: `sync_checkpoints`
- Stores `last_processed_id` and `last_processed_updated_at` per (database, table)
- Updated after every batch
- Used to resume from exact position on restart

**Flow**:
1. Sync starts → load checkpoint for table
2. If checkpoint exists → resume from (updated_at, id)
3. If no checkpoint → start from beginning
4. After each batch → save checkpoint
5. Sync completes → clear checkpoint

### Row-Level Error Isolation

**Problem**: A single bad row (NULL in NOT NULL column, type mismatch) could abort entire sync.

**Solution**: Wrap each upsert in try/except, log to `sync_errors` table, continue.

**Implementation**: `modules/sync_errors.py`

```python
try:
    _upsert_row(conn, table, clean_row, source_db_id)
except Exception as exc:
    log_row_error(database_id, table, source_row_id, str(exc), clean_row, traceback.format_exc())
```

### Graceful Stop Mechanism

**Stop Request**: `POST /api/database/<id>/stop` sets `stop_requested = 1` in `sync_jobs` table.

**Check**: Sync loop checks `_is_stop_requested()` before every batch.

**Action**: If stop detected, save checkpoint and exit cleanly.

**Advantage**: No force-kill, no orphaned connections, clean state.

---

## 9. Search Engine Internals

### Search Pipeline

```mermaid
graph TD
    A[User Query] --> B[Apply Synonyms]
    B --> C[Normalize Query]
    C --> D[Get Engine]
    D --> E{Cache Hit?}
    E -->|Yes| F[Return Cached Results]
    E -->|No| G[Two-Stage Candidate Selection]
    G --> H[Stage 1: Substring Pre-filter]
    H --> I[Stage 2: Partial Ratio Scoring]
    I --> J[Apply Boost Rules]
    J --> K[Composite Ranking]
    K --> L[Apply Filters]
    L --> M[Sort & Paginate]
    M --> N[Generate Did You Mean]
    N --> O[Log to Analytics]
    O --> P[Cache Results]
    P --> Q[Return Results]
```

### Query Normalization

**Function**: `normalize(text: str)`

**Steps**:
1. Convert to lowercase
2. Strip prices ($20.00)
3. Strip bracket content (9MM) [BOX]
4. Keep only alphanumeric + spaces
5. Collapse whitespace

**Implementation**: `modules/fuzzy_search.py`

### Synonym Application

**Function**: `apply_synonyms(query: str)`

**Algorithm**:
1. Load synonyms from SQLite into memory at startup
2. Build single regex alternation from all variants
3. Sort variants by length (longest first) for priority matching
4. Apply word boundaries to prevent partial matches
5. Replace matched variants with canonical forms

**Safety Guarantees**:
- No double replacement ("sheesha" → "hookah", not "hookaah")
- Longest-match first ("e cig" wins over "ecig")
- Word-boundary safe ("pip" won't match inside "pipe")

**Implementation**: `modules/fuzzy_search.py`

### Candidate Selection

**Two-Stage Process**:

**Stage 1 - Pre-filter**:
- Find longest token in query
- Check which product names contain it as substring
- O(N) single-character comparisons
- Typically filters to 0.2-3% of index

**Stage 2 - Scoring**:
- Run `partial_ratio` on filtered subset
- Falls back to full scan if subset > 30% of index
- `partial_ratio` catches character-level typos

**Performance**: ~100x speedup for specific queries

**Implementation**: `modules/fuzzy_search.py::FuzzySearchEngine.search()`

### Scoring Algorithm

**Three-Algorithm Blend**:
```
score = 0.5 × token_set_ratio + 0.3 × WRatio + 0.2 × partial_ratio
```

- **token_set_ratio** (0.5): Word order irrelevant, partial overlap
- **WRatio** (0.3): Typo tolerance
- **partial_ratio** (0.2): Short query inside long string

**Dual Pass**:
- Score against normalized text
- Score against raw text (preserves numbers, casing)
- Return higher of the two
- Skip raw pass if normalized score ≥ 95 (optimization)

**Implementation**: `modules/fuzzy_search.py::blend_score()`

### Boost Rules

Applied on top of blend score, capped at 100:

| Condition | Boost |
|-----------|-------|
| Exact match (normalized) | +20 |
| Starts-with match | +10 |
| Query is substring of raw name | +10 |

**Implementation**: `modules/fuzzy_search.py`

### Composite Ranking

**Relevance-First Strategy**:

```
gap = best_fuzzy_in_results − this_product_fuzzy

if gap > 10:
    final = fuzzy + source_priority  # Clear winner
else:
    final = 0.85×fuzzy + 0.10×popularity + 0.05×click_rate + source_priority  # Tie band
```

**Logic**:
- Fuzzy threshold gate: products with fuzzy_score < 70 excluded entirely
- Clear winner (gap > 10): Popularity ignored, relevance dominates
- Tie band (gap ≤ 10): Blend fuzzy with popularity and click-rate
- source_priority: Only applied in global search mode

**Implementation**: `modules/fuzzy_search.py`

### Filtering

**Supported Filters**:
- Category: Partial, case-insensitive match
- Min Price: Minimum sales_price
- Max Price: Maximum sales_price
- Database ID: Isolated or global search

**Implementation**: Applied during candidate selection in `search_with_field_scores()`

### Sorting

**Options**:
- `score` (default): Descending by composite score
- `name`: Alphabetical by product name

**Implementation**: Python sort after scoring

### Pagination

**Strategy**:
- Fetch all matching results (up to hard cap of 100)
- Sort and paginate in Python
- Necessary because fuzzy scoring requires seeing all candidates

**Parameters**:
- `page`: 1-based (default 1)
- `limit`: Results per page (default 20, max 100)

### Did You Mean

**Trigger**: When top_score < 70 (weak match) or zero results

**Algorithm**:
1. Build choices pool from top 200 result names
2. Add static keyword vocabulary
3. Use RapidFuzz to find best match
4. Return suggestion if score in 70-88 range

**Implementation**: `modules/fuzzy_search.py::get_query_suggestion()`

---

## 10. Algorithms Used

### 1. Three-Algorithm Blend

**Purpose**: Combine multiple fuzzy matching strategies for robust typo tolerance.

**Components**:
- **token_set_ratio** (weight 0.5): Word order irrelevant, handles partial overlap
- **WRatio** (weight 0.3): Comprehensive typo tolerance
- **partial_ratio** (weight 0.2): Short query inside long string

**Formula**:
```
score = 0.5 × token_set_ratio + 0.3 × WRatio + 0.2 × partial_ratio
```

**Time Complexity**: O(n) per product, where n is string length
**Space Complexity**: O(1)
**File**: `modules/fuzzy_search.py::blend_score()`

**Advantages**:
- Balances word-order insensitivity with character-level accuracy
- Handles various typo patterns (transposition, omission, insertion)
- Weighted blend prioritizes most reliable metrics

**Trade-offs**:
- Multiple RapidFuzz calls per product (mitigated by early exit optimization)
- Higher computational cost than single-algorithm approach

### 2. Two-Stage Candidate Selection

**Purpose**: Reduce search space before expensive fuzzy scoring.

**Stage 1 - Pre-filter**:
- Find longest query token
- Check which product names contain it as substring
- Python `in` operator: O(N) single-character comparisons
- Typically filters to 0.2-3% of index

**Stage 2 - Scoring**:
- Run `partial_ratio` on filtered subset
- Falls back to full scan if subset > 30% of index
- `partial_ratio` catches character-level typos

**Time Complexity**: 
- Stage 1: O(N) where N is index size
- Stage 2: O(M) where M is filtered subset (M << N typically)
- Worst case: O(N) when fallback to full scan

**Space Complexity**: O(1)
**File**: `modules/fuzzy_search.py::FuzzySearchEngine.search()`

**Advantages**:
- ~100x speedup for specific queries
- No change in result quality
- Adaptive fallback for broad queries

**Trade-offs**:
- Slightly higher complexity than simple full scan
- Fallback still expensive for very common tokens

### 3. Dual-Key Incremental Cursor

**Purpose**: Gap-free incremental sync from MySQL.

**Problem**: Single-key cursor (`WHERE id > last_id`) misses rows sharing updated_at boundary.

**Solution**:
```sql
WHERE (updated_at > ? OR (updated_at = ? AND id > ?))
ORDER BY updated_at, id
LIMIT ?
```

**Time Complexity**: O(1) per batch with proper indexing
**Space Complexity**: O(1)
**File**: `modules/sync_manager.py`

**Advantages**:
- Gap-free: No rows missed at boundaries
- Ordered: Consistent pagination
- Efficient: Uses composite index

**Trade-offs**:
- Slightly more complex SQL
- Requires composite index on (updated_at, id)

### 4. Copy-on-Write (CoW)

**Purpose**: Lock-free concurrent search reads during index updates.

**Strategy**:
- Writers create new list objects, populate them
- Atomic swap under lock: `self._items = merged_items`
- Readers acquire lock only to get list reference
- Readers search on immutable snapshot

**Time Complexity**:
- Write: O(N) for copy + O(M) for merge
- Read: O(1) for snapshot + O(K) for search (K = result count)

**Space Complexity**: O(N) temporary during write (doubles peak RSS)

**File**: `modules/fuzzy_search.py`

**Advantages**:
- Effectively lock-free reads after snapshot
- No blocking of concurrent searches
- Safe concurrent updates

**Trade-offs**:
- Higher memory usage during writes
- Copy overhead for large indexes

### 5. Synonym Regex Alternation

**Purpose**: Efficient synonym expansion without sequential replacements.

**Problem**: Sequential loop can cause double replacement ("sheesha" → "hookah" → "hookaah").

**Solution**: Single regex alternation applied in one scan:
```python
pattern = re.compile(r"\b(?:" + "|".join(sorted_variants) + r")\b", re.IGNORECASE)
```

**Time Complexity**: O(n) where n is query length
**Space Complexity**: O(m) where m is number of synonyms
**File**: `modules/fuzzy_search.py::_compile_synonym_regex()`

**Advantages**:
- No double replacement
- Longest-match first (sorted by length)
- Single scan of string

**Trade-offs**:
- Regex compilation overhead (mitigated by caching)
- Large regex for many synonyms

### 6. LRU Cache Eviction

**Purpose**: Bounded memory usage for caches.

**Implementation**: OrderedDict with move-to-end on access

**Operations**:
- Get: Move to end (most recently used)
- Set: Add to end
- Evict: Pop from front (least recently used)

**Time Complexity**: O(1) for all operations
**Space Complexity**: O(k) where k is max entries
**Files**: `modules/cache.py`, `modules/autocomplete.py`

**Advantages**:
- Bounded memory
- Fast O(1) operations
- Keeps frequently used items

**Trade-offs**:
- May evict useful items during access pattern changes
- OrderedDict overhead vs dict

---

## 11. Search Scoring Formula

### Blend Score

**Purpose**: Combine multiple fuzzy matching algorithms.

**Formula**:
```
blend_score = 0.5 × token_set_ratio + 0.3 × WRatio + 0.2 × partial_ratio
```

**Dual Pass**:
- Score against normalized text
- Score against raw text
- Return max(score_normalized, score_raw)
- Early exit: skip raw pass if normalized ≥ 95

**Implementation**: `modules/fuzzy_search.py::blend_score()`

### Boost Rules

**Purpose**: Apply relevance boosts for specific match patterns.

**Rules** (capped at 100):
```
if exact_match(normalized): score += 20
if starts_with(query, name): score += 10
if query in raw_name: score += 10
```

**Implementation**: Applied in `modules/fuzzy_search.py::search()`

### Composite Ranking

**Purpose**: Relevance-first ranking with popularity signals.

**Formula**:
```
gap = best_fuzzy_score - this_fuzzy_score

if gap > 10:
    final_score = fuzzy_score + source_priority
else:
    final_score = 0.85 × fuzzy_score + 0.10 × popularity + 0.05 × click_rate + source_priority
```

**Components**:
- **fuzzy_score**: Blend score with boosts (0-100)
- **popularity**: Normalized sales count (0-1)
- **click_rate**: Normalized click count (0-1)
- **source_priority**: Per-database boost (global search only)

**Threshold**: Products with fuzzy_score < 70 excluded entirely

**Implementation**: `modules/fuzzy_search.py::search()`

### Signal Normalization

**Purpose**: Scale signals to 0-1 range for fair comparison.

**Formula** (min-max normalization):
```
normalized = (value - min) / (max - min)
```

**Applied to**:
- popularity: sales_count normalized across all products
- click_rate: click_count normalized across all products

**Implementation**: `modules/fuzzy_search.py::_normalize_signals()`

### Source Priority

**Purpose**: Boost results from preferred databases in global search.

**Configuration**: `SEARCH_SOURCE_PRIORITY` environment variable

**Format**: JSON map of `db_id → float`
```bash
export SEARCH_SOURCE_PRIORITY='{"1": 5.0, "2": 0.0}'
```

**Application**: Added to final_score in global mode only

**Implementation**: `config.py`, `modules/fuzzy_search.py`

---

## 12. Complete Workflow

### Search Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI
    participant API
    participant Engine
    participant Cache
    participant DB
    participant Analytics
    
    User->>UI: Enter query
    UI->>API: GET /api/search?q=...
    API->>Cache: Check cache
    Cache-->>API: Cache miss
    API->>Engine: search(query)
    Engine->>Engine: apply_synonyms()
    Engine->>Engine: normalize()
    Engine->>Engine: two-stage selection
    Engine->>Engine: blend_score()
    Engine->>Engine: apply_boosts()
    Engine->>Engine: composite_ranking()
    Engine->>DB: fetch product details
    DB-->>Engine: product data
    Engine-->>API: results
    API->>Analytics: log_search()
    API->>Cache: cache results
    API-->>UI: JSON response
    UI-->>User: Display results
```

### Sync Workflow

```mermaid
sequenceDiagram
    participant Admin
    participant API
    participant SyncMgr
    participant MySQL
    participant SQLite
    participant Engine
    participant Cache
    
    Admin->>API: POST /api/database/<id>/sync
    API->>SyncMgr: sync_database_background()
    SyncMgr->>SyncMgr: create sync_job
    SyncMgr->>SyncMgr: detect sync mode
    SyncMgr->>MySQL: fetch brands (batched)
    MySQL-->>SyncMgr: brand rows
    SyncMgr->>SQLite: upsert brands
    SyncMgr->>MySQL: fetch categories
    MySQL-->>SyncMgr: category rows
    SyncMgr->>SQLite: upsert categories
    SyncMgr->>MySQL: fetch products
    MySQL-->>SyncMgr: product rows
    SyncMgr->>SQLite: upsert products
    SyncMgr->>MySQL: aggregate product_metrics
    MySQL-->>SyncMgr: metrics
    SyncMgr->>SQLite: upsert metrics
    SyncMgr->>SyncMgr: mark job completed
    SyncMgr->>Engine: rebuild isolated
    SyncMgr->>Engine: rebuild global
    SyncMgr->>Cache: clear query cache
    SyncMgr->>Cache: clear autocomplete cache
    SyncMgr-->>API: sync complete
    API-->>Admin: success response
```

### Image Search Workflow

```mermaid
sequenceDiagram
    participant User
    participant API
    participant ImgSearch
    participant ML
    participant Engine
    participant DB
    
    User->>API: POST /api/image-search
    API->>ImgSearch: search_by_image()
    ImgSearch->>ML: classify image
    ML-->>ImgSearch: labels
    alt No ML:
        ImgSearch->>ImgSearch: extract EXIF/filename
    end
    ImgSearch->>ImgSearch: map to query
    ImgSearch->>Engine: search(query)
    Engine->>DB: fetch products
    DB-->>Engine: results
    Engine-->>ImgSearch: ranked results
    ImgSearch-->>API: results + labels
    API-->>User: JSON response
```

### Download Cart Workflow

```mermaid
sequenceDiagram
    participant User
    participant CartJS
    participant API
    participant Proxy
    participant CDN
    participant Analytics
    
    User->>CartJS: Add product to cart
    CartJS->>CartJS: localStorage.add()
    CartJS->>CartJS: update UI
    User->>CartJS: Download All
    CartJS->>CartJS: fetch images via proxy
    CartJS->>API: GET /api/image-proxy?url=...
    API->>CDN: fetch image
    CDN-->>API: image data
    API-->>CartJS: proxied image
    CartJS->>CartJS: build ZIP
    CartJS->>User: trigger download
    CartJS->>API: POST /api/auth/log-download
    API->>Analytics: log activity
```

---

## 13. Cache System

### Cache Architecture

```mermaid
graph TB
    subgraph "Query Result Cache"
        REDIS[(Redis)]
        MEM[(In-Memory)]
    end
    
    subgraph "Autocomplete Cache"
        AC_REDIS[(Redis)]
        AC_MEM[(OrderedDict)]
    end
    
    subgraph "Disk Cache"
        DISK[(engine.pkl.gz)]
        META[(metadata.json)]
    end
    
    subgraph "Validation"
        V1[Version Check]
        V2[Schema Check]
        V3[Age Check]
        V4[Count Check]
        V5[Checksum Check]
    end
    
    REDIS -->|Fallback| MEM
    AC_REDIS -->|Fallback| AC_MEM
    
    DISK --> V1
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
```

### Query Result Cache

**Backend Selection**:
1. Redis if `REDIS_URL` set and reachable
2. In-memory OrderedDict if Redis unavailable

**Key Format**: SHA-256 hash of (query, filters, page, limit, sort)

**TTL**: Configurable (default: 1 hour for Redis, monotonic clock for memory)

**Eviction**: LRU for in-memory, Redis native TTL

**Invalidation**: Cleared after successful sync

**File**: `modules/cache.py`

**API**:
```python
cache.get(key) → Any | None
cache.set(key, data) → None
cache.clear() → int (entries removed)
cache.stats() → dict
```

### Autocomplete Cache

**Backend**: Redis or in-memory OrderedDict

**Key Format**: `{prefix}ac:{db_id}:{limit}:{normalized_query}`

**TTL**: 30 seconds

**Capacity**: 500 entries (configurable via `MAX_AUTOCOMPLETE_CACHE_ENTRIES`)

**Eviction**: LRU (pop from front)

**Invalidation**: Cleared after successful sync

**File**: `modules/autocomplete.py`

### Disk Cache

**Purpose**: Persistent cache for FuzzySearchEngine to enable fast cold starts

**Directory Layout**:
```
cache/
  global/
    engine.pkl.gz
    metadata.json
  db_1/
    engine.pkl.gz
    metadata.json
```

**7-Gate Validation**:
1. metadata.json readable and valid JSON
2. cache_version matches config
3. schema_version matches internal version
4. Age < CACHE_MAX_AGE (if > 0)
5. Product count matches SQLite
6. engine.pkl.gz exists
7. SHA-256 checksum matches

**Atomic Writes**: Write to .tmp, then os.replace()

**File**: `modules/cache_manager.py`

### Cache Statistics

**Endpoint**: `GET /api/cache/stats`

**Response**:
```json
{
  "query_cache": {
    "hits": 1240,
    "misses": 88,
    "hit_rate_pct": 93.4,
    "size": 52
  },
  "disk_cache": {
    "global": {
      "cached": true,
      "product_count": 60000,
      "built_at": "...",
      "size_bytes": 12000000
    }
  },
  "engines": {
    "db_1": {
      "mode": "isolated",
      "total_products": 42000,
      "last_built": 1716400000.0,
      "incremental_update_count": 127,
      "compaction_threshold": 500
    }
  },
  "metrics": {
    "uptime_seconds": 3600.0,
    "disk_cache": {"hits": 3, "misses": 0, "hit_rate_pct": 100.0},
    "query_cache": {"hits": 1240, "misses": 88, "hit_rate_pct": 93.4},
    "searches": {
      "total": 1328,
      "zero_results": 12,
      "latency_p50_ms": 4.2,
      "latency_p95_ms": 18.7,
      "latency_p99_ms": 45.1,
      "latency_avg_ms": 6.1,
      "latency_samples": 1000
    },
    "autocomplete": {
      "latency_p50_ms": 0.8,
      "latency_p95_ms": 3.2,
      "latency_p99_ms": 9.1,
      "latency_avg_ms": 1.1,
      "latency_samples": 800
    },
    "rebuilds": {
      "count": 3,
      "last_ms": 4210.0,
      "duration_p50_ms": 3800.0,
      "duration_p95_ms": 5200.0,
      "duration_p99_ms": 5200.0,
      "duration_avg_ms": 4070.0,
      "duration_samples": 3
    }
  }
}
```

---

## 14. Analytics Module

### Search History Table

**Schema**:
```sql
CREATE TABLE search_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    query           TEXT    NOT NULL,
    result_count    INTEGER NOT NULL DEFAULT 0,
    timestamp       TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_zero_result  INTEGER NOT NULL DEFAULT 0,
    search_count    INTEGER NOT NULL DEFAULT 1,
    last_searched   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    top_score       REAL    NOT NULL DEFAULT 0.0
);
```

**Columns**:
- `query`: Normalized search string
- `result_count`: Results returned for this event
- `is_zero_result`: 1 if result_count = 0
- `search_count`: Cumulative counter (incremented on repeat)
- `last_searched`: Timestamp of most recent search
- `top_score`: Fuzzy score of best result (0-100)

**Design**: One row per unique query (upsert pattern)

### Functions

**log_search(query, result_count, top_score)**
- Records a search event
- Upsert pattern: INSERT OR IGNORE + UPDATE
- Increments search_count on repeat
- Updates result_count, is_zero_result, top_score, last_searched

**get_recent_searches(limit)**
- Most recently searched queries
- Ordered by last_searched DESC

**get_top_queries(limit)**
- Most-searched queries by search_count
- Uses pre-aggregated column (no GROUP BY needed)

**get_zero_result_queries(limit)**
- Queries that return zero results
- Ranked by search_count DESC
- Identifies catalog gaps

**get_trending_queries(hours, limit)**
- Most-searched in last N hours
- Rolling time window (default 24 hours)
- Ranked by search_count DESC

**File**: `modules/analytics.py`

### Performance

**Optimization**: Pre-aggregated search_count column enables O(log n) queries instead of full table scans.

**Indexes**:
- idx_search_history_query
- idx_search_history_timestamp
- idx_search_history_zero_result
- idx_search_history_last_searched
- idx_search_history_top_score

---

## 15. Activity Logging

### Activity Logs Table

**Schema**:
```sql
CREATE TABLE activity_logs (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL,
    activity_type TEXT    NOT NULL,
    action       TEXT    NOT NULL,
    details_json TEXT    DEFAULT NULL,
    ip_address   TEXT    DEFAULT NULL,
    user_agent   TEXT    DEFAULT NULL,
    created_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

**Activity Types**:
- **ACCOUNT**: account_created, login, logout, profile_update, password_change
- **SEARCH**: product_search
- **DOWNLOAD**: single_download, multi_download, zip_download

### Functions

**log_activity(user_id, activity_type, action, details, ip_address, user_agent)**
- Logs user activity to database
- Details stored as JSON
- Called from auth_routes and download cart

**File**: `db/database.py`

### Activity Pages

**/activity**: Overview of all activity types
**/activity/account**: Account-related events
**/activity/admin**: Admin-only view of all user activities
**/activity/search**: Search activity
**/activity/downloads**: Download activity

---

## 16. Database Sync Guide

### Sync Architecture

```mermaid
graph TB
    subgraph "Source"
        MYSQL[(MySQL ERP)]
    end
    
    subgraph "Sync Manager"
        SM[Sync Manager]
        CP[Checkpoints]
        ERR[Error Logger]
        LOG[Live Logs]
    end
    
    subgraph "Target"
        SQLITE[(SQLite)]
    end
    
    subgraph "Search"
        ENG[Search Engine]
    end
    
    MYSQL --> SM
    SM --> CP
    SM --> ERR
    SM --> LOG
    SM --> SQLITE
    SM --> ENG
```

### Sync Tables

**CORE_SYNC_TABLES**:
- brands
- categories
- product_group
- products

**Excluded**: transactions, transaction_sell_lines (replaced by product_metrics aggregation)

### Sync Modes

**Full Sync** (`full=True`):
```python
DELETE FROM {table} WHERE source_db_id = ?
# Re-import all rows
```

**Incremental Sync** (`full=False`):
```python
WHERE (updated_at > ? OR (updated_at = ? AND id > ?))
ORDER BY updated_at, id
LIMIT ?
```

**Auto-Detect** (`full=None`):
- Full if never synced
- Incremental if last_sync_at exists

### Batch Processing

**Batch Size**: 2000 rows (configurable via `SYNC_BATCH_SIZE`)

**Fresh Connection**: New MySQL connection per batch (prevents timeout)

**Progress Tracking**: Update sync_jobs.progress after each batch

### Error Handling

**Row-Level Isolation**:
```python
try:
    _upsert_row(conn, table, clean_row, source_db_id)
except Exception as exc:
    log_row_error(database_id, table, source_row_id, str(exc), clean_row, traceback.format_exc())
```

**Error Table**: `sync_errors`
- Stores source_row_id, error_message, raw_payload, traceback
- Never blocks sync

### Checkpoint System

**Table**: `sync_checkpoints`
- Stores last_processed_id and last_processed_updated_at
- UNIQUE(database_id, table_name)

**Resume Logic**:
1. Load checkpoint for table
2. If exists, resume from (updated_at, id)
3. If not, start from beginning
4. Save checkpoint after each batch
5. Clear checkpoint on successful completion

### Stop Mechanism

**Request**: `POST /api/database/<id>/stop`

**Implementation**:
```python
def _is_stop_requested(database_id: int) -> bool:
    row = conn.execute(
        "SELECT stop_requested FROM sync_jobs WHERE database_id = ? ORDER BY id DESC LIMIT 1",
        (database_id,)
    ).fetchone()
    return row and row["stop_requested"] == 1
```

**Check**: Before every batch

**Action**: Save checkpoint and exit cleanly

### Post-Sync Actions

**Only on successful full sync**:
1. Rebuild isolated engine: `get_engine(db_id).rebuild()`
2. Rebuild global engine: `rebuild_global_index()`
3. Clear query cache: `search_cache.clear()`
4. Clear autocomplete cache: `invalidate_autocomplete_cache()`

**Rationale**: Partial/failed syncs should not expose incomplete data

### File**: `modules/sync_manager.py`

---

## 17. Image System

### Image Search Pipeline

```mermaid
graph TD
    A[Upload Image] --> B{ML Available?}
    B -->|Yes| C[MobileNetV2/PyTorch]
    B -->|No| D[Heuristic Extractor]
    C --> E[Extract Labels]
    D --> E
    E --> F[Map to Product Terms]
    F --> G[Generate Query]
    G --> H[Fuzzy Search]
    H --> I[Return Results]
```

### Two-Tier Strategy

**Tier 1 - ML Classification** (Preferred):
- MobileNetV2 via TensorFlow/Keras
- PyTorch alternative
- Top-N predictions from ImageNet
- Mapped to product-domain terms via translation table

**Tier 2 - Heuristic Extractor** (Fallback):
- EXIF metadata (camera model, description, user comment)
- Filename extraction
- Noise token stripping
- Always produces output

### Translation Table

**Purpose**: Map ImageNet classes to product vocabulary

**File**: `modules/image_search.py::_IMAGENET_TO_PRODUCT`

**Examples**:
- "hookah" → "hookah"
- "tobacco" → "tobacco"
- "grinder" → "grinder"
- "glass" → "glass pipe"
- "vape" → "vape"

### Image Proxy

**Purpose**: Bypass CORS restrictions on remote image hosts

**Endpoint**: `GET /api/image-proxy?url=<encoded-url>`

**Security**:
- Domain allowlist (novxcloud.com, localhost, 127.0.0.1)
- Content-Type validation (must start with "image/")
- Header stripping (only Content-Type and Content-Length passed through)
- 15-second timeout

**File**: `routes/search_routes.py::api_image_proxy()`

### Ephemeral Hosting

**Design for Render/ephemeral environments**:
- All processing in-memory (no temp files)
- ML models cached in memory after first load
- No persistent filesystem writes during processing
- Compatible with ~512 MB RAM
- Multi-worker safe

**File**: `modules/image_search.py`

---

## 18. Download Cart

### Architecture

**Storage**: Client-side localStorage

**Key**: `scout_download_cart`

**Max Items**: 500

**Item Structure**:
```javascript
{
  id: String,
  name: String,
  sku: String,
  imageUrl: String,
  sourceDb: String,
  productUrl: String
}
```

### Features

**Add/Remove**: Add items by ID, remove by ID

**Selection**: Multi-select with checkboxes

**Download**:
- Single image: Direct download
- Multiple images: ZIP export via JSZip

**Image Proxy**: Routes through `/api/image-proxy` for CORS bypass

**Activity Logging**: Logs downloads to backend via `/api/auth/log-download`

### API

**Public Methods**:
```javascript
DownloadCart.add(item)
DownloadCart.remove(id)
DownloadCart.has(id)
DownloadCart.clear()
DownloadCart.items()
DownloadCart.count()
DownloadCart.openPanel()
DownloadCart.closePanel()
DownloadCart.downloadSelected()
DownloadCart.downloadAll()
```

**File**: `static/js/download-cart.js`

### ZIP Generation

**Library**: JSZip

**Process**:
1. Fetch images via proxy
2. Add to ZIP with safe filenames
3. Generate blob
4. Trigger download

**Filename Strategy**:
1. Try original filename from URL
2. Fall back to product name + SKU
3. Ensure uniqueness within ZIP

### Authorization

**Requirement**: Login required (enforced by `@login_required` on activity pages)

---

## 19. Security

### Authentication

**Password Hashing**: bcrypt with gensalt()

**Session Management**: Flask sessions with SECRET_KEY

**Role-Based Access**: Decorators (`@login_required`, `@admin_required`)

### SQL Injection Prevention

**Parameterized Queries**: All database queries use parameterized statements

**ORM**: No ORM used, direct SQLite with parameter binding

### XSS Prevention

**Jinja2 Autoescaping**: All template variables auto-escaped

**Manual Escaping**: Explicit escaping in JavaScript (`_esc()` function)

### CORS Protection

**Image Proxy**: Domain allowlist for remote image fetching

**Allowed Domains**: novxcloud.com, localhost, 127.0.0.1

### Input Validation

**Search Query**: Stripped and normalized

**File Uploads**: Size limit (10 MB), MIME type validation, magic byte verification

**API Parameters**: Type conversion with error handling

### Activity Logging

**Audit Trail**: All user actions logged with IP address and user agent

**Security Events**: Login, logout, account changes tracked

### Secrets Management

**SECRET_KEY**: Required in production, generated via secrets.token_hex(32)

**Database Credentials**: Environment variables or .env file

**Password Masking**: Passwords masked in API responses

---

## 20. Performance Optimizations

### Search Performance

**Two-Stage Candidate Selection**:
- Pre-filter with substring check (O(N))
- Score only filtered subset (O(M), M << N)
- **Speedup**: ~100x for specific queries

**Inline Field Scores**:
- Compute field scores during candidate scoring
- Eliminates second scoring loop
- **Speedup**: Eliminates 60+ extra RapidFuzz calls per request

**Pre-Normalized Static Pool**:
- Normalize synonyms and keywords at module load
- Eliminates ~200 redundant normalize() calls per request

**Raw-Pass Early Exit**:
- Skip raw-text scoring when normalized ≥ 95
- **Speedup**: Halves RapidFuzz calls for high-confidence matches

### Benchmark Results

**Index Size**: 40,940 products

| Query | Before | After | Speedup |
|-------|--------|-------|---------|
| hookah | 4,400ms | 30ms | 149× |
| vape | 4,400ms | 43ms | 102× |
| grinder | 4,400ms | 86ms | 51× |
| tobacco | 4,400ms | 53ms | 83× |
| energy drink | 4,400ms | 74ms | 59× |
| blunt wrap | 4,400ms | 289ms | 15× |
| lighter | 4,400ms | 149ms | 30× |
| cigarette | 4,400ms | 502ms | 9× |
| glass pipe | 4,400ms | 803ms | 5.5× |
| smoking stuff | 26,500ms | 1,198ms | 22× |

**Aggregate Mean**: ~323ms (down from ~6,600ms)

### Cache Performance

**Disk Cache**:
- Warm start: ~0.3s (42k products)
- Cold start: ~4-6s (SQLite rebuild)

**Query Cache**:
- Hit rate: ~93% (typical production)
- Latency: <1ms for cache hits

**Autocomplete Cache**:
- TTL: 30 seconds
- Hit rate: ~80% (typical production)
- Latency: <1ms for cache hits

### Concurrency

**Copy-on-Write**:
- Effectively lock-free reads after snapshot
- No blocking of concurrent searches

**Thread Safety**:
- Per-slot locks for disk cache
- Single lock for metrics
- Lock for autocomplete cache

### Memory Management

**Bounded Caches**:
- Query cache: MAX_QUERY_CACHE_ENTRIES (default 1000)
- Autocomplete cache: MAX_AUTOCOMPLETE_CACHE_ENTRIES (default 500)
- Disk cache: MAX_DISK_CACHE_MB (default 500)

**Rolling Windows**:
- Latency windows: METRICS_LATENCY_WINDOW (default 1000)
- Fixed-size deque: O(1) append/pop

---

## 21. Tech Stack

### Backend

**Framework**: Flask 3.0.3

**Language**: Python 3.8+

**Database**: SQLite (local cache), MySQL (source)

**Fuzzy Matching**: RapidFuzz 3.9.3

**MySQL Client**: PyMySQL 1.1.1

**Caching**: Redis 5.0.8 (optional)

**Password Hashing**: bcrypt 4.1.3

**Image Processing**: Pillow ≥11.0.0, numpy ≥2.1.0

**ML (Optional)**: TensorFlow 2.14.0 or PyTorch 2.1.0

### Frontend

**UI Framework**: Bootstrap 5

**Icons**: Bootstrap Icons

**JavaScript**: Vanilla JS

**ZIP Generation**: JSZip (loaded via CDN)

**Charts**: Chart.js (loaded via CDN)

### Deployment

**WSGI Server**: Gunicorn 22.0.0

**Platform**: Render (ready for deployment)

**Process Manager**: Gunicorn workers

### Development

**Testing**: Pytest (optional)

**Environment**: python-dotenv 1.0.1

---

## 22. Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- MySQL (optional, for source database sync)
- Redis (optional, for distributed caching)

### Steps

1. **Clone the repository**
```bash
git clone <repository-url>
cd v8-CWD
```

2. **Create virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set environment variables**
```bash
set SECRET_KEY=your-secret-key-here
# or create .env file
```

5. **Initialize database**
```bash
python app.py  # Runs init_db() on first start
```

6. **Create admin user**
```bash
python create_admin.py
```

7. **Start the application**
```bash
python app.py
```

8. **Open browser**
Navigate to http://127.0.0.1:5000/

---

## 23. Configuration

### Configuration File

**File**: `config.py`

**Key Settings**:

```python
# MySQL Configuration
MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "cloudbbtl_novx",
    "charset": "utf8mb4",
}

# SQLite Configuration
SQLITE_PATH = "db/local.db"
SCHEMA_PATH = "db/schema.sql"

# Flask Configuration
SECRET_KEY = "dev-key-change-in-production"
DEBUG = True
HOST = "0.0.0.0"
PORT = 5000

# Search Configuration
SEARCH_MIN_SCORE = 35.0
SEARCH_DEFAULT_K = 20
SEARCH_MAX_K = 100

# Cache Configuration
CACHE_ENABLED = True
CACHE_DIR = "cache"
CACHE_COMPRESSION = True
CACHE_VERSION = "1"
CACHE_MAX_AGE = 604800  # 7 days
AUTO_CLEANUP = True

# Redis Configuration
REDIS_URL = ""
REDIS_KEY_PREFIX = "fzsearch:"

# Metrics Configuration
METRICS_LATENCY_WINDOW = 1000

# Sync Configuration
SYNC_BATCH_SIZE = 2000
FULL_REBUILD_AFTER_N_INCREMENTALS = 500

# Cache Limits
MAX_QUERY_CACHE_ENTRIES = 1000
MAX_AUTOCOMPLETE_CACHE_ENTRIES = 500
MAX_DISK_CACHE_MB = 500

# Source Priority
SEARCH_SOURCE_PRIORITY = {}
```

---

## 24. Environment Variables

### Required

| Variable | Description | Example |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key for sessions | `python -c 'import secrets; print(secrets.token_hex(32))'` |

### Optional

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment mode | `production` |
| `FLASK_HOST` | Bind address | `0.0.0.0` |
| `FLASK_PORT` | Bind port | `5000` |
| `MYSQL_HOST` | MySQL host | `127.0.0.1` |
| `MYSQL_PORT` | MySQL port | `3306` |
| `MYSQL_USER` | MySQL user | `root` |
| `MYSQL_PASSWORD` | MySQL password | `` |
| `MYSQL_DATABASE` | MySQL database | `cloudbbtl_novx` |
| `REDIS_URL` | Redis connection string | `` |
| `REDIS_KEY_PREFIX` | Redis key prefix | `fzsearch:` |
| `CACHE_ENABLED` | Enable disk cache | `true` |
| `CACHE_DIR` | Cache directory | `cache/` |
| `CACHE_VERSION` | Cache version | `1` |
| `CACHE_MAX_AGE` | Cache max age (seconds) | `604800` |
| `AUTO_CLEANUP` | Cleanup temp files | `true` |
| `METRICS_LATENCY_WINDOW` | Latency window size | `1000` |
| `SEARCH_SOURCE_PRIORITY` | Source priority JSON | `{}` |
| `SEARCH_MIN_SCORE` | Min search score | `35.0` |
| `SEARCH_DEFAULT_K` | Default result count | `20` |
| `SEARCH_MAX_K` | Max result count | `100` |
| `SYNC_BATCH_SIZE` | Sync batch size | `2000` |
| `FULL_REBUILD_AFTER_N_INCREMENTALS` | Compaction threshold | `500` |
| `MAX_QUERY_CACHE_ENTRIES` | Query cache max entries | `1000` |
| `MAX_AUTOCOMPLETE_CACHE_ENTRIES` | Autocomplete max entries | `500` |
| `MAX_DISK_CACHE_MB` | Disk cache max size | `500` |
| `IMAGE_BASE_URL` | Image CDN base URL | `https://novxcloud.com` |

### .env Example

```bash
SECRET_KEY=your-secret-key-here
FLASK_ENV=production
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your-password
MYSQL_DATABASE=cloudbbtl_novx
REDIS_URL=redis://localhost:6379/0
```

---

## 25. Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)
*Overview of search statistics, sync status, and quick links*

### Search Interface
![Search](screenshots/search.png)
*Main search interface with filters and results grid*

### Sync Management
![Sync](screenshots/sync.png)
*Multi-database sync management with real-time progress*

### Analytics
![Analytics](screenshots/analytics.png)
*Search analytics with top queries and trending charts*

### Settings
![Settings](screenshots/settings.png)
*Database connection management*

---

## 26. FAQ

### General

**Q: What is Fuzzy Search?**
A: A production-grade product search platform with fuzzy matching, multi-database sync, and analytics.

**Q: What databases are supported?**
A: MySQL as source, SQLite as local cache. Other databases can be added via sync adapters.

**Q: Is this suitable for large catalogs?**
A: Yes, tested with 40k+ products. Sub-second search with caching.

### Search

**Q: How does fuzzy matching work?**
A: Uses RapidFuzz with three-algorithm blend (token_set_ratio, WRatio, partial_ratio).

**Q: Can I customize the scoring?**
A: Yes, via SEARCH_MIN_SCORE, SEARCH_SOURCE_PRIORITY, and code modifications.

**Q: How are synonyms managed?**
A: Admin can add manually or use AI suggester to generate candidates from weak queries.

### Sync

**Q: How often should I sync?**
A: Depends on data change frequency. Typical: daily or hourly.

**Q: What happens if sync fails?**
A: Row-level errors are logged, sync continues. Checkpoint allows resume.

**Q: Can I sync multiple databases?**
A: Yes, multi-database support with isolated indexes and global search.

### Performance

**Q: Why is my first search slow?**
A: Cold start requires SQLite rebuild (~4-6s for 40k products). Subsequent searches are fast with cache.

**Q: How do I improve cache hit rate?**
A: Increase TTL, use Redis for distributed cache, ensure stable query patterns.

### Deployment

**Q: Can I deploy to Render?**
A: Yes, Procfile and render.yaml included.

**Q: Do I need Redis?**
A: Optional. Falls back to in-memory cache if unavailable.

**Q: What are the resource requirements?**
A: ~512 MB RAM for single worker. Scale horizontally for higher load.

---

## 27. Troubleshooting

### Common Issues

**Slow cold starts**
- Cause: Cache disabled or invalidating
- Fix: Check CACHE_ENABLED, CACHE_VERSION, CACHE_MAX_AGE

**Search returns stale products**
- Cause: Query cache not cleared after sync
- Fix: Verify sync completed successfully (status: ok)

**Autocomplete shows old data**
- Cause: Autocomplete cache not invalidated
- Fix: Check sync succeeded; TTL expires in 30s anyway

**No latency samples in metrics**
- Cause: No searches run yet
- Fix: Normal - percentiles populate after first queries

**Disk cache miss counter rising**
- Cause: Cache corrupted or schema changed
- Fix: Bump CACHE_VERSION to invalidate all slots

**.tmp files accumulating**
- Cause: Server crashed during cache write
- Fix: Set AUTO_CLEANUP=true and restart

**Memory grows after many syncs**
- Cause: Index fragmentation from incremental merges
- Fix: Lower FULL_REBUILD_AFTER_N_INCREMENTALS

**Disk cache growing unbounded**
- Cause: MAX_DISK_CACHE_MB not set
- Fix: Set MAX_DISK_CACHE_MB=500

**Query cache too large**
- Cause: MAX_QUERY_CACHE_ENTRIES too high
- Fix: Reduce via env var

**Compaction rebuild too frequent**
- Cause: FULL_REBUILD_AFTER_N_INCREMENTALS too low
- Fix: Increase threshold

### Debug Mode

Enable debug logging:
```bash
set FLASK_ENV=development
set DEBUG=true
```

Check cache stats:
```bash
curl http://localhost:5000/api/cache/stats
```

View sync logs:
```bash
curl http://localhost:5000/api/database/1/logs
```

---

## 28. Credits

### Core Development
- Search Engine: RapidFuzz library
- Web Framework: Flask
- Database: SQLite, PyMySQL

### Libraries Used
- Flask: Web framework
- RapidFuzz: Fuzzy string matching
- PyMySQL: MySQL client
- Redis: Caching
- bcrypt: Password hashing
- Pillow: Image processing
- JSZip: ZIP generation (client-side)

### Design Inspiration
- Modern e-commerce search patterns
- Production-grade caching strategies
- Multi-tenant database architectures

---

## 29. License

This project is proprietary software. All rights reserved.

---

## 30. Future Roadmap

### Planned Features

**Search Enhancements**
- [ ] Semantic search with embeddings
- [ ] Faceted search with dynamic filters
- [ ] Spell correction with edit distance
- [ ] Query suggestions based on user history

**Performance**
- [ ] Distributed search with Elasticsearch
- [ ] GPU-accelerated ML for image search
- [ ] Async search with Celery
- [ ] CDN integration for static assets

**Analytics**
- [ ] Real-time dashboard with WebSockets
- [ ] Advanced analytics with cohort analysis
- [ ] A/B testing for ranking algorithms
- [ ] Export analytics reports

**Multi-Database**
- [ ] PostgreSQL source support
- [ ] Real-time change data capture
- [ ] Cross-database joins
- [ ] Database sharding

**Security**
- [ ] OAuth2 / SSO integration
- [ ] Two-factor authentication
- [ ] API rate limiting
- [ ] Audit log export

**UI/UX**
- [ ] Mobile-responsive design improvements
- [ ] Dark mode (already implemented)
- [ ] Advanced filtering UI
- [ ] Bulk operations

### Known Limitations

- Single-process architecture (multi-worker requires Redis)
- No native full-text search (relies on fuzzy matching)
- Image search requires optional ML libraries
- No built-in API key authentication
