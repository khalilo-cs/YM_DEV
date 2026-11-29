"""The handoff folder stays consistent: generated files match items.py, every item is planned and every path it
names exists, prompts carry the rules, and the package is a verifiable zip of the commit."""

import hashlib
import importlib.util
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
TOOLS = REPO / "handoff" / "tools"


def load(name):
    sys.path.insert(0, str(TOOLS))
    try:
        spec = importlib.util.spec_from_file_location(f"handoff_{name}", TOOLS / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod  # dataclasses resolve their module through sys.modules
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(TOOLS))


def test_generated_documents_are_up_to_date():
    assert load("generate").main(["--check"]) == 0, "run: python handoff/tools/generate.py"


def test_every_item_is_planned_and_every_named_path_exists():
    items = load("items").ITEMS
    plan = (REPO / "handoff" / "PLAN_AR.md").read_text(encoding="utf-8")
    ids = [i.id for i in items]
    assert len(set(ids)) == len(ids)
    for it in items:
        assert f"remaining/{it.id}-{it.slug}.md" in plan, f"item {it.id} is missing from PLAN_AR.md"
        assert all(d in ids for d in it.depends)
        for c in it.context_en:
            assert (REPO / c.split(" ")[0]).exists(), f"item {it.id} names a missing path: {c}"


def test_prompts_carry_the_rules_and_ask_for_an_arabic_report():
    gen = load("generate")
    for it in load("items").ITEMS:
        text = gen.prompt_text(it)
        assert "Never fabricate results" in text and "Report to the owner in Arabic" in text
        assert f"handoff/remaining/{it.id}-{it.slug}.md" in text and "Acceptance criteria" in text
    assert "handoff/PLAN_AR.md" in gen.master_prompt()


def _check_zip(path: Path) -> zipfile.ZipFile:
    z = zipfile.ZipFile(path)
    top = z.namelist()[0].split("/")[0]
    manifest = z.read(f"{top}/MANIFEST.sha256").decode()
    for line in manifest.splitlines():
        digest, name = line.split("  ", 1)
        assert hashlib.sha256(z.read(f"{top}/{name}")).hexdigest() == digest, name
    return z


def test_committed_package_matches_its_checksum_and_manifest():
    zips = sorted((REPO / "handoff" / "package").glob("*.zip"))
    if not zips:
        pytest.skip("no package built")
    [z] = zips  # older packages are replaced, never accumulated
    expected = (z.parent / f"{z.name}.sha256").read_text().split()[0]
    assert hashlib.sha256(z.read_bytes()).hexdigest() == expected
    names = _check_zip(z).namelist()
    for folder in ("01_READY_source/", "02_NOT_READY/", "03_PROMPTS/", "04_PLANS/", "06_STATUS_AND_GUIDES/"):
        assert any(f"/{folder}" in n for n in names), folder


def test_package_builder_takes_the_source_from_the_commit(tmp_path):
    (REPO / "handoff" / "uncommitted-probe.tmp").write_text("not committed")
    try:
        assert load("make_package").main(["--out", str(tmp_path), "--allow-dirty"]) == 0
    finally:
        (REPO / "handoff" / "uncommitted-probe.tmp").unlink()
    [z] = tmp_path.glob("*.zip")
    names = _check_zip(z).namelist()
    assert not any("uncommitted-probe" in n for n in names)
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    readme = zipfile.ZipFile(z).read(names[0].split("/")[0] + "/README_AR.md").decode()
    assert head[:12] in readme
