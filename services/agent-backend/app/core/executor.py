from __future__ import annotations

from app.core.policy import ConfirmationPolicy
from app.mcp.server import MCPToolCall, MCPToolServer
from app.models.contracts import ExecutionEvent, ExecutionEventType, PlanStep, StepType, TurnRequest


class Executor:
    def __init__(self, mcp_server: MCPToolServer, policy: ConfirmationPolicy) -> None:
        self.mcp_server = mcp_server
        self.policy = policy

    def execute(self, plan: list[PlanStep], request: TurnRequest) -> tuple[str, list[ExecutionEvent]]:
        events: list[ExecutionEvent] = []
        last_tool_result: dict = {}

        mcp_tools = [tool.name.value for tool in self.mcp_server.list_tools()]
        events.append(
            ExecutionEvent(
                type=ExecutionEventType.STEP_COMPLETED,
                step_id="mcp-capability-scan",
                message="MCP tool server ready",
                data={"tools": mcp_tools},
            )
        )

        for step in plan:
            events.append(ExecutionEvent(type=ExecutionEventType.STEP_STARTED, step_id=step.id, message=step.description))
            if step.type == StepType.TOOL and step.tool_name:
                if self.policy.requires_approval(step, request.preferences, self.mcp_server.registry):
                    approved = request.approvals.get(step.id, False)
                    if not approved:
                        events.append(
                            ExecutionEvent(
                                type=ExecutionEventType.APPROVAL_REQUIRED,
                                step_id=step.id,
                                message="Approval required",
                                data={"tool": step.tool_name.value},
                            )
                        )
                        continue
                if request.dry_run:
                    events.append(
                        ExecutionEvent(
                            type=ExecutionEventType.STEP_SKIPPED_DRY_RUN,
                            step_id=step.id,
                            message="Dry run: tool not executed",
                            data=step.tool_input,
                        )
                    )
                    continue
                try:
                    result = self.mcp_server.call_tool(
                        MCPToolCall(
                            name=step.tool_name,
                            payload=step.tool_input,
                            session_id=request.session_id,
                            step_id=step.id,
                        )
                    )
                    last_tool_result = result.output
                    events.append(
                        ExecutionEvent(
                            type=ExecutionEventType.STEP_COMPLETED,
                            step_id=step.id,
                            message="Tool executed through MCP server",
                            data=last_tool_result,
                        )
                    )
                except Exception as exc:
                    events.append(ExecutionEvent(type=ExecutionEventType.STEP_FAILED, step_id=step.id, message=str(exc)))
                    events.append(
                        ExecutionEvent(
                            type=ExecutionEventType.REPLAN_TRIGGERED,
                            step_id=step.id,
                            message="Executor will continue with remaining steps",
                        )
                    )
            else:
                events.append(
                    ExecutionEvent(
                        type=ExecutionEventType.STEP_COMPLETED,
                        step_id=step.id,
                        message="Reasoning/respond step completed",
                    )
                )

        assistant_message = "Done. I executed the plan with safety checks."
        if request.dry_run:
            assistant_message = "Dry run complete. No write actions were executed."
        elif last_tool_result:
            assistant_message = f"Completed. Last tool result: {last_tool_result}"
        return assistant_message, events
