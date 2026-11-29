# 04 — تطبيق سطح المكتب لويندوز وماك، مع التوقيع والتحديث التلقائي

> Desktop app for Windows and macOS, code signing and auto-update · **النوع:** متوقف على مورد غير متوفر هنا · **الحجم التقريبي:** كبير (عدة أسابيع) · **يعتمد على:** —

## ما هو
بناء حزم سطح المكتب لويندوز (.msi/.exe) وماك (.dmg) إضافة إلى لينكس، وتوقيعها، وإضافة تحديث تلقائي موقّع.

## لماذا لم يُنجز بعد
بُني التطبيق واختُبر على لينكس فقط. البناء لويندوز وماك يحتاج أجهزة أو خوادم بناء لهما، والتوقيع يحتاج شهادات (Apple Developer ID مع التوثيق notarization، وAuthenticode لويندوز).

## ما يلزم
- خوادم بناء لويندوز وماك (مثل GitHub Actions بأنظمة windows-latest وmacos-latest)
- شهادات توقيع الكود ومفاتيح التحديث
- انتباه: عزل العمليات في المنصة يعتمد على ميزات لينكس؛ على ويندوز يلزم Docker أو WSL2

## خطة التنفيذ
1. إضافة خطة بناء في CI لكل نظام تنتج الحزم.
2. استبدال آلية «موت العملية مع الأب» الخاصة بلينكس: Job Objects على ويندوز ومراقبة الأب على ماك.
3. توضيح أن الخادم على ويندوز يعمل بعزل Docker (أو داخل WSL2)، ورفض عزل العمليات هناك برسالة واضحة.
4. التوقيع والتوثيق، ثم التحديث التلقائي الموقّع (tauri-plugin-updater).
5. اختبار آلي على ويندوز (tauri-driver يدعمه)، وقائمة اختبار يدوية لماك (tauri-driver لا يدعم ماك).

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Signed bundles produced by CI for Windows and macOS
- Desktop E2E passes on Linux and Windows; the macOS checklist is executed and recorded
- Update packages are rejected when their signature is wrong (test)

## أوامر التحقق
```bash
python scripts/desktop_e2e.py
(cd apps/desktop/src-tauri && cargo test)
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- مفاتيح التوقيع يجب ألا تدخل المستودع أبدًا.
- التحديث التلقائي غير الموقّع ثغرة خطيرة.

## البرومبت الجاهز
[prompts/04-desktop-windows-macos.md](../prompts/04-desktop-windows-macos.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
