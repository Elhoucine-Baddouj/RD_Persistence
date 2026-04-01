"""
Routes d'agents dans le Teamserver C2
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from models import Agent, Task
from modules import C2Database
from datetime import datetime
import json

router = APIRouter(prefix="/api/agents", tags=["agents"])
db = C2Database()


@router.get("/", response_model=List[dict])
async def list_agents(
    status: Optional[str] = Query(None),
    listener_id: Optional[str] = Query(None)
):
    """
    Liste tous les agents connectés
    """
    agents = db.get_all_agents()
    
    # Filtre par statut
    if status:
        agents = [a for a in agents if a.get('status') == status]
    
    # Filtre par listener
    if listener_id:
        agents = [a for a in agents if a.get('listener_id') == listener_id]
    
    # Parse JSON fields
    for agent in agents:
        if isinstance(agent.get('system_info'), str):
            try:
                agent['system_info'] = json.loads(agent['system_info'])
            except:
                pass
    
    return agents


@router.get("/{agent_id}", response_model=dict)
async def get_agent(agent_id: str):
    """
    Récupère les détails d'un agent
    """
    agent = db.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found"
        )
    
    # Parse JSON fields
    if isinstance(agent.get('system_info'), str):
        try:
            agent['system_info'] = json.loads(agent['system_info'])
        except:
            pass
    
    return agent


@router.post("/{agent_id}/tasks")
async def create_task_for_agent(
    agent_id: str,
    command_type: str,
    command_args: dict = {},
    priority: int = 0,
    operator_id: str = "op_1",
    mitre_technique: Optional[str] = None
):
    """
    Crée une tâche pour un agent
    """
    # Vérifie que l'agent existe
    agent = db.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found"
        )
    
    # Génère les IDs
    import uuid
    task_id = str(uuid.uuid4())
    
    # Récupère le prochain request_id
    pending_tasks = db.get_pending_tasks(agent_id)
    request_id = len(pending_tasks) + 1
    
    # Crée la tâche
    task_data = {
        "task_id": task_id,
        "agent_id": agent_id,
        "request_id": request_id,
        "command_type": command_type,
        "command_args": command_args,
        "status": "staged",
        "priority": priority,
        "operator_id": operator_id,
        "mitre_technique": mitre_technique,
        "metadata": {}
    }
    
    db.add_task(task_data)
    
    return {
        "task_id": task_id,
        "agent_id": agent_id,
        "request_id": request_id,
        "status": "staged"
    }


@router.get("/{agent_id}/tasks", response_model=dict)
async def get_agent_tasks(agent_id: str):
    """
    Récupère les tâches d'un agent
    """
    agent = db.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found"
        )
    
    tasks = db.get_pending_tasks(agent_id)
    
    # Parse JSON fields
    for task in tasks:
        if isinstance(task.get('command_args'), str):
            try:
                task['command_args'] = json.loads(task['command_args'])
            except:
                pass
    
    return {
        "tasks": tasks,
        "total": len(tasks)
    }


@router.post("/{agent_id}/callback")
async def beacon_callback(agent_id: str, request_id: int, result: Optional[str] = None, error: Optional[str] = None):
    """
    Reçoit les résultats de tâches terminées (Beacon callback pattern)
    """
    agent = db.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found"
        )
    
    # Met à jour le timestamp last_seen
    db.update_agent_last_seen(agent_id)
    
    # Note: Trouver la tâche par request_id et agent_id
    # TODO: Implémenter la logique pour récupérer la tâche correcte
    
    db.log_execution(
        agent_id=agent_id,
        task_id=None,  # À déterminer
        command_type="unknown",  # À déterminer
        status="completed" if not error else "failed",
        result=result or error
    )
    
    return {
        "status": "acknowledged",
        "agent_id": agent_id
    }


@router.delete("/{agent_id}")
async def remove_agent(agent_id: str):
    """
    Supprime un agent (mark as dead)
    """
    agent = db.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found"
        )
    
    # TODO: Implémenter la suppression/marquage en tant que dead
    
    return {"status": "success", "agent_id": agent_id}


@router.post("/{agent_id}/update_status")
async def update_agent_status(agent_id: str, new_status: str):
    """
    Met à jour le statut d'un agent
    """
    valid_statuses = ["alive", "dead", "sleeping", "unknown"]
    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of {valid_statuses}"
        )
    
    agent = db.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found"
        )
    
    # TODO: Implémenter la mise à jour
    
    return {"status": "updated", "agent_id": agent_id, "new_status": new_status}
