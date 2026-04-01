#!/usr/bin/env python3
"""
Listener System Validation Script
Vérifie que toutes les composantes des listeners avancés fonctionnent correctement
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import json
import requests
from typing import Dict, List, Tuple
from datetime import datetime

# Configuration
API_BASE = "http://localhost:8000/api/listeners"
TEST_RESULTS = []

# Colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def test_api_health() -> bool:
    """Test si l'API est accessible"""
    print(f"\n{BLUE}[TEST 1] Checking API Health...{RESET}")
    try:
        response = requests.get("http://localhost:8000/api/docs", timeout=5)
        if response.status_code == 200:
            print(f"  {GREEN}✅ API is healthy{RESET}")
            return True
        else:
            print(f"  {RED}❌ API returned {response.status_code}{RESET}")
            return False
    except Exception as e:
        print(f"  {RED}❌ API is not accessible: {e}{RESET}")
        return False


def test_import_modules() -> bool:
    """Test l'import des modules"""
    print(f"\n{BLUE}[TEST 2] Importing Modules...{RESET}")
    try:
        from modules.listener_manager import ListenerManager, ListenerStatus
        from models.listener_profiles import ListenerProfile, ProfileType, PROFILES_MAP
        print(f"  {GREEN}✅ All modules imported successfully{RESET}")
        print(f"     - ListenerManager: OK")
        print(f"     - ListenerStatus: OK")
        print(f"     - ListenerProfile: OK")
        print(f"     - Profiles: {len(PROFILES_MAP)} profiles loaded")
        return True
    except ImportError as e:
        print(f"  {RED}❌ Import error: {e}{RESET}")
        return False


def test_listener_manager() -> bool:
    """Test le ListenerManager"""
    print(f"\n{BLUE}[TEST 3] Testing ListenerManager...{RESET}")
    try:
        from modules.listener_manager import ListenerManager
        
        manager = ListenerManager()
        
        # Créer un listener de test
        config = {
            "name": "Test Listener",
            "protocol": "https",
            "host": "127.0.0.1",
            "port": 9999,
            "profile": "custom",
            "enabled": True
        }
        
        listener = manager.create_listener(config)
        listener_id = listener["listener_id"]
        print(f"  {GREEN}✅ Created test listener: {listener_id}{RESET}")
        
        # Tester les opérations
        manager.start_listener(listener_id)
        print(f"  {GREEN}✅ Started listener{RESET}")
        
        stats = manager.get_listener_stats(listener_id)
        print(f"  {GREEN}✅ Retrieved stats{RESET}")
        
        manager.stop_listener(listener_id)
        print(f"  {GREEN}✅ Stopped listener{RESET}")
        
        manager.delete_listener(listener_id)
        print(f"  {GREEN}✅ Deleted listener{RESET}")
        
        return True
    except Exception as e:
        print(f"  {RED}❌ Error: {e}{RESET}")
        return False


def test_profiles() -> bool:
    """Test les profils prédéfinis"""
    print(f"\n{BLUE}[TEST 4] Testing Predefined Profiles...{RESET}")
    try:
        from models.listener_profiles import PROFILES_MAP, ProfileType
        
        if len(PROFILES_MAP) == 0:
            print(f"  {RED}❌ No profiles loaded{RESET}")
            return False
        
        for profile_type, profile in PROFILES_MAP.items():
            print(f"  {GREEN}✅ {profile_type.value}: {profile.profile_name}{RESET}")
        
        return True
    except Exception as e:
        print(f"  {RED}❌ Error: {e}{RESET}")
        return False


