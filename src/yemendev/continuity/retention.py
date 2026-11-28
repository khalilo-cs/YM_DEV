"""Data retention (directive section 9): what the platform keeps, and what an admin may prune.

Never pruned - they are the platform's memory and proof: the database (audit chain, evidence, tasks, approvals,
memory, skills, schedules, backup history rows) and the signing/audit keys.

Prunable, by ``yemendev maintenance prune`` (a dry run unless ``--apply``):

* **residue of interrupted runs** - ``<data>/runs/<run_id>`` and ``<workspaces>/runs/<run_id>`` left behind by a worker
  that died, once no queue entry is running with that id and the directory is older than an hour; stray
  ``ydv-ws-*`` workspaces older than a day (a workspace lives only as long as one test run);
* **old backup archives** - all but the newest ``keep_backups``, never the newest *verified* one, and only when older
  than ``older_than_days``; the history row stays (it then shows the file as missing);
* **old checkpoints** (only with ``checkpoints=True``) - of tasks that ended more than ``older_than_days`` ago;
  a checkpoint of a task that has not ended is never touched (it may be needed for a rollback).

Every applied prune is audited with what was removed.
"""

from __future__ import annotations

import shutil
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, Field

from yemendev.core.contracts import parse_iso, utcnow

if TYPE_CHECKING:
    from yemendev.platform import Platform

RUN_GRACE_SECONDS = 3600
WORKSPACE_GRACE_SECONDS = 86400
TERMINAL = ("succeeded", "failed", "no_action", "rolled_back", "cancelled")


class PruneItem(BaseModel):
    kind: str
    path: str
    bytes: int
    reason: str


class PruneReport(BaseModel):
    applied: bool
    items: list[PruneItem]
    freed_bytes: int
    policy: dict[str, Any]
    never_pruned: list[str] = Field(default_factory=lambda: [
        "database (audit chain, evidence, tasks, approvals, memory, skills, schedules, backup history)",
        "signing and audit keys", "checkpoints of tasks that have not ended", "the newest verified backup"])


def _size(path: Path) -> int:
    if path.is_file():
        return path.stat().st_size
    total = 0
    for f in path.rglob("*"):
        try:
            if f.is_file() and not f.is_symlink():
                total += f.stat().st_size
        except OSError:
            continue
    return total


def _age(path: Path) -> float:
    try:
        return time.time() - path.stat().st_mtime
    except OSError:
        return 0.0


def plan(p: Platform, older_than_days: int, keep_backups: int, checkpoints: bool) -> list[PruneItem]:
    items: list[PruneItem] = []
    st = p.settings
    with p.db.read() as conn:
        running = {r[0] for r in conn.execute("SELECT run_id FROM task_queue WHERE state = 'running'") if r[0]}
        backups = [dict(r) for r in conn.execute("SELECT * FROM backups ORDER BY created_at DESC, rowid DESC")]
        tasks = {r["id"]: (r["status"], r["updated_at"])
                 for r in conn.execute("SELECT id, status, updated_at FROM tasks")}

    for base in (st.data_dir / "runs", st.workspaces_dir / "runs"):
        for d in sorted(base.iterdir()) if base.is_dir() else []:
            if d.name not in running and _age(d) > RUN_GRACE_SECONDS:
                items.append(PruneItem(kind="run_residue", path=str(d), bytes=_size(d),
                                       reason="left behind by an interrupted run; no running queue entry owns it"))
    ws = st.workspaces_dir
    for d in sorted(ws.glob("ydv-ws-*")) if ws.is_dir() else []:
        if _age(d) > WORKSPACE_GRACE_SECONDS:
            items.append(PruneItem(kind="stale_workspace", path=str(d), bytes=_size(d),
                                   reason="temporary test workspace older than a day (normally removed after one run)"))

    cutoff = utcnow().timestamp() - older_than_days * 86400
    newest_verified = next((b["id"] for b in backups if b["verified_ok"]), None)
    for i, b in enumerate(backups):
        path = Path(b["path"])
        if i < keep_backups or b["id"] == newest_verified or not path.is_file():
            continue
        if parse_iso(b["created_at"]).timestamp() < cutoff:
            items.append(PruneItem(kind="backup_archive", path=str(path), bytes=path.stat().st_size,
                                   reason=f"older than {older_than_days} days and beyond the newest {keep_backups}"))

    if checkpoints and st.checkpoints_dir.is_dir():
        for d in sorted(st.checkpoints_dir.glob("ckpt_*")):
            status, updated = tasks.get(d.name.removeprefix("ckpt_"), (None, None))
            if status in TERMINAL and updated and parse_iso(updated).timestamp() < cutoff:
                items.append(PruneItem(kind="checkpoint", path=str(d), bytes=_size(d),
                                       reason=f"task ended ({status}) more than {older_than_days} days ago"))
    return items


def apply(items: list[PruneItem]) -> int:
    freed = 0
    for it in items:
        path = Path(it.path)
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path, ignore_errors=True)
        elif path.exists() or path.is_symlink():
            path.unlink(missing_ok=True)
        if not path.exists():
            freed += it.bytes
    return freed
