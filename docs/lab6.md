# Лабораторная работа №6 — Helm и Kustomize

## Цель

Научиться разделять манифесты приложения и инфраструктуры, описывать приложение через **Kustomize** (base + overlays) и через **Helm** (chart + values-файлы).

## Выполненные шаги

### Структура проекта

```
ipr_labs_5-7/
├── infra/postgresql/                          # Инфраструктура (БД)
│   ├── README.md                              # Контракт для приложения
│   └── k8s/
│       ├── helm/postgres-infra/               # Helm-чарт PostgreSQL
│       │   ├── Chart.yaml
│       │   ├── values.yaml
│       │   ├── values-dev.yaml
│       │   └── templates/
│       │       ├── _helpers.tpl
│       │       ├── statefulset.yaml
│       │       └── service.yaml
│       └── kustomization/                     # Kustomize для PostgreSQL
│           ├── base/kustomization.yaml
│           └── overlays/dev/kustomization.yaml
│
└── k8s/
    ├── lab5/                                  # Raw YAML (из лабы 5)
    ├── helm/genesis-interview/                # Helm-чарт приложения
    │   ├── Chart.yaml
    │   ├── values.yaml
    │   ├── values-dev.yaml
    │   └── templates/
    │       ├── backend-deployment.yaml
    │       ├── backend-service.yaml
    │       ├── frontend-deployment.yaml
    │       ├── frontend-service.yaml
    │       ├── hpa.yaml
    │       ├── ingress.yaml
    │       └── secret.yaml
    └── kustomization/                         # Kustomize для приложения
        ├── base/kustomization.yaml
        └── overlays/dev/kustomization.yaml
```

### 1️⃣ Инфраструктура (PostgreSQL)

**Helm:**
```bash
# Установка БД через Helm
cd infra/postgresql
helm upgrade --install genesis-db ./k8s/helm/postgres-infra \
  --namespace genesis-interview \
  -f ./k8s/helm/postgres-infra/values-dev.yaml
```

**Kustomize:**
```bash
kubectl apply -k infra/postgresql/k8s/kustomization/overlays/dev
```

Контракт для приложения:
- Хост: `postgres-dev`
- Порт: `5432`
- БД: `genesis_interview`
- Пользователь: `user`
- DATABASE_URL: `postgresql+asyncpg://user:pass@postgres-dev:5432/genesis_interview`

### 2️⃣ Приложение (Helm)

```bash
# Просмотр шаблонов без установки
helm template genesis-interview ./k8s/helm/genesis-interview \
  -f ./k8s/helm/genesis-interview/values-dev.yaml

# Установка
helm upgrade --install genesis-interview ./k8s/helm/genesis-interview \
  --namespace genesis-interview \
  -f ./k8s/helm/genesis-interview/values-dev.yaml
```

### 3️⃣ Приложение (Kustomize)

```bash
# Просмотр результата
kubectl kustomize k8s/kustomization/overlays/dev

# Применение
kubectl apply -k k8s/kustomization/overlays/dev
```

### Итог

Выполнены все требования лабораторной работы №6:
- ✅ Инфраструктура PostgreSQL выделена в отдельный каталог (`infra/postgresql/`)
- ✅ Создан Helm-чарт для инфраструктуры (StatefulSet, Headless Service)
- ✅ Создан Helm-чарт для приложения (Deployments, Services, HPA, Ingress, Secret)
- ✅ Создана Kustomize base + overlays/dev для приложения
- ✅ Создана Kustomize base + overlays/dev для инфраструктуры
- ✅ Описан контракт между приложением и БД
- ✅ В Helm-чарте приложения нет манифестов БД (используется контракт)