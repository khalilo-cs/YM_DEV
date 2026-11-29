"""Language Server Protocol client: run a real language server on a sandboxed copy of a project and collect its
diagnostics (directive technology stack: "Tree-sitter and LSP").

The platform speaks LSP 3.17 over stdio (``Content-Length`` framed JSON-RPC 2.0) to a server started with
``Workspace.spawn``, so the server gets the sandbox's isolation: a copy of the project, no network, rlimits or a
container, an unprivileged uid, and a wall-clock watchdog. The server's output is untrusted data:

* frames larger than ``MAX_MESSAGE`` bytes, malformed headers or JSON end the session (the server is killed);
* only ``textDocument/publishDiagnostics`` for documents this client opened are kept; positions are validated,
  messages are truncated, at most ``MAX_DIAGNOSTICS`` are kept;
* requests from the server get an empty answer; the client never executes anything it is asked to.

Bundled server: ``pylsp`` (python-lsp-server) with the pyflakes plugin only - undefined names, unused imports and
variables, syntax errors, redefinitions. Style and complexity plugins are switched off. Install it with
``pip install 'yemendev[lsp]'`` (process backend) or ``yemendev sandbox build-image --with-lsp`` (docker).
"""

from __future__ import annotations

import json
import queue
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from pydantic import BaseModel

from yemendev.core.contracts import ExecutionFailedError, InvalidInputError, UnavailableError
from yemendev.sandbox.workspace import SandboxedProcess, Workspace

MAX_MESSAGE = 8 * 1024 * 1024
MAX_HEADER_LINE = 1024
MAX_FILES = 500
MAX_FILE_BYTES = 1024 * 1024
MAX_DIAGNOSTICS = 5000
MAX_TEXT = 500
SEVERITY = {1: "error", 2: "warning", 3: "information", 4: "hint"}


class LspProtocolError(Exception):
    """The server broke the protocol or the connection; the session is over."""


@dataclass(frozen=True)
class ServerSpec:
    name: str
    language_id: str
    extensions: tuple[str, ...]
    module: str
    install_hint: str
    settings: dict[str, Any] = field(default_factory=dict)

    def argv(self, ws: Workspace) -> list[str]:
        # -I: the project's own files (cwd) are never put on the server's import path
        return [ws.python_executable, "-I", "-m", self.module]


_OFF = {"enabled": False}
PYLSP = ServerSpec(
    name="pylsp", language_id="python", extensions=(".py", ".pyi"), module="pylsp",
    install_hint="install it with: pip install 'yemendev[lsp]' (process backend), or rebuild the sandbox image "
                 "with: yemendev sandbox build-image --with-lsp (docker backend)",
    settings={"pylsp": {"configurationSources": [], "plugins": {
        "pyflakes": {"enabled": True},
        **{p: _OFF for p in ("pycodestyle", "mccabe", "pydocstyle", "pylint", "flake8", "autopep8", "yapf",
                             "rope_autoimport", "rope_completion", "preload")},
    }}},
)
SERVERS = {"python": PYLSP}


class LspDiagnostic(BaseModel):
    path: str
    line: int          # 1-based
    column: int        # 1-based
    end_line: int
    end_column: int
    severity: str
    source: str | None
    code: str | None
    message: str


class LspReport(BaseModel):
    server: str
    server_version: str | None
    backend: str
    network_isolated: bool
    files_requested: int
    files_analysed: int
    files_without_result: list[str]
    skipped: list[dict[str, str]]
    diagnostics: list[LspDiagnostic]
    counts: dict[str, int]
    duration_seconds: float
    timed_out: bool
    limitations: list[str] = [
        "diagnostics come from the server's enabled plugin (pyflakes): undefined names, unused imports and "
        "variables, redefinitions and syntax errors; no type checking",
        "the server runs in the sandbox on a copy of the project and never sees the original",
        "Python only: no JavaScript/TypeScript language server is bundled",
    ]


