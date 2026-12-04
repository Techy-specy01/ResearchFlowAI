from typing import Any


class SheetsTool:
    """Prepares Google Sheets update payloads. Writing requires explicit user approval."""

    def draft_update(self, spreadsheet_id: str, range_name: str, values: list[list[Any]], run_id: str) -> dict[str, Any]:
        return {
            "action_id": f"sheets_{run_id}",
            "type": "sheets",
            "destination": f"{spreadsheet_id}!{range_name}",
            "content": str(values),
            "spreadsheet_id": spreadsheet_id,
            "range_name": range_name,
            "values": values,
            "status": "pending",
        }

    async def write(self, draft: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError("Sheets write not wired in MVP. Use draft only.")
