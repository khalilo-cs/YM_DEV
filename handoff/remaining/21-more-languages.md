# 21 — فهم لغات أخرى (Go وRust وJava)

> Understanding more languages (Go, Rust, Java) · **النوع:** قابل للتنفيذ الآن (لا ينقصه شيء) · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
تحليل استيرادات ومكونات مشاريع Go وRust وJava كما يحدث اليوم مع بايثون وJS/TS.

## لماذا لم يُنجز بعد
اللغات الأخرى تُعدّ ملفاتها فقط ولا تُحلَّل.

## ما يلزم
- حزم Tree-sitter لهذه اللغات (متاحة كحزم بايثون تُثبَّت مرة واحدة)

## خطة التنفيذ
1. محلّل استيرادات لكل لغة عبر Tree-sitter، بنفس حدود الأمان (حجم الملف، دون تنفيذ).
2. قراءة ملفات الاعتماديات (go.mod وCargo.toml وpom.xml/gradle).
3. اختبارات لكل لغة، ثم التشغيل والاختبار لاحقًا إن لزم.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Fixtures per language with exact import graphs
- Hostile-file tests (huge, binary, malformed) pass

## أوامر التحقق
```bash
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- توسيع سطح الهجوم بمحللات جديدة؛ نفس الحدود والاختبارات العدائية.

## البرومبت الجاهز
[prompts/21-more-languages.md](../prompts/21-more-languages.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