class LspConnection:
    """JSON-RPC over the sandboxed process's pipes. A reader thread parses frames into a queue."""

    def __init__(self, proc: SandboxedProcess) -> None:
        self.proc = proc
        self._next_id = 0
        # bounded: a server that floods messages is slowed down (backpressure), never buffered without limit
        self._inbox: queue.Queue[dict[str, Any] | BaseException] = queue.Queue(maxsize=256)
        self._stopped = threading.Event()
        self.wanted: set[str] = set()  # diagnostics are kept only for documents this client opened
        self.diagnostics: dict[str, list[dict[str, Any]]] = {}
        self.log: list[str] = []
        self._write_lock = threading.Lock()
        threading.Thread(target=self._reader, daemon=True).start()

    # -- framing --------------------------------------------------------------------------------------------
    def _read_frame(self) -> dict[str, Any] | None:
        out = self.proc.stdout
        length = None
        for _ in range(32):
            line = out.readline(MAX_HEADER_LINE + 1)
            if not line:
                return None  # EOF
            if len(line) > MAX_HEADER_LINE:
                raise LspProtocolError("header line too long")
            text = line.decode("ascii", "replace").strip()
            if not text:
                break
            name, _, value = text.partition(":")
            if name.strip().lower() == "content-length":
                try:
                    length = int(value.strip())
                except ValueError as exc:
                    raise LspProtocolError("invalid Content-Length") from exc
        else:
            raise LspProtocolError("too many header lines")
        if length is None or length < 0:
            raise LspProtocolError("missing Content-Length")
        if length > MAX_MESSAGE:
            raise LspProtocolError(f"message of {length} bytes exceeds the {MAX_MESSAGE}-byte limit")
        body = b""
        while len(body) < length:
            chunk = out.read(length - len(body))
            if not chunk:
                raise LspProtocolError("connection closed inside a message")
            body += chunk
        try:
            msg = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise LspProtocolError("message is not valid JSON") from exc
        if not isinstance(msg, dict):
            raise LspProtocolError("message is not a JSON object")
        return msg

    def _put(self, item: dict[str, Any] | BaseException) -> bool:
        while not self._stopped.is_set():
            try:
                self._inbox.put(item, timeout=0.5)
                return True
            except queue.Full:
                continue
        return False

    def _reader(self) -> None:
        try:
            while True:
                msg = self._read_frame()
                if msg is None:
                    self._put(EOFError("the language server closed the connection"))
                    return
                if not self._put(msg):
                    return
        except (LspProtocolError, OSError, ValueError) as exc:
            self._put(exc)

    def stop(self) -> None:
        """Stop the reader thread (call after the process is closed)."""
        self._stopped.set()

    def send(self, msg: dict[str, Any]) -> None:
        body = json.dumps({"jsonrpc": "2.0", **msg}, ensure_ascii=False).encode("utf-8")
        with self._write_lock:
            try:
                self.proc.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body)
                self.proc.stdin.flush()
            except (BrokenPipeError, OSError, ValueError) as exc:
                raise LspProtocolError("the language server is not accepting input") from exc

    def notify(self, method: str, params: Any) -> None:
        self.send({"method": method, "params": params})

    # -- dispatch -------------------------------------------------------------------------------------------
    def _handle(self, msg: dict[str, Any]) -> None:
        method = msg.get("method")
        if method is None:
            return
        if "id" in msg:  # a request from the server: answer, never act on it
            result: Any = None
            if method == "workspace/configuration":
                items = (msg.get("params") or {}).get("items") or []
                result = [None] * min(len(items), 100) if isinstance(items, list) else []
            self.send({"id": msg["id"], "result": result})
            return
        params = msg.get("params")
        if method == "textDocument/publishDiagnostics" and isinstance(params, dict):
            uri, diags = params.get("uri"), params.get("diagnostics")
            if isinstance(uri, str) and uri in self.wanted and isinstance(diags, list):
                self.diagnostics[uri] = diags[:MAX_DIAGNOSTICS]
        elif method == "window/logMessage" and isinstance(params, dict) and len(self.log) < 50:
            self.log.append(str(params.get("message", ""))[:MAX_TEXT])

    def pump(self, deadline: float) -> dict[str, Any] | None:
        """Handle one incoming message (returns it), or None when the deadline passes."""
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return None
        try:
            item = self._inbox.get(timeout=remaining)
        except queue.Empty:
            return None
        if isinstance(item, BaseException):
            raise LspProtocolError(str(item)) from item
        self._handle(item)
        return item

    def request(self, method: str, params: Any, timeout: float) -> Any:
        self._next_id += 1
        rid = self._next_id
        self.send({"id": rid, "method": method, "params": params})
        deadline = time.monotonic() + timeout
        while True:
            msg = self.pump(deadline)
            if msg is None:
                raise LspProtocolError(f"no answer to {method} within {timeout:g} s")
            if msg.get("id") == rid and "method" not in msg:
                if "error" in msg:
                    err = msg["error"] if isinstance(msg["error"], dict) else {}
                    raise LspProtocolError(f"{method} failed: {str(err.get('message', ''))[:MAX_TEXT]}")
                return msg.get("result")


