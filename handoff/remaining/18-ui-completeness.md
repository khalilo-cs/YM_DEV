# 18 — استكمال الواجهة: ترجمة رسائل الخادم، وكتابة الخطة من الواجهة، والرسوم البيانية

> UI completeness: translated server messages, in-UI plan authoring, charts · **النوع:** قابل للتنفيذ الآن (لا ينقصه شيء) · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
ترجمة رسائل الخادم (الأخطاء والأسباب) إلى العربية داخل الواجهة، وكتابة خطة إصلاح من الواجهة مع معاينة الفروق، ورسوم بيانية للمقياس والأداء والمخاطر.

## لماذا لم يُنجز بعد
رسائل الخادم تظهر بالإنجليزية داخل الواجهة العربية، والخطة تُكتب من سطر الأوامر فقط، ولا توجد رسوم بيانية سوى رسم التبعيات.

## ما يلزم
- لا شيء خارجي

## خطة التنفيذ
1. أن تعيد الواجهة البرمجية رموز أخطاء ثابتة تترجمها الواجهة (مع الإبقاء على النص الإنجليزي).
2. محرر خطة: اختيار ملفات، وتعديل، ومعاينة الفروق، والتحقق على الخادم قبل الإرسال.
3. رسوم بيانية متاحة لقارئات الشاشة وبألوان واضحة في الوضعين الفاتح والداكن.
4. فحوص متصفح جديدة لكل ذلك.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- No untranslated server message in the Arabic UI for the covered flows (E2E)
- A plan written in the UI produces the same approval as the CLI (E2E)
- Charts show the same numbers as the API (E2E)

## أوامر التحقق
```bash
(cd apps/web && npx tsc --noEmit && npm run build)
python scripts/ui_e2e.py
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- محرر الخطة يجب ألا يتجاوز مسار الموافقة؛ يبقى مجرد طريقة لكتابة الخطة.

## البرومبت الجاهز
[prompts/18-ui-completeness.md](../prompts/18-ui-completeness.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
