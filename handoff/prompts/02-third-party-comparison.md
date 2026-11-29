# برومبت: المقارنة مع أدوات ووكلاء طرف ثالث

> مقارنة المنصة بأدوات إصلاح برمجي معروفة (وكلاء برمجة مفتوحة المصدر) على مهام مشتركة وبمقاييس مشتركة، ويُفضَّل أن يجريها مقيِّم مستقل.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/02-third-party-comparison.md.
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

## Task 02: Comparison with third-party repair tools and agents

Goal: Compare YEMENDEV AI with established third-party repair tools on shared real tasks under the same model and budget.
Depends on: item 01 (see handoff/PLAN_AR.md).

Current state: Arms A, C and D are constructed for this benchmark; no third-party tool has been compared.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- Item 01 done (a real model is available)
- A task corpus whose licence allows this use, chosen and documented before running anything
- Compute for running every tool with the same model and budget

Relevant code and documents:
- src/yemendev/benchmarks/
- docs/BENCHMARK_METHODOLOGY.md
- docs/RESEARCH_PLAN.md
- docs/LITERATURE_REVIEW.md

Steps:
1. Write a pre-registered evaluation protocol (tools, tasks, metrics, budget, number of runs) in docs/ before running.
2. Add an adapter per tool that runs it in an isolated copy and collects its patch.
3. Score every patch with the same oracle (project tests in the sandbox) and record regressions.
4. Publish all runs, including the ones where other tools win.

Acceptance criteria (all must hold, with evidence):
- A protocol document dated before the first run
- Stored raw results for every tool and task
- A results section with limitations

Verification commands:
- `.venv/bin/yemendev bench --compare --arms ABCDE`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
