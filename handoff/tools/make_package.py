"""Build the handoff package: one zip with everything that is ready, plus what is not, prompts and plans.

    python handoff/tools/make_package.py [--out handoff/package] [--allow-dirty]

* The source tree is taken from the **commit** (`git archive HEAD`), never from uncommitted files, so the
  package matches an exact commit, recorded in the package README.
* Added on top of the source: the built web UI (`apps/web/dist`, so the UI works without Node.js) and the Linux
  desktop package (`.deb`) when they exist on this machine.
* Deterministic: entries sorted, timestamps set to the commit time. `MANIFEST.sha256` inside the zip lists every
  file's SHA-256; `<zip>.sha256` next to it is checkable with `sha256sum -c`.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VERSION = "0.1.0"
TOP = f"YEMENDEV_AI_v{VERSION}"

# (destination folder in the package, files from the commit)
COPIES: list[tuple[str, list[str]]] = [
    ("04_PLANS", ["handoff/PLAN_AR.md", "docs/ROADMAP.md", "docs/IMPLEMENTATION_ROADMAP.md",
                  "docs/proposal/YEMENDEV_AI_Project_Proposal.pdf", "docs/proposal/YEMENDEV_AI_Brief.pdf"]),
    ("06_STATUS_AND_GUIDES", ["docs/GUIDE_AR.md", "docs/YEMENDEV_AI_Guide_AR.pdf", "docs/SESSION_REPORT.md",
                              "docs/FEATURE_STATUS.md", "docs/AUDIT_REPORT.md", "docs/LITERATURE_REVIEW.md",
                              "README.md"]),
]


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True).stdout.strip()


def readme(commit: str, when: str, deb: str | None, web: bool) -> str:
    deb_line = (f"| `05_PREBUILT/desktop/{deb}` | حزمة تطبيق سطح المكتب للينكس (amd64). تحتاج المنصة مثبّتة: "
                "`yemendev` في PATH أو `YEMENDEV_BIN` |" if deb else
                "| `05_PREBUILT/` | (لم تُضمَّن حزمة سطح المكتب: لم تكن مبنية على جهاز التحزيم) |")
    web_line = ("واجهة الويب مبنية مسبقًا داخل `01_READY_source/apps/web/dist`، فلا يلزم Node.js لتشغيلها."
                if web else "واجهة الويب غير مبنية في هذه الحزمة: `cd apps/web && npm ci && npm run build`.")
    return f"""# YEMENDEV AI {VERSION} — الحزمة الكاملة

**مصدر الحزمة:** الالتزام `{commit}` (تاريخه {when}) من المستودع khalilo-cs/YM_DEV، الفرع `ccr-5b7e38f8-g2boke`.
الكود مأخوذ من الالتزام نفسه (`git archive`)، لا من ملفات غير محفوظة.

## المحتويات

| المجلد | المحتوى |
|---|---|
| `01_READY_source/` | **كل ما هو جاهز**: الكود الكامل (المنصة، وواجهة الويب، وتطبيق سطح المكتب، والاختبارات، والمقاييس، والسكربتات، والتوثيق كاملًا) |
| `02_NOT_READY/` | ملف لكل بند لم يُنجز بعد: ما هو، ولماذا، وما يلزم، والخطة، ومعايير القبول. الفهرس: `00-INDEX_AR.md` |
| `03_PROMPTS/` | برومبت جاهز لكل بند لإعطائه لوكيل برمجي، وبرومبت رئيسي للاستمرار (`00-master-continuation.md`) |
| `04_PLANS/` | خطة الاستكمال حتى 1.0، وخارطة الطريق، والمراحل المنجزة، والمقترح والملخص (PDF) |
{deb_line}
| `06_STATUS_AND_GUIDES/` | الدليل العربي (Markdown وPDF)، وتقرير الجلسة، وحالة كل ميزة، وتقرير التدقيق، ومراجعة الأبحاث |
| `MANIFEST.sha256` | بصمة SHA-256 لكل ملف في الحزمة: `sha256sum -c MANIFEST.sha256` |

{web_line}
الروابط داخل الملفات المنسوخة في `02`–`06` تشير إلى مسارات المستودع؛ النسخ الكاملة المترابطة داخل `01_READY_source/`.

## التشغيل السريع (لينكس أو ماك، Python 3.11+)

```bash
cd 01_READY_source
scripts/install.sh --actor alice --token-file ~/.alice.token --with-lsp   # بيئة، واعتماديات، وبيانات، ورمز مدير
export YEMENDEV_DATA_DIR=$PWD/.yemendev YEMENDEV_TOKEN=$(cat ~/.alice.token)
.venv/bin/yemendev serve        # الواجهة: http://127.0.0.1:8765/app
.venv/bin/python -m pytest -o addopts="" -q -p no:cacheprovider -rs   # التحقق: كل الاختبارات تمر
```

