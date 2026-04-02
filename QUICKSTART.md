# Quickstart

## 1. Installer les dependances
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Demarrer le serveur
```powershell
python server/main.py
```

## 3. Creer un listener local
```powershell
$listener = Invoke-RestMethod `
  -Method POST `
  -Uri http://127.0.0.1:8000/api/listeners/ `
  -ContentType "application/json" `
  -Body '{"name":"Lab Listener","protocol":"https","host":"127.0.0.1","port":8443,"enabled":true}'

$listener.listener_id
```

## 4. Lancer le simulateur
```powershell
python agent/beacon.py --server http://127.0.0.1:8000 --listener <listener_id>
```

## 5. Verifier les stats
```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/listeners/<listener_id>/stats | ConvertTo-Json -Depth 6
Invoke-RestMethod http://127.0.0.1:8000/api/listeners/<listener_id>/agents | ConvertTo-Json -Depth 6
Invoke-RestMethod "http://127.0.0.1:8000/api/listeners/history?listener_id=<listener_id>" | ConvertTo-Json -Depth 6
```

## Resultat attendu
- Un listener en statut `online`
- Un agent simule enregistre
- Des heartbeats incrementes dans les stats
- Des entrees dans l'historique
