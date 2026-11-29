# برومبت: استكمال الواجهة: ترجمة رسائل الخادم، وكتابة الخطة من الواجهة، والرسوم البيانية

> ترجمة رسائل الخادم (الأخطاء والأسباب) إلى العربية داخل الواجهة، وكتابة خطة إصلاح من الواجهة مع معاينة الفروق، ورسوم بيانية للمقياس والأداء والمخاطر.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/18-ui-completeness.md.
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

## Task 18: UI completeness: translated server messages, in-UI plan authoring, charts

Goal: Translate server messages in the Arabic UI, add in-UI plan authoring with diff preview, and add accessible charts.

Current state: FEATURE_STATUS: API values shown untranslated; no in-UI plan authoring; no charts beyond the dependency graph.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- None beyond the repository (Node.js for the UI build)

Relevant code and documents:
- apps/web/src/
- apps/web/e2e/ui_e2e.cjs
- src/yemendev/api/app.py (error responses)
- src/yemendev/core/contracts.py (ErrorCode)

Steps:
1. Return stable message codes with parameters in API errors and reasons; translate them in i18n.ts (the TypeScript dictionary must stay complete).
2. Add a plan editor that builds the same plan JSON the CLI accepts; server-side validation; the approval flow is unchanged.
3. Add charts for benchmark history, performance and risk trends; check contrast in both themes.
4. Add browser E2E checks for each.

Acceptance criteria (all must hold, with evidence):
- No untranslated server message in the Arabic UI for the covered flows (E2E)
- A plan written in the UI produces the same approval as the CLI (E2E)
- Charts show the same numbers as the API (E2E)

Verification commands:
- `(cd apps/web && npx tsc --noEmit && npm run build)`
- `python scripts/ui_e2e.py`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
