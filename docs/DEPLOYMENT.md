# Deployment

## Dev
```bash
cp .env.example .env
make bootstrap
uvicorn ncs.api.main:app --reload --app-dir src
```

Docker

```bash
docker compose up --build
```

Kubernetes

```bash
kubectl apply -f deploy/k8s/
```

