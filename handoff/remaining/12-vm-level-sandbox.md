# 12 — عزل على مستوى الآلة الافتراضية (gVisor أو Firecracker)

> VM-level sandboxing (gVisor or Firecracker) · **النوع:** متوقف على مورد غير متوفر هنا · **الحجم التقريبي:** متوسط (أسبوع إلى أسبوعين) · **يعتمد على:** —

## ما هو
عزل أقوى من الحاويات العادية: نواة منفصلة (Firecracker) أو نواة في مساحة المستخدم (gVisor).

## لماذا لم يُنجز بعد
الحاويات الحالية تشارك نواة الجهاز. gVisor يحتاج تثبيت `runsc`، وFirecracker يحتاج KVM؛ ليس أي منهما متاحًا في بيئة البناء.

## ما يلزم
- جهاز يمكن تثبيت gVisor عليه (runsc كبيئة تشغيل لـ Docker)، أو KVM لـ Firecracker

## خطة التنفيذ
1. البدء بـ gVisor لأنه يعمل كخيار تشغيل لـ Docker (`--runtime=runsc`) دون تغيير كبير.
2. إعداد `docker_runtime` وفحص توفره، ورسالة واضحة عند غيابه.
3. إعادة تشغيل اختبارات الهجوم الأمنية عليه، وقياس الأداء.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Security suite passes under runsc
- Overhead measured and documented
- Missing runtime gives a clear error, never a silent fallback

## أوامر التحقق
```bash
.venv/bin/python -m pytest tests/security -q
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- بعض المشاريع قد لا تعمل تحت gVisor؛ يجب أن يظهر ذلك كخطأ واضح لا كفشل اختبار.

## البرومبت الجاهز
[prompts/12-vm-level-sandbox.md](../prompts/12-vm-level-sandbox.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
