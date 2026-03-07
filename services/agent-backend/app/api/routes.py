from __future__ import annotations

import json
from uuid import uuid4

from app.core.executor import Executor
from app.core.planner import Planner
from app.core.policy import ConfirmationPolicy
from app.mcp.server import MCPToolServer
from app.models.contracts import TurnRequest, TurnResponse, UserPreferences
from app.providers.llm import MockLLMProvider
from app.tools.registry import build_registry


def session_start(_: dict | None = None) -> dict[str, str]:
    return {"session_id": f"sess-{uuid4().hex[:10]}"}


def session_turn(payload: dict) -> TurnResponse:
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
    return TurnResponse(request.session_id, assistant_message, plan, [plan_event, *events])


def handle_json_route(path: str, payload: dict | None) -> tuple[int, dict]:
    if path == "/v1/session/start":
        return 200, session_start(payload)
    if path == "/v1/session/turn":
        if not payload:
            return 400, {"error": "payload required"}
        return 200, session_turn(payload).to_dict()
    return 404, {"error": "not found"}
