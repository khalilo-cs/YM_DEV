# برومبت: تطبيق الجوال المرافق (أندرويد)

> تطبيق جوال لمتابعة المشاريع والمهام والموافقة على الإصلاحات وتلقي التنبيهات. لا يشغّل اختبارات على الجوال؛ الخادم يبقى على جهاز المطوّر أو الشركة.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/03-android-companion.md.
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

## Task 03: Android companion app

Goal: Build an Android companion (status, tasks, approvals, notifications) that talks to an existing YEMENDEV server; no project code runs on the phone.
Depends on: item 11 (see handoff/PLAN_AR.md).

Current state: Not started: no Android SDK in the build environment. The web UI and API it would use exist.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- Android SDK, NDK and JDK 17 installed; an emulator or device for tests
- A secure way for the phone to reach the server (item 11: TLS behind a reverse proxy, LAN or VPN)

Relevant code and documents:
- apps/web/
- apps/desktop/ (Tauri 2 configuration and CSP)
- src/yemendev/api/app.py
- src/yemendev/governance/approvals.py
- docs/adr/0019-desktop-shell-tauri.md

Steps:
1. Write an ADR choosing Tauri 2 mobile (reuse of apps/web) or native Kotlin, with reasons.
2. Scope v1: sign-in, dashboard, task list and detail, approval decisions, readiness; read-only otherwise.
3. Store the token in the Android Keystore; never in plain preferences or logs.
4. Offline: show cached state labelled with its age; decisions require a live server.
5. Automate an emulator E2E: sign in, open a task, approve as a second human, self-approval refused.

Acceptance criteria (all must hold, with evidence):
- A reproducible APK build command documented in docs/
- Emulator E2E passes: sign-in, approval by a second human, self-approval refused
- No token readable outside the Keystore; CSP as strict as the desktop shell

Verification commands:
- `(cd apps/mobile && <documented build command>)`
- `<documented emulator E2E command>`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
