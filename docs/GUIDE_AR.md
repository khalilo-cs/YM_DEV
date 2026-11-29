# دليل YEMENDEV AI — التشغيل، والتقنيات، ولغات البرمجة، وكل ما استُخدم في المشروع

> **الإصدار:** ‎0.1.0 (قبل الإصدار الرسمي) · **آخر تحديث:** نوفمبر 2026 · **المستودع:** `khalilo-cs/ym_dev`
>
> هذا الدليل يجمع في مكان واحد: ما هو المشروع، وكيف يُثبَّت ويُشغَّل، وكل اللغات والتقنيات والمكتبات والمعايير
> المستخدمة، وكيف نتحقق منه، وما لم يُنجز بعد. كل رقم فيه مأخوذ من تشغيل حقيقي، لا من تقدير.

---

## 1. ما هو المشروع باختصار

**YEMENDEV AI** منصة تعمل **محليًا ودون إنترنت** لحماية المشاريع البرمجية واستعادتها. تفهم المشروع، وتشغّل
اختباراته في **بيئة معزولة**، وتشخّص الأعطال، وتقترح إصلاحًا، وتجرّبه أولًا على نسخة معزولة، ثم تطلب **موافقة
إنسان آخر** على التغيير بالضبط، وتطبّقه مع **نقطة استعادة**، وتتحقق منه، وتتراجع عنه **بايتًا ببايت** إن فشل،
وتسجّل كل خطوة في **سجل أدلة مسلسل لا يمكن العبث به دون اكتشافه**.

| ما تستطيعه الآن | التفاصيل |
|---|---|
| مشاريع بايثون وJavaScript/TypeScript | فهم، واختبار (pytest و`node:test`)، وتشخيص، وإصلاح |
| دورة إصلاح كاملة (RACE-X) | فحص ← اختبار أساسي ← تشخيص ← اقتراح ← مراجعة أمنية ← محاكاة ← موافقة ← تطبيق ← تحقق ← تراجع عند الفشل ← تعلّم |
| أمان | عزل (Docker أو عملية مقيّدة)، صلاحيات حسب الدور والمشروع، موافقة شخص آخر، حماية من حقن التعليمات للنماذج |
| استمرارية | نسخ احتياطية موقّعة وموثّقة، نقاط استعادة، مزامنة دون اتصال بحزم موقّعة، فحوص جاهزية الاستعادة |
| سلسلة التوريد | فحص الأسرار، قائمة مكونات SBOM، مطابقة الثغرات مع قاعدة OSV دون إنترنت |
| تحليل ساكن | خادم لغة حقيقي (pylsp مع pyflakes) عبر بروتوكول LSP على نسخة معزولة: أسماء غير معرّفة، استيرادات غير مستخدمة، أخطاء صياغة |
| ذاكرة المشروع | بحث نصي كامل (FTS5) بالعربية والإنجليزية مع تجاهل التشكيل وإبراز الكلمات المطابقة |
| تشغيل في الخلفية | طابور مهام (ORION) وجداول دورية تعمل باسم من أنشأها |
| واجهات | سطر أوامر، وواجهة برمجية HTTP، وواجهة ويب عربية/إنجليزية، وتطبيق سطح مكتب |
| قياس | مقياس مرونة من 24 سيناريو، ومقارنة بين 4 أذرع (A وC وD وE) |

---

## 2. المتطلبات

| المكوّن | مطلوب؟ | الإصدار المجرّب |
|---|---|---|
| نظام التشغيل | لينكس (مجرّب على Ubuntu 24.04) أو ماك | — |
| Python | **إلزامي**، 3.11 أو أحدث | 3.13.18 و3.11.18 |
| Node.js + npm | لبناء واجهة الويب ولتشغيل اختبارات JS/TS | Node 22.23.5 (يلزم 22.18+ لـ TypeScript)، npm 10.9.9 |
| Docker | اختياري (أقوى عزل) | Docker 29.10.0 |
| Rust + مكتبات WebKitGTK | فقط لبناء تطبيق سطح المكتب | Rust 1.97.0، WebKitGTK 2.52 |

