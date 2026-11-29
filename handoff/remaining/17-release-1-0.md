# 17 — الإصدار 1.0

> Release 1.0 · **النوع:** يحتاج قرارًا منك · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** [14](14-external-security-audit.md)، [16](16-license-decision.md)

## ما هو
نشر إصدار رسمي: حزم موقّعة، وقائمة مكونات، وملاحظات إصدار، وتوثيق.

## لماذا لم يُنجز بعد
لا يُنشر أي إصدار دون إذنك الصريح. ويُفضَّل قبله: الترخيص (16)، والتدقيق الخارجي (14)، وتقييم النموذج (01).

## ما يلزم
- إذنك الصريح بالنشر
- إتمام البنود 14 و16 على الأقل

## خطة التنفيذ
1. تجميد الميزات وتحديث رقم الإصدار والتغييرات.
2. بناء الحزم: wheel وsdist، وحزم سطح المكتب، وصورة العزل، مع SBOM وبصمات SHA-256 وتوقيعات.
3. تشغيل كل الاختبارات والمقياس على التزام الإصدار، وإرفاق النتائج.
4. نشر إصدار على GitHub (وPyPI إن قررت).

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Release checklist completed and attached to the release
- Artefacts verifiable by checksum and signature

## أوامر التحقق
```bash
python handoff/tools/make_package.py
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- نشر مفاتيح أو بيانات حساسة بالخطأ؛ فحص الأسرار على الحزم قبل النشر.

## البرومبت الجاهز
[prompts/17-release-1-0.md](../prompts/17-release-1-0.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
