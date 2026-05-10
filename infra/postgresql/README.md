# PostgreSQL Infrastructure

## Контракт для приложения

| Параметр | Значение (dev) | Значение (prod) |
|----------|---------------|-----------------|
| **Хост** | `postgres-dev` | `postgres-prod.infra.svc.cluster.local` |
| **Порт** | `5432` | `5432` |
| **База данных** | `genesis_interview` | `genesis_interview` |
| **Пользователь** | `user` | `user` |
| **DATABASE_URL** | `postgresql+asyncpg://user:pass@postgres-dev:5432/genesis_interview` | FQDN с секретами |

## Развертывание

### Через Helm

```bash
# Dev окружение
helm upgrade --install genesis-db ./k8s/helm/postgres-infra \
  --namespace genesis-interview \
  -f ./k8s/helm/postgres-infra/values-dev.yaml

# Prod окружение
helm upgrade --install genesis-db ./k8s/helm/postgres-infra \
  --namespace genesis-interview-prod \
  -f ./k8s/helm/postgres-infra/values-prod.yaml
```

### Через Kustomize

```bash
kubectl apply -k k8s/kustomization/overlays/dev