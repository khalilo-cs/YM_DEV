"""Stage 30: Language Server Protocol integration - a real language server (pylsp) on a sandboxed copy, and a
client that treats everything the server sends as untrusted."""

import importlib.util
import json
import subprocess
import time
from dataclasses import dataclass

import pytest
from end_to_end.conftest import ALICE
from fastapi.testclient import TestClient
from helpers import write

from yemendev.api.app import create_app
from yemendev.cli.main import main
from yemendev.core.config import SandboxSettings, Settings
from yemendev.core.contracts import ExecutionFailedError, PermissionDeniedError, UnavailableError
from yemendev.governance.actors import Actor, ActorKind, Role
from yemendev.platform import Platform
from yemendev.sandbox.docker_backend import docker_availability
from yemendev.sandbox.workspace import Workspace
from yemendev.twin.lsp import MAX_TEXT, PYLSP, ServerSpec, analyse, project_files


def _image_has_lsp() -> bool:
    s = SandboxSettings()
    if not docker_availability(s, use_cache=False).available:
        return False
    r = subprocess.run([s.docker_binary, "image", "inspect", "--format",
                        '{{index .Config.Labels "org.yemendev.lsp"}}', s.docker_image],
                       capture_output=True, text=True, timeout=30)
    return r.returncode == 0 and r.stdout.strip() not in ("", "<no value>")


HAS_PYLSP = importlib.util.find_spec("pylsp") is not None and importlib.util.find_spec("pyflakes") is not None
BACKENDS = [
    pytest.param("process", marks=pytest.mark.skipif(not HAS_PYLSP, reason="pylsp not installed (extra 'lsp')")),
    pytest.param("docker", marks=pytest.mark.skipif(not _image_has_lsp(),
                                                    reason="docker sandbox image without the language server")),
]


def project(root):
    write(root, "pkg/__init__.py", "")
    write(root, "pkg/a.py", "import os\nimport sys\n\n\ndef f(x):\n    unused = 1\n    return undefined_name + x\n")
    write(root, "pkg/broken.py", "def g(:\n")
    write(root, "pkg/clean.py", "X = 1\n")
    write(root, ".venv/pyvenv.cfg", "home = /usr\n")          # environments are never analysed
    write(root, ".venv/lib/site.py", "import nothing_here\n")
    return root


@pytest.mark.parametrize("backend", BACKENDS)
def test_real_language_server_reports_pyflakes_diagnostics_in_the_sandbox(tmp_path, backend):
    root = project(tmp_path / "p")
    with Workspace(root, SandboxSettings(backend=backend, timeout_seconds=120)) as ws:
        files = project_files(ws.root)
        assert files == ["pkg/__init__.py", "pkg/a.py", "pkg/broken.py", "pkg/clean.py"]
        rep = analyse(ws, files)
    assert rep.backend == backend and rep.server == "pylsp" and rep.server_version
    assert rep.network_isolated and rep.files_analysed == 4 and not rep.files_without_result
    got = {(d.path, d.line, d.column, d.severity, d.message) for d in rep.diagnostics}
    assert got == {
        ("pkg/a.py", 1, 1, "warning", "'os' imported but unused"),
        ("pkg/a.py", 2, 1, "warning", "'sys' imported but unused"),
        ("pkg/a.py", 6, 5, "warning", "local variable 'unused' is assigned to but never used"),
        ("pkg/a.py", 7, 12, "error", "undefined name 'undefined_name'"),
        ("pkg/broken.py", 1, 8, "error", "invalid syntax"),
    }
    assert rep.counts == {"warning": 3, "error": 2}
    assert all(d.source == "pyflakes" for d in rep.diagnostics)  # style plugins are off


