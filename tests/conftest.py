# ============================================================
# JANSEVA AI - PYTEST FIXTURES
# ============================================================

import sqlite3
from pathlib import Path

import pytest

from src import database_service

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ORIGINAL_DB = PROJECT_ROOT / "database" / "janseva.db"


# ============================================================
# TEMPORARY DATABASE FIXTURE
# ============================================================


@pytest.fixture
def test_database(tmp_path, monkeypatch):

    assert ORIGINAL_DB.exists(), (
        "Original database not found. Run src/create_database.py first."
    )

    temporary_db = tmp_path / "test_janseva.db"

    source = sqlite3.connect(f"{ORIGINAL_DB.as_uri()}?mode=ro", uri=True)

    destination = sqlite3.connect(temporary_db)

    try:
        source.backup(destination)

    finally:
        source.close()
        destination.close()

    monkeypatch.setattr(database_service, "DB_PATH", temporary_db)

    return temporary_db


# ============================================================
# SAMPLE GRIEVANCE FIXTURE
# ============================================================


@pytest.fixture
def sample_grievance(test_database):

    departments = database_service.get_departments()

    states = database_service.get_states()

    state_id = int(states.iloc[0]["state_id"])

    districts = database_service.get_districts(state_id)

    priorities = database_service.get_priorities()

    channels = database_service.get_channels()

    return {
        "complaint": ("There is no drinking water supply in our area."),
        "department_id": int(
            departments.loc[
                departments["department_name"] == "Water Supply", "department_id"
            ].iloc[0]
        ),
        "district_id": int(districts.iloc[0]["district_id"]),
        "priority_id": int(priorities.iloc[0]["priority_id"]),
        "channel_id": int(channels.iloc[0]["channel_id"]),
    }
