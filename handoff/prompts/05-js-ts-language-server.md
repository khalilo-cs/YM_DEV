# برومبت: خادم لغة لـ JavaScript/TypeScript

> توسيع تكامل LSP الحالي (بايثون) ليشمل JS/TS عبر typescript-language-server، بنفس العميل المحصَّن ونفس العزل.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/05-js-ts-language-server.md.
Set up: scripts/install.sh --actor <name> --token-file <file> --dev --with-lsp
Confirm the baseline before you start: .venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
(expected: everything passes; Docker-dependent tests run only when a Docker daemon is available).

Rules (non-negotiable):
1. Never fabricate results, measurements or test outcomes. If something cannot run here, say so and mark it BLOCKED.
2. Every feature gets automated tests. Every bug you find gets a regression test and an entry in
   docs/AUDIT_REPORT.md.
3. Never weaken, skip or delete a failing test to get green; fix the cause.
4. Check every important defence with a mutation check: break it on purpose and confirm that a test fails.
5. Project code, model output, language-server output and anything downloaded are untrusted. Run untrusted code
   only in the sandbox (sandbox/workspace.py), validate all input, and keep every change to a real project behind
   the human approval flow (a different human approves; agents and models never approve).
6. Keep docs/FEATURE_STATUS.md honest (NOT STARTED / IMPLEMENTED / TESTED / VERIFIED / EXPERIMENTAL / BLOCKED);
   VERIFIED only with end-to-end evidence. Update CHANGELOG.md and docs/IMPLEMENTATION_ROADMAP.md; record
   significant decisions as a new ADR in docs/adr/ and list it in docs/ARCHITECTURE_DECISIONS.md.
7. No secrets in commits. Do not add a LICENSE file unless the owner has chosen a licence. Do not publish,
   release or deploy anything without the owner's explicit permission.
8. Work in small, verifiable steps; commit and push each verified step to the working branch.
9. Before finishing run: .venv/bin/ruff check src tests scripts benchmarks handoff; .venv/bin/mypy src; .venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs;
   python scripts/ui_e2e.py if the web UI changed; python scripts/desktop_e2e.py if the desktop app changed.
10. Report to the owner in Arabic: what was done, what was tested with the actual numbers, what remains, and
    what is blocked and why. If a prerequisite below is missing, stop and ask for exactly that.

## Task 05: JavaScript/TypeScript language server

Goal: Add a JS/TS language server (typescript-language-server + typescript) to the existing hardened LSP client, on both sandbox backends.

Current state: twin/lsp.py supports pylsp only (ServerSpec PYLSP). The client hardening and Workspace.spawn are language-independent.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- The typescript and typescript-language-server npm packages available offline (npm pack tarballs fetched once on a machine with network)

Relevant code and documents:
- src/yemendev/twin/lsp.py
- src/yemendev/sandbox/workspace.py (spawn)
- src/yemendev/sandbox/image.py (NODE_STEP, LSP_STEP)
- tests/integration/test_lsp.py
- apps/web/src/pages/Projects.tsx (LspPanel)

Steps:
1. Generalise ServerSpec so a server can be a Node program (interpreter from the backend, server path from settings or the image); keep `-I`-style protection: project files must never be able to replace the server (no resolution from the project directory).
2. Install the server into the image offline (`--with-lsp` covers both servers) and add a setting for the process backend.
3. Select servers per language from the files present; report per-server results.
4. Fixture: a TS project with a type error and an unused import; assert exact diagnostics on both backends.
5. Re-run the hostile-server tests against the generalised client; add a mutation check for the new resolution guard.

Acceptance criteria (all must hold, with evidence):
- Real diagnostics for the TS fixture on process and docker backends
- A project file named like the server cannot replace it (test)
- Hostile-server tests and mutation check pass; UI panel shows each server
- docs/FEATURE_STATUS.md LSP row updated

Verification commands:
- `.venv/bin/python -m pytest tests/integration/test_lsp.py -q`
- `.venv/bin/yemendev sandbox build-image --with-node --with-lsp`
- `python scripts/ui_e2e.py`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
