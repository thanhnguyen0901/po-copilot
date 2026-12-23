"""FastAPI entrypoint for PO Copilot."""

from __future__ import annotations

from fastapi import FastAPI

from po_copilot import __version__
from po_copilot.config import Settings

settings = Settings.from_env()
app = FastAPI(title="PO Copilot", version=__version__)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__, "env": settings.app_env}
