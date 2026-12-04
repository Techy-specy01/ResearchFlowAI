from datetime import datetime, timezone

from app.graph.state import WorkflowState


async def orchestrator_node(state: WorkflowState) -> WorkflowState:
    from app.agents.orchestrator import OrchestratorAgent

    agent = OrchestratorAgent()
    plan = await agent.plan(state["objective"])
    return {
        "plan": plan.get("subtasks", []),
        "current_agent": "orchestrator",
        "status": "planned",
        "started_at": state.get("started_at") or datetime.now(timezone.utc).isoformat(),
    }


async def researcher_node(state: WorkflowState) -> WorkflowState:
    from app.agents.researcher import ResearcherAgent

    agent = ResearcherAgent()
    findings = await agent.research(state.get("plan", []))
    return {
        "research_findings": findings,
        "current_agent": "researcher",
        "status": "researching",
    }


async def validate_sources_node(state: WorkflowState) -> WorkflowState:
    from app.agents.researcher import ResearcherAgent

    agent = ResearcherAgent()
    required = ["company_name", "pricing", "features", "audience"]
    gaps = agent.identify_gaps(state.get("research_findings", []), required)
    retry = state.get("retry_count", 0)
    update: WorkflowState = {
        "validation_errors": gaps,
        "current_agent": "validator",
    }
    if gaps and retry < 3:
        update["status"] = "insufficient_research"
        update["retry_count"] = retry + 1
    else:
        update["status"] = "sources_valid"
    return update


async def analyst_node(state: WorkflowState) -> WorkflowState:
    from app.agents.analyst import AnalystAgent

    agent = AnalystAgent()
    cleaned = agent.clean(state.get("research_findings", []))
    structured = agent.structure(cleaned)
    errors = agent.validate(structured)
    comparison = agent.compare(structured)
    return {
        "analyst_results": structured,
        "validation_errors": errors,
        "comparison": comparison,
        "current_agent": "analyst",
        "status": "analyzed",
    }


async def validate_data_node(state: WorkflowState) -> WorkflowState:
    errors = state.get("validation_errors", [])
    retry = state.get("retry_count", 0)
    update: WorkflowState = {"current_agent": "validator"}
    if errors and retry < 3:
        update["status"] = "data_incomplete"
        update["retry_count"] = retry + 1
    else:
        update["status"] = "data_valid"
    return update


async def report_node(state: WorkflowState) -> WorkflowState:
    from app.tools.report_generator import ReportGenerator

    run_id = state["run_id"]
    gen = ReportGenerator()
    json_path = gen.generate_json(run_id, {
        "objective": state.get("objective"),
        "analyst_results": state.get("analyst_results", []),
        "comparison": state.get("comparison", {}),
        "research_findings": state.get("research_findings", []),
    })
    csv_path = gen.generate_csv(run_id, state.get("analyst_results", []))
    xlsx_path = gen.generate_excel(run_id, state.get("analyst_results", []))
    files = [{"path": json_path, "format": "json"}, {"path": csv_path, "format": "csv"}]
    if xlsx_path:
        files.append({"path": xlsx_path, "format": "xlsx"})
    summary = state.get("comparison", {}).get("market_gaps", "Research complete.")
    return {
        "generated_files": files,
        "summary": summary,
        "status": "reported",
    }


async def action_node(state: WorkflowState) -> WorkflowState:
    from app.agents.action_agent import ActionAgent

    agent = ActionAgent()
    context = {
        "analyst_results": state.get("analyst_results", []),
        "summary": state.get("summary", ""),
    }
    actions = agent.propose_actions(state["run_id"], context)
    return {
        "proposed_actions": actions,
        "approval_status": {a["action_id"]: "pending" for a in actions},
        "current_agent": "action_agent",
        "status": "waiting_approval",
    }


async def execute_action_node(state: WorkflowState) -> WorkflowState:
    approved = [
        a for a in state.get("proposed_actions", [])
        if state.get("approval_status", {}).get(a["action_id"]) == "approved"
    ]
    results = [
        {"action_id": a["action_id"], "executed": False, "note": "Draft only; external send disabled in MVP"}
        for a in approved
    ]
    return {
        "execution_results": results,
        "status": "completed",
    }


async def error_node(state: WorkflowState) -> WorkflowState:
    return {"status": "failed", "current_agent": "error_handler"}
