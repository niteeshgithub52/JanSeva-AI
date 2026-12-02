# ============================================================
# JANSEVA AI
# ADVANCED BUSINESS INTELLIGENCE DASHBOARD
# ============================================================

from datetime import date

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src.database_service import get_all_grievances

# ============================================================
# 1. CONFIGURATION
# ============================================================

SLA_TARGETS = {"Low": 30, "Medium": 15, "High": 7, "Critical": 2}

STATUS_COLORS = {"Resolved": "#16836B", "Pending": "#D97706", "In Progress": "#2563EB"}

AGE_LABELS = ["0-7 Days", "8-15 Days", "16-30 Days", "31-60 Days", "61+ Days"]


# ============================================================
# 2. LOAD AND PREPARE DATA
# ============================================================


def load_analytics_data():

    df = get_all_grievances().copy()

    df["submitted_date"] = pd.to_datetime(df["submitted_date"], errors="coerce")

    df["resolved_date"] = pd.to_datetime(df["resolved_date"], errors="coerce")

    df["resolution_days"] = pd.to_numeric(df["resolution_days"], errors="coerce")

    df["satisfaction_rating"] = pd.to_numeric(
        df["satisfaction_rating"], errors="coerce"
    )

    df = df.dropna(subset=["submitted_date"])

    df["is_resolved"] = (df["status"] == "Resolved").astype(int)

    df["is_unresolved"] = (df["status"] != "Resolved").astype(int)

    df["is_critical"] = (df["priority"] == "Critical").astype(int)

    return df


# ============================================================
# 3. GLOBAL DASHBOARD FILTERS
# ============================================================


def apply_filters(df):

    st.subheader("Dashboard Filters")

    c1, c2 = st.columns(2)

    with c1:
        start_date = st.date_input(
            "Start Date", value=df["submitted_date"].min().date(), key="bi_start_date"
        )

    with c2:
        end_date = st.date_input(
            "End Date", value=df["submitted_date"].max().date(), key="bi_end_date"
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")

        st.stop()

    c3, c4, c5 = st.columns(3)

    with c3:
        states = st.multiselect("State", sorted(df["state"].unique()), key="bi_states")

    geographic_df = df.copy()

    if states:
        geographic_df = geographic_df[geographic_df["state"].isin(states)]

    with c4:
        districts = st.multiselect(
            "District", sorted(geographic_df["district"].unique()), key="bi_districts"
        )

    with c5:
        departments = st.multiselect(
            "Department", sorted(df["department"].unique()), key="bi_departments"
        )

    c6, c7, c8 = st.columns(3)

    with c6:
        statuses = st.multiselect(
            "Status", ["Pending", "In Progress", "Resolved"], key="bi_statuses"
        )

    with c7:
        priorities = st.multiselect(
            "Priority", ["Low", "Medium", "High", "Critical"], key="bi_priorities"
        )

    with c8:
        channels = st.multiselect(
            "Submission Channel", sorted(df["channel"].unique()), key="bi_channels"
        )

    filtered = df[df["submitted_date"].dt.date.between(start_date, end_date)].copy()

    filters = {
        "state": states,
        "district": districts,
        "department": departments,
        "status": statuses,
        "priority": priorities,
        "channel": channels,
    }

    for column, values in filters.items():
        if values:
            filtered = filtered[filtered[column].isin(values)]

    st.caption(f"Displaying {len(filtered):,} of {len(df):,} available grievances.")

    st.caption(
        "Date filters apply to submission dates. "
        "Statuses reflect the current database state."
    )

    return filtered, start_date, end_date


# ============================================================
# 4. CONFIGURABLE SLA TARGETS
# ============================================================


def configure_sla():

    with st.expander("Configure SLA Targets"):
        st.caption(
            "Illustrative targets for this educational "
            "prototype, not official government standards."
        )

        columns = st.columns(4)

        targets = {}

        for column, (priority, default) in zip(columns, SLA_TARGETS.items()):
            with column:
                targets[priority] = st.number_input(
                    f"{priority} Priority (Days)",
                    min_value=1,
                    max_value=365,
                    value=default,
                    step=1,
                    key=f"bi_sla_{priority}",
                )

    return targets


# ============================================================
# 5. SLA AND BACKLOG CALCULATIONS
# ============================================================


def calculate_sla(df, targets):

    df = df.copy()

    today = pd.Timestamp(date.today())

    df["sla_target_days"] = df["priority"].map(targets)

    df["complaint_age_days"] = (today - df["submitted_date"]).dt.days

    df["backlog_age_days"] = df["complaint_age_days"].where(df["status"] != "Resolved")

    eligible = (
        (df["status"] == "Resolved")
        & df["resolution_days"].notna()
        & df["sla_target_days"].notna()
    )

    df["sla_eligible"] = eligible

    df["sla_met"] = eligible & (df["resolution_days"] <= df["sla_target_days"])

    df["resolved_sla_breached"] = eligible & (
        df["resolution_days"] > df["sla_target_days"]
    )

    df["unresolved_sla_overdue"] = (df["status"] != "Resolved") & (
        df["backlog_age_days"] > df["sla_target_days"]
    )

    df["aging_category"] = pd.cut(
        df["backlog_age_days"], bins=[-1, 7, 15, 30, 60, np.inf], labels=AGE_LABELS
    )

    return df


# ============================================================
# 6. EXECUTIVE KPI CALCULATIONS
# ============================================================


def calculate_kpis(df):

    total = len(df)

    resolved = int(df["is_resolved"].sum())

    unresolved = total - resolved

    pending = int((df["status"] == "Pending").sum())

    in_progress = int((df["status"] == "In Progress").sum())

    resolved_df = df[df["status"] == "Resolved"]

    sla_eligible = int(df["sla_eligible"].sum())

    sla_met = int(df["sla_met"].sum())

    return {
        "total": total,
        "resolved": resolved,
        "unresolved": unresolved,
        "pending": pending,
        "in_progress": in_progress,
        "resolution_rate": (resolved / total * 100 if total else np.nan),
        "pending_rate": (pending / total * 100 if total else np.nan),
        "average_resolution": (resolved_df["resolution_days"].mean()),
        "average_satisfaction": (resolved_df["satisfaction_rating"].mean()),
        "sla_compliance": (sla_met / sla_eligible * 100 if sla_eligible else np.nan),
        "sla_eligible": sla_eligible,
        "sla_met": sla_met,
        "critical_unresolved": int(
            ((df["priority"] == "Critical") & (df["status"] != "Resolved")).sum()
        ),
        "overdue_backlog": int(df["unresolved_sla_overdue"].sum()),
        "average_backlog_age": (df["backlog_age_days"].mean()),
    }


def format_metric(value, suffix=""):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.2f}{suffix}"