لتطبيق سطح المكتب على أوبونتو:
```bash
sudo apt install libwebkit2gtk-4.1-dev libgtk-3-dev librsvg2-dev libssl-dev build-essential file
```

---

## 3. التثبيت بأمر واحد

```bash
git clone https://github.com/khalilo-cs/ym_dev.git && cd ym_dev
scripts/install.sh --actor alice --token-file ~/.alice.token
```

يقوم المثبّت بـ: إنشاء بيئة بايثون معزولة (`.venv`)، وتثبيت الاعتماديات، وبناء واجهة الويب، وإنشاء مجلد البيانات،
وإصدار **رمز المدير الأول** وحفظه في الملف المحدد بصلاحيات `0600`. تشغيله مرة ثانية آمن: لا يعيد تهيئة البيانات
ولا يصدر رمزًا جديدًا.

| الخيار | المعنى |
|---|---|
| `--data-dir DIR` | مجلد البيانات (الافتراضي `./.yemendev`) |
| `--actor NAME` | اسم المدير الأول |
| `--token-file FILE` | أين يُحفظ رمز المدير |
| `--python PY` | مفسّر بايثون محدد |
| `--no-ui` | دون بناء واجهة الويب |
| `--with-sandbox-image` | بناء صورة Docker للعزل (مع Node.js إن وُجد) |
| `--with-desktop` | بناء تطبيق سطح المكتب وكتابة إعداداته |
| `--with-lsp` | تثبيت خادم اللغة (pylsp + pyflakes) للتحليل الساكن، وإضافته إلى صورة العزل |
| `--otel` | تصدير التتبع عبر OpenTelemetry |
| `--dev` | أدوات التطوير (ruff وmypy…) |
| `--dry-run` | عرض ما سيحدث دون تنفيذ شيء |

---

## 4. التشغيل

### 4.1 التهيئة والرموز (إن لم تستخدم المثبّت)
```bash
export YEMENDEV_DATA_DIR=$PWD/.yemendev
.venv/bin/yemendev init --actor alice              # ينشئ قاعدة البيانات ويطبع رمز المدير مرة واحدة
export YEMENDEV_TOKEN=<رمز alice>
.venv/bin/yemendev token issue bob --role operator # شخص ثانٍ للموافقة على خطط alice (صلاحية 90 يومًا)
```

### 4.2 الخادم وواجهة الويب
```bash
.venv/bin/yemendev serve                 # http://127.0.0.1:8765/app/  (توثيق الواجهة البرمجية: /api/docs)
.venv/bin/yemendev serve --workers 2     # مع عمّال الخلفية للطابور والجداول الدورية
```
افتح `http://127.0.0.1:8765/app/` والصق الرمز. الواجهة بالعربية افتراضيًا (من اليمين لليسار) ويمكن التبديل
للإنجليزية. لا يقبل الخادم الاستماع على عنوان غير محلي إلا بـ `--allow-remote` صراحةً.

صفحات الواجهة: لوحة التحكم، والمشاريع (فحص، رسم التبعيات، المخاطر، المناعة، الثغرات، SBOM، الذاكرة، السجل،
نقاط الاستعادة، دَين الاستمرارية، ماذا لو، الأعضاء)، والتعافي (المهام وتسلسلها الزمني وأدلتها)، والموافقات،
ومركز الذكاء (الوكلاء، والنماذج، والطابور، والجداول الدورية)، والمهارات، والأمان، والاستمرارية، والبحث والمقاييس.

### 4.3 تطبيق سطح المكتب
```bash
scripts/install.sh --with-desktop       # أو يدويًا:
cd apps/desktop && npm ci && npm run build   # الملف التنفيذي + حزمة ‎.deb
./src-tauri/target/release/yemendev-desktop
```
التطبيق يشغّل المنصة المحلية بنفسه (أو يستخدم منصة تعمل مسبقًا) ويعرض الواجهة نفسها في نافذة أصلية، ويوقف ما
شغّله عند الإغلاق. الإعدادات: `YEMENDEV_BIN` و`YEMENDEV_DATA_DIR` و`YEMENDEV_DESKTOP_PORT` أو الملف
`~/.config/yemendev/desktop.json`. التفاصيل في [DESKTOP.md](DESKTOP.md).

