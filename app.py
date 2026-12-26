import sqlite3
from pathlib import Path

import streamlit as st

from common.gemini import GeminiClient
from common.llm import ModelError
from task1.agent import MaintenanceAgent
from task1.database import ComplaintRepository


# Page configuration
st.set_page_config(
    page_title="OpsFlo - Intelligent Maintenance Agent",
    page_icon="⚙️",
    layout="wide"
)

# Connect to the existing SQLite database
db_path = Path(__file__).resolve().parent / "data" / "complaints.db"
repo = ComplaintRepository(db_path)

# Page heading
st.title("⚙️ Intelligent Maintenance Agent")
st.caption("AI-powered equipment complaint classification")

# Complaint input form
st.subheader("Report an Equipment Issue")

with st.form("maintenance_form"):

    complaint = st.text_area(
        "Describe the maintenance complaint",
        placeholder="Example: The motor is producing unusual noise...",
        height=120
    )

    submitted = st.form_submit_button(
        "Analyze Complaint",
        type="primary"
    )

# Analyze complaint using Gemini
if submitted:

    st.session_state.pop("analysis_result", None)

    if not complaint.strip():
        st.warning("Please enter a maintenance complaint.")

    else:
        try:
            with st.spinner("Analyzing complaint with Gemini..."):

                model = GeminiClient()
                agent = MaintenanceAgent(model, repo)
                result = agent.process(complaint)

            st.session_state["analysis_result"] = result

        except (ModelError, ValueError, sqlite3.Error, OSError) as exc:
            st.error(f"Unable to analyze complaint: {exc}")

# Display AI analysis
result = st.session_state.get("analysis_result")

if result:

    st.success("Complaint analyzed and stored successfully!")

    st.subheader("AI Analysis Result")

    col1, col2, col3 = st.columns(3)

    col1.metric("Complaint ID", result["id"])
    col2.metric("Category", result["category"])
    col3.metric("Priority", result["priority"])

    if result["priority"] == "High":
        st.error("High priority complaint")

    elif result["priority"] == "Medium":
        st.warning("Medium priority complaint")

    else:
        st.success("Low priority complaint")

    st.write("**Reason:**", result["reason"])

    with st.expander("View Structured JSON Output"):
        st.json(result)

# Retrieve stored complaints
records = repo.list_all()

st.divider()

# Dashboard metrics
st.subheader("Maintenance Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Complaints", len(records))

col2.metric(
    "High Priority",
    sum(r["priority"] == "High" for r in records)
)

col3.metric(
    "Medium Priority",
    sum(r["priority"] == "Medium" for r in records)
)

col4.metric(
    "Low Priority",
    sum(r["priority"] == "Low" for r in records)
)

# Display history
st.subheader("Complaint History")

if records:
    st.dataframe(
        records,
        hide_index=True
    )
else:
    st.info("No complaints have been recorded yet.")

st.caption(
    "Powered by Google Gemini, Python and SQLite. "
    "AI classifications are advisory and require human review."
)
