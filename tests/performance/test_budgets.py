"""Resource tests (directive section 14): time and memory of the operations people wait for.

Budgets are deliberately generous (several times what this machine measures) so they catch regressions of an
order of magnitude, not noise. Every test prints what it measured; docs/PERFORMANCE.md records one run.
"""

import resource
import statistics
import sys
import time

import pytest
from end_to_end.conftest import ALICE
from fastapi.testclient import TestClient
from helpers import make_passing_project, write

from yemendev.api.app import create_app
from yemendev.core.config import SandboxSettings
from yemendev.governance.actors import Role
from yemendev.memory.model import MemoryCategory, MemoryWrite
from yemendev.sandbox.docker_backend import docker_availability
from yemendev.sandbox.suites import run_tests
from yemendev.sandbox.testrunner import RunStatus
from yemendev.sandbox.workspace import Workspace
from yemendev.twin.scanner import ProjectScanner


def rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def report(name: str, **values: object) -> None:
    print(f"\nPERF {name}: " + ", ".join(f"{k}={v}" for k, v in values.items()), file=sys.stderr)


def large_project(root, packages=20, modules=50, js=200):
    """1,000 Python modules importing each other in chains, plus 200 ES modules."""
    for p in range(packages):
        write(root, f"pkg{p}/__init__.py", "")
        for m in range(modules):
            first = "import os\n" if p == 0 else f"from pkg{p - 1} import m0\n"
            prev = f"from pkg{p} import m{m - 1}\n" if m else first
            write(root, f"pkg{p}/m{m}.py", prev + f"\n\ndef f{m}(x):\n    return x + {m}\n")
    for j in range(js):
        dep = f'import {{ v{j - 1} }} from "./f{j - 1}.js";\n' if j else ""
        write(root, f"web/f{j}.js", dep + f"export const v{j} = {j};\n")
    write(root, "package.json", '{"name": "big", "type": "module"}\n')
    return root


def test_scanning_a_1200_module_project(tmp_path):
    root = large_project(tmp_path / "big")
    before = rss_mb()
    t = time.perf_counter()
    snap = ProjectScanner().scan(root)
    took = time.perf_counter() - t
    report("scan", modules=len(snap.modules), edges=len(snap.edges), seconds=round(took, 2),
           peak_rss_growth_mb=round(rss_mb() - before, 1))
    assert len(snap.modules) >= 1200 and took < 30


def test_api_latency(platform, tmp_path):
    platform.register_project(ALICE, "p", str(make_passing_project(tmp_path / "p")))
    _, tok = platform.tokens.issue("alice", Role.ADMIN)
    c = TestClient(create_app(platform))
    h = {"Authorization": f"Bearer {tok}"}
    for path, budget_ms in (("/api/v1/health", 200), ("/api/v1/projects", 300), ("/api/v1/system/status", 2000)):
        c.get(path, headers=h)  # warm-up
        samples = []
        for _ in range(30):
            t = time.perf_counter()
            assert c.get(path, headers=h).status_code == 200
            samples.append((time.perf_counter() - t) * 1000)
        p95 = statistics.quantiles(samples, n=20)[18]
        report("api", path=path, p50_ms=round(statistics.median(samples), 1), p95_ms=round(p95, 1))
        assert p95 < budget_ms, (path, p95)


def test_audit_chain_and_memory_at_volume(platform):
    t = time.perf_counter()
    for i in range(2000):
        platform.audit.record(actor="human:alice", action="perf.write", target=f"t{i}", outcome="ok")
    write_s = time.perf_counter() - t
    t = time.perf_counter()
    v = platform.audit.verify()
    verify_s = time.perf_counter() - t
    pid = "prj_perf"
    with platform.db.transaction() as conn:
        conn.execute("INSERT INTO projects(id, name, root_path, created_at, created_by) VALUES (?,?,?,?,?)",
                     (pid, "perf", "/nonexistent", "2026-01-01T00:00:00+00:00", "human:alice"))
    t = time.perf_counter()
    for i in range(3000):
        platform.memory.write(MemoryWrite(project_id=pid, category=MemoryCategory.OBSERVATION, subject=f"s{i % 300}",
                                          key=f"k{i}", value=i, verified=False, source="human:alice"))
    mem_write_s = time.perf_counter() - t
    t = time.perf_counter()
    rows = platform.memory.query(pid, limit=1000)
    query_s = time.perf_counter() - t
    report("storage", audit_writes_per_s=round(2000 / write_s), audit_verify_s=round(verify_s, 2),
           memory_writes_per_s=round(3000 / mem_write_s), memory_query_1000_s=round(query_s, 3))
    assert v.valid and len(rows) == 1000
    assert write_s < 60 and verify_s < 20 and mem_write_s < 90 and query_s < 5


@pytest.mark.parametrize("backend", ["process", pytest.param("docker", marks=pytest.mark.skipif(
    not docker_availability(SandboxSettings(), use_cache=False).available, reason="docker sandbox unavailable"))])
def test_sandbox_overhead_for_a_small_suite(tmp_path, backend):
    root = make_passing_project(tmp_path / "p")
    s = SandboxSettings(backend=backend, timeout_seconds=120)
    t = time.perf_counter()
    with Workspace(root, s) as ws:
        r = run_tests(ws)
    took = time.perf_counter() - t
    report("sandbox", backend=backend, seconds=round(took, 2), test_seconds=r.execution.duration_seconds)
    assert r.status is RunStatus.ALL_PASSED and took < (30 if backend == "process" else 60)
