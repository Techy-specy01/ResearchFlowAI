from typing import Any


class EmailTool:
    """Drafts emails. Sending requires explicit user approval (see action_agent)."""

    def draft_outreach(
        self,
        recipient: str,
        subject: str,
        body: str,
        run_id: str,
    ) -> dict[str, Any]:
        return {
            "action_id": f"email_{run_id}",
            "type": "email",
            "destination": recipient,
            "subject": subject,
            "content": body,
            "status": "pending",
        }

    async def send(self, draft: dict[str, Any]) -> dict[str, Any]:
        """Real send path — only called after user approval."""
        raise NotImplementedError("Gmail send not wired in MVP. Use draft only.")
