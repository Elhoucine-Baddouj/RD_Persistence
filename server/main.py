import os
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import logging
import uvicorn
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

sys.path.insert(0, os.path.dirname(__file__))

from models import RegisterAgentRequest
from modules import C2Database, C2Encryption, MITREPersistenceTechniques, listener_manager
from routes import agents_safe as agents, auth_safe as auth, listeners_safe as listeners


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


BASE_DIR = os.path.dirname(os.path.dirname(__file__))
WEB_STATIC_DIR = os.path.join(BASE_DIR, "web", "static")
db = C2Database()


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
        db.disconnect()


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
        "database": {
            "path": db.db_path,
            "connected": db.connection is not None,
            "note": "legacy SQLite storage is available but listeners run in-memory in lab mode",
        },
    }


@app.get("/api/mitre/techniques", tags=["mitre"])
async def get_mitre_techniques():
    """Return persistence techniques for defensive mapping."""
    techniques = MITREPersistenceTechniques.get_all_techniques()
    formatted = {}
    for code, data in techniques.items():
        formatted[code] = {
            "name": data["name"],
            "subtechniques": data.get("subtechniques", {}),
            "url": MITREPersistenceTechniques.get_technique_url(code),
        }
    return formatted


@app.get("/api/mitre/technique/{code}", tags=["mitre"])
async def get_mitre_technique(code: str):
    """Return one persistence technique entry."""
    info = MITREPersistenceTechniques.get_mitre_info(code)
    if not info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Technique {code} not found",
        )

    info["url"] = MITREPersistenceTechniques.get_technique_url(code)
    return info


@app.post("/api/test/encrypt", tags=["test"])
async def test_encryption(plaintext: str):
    """Simple crypto self-test used by the lab."""
    key = b"\x00" * 32
    encrypted = C2Encryption.encrypt(plaintext.encode(), key)
    decrypted = C2Encryption.decrypt(encrypted, key)
    return {
        "original": plaintext,
        "encrypted_hex": encrypted.hex(),
        "decrypted": decrypted.decode(),
        "match": plaintext == decrypted.decode(),
    }


@app.post("/api/test/register-agent", tags=["test"])
async def test_register_agent():
    """Create a sample simulated registration against the local listener lab."""
    from models import SystemInfo

    if not listener_manager.get_listener("listener_1"):
        listener_manager.create_listener(
            {
                "listener_id": "listener_1",
                "name": "Test Listener",
                "protocol": "https",
                "host": "127.0.0.1",
                "port": 8443,
                "enabled": True,
            },
            skip_validation=True,
        )

    request = RegisterAgentRequest(
        listener_id="listener_1",
        hostname="WORKSTATION-01",
        username="admin",
        process_id=4820,
        system_info=SystemInfo(
            os="Windows 10",
            hostname="WORKSTATION-01",
            username="admin",
            domain="CORP",
            pid=4820,
            architecture="x64",
            privileges="admin",
        ),
        agent_version="1.0.0",
    )
    return await auth.register_agent(request)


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
