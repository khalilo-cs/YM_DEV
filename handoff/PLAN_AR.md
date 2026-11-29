# خطة استكمال YEMENDEV AI حتى الإصدار 1.0

> تكمّل هذه الخطة [خارطة الطريق](../docs/ROADMAP.md) و[المراحل المنجزة](../docs/IMPLEMENTATION_ROADMAP.md) (0–30).
> تفاصيل كل بند في [remaining/](remaining/)، والبرومبت الجاهز له في [prompts/](prompts/). الجدول الزمني وسيناريوهات
> التكلفة والفريق للسنة الأولى في [المقترح](../docs/proposal/YEMENDEV_AI_Project_Proposal.pdf) (الأقسام 9–11).
> الأحجام تقديرية لتوجيه التخطيط، وليست التزامًا بمدة.

## المطلوب منك الآن (لا يستطيع أي وكيل فعله نيابةً عنك)

| القرار أو المورد | يفتح البنود |
|---|---|
| اختيار الترخيص: Apache-2.0 أو AGPL-3.0 أو تجاري/مزدوج | [16](remaining/16-license-decision.md) ثم [17](remaining/17-release-1-0.md) |
| خادم نموذج ذكاء اصطناعي (محلي أو مستضاف بموافقتك على إرسال الكود) | [01](remaining/01-real-model-evaluation.md) ثم [02](remaining/02-third-party-comparison.md) |
| جهاز فيه Android SDK، واختيار Tauri للجوال أو Kotlin | [03](remaining/03-android-companion.md) |
| خوادم بناء لويندوز وماك، وشهادات التوقيع | [04](remaining/04-desktop-windows-macos.md) |
| مفتاح `HAWK_API_KEY` | [13](remaining/13-hawkscan-dast.md) |
| جهاز يدعم gVisor أو KVM | [12](remaining/12-vm-level-sandbox.md) |
| جهة تدقيق أمني مستقلة | [14](remaining/14-external-security-audit.md) |
| مراجعان ومحامي براءات وقواعد بيانات بحثية | [15](remaining/15-systematic-literature-review.md) |
| إذن صريح بنشر إصدار | [17](remaining/17-release-1-0.md) |

## المراحل

### المرحلة أ — يمكن البدء فورًا (لا ينقصها شيء)
بالترتيب المقترح (الأول صغير ويفتح الطريق لتطبيق الجوال):

1. [11 — TLS ووكيل عكسي وتدوير الرموز](remaining/11-tls-proxy-token-rotation.md) — صغير
2. [05 — خادم لغة لـ JS/TS](remaining/05-js-ts-language-server.md) — متوسط
3. [06 — مشغّلات vitest وjest وmocha](remaining/06-js-test-runners.md) — متوسط
4. [07 — مهارات و«ماذا لو» لـ JS/TS](remaining/07-js-ts-skills-and-whatif.md) — متوسط (بعد 06)
5. [18 — استكمال الواجهة](remaining/18-ui-completeness.md) — متوسط
6. [21 — لغات أخرى](remaining/21-more-languages.md) — متوسط

### المرحلة ب — بعد توفير الموارد (بالتوازي مع أ)
- [01 — تقييم بنموذج حقيقي](remaining/01-real-model-evaluation.md) ← ثم [02 — المقارنة مع أدوات أخرى](remaining/02-third-party-comparison.md)
- [03 — تطبيق أندرويد](remaining/03-android-companion.md) (بعد 11)
- [04 — سطح المكتب لويندوز وماك](remaining/04-desktop-windows-macos.md)
- [12 — عزل gVisor/Firecracker](remaining/12-vm-level-sandbox.md)
- [13 — فحص HawkScan](remaining/13-hawkscan-dast.md)

### المرحلة ج — بحث وقياس
- [08 — أنواع مهارات إضافية](remaining/08-more-skill-kinds.md)
- [19 — التحقق من مقياس دَين الاستمرارية](remaining/19-continuity-debt-validation.md)
- [20 — تقييم طويل المدى على مشاريع حقيقية](remaining/20-real-project-long-horizon.md)
- [15 — مراجعة منهجية للأبحاث والبراءات](remaining/15-systematic-literature-review.md)

### المرحلة د — قبل الإصدار 1.0
1. [16 — الترخيص](remaining/16-license-decision.md)
2. [14 — تدقيق أمني خارجي](remaining/14-external-security-audit.md)
3. [17 — الإصدار 1.0](remaining/17-release-1-0.md) — بإذنك فقط

### مؤجَّل عن قصد (القرار المعماري 21)
- [09 — بحث دلالي](remaining/09-semantic-memory-search.md): فقط إن توفر نموذج embeddings وتفوّق فعليًا على البحث الحالي في قياس.
- [10 — PostgreSQL](remaining/10-postgresql-multi-host.md): فقط عند الحاجة لعدة أجهزة أو كتّاب كثيرين متزامنين.

## الاعتماديات بين البنود

```mermaid
graph LR
  I11["11 TLS وتدوير الرموز"] --> I03["03 تطبيق أندرويد"]
  I06["06 مشغّلات JS"] --> I07["07 مهارات JS/TS"]
  I01["01 نموذج حقيقي"] --> I02["02 مقارنة بأدوات أخرى"]
  I16["16 الترخيص"] --> I17["17 الإصدار 1.0"]
  I14["14 تدقيق خارجي"] --> I17
  I01 -. يُفضَّل قبل .-> I17
```

## تعريف «مُنجز» لأي بند
- اختبارات آلية تمر، وفحص طفرات لكل حماية مهمة، واختبار انحدار لكل خلل يُكتشف.
- `docs/FEATURE_STATUS.md` و`CHANGELOG.md` و`docs/IMPLEMENTATION_ROADMAP.md` محدَّثة، وقرار معماري جديد عند الحاجة.
- تحديث `handoff/tools/items.py` (حذف البند أو تعديله) ثم `python handoff/tools/generate.py`.
- تقرير بالعربية بالأرقام الفعلية، دون أي رقم مُقدَّر بدل تشغيل حقيقي.
