<img width="1325" height="651" alt="Screenshot 2026-12-04 at 7 28 47 PM" src="https://github.com/user-attachments/assets/e8ad2e87-b798-439d-b4f2-2b8321d72917" />
# ResearchFlow AI

Multi-Agent Research & Automated Workflow Pipeline

An intelligent multi-agent platform that converts natural-language business goals into structured, actionable workflows. Built for AI Engineer / AI Automation Engineer portfolio demonstration.

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Motivation](#motivation)
3. [Objectives](#objectives)
4. [System Architecture](#system-architecture)
5. [Agent Responsibilities](#agent-responsibilities)
6. [Workflow](#workflow)
7. [Technology Stack](#technology-stack)
8. [Installation](#installation)
9. [Environment Configuration](#environment-configuration)
10. [Running the Application](#running-the-application)
11. [Example Input & Output](#example-input--output)
12. [API Integrations](#api-integrations)
13. [Testing](#testing)
14. [Limitations](#limitations)
15. [Future Enhancements](#future-enhancements)

---

## Problem Statement

Business teams spend hours manually researching competitors, consolidating pricing and features, identifying market gaps, and drafting outreach. This process is fragmented across search, spreadsheets, email, and chat tools, with no single system to orchestrate the end-to-end flow or enforce human approval before external actions.

## Motivation

Demonstrate practical AI Engineering skills: LangGraph orchestration, shared typed state, human-in-the-loop automation, Pydantic validation, structured data extraction, and a functional full-stack interface — all without fabricating results or requiring paid integrations for the core workflow.


<img width="1440" height="900" alt="Screenshot 2026-12-04 at 7 28 37 PM" src="https://github.com/user-attachments/assets/b3706fb3-008a-4aa4-ae6c-0675eed91e01" />

## Objectives

- Accept a natural-language research objective.
- Decompose it into subtasks and route to specialised agents.
- Retrieve traceable web research (Tavily / mock).
- Clean, validate, and structure findings into JSON/CSV.
- Generate downloadable reports.
- Draft external actions (email, Slack, Sheets) requiring explicit user approval.
- Persist execution history to SQLite.
- Handle errors and bounded retries.

## System Architecture

Layered, event-driven design with LangGraph as the workflow engine and Streamlit as the frontend.

```mermaid
graph TD
    U[User / Streamlit] -->|Submit goal| F[FastAPI Backend]
    F -->|Create run| DB[(SQLite)]
    F --> LG[LangGraph Workflow]
    LG --> ORC[Orchestrator Agent]
    ORC -->|Task plan| RES[Researcher Agent]
    RES -->|Search results| VAL[Source Validation]
    VAL -->|Gaps?| RES
    VAL -->|Valid| ANA[Analyst Agent]
    ANA -->|Structured data| VAL2[Data Validation]
    VAL2 -->|Incomplete| RES
    VAL2 -->|Valid| RPT[Report Generator]
    RPT -->|JSON/CSV/XLSX| ACT[Action Agent]
    ACT -->|Proposed actions| UI[Streamlit: Approve / Reject]
    UI -->|Approved| EXEC[Execute Action]
    EXEC -->|Draft only| U
    DB -->|Execution history| UI
```



<img width="1330" height="273" alt="Screenshot 2026-12-04 at 7 29 40 PM" src="https://github.com/user-attachments/assets/d6dc51e2-8a94-401c-a975-4da412e3c019" />








<img width="1318" height="775" alt="Screenshot 2026-12-04 at 7 30 06 PM" src="https://github.com/user-attachments/assets/70077dfa-5488-4df1-8fb2-e122ff7a8943" />


### Data flow

```
USER INPUT
  ↓
ORCHESTRATOR (goal → task plan)
  ↓
RESEARCHER (Tavily search → Source records)
  ↓
SOURCE VALIDATION (gap check → retry researcher if insufficient)
  ↓
ANALYST (dedupe → validate → Competitor records)
  ↓
DATA VALIDATION (incomplete → retry researcher)
  ↓
REPORT GENERATION (JSON + CSV + Excel)
  ↓
ACTION AGENT (draft email / Slack / Sheets)
  ↓
HUMAN APPROVAL (Streamlit Approve / Reject)
  ↓
EXECUTE APPROVED ACTION (draft-only in MVP)
  ↓
SAVE RESULTS + EXECUTION HISTORY (SQLite)
```

## Agent Responsibilities

| Agent | Responsibility |
|-------|----------------|
| Orchestrator | Classify goal, decompose into subtasks, route agents, monitor state, bounded retries, combine results |
| Researcher | Tavily web search, collect Source records (URL, title, snippet, timestamp), identify gaps, no prompt-injection from page content |
| Analyst | Dedupe by URL, validate required fields, missing values → `null` (never inferred), cross-source comparison, structured JSON/CSV |
| Action Agent | Draft email, Slack message, Sheets update payloads; never sends/posts/writes without explicit user approval |

## Technology Stack

- **Language:** Python 3.11
- **Orchestration:** LangGraph (shared TypedDict state, conditional routing)
- **LLM:** OpenAI (pluggable provider via `app/llm.py`); mock fallback for offline dev
- **Search:** Tavily Search API (mock fallback when no API key)
- **Backend:** FastAPI + Pydantic
- **Frontend:** Streamlit
- **Data:** Pandas, JSON, CSV, Excel (`openpyxl`)
- **Database:** SQLite via SQLAlchemy async (PostgreSQL-compatible via dialect swap)
- **Integrations:** Gmail / Slack / Google Sheets (draft-only; execute after approval)
- **Env:** python-dotenv
- **Testing:** Pytest, `responses`/`httpx` mocks
- **Container:** Docker

## Installation

```bash
# Clone the repository
git clone https://github.com/Techy-specy01/ResearchFlowAI.git
cd ResearchFlowAI

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env and add your API keys (optional for MVP; mock mode works without them)
```

## Environment Configuration

Copy `.env.example` to `.env`. Required keys for live (non-mock) mode:

| Variable | Purpose |
|----------|---------|
| `LLM_PROVIDER` | `openai` \| `anthropic` \| `gemini` |
| `OPENAI_API_KEY` | OpenAI API key |
| `TAVILY_API_KEY` | Tavily search API key |
| `DATABASE_URL` | SQLite default; swap to PostgreSQL dialect if desired |
| `SLACK_BOT_TOKEN` | Slack bot token (integration phase) |
| `GMAIL_CREDENTIALS_PATH` | Gmail OAuth credentials file |

Leave keys blank to run in **mock mode** — the orchestrator and search tool return deterministic sample data so the full workflow executes without paid API access.

## Running the Application

### Option 1: Combined launcher (FastAPI + Streamlit)

```bash
python run.py
```

This starts:
- FastAPI backend on `http://localhost:8000`
- Streamlit dashboard on `http://localhost:8501`

### Option 2: Separate terminals

```bash
# Terminal 1
uvicorn app.main:app --port 8000

# Terminal 2
streamlit run app/frontend/dashboard.py
```

### Docker

```bash
docker build -t researchflow-ai .
docker run -p 8000:8000 -p 8501:8501 --env-file .env researchflow-ai
```

### Testing

```bash
pytest
```

Tests use mocked LLM and search responses — no paid API keys required.

## Example Input & Output

### Input

> "Research the top five competitors of a SaaS company, compare their pricing, features and target audiences, identify market gaps, generate a CSV report and draft an outreach email."

### Output

- **JSON report** — `generated_reports/<run_id>_report.json` with analyst results, comparison, and sources.
- **CSV** — `generated_reports/<run_id>_competitors.csv` with columns: company_name, product_name, website, pricing, pricing_model, key_features, target_audience, strengths, limitations, source_urls, last_verified.
- **Excel** — `generated_reports/<run_id>_competitors.xlsx` (when `openpyxl` available).
- **Proposed actions** — email draft, Slack message preview, Sheets update preview shown in the Automation Centre for Approve / Reject.

## API Integrations

| Integration | MVP Status | Notes |
|-------------|-----------|-------|
| Tavily Search | Live or mock | Web research; mock when key absent |
| OpenAI / Anthropic / Gemini | Pluggable | LLM provider via `app/llm.py` |
| Gmail API | Draft only | Send requires user approval |
| Slack API | Draft only | Post requires user approval |
| Google Sheets API | Draft only | Write requires user approval |

No external action is ever executed automatically. The Action Agent only drafts; the user must click **Approve** in the Streamlit Automation Centre.

## Testing

```bash
pytest -v
```

Test coverage:
- Orchestrator task planning
- Researcher source collection & URL deduplication
- Analyst missing-field validation
- Duplicate data detection
- CSV / JSON generation
- Approval gate (unapproved actions not executed)

All tests run offline using mocked responses.

## Limitations

- Mock mode returns sample data, not live web results (suitable for demos and interviews).
- External sends (email/Slack/Sheets) are disabled in MVP; only drafts are produced.
- SQLite is single-writer; for production concurrency, switch `DATABASE_URL` to PostgreSQL.
- No authentication; intended for local portfolio/demo use.

## Future Enhancements

- Real Gmail / Slack / Sheets send behind OAuth.
- PostgreSQL + Alembic migrations.
- LangGraph checkpoints for true resume of interrupted workflows.
- PDF report export.
- User authentication and role-based access.
- Scheduled / recurring research jobs.
