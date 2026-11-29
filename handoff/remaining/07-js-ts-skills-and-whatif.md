# 07 — مهارات متعلَّمة و«ماذا لو» لمشاريع JS/TS

> Learned skills and counterfactual scenarios for JS/TS · **النوع:** قابل للتنفيذ الآن (لا ينقصه شيء) · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** [06](06-js-test-runners.md)

## ما هو
أن تتعلم المنصة من إصلاحات JS/TS الموثّقة كما تفعل مع بايثون، وأن تعمل سيناريوهات «ماذا لو» على وحدات JS/TS.

## لماذا لم يُنجز بعد
المهارات ومحرك «ماذا لو» مكتوبة لبايثون فقط حتى الآن.

## ما يلزم
- لا شيء خارجي؛ Tree-sitter موجود

## خطة التنفيذ
1. مهارة إعادة تسمية لـ JS/TS تعتمد على شجرة Tree-sitter حتى لا تمسّ النصوص والتعليقات.
2. استخراج المهارة من تجربة JS موثّقة، والتحقق منها في العزل قبل ترقيتها.
3. سيناريو «وحدة غير متاحة» لوحدات JS/TS.
4. اختبارات شاملة للحالتين، وفحص طفرات.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Skill transfer works for a JS project (end-to-end test)
- Strings and comments containing the identifier are untouched (test)
- Counterfactual scenario on a JS module reports impacted tests

## أوامر التحقق
```bash
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- إعادة التسمية النصية قد تكسر كودًا؛ لذلك التحليل بالشجرة وليس بالنص.

## البرومبت الجاهز
[prompts/07-js-ts-skills-and-whatif.md](../prompts/07-js-ts-skills-and-whatif.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
