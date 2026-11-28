"""Platform configuration.

Configuration comes from (in order of precedence): explicit arguments, environment
variables prefixed ``YEMENDEV_``, then defaults. Secrets are never stored here: remote
model API keys are referenced by *environment variable name* only.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

from pydantic import BaseModel, Field, field_validator


class SandboxSettings(BaseModel):
    timeout_seconds: float = Field(default=120.0, gt=0, le=3600)
    max_memory_mb: int = Field(default=2048, ge=64)
    max_file_size_mb: int = Field(default=256, ge=1)
    # Process backend, with a dedicated sandbox uid: at most this many processes for that uid (RLIMIT_NPROC; it
    # is per uid, so concurrent runs share it). The docker backend uses docker_pids_limit per container.
    max_processes: int = Field(default=512, ge=16, le=65536)
    max_output_bytes: int = Field(default=200_000, ge=1024)
    # "required": refuse to run if network isolation cannot be applied.
    # "best_effort": apply when possible and record whether it was applied.
    # "disabled": do not isolate (recorded in evidence).
    network_isolation: str = Field(default="best_effort")
    python_executable: str = Field(default=sys.executable)
    # Node.js for JavaScript/TypeScript test suites (process backend; the docker backend uses the image's
    # `node`). None = not available: JS/TS suites are reported as not runnable, never as passing.
    node_executable: str | None = Field(default_factory=lambda: shutil.which("node"))
    # A project's top-level node_modules is copied into each workspace (never linked: sandboxed code must not
    # be able to change the real dependencies) up to this size; above it, it is left out and that is recorded.
    max_node_modules_mb: int = Field(default=1024, ge=0)
    # Run untrusted code as this uid/gid. None = auto: 65534 (nobody) when the platform runs as root.
    run_as_uid: int | None = None
    run_as_gid: int | None = None
    # "required": refuse to run untrusted code as the platform's own user.
    # "best_effort": drop privileges when possible; record whether it happened.
    privilege_separation: str = Field(default="best_effort")
    # Execution backend: "process" (rlimits + netns + uid drop), "docker" (container; required - never falls
    # back silently), or "auto" (docker when usable, else process; the choice is recorded per run).
    backend: str = Field(default="auto")
    # Process backend only: run untrusted code even if its identity can reach a container-runtime socket
    # (docker/containerd/podman = root-equivalent). Off by default; when on, every run records the exposure.
    allow_runtime_socket_exposure: bool = False
    docker_binary: str = "docker"
    docker_image: str = "yemendev-sandbox:py3.13"
    docker_pids_limit: int = Field(default=256, ge=16, le=65536)
    docker_cpus: float = Field(default=2.0, gt=0, le=256)
    docker_tmpfs_mb: int = Field(default=256, ge=16, le=65536)
    # Set by ORION for queue runs: containers get the label org.yemendev.run=<run_label> so a killed run's
    # containers can be found and removed.
    run_label: str | None = Field(default=None, pattern=r"^[a-z0-9_]{1,64}$")

    @field_validator("backend")
    @classmethod
    def _check_backend(cls, v: str) -> str:
        if v not in {"process", "docker", "auto"}:
            raise ValueError("backend must be process|docker|auto")
        return v

    @field_validator("privilege_separation")
    @classmethod
    def _check_priv(cls, v: str) -> str:
        if v not in {"required", "best_effort"}:
            raise ValueError("privilege_separation must be required|best_effort")
        return v

    def sandbox_identity(self) -> tuple[int, int] | None:
        """(uid, gid) untrusted code runs as, or None if it would run as the platform user."""
        if self.run_as_uid is not None:
            return self.run_as_uid, self.run_as_gid if self.run_as_gid is not None else self.run_as_uid
        if os.geteuid() == 0:
            return 65534, 65534
        return None

    @field_validator("network_isolation")
    @classmethod
    def _check_mode(cls, v: str) -> str:
        if v not in {"required", "best_effort", "disabled"}:
            raise ValueError("network_isolation must be required|best_effort|disabled")
        return v


class OrionSettings(BaseModel):
    """Background execution of queued tasks (directive 5.2)."""

    workers: int = Field(default=1, ge=0, le=32)            # per `yemendev serve` / `yemendev worker` process
    max_concurrent_runs: int = Field(default=4, ge=1, le=256)  # across all worker processes sharing the DB
    run_timeout_seconds: int = Field(default=3600, ge=10, le=86400)  # default per-run wall-clock budget
    max_attempts: int = Field(default=3, ge=1, le=10)       # default attempts for transient failures
    retry_base_seconds: float = Field(default=5.0, gt=0, le=3600)  # backoff: base * 2^(attempt-1), capped
    retry_max_seconds: float = Field(default=300.0, gt=0, le=86400)
    heartbeat_seconds: float = Field(default=30.0, ge=1, le=3600)  # a claim not renewed for this long is stale
    poll_seconds: float = Field(default=1.0, gt=0, le=60)


class ModelSettings(BaseModel):
    """Optional OpenAI-compatible endpoint (llama.cpp server, Ollama, vLLM, hosted)."""

    base_url: str | None = None
    model: str | None = None
    api_key_env: str | None = None  # name of env var holding the key, never the key itself
    timeout_seconds: float = 60.0
    max_tokens: int = 2048


class Settings(BaseModel):
    data_dir: Path
    # Projects may only be registered under these roots (empty = any directory).
    allowed_project_roots: list[Path] = Field(default_factory=list)
    approval_ttl_seconds: int = Field(default=3600, ge=30, le=7 * 86400)
    token_ttl_days: int = Field(default=90, ge=1, le=366)
    # API rate limits (per credential / per client IP for failed authentication). In-process only.
    rate_limit_per_minute: int = Field(default=600, ge=1)
    rate_limit_burst: int = Field(default=120, ge=1)
    auth_failures_per_minute: int = Field(default=30, ge=1)
    sandbox: SandboxSettings = Field(default_factory=SandboxSettings)
    model: ModelSettings = Field(default_factory=ModelSettings)
    orion: OrionSettings = Field(default_factory=OrionSettings)

    @property
    def db_path(self) -> Path:
        return self.data_dir / "yemendev.sqlite3"

    @property
    def keys_dir(self) -> Path:
        return self.data_dir / "keys"

    @property
    def checkpoints_dir(self) -> Path:
        return self.data_dir / "checkpoints"

    # Sandbox workspaces must NOT live inside data_dir: untrusted code runs there.
    workspaces_root: Path | None = None
    # Built web UI (apps/web/dist). None = the repository checkout's apps/web/dist, if it was built.
    web_dir: Path | None = None

    @property
    def workspaces_dir(self) -> Path:
        if self.workspaces_root is not None:
            return self.workspaces_root
        return Path(tempfile.gettempdir()) / f"yemendev-workspaces-{os.geteuid()}"

    @classmethod
    def from_env(cls, data_dir: Path | None = None) -> Settings:
        env = os.environ
        dd = data_dir or Path(env.get("YEMENDEV_DATA_DIR", Path.cwd() / ".yemendev"))
        roots = [Path(p) for p in env.get("YEMENDEV_ALLOWED_ROOTS", "").split(os.pathsep) if p]
        sandbox = SandboxSettings(
            network_isolation=env.get("YEMENDEV_NETWORK_ISOLATION", "best_effort"),
            timeout_seconds=float(env.get("YEMENDEV_SANDBOX_TIMEOUT", "120")),
            python_executable=env.get("YEMENDEV_PYTHON", sys.executable),
            node_executable=env.get("YEMENDEV_NODE") or shutil.which("node"),
            backend=env.get("YEMENDEV_SANDBOX_BACKEND", "auto"),
            docker_image=env.get("YEMENDEV_SANDBOX_IMAGE", "yemendev-sandbox:py3.13"),
        )
        model = ModelSettings(
            base_url=env.get("YEMENDEV_MODEL_BASE_URL") or None,
            model=env.get("YEMENDEV_MODEL_NAME") or None,
            api_key_env=env.get("YEMENDEV_MODEL_API_KEY_ENV") or None,
        )
        orion = OrionSettings.model_validate({k: env[e] for k, e in [
            ("workers", "YEMENDEV_WORKERS"), ("max_concurrent_runs", "YEMENDEV_MAX_CONCURRENT_RUNS"),
            ("run_timeout_seconds", "YEMENDEV_RUN_TIMEOUT"), ("max_attempts", "YEMENDEV_MAX_ATTEMPTS")]
            if env.get(e)})
        limits = {k: int(env[e]) for k, e in [("rate_limit_per_minute", "YEMENDEV_RATE_LIMIT_PER_MINUTE"),
                                                ("rate_limit_burst", "YEMENDEV_RATE_LIMIT_BURST"),
                                                ("auth_failures_per_minute", "YEMENDEV_AUTH_FAILURES_PER_MINUTE"),
                                                ("token_ttl_days", "YEMENDEV_TOKEN_TTL_DAYS")] if env.get(e)}
        web = {"web_dir": Path(env["YEMENDEV_WEB_DIR"]).resolve()} if env.get("YEMENDEV_WEB_DIR") else {}
        return cls.model_validate({"data_dir": dd.resolve(), "allowed_project_roots": roots, "sandbox": sandbox,
                                   "model": model, "orion": orion, **limits, **web})

    def ensure_dirs(self) -> None:
        for d in (self.data_dir, self.keys_dir, self.checkpoints_dir):
            d.mkdir(parents=True, exist_ok=True)
            os.chmod(d, 0o700)  # platform state is private to the platform's OS user
        ws = self.workspaces_dir
        if ws.resolve().is_relative_to(self.data_dir.resolve()):
            raise ValueError("workspaces directory must be outside the data directory")
        ws.mkdir(parents=True, exist_ok=True)
        # world-traversable (each workspace inside is 0700 and owned by the sandbox uid), not listable
        os.chmod(ws, 0o711)  # noqa: S103 - traverse-only; sandbox uid must reach its own 0700 workspace
