"""Generate the handoff documents from items.py.

    python handoff/tools/generate.py            # write handoff/remaining/*.md, handoff/prompts/*.md, README_AR.md
    python handoff/tools/generate.py --check    # exit 1 if any generated file is out of date (used by the tests)
    python handoff/tools/generate.py --item 05  # print the ready-to-use prompt for one item
    python handoff/tools/generate.py --item 00  # print the master continuation prompt
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from items import ITEMS, KINDS_AR, SIZES_AR, Item  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]          # handoff/
REPO_URL = "https://github.com/khalilo-cs/YM_DEV"
BRANCH = "ccr-5b7e38f8-g2boke"
VERIFY_ALL = [
    ".venv/bin/ruff check src tests scripts benchmarks handoff",
    ".venv/bin/mypy src",
    '.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs',
]

COMMON = f"""You are continuing YEMENDEV AI, an offline-first platform that protects and recovers software projects
(repository {REPO_URL}, branch {BRANCH}; version 0.1.0, pre-release).

Before changing anything, read: README.md, docs/FEATURE_STATUS.md, docs/IMPLEMENTATION_ROADMAP.md,
docs/AUDIT_REPORT.md, docs/THREAT_MODEL.md, docs/ARCHITECTURE_DECISIONS.md, docs/SESSION_REPORT.md,
handoff/PLAN_AR.md{{item_doc}}.
Set up: scripts/install.sh --actor <name> --token-file <file> --dev --with-lsp
Confirm the baseline before you start: {VERIFY_ALL[2]}
(expected: everything passes; Docker-dependent tests run only when a Docker daemon is available).

Rules (non-negotiable):
1. Never fabricate results, measurements or test outcomes. If something cannot run here, say so and mark it BLOCKED.
2. Every feature gets automated tests. Every bug you find gets a regression test and an entry in
   docs/AUDIT_REPORT.md.
3. Never weaken, skip or delete a failing test to get green; fix the cause.
4. Check every important defence with a mutation check: break it on purpose and confirm that a test fails.
5. Project code, model output, language-server output and anything downloaded are untrusted. Run untrusted code
   only in the sandbox (sandbox/workspace.py), validate all input, and keep every change to a real project behind
   the human approval flow (a different human approves; agents and models never approve).
6. Keep docs/FEATURE_STATUS.md honest (NOT STARTED / IMPLEMENTED / TESTED / VERIFIED / EXPERIMENTAL / BLOCKED);
   VERIFIED only with end-to-end evidence. Update CHANGELOG.md and docs/IMPLEMENTATION_ROADMAP.md; record
   significant decisions as a new ADR in docs/adr/ and list it in docs/ARCHITECTURE_DECISIONS.md.
7. No secrets in commits. Do not add a LICENSE file unless the owner has chosen a licence. Do not publish,
   release or deploy anything without the owner's explicit permission.
8. Work in small, verifiable steps; commit and push each verified step to the working branch.
9. Before finishing run: {"; ".join(VERIFY_ALL)};
   python scripts/ui_e2e.py if the web UI changed; python scripts/desktop_e2e.py if the desktop app changed.
