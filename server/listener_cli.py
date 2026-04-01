#!/usr/bin/env python3
"""
Listener CLI Tool - Outil CLI pour gérer les listeners C2 avancés
Usage: python listener_cli.py [command] [arguments]
"""

import requests
import json
import sys
from typing import Optional, Dict, Any
from datetime import datetime
import argparse
from tabulate import tabulate

# Configuration
API_BASE_URL = "http://localhost:8000/api/listeners"
TIMEOUT = 10


class ListenerCLI:
    """CLI pour gérer les listeners"""
    
    def __init__(self):
        self.api_base = API_BASE_URL
        self.timeout = TIMEOUT
    
    def make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Effectue une requête HTTP"""
        url = f"{self.api_base}{endpoint}"
        
        try:
            if method == "GET":
                response = requests.get(url, timeout=self.timeout)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=self.timeout)
            elif method == "PUT":
                response = requests.put(url, json=data, timeout=self.timeout)
            elif method == "DELETE":
                response = requests.delete(url, timeout=self.timeout)
            else:
                return {"error": f"Unknown method: {method}"}
            
            if response.status_code >= 400:
                return {"error": f"HTTP {response.status_code}: {response.text}"}
            
            return response.json() if response.text else {"status": "ok"}
        
        except Exception as e:
            return {"error": str(e)}
    
    def list_listeners(self):
        """Liste tous les listeners"""
        print("📋 Fetching listeners...")
        result = self.make_request("GET", "/")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        if not result:
            print("❌ No listeners found")
            return
        
        # Prepare data for table
        headers = ["ID", "Name", "Protocol", "Host", "Port", "Status", "Profile", "Agents"]
        rows = []
        
        for listener in result:
            rows.append([
                listener.get("listener_id", "N/A")[:8],
                listener.get("name", "N/A"),
                listener.get("protocol", "N/A").upper(),
                listener.get("host", "N/A"),
                listener.get("port", "N/A"),
                listener.get("status", "N/A"),
                listener.get("config", {}).get("profile", "N/A"),
                listener.get("stats", {}).get("agents_connected", 0)
            ])
        
        print(tabulate(rows, headers=headers, tablefmt="grid"))
    
    def show_listener(self, listener_id: str):
        """Affiche les détails d'un listener"""
        print(f"📊 Fetching listener details for {listener_id}...")
        result = self.make_request("GET", f"/{listener_id}")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print("\n✅ Listener Details:")
        print(json.dumps(result, indent=2, default=str))
    
    def create_listener(self, config_file: str):
        """Crée un listener depuis un fichier JSON"""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            print(f"❌ File not found: {config_file}")
            return
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON: {e}")
            return
        
        print(f"🚀 Creating listener from {config_file}...")
        result = self.make_request("POST", "/", config)
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print(f"✅ Listener created successfully!")
        print(f"ID: {result.get('listener_id')}")
        print(f"Name: {result.get('name')}")
    
    def start_listener(self, listener_id: str):
        """Démarre un listener"""
        print(f"🟢 Starting listener {listener_id}...")
        result = self.make_request("POST", f"/{listener_id}/start", {})
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print(f"✅ Listener started!")
        print(f"Status: {result.get('status')}")
    
    def stop_listener(self, listener_id: str):
        """Arrête un listener"""
        print(f"🔴 Stopping listener {listener_id}...")
        result = self.make_request("POST", f"/{listener_id}/stop", {})
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print(f"✅ Listener stopped!")
        print(f"Status: {result.get('status')}")
    
    def delete_listener(self, listener_id: str):
        """Supprime un listener"""
        print(f"🗑️  Deleting listener {listener_id}...")
        result = self.make_request("DELETE", f"/{listener_id}")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print(f"✅ Listener deleted!")
    
    def show_stats(self, listener_id: str):
        """Affiche les statistiques d'un listener"""
        print(f"📈 Fetching stats for {listener_id}...")
        result = self.make_request("GET", f"/{listener_id}/stats")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print("\n✅ Listener Statistics:")
        for key, value in result.items():
            if key != "uptime_seconds":
                print(f"  {key.replace('_', ' ').title()}: {value}")
    
    def show_errors(self, listener_id: str, limit: int = 10):
        """Affiche les erreurs d'un listener"""
        print(f"❌ Fetching errors for {listener_id}...")
        result = self.make_request("GET", f"/{listener_id}/errors?limit={limit}")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        if not result:
            print("✅ No errors!")
            return
        
        print(f"\n❌ Recent Errors ({len(result)}):")
        for error in result:
            print(f"  [{error.get('timestamp')}] {error.get('message')}")
    
    def list_profiles(self):
        """Liste les profils disponibles"""
        print("📋 Available profiles:")
        result = self.make_request("GET", "/profiles/list")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        headers = ["ID", "Name", "Type", "Description"]
        rows = []
        
        for profile in result:
            rows.append([
                profile.get("profile_id", "N/A")[:20],
                profile.get("profile_name", "N/A"),
                profile.get("profile_type", "N/A"),
                profile.get("description", "N/A")[:40]
            ])
        
        print(tabulate(rows, headers=headers, tablefmt="grid"))
    
    def apply_profile(self, profile_type: str, listener_id: str):
        """Applique un profil à un listener"""
        print(f"🎯 Applying profile '{profile_type}' to listener {listener_id}...")
        result = self.make_request("POST", f"/profiles/apply/{profile_type}/{listener_id}")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print(f"✅ Profile applied!")
        print(f"Name: {result.get('name')}")
    
    def show_summary(self):
        """Affiche un résumé de tous les listeners"""
        print("📊 Listener Summary:")
        result = self.make_request("GET", "/status/summary")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        print(f"  Total Listeners: {result.get('total_listeners', 0)}")
        print(f"  Online: {result.get('listeners_online', 0)}")
        print(f"  Offline: {result.get('listeners_offline', 0)}")
        print(f"  Total Agents: {result.get('total_agents', 0)}")
        print(f"  Total Tasks: {result.get('total_tasks', 0)}")
    
    def export_listener(self, listener_id: str, output_file: str):
        """Exporte la config d'un listener"""
        print(f"💾 Exporting listener {listener_id}...")
        result = self.make_request("GET", f"/{listener_id}/export")
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        try:
            with open(output_file, 'w') as f:
                json.dump(result, f, indent=2, default=str)
            print(f"✅ Exported to {output_file}")
        except Exception as e:
            print(f"❌ Export error: {e}")


