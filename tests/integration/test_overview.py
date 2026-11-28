"""Stage 26: dashboard / security / AI-control views read only what the platform recorded, per caller."""

import json

import pytest
from end_to_end.conftest import ALICE, BOB
from end_to_end.test_mvp_workflow import human_fix, pending_approval
from fastapi.testclient import TestClient
from helpers import make_renamed_api_project
from integration.test_mosaic import stub_factory  # noqa: F401 - fixture

from yemendev.api.app import create_app
from yemendev.core.config import ModelSettings, SandboxSettings, Settings
from yemendev.governance.actors import Actor, ActorKind, Role
from yemendev.orion.workflow import RepairWorkflow
from yemendev.overview import current_risks, incidents, model_usage, policy_table, recent_diagnoses
from yemendev.platform import Platform

OUTSIDER = Actor(id="olga", kind=ActorKind.HUMAN, role=Role.OPERATOR)


@pytest.fixture
def failed(platform, tmp_path):
    """A real failure: the project file changed between approval and execution."""
    wf = RepairWorkflow(platform)
    root = make_renamed_api_project(tmp_path / "p")
    pid = platform.register_project(ALICE, "calc", str(root)).id
    t = wf.create(ALICE, pid, human_plan=human_fix(root))
    wf.advance(ALICE, t.id)
    platform.approvals.decide(pending_approval(platform, t.id).id, BOB, approve=True)
    (root / "calc/api.py").write_text((root / "calc/api.py").read_text() + "\n# edited by someone else\n")
    status = wf.advance(ALICE, t.id).task.status.value
    return platform, pid, t.id, status


def test_incidents_are_real_and_per_caller(failed):
    p, pid, tid, status = failed
    assert status == "failed"
    [i] = incidents(p, ALICE)
    assert i["kind"] == "task" and i["subject"] == tid and i["status"] == "failed" and i["project_id"] == pid
    assert incidents(p, OUTSIDER) == []  # not a member: sees nothing of this project


def test_risks_cover_scanned_projects_and_name_the_rest(failed, tmp_path):
    p, pid, *_ = failed
    other = p.register_project(ALICE, "never-scanned", str(make_renamed_api_project(tmp_path / "q"))).id
    r = current_risks(p, ALICE)
    assert r["not_assessed"] == ["never-scanned"] and other
    assert r["risks"] and all(x["project_id"] == pid for x in r["risks"])
    assert "not probabilities" in r["note"]
    assert current_risks(p, OUTSIDER)["risks"] == []
    before = len(p.evidence.list(limit=10_000))
    current_risks(p, ALICE)
    assert len(p.evidence.list(limit=10_000)) == before  # a view never writes evidence


def test_recent_diagnoses_show_confidence_and_that_hypotheses_are_unverified(failed):
    p, pid, tid, _ = failed
    [d] = recent_diagnoses(p, ALICE)
    assert d["task_id"] == tid and d["reproducible_problem"] is True and d["runs_compared"] == 2
    [h] = d["hypotheses"]
    assert h["category"] == "api_mismatch" and 0 < h["confidence"] < 1 and h["status"] == "unverified"
    assert recent_diagnoses(p, OUTSIDER) == []


def test_model_usage_is_measured_not_estimated(stub_factory, tmp_path):  # noqa: F811
    root = make_renamed_api_project(tmp_path / "p")
    fixed = (root / "calc/api.py").read_text().replace("add_numbers", "add")
    s = stub_factory(json.dumps({"rationale": "renamed", "files": [{"path": "calc/api.py", "new_content": fixed}]}))
    p = Platform(Settings(data_dir=tmp_path / "data", sandbox=SandboxSettings(timeout_seconds=60),
                          model=ModelSettings(base_url=s.url, model="stub")))
    assert model_usage(p, ALICE)["calls"] == 0 and model_usage(p, ALICE)["mean_latency_seconds"] is None
    wf = RepairWorkflow(p)
    t = wf.create(ALICE, p.register_project(ALICE, "c", str(root)).id)
    wf.advance(ALICE, t.id)
    u = model_usage(p, ALICE)
    assert u["calls"] == 1 and u["models"] == ["openai_compatible:stub"]
    assert u["tokens"] == {"prompt_tokens": 10, "completion_tokens": 5}  # exactly what the server reported
    assert u["mean_latency_seconds"] is not None and u["mean_latency_seconds"] >= 0


def test_policy_and_denied_audit_events_through_the_api(failed):
    p, *_ = failed
    _, admin = p.tokens.issue("alice", Role.ADMIN)
    _, viewer = p.tokens.issue("vic", Role.VIEWER)
    c = TestClient(create_app(p), raise_server_exceptions=False)
    H = lambda t: {"Authorization": f"Bearer {t}"}  # noqa: E731
    pol = {r["action"]: r for r in c.get("/api/v1/policy", headers=H(viewer)).json()}
    assert pol == {r["action"]: r for r in policy_table()}
    assert pol["project.apply_patch"]["sensitivity"] == "sensitive" and not pol["approval.decide"]["agents_allowed"]
    assert c.post("/api/v1/projects", json={"name": "x", "path": "/tmp"}, headers=H(viewer)).status_code == 403
    denied = c.get("/api/v1/audit?outcome=denied&newest_first=true&limit=5", headers=H(admin)).json()
    assert denied and all(e["outcome"] == "denied" for e in denied) and denied[0]["actor"] == "human:vic"
    assert c.get("/api/v1/audit?outcome=x;drop", headers=H(admin)).status_code == 422
    for path in ("/api/v1/incidents", "/api/v1/risks", "/api/v1/diagnostics/recent", "/api/v1/models/usage"):
        assert c.get(path).status_code == 401
        assert c.get(path, headers=H(admin)).status_code == 200, path
