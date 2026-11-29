"""Single source of truth for what is NOT done yet in YEMENDEV AI 0.1.0.

`generate.py` turns every item into an Arabic explanation (handoff/remaining/) and a ready-to-use English prompt
for a coding agent (handoff/prompts/). Edit this file, then run `python handoff/tools/generate.py`; the test
`tests/regression/test_handoff.py` fails if the generated files are out of date.
"""

from __future__ import annotations

from dataclasses import dataclass, field

KINDS_AR = {
    "now": "قابل للتنفيذ الآن (لا ينقصه شيء)",
    "resource": "متوقف على مورد غير متوفر هنا",
    "decision": "يحتاج قرارًا منك",
    "external": "يحتاج جهة خارجية مستقلة",
    "research": "بحث وقياس",
    "deferred": "مؤجَّل عن قصد حتى تظهر الحاجة",
}

SIZES_AR = {"S": "صغير (أيام)", "M": "متوسط (أسبوع إلى أسبوعين)", "L": "كبير (عدة أسابيع)"}


@dataclass(frozen=True)
class Item:
    id: str
    slug: str
    title_ar: str
    title_en: str
    kind: str
    size: str
    summary_ar: str
    why_ar: str
    needs_ar: list[str]
    plan_ar: list[str]
    risks_ar: list[str]
    goal_en: str
    state_en: str
    prereq_en: list[str]
    context_en: list[str]
    steps_en: list[str]
    acceptance_en: list[str]
    verify: list[str]
    depends: list[str] = field(default_factory=list)


