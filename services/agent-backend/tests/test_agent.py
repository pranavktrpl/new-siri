from app.api.routes import handle_json_route


def test_session_start():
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