10. Report to the owner in Arabic: what was done, what was tested with the actual numbers, what remains, and
    what is blocked and why. If a prerequisite below is missing, stop and ask for exactly that."""


def _bullets(xs: list[str]) -> str:
    return "\n".join(f"- {x}" for x in xs)


def _numbered(xs: list[str]) -> str:
    return "\n".join(f"{i}. {x}" for i, x in enumerate(xs, 1))


def remaining_name(it: Item) -> str:
    return f"{it.id}-{it.slug}.md"


def prompt_text(it: Item) -> str:
    deps = (f"\nDepends on: {', '.join('item ' + d for d in it.depends)} (see handoff/PLAN_AR.md)."
            if it.depends else "")
    return "\n\n".join([
        COMMON.replace("{item_doc}", f" and handoff/remaining/{remaining_name(it)}"),
        f"## Task {it.id}: {it.title_en}",
        f"Goal: {it.goal_en}{deps}",
        f"Current state: {it.state_en}",
        "Prerequisites (check first; if one is missing, stop and report exactly what is needed):\n"
        + _bullets(it.prereq_en),
        "Relevant code and documents:\n" + _bullets(it.context_en),
        "Steps:\n" + _numbered(it.steps_en),
        "Acceptance criteria (all must hold, with evidence):\n" + _bullets(it.acceptance_en),
        "Verification commands:\n" + _bullets(f"`{v}`" for v in [*it.verify, *VERIFY_ALL]),
    ]) + "\n"


def master_prompt() -> str:
    order = ", ".join(i.id for i in ITEMS if i.kind == "now")
    return "\n\n".join([
        COMMON.replace("{item_doc}", " and every file in handoff/remaining/"),
        "## Task: continue the project",
        "Pick the next item from handoff/PLAN_AR.md, in the plan's order, whose prerequisites are available here. "
        f"Items that need nothing external: {order}. Items that need a resource, a decision or an external party "
        "must not be started until the owner provides it; list what they need instead.",
        "For the chosen item follow its prompt in handoff/prompts/ exactly, then update handoff/tools/items.py "
        "(remove or reword the item when it is done) and regenerate: python handoff/tools/generate.py",
        "End with an Arabic report and the exact commands to resume.",
    ]) + "\n"


def remaining_doc(it: Item) -> str:
    dep = "، ".join(f"[{d}]({next(remaining_name(x) for x in ITEMS if x.id == d)})" for d in it.depends) or "—"
    parts = [
        f"# {it.id} — {it.title_ar}",
        f"> {it.title_en} · **النوع:** {KINDS_AR[it.kind]} · **الحجم التقريبي:** {SIZES_AR[it.size]} · "
        f"**يعتمد على:** {dep}",
        "## ما هو\n" + it.summary_ar,
        "## لماذا لم يُنجز بعد\n" + it.why_ar,
        "## ما يلزم\n" + _bullets(it.needs_ar),
        "## خطة التنفيذ\n" + _numbered(it.plan_ar),
        "## معايير القبول\nتُكتب بالإنجليزية لأنها تُتحقَّق كما هي في الكود والاختبارات:\n\n"
        + _bullets(it.acceptance_en),
        "## أوامر التحقق\n```bash\n" + "\n".join([*it.verify, *VERIFY_ALL]) + "\n```",
        "## المخاطر والملاحظات\n" + _bullets(it.risks_ar),
        f"## البرومبت الجاهز\n[prompts/{remaining_name(it)}](../prompts/{remaining_name(it)}) — "
        "انسخه إلى Claude Code أو أي وكيل برمجي داخل المستودع.",
    ]
    return "\n\n".join(parts) + "\n"


def prompt_doc(title_ar: str, body: str, note: str) -> str:
    return (f"# برومبت: {title_ar}\n\n> {note}\n>\n> البرومبت بالإنجليزية لأن الكود والتوثيق بالإنجليزية، "
            "ويطلب من الوكيل أن يقدّم تقاريره لك **بالعربية**. يمكن توليده من جديد بالأمر:\n"
            f"> `python handoff/tools/generate.py --item <رقم>`\n\n````text\n{body}````\n")


def readme() -> str:
    rows = "\n".join(
        f"| [{it.id}](remaining/{remaining_name(it)}) | {it.title_ar} | {KINDS_AR[it.kind]} | {SIZES_AR[it.size]} | "
        f"[برومبت](prompts/{remaining_name(it)}) |" for it in ITEMS)
    counts = {k: sum(1 for i in ITEMS if i.kind == k) for k in KINDS_AR}
    summary = "، ".join(f"{v} {KINDS_AR[k].split(' (')[0]}" for k, v in counts.items() if v)
    return f"""# حزمة التسليم — YEMENDEV AI 0.1.0

> هذا الملف مولَّد من `handoff/tools/items.py` بالأمر `python handoff/tools/generate.py`. لا تعدّله يدويًا.

## ما في هذا المجلد

