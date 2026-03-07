from pathlib import Path

from app.api.routes import handle_json_route, sse_payload_from_events, stream_turn_events
from app.storage.db import DB_PATH, run_migrations


def setup_module() -> None:
    if Path(DB_PATH).exists():
        Path(DB_PATH).unlink()
    run_migrations()


def test_session_start_persists_session():
    status, body = handle_json_route("/v1/session/start", {})
    assert status == 200
    assert body["session_id"].startswith("sess-")


def test_turn_requires_approval_for_writes():
    payload = {
        "session_id": "sess-1",
        "user_message": "Schedule lunch with Amit tomorrow at 1 pm and remind me 30 minutes before",
        "dry_run": False,
        "approvals": {},
        "preferences": {"always_ask_before_write": True},
    }
    status, body = handle_json_route("/v1/session/turn", payload)
    assert status == 200
    assert any(e["type"] == "approval_required" for e in body["events"])


def test_turn_dry_run_skips_execution():
    payload = {
        "session_id": "sess-1",
        "user_message": "Make a note called paper ideas",
        "dry_run": True,
        "approvals": {"s1": True, "s2": True},
    }
    status, body = handle_json_route("/v1/session/turn", payload)
    assert status == 200
    assert any(e["type"] == "step_skipped_dry_run" for e in body["events"])


def test_turn_tool_executes_through_mcp_when_approved():
    payload = {
        "session_id": "sess-1",
        "user_message": "Make a note called paper ideas",
        "dry_run": False,
        "approvals": {"s1": True, "s2": True},
    }
    status, body = handle_json_route("/v1/session/turn", payload)
    assert status == 200
    assert any(e["message"] == "MCP tool server ready" for e in body["events"])
    assert any(
        e["type"] == "step_completed"
        and e["message"] == "Tool executed through MCP server"
        and e.get("data", {}).get("note_id") == "note-1"
        for e in body["events"]
    )


def test_history_endpoint_returns_turns():
    _, body = handle_json_route(
        "/v1/session/turn",
        {
            "session_id": "sess-history",
            "user_message": "weather update",
            "dry_run": False,
            "approvals": {},
        },
    )
    assert body["assistant_message"]
    status, history = handle_json_route("/v1/session/history", {"session_id": "sess-history", "limit": 5})
    assert status == 200
    assert len(history["turns"]) >= 1


def test_sse_payload_contains_done_event():
    events = stream_turn_events(
        {
            "session_id": "sess-stream",
            "user_message": "make a note called paper ideas",
            "dry_run": True,
            "approvals": {"s1": True, "s2": True},
        }
    )
    payload = sse_payload_from_events(events)
    assert "event: done" in payload
    assert "event: plan_created" in payload


def test_health_endpoint():
    status, body = handle_json_route("/healthz", None)
    assert status == 200
    assert body["status"] == "ok"


def test_stream_persists_turn_when_enabled():
    session_id = "sess-stream-persist"
    events = stream_turn_events({
        "session_id": session_id,
        "user_message": "weather near iit delhi",
        "dry_run": False,
        "approvals": {},
    }, persist=True)
    assert len(events) > 0
    status, history = handle_json_route("/v1/session/history", {"session_id": session_id, "limit": 5})
    assert status == 200
    assert len(history["turns"]) >= 1