### 4.4 دورة إصلاح كاملة من سطر الأوامر
```bash
yd=.venv/bin/yemendev
$yd project add myproj /abs/path/to/project                 # تسجيل مشروع (للمدير)
$yd project grant <project_id> human:bob --role operator     # الصلاحيات لكل مشروع على حدة
$yd task repair <project_id> --plan plan.json                # أو دون خطة: مهارات/نموذج إن توفّر
$yd approvals list
YEMENDEV_TOKEN=<رمز bob> $yd approvals approve <approval_id> # شخص آخر غير صاحب الخطة
$yd task advance <task_id>                                   # تطبيق + تحقق + تراجع تلقائي عند الفشل
$yd task trace <task_id>                                     # التسلسل الكامل لكل خطوة
```

### 4.5 أوامر أخرى مهمة

| الأمر | الغرض |
|---|---|
| `project scan / graph / risks / immune / whatif / impact` | الفهم والتحليل والتنبؤ و«ماذا لو» |
| `project vulns / sbom / checkpoints` | الثغرات، وقائمة المكونات، ونقاط الاستعادة |
| `project lsp <id> [--text]` | تشخيصات خادم اللغة (LSP) على نسخة معزولة، سطر لكل ملاحظة |
| `project gen-tests <id> --out DIR` | اختبارات استيراد للوحدات غير المختبرة، تُتحقق في العزل وتُكتب خارج المشروع للمراجعة |
| `maintenance prune` | حذف البيانات القديمة وفق سياسة الاحتفاظ (تجربة دون حذف افتراضيًا، للمدير) |
| `task enqueue / list / cancel` و`queue` و`worker` | التشغيل في الخلفية (ORION) |
| `schedule add scan --project <id> --every 6h` | جدول دوري (أيضًا: repair, vulnerabilities, backup, readiness) |
| `schedule list / enable / disable / delete / run-due` | إدارة الجداول؛ `run-due` يصلح للاستدعاء من cron |
| `backup create / list / verify / restore` | نسخ احتياطية موقّعة وموثّقة (للمدير) |
| `readiness` | فحوص جاهزية الاستعادة (كل فحص منفصل، دون درجة مجمّعة) |
| `advisories import <osv.zip> / status` | استيراد قاعدة ثغرات OSV دون إنترنت |
| `vulns` و`sbom` | ثغرات ومكوّنات المنصة نفسها |
| `continuity …` | جواز الاستمرارية، وحزم المزامنة الموقّعة، والمفاتيح الموثوقة |
| `audit --expected-head <hash>` | التحقق من سلسلة سجل التدقيق |
| `bench [--full] [--backend docker]` و`bench --compare` | مقياس المرونة والمقارنة |
| `sandbox status / build-image [--with-node] [--with-lsp] [--project <id>]` | حالة العزل وبناء صورة الحاوية دون شبكة |
| `health` و`status` | صحة المنصة وحالتها |

### 4.6 حاوية العزل (Docker)
```bash
docker pull python:3.13-slim
.venv/bin/yemendev sandbox build-image --with-node --with-lsp   # دون شبكة (--network none)، مع Node.js وخادم اللغة
.venv/bin/yemendev sandbox status                    # الواجهة الفعلية والتحذيرات
```
عند وجود الصورة يستخدمها النظام تلقائيًا (`backend=auto`). الحاوية: بلا شبكة، ونظام ملفات للقراءة فقط، وبلا
صلاحيات Linux، ومستخدم غير جذري، وحدود ذاكرة ومعالجات وعمليات.

### 4.7 نموذج ذكاء اصطناعي (اختياري)
أي خادم متوافق مع OpenAI (llama.cpp أو Ollama أو vLLM أو خدمة مستضافة):
`YEMENDEV_MODEL_BASE_URL` و`YEMENDEV_MODEL_NAME` و`YEMENDEV_MODEL_API_KEY_ENV` (اسم المتغير الذي يحمل المفتاح،
لا المفتاح نفسه). اقتراحات النموذج تُعامل كنص غير موثوق وتمر بكل الضوابط نفسها.

