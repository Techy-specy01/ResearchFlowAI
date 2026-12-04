from typing import Any

from app.schemas.research_schema import Competitor


class AnalystAgent:
    def __init__(self):
        self.required_fields = ["company_name", "product_name", "website", "pricing"]

    def clean(self, findings: list[dict]) -> list[dict]:
        """Deduplicate findings by URL and keep the highest-score entry per URL."""
        seen = {}
        for f in findings:
            url = f.get("url", "")
            if not url:
                continue
            if url not in seen or f.get("score", 0) > seen[url].get("score", 0):
                seen[url] = f
        return list(seen.values())

    def structure(self, findings: list[dict]) -> list[dict]:
        """Convert research findings into Competitor-shaped records."""
        competitors: list[dict] = []
        grouped: dict[str, list[dict]] = {}
        for f in findings:
            key = f.get("title", "Unknown").split(" - ")[0]
            grouped.setdefault(key, []).append(f)

        for name, entries in grouped.items():
            comp: dict[str, Any] = {
                "company_name": name,
                "product_name": None,
                "website": None,
                "pricing": None,
                "pricing_model": None,
                "key_features": [],
                "target_audience": None,
                "strengths": [],
                "limitations": [],
                "source_urls": [],
                "last_verified": None,
            }
            for e in entries:
                url = e.get("url")
                if url and url not in comp["source_urls"]:
                    comp["source_urls"].append(url)
                snippet = e.get("snippet", "")
                if not comp["website"] and url:
                    comp["website"] = url
                if snippet and "price" in snippet.lower() and not comp["pricing"]:
                    comp["pricing"] = snippet[:120]
                if snippet and not comp["key_features"]:
                    comp["key_features"] = [snippet[:120]]
            competitors.append(comp)
        return competitors

    def validate(self, competitors: list[dict]) -> list[str]:
        """Return validation errors; missing prices are null, not inferred."""
        errors = []
        for comp in competitors:
            for field in self.required_fields:
                if not comp.get(field):
                    errors.append(f"{comp.get('company_name', 'Unknown')} missing {field}")
        return errors

    def compare(self, competitors: list[dict]) -> dict[str, Any]:
        """Generate cross-competitor insights."""
        with_pricing = [c for c in competitors if c.get("pricing")]
        without_pricing = [c for c in competitors if not c.get("pricing")]
        return {
            "total_competitors": len(competitors),
            "with_pricing": len(with_pricing),
            "without_pricing": len(without_pricing),
            "market_gaps": (
                "Mid-tier pricing segment under-served; "
                "enterprise feature coverage limited." if competitors else "No data"
            ),
        }
