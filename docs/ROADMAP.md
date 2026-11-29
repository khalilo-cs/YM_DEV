# Roadmap

Two views of the same plan:

* **Engineering stages** (what has been built, stage by stage, with acceptance results):
  [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md).
* **Product timeline** (12 months to v1.0 with milestones M1-M3, team and cost scenarios):
  Arabic proposal, sections 9-11, [proposal/YEMENDEV_AI_Project_Proposal.pdf](proposal/YEMENDEV_AI_Project_Proposal.pdf).

## Directive phases vs. status

| Phase | Status |
|---|---|
| 0 Audit | Done |
| 1 Core foundation | Done |
| 2 Project intelligence | Done for Python and JavaScript/TypeScript (Tree-sitter analysis; `node:test` execution and repair); language-server diagnostics for Python |
| 3 Intelligence & orchestration | Partial (orchestration with queue/scheduling/retries/timeouts and agents done; no model evaluated) |
| 4 Verified repair | Done |
| 5 Continual learning | Done (one skill kind) |
| 6 Offline continuity | Done for file-based sync (checkpoints, resume, offline workflow, signed sync bundles) |
| 7 Risk & simulation | Done for the current scope (risk engine, anomalies, causal analysis, immune system, counterfactual engine) |
| 8 Security & governance | Done for the current scope |
| 9 User interfaces | CLI, API, web UI (Arabic/English) and desktop app (Tauri, Linux); mobile app not built (no Android SDK) |
| 10 Research & benchmarking | Partial (24-scenario benchmark, arms A, C, D, E; baseline B needs a model; preliminary literature review) |
| 11 Product readiness | Partial (installer, backups/restore, retention, performance budgets, desktop package; no release, external audit or licence decision) |

Next engineering work: real-model evaluation and comparative baseline B (need a model), a systematic literature
and patent review, mobile companion (needs the Android SDK), Windows/macOS desktop builds, an external security
audit, and PostgreSQL if a multi-host deployment is needed (ADR-0021).
