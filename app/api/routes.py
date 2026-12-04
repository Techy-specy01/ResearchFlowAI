import os
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.graph.workflow import workflow
from app.graph.state import WorkflowState
from app.database.db import init_db, AsyncSessionLocal, WorkflowRunORM, ProposedActionORM
from app.config import settings

router = APIRouter()


class ResearchRequest(BaseModel):
    objective: str


class ApproveRequest(BaseModel):
    action_id: str
    approved: bool


@router.on_event("startup")
async def _startup():
    await init_db()


@router.post("/research")
async def start_research(req: ResearchRequest, background: BackgroundTasks):
    run_id = str(uuid.uuid4())
    initial_state: WorkflowState = {
        "run_id": run_id,
        "objective": req.objective,
        "status": "pending",
        "retry_count": 0,
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    # Persist run record
    async with AsyncSessionLocal() as session:
        session.add(WorkflowRunORM(id=run_id, objective=req.objective, status="running"))
        await session.commit()

    background.add_task(_run_workflow, run_id, initial_state)
    return {"run_id": run_id, "status": "running"}


async def _run_workflow(run_id: str, state: WorkflowState):
    try:
        final = await workflow.ainvoke(state)
        status = final.get("status", "completed")
        error_summary = None
        if status == "failed":
            error_summary = "Workflow failed"
        async with AsyncSessionLocal() as session:
            run = await session.get(WorkflowRunORM, run_id)
            if run:
                run.status = status
                run.completed_at = datetime.now(timezone.utc)
                run.error_summary = error_summary
                # persist proposed actions
                for action in final.get("proposed_actions", []):
                    session.add(ProposedActionORM(
                        id=action.get("action_id"),
                        run_id=run_id,
                        action_type=action.get("type", ""),
                        destination=action.get("destination", ""),
                        content=action.get("content", ""),
                        status=action.get("status", "pending"),
                    ))
                await session.commit()
    except Exception as exc:  # pragma: no cover - runtime safety
        async with AsyncSessionLocal() as session:
            run = await session.get(WorkflowRunORM, run_id)
            if run:
                run.status = "failed"
                run.completed_at = datetime.now(timezone.utc)
                run.error_summary = str(exc)
                await session.commit()


@router.get("/research/{run_id}/status")
async def get_status(run_id: str):
    async with AsyncSessionLocal() as session:
        run = await session.get(WorkflowRunORM, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return {
        "run_id": run.id,
        "objective": run.objective,
        "status": run.status,
        "created_at": run.created_at.isoformat() if run.created_at else None,
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        "error_summary": run.error_summary,
    }


@router.post("/research/{run_id}/approve")
async def approve_action(run_id: str, req: ApproveRequest):
    async with AsyncSessionLocal() as session:
        action = await session.get(ProposedActionORM, req.action_id)
        if not action or action.run_id != run_id:
            raise HTTPException(status_code=404, detail="Action not found")
        action.status = "approved" if req.approved else "rejected"
        await session.commit()
    return {"action_id": req.action_id, "status": action.status}


@router.get("/research/{run_id}/results")
async def get_results(run_id: str):
    async with AsyncSessionLocal() as session:
        run = await session.get(WorkflowRunORM, run_id)
        actions = await session.execute(
            __import__("sqlalchemy").select(ProposedActionORM).where(ProposedActionORM.run_id == run_id)
        )
        actions = actions.scalars().all()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    from app.tools.report_generator import ReportGenerator
    gen = ReportGenerator()
    reports = gen.list_reports(run_id)

    return {
        "run_id": run.id,
        "objective": run.objective,
        "status": run.status,
        "analyst_results": [],  # populated by frontend via files
        "comparison": {},
        "proposed_actions": [
            {
                "action_id": a.id,
                "type": a.action_type,
                "destination": a.destination,
                "content": a.content,
                "status": a.status,
            }
            for a in actions
        ],
        "generated_files": reports,
        "error_summary": run.error_summary,
    }


@router.get("/research/{run_id}/download/{fname}")
async def download_file(run_id: str, fname: str):
    from app.tools.report_generator import ReportGenerator
    gen = ReportGenerator()
    path = os.path.join(gen.output_dir, fname)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, filename=fname)


@router.get("/history")
async def get_history():
    async with AsyncSessionLocal() as session:
        result = await session.execute(__import__("sqlalchemy").select(WorkflowRunORM).order_by(WorkflowRunORM.created_at.desc()))
        runs = result.scalars().all()
    return [
        {
            "run_id": r.id,
            "objective": r.objective,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "completed_at": r.completed_at.isoformat() if r.completed_at else None,
        }
        for r in runs
    ]