### 4.8 متغيرات البيئة

| المتغير | الوظيفة |
|---|---|
| `YEMENDEV_DATA_DIR` | مجلد البيانات |
| `YEMENDEV_TOKEN` | رمز الدخول لسطر الأوامر |
| `YEMENDEV_ALLOWED_ROOTS` | المجلدات المسموح تسجيل مشاريع فيها |
| `YEMENDEV_SANDBOX_BACKEND` | `auto` أو `docker` أو `process` |
| `YEMENDEV_SANDBOX_IMAGE` / `YEMENDEV_SANDBOX_TIMEOUT` | صورة الحاوية / المهلة بالثواني |
| `YEMENDEV_NETWORK_ISOLATION` | `best_effort` أو `required` أو `disabled` |
| `YEMENDEV_PYTHON` / `YEMENDEV_NODE` | المفسّر المستخدم لاختبارات بايثون / Node.js |
| `YEMENDEV_WORKERS` / `YEMENDEV_MAX_CONCURRENT_RUNS` / `YEMENDEV_RUN_TIMEOUT` / `YEMENDEV_MAX_ATTEMPTS` | إعدادات الطابور |
| `YEMENDEV_RATE_LIMIT_PER_MINUTE` / `YEMENDEV_RATE_LIMIT_BURST` / `YEMENDEV_AUTH_FAILURES_PER_MINUTE` | تحديد المعدل وحماية الدخول |
| `YEMENDEV_TOKEN_TTL_DAYS` | مدة صلاحية الرموز |
| `YEMENDEV_MODEL_BASE_URL` / `_NAME` / `_API_KEY_ENV` | النموذج الاختياري |
| `YEMENDEV_LOG_FORMAT` / `YEMENDEV_LOG_LEVEL` | السجلات (JSON افتراضيًا) |
| `YEMENDEV_OTEL` | `off` أو `console` أو `otlp` |
| `YEMENDEV_WEB_DIR` | مجلد واجهة الويب المبنية |
| `YEMENDEV_BIN` / `YEMENDEV_DESKTOP_PORT` | لتطبيق سطح المكتب |

### 4.9 المراقبة
سجلات JSON منقّحة من الأسرار مع معرّف الطلب والتتبع، ومقاييس بصيغة Prometheus على `GET /api/v1/metrics`،
وتتبع OpenTelemetry لكل طلب وتشغيل وخطوة (يُفعَّل التصدير بـ `YEMENDEV_OTEL`).

---

## 5. الاختبار والتحقق

```bash
.venv/bin/python -m pytest                     # المجموعة الكاملة: 564 اختبارًا ناجحًا، 0 متجاوز (~6 دقائق، مع Docker)
.venv/bin/ruff check src tests                 # فحص الأسلوب
.venv/bin/mypy                                 # فحص الأنواع (strict)
python scripts/ui_e2e.py                       # متصفح Chromium حقيقي ضد خادم حقيقي: 72/72
python scripts/desktop_e2e.py                  # تطبيق سطح المكتب في نافذة حقيقية (Xvfb + WebDriver): 17/17
(cd apps/desktop/src-tauri && cargo test)      # اختبارات Rust: 3/3
.venv/bin/yemendev bench --full                # مقياس المرونة: 24/24 (process) و24/24 (docker)
.venv/bin/yemendev bench --compare             # المقارنة: E=5/5، C=4/5، D=3/5، A=2/5، B لم يُشغَّل (لا نموذج)
PYTHONDONTWRITEBYTECODE=1 python benchmarks/mutation_check.py   # هل يكشف المقياس تخريب النظام؟ 8/8
```
**اختبارات الطفرات:** كل حماية مهمة اختُبرت بإفسادها عمدًا والتأكد أن اختبارًا يفشل (مثلًا: 9/9 لتشغيل JS،
7/7 للجداول، 6/6 لحقن التعليمات والمراجعة الأمنية، 9/9 لعميل LSP أمام خادم لغة عدائي).

---

## 6. لغات البرمجة المستخدمة

