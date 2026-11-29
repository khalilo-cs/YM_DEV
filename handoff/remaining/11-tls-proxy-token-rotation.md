# 11 — الوصول عبر الشبكة بأمان: TLS ووكيل عكسي وتدوير الرموز

> Network access: TLS, reverse proxy and token rotation · **النوع:** قابل للتنفيذ الآن (لا ينقصه شيء) · **الحجم التقريبي:** صغير (أيام) · **يعتمد على:** —

## ما هو
تشغيل الخادم خلف وكيل عكسي مع TLS بشكل موثّق ومختبَر، وتمييز عنوان العميل الحقيقي لتحديد المعدل، وتدوير الرموز.

## لماذا لم يُنجز بعد
الخادم يستمع على 127.0.0.1 دون TLS (ملاحظة التدقيق A-14)، وخلف وكيل عكسي يرى كل العملاء بعنوان واحد، ولا يوجد تدوير للرموز.

## ما يلزم
- لا شيء خارجي

## خطة التنفيذ
1. دليل نشر خلف Caddy أو nginx مع TLS.
2. الثقة بترويسة X-Forwarded-For فقط من وكلاء مُعدّين صراحة، لتحديد المعدل لكل عميل حقيقي.
3. أمر `token rotate`: رمز جديد، والقديم يُلغى بعد مهلة قصيرة.
4. خيار TLS مباشر في `serve` لمن لا يريد وكيلًا.

## معايير القبول
تُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:

- Spoofed X-Forwarded-For from an untrusted peer is ignored (test)
- Rotation issues a new token and the old one stops working after the grace period (test)
- TLS serve works with a test certificate (test); DEPLOYMENT.md updated

## أوامر التحقق
```bash
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
.venv/bin/ruff check src tests scripts benchmarks handoff
.venv/bin/mypy src
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs
```

## المخاطر والملاحظات
- الثقة بالترويسة من أي مصدر تسمح بانتحال العناوين؛ لذلك قائمة وكلاء موثوقة فقط.

## البرومبت الجاهز
[prompts/11-tls-proxy-token-rotation.md](../prompts/11-tls-proxy-token-rotation.md) — انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.