ITEMS: list[Item] = [
    Item(
        id="01", slug="real-model-evaluation",
        title_ar="تقييم الإصلاحات بنموذج ذكاء اصطناعي حقيقي (الذراع B)",
        title_en="Real-model evaluation and comparison arm B",
        kind="resource", size="M",
        summary_ar="قياس جودة الإصلاحات التي يقترحها نموذج ذكاء اصطناعي حقيقي، وتشغيل الذراع B في مقارنة الأذرع "
                   "A–E، ونشر الأرقام كما هي.",
        why_ar="لا يوجد في بيئة البناء أي نموذج يمكن الوصول إليه. المحوّل (`mosaic/adapters.py`) ودفاعات حقن التعليمات "
               "موجودة ومختبَرة، لكن ببديل اختباري (stub) فقط، ولم يُقدَّر أي رقم بدلًا من التشغيل الحقيقي.",
        needs_ar=["خادم نموذج متوافق مع OpenAI: llama.cpp server أو Ollama أو vLLM محليًا، أو خدمة مستضافة",
                  "جهاز بذاكرة كافية لنموذج برمجة (تقريبًا 16–32 GB لنموذج 7–14B مضغوط)",
                  "ضبط `YEMENDEV_MODEL_BASE_URL` و`YEMENDEV_MODEL_NAME` و(إن لزم) `YEMENDEV_MODEL_API_KEY_ENV`",
                  "موافقتك الصريحة إن كان النموذج مستضافًا خارجيًا، لأن كود المشروع سيُرسَل إليه"],
        plan_ar=["تشغيل خادم النموذج والتأكد أن `yemendev status` يعرض النموذج «متاحًا».",
                 "تشغيل المقارنة الكاملة `yemendev bench --compare --arms ABCDE` بخمس بذور على الأقل.",
                 "إضافة 10 سيناريوهات على الأقل مأخوذة من أنماط أخطاء حقيقية (من مشاريع مفتوحة بتراخيص تسمح).",
                 "قياس: نسبة الإصلاح الصحيح، وعدد ما رفضته المحاكاة، ومحاولات الحقن المكتشفة، والرموز (tokens)، والزمن.",
                 "حفظ التقارير في `benchmarks/results/` مع اسم النموذج وإصداره وطريقة ضغطه والعتاد، وتحديث المنهجية."],
        risks_ar=["قد تكون جودة النموذج منخفضة؛ تُنشر النتيجة كما هي.",
                  "النموذج المستضاف يعني خروج كود المشروع من الجهاز؛ يحتاج موافقة صريحة."],
        goal_en="Run comparison arm B (repairs proposed by a real model) and report measured results next to arms "
                "A, C, D and E.",
        state_en="The OpenAI-compatible adapter, prompt-injection defences and arm B wiring exist and are tested with "
                 "a protocol stub only. No real model has ever been run; no number may be estimated in its place.",
        prereq_en=["A reachable OpenAI-compatible endpoint (llama.cpp server, Ollama, vLLM or a hosted service), "
                   "configured through YEMENDEV_MODEL_BASE_URL, YEMENDEV_MODEL_NAME and optionally "
                   "YEMENDEV_MODEL_API_KEY_ENV; `yemendev status` must report it available",
                   "If the model is hosted outside the machine: the owner's explicit consent to send project code"],
        context_en=["src/yemendev/mosaic/adapters.py", "src/yemendev/recovery/model_proposer.py",
                    "src/yemendev/benchmarks/compare.py", "docs/BENCHMARK_METHODOLOGY.md",
                    "tests/security/test_prompt_injection.py"],
        steps_en=["Confirm availability and record model name, version, quantisation and hardware.",
                  "Run `yemendev bench --compare --arms ABCDE` with at least 5 seeds; keep every report.",
                  "Add at least 10 scenarios based on real bug patterns (fixtures written for the benchmark, or "
                  "taken from projects whose licences allow it), each with a deterministic oracle.",
                  "Report per arm: correct repairs, repairs rejected by simulation, injection signals, tokens, "
                  "wall time; include failures and refusals.",
                  "Store the JSON reports in benchmarks/results/ and update docs/BENCHMARK_METHODOLOGY.md and "
                  "docs/FEATURE_STATUS.md (arm B row)."],
        acceptance_en=["benchmarks/results/ contains arm B reports with model metadata (name, version, "
                       "quantisation, hardware, seed)",
                       "docs/BENCHMARK_METHODOLOGY.md shows arm B next to A, C, D, E with the real numbers, "
                       "including its failures",
                       "No change to arms A, C, D, E results beyond run-to-run noise; full suite passes"],
        verify=[".venv/bin/yemendev status", ".venv/bin/yemendev bench --compare --arms ABCDE --seed 7",
                ".venv/bin/python -m pytest -o addopts=\"\" -q -p no:cacheprovider -rs"],
    ),
    Item(
        id="02", slug="third-party-comparison",
        title_ar="المقارنة مع أدوات ووكلاء طرف ثالث",
        title_en="Comparison with third-party repair tools and agents",
        kind="external", size="L",
        summary_ar="مقارنة المنصة بأدوات إصلاح برمجي معروفة (وكلاء برمجة مفتوحة المصدر) على مهام مشتركة وبمقاييس "
                   "مشتركة، ويُفضَّل أن يجريها مقيِّم مستقل.",
        why_ar="الأذرع A وC وD في المقارنة الحالية بُنيت داخل المشروع نفسه، وليست أدوات طرف ثالث. المقارنة العادلة "
               "تحتاج نموذجًا حقيقيًا (البند 01) ومجموعة مهام حقيقية وعتادًا.",
        needs_ar=["إتمام البند 01 (نموذج حقيقي)",
                  "مجموعة مهام حقيقية بتراخيص تسمح (مثل جزء من معيار عام لإصلاح الأخطاء)",
                  "تشغيل الأدوات الأخرى بنفس النموذج ونفس الميزانية",
                  "يفضَّل مقيِّم مستقل لتجنّب تحيّز من بنى النظام"],
        plan_ar=["اختيار الأدوات المقارَنة ومجموعة المهام وتوثيق السبب.",
                 "تثبيت نفس النموذج والميزانية (الزمن والرموز) لكل الأدوات.",
                 "تعريف المقاييس مسبقًا: نجاح الإصلاح، والانحدارات، وسلامة البيانات، وطلبات الموافقة، والتكلفة.",
                 "تشغيل كل أداة مرات كافية، وحفظ كل السجلات.",
                 "نشر النتائج كاملة مع حدودها، بما فيها الحالات التي تتفوق فيها الأدوات الأخرى."],
        risks_ar=["تحيّز التقييم إن أجراه الفريق نفسه.", "اختلاف شروط التشغيل بين الأدوات يفسد المقارنة."],
        goal_en="Compare YEMENDEV AI with established third-party repair tools on shared real tasks under the same "
                "model and budget.",
        state_en="Arms A, C and D are constructed for this benchmark; no third-party tool has been compared.",
        prereq_en=["Item 01 done (a real model is available)",
                   "A task corpus whose licence allows this use, chosen and documented before running anything",
                   "Compute for running every tool with the same model and budget"],
        context_en=["src/yemendev/benchmarks/", "docs/BENCHMARK_METHODOLOGY.md", "docs/RESEARCH_PLAN.md",
                    "docs/LITERATURE_REVIEW.md"],
        steps_en=["Write a pre-registered evaluation protocol (tools, tasks, metrics, budget, number of runs) in "
                  "docs/ before running.",
                  "Add an adapter per tool that runs it in an isolated copy and collects its patch.",
                  "Score every patch with the same oracle (project tests in the sandbox) and record regressions.",
                  "Publish all runs, including the ones where other tools win."],
        acceptance_en=["A protocol document dated before the first run",
                       "Stored raw results for every tool and task", "A results section with limitations"],
        verify=[".venv/bin/yemendev bench --compare --arms ABCDE"],
        depends=["01"],
    ),
    Item(
        id="03", slug="android-companion",
        title_ar="تطبيق الجوال المرافق (أندرويد)",
        title_en="Android companion app",
        kind="resource", size="L",
        summary_ar="تطبيق جوال لمتابعة المشاريع والمهام والموافقة على الإصلاحات وتلقي التنبيهات. لا يشغّل اختبارات "
                   "على الجوال؛ الخادم يبقى على جهاز المطوّر أو الشركة.",
        why_ar="أدوات Android SDK وNDK غير متوفرة في بيئة البناء، ولا يوجد محاكي أندرويد لاختباره.",
        needs_ar=["Android SDK وNDK وJDK 17، ومحاكي أو جهاز للاختبار",
                  "وصول آمن من الجوال إلى الخادم (شبكة محلية أو VPN مع TLS — البند 11)",
                  "قرار: Tauri 2 للجوال (إعادة استخدام واجهة الويب) أو تطبيق أصلي بـ Kotlin"],
        plan_ar=["التوصية: Tauri 2 للجوال لإعادة استخدام واجهة الويب الحالية بدل كتابة واجهة ثانية.",
                 "نطاق أول: تسجيل الدخول، ولوحة القيادة، والمهام، والموافقات (من شخص آخر فقط)، دون تشغيل كود.",
                 "تخزين الرمز في Android Keystore وليس في نص صريح.",
                 "العمل دون اتصال: عرض آخر حالة مخزّنة مع وسم واضح بقدمها؛ لا موافقة دون اتصال بالخادم.",
                 "اختبار شامل على المحاكي: دخول، عرض مهمة، موافقة من شخص ثانٍ، ورفض الموافقة الذاتية."],
        risks_ar=["الموافقة من الجوال يجب أن تبقى مرتبطة ببصمة التغيير نفسه.",
                  "فقدان الجهاز: يلزم إلغاء الرمز من الخادم."],
        goal_en="Build an Android companion (status, tasks, approvals, notifications) that talks to an existing "
                "YEMENDEV server; no project code runs on the phone.",
        state_en="Not started: no Android SDK in the build environment. The web UI and API it would use exist.",
        prereq_en=["Android SDK, NDK and JDK 17 installed; an emulator or device for tests",
                   "A secure way for the phone to reach the server (item 11: TLS behind a reverse proxy, LAN or VPN)"],
        context_en=["apps/web/", "apps/desktop/ (Tauri 2 configuration and CSP)", "src/yemendev/api/app.py",
                    "src/yemendev/governance/approvals.py", "docs/adr/0019-desktop-shell-tauri.md"],
        steps_en=["Write an ADR choosing Tauri 2 mobile (reuse of apps/web) or native Kotlin, with reasons.",
                  "Scope v1: sign-in, dashboard, task list and detail, approval decisions, readiness; read-only "
                  "otherwise.",
                  "Store the token in the Android Keystore; never in plain preferences or logs.",
                  "Offline: show cached state labelled with its age; decisions require a live server.",
                  "Automate an emulator E2E: sign in, open a task, approve as a second human, self-approval refused."],
        acceptance_en=["A reproducible APK build command documented in docs/",
                       "Emulator E2E passes: sign-in, approval by a second human, self-approval refused",
                       "No token readable outside the Keystore; CSP as strict as the desktop shell"],
        verify=["(cd apps/mobile && <documented build command>)", "<documented emulator E2E command>"],
        depends=["11"],
    ),
    Item(
        id="04", slug="desktop-windows-macos",
        title_ar="تطبيق سطح المكتب لويندوز وماك، مع التوقيع والتحديث التلقائي",
        title_en="Desktop app for Windows and macOS, code signing and auto-update",
        kind="resource", size="L",
        summary_ar="بناء حزم سطح المكتب لويندوز (.msi/.exe) وماك (.dmg) إضافة إلى لينكس، وتوقيعها، وإضافة تحديث تلقائي "
                   "موقّع.",
        why_ar="بُني التطبيق واختُبر على لينكس فقط. البناء لويندوز وماك يحتاج أجهزة أو خوادم بناء لهما، والتوقيع يحتاج "
               "شهادات (Apple Developer ID مع التوثيق notarization، وAuthenticode لويندوز).",
        needs_ar=["خوادم بناء لويندوز وماك (مثل GitHub Actions بأنظمة windows-latest وmacos-latest)",
                  "شهادات توقيع الكود ومفاتيح التحديث",
                  "انتباه: عزل العمليات في المنصة يعتمد على ميزات لينكس؛ على ويندوز يلزم Docker أو WSL2"],
        plan_ar=["إضافة خطة بناء في CI لكل نظام تنتج الحزم.",
                 "استبدال آلية «موت العملية مع الأب» الخاصة بلينكس: Job Objects على ويندوز ومراقبة الأب على ماك.",
                 "توضيح أن الخادم على ويندوز يعمل بعزل Docker (أو داخل WSL2)، ورفض عزل العمليات هناك برسالة واضحة.",
                 "التوقيع والتوثيق، ثم التحديث التلقائي الموقّع (tauri-plugin-updater).",
                 "اختبار آلي على ويندوز (tauri-driver يدعمه)، وقائمة اختبار يدوية لماك (tauri-driver لا يدعم ماك)."],
        risks_ar=["مفاتيح التوقيع يجب ألا تدخل المستودع أبدًا.", "التحديث التلقائي غير الموقّع ثغرة خطيرة."],
        goal_en="Produce signed desktop packages for Windows and macOS with signed auto-update, keeping the Linux "
                "guarantees (no native commands for the page, navigation guard, server lifecycle).",
        state_en="The Tauri 2 shell is built and verified on Linux only (desktop E2E 17/17). The shell's server "
                 "lifecycle uses Linux PR_SET_PDEATHSIG; the process sandbox backend needs Linux features.",
        prereq_en=["Windows and macOS build machines or CI runners", "Code-signing certificates and an update key, "
                   "provided as CI secrets (never committed)"],
        context_en=["apps/desktop/src-tauri/src/backend.rs", "apps/desktop/src-tauri/tauri.conf.json",
                    "apps/desktop/src-tauri/capabilities/default.json", "scripts/desktop_e2e.py",
                    "docs/DESKTOP.md", "docs/adr/0019-desktop-shell-tauri.md"],
        steps_en=["Add CI jobs building the bundles per OS; keep the Linux .deb job.",
                  "Port the server-lifecycle guarantee: Windows Job Objects (kill on close), macOS parent watch.",
                  "On Windows require the docker backend (or WSL2) and explain it in the failure page.",
                  "Add signing/notarisation steps reading certificates from CI secrets; add tauri-plugin-updater "
                  "with signature verification.",
                  "Run scripts/desktop_e2e.py on Windows (tauri-driver supports it); write a manual checklist for "
                  "macOS where tauri-driver is unavailable."],
        acceptance_en=["Signed bundles produced by CI for Windows and macOS",
                       "Desktop E2E passes on Linux and Windows; the macOS checklist is executed and recorded",
                       "Update packages are rejected when their signature is wrong (test)"],
        verify=["python scripts/desktop_e2e.py", "(cd apps/desktop/src-tauri && cargo test)"],
    ),
    Item(
        id="05", slug="js-ts-language-server",
        title_ar="خادم لغة لـ JavaScript/TypeScript",
        title_en="JavaScript/TypeScript language server",
        kind="now", size="M",
        summary_ar="توسيع تكامل LSP الحالي (بايثون) ليشمل JS/TS عبر typescript-language-server، بنفس العميل المحصَّن "
                   "ونفس العزل.",
        why_ar="المرحلة 30 بدأت ببايثون. لا ينقص شيء جوهري؛ يلزم تجهيز حزم npm للخادم دون إنترنت داخل صورة العزل.",
        needs_ar=["حزم typescript وtypescript-language-server (تُجلب مرة واحدة كملفات tgz ثم تُثبَّت دون شبكة)",
                  "Node.js في صورة العزل (موجود بخيار `--with-node`)"],
        plan_ar=["تعميم `ServerSpec` لتشغيل خادم مكتوب بـ Node (المفسّر من الصورة أو من الإعدادات).",
                 "إضافة الخادم إلى الصورة دون شبكة أثناء البناء، وخيار مسار للخادم في عزل العمليات.",
                 "مشروع اختبار فيه خطأ نوع واستيراد غير مستخدم؛ التحقق من التشخيصات على العزلين.",
                 "إعادة استخدام اختبارات الخادم العدائي، وفحص الطفرات.",
                 "عرض لغة الخادم في لوحة الواجهة."],
        risks_ar=["tsserver يقرأ node_modules الخاصة بالمشروع: يبقى داخل العزل وعلى نسخة."],
        goal_en="Add a JS/TS language server (typescript-language-server + typescript) to the existing hardened LSP "
                "client, on both sandbox backends.",
        state_en="twin/lsp.py supports pylsp only (ServerSpec PYLSP). The client hardening and Workspace.spawn are "
                 "language-independent.",
        prereq_en=["The typescript and typescript-language-server npm packages available offline (npm pack "
                   "tarballs fetched once on a machine with network)"],
        context_en=["src/yemendev/twin/lsp.py", "src/yemendev/sandbox/workspace.py (spawn)",
                    "src/yemendev/sandbox/image.py (NODE_STEP, LSP_STEP)", "tests/integration/test_lsp.py",
                    "apps/web/src/pages/Projects.tsx (LspPanel)"],
        steps_en=["Generalise ServerSpec so a server can be a Node program (interpreter from the backend, server "
                  "path from settings or the image); keep `-I`-style protection: project files must never be "
                  "able to replace the server (no resolution from the project directory).",
                  "Install the server into the image offline (`--with-lsp` covers both servers) and add a setting "
                  "for the process backend.",
                  "Select servers per language from the files present; report per-server results.",
                  "Fixture: a TS project with a type error and an unused import; assert exact diagnostics on both "
                  "backends.",
                  "Re-run the hostile-server tests against the generalised client; add a mutation check for the "
                  "new resolution guard."],
        acceptance_en=["Real diagnostics for the TS fixture on process and docker backends",
                       "A project file named like the server cannot replace it (test)",
                       "Hostile-server tests and mutation check pass; UI panel shows each server",
                       "docs/FEATURE_STATUS.md LSP row updated"],
        verify=[".venv/bin/python -m pytest tests/integration/test_lsp.py -q",
                ".venv/bin/yemendev sandbox build-image --with-node --with-lsp", "python scripts/ui_e2e.py"],
    ),
    Item(
        id="06", slug="js-test-runners",
        title_ar="مشغّلات اختبار JS إضافية: vitest وjest وmocha",
        title_en="Additional JavaScript test runners: vitest, jest, mocha",
        kind="now", size="M",
        summary_ar="تشغيل اختبارات المشاريع التي تستخدم vitest أو jest أو mocha داخل العزل وقراءة نتائجها بدقة، كما "
                   "يحدث اليوم مع `node:test`.",
        why_ar="المرحلة 22 دعمت `node:test` فقط؛ الأدوات الأخرى تُعلَن «غير مدعومة» ولا تُحتسب ناجحة.",
        needs_ar=["أن تكون حزم المشغّل موجودة في node_modules الخاصة بالمشروع (تُنسخ للعزل الآن)",
                  "مشاريع اختبار صغيرة بحزمها مثبّتة من مخزن npm محلي للاختبارات دون إنترنت"],
        plan_ar=["اكتشاف المشغّل من `package.json` (سكربت test والاعتماديات).",
                 "تشغيله بمُبلِّغ JSON إلى ملف، وقراءة التقرير بصرامة؛ التقرير المشوّه خطأ مشغّل وليس نجاحًا.",
                 "حدود الذاكرة نفسها (RLIMIT_DATA) والمهلة.",
                 "اختبارات لكل مشغّل، تتجاوز بوضوح إن لم تتوفر حزمه، مع رسالة السبب."],
        risks_ar=["مشروع خبيث يستطيع تزوير تقريره (كما في A-12)؛ يبقى ذلك موثّقًا."],
        goal_en="Support vitest, jest and mocha suites in the sandbox with strict JSON report parsing, alongside "
                "node:test.",
        state_en="sandbox/suites.py detects node:test only and reports other runners as unsupported (never as "
                 "passed).",
        prereq_en=["Runner packages present in the fixture projects' node_modules, installed from a local npm cache "
                   "so tests run offline"],
        context_en=["src/yemendev/sandbox/suites.py", "src/yemendev/sandbox/node_runner.py",
                    "src/yemendev/sandbox/testrunner.py", "docs/adr/0018-javascript-typescript-test-execution.md",
                    "tests/integration/ (JS tests)"],
        steps_en=["Detect the runner from package.json (test script and devDependencies); refuse arbitrary script "
                  "options, as for node:test.",
                  "Run jest `--json --outputFile`, vitest `--reporter=json --outputFile`, mocha `--reporter json`; "
                  "parse strictly; a malformed, truncated or missing report is a runner error.",
                  "Map statuses to the existing TestCase outcomes; keep file keys relative.",
                  "Fixtures per runner; skip with an explicit reason when the runner package is absent."],
        acceptance_en=["Passing, failing and erroring suites reported correctly for each runner on both backends",
                       "Hostile reports (malformed JSON, huge files, wrong counts) never count as passes",
                       "Repair flow works for a JS project using one of the new runners"],
        verify=[".venv/bin/python -m pytest -o addopts=\"\" -q -p no:cacheprovider -rs"],
    ),
    Item(
        id="07", slug="js-ts-skills-and-whatif",
        title_ar="مهارات متعلَّمة و«ماذا لو» لمشاريع JS/TS",
        title_en="Learned skills and counterfactual scenarios for JS/TS",
        kind="now", size="M",
        summary_ar="أن تتعلم المنصة من إصلاحات JS/TS الموثّقة كما تفعل مع بايثون، وأن تعمل سيناريوهات «ماذا لو» على "
                   "وحدات JS/TS.",
        why_ar="المهارات ومحرك «ماذا لو» مكتوبة لبايثون فقط حتى الآن.",
        needs_ar=["لا شيء خارجي؛ Tree-sitter موجود"],
        plan_ar=["مهارة إعادة تسمية لـ JS/TS تعتمد على شجرة Tree-sitter حتى لا تمسّ النصوص والتعليقات.",
                 "استخراج المهارة من تجربة JS موثّقة، والتحقق منها في العزل قبل ترقيتها.",
                 "سيناريو «وحدة غير متاحة» لوحدات JS/TS.",
                 "اختبارات شاملة للحالتين، وفحص طفرات."],
        risks_ar=["إعادة التسمية النصية قد تكسر كودًا؛ لذلك التحليل بالشجرة وليس بالنص."],
        goal_en="Extend learned skills (token_rename) and counterfactual scenarios to JavaScript/TypeScript.",
        state_en="learning/skills.py applies token_rename to Python; simulation/counterfactual.py refuses non-Python "
                 "modules.",
        prereq_en=["None beyond the repository"],
        context_en=["src/yemendev/learning/skills.py", "src/yemendev/learning/experience.py",
                    "src/yemendev/simulation/counterfactual.py", "src/yemendev/twin/js_scanner.py"],
        steps_en=["Implement JS/TS token rename on Tree-sitter identifier nodes only (never strings or comments).",
                  "Extract candidate skills from verified JS repairs; validate in the sandbox before promotion.",
                  "Add module_unavailable for JS/TS modules in the counterfactual engine.",
                  "End-to-end test: a JS repair verified once, the learned skill repairs a second project."],
        acceptance_en=["Skill transfer works for a JS project (end-to-end test)",
                       "Strings and comments containing the identifier are untouched (test)",
                       "Counterfactual scenario on a JS module reports impacted tests"],
        verify=[".venv/bin/python -m pytest -o addopts=\"\" -q -p no:cacheprovider -rs"],
        depends=["06"],
    ),
    Item(
        id="08", slug="more-skill-kinds",
        title_ar="أنواع مهارات إضافية",
        title_en="More skill kinds",
        kind="research", size="M",
        summary_ar="إضافة أنواع مهارات أخرى غير «إعادة تسمية معرّف»: نقل مسار استيراد، وتثبيت إصدار اعتمادية مصابة "
                   "بثغرة، وإعادة تسمية معامل دالة.",
        why_ar="المحرك يدعم نوعًا واحدًا فقط (`token_rename`) حتى الآن، عن قصد، حتى يُثبت أنه يعمل.",
        needs_ar=["أمثلة إصلاح حقيقية لكل نوع لاختبار التعميم"],
        plan_ar=["لكل نوع: شروط مسبقة، وطريقة تطبيق حتمية، وتحقق في العزل، وأدلة، وأنماط فشل معروفة.",
                 "عدم تفعيل أي مهارة آليًا؛ تبقى الترقية بعد تحقق موثّق.",
                 "قياس نقل المهارة بين مشاريع مختلفة في المقياس."],
        risks_ar=["التعميم الزائد يطبّق مهارة في غير موضعها؛ الشروط المسبقة والمحاكاة تحمي من ذلك."],
        goal_en="Add skill kinds beyond token_rename (import path move, vulnerable dependency pin, parameter rename) "
                "with the same evidence-backed lifecycle.",
        state_en="Only SkillKind.TOKEN_RENAME exists.",
        prereq_en=["None beyond the repository"],
        context_en=["src/yemendev/learning/skills.py", "docs/SKILL_CONTRACTS.md", "src/yemendev/security/vulns.py"],
        steps_en=["Define each kind's contract in docs/SKILL_CONTRACTS.md (preconditions, effect, validation, "
                  "failure modes).",
                  "Implement deterministic application; validate in the sandbox; never auto-activate.",
                  "Add benchmark scenarios measuring transfer for each kind."],
        acceptance_en=["Each kind has contract, tests, a benchmark scenario and documented failure modes"],
        verify=[".venv/bin/yemendev bench --full"],
    ),
    Item(
        id="09", slug="semantic-memory-search",
        title_ar="بحث دلالي في الذاكرة (embeddings وفهرس متجهي)",
        title_en="Semantic memory search (embeddings and a vector index)",
        kind="deferred", size="M",
        summary_ar="البحث في ذاكرة المشروع بالمعنى وليس بالكلمات فقط، مع الإبقاء على البحث النصي الحالي.",
        why_ar="لا يوجد نموذج embeddings يعمل دون إنترنت في بيئة البناء، والفهرس المتجهي دون قياس يثبت فائدته تعقيد "
               "غير مختبَر (القرار المعماري 21).",
        needs_ar=["نموذج embeddings متعدد اللغات يعمل محليًا (عبر ONNX مثلًا) بترخيص يسمح",
                  "مجموعة تقييم: أسئلة وإجابات صحيحة من ذاكرة مشاريع حقيقية بالعربية والإنجليزية"],
        plan_ar=["بناء مجموعة التقييم أولًا وقياس البحث الحالي (FTS5) عليها.",
                 "إضافة embeddings وفهرس متجهي (مثل sqlite-vec) وبحث هجين.",
                 "الاعتماد فقط إن تفوّق فعليًا على FTS5 في القياس؛ وإلا يبقى مؤجَّلًا مع نشر النتيجة."],
        risks_ar=["حجم النموذج والذاكرة على أجهزة المستخدمين.", "النتائج الدلالية قد تبدو مقنعة وهي خاطئة."],
        goal_en="Evaluate semantic retrieval over project memory against the existing FTS5 search, and adopt it only "
                "if it measurably wins.",
        state_en="Memory search is lexical (SQLite FTS5, BM25). ADR-0021 defers embeddings until a model is "
                 "available and a benchmark shows a gain.",
        prereq_en=["A local multilingual embedding model whose licence allows redistribution or local use",
                   "A labelled retrieval set (Arabic and English) built from real project memory"],
        context_en=["src/yemendev/memory/engine.py (search)", "docs/adr/0021-technology-stack-decisions.md",
                    "tests/integration/test_memory_search.py"],
        steps_en=["Build and commit the retrieval evaluation set and a script computing recall@k and MRR.",
                  "Measure FTS5 first; then embeddings + vector index + hybrid ranking.",
                  "Adopt only on a measured gain; otherwise record the result and keep FTS5."],
        acceptance_en=["Evaluation set and script in the repository",
                       "A results table (FTS5 vs semantic vs hybrid) in docs/",
                       "If adopted: offline operation preserved, FTS5 fallback kept, tests added"],
        verify=[".venv/bin/python -m pytest tests/integration/test_memory_search.py -q"],
    ),
    Item(
        id="10", slug="postgresql-multi-host",
        title_ar="PostgreSQL وتشغيل على أكثر من جهاز",
        title_en="PostgreSQL and multi-host deployment",
        kind="deferred", size="L",
        summary_ar="دعم PostgreSQL لخادم مشترك بين عدة مستخدمين أو عدة أجهزة.",
        why_ar="المنصة حاليًا لتثبيت واحد على جهاز واحد، وSQLite يكفي ويعمل دون إنترنت. القرار المعماري 21 يؤجّل "
               "PostgreSQL حتى تظهر الحاجة الفعلية.",
        needs_ar=["حالة استخدام حقيقية: عدة أجهزة تكتب في نفس الحالة، أو عدد كبير من الكتّاب المتزامنين"],
        plan_ar=["طبقة SQLAlchemy Core (وليس ORM) فوق الاستعلامات الحالية.",
                 "نقل الترحيلات، والبحث النصي إلى tsvector، والمطالبات بـ `FOR UPDATE SKIP LOCKED`.",
                 "سلسلة التدقيق بكاتب واحد (قفل استشاري).",
                 "تشغيل المجموعة الكاملة على قاعدتي البيانات."],
        risks_ar=["البحث العربي في PostgreSQL يحتاج إعدادًا خاصًا (لا يوجد محلّل صرفي عربي افتراضي)."],
        goal_en="Add PostgreSQL as an optional storage backend for multi-host deployments without weakening SQLite.",
        state_en="Explicit SQL on sqlite3 with 9 append-only migrations; deferred by ADR-0021.",
        prereq_en=["A concrete multi-host or high-concurrency requirement from the owner"],
        context_en=["src/yemendev/storage/db.py", "src/yemendev/storage/migrations.py",
                    "docs/adr/0002-sqlite-stdlib-storage.md", "docs/adr/0021-technology-stack-decisions.md"],
        steps_en=["Introduce a dialect layer (SQLAlchemy Core) behind the existing Database API.",
                  "Port migrations; replace FTS5 with tsvector + unaccent; claims with FOR UPDATE SKIP LOCKED; "
                  "serialise audit-chain appends with an advisory lock.",
                  "Run the full suite against both databases in CI."],
        acceptance_en=["Full suite green on SQLite and PostgreSQL", "Audit chain stays valid under concurrent "
                       "writers (test)", "An ADR recording the change"],
        verify=[".venv/bin/python -m pytest -o addopts=\"\" -q -p no:cacheprovider -rs"],
    ),
    Item(
        id="11", slug="tls-proxy-token-rotation",
        title_ar="الوصول عبر الشبكة بأمان: TLS ووكيل عكسي وتدوير الرموز",
        title_en="Network access: TLS, reverse proxy and token rotation",
        kind="now", size="S",
        summary_ar="تشغيل الخادم خلف وكيل عكسي مع TLS بشكل موثّق ومختبَر، وتمييز عنوان العميل الحقيقي لتحديد المعدل، "
                   "وتدوير الرموز.",
        why_ar="الخادم يستمع على 127.0.0.1 دون TLS (ملاحظة التدقيق A-14)، وخلف وكيل عكسي يرى كل العملاء بعنوان واحد، "
               "ولا يوجد تدوير للرموز.",
        needs_ar=["لا شيء خارجي"],
        plan_ar=["دليل نشر خلف Caddy أو nginx مع TLS.",
                 "الثقة بترويسة X-Forwarded-For فقط من وكلاء مُعدّين صراحة، لتحديد المعدل لكل عميل حقيقي.",
                 "أمر `token rotate`: رمز جديد، والقديم يُلغى بعد مهلة قصيرة.",
                 "خيار TLS مباشر في `serve` لمن لا يريد وكيلًا."],
        risks_ar=["الثقة بالترويسة من أي مصدر تسمح بانتحال العناوين؛ لذلك قائمة وكلاء موثوقة فقط."],
        goal_en="Make network deployment safe: TLS (direct or via a reverse proxy), trusted-proxy client IPs for rate "
                "limiting, and token rotation.",
        state_en="serve binds 127.0.0.1 without TLS (A-14 partially open); rate limiting keys on the socket peer; "
                 "tokens expire and can be revoked but not rotated.",
        prereq_en=["None beyond the repository"],
        context_en=["src/yemendev/api/app.py (rate limiting, client host)", "src/yemendev/security/ratelimit.py",
                    "src/yemendev/security/tokens.py", "docs/DEPLOYMENT.md", "docs/AUDIT_REPORT.md (A-14)"],
        steps_en=["Add a trusted_proxies setting; honour X-Forwarded-For only from those peers (test spoofing from "
                  "others).",
                  "Add `yemendev token rotate` and `POST /api/v1/tokens/rotate` with a short grace period; audited.",
                  "Add optional TLS to `serve` (certificate/key paths); document Caddy and nginx setups.",
                  "Update A-14 and the threat model."],
        acceptance_en=["Spoofed X-Forwarded-For from an untrusted peer is ignored (test)",
                       "Rotation issues a new token and the old one stops working after the grace period (test)",
                       "TLS serve works with a test certificate (test); DEPLOYMENT.md updated"],
        verify=[".venv/bin/python -m pytest -o addopts=\"\" -q -p no:cacheprovider -rs"],
    ),
    Item(
        id="12", slug="vm-level-sandbox",
        title_ar="عزل على مستوى الآلة الافتراضية (gVisor أو Firecracker)",
        title_en="VM-level sandboxing (gVisor or Firecracker)",
        kind="resource", size="M",
        summary_ar="عزل أقوى من الحاويات العادية: نواة منفصلة (Firecracker) أو نواة في مساحة المستخدم (gVisor).",
        why_ar="الحاويات الحالية تشارك نواة الجهاز. gVisor يحتاج تثبيت `runsc`، وFirecracker يحتاج KVM؛ ليس أي منهما "
               "متاحًا في بيئة البناء.",
        needs_ar=["جهاز يمكن تثبيت gVisor عليه (runsc كبيئة تشغيل لـ Docker)، أو KVM لـ Firecracker"],
        plan_ar=["البدء بـ gVisor لأنه يعمل كخيار تشغيل لـ Docker (`--runtime=runsc`) دون تغيير كبير.",
                 "إعداد `docker_runtime` وفحص توفره، ورسالة واضحة عند غيابه.",
                 "إعادة تشغيل اختبارات الهجوم الأمنية عليه، وقياس الأداء."],
        risks_ar=["بعض المشاريع قد لا تعمل تحت gVisor؛ يجب أن يظهر ذلك كخطأ واضح لا كفشل اختبار."],
        goal_en="Offer a gVisor (runsc) runtime option for the docker backend, verified with the existing attack "
                "suite.",
        state_en="Docker backend uses the default runtime (shared kernel); 'VM-level sandboxing' is listed as not "
                 "started.",
        prereq_en=["A host where gVisor's runsc is installed and registered with Docker (or KVM for Firecracker)"],
        context_en=["src/yemendev/sandbox/docker_backend.py", "tests/security/", "docs/THREAT_MODEL.md",
                    "docs/adr/0009-container-sandbox-backend.md"],
        steps_en=["Add a docker_runtime setting and probe; pass --runtime when set; refuse with a clear message "
                  "if the runtime is missing.",
                  "Run tests/security against the runsc runtime; record results and overhead in docs/PERFORMANCE.md."],
        acceptance_en=["Security suite passes under runsc", "Overhead measured and documented",
                       "Missing runtime gives a clear error, never a silent fallback"],
        verify=[".venv/bin/python -m pytest tests/security -q"],
    ),
    Item(
        id="13", slug="hawkscan-dast",
        title_ar="فحص أمني ديناميكي للواجهة البرمجية (HawkScan)",
        title_en="Dynamic API security scanning (HawkScan)",
        kind="resource", size="S",
        summary_ar="فحص الخادم أثناء تشغيله بأداة DAST لاكتشاف ثغرات الويب، ثم إصلاح ما يُكتشف.",
        why_ar="الأداة تحتاج مفتاح حساب StackHawk (`HAWK_API_KEY`) غير متوفر في البيئة.",
        needs_ar=["مفتاح `HAWK_API_KEY` من حساب StackHawk (يُخزَّن كسر، لا في المستودع)"],
        plan_ar=["ملف `stackhawk.yml` يستهدف `yemendev serve` محليًا مع رمز اختبار.",
                 "تشغيل الفحص، وإصلاح كل نتيجة مؤكدة مع اختبار انحدار.",
                 "إضافته اختياريًا إلى CI."],
        risks_ar=["نتائج إيجابية كاذبة؛ تُراجَع واحدة واحدة."],
        goal_en="Run HawkScan against a local `yemendev serve`, fix confirmed findings with regression tests.",
        state_en="Not run: no HAWK_API_KEY.",
        prereq_en=["HAWK_API_KEY provided as a secret by the owner"],
        context_en=["src/yemendev/api/app.py", "docs/THREAT_MODEL.md", "docs/AUDIT_REPORT.md"],
        steps_en=["Write stackhawk.yml for the local server with an authenticated test token.",
                  "Scan; triage every finding; fix confirmed ones with regression tests; record in AUDIT_REPORT.md."],
        acceptance_en=["Scan report stored (without secrets)", "Each confirmed finding fixed with a test or "
                       "documented as accepted with reasons"],
        verify=["hawk scan"],
    ),
    Item(
        id="14", slug="external-security-audit",
        title_ar="تدقيق أمني خارجي مستقل",
        title_en="Independent external security audit",
        kind="external", size="M",
        summary_ar="مراجعة أمنية من جهة مستقلة قبل الإصدار 1.0.",
        why_ar="كل الاختبارات الأمنية الحالية كتبها الفريق نفسه؛ هذا لا يكفي لمنتج يشغّل كودًا غير موثوق.",
        needs_ar=["جهة تدقيق مستقلة وميزانية", "تحديد النطاق: العزل، والصلاحيات، والموافقات، وسجل التدقيق، والواجهة"],
        plan_ar=["تجهيز حزمة للمدققين: نموذج التهديدات، وتقرير التدقيق الداخلي، وسكربتات الهجوم، وبيئة جاهزة.",
                 "إصلاح كل نتيجة مع اختبار انحدار.",
                 "نشر ملخص النتائج بعد الإصلاح."],
        risks_ar=["اكتشاف مشكلات تصميمية تحتاج وقتًا؛ لذلك قبل الإصدار وليس بعده."],
        goal_en="Prepare for, support and act on an independent security audit before 1.0.",
        state_en="Internal audit only (docs/AUDIT_REPORT.md, 27 findings).",
        prereq_en=["An independent auditor engaged by the owner"],
        context_en=["docs/THREAT_MODEL.md", "docs/SECURITY_ARCHITECTURE.md", "docs/AUDIT_REPORT.md", "SECURITY.md",
                    "tests/security/"],
        steps_en=["Assemble an auditor pack (scope, architecture, threat model, internal findings, how to run attack "
                  "scripts).",
                  "Fix each finding with a regression test; record it in AUDIT_REPORT.md."],
        acceptance_en=["Audit report received; every finding fixed or accepted with written reasons"],
        verify=[".venv/bin/python -m pytest tests/security -q"],
    ),
    Item(
        id="15", slug="systematic-literature-review",
        title_ar="مراجعة منهجية كاملة للأبحاث وبراءات الاختراع",
        title_en="Systematic literature and patent review",
        kind="external", size="M",
        summary_ar="مراجعة منهجية (وليست أولية) لتحديد ما إذا كان في المشروع أي إسهام جديد فعلًا.",
        why_ar="أُنجزت مراجعة أولية بالكلمات المفتاحية (`docs/LITERATURE_REVIEW.md`) وجدت أعمالًا سابقة قريبة لكل "
               "الأفكار السبع. المراجعة المنهجية تحتاج قواعد بيانات متخصصة ومراجعَين مستقلَّين ومحاميًا مختصًا بالبراءات.",
        needs_ar=["وصول إلى قواعد بيانات (ACM وIEEE وScopus، وGoogle Patents وEspacenet وUSPTO)",
                  "مراجعان مستقلان", "محامي براءات لتحليل المطالبات وحرية التشغيل"],
        plan_ar=["بروتوكول مسجّل مسبقًا (على نمط PRISMA): أسئلة، وسلاسل بحث، ومعايير تضمين واستبعاد.",
                 "بحث في قواعد البيانات وتتبع الاستشهادات.",
                 "جداول مقارنة لكل فكرة، وتحليل مطالبات البراءات القريبة.",
                 "تحديث `docs/LITERATURE_REVIEW.md` و`docs/RESEARCH_PLAN.md` بالنتيجة."],
        risks_ar=["قد تؤكد المراجعة عدم وجود جِدّة؛ وهذا مقبول ويُنشر كما هو."],
        goal_en="Turn the preliminary review into a systematic one (registered protocol, databases, two reviewers, "
                "patent professional).",
        state_en="docs/LITERATURE_REVIEW.md is preliminary: keyword web searches, no claims analysis.",
        prereq_en=["Database access, two independent reviewers and a patent professional, arranged by the owner"],
        context_en=["docs/LITERATURE_REVIEW.md", "docs/RESEARCH_PLAN.md"],
        steps_en=["Write the protocol (questions, sources, search strings, inclusion/exclusion, extraction form).",
                  "Execute, log every query with its date and counts, and chart the closest prior art per concept."],
        acceptance_en=["Protocol, search log, included/excluded lists and conclusions committed"],
        verify=["(document review)"],
    ),
    Item(
        id="16", slug="license-decision",
        title_ar="قرار الترخيص",
        title_en="Licence decision",
        kind="decision", size="S",
        summary_ar="اختيار ترخيص المشروع: Apache-2.0 أو AGPL-3.0 أو تجاري (أو ترخيص مزدوج).",
        why_ar="القرار لك. لم يُضف ملف LICENSE عن قصد، وحقل الترخيص في `pyproject.toml` مؤقت.",
        needs_ar=["قرارك. ملخص الخيارات:",
                  "Apache-2.0: يسمح بالاستخدام التجاري المغلق، ويمنح حقوق براءات صريحة؛ الأوسع انتشارًا",
                  "AGPL-3.0: من يقدّم نسخة معدّلة كخدمة عبر الشبكة يجب أن ينشر تعديلاته؛ يحمي من الإغلاق",
                  "تجاري أو مزدوج: AGPL للعموم وترخيص تجاري لمن يريد الإغلاق"],
        plan_ar=["بعد قرارك: إضافة LICENSE (وNOTICE إن لزم).",
                 "توحيد حقل الترخيص في pyproject.toml وpackage.json وCargo.toml.",
                 "جرد تراخيص المكتبات والخطوط المضمّنة (مثل OFL للخط) والتأكد من توافقها."],
        risks_ar=["تغيير الترخيص لاحقًا أصعب بعد قبول مساهمات خارجية."],
        goal_en="Apply the licence the owner chooses, consistently, with a third-party licence inventory.",
        state_en="No LICENSE file by design; pyproject's licence field is provisional.",
        prereq_en=["The owner's written choice of licence"],
        context_en=["pyproject.toml", "apps/web/package.json", "apps/desktop/package.json",
                    "apps/desktop/src-tauri/Cargo.toml", "docs/proposal/fonts/ (OFL)"],
        steps_en=["Add LICENSE (and NOTICE if Apache-2.0); set the licence field in every manifest.",
                  "Generate a third-party licence inventory (Python, npm, Rust, fonts) and check compatibility."],
        acceptance_en=["LICENSE present; all manifests agree; inventory committed"],
        verify=["(review)"],
    ),
    Item(
        id="17", slug="release-1-0",
        title_ar="الإصدار 1.0",
        title_en="Release 1.0",
        kind="decision", size="M",
        summary_ar="نشر إصدار رسمي: حزم موقّعة، وقائمة مكونات، وملاحظات إصدار، وتوثيق.",
        why_ar="لا يُنشر أي إصدار دون إذنك الصريح. ويُفضَّل قبله: الترخيص (16)، والتدقيق الخارجي (14)، وتقييم النموذج "
               "(01).",
        needs_ar=["إذنك الصريح بالنشر", "إتمام البنود 14 و16 على الأقل"],
        plan_ar=["تجميد الميزات وتحديث رقم الإصدار والتغييرات.",
                 "بناء الحزم: wheel وsdist، وحزم سطح المكتب، وصورة العزل، مع SBOM وبصمات SHA-256 وتوقيعات.",
                 "تشغيل كل الاختبارات والمقياس على التزام الإصدار، وإرفاق النتائج.",
                 "نشر إصدار على GitHub (وPyPI إن قررت)."],
        risks_ar=["نشر مفاتيح أو بيانات حساسة بالخطأ؛ فحص الأسرار على الحزم قبل النشر."],
        goal_en="Cut release 1.0 with signed, reproducible artifacts once the owner authorises it.",
        state_en="0.1.0 pre-release; nothing published.",
        prereq_en=["The owner's explicit authorisation to publish", "Items 14 and 16 done"],
        context_en=["CHANGELOG.md", "scripts/install.sh", "handoff/tools/make_package.py",
                    "src/yemendev/security/sbom.py"],
        steps_en=["Bump versions, finalise CHANGELOG, build wheel/sdist, desktop bundles and the sandbox image "
                  "recipe; produce SBOMs and SHA-256 sums; sign.",
                  "Run the full suite, browser and desktop E2E and the benchmark on the release commit; attach "
                  "results.",
                  "Publish only after the owner confirms the final artefact list."],
        acceptance_en=["Release checklist completed and attached to the release", "Artefacts verifiable by "
                       "checksum and signature"],
        verify=["python handoff/tools/make_package.py"],
        depends=["14", "16"],
    ),
    Item(
        id="18", slug="ui-completeness",
        title_ar="استكمال الواجهة: ترجمة رسائل الخادم، وكتابة الخطة من الواجهة، والرسوم البيانية",
        title_en="UI completeness: translated server messages, in-UI plan authoring, charts",
        kind="now", size="M",
        summary_ar="ترجمة رسائل الخادم (الأخطاء والأسباب) إلى العربية داخل الواجهة، وكتابة خطة إصلاح من الواجهة مع "
                   "معاينة الفروق، ورسوم بيانية للمقياس والأداء والمخاطر.",
        why_ar="رسائل الخادم تظهر بالإنجليزية داخل الواجهة العربية، والخطة تُكتب من سطر الأوامر فقط، ولا توجد رسوم بيانية "
               "سوى رسم التبعيات.",
        needs_ar=["لا شيء خارجي"],
        plan_ar=["أن تعيد الواجهة البرمجية رموز أخطاء ثابتة تترجمها الواجهة (مع الإبقاء على النص الإنجليزي).",
                 "محرر خطة: اختيار ملفات، وتعديل، ومعاينة الفروق، والتحقق على الخادم قبل الإرسال.",
                 "رسوم بيانية متاحة لقارئات الشاشة وبألوان واضحة في الوضعين الفاتح والداكن.",
                 "فحوص متصفح جديدة لكل ذلك."],
        risks_ar=["محرر الخطة يجب ألا يتجاوز مسار الموافقة؛ يبقى مجرد طريقة لكتابة الخطة."],
        goal_en="Translate server messages in the Arabic UI, add in-UI plan authoring with diff preview, and add "
                "accessible charts.",
        state_en="FEATURE_STATUS: API values shown untranslated; no in-UI plan authoring; no charts beyond the "
                 "dependency graph.",
        prereq_en=["None beyond the repository (Node.js for the UI build)"],
        context_en=["apps/web/src/", "apps/web/e2e/ui_e2e.cjs", "src/yemendev/api/app.py (error responses)",
                    "src/yemendev/core/contracts.py (ErrorCode)"],
        steps_en=["Return stable message codes with parameters in API errors and reasons; translate them in i18n.ts "
                  "(the TypeScript dictionary must stay complete).",
                  "Add a plan editor that builds the same plan JSON the CLI accepts; server-side validation; the "
                  "approval flow is unchanged.",
                  "Add charts for benchmark history, performance and risk trends; check contrast in both themes.",
                  "Add browser E2E checks for each."],
        acceptance_en=["No untranslated server message in the Arabic UI for the covered flows (E2E)",
                       "A plan written in the UI produces the same approval as the CLI (E2E)",
                       "Charts show the same numbers as the API (E2E)"],
        verify=["(cd apps/web && npx tsc --noEmit && npm run build)", "python scripts/ui_e2e.py"],
    ),
    Item(
        id="19", slug="continuity-debt-validation",
        title_ar="التحقق العلمي من مقياس «دَين الاستمرارية»",
        title_en="Validating the continuity-debt metric",
        kind="research", size="M",
        summary_ar="دراسة تثبت (أو تنفي) أن مقياس دَين الاستمرارية موثوق ومفيد.",
        why_ar="المقياس موسوم «تجريبي» لأنه لم يُقَس صدقه ولا ثباته ولا فائدته؛ يحتاج مشاريع حقيقية وتقييمات خبراء.",
        needs_ar=["مجموعة مشاريع حقيقية", "خبراء يقيّمون المشاريع نفسها بشكل مستقل", "تمارين استعادة فعلية لقياس النتائج"],
        plan_ar=["تعريف الفرضيات ومقاييس النتيجة (مثل زمن الاستعادة في تمرين فعلي).",
                 "قياس الثبات بين المقيّمين والارتباط بالنتائج.",
                 "الإبقاء على وسم «تجريبي» حتى تدعم النتائج غير ذلك."],
        risks_ar=["الارتباط لا يعني السببية؛ يُذكر ذلك في النتائج."],
        goal_en="Design and run a study of the continuity-debt score's reliability and usefulness.",
        state_en="EXPERIMENTAL; not a validated metric.",
        prereq_en=["Access to real projects and independent expert raters, arranged by the owner"],
        context_en=["src/yemendev/immune/continuity_debt.py", "docs/RESEARCH_PLAN.md"],
        steps_en=["Pre-register hypotheses and outcome measures; collect scores and expert ratings; run recovery "
                  "drills; analyse reliability and correlation; publish whatever the result."],
        acceptance_en=["Study protocol, data and analysis committed; FEATURE_STATUS reflects the result"],
        verify=["(analysis scripts committed with the data)"],
    ),
    Item(
        id="20", slug="real-project-long-horizon",
        title_ar="تقييم طويل المدى على مشاريع حقيقية",
        title_en="Long-horizon evaluation on real projects",
        kind="research", size="L",
        summary_ar="تشغيل المنصة على تاريخ مشاريع مفتوحة المصدر حقيقية (مئات التغييرات) لقياس دقة الذاكرة ونقل المهارات "
                   "عبر الزمن.",
        why_ar="المقياس الحالي يستخدم مشاريع اصطناعية صغيرة (6 تغييرات متتالية فقط في أطول سيناريو).",
        needs_ar=["اختيار مشاريع بتراخيص تسمح", "عتاد ووقت تشغيل", "تحديد الأخطاء المعروفة في تاريخها كمرجع"],
        plan_ar=["إعادة تشغيل تاريخ الالتزامات وحقن انحدارات معروفة.",
                 "قياس: دقة الذاكرة، والمعلومات القديمة غير المكتشفة، ونقل المهارات، وزمن الاستعادة.",
                 "نشر النتائج مع حدودها."],
        risks_ar=["التكلفة الزمنية؛ يُبدأ بمشروعين أو ثلاثة."],
        goal_en="Replay real open-source project histories to measure memory accuracy and skill transfer over long "
                "change sequences (directive research question 6.1).",
        state_en="Only synthetic fixtures; the longest scenario has 6 successive changes.",
        prereq_en=["A chosen corpus of repositories whose licences allow this use", "Compute time"],
        context_en=["src/yemendev/benchmarks/", "docs/RESEARCH_PLAN.md", "docs/BENCHMARK_METHODOLOGY.md"],
        steps_en=["Build a replay harness (checkout commit N, scan, record memory, compare with ground truth).",
                  "Inject known historical regressions and measure recovery.",
                  "Report per project with limitations."],
        acceptance_en=["Harness, corpus list and results committed; RESEARCH_PLAN updated"],
        verify=[".venv/bin/yemendev bench --full"],
    ),
    Item(
        id="21", slug="more-languages",
        title_ar="فهم لغات أخرى (Go وRust وJava)",
        title_en="Understanding more languages (Go, Rust, Java)",
        kind="now", size="M",
        summary_ar="تحليل استيرادات ومكونات مشاريع Go وRust وJava كما يحدث اليوم مع بايثون وJS/TS.",
        why_ar="اللغات الأخرى تُعدّ ملفاتها فقط ولا تُحلَّل.",
        needs_ar=["حزم Tree-sitter لهذه اللغات (متاحة كحزم بايثون تُثبَّت مرة واحدة)"],
        plan_ar=["محلّل استيرادات لكل لغة عبر Tree-sitter، بنفس حدود الأمان (حجم الملف، دون تنفيذ).",
                 "قراءة ملفات الاعتماديات (go.mod وCargo.toml وpom.xml/gradle).",
                 "اختبارات لكل لغة، ثم التشغيل والاختبار لاحقًا إن لزم."],
        risks_ar=["توسيع سطح الهجوم بمحللات جديدة؛ نفس الحدود والاختبارات العدائية."],
        goal_en="Parse imports and manifests for Go, Rust and Java with Tree-sitter, read-only and size-limited.",
        state_en="Scanner counts other languages but does not parse them.",
        prereq_en=["tree-sitter grammar packages for Go, Rust and Java installed offline"],
        context_en=["src/yemendev/twin/scanner.py", "src/yemendev/twin/js_scanner.py",
                    "docs/adr/0015-tree-sitter-js-ts-understanding.md"],
        steps_en=["Add a scanner per language following js_scanner.py's limits and tests.",
                  "Read go.mod, Cargo.toml and Maven/Gradle manifests for declared dependencies; SBOM entries.",
                  "Scan this repository's Rust shell as a regression check."],
        acceptance_en=["Fixtures per language with exact import graphs", "Hostile-file tests (huge, binary, "
                       "malformed) pass"],
        verify=[".venv/bin/python -m pytest -o addopts=\"\" -q -p no:cacheprovider -rs"],
    ),
]