| اللغة | أين تُستخدم | الحجم (أسطر) |
|---|---|---|
| **Python 3.11+** | المنصة كلها (المحرّكات، الواجهة البرمجية، سطر الأوامر، العزل، الأمان)، والاختبارات، والمقاييس، وسكربتات الفحص | ~15.4 ألف (104 ملفات) + ~7 آلاف اختبارات (61 ملفًا) + ~540 سكربتات |
| **TypeScript (React/TSX)** | واجهة الويب | ~1.9 ألف (12 ملفًا) |
| **Rust** | تطبيق سطح المكتب (Tauri) | ~410 |
| **JavaScript** | اختبارات المتصفح (Playwright)، ومُبلِّغ نتائج `node:test`، وصفحة تطبيق سطح المكتب، وطباعة PDF | ~370 + المُبلِّغ المضمّن |
| **SQL (SQLite)** | مخطط قاعدة البيانات: 9 ترحيلات، 23 جدولًا وفهرس بحث FTS5 | داخل `storage/migrations.py` |
| **Bash** | المثبّت بأمر واحد | ~170 |
| **HTML / CSS** | قوالب الواجهة وتنسيقها (متغيرات ألوان، وضع داكن، RTL)، والتقارير | ~130 CSS |
| **Dockerfile** | صورة العزل (تُولَّد برمجيًا) | — |
| **Markdown** | التوثيق: 58 ملفًا، منها 21 قرارًا معماريًا (ADR) | ~3.2 ألف |

---

## 7. التقنيات والمكتبات

### 7.1 الخادم والمنصة (Python)
| المكتبة | الإصدار المجرّب | الاستخدام |
|---|---|---|
| FastAPI / Starlette | 0.163.2 / 1.10.0 | الواجهة البرمجية HTTP (84 مسارًا) |
| Uvicorn | 0.54.0 | خادم ASGI |
| Pydantic | 2.14.3 | العقود والتحقق من كل المدخلات والمخرجات |
| cryptography | 50.0.2 | توقيع Ed25519 للحزم والنسخ الاحتياطية وجوازات الاستمرارية |
| tree-sitter (+ JavaScript 0.25.0، TypeScript 0.23.2) | 0.27.0 | تحليل شيفرة JS/TS دون تنفيذها |
| packaging | 26.3 | مقارنة الإصدارات وفق PEP 440 لمطابقة الثغرات |
| opentelemetry-api (+ sdk/otlp اختياريًا) | 1.45.2 | التتبع |
| pytest | 9.2.0 | تشغيل اختبارات المشاريع داخل العزل، واختبارات المنصة |
| python-lsp-server + pyflakes (اختياري: `pip install '.[lsp]'`) | 1.13.1 / 3.2.0 | خادم اللغة للتحليل الساكن عبر LSP |
| SQLite (مكتبة بايثون القياسية) | — | قاعدة البيانات: وضع WAL، ومعاملات `BEGIN IMMEDIATE`، وFTS5 للبحث النصي (ترتيب BM25) |
| مكتبات قياسية | — | `hmac`/`hashlib` (سلسلة التدقيق SHA-256/HMAC)، `ast` (تحليل بايثون)، `tokenize`، `subprocess`، `resource` (حدود الموارد)، `tarfile` |

### 7.2 واجهة الويب
| التقنية | الإصدار | الاستخدام |
|---|---|---|
| React / React DOM | 18.3.1 | مكوّنات الواجهة |
| TypeScript | 5.9.3 (strict) | الأنواع؛ وقاموس عربي يجب أن يغطي كل نص إنجليزي (يُفرض عند الترجمة) |
| Vite (+ plugin-react 4.7.0) | 6.4.6 | البناء |
| خط IBM Plex Sans Arabic | مضمّن (OFL) | خط عربي محلي دون أي شبكة توصيل |
| Playwright | 1.65.1 | اختبارات المتصفح الحقيقي |

