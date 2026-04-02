# Defensive Listener Lab

Projet Python centre sur un listener de lab localhost-only pour simuler des enregistrements d'agents, des heartbeats et des observations simples sans execution distante.

## Ce qui reste dans le projet
- Un serveur FastAPI local dans `server/main.py`
- Un gestionnaire de listeners en memoire dans `server/modules/listener_lab.py`
- Un simulateur de heartbeat local dans `agent/beacon.py`
- Une UI simple dans `web/static/`
- Un petit CLI listener dans `server/listener_cli_safe.py`
- Des tests cibles dans `tests/test_listener_simulation.py`

## Ce qui a ete retire
- Les anciennes routes non branchees
- Le vieux listener manager legacy
- La console operateur obsolete
- Les documents redondants et le code temporaire
- Les caches Python et fichiers compiles

## Lancer le projet
```powershell
python server/main.py
```

Puis creer un listener via l'UI ou l'API, et lancer le simulateur :
```powershell
python agent/beacon.py --server http://127.0.0.1:8000 --listener <listener_id>
```

## Tests
```powershell
python -m pytest tests/test_listener_simulation.py -q -p no:cacheprovider
```

## Notes
- Le mode actif est `defensive-simulation`
- Les listeners sont en memoire
- Le serveur n'accepte que des hosts loopback pour la partie listener de lab
- Le tasking est desactive
