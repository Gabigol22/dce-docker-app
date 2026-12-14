# DCE assignment – Task list app with Docker and Kubernetes

This is my project for the DCE course. It is a small task list application split into two
containers: a frontend and a REST backend written in Python with Flask.

The assignment has two parts:

1. Run the app with **Docker Compose**, building both images with **GitHub Actions** and
   publishing them to the **GitHub Container Registry** (ghcr.io).
2. Move the same app from Docker Compose to **Kubernetes**, running it on **Minikube**.

## How the app works

The **frontend** is an nginx container that serves a simple web page (HTML, CSS and a bit of
JavaScript). From the page you can add tasks, mark them as done and delete them.

The **backend** is a Flask REST API that stores the tasks. To keep things simple the tasks are
kept in memory, so they are lost when the backend container restarts. The app starts with two
example tasks.

The browser only talks to the frontend. nginx forwards every request that starts with `/api`
(and `/health`) to the backend using the hostname `backend`. This is the name of the service in
Docker Compose, and I kept the same name for the Kubernetes Service, so the frontend did not
need any change when moving to Kubernetes.

```
browser ──> frontend (nginx :80) ──/api──> backend (Flask :5000)
```

### Project structure

```
backend/                Flask API, requirements and Dockerfile
frontend/               web page, nginx config and Dockerfile
docker-compose.yml      part 1: run both containers with Docker Compose
k8s/                    part 2: Kubernetes manifests for Minikube
.github/workflows/      GitHub Actions that build and push the images
```

## REST API

The backend has a health check and five operations on tasks:

| Method | Endpoint            | What it does                                        |
|--------|---------------------|-----------------------------------------------------|
| GET    | `/health`           | Health check, returns `{"status": "ok"}`            |
| GET    | `/api/tasks`        | Returns all tasks                                   |
| GET    | `/api/tasks/<id>`   | Returns one task                                    |
| POST   | `/api/tasks`        | Creates a task, body: `{"title": "Buy milk"}`       |
| PUT    | `/api/tasks/<id>`   | Updates a task, body: `{"title": "...", "done": true}` |
| DELETE | `/api/tasks/<id>`   | Deletes a task                                      |

If a task does not exist the API answers with `404`, and creating a task without a title
returns `400`.

## Part 1 – Docker Compose

### Building the images with GitHub Actions

There is one workflow per image: `.github/workflows/backend.yml` and
`.github/workflows/frontend.yml`. They are based on the example from the
[iac-development-container](https://github.com/maxotta/iac-development-container) repository.

Each workflow runs when something changes in its folder on the `main` branch (it can also be
started by hand from the Actions tab). It logs in to ghcr.io with the `GITHUB_TOKEN`, builds the
image for `linux/amd64` and `linux/arm64` and pushes it with two tags: `latest` and the commit
hash.

The published images are:

- `ghcr.io/gabigol22/dce-docker-app-backend`
- `ghcr.io/gabigol22/dce-docker-app-frontend`

Both packages are public, so they can be pulled without logging in.

### Running it

`docker-compose.yml` defines the two services. The backend has a health check that calls
`/health`, and the frontend only starts once the backend is healthy. The frontend is published
on port 8080.

To run the images from ghcr.io:

```bash
docker compose pull
docker compose up -d
```

Or, to build the images locally from the source code:

```bash
docker compose up -d --build
```

Then open http://localhost:8080 in the browser. To stop everything: `docker compose down`.

### Trying the API

With the app running you can also call the API directly. These commands work in order on a
fresh start (the two example tasks have ids 1 and 2, so the new task gets id 3):

```bash
curl http://localhost:8080/health
curl http://localhost:8080/api/tasks
curl -X POST -H "Content-Type: application/json" -d "{\"title\": \"Buy milk\"}" http://localhost:8080/api/tasks
curl -X PUT -H "Content-Type: application/json" -d "{\"done\": true}" http://localhost:8080/api/tasks/3
curl -X DELETE http://localhost:8080/api/tasks/3
```

## Part 2 – Kubernetes with Minikube

The `k8s/` folder has two files, one for each part of the app. Each file contains a Deployment
and a Service. This is how the Docker Compose setup translates to Kubernetes:

| Docker Compose                        | Kubernetes                                               |
|---------------------------------------|----------------------------------------------------------|
| `backend` service                     | `backend` Deployment and a ClusterIP Service on port 5000 |
| `healthcheck` on `/health`            | readiness and liveness probes on `/health`               |
| `depends_on` (backend healthy)        | the backend only receives traffic once its readiness probe passes |
| `frontend` service                    | `frontend` Deployment with 2 replicas                    |
| `ports: "8080:80"`                    | `frontend` Service of type NodePort (port 30080)         |

The backend runs with only one replica on purpose: the tasks are stored in memory, so with more
replicas each pod would have its own list of tasks.

### Running it

These steps are for Windows with Docker Desktop. Docker Desktop has to be running, and Minikube can
be installed with `winget install Kubernetes.minikube`. I used `minikube kubectl --` so it is
not necessary to install kubectl separately.

```bash
minikube start --driver=docker
minikube kubectl -- apply -f k8s/
minikube kubectl -- get pods
```

When all pods are `Running` and `1/1` ready, open the app with:

```bash
minikube service frontend
```

This opens the app in the browser. On Windows the terminal has to stay open while you use it.

Some useful commands to look at what is running:

```bash
minikube kubectl -- get all
minikube kubectl -- logs -l app=backend
minikube dashboard
```

To remove the app and stop Minikube:

```bash
minikube kubectl -- delete -f k8s/
minikube stop
```

If you have kubectl installed, you can use `kubectl` instead of `minikube kubectl --` in all
the commands above.
