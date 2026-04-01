"""
Middleware d'authentification pour le Teamserver C2
"""
from fastapi import HTTPException, Depends, status, Header
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict
import uuid


class JWTManager:
    """Gestionnaire de tokens JWT"""
    
    SECRET_KEY = "your-secret-key-change-this-in-production"  # À changer en production!
    ALGORITHM = "HS256"
    TOKEN_EXPIRE_MINUTES = 1440  # 24 heures

    @staticmethod
    def utcnow() -> datetime:
        return datetime.now(timezone.utc)
    
    @staticmethod
    def create_token(operator_id: str, username: str) -> str:
        """Crée un token JWT"""
        payload = {
            'operator_id': operator_id,
            'username': username,
            'exp': JWTManager.utcnow() + timedelta(minutes=JWTManager.TOKEN_EXPIRE_MINUTES),
            'iat': JWTManager.utcnow()
        }
        token = jwt.encode(payload, JWTManager.SECRET_KEY, algorithm=JWTManager.ALGORITHM)
        return token
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict]:
        """Vérifie et décode un token JWT"""
        try:
            payload = jwt.decode(token, JWTManager.SECRET_KEY, algorithms=[JWTManager.ALGORITHM])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expiré"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token invalide"
            )


class APIKeyManager:
    """Gestionnaire de clés API pour l'authentification agent"""
    
    def __init__(self):
        self.api_keys: Dict[str, Dict] = {
            "agent_default_key": {
                "listener_id": "listener_1",
                "active": True,
                "created": JWTManager.utcnow()
            }
        }
    
    def generate_agent_key(self, listener_id: str) -> str:
        """Génère une clé API pour un agent"""
        key = f"agent_{uuid.uuid4().hex[:16]}"
        self.api_keys[key] = {
            "listener_id": listener_id,
            "active": True,
            "created": JWTManager.utcnow()
        }
        return key
    
    def validate_agent_key(self, api_key: str) -> Optional[str]:
        """Valide une clé API et retourne le listener_id"""
        if api_key in self.api_keys:
            key_data = self.api_keys[api_key]
            if key_data.get("active"):
                return key_data.get("listener_id")
        return None
    
    def revoke_key(self, api_key: str):
        """Révoque une clé API"""
        if api_key in self.api_keys:
            self.api_keys[api_key]["active"] = False


class RBACManager:
    """Gestionnaire du contrôle d'accès basé sur les rôles"""
    
    ROLES = {
        "admin": ["read", "write", "delete", "configure", "manage_operators"],
        "red_team_lead": ["read", "write", "delete", "manage_tasks"],
        "operator": ["read", "write", "manage_tasks"],
        "auditor": ["read"]
    }
    
    RESOURCE_PERMISSIONS = {
        "agents:read": ["admin", "red_team_lead", "operator", "auditor"],
        "agents:write": ["admin", "red_team_lead"],
        "tasks:create": ["admin", "red_team_lead", "operator"],
        "tasks:execute": ["admin", "red_team_lead", "operator"],
        "tasks:delete": ["admin"],
        "listeners:manage": ["admin"],
        "operators:manage": ["admin"],
        "reports:export": ["admin", "red_team_lead", "operator", "auditor"]
    }
    
    @staticmethod
    def check_permission(role: str, resource: str) -> bool:
        """Vérifie si un rôle a la permission pour une ressource"""
        allowed_roles = RBACManager.RESOURCE_PERMISSIONS.get(resource, [])
        return role in allowed_roles
    
    @staticmethod
    def get_role_permissions(role: str) -> list:
        """Récupère les permissions pour un rôle"""
        return RBACManager.ROLES.get(role, [])


# Instance globales
jwt_manager = JWTManager()
api_key_manager = APIKeyManager()
rbac_manager = RBACManager()
