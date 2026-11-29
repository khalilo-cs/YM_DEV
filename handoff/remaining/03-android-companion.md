# 03 — تطبيق الجوال المرافق (أندرويد)

> Android companion app · **النوع:** متوقف على مورد غير متوفر هنا · **الحجم التقريبي:** كبير (عدة أسابيع) · **يعتمد على:** [11](11-tls-proxy-token-rotation.md)

## ما هو
تطبيق جوال لمتابعة المشاريع والمهام والموافقة على الإصلاحات وتلقي التنبيهات. لا يشغّل اختبارات على الجوال؛ الخادم يبقى على جهاز المطوّر أو الشركة.

## لماذا لم يُنجز بعد
أدوات Android SDK وNDK غير متوفرة في بيئة البناء، ولا يوجد محاكي أندرويد لاختباره.

## ما يلزم
- Android SDK وNDK وJDK 17، ومحاكي أو جهاز للاختبار
- وصول آمن من الجوال إلى الخادم (شبكة محلية أو VPN مع TLS — البند 11)
- قرار: Tauri 2 للجوال (إعادة استخدام واجهة الويب) أو تطبيق أصلي بـ Kotlin

## خطة التنفيذ
1. التوصية: Tauri 2 للجوال لإعادة استخدام واجهة الويب الحالية بدل كتابة واجهة ثانية.
2. نطاق أول: تسجيل الدخول، ولوحة القيادة، والمهام، والموافقات (من شخص آخر فقط)، دون تشغيل كود.
3. تخزين الرمز في Android Keystore وليس في نص صريح.
4. العمل دون اتصال: عرض آخر حالة مخزّنة مع وسم واضح بقدمها؛ لا موافقة دون اتصال بالخادم.
5. اختبار شامل على المحاكي: دخول، عرض مهمة، موافقة من شخص ثانٍ، ورفض الموافقة الذاتية.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- A reproducible APK build command documented in docs/
- Emulator E2E passes: sign-in, approval by a second human, self-approval refused
- No token readable outside the Keystore; CSP as strict as the desktop shell

## أوامر التحقق
```bash
(cd apps/mobile && <documented build command>)
<documented emulator E2E command>
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- الموافقة من الجوال يجب أن تبقى مرتبطة ببصمة التغيير نفسه.
- فقدان الجهاز: يلزم إلغاء الرمز من الخادم.

## البرومبت الجاهز
[prompts/03-android-companion.md](../prompts/03-android-companion.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
