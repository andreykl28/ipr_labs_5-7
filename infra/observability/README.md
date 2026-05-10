# Observability Stack

## Цель
Развернуть стек наблюдаемости (Prometheus, Grafana, Grafana Tempo) для приложения Genesis-Interview. 

## Структура

```
infra/observability/
├── compose/                            # Docker Compose конфигурации
│   ├── prometheus/prometheus.yml
│   ├── grafana/
│   │   ├── dashboards/genesis-overview.json
│   │   └── provisioning/
│   │       ├── dashboards/dashboards.yml
│   │       └── datasources/datasources.yml
│   └── tempo/tempo.yaml
│
├── k8s/                                # Kubernetes манифесты (для Helm/Kustomize)
│   ├── tempo.yaml
│   ├── servicemonitor.yaml
│   └── grafana-dashboard-configmap.yaml # Для дашбордов Grafana
│
└── helm/                               # Helm-чарты для развёртывания в Kubernetes
    └── kube-prometheus-stack/values-dev.yaml # Оверрайды для kube-prometheus-stack
```

## Локальное развертывание (Docker Compose)

Чтобы запустить стек наблюдаемости локально:

1. **Убедитесь, что backend запущен** и доступен по адресу `http://host.docker.internal:8000/metrics`. Если нет, то запустите его (например, в Docker Compose).
2. **Запустите стек:**
   ```bash
   cd lab_5-7/ipr_labs_5-7/docker
   docker compose -f compose.observability.yml up -d
   ```

### Проверка
- **Prometheus UI:** http://localhost:19090 (логин/пароль: admin/admin)
  - Проверьте **Status -> Targets**: `genesis-interview-backend` должен быть **UP**.
- **Grafana UI:** http://localhost:13001 (логин/пароль: admin/admin)
  - Дашборд **Genesis-Interview Overview** (папка Lab7) должен показывать метрики.
- **Tempo UI:** http://localhost:13200
  - Проверьте, что Tempo принимает трейсы.

### Генерация трафика
Чтобы увидеть метрики и трейсы, сгенерируйте трафик:
```bash
curl http://host.docker.internal:8000/health
curl http://host.docker.internal:8000/migrations
```

## Развертывание в Kubernetes

1. **Установите Helm** (если ещё не установлен).
2. **Разверните Tempo:**
   ```bash
   kubectl apply -f infra/observability/k8s/tempo.yaml -n genesis-interview
   ```
3. **Добавьте репозиторий Prometheus Community Helm:**
   ```bash
   helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
   helm repo update
   ```
4. **Установите kube-prometheus-stack:**
   ```bash
   helm upgrade --install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
     --namespace genesis-interview-observability --create-namespace \
     -f infra/observability/helm/kube-prometheus-stack/values-dev.yaml
   ```
5. **Разверните ServiceMonitor для backend:**
   ```bash
   kubectl apply -f infra/observability/k8s/servicemonitor.yaml
   ```

### Проверка в Kubernetes
- **Prometheus UI:** `minikube service prometheus-kube-prometheus-stack -n genesis-interview-observability --url`
  - Проверьте **Status -> Targets**: `genesis-interview-backend` должен быть **UP**.
- **Grafana UI:** `minikube service grafana-kube-prometheus-stack -n genesis-interview-observability --url` (логин/пароль: admin/admin)
  - Импортируйте дашборд `genesis-interview-metrics-dashboard.json`.
- **Tempo:** Проверьте трейсы в Grafana.

## Инструментирование приложения

### Backend (Python FastAPI)
- **Метрики Prometheus:** `/metrics` endpoint, Counter и Histogram для HTTP запросов, бизнес-метрики.
- **Трейсинг OpenTelemetry:** HTTP OTLP exporter, FastAPIInstrumentor.

### Переменные окружения для трейсинга
Для backend Deployment:

| Переменная | Значение (пример) |
|------------|-------------------|
| `OTEL_ENABLED` | `true` |
| `OTEL_SERVICE_NAME` | `genesis-interview-backend` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://tempo.genesis-interview.svc.cluster.local:4318` |

(или внешний адрес Tempo, если не в том же кластере)

## Задание для самостоятельной работы

- **Скриншоты:** добавьте скриншоты Prometheus Targets, Grafana Dashboard и Grafana Tempo Trace в `docs/screenshots/lab7/`.
- **Бизнес-метрики:** убедитесь, что метрики `interviews_started_total` и `chat_messages_sent_total` инкрементируются.
- **Связка с frontend:** если frontend делает API-запросы, убедитесь, что трейсы сквозные.

