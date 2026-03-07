from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app.api.routes import handle_json_route, sse_payload_from_events, stream_turn_events
from app.storage.db import run_migrations


class OrionHandler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, response: dict) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode("utf-8"))

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length else "{}"
        payload = json.loads(body)
        status, response = handle_json_route(self.path, payload)
        self._send_json(status, response)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/v1/session/turn/stream":
            params = parse_qs(parsed.query)
            user_message = params.get("user_message", [""])[0]
            session_id = params.get("session_id", ["ios-session"])[0]
            payload = {
                "session_id": session_id,
                "user_message": user_message,
                "dry_run": params.get("dry_run", ["false"])[0].lower() == "true",
                "approvals": {},
            }
            events = stream_turn_events(payload)
            sse_body = sse_payload_from_events(events)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            self.wfile.write(sse_body.encode("utf-8"))
            return
        self._send_json(404, {"error": "not found"})


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    run_migrations()
    server = ThreadingHTTPServer((host, port), OrionHandler)
    print(f"Orion backend listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
