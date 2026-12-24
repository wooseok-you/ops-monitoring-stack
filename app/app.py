import random
import time
from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "demo_app_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "demo_app_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
)


@app.before_request
def start_timer():
    g.start_time = time.time()


@app.after_request
def record_metrics(response):
    if request.path != "/metrics":
        endpoint = request.url_rule.rule if request.url_rule else "unmatched"
        elapsed = time.time() - getattr(g, "start_time", time.time())
        REQUEST_COUNT.labels(request.method, endpoint, str(response.status_code)).inc()
        REQUEST_LATENCY.labels(request.method, endpoint).observe(elapsed)
    return response


@app.route("/")
def index():
    return jsonify({"service": "demo-app", "status": "running"})


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"})


@app.route("/api/orders")
def orders():
    time.sleep(random.uniform(0.02, 0.15))
    return jsonify({"orders": 42, "status": "ok"})


@app.route("/api/slow")
def slow():
    time.sleep(random.uniform(1.5, 2.5))
    return jsonify({"status": "slow_ok"})


@app.route("/api/error")
def error():
    return jsonify({"error": "simulated internal server error"}), 500


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
