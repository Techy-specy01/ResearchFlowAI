from typing import Optional

from typing_extensions import TypedDict

from app.schemas.research_schema import Source, Competitor, ProposedAction


class WorkflowState(TypedDict, total=False):
    run_id: str
    objective: str
    task_type: str
    plan: list[dict]
    current_agent: str
    subtask_results: list[dict]
    research_findings: list[Source]
    analyst_results: list[Competitor]
    validation_errors: list[str]
    generated_files: list[dict]
    proposed_actions: list[ProposedAction]
    approval_status: dict[str, str]
    errors: list[dict]
    retry_count: int
    status: str
    started_at: str
    completed_at: Optional[str]
