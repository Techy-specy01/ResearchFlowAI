import os
from typing import Optional

from app.config import settings


class LLMProvider:
    """Configurable LLM provider with a deterministic mock for offline testing."""

    def __init__(self, provider: str | None = None, mock: bool = False):
        self.provider = provider or settings.llm_provider
        self.mock = mock or not self._has_api_key()

    def _has_api_key(self) -> bool:
        keys = {
            "openai": settings.openai_api_key,
            "anthropic": settings.anthropic_api_key,
            "gemini": settings.gemini_api_key,
        }
        return bool(keys.get(self.provider))

    async def complete(self, prompt: str, system: str | None = None) -> str:
        if self.mock:
            return self._mock_complete(prompt)
        try:
            if self.provider == "openai":
                return await self._openai_complete(prompt, system)
            if self.provider == "anthropic":
                return await self._anthropic_complete(prompt, system)
            if self.provider == "gemini":
                return await self._gemini_complete(prompt, system)
        except Exception as exc:  # pragma: no cover - network path
            return f"LLM error: {exc}"
        return self._mock_complete(prompt)

    def _mock_complete(self, prompt: str) -> str:
        lower = prompt.lower()
        if "plan" in lower or "subtask" in lower or "break" in lower:
            return (
                '{"subtasks": ['
                '{"id": "research_1", "description": "Identify top competitors and gather company info", "assigned_agent": "researcher"}, '
                '{"id": "research_2", "description": "Collect pricing, features, and target audience for each competitor", "assigned_agent": "researcher"}, '
                '{"id": "analysis_1", "description": "Compare competitors and identify market gaps", "assigned_agent": "analyst"}, '
                '{"id": "action_1", "description": "Draft outreach email summarizing findings", "assigned_agent": "action_agent"}'
                "]}"
            )
        if "competitor" in lower or "compare" in lower or "gap" in lower:
            return (
                "Based on the research findings, the competitors show varied pricing models and feature sets. "
                "Market gaps appear in the mid-tier pricing segment and in enterprise-grade feature coverage."
            )
        if "email" in lower or "outreach" in lower:
            return (
                "Subject: Competitor Research Insights\n\n"
                "Hi,\n\nI've completed research on the top competitors in your market. "
                "Attached is a summary of pricing, features, and target audiences, along with identified market gaps.\n\n"
                "Best regards,\nResearchFlow AI"
            )
        return "Research findings processed successfully."

    async def _openai_complete(self, prompt: str, system: str | None) -> str:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.openai_api_key)
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        resp = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,
        )
        return resp.choices[0].message.content or ""

    async def _anthropic_complete(self, prompt: str, system: str | None) -> str:
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        resp = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=1000,
            system=system or "",
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in resp.content if hasattr(block, "text"))

    async def _gemini_complete(self, prompt: str, system: str | None) -> str:
        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        resp = await model.generate_content_async(prompt)
        return resp.text or ""
