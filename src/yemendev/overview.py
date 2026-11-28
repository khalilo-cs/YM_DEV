"""Cross-project views for the dashboard, security centre and AI control centre (stage 26).

Each function only *reads* what the platform already records, filtered to what the caller may see. Nothing here is
estimated: an empty list means nothing of that kind was recorded.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from yemendev.core.contracts import YemenDevError
from yemendev.governance.actors import Actor
from yemendev.governance.policy import POLICY, Action

if TYPE_CHECKING:
    from yemendev.platform import Platform

BAD_TASK = ("failed", "rolled_back")
BAD_SCHEDULE = ("failed", "denied", "dropped", "attention")


def incidents(p: Platform, actor: Actor, limit: int = 20) -> list[dict[str, Any]]:
    """Things that went wrong recently: failed or rolled-back tasks, schedule runs that failed or need attention,
    backups whose verification failed (admins only see backups)."""
    from yemendev.orion.workflow import RepairWorkflow

    out: list[dict[str, Any]] = []
    for t in RepairWorkflow(p).visible_tasks(actor):
        if t.status.value in BAD_TASK:
            out.append({"kind": "task", "at": t.updated_at, "status": t.status.value, "subject": t.id,
                        "project_id": t.project_id, "detail": f"task ended {t.status.value}"
                        + (f" at step {t.current_step}" if t.current_step else "")})
    for s in p.schedules.visible(actor):
        if s.last_status in BAD_SCHEDULE and s.last_run_at:
            out.append({"kind": "schedule", "at": s.last_run_at, "status": s.last_status, "subject": s.id,
                        "project_id": s.project_id, "detail": f"{s.kind.value}: {s.last_detail or ''}"[:300]})
    for b in p.list_backups(actor):
        if b["verified_ok"] is False:
            out.append({"kind": "backup", "at": b["verified_at"], "status": "verification_failed", "subject": b["id"],
                        "project_id": None, "detail": "backup verification failed"})
    return sorted(out, key=lambda x: x["at"] or "", reverse=True)[:limit]


def current_risks(p: Platform, actor: Actor, limit: int = 10) -> dict[str, Any]:
    """Highest risk scores across the projects the caller can read (each from that project's latest scan)."""
    scores: list[dict[str, Any]] = []
    not_assessed: list[str] = []
    from yemendev.risk.engine import assess

    for proj in p.visible_projects(actor):
        try:
            p.latest_scan(proj.id)
            # the engine itself (read-only): a dashboard refresh must not append evidence records
            rep = assess(p, proj.id)
        except YemenDevError:
            not_assessed.append(proj.name)  # never scanned
            continue
        for s in rep.risk_scores:
            scores.append({"project_id": proj.id, "project": proj.name, **s.model_dump()})
        for d in rep.dependency_risks:
            if d.severity != "low":  # analysis emits low | medium
                scores.append({"project_id": proj.id, "project": proj.name, "subject": d.subject,
                               "kind": "dependency", "score": None, "explanation": d.reason})
    scores.sort(key=lambda x: (x["score"] is None, -(x["score"] or 0)))
    return {"risks": scores[:limit], "not_assessed": not_assessed,
            "note": "scores are relative indicators from static structure and recorded history, not probabilities"}


def recent_diagnoses(p: Platform, actor: Actor, limit: int = 10) -> list[dict[str, Any]]:
    """Latest diagnoses with their hypotheses, confidence and uncertainty (hypotheses are never proven)."""
    from yemendev.orion.workflow import RepairWorkflow

    wf = RepairWorkflow(p)
    tasks = {t.id: t for t in wf.visible_tasks(actor)}
    out = []
    with p.db.read() as conn:
        rows = conn.execute("SELECT task_id, output_json, finished_at FROM task_steps WHERE name = 'diagnose' AND"
                            " status = 'done' ORDER BY finished_at DESC LIMIT 200").fetchall()
    for r in rows:
        if r["task_id"] not in tasks or not r["output_json"]:
            continue
        d = json.loads(r["output_json"])
        out.append({"task_id": r["task_id"], "project_id": tasks[r["task_id"]].project_id, "at": r["finished_at"],
                    "summary": d.get("summary"), "runs_compared": d.get("runs_compared"),
                    "reproducible_problem": d.get("reproducible_problem"),
                    "flaky": sum(1 for f in d.get("failures", []) if f.get("reproducibility") == "flaky"),
                    "hypotheses": [{k: h.get(k) for k in ("category", "statement", "confidence", "status")}
                                   for h in d.get("hypotheses", [])],
                    "limitations": d.get("limitations", [])})
        if len(out) >= limit:
            break
    return out


def model_usage(p: Platform, actor: Actor) -> dict[str, Any]:
    """Model calls recorded in repair proposals: count, failures, latency and tokens (what the model reported)."""
    p.guard.require(actor, Action.READ, "models")
    calls, failures, latency, tokens = 0, 0, 0.0, {"prompt_tokens": 0, "completion_tokens": 0}
    models: set[str] = set()
    with p.db.read() as conn:
        rows = conn.execute("SELECT target, body_json FROM evidence_records WHERE action = 'repair.propose'"
                            " ORDER BY created_at DESC LIMIT 5000").fetchall()
    for r in rows:
        if not p.guard.can_read(actor, r["target"]):
            continue
        details = json.loads(r["body_json"]).get("details", {})
        failures += sum(1 for n in details.get("notes", []) if n.startswith("model proposal failed"))
        for plan in details.get("plans", []):
            u = plan.get("model_usage") or {}
            if not u:
                continue
            calls += 1
            latency += float(u.get("latency_seconds") or 0)
            models.add(f"{u.get('adapter')}:{u.get('model')}")
            for k in tokens:
                tokens[k] += int(u.get(k) or 0)
    return {"calls": calls, "failed_calls": failures, "models": sorted(models),
            "mean_latency_seconds": round(latency / calls, 3) if calls else None, "tokens": tokens,
            "note": "from repair proposals recorded as evidence; tokens are what the model server reported"}


def policy_table() -> list[dict[str, Any]]:
    return [{"action": a.value, "min_role": r.min_role.value, "sensitivity": r.sensitivity.value,
             "agents_allowed": r.agents_allowed} for a, r in sorted(POLICY.items(), key=lambda kv: kv[0].value)]
