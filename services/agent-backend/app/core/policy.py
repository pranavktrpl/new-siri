from __future__ import annotations

from app.models.contracts import PlanStep, UserPreferences
from app.tools.registry import ToolRegistry


class ConfirmationPolicy:
    def requires_approval(self, step: PlanStep, prefs: UserPreferences, registry: ToolRegistry) -> bool:
        if not step.tool_name:
            return False
        return prefs.always_ask_before_write and registry.is_write_tool(step.tool_name)