def _int(v: Any, lo: int = 0, hi: int = 10_000_000) -> int:
    if isinstance(v, bool) or not isinstance(v, int) or not lo <= v <= hi:
        raise ValueError("position out of range")
    return v


def _convert(path: str, d: Any) -> LspDiagnostic | None:
    if not isinstance(d, dict):
        return None
    try:
        rng = d["range"]
        start, end = rng["start"], rng["end"]
        line, col = _int(start["line"]), _int(start["character"])
        end_line, end_col = _int(end["line"]), _int(end["character"])
    except (KeyError, TypeError, ValueError):
        return None
    sev = d.get("severity")
    code = d.get("code")
    source = d.get("source")
    return LspDiagnostic(
        path=path, line=line + 1, column=col + 1, end_line=end_line + 1, end_column=end_col + 1,
        severity=SEVERITY.get(sev, "error") if isinstance(sev, int) and not isinstance(sev, bool) else "error",
        source=str(source)[:100] if source is not None else None,
        code=str(code)[:100] if code is not None else None,
        message=str(d.get("message", ""))[:MAX_TEXT],
    )


def _document_uri(ws: Workspace, rel: str) -> str:
    return PurePosixPath(ws.sandbox_root, rel).as_uri()


def analyse(ws: Workspace, files: list[str], spec: ServerSpec = PYLSP, timeout: float = 120.0,
            per_file_wait: float = 30.0) -> LspReport:
    """Open each file in the language server and collect the diagnostics it publishes."""
    start = time.monotonic()
    skipped: list[dict[str, str]] = []
    texts: dict[str, str] = {}
    for rel in sorted(set(files)):
        if not rel.endswith(spec.extensions):
            skipped.append({"path": rel, "reason": f"not a {spec.language_id} file"})
            continue
        if len(texts) >= MAX_FILES:
            skipped.append({"path": rel, "reason": f"over the limit of {MAX_FILES} files per run"})
            continue
        try:
            p = ws.path(rel)
        except InvalidInputError:
            skipped.append({"path": rel, "reason": "path escapes the project"})
            continue
        if not p.is_file() or p.is_symlink():
            skipped.append({"path": rel, "reason": "not in the sandbox copy"})
            continue
        if p.stat().st_size > MAX_FILE_BYTES:
            skipped.append({"path": rel, "reason": f"larger than {MAX_FILE_BYTES} bytes"})
            continue
        texts[rel] = p.read_bytes().decode("utf-8", "replace")

    proc = ws.spawn(spec.argv(ws), timeout=timeout)
    conn = LspConnection(proc)
    version: str | None = None
    uris = {_document_uri(ws, rel): rel for rel in texts}
    try:
        try:
            init = conn.request("initialize", {
                "processId": None, "clientInfo": {"name": "yemendev"},
                "rootUri": PurePosixPath(ws.sandbox_root).as_uri(), "rootPath": ws.sandbox_root,
                "workspaceFolders": [{"uri": PurePosixPath(ws.sandbox_root).as_uri(), "name": "project"}],
                "capabilities": {"textDocument": {"publishDiagnostics": {"relatedInformation": False}},
                                 "workspace": {"configuration": True, "workspaceFolders": True}},
                "initializationOptions": spec.settings,
            }, timeout=min(60.0, max(1.0, timeout * 0.8)))  # answered before the watchdog fires
        except LspProtocolError as exc:
            proc.close(grace=0)
            conn.stop()
            tail = proc.stderr_tail
            if f"No module named {spec.module}" in tail or f"No module named '{spec.module}'" in tail:
                raise UnavailableError(f"language server '{spec.name}' is not installed for the "
                                       f"{proc.info['backend']} sandbox backend; {spec.install_hint}") from exc
            raise ExecutionFailedError(f"language server '{spec.name}' did not start: {exc}; "
                                       f"stderr: {tail[-500:]}") from exc
        info = (init or {}).get("serverInfo") if isinstance(init, dict) else None
        if isinstance(info, dict) and info.get("version") is not None:
            version = str(info["version"])[:50]
        conn.wanted = set(uris)
        conn.notify("initialized", {})
        conn.notify("workspace/didChangeConfiguration", {"settings": spec.settings})
        for uri, rel in uris.items():
            conn.notify("textDocument/didOpen", {"textDocument": {"uri": uri, "languageId": spec.language_id,
                                                                  "version": 1, "text": texts[rel]}})
        deadline = min(start + timeout - 5, time.monotonic() + per_file_wait + 0.05 * len(uris))
        while not set(uris) <= set(conn.diagnostics) and conn.pump(deadline) is not None:
            pass
        try:
            conn.request("shutdown", None, timeout=10)
            conn.notify("exit", None)
        except LspProtocolError:
            pass
    except LspProtocolError as exc:
        if not proc.timed_out:
            raise ExecutionFailedError(f"language server session failed: {exc}") from exc
    finally:
        proc.close()
        conn.stop()

    diagnostics: list[LspDiagnostic] = []
    for uri, rel in uris.items():
        for raw in conn.diagnostics.get(uri, []):
            c = _convert(rel, raw)
            if c is not None and len(diagnostics) < MAX_DIAGNOSTICS:
                diagnostics.append(c)
    diagnostics.sort(key=lambda d: (d.path, d.line, d.column, d.message))
    counts: dict[str, int] = {}
    for d in diagnostics:
        counts[d.severity] = counts.get(d.severity, 0) + 1
    without = sorted(rel for uri, rel in uris.items() if uri not in conn.diagnostics)
    return LspReport(
        server=spec.name, server_version=version, backend=str(proc.info["backend"]),
        network_isolated=bool(proc.info["network_isolated"]), files_requested=len(files),
        files_analysed=len(uris) - len(without), files_without_result=without, skipped=skipped,
        diagnostics=diagnostics, counts=counts, duration_seconds=round(time.monotonic() - start, 3),
        timed_out=proc.timed_out,
    )


def project_files(root: Path, language: str = "python") -> list[str]:
    """Files of a language in a project directory (generated and hidden directories excluded)."""
    from yemendev.twin.scanner import is_generated_dir

    spec = SERVERS[language]
    out: list[str] = []
    stack = [root]
    while stack:
        d = stack.pop()
        for p in sorted(d.iterdir()):
            if p.is_symlink():
                continue
            if p.is_dir():
                if not p.name.startswith(".") and p.name not in ("node_modules", "__pycache__") \
                        and not is_generated_dir(p):
                    stack.append(p)
            elif p.name.endswith(spec.extensions):
                out.append(p.relative_to(root).as_posix())
    return sorted(out)