def display_kpis(kpis):

    st.subheader("Executive Performance Indicators")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Grievances", f"{kpis['total']:,}")

    c2.metric("Resolved", f"{kpis['resolved']:,}")

    c3.metric("Unresolved Backlog", f"{kpis['unresolved']:,}")

    c4.metric("Resolution Rate", format_metric(kpis["resolution_rate"], "%"))

    c5, c6, c7, c8 = st.columns(4)

    c5.metric("Pending", kpis["pending"])

    c6.metric("In Progress", kpis["in_progress"])

    c7.metric("Average Resolution", format_metric(kpis["average_resolution"], " days"))

    c8.metric(
        "Citizen Satisfaction", format_metric(kpis["average_satisfaction"], " / 5")
    )

    c9, c10, c11, c12 = st.columns(4)

    c9.metric("SLA Compliance", format_metric(kpis["sla_compliance"], "%"))

    c10.metric("Critical Unresolved", kpis["critical_unresolved"])

    c11.metric("Overdue Backlog", kpis["overdue_backlog"])

    c12.metric(
        "Average Backlog Age", format_metric(kpis["average_backlog_age"], " days")
    )

    st.caption(
        f"SLA compliance: {kpis['sla_met']} of "
        f"{kpis['sla_eligible']} eligible resolved "
        "grievances met their configured targets."
    )


# ============================================================
# 7. MONTHLY TREND ANALYSIS
# ============================================================


def calculate_monthly_trends(df, start_date, end_date):

    monthly = df.groupby(df["submitted_date"].dt.to_period("M")).agg(
        total_complaints=("grievance_id", "count"),
        resolved_complaints=("is_resolved", "sum"),
        unresolved_complaints=("is_unresolved", "sum"),
    )

    calendar = pd.period_range(start=start_date, end=end_date, freq="M")

    monthly = monthly.reindex(calendar, fill_value=0)

    previous = monthly["total_complaints"].shift(1)

    monthly["mom_growth"] = (
        (monthly["total_complaints"] - previous) / previous.replace(0, np.nan) * 100
    )

    monthly["rolling_3_month_average"] = (
        monthly["total_complaints"].rolling(3, min_periods=3).mean()
    )

    monthly["cumulative_complaints"] = monthly["total_complaints"].cumsum()

    monthly["month"] = monthly.index.astype(str)

    # Avoid comparing incomplete calendar months.

    complete_month = pd.Series(
        [
            period.start_time.date() >= start_date
            and period.end_time.date() <= end_date
            and period.end_time.date() <= date.today()
            for period in monthly.index
        ],
        index=monthly.index,
    )

    valid_comparison = complete_month & complete_month.shift(1, fill_value=False)

    monthly.loc[~valid_comparison, "mom_growth"] = np.nan

    return monthly.reset_index(drop=True)


