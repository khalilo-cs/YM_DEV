# Architecture Decisions (index)

| ADR | Title | Status |
|---|---|---|
| [0001](adr/0001-modular-monolith.md) | Modular monolith in one Python package | Accepted |
| [0002](adr/0002-sqlite-stdlib-storage.md) | stdlib `sqlite3` with hand-written migrations | Accepted |
| [0003](adr/0003-approvals-bound-single-use.md) | Approvals bound to an operation digest, single-use | Accepted |
| [0004](adr/0004-hmac-chained-audit.md) | HMAC hash-chained audit log | Accepted |
| [0005](adr/0005-sandbox-process-isolation.md) | Process-level sandbox with network namespace | Accepted |
| [0006](adr/0006-full-content-patches.md) | Repairs as full-content patches with original-hash preconditions | Accepted |
| [0007](adr/0007-project-scoped-authorization.md) | Project-scoped authorization, token role as ceiling | Accepted |
| [0008](adr/0008-rate-limiting-and-token-expiry.md) | In-process rate limiting and mandatory token expiry | Accepted |
| [0009](adr/0009-container-sandbox-backend.md) | Pluggable execution backend with Docker container sandbox | Accepted |
| [0010](adr/0010-per-project-sandbox-images.md) | Per-project sandbox images (wheels only) and `auto` default backend | Accepted |
| [0011](adr/0011-agents-fixed-allow-lists.md) | Agents with fixed allow-lists, recorded runs, conflict policy | Accepted |
| [0012](adr/0012-signed-offline-sync-and-passports.md) | Signed offline sync bundles and continuity passports | Accepted |
| [0013](adr/0013-web-ui-static-same-origin.md) | Web UI as a static, same-origin client of the public API | Accepted |
| [0014](adr/0014-orion-queue-process-per-run.md) | ORION queue with one supervised process per run | Accepted |
| [0015](adr/0015-tree-sitter-js-ts-understanding.md) | Tree-sitter for JavaScript/TypeScript understanding | Accepted |
| [0016](adr/0016-offline-supply-chain-security.md) | Offline supply-chain security: secrets, SBOM, OSV advisories | Accepted |
| [0017](adr/0017-observability-without-mandatory-infrastructure.md) | Observability without mandatory infrastructure | Accepted |
| [0018](adr/0018-javascript-typescript-test-execution.md) | JavaScript/TypeScript test execution and repair with node:test | Accepted |
| [0019](adr/0019-desktop-shell-tauri.md) | Desktop app as a Tauri shell around the platform's own web UI | Accepted |
| [0020](adr/0020-recurring-schedules.md) | Recurring schedules act as their creator, inside ORION | Accepted |
| [0021](adr/0021-technology-stack-decisions.md) | Technology stack: what was adopted, what was deferred, and why | Accepted |
