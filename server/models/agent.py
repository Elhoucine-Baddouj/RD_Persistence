"""
Modèles Agent - Représente les agents C2 connectés
Pattern inspiré par Havoc & Cobalt Strike
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, List


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AgentStatus(str, Enum):
    """États possibles d'un agent"""
    ALIVE = "alive"
    DEAD = "dead"
    SLEEPING = "sleeping"
    UNKNOWN = "unknown"


class SystemInfo(BaseModel):
    """Informations système de la machine cible"""
    os: str = Field(..., description="System OS (e.g., Windows 10)")
    hostname: str = Field(..., description="Computer hostname")
    username: str = Field(..., description="Current user")
    domain: str = Field(..., description="Domain name")
    pid: int = Field(..., description="Process ID")
    architecture: str = Field(..., description="System architecture (x86/x64)")
    privileges: str = Field(..., description="Privilege level (user/admin/system)")


class Agent(BaseModel):
    """Modèle agent principal"""
    agent_id: str = Field(..., description="Unique agent identifier (UUID)")
    listener_id: str = Field(..., description="Listener ID used for callback")
    hostname: str = Field(..., description="Target hostname")
    username: str = Field(..., description="Target username")
    process_id: int = Field(..., description="Agent process ID")
    ip_address: str = Field(..., description="Agent external IP")
    first_seen: datetime = Field(default_factory=_utc_now)
    last_seen: datetime = Field(default_factory=_utc_now)
    status: AgentStatus = Field(default=AgentStatus.ALIVE)
    system_info: SystemInfo = Field(..., description="Complete system information")
    agent_version: str = Field(default="1.0.0")
    privileges: str = Field(default="user")
    sleep_interval: int = Field(default=5, description="Beacon sleep interval in seconds")
    jitter: float = Field(default=0.2, description="Jitter percentage (0-1)")
    operating_system: str = Field(default="Windows")
    hostname_domain: str = Field(default="")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "agent_id": "550e8400-e29b-41d4-a716-446655440000",
                "listener_id": "listener_1",
                "hostname": "WORKSTATION-01",
                "username": "admin",
                "process_id": 4820,
                "ip_address": "192.168.1.100",
                "system_info": {
                    "os": "Windows 10",
                    "hostname": "WORKSTATION-01",
                    "username": "admin",
                    "domain": "CORP",
                    "pid": 4820,
                    "architecture": "x64",
                    "privileges": "admin",
                },
            }
        }
    )


class RegisterAgentRequest(BaseModel):
    """Requête d'enregistrement d'un nouvel agent"""
    listener_id: str
    hostname: str
    username: str
    process_id: int
    system_info: SystemInfo
    agent_version: str = "1.0.0"
    privileges: str = "user"
    operating_system: str = "Windows"


class RegisterAgentResponse(BaseModel):
    """Réponse à l'enregistrement d'agent"""
    agent_id: str
    status: str = "registered"
    sleep_interval: int
    jitter: float
