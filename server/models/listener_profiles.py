"""
Listener Profiles - Profils prédéfinis pour les communications C2
Inspiré par Havoc Framework et Adaptix
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum


class ProfileType(str, Enum):
    """Types de profils disponibles"""
    DEFAULT = "default"
    AMAZON = "amazon"
    GOOGLE = "google"
    MS365 = "ms365"
    CLOUDFLARE = "cloudflare"
    AZURE = "azure"
    GITHUB = "github"
    SLACK = "slack"
    CUSTOM = "custom"


class ProxyConfig(BaseModel):
    """Configuration du proxy"""
    enabled: bool = Field(default=False)
    proxy_type: str = Field(default="http", description="http, https, socks5")
    host: str = Field(default="", description="Proxy hostname or IP")
    port: int = Field(default=8080)
    username: Optional[str] = None
    password: Optional[str] = None
    verify_ssl: bool = Field(default=True)

    class Config:
        json_schema_extra = {
            "example": {
                "enabled": True,
                "proxy_type": "http",
                "host": "proxy.company.com",
                "port": 8080,
                "username": "user",
                "password": "pass"
            }
        }


class SSLConfig(BaseModel):
    """Configuration SSL/TLS avancée"""
    use_ssl: bool = Field(default=True)
    cert_file: Optional[str] = None
    key_file: Optional[str] = None
    ca_cert: Optional[str] = None
    verify_peer: bool = Field(default=False)
    cipher_suites: Optional[List[str]] = Field(default_factory=list)
    tls_version: str = Field(default="1.3", description="TLS 1.2 ou 1.3")
    cert_expiry_days: int = Field(default=365)
    self_signed: bool = Field(default=True)

    class Config:
        json_schema_extra = {
            "example": {
                "use_ssl": True,
                "self_signed": True,
                "tls_version": "1.3",
                "verify_peer": False
            }
        }


class HTTPConfig(BaseModel):
    """Configuration HTTP personnalisée"""
    method: str = Field(default="POST", description="HTTP method")
    uris: List[str] = Field(
        default_factory=lambda: ["/api/status", "/updates/check.php"],
        description="Callback URIs"
    )
    user_agents: List[str] = Field(
        default_factory=lambda: ["Mozilla/5.0 (Windows NT 10.0; Win64; x64)"],
        description="User-Agent patterns"
    )
    headers: Dict[str, str] = Field(
        default_factory=dict,
        description="Custom HTTP headers"
    )
    callback_port: int = Field(default=443)
    host_rotation: bool = Field(default=False)
    
    class Config:
        json_schema_extra = {
            "example": {
                "method": "POST",
                "uris": ["/api/v1/beacon", "/client/beacon"],
                "user_agents": ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"],
                "headers": {"X-Beacon-Id": "beacon123", "Accept": "*/*"},
                "callback_port": 443
            }
        }


class ResponseConfig(BaseModel):
    """Configuration des réponses HTTP"""
    page_404: str = Field(default="<html><body>404 Not Found</body></html>")
    page_error: str = Field(default="<html><body>500 Internal Server Error</body></html>")
    page_payload: str = Field(default="<html><body>OK</body></html>")
    response_headers: Dict[str, str] = Field(
        default_factory=lambda: {"Content-Type": "text/html; charset=utf-8"},
        description="Response headers"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "page_404": "<html><body>404</body></html>",
                "page_error": "<html><body>500</body></html>",
                "page_payload": "<html><body>OK</body></html>"
            }
        }


class BeaconConfig(BaseModel):
    """Configuration Beacon (communication settings)"""
    beacon_interval: int = Field(default=5, description="Sleep interval in seconds")
    jitter: float = Field(default=0.0, description="Jitter percentage (0.0-1.0)")
    max_retries: int = Field(default=3)
    retry_delay: int = Field(default=5)
    timeout: int = Field(default=10)
    
    # Sleep Obfuscation
    use_sleep_obfuscation: bool = Field(default=False)
    sleep_obfuscation_type: str = Field(
        default="none",
        description="none, ekko, ziliean, threadwait"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "beacon_interval": 5,
                "jitter": 0.3,
                "max_retries": 3,
                "use_sleep_obfuscation": True,
                "sleep_obfuscation_type": "ekko"
            }
        }


class EncryptionConfig(BaseModel):
    """Configuration d'encryptage"""
    encryption_type: str = Field(default="aes-256-gcm")
    key: Optional[str] = None  # Hex string
    iv: Optional[str] = None
    generate_key: bool = Field(default=True)
    hmac_enabled: bool = Field(default=True)

    class Config:
        json_schema_extra = {
            "example": {
                "encryption_type": "aes-256-gcm",
                "generate_key": True,
                "hmac_enabled": True
            }
        }


class DomainFrontingConfig(BaseModel):
    """Configuration Domain Fronting"""
    enabled: bool = Field(default=False)
    front_domain: Optional[str] = None
    real_domain: Optional[str] = None
    domain_header: str = Field(default="Host")

    class Config:
        json_schema_extra = {
            "example": {
                "enabled": True,
                "front_domain": "amazonaws.com",
                "real_domain": "c2.attacker.com"
            }
        }


