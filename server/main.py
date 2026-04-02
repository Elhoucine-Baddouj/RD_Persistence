import os
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import logging
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, os.path.dirname(__file__))

from modules import listener_manager
from routes import agents_safe as agents, auth_safe as auth, listeners_safe as listeners


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
WEB_STATIC_DIR = os.path.join(BASE_DIR, "web", "static")


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Defensive Listener Lab started")
    logger.info("Documentation available at: http://127.0.0.1:8000/api/docs")
    try:
        yield
    finally:
        logger.info("Defensive Listener Lab stopped")


app = FastAPI(
    title="Defensive Listener Lab",
    description="Localhost-only listener simulation and monitoring service",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "::1"])

app.include_router(auth.router)
app.include_router(agents.router)
app.include_router(listeners.router)

if os.path.isdir(WEB_STATIC_DIR):
    app.mount("/static", StaticFiles(directory=WEB_STATIC_DIR), name="static")


@app.get("/", tags=["ui"])
async def root():
    """Dashboard UI."""
    dashboard_path = os.path.join(WEB_STATIC_DIR, "dashboard.html")
    if os.path.isfile(dashboard_path):
        return FileResponse(dashboard_path)
    return {
        "status": "online",
        "service": "Defensive Listener Lab",
        "version": "1.0.0",
        "timestamp": _utc_now_iso(),
        "note": "dashboard.html not found",
    }


@app.get("/api/status", tags=["status"])
async def api_status():
    """Basic status endpoint."""
    return {
        "status": "online",
        "service": "Defensive Listener Lab",
        "version": "1.0.0",
        "timestamp": _utc_now_iso(),
        "mode": "defensive-simulation",
    }


@app.get("/api/health", tags=["status"])
async def health_check():
    """Detailed health check for the local lab."""
    agents_list = listener_manager.list_simulated_agents()
    summary = listener_manager.get_summary()
    return {
        "status": "healthy",
        "mode": "defensive-simulation",
        "timestamp": _utc_now_iso(),
        "agents": {
            "total": len(agents_list),
            "alive": len([a for a in agents_list if a.get("status") == "alive"]),
            "dead": len([a for a in agents_list if a.get("status") == "dead"]),
        },
        "listeners": summary,
        "storage": {
            "mode": "in-memory",
            "note": "listeners and simulated agents are kept in memory for the current process",
        },
    }


if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000

    if len(sys.argv) > 1:
        port = int(sys.argv[1])

    logger.info("Starting Defensive Listener Lab on %s:%s", host, port)
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )
