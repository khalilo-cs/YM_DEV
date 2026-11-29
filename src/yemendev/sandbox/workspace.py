"""Isolated workspaces for running untrusted project code.

See ADR-0005. Isolation provided:
* the project is **copied** into a fresh temporary directory; the original is never
  touched by sandboxed code (symlinks and secret-looking files are not copied);
* ``subprocess`` with an argv list (never a shell), new session, scrubbed environment
  (HOME/TMPDIR point inside the workspace), rlimits on address space, CPU time, file
  size and core dumps;
* on timeout the entire process group is killed;
* network namespace via ``unshare --net`` (loopback only) when available. Whether it
  was applied is reported in ``ExecutionResult.network_isolated``.

* privilege separation: when the platform runs as root (or ``run_as_uid`` is set),
  untrusted code runs as an unprivileged uid (default 65534) and cannot read the
  platform's 0700 data directory. Recorded in ``ExecutionResult.run_as_uid``.

NOT provided: syscall filtering or a container/VM boundary; world-readable host files
remain readable. Without privilege separation (non-root, no run_as_uid) untrusted code
runs as the platform user and CAN access platform state - see RISK-001. Documented in docs/THREAT_MODEL.md (RISK-001).
"""

from __future__ import annotations

import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from yemendev.core.config import SandboxSettings
from yemendev.core.contracts import ExecutionFailedError, InvalidInputError, UnavailableError, sha256_bytes
from yemendev.sandbox.docker_backend import (
    CONTAINER_WORKDIR,
    DockerAvailability,
    container_identity,
    docker_availability,
    docker_run_command,
    run_in_container,
)
from yemendev.twin.scanner import SENSITIVE_NAMES, is_generated_dir


class ExecutionResult(BaseModel):
    argv: list[str]
    returncode: int | None
    stdout: str
    stderr: str
    duration_seconds: float
    timed_out: bool
    network_isolated: bool
    run_as_uid: int | None
    limits: dict[str, Any]
    output_truncated: bool
    backend: str = "process"
    image: str | None = None
    backend_note: str | None = None


# Trusted launcher: applies rlimits, then replaces itself with the target program.
# Used instead of ``preexec_fn``, which is unsafe in multi-threaded parents (API server).
_LAUNCHER = (
    "import os,resource,sys\n"
    "kind,_,m=sys.argv[1].rpartition(':');mem=int(m);cpu,fsz,nproc=(int(x) for x in sys.argv[2:5])\n"
    # address space by default; 'data' for V8/WebAssembly, which reserve far more address space than they use
    "resource.setrlimit(resource.RLIMIT_DATA if kind=='data' else resource.RLIMIT_AS,(mem,mem))\n"
    "resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))\n"
    "resource.setrlimit(resource.RLIMIT_FSIZE,(fsz,fsz))\n"
    "resource.setrlimit(resource.RLIMIT_CORE,(0,0))\n"
    "uid,gid=int(sys.argv[5]),int(sys.argv[6])\n"
    # processes per uid: only meaningful for the dedicated sandbox uid (it counts every process of that uid)
    "if uid>=0 and nproc>0: resource.setrlimit(resource.RLIMIT_NPROC,(nproc,nproc))\n"
    "if uid>=0:\n"
    "    os.setgroups([]);os.setgid(gid);os.setuid(uid)\n"
    "    assert os.getuid()==uid and os.geteuid()==uid, 'privilege drop failed'\n"
    # Die with the parent (set after the uid change, which clears it): a killed queue run must not leave
    # sandboxed code running. If the parent is already gone, do not start at all.
    "if sys.platform.startswith('linux'):\n"
    "    import ctypes\n"
    "    ctypes.CDLL(None).prctl(1,9,0,0,0)\n"
    "    if os.getppid()!=int(sys.argv[7]): os._exit(70)\n"
    "argv=sys.argv[9:]\n"
    "os.execvp(argv[0],argv)\n"
)


class SandboxedProcess:
    """A long-running sandboxed program with pipes to its stdin and stdout - e.g. a language server.

    Same isolation as ``Workspace.run`` (rlimits, uid drop, network namespace, parent-death signal; or the same
    container flags). The wall-clock limit is enforced by a watchdog that kills the whole process group (or the
    container); stderr is drained continuously and only its last 64 KiB are kept, so the program can never block
    on a full pipe and cannot exhaust the platform's memory through it.
    """

    STDERR_CAP = 64 * 1024

    def __init__(self, popen: subprocess.Popen[bytes], kill: Callable[[], None], timeout: float,
                 info: dict[str, Any]) -> None:
        self._p = popen
        self._kill = kill
        self.info = info
        assert popen.stdin is not None and popen.stdout is not None and popen.stderr is not None
        self.stdin = popen.stdin
        self.stdout = popen.stdout
        self.timed_out = False
        self._closed = threading.Event()
        self._lock = threading.Lock()
        self._stderr = bytearray()
        threading.Thread(target=self._drain_stderr, daemon=True).start()
        threading.Thread(target=self._watchdog, args=(timeout,), daemon=True).start()

    def _drain_stderr(self) -> None:
        assert self._p.stderr is not None
        fd = self._p.stderr.fileno()
        while True:
            try:
                chunk = os.read(fd, 4096)
            except OSError:
                return
            if not chunk:
                return
            self._stderr += chunk
            if len(self._stderr) > self.STDERR_CAP:
                del self._stderr[: len(self._stderr) - self.STDERR_CAP]

    def _watchdog(self, timeout: float) -> None:
        if not self._closed.wait(timeout):
            self.timed_out = True
            self.close()

    @property
    def stderr_tail(self) -> str:
        return bytes(self._stderr).decode("utf-8", "replace")

    @property
    def returncode(self) -> int | None:
        return self._p.poll()

    def close(self, grace: float = 2.0) -> int | None:
        """Close stdin, give the program ``grace`` seconds to exit, then kill it. Idempotent."""
        with self._lock:
            if self._closed.is_set() and self._p.poll() is not None:
                return self._p.returncode
            self._closed.set()
            try:
                self.stdin.close()
            except OSError:
                pass
            try:
                self._p.wait(timeout=grace)
            except subprocess.TimeoutExpired:
                pass
            self._kill()
            try:
                self._p.wait(timeout=30)
            except subprocess.TimeoutExpired:
                self._p.kill()
                self._p.wait()
            for f in (self.stdout, self._p.stderr):
                try:
                    if f is not None:
                        f.close()
                except OSError:
                    pass
            return self._p.returncode


# (interpreter, (uid, gid)) -> "" if the sandbox uid can run it with pytest, else the failure detail
_INTERPRETER_PROBES: dict[tuple[str, tuple[int, int]], str] = {}


@lru_cache(maxsize=1)
def network_namespace_available() -> bool:
    exe = shutil.which("unshare")
    if not exe:
        return False
    try:
        r = subprocess.run([exe, "--net", "--map-root-user", "true"], capture_output=True, timeout=10)
        if r.returncode == 0:
            return True
        r = subprocess.run([exe, "--net", "true"], capture_output=True, timeout=10)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


@lru_cache(maxsize=2)
def _unshare_prefix(dropping_privileges: bool = False) -> list[str]:
    exe = shutil.which("unshare") or "unshare"
    if dropping_privileges:
        # inside a --map-root-user namespace the target uid is unmapped; plain --net (as root) is required
        return [exe, "--net"]
    try:
        if subprocess.run([exe, "--net", "--map-root-user", "true"], capture_output=True, timeout=10).returncode == 0:
            return [exe, "--net", "--map-root-user"]
    except (OSError, subprocess.SubprocessError):
        pass
    return [exe, "--net"]


def runtime_socket_candidates() -> list[Path]:
    uid = os.getuid()
    cands = [Path("/var/run/docker.sock"), Path("/run/docker.sock"), Path(f"/run/user/{uid}/docker.sock"),
             Path("/run/containerd/containerd.sock"), Path("/run/podman/podman.sock"),
             Path(f"/run/user/{uid}/podman/podman.sock"), Path("/var/run/crio/crio.sock")]
    dh = os.environ.get("DOCKER_HOST", "")
    if dh.startswith("unix://"):
        cands.append(Path(dh[len("unix://"):]))
    return cands


def exposed_runtime_sockets(identity: tuple[int, int] | None,
                            candidates: list[Path] | None = None) -> list[str]:
    """Runtime sockets the sandbox identity could connect to.

    ``identity=None`` means code runs as the platform's own user (with its supplementary groups).
    For a dropped identity, groups are cleared by the launcher, so only owner/primary-group/world bits count.
    """
    out = []
    for p in candidates if candidates is not None else runtime_socket_candidates():
        try:
            st = os.stat(p)
        except OSError:
            continue
        if not stat.S_ISSOCK(st.st_mode):
            continue
        if identity is None:
            reachable = os.access(p, os.R_OK | os.W_OK)
        else:
            uid, gid = identity
            mode = st.st_mode
            reachable = (st.st_uid == uid and mode & 0o600 == 0o600) or \
                (st.st_gid == gid and mode & 0o060 == 0o060) or (mode & 0o006 == 0o006)
        if reachable:
            out.append(str(p))
    return out


def _ignore(src: str, names: list[str]) -> set[str]:
    out = set()
    for n in names:
        p = Path(src) / n
        if p.is_symlink() or SENSITIVE_NAMES.search(n) or (p.is_dir() and is_generated_dir(p)):
            out.add(n)
    return out


def _ignore_links(src: str, names: list[str]) -> set[str]:
    return {n for n in names if (Path(src) / n).is_symlink()}


