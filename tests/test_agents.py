import pytest
from app.agents.orchestrator import OrchestratorAgent
from app.llm import LLMProvider


class FakeLLM(LLMProvider):
    async def complete(self, prompt, system=None):
        combined = (system or "") + " " + prompt
        lower = combined.lower()
        if "subtask" in lower or "plan" in lower:
            return '{"subtasks": [{"id": "r1", "description": "find competitors", "assigned_agent": "researcher"}]}'
        return "ok"


@pytest.mark.asyncio
async def test_orchestrator_planning():
    agent = OrchestratorAgent(llm=FakeLLM(mock=True))
    plan = await agent.plan("Research top competitors")
    assert "subtasks" in plan
    assert len(plan["subtasks"]) >= 1
    assert plan["subtasks"][0]["assigned_agent"] == "researcher"
