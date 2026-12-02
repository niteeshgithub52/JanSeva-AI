# ============================================================
# JANSEVA AI - ANALYTICS UNIT TESTING
# ============================================================

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from dashboard.advanced_analytics import (
    calculate_department_performance,
    calculate_kpis,
    calculate_monthly_trends,
    calculate_sla,
)

SLA_TARGETS = {"Low": 30, "Medium": 15, "High": 7, "Critical": 2}


# ============================================================
# SAMPLE DATA FIXTURE
# ============================================================


@pytest.fixture
def analytics_data():

    today = date.today()

    df = pd.DataFrame(
        {
            "grievance_id": ["G1", "G2", "G3", "G4", "G5"],
            "department": [
                "Water Supply",
                "Electricity",
                "Water Supply",
                "Healthcare",
                "Electricity",
            ],
            "status": ["Resolved", "Resolved", "Resolved", "Pending", "In Progress"],
            "priority": ["High", "Medium", "Low", "Critical", "High"],
            "submitted_date": [
                today - timedelta(days=10),
                today - timedelta(days=30),
                today - timedelta(days=20),
                today - timedelta(days=40),
                today - timedelta(days=5),
            ],
            "resolution_days": [5, 20, 10, np.nan, np.nan],
            "satisfaction_rating": [5, 3, 4, np.nan, np.nan],
        }
    )

    df["submitted_date"] = pd.to_datetime(df["submitted_date"])

    df["is_resolved"] = (df["status"] == "Resolved").astype(int)

    df["is_unresolved"] = (df["status"] != "Resolved").astype(int)

    return calculate_sla(df, SLA_TARGETS)


# ============================================================
# 1. KPI TESTS
# ============================================================


def test_total_complaints(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["total"] == 5


def test_resolved_complaints(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["resolved"] == 3


def test_unresolved_complaints(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["unresolved"] == 2


def test_resolution_rate(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["resolution_rate"] == pytest.approx(60.0)


def test_pending_rate(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["pending_rate"] == pytest.approx(20.0)


def test_average_resolution(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["average_resolution"] == pytest.approx(35 / 3)


def test_average_satisfaction(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["average_satisfaction"] == pytest.approx(4.0)


# ============================================================
# 2. SLA TESTS
# ============================================================


def test_sla_eligible_count(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["sla_eligible"] == 3


def test_sla_met_count(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["sla_met"] == 2


def test_sla_compliance(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["sla_compliance"] == pytest.approx(2 / 3 * 100)


def test_overdue_backlog(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["overdue_backlog"] == 1


def test_critical_unresolved(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["critical_unresolved"] == 1


def test_sla_boundary(analytics_data):

    df = analytics_data.copy()

    df.loc[df["grievance_id"] == "G1", "resolution_days"] = 7

    result = calculate_sla(df, SLA_TARGETS)

    row = result[result["grievance_id"] == "G1"].iloc[0]

    assert bool(row["sla_met"]) is True


def test_sla_breach_boundary(analytics_data):

    df = analytics_data.copy()

    df.loc[df["grievance_id"] == "G1", "resolution_days"] = 8

    result = calculate_sla(df, SLA_TARGETS)

    row = result[result["grievance_id"] == "G1"].iloc[0]

    assert bool(row["resolved_sla_breached"]) is True


# ============================================================
# 3. BACKLOG AGING TESTS
# ============================================================


def test_backlog_age(analytics_data):

    result = calculate_kpis(analytics_data)

    assert result["average_backlog_age"] == pytest.approx(22.5)


def test_aging_category(analytics_data):

    row = analytics_data[analytics_data["grievance_id"] == "G4"].iloc[0]

    assert row["aging_category"] == "31-60 Days"


# ============================================================
# 4. DEPARTMENT BENCHMARKING
# ============================================================


def test_department_performance(analytics_data):

    result = calculate_department_performance(analytics_data)

    assert len(result) == 3


def test_department_resolution_rate(analytics_data):

    result = calculate_department_performance(analytics_data)

    water = result[result["department"] == "Water Supply"].iloc[0]

    assert water["resolution_rate"] == 100


def test_department_ranking(analytics_data):

    result = calculate_department_performance(analytics_data)

    assert result.iloc[0]["department"] == ("Water Supply")

    assert result.iloc[0]["performance_rank"] == 1


# ============================================================
# 5. EMPTY DATASET TESTING
# ============================================================


def test_empty_dataset(analytics_data):

    empty_df = analytics_data.iloc[0:0]

    result = calculate_kpis(empty_df)

    assert result["total"] == 0

    assert pd.isna(result["resolution_rate"])

    assert pd.isna(result["sla_compliance"])


# ============================================================
# 6. MONTHLY TREND TESTING
# ============================================================


@pytest.fixture
def monthly_data():

    df = pd.DataFrame(
        {
            "grievance_id": ["M1", "M2", "M3", "M4", "M5", "M6"],
            "submitted_date": pd.to_datetime(
                [
                    "2025-01-10",
                    "2025-01-15",
                    "2025-02-10",
                    "2025-02-15",
                    "2025-02-20",
                    "2025-04-10",
                ]
            ),
            "is_resolved": [1, 0, 1, 1, 0, 1],
            "is_unresolved": [0, 1, 0, 0, 1, 0],
        }
    )

    return calculate_monthly_trends(df, date(2025, 1, 1), date(2025, 4, 30))


def test_monthly_calendar(monthly_data):

    assert len(monthly_data) == 4


def test_monthly_growth(monthly_data):

    february = monthly_data[monthly_data["month"] == "2025-02"].iloc[0]

    assert february["mom_growth"] == pytest.approx(50.0)


def test_missing_month(monthly_data):

    march = monthly_data[monthly_data["month"] == "2025-03"].iloc[0]

    assert march["total_complaints"] == 0


def test_zero_previous_month(monthly_data):

    april = monthly_data[monthly_data["month"] == "2025-04"].iloc[0]

    assert pd.isna(april["mom_growth"])


def test_rolling_average(monthly_data):

    march = monthly_data[monthly_data["month"] == "2025-03"].iloc[0]

    assert march["rolling_3_month_average"] == pytest.approx(5 / 3)


def test_cumulative_complaints(monthly_data):

    assert monthly_data.iloc[-1]["cumulative_complaints"] == 6
