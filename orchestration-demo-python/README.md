# Démo Python: 5 progiciels indépendants + orchestration Kubernetes

Cette démo simule **5 progiciels indépendants** qui communiquent entre eux via **JSON** de façon **séquentielle**.

## Les 5 progiciels (services)

1. `auth_service` : reçoit l'entrée de type Excel (simulée) et normalise les lignes.
2. `attendance_service` : valide les données métier.
3. `reporting_service` : calcule un rapport d'absence.
4. `notification_service` : publie les sorties finales.
5. `gateway_service` : orchestre l'enchaînement séquentiel des 4 services.

## Flux séquentiel (JSON inter-services)

`Excel (entrée)` -> `ingest-excel` -> `validate` -> `compute-report` -> `publish` -> `JSON + Excel (sorties simulées)`

> Remarque: pour une démo légère, le fichier Excel est simulé par un CSV (`samples/absences_input.csv`) converti en JSON, ce qui représente très bien le même processus ETL.

## Construire les 5 images Docker

Depuis `orchestration-demo-python/` :

```bash
docker build -t auth-service:latest ./auth_service
docker build -t attendance-service:latest ./attendance_service
docker build -t reporting-service:latest ./reporting_service
docker build -t notification-service:latest ./notification_service
docker build -t gateway-service:latest ./gateway_service
```

## Lancer la simulation avec Docker Compose

```bash
docker compose up --build -d
python simulate_excel_input.py
docker compose down
```

## Test automatique (recommandé)

Exécute tous les tests disponibles (unitaires + compile + test d'intégration Docker si Docker est installé) :

```bash
./test_all.sh
```

## Orchestration Kubernetes

Le manifeste `k8s/all-in-one.yaml` contient les `Deployment` + `Service` des 5 applications.

```bash
kubectl apply -f k8s/all-in-one.yaml
kubectl get pods
kubectl get svc
kubectl port-forward service/gateway-service 5000:5000
python simulate_excel_input.py
```

## Exemple d'entrée/sortie

- Entrée: `samples/absences_input.csv` (simule un fichier Excel source)
- Sortie:
  - JSON final (simulé) par `notification_service`
  - Excel final (simulé via `excel_rows`) par `notification_service`

## Conseils production

- Utiliser un registre d'images (Docker Hub / GHCR / ECR).
- Ajouter `readinessProbe` et `livenessProbe`.
- Ajouter `ConfigMap` / `Secret`.
- Ajouter traçage + métriques (OpenTelemetry, Prometheus, Grafana).
- Ajouter retry/circuit-breaker (code ou service mesh).
