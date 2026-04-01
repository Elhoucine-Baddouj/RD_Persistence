"""
Module MITRE ATT&CK Mapper
Map les techniques de persistence aux identifiants MITRE ATT&CK
"""
from enum import Enum
from typing import Dict, Optional


class MITREPersistenceTechniques:
    """Mapping des techniques de persistence MITRE ATT&CK"""
    
    TECHNIQUES = {
        # Boot or Logon Initialization Items
        "T1547": {
            "name": "Boot or Logon Initialization Items",
            "subtechniques": {
                "T1547.001": "Registry Run Keys / Startup Folder",
                "T1547.004": "Winlogon Helper DLL",
                "T1547.008": "LSASS Driver",
                "T1547.010": "Port Monitors",
                "T1547.013": "XDM Persistence",
                "T1547.014": "Change Default File Association"
            }
        },
        # Browser Extensions
        "T1176": {
            "name": "Browser Extensions",
            "subtechniques": {}
        },
        # Scheduled Task/Job
        "T1053": {
            "name": "Scheduled Task/Job",
            "subtechniques": {
                "T1053.001": "At",
                "T1053.005": "Scheduled Task",
                "T1053.006": "Systemd Timers"
            }
        },
        # Modify System Image
        "T1601": {
            "name": "Modify System Image",
            "subtechniques": {
                "T1601.001": "Patch System Image",
                "T1601.002": "Compress System Image"
            }
        },
        # DLL Hijacking
        "T1574": {
            "name": "Hijack Execution Flow",
            "subtechniques": {
                "T1574.001": "DLL Search Order Hijacking",
                "T1574.002": "DLL Side-Loading",
                "T1574.004": "Dylib Hijacking",
                "T1574.008": "Executable Installer File Permissions Weakness",
                "T1574.010": "Services Registry Permissions Weakness",
                "T1574.011": "Services File Permissions Weakness",
                "T1574.012": "COR_PROFILER"
            }
        },
        # Create or Modify System Process
        "T1543": {
            "name": "Create or Modify System Process",
            "subtechniques": {
                "T1543.001": "Launch Agent",
                "T1543.002": "Systemd Service",
                "T1543.003": "Windows Service",
                "T1543.004": "Launch Daemon"
            }
        },
        # WMI Event Subscription
        "T1546": {
            "name": "Event Triggered Execution",
            "subtechniques": {
                "T1546.003": "WMI Event Subscription"
            }
        },
        # Boot or Logon Autostart Execution
        "T1547.009": {
            "name": "Shortcut Modification",
            "subtechniques": {}
        },
        # Image File Execution Options Injection
        "T1546.012": {
            "name": "Image File Execution Options Injection",
            "subtechniques": {}
        },
        # Startup Folder
        "T1547.001": {
            "name": "Startup Folder",
            "subtechniques": {}
        }
    }
    
    # Mapping technique name to T-code
    TECHNIQUE_NAME_TO_CODE = {
        "run_key": "T1547.001",
        "startup_folder": "T1547.001",
        "scheduled_task": "T1053.005",
        "wmi_event": "T1546.003",
        "dll_hijack": "T1574.001",
        "service": "T1543.003",
        "image_hijack": "T1546.012",
        "lsass_driver": "T1547.008",
        "winlogon_dll": "T1547.004",
        "port_monitor": "T1547.010",
        "registry_run": "T1547.001",
        "browser_extension": "T1176",
        "boot_init": "T1547",
    }
    
    @staticmethod
    def get_mitre_code(technique_name: str) -> Optional[str]:
        """Récupère le code MITRE pour une technique donnée"""
        technique_lower = technique_name.lower()
        
        # Direct mapping
        if technique_lower in MITREPersistenceTechniques.TECHNIQUE_NAME_TO_CODE:
            return MITREPersistenceTechniques.TECHNIQUE_NAME_TO_CODE[technique_lower]
        
        # Fallback: search in technique names
        for code, info in MITREPersistenceTechniques.TECHNIQUES.items():
            if technique_lower in info["name"].lower():
                return code
        
        return None
    
    @staticmethod
    def get_mitre_info(code: str) -> Optional[Dict]:
        """Récupère les informations MITRE pour un code donné"""
        if code in MITREPersistenceTechniques.TECHNIQUES:
            return MITREPersistenceTechniques.TECHNIQUES[code]
        
        # Try subtechnique
        for main_code, info in MITREPersistenceTechniques.TECHNIQUES.items():
            if code in info.get("subtechniques", {}):
                return {
                    "parent": main_code,
                    "code": code,
                    "name": info["subtechniques"][code]
                }
        
        return None
    
    @staticmethod
    def get_all_techniques() -> Dict:
        """Retourne toutes les techniques"""
        return MITREPersistenceTechniques.TECHNIQUES
    
    @staticmethod
    def get_technique_url(code: str) -> str:
        """Génère l'URL MITRE ATT&CK pour une technique"""
        return f"https://attack.mitre.org/techniques/{code.split('.')[0]}/{code.replace('.', '_')}/"
    
    @staticmethod
    def map_command_type_to_mitre(command_type: str) -> Optional[str]:
        """Map un command_type à une technique MITRE"""
        mapping = {
            "add_run_key": "T1547.001",
            "add_scheduled_task": "T1053.005",
            "add_wmi_event": "T1546.003",
            "add_dll_hijack": "T1574.001",
            "add_service": "T1543.003",
            "add_image_hijack": "T1546.012",
            "add_startup_folder": "T1547.001"
        }
        return mapping.get(command_type.lower())


class MITREReportGenerator:
    """Génère des rapports MITRE ATT&CK"""
    
    @staticmethod
    def generate_execution_report(executed_tasks: list) -> Dict:
        """Génère un rapport basé sur les techniques exécutées"""
        techniques_used = {}
        
        for task in executed_tasks:
            mitre_code = task.get('mitre_technique') or \
                        MITREPersistenceTechniques.map_command_type_to_mitre(task.get('command_type'))
            
            if mitre_code:
                if mitre_code not in techniques_used:
                    info = MITREPersistenceTechniques.get_mitre_info(mitre_code)
                    techniques_used[mitre_code] = {
                        "code": mitre_code,
                        "info": info,
                        "count": 0,
                        "tasks": []
                    }
                
                techniques_used[mitre_code]["count"] += 1
                techniques_used[mitre_code]["tasks"].append(task.get('task_id'))
        
        return techniques_used
    
    @staticmethod
    def format_report(techniques_used: Dict) -> str:
        """Formate un rapport MITRE lisible"""
        report = "=== MITRE ATT&CK Persistence Report ===\n\n"
        
        for code, data in sorted(techniques_used.items()):
            info = data.get('info', {})
            name = info.get('name', 'Unknown')
            count = data.get('count', 0)
            
            report += f"[{code}] {name}\n"
            report += f"  Executions: {count}\n"
            report += f"  URL: {MITREPersistenceTechniques.get_technique_url(code)}\n"
            report += "\n"
        
        return report
