from prometheus_client import Counter, Histogram, generate_latest, REGISTRY
import time


# HTTP metrics
HTTP_REQUESTS_TOTAL = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

HTTP_REQUEST_DURATION = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint'],
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0, 10.0)
)

# Business metrics
INTERVIEWS_STARTED = Counter(
    'interviews_started_total',
    'Total number of interviews started'
)

CHAT_MESSAGES_SENT = Counter(
    'chat_messages_sent_total',
    'Total number of chat messages sent'
)


def get_metrics():
    return generate_latest(REGISTRY).decode('utf-8')