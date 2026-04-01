"""
Tests de base pour le Persistence Framework C2
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'server'))

from modules import C2Database, C2Encryption, MITREPersistenceTechniques
import json


def test_database():
    """Test la base de données"""
    print("[*] Testing Database...")
    
    db = C2Database(":memory:")  # In-memory DB for testing
    
    # Test agent
    agent_data = {
        "agent_id": "test_agent_1",
        "listener_id": "listener_1",
        "hostname": "TEST-PC",
        "username": "admin",
        "process_id": 1234,
        "ip_address": "192.168.1.100",
        "system_info": {"os": "Windows 10", "arch": "x64"},
        "privileges": "admin"
    }
    
    assert db.add_agent(agent_data), "Failed to add agent"
    
    agent = db.get_agent("test_agent_1")
    assert agent is not None, "Failed to retrieve agent"
    assert agent["hostname"] == "TEST-PC", "Agent hostname mismatch"
    
    print("✓ Database tests passed")


def test_encryption():
    """Test le chiffrement"""
    print("[*] Testing Encryption...")
    
    key = b'\x00' * 32  # 256-bit key
    plaintext = b"Hello, Red Team!"
    
    # Chiffre
    encrypted = C2Encryption.encrypt(plaintext, key)
    assert len(encrypted) > 0, "Encryption failed"
    
    # Déchiffre
    decrypted = C2Encryption.decrypt(encrypted, key)
    assert decrypted == plaintext, "Decryption failed"
    
    print("✓ Encryption tests passed")


def test_mitre_mapping():
    """Test le mapping MITRE"""
    print("[*] Testing MITRE Mapping...")
    
    # Test technique lookup
    code = MITREPersistenceTechniques.get_mitre_code("run_key")
    assert code == "T1547.001", f"Expected T1547.001, got {code}"
    
    # Test technique info
    info = MITREPersistenceTechniques.get_mitre_info("T1547.001")
    assert info is not None, "Failed to get technique info"
    assert "T1547" in info.get("code", ""), "Unexpected info format"
    
    # Test URL generation
    url = MITREPersistenceTechniques.get_technique_url("T1547.001")
    assert "attack.mitre.org" in url, "URL generation failed"
    
    print("✓ MITRE Mapping tests passed")


def test_beacon_protocol():
    """Test le protocole Beacon"""
    print("[*] Testing Beacon Protocol...")
    
    from modules import BeaconProtocol
    
    key = b'\x00' * 32
    agent_id = "test_agent"
    request_id = 1
    command_id = 1
    payload = b"test_payload"
    
    # Pack packet
    packet = BeaconProtocol.pack_beacon_packet(agent_id, request_id, command_id, payload, key)
    assert len(packet) > 0, "Failed to pack beacon packet"
    
    # Parse packet
    parsed = BeaconProtocol.parse_beacon_packet(packet, key)
    assert parsed["request_id"] == request_id, "Request ID mismatch"
    assert parsed["command_id"] == command_id, "Command ID mismatch"
    assert parsed["payload"] == payload, "Payload mismatch"
    
    print("✓ Beacon Protocol tests passed")


def test_obfuscation():
    """Test les utilitaires d'obfuscation"""
    print("[*] Testing Obfuscation Utils...")
    
    from modules import ObfuscationUtils
    
    # Test sleep jitter
    sleep_times = [ObfuscationUtils.jitter_sleep(1000, 0.2) for _ in range(10)]
    assert all(900 <= t <= 1100 for t in sleep_times), "Jitter out of range"
    
    # Test data transform
    data = b"test_data"
    base64_encoded = ObfuscationUtils.encode_data_transform(data, "base64")
    assert isinstance(base64_encoded, str), "Encoding failed"
    
    print("✓ Obfuscation Utils tests passed")


def run_all_tests():
    """Exécute tous les tests"""
    print("=" * 60)
    print("Persistence Framework C2 - Test Suite")
    print("=" * 60)
    print()
    
    try:
        test_database()
        test_encryption()
        test_mitre_mapping()
        test_beacon_protocol()
        test_obfuscation()
        
        print()
        print("=" * 60)
        print("✓ All tests passed!")
        print("=" * 60)
        return True
    
    except AssertionError as e:
        print()
        print("=" * 60)
        print(f"✗ Test failed: {e}")
        print("=" * 60)
        return False
    except Exception as e:
        print()
        print("=" * 60)
        print(f"✗ Unexpected error: {e}")
        print("=" * 60)
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
