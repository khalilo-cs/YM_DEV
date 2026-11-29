# ADR-0021: Technology stack - what was adopted, what was deferred, and why

**Context.** Directive section 7 recommends a stack and says to select versions for the actual environment rather
than install everything. This record states, item by item, what the platform uses, what it does not, and what
would make us revisit a decision. "Deferred" means not built; nothing below is claimed as working unless the
FEATURE_STATUS row says so.

## Adopted

| Recommended | How it is used | Evidence |
|---|---|---|
| Python, FastAPI, Pydantic | Core platform, HTTP API, every data contract | whole suite (558 tests) on Python 3.13 and 3.11 |
| Tree-sitter | JavaScript/TypeScript scanning | `twin/js_scanner.py`, `tests/unit/test_js_scanner.py` |
| Python AST | Python scanning, immune rules, plan security review | `twin/scanner.py`, `agents/security_agent.py` |
| Language Server Protocol | A real server (pylsp + pyflakes) run on a sandboxed copy; the platform is the LSP client (stage 30) | `twin/lsp.py`, `tests/integration/test_lsp.py` (17, incl. a hostile server; mutation check 9/9) |
| Static analysis tools | pyflakes through LSP; the platform's own rules (immune system, security review, secret scanning, OSV) | FEATURE_STATUS |
| SQLite | All state, WAL mode, append-only migrations (9), FTS5 for memory search | ADR-0002, `storage/`, `tests/integration/test_memory_search.py` |
| Graph representation | Dependency graph, impact, failure propagation, single points of failure | `twin/graph.py` |
| OpenTelemetry, structured logs, metrics, tracing | Optional exporters, JSON logs, Prometheus endpoint | ADR-0017 |
| Containers, restricted subprocesses, temporary workspaces, resource limits | `docker` and `process` sandbox backends, copy-on-run | ADR-0005, ADR-0009 |
| React, TypeScript, a consistent design system | Web UI, Arabic first; one set of CSS tokens and components (`ui.tsx`, `styles.css`) | `scripts/ui_e2e.py` (72 checks) |
| Tauri | Desktop shell around the web UI (Rust only here) | ADR-0019 |
| Synchronization queues, conflict detection, integrity validation | Signed offline sync bundles, conflicts resolved by people | `continuity/`, ADR-0012 |
| Open model adapters, optional remote adapters, a llama.cpp-compatible runtime | One adapter for any OpenAI-compatible endpoint (llama.cpp server, Ollama, vLLM, hosted) | `mosaic/adapters.py`; **no model was available here, so no real model has been evaluated** |

## Not adopted, with the reason and the trigger to revisit

| Recommended | Decision | Why | Revisit when |
|---|---|---|---|
| SQLAlchemy | Explicit SQL on `sqlite3` | 23 tables plus an FTS5 index, transactions chosen per operation (`BEGIN IMMEDIATE` for compare-and-set claims and the audit chain), FTS5 queries an ORM would not express (ADR-0002); the schema docs are generated from the live database | PostgreSQL is adopted: then a thin dialect layer (SQLAlchemy Core, not the ORM) is the likely choice |
| AsyncIO throughout | FastAPI's async server; the platform core is synchronous, with threads for request handling and **processes** for background runs | the slow work is subprocesses (sandboxed tests, language servers, containers) and SQLite has one writer; separate processes give real timeouts and kills (ADR-0014). Measured API p95 is about 8-10 ms (PERFORMANCE.md) | profiling shows request threads waiting on I/O that async would overlap |
| Rust/C++ for performance-critical parts | Not used in the core | the directive says "when profiling demonstrates a need"; profiling did not (a 1,220-module scan takes 0.15 s) | a measured bottleneck |
| PostgreSQL | Not used | one installation on one host; access is per project. A server shared by several organisations is the case that needs it (DATA_LIFECYCLE.md, entity evaluation) | several hosts write to the same state, or many concurrent writers |
| Organisations and workspaces as entities | Not modelled | same reason; projects and memberships cover one installation | multi-tenant deployment |
| PyTorch | Not used | nothing in the platform trains or runs a model locally; research runs are benchmark scenarios, not training | a research question that needs training or local inference experiments |
| Embedding model adapters and a vector index | Not built; memory search is lexical (FTS5, BM25) | no embedding model is available offline here, and a vector index without a measured gain over lexical search would be untested complexity | an embedding model is available and a benchmark shows better retrieval than FTS5 on the platform's own memory |
| Mobile app | Not built | no Android SDK in this environment | SDK available; the sync format it would use already exists |

**Consequences.** The platform installs with Python packages only (plus optional Node.js for the UI build and
Docker for the container sandbox) and runs offline. The cost of the explicit-SQL choice is paid if PostgreSQL is
needed; the cost of lexical search is that synonyms and paraphrases are not found. Both are stated in
FEATURE_STATUS rather than hidden.
