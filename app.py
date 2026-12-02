# ============================================================
# JANSEVA AI
# INTELLIGENT CITIZEN GRIEVANCE MANAGEMENT PLATFORM
# ============================================================

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from dashboard.advanced_analytics import render_advanced_dashboard
from src.database_service import (
    create_grievance,
    database_health_check,
    filter_grievances,
    get_channels,
    get_critical_grievances,
    get_department_performance,
    get_departments,
    get_districts,
    get_executive_kpis,
    get_grievance,
    get_monthly_trends,
    get_priorities,
    get_state_distribution,
    get_states,
    get_status_distribution,
    save_feedback,
    update_department,
    update_grievance_status,
)
from src.predict_department import load_metadata, predict_department

# ============================================================
# 1. APPLICATION CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="JanSeva AI",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_ROOT = Path(__file__).resolve().parent

REPORT_DIR = PROJECT_ROOT / "models" / "reports"

STATUS_COLORS = {"Resolved": "#16836B", "Pending": "#D97706", "In Progress": "#2563EB"}


# ============================================================
# 2. LOAD CUSTOM CSS
# ============================================================


def load_css():

    css_path = PROJECT_ROOT / "assets" / "css" / "style.css"

    if css_path.exists():
        st.markdown(
            "<style>" + css_path.read_text() + "</style>", unsafe_allow_html=True
        )


load_css()


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================


def format_number(value):

    if pd.isna(value):
        return "N/A"

    return f"{int(value):,}"


def format_decimal(value, suffix=""):

    if pd.isna(value):
        return "N/A"

    return f"{float(value):.2f}{suffix}"


def page_header(title, description):

    st.title(title)

    st.caption(description)

    st.divider()


def select_master(label, dataframe, id_column, name_column, key=None, index=0):

    mapping = dict(zip(dataframe[name_column], dataframe[id_column]))

    selected = st.selectbox(label, options=list(mapping.keys()), index=index, key=key)

    return int(mapping[selected]), selected


def download_dataframe(dataframe, filename, label="Download CSV"):

    st.download_button(
        label=label,
        data=dataframe.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )


# ============================================================
# 4. EXECUTIVE OVERVIEW PAGE
# ============================================================


