"""
Configuration du Framework C2
"""
import os
from pathlib import Path

# Répertoires
BASE_DIR = Path(__file__).resolve().parent
SERVER_DIR = BASE_DIR / "server"
AGENT_DIR = BASE_DIR / "agent"

# Configuration Server
SERVER_HOST = os.getenv("C2_SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("C2_SERVER_PORT", "8000"))
DEBUG = os.getenv("C2_DEBUG", "False") == "True"

# Configuration Database
DB_PATH = os.getenv("C2_DB_PATH", str(BASE_DIR / "c2_framework.db"))

# Configuration SSL/TLS
USE_SSL = os.getenv("C2_USE_SSL", "False") == "True"
CERT_FILE = os.getenv("C2_CERT_FILE", "")
KEY_FILE = os.getenv("C2_KEY_FILE", "")

# Configuration JWT
JWT_SECRET = os.getenv("C2_JWT_SECRET", "your-super-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Configuration Agent
AGENT_BEACON_INTERVAL = int(os.getenv("AGENT_BEACON_INTERVAL", "5"))
AGENT_JITTER = float(os.getenv("AGENT_JITTER", "0.2"))
MAX_AGENT_TIMEOUT = int(os.getenv("MAX_AGENT_TIMEOUT", "60"))

# Configuration MITRE
ENABLE_MITRE_MAPPING = os.getenv("ENABLE_MITRE_MAPPING", "True") == "True"

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", str(BASE_DIR / "logs" / "c2.log"))

# Create logs directory
Path(BASE_DIR / "logs").mkdir(exist_ok=True)
