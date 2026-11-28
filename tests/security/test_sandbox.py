import os
import sys
import time

import pytest
from helpers import make_passing_project, write

from yemendev.core.config import SandboxSettings
from yemendev.core.contracts import UnavailableError
from yemendev.sandbox.workspace import Workspace, network_namespace_available


@pytest.fixture
def settings():
    return SandboxSettings(backend="process", timeout_seconds=20, max_memory_mb=512)


def test_source_is_copied_not_modified(tmp_path, settings):
    src = make_passing_project(tmp_path / "p")
    with Workspace(src, settings) as ws:
        r = ws.run([sys.executable, "-c", "open('pkg/m.py','w').write('X')"])
        assert r.returncode == 0
        assert ws.path("pkg/m.py").read_text() == "X"
    assert (src / "pkg/m.py").read_text().startswith("def f")


def test_workspace_removed_after_use(tmp_path, settings):
    src = make_passing_project(tmp_path / "p")
    ws = Workspace(src, settings)
    root = ws.root
    ws.cleanup()
    assert not root.exists()


def test_symlinks_and_secrets_not_copied(tmp_path, settings):
    src = make_passing_project(tmp_path / "p")
    (tmp_path / "outside.txt").write_text("host secret")
    os.symlink(tmp_path / "outside.txt", src / "link.txt")
    write(src, ".env", "TOKEN=abc")
    with Workspace(src, settings) as ws:
        assert not (ws.root / "link.txt").exists()
        assert not (ws.root / ".env").exists()


def test_path_escape_rejected(tmp_path, settings):
    from yemendev.core.contracts import InvalidInputError
    with Workspace(make_passing_project(tmp_path / "p"), settings) as ws, pytest.raises(InvalidInputError):
        ws.path("../../etc/passwd")


def test_environment_is_scrubbed(tmp_path, settings, monkeypatch):
    monkeypatch.setenv("YDV_TEST_SECRET", "should-not-leak")
    with Workspace(make_passing_project(tmp_path / "p"), settings) as ws:
        r = ws.run([sys.executable, "-c", "import os;print(sorted(os.environ));print(os.environ['HOME'])"])
    assert "YDV_TEST_SECRET" not in r.stdout
    assert str(ws.home) in r.stdout


def test_timeout_kills_whole_process_group(tmp_path, settings):
    marker = tmp_path / "child_alive"
    src = make_passing_project(tmp_path / "p")
    write(src, "child.py", f"import time\ntime.sleep(4)\nopen({str(marker)!r}, 'w').write('x')\n")
    write(src, "parent.py", "import subprocess, sys, time\nsubprocess.Popen([sys.executable, 'child.py'])\n"
                            "time.sleep(60)\n")
    with Workspace(src, settings) as ws:
        t = time.monotonic()
        r = ws.run([sys.executable, "parent.py"], timeout=1.5)
        assert r.timed_out and r.returncode is None and time.monotonic() - t < 10
    time.sleep(5)
    assert not marker.exists(), "grandchild survived the timeout"


def test_memory_limit_enforced(tmp_path, settings):
    with Workspace(make_passing_project(tmp_path / "p"), settings) as ws:
        r = ws.run([sys.executable, "-c", "x = bytearray(2 * 1024**3)"])
    assert r.returncode != 0 and "MemoryError" in r.stderr


def test_process_count_is_limited(tmp_path):
    """Section 13 requires a process limit; the process backend had none (only containers had --pids-limit)."""
    s = SandboxSettings(backend="process", timeout_seconds=30, max_processes=24)
    code = ("import subprocess, sys\nok = 0\nprocs = []\n"
            "for _ in range(64):\n"
            "    try:\n        procs.append(subprocess.Popen(['sleep', '5'])); ok += 1\n"
            "    except OSError:\n        break\n"
            "print('spawned', ok)\nfor p in procs: p.kill()\n")
    with Workspace(make_passing_project(tmp_path / "p"), s) as ws:
        if ws.identity is None:
            pytest.skip("needs a dedicated sandbox uid (platform running as root)")
        r = ws.run([sys.executable, "-c", code])
    spawned = int(r.stdout.split("spawned", 1)[1].split()[0])
    assert spawned < 24 and r.limits["processes"] == 24, (spawned, r.stderr[-300:])


