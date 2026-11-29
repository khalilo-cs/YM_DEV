# 06 — مشغّلات اختبار JS إضافية: vitest وjest وmocha

> Additional JavaScript test runners: vitest, jest, mocha · **النوع:** قابل للتنفيذ الآن (لا ينقصه شيء) · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
تشغيل اختبارات المشاريع التي تستخدم vitest أو jest أو mocha داخل العزل وقراءة نتائجها بدقة، كما يحدث اليوم مع `node:test`.

## لماذا لم يُنجز بعد
المرحلة 22 دعمت `node:test` فقط؛ الأدوات الأخرى تُعلَن «غير مدعومة» ولا تُحتسب ناجحة.

## ما يلزم
- أن تكون حزم المشغّل موجودة في node_modules الخاصة بالمشروع (تُنسخ للعزل الآن)
- مشاريع اختبار صغيرة بحزمها مثبّتة من مخزن npm محلي للاختبارات دون إنترنت

## خطة التنفيذ
1. اكتشاف المشغّل من `package.json` (سكربت test والاعتماديات).
2. تشغيله بمُبلِّغ JSON إلى ملف، وقراءة التقرير بصرامة؛ التقرير المشوّه خطأ مشغّل وليس نجاحًا.
3. حدود الذاكرة نفسها (RLIMIT_DATA) والمهلة.
4. اختبارات لكل مشغّل، تتجاوز بوضوح إن لم تتوفر حزمه، مع رسالة السبب.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Passing, failing and erroring suites reported correctly for each runner on both backends
- Hostile reports (malformed JSON, huge files, wrong counts) never count as passes
- Repair flow works for a JS project using one of the new runners

## أوامر التحقق
```bash
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- مشروع خبيث يستطيع تزوير تقريره (كما في A-12)؛ يبقى ذلك موثّقًا.

## البرومبت الجاهز
[prompts/06-js-test-runners.md](../prompts/06-js-test-runners.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