### 7.3 تطبيق سطح المكتب
| التقنية | الإصدار | الاستخدام |
|---|---|---|
| Tauri | 2.12.7 (CLI 2.12.4) | الإطار الأصلي |
| WRY / WebKitGTK | 0.57.4 / 2.52 | محرّك العرض على لينكس |
| serde / serde_json / url / libc | 1 / 1 / 2 / 0.2 | الإعدادات وفحص الصحة وإدارة العمليات |
| tauri-driver + WebKitWebDriver + Xvfb | 2.1.0 | اختبار النافذة الحقيقية آليًا |

### 7.4 العزل والتشغيل
- **Docker** (حاويات بلا شبكة، للقراءة فقط، بلا صلاحيات، مستخدم 65534، حدود cgroup)، وصورة مبنية من
  `python:3.13-slim` دون شبكة أثناء البناء.
- **عزل العمليات**: `unshare --net` (مساحة شبكة منفصلة)، وخفض المستخدم إلى 65534، وحدود `setrlimit`
  (الذاكرة: `RLIMIT_AS` لبايثون و`RLIMIT_DATA` لـ Node، والمعالج، وحجم الملفات، وعدد العمليات `RLIMIT_NPROC`)، و`PR_SET_PDEATHSIG`.
- **Node.js 22** بمشغّله المدمج `node:test` (تشغيل TypeScript مباشرة).

### 7.5 أدوات التطوير والجودة
ruff 0.17.5 (الأسلوب)، mypy 2.4.1 (الأنواع، strict)، pytest، httpx (اختبار الواجهة البرمجية)، `cargo test`،
`tsc --noEmit`، Git وGitHub.

### 7.6 المعايير والصيغ المعتمدة
| المعيار | أين |
|---|---|
| CycloneDX 1.5 | قوائم مكونات البرمجيات (SBOM) |
| OSV (Open Source Vulnerabilities) | قاعدة الثغرات المستوردة دون إنترنت |
| PEP 440 وSemVer | مقارنة إصدارات PyPI وnpm |
| JUnit XML | تقرير نتائج pytest |
| Language Server Protocol 3.17 (JSON-RPC 2.0) | التحدث مع خادم اللغة |
| W3C Trace Context (`traceparent`) | ربط التتبع بين الطلب وعملية التشغيل |
| Prometheus text format | المقاييس |
| OpenAPI | توثيق الواجهة البرمجية (`/api/docs`) |
| Ed25519، HMAC-SHA256، SHA-256 | التوقيعات، وسلسلة التدقيق، وبصمات الملفات |
| Content-Security-Policy صارمة | واجهة الويب وتطبيق سطح المكتب |
| Unicode واتجاه RTL | دعم العربية في كل الواجهات والبيانات |

---

## 8. البنية المعمارية

```
src/yemendev/
  core/          الإعدادات، والعقود والأخطاء، وحقن الأعطال للاختبار
  storage/       SQLite، والترحيلات (9)
  governance/    الأدوار، وسياسة الصلاحيات، والعضوية، والموافقات، وسجل التدقيق المسلسل
  security/      الرموز، وتحديد المعدل، والتنقيح، وفحص الأسرار، وSBOM، والثغرات
  twin/          «التوأم الرقمي»: فحص المشروع ورسم التبعيات (بايثون + JS/TS)، وعميل LSP
  sandbox/       العزل (process/docker)، والعمليات التفاعلية المعزولة، ومشغّلا pytest و node:test، وبناء الصورة
  diagnostics/   التشخيص وتكرار الفشل والفرضيات
  recovery/      الخطط، والمحاكاة، ونقاط الاستعادة، والتطبيق، والتحقق، والتراجع، واقتراح النموذج
  orion/         سير العمل الدائم، والطابور، والعمّال، والجداول الدورية
  agents/        10 وكلاء بقوائم أفعال ثابتة (منها المعماري والبحث)، والمراجعة الأمنية للخطط
  memory/        الذاكرة الحيّة بشروط الصلاحية وكشف التقادم والتعارض، والبحث النصي
  learning/      المهارات المتعلَّمة ودورة حياتها
  risk/ immune/ simulation/   التنبؤ بالمخاطر، والمناعة الرقمية، و«ماذا لو»
  continuity/    النسخ الاحتياطية، وجواز الاستمرارية، والمزامنة الموقّعة
  evidence/      سجل الأدلة المرتبط بسلسلة التدقيق
  mosaic/        محوّل النماذج المتوافقة مع OpenAI
  observability/ السجلات والمقاييس والتتبع
  benchmarks/    مقياس المرونة والمقارنة وتخزين النتائج
  api/ cli/      الواجهة البرمجية وسطر الأوامر
apps/web/        واجهة الويب (React + TypeScript)
apps/desktop/    تطبيق سطح المكتب (Tauri + Rust)
scripts/         المثبّت، واختبارات المتصفح وسطح المكتب، وتوليد التوثيق المرجعي
benchmarks/      نتائج المقاييس المنشورة، وفحص الطفرات للمقياس
tests/           unit / integration / security / regression / end_to_end / performance
docs/            التوثيق، والقرارات المعمارية، والعرض والمقترح
```