def display_monthly_analysis(monthly):

    st.subheader("Monthly Complaint Trends")

    fig = px.line(
        monthly,
        x="month",
        y=["total_complaints", "rolling_3_month_average"],
        markers=True,
        labels={"month": "Month", "value": "Grievances", "variable": "Metric"},
    )

    fig.update_layout(template="plotly_white", height=400)

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Month-over-Month Growth")

    fig = px.bar(
        monthly,
        x="month",
        y="mom_growth",
        labels={"mom_growth": "MoM Growth (%)", "month": "Month"},
    )

    fig.add_hline(y=0, line_dash="dash")

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "MoM is unavailable when the previous month "
        "has zero complaints or either month is incomplete."
    )

    with st.expander("Monthly Data Table"):
        st.dataframe(monthly.round(2), hide_index=True, use_container_width=True)


# ============================================================
# 8. DEPARTMENT PERFORMANCE
# ============================================================


def calculate_department_performance(df):

    performance = (
        df.groupby("department")
        .agg(
            total_complaints=("grievance_id", "count"),
            resolved_complaints=("is_resolved", "sum"),
            unresolved_complaints=("is_unresolved", "sum"),
            average_resolution_days=("resolution_days", "mean"),
            average_satisfaction=("satisfaction_rating", "mean"),
            sla_eligible=("sla_eligible", "sum"),
            sla_met=("sla_met", "sum"),
            overdue_backlog=("unresolved_sla_overdue", "sum"),
        )
        .reset_index()
    )

    performance["resolution_rate"] = (
        performance["resolved_complaints"] / performance["total_complaints"] * 100
    )

    performance["sla_compliance"] = (
        performance["sla_met"] / performance["sla_eligible"].replace(0, np.nan) * 100
    )

    performance["performance_rank"] = (
        performance["resolution_rate"].rank(method="dense", ascending=False).astype(int)
    )

    return performance.sort_values("performance_rank")


def display_department_analysis(performance, kpis):

    st.subheader("Department Benchmarking")

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            performance.sort_values("resolution_rate"),
            x="resolution_rate",
            y="department",
            orientation="h",
            color="resolution_rate",
            color_continuous_scale="Blues",
            title="Department Resolution Rate",
        )

        fig.add_vline(
            x=kpis["resolution_rate"], line_dash="dash", annotation_text="Overall Rate"
        )

        fig.update_xaxes(range=[0, 100])

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            performance.sort_values("sla_compliance"),
            x="sla_compliance",
            y="department",
            orientation="h",
            color="sla_compliance",
            color_continuous_scale="Greens",
            title="Department SLA Compliance",
        )

        fig.update_xaxes(range=[0, 100])

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Performance Scorecard")

    st.dataframe(performance.round(2), hide_index=True, use_container_width=True)

    st.caption(
        "Rankings use resolution rate only. "
        "Complaint complexity and volume can affect "
        "department comparisons."
    )


# ============================================================
# 9. BACKLOG AGING ANALYSIS
# ============================================================