def test_api_endpoints() -> bool:
    """Test les endpoints API"""
    print(f"\n{BLUE}[TEST 5] Testing API Endpoints...{RESET}")
    
    endpoints_tested = 0
    endpoints_success = 0
    
    # GET /api/listeners
    try:
        response = requests.get(f"{API_BASE}/", timeout=5)
        if response.status_code == 200:
            print(f"  {GREEN}✅ GET /listeners{RESET}")
            endpoints_success += 1
        endpoints_tested += 1
    except Exception as e:
        print(f"  {RED}❌ GET /listeners: {e}{RESET}")
        endpoints_tested += 1
    
    # GET /api/listeners/profiles/list
    try:
        response = requests.get(f"{API_BASE}/profiles/list", timeout=5)
        if response.status_code == 200:
            print(f"  {GREEN}✅ GET /profiles/list{RESET}")
            endpoints_success += 1
        endpoints_tested += 1
    except Exception as e:
        print(f"  {RED}❌ GET /profiles/list: {e}{RESET}")
        endpoints_tested += 1
    
    # GET /api/listeners/status/summary
    try:
        response = requests.get(f"{API_BASE}/status/summary", timeout=5)
        if response.status_code == 200:
            print(f"  {GREEN}✅ GET /status/summary{RESET}")
            endpoints_success += 1
        endpoints_tested += 1
    except Exception as e:
        print(f"  {RED}❌ GET /status/summary: {e}{RESET}")
        endpoints_tested += 1
    
    print(f"\n  Endpoints: {endpoints_success}/{endpoints_tested} passed")
    return endpoints_success > 0


def test_json_configs() -> bool:
    """Test les fichiers de configuration JSON"""
    print(f"\n{BLUE}[TEST 6] Testing JSON Configuration Files...{RESET}")
    
    configs = [
        "examples/listener_ms365_advanced.json",
        "examples/listener_aws_basic.json"
    ]
    
    configs_valid = 0
    
    for config_file in configs:
        config_path = os.path.join(os.path.dirname(__file__), config_file)
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            # Vérifier les champs requis
            required = ["name", "protocol", "host", "port"]
            missing = [field for field in required if field not in config]
            
            if missing:
                print(f"  {RED}❌ {config_file}: Missing fields {missing}{RESET}")
            else:
                print(f"  {GREEN}✅ {config_file}{RESET}")
                configs_valid += 1
        except FileNotFoundError:
            print(f"  {YELLOW}⚠️  {config_file} not found{RESET}")
        except json.JSONDecodeError as e:
            print(f"  {RED}❌ {config_file}: Invalid JSON - {e}{RESET}")
    
    return configs_valid > 0


def test_documentation() -> bool:
    """Test la présence de la documentation"""
    print(f"\n{BLUE}[TEST 7] Checking Documentation...{RESET}")
    
    docs = [
        "LISTENER_ADVANCED.md",
        "LISTENERS_V2_IMPLEMENTATION.md",
        "LISTENERS_V2_SUMMARY.md",
        "server/examples/README.md"
    ]
    
    docs_found = 0
    
    for doc in docs:
        if os.path.isfile(doc):
            file_size = os.path.getsize(doc)
            print(f"  {GREEN}✅ {doc} ({file_size} bytes){RESET}")
            docs_found += 1
        else:
            print(f"  {RED}❌ {doc} not found{RESET}")
    
    return docs_found > 0


def run_all_tests() -> Tuple[int, int]:
    """Exécute tous les tests"""
    print(f"\n{'='*60}")
    print(f"{BLUE}Listener System Validation v2.0{RESET}")
    print(f"{'='*60}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Python: {sys.version.split()[0]}")
    print("")
    
    tests = [
        ("API Health Check", test_api_health),
        ("Module Import", test_import_modules),
        ("ListenerManager", test_listener_manager),
        ("Profiles", test_profiles),
        ("API Endpoints", test_api_endpoints),
        ("JSON Configs", test_json_configs),
        ("Documentation", test_documentation),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n{RED}[ERROR in {test_name}] {e}{RESET}")
            results.append((test_name, False))
    
    # Summary
    print(f"\n{'='*60}")
    print(f"{BLUE}TEST SUMMARY{RESET}")
    print(f"{'='*60}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = f"{GREEN}✅ PASS{RESET}" if result else f"{RED}❌ FAIL{RESET}"
        print(f"{test_name}: {status}")
    
    print(f"\n{BLUE}Total: {passed}/{total} tests passed{RESET}")
    
    if passed == total:
        print(f"\n{GREEN}🎉 All tests passed! System is ready to use.{RESET}")
    else:
        print(f"\n{YELLOW}⚠️  Some tests failed. Please review the output above.{RESET}")
    
    print(f"{'='*60}\n")
    
    return passed, total


def main():
    """Fonction principale"""
    try:
        passed, total = run_all_tests()
        sys.exit(0 if passed == total else 1)
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Test interrupted by user{RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{RED}Fatal error: {e}{RESET}")
        sys.exit(1)


if __name__ == "__main__":
    main()
