# 13 — فحص أمني ديناميكي للواجهة البرمجية (HawkScan)

> Dynamic API security scanning (HawkScan) · **النوع:** متوقف على مورد غير متوفر هنا · **الحجم التقريبي:** صغير (أيام) · **يعتمد على:** —

## ما هو
فحص الخادم أثناء تشغيله بأداة DAST لاكتشاف ثغرات الويب، ثم إصلاح ما يُكتشف.

## لماذا لم يُنجز بعد
الأداة تحتاج مفتاح حساب StackHawk (`HAWK_API_KEY`) غير متوفر في البيئة.

## ما يلزم
- مفتاح `HAWK_API_KEY` من حساب StackHawk (يُخزَّن كسر، لا في المستودع)

## خطة التنفيذ
1. ملف `stackhawk.yml` يستهدف `yemendev serve` محليًا مع رمز اختبار.
2. تشغيل الفحص، وإصلاح كل نتيجة مؤكدة مع اختبار انحدار.
3. إضافته اختياريًا إلى CI.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Scan report stored (without secrets)
- Each confirmed finding fixed with a test or documented as accepted with reasons

## أوامر التحقق
```bash
hawk scan
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- نتائج إيجابية كاذبة؛ تُراجَع واحدة واحدة.

## البرومبت الجاهز
[prompts/13-hawkscan-dast.md](../prompts/13-hawkscan-dast.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
