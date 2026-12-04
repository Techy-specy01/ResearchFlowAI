import pytest
from app.agents.researcher import ResearcherAgent
from app.tools.web_search import WebSearchTool


class FakeSearch(WebSearchTool):
    async def search(self, query, max_results=5):
        return [
            {"url": "https://example.com/a", "title": "Competitor A", "snippet": "Pricing $50/mo features X Y audience startups", "score": 0.9},
            {"url": "https://example.com/a", "title": "Competitor A dup", "snippet": "Pricing $50/mo features X Y audience startups", "score": 0.8},
        ]


@pytest.mark.asyncio
async def test_researcher_collects_sources():
    agent = ResearcherAgent(search_tool=FakeSearch(mock=False))
    findings = await agent.research([{"id": "r1", "description": "find competitors", "assigned_agent": "researcher"}])
    assert len(findings) == 2
    assert findings[0]["url"] == "https://example.com/a"
    assert "retrieved_at" in findings[0]


def test_source_url_collection_dedupes():
    from app.agents.analyst import AnalystAgent
    analyst = AnalystAgent()
    findings = [
        {"url": "https://example.com/a", "title": "A", "snippet": "x", "score": 0.5},
        {"url": "https://example.com/a", "title": "A dup", "snippet": "x", "score": 0.9},
        {"url": "https://example.com/b", "title": "B", "snippet": "y", "score": 0.7},
    ]
    cleaned = analyst.clean(findings)
    urls = [f["url"] for f in cleaned]
    assert len(urls) == 2
    assert urls.count("https://example.com/a") == 1