**مجلد البيانات:** `yemendev.sqlite3` (قاعدة البيانات)، و`keys/` (مفاتيح التوقيع والتدقيق، صلاحيات 0700)،
و`checkpoints/`، و`backups/`، و`benchmarks/`، و`runs/`، ومجلد مساحات العمل المؤقتة.

---

## 9. الأمان باختصار
- لا يُنفَّذ كود المشروع إلا داخل العزل، وعلى **نسخة** من المشروع.
- كل تعديل على المشروع الحقيقي يحتاج **موافقة إنسان آخر** مرتبطة ببصمة التغيير نفسه، ولا يستطيع أي وكيل أو نموذج
  أن يوافق.
- الرموز تُخزَّن كبصمات فقط، ولها مدة صلاحية، ويمكن إلغاؤها؛ تحديد معدل وحظر بعد محاولات فاشلة.
- سجل تدقيق مسلسل بـ HMAC؛ وتحقق من سلامة الأدلة؛ وكشف العبث مُختبَر.
- مخرجات النماذج نص غير موثوق: تحقق من الصيغة، وتعديل الملفات المعروضة فقط، ولا تعديل للاختبارات، ومراجعة أمنية،
  ومحاكاة، وموافقة بشرية. التفاصيل في [THREAT_MODEL.md](THREAT_MODEL.md) و[AUDIT_REPORT.md](AUDIT_REPORT.md)
  (27 ملاحظة تدقيق: 25 عولجت ولكل منها اختبار، وملاحظتان منخفضتا الخطورة ما زالتا مفتوحتين وموثّقتين: A-12 مشروع خبيث يتحكم في نتائج اختباراته، وA-15 حذف ذيل سجل التدقيق لا يُكشف إلا بمقارنة بصمة محفوظة خارجيًا).

---

## 10. التوثيق

| الملف | المحتوى |
|---|---|
| [FEATURE_STATUS.md](FEATURE_STATUS.md) | الحالة الدقيقة لكل ميزة (مختبَرة / موثّقة محليًا / غير منجزة) |
| [ARCHITECTURE.md](ARCHITECTURE.md) و[ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md) | البنية و21 قرارًا معماريًا (منها القرار 21: أي التقنيات اعتُمدت وأيها أُجِّلت ولماذا) |
| [INSTALLATION.md](INSTALLATION.md) و[DEPLOYMENT.md](DEPLOYMENT.md) | التثبيت والنشر والنسخ الاحتياطي والجداول |
| [API_REFERENCE.md](API_REFERENCE.md) و[DATABASE_SCHEMA.md](DATABASE_SCHEMA.md) | مولّدان من الكود ويُختبر تطابقهما معه |
| [THREAT_MODEL.md](THREAT_MODEL.md) و[SECURITY_ARCHITECTURE.md](SECURITY_ARCHITECTURE.md) و[AUDIT_REPORT.md](AUDIT_REPORT.md) | الأمان |
| [BENCHMARK_METHODOLOGY.md](BENCHMARK_METHODOLOGY.md) و[RESEARCH_PLAN.md](RESEARCH_PLAN.md) و[PERFORMANCE.md](PERFORMANCE.md) | المقاييس والبحث والأداء |
| [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) | مراجعة أولية للأبحاث وبراءات الاختراع: لا يمكن وصف أي فكرة من الأفكار السبع بأنها جديدة |
| [SESSION_REPORT.md](SESSION_REPORT.md) | تقرير جلسة العمل (البنود العشرة في القسم 24 من التوجيه) |
| [handoff/](../handoff/README_AR.md) | **حزمة التسليم**: ملف مضغوط بكل ما هو جاهز، وشرح كل بند لم يُنجز، وبرومبتات جاهزة لإكماله، والخطة |
| [DESKTOP.md](DESKTOP.md) و[TROUBLESHOOTING.md](TROUBLESHOOTING.md) و[TESTING_GUIDE.md](TESTING_GUIDE.md) | سطح المكتب، وحل المشكلات، والاختبار |
| [proposal/YEMENDEV_AI_Brief.pdf](proposal/YEMENDEV_AI_Brief.pdf) | ملخص المشروع في صفحتين |