class Workspace:
    """A disposable copy of a project. Use as a context manager."""

    def __init__(self, source: Path, settings: SandboxSettings, base_dir: Path | None = None) -> None:
        self.source = source.resolve()
        if not self.source.is_dir():
            raise InvalidInputError("workspace source is not a directory")
        self.settings = settings
        self._tmp = Path(tempfile.mkdtemp(prefix="ydv-ws-", dir=base_dir))
        os.chmod(self._tmp, 0o700)
        self.root = self._tmp / "project"
        self.home = self._tmp / "home"
        self.home.mkdir()
        shutil.copytree(self.source, self.root, symlinks=False, ignore=_ignore)
        self.dependency_note = self._copy_node_modules()
        self.identity = settings.sandbox_identity()
        self.backend, self.backend_note, self._docker = self._select_backend()
        # A container provides privilege separation even when the platform cannot switch users.
        if self.identity is None and settings.privilege_separation == "required" and self.backend != "docker":
            self.cleanup()
            raise UnavailableError("privilege separation is required but the platform cannot switch users "
                                   "(not running as root and no run_as_uid configured)")
        self._chown_tree()
        if self.backend == "process":
            self._check_reachable()
            self._check_runtime_sockets()
            self._check_interpreter()

    def _copy_node_modules(self) -> str | None:
        """Copy the project's own node_modules (JS/TS tests need their dependencies; there is no network to
        install them). Symlinked entries (``.bin``, pnpm/workspace links) are not followed."""
        src = self.source / "node_modules"
        if src.is_symlink() or not src.is_dir():
            return None
        limit = self.settings.max_node_modules_mb * 1024 * 1024
        total = 0
        for dirpath, _dirs, files in os.walk(src):
            for f in files:
                try:
                    total += os.lstat(os.path.join(dirpath, f)).st_size
                except OSError:
                    continue
            if total > limit:
                return (f"node_modules not copied into the sandbox: larger than max_node_modules_mb "
                        f"({self.settings.max_node_modules_mb} MB); tests that import dependencies will fail")
        shutil.copytree(src, self.root / "node_modules", symlinks=False, ignore=_ignore_links)
        return f"node_modules copied into the sandbox ({total // (1024 * 1024)} MB, symlinks not followed)"

    def _select_backend(self) -> tuple[str, str | None, DockerAvailability | None]:
        mode = self.settings.backend
        if mode == "process":
            return "process", None, None
        avail = docker_availability(self.settings)
        if avail.available:
            return "docker", None, avail
        if mode == "docker":
            self.cleanup()
            raise UnavailableError(f"docker sandbox backend required but unavailable: {avail.reason}")
        return "process", f"auto: docker unavailable ({avail.reason}); used process backend", None

    def _check_runtime_sockets(self) -> None:
        """Refuse to run untrusted code that could reach a container-runtime socket (root-equivalent).

        Regression (stage 10 audit): with no uid drop, sandboxed code connected to /var/run/docker.sock
        and got ``HTTP 200`` from the Docker API - network namespaces do not block Unix sockets.
        """
        exposed = exposed_runtime_sockets(self.identity)
        if not exposed:
            return
        if self.settings.allow_runtime_socket_exposure:
            note = f"WARNING: sandboxed code can reach container runtime socket(s) {exposed} (allowed by setting)"
            self.backend_note = f"{self.backend_note}; {note}" if self.backend_note else note
            return
        self.cleanup()
        hint = f" ({self.backend_note})" if self.backend_note else ""
        raise UnavailableError(
            f"refusing to run untrusted code: its identity can reach container runtime socket(s) {exposed}, "
            "which is equivalent to root on this host. Use the docker backend (build its image with "
            "`yemendev sandbox build-image`), run the platform as root so code runs as an unprivileged uid, "
            f"or set allow_runtime_socket_exposure explicitly{hint}.")

    @property
    def python_executable(self) -> str:
        """Interpreter to use for this backend (the container's own python for docker)."""
        return "python" if self.backend == "docker" else self.settings.python_executable

    @property
    def node_executable(self) -> str | None:
        """Node.js for this backend (the image's own ``node`` for docker), or None if not configured."""
        return "node" if self.backend == "docker" else self.settings.node_executable

    def node_problem(self) -> str | None:
        """Why JavaScript/TypeScript suites cannot run in this workspace, or None.

        Process backend: probed once per (node, uid) by starting node exactly as tests are started (same
        launcher, rlimits and identity). V8 reserves a large address space, so node does not start at all under
        a small ``max_memory_mb``; that must surface as a reason, not as failing or passing tests. Docker: the
        image may lack node; that is detected from the run itself."""
        if self.backend == "docker":
            return None
        exe = self.settings.node_executable
        if not exe:
            return "Node.js is not available (install it or set YEMENDEV_NODE)"
        key = (f"node:{exe}", self.identity or (-1, -1))
        if key not in _INTERPRETER_PROBES:
            r = self._run_process([exe, "-e", "process.exit(0)"], timeout=60, memory_limit="data")
            if r.returncode == 0:
                _INTERPRETER_PROBES[key] = ""
            elif r.returncode is not None and r.returncode < 0:
                _INTERPRETER_PROBES[key] = (
                    f"node was killed by signal {-r.returncode} at start-up under the sandbox limits "
                    f"(max_memory_mb={self.settings.max_memory_mb}); raise max_memory_mb or use the docker backend")
            else:
                detail = (r.stderr or r.stdout).strip().splitlines()[-1:]
                _INTERPRETER_PROBES[key] = (f"the sandbox user cannot run {exe}: "
                                            f"{detail[0][:300] if detail else f'exit code {r.returncode}'}")
        return _INTERPRETER_PROBES[key] or None

    def _check_reachable(self) -> None:
        """Fail clearly if the sandbox uid cannot traverse to its workspace (instead of an opaque test failure)."""
        if self.identity is None:
            return
        uid = self.identity[0]
        for anc in self._tmp.parents:
            st = anc.stat()
            if st.st_uid != uid and not st.st_mode & 0o001:
                self.cleanup()
                raise UnavailableError(f"sandbox uid {uid} cannot traverse workspace parent directory {anc}; "
                                       "configure a workspaces directory that is traversable (mode o+x)")

    def _check_interpreter(self) -> None:
        """Fail clearly if the sandbox uid cannot run the interpreter with pytest.

        Found by installing into a private (0700) directory: the uid-dropped launcher could not exec the
        venv's python and every run ended as an opaque "pytest produced no report". Probed once per
        (interpreter, uid) by actually running it the way tests are run."""
        if self.identity is None:
            return
        key = (self.settings.python_executable, self.identity)
        if key not in _INTERPRETER_PROBES:
            r = self._run_process([self.settings.python_executable, "-c", "import pytest"], timeout=60)
            detail = (r.stderr or r.stdout).strip().splitlines()[-1:] if r.returncode != 0 else []
            _INTERPRETER_PROBES[key] = detail[0][:300] if detail else ("" if r.returncode == 0 else "no output")
        problem = _INTERPRETER_PROBES[key]
        if problem:
            uid = self.identity[0]
            self.cleanup()
            raise UnavailableError(
                f"the sandbox user (uid {uid}) cannot run {self.settings.python_executable} with pytest: {problem}. "
                "Install the platform where other users can read and execute it (every parent directory needs "
                "o+x), set YEMENDEV_PYTHON to an interpreter with pytest that this uid can run, or use the docker "
                "backend.")

    def _chown_tree(self) -> None:
        if self.identity is None:
            return
        uid, gid = self.identity
        for dirpath, dirnames, filenames in os.walk(self._tmp):
            os.chown(dirpath, uid, gid)
            for n in (*dirnames, *filenames):
                os.chown(os.path.join(dirpath, n), uid, gid, follow_symlinks=False)

    def write(self, rel: str, data: bytes) -> None:
        """Write a file into the workspace (owned by the sandbox identity)."""
        from yemendev.recovery.checkpoint import atomic_write

        target = self.path(rel)
        atomic_write(target, data)
        if self.identity is not None:
            os.chown(target, *self.identity)

    def __enter__(self) -> Workspace:
        return self

    def __exit__(self, *exc: object) -> None:
        self.cleanup()

    def cleanup(self) -> None:
        for proc in getattr(self, "_sessions", []):
            proc.close(grace=0)
        shutil.rmtree(self._tmp, ignore_errors=True)

    @property
    def sandbox_root(self) -> str:
        """The project directory as sandboxed programs see it (``/work`` inside a container)."""
        return CONTAINER_WORKDIR if self.backend == "docker" else str(self.root)

    def spawn(self, argv: list[str], timeout: float | None = None,
              memory_limit: str = "address_space") -> SandboxedProcess:
        """Start an interactive sandboxed program (stdin/stdout pipes) under the same isolation as ``run``.
        It is killed after ``timeout`` seconds, on ``close()``, or when the workspace is cleaned up."""
        if not argv or not all(isinstance(a, str) and "\x00" not in a for a in argv):
            raise InvalidInputError("argv must be a non-empty list of strings")
        if memory_limit not in ("address_space", "data"):
            raise InvalidInputError("memory_limit must be 'address_space' or 'data'")
        timeout = timeout or self.settings.timeout_seconds
        s = self.settings
        if self.backend == "docker":
            if self._docker is None:
                raise UnavailableError("docker backend selected without availability information")
            name = f"ydv-{uuid.uuid4().hex[:20]}"
            ident = container_identity(self.identity)
            cmd = docker_run_command(s, self.root, ident, argv, name, timeout, interactive=True)
            try:
                popen = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            except OSError as exc:
                raise ExecutionFailedError(f"could not start docker: {exc.__class__.__name__}") from exc

            def kill() -> None:
                subprocess.run([s.docker_binary, "kill", name], capture_output=True, timeout=30)
                subprocess.run([s.docker_binary, "rm", "-f", name], capture_output=True, timeout=30)

            info: dict[str, Any] = {"backend": "docker", "image": self._docker.image_id, "run_as_uid": ident[0],
                                    "network_isolated": s.network_isolation != "disabled",
                                    "limits": {"memory_mb": s.max_memory_mb, "pids_limit": s.docker_pids_limit,
                                               "cpus": s.docker_cpus, "wall_timeout_seconds": timeout}}
        else:
            full, env, limits, isolate = self._process_command(argv, timeout, memory_limit)
            try:
                popen = subprocess.Popen(full, cwd=self.root, env=env, stdin=subprocess.PIPE,
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            except OSError as exc:
                raise ExecutionFailedError(f"could not start process: {exc.__class__.__name__}") from exc

            def kill() -> None:
                try:
                    os.killpg(popen.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass

            info = {"backend": "process", "run_as_uid": self.identity[0] if self.identity else None,
                    "network_isolated": isolate, "limits": limits}
        proc = SandboxedProcess(popen, kill, timeout, info)
        self._sessions = [*getattr(self, "_sessions", []), proc]
        return proc

    def path(self, rel: str) -> Path:
        """Resolve a project-relative path inside the workspace, refusing escapes."""
        p = (self.root / rel).resolve()
        if not p.is_relative_to(self.root.resolve()):
            raise InvalidInputError("path escapes workspace")
        return p

    def file_hashes(self) -> dict[str, str]:
        out = {}
        for p in sorted(self.root.rglob("*")):
            if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts:
                out[p.relative_to(self.root).as_posix()] = sha256_bytes(p.read_bytes())
        return out

    def run(self, argv: list[str], timeout: float | None = None,
            memory_limit: str = "address_space") -> ExecutionResult:
        """``memory_limit`` (process backend): ``address_space`` (RLIMIT_AS, the default) or ``data``
        (RLIMIT_DATA: private writable memory - for runtimes such as Node/V8 whose WebAssembly and heap
        reservations exceed any useful address-space limit without being used). Docker uses a cgroup either way."""
        if not argv or not all(isinstance(a, str) for a in argv):
            raise InvalidInputError("argv must be a non-empty list of strings")
        if memory_limit not in ("address_space", "data"):
            raise InvalidInputError("memory_limit must be 'address_space' or 'data'")
        timeout = timeout or self.settings.timeout_seconds
        if self.backend == "docker":
            if self._docker is None:
                raise UnavailableError("docker backend selected without availability information")
            return run_in_container(self, argv, timeout, self._docker)
        r = self._run_process(argv, timeout, memory_limit)
        if self.backend_note:
            r.backend_note = self.backend_note
        return r

    def _process_command(self, argv: list[str], timeout: float,
                         memory_limit: str) -> tuple[list[str], dict[str, str], dict[str, Any], bool]:
        """The full command line (isolation prefix + trusted launcher + argv), environment, limits and whether
        the network namespace is applied - shared by one-shot runs and interactive sessions."""
        s = self.settings
        isolate = s.network_isolation != "disabled" and network_namespace_available()
        if s.network_isolation == "required" and not isolate:
            raise UnavailableError("network isolation is required but not available on this host")
        uid, gid = self.identity if self.identity is not None else (-1, -1)
        launcher = [
            sys.executable, "-I", "-c", _LAUNCHER,
            f"{'data' if memory_limit == 'data' else 'as'}:{s.max_memory_mb * 1024 * 1024}",
            str(int(timeout) + 5), str(s.max_file_size_mb * 1024 * 1024), str(s.max_processes), str(uid), str(gid),
            str(os.getpid()), "--",
        ]
        full = [*(_unshare_prefix(self.identity is not None) if isolate else []), *launcher, *argv]
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "TMPDIR": str(self.home),
            "LANG": "C.UTF-8",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONHASHSEED": "0",
            "PYTHONNOUSERSITE": "1",
            "NO_COLOR": "1",
        }
        limits = {
            ("data_mb" if memory_limit == "data" else "address_space_mb"): s.max_memory_mb,
            "cpu_seconds": int(timeout) + 5,
            "file_size_mb": s.max_file_size_mb,
            "processes": s.max_processes if self.identity is not None else "not limited (no dedicated sandbox uid)",
            "wall_timeout_seconds": timeout,
        }
        return full, env, limits, isolate

    def _run_process(self, argv: list[str], timeout: float, memory_limit: str = "address_space") -> ExecutionResult:
        s = self.settings
        full, env, limits, isolate = self._process_command(argv, timeout, memory_limit)
        start = time.monotonic()
        timed_out = False
        try:
            proc = subprocess.Popen(
                full, cwd=self.root, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, start_new_session=True,
            )
        except OSError as exc:
            raise ExecutionFailedError(f"could not start process: {exc.__class__.__name__}") from exc
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            out, err = proc.communicate()
        duration = time.monotonic() - start
        cap = s.max_output_bytes
        truncated = len(out) > cap or len(err) > cap
        return ExecutionResult(
            argv=list(argv), returncode=None if timed_out else proc.returncode,
            stdout=out[-cap:].decode("utf-8", "replace"), stderr=err[-cap:].decode("utf-8", "replace"),
            duration_seconds=round(duration, 3), timed_out=timed_out, network_isolated=isolate,
            run_as_uid=self.identity[0] if self.identity else None, limits=limits, output_truncated=truncated,
        )
