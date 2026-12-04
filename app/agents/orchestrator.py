import json
import re
from datetime import datetime, timezone

from app.llm import LLMProvider


class OrchestratorAgent:
    def __init__(self, llm: LLMProvider | None = None):
        self.llm = llm or LLMProvider()

    async def plan(self, objective: str) -> dict:
        """Break the objective into subtasks and return a task plan."""
        system = (
            "You are an orchestrator agent. Break the user's research objective into subtasks. "
            "Return ONLY a JSON object with a 'subtasks' array. Each subtask has: id, description, assigned_agent. "
            "Valid assigned_agent values: researcher, analyst, action_agent. "
            "Do not include any text outside the JSON."
        )
        prompt = f"Create a task plan with subtasks for this objective: {objective}"
        raw = await self.llm.complete(prompt, system=system)
        plan = self._parse_plan(raw)
        return {
            "objective": objective,
            "subtasks": plan.get("subtasks", []),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

    def _parse_plan(self, raw: str) -> dict:
        try:
            cleaned = re.sub(r"^```json\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
            return json.loads(cleaned)
        except Exception:
            return {"subtasks": []}

    def route(self, subtask: dict) -> str:
        """Return the agent name responsible for a subtask."""
        return subtask.get("assigned_agent", "researcher")

    def combine(self, state: dict) -> dict:
        """Combine all results into a final output object."""
        return {
            "objective": state.get("objective"),
            "task_type": state.get("task_type"),
            "research_findings": state.get("research_findings", []),
            "analyst_results": state.get("analyst_results", []),
            "generated_files": state.get("generated_files", []),
            "proposed_actions": state.get("proposed_actions", []),
            "errors": state.get("errors", []),
            "status": state.get("status"),
        }
