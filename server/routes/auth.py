"""
Routes d'authentification et agent registration
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi import APIRouter, HTTPException, Depends, status, Header
from typing import Optional
from models import RegisterAgentRequest, RegisterAgentResponse, Agent
from middleware.auth import jwt_manager, api_key_manager
from modules import C2Database
import uuid
from datetime import datetime

router = APIRouter(prefix="/api/auth", tags=["authentication"])
db = C2Database()


@router.post("/register", response_model=RegisterAgentResponse)
async def register_agent(request: RegisterAgentRequest):
    """
    Enregistre un nouvel agent dans le C2
    Pattern inspiré par Havoc's agent registration
    """
    try:
        # Génère l'ID unique pour l'agent
        agent_id = str(uuid.uuid4())
        
        # Crée l'entité agent
        agent_data = {
            "agent_id": agent_id,
            "listener_id": request.listener_id,
            "hostname": request.hostname,
            "username": request.username,
            "process_id": request.process_id,
            "ip_address": "0.0.0.0",  # À remplir depuis la requête
            "system_info": request.system_info.dict(),
            "agent_version": request.agent_version,
            "privileges": request.privileges,
            "sleep_interval": 5,
            "jitter": 0.2,
            "operating_system": request.operating_system
        }
        
        # Sauvegarde dans la BD
        db.add_agent(agent_data)
        
        # Génère une clé API pour cet agent
        api_key = api_key_manager.generate_agent_key(request.listener_id)
        
        return RegisterAgentResponse(
            agent_id=agent_id,
            status="registered",
            sleep_interval=5,
            jitter=0.2
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login")
async def login(username: str, password: str):
    """
    Authentifie un opérateur (Red Teamer)
    """
    # TODO: Implémenter la mécanisme d'authentification réelle
    # Pour maintenant, simple mock
    
    if username == "admin" and password == "password":
        token = jwt_manager.create_token("op_1", username)
        return {
            "access_token": token,
            "token_type": "bearer",
            "operator_id": "op_1"
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


@router.get("/verify")
async def verify_token(authorization: Optional[str] = Header(None)):
    """
    Vérifie un token JWT
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    payload = jwt_manager.verify_token(token)
    return {
        "valid": True,
        "operator_id": payload.get("operator_id"),
        "username": payload.get("username")
    }


@router.post("/agent/verify")
async def verify_agent_key(api_key: str):
    """
    Vérifie une clé API d'agent
    """
    listener_id = api_key_manager.validate_agent_key(api_key)
    if listener_id:
        return {
            "valid": True,
            "listener_id": listener_id
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
