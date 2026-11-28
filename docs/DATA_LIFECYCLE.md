# Data lifecycle: entities, sensitive data and retention

Directive section 9 asks to *evaluate* a list of entities, to protect sensitive data and to define deletion and
retention policies. This document records that evaluation against the actual schema
([DATABASE_SCHEMA.md](DATABASE_SCHEMA.md), generated from the code; 21 tables, 8 migrations).

## 1. Entity evaluation

| Directive entity | Decision | Where it lives / why not |
|---|---|---|
| users | **merged** | humans are actor refs (`human:<name>`) bound to `api_tokens`; no passwords or profiles are stored |
| organizations, workspaces | **not needed (single host)** | the platform serves one installation; access is per project (`project_members`). Revisit for a shared multi-tenant server |
| projects | table | `projects` |
| project_versions, project_components, dependencies | **merged** | each scan is a versioned snapshot (`project_scans.snapshot_json`: files, modules, edges, declared dependencies, languages) |
| project_observations, project_requirements, project_constraints, decisions | **merged** | `memory_records` categories `observation`, `requirement`, `constraint`, `technical_decision` (with validity conditions and evidence) |
| memory_records, memory_evidence | table / merged | `memory_records.evidence_ids` links to `evidence_records` |
| tasks, task_steps | tables | plus `task_queue` and `task_events` (execution trace) |
| agents, agent_runs | registry in code / table | agents are fixed code with allow-lists (not data); `agent_runs` records every run |
| events | table | `task_events` (per task), `audit_events` (platform-wide) |
| anomalies, risk_assessments | **computed, not stored** | derived from scans and history on request (`/projects/{id}/risks`, `/immune`); results that matter are kept as evidence |
| recovery_plans, recovery_executions, checkpoints, rollback_records | **merged** | plans and their outcomes are task step outputs; checkpoints are files under `checkpoints/` with a manifest; rollbacks are task steps + evidence |
| skills, skill_versions, skill_tests, skill_validation_runs | tables / merged | `skills` (one row per version, content hash), test cases inside the spec, `skill_validation_runs` |
| model_providers, model_configurations | **configuration** | one OpenAI-compatible endpoint from settings; no credentials in the database |
| permissions | **code** | static policy (`governance/policy.py`) + `project_members` |
| approval_requests, approval_decisions | table | the decision is part of `approval_requests` (decided_by, decided_at, reason) |
| audit_events, evidence_records | tables | HMAC chain; evidence anchored in the chain |
| synchronization_jobs, synchronization_conflicts | tables | `sync_jobs`, `sync_conflicts` |
| benchmark_runs, experiment_results | **files** | JSON reports under `benchmarks/results` and `<data>/benchmarks`, served by the research API |
| (added) advisories, advisory_imports, backups, schedules, schema_migrations | tables | vulnerability database, backup history, recurring work, schema versioning |

## 2. Sensitive data

* API tokens: only SHA-256 hashes are stored; every token expires; revocation is immediate.
* Signing (Ed25519) and audit (HMAC) keys: files in `keys/` (directory 0700, files 0600), never in the database.
* Model API keys: never stored - settings name the environment variable that holds the key.
* Logs and evidence are passed through redaction; secret scanning reports locations, never values.
* Backups contain the keys and are written 0600; protect them like the keys themselves.

## 3. Retention and deletion

| Data | Policy |
|---|---|
| Audit events, evidence, agent runs, task history, approvals, memory, skills, schedules, backup history | **kept** (append-only record; memory and skills change status - stale, superseded, deprecated - instead of being deleted) |
| A project and its scans, memory, tasks, memberships | deleted together (foreign-key cascade) only when the project is deleted |
| Residue of interrupted runs (`runs/<id>` in data and workspaces) | pruned when no running queue entry owns it and it is older than one hour |
| Stray test workspaces (`ydv-ws-*`) | pruned when older than one day (a workspace lives for one test run) |
| Backup archives | keep the newest *N* (default 5) and always the newest verified one; others pruned when older than the age limit (default 30 days); the history row stays |
| Checkpoints | kept by default; with `--checkpoints`, pruned for tasks that **ended** more than the age limit ago; never for a task that has not ended |
| Local benchmark reports | kept (small, they are experiment records) |

`yemendev maintenance prune [--older-than 30d] [--keep-backups 5] [--checkpoints] [--apply]` (admin;
`POST /api/v1/maintenance/prune`) lists what would be removed and why; with `--apply` it deletes those files and
writes one audit event naming them. Run it from cron or after `backup create`.
