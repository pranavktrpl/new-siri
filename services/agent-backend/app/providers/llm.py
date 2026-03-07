from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.contracts import PlanStep, StepType, ToolName


class LLMProvider(ABC):
    @abstractmethod
    def plan(self, user_message: str) -> list[PlanStep]:
        raise NotImplementedError


class MockLLMProvider(LLMProvider):
    def plan(self, user_message: str) -> list[PlanStep]:
        text = user_message.lower()
        if "lunch" in text and "remind" in text:
            return [
                PlanStep(id="s1", type=StepType.TOOL, description="Find contact", tool_name=ToolName.CONTACTS, tool_input={"query": "Amit"}),
                PlanStep(id="s2", type=StepType.TOOL, description="Create event", tool_name=ToolName.CALENDAR, tool_input={"title": "Lunch with Amit", "time": "tomorrow 1pm"}),
                PlanStep(id="s3", type=StepType.TOOL, description="Create reminder", tool_name=ToolName.CALENDAR, tool_input={"title": "Lunch reminder", "offset_minutes": 30}),
                PlanStep(id="s4", type=StepType.RESPOND, description="Respond summary"),
            ]
        if "weather" in text or "traffic" in text:
            return [
                PlanStep(id="s1", type=StepType.TOOL, description="Get weather", tool_name=ToolName.WEATHER, tool_input={"place": "IIT Delhi", "time": "evening"}),
                PlanStep(id="s2", type=StepType.TOOL, description="Get route eta", tool_name=ToolName.LOCATION, tool_input={"from": "current_location", "to": "IIT Delhi"}),
                PlanStep(id="s3", type=StepType.RESPOND, description="Respond recommendation"),
            ]
        if "note" in text:
            return [
                PlanStep(id="s1", type=StepType.TOOL, description="Create note", tool_name=ToolName.NOTES, tool_input={"title": "paper ideas"}),
                PlanStep(id="s2", type=StepType.TOOL, description="Update note", tool_name=ToolName.NOTES, tool_input={"append": ["Bullet 1", "Bullet 2", "Bullet 3"]}),
                PlanStep(id="s3", type=StepType.RESPOND, description="Confirm note"),
            ]
        return [
            PlanStep(id="s1", type=StepType.TOOL, description="Web search", tool_name=ToolName.WEB_SEARCH, tool_input={"query": user_message}),
            PlanStep(id="s2", type=StepType.RESPOND, description="Respond with summary"),
        ]
