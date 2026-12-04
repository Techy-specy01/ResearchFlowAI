import streamlit as st
import requests
import pandas as pd
import os
import json
from datetime import datetime

API_BASE = os.getenv("API_BASE", "http://localhost:8000/api")

st.set_page_config(page_title="ResearchFlow AI", page_icon="🔍", layout="wide")
st.title("🔍 ResearchFlow AI")
st.caption("Multi-agent research and automated workflow pipeline")

if "run_id" not in st.session_state:
    st.session_state.run_id = None
if "status" not in st.session_state:
    st.session_state.status = None


def api_get(path, params=None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=10)
        return r.json() if r.status_code == 200 else None
    except Exception as e:
        st.error(f"API error: {e}")
        return None


def api_post(path, json=None):
    try:
        r = requests.post(f"{API_BASE}{path}", json=json, timeout=10)
        return r.json() if r.status_code == 200 else None
    except Exception as e:
        st.error(f"API error: {e}")
        return None


# ---------- New Task ----------
st.subheader("New Research Task")
objective = st.text_area(
    "Research objective",
    placeholder="e.g. Research the top five competitors of a SaaS company, compare their pricing, features and target audiences, identify market gaps, generate a CSV report and draft an outreach email.",
    height=100,
)
col1, col2 = st.columns([1, 4])
with col1:
    if st.button("Start Research", type="primary", disabled=not objective.strip()):
        resp = api_post("/research", {"objective": objective.strip()})
        if resp:
            st.session_state.run_id = resp["run_id"]
            st.session_state.status = resp["status"]
            st.success(f"Started run {resp['run_id'][:8]}")

st.divider()

# ---------- Monitoring ----------
if st.session_state.run_id:
    run_id = st.session_state.run_id
    st.subheader("Workflow Monitoring")
    status = api_get(f"/research/{run_id}/status")
    if status:
        st.metric("Status", status.get("status", "unknown"))
        st.write(f"Objective: {status.get('objective', '')}")
        st.write(f"Started: {status.get('created_at', '')}")
        if status.get("completed_at"):
            st.write(f"Completed: {status['completed_at']}")

    st.divider()

    # ---------- Results ----------
    st.subheader("Research Results")
    results = api_get(f"/research/{run_id}/results")
    if results:
        # Downloads
        st.write("### Generated Reports")
        for f in results.get("generated_files", []):
            fname = os.path.basename(f["path"])
            st.download_button(
                label=f"Download {f['format'].upper()} ({fname})",
                data=open(f["path"], "rb").read() if os.path.exists(f["path"]) else b"",
                file_name=fname,
            )

        # Proposed actions / approval
        st.write("### Automation Centre — Proposed Actions")
        for action in results.get("proposed_actions", []):
            with st.expander(f"{action['type'].upper()} → {action['destination']} ({action['status']})"):
                st.text_area("Content preview", action["content"], height=150, key=f"preview_{action['action_id']}")
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("Approve", key=f"approve_{action['action_id']}", disabled=action["status"] != "pending"):
                        api_post(f"/research/{run_id}/approve", {"action_id": action["action_id"], "approved": True})
                        st.rerun()
                with c2:
                    if st.button("Reject", key=f"reject_{action['action_id']}", disabled=action["status"] != "pending"):
                        api_post(f"/research/{run_id}/approve", {"action_id": action["action_id"], "approved": False})
                        st.rerun()

    st.divider()

    # ---------- History ----------
    st.subheader("Execution History")
    history = api_get("/history")
    if history:
        df = pd.DataFrame(history)
        st.dataframe(df, use_container_width=True, hide_index=True)

else:
    st.info("Submit a research objective to begin.")
