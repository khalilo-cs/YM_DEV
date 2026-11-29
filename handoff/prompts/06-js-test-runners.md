# برومبت: مشغّلات اختبار JS إضافية: vitest وjest وmocha

> تشغيل اختبارات المشاريع التي تستخدم vitest أو jest أو mocha داخل العزل وقراءة نتائجها بدقة، كما يحدث اليوم مع `node:test`.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/06-js-test-runners.md.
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

## Task 06: Additional JavaScript test runners: vitest, jest, mocha

Goal: Support vitest, jest and mocha suites in the sandbox with strict JSON report parsing, alongside node:test.

Current state: sandbox/suites.py detects node:test only and reports other runners as unsupported (never as passed).

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- Runner packages present in the fixture projects' node_modules, installed from a local npm cache so tests run offline

Relevant code and documents:
- src/yemendev/sandbox/suites.py
- src/yemendev/sandbox/node_runner.py
- src/yemendev/sandbox/testrunner.py
- docs/adr/0018-javascript-typescript-test-execution.md
- tests/integration/ (JS tests)

Steps:
1. Detect the runner from package.json (test script and devDependencies); refuse arbitrary script options, as for node:test.
2. Run jest `--json --outputFile`, vitest `--reporter=json --outputFile`, mocha `--reporter json`; parse strictly; a malformed, truncated or missing report is a runner error.
3. Map statuses to the existing TestCase outcomes; keep file keys relative.
4. Fixtures per runner; skip with an explicit reason when the runner package is absent.

Acceptance criteria (all must hold, with evidence):
- Passing, failing and erroring suites reported correctly for each runner on both backends
- Hostile reports (malformed JSON, huge files, wrong counts) never count as passes
- Repair flow works for a JS project using one of the new runners

Verification commands:
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
