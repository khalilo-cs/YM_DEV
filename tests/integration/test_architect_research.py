"""Stage 27: the project architect and research agents (directive section 11)."""

import json

import pytest
from end_to_end.conftest import ALICE
from helpers import make_js_renamed_export_project, write

from yemendev.agents.research_agent import HYPOTHESES, evaluate
from yemendev.core.contracts import PermissionDeniedError
from yemendev.governance.actors import Actor, ActorKind, Role
from yemendev.governance.policy import Action
from yemendev.memory.model import MemoryCategory, MemoryWrite

OUTSIDER = Actor(id="olga", kind=ActorKind.HUMAN, role=Role.OPERATOR)


def py_project(root):
    write(root, "pyproject.toml", '[project]\nname="shop"\nrequires-python=">=3.11"\ndependencies=["requests"]\n'
                                  '[project.scripts]\nshop = "shop.cli:main"\n')
    write(root, "shop/__init__.py", "")
    write(root, "shop/cli.py", "from shop import orders\nimport requests\n\n\ndef main():\n    return orders\n")
    write(root, "shop/orders.py", "from billing import invoice\n")
    write(root, "billing/__init__.py", "")
    write(root, "billing/invoice.py", "from shop import orders\nfrom tests import fixtures\n")  # cycle + test import
    write(root, "tests/__init__.py", "")
    write(root, "tests/fixtures.py", "DATA = 1\n")
    write(root, "tests/test_orders.py", "from shop import orders\n\n\ndef test_x():\n    assert orders\n")
    return root


def test_architecture_components_levels_violations_and_requirements(platform, tmp_path):
    root = py_project(tmp_path / "shop")
    pid = platform.register_project(ALICE, "shop", str(root)).id
    platform.scan_project(ALICE, pid)
    platform.memory.write(MemoryWrite(project_id=pid, category=MemoryCategory.REQUIREMENT, subject="api",
                                      key="latency", value="p95 < 200 ms", verified=False, source="human:alice"))
    a = platform.architecture(ALICE, pid)
    comps = {c["name"]: c for c in a["components"]}
    assert set(comps) == {"shop", "billing", "tests"}
    assert comps["shop"]["depends_on"] == ["billing"] and comps["billing"]["depends_on"] == ["shop", "tests"]
    assert comps["tests"]["is_test"] and "requests" in comps["shop"]["external_imports"]
    # shop -> billing -> tests -> shop: importing test code from production closes a loop through `tests`
    assert a["component_cycles"] == [["billing", "shop", "tests"]]
    rules = {(v["rule"], v["source"]) for v in a["boundary_violations"]}
    assert ("production-imports-test", "billing.invoice") in rules
    assert ("component-cycle", "billing -> shop -> tests") in rules
    assert {"kind": "python console script", "name": "shop", "target": "shop.cli:main"} in a["entry_points"]
    req = a["requirements"]
    assert req["python_requires"] == ">=3.11" and req["test_framework"] == "pytest"
    assert req["declared_dependencies"] == {"pypi:main": 1}
    assert [r["value"] for r in req["recorded"]] == ["p95 < 200 ms"]
    runs = [r for r in platform.agents.runs(agent="architect")]
    assert runs and runs[0].status == "succeeded"  # recorded like every agent operation
    with pytest.raises(PermissionDeniedError):
        platform.architecture(OUTSIDER, pid)


def test_architecture_of_a_javascript_project(platform, tmp_path):
    root = make_js_renamed_export_project(tmp_path / "js")
    data = json.loads((root / "package.json").read_text())
    data.update({"main": "src/service.js", "engines": {"node": ">=22.18"}})
    write(root, "package.json", json.dumps(data))
    pid = platform.register_project(ALICE, "js", str(root)).id
    platform.scan_project(ALICE, pid)
    a = platform.architecture(ALICE, pid)
    comps = {c["name"]: c for c in a["components"]}
    assert set(comps) == {"src", "test"} and comps["test"]["depends_on"] == ["src"] and comps["src"]["level"] == 0
    assert comps["test"]["level"] == 1 and comps["src"]["language"] == "javascript"
    kinds = {e["kind"] for e in a["entry_points"]}
    assert {"npm main", "npm script test"} <= kinds and a["requirements"]["node_engines"] == {"node": ">=22.18"}


def _resilience(**summary):
    results = [{"scenario": "compound_crash_plus_human_edit", "category": "compound_failure", "correct": True},
               {"scenario": "distributed_sync", "category": "distributed_synchronization", "correct": True,
                "metrics": {"tamper_rejected": True, "conflicts": 1}}]
    return {"source": "local", "name": "r.json", "report": {
        "benchmark_version": "0.2", "seed": 7, "git_commit": "abc", "environment": {"sandbox_backend": "process"},
        "summary": {"knowledge_retention": 1.0, "knowledge_staleness_detected": True, "skill_transfer_success": True,
                    "regression_rate": 0.0, "data_loss_incidents": 0, "tamper_detection": "2/2",
                    "unauthorized_operations_blocked": "5/5", "false_positive_rate": 0.0, **summary},
        "results": results}}


def test_research_agent_verdicts_follow_the_evidence_only():
    ok = {h["id"]: h for h in evaluate([_resilience()])}
    assert ok["H1"]["status"] == ok["H3"]["status"] == "consistent (synthetic fixtures only)"
    assert ok["H4"]["status"] == "not evaluated"  # no comparison report: nothing claimed
    assert ok["H7"]["status"] == ok["H8"]["status"] == "not evaluated"
    bad = {h["id"]: h for h in evaluate([_resilience(), _resilience(data_loss_incidents=1, tamper_detection="1/2")])}
    assert bad["H3"]["status"] == bad["H6"]["status"] == "contradicted"  # one contrary run is enough
    old = _resilience()
    old["report"]["benchmark_version"] = "0.1"
    assert all(h["status"] == "not evaluated" for h in evaluate([old]))  # v0.1 reports do not measure these
    cmp = {"source": "published", "name": "c.json", "report": {"benchmark": "yemendev-compare", "summary": {
        "A": {"correct": "2/5", "regressions": 1, "data_loss": 1},
        "E": {"correct": "5/5", "regressions": 0, "data_loss": 0}}}}
    assert {h["id"]: h for h in evaluate([cmp])}["H4"]["status"] == "consistent (synthetic fixtures only)"
    assert len(HYPOTHESES) == 8 and all(not h["status"].startswith("proven") for h in evaluate([_resilience(), cmp]))


def test_research_hypotheses_against_the_published_runs(platform):
    hs = {h["id"]: h for h in platform.research_hypotheses(ALICE)}
    assert hs["H4"]["status"] == "consistent (synthetic fixtures only)"  # benchmarks/results/compare-stage20-*
    assert any(o["name"] == "run-stage20-docker.json" for o in hs["H3"]["observations"])
    assert hs["H7"]["status"] == "not evaluated"


def test_new_agents_read_only():
    from yemendev.agents.registry import AGENTS

    for name in ("architect", "research"):
        assert AGENTS[name].allowed_actions == frozenset({Action.READ})