class ListenerProfile(BaseModel):
    """Profil complet de listener"""
    profile_id: str = Field(..., description="Unique profile identifier")
    profile_name: str = Field(..., description="Human-readable profile name")
    profile_type: ProfileType = Field(default=ProfileType.CUSTOM)
    description: Optional[str] = None
    
    # Main configurations
    http_config: HTTPConfig = Field(default_factory=HTTPConfig)
    response_config: ResponseConfig = Field(default_factory=ResponseConfig)
    beacon_config: BeaconConfig = Field(default_factory=BeaconConfig)
    encryption_config: EncryptionConfig = Field(default_factory=EncryptionConfig)
    ssl_config: SSLConfig = Field(default_factory=SSLConfig)
    proxy_config: ProxyConfig = Field(default_factory=ProxyConfig)
    domain_fronting_config: DomainFrontingConfig = Field(default_factory=DomainFrontingConfig)
    
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_schema_extra = {
            "example": {
                "profile_id": "profile_ms365",
                "profile_name": "Microsoft 365 Profile",
                "profile_type": "ms365",
                "description": "Masquerade as MS365 traffic"
            }
        }


# Profils prédéfinis
DEFAULT_PROFILE = ListenerProfile(
    profile_id="profile_default",
    profile_name="Default Lab Profile",
    profile_type=ProfileType.DEFAULT,
    description="Local defensive lab baseline profile",
    http_config=HTTPConfig(
        uris=["/lab/heartbeat", "/lab/status"],
        user_agents=["LabSimulator/1.0"],
        headers={"X-Lab-Mode": "defensive-simulation"},
    ),
    response_config=ResponseConfig(
        page_payload="<html><body>lab-ok</body></html>",
        response_headers={"Content-Type": "application/json", "X-Lab-Mode": "defensive-simulation"}
    ),
    beacon_config=BeaconConfig(
        beacon_interval=5,
        jitter=0.1,
        max_retries=0,
        retry_delay=0,
        timeout=5,
    ),
    encryption_config=EncryptionConfig(
        encryption_type="simulation",
        generate_key=False,
        hmac_enabled=False,
    ),
)

AMAZON_PROFILE = ListenerProfile(
    profile_id="profile_amazon",
    profile_name="Amazon AWS",
    profile_type=ProfileType.AMAZON,
    description="Masquerade as AWS traffic",
    http_config=HTTPConfig(
        uris=["/health", "/ping", "/v1/metadata"],
        user_agents=[
            "aws-cli/2.0.0",
            "Mozilla/5.0 (compatible; aws-cfn-bootstrap/1.3)"
        ],
        headers={"User-Agent": "aws-cfn-bootstrap"}
    ),
    domain_fronting_config=DomainFrontingConfig(
        enabled=True,
        front_domain="amazonaws.com",
        real_domain="c2.attacker.com"
    )
)

GOOGLE_PROFILE = ListenerProfile(
    profile_id="profile_google",
    profile_name="Google Services",
    profile_type=ProfileType.GOOGLE,
    description="Masquerade as Google traffic",
    http_config=HTTPConfig(
        uris=["/mail/api/sync", "/calendar/api/check", "/drive/api/files"],
        user_agents=[
            "GoogleBot/2.1",
            "Mozilla/5.0 (compatible; Googlebot/2.1)"
        ],
        headers={"X-Framework": "google-cloud"}
    )
)

MS365_PROFILE = ListenerProfile(
    profile_id="profile_ms365",
    profile_name="Microsoft 365",
    profile_type=ProfileType.MS365,
    description="Masquerade as MS365 traffic",
    http_config=HTTPConfig(
        uris=["/api/auth", "/autodiscover/metadata/messages", "/owa/autodiscover.xml"],
        user_agents=[
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "OutlookIos/5.0"
        ],
        headers={"X-Office-Version": "365"}
    )
)

CLOUDFLARE_PROFILE = ListenerProfile(
    profile_id="profile_cloudflare",
    profile_name="Cloudflare",
    profile_type=ProfileType.CLOUDFLARE,
    description="Masquerade as Cloudflare traffic",
    http_config=HTTPConfig(
        uris=["/cdn-cgi/trace", "/api/v4/zones", "/security/check"],
        user_agents=["curl/7.64.1", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"],
        headers={"CF-RAY": "random-ray-id", "CF-Connecting-IP": "1.1.1.1"}
    )
)

# Map de profils
PROFILES_MAP = {
    ProfileType.DEFAULT: DEFAULT_PROFILE,
    ProfileType.AMAZON: AMAZON_PROFILE,
    ProfileType.GOOGLE: GOOGLE_PROFILE,
    ProfileType.MS365: MS365_PROFILE,
    ProfileType.CLOUDFLARE: CLOUDFLARE_PROFILE,
}
