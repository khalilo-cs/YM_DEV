# 10 — PostgreSQL وتشغيل على أكثر من جهاز

> PostgreSQL and multi-host deployment · **النوع:** مؤجَّل عن قصد حتى تظهر الحاجة · **الحجم التقريبي:** كبير (عدة أسابيع) · **يعتمد على:** —

## ما هو
دعم PostgreSQL لخادم مشترك بين عدة مستخدمين أو عدة أجهزة.

## لماذا لم يُنجز بعد
المنصة حاليًا لتثبيت واحد على جهاز واحد، وSQLite يكفي ويعمل دون إنترنت. القرار المعماري 21 يؤجّل PostgreSQL حتى تظهر الحاجة الفعلية.

## ما يلزم
- حالة استخدام حقيقية: عدة أجهزة تكتب في نفس الحالة، أو عدد كبير من الكتّاب المتزامنين

## خطة التنفيذ
1. طبقة SQLAlchemy Core (وليس ORM) فوق الاستعلامات الحالية.
2. نقل الترحيلات، والبحث النصي إلى tsvector، والمطالبات بـ `FOR UPDATE SKIP LOCKED`.
3. سلسلة التدقيق بكاتب واحد (قفل استشاري).
4. تشغيل المجموعة الكاملة على قاعدتي البيانات.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Full suite green on SQLite and PostgreSQL
- Audit chain stays valid under concurrent writers (test)
- An ADR recording the change

## أوامر التحقق
```bash
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- البحث العربي في PostgreSQL يحتاج إعدادًا خاصًا (لا يوجد محلّل صرفي عربي افتراضي).

## البرومبت الجاهز
[prompts/10-postgresql-multi-host.md](../prompts/10-postgresql-multi-host.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
