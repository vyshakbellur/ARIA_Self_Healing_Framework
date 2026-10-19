"""Two local HTTP endpoints executing committed fixture code with real observations.

Engineering replay only: not an enterprise benchmark, OTel exporter, or production
connector. No fault label is used to generate telemetry: status/logs/spans are
recorded from actual execution. Runtime outage injection is explicitly controlled.
"""
from __future__ import annotations

import json
import runpy
import threading
import time
import uuid
from collections import defaultdict
from contextlib import ExitStack
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen


def _now():
    return datetime.now(timezone.utc).isoformat()


def exercise(repo: Path, *, unavailable: bool = False, repetitions: int = 2) -> dict:
    """Execute the four region/client cohorts against two loopback HTTP endpoints."""
    if repetitions < 1:
        raise ValueError("repetitions must be positive")
    pricing = runpy.run_path(str(repo / "pricing.py"))["quote"]
    checkout = runpy.run_path(str(repo / "checkout.py"))["total"]
    spans, logs, requests = [], [], []
    lock = threading.Lock()
    urls = {}

    def handler(service):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                trace = self.headers["X-Trace-ID"]
                parent = self.headers.get("X-Parent-Span")
                span = uuid.uuid4().hex[:16]
                params = parse_qs(urlparse(self.path).query)
                cohort = {key: params[key][0] for key in ("region", "client")}
                started_at, start = _now(), time.perf_counter()
                status, event = 200, "request_completed"
                try:
                    if service == "pricing":
                        if unavailable:
                            raise ConnectionError("pricing dependency unavailable")
                        output = pricing(**cohort)
                    else:
                        req = Request(urls["pricing"] + "/quote?" + urlencode(cohort),
                                      headers={"X-Trace-ID": trace, "X-Parent-Span": span})
                        with urlopen(req, timeout=3) as response:
                            quote = json.loads(response.read())
                        output = checkout(quote)
                except Exception as exc:
                    status = 503 if isinstance(exc, (ConnectionError, HTTPError)) else 500
                    event = f"{type(exc).__name__}: {exc}"
                    output = {"error": event}
                body = json.dumps(output).encode()
                with lock:
                    spans.append({"trace_id": trace, "span_id": span, "parent_span_id": parent,
                                  "service": service, "time": started_at,
                                  "duration_ms": (time.perf_counter() - start) * 1000,
                                  "status": status, **cohort})
                    logs.append({"trace_id": trace, "span_id": span, "service": service,
                                 "time": _now(), "level": "ERROR" if status >= 400 else "INFO",
                                 "message": event, **cohort})
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
        return Handler

    with ExitStack() as stack:
        for service in ("pricing", "checkout"):
            server = ThreadingHTTPServer(("127.0.0.1", 0), handler(service))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            stack.callback(server.server_close)
            stack.callback(thread.join, 5)
            stack.callback(server.shutdown)
            urls[service] = f"http://127.0.0.1:{server.server_port}"
        for _ in range(repetitions):
            for region in ("eu", "us"):
                for client in ("mobile", "web"):
                    trace = uuid.uuid4().hex
                    query = urlencode({"region": region, "client": client})
                    request = Request(urls["checkout"] + "/checkout?" + query,
                                      headers={"X-Trace-ID": trace})
                    try:
                        response = urlopen(request, timeout=5)
                    except HTTPError as exc:
                        response = exc
                    with response:
                        requests.append({"trace_id": trace, "region": region, "client": client,
                                         "status": response.status,
                                         "body": json.loads(response.read())})
    grouped = defaultdict(list)
    for span in spans:
        grouped[(span["service"], span["region"], span["client"])].append(span)
    metrics = [{"service": key[0], "region": key[1], "client": key[2],
                "requests": len(values), "errors": sum(v["status"] >= 400 for v in values),
                "mean_duration_ms": sum(v["duration_ms"] for v in values) / len(values)}
               for key, values in sorted(grouped.items())]
    return {"schema_version": "aria.local-http-telemetry/v1", "requests": requests,
            "metrics": metrics, "logs": logs, "traces": spans,
            "collection": "actual_local_http_execution; not production or OTel"}
