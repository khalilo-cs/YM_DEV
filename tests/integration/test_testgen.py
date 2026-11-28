"""Stage 28: test generation where justified - import smoke tests for modules no test reaches."""

import pytest
from end_to_end.conftest import ALICE
from helpers import make_js_renamed_export_project, make_passing_project, write

from yemendev.cli.main import main
from yemendev.core.contracts import PermissionDeniedError
from yemendev.governance.actors import Actor, ActorKind, Role


def project(tmp_path):
    root = make_passing_project(tmp_path / "p")              # pkg.m is tested
    write(root, "pkg/report.py", "from pkg.m import f\n\n\ndef total():\n    return f() + 1\n")  # untested, imports
    write(root, "pkg/broken.py", "from pkg.m import does_not_exist\n")                         # untested, broken
    write(root, "src/lib2/__init__.py", "")
    write(root, "src/lib2/core.py", "VALUE = 2\n")                                              # src layout
    return root


def test_untested_modules_get_validated_import_tests_and_broken_ones_become_findings(platform, tmp_path):
    root = project(tmp_path)
    pid = platform.register_project(ALICE, "p", str(root)).id
    platform.scan_project(ALICE, pid)
    before = {f.relative_to(root) for f in root.rglob("*") if f.is_file()}
    rep = platform.propose_tests(ALICE, pid)
    assert set(rep["untested_modules"]) >= {"pkg.report", "pkg.broken", "lib2.core"}
    assert "pkg.m" not in rep["untested_modules"]  # reached by tests/test_m.py
    proposed = {t["module"]: t for t in rep["proposed"]}
    assert {"pkg.report", "lib2.core"} <= set(proposed)
    assert "importlib.import_module('lib2.core')" in proposed["lib2.core"]["content"]
    assert "'src'" in proposed["lib2.core"]["content"]  # the src layout is put on sys.path
    [fail] = [f for f in rep["import_failures"] if f["module"] == "pkg.broken"]
    assert "does_not_exist" in fail["error"]
    assert "pkg.broken" not in proposed  # a failing generated test is a finding, never a proposal
    assert {f.relative_to(root) for f in root.rglob("*") if f.is_file()} == before  # project untouched
    ev = [e for e in platform.evidence.list(limit=500) if e.action == "tests.generated"]
    assert ev and "pkg.broken" in str(ev[0].body.details["import_failures"])
    with pytest.raises(PermissionDeniedError):
        platform.propose_tests(Actor(id="vic", kind=ActorKind.HUMAN, role=Role.VIEWER), pid)


def test_javascript_modules_get_node_test_smoke_tests(platform, tmp_path):
    root = make_js_renamed_export_project(tmp_path / "js")
    write(root, "src/service.js", (root / "src/service.js").read_text().replace(
        "import { add, scale }", "import { addNumbers as add, scale }"))
    write(root, "src/extra.js", "export const answer = 42;\n")
    pid = platform.register_project(ALICE, "js", str(root)).id
    platform.scan_project(ALICE, pid)
    rep = platform.propose_tests(ALICE, pid)
    assert [t["module"] for t in rep["proposed"]] == ["src/extra.js"]
    assert rep["proposed"][0]["path"].endswith(".test.mjs") and "await import('../src/extra.js')" in \
        rep["proposed"][0]["content"]


def test_cli_writes_proposals_only_outside_the_project(platform, tmp_path, capsys):
    root = project(tmp_path)
    pid = platform.register_project(ALICE, "p", str(root)).id
    platform.scan_project(ALICE, pid)
    _, tok = platform.tokens.issue("alice", Role.ADMIN)
    base = ["--data-dir", str(platform.settings.data_dir), "--token", tok, "project", "gen-tests", pid]
    assert main([*base, "--out", str(root / "tests")]) == 2  # never into the project
    review = tmp_path / "review"
    assert main([*base, "--out", str(review)]) == 0
    written = sorted(p.relative_to(review).as_posix() for p in review.rglob("*.py"))
    assert "tests/test_ydv_import_pkg_report.py" in written and not any("broken" in w for w in written)
    assert "for review" in capsys.readouterr().out
