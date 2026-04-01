# 🔥 C2 Web Dashboard

Interface web moderne et interactive pour le Persistence Framework C2 Teamserver.

## 📋 Features

✅ **Dashboard Temps Réel**
- Statistiques globales des agents
- Status du serveur
- Count de tâches exécutées
- MITRE ATT&CK mapping

✅ **Gestion des Agents**
- Liste visualisée de tous les agents connectés
- Statut en temps réel (alive/dead/sleeping)
- Informations système (OS, user, privileges)
- Information sur la dernière connexion

✅ **Création de Tâches**
- Formulaire intuitif pour envoyer des commandes
- 7 types de commandes:
  - Execute Command (cmd)
  - Add Registry Run Key
  - Create Scheduled Task
  - Add to Startup Folder
  - WMI Event Subscription
  - DLL Hijacking
  - Windows Service

✅ **Suivi des Tâches**
- Historique complet des tâches
- Status de chaque tâche (pending/running/completed/failed)
- Timestamps précis

✅ **MITRE ATT&CK**
- Techniques de persistance documentées
- Liens directs vers la documentation MITRE
- Codes techniques standardisés

✅ **Logs & Audit**
- Logs complets de toutes les exécutions
- Tracabilité complète
- Timestamps précis

## 🚀 Démarrage

### 1. Lancer le serveur C2

```powershell
cd persistence-framework
python server/main.py
```

Vous verrez:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 2. Accéder à la Web UI

Ouvrez votre navigateur et allez à :

```
http://localhost:8000
```

Vous verrez le dashboard complet!

## 🎞️ Interface Walkthrough

### Dashboard
- Visualise les statistiques globales
- Montre le statut du serveur
- Affiche les agents live/dead/sleeping

### Agents Tab
- Carte pour chaque agent
- Clic sur une carte = détails complets
- Boutons d'action rapide (Execute, Details)

### Tasks Tab
- Formulaire pour créer une nouvelle tâche
- Sélectionnez l'agent cible
- Choisissez la commande
- Remplissez les arguments
- Cliquez "Send Task"

**Résultat :** La tâche est créée immédiatement et l'agent (beacon) la récupère à son prochain beacon!

### MITRE Tab
- Techniques implémentées
- Codes MITRE (T1547.001, etc)
- Liens vers la documentation officielle

### Logs Tab
- Audit trail complet
- Toutes les exécutions
- Timestamps précis

## 🔌 API Endpoints Utilisés

La Web UI consomme ces endpoints GET/POST:

```
GET  /api/health              → Statut serveur
GET  /api/agents/             → Liste des agents
GET  /api/agents/{id}         → Détails d'un agent
GET  /api/agents/{id}/tasks   → Tâches de l'agent
POST /api/agents/{id}/tasks   → Créer une tâche
GET  /api/mitre/techniques    → Techniques MITRE
```

## 🎨 Design

- **Theme Noir-Vert** : Aspect "hacker" professionnel
- **Responsive** : Fonctionne sur desktop/tablet
- **Dark Mode** : Confortable pour les yeux
- **Real-time Updates** : Auto-refresh toutes les 5 secondes
- **Smooth Animations** : Transitions fluides

## 📊 Statuts Agents

| Statut | Couleur | Signification |
|--------|----------|---|
| `alive` | 🟢 Vert | Agent actif et connecté |
| `dead` | 🔴 Rouge | Agent non contactable |
| `sleeping` | 🟡 Orange | Agent en sommeil (normal) |

## ⚙️ Configuration

Aucune configuration nécessaire! Le dashboard détecte automatiquement:
- L'adresse du serveur (localhost:8000)
- Les agents connectés
- Les tâches exécutées
- L'état du serveur

## 🐛 Troubleshooting

| Problème | Solution |
|----------|----------|
| Page blanche | Vérifier que `/web/static/` existe |
| Agents ne s'affichent pas | Vérifier que des agents sont connectés |
| Erreur CORS | Le CORS est activé par défaut (voir main.py) |
| Pas de mise à jour | Vérifier que le serveur est OK sur `/api/health` |

## 🔒 Sécurité

- Interface servie SANS authentification (à ajouter en production)
- CORS activé pour développement (à restreindre en production)
- Recommandation: Mettre derrière reverse-proxy/VPN

## 📁 Structure

```
web/
├── static/
│   ├── index.html           # Page principale
│   ├── css/
│   │   └── style.css       # Styles
│   └── js/
│       └── app.js          # Logique JavaScript
```

## 🚀 Prochaines Améliorations

- [ ] Authentification Web UI
- [ ] WebSocket pour real-time (vs polling)
- [ ] Graphiques de tendances
- [ ] Export de rapports
- [ ] Dark/Light mode toggle
- [ ] Gestion des listeners multiples
- [ ] Chaînes de commandes

---

**Profitez de votre C2 Red Team! 🔥**
