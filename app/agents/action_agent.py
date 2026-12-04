from typing import Any

from app.tools.email_tool import EmailTool
from app.tools.slack_tool import SlackTool
from app.tools.sheets_tool import SheetsTool


class ActionAgent:
    def __init__(self, email_tool: EmailTool | None = None, slack_tool: SlackTool | None = None, sheets_tool: SheetsTool | None = None):
        self.email_tool = email_tool or EmailTool()
        self.slack_tool = slack_tool or SlackTool()
        self.sheets_tool = sheets_tool or SheetsTool()

    def draft_email(self, run_id: str, recipient: str, summary: str, competitors: list[dict]) -> dict[str, Any]:
        subject = f"ResearchFlow AI - Competitor Research Summary ({run_id[:8]})"
        body = f"{summary}\n\nCompetitors analyzed: {len(competitors)}\n"
        for c in competitors:
            body += f"- {c.get('company_name', 'Unknown')}: {c.get('pricing', 'Pricing not available')}\n"
        body += "\nSee attached CSV/JSON report for full details.\n\nBest regards,\nResearchFlow AI"
        return self.email_tool.draft_outreach(recipient, subject, body, run_id)

    def draft_slack(self, run_id: str, channel: str, summary: str) -> dict[str, Any]:
        text = f"*ResearchFlow AI Report* ({run_id[:8]})\n{summary}"
        return self.slack_tool.draft_message(channel, text, run_id)

    def draft_sheets(self, run_id: str, spreadsheet_id: str, range_name: str, competitors: list[dict]) -> dict[str, Any]:
        values = [[c.get("company_name", ""), c.get("pricing", ""), c.get("website", "")] for c in competitors]
        return self.sheets_tool.draft_update(spreadsheet_id, range_name, values, run_id)

    def propose_actions(self, run_id: str, context: dict) -> list[dict]:
        """Build the full set of proposed actions pending user approval."""
        competitors = context.get("analyst_results", [])
        summary = context.get("summary", "Competitor research completed.")
        actions = []
        actions.append(self.draft_email(run_id, "founder@example.com", summary, competitors))
        actions.append(self.draft_slack(run_id, "#research", summary))
        actions.append(self.draft_sheets(run_id, "spreadsheet_id_placeholder", "A1:C10", competitors))
        return actions

    def requires_approval(self, action: dict) -> bool:
        return action.get("status") == "pending"
