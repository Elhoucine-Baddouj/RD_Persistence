"""
Operator Console CLI - Interface pour les Red Teamers
"""
import typer
import requests
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from datetime import datetime
import json

app = typer.Typer(help="Persistence Framework C2 Operator Console")
console = Console()

# Configuration globale
class Config:
    server_url = "http://localhost:8000"
    token = None
    operator_id = None


@app.command()
def login(username: str, password: str):
    """Se connecter au serveur C2"""
    try:
        response = requests.post(
            f"{Config.server_url}/api/auth/login",
            params={"username": username, "password": password}
        )
        
        if response.status_code == 200:
            data = response.json()
            Config.token = data.get("access_token")
            Config.operator_id = data.get("operator_id")
            console.print(f"[green]✓[/green] Connected as {username}")
            console.print(f"[dim]Operator ID: {Config.operator_id}[/dim]")
        else:
            console.print("[red]✗[/red] Login failed")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def agents():
    """Liste tous les agents actifs"""
    try:
        response = requests.get(f"{Config.server_url}/api/agents/")
        
        if response.status_code == 200:
            agents_list = response.json()
            
            if not agents_list:
                console.print("[yellow]No agents found[/yellow]")
                return
            
            table = Table(title="Active Agents")
            table.add_column("Agent ID", style="cyan")
            table.add_column("Hostname", style="magenta")
            table.add_column("Username", style="green")
            table.add_column("IP Address", style="yellow")
            table.add_column("Status", style="blue")
            table.add_column("Last Seen", style="dim")
            
            for agent in agents_list:
                last_seen = agent.get('last_seen', 'Never')
                status_color = "green" if agent.get('status') == 'alive' else "red"
                
                table.add_row(
                    agent.get('agent_id', 'unknown')[:8],
                    agent.get('hostname', 'unknown'),
                    agent.get('username', 'unknown'),
                    agent.get('ip_address', 'unknown'),
                    f"[{status_color}]{agent.get('status', 'unknown')}[/{status_color}]",
                    str(last_seen)[:19]
                )
            
            console.print(table)
        else:
            console.print("[red]Failed to retrieve agents[/red]")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def agent_info(agent_id: str):
    """Affiche les informations détaillées d'un agent"""
    try:
        response = requests.get(f"{Config.server_url}/api/agents/{agent_id}")
        
        if response.status_code == 200:
            agent = response.json()
            
            console.print("\n[bold cyan]Agent Information[/bold cyan]")
            console.print(f"Agent ID:     {agent.get('agent_id')}")
            console.print(f"Hostname:     {agent.get('hostname')}")
            console.print(f"Username:     {agent.get('username')}")
            console.print(f"IP Address:   {agent.get('ip_address')}")
            console.print(f"PID:          {agent.get('process_id')}")
            console.print(f"Status:       {agent.get('status')}")
            console.print(f"Privileges:   {agent.get('privileges')}")
            console.print(f"OS:           {agent.get('operating_system')}")
            console.print(f"First Seen:   {agent.get('first_seen')}")
            console.print(f"Last Seen:    {agent.get('last_seen')}")
            
            if agent.get('system_info'):
                console.print("\n[bold cyan]System Info[/bold cyan]")
                sinfo = agent.get('system_info')
                if isinstance(sinfo, str):
                    sinfo = json.loads(sinfo)
                
                for key, value in sinfo.items():
                    console.print(f"  {key}: {value}")
        else:
            console.print("[red]Agent not found[/red]")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def execute(
    agent_id: str,
    command_type: str,
    args: Optional[str] = None,
    priority: int = typer.Option(0, "--priority", "-p")
):
    """Crée et envoie une tâche à un agent"""
    try:
        command_args = {}
        if args:
            # Parse JSON args
            command_args = json.loads(args)
        
        # Build readable command
        command_display = {
            "add_run_key": "Add Registry Run Key",
            "add_scheduled_task": "Add Scheduled Task",
            "add_startup_folder": "Add Startup Folder",
            "get_system_info": "Get System Info",
            "execute_command": "Execute Command"
        }
        
        response = requests.post(
            f"{Config.server_url}/api/agents/{agent_id}/tasks",
            params={
                "command_type": command_type,
                "command_args": json.dumps(command_args),
                "priority": priority,
                "operator_id": Config.operator_id or "op_1"
            }
        )
        
        if response.status_code == 200:
            task = response.json()
            console.print(f"[green]✓[/green] Task queued successfully")
            console.print(f"[dim]Task ID: {task.get('task_id')}[/dim]")
            console.print(f"[dim]Request ID: {task.get('request_id')}[/dim]")
        else:
            console.print(f"[red]Failed to queue task: {response.status_code}[/red]")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def tasks(agent_id: str):
    """Liste les tâches d'un agent"""
    try:
        response = requests.get(f"{Config.server_url}/api/agents/{agent_id}/tasks")
        
        if response.status_code == 200:
            data = response.json()
            tasks_list = data.get('tasks', [])
            
            if not tasks_list:
                console.print("[yellow]No tasks found[/yellow]")
                return
            
            table = Table(title=f"Tasks for Agent {agent_id[:8]}")
            table.add_column("Request ID", style="cyan")
            table.add_column("Command Type", style="magenta")
            table.add_column("Status", style="green")
            table.add_column("Priority", style="yellow")
            table.add_column("Created", style="dim")
            
            for task in tasks_list:
                status_color = "green" if task.get('status') in ['completed'] else "yellow"
                table.add_row(
                    str(task.get('request_id', 'unknown')),
                    task.get('command_type', 'unknown'),
                    f"[{status_color}]{task.get('status', 'unknown')}[/{status_color}]",
                    str(task.get('priority', 0)),
                    str(task.get('created_at', 'unknown'))[:10]
                )
            
            console.print(table)
        else:
            console.print("[red]Failed to retrieve tasks[/red]")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def mitre():
    """Affiche toutes les techniques MITRE ATT&CK supportées"""
    try:
        response = requests.get(f"{Config.server_url}/api/mitre/techniques")
        
        if response.status_code == 200:
            techniques = response.json()
            
            table = Table(title="MITRE ATT&CK Persistence Techniques")
            table.add_column("Code", style="cyan")
            table.add_column("Name", style="magenta")
            table.add_column("Subtechniques", style="green")
            
            for code, data in sorted(techniques.items()):
                subtechs = len(data.get('subtechniques', {}))
                table.add_row(
                    code,
                    data.get('name', 'unknown'),
                    str(subtechs)
                )
            
            console.print(table)
        else:
            console.print("[red]Failed to retrieve techniques[/red]")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def health():
    """Vérifie l'état du serveur C2"""
    try:
        response = requests.get(f"{Config.server_url}/api/health")
        
        if response.status_code == 200:
            data = response.json()
            
            console.print("[green]✓ Server Status: Healthy[/green]")
            console.print(f"[dim]Timestamp: {data.get('timestamp')}[/dim]")
            
            agents_info = data.get('agents', {})
            console.print(f"\n[cyan]Agents:[/cyan]")
            console.print(f"  Total:  {agents_info.get('total', 0)}")
            console.print(f"  Alive:  {agents_info.get('alive', 0)}")
            console.print(f"  Dead:   {agents_info.get('dead', 0)}")
        else:
            console.print("[red]✗ Server Status: Offline[/red]")
    
    except requests.exceptions.ConnectionError:
        console.print("[red]✗ Cannot connect to server[/red]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def config(server: Optional[str] = None):
    """Affiche ou configure la configuration"""
    if server:
        Config.server_url = server
        console.print(f"[green]✓[/green] Server URL updated to: {server}")
    else:
        console.print(f"[cyan]Current Configuration:[/cyan]")
        console.print(f"  Server URL: {Config.server_url}")
        console.print(f"  Operator ID: {Config.operator_id or 'not connected'}")


@app.command()
def help_commands():
    """Affiche les commandes disponibles"""
    console.print("""
[bold cyan]Persistence Framework C2 - Operator Console[/bold cyan]

[bold]Available Commands:[/bold]

[yellow]Connection:[/yellow]
  login <username> <password>     - Se connecter au serveur
  health                           - Vérifier l'état du serveur
  config [--server URL]            - Configurer le client

[yellow]Agents:[/yellow]
  agents                           - Lister tous les agents
  agent-info <agent_id>            - Afficher les détails d'un agent
  
[yellow]Tasking:[/yellow]
  execute <agent_id> <cmd> [args]  - Exécuter une commande sur un agent
  tasks <agent_id>                 - Lister les tâches d'un agent

[yellow]MITRE ATT&CK:[/yellow]
  mitre                            - Afficher les techniques MITRE

[bold]Examples:[/bold]
  login admin password
  agents
  execute agent_id add_run_key '{"subkey": "...","value_name": "..."}'
  mitre
    """)


def main():
    """Point d'entrée du CLI"""
    console.print("[bold cyan]Persistence Framework C2 - Operator Console[/bold cyan]")
    console.print("[dim]Type 'help' for available commands[/dim]\n")
    
    app()


if __name__ == "__main__":
    app()
