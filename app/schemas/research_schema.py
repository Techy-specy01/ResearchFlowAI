from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl, field_validator


class Source(BaseModel):
    url: str
    title: str
    snippet: str
    retrieved_at: str
    verified: bool = False


class Competitor(BaseModel):
    company_name: str
    product_name: Optional[str] = None
    website: Optional[str] = None
    pricing: Optional[str] = None
    pricing_model: Optional[str] = None
    key_features: list[str] = Field(default_factory=list)
    target_audience: Optional[str] = None
    strengths: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)
    last_verified: Optional[date] = None

    @field_validator("key_features", "strengths", "limitations", "source_urls", mode="before")
    @classmethod
    def _ensure_list(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [v]
        return v


class TaskPlan(BaseModel):
    subtasks: list[dict] = Field(default_factory=list)


class ProposedAction(BaseModel):
    action_id: str
    type: str  # email | slack | sheets
    destination: str
    content: str
    status: str = "pending"  # pending | approved | rejected | executed | failed


class WorkflowRun(BaseModel):
    run_id: str
    objective: str
    status: str = "pending"  # pending | running | waiting_approval | completed | failed
    created_at: str
    completed_at: Optional[str] = None
    error_summary: Optional[str] = None
