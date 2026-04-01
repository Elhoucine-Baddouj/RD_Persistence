"""
Module de chiffrement et sécurité C2
Inspire par Havoc's encryption model
"""
import os
import json
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import base64
import struct
from typing import Tuple


class C2Encryption:
    """Gestion du chiffrement C2 - AES-256-GCM"""
    
    MAGIC_VALUE = 0xdeadbeef
    VERSION = 1
    
    @staticmethod
    def derive_key(password: str, salt: bytes = None) -> Tuple[bytes, bytes]:
        """Dérive une clé AES à partir d'un mot de passe"""
        if salt is None:
            salt = os.urandom(16)
        
        # Utilise hashlib.pbkdf2_hmac au lieu de cryptography PBKDF2
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt,
            100000,  # iterations
            dklen=32  # 256 bits pour AES-256
        )
        return key, salt
    
    @staticmethod
    def encrypt(plaintext: bytes, key: bytes) -> bytes:
        """
        Chiffre les données avec AES-256-GCM
        
        Format:
        ├─ Magic (4 bytes): 0xdeadbeef
        ├─ Version (1 byte)
        ├─ IV (12 bytes)
        ├─ Tag (16 bytes)
        └─ Ciphertext (variable)
        """
        iv = os.urandom(12)  # 96 bits pour GCM
        
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(plaintext) + encryptor.finalize()
        
        # Format: Magic(4) | Version(1) | IV(12) | Tag(16) | Ciphertext
        header = struct.pack('>IB', C2Encryption.MAGIC_VALUE, C2Encryption.VERSION)
        result = header + iv + encryptor.tag + ciphertext
        
        return result
    
    @staticmethod
    def decrypt(encrypted_data: bytes, key: bytes) -> bytes:
        """Déchiffre les données"""
        # Parse header
        if len(encrypted_data) < 17:
            raise ValueError("Données chiffrées trop courtes")
        
        magic, version = struct.unpack('>IB', encrypted_data[:5])
        
        if magic != C2Encryption.MAGIC_VALUE:
            raise ValueError("Magic value invalide")
        
        if version != C2Encryption.VERSION:
            raise ValueError(f"Version incompatible: {version}")
        
        iv = encrypted_data[5:17]
        tag = encrypted_data[17:33]
        ciphertext = encrypted_data[33:]
        
        cipher = Cipher(
            algorithms.AES(key),
            modes.GCM(iv, tag),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        return plaintext


class BeaconProtocol:
    """
    Protocole Beacon inspiré par Havoc
    
    Structure:
    ├─ SIZE (4 bytes): Taille totale du packet
    ├─ Magic (4 bytes): 0xdeadbeef
    ├─ Agent ID (16 bytes): UUID
    ├─ Request ID (4 bytes): ID séquentiel
    ├─ Command ID (1 byte)
    ├─ CRC32 (4 bytes)
    └─ Payload (variable): Données chiffrées
    """
    
    HEADER_SIZE = 33  # SIZE(4) + Magic(4) + AgentID(16) + ReqID(4) + CmdID(1) + CRC(4)
    
    @staticmethod
    def pack_beacon_packet(
        agent_id: str,
        request_id: int,
        command_id: int,
        payload: bytes,
        key: bytes
    ) -> bytes:
        """Crée un packet Beacon chiffré complètement"""
        
        # Chiffre le payload
        encrypted_payload = C2Encryption.encrypt(payload, key)
        
        # Crée le header
        agent_id_bytes = agent_id.encode()[:16].ljust(16, b'\x00')
        
        header = struct.pack(
            '>IBH4s4sB',
            len(encrypted_payload) + BeaconProtocol.HEADER_SIZE,  # SIZE
            0xdeadbeef,  # Magic
            request_id,  # Request ID
            agent_id_bytes,  # Agent ID (4 bytes représentation)
            b'\x00\x00\x00\x00',  # CRC placeholder
            command_id   # Command ID
        )
        
        # Combine header + encrypted payload
        packet = header + encrypted_payload
        
        return packet
    
    @staticmethod
    def parse_beacon_packet(packet: bytes, key: bytes) -> dict:
        """Décode un packet Beacon reçu"""
        if len(packet) < BeaconProtocol.HEADER_SIZE:
            raise ValueError("Packet trop court")
        
        size, magic, req_id, agent_bytes, crc, cmd_id = struct.unpack(
            '>IBH4s4sB',
            packet[:BeaconProtocol.HEADER_SIZE-1]
        )
        
        if magic != 0xdeadbeef:
            raise ValueError("Magic invalide")
        
        encrypted_payload = packet[BeaconProtocol.HEADER_SIZE-1:]
        payload = C2Encryption.decrypt(encrypted_payload, key)
        
        return {
            'size': size,
            'agent_id': agent_bytes.rstrip(b'\x00').decode(),
            'request_id': req_id,
            'command_id': cmd_id,
            'payload': payload
        }


class ObfuscationUtils:
    """Utilitaires d'obfuscation pour l'evasion"""
    
    @staticmethod
    def jitter_sleep(base_ms: int, jitter_percent: float = 0.2) -> int:
        """
        Calcule un temps de sommeil avec jitter
        
        Exemple : jitter_sleep(5000, 0.2) peut retourner 4500-5500ms
        """
        import random
        variance = int(base_ms * jitter_percent)
        jittered = base_ms + random.randint(-variance, variance)
        return max(jittered, 100)  # Min 100ms
    
    @staticmethod
    def encode_data_transform(data: bytes, transform: str = "base64") -> str:
        """Applique une transformation de données (Malleable C2 style)"""
        if transform == "base64":
            return base64.b64encode(data).decode()
        elif transform == "hex":
            return data.hex()
        elif transform == "gzip":
            import gzip
            return base64.b64encode(gzip.compress(data)).decode()
        else:
            return base64.b64encode(data).decode()
