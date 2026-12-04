import os
from typing import Any

from app.config import settings


class WebSearchTool:
    """Tavily-backed web search with a mock fallback for offline testing."""

    def __init__(self, api_key: str | None = None, mock: bool = False):
        self.api_key = api_key or settings.tavily_api_key
        self.mock = mock or not bool(self.api_key)

    async def search(self, query: str, max_results: int = 5) -> list[dict[str, Any]]:
        if self.mock:
            return self._mock_results(query, max_results)
        try:
            from tavily import TavilyClient

            client = TavilyClient(api_key=self.api_key)
            response = client.search(query=query, max_results=max_results)
            results = []
            for item in response.get("results", []):
                results.append(
                    {
                        "url": item.get("url", ""),
                        "title": item.get("title", ""),
                        "snippet": item.get("content", ""),
                        "score": item.get("score", 0.0),
                    }
                )
            return results
        except Exception as exc:  # pragma: no cover - network path
            return [{"url": "", "title": "Search error", "snippet": str(exc), "score": 0.0}]

    def _mock_results(self, query: str, max_results: int) -> list[dict[str, Any]]:
        """Deterministic mock results for offline development and tests."""
        return [
            {
                "url": f"https://example.com/competitor-{i}",
                "title": f"Competitor {i} - Pricing & Features",
                "snippet": f"Mock research result for '{query}' covering pricing, features, and target audience for competitor {i}.",
                "score": 0.9 - (i * 0.1),
            }
            for i in range(1, max_results + 1)
        ]
