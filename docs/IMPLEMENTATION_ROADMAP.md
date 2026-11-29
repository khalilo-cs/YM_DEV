# Implementation Roadmap

Working in independently verifiable stages. "Done" = acceptance tests pass in CI/local.

| Stage | Scope | Status |
|---|---|---|
| 0 | Repository & environment audit, ADRs, risk register | Done |
| 1 | Foundation: contracts, SQLite + migrations, audit log, governance/approvals, evidence, memory | **Done - 31 tests passing** |
| 2 | Project intelligence: scanner, dependency extraction, import graph, memory population | **Done - 43 tests total** |
| 3 | Sandbox execution, pytest runner (JUnit parsing), diagnostics | **Done - 62 tests total** |
| 4 | Verified repair lifecycle + skill engine | **Done - 86 tests total** |
| 5 | ORION persistent orchestration, crash resume, fault injection | **Done - 102 tests total; MVP criteria 1-18 demonstrated** |
| 6 | HTTP API + CLI | **Done - 115 tests total** |
| 7 | Independent audit of stages 1-6, fixes, regression tests | **Done - see AUDIT_REPORT.md** |
| 8 | Resilience benchmark harness (reproducible runs, fault scenarios, metrics, stored results) | **Done - 15/15, mutation-checked** |
| 9 | Per-project authorization (A-11), token expiry, rate limiting | **Done** |
| 10 | Container sandbox backend (Docker) for non-root hosts | **Done - verified with real containers** |
| 11 | Make `docker` the recommended default where available (`auto` + warnings); per-project sandbox images | **Done - 197 tests; benchmark 15/15 on auto** |
| 11b | Agents as real components (registry, runner, security agent, conflict policy); generated reference docs + drift test; directive section-18 documents | **Done - 215 tests** |
| 12 | Predictive risk engine + causal analysis (directive 5.5, 5.6) | **Done** |
| 13 | Digital immune system + continuity debt (5.9, 6.6) | **Done** |
| 14 | Counterfactual future engine (6.2) | **Done** |
| 15 | Synchronization + digital continuity passport (5.10, 6.3) | **Done** |
| 16 | Web UI, Arabic/English (16, 17) | **Done - 256 tests; browser E2E 34/34 (`scripts/ui_e2e.py`)** |
| 17 | ORION queue, scheduling, retries (5.2) | **Done - see ADR-0014; browser E2E 36/36** |
| 18 | JS/TS scanning (Tree-sitter), SBOM, secret and vulnerability scanning, observability (logs, metrics, OpenTelemetry), installer | **Done** |
| 19 | Continuity: verified backups, restore, checkpoints, recovery readiness | **Done** |
| 20 | Benchmark: all §15 scenario categories, metrics, comparison arms A-E, results API | **Done (B not run: no model)** |
| 21 | UI: every required area (dashboard resources/readiness, project memory/history/vulnerabilities/SBOM/checkpoints, security, continuity, research, queue) | **Done - browser E2E 56/56** |
| 22 | JS/TS test execution and repair (node:test, both backends) | **Done - see ADR-0018** |
| 23 | Desktop app (Tauri 2) around the web UI | **Done (Linux) - desktop E2E 17/17, ADR-0019** |
| 24 | ORION recurring schedules; prompt-injection defences; JS/TS plan review | **Done - ADR-0020** |
| 25 | Process-count limit (process sandbox); data retention and entity evaluation (section 9) | **Done** |
| 26 | UI sub-items of section 16: incidents, risks, failure propagation, skill lab, policy violations, permissions, confidence, model usage | **Done - browser E2E 66/66** |
| 27 | Project architect and research agents (section 11); scanner skips environments/caches by marker | **Done - browser E2E 69/69** |
| 28 | Test generation where justified (phase 4): validated import smoke tests for untested modules | **Done - browser E2E 70/70** |
| 29 | Resource tests and performance evaluation (section 14, phase 11) | **Done - docs/PERFORMANCE.md** |
| 30 | Technology stack items: memory full-text search (FTS5), Language Server Protocol client with a sandboxed pylsp, stack decisions (ADR-0021) | **Done - 558 tests; browser E2E 72/72** |
| blocked | Real-model evaluation, comparative baseline B, Android/desktop builds (no model / SDKs here) | Blocked in this environment |
| later | Desktop (Tauri) and mobile companion apps, real-model evaluation | Not started |
