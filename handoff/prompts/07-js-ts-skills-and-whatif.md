# برومبت: مهارات متعلَّمة و«ماذا لو» لمشاريع JS/TS

> أن تتعلم المنصة من إصلاحات JS/TS الموثّقة كما تفعل مع بايثون، وأن تعمل سيناريوهات «ماذا لو» على وحدات JS/TS.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/07-js-ts-skills-and-whatif.md.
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

## Task 07: Learned skills and counterfactual scenarios for JS/TS

Goal: Extend learned skills (token_rename) and counterfactual scenarios to JavaScript/TypeScript.
Depends on: item 06 (see handoff/PLAN_AR.md).

Current state: learning/skills.py applies token_rename to Python; simulation/counterfactual.py refuses non-Python modules.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- None beyond the repository

Relevant code and documents:
- src/yemendev/learning/skills.py
- src/yemendev/learning/experience.py
- src/yemendev/simulation/counterfactual.py
- src/yemendev/twin/js_scanner.py

Steps:
1. Implement JS/TS token rename on Tree-sitter identifier nodes only (never strings or comments).
2. Extract candidate skills from verified JS repairs; validate in the sandbox before promotion.
3. Add module_unavailable for JS/TS modules in the counterfactual engine.
4. End-to-end test: a JS repair verified once, the learned skill repairs a second project.

Acceptance criteria (all must hold, with evidence):
- Skill transfer works for a JS project (end-to-end test)
- Strings and comments containing the identifier are untouched (test)
- Counterfactual scenario on a JS module reports impacted tests

Verification commands:
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
