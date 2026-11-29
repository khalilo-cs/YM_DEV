# 01 — تقييم الإصلاحات بنموذج ذكاء اصطناعي حقيقي (الذراع B)

> Real-model evaluation and comparison arm B · **النوع:** متوقف على مورد غير متوفر هنا · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
قياس جودة الإصلاحات التي يقترحها نموذج ذكاء اصطناعي حقيقي، وتشغيل الذراع B في مقارنة الأذرع A–E، ونشر الأرقام كما هي.

## لماذا لم يُنجز بعد
لا يوجد في بيئة البناء أي نموذج يمكن الوصول إليه. المحوّل (`mosaic/adapters.py`) ودفاعات حقن التعليمات موجودة ومختبَرة، لكن ببديل اختباري (stub) فقط، ولم يُقدَّر أي رقم بدلًا من التشغيل الحقيقي.

## ما يلزم
- خادم نموذج متوافق مع OpenAI: llama.cpp server أو Ollama أو vLLM محليًا، أو خدمة مستضافة
- جهاز بذاكرة كافية لنموذج برمجة (تقريبًا 16–32 GB لنموذج 7–14B مضغوط)
- ضبط `YEMENDEV_MODEL_BASE_URL` و`YEMENDEV_MODEL_NAME` و(إن لزم) `YEMENDEV_MODEL_API_KEY_ENV`
- موافقتك الصريحة إن كان النموذج مستضافًا خارجيًا، لأن كود المشروع سيُرسَل إليه

## خطة التنفيذ
1. تشغيل خادم النموذج والتأكد أن `yemendev status` يعرض النموذج «متاحًا».
2. تشغيل المقارنة الكاملة `yemendev bench --compare --arms ABCDE` بخمس بذور على الأقل.
3. إضافة 10 سيناريوهات على الأقل مأخوذة من أنماط أخطاء حقيقية (من مشاريع مفتوحة بتراخيص تسمح).
4. قياس: نسبة الإصلاح الصحيح، وعدد ما رفضته المحاكاة، ومحاولات الحقن المكتشفة، والرموز (tokens)، والزمن.
5. حفظ التقارير في `benchmarks/results/` مع اسم النموذج وإصداره وطريقة ضغطه والعتاد، وتحديث المنهجية.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- benchmarks/results/ contains arm B reports with model metadata (name, version, quantisation, hardware, seed)
- docs/BENCHMARK_METHODOLOGY.md shows arm B next to A, C, D, E with the real numbers, including its failures
- No change to arms A, C, D, E results beyond run-to-run noise; full suite passes

## أوامر التحقق
```bash
.venv/bin/yemendev status
.venv/bin/yemendev bench --compare --arms ABCDE --seed 7
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- قد تكون جودة النموذج منخفضة؛ تُنشر النتيجة كما هي.
- النموذج المستضاف يعني خروج كود المشروع من الجهاز؛ يحتاج موافقة صريحة.

## البرومبت الجاهز
[prompts/01-real-model-evaluation.md](../prompts/01-real-model-evaluation.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
