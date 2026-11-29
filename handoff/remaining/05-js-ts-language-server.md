# 05 — خادم لغة لـ JavaScript/TypeScript

> JavaScript/TypeScript language server · **النوع:** قابل للتنفيذ الآن (لا ينقصه شيء) · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
توسيع تكامل LSP الحالي (بايثون) ليشمل JS/TS عبر typescript-language-server، بنفس العميل المحصَّن ونفس العزل.

## لماذا لم يُنجز بعد
المرحلة 30 بدأت ببايثون. لا ينقص شيء جوهري؛ يلزم تجهيز حزم npm للخادم دون إنترنت داخل صورة العزل.

## ما يلزم
- حزم typescript وtypescript-language-server (تُجلب مرة واحدة كملفات tgz ثم تُثبَّت دون شبكة)
- Node.js في صورة العزل (موجود بخيار `--with-node`)

## خطة التنفيذ
1. تعميم `ServerSpec` لتشغيل خادم مكتوب بـ Node (المفسّر من الصورة أو من الإعدادات).
2. إضافة الخادم إلى الصورة دون شبكة أثناء البناء، وخيار مسار للخادم في عزل العمليات.
3. مشروع اختبار فيه خطأ نوع واستيراد غير مستخدم؛ التحقق من التشخيصات على العزلين.
4. إعادة استخدام اختبارات الخادم العدائي، وفحص الطفرات.
5. عرض لغة الخادم في لوحة الواجهة.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Real diagnostics for the TS fixture on process and docker backends
- A project file named like the server cannot replace it (test)
- Hostile-server tests and mutation check pass; UI panel shows each server
- docs/FEATURE_STATUS.md LSP row updated

## أوامر التحقق
```bash
.venv/bin/python -m pytest tests/integration/test_lsp.py -q
.venv/bin/yemendev sandbox build-image --with-node --with-lsp
python scripts/ui_e2e.py
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- tsserver يقرأ node_modules الخاصة بالمشروع: يبقى داخل العزل وعلى نسخة.

## البرومبت الجاهز
[prompts/05-js-ts-language-server.md](../prompts/05-js-ts-language-server.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
