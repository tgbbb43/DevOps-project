# StackShift-K8s

Minimal online-store microservices app, built as the foundation for a DevOps pipeline (Docker -> Kubernetes -> CI/CD).

## Services

| Service | Port | Responsibility |
|---|---|---|
| users-service | 8001 | CRUD for users |
| products-service | 8002 | CRUD for products + stock management |
| orders-service | 8003 | Creates orders; calls users-service and products-service over HTTP |

All three services share a single MongoDB container, each using its own logical database (`users_db`, `products_db`, `orders_db`) — keeping data isolated per service without running three separate database containers. Inter-service URLs are configured via environment variables (`USERS_SERVICE_URL`, `PRODUCTS_SERVICE_URL`, `MONGO_URL`), so they can be repointed to Kubernetes service DNS names later without code changes.

## Run with Docker Compose

Each backend service has its own multi-stage `Dockerfile` (a `builder` stage that compiles dependencies, then a slim runtime stage with a non-root user). `docker-compose.yml` at the repo root wires everything together: MongoDB, the three services, and an **Nginx gateway** ([gateway/](gateway/)) that serves a single-page frontend and reverse-proxies API calls — so the whole app is reachable from one address.

```bash
docker compose up --build
```

Then open **http://localhost:8080** — one page with forms for users, products, and orders, all talking to the backend through the gateway (no need to know individual service ports).

How routing works: the gateway serves the static frontend at `/`, and proxies `/api/users/*` → users-service, `/api/products/*` → products-service, `/api/orders/*` → orders-service (using Docker Compose's internal service DNS — e.g. `http://users-service:8001`). This mirrors how a Kubernetes Ingress will route traffic later.

The individual service ports (8001-8003) stay published too, so `/docs` (Swagger UI) and `/health` remain directly reachable per service for debugging.

## Run on Kubernetes (Helm)

Images are published to Docker Hub as `eli9476/stackshift-<service>:<tag>` (multi-stage builds, non-root runtime user, immutable version tags — never `:latest` in the chart). The Helm chart lives in [helm/stackshift/](helm/stackshift/):

- **Namespace**: dedicated `stackshift` namespace (created via `--create-namespace`, not templated — avoids Helm deleting its own release metadata on uninstall).
- **ConfigMap**: shared non-secret config (`MONGO_URL`, `USERS_SERVICE_URL`, `PRODUCTS_SERVICE_URL`).
- **MongoDB**: `StatefulSet` + headless `Service` + a `PersistentVolumeClaim` per replica (stateful workloads don't belong in a `Deployment`).
- **App services**: one `Deployment` + `ClusterIP` `Service` each (templated via a single `range` over `values.yaml`), each with readiness/liveness probes on `/health` and explicit CPU/memory requests & limits.
- **Ingress**: a single `nginx` Ingress routes everything to the `gateway` Service, which then does its own internal routing — mirroring the Docker Compose setup almost exactly.

Each service is versioned independently (`gateway: v2`, others: `v1` — see `values.yaml`), so a fix to one service doesn't force a rebuild of the others.

```bash
minikube start
minikube addons enable ingress

helm install stackshift helm/stackshift -n stackshift --create-namespace
kubectl get pods,svc,ingress -n stackshift
```

To reach it from a browser: run `minikube tunnel` in its own terminal, add `127.0.0.1  stackshift.local` to your hosts file, then open `http://stackshift.local`. (Printed automatically as Helm NOTES after install.)

To deploy a new version of one service: bump its `tag` in `values.yaml`, rebuild + push that image, then `helm upgrade stackshift helm/stackshift -n stackshift`.

## Run locally (without Docker)

First, start MongoDB (requires Docker Desktop running):

```bash
docker run -d --name mongo -p 27017:27017 mongo:7
```

Then, from each service directory, in separate terminals:

```bash
cd services/users-service
python -m venv .venv && .venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

```bash
cd services/products-service
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

```bash
cd services/orders-service
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
set USERS_SERVICE_URL=http://localhost:8001
set PRODUCTS_SERVICE_URL=http://localhost:8002
uvicorn app.main:app --reload --port 8003
```

Each service exposes interactive docs at `/docs` (e.g. http://localhost:8001/docs) and a health check at `/health`.

## Quick smoke test

`user_id`/`product_id` are MongoDB ObjectId strings returned by the create calls — substitute the real `id` values from the first two responses into the third:

```bash
curl -X POST http://localhost:8001/users -H "Content-Type: application/json" -d "{\"name\":\"Alice\",\"email\":\"alice@example.com\"}"
curl -X POST http://localhost:8002/products -H "Content-Type: application/json" -d "{\"name\":\"Keyboard\",\"price\":99.9,\"stock\":10}"
curl -X POST http://localhost:8003/orders -H "Content-Type: application/json" -d "{\"user_id\":\"<id from users response>\",\"product_id\":\"<id from products response>\",\"quantity\":2}"
```
# DevOps-project
