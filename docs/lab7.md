# Лабораторная работа №7 — Observability (Prometheus, Grafana, Grafana Tempo)

## Цель
Научиться экспортировать метрики, настраивать их скрейпинг, строить дашборды в Grafana, внедрять распределённый трейсинг (OpenTelemetry, OTLP) с Grafana Tempo, и разделять код приложения и платформенный стек наблюдаемости.

## Выполненные шаги

### Структура проекта

```
ipr_labs_5-7/
├── app/backend/                            # Backend с инструментацией
│   ├── observability/                      # Метрики и трейсинг
│   │   ├── __init__.py
│   │   ├── metrics.py                      # Прометеус метрики
│   │   └── telemetry.py                    # OpenTelemetry Tracing
│   └── main.py                             # Интеграция метрик и трейсинга
│   └── requirements.txt                    # Зависимости для observability
│
├── docker/compose.observability.yml        # Docker Compose для локального стека
│
├── infra/observability/                    # Инфраструктурные манифесты observability
│   ├── README.md                           # Описание стека, команды
│   ├── compose/                            # Docker Compose конфиги
│   │   ├── prometheus/prometheus.yml
│   │   ├── grafana/
│   │   │   ├── dashboards/genesis-overview.json # Дашборд Grafana
│   │   │   └── provisioning/
│   │   │       ├── dashboards/dashboards.yml
│   │   │       └── datasources/datasources.yml
│   │   └── tempo/tempo.yaml
│   │
│   └── k8s/                                # Kubernetes манифесты
│       ├── tempo.yaml                      # Deployment и Service для Tempo
│       ├── servicemonitor.yaml             # ServiceMonitor для Prometheus
│       └── grafana-dashboard-configmap.yaml # Дашборды Grafana (опционально)
│
└── docs/screenshots/lab7/                  # Папка для скриншотов
```

### 1. Инструментирование Backend

- **Метрики Prometheus**: В `app/backend/observability/metrics.py` определены Counter (`http_requests_total`, `interviews_started_total`, `chat_messages_sent_total`) и Histogram (`http_request_duration_seconds`) для сбора метрик HTTP-запросов и бизнес-событий. Добавлен endpoint `/metrics` в `main.py`.
- **Трейсинг OpenTelemetry**: В `app/backend/observability/telemetry.py` настроен OTLP HTTP exporter для отправки трейсов в Grafana Tempo. `FastAPIInstrumentor` используется для автоматической инструментирования FastAPI. Интегрировано в `main.py`.
- **Зависимости**: Обновлён `app/backend/requirements.txt` для включения библиотек `prometheus_client`, `opentelemetry-api`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp-proto-http`, `opentelemetry-instrumentation-fastapi`.

### 2. Локальный стек наблюдаемости (Docker Compose)

Стек наблюдаемости для локальной разработки определён в `docker/compose.observability.yml` и включает Prometheus, Grafana, Tempo.

- **Prometheus**: Настроен для скрейпинга метрик с backend приложения по адресу `host.docker.internal:8000/metrics`.
- **Grafana**: Автоматически провижионирует дашборды и источники данных (Prometheus, Tempo).
- **Tempo**: Настроен для приёма трейсов по OTLP (порты 4317, 4318).

**Команды для запуска:**

```bash
# В корне репозитория Genesis-Interview (lab3), запустите backend:
cd /home/andrey/MAI/IPR/lab3/Genesis-Interview
docker compose up -d

# Затем, в ipr_labs_5-7, запустите стек наблюдаемости:
cd /home/andrey/MAI/IPR/lab_5-7/ipr_labs_5-7/docker
docker compose -f compose.observability.yml up -d
```

**Адреса для проверки:**
- Prometheus UI: `http://localhost:19090`
- Grafana UI: `http://localhost:13001` (admin/admin)
- Tempo UI (через Grafana Explore): `http://localhost:13001`

### 3. Развертывание в Kubernetes

- **Tempo**: Манифест `infra/observability/k8s/tempo.yaml` разворачивает Tempo Deployment и Service.
- **Prometheus + Grafana**: Используется Helm-чарт `kube-prometheus-stack` с кастомизированными значениями (`infra/observability/helm/kube-prometheus-stack/values-dev.yaml`) для установки Prometheus Operator, Prometheus и Grafana в кластер.
- **ServiceMonitor**: Манифест `infra/observability/k8s/servicemonitor.yaml` настраивает Prometheus на автоматическое обнаружение и скрейпинг метрик с backend приложения.
- **Grafana Dashboard**: Дашборд `genesis-interview-metrics-dashboard.json` создан и может быть импортирован в Grafana.

**Команды для развертывания:**

```bash
# В корне ipr_labs_5-7:

# 1. Разверните Tempo (если не развёрнут)
kubectl apply -f infra/observability/k8s/tempo.yaml -n genesis-interview

# 2. Добавьте репозиторий Prometheus Community Helm
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# 3. Установите kube-prometheus-stack (в отдельный namespace для observability)
helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
  --namespace genesis-interview-observability --create-namespace \
  -f infra/observability/helm/kube-prometheus-stack/values-dev.yaml

# 4. Разверните ServiceMonitor для backend (в namespace приложения)
kubectl apply -f infra/observability/k8s/servicemonitor.yaml

# 5. Обновите Backend Deployment, чтобы включить трейсинг
#    Добавьте переменные окружения OTEL_ENABLED и OTEL_EXPORTER_OTLP_ENDPOINT
#    в манифест backend-deployment.yaml или Helm values.
#    Пример: OTEL_EXPORTER_OTLP_ENDPOINT=http://tempo.genesis-interview.svc.cluster.local:4318
```

### 4. Проверка в Kubernetes

- **Prometheus UI:** `minikube service prometheus-kube-prometheus-stack -n genesis-interview-observability --url`
- **Grafana UI:** `minikube service grafana-kube-prometheus-stack -n genesis-interview-observability --url` (admin/admin)
- **Tempo:** Через Grafana Explore, после генерации трафика.

### Скриншоты

Создайте и добавьте скриншоты:
- `docs/screenshots/lab7/prometheus-targets.png`
- `docs/screenshots/lab7/grafana-dashboard.png`
- `docs/screenshots/lab7/tempo-trace.png`
