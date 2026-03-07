from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from app.core.executor import Executor
from app.core.planner import Planner
from app.core.policy import ConfirmationPolicy
from app.mcp.server import MCPToolServer
from app.models.contracts import ExecutionEvent, TurnRequest, TurnResponse, UserPreferences
from app.providers.llm import MockLLMProvider
from app.storage.db import create_session, recent_turns, save_turn
from app.tools.registry import build_registry


def session_start(_: dict | None = None) -> dict[str, str]:
    session_id = f"sess-{uuid4().hex[:10]}"
    create_session(session_id)
    return {"session_id": session_id}


def _build_turn(payload: dict) -> tuple[TurnRequest, TurnResponse]:
    prefs_payload = payload.get("preferences", {})
    request = TurnRequest(
        session_id=payload["session_id"],
        user_message=payload["user_message"],
        dry_run=payload.get("dry_run", False),
        approvals=payload.get("approvals", {}),
        preferences=UserPreferences(
            assistant_name=prefs_payload.get("assistant_name", "Orion"),
            always_ask_before_write=prefs_payload.get("always_ask_before_write", True),
            dry_run_default=prefs_payload.get("dry_run_default", False),
        ),
    )

    planner = Planner(MockLLMProvider())
    registry = build_registry()
    mcp_server = MCPToolServer(registry)
    executor = Executor(mcp_server, ConfirmationPolicy())
    plan, plan_event = planner.make_plan(request.user_message)
    assistant_message, events = executor.execute(plan, request)
    response = TurnResponse(request.session_id, assistant_message, plan, [plan_event, *events])
    return request, response


def session_turn(payload: dict) -> TurnResponse:
    request, response = _build_turn(payload)
    save_turn(request.session_id, request.user_message, response.assistant_message, response.to_dict()["events"])
    return response


def stream_turn_events(payload: dict, persist: bool = True) -> list[ExecutionEvent]:
    request, response = _build_turn(payload)
    if persist:
        save_turn(request.session_id, request.user_message, response.assistant_message, response.to_dict()["events"])
    return response.events


def sse_payload_from_events(events: list[ExecutionEvent]) -> str:
    lines: list[str] = []
    for event in events:
        lines.append(f"event: {event.type.value}")
        lines.append(f"data: {json.dumps({'step_id': event.step_id, 'message': event.message, 'data': event.data})}")
        lines.append("")
    lines.append("event: done")
    lines.append("data: {}")
    lines.append("")
    return "\n".join(lines)


def handle_json_route(path: str, payload: dict | None) -> tuple[int, dict[str, Any]]:
    if path == "/healthz":
        return 200, {"status": "ok"}
    if path == "/v1/session/start":
        return 200, session_start(payload)
    if path == "/v1/session/turn":
        if not payload:
            return 400, {"error": "payload required"}
        return 200, session_turn(payload).to_dict()
    if path.startswith("/v1/session/history"):
        if not payload or "session_id" not in payload:
            return 400, {"error": "session_id required"}
        return 200, {"turns": recent_turns(payload["session_id"], payload.get("limit", 20))}
    return 404, {"error": "not found"}
