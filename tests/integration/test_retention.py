"""Data retention (stage 25): prune what is safe to prune, never the record of what happened."""

import os
import time
from datetime import timedelta
from pathlib import Path

import pytest
from end_to_end.conftest import ALICE, BOB
from end_to_end.test_mvp_workflow import human_fix, pending_approval
from helpers import make_renamed_api_project

from yemendev.core.contracts import PermissionDeniedError, iso, utcnow
from yemendev.governance.actors import Role
from yemendev.orion.queue import QueueOptions
from yemendev.orion.workflow import RepairWorkflow

OLD = time.time() - 3 * 86400


def aged(path: Path, when: float = OLD) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / "f").write_bytes(b"x" * 100)
    os.utime(path, (when, when))
    return path


@pytest.fixture
def env(platform, tmp_path):
    platform.tokens.issue("alice", Role.ADMIN)
    wf = RepairWorkflow(platform)
    root = make_renamed_api_project(tmp_path / "proj")
    pid = platform.register_project(ALICE, "calc", str(root)).id
    done = wf.create(ALICE, pid, human_plan=human_fix(root))          # a finished repair with a checkpoint
    wf.advance(ALICE, done.id)
    platform.approvals.decide(pending_approval(platform, done.id).id, BOB, approve=True)
    assert wf.advance(ALICE, done.id).task.status.value == "succeeded"
    running = wf.create(ALICE, pid)                                     # a run that is in progress right now
    wf.enqueue(ALICE, running.id, QueueOptions())
    claim = wf.queue.claim("w-test")
    return platform, pid, done.id, claim.run_id


def test_dry_run_lists_safe_items_and_changes_nothing(env):
    p, pid, done_id, live_run = env
    st = p.settings
    residue = aged(st.data_dir / "runs" / "run_dead")
    live = aged(st.data_dir / "runs" / live_run)            # owned by a running queue entry
    fresh = aged(st.data_dir / "runs" / "run_fresh", time.time())  # may belong to a run that is starting
    stray = aged(st.workspaces_dir / "ydv-ws-old")
    audit_before = len(p.audit.list(limit=10_000))
    rep = p.prune(ALICE)
    paths = {i["path"] for i in rep["items"]}
    assert str(residue) in paths and str(stray) in paths
    assert str(live) not in paths and str(fresh) not in paths
    assert rep["applied"] is False and residue.exists() and stray.exists()
    assert len(p.audit.list(limit=10_000)) == audit_before  # a dry run is not an action


def test_apply_removes_only_listed_items_and_never_the_record(env):
    p, pid, done_id, live_run = env
    st = p.settings
    residue = aged(st.data_dir / "runs" / "run_dead")
    live = aged(st.data_dir / "runs" / live_run)
    with p.db.read() as conn:
        counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]  # noqa: S608 - fixed names
                  for t in ("audit_events", "evidence_records", "tasks", "memory_records")}
    rep = p.prune(ALICE, apply=True)
    assert rep["applied"] and not residue.exists() and live.exists() and rep["freed_bytes"] >= 100
    [e] = [e for e in p.audit.list(limit=10_000) if e.action == "maintenance.prune"]
    assert "run_residue:run_dead" in e.details["removed"]
    with p.db.read() as conn:
        for t, n in counts.items():
            assert conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] >= n  # noqa: S608 - nothing deleted
    assert p.verify_integrity()["valid"] and (st.keys_dir).is_dir()


def test_backups_keep_newest_and_the_newest_verified(env):
    p, *_ = env
    a = p.create_backup(ALICE)
    p.verify_backup(ALICE, a["id"])        # the only verified one: must survive even though it is oldest
    b = p.create_backup(ALICE)
    c = p.create_backup(ALICE)
    with p.db.transaction() as conn:       # 42, 41 and 40 days old
        for days, x in ((42, a), (41, b), (40, c)):
            conn.execute("UPDATE backups SET created_at = ? WHERE id = ?",
                         (iso(utcnow() - timedelta(days=days)), x["id"]))
    rep = p.prune(ALICE, keep_backups=1, apply=True)
    removed = {Path(i["path"]).name for i in rep["items"] if i["kind"] == "backup_archive"}
    assert removed == {Path(b["path"]).name}
    rows = {x["id"]: x for x in p.list_backups(ALICE)}
    assert rows[a["id"]]["file_present"] and rows[c["id"]]["file_present"]
    assert not rows[b["id"]]["file_present"]  # history row kept, archive gone
    assert p.prune(ALICE, keep_backups=1, older_than_days=60)["items"] == []  # younger than the age limit


def test_checkpoints_only_on_request_and_only_for_ended_tasks(env):
    p, pid, done_id, _ = env
    ckpt = p.settings.checkpoints_dir / f"ckpt_{done_id}"
    assert ckpt.is_dir()
    with p.db.transaction() as conn:
        conn.execute("UPDATE tasks SET updated_at = ? WHERE id = ?", (iso(utcnow() - timedelta(days=90)), done_id))
    assert not [i for i in p.prune(ALICE)["items"] if i["kind"] == "checkpoint"]
    unfinished = aged(p.settings.checkpoints_dir / "ckpt_tsk_unfinished")
    rep = p.prune(ALICE, checkpoints=True, apply=True)
    assert [Path(i["path"]).name for i in rep["items"] if i["kind"] == "checkpoint"] == [f"ckpt_{done_id}"]
    assert not ckpt.exists() and unfinished.exists()


def test_only_admins_prune(env):
    p, *_ = env
    with pytest.raises(PermissionDeniedError):
        p.prune(BOB)


def test_cli_prune(env, capsys):
    from yemendev.cli.main import main

    p, *_ = env
    aged(p.settings.data_dir / "runs" / "run_dead")
    _, tok = p.tokens.issue("alice", Role.ADMIN)
    args = ["--data-dir", str(p.settings.data_dir), "--token", tok, "maintenance", "prune"]
    assert main(args) == 0
    out = capsys.readouterr().out
    assert "would remove  run_residue" in out and "dry run" in out
    assert main([*args, "--apply"]) == 0
    assert "removed  run_residue" in capsys.readouterr().out
    assert not (p.settings.data_dir / "runs" / "run_dead").exists()
