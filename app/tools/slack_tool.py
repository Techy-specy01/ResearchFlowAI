from typing import Any


class SlackTool:
    """Drafts Slack messages. Posting requires explicit user approval."""

    def draft_message(self, channel: str, text: str, run_id: str) -> dict[str, Any]:
        return {
            "action_id": f"slack_{run_id}",
            "type": "slack",
            "destination": channel,
            "content": text,
            "status": "pending",
        }

    async def post(self, draft: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("Slack post not wired in MVP. Use draft only.")
