# برومبت: الوصول عبر الشبكة بأمان: TLS ووكيل عكسي وتدوير الرموز

> تشغيل الخادم خلف وكيل عكسي مع TLS بشكل موثّق ومختبَر، وتمييز عنوان العميل الحقيقي لتحديد المعدل، وتدوير الرموز.
>
> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:
> `python handoff/tools/generate.py --item <رقم>`

````text
You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository https://github.com/khalilo-cs/YM_DEV, branch ccr-5b7e38f8-g2boke; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md and handoff/remaining/11-tls-proxy-token-rotation.md.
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

## Task 11: Network access: TLS, reverse proxy and token rotation

Goal: Make network deployment safe: TLS (direct or via a reverse proxy), trusted-proxy client IPs for rate limiting, and token rotation.

Current state: serve binds 127.0.0.1 without TLS (A-14 partially open); rate limiting keys on the socket peer; tokens expire and can be revoked but not rotated.

Prerequisites (check first; if one is missing, stop and report exactly what is needed):
- None beyond the repository

Relevant code and documents:
- src/yemendev/api/app.py (rate limiting, client host)
- src/yemendev/security/ratelimit.py
- src/yemendev/security/tokens.py
- docs/DEPLOYMENT.md
- docs/AUDIT_REPORT.md (A-14)

Steps:
1. Add a trusted_proxies setting; honour X-Forwarded-For only from those peers (test spoofing from others).
2. Add `yemendev token rotate` and `POST /api/v1/tokens/rotate` with a short grace period; audited.
3. Add optional TLS to `serve` (certificate/key paths); document Caddy and nginx setups.
4. Update A-14 and the threat model.

Acceptance criteria (all must hold, with evidence):
- Spoofed X-Forwarded-For from an untrusted peer is ignored (test)
- Rotation issues a new token and the old one stops working after the grace period (test)
- TLS serve works with a test certificate (test); DEPLOYMENT.md updated

Verification commands:
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
- `.venv/bin/ruff check src tests scripts benchmarks handoff`
- `.venv/bin/mypy src`
- `.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs`
````