| المسار | المحتوى |
|---|---|
| [`package/`](package/) | **الحزمة المضغوطة** (ملف zip واحد) فيها كل ما هو جاهز + هذه الملفات + الحزم المبنية مسبقًا، مع بصمة SHA-256 |
| [`PLAN_AR.md`](PLAN_AR.md) | الخطة: ترتيب البنود المتبقية في مراحل، والاعتماديات بينها، وما يحتاج قرارك |
| [`remaining/`](remaining/) | ملف لكل بند لم يُنجز: ما هو، ولماذا لم يُنجز، وما يلزم، وخطة التنفيذ، ومعايير القبول، والمخاطر |
| [`prompts/`](prompts/) | برومبت جاهز لكل بند لإعطائه لوكيل برمجي (مثل Claude Code)، وبرومبت رئيسي للاستمرار |
| [`tools/`](tools/) | مصدر البيانات (`items.py`)، ومولّد الملفات والبرومبتات (`generate.py`)، وباني الحزمة (`make_package.py`) |

## ما هو جاهز

كل ما في المستودع جاهز ومختبَر بالحالة الموضحة في [FEATURE_STATUS.md](../docs/FEATURE_STATUS.md)، وآخر نتائج
التحقق في [SESSION_REPORT.md](../docs/SESSION_REPORT.md): 559 اختبارًا ناجحًا، واختبار المتصفح 72/72، ونافذة
سطح المكتب 17/17، والمقياس 24/24 على واجهتي العزل. طريقة التشغيل في [GUIDE_AR.md](../docs/GUIDE_AR.md).

## ما لم يُنجز بعد ({len(ITEMS)} بندًا: {summary})

| # | البند | النوع | الحجم التقريبي | البرومبت |
|---|---|---|---|---|
{rows}

الأحجام تقديرية لتوجيه التخطيط فقط، وليست التزامًا بمدة.

## كيف تستخدم البرومبتات

1. افتح المستودع في Claude Code (أو أي وكيل برمجي) على الفرع `{BRANCH}`.
2. للاستمرار عمومًا: انسخ [البرومبت الرئيسي](prompts/00-master-continuation.md). لبند محدد: انسخ برومبته.
3. البنود من نوع «{KINDS_AR['resource'].split(' (')[0]}» أو «{KINDS_AR['decision'].split(' (')[0]}» أو
   «{KINDS_AR['external'].split(' (')[0]}»: وفّر المطلوب أولًا (مذكور في ملف البند)، وإلا سيتوقف الوكيل ويطلبه.
4. لتوليد برومبت بند واحد في الطرفية: `python handoff/tools/generate.py --item 05`
5. بعد إنجاز بند: يُحدَّث `items.py` ثم `python handoff/tools/generate.py` لتحديث كل الملفات.
"""


def outputs() -> dict[Path, str]:
    out: dict[Path, str] = {ROOT / "README_AR.md": readme()}
    out[ROOT / "prompts" / "00-master-continuation.md"] = prompt_doc(
        "الاستمرار في المشروع (برومبت رئيسي)", master_prompt(),
        "يختار الوكيل البند التالي من الخطة الذي تتوفر متطلباته، وينفّذه بالقواعد نفسها.")
    for it in ITEMS:
        out[ROOT / "remaining" / remaining_name(it)] = remaining_doc(it)
        out[ROOT / "prompts" / remaining_name(it)] = prompt_doc(it.title_ar, prompt_text(it), it.summary_ar)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--item")
    a = ap.parse_args(argv)
    if a.item:
        if a.item == "00":
            sys.stdout.write(master_prompt())
            return 0
        match = [it for it in ITEMS if it.id == a.item.zfill(2)]
        if not match:
            print(f"unknown item {a.item}; known: 00, {', '.join(i.id for i in ITEMS)}", file=sys.stderr)
            return 2
        sys.stdout.write(prompt_text(match[0]))
        return 0
    files = outputs()
    stale = [p for p, text in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    known = set(files)
    extra = [p for d in ("remaining", "prompts") for p in (ROOT / d).glob("*.md") if p not in known]
    if a.check:
        for p in [*stale, *extra]:
            print(f"out of date: {p.relative_to(ROOT.parent)}", file=sys.stderr)
        return 1 if stale or extra else 0
    for p in extra:
        p.unlink()
    for p, text in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    print(f"wrote {len(files)} files" + (f", removed {len(extra)}" if extra else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
