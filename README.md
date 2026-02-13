# Gest_abs

PFE – Réalisation d’une application IoT de Smart Campus (Smart Absence Control).

## Démo d'orchestration Docker/Kubernetes (Python)

Une démonstration complète avec **5 progiciels indépendants** est disponible ici:

- `orchestration-demo-python/README.md`

La démo inclut:

- 5 services Python (indépendants)
- communication inter-services en JSON
- orchestration séquentielle par `gateway_service`
- 5 Dockerfiles (1 image/service)
- `docker-compose.yml` pour essai local
- manifeste Kubernetes `k8s/all-in-one.yaml`
- simulation entrée Excel (CSV) + sorties JSON/Excel