def main():
    """Fonction principale"""
    parser = argparse.ArgumentParser(
        description="Listener CLI Tool - Manage advanced C2 listeners"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # List command
    subparsers.add_parser("list", help="List all listeners")
    
    # Show command
    show_parser = subparsers.add_parser("show", help="Show listener details")
    show_parser.add_argument("listener_id", help="Listener ID")
    
    # Create command
    create_parser = subparsers.add_parser("create", help="Create listener from JSON config")
    create_parser.add_argument("config_file", help="Path to config file")
    
    # Start command
    start_parser = subparsers.add_parser("start", help="Start a listener")
    start_parser.add_argument("listener_id", help="Listener ID")
    
    # Stop command
    stop_parser = subparsers.add_parser("stop", help="Stop a listener")
    stop_parser.add_argument("listener_id", help="Listener ID")
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a listener")
    delete_parser.add_argument("listener_id", help="Listener ID")
    
    # Stats command
    stats_parser = subparsers.add_parser("stats", help="Show listener stats")
    stats_parser.add_argument("listener_id", help="Listener ID")
    
    # Errors command
    errors_parser = subparsers.add_parser("errors", help="Show listener errors")
    errors_parser.add_argument("listener_id", help="Listener ID")
    errors_parser.add_argument("--limit", type=int, default=10, help="Limit")
    
    # Profiles command
    subparsers.add_parser("profiles", help="List available profiles")
    
    # Apply profile command
    apply_parser = subparsers.add_parser("apply-profile", help="Apply profile to listener")
    apply_parser.add_argument("profile_type", help="Profile type")
    apply_parser.add_argument("listener_id", help="Listener ID")
    
    # Summary command
    subparsers.add_parser("summary", help="Show listeners summary")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export listener config")
    export_parser.add_argument("listener_id", help="Listener ID")
    export_parser.add_argument("--output", "-o", default="listener_config.json", help="Output file")
    
    args = parser.parse_args()
    cli = ListenerCLI()
    
    if args.command == "list":
        cli.list_listeners()
    elif args.command == "show":
        cli.show_listener(args.listener_id)
    elif args.command == "create":
        cli.create_listener(args.config_file)
    elif args.command == "start":
        cli.start_listener(args.listener_id)
    elif args.command == "stop":
        cli.stop_listener(args.listener_id)
    elif args.command == "delete":
        cli.delete_listener(args.listener_id)
    elif args.command == "stats":
        cli.show_stats(args.listener_id)
    elif args.command == "errors":
        cli.show_errors(args.listener_id, args.limit)
    elif args.command == "profiles":
        cli.list_profiles()
    elif args.command == "apply-profile":
        cli.apply_profile(args.profile_type, args.listener_id)
    elif args.command == "summary":
        cli.show_summary()
    elif args.command == "export":
        cli.export_listener(args.listener_id, args.output)
    else:
        parser.print_help()


if __name__ == "__main__":
    from listener_cli_safe import main as safe_main

    safe_main()
