from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from app.models.contracts import ToolName


ToolHandler = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass
class ToolDef:
    name: ToolName
    is_write: bool
    handler: ToolHandler


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[ToolName, ToolDef] = {}

    def register(self, tool: ToolDef) -> None:
        self._tools[tool.name] = tool

    def run(self, name: ToolName, payload: dict[str, Any]) -> dict[str, Any]:
        return self._tools[name].handler(payload)

    def is_write_tool(self, name: ToolName) -> bool:
        return self._tools[name].is_write


def _calendar(payload: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "provider": "mock_calendar", "input": payload}


def _contacts(payload: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "matches": [{"name": "Amit", "phone": "+91-000-000"}], "input": payload}


def _weather(payload: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "forecast": "Light rain, 28C", "input": payload}


def _notes(payload: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "note_id": "note-1", "input": payload}


def _location(payload: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "eta_minutes": 34, "traffic": "moderate", "input": payload}


def _web_search(payload: dict[str, Any]) -> dict[str, Any]:
    return {"ok": True, "results": ["Result A", "Result B"], "input": payload}


def build_registry() -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(ToolDef(ToolName.CALENDAR, True, _calendar))
    reg.register(ToolDef(ToolName.CONTACTS, False, _contacts))
    reg.register(ToolDef(ToolName.WEATHER, False, _weather))
    reg.register(ToolDef(ToolName.NOTES, True, _notes))
    reg.register(ToolDef(ToolName.LOCATION, False, _location))
    reg.register(ToolDef(ToolName.WEB_SEARCH, False, _web_search))
    return reg
