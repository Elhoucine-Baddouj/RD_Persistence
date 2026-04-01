"""
Modèles Tâches - Représente les commandes envoyées aux agents
Pattern inspiré par Havoc's async task model
"""
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, Any, List
import json


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class CommandType(str, Enum):
    """Types de commandes supportées"""
    # Reconnaissance
    EXECUTE_COMMAND = "execute_command"
    GET_SYSTEM_INFO = "get_system_info"
    LIST_PROCESSES = "list_processes"
    GET_CURRENT_USER = "get_current_user"
    
    # Persistence
    ADD_RUN_KEY = "add_run_key"
    ADD_SCHEDULED_TASK = "add_scheduled_task"
    ADD_WMI_EVENT = "add_wmi_event"
    ADD_DLL_HIJACK = "add_dll_hijack"
    ADD_STARTUP_FOLDER = "add_startup_folder"
    ADD_SERVICE = "add_service"
    ADD_IMAGE_HIJACK = "add_image_hijack"
    
    # Gestion agent
    SLEEP = "sleep"
    EXIT = "exit"
    UPDATE_AGENT = "update_agent"
    LOAD_EXTENSION = "load_extension"


class TaskStatus(str, Enum):
    """États d'une tâche"""
    STAGED = "staged"           # Créée, pas assignée
    SENT = "sent"               # Envoyée à l'agent
    ACKNOWLEDGED = "acknowledged"  # Agent l'a reçue
    RUNNING = "running"         # En cours d'exécution
    COMPLETED = "completed"     # Terminée avec succès
    FAILED = "failed"           # Erreur lors exécution
    TIMEOUT = "timeout"         # Timeout
    CANCELLED = "cancelled"     # Annulée


class Task(BaseModel):
    """Modèle tâche principal"""
    task_id: str = Field(..., description="Unique task ID (UUID)")
    agent_id: str = Field(..., description="Target agent ID")
    request_id: int = Field(..., description="Sequential request ID for async tracking")
    command_type: CommandType = Field(..., description="Type of command")
    command_args: Dict[str, Any] = Field(default_factory=dict, description="Command arguments")
    status: TaskStatus = Field(default=TaskStatus.STAGED)
    priority: int = Field(default=0, description="Task priority (0=normal, 1=high)")
    operator_id: str = Field(..., description="Operator who created this task")
    created_at: datetime = Field(default_factory=_utc_now)
    sent_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[str] = None
    error: Optional[str] = None
    mitre_technique: Optional[str] = None  # e.g., "T1547.001"
    metadata: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "task_id": "task_550e8400-e29b-41d4",
                "agent_id": "agent_550e8400-e29b-41d4",
                "request_id": 1,
                "command_type": "add_run_key",
                "command_args": {
                    "subkey": "Software\\\\Microsoft\\\\Windows\\\\CurrentVersion\\\\Run",
                    "value_name": "persistence",
                    "value_data": "C:\\\\malware.exe",
                },
                "operator_id": "op_1",
                "mitre_technique": "T1547.001",
            }
        }
    )


class CreateTaskRequest(BaseModel):
    """Requête pour créer une tâche"""
    agent_id: str
    command_type: CommandType
    command_args: Dict[str, Any] = Field(default_factory=dict)
    priority: int = Field(default=0)
    operator_id: str
    mitre_technique: Optional[str] = None


class TaskResponse(BaseModel):
    """Réponse tâche avec résultats"""
    task_id: str
    agent_id: str
    request_id: int
    status: TaskStatus
    result: Optional[str] = None
    error: Optional[str] = None
    completed_at: Optional[datetime] = None


class BeaconCallback(BaseModel):
    """Structure de callback d'un Beacon"""
    agent_id: str
    request_id: int
    status: str
    result: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=_utc_now)


class TaskListResponse(BaseModel):
    """Liste des tâches pour un agent"""
    tasks: List[Dict[str, Any]]
    total: int