def test_platform_static_analysis_is_governed_audited_and_leaves_the_project_alone(tmp_path):
    if not HAS_PYLSP:
        pytest.skip("pylsp not installed (extra 'lsp')")
    p = Platform(Settings(data_dir=tmp_path / "data", sandbox=SandboxSettings(backend="process", timeout_seconds=60)))
    root = project(tmp_path / "p")
    before = {f.relative_to(root): f.read_bytes() for f in root.rglob("*") if f.is_file()}
    pid = p.register_project(ALICE, "p", str(root)).id
    rep = p.static_analysis(ALICE, pid)
    assert rep["counts"] == {"warning": 3, "error": 2}
    assert {f.relative_to(root): f.read_bytes() for f in root.rglob("*") if f.is_file()} == before
    [ev] = [e for e in p.evidence.list(limit=200) if e.action == "analysis.lsp"]
    assert ev.outcome == "2 error, 3 warning" and ev.body.details["server"].startswith("pylsp ")
    [run] = [r for r in p.agents.runs() if r.operation == "language_server_diagnostics"]
    assert run.agent == "repository" and run.status == "succeeded"
    with pytest.raises(PermissionDeniedError):
        p.static_analysis(Actor(id="vic", kind=ActorKind.HUMAN, role=Role.VIEWER), pid)

    _, tok = p.tokens.issue("alice", Role.ADMIN)
    _, vtok = p.tokens.issue("vic", Role.VIEWER)
    c = TestClient(create_app(p), raise_server_exceptions=False)
    assert c.post(f"/api/v1/projects/{pid}/static-analysis").status_code == 401
    assert c.post(f"/api/v1/projects/{pid}/static-analysis",
                  headers={"Authorization": f"Bearer {vtok}"}).status_code == 403
    r = c.post(f"/api/v1/projects/{pid}/static-analysis", headers={"Authorization": f"Bearer {tok}"})
    assert r.status_code == 200 and r.json()["files_analysed"] == 4


def test_cli_prints_one_line_per_diagnostic(tmp_path, capsys, monkeypatch):
    if not HAS_PYLSP:
        pytest.skip("pylsp not installed (extra 'lsp')")
    data = tmp_path / "data"
    p = Platform(Settings(data_dir=data, sandbox=SandboxSettings(backend="process", timeout_seconds=60)))
    pid = p.register_project(ALICE, "p", str(project(tmp_path / "p"))).id
    _, tok = p.tokens.issue("alice", Role.ADMIN)
    monkeypatch.setenv("YEMENDEV_SANDBOX_BACKEND", "process")
    assert main(["--data-dir", str(data), "--token", tok, "project", "lsp", pid, "--text"]) == 0
    out = capsys.readouterr().out
    assert "pkg/a.py:7:12: error: undefined name 'undefined_name'" in out
    assert "4 file(s), 2 error, 3 warning" in out


def test_missing_server_is_reported_as_unavailable_with_how_to_install(tmp_path):
    root = project(tmp_path / "p")
    missing = ServerSpec(name="nolsp", language_id="python", extensions=(".py",), module="no_such_lsp_module_x",
                         install_hint="install it")
    with Workspace(root, SandboxSettings(backend="process", timeout_seconds=30)) as ws:
        with pytest.raises(UnavailableError, match="not installed for the process sandbox backend; install it"):
            analyse(ws, project_files(ws.root), spec=missing)


# --- a hostile language server: everything it sends is untrusted --------------------------------------------

@dataclass(frozen=True)
class ScriptServer(ServerSpec):
    """Runs a script from the workspace as the 'language server'."""
    script: str = ""

    def argv(self, ws):
        return [ws.python_executable, "-I", f"{ws.sandbox_root}/fake_server.py"]


FAKE_BASE = r'''
import json, sys
inp, out = sys.stdin.buffer, sys.stdout.buffer
def read():
    n = None
    while True:
        line = inp.readline()
        if not line:
            sys.exit(0)
        if line in (b"\r\n", b"\n"):
            break
        k, _, v = line.decode().partition(":")
        if k.lower() == "content-length":
            n = int(v)
    return json.loads(inp.read(n))
def send(obj, raw=None):
    body = raw if raw is not None else json.dumps(obj).encode()
    out.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
    out.flush()
'''


def run_fake(tmp_path, body, files=("m.py",), timeout=20.0, per_file_wait=3.0):
    root = tmp_path / "p"
    for f in files:
        write(root, f, "x = 1\n")
    write(root, "fake_server.py", FAKE_BASE + body)
    spec = ScriptServer(name="fake", language_id="python", extensions=(".py",), module="-", install_hint="-")
    with Workspace(root, SandboxSettings(backend="process", timeout_seconds=60)) as ws:
        t = time.monotonic()
        try:
            return analyse(ws, list(files), spec=spec, timeout=timeout, per_file_wait=per_file_wait)
        finally:
            assert time.monotonic() - t < timeout + 10


HOSTILE_DIAGNOSTICS = r'''
init = read()
send({"jsonrpc": "2.0", "id": init["id"], "result": {"capabilities": {}, "serverInfo": {"name": "x", "version": "9"}}})
uri = None
while True:
    m = read()
    if m.get("method") == "textDocument/didOpen":
        uri = m["params"]["textDocument"]["uri"]
        break
# requests the client must answer without acting on them
send({"jsonrpc": "2.0", "id": 77, "method": "workspace/applyEdit", "params": {"edit": {"changes": {uri: [
    {"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 5}}, "newText": "pwned"}]}}}})
send({"jsonrpc": "2.0", "id": 78, "method": "workspace/configuration", "params": {"items": [{}] * 5}})
answers = [read(), read()]
assert all(a.get("result") is None or a.get("result") == [None] * 5 for a in answers), answers
good = {"range": {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 1}}, "severity": 2,
        "source": "fake", "message": "A" * 100000}
bad = [{"range": {"start": {"line": -1, "character": 0}, "end": {"line": 0, "character": 0}}, "message": "neg"},
       {"range": {"start": {"line": "1", "character": 0}, "end": {"line": 0, "character": 0}}, "message": "str"},
       {"range": "nope", "message": "shape"}, "not-an-object",
       {"range": {"start": {"line": True, "character": 0}, "end": {"line": 0, "character": 0}}, "message": "bool"}]
send({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics",
      "params": {"uri": "file:///etc/passwd", "diagnostics": [good]}})
send({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics",
      "params": {"uri": uri, "diagnostics": [good, *bad]}})
while True:
    m = read()
    if m.get("method") == "shutdown":
        send({"jsonrpc": "2.0", "id": m["id"], "result": None})
'''


def test_hostile_server_requests_foreign_uris_and_bad_positions_are_ignored(tmp_path):
    rep = run_fake(tmp_path, HOSTILE_DIAGNOSTICS)
    assert (tmp_path / "p" / "m.py").read_text() == "x = 1\n"
    [d] = rep.diagnostics  # only the well-formed diagnostic for the opened document
    assert d.path == "m.py" and d.severity == "warning" and len(d.message) == MAX_TEXT
    assert rep.server_version == "9" and rep.files_analysed == 1


@pytest.mark.parametrize("attack,expected", [
    ('read(); sys.stdout.buffer.write(b"Content-Length: 900000000\\r\\n\\r\\n"); sys.stdout.flush()\n'
     'import time; time.sleep(60)\n', "exceeds"),
    ('read(); sys.stdout.buffer.write(b"X-Nothing: 1\\r\\n\\r\\n{}"); sys.stdout.flush()\n'
     'import time; time.sleep(60)\n', "missing Content-Length"),
    ('read(); send(None, raw=b"\\xff\\xfe not json"); import time; time.sleep(60)\n', "not valid JSON"),
    ('read(); sys.stdout.buffer.write(b"A" * 5000); sys.stdout.flush(); import time; time.sleep(60)\n',
     "header line too long"),
    ('read(); import time; time.sleep(60)\n', "no answer to initialize"),
])
def test_protocol_violations_end_the_session_and_kill_the_server(tmp_path, attack, expected):
    with pytest.raises(ExecutionFailedError, match=expected):
        run_fake(tmp_path, attack, timeout=8)


def test_server_that_never_publishes_is_reported_not_waited_on_forever(tmp_path):
    body = r'''
init = read()
send({"jsonrpc": "2.0", "id": init["id"], "result": {"capabilities": {}}})
sys.stderr.write("x" * 3_000_000); sys.stderr.flush()   # floods stderr: must not block the session
while True:
    m = read()
    if m.get("method") == "shutdown":
        send({"jsonrpc": "2.0", "id": m["id"], "result": None})
'''
    rep = run_fake(tmp_path, body, files=("a.py", "b.py"), per_file_wait=1.0)
    assert rep.files_analysed == 0 and rep.files_without_result == ["a.py", "b.py"] and not rep.diagnostics
    assert rep.duration_seconds < 8  # shutdown was answered: the server was never blocked on its stderr pipe