def overview_page():

    st.markdown(
        """
        <div class="app-banner">
            <h1>JanSeva AI</h1>
            <p>
                Intelligent Citizen Grievance Management
                and Public Services Analytics
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption("Executive overview | All database records")

    kpis = get_executive_kpis()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Grievances", format_number(kpis["total_complaints"]))

    c2.metric("Resolved", format_number(kpis["resolved_complaints"]))

    c3.metric("Unresolved", format_number(kpis["unresolved_complaints"]))

    c4.metric("Resolution Rate", format_decimal(kpis["resolution_rate"], "%"))

    c5, c6, c7, c8 = st.columns(4)

    c5.metric("Pending", format_number(kpis["pending_complaints"]))

    c6.metric("In Progress", format_number(kpis["in_progress_complaints"]))

    c7.metric(
        "Avg. Resolution", format_decimal(kpis["average_resolution_days"], " days")
    )

    c8.metric(
        "Citizen Satisfaction", format_decimal(kpis["average_satisfaction"], " / 5")
    )

    st.divider()

    left, right = st.columns([2, 1])

    with left:
        st.subheader("Monthly Grievance Trends")

        monthly = get_monthly_trends()

        fig = px.line(
            monthly,
            x="month",
            y="total_complaints",
            markers=True,
            labels={"month": "Month", "total_complaints": "Grievances"},
        )

        fig.update_layout(template="plotly_white", height=360)

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Status Distribution")

        status_df = get_status_distribution()

        fig = px.pie(
            status_df,
            names="status",
            values="total_complaints",
            hole=0.60,
            color="status",
            color_discrete_map=STATUS_COLORS,
        )

        fig.update_layout(height=360, legend_title_text="Status")

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Department Performance")

    department_df = get_department_performance()

    fig = px.bar(
        department_df.sort_values("resolution_rate"),
        x="resolution_rate",
        y="department",
        orientation="h",
        color="resolution_rate",
        color_continuous_scale="Blues",
        labels={"resolution_rate": "Resolution Rate (%)", "department": "Department"},
    )

    fig.update_layout(template="plotly_white", height=420, xaxis_range=[0, 100])

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Critical Grievance Monitoring")

    critical_count = int(kpis["critical_unresolved"])

    if critical_count:
        st.warning(f"{critical_count} critical grievances require attention.")

        st.dataframe(
            get_critical_grievances(), use_container_width=True, hide_index=True
        )

    else:
        st.success("No critical unresolved grievances.")


# ============================================================
# 5. CITIZEN GRIEVANCE SUBMISSION
# ============================================================


def submit_grievance_page():

    page_header(
        "Submit a Grievance",
        "Describe your public service issue "
        "and receive an AI department recommendation.",
    )

    st.info(
        "Demonstration portal. Do not enter Aadhaar "
        "numbers, phone numbers, addresses or other "
        "personal information."
    )

    states = get_states()

    departments = get_departments()

    priorities = get_priorities()

    channels = get_channels()

    col1, col2 = st.columns(2)

    with col1:
        state_id, state_name = select_master(
            "State", states, "state_id", "state_name", key="submit_state"
        )

    with col2:
        districts = get_districts(state_id)

        district_id, district_name = select_master(
            "District",
            districts,
            "district_id",
            "district_name",
            key=f"district_{state_id}",
        )

    complaint = st.text_area(
        "Describe your grievance",
        placeholder=(
            "Example: There has been no drinking "
            "water supply in our area for three days."
        ),
        height=160,
        max_chars=5000,
        key="complaint_text",
    )

    c1, c2 = st.columns(2)

    with c1:
        priority_id, priority_name = select_master(
            "Priority",
            priorities,
            "priority_id",
            "priority_name",
            key="submit_priority",
            index=list(priorities["priority_name"]).index("Medium"),
        )

    with c2:
        channel_id, channel_name = select_master(
            "Submission Channel",
            channels,
            "channel_id",
            "channel_name",
            key="submit_channel",
            index=list(channels["channel_name"]).index("Web Portal"),
        )

    st.divider()

    st.subheader("AI Department Recommendation")

    if st.button("Analyze Complaint with AI", type="primary"):
        try:
            with st.spinner("Analyzing complaint..."):
                result = predict_department(complaint)

            st.session_state["ai_result"] = result

        except Exception as error:
            st.session_state.pop("ai_result", None)

            st.error(str(error))

    result = st.session_state.get("ai_result")

    suggested_department = None

    # Only display predictions for the current text.

    if result and result["complaint"] == complaint.strip():
        suggested_department = result["predicted_department"]

        if suggested_department:
            st.success("Suggested Department: " + suggested_department)

        else:
            st.warning("No reliable department suggestion was available.")

        probability = result["model_probability"]

        if probability is not None:
            st.metric("Model Probability", f"{probability:.2f}%")

            st.progress(probability / 100)

        st.caption(result["reason"])

        if result["alternatives"]:
            with st.expander("Alternative Department Suggestions"):
                st.dataframe(
                    pd.DataFrame(result["alternatives"]),
                    hide_index=True,
                    use_container_width=True,
                )

    department_names = list(departments["department_name"])

    default_index = (
        department_names.index(suggested_department)
        if suggested_department in department_names
        else None
    )

    selected_department = st.selectbox(
        "Confirm or manually select department",
        department_names,
        index=default_index,
        placeholder="Select a department",
        key=f"confirmed_department_{suggested_department}",
    )

    confirmed = st.checkbox(
        "I have reviewed the department selection and complaint details."
    )

    if st.button("Submit Grievance", type="primary", disabled=not confirmed):
        try:
            if selected_department is None:
                raise ValueError("Please select a department.")

            department_id = int(
                departments.loc[
                    departments["department_name"] == selected_department,
                    "department_id",
                ].iloc[0]
            )

            grievance_id = create_grievance(
                complaint, department_id, district_id, priority_id, channel_id
            )

            st.session_state["last_grievance_id"] = grievance_id

            st.success("Grievance submitted successfully.")

        except Exception as error:
            st.error(str(error))

    if st.session_state.get("last_grievance_id"):
        st.subheader("Latest Submitted Grievance ID")

        st.code(st.session_state["last_grievance_id"], language=None)

        st.caption("Save this reference number to track your complaint.")


# ============================================================
# 6. GRIEVANCE TRACKING
# ============================================================


def tracking_page():

    page_header("Track Your Grievance", "Search using your unique grievance reference.")

    grievance_id = st.text_input(
        "Grievance Reference Number",
        placeholder="GRV000001",
        value=st.session_state.get("last_grievance_id", ""),
    )

    if st.button("Track Grievance", type="primary"):
        st.session_state["tracking_id"] = grievance_id.strip().upper()

    tracking_id = st.session_state.get("tracking_id")

    if not tracking_id:
        return

    record = get_grievance(tracking_id)

    if record is None:
        st.warning("No grievance found with this reference.")

        return

    st.subheader("Grievance Details")

    c1, c2, c3 = st.columns(3)

    c1.metric("Status", record["status"])

    c2.metric("Priority", record["priority"])

    c3.metric("Department", record["department"])

    st.write("**Reference:**", record["grievance_id"])

    st.write("**Complaint:**", record["complaint"])

    st.write("**State:**", record["state"])

    st.write("**District:**", record["district"])

    st.write("**Submitted Date:**", record["submitted_date"])

    progress = {"Pending": 0.33, "In Progress": 0.66, "Resolved": 1.0}

    st.subheader("Complaint Progress")

    st.progress(progress[record["status"]])

    st.caption("Submitted → Under Review → Resolved")

    if record["status"] == "Resolved":
        st.success("This grievance has been resolved.")

        st.write("**Resolved Date:**", record["resolved_date"])

        st.write(
            "**Resolution Duration:**", format_number(record["resolution_days"]), "days"
        )

        st.divider()

        st.subheader("Citizen Feedback")

        if pd.notna(record["satisfaction_rating"]):
            st.info(
                "Feedback already submitted: "
                + str(int(record["satisfaction_rating"]))
                + " / 5"
            )

        else:
            rating = st.slider(
                "Rate your satisfaction", min_value=1, max_value=5, value=3
            )

            if st.button("Submit Feedback"):
                try:
                    save_feedback(record["grievance_id"], rating)

                    st.rerun()

                except Exception as error:
                    st.error(str(error))

    else:
        st.info("Feedback becomes available after the grievance is resolved.")


# ============================================================
# 7. OFFICER WORKSPACE
# ============================================================


def officer_page():

    page_header(
        "Officer Workspace",
        "Review grievances and manage department assignments and resolution status.",
    )

    st.warning(
        "Demo officer workspace. Authentication and "
        "role-based authorization are not implemented."
    )

    departments = get_departments()

    states = get_states()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        department = st.selectbox(
            "Department",
            ["All"] + list(departments["department_name"]),
            key="officer_department_filter",
        )

    with c2:
        state = st.selectbox("State", ["All"] + list(states["state_name"]))

    with c3:
        status = st.selectbox("Status", ["All", "Pending", "In Progress", "Resolved"])

    with c4:
        priority = st.selectbox(
            "Priority", ["All", "Critical", "High", "Medium", "Low"]
        )

    search = st.text_input(
        "Search grievances", placeholder="Grievance ID or complaint keyword"
    )

    df = filter_grievances(
        department=department,
        state=state,
        status=status,
        priority=priority,
        search=search,
    )

    st.metric("Matching Grievances", len(df))

    st.dataframe(df, use_container_width=True, hide_index=True)

    download_dataframe(df, "filtered_grievances.csv")

    st.divider()

    st.subheader("Manage Grievance")

    if df.empty:
        st.info("No grievances match your filters.")

        return

    selected_id = st.selectbox(
        "Select grievance reference", df["grievance_id"].tolist()
    )

    record = get_grievance(selected_id)

    st.write("**Complaint:**", record["complaint"])

    st.write("**Current Status:**", record["status"])

    st.write("**Assigned Department:**", record["department"])

    if record["status"] == "Resolved":
        st.info("Resolved records cannot be changed in this prototype.")

        return

    if st.button("Review AI Department Suggestion"):
        try:
            result = predict_department(record["complaint"])

            st.write("AI Suggestion:", result["predicted_department"])

            st.caption(result["reason"])

        except Exception as error:
            st.error(str(error))

    department_names = list(departments["department_name"])

    new_department_id, new_department = select_master(
        "Assigned Department",
        departments,
        "department_id",
        "department_name",
        key=f"assign_{selected_id}",
        index=department_names.index(record["department"]),
    )

    if st.button("Update Department"):
        try:
            update_department(selected_id, new_department_id)

            st.rerun()

        except Exception as error:
            st.error(str(error))

    statuses = ["Pending", "In Progress", "Resolved"]

    new_status = st.selectbox(
        "Update Status",
        statuses,
        index=statuses.index(record["status"]),
        key=f"status_{selected_id}",
    )

    if st.button("Save Status Update", type="primary"):
        try:
            changed = update_grievance_status(selected_id, new_status)

            if changed:
                st.rerun()

            else:
                st.info("Status is already up to date.")

        except Exception as error:
            st.error(str(error))


# ============================================================
# 8. ANALYTICS PAGE
# ============================================================


def analytics_page():

    page_header(
        "Public Services Analytics",
        "Analyze complaint distribution, "
        "department performance and citizen satisfaction.",
    )

    department_df = get_department_performance()

    state_df = get_state_distribution()

    monthly_df = get_monthly_trends()

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Department Complaint Volume")

        fig = px.bar(
            department_df,
            x="total_complaints",
            y="department",
            orientation="h",
            color="department",
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("State-wise Complaint Volume")

        fig = px.bar(state_df, x="state", y="total_complaints", color="state")

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Resolution Trends")

    fig = px.bar(
        monthly_df,
        x="month",
        y=["resolved_complaints", "unresolved_complaints"],
        barmode="stack",
        color_discrete_sequence=["#16836B", "#D97706"],
    )

    st.caption(
        "Complaints grouped by submission month and their current resolution status."
    )

    st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        st.subheader("Average Resolution Duration")

        fig = px.bar(
            department_df,
            x="average_resolution_days",
            y="department",
            orientation="h",
            color="average_resolution_days",
            color_continuous_scale="Oranges",
        )

        st.plotly_chart(fig, use_container_width=True)

    with c4:
        st.subheader("Citizen Satisfaction")

        fig = px.bar(
            department_df,
            x="average_satisfaction",
            y="department",
            orientation="h",
            color="average_satisfaction",
            color_continuous_scale="Greens",
        )

        fig.update_xaxes(range=[0, 5])

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Department Performance Report")

    st.dataframe(department_df, use_container_width=True, hide_index=True)

    download_dataframe(
        department_df, "department_performance.csv", "Download Department Report"
    )


# ============================================================
# 9. AI MODEL INSIGHTS
# ============================================================


def ai_insights_page():

    page_header(
        "AI Model Insights",
        "Explore machine learning model performance and responsible AI limitations.",
    )

    metadata = load_metadata()

    if not metadata:
        st.warning("Model metadata not found. Run python src/train_model.py first.")

        return

    st.subheader("Selected Machine Learning Model")

    st.success(metadata.get("model_name", "Unknown"))

    c1, c2, c3 = st.columns(3)

    c1.metric("Training Records", metadata.get("training_records", 0))

    c2.metric("Testing Records", metadata.get("testing_records", 0))

    c3.metric("Department Classes", len(metadata.get("departments", [])))

    metrics = metadata.get("test_metrics", {})

    st.subheader("Held-out Test Performance")

    columns = st.columns(4)

    metric_names = [
        ("Accuracy", "Test_Accuracy"),
        ("Precision", "Test_Precision_Macro"),
        ("Recall", "Test_Recall_Macro"),
        ("F1-score", "Test_F1_Macro"),
    ]

    for column, (label, key) in zip(columns, metric_names):
        value = metrics.get(key)

        column.metric(label, f"{value * 100:.2f}%" if value is not None else "N/A")

    comparison_path = REPORT_DIR / "model_comparison.csv"

    if comparison_path.exists():
        st.subheader("Model Comparison")

        comparison = pd.read_csv(comparison_path)

        st.dataframe(comparison.round(4), use_container_width=True, hide_index=True)

        fig = px.bar(comparison, x="Model", y="CV_F1", color="Model")

        fig.update_layout(showlegend=False, yaxis_range=[0, 1])

        st.plotly_chart(fig, use_container_width=True)

    matrix_path = REPORT_DIR / "confusion_matrix.png"

    if matrix_path.exists():
        st.subheader("Confusion Matrix")

        st.image(str(matrix_path), use_container_width=True)

    report_path = REPORT_DIR / "classification_report.csv"

    if report_path.exists():
        st.subheader("Classification Report")

        st.dataframe(pd.read_csv(report_path), use_container_width=True)

    st.warning(
        "This model was trained on synthetic complaint "
        "templates. Its evaluation does not establish "
        "real-world performance. Human verification "
        "is required for every recommendation."
    )


# ============================================================
# 10. ABOUT PAGE
# ============================================================


def about_page():

    page_header("About JanSeva AI", "AI-enabled public services analytics prototype.")

    st.markdown("""

    ### Project Objective

    JanSeva AI demonstrates how data analytics,
    artificial intelligence and digital platforms
    can support citizen grievance management.

    ### Core Technologies

    - Python
    - SQL and SQLite
    - Pandas and NumPy
    - Scikit-learn
    - Natural Language Processing
    - TF-IDF
    - Streamlit
    - Plotly
    - Joblib

    ### Key Capabilities

    - Citizen grievance submission
    - AI-assisted department recommendation
    - Grievance tracking
    - Officer management workspace
    - Executive performance analytics
    - Citizen satisfaction feedback
    - Machine learning evaluation

    ### Responsible AI

    AI recommendations require human verification.
    The platform uses synthetic demonstration data.

    ### Disclaimer

    This is an independent educational proof of concept.
    It is not an official government portal and is not
    affiliated with Deloitte.

    """)

    st.subheader("Database Health")

    health = database_health_check()

    st.json(health)


# ============================================================
# 11. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.title("🏛️ JanSeva AI")

    st.caption("Intelligent Public Services Platform")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Executive Overview",
            "Submit Grievance",
            "Track Grievance",
            "Officer Workspace",
            "Public Services Analytics",
            "Executive Intelligence",
            "AI Model Insights",
            "About Project",
        ],
    )

    st.divider()

    st.caption("Technology Stack")

    st.markdown("""

    Python · SQLite · NLP

    Streamlit · Plotly · Scikit-learn

    """)

    st.divider()

    st.caption("Version 1.0 | Educational Prototype")


# ============================================================
# 12. APPLICATION ROUTING
# ============================================================

pages = {
    "Executive Overview": overview_page,
    "Submit Grievance": submit_grievance_page,
    "Track Grievance": tracking_page,
    "Officer Workspace": officer_page,
    "Public Services Analytics": analytics_page,
    "Executive Intelligence": render_advanced_dashboard,
    "AI Model Insights": ai_insights_page,
    "About Project": about_page,
}

try:
    pages[page]()

except Exception as error:
    st.error("Application error: " + str(error))

    st.info("Check that the database, model and required dependencies are available.")


# ============================================================
# 13. APPLICATION FOOTER
# ============================================================

st.markdown(
    """
    <div class="app-footer">

        JanSeva AI | Intelligent Citizen Grievance
        Management Platform

        <br>

        Independent Educational Prototype

    </div>
    """,
    unsafe_allow_html=True,
)
