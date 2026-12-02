# ============================================================
# JANSEVA AI - DATABASE INTEGRATION TESTS
# ============================================================

import sqlite3

import pytest

from src import database_service as db

# ============================================================
# 1. DATABASE HEALTH
# ============================================================


def test_database_integrity(test_database):

    health = db.database_health_check()

    assert health["integrity"] == "ok"


def test_foreign_key_integrity(test_database):

    health = db.database_health_check()

    assert health["foreign_key_issues"] == 0


# ============================================================
# 2. MASTER DATA VALIDATION
# ============================================================


def test_department_count(test_database):

    departments = db.get_departments()

    assert len(departments) == 8


def test_state_count(test_database):

    states = db.get_states()

    assert len(states) == 5


def test_priority_count(test_database):

    priorities = db.get_priorities()

    assert len(priorities) == 4


def test_channel_count(test_database):

    channels = db.get_channels()

    assert len(channels) == 5


# ============================================================
# 3. CREATE GRIEVANCE
# ============================================================


def test_create_grievance(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    assert grievance_id.startswith("GRV-")

    record = db.get_grievance(grievance_id)

    assert record is not None

    assert record["status"] == "Pending"

    assert record["department"] == "Water Supply"


def test_unique_grievance_ids(sample_grievance):

    first_id = db.create_grievance(**sample_grievance)

    second_id = db.create_grievance(**sample_grievance)

    assert first_id != second_id


# ============================================================
# 4. NEGATIVE INPUT TESTING
# ============================================================


@pytest.mark.parametrize("complaint", ["", " ", "Water", "Water problem"])
def test_invalid_complaint(sample_grievance, complaint):

    sample_grievance["complaint"] = complaint

    with pytest.raises(ValueError):
        db.create_grievance(**sample_grievance)


def test_complaint_maximum_length(sample_grievance):

    sample_grievance["complaint"] = "Water supply problem " + "a" * 6000

    with pytest.raises(ValueError):
        db.create_grievance(**sample_grievance)


def test_invalid_department(sample_grievance):

    sample_grievance["department_id"] = -999

    with pytest.raises(sqlite3.IntegrityError):
        db.create_grievance(**sample_grievance)


# ============================================================
# 5. GRIEVANCE TRACKING
# ============================================================


def test_track_existing_grievance(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    result = db.get_grievance(grievance_id)

    assert result["grievance_id"] == grievance_id


def test_track_nonexistent_grievance(test_database):

    result = db.get_grievance("INVALID-GRIEVANCE-ID")

    assert result is None


# ============================================================
# 6. STATUS UPDATE TESTING
# ============================================================


def test_update_to_in_progress(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    db.update_grievance_status(grievance_id, "In Progress")

    record = db.get_grievance(grievance_id)

    assert record["status"] == "In Progress"


def test_resolve_grievance(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    db.update_grievance_status(grievance_id, "Resolved")

    record = db.get_grievance(grievance_id)

    assert record["status"] == "Resolved"

    assert record["resolved_date"] is not None

    assert record["resolution_days"] >= 0


def test_invalid_status(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    with pytest.raises(ValueError):
        db.update_grievance_status(grievance_id, "Unknown Status")


def test_resolved_grievance_cannot_reopen(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    db.update_grievance_status(grievance_id, "Resolved")

    with pytest.raises(ValueError):
        db.update_grievance_status(grievance_id, "Pending")


def test_same_status_update(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    changed = db.update_grievance_status(grievance_id, "Pending")

    assert changed is False


# ============================================================
# 7. CITIZEN FEEDBACK
# ============================================================


@pytest.mark.parametrize("rating", [1, 2, 3, 4, 5])
def test_valid_feedback(sample_grievance, rating):

    grievance_id = db.create_grievance(**sample_grievance)

    db.update_grievance_status(grievance_id, "Resolved")

    db.save_feedback(grievance_id, rating)

    record = db.get_grievance(grievance_id)

    assert record["satisfaction_rating"] == rating


@pytest.mark.parametrize("rating", [-1, 0, 6, 100])
def test_invalid_feedback(sample_grievance, rating):

    grievance_id = db.create_grievance(**sample_grievance)

    db.update_grievance_status(grievance_id, "Resolved")

    with pytest.raises(ValueError):
        db.save_feedback(grievance_id, rating)


def test_feedback_before_resolution(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    with pytest.raises(ValueError):
        db.save_feedback(grievance_id, 5)


def test_duplicate_feedback(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    db.update_grievance_status(grievance_id, "Resolved")

    db.save_feedback(grievance_id, 5)

    with pytest.raises(ValueError):
        db.save_feedback(grievance_id, 4)


# ============================================================
# 8. DEPARTMENT REASSIGNMENT
# ============================================================


def test_department_reassignment(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    departments = db.get_departments()

    electricity_id = int(
        departments.loc[
            departments["department_name"] == "Electricity", "department_id"
        ].iloc[0]
    )

    db.update_department(grievance_id, electricity_id)

    record = db.get_grievance(grievance_id)

    assert record["department"] == "Electricity"


# ============================================================
# 9. SQL INJECTION PREVENTION
# ============================================================


def test_sql_injection_prevention(test_database):

    before = len(db.get_all_grievances())

    result = db.get_grievance("' OR '1'='1")

    after = len(db.get_all_grievances())

    assert result is None

    assert before == after


# ============================================================
# 10. FILTER VALIDATION
# ============================================================


def test_department_filter(test_database):

    result = db.filter_grievances(department="Water Supply")

    assert not result.empty

    assert (result["department"] == "Water Supply").all()


def test_status_filter(test_database):

    result = db.filter_grievances(status="Resolved")

    assert not result.empty

    assert (result["status"] == "Resolved").all()


def test_multiple_filters(test_database):

    result = db.filter_grievances(department="Electricity", status="Resolved")

    assert not result.empty

    assert (result["department"] == "Electricity").all()

    assert (result["status"] == "Resolved").all()


# ============================================================
# 11. DYNAMIC KPI VALIDATION
# ============================================================


def test_total_kpi_after_submission(sample_grievance):

    before = db.get_executive_kpis()

    db.create_grievance(**sample_grievance)

    after = db.get_executive_kpis()

    assert after["total_complaints"] == before["total_complaints"] + 1

    assert after["pending_complaints"] == before["pending_complaints"] + 1


def test_kpi_after_resolution(sample_grievance):

    grievance_id = db.create_grievance(**sample_grievance)

    before = db.get_executive_kpis()

    db.update_grievance_status(grievance_id, "Resolved")

    after = db.get_executive_kpis()

    assert after["resolved_complaints"] == before["resolved_complaints"] + 1

    assert after["unresolved_complaints"] == before["unresolved_complaints"] - 1


def test_resolution_rate_formula(test_database):

    kpis = db.get_executive_kpis()

    expected = round(kpis["resolved_complaints"] / kpis["total_complaints"] * 100, 2)

    assert kpis["resolution_rate"] == pytest.approx(expected)


def test_status_totals(test_database):

    kpis = db.get_executive_kpis()

    assert kpis["total_complaints"] == (
        kpis["resolved_complaints"]
        + kpis["pending_complaints"]
        + kpis["in_progress_complaints"]
    )