def test_output_is_capped(tmp_path):
    s = SandboxSettings(backend="process", timeout_seconds=20, max_output_bytes=2048)
    with Workspace(make_passing_project(tmp_path / "p"), s) as ws:
        r = ws.run([sys.executable, "-c", "print('a'*100000)"])
    assert r.output_truncated and len(r.stdout) <= 2048


@pytest.mark.skipif(not network_namespace_available(), reason="network namespaces unavailable on this host")
def test_network_is_isolated(tmp_path, settings):
    code = ("import socket\ns=socket.socket();s.settimeout(3)\n"
            "try:\n s.connect(('1.1.1.1',53));print('CONNECTED')\nexcept OSError as e:\n print('BLOCKED',e)\n")
    with Workspace(make_passing_project(tmp_path / "p"), settings) as ws:
        r = ws.run([sys.executable, "-c", code])
    assert r.network_isolated and "BLOCKED" in r.stdout


def test_required_isolation_refuses_when_unavailable(tmp_path, monkeypatch):
    from yemendev.core.contracts import UnavailableError
    from yemendev.sandbox import workspace as wsmod
    monkeypatch.setattr(wsmod, "network_namespace_available", lambda: False)
    s = SandboxSettings(backend="process", network_isolation="required")
    with Workspace(make_passing_project(tmp_path / "p"), s) as ws, pytest.raises(UnavailableError):
        ws.run([sys.executable, "-c", "pass"])


def test_unreachable_workspace_parent_fails_clearly(tmp_path, settings):
    """Regression (audit): a 0700 parent made every sandboxed run fail with an opaque 'no report'."""
    from yemendev.core.contracts import UnavailableError
    if settings.sandbox_identity() is None:
        pytest.skip("no privilege separation on this host")
    private = tmp_path / "private"
    private.mkdir(mode=0o700)
    with pytest.raises(UnavailableError, match="cannot traverse"):
        Workspace(make_passing_project(tmp_path / "p"), settings, base_dir=private)


def test_privilege_separation_applied_and_platform_state_unreachable(tmp_path, settings):
    """Regression (audit CRITICAL): sandboxed tests wrote an admin token into the platform DB."""
    from yemendev.core.config import Settings
    if settings.sandbox_identity() is None:
        pytest.skip("no privilege separation on this host (platform not root, no run_as_uid)")
    st = Settings(data_dir=tmp_path / "data")
    st.ensure_dirs()
    secret = st.keys_dir / "audit.key"
    secret.write_bytes(b"k" * 32)
    code = (f"import os\nprint('uid', os.getuid())\n"
            f"try:\n open({str(secret)!r},'rb').read(); print('READ_KEY')\nexcept OSError as e: print('DENIED')\n")
    with Workspace(make_passing_project(tmp_path / "p"), settings, base_dir=st.workspaces_dir) as ws:
        assert not ws.root.is_relative_to(st.data_dir)
        r = ws.run([sys.executable, "-c", code])
    assert r.run_as_uid == 65534 and "uid 65534" in r.stdout
    assert "DENIED" in r.stdout and "READ_KEY" not in r.stdout


def test_privilege_separation_required_refuses_when_unavailable(tmp_path, monkeypatch):
    from yemendev.core.contracts import UnavailableError
    s = SandboxSettings(backend="process", privilege_separation="required")
    monkeypatch.setattr(SandboxSettings, "sandbox_identity", lambda self: None)
    with pytest.raises(UnavailableError):
        Workspace(make_passing_project(tmp_path / "p"), s)


@pytest.mark.skipif(os.geteuid() != 0, reason="needs root: only a uid-dropping process sandbox can hit this")
def test_interpreter_the_sandbox_user_cannot_run_is_reported_clearly(tmp_path):
    """Regression (stage 18e installer test): a platform installed in a private (0700) directory made every
    process-sandbox run fail as an opaque 'pytest produced no report'."""
    from yemendev.sandbox import workspace as ws_mod

    private = tmp_path / "private"  # pytest's tmp_path is 0700: the sandbox uid cannot traverse it
    private.mkdir()
    (private / "python").symlink_to(sys.executable)
    root = make_passing_project(tmp_path / "proj")
    s = SandboxSettings(backend="process", python_executable=str(private / "python"), timeout_seconds=30)
    ws_mod._INTERPRETER_PROBES.clear()
    with pytest.raises(UnavailableError, match=r"sandbox user \(uid \d+\) cannot run .*python with pytest"):
        Workspace(root, s)
