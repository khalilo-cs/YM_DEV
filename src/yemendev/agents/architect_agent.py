"""Project architect agent (directive section 11): architecture, boundaries, dependencies and requirements.

Works only from the latest scan and the project's own manifests (``pyproject.toml``, ``package.json``); it never
executes project code. Everything it reports is derived from observed imports and declared metadata, and is labelled
as such - layering *intent* is not known, so it reports what the imports show, not what the authors meant.
"""

from __future__ import annotations

import json
import tomllib
from collections import defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

from pydantic import BaseModel, Field

from yemendev.twin.model import EdgeKind, ProjectSnapshot


class Component(BaseModel):
    name: str
    language: str
    modules: int
    is_test: bool
    depends_on: list[str]
    used_by: list[str]
    external_imports: list[str]
    level: int  # 0 = imports no other component; n = one more than the highest level it imports


class ArchitectureReport(BaseModel):
    components: list[Component]
    component_edges: list[dict[str, Any]]
    component_cycles: list[list[str]]
    boundary_violations: list[dict[str, str]]
    entry_points: list[dict[str, str]]
    requirements: dict[str, Any]
    limitations: list[str] = Field(default_factory=lambda: [
        "derived from observed imports and declared metadata; intended layering is not known",
        "dynamic imports, plugins and runtime wiring are not visible to static analysis"])


def _component(module: str, language: str) -> str:
    if language == "python":
        return module.split(".", 1)[0]
    parts = PurePosixPath(module).parts
    return parts[0] if len(parts) > 1 else "(root)"


def _sccs(nodes: list[str], adj: dict[str, set[str]]) -> list[list[str]]:
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on: set[str] = set()
    out: list[list[str]] = []
    counter = [0]

    def visit(v: str) -> None:
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w in sorted(adj.get(v, ())):
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            if len(comp) > 1:
                out.append(sorted(comp))

    for n in nodes:
        if n not in index:
            visit(n)
    return out


def _manifests(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    py: dict[str, Any] = {}
    js: dict[str, Any] = {}
    f = root / "pyproject.toml"
    if f.is_file() and not f.is_symlink() and f.stat().st_size < 1_000_000:
        try:
            py = tomllib.loads(f.read_text("utf-8"))
        except (OSError, ValueError):
            py = {}
    f = root / "package.json"
    if f.is_file() and not f.is_symlink() and f.stat().st_size < 1_000_000:
        try:
            data = json.loads(f.read_text("utf-8"))
            js = data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            js = {}
    return py, js


def analyse(snap: ProjectSnapshot, root: Path, memory: list[dict[str, Any]]) -> ArchitectureReport:
    mods = {m.name: m for m in snap.modules}
    comp_of = {m.name: _component(m.name, m.language) for m in snap.modules}
    members: dict[str, list[str]] = defaultdict(list)
    for name, c in comp_of.items():
        members[c].append(name)
    adj: dict[str, set[str]] = defaultdict(set)
    counts: dict[tuple[str, str], int] = defaultdict(int)
    externals: dict[str, set[str]] = defaultdict(set)
    violations: list[dict[str, str]] = []
    for e in snap.edges:
        if e.source not in comp_of:
            continue
        src = comp_of[e.source]
        if e.kind is EdgeKind.EXTERNAL_IMPORT:
            externals[src].add(e.target.split(".", 1)[0] if mods[e.source].language == "python" else e.target)
            continue
        if e.kind is not EdgeKind.INTERNAL_IMPORT or e.target not in comp_of:
            continue
        dst = comp_of[e.target]
        if not mods[e.source].is_test and mods[e.target].is_test:
            violations.append({"rule": "production-imports-test", "source": e.source, "target": e.target,
                               "detail": "non-test code imports test code"})
        if src != dst and not e.type_only:
            adj[src].add(dst)
            counts[(src, dst)] += 1
    names = sorted(members)
    cycles = _sccs(names, adj)
    for cyc in cycles:
        violations.append({"rule": "component-cycle", "source": " -> ".join(cyc), "target": cyc[0],
                           "detail": "components import each other; they cannot be changed or released separately"})
    level: dict[str, int] = {}

    def lvl(c: str, seen: frozenset[str]) -> int:
        if c in level:
            return level[c]
        if c in seen:
            return 0
        v = max((lvl(d, seen | {c}) + 1 for d in adj.get(c, ())), default=0)
        level[c] = v
        return v

    used_by: dict[str, set[str]] = defaultdict(set)
    for s, ds in adj.items():
        for d in ds:
            used_by[d].add(s)
    components = [Component(
        name=c, language=mods[members[c][0]].language, modules=len(members[c]),
        is_test=all(mods[m].is_test for m in members[c]), depends_on=sorted(adj.get(c, ())),
        used_by=sorted(used_by.get(c, ())), external_imports=sorted(externals.get(c, ()))[:50],
        level=lvl(c, frozenset())) for c in names]

    py, js = _manifests(root)
    entry: list[dict[str, str]] = []
    project = py.get("project", {}) if isinstance(py.get("project"), dict) else {}
    for name, target in (project.get("scripts") or {}).items():
        entry.append({"kind": "python console script", "name": str(name), "target": str(target)})
    for m in snap.modules:
        if m.name.endswith("__main__"):
            entry.append({"kind": "python __main__", "name": m.name, "target": m.path})
    if isinstance(js.get("main"), str):
        entry.append({"kind": "npm main", "name": "main", "target": js["main"]})
    bins = js.get("bin")
    bin_items = bins.items() if isinstance(bins, dict) else ([("bin", bins)] if isinstance(bins, str) else [])
    for name, target in bin_items:
        entry.append({"kind": "npm bin", "name": str(name), "target": str(target)})
    for name in ("start", "test", "build"):
        cmd = (js.get("scripts") or {}).get(name) if isinstance(js.get("scripts"), dict) else None
        if isinstance(cmd, str):
            entry.append({"kind": f"npm script {name}", "name": name, "target": cmd[:200]})

    deps: dict[str, int] = defaultdict(int)
    for dep in snap.declared_dependencies:
        deps[f"{dep.ecosystem}:{dep.group}"] += 1
    requirements = {
        "languages": snap.languages, "test_framework": snap.test_framework,
        "python_requires": project.get("requires-python"),
        "node_engines": js.get("engines") if isinstance(js.get("engines"), dict) else None,
        "declared_dependencies": dict(deps),
        "recorded": [{"category": r["category"], "subject": r["subject"], "key": r["key"], "value": r["value"],
                      "status": r["status"]} for r in memory],
    }
    return ArchitectureReport(
        components=components,
        component_edges=[{"source": s, "target": d, "imports": n} for (s, d), n in sorted(counts.items())],
        component_cycles=cycles, boundary_violations=violations[:200], entry_points=entry[:100],
        requirements=requirements)
