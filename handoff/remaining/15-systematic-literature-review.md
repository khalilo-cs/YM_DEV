# 15 — مراجعة منهجية كاملة للأبحاث وبراءات الاختراع

> Systematic literature and patent review · **النوع:** يحتاج جهة خارجية مستقلة · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
مراجعة منهجية (وليست أولية) لتحديد ما إذا كان في المشروع أي إسهام جديد فعلًا.

## لماذا لم يُنجز بعد
أُنجزت مراجعة أولية بالكلمات المفتاحية (`docs/LITERATURE_REVIEW.md`) وجدت أعمالًا سابقة قريبة لكل الأفكار السبع. المراجعة المنهجية تحتاج قواعد بيانات متخصصة ومراجعَين مستقلَّين ومحاميًا مختصًا بالبراءات.

## ما يلزم
- وصول إلى قواعد بيانات (ACM وIEEE وScopus، وGoogle Patents وEspacenet وUSPTO)
- مراجعان مستقلان
- محامي براءات لتحليل المطالبات وحرية التشغيل

## خطة التنفيذ
1. بروتوكول مسجّل مسبقًا (على نمط PRISMA): أسئلة، وسلاسل بحث، ومعايير تضمين واستبعاد.
2. بحث في قواعد البيانات وتتبع الاستشهادات.
3. جداول مقارنة لكل فكرة، وتحليل مطالبات البراءات القريبة.
4. تحديث `docs/LITERATURE_REVIEW.md` و`docs/RESEARCH_PLAN.md` بالنتيجة.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Protocol, search log, included/excluded lists and conclusions committed

## أوامر التحقق
```bash
(document review)
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- قد تؤكد المراجعة عدم وجود جِدّة؛ وهذا مقبول ويُنشر كما هو.

## البرومبت الجاهز
[prompts/15-systematic-literature-review.md](../prompts/15-systematic-literature-review.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