التفاصيل الكاملة في `06_STATUS_AND_GUIDES/GUIDE_AR.md`. لم يُنشر هذا كإصدار رسمي؛ الترخيص لم يُحدَّد بعد
(لا يوجد ملف LICENSE).
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=REPO / "handoff" / "package")
    ap.add_argument("--allow-dirty", action="store_true", help="package although the working tree has changes "
                    "(the source still comes from the commit)")
    a = ap.parse_args(argv)
    if git("status", "--porcelain") and not a.allow_dirty:
        print("the working tree has uncommitted changes: commit first (the package is built from the commit)",
              file=sys.stderr)
        return 2
    commit = git("rev-parse", "HEAD")
    stamp = int(git("show", "-s", "--format=%ct", "HEAD"))
    when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(stamp))
    dt = time.gmtime(max(stamp, 315532800))[:6]  # zip timestamps start in 1980

    tar_bytes = subprocess.run(["git", "-C", str(REPO), "archive", "--format=tar", "HEAD"], check=True,
                               capture_output=True).stdout
    files: dict[str, tuple[bytes, int]] = {}
    committed: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                f = tar.extractfile(m)
                assert f is not None
                data = f.read()
                committed[m.name] = data
                files[f"01_READY_source/{m.name}"] = (data, 0o755 if m.mode & 0o111 else 0o644)

    web = REPO / "apps" / "web" / "dist"
    has_web = (web / "index.html").is_file()
    if has_web:
        for p in sorted(web.rglob("*")):
            if p.is_file() and not p.is_symlink():
                files[f"01_READY_source/apps/web/dist/{p.relative_to(web).as_posix()}"] = (p.read_bytes(), 0o644)

    debs = sorted((REPO / "apps/desktop/src-tauri/target/release/bundle/deb").glob("*.deb"))
    deb_name = None
    if debs:
        deb_name = debs[-1].name.replace(" ", "_")
        files[f"05_PREBUILT/desktop/{deb_name}"] = (debs[-1].read_bytes(), 0o644)

    for rel, data in committed.items():
        if rel.startswith("handoff/remaining/"):
            files[f"02_NOT_READY/{Path(rel).name}"] = (data, 0o644)
        elif rel.startswith("handoff/prompts/"):
            files[f"03_PROMPTS/{Path(rel).name}"] = (data, 0o644)
    if "handoff/README_AR.md" in committed:
        files["02_NOT_READY/00-INDEX_AR.md"] = (committed["handoff/README_AR.md"], 0o644)
    for folder, rels in COPIES:
        for rel in rels:
            if rel not in committed:
                print(f"missing from the commit: {rel}", file=sys.stderr)
                return 2
            files[f"{folder}/{Path(rel).name}"] = (committed[rel], 0o644)
    files["README_AR.md"] = (readme(commit[:12], when, deb_name, has_web).encode(), 0o644)
    manifest = "".join(f"{hashlib.sha256(d).hexdigest()}  {name}\n" for name, (d, _) in sorted(files.items()))
    files["MANIFEST.sha256"] = (manifest.encode(), 0o644)

    a.out.mkdir(parents=True, exist_ok=True)
    for old in a.out.glob(f"YEMENDEV_AI_v{VERSION}_*.zip*"):
        old.unlink()
    target = a.out / f"YEMENDEV_AI_v{VERSION}_{commit[:7]}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, (data, mode) in sorted(files.items()):
            info = zipfile.ZipInfo(f"{TOP}/{name}", date_time=dt)
            info.external_attr = (0o100000 | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    with zipfile.ZipFile(target) as z:  # read back: every entry intact and matching the manifest
        if z.testzip() is not None:
            print("zip verification failed", file=sys.stderr)
            return 1
        listed = dict(line.split("  ", 1)[::-1] for line in manifest.splitlines())
        for name, digest in listed.items():
            if hashlib.sha256(z.read(f"{TOP}/{name}")).hexdigest() != digest:
                print(f"manifest mismatch: {name}", file=sys.stderr)
                return 1
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    (a.out / f"{target.name}.sha256").write_text(f"{digest}  {target.name}\n")
    shown = target.relative_to(REPO) if target.is_relative_to(REPO) else target
    print(f"{shown}: {target.stat().st_size:,} bytes, {len(files)} files, sha256 {digest}")
    print(f"source commit {commit}; web UI {'included' if has_web else 'not built'}; "
          f"desktop package {deb_name or 'not found'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
