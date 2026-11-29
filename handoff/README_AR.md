# حزمة التسليم — YEMENDEV AI 0.1.0

> هذا الملف مولَّد من `handoff/tools/items.py` بالأمر `python handoff/tools/generate.py`. لا تعدّله يدويًا.

## ما في هذا المجلد

| المسار | المحتوى |
|---|---|
| [`package/`](package/) | **الحزمة المضغوطة** (ملف zip واحد) فيها كل ما هو جاهز + هذه الملفات + الحزم المبنية مسبقًا، مع بصمة SHA-256 |
| [`PLAN_AR.md`](PLAN_AR.md) | الخطة: ترتيب البنود المتبقية في مراحل، والاعتماديات بينها، وما يحتاج قرارك |
| [`remaining/`](remaining/) | ملف لكل بند لم يُنجز: ما هو، ولماذا لم يُنجز، وما يلزم، وخطة التنفيذ، ومعايير القبول، والمخاطر |
| [`prompts/`](prompts/) | برومبت جاهز لكل بند لإعطائه لوكيل برمجي (مثل Claude Code)، وبرومبت رئيسي للاستمرار |
| [`tools/`](tools/) | مصدر البيانات (`items.py`)، ومولّد الملفات والبرومبتات (`generate.py`)، وباني الحزمة (`make_package.py`) |

## ما هو جاهز

كل ما في المستودع جاهز ومختبَر بالحالة الموضحة في [FEATURE_STATUS.md](../docs/FEATURE_STATUS.md)، وآخر نتائج
التحقق في [SESSION_REPORT.md](../docs/SESSION_REPORT.md): 559 اختبارًا ناجحًا، واختبار المتصفح 72/72، ونافذة
سطح المكتب 17/17، والمقياس 24/24 على واجهتي العزل. طريقة التشغيل في [GUIDE_AR.md](../docs/GUIDE_AR.md).

## ما لم يُنجز بعد (21 بندًا: 6 قابل للتنفيذ الآن، 5 متوقف على مورد غير متوفر هنا، 2 يحتاج قرارًا منك، 3 يحتاج جهة خارجية مستقلة، 3 بحث وقياس، 2 مؤجَّل عن قصد حتى تظهر الحاجة)

