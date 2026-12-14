# DCE – Docker multi-container application

Simple task list app made of two containers:

| Service    | Image                                   | Description                                  |
|------------|-----------------------------------------|----------------------------------------------|
| `frontend` | `ghcr.io/gabigol22/dce-docker-app-frontend`       | nginx serving a small HTML/JS page; proxies `/api` and `/health` to the backend |
| `backend`  | `ghcr.io/gabigol22/dce-docker-app-backend`        | Python Flask REST API (run with gunicorn)    |

## REST API (backend, port 5000)

| Method | Path                | Description              |
|--------|---------------------|--------------------------|
| GET    | `/health`           | Health check             |
| GET    | `/api/tasks`        | List all tasks           |
| GET    | `/api/tasks/<id>`   | Get one task             |
| POST   | `/api/tasks`        | Create task `{"title": "..."}` |
| PUT    | `/api/tasks/<id>`   | Update task `{"title": "...", "done": true}` |
| DELETE | `/api/tasks/<id>`   | Delete task              |

Data is kept in memory (it is lost when the container restarts).

## Run locally with Docker Compose

```bash
docker compose up --build
```

Open http://localhost:8080

Examples:

```bash
curl http://localhost:8080/health
curl http://localhost:8080/api/tasks
curl -X POST -H "Content-Type: application/json" -d '{"title":"Hello"}' http://localhost:8080/api/tasks
curl -X PUT  -H "Content-Type: application/json" -d '{"done":true}' http://localhost:8080/api/tasks/3
curl -X DELETE http://localhost:8080/api/tasks/3
```

## Run the images from GitHub Container Registry

```bash
docker compose pull
docker compose up -d
```

## CI/CD – GitHub Actions

`.github/workflows/backend.yml` and `.github/workflows/frontend.yml` build each image
(linux/amd64 + linux/arm64) and push it to `ghcr.io` on every push to `main`
that changes the corresponding folder (or manually via *Run workflow*).
Images are tagged `latest` and `sha-<commit>`.

## Part 2 – Kubernetes (Minikube)

The `k8s/` folder contains the same application as `docker-compose.yml`, migrated to Kubernetes:

| docker compose                       | Kubernetes (`k8s/`)                                  |
|--------------------------------------|------------------------------------------------------|
| service `backend`                    | Deployment `backend` (1 replica) + ClusterIP Service `backend:5000` |
| `healthcheck` on `/health`           | `readinessProbe` + `livenessProbe` on `/health`      |
| service `frontend`                   | Deployment `frontend` (2 replicas)                   |
| `ports: "8080:80"`                   | NodePort Service `frontend` (port 30080)             |
| `depends_on: backend (healthy)`      | backend Pod is only added to the Service when its readiness probe passes |

The Service is called `backend`, so the nginx config of the frontend works without changes.
The images are pulled from GHCR (public packages, no pull secret needed).

```bash
minikube start --driver=docker
kubectl apply -f k8s/
kubectl get pods            # wait until all pods are Running and READY 1/1
minikube service frontend   # opens the app in the browser
```

Clean up:

```bash
kubectl delete -f k8s/
minikube stop
```

(Without kubectl installed, use `minikube kubectl -- ...` instead of `kubectl ...`.)
