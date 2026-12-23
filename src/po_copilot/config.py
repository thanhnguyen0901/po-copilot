"""Application settings, sandbox path validation, and safe secret checks."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional when running minimal unit tests
    load_dotenv = None


class MissingConfigError(RuntimeError):
    """Raised when a required environment variable is unset."""


class SandboxViolationError(PermissionError):
    """Raised when a file write attempts to leave the allowed output directory."""


@dataclass(frozen=True)
class Settings:
    project_root: Path
    source_dir: Path
    sops_dir: Path
    outputs_dir: Path
    db_path: Path
    openai_base_url: str
    openai_model: str
    openai_embedding_model: str
    app_env: str
    app_session_secret: str
    langsmith_tracing: bool
    langsmith_project: str
    max_model_calls_per_turn: int
    daily_token_budget: int
    a2a_timeout_seconds: int

    @classmethod
    def from_env(cls, project_root: Path | None = None) -> Settings:
        root = (project_root or Path(__file__).resolve().parents[2]).resolve()
        if load_dotenv is not None:
            load_dotenv(root / ".env", override=False)

        data_dir = root / "data"
        db_raw = os.getenv("APP_DB_PATH", "data/app.db")
        db_path = Path(db_raw)
        if not db_path.is_absolute():
            db_path = (root / db_path).resolve()

        return cls(
            project_root=root,
            source_dir=(data_dir / "source").resolve(),
            sops_dir=(data_dir / "source" / "sops").resolve(),
            outputs_dir=(data_dir / "outputs").resolve(),
            db_path=db_path,
            openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            openai_embedding_model=os.getenv(
                "OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"
            ),
            app_env=os.getenv("APP_ENV", "development"),
            app_session_secret=os.getenv("APP_SESSION_SECRET", "dev-only-secret"),
            langsmith_tracing=os.getenv("LANGSMITH_TRACING", "false").lower() == "true",
            langsmith_project=os.getenv("LANGSMITH_PROJECT", "po-copilot"),
            max_model_calls_per_turn=int(os.getenv("MAX_MODEL_CALLS_PER_TURN", "6")),
            daily_token_budget=int(os.getenv("DAILY_TOKEN_BUDGET", "200000")),
            a2a_timeout_seconds=int(os.getenv("A2A_TIMEOUT_SECONDS", "30")),
        )

    def resolve_output_path(self, filename: str | Path) -> Path:
        """Resolve a writable path strictly inside `outputs_dir` (NFR-03)."""
        target = Path(filename)
        resolved = (
            target.resolve()
            if target.is_absolute()
            else (self.outputs_dir / target).resolve()
        )
        if not resolved.is_relative_to(self.outputs_dir) or resolved == self.outputs_dir:
            raise SandboxViolationError(
                f"Write blocked outside allowed outputs directory: {filename}"
            )
        return resolved


def require_env_var(var_name: str) -> str:
    """Return a required secret env var or raise with only the variable name."""
    value = os.getenv(var_name, "").strip()
    if not value:
        raise MissingConfigError(
            f"Missing required environment variable: {var_name}. Configure it in .env."
        )
    return value
