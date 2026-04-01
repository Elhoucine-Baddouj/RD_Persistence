"""
Documentation des commandes MITRE pour les techniques de Persistence
"""
import json

# Mapping des commandes de persistence aux paramètres
PERSISTENCE_COMMANDS = {
    "run_key": {
        "command_type": "add_run_key",
        "mitre_code": "T1547.001",
        "mitre_name": "Boot or Logon Initialization Items - Registry Run Keys",
        "description": "Ajoute une clé dans le registre Windows pour charger un executable au démarrage",
        "params": {
            "subkey": "Software\\\\Microsoft\\\\Windows\\\\CurrentVersion\\\\Run",
            "value_name": "Windows Update Service",
            "value_data": "C:\\\\malware.exe"
        },
        "example": json.dumps({
            "subkey": "Software\\\\Microsoft\\\\Windows\\\\CurrentVersion\\\\Run",
            "value_name": "Windows Update Service",
            "value_data": "C:\\\\malware.exe"
        })
    },
    
    "scheduled_task": {
        "command_type": "add_scheduled_task",
        "mitre_code": "T1053.005",
        "mitre_name": "Scheduled Task/Job - Scheduled Task",
        "description": "Crée une tâche programmée Windows pour la persistence",
        "params": {
            "task_name": "Windows Maintenance",
            "command": "C:\\\\malware.exe",
            "interval": "ONCE",
            "trigger": "ONLOGON"
        },
        "example": json.dumps({
            "task_name": "Windows Maintenance",
            "command": "C:\\\\malware.exe",
            "interval": "ONCE",
            "trigger": "ONLOGON"
        })
    },
    
    "startup_folder": {
        "command_type": "add_startup_folder",
        "mitre_code": "T1547.001",
        "mitre_name": "Boot or Logon Initialization Items - Startup Folder",
        "description": "Ajoute un exécutable au dossier Startup",
        "params": {
            "source": "C:\\\\malware.exe",
            "filename": "startup.exe"
        },
        "example": json.dumps({
            "source": "C:\\\\malware.exe",
            "filename": "startup.exe"
        })
    },
    
    "wmi_event": {
        "command_type": "add_wmi_event",
        "mitre_code": "T1546.003",
        "mitre_name": "Event Triggered Execution - WMI Event Subscription",
        "description": "Crée une souscription WMI pour exécuter du code",
        "params": {
            "event_filter": "ProcessCreation",
            "command": "C:\\\\malware.exe",
            "interval": 300
        },
        "example": json.dumps({
            "event_filter": "ProcessCreation",
            "command": "C:\\\\malware.exe",
            "interval": 300
        })
    },
    
    "dll_hijack": {
        "command_type": "add_dll_hijack",
        "mitre_code": "T1574.001",
        "mitre_name": "Hijack Execution Flow - DLL Search Order Hijacking",
        "description": "Exploite l'ordre de recherche des DLLs pour charger une DLL malveillante",
        "params": {
            "target_app": "C:\\\\Program Files\\\\SoftName\\\\app.exe",
            "dll_name": "malicious.dll",
            "dll_path": "C:\\\\temp\\\\malicious.dll"
        },
        "example": json.dumps({
            "target_app": "C:\\\\Program Files\\\\SoftName\\\\app.exe",
            "dll_name": "malicious.dll",
            "dll_path": "C:\\\\temp\\\\malicious.dll"
        })
    },
    
    "service": {
        "command_type": "add_service",
        "mitre_code": "T1543.003",
        "mitre_name": "Create or Modify System Process - Windows Service",
        "description": "Crée un service Windows pour la persistence",
        "params": {
            "service_name": "WindowsUpdate",
            "display_name": "Windows Update Service",
            "binary_path": "C:\\\\malware.exe"
        },
        "example": json.dumps({
            "service_name": "WindowsUpdate",
            "display_name": "Windows Update Service",
            "binary_path": "C:\\\\malware.exe"
        })
    }
}


def show_command_help(cmd_name: str):
    """Affiche l'aide pour une commande de persistence"""
    if cmd_name not in PERSISTENCE_COMMANDS:
        print(f"❌ Commande inconnue: {cmd_name}")
        return
    
    cmd = PERSISTENCE_COMMANDS[cmd_name]
    print(f"\n[MITRE] {cmd['mitre_code']} - {cmd['mitre_name']}")
    print(f"Description: {cmd['description']}")
    print(f"\nExample CLI command:")
    print(f"  execute <agent_id> {cmd['command_type']} '{cmd['example']}'")
    print(f"\nParameters:")
    for key, value in cmd['params'].items():
        print(f"  - {key}: {value}")


def list_persistence_commands():
    """Liste toutes les commandes de persistence"""
    print("\n[*] Available Persistence Commands:\n")
    for cmd_name, cmd_info in PERSISTENCE_COMMANDS.items():
        print(f"  {cmd_name}")
        print(f"    MITRE: {cmd_info['mitre_code']}")
        print(f"    Type:  {cmd_info['command_type']}")
        print()


if __name__ == "__main__":
    list_persistence_commands()
    show_command_help("run_key")
