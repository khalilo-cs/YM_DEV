# 09 — بحث دلالي في الذاكرة (embeddings وفهرس متجهي)

> Semantic memory search (embeddings and a vector index) · **النوع:** مؤجَّل عن قصد حتى تظهر الحاجة · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
البحث في ذاكرة المشروع بالمعنى وليس بالكلمات فقط، مع الإبقاء على البحث النصي الحالي.

## لماذا لم يُنجز بعد
لا يوجد نموذج embeddings يعمل دون إنترنت في بيئة البناء، والفهرس المتجهي دون قياس يثبت فائدته تعقيد غير مختبَر (القرار المعماري 21).

## ما يلزم
- نموذج embeddings متعدد اللغات يعمل محليًا (عبر ONNX مثلًا) بترخيص يسمح
- مجموعة تقييم: أسئلة وإجابات صحيحة من ذاكرة مشاريع حقيقية بالعربية والإنجليزية

## خطة التنفيذ
1. بناء مجموعة التقييم أولًا وقياس البحث الحالي (FTS5) عليها.
2. إضافة embeddings وفهرس متجهي (مثل sqlite-vec) وبحث هجين.
3. الاعتماد فقط إن تفوّق فعليًا على FTS5 في القياس؛ وإلا يبقى مؤجَّلًا مع نشر النتيجة.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Evaluation set and script in the repository
- A results table (FTS5 vs semantic vs hybrid) in docs/
- If adopted: offline operation preserved, FTS5 fallback kept, tests added

## أوامر التحقق
```bash
.venv/bin/python -m pytest tests/integration/test_memory_search.py -q
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- حجم النموذج والذاكرة على أجهزة المستخدمين.
- النتائج الدلالية قد تبدو مقنعة وهي خاطئة.

## البرومبت الجاهز
[prompts/09-semantic-memory-search.md](../prompts/09-semantic-memory-search.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