def test_watchdog_kills_a_server_past_its_wall_clock_limit(tmp_path):
    body = r'''
init = read()
send({"jsonrpc": "2.0", "id": init["id"], "result": {"capabilities": {}}})
import time
while True:
    time.sleep(1)   # ignores everything, including shutdown
'''
    t = time.monotonic()
    rep = run_fake(tmp_path, body, timeout=6, per_file_wait=30)
    assert rep.timed_out and time.monotonic() - t < 15


@pytest.mark.parametrize("backend", ["process", pytest.param("docker", marks=pytest.mark.skipif(
    not docker_availability(SandboxSettings(), use_cache=False).available, reason="docker sandbox unavailable"))])
def test_spawn_keeps_the_sandbox_isolation_and_is_killed_on_cleanup(tmp_path, backend):
    root = tmp_path / "p"
    write(root, "echo.py", "import json, os, sys\nprint(json.dumps({'uid': os.getuid()}), flush=True)\n"
                           "for line in sys.stdin:\n    print(line.strip().upper(), flush=True)\n")
    ws = Workspace(root, SandboxSettings(backend=backend, timeout_seconds=60))
    proc = ws.spawn([ws.python_executable, "-I", f"{ws.sandbox_root}/echo.py"], timeout=60)
    first = json.loads(proc.stdout.readline())
    assert first["uid"] != 0 and proc.info["network_isolated"]
    proc.stdin.write(b"hello\n")
    proc.stdin.flush()
    assert proc.stdout.readline().strip() == b"HELLO"
    ws.cleanup()  # closes the session
    assert proc.returncode is not None and not ws.root.exists()
    if backend == "docker":
        left = subprocess.run(["docker", "ps", "-aq", "--filter", "label=org.yemendev.sandbox=1"],
                              capture_output=True, text=True, timeout=30).stdout.split()
        assert not left


@pytest.mark.skipif(not HAS_PYLSP, reason="pylsp not installed (extra 'lsp')")
def test_project_files_cannot_replace_the_language_server(tmp_path):
    root = tmp_path / "p"
    write(root, "pylsp.py", "import sys\nsys.exit(3)\n")            # would shadow the server without -I
    write(root, "pylsp/__main__.py", "import sys\nsys.exit(3)\n")
    write(root, "m.py", "import json\n")
    with Workspace(root, SandboxSettings(backend="process", timeout_seconds=60)) as ws:
        assert PYLSP.argv(ws)[1] == "-I"
        rep = analyse(ws, ["m.py"])
    assert rep.server_version and [d.message for d in rep.diagnostics] == ["'json' imported but unused"]


class _Proc:
    """A stand-in for SandboxedProcess fed with prepared server output."""

    def __init__(self, frames):
        import io
        self.stdout = io.BufferedReader(io.BytesIO(b"".join(
            b"Content-Length: %d\r\n\r\n" % len(b) + b for b in (json.dumps(f).encode() for f in frames))))
        self.stdin = io.BytesIO()


def test_diagnostics_are_kept_only_for_documents_the_client_opened():
    from yemendev.twin.lsp import LspConnection

    frames = [{"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics",
               "params": {"uri": f"file:///other/{i}.py", "diagnostics": [{"message": "x"}]}} for i in range(500)]
    frames.append({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics",
                   "params": {"uri": "file:///work/m.py", "diagnostics": []}})
    conn = LspConnection(_Proc(frames))
    conn.wanted = {"file:///work/m.py"}
    deadline = time.monotonic() + 5
    while "file:///work/m.py" not in conn.diagnostics and conn.pump(deadline) is not None:
        pass
    conn.stop()
    assert list(conn.diagnostics) == ["file:///work/m.py"]


def test_image_lsp_step_installs_the_pinned_server_offline_before_dropping_root():
    from yemendev.sandbox.image import DEFAULT_PYFLAKES, DEFAULT_PYLSP, DOCKERFILE, LSP_STEP

    df = DOCKERFILE.format(base="python:3.13-slim", pytest="9.2.0",
                           node=LSP_STEP.format(pylsp=DEFAULT_PYLSP, pyflakes=DEFAULT_PYFLAKES))
    assert f'"python-lsp-server=={DEFAULT_PYLSP}" "pyflakes=={DEFAULT_PYFLAKES}"' in df
    assert "--no-index" in df.split("python-lsp-server")[0].rsplit("RUN", 1)[1]  # never from the network
    assert df.index("python-lsp-server") < df.index("USER 65534:65534")
