from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any


class ToolName(str, Enum):
    CALENDAR = "calendar"
    CONTACTS = "contacts"
    WEATHER = "weather"
    NOTES = "notes"
    LOCATION = "location"
    WEB_SEARCH = "web_search"


class StepType(str, Enum):
    THINK = "think"
    TOOL = "tool"
    RESPOND = "respond"


@dataclass
class PlanStep:
    id: str
    type: StepType
    description: str
    tool_name: ToolName | None = None
    tool_input: dict[str, Any] = field(default_factory=dict)


class ExecutionEventType(str, Enum):
    PLAN_CREATED = "plan_created"
    STEP_STARTED = "step_started"
    STEP_COMPLETED = "step_completed"
    APPROVAL_REQUIRED = "approval_required"
    STEP_SKIPPED_DRY_RUN = "step_skipped_dry_run"
    STEP_FAILED = "step_failed"
    REPLAN_TRIGGERED = "replan_triggered"


@dataclass
class ExecutionEvent:
    type: ExecutionEventType
    message: str
    step_id: str | None = None
    data: dict[str, Any] = field(default_factory=dict)


@dataclass
class UserPreferences:
    assistant_name: str = "Orion"
    always_ask_before_write: bool = True
    dry_run_default: bool = False


@dataclass
class TurnRequest:
    session_id: str
    user_message: str
    preferences: UserPreferences = field(default_factory=UserPreferences)
    dry_run: bool = False
    approvals: dict[str, bool] = field(default_factory=dict)


@dataclass
class TurnResponse:
    session_id: str
    assistant_message: str
    plan: list[PlanStep]
    events: list[ExecutionEvent]

    def to_dict(self) -> dict[str, Any]:
        def conv(o: Any) -> Any:
            if isinstance(o, Enum):
                return o.value
            if hasattr(o, "__dataclass_fields__"):
                return {k: conv(v) for k, v in asdict(o).items()}
            if isinstance(o, list):
                return [conv(v) for v in o]
            if isinstance(o, dict):
                return {k: conv(v) for k, v in o.items()}
            return o

        return conv(self)
