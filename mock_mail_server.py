#!/usr/bin/env python3
"""Local-only mock mail API with per-source rate limiting."""

import json
import threading
import time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = "127.0.0.1"
PORT = 8080
WINDOW_SECONDS = 10
MAX_SENDS = 5

_lock = threading.Lock()
_windows = defaultdict(list)
_stats = {"accepted": 0, "rejected": 0, "total": 0}


def allow_send(source):
    now = time.monotonic()
    cutoff = now - WINDOW_SECONDS

    with _lock:
        timestamps = [item for item in _windows[source] if item > cutoff]
        if len(timestamps) >= MAX_SENDS:
            _stats["rejected"] += 1
            _stats["total"] += 1
            _windows[source] = timestamps
            return False

        timestamps.append(now)
        _windows[source] = timestamps
        _stats["accepted"] += 1
        _stats["total"] += 1
        return True


class Handler(BaseHTTPRequestHandler):
    server_version = "MockMailDefense/1.0"

    def send_json(self, status, payload):
        body = json.dumps(payload, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/send":
            self.send_json(404, {"error": "not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 4096:
                self.send_json(413, {"error": "payload too large"})
                return
            payload = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(400, {"error": "invalid JSON"})
            return

        if not all(isinstance(payload.get(key), str) for key in ("from", "to", "subject", "body")):
            self.send_json(400, {"error": "from, to, subject, and body must be strings"})
            return

        source = self.client_address[0]
        if not allow_send(source):
            self.send_json(429, {
                "error": "rate limit exceeded",
                "retry_after_seconds": WINDOW_SECONDS,
            })
            return

        self.send_json(202, {
            "status": "accepted",
            "message": "mock message queued locally",
        })

    def do_GET(self):
        if self.path != "/stats":
            self.send_json(404, {"error": "not found"})
            return
        with _lock:
            payload = dict(_stats)
            payload["window_seconds"] = WINDOW_SECONDS
            payload["max_sends_per_window"] = MAX_SENDS
        self.send_json(200, payload)

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("Mock mail defense lab listening at http://127.0.0.1:%d" % PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
