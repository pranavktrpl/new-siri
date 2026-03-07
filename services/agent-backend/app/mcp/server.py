from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.models.contracts import ToolName
from app.tools.registry import ToolRegistry


@dataclass
class MCPToolDescriptor:
    name: ToolName
    is_write: bool
    description: str


@dataclass
class MCPToolCall:
    name: ToolName
    payload: dict[str, Any]
    session_id: str
    step_id: str


@dataclass
class MCPToolResult:
    ok: bool
    output: dict[str, Any]


class MCPToolServer:
    """Simple in-process MCP server between orchestration and tool handlers."""

    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def list_tools(self) -> list[MCPToolDescriptor]:
        tools: list[MCPToolDescriptor] = []
        for tool_name in ToolName:
            tools.append(
                MCPToolDescriptor(
                    name=tool_name,
                    is_write=self.registry.is_write_tool(tool_name),
                    description=f"{tool_name.value} tool via MCP bridge",
                )
            )
        return tools

    def call_tool(self, call: MCPToolCall) -> MCPToolResult:
        output = self.registry.run(call.name, call.payload)
        return MCPToolResult(ok=bool(output.get("ok", True)), output=output)
