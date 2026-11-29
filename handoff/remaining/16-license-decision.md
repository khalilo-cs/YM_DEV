# 16 — قرار الترخيص

> Licence decision · **النوع:** يحتاج قرارًا منك · **الحجم التقريبي:** صغير (أيام) · **يعتمد على:** —

## ما هو
اختيار ترخيص المشروع: Apache-2.0 أو AGPL-3.0 أو تجاري (أو ترخيص مزدوج).

## لماذا لم يُنجز بعد
القرار لك. لم يُضف ملف LICENSE عن قصد، وحقل الترخيص في `pyproject.toml` مؤقت.

## ما يلزم
- قرارك. ملخص الخيارات:
- Apache-2.0: يسمح بالاستخدام التجاري المغلق، ويمنح حقوق براءات صريحة؛ الأوسع انتشارًا
- AGPL-3.0: من يقدّم نسخة معدّلة كخدمة عبر الشبكة يجب أن ينشر تعديلاته؛ يحمي من الإغلاق
- تجاري أو مزدوج: AGPL للعموم وترخيص تجاري لمن يريد الإغلاق

## خطة التنفيذ
1. بعد قرارك: إضافة LICENSE (وNOTICE إن لزم).
2. توحيد حقل الترخيص في pyproject.toml وpackage.json وCargo.toml.
3. جرد تراخيص المكتبات والخطوط المضمّنة (مثل OFL للخط) والتأكد من توافقها.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- LICENSE present; all manifests agree; inventory committed

## أوامر التحقق
```bash
(review)
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- تغيير الترخيص لاحقًا أصعب بعد قبول مساهمات خارجية.

## البرومبت الجاهز
[prompts/16-license-decision.md](../prompts/16-license-decision.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
