from datetime import datetime, timezone

from app.tools.web_search import WebSearchTool


class ResearcherAgent:
    def __init__(self, search_tool: WebSearchTool | None = None):
        self.search_tool = search_tool or WebSearchTool()

    async def research(self, subtasks: list[dict]) -> list[dict]:
        findings = []
        for subtask in subtasks:
            if subtask.get("assigned_agent") != "researcher":
                continue
            query = subtask.get("description", "")
            results = await self.search_tool.search(query, max_results=5)
            for item in results:
                findings.append(
                    {
                        "subtask_id": subtask.get("id"),
                        "url": item.get("url", ""),
                        "title": item.get("title", ""),
                        "snippet": item.get("snippet", ""),
                        "score": item.get("score", 0.0),
                        "retrieved_at": datetime.now(timezone.utc).isoformat(),
                        "verified": False,
                    }
                )
        return findings

    def identify_gaps(self, findings: list[dict], required_fields: list[str]) -> list[str]:
        """Return field names that have no supporting evidence."""
        missing = []
        for field in required_fields:
            if not any(field.lower() in (f.get("snippet", "") + f.get("title", "")).lower() for f in findings):
                missing.append(field)
        return missing
