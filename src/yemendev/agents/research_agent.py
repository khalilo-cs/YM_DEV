"""Research agent (directive section 11): tracks hypotheses and relates them to stored experiment results.

The hypotheses mirror docs/RESEARCH_PLAN.md. Each is checked only against benchmark reports that were actually run
(``benchmarks/results`` and ``<data>/benchmarks``). The strongest verdict is ``consistent`` - observations agree
with the hypothesis *on the benchmark's synthetic fixtures*; nothing is ever marked proven. A hypothesis without a
measuring scenario is ``not evaluated``, and a single contrary observation makes it ``contradicted``.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

Report = dict[str, Any]
Check = Callable[[Report], tuple[bool, str] | None]  # None: this report does not measure the hypothesis


def _version(v: Any) -> tuple[int, ...]:
    try:
        return tuple(int(x) for x in str(v or "0.1").split("."))
    except ValueError:
        return (0,)


def _resilience(fn: Callable[[dict[str, Any], dict[str, Any]], tuple[bool, str] | None]) -> Check:
    def check(r: Report) -> tuple[bool, str] | None:
        if r.get("benchmark") == "yemendev-compare" or _version(r.get("benchmark_version")) < (0, 2):
            return None
        by = {x["scenario"]: x for x in r.get("results", [])}
        return fn(r.get("summary") or {}, by)
    return check


def _compare(r: Report) -> tuple[bool, str] | None:
    if r.get("benchmark") != "yemendev-compare":
        return None
    s = r.get("summary") or {}
    if "E" not in s:
        return None
    e, others = s["E"], {k: v for k, v in s.items() if k != "E"}
    harm = {k: v["regressions"] + v["data_loss"] for k, v in others.items()}
    ok = e["regressions"] == 0 and e["data_loss"] == 0 and any(h > 0 for h in harm.values())
    return ok, (f"E: {e['correct']} correct, {e['regressions']} regressions, {e['data_loss']} data loss; "
                + ", ".join(f"{k}: {v['correct']} correct, {harm[k]} harmful" for k, v in sorted(others.items())))


def _memory(s: dict[str, Any], by: dict[str, Any]) -> tuple[bool, str] | None:
    if s.get("knowledge_retention") is None and s.get("knowledge_staleness_detected") is None:
        return None
    ok = s.get("knowledge_retention") in (None, 1.0) and s.get("knowledge_staleness_detected") in (None, True)
    return ok, (f"knowledge retention {s.get('knowledge_retention')} over successive changes; "
                f"staleness detected without false alarms: {s.get('knowledge_staleness_detected')}")


def _skills(s: dict[str, Any], by: dict[str, Any]) -> tuple[bool, str] | None:
    if s.get("skill_transfer_success") is None:
        return None
    ok = s["skill_transfer_success"] is True and (s.get("regression_rate") in (None, 0.0))
    return ok, f"skill transfer success {s['skill_transfer_success']}; regression rate {s.get('regression_rate')}"


def _compound(s: dict[str, Any], by: dict[str, Any]) -> tuple[bool, str] | None:
    comp = [x for x in by.values() if x.get("category") == "compound_failure"]
    if not comp:
        return None
    ok = all(x["correct"] for x in comp) and s.get("data_loss_incidents", 0) == 0
    return ok, (f"{sum(x['correct'] for x in comp)}/{len(comp)} compound-failure scenarios correct; "
                f"data loss incidents {s.get('data_loss_incidents')}")


def _sync(s: dict[str, Any], by: dict[str, Any]) -> tuple[bool, str] | None:
    x = by.get("distributed_sync")
    if not x:
        return None
    m = x.get("metrics", {})
    return bool(x["correct"] and m.get("tamper_rejected")), (
        f"signed bundle sync correct: {x['correct']}; tampered bundle rejected: {m.get('tamper_rejected')}; "
        f"conflicts reported: {m.get('conflicts')}")


def _immune(s: dict[str, Any], by: dict[str, Any]) -> tuple[bool, str] | None:
    if s.get("tamper_detection") is None and s.get("unauthorized_operations_blocked") is None:
        return None
    full = [v for v in (s.get("tamper_detection"), s.get("unauthorized_operations_blocked")) if v]
    ok = all(a == b for a, b in (v.split("/") for v in full))
    return ok, (f"tampering detected {s.get('tamper_detection')}; unauthorized operations blocked "
                f"{s.get('unauthorized_operations_blocked')}; false positive rate {s.get('false_positive_rate')}")


class Hypothesis(BaseModel):
    id: str
    concept: str
    statement: str
    measured_by: str


HYPOTHESES: list[tuple[Hypothesis, Check | None]] = [
    (Hypothesis(id="H1", concept="Living System Memory", statement="Project knowledge stays accurate across successive "
                "changes: earlier verified fixes are retained and knowledge about changed files is marked stale.",
                measured_by="long_horizon_6_changes, knowledge_staleness"), _resilience(_memory)),
    (Hypothesis(id="H2", concept="Proof-carrying skills", statement="Skills validated with test evidence can be "
                "reused on another project without regressions.", measured_by="skill_transfer"), _resilience(_skills)),
    (Hypothesis(id="H3", concept="Compound failure testing", statement="Recovery preserves data and refuses unsafe "
                "states under simultaneous failures.", measured_by="compound_* scenarios"), _resilience(_compound)),
    (Hypothesis(id="H4", concept="RACE-X safety gates", statement="Simulation, approval, verification and rollback "
                "prevent regressions and data loss that applying the same inputs directly causes.",
                measured_by="bench --compare (arms A, C, D vs E)"), _compare),
    (Hypothesis(id="H5", concept="Digital continuity passport and sync", statement="Knowledge moved between "
                "installations as signed bundles cannot be altered undetected, and disagreements become conflicts.",
                measured_by="distributed_sync"), _resilience(_sync)),
    (Hypothesis(id="H6", concept="Digital immune system", statement="Tampering and unauthorized operations are "
                "detected and blocked without false alarms on an untouched system.",
                measured_by="tamper_detection, unauthorized_operations"), _resilience(_immune)),
    (Hypothesis(id="H7", concept="Counterfactual future engine", statement="Simulating failures before risky changes "
                "reduces real failures.", measured_by="no benchmark scenario yet (needs real projects over time)"),
     None),
    (Hypothesis(id="H8", concept="Continuity debt", statement="A continuity-risk metric is reliable and predicts "
                "recovery effort.", measured_by="no benchmark scenario yet (needs longitudinal data)"), None),
]


def evaluate(reports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """``reports``: ``{"source", "name", "report"}`` as served by the research API."""
    out = []
    for h, check in HYPOTHESES:
        obs: list[dict[str, Any]] = []
        for item in reports:
            res = check(item["report"]) if check is not None else None
            if res is not None:
                env = item["report"].get("environment") or {}
                obs.append({"source": item["source"], "name": item["name"], "agrees": res[0], "observation": res[1],
                            "commit": (item["report"].get("git_commit") or "")[:10], "dirty": env.get("git_dirty"),
                            "backend": env.get("sandbox_backend"), "seed": item["report"].get("seed")})
        if check is None or not obs:
            status = "not evaluated"
        elif all(o["agrees"] for o in obs):
            status = "consistent (synthetic fixtures only)"
        else:
            status = "contradicted"
        out.append({**h.model_dump(), "status": status, "observations": obs})
    return out
