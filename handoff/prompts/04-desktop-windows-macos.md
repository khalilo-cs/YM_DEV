# برومبت: تطبيق سطح المكتب لويندوز وماك، مع التوقيع والتحديث التلقائي

> بناء حزم سطح المكتب لويندوز (.msi/.exe) وماك (.dmg) إضافة إلى لينكس، وتوقيعها، وإضافة تحديث تلقائي موقّع.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/04-desktop-windows-macos.md.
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

## Task 04: Desktop app for Windows and macOS, code signing and auto-update

Goal: Produce signed desktop packages for Windows and macOS with signed auto-update, keeping the Linux guarantees (no native commands for the page, navigation guard, server lifecycle).

Current state: The Tauri 2 shell is built and verified on Linux only (desktop E2E 17/17). The shell's server lifecycle uses Linux PR_SET_PDEATHSIG; the process sandbox backend needs Linux features.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- Windows and macOS build machines or CI runners
- Code-signing certificates and an update key, provided as CI secrets (never committed)

Relevant code and documents:
- apps/desktop/src-tauri/src/backend.rs
- apps/desktop/src-tauri/tauri.conf.json
- apps/desktop/src-tauri/capabilities/default.json
- scripts/desktop_e2e.py
- docs/DESKTOP.md
- docs/adr/0019-desktop-shell-tauri.md

Steps:
1. Add CI jobs building the bundles per OS; keep the Linux .deb job.
2. Port the server-lifecycle guarantee: Windows Job Objects (kill on close), macOS parent watch.
3. On Windows require the docker backend (or WSL2) and explain it in the failure page.
4. Add signing/notarisation steps reading certificates from CI secrets; add tauri-plugin-updater with signature verification.
5. Run scripts/desktop_e2e.py on Windows (tauri-driver supports it); write a manual checklist for macOS where tauri-driver is unavailable.

Acceptance criteria (all must hold, with evidence):
- Signed bundles produced by CI for Windows and macOS
- Desktop E2E passes on Linux and Windows; the macOS checklist is executed and recorded
- Update packages are rejected when their signature is wrong (test)

Verification commands:
- `python scripts/desktop_e2e.py`
- `(cd apps/desktop/src-tauri && cargo test)`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
