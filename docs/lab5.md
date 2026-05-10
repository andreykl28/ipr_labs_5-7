# Лабораторная работа №5 — Kubernetes

## Цель

Реализовать базовое развёртывание приложения **Genesis-Interview** в Kubernetes через YAML-манифесты, вынести конфигурацию в `ConfigMap`, чувствительные данные в `Secret`, настроить `Ingress`, добавить `HorizontalPodAutoscaler`.

## Выполненные шаги

### 1. Подготовка приложения

Приложение **Genesis-Interview** состоит из двух компонентов:
- **Backend** (Python FastAPI, порт 8000)
- **Frontend** (React + Vite + Nginx, порт 80)

Docker-образы собраны в окружении Minikube и доступны локально.

### 2. Созданные манифесты

Все манифесты находятся в [`k8s/lab5/`](../k8s/lab5/):

| Файл | Назначение |
|------|-----------|
| `namespace.yaml` | Namespace `genesis-interview` |
| `configmap.yaml` | Несекретная конфигурация (ENVIRONMENT, LOG_LEVEL) |
| `secret.example.yaml` | Шаблон секрета (DATABASE_URL, JWT_SECRET) |
| `backend-deployment.yaml` | Deployment backend (2 реплики, пробы, ресурсы, env из Secret) |
| `backend-service.yaml` | ClusterIP Service для backend (порт 8000) |
| `frontend-deployment.yaml` | Deployment frontend (2 реплики, Nginx на порту 80) |
| `frontend-service.yaml` | NodePort Service для frontend (порт 80, nodePort 30080) |
| `postgres-statefulset.yaml` | StatefulSet для PostgreSQL + Headless Service |
| `ingress.yaml` | Ingress для маршрутизации на `genesis-interview.local` |
| `hpa.yaml` | HPA для backend (1-5 реплик, по CPU 70%) |

### 3. Проверка развёртывания

```bash
# Все поды запущены
kubectl get pods -n genesis-interview
NAME                                         READY   STATUS    RESTARTS   AGE
genesis-interview-backend-7449dfc7c5-hwjvq   1/1     Running   0          3m
genesis-interview-backend-7449dfc7c5-qkps8   1/1     Running   0          3m
genesis-interview-frontend-5bc684cb6-67rh9   1/1     Running   0          4m
genesis-interview-frontend-5bc684cb6-9s99w   1/1     Running   0          4m
postgres-0                                   1/1     Running   0          3m

# Services
kubectl get services -n genesis-interview
NAME               TYPE        CLUSTER-IP      PORT(S)        AGE
backend-service    ClusterIP   10.108.136.65   8000/TCP       4m
frontend-service   NodePort    10.107.249.45   80:30080/TCP   4m
postgres           ClusterIP   None            5432/TCP       3m

# Ingress
kubectl get ingress -n genesis-interview
NAME                        CLASS   HOSTS                     ADDRESS   PORTS
genesis-interview-ingress   nginx   genesis-interview.local             80

# HPA
kubectl get hpa -n genesis-interview
NAME          REFERENCE                              TARGETS    MINPODS   MAXPODS   REPLICAS
backend-hpa   Deployment/genesis-interview-backend   0%/70%     1         5         2
```

### 4. Доступ к приложению

- Через NodePort: `http://192.168.49.2:30080`
- Через Ingress: `http://genesis-interview.local` (с записью в `/etc/hosts`)
- Через port-forward: `kubectl port-forward -n genesis-interview service/frontend-service 8080:80`

### 5. Итог

Выполнены все требования лабораторной работы №5:
- ✅ Приложение развёрнуто в Kubernetes через YAML-манифесты
- ✅ Несекретная конфигурация вынесена в ConfigMap
- ✅ Чувствительные данные вынесены в Secret
- ✅ Добавлен Ingress для внешнего доступа
- ✅ Добавлен HPA для автоматического масштабирования
- ✅ База данных PostgreSQL развёрнута через StatefulSet