| # | البند | النوع | الحجم التقريبي | البرومبت |
|---|---|---|---|---|
| [01](remaining/01-real-model-evaluation.md) | تقييم الإصلاحات بنموذج ذكاء اصطناعي حقيقي (الذراع B) | متوقف على مورد غير متوفر هنا | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/01-real-model-evaluation.md) |
| [02](remaining/02-third-party-comparison.md) | المقارنة مع أدوات ووكلاء طرف ثالث | يحتاج جهة خارجية مستقلة | كبير (عدة أسابيع) | [برومبت](prompts/02-third-party-comparison.md) |
| [03](remaining/03-android-companion.md) | تطبيق الجوال المرافق (أندرويد) | متوقف على مورد غير متوفر هنا | كبير (عدة أسابيع) | [برومبت](prompts/03-android-companion.md) |
| [04](remaining/04-desktop-windows-macos.md) | تطبيق سطح المكتب لويندوز وماك، مع التوقيع والتحديث التلقائي | متوقف على مورد غير متوفر هنا | كبير (عدة أسابيع) | [برومبت](prompts/04-desktop-windows-macos.md) |
| [05](remaining/05-js-ts-language-server.md) | خادم لغة لـ JavaScript/TypeScript | قابل للتنفيذ الآن (لا ينقصه شيء) | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/05-js-ts-language-server.md) |
| [06](remaining/06-js-test-runners.md) | مشغّلات اختبار JS إضافية: vitest وjest وmocha | قابل للتنفيذ الآن (لا ينقصه شيء) | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/06-js-test-runners.md) |
| [07](remaining/07-js-ts-skills-and-whatif.md) | مهارات متعلَّمة و«ماذا لو» لمشاريع JS/TS | قابل للتنفيذ الآن (لا ينقصه شيء) | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/07-js-ts-skills-and-whatif.md) |
| [08](remaining/08-more-skill-kinds.md) | أنواع مهارات إضافية | بحث وقياس | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/08-more-skill-kinds.md) |
| [09](remaining/09-semantic-memory-search.md) | بحث دلالي في الذاكرة (embeddings وفهرس متجهي) | مؤجَّل عن قصد حتى تظهر الحاجة | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/09-semantic-memory-search.md) |
| [10](remaining/10-postgresql-multi-host.md) | PostgreSQL وتشغيل على أكثر من جهاز | مؤجَّل عن قصد حتى تظهر الحاجة | كبير (عدة أسابيع) | [برومبت](prompts/10-postgresql-multi-host.md) |
| [11](remaining/11-tls-proxy-token-rotation.md) | الوصول عبر الشبكة بأمان: TLS ووكيل عكسي وتدوير الرموز | قابل للتنفيذ الآن (لا ينقصه شيء) | صغير (أيام) | [برومبت](prompts/11-tls-proxy-token-rotation.md) |
| [12](remaining/12-vm-level-sandbox.md) | عزل على مستوى الآلة الافتراضية (gVisor أو Firecracker) | متوقف على مورد غير متوفر هنا | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/12-vm-level-sandbox.md) |
| [13](remaining/13-hawkscan-dast.md) | فحص أمني ديناميكي للواجهة البرمجية (HawkScan) | متوقف على مورد غير متوفر هنا | صغير (أيام) | [برومبت](prompts/13-hawkscan-dast.md) |
| [14](remaining/14-external-security-audit.md) | تدقيق أمني خارجي مستقل | يحتاج جهة خارجية مستقلة | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/14-external-security-audit.md) |
| [15](remaining/15-systematic-literature-review.md) | مراجعة منهجية كاملة للأبحاث وبراءات الاختراع | يحتاج جهة خارجية مستقلة | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/15-systematic-literature-review.md) |
| [16](remaining/16-license-decision.md) | قرار الترخيص | يحتاج قرارًا منك | صغير (أيام) | [برومبت](prompts/16-license-decision.md) |
| [17](remaining/17-release-1-0.md) | الإصدار 1.0 | يحتاج قرارًا منك | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/17-release-1-0.md) |
| [18](remaining/18-ui-completeness.md) | استكمال الواجهة: ترجمة رسائل الخادم، وكتابة الخطة من الواجهة، والرسوم البيانية | قابل للتنفيذ الآن (لا ينقصه شيء) | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/18-ui-completeness.md) |
| [19](remaining/19-continuity-debt-validation.md) | التحقق العلمي من مقياس «دَين الاستمرارية» | بحث وقياس | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/19-continuity-debt-validation.md) |
| [20](remaining/20-real-project-long-horizon.md) | تقييم طويل المدى على مشاريع حقيقية | بحث وقياس | كبير (عدة أسابيع) | [برومبت](prompts/20-real-project-long-horizon.md) |
| [21](remaining/21-more-languages.md) | فهم لغات أخرى (Go وRust وJava) | قابل للتنفيذ الآن (لا ينقصه شيء) | متوسط (أسبوع إلى أسبوعين) | [برومبت](prompts/21-more-languages.md) |

الأحجام تقديرية لتوجيه التخطيط فقط، وليست التزامًا بمدة.

## كيف تستخدم البرومبتات

1. افتح المستودع في Claude Code (أو أي وكيل برمجي) على الفرع `ccr-5b7e38f8-g2boke`.
2. للاستمرار عمومًا: انسخ [البرومبت الرئيسي](prompts/00-master-continuation.md). لبند محدد: انسخ برومبته.
3. البنود من نوع «متوقف على مورد غير متوفر هنا» أو «يحتاج قرارًا منك» أو
   «يحتاج جهة خارجية مستقلة»: وفّر المطلوب أولًا (مذكور في ملف البند)، وإلا سيتوقف الوكيل ويطلبه.
4. لتوليد برومبت بند واحد في الطرفية: `python handoff/tools/generate.py --item 05`
5. بعد إنجاز بند: يُحدَّث `items.py` ثم `python handoff/tools/generate.py` لتحديث كل الملفات.
