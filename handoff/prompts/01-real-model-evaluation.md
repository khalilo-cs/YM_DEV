# برومبت: تقييم الإصلاحات بنموذج ذكاء اصطناعي حقيقي (الذراع B)

> قياس جودة الإصلاحات التي يقترحها نموذج ذكاء اصطناعي حقيقي، وتشغيل الذراع B في مقارنة الأذرع A–E، ونشر الأرقام كما هي.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/01-real-model-evaluation.md.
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

## Task 01: Real-model evaluation and comparison arm B

Goal: Run comparison arm B (repairs proposed by a real model) and report measured results next to arms A, C, D and E.

Current state: The OpenAI-compatible adapter, prompt-injection defences and arm B wiring exist and are tested with a protocol stub only. No real model has ever been run; no number may be estimated in its place.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- A reachable OpenAI-compatible endpoint (llama.cpp server, Ollama, vLLM or a hosted service), configured through YEMENDEV_MODEL_BASE_URL, YEMENDEV_MODEL_NAME and optionally YEMENDEV_MODEL_API_KEY_ENV; `yemendev status` must report it available
- If the model is hosted outside the machine: the owner's explicit consent to send project code

Relevant code and documents:
- src/yemendev/mosaic/adapters.py
- src/yemendev/recovery/model_proposer.py
- src/yemendev/benchmarks/compare.py
- docs/BENCHMARK_METHODOLOGY.md
- tests/security/test_prompt_injection.py

Steps:
1. Confirm availability and record model name, version, quantisation and hardware.
2. Run `yemendev bench --compare --arms ABCDE` with at least 5 seeds; keep every report.
3. Add at least 10 scenarios based on real bug patterns (fixtures written for the benchmark, or taken from projects whose licences allow it), each with a deterministic oracle.
4. Report per arm: correct repairs, repairs rejected by simulation, injection signals, tokens, wall time; include failures and refusals.
5. Store the JSON reports in benchmarks/results/ and update docs/BENCHMARK_METHODOLOGY.md and docs/FEATURE_STATUS.md (arm B row).

Acceptance criteria (all must hold, with evidence):
- benchmarks/results/ contains arm B reports with model metadata (name, version, quantisation, hardware, seed)
- docs/BENCHMARK_METHODOLOGY.md shows arm B next to A, C, D, E with the real numbers, including its failures
- No change to arms A, C, D, E results beyond run-to-run noise; full suite passes

Verification commands:
- `.venv/bin/yemendev status`
- `.venv/bin/yemendev bench --compare --arms ABCDE --seed 7`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
