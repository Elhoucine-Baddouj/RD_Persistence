# Architecture Détaillée - Persistence Framework C2

## 📐 Vue D'Ensemble de l'Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          INTERNET / RÉSEAU CIBLE                            │
└──────────┬──────────────┬──────────────┬──────────────────────────────────────┘
           │              │              │
      HTTPS/HTTP    HTTPS/HTTP    HTTPS/HTTP
      (Chiffré)     (Chiffré)     (Chiffré)
           │              │              │
┌──────────▼──────────────▼──────────────▼──────────────────────────────────────┐
│                         TEAMSERVER C2 (FastAPI)                              │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ Listeners (HTTP/HTTPS/DNS/QUIC)                                       │  │
│  │ - HTTP: 0.0.0.0:8000 (API REST)                                       │  │
│  │ - HTTPS: 0.0.0.0:443 (Production)                                     │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ Routes API                                                             │  │
│  │ - /api/auth/*        → Authentication & Agent Registration            │  │
│  │ - /api/agents/*      → Agent Management & Command Execution           │  │
│  │ - /api/mitre/*       → MITRE ATT&CK Mapping & Reporting               │  │
│  │ - /api/health        → Health Check                                   │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ Database Layer (SQLite)                                               │  │
│  │ - agents        : Enregistrements des agents                          │  │
│  │ - tasks         : Tâches et commandes                                 │  │
│  │ - listeners     : Configuration des listeners                         │  │
│  │ - execution_logs: Historique d'exécution                              │  │
│  │ - operators     : Utilisateurs red team                               │  │
│  │ - sessions      : Tokens et sessions actives                          │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │ Modules Internes                                                       │  │
│  │ - encryption.py     : AES-256-GCM, Beacon Protocol, Jitter            │  │
│  │ - mitre_mapper.py   : Mapping techniques MITRE ATT&CK                 │  │
│  │ - database.py       : Gestion SQLite                                  │  │
│  │ - auth.py (middleware): JWT, RBAC, APIKey validation                  │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
           │              │              │
      Beacon Protocol  Beacon Protocol  Beacon Protocol
      (Async Task)     (Async Task)     (Async Task)
           │              │              │
┌──────────▼──────────────▼──────────────▼──────────────────────────────────────┐
│                          BEACON AGENTS (Windows)                             │
│  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐│
│  │   Agent 1            │  │   Agent 2            │  │   Agent N            ││
│  │ ┌────────────────────┤  ├────────────────────┐ │  ├────────────────────┐ ││
│  │ │ System Recon       │  │ System Recon       │ │  │ System Recon       │ ││
│  │ └────────────────────┤  ├────────────────────┘ │  ├────────────────────┘ ││
│  │ ┌────────────────────┤  ├────────────────────────────────────────────┐ ││
│  │ │ Persistence Modules:                                     │ ││
│  │ │ - add_run_key          (Registry Run)                   │ ││
│  │ │ - add_scheduled_task   (Schtasks)                       │ ││
│  │ │ - add_wmi_event        (WMI Persistence)                │ ││
│  │ │ - add_dll_hijack       (DLL Search Order)               │ ││
│  │ │ - add_service          (Windows Service)                │ ││
│  │ │ - add_startup_folder   (Startup Folder)                 │ ││
│  │ │ - add_image_hijack     (Image File Execution Options)   │ ││
│  │ └────────────────────────────────────────────────────────┘ ││
│  │ ┌────────────────────┐                                      ││
│  │ │ Beacon Loop        │                                      ││
│  │ │ 1. Register        │                                      ││
│  │ │ 2. Fetch Tasks     │                                      ││
│  │ │ 3. Execute Tasks   │                                      ││
│  │ │ 4. Send Results    │                                      ││
│  │ │ 5. Sleep (Jitter)  │                                      ││
│  │ │ 6. Goto 2          │                                      ││
│  │ └────────────────────┘                                      ││
│  └──────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────────┘
           │
      REST API / WebSocket
      (JSON)
           │
┌──────────▼──────────────────────────────────────────────────────────────────┐
│                     OPERATOR CONSOLE (CLI)                                 │
│ ┌────────────────────────────────────────────────────────────────────────┐  │
│ │ Commands:                                                               │  │
│ │ - login               : Authentification opérateur                     │  │
│ │ - agents              : Lister agents connectés                       │  │
│ │ - agent-info <id>     : Détails d'un agent                           │  │
│ │ - execute <id> <cmd>  : Exécuter une commande sur un agent           │  │
│ │ - tasks <id>          : Lister les tâches d'un agent                 │  │
│ │ - mitre               : Afficher techniques MITRE ATT&CK              │  │
│ │ - health              : État du serveur                              │  │
│ │ - config              : Paramètres de configuration                  │  │
│ └────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Flux de Communication Beacon

### Phase 1: Enregistrement de l'Agent

```
[Agent]                                    [Teamserver]
   │                                            │
   ├─ POST /api/auth/register                  │
   │  {listener_id, hostname, system_info}     │
   │─────────────────────────────────────────→ │
   │                    Registration Reçue     │
   │                   ✓ Agent enregistré      │
   │                   ✓ ID généré             │
   │                   ✓ Config beacon envoyée │
   │ ← response {agent_id, sleep, jitter} ─── │
   │                                            │
   (Agent ID: 550e8400-e29b-41d4-a716...)
```

### Phase 2: Beacon Loop (Récurrent)

```
[Agent]                                    [Teamserver]
   │                                            │
   │ Boucle d'exécution:                       │
   │                                            │
   ├─ GET /api/agents/{id}/tasks               │
   │──────────────────────────────────────────→ │
   │                                     Tasks queued
   │ ← [{task_id, cmd_type, args}, ...] ─────┤│
   │                                            │
   │ [Exécution locale]:                       │
   │ - Parse command_type (add_run_key, etc)   │
   │ - Execute task                            │
   │ - Capture result/error                    │
   │                                            │
   ├─ POST /api/agents/{id}/callback           │
   │  {request_id, result, error}              │
   │──────────────────────────────────────────→ │
   │                                  Task Logged
   │ ← {status: "acknowledged"} ─────────────→ │
   │                                            │
   [Sleep N + random(Jitter%) secondes]
   │                                            │
   └─ Retour à étape 1 (Goto étape 2)         │
```

### Phase 3: Exécution d'une Tâche (Exemple: Registry Run Key)

```
[Operator Console]  →  [Teamserver]  →  [Agent]
         │                   │              │
    execute                queue task    fetch task
    agent_id               in DB         from server
    add_run_key                          │
    {subkey, value_name,                 │
     value_data}                         │
         │                   │              │
         ├─ POST            │              │
         │ /tasks           │              │
         │──────────────────→ Task[1]      │
         │                   │ ← GET      │
         │                   │   /tasks   │
         │                   │            │
         │                   │ response:  │
         │                   │ [{task}]   │
         │                   │ ←──────────┤
         │                   │            │
         │                   │        Execute:
         │                   │        import winreg
         │                   │        Open Registry
         │                   │        Set Value
         │                   │        Close
         │                   │            │
         │                   │ POST       │
         │                   │ /callback  │
         │                   │ {result}   │
         │                   │ ←──────────┤
         │                   │            │
         │ Display Result    │ Log Result │
         │ ← Task Completed  │            │
```

---

## 🔐 Sécurité & Chiffrement

### Chiffrement AES-256-GCM

```
Plaintext: "C:\malware.exe"
    ↓
[Encryption Module]
    ├─ Génère IV aléatoire (12 bytes)
    ├─ Chiffre avec AES-256 (key: 32 bytes)
    ├─ Génère Auth Tag (16 bytes)
    └─ Format: Magic(4) | Version(1) | IV(12) | Tag(16) | Ciphertext
    ↓
Encrypted: 0xdeadbeef 01 [random IV] [auth tag] [encrypted data]
```

### Beacon Protocol Chiffré

```
Agent Payload:
├─ SIZE: 4 bytes (taille totale)
├─ Magic: 4 bytes (0xdeadbeef)
├─ Agent ID: 16 bytes (UUID représentation)
├─ Request ID: 4 bytes (numéro séquentiel)
├─ Command ID: 1 byte
├─ CRC32: 4 bytes (checksum)
└─ Encrypted Payload: variable (chiffré AES-256-GCM)
```

### JWT Token (Operateur)

```
Header: {"alg": "HS256", "typ": "JWT"}
Payload: {"operator_id": "op_1", "username": "admin", "exp": ...}
Signature: HMACSHA256(header.payload, secret_key)

Token: eyJhbGc...payload...signature
```

---

## 📊 Schéma de Base de Données

### Table: agents
```sql
agent_id (TEXT, PRIMARY KEY)
listener_id (TEXT, FOREIGN KEY)
hostname (TEXT)
username (TEXT)
process_id (INTEGER)
ip_address (TEXT)
status (TEXT) -- 'alive', 'dead', 'sleeping'
system_info (JSON)
agent_version (TEXT)
privileges (TEXT)
first_seen (TIMESTAMP)
last_seen (TIMESTAMP)
```

### Table: tasks
```sql
task_id (TEXT, PRIMARY KEY)
agent_id (TEXT, FOREIGN KEY)
request_id (INTEGER) -- Async tracking
command_type (TEXT) -- add_run_key, add_scheduled_task, etc.
command_args (JSON)
status (TEXT) -- 'staged', 'sent', 'running', 'completed', 'failed'
priority (INTEGER)
operator_id (TEXT)
mitre_technique (TEXT) -- T1547.001, T1053.005, etc.
result (TEXT)
error (TEXT)
created_at (TIMESTAMP)
sent_at (TIMESTAMP)
completed_at (TIMESTAMP)
```

### Table: execution_logs
```sql
log_id (INTEGER, PRIMARY KEY)
agent_id (TEXT, FOREIGN KEY)
task_id (TEXT, FOREIGN KEY)
command_type (TEXT)
status (TEXT)
result (TEXT)
timestamp (TIMESTAMP)
```

---

## 🗂️ Flux des Données (Data Flow)

### Task Creation → Execution → Result

```
Operator: "execute agent_1 add_run_key {...}"
    ↓
[Operator Console]
    ├─ Envoie via REST API
    ├─ POST /api/agents/{agent_id}/tasks
    ├─ Payload: {command_type, command_args, operator_id}
    ↓
[Teamserver - routes/agents.py]
    ├─ Crée Task object
    ├─ Génère Task ID & Request ID
    ├─ Stocke dans DB (status: 'staged')
    ├─ Retourne confirmation à operateur
    ↓
[Agent - beacon.py]
    ├─ Poll: GET /api/agents/{agent_id}/tasks
    ├─ Reçoit task avec status 'staged'
    ├─ Exécute localement (cmd_add_run_key)
    ├─ Capture result/error
    ├─ POST /api/agents/{agent_id}/callback
    ├─ {request_id, result, error}
    ↓
[Teamserver - routes/agents.py]
    ├─ Reçoit callback
    ├─ Trouve task par request_id
    ├─ log_execution(task_id, status, result)
    ├─ Update task status → 'completed'
    ├─ Sauvegarde dans execution_logs
    ↓
[Operator - interrogation]
    ├─ GET /api/agents/{agent_id}/tasks
    ├─ Voit status: 'completed', résultat affiché
```

---

## 🎯 MITRE Mapping Architecture

### Technique to Code Mapping

```
Command Type          →  MITRE Code  →  MITRE Technique Name
──────────────────────────────────────────────────────────
add_run_key           →  T1547.001   →  Boot or Logon Initialization Items
add_scheduled_task    →  T1053.005   →  Scheduled Task/Job
add_wmi_event         →  T1546.003   →  Event Triggered Execution
add_dll_hijack        →  T1574.001   →  Hijack Execution Flow
add_service           →  T1543.003   →  Create or Modify System Process
```

### Report Generation

```
Execution Logs (tous les tasks complétés)
    ↓
[MITRE Mapper]
    ├─ Récupère tous les tasks
    ├─ Map chaque task → code MITRE
    ├─ Agrège par technique
    ├─ Compte exécutions
    ↓
MITRE Report:
{
  "T1547.001": {
    "name": "Boot or Logon Initialization Items",
    "count": 5,
    "tasks": [task_id_1, task_id_2, ...],
    "url": "https://attack.mitre.org/techniques/T1547/T1547_001/"
  },
  "T1053.005": {
    "name": "Scheduled Task/Job",
    "count": 3,
    ...
  }
}
```

---

## 🚀 Lifecycle d'une Opération

### Étape 1: Préparation
```
1. Opérateur lance Teamserver
2. Opérateur configure Listeners
3. Opérateur génère Agent payload
4. Opérateur déploie agent sur cible
```

### Étape 2: Exécution
```
1. Agent s'enregistre avec Teamserver
2. Agent entre en Beacon Loop
3. Opérateur crée Task (add_run_key, etc.)
4. Agent exécute et envoie résultats
```

### Étape 3: Confirmation
```
1. Opérateur visualise résultats
2. Opérateur exécute commandes additionnelles
3. MITRE Report généré
4. Opération documentée
```

### Étape 4: Cleanup
```
1. Opérateur peut "tuer" agents
2. Opérateur exporte rapport MITRE
3. Opérateur archive logs
4. Opérateur ferme Teamserver
```

---

## 🔧 Points d'Extension

### Ajouter une Nouvelle Technique de Persistence

1. **Ajouter le mapping MITRE:**
   ```python
   # server/modules/mitre_mapper.py
   "my_technique": "T9999.999"
   ```

2. **Ajouter la commande au Beacon:**
   ```python
   # agent/beacon.py
   def cmd_my_technique(self, args):
       # Implémentation
       return result
   ```

3. **Ajouter l'endpoint API:**
   ```python
   # server/routes/agents.py
   elif command_type == "my_command":
       result = self.cmd_my_technique(command_args)
   ```

4. **Tester depuis la console:**
   ```bash
   execute <agent_id> my_command '{"param": "value"}'
   ```

---

## 📈 Scalabilité

### Single Agent
```
1 Operator  →  1 Teamserver  →  1 Agent
```

### Multiple Agents
```
1 Operator  →  1 Teamserver  →  N Agents (en parallèle)
            →  SQLite DB (indexé)
```

### Multi-Operator (Future)
```
N Operators  →  1 Teamserver  →  N Agents
         (JWT + RBAC)
```

### Production Setup (Recommandé)
```
N Operators  →  Teamserver (Load Balanced)  →  N Agents
          ↓
      (PostgreSQL instead SQLite)
      Certificates & mTLS
      Domain Fronting via Cloudflare
```

---

## 🛡️ Défenses Evasion Intégrées

### Sleep Obfuscation
```
Base Sleep: 5s
Jitter: 20%
Résultat: 4s à 6s + random
Pattern moins détectable par les EDR
```

### Beacon Protocol
```
Format binaire (pas JSON clair)
Magic numbers pour validation
Request ID pour async tracking
CRC checksum
```

### Crypto
```
AES-256-GCM (authenticated encryption)
Payload distinct du header
IV aléatoire pour chaque message
```

---

Cette architecture fournit une base solide et extensible pour un framework C2 moderne. Elle combine:
- Sécurité robuste (chiffrement, auth)
- Modularité (techniques de persistence)
- Scalabilité (async tasks, DB optimisée)
- Visibilité opérationnelle (MITRE mapping, logs)