def display_backlog_analysis(df):

    st.subheader("Unresolved Grievance Aging")

    backlog = df[df["status"] != "Resolved"].copy()

    if backlog.empty:
        st.success("No unresolved grievances match the selected filters.")

        return

    aging = (
        backlog["aging_category"]
        .value_counts()
        .reindex(AGE_LABELS, fill_value=0)
        .rename_axis("aging_category")
        .reset_index(name="total_complaints")
    )

    fig = px.bar(
        aging,
        x="aging_category",
        y="total_complaints",
        color="aging_category",
        category_orders={"aging_category": AGE_LABELS},
        title="Backlog by Aging Category",
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(fig, use_container_width=True)

    department_aging = (
        backlog.groupby(["department", "aging_category"], observed=True)
        .size()
        .reset_index(name="complaints")
    )

    fig = px.bar(
        department_aging,
        x="department",
        y="complaints",
        color="aging_category",
        barmode="stack",
        category_orders={"aging_category": AGE_LABELS},
        title="Department Backlog Aging",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Overdue Grievances")

    overdue = backlog[backlog["unresolved_sla_overdue"]].sort_values(
        "backlog_age_days", ascending=False
    )

    columns = [
        "grievance_id",
        "department",
        "state",
        "district",
        "priority",
        "status",
        "submitted_date",
        "backlog_age_days",
        "sla_target_days",
    ]

    st.dataframe(overdue[columns], hide_index=True, use_container_width=True)

    st.caption(
        "Backlog age is calculated using today's date, "
        "not the selected reporting end date."
    )


# ============================================================
# 10. GEOGRAPHIC PERFORMANCE ANALYSIS
# ============================================================


def display_geographic_analysis(df):

    st.subheader("Geographic Complaint Distribution")

    state_summary = (
        df.groupby("state")
        .agg(
            total_complaints=("grievance_id", "count"),
            resolved_complaints=("is_resolved", "sum"),
            unresolved_complaints=("is_unresolved", "sum"),
        )
        .reset_index()
    )

    state_summary["resolution_rate"] = (
        state_summary["resolved_complaints"] / state_summary["total_complaints"] * 100
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            state_summary,
            x="state",
            y="total_complaints",
            color="state",
            title="State-wise Complaint Volume",
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            state_summary,
            x="state",
            y="resolution_rate",
            color="resolution_rate",
            color_continuous_scale="Blues",
            title="State-wise Resolution Rate",
        )

        fig.update_yaxes(range=[0, 100])

        st.plotly_chart(fig, use_container_width=True)

    st.subheader("State and Department Heatmap")

    heatmap = pd.crosstab(df["state"], df["department"])

    fig = px.imshow(
        heatmap,
        text_auto=True,
        aspect="auto",
        color_continuous_scale="Blues",
        labels={"x": "Department", "y": "State", "color": "Complaints"},
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("District-Level Drill Down")

    selected_state = st.selectbox(
        "Select State for District Analysis",
        sorted(df["state"].unique()),
        key="bi_drilldown_state",
    )

    district_summary = (
        df[df["state"] == selected_state]
        .groupby("district")
        .agg(
            total_complaints=("grievance_id", "count"),
            resolved_complaints=("is_resolved", "sum"),
            unresolved_complaints=("is_unresolved", "sum"),
        )
        .reset_index()
    )

    fig = px.bar(
        district_summary,
        x="district",
        y=["resolved_complaints", "unresolved_complaints"],
        barmode="stack",
        color_discrete_sequence=["#16836B", "#D97706"],
    )

    st.plotly_chart(fig, use_container_width=True)


# ============================================================
# 11. CITIZEN EXPERIENCE ANALYTICS
# ============================================================


def display_citizen_experience(df):

    st.subheader("Citizen Experience Analysis")

    ratings = df[
        (df["status"] == "Resolved") & df["satisfaction_rating"].notna()
    ].copy()

    if not ratings.empty:
        rating_distribution = (
            ratings["satisfaction_rating"]
            .value_counts()
            .reindex([1, 2, 3, 4, 5], fill_value=0)
            .rename_axis("rating")
            .reset_index(name="responses")
        )

        fig = px.bar(
            rating_distribution,
            x="rating",
            y="responses",
            color="rating",
            color_continuous_scale="Greens",
            title="Citizen Satisfaction Distribution",
        )

        st.plotly_chart(fig, use_container_width=True)

        satisfied = (ratings["satisfaction_rating"] >= 4).sum()

        satisfaction_rate = satisfied / len(ratings) * 100

        st.metric("Satisfied Citizens (Rating 4 or 5)", f"{satisfaction_rate:.2f}%")

        st.caption(f"Based on {len(ratings)} valid feedback responses.")

    else:
        st.info("No citizen feedback is available for the selected filters.")

    channel_summary = df.groupby("channel").size().reset_index(name="complaints")

    fig = px.pie(
        channel_summary,
        names="channel",
        values="complaints",
        hole=0.55,
        title="Complaint Submission Channels",
    )

    st.plotly_chart(fig, use_container_width=True)


# ============================================================
# 12. AUTOMATED BUSINESS INSIGHTS
# ============================================================


def generate_insights(df, performance, kpis):

    insights = []

    highest_volume = performance.sort_values("total_complaints", ascending=False).iloc[
        0
    ]

    insights.append(
        f"{highest_volume['department']} has the "
        f"highest complaint volume with "
        f"{int(highest_volume['total_complaints'])} "
        "grievances."
    )

    best_department = performance.iloc[0]

    insights.append(
        f"{best_department['department']} has a "
        f"leading resolution rate of "
        f"{best_department['resolution_rate']:.2f}%."
    )

    lowest_department = performance.iloc[-1]

    insights.append(
        f"{lowest_department['department']} has a "
        f"lowest observed resolution rate of "
        f"{lowest_department['resolution_rate']:.2f}%. "
        "Investigate complaint complexity and capacity "
        "before drawing performance conclusions."
    )

    insights.append(
        f"There are {kpis['critical_unresolved']} "
        "critical unresolved grievances requiring review."
    )

    insights.append(
        f"{kpis['overdue_backlog']} unresolved "
        "grievances exceed their configured SLA targets."
    )

    if pd.notna(kpis["sla_compliance"]):
        insights.append(
            f"Overall resolved-case SLA compliance is {kpis['sla_compliance']:.2f}%."
        )

    if pd.notna(kpis["average_satisfaction"]):
        insights.append(
            f"Average citizen satisfaction is "
            f"{kpis['average_satisfaction']:.2f} "
            "out of 5."
        )

    return insights


def display_insights(df, performance, kpis):

    st.subheader("Automated Business Insights")

    insights = generate_insights(df, performance, kpis)

    for index, insight in enumerate(insights, start=1):
        st.markdown(f"**{index}.** {insight}")

    st.subheader("Recommended Management Actions")

    if kpis["critical_unresolved"] > 0:
        st.warning("Review critical unresolved grievances and verify their urgency.")

    if kpis["overdue_backlog"] > 0:
        st.warning(
            "Investigate long-pending cases and potential operational bottlenecks."
        )

    st.info(
        "Review department performance alongside "
        "complaint volume, case complexity and "
        "available resources."
    )

    st.caption(
        "These are rule-based observations generated "
        "from synthetic data, not verified findings "
        "about actual government services."
    )

    return insights


# ============================================================
# 13. EXECUTIVE REPORT DOWNLOADS
# ============================================================


def display_downloads(df, performance, monthly, kpis, insights):

    st.subheader("Download Executive Reports")

    kpi_report = pd.DataFrame(list(kpis.items()), columns=["KPI", "Value"])

    c1, c2, c3 = st.columns(3)

    with c1:
        st.download_button(
            "Download KPI Report",
            kpi_report.to_csv(index=False),
            file_name="executive_kpis.csv",
            mime="text/csv",
        )

    with c2:
        st.download_button(
            "Download Department Report",
            performance.to_csv(index=False),
            file_name="department_performance.csv",
            mime="text/csv",
        )

    with c3:
        st.download_button(
            "Download Monthly Report",
            monthly.to_csv(index=False),
            file_name="monthly_trends.csv",
            mime="text/csv",
        )

    # Export analytical fields without free-text complaints.

    export_df = df.drop(columns=["complaint"], errors="ignore")

    st.download_button(
        "Download Filtered Analytical Dataset",
        export_df.to_csv(index=False),
        file_name="filtered_grievances.csv",
        mime="text/csv",
    )

    executive_summary = (
        "JANSEVA AI - EXECUTIVE SUMMARY\n"
        + "=" * 45
        + "\n\n"
        + "\n\n".join(insights)
        + "\n\nEducational synthetic-data prototype."
    )

    st.download_button(
        "Download Executive Summary",
        executive_summary,
        file_name="executive_summary.txt",
        mime="text/plain",
    )


# ============================================================
# 14. MAIN DASHBOARD FUNCTION
# ============================================================


def render_advanced_dashboard():

    st.title("Executive Intelligence Dashboard")

    st.caption(
        "Advanced public services analytics, "
        "operational monitoring and decision support."
    )

    st.info("Independent educational prototype using synthetic demonstration data.")

    df = load_analytics_data()

    if df.empty:
        st.warning("No grievance data is available.")

        return

    filtered, start_date, end_date = apply_filters(df)

    if filtered.empty:
        st.warning("No records match the selected filters.")

        return

    targets = configure_sla()

    filtered = calculate_sla(filtered, targets)

    kpis = calculate_kpis(filtered)

    monthly = calculate_monthly_trends(filtered, start_date, end_date)

    performance = calculate_department_performance(filtered)

    st.divider()

    display_kpis(kpis)

    st.divider()

    tabs = st.tabs(
        [
            "Trends",
            "Departments",
            "Backlog & SLA",
            "Geography",
            "Citizen Experience",
            "Business Insights",
        ]
    )

    with tabs[0]:
        display_monthly_analysis(monthly)

    with tabs[1]:
        display_department_analysis(performance, kpis)

    with tabs[2]:
        display_backlog_analysis(filtered)

    with tabs[3]:
        display_geographic_analysis(filtered)

    with tabs[4]:
        display_citizen_experience(filtered)

    with tabs[5]:
        insights = display_insights(filtered, performance, kpis)

        st.divider()

        display_downloads(filtered, performance, monthly, kpis, insights)
