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
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "invalid json"})
            return

        try:
            status, response = handle_json_route(self.path, payload)
        except KeyError as exc:
            self._send_json(400, {"error": f"missing field: {exc}"})
            return
        except Exception as exc:  # defensive server guard
            self._send_json(500, {"error": f"internal error: {exc}"})
            return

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
            events = stream_turn_events(payload, persist=True)
            sse_body = sse_payload_from_events(events)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            self.wfile.write(sse_body.encode("utf-8"))
            return

        if parsed.path == "/v1/session/history":
            params = parse_qs(parsed.query)
            session_id = params.get("session_id", [None])[0]
            limit_raw = params.get("limit", ["20"])[0]
            if not session_id:
                self._send_json(400, {"error": "session_id required"})
                return
            try:
                limit = int(limit_raw)
            except ValueError:
                self._send_json(400, {"error": "limit must be integer"})
                return
            status, response = handle_json_route("/v1/session/history", {"session_id": session_id, "limit": limit})
            self._send_json(status, response)
            return

        status, response = handle_json_route(parsed.path, None)
        self._send_json(status, response)


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    run_migrations()
    server = ThreadingHTTPServer((host, port), OrionHandler)
    print(f"Orion backend listening on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
