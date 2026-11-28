# Performance and resource use

Measured by `tests/performance/test_budgets.py` (part of the regular suite; budgets are several times the
measured values so they catch order-of-magnitude regressions, not noise). Run with
`pytest tests/performance -s` to print the measurements.

**Environment of the run below:** 4 vCPU Intel Xeon @ 2.30 GHz, Linux 6.18, Python 3.13.18, SQLite (WAL),
Docker 29.10 with the sandbox image already built; 2026-11-28.

| Operation | Measured | Budget (test fails above) |
|---|---|---|
| Scan a project of 1,220 modules (1,000 Python in import chains + 200 ES modules), 1,199 edges | 0.15 s, +4.8 MB peak RSS | 30 s |
| `GET /api/v1/health` | p50 6.9 ms, p95 8.0 ms | p95 200 ms |
| `GET /api/v1/projects` | p50 7.5 ms, p95 9.1 ms | p95 300 ms |
| `GET /api/v1/system/status` (counts, queue, isolation report, resources) | p50 8.2 ms, p95 10.3 ms | p95 2 s |
| Audit events written (HMAC-chained, one transaction each) | 558 / s | 2,000 in 60 s |
| Verify the audit chain of 2,000 events | 0.02 s | 20 s |
| Memory records written (one transaction each) | 509 / s | 3,000 in 90 s |
| Query 1,000 memory records | 0.016 s | 5 s |
| Run a small pytest suite in the process sandbox (copy, uid drop, netns, rlimits, report) | 0.44 s | 30 s |
| Same in a container (`--network none`, read-only, cap-drop ALL) | 0.54 s | 60 s |

From the benchmark (`docs/BENCHMARK_METHODOLOGY.md`, 24 scenarios): mean time to recovery 1.77 s (process) and
2.74 s (docker); CPU 41 s for the whole process-backend run.

## What these numbers do and do not say

* They are single-machine measurements on small synthetic inputs; real projects with large test suites are
  dominated by their own test time, which the platform runs at least twice (baseline) plus once per simulation and
  once for verification.
* Writes are deliberately one transaction per record (durability first); bulk imports (advisories) use batches.
* The API numbers are in-process (TestClient), without network or TLS.
* Under the docker backend, CPU used inside containers is not counted in the benchmark's CPU figure.
