from __future__ import annotations

from app.models.contracts import ExecutionEvent, ExecutionEventType, PlanStep
from app.providers.llm import LLMProvider


class Planner:
    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider

    def make_plan(self, user_message: str) -> tuple[list[PlanStep], ExecutionEvent]:
        plan = self.llm_provider.plan(user_message)
        event = ExecutionEvent(
            type=ExecutionEventType.PLAN_CREATED,
            message="Plan generated",
            data={"steps": [s.description for s in plan]},
        )
        return plan, event