---

## 11. ما لم يُنجز بعد، وما يحتاج قرارك

لكل بند ملف شرح مفصّل وبرومبت جاهز في [handoff/](../handoff/README_AR.md)، وترتيبها في [الخطة](../handoff/PLAN_AR.md).

| البند | السبب / المطلوب |
|---|---|
| **الترخيص النهائي** | لم يُحسم بعد (Apache-2.0 أو AGPL-3.0 أو تجاري). لا يوجد ملف LICENSE؛ حقل الترخيص في `pyproject.toml` مؤقت حتى تقرر |
| تقييم بنموذج ذكاء اصطناعي حقيقي (الذراع B) | يحتاج نموذجًا يمكن الوصول إليه (`YEMENDEV_MODEL_BASE_URL`)؛ لم يُقدَّر أي رقم بديلًا عنه |
| مقارنة مع أدوات ووكلاء طرف ثالث | تحتاج نموذجًا ومجموعة مشاريع حقيقية، ويُفضَّل مقيِّم مستقل |
| تطبيق الجوال (أندرويد) | لا تتوفر أدوات Android SDK في بيئة البناء هذه |
| نسختا ويندوز وماك لتطبيق سطح المكتب، والتوقيع والتحديث التلقائي | بُني واختُبر على لينكس فقط |
| مشغّلات vitest/jest/mocha | مدعوم حاليًا `node:test` فقط؛ غيره يُعلَن «غير مدعوم» ولا يُحتسب ناجحًا |
| مهارات متعلَّمة لـ JS/TS | المهارات حاليًا لبايثون فقط |
| فحص HawkScan الديناميكي | يحتاج مفتاح `HAWK_API_KEY` |
| تدقيق أمني خارجي | مطلوب قبل الإصدار 1.0 |
| PostgreSQL، وفهرس متجهي (embeddings)، وPyTorch | غير منجزة عن قصد؛ الأسباب ومتى نعيد النظر في [القرار 21](adr/0021-technology-stack-decisions.md) |
| خادم لغة لـ JS/TS | LSP مدعوم لبايثون فقط حاليًا |
| مراجعة منهجية للأبحاث وبراءات الاختراع | أُنجزت مراجعة أولية فقط؛ المنهجية الكاملة تحتاج قواعد بيانات متخصصة ومحاميًا مختصًا |

---

## 12. مشكلات شائعة
| العَرَض | الحل |
|---|---|
| `docker daemon is not reachable` | شغّل خدمة Docker؛ أو استخدم `--backend process` |
| `node is not available in the sandbox image` | `yemendev sandbox build-image --with-node` |
| `language server 'pylsp' is not installed` | `pip install '.[lsp]'` (عزل العمليات) أو `yemendev sandbox build-image --with-node --with-lsp` (Docker) |
| `requester cannot decide their own approval request` | الموافقة يجب أن تكون من شخص آخر: أصدر رمزًا لشخص ثانٍ وأعطه عضوية المشروع |
| HTTP 401 | الرمز مفقود أو منتهي أو ملغى: `yemendev token issue <name>` |
| جدول دوري «متأخر» | لا يوجد عامل يعمل: `yemendev serve` أو `yemendev worker` أو `schedule run-due` من cron |

القائمة الكاملة في [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
