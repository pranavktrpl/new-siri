from __future__ import annotations

from app.core.policy import ConfirmationPolicy
from app.models.contracts import ExecutionEvent, ExecutionEventType, PlanStep, StepType, TurnRequest
from app.tools.registry import ToolRegistry


class Executor:
    def __init__(self, registry: ToolRegistry, policy: ConfirmationPolicy) -> None:
        self.registry = registry
        self.policy = policy

    def execute(self, plan: list[PlanStep], request: TurnRequest) -> tuple[str, list[ExecutionEvent]]:
        events: list[ExecutionEvent] = []
        last_tool_result: dict = {}
        for step in plan:
            events.append(ExecutionEvent(type=ExecutionEventType.STEP_STARTED, step_id=step.id, message=step.description))
            if step.type == StepType.TOOL and step.tool_name:
                if self.policy.requires_approval(step, request.preferences, self.registry):
                    approved = request.approvals.get(step.id, False)
                    if not approved:
                        events.append(ExecutionEvent(type=ExecutionEventType.APPROVAL_REQUIRED, step_id=step.id, message="Approval required", data={"tool": step.tool_name.value}))
                        continue
                if request.dry_run:
                    events.append(ExecutionEvent(type=ExecutionEventType.STEP_SKIPPED_DRY_RUN, step_id=step.id, message="Dry run: tool not executed", data=step.tool_input))
                    continue
                try:
                    last_tool_result = self.registry.run(step.tool_name, step.tool_input)
                    events.append(ExecutionEvent(type=ExecutionEventType.STEP_COMPLETED, step_id=step.id, message="Tool executed", data=last_tool_result))
                except Exception as exc:
                    events.append(ExecutionEvent(type=ExecutionEventType.STEP_FAILED, step_id=step.id, message=str(exc)))
                    events.append(ExecutionEvent(type=ExecutionEventType.REPLAN_TRIGGERED, step_id=step.id, message="Executor will continue with remaining steps"))
            else:
                events.append(ExecutionEvent(type=ExecutionEventType.STEP_COMPLETED, step_id=step.id, message="Reasoning/respond step completed"))

        assistant_message = "Done. I executed the plan with safety checks."
        if request.dry_run:
            assistant_message = "Dry run complete. No write actions were executed."
        elif last_tool_result:
            assistant_message = f"Completed. Last tool result: {last_tool_result}"
        return assistant_message, events
