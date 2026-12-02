# ============================================================
# JANSEVA AI
# DATABASE SERVICE LAYER
# ============================================================

import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date
from pathlib import Path

import pandas as pd

# ============================================================
# 1. DATABASE CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "database" / "janseva.db"

VALID_STATUSES = ["Pending", "In Progress", "Resolved"]


# ============================================================
# 2. DATABASE CONNECTION
# ============================================================


@contextmanager
def get_connection():

    if not DB_PATH.exists():
        raise FileNotFoundError("Database not found. Run src/create_database.py first.")

    connection = sqlite3.connect(DB_PATH, timeout=10)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection

        connection.commit()

    except Exception:
        connection.rollback()

        raise

    finally:
        connection.close()


# ============================================================
# 3. REUSABLE SELECT FUNCTION
# ============================================================


def query_dataframe(query, params=()):

    with get_connection() as connection:
        return pd.read_sql_query(query, connection, params=params)


# ============================================================
# 4. MASTER DATA FUNCTIONS
# ============================================================


def get_departments():

    return query_dataframe("""

        SELECT
            department_id,
            department_name

        FROM departments

        ORDER BY department_name

    """)


def get_states():

    return query_dataframe("""

        SELECT
            state_id,
            state_name

        FROM states

        ORDER BY state_name

    """)


def get_districts(state_id):

    return query_dataframe(
        """

        SELECT
            district_id,
            district_name

        FROM districts

        WHERE state_id = ?

        ORDER BY district_name

    """,
        (int(state_id),),
    )


def get_priorities():

    return query_dataframe("""

        SELECT
            priority_id,
            priority_name

        FROM priorities

        ORDER BY priority_id

    """)


def get_channels():

    return query_dataframe("""

        SELECT
            channel_id,
            channel_name

        FROM channels

        ORDER BY channel_name

    """)


# ============================================================
# 5. GENERATE UNIQUE GRIEVANCE ID
# ============================================================


def generate_grievance_id():

    return "GRV-" + uuid.uuid4().hex.upper()


# ============================================================
# 6. CREATE NEW GRIEVANCE
# ============================================================


def create_grievance(complaint, department_id, district_id, priority_id, channel_id):

    complaint = complaint.strip()

    if len(complaint.split()) < 3:
        raise ValueError("Complaint must contain at least three words.")

    if len(complaint) > 5000:
        raise ValueError("Complaint cannot exceed 5000 characters.")

    grievance_id = generate_grievance_id()

    submitted_date = date.today().isoformat()

    query = """

        INSERT INTO grievances (

            grievance_id,
            complaint,
            department_id,
            district_id,
            priority_id,
            channel_id,
            submitted_date,
            resolved_date,
            status,
            resolution_days,
            satisfaction_rating

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

    """

    values = (
        grievance_id,
        complaint,
        int(department_id),
        int(district_id),
        int(priority_id),
        int(channel_id),
        submitted_date,
        None,
        "Pending",
        None,
        None,
    )

    with get_connection() as connection:
        connection.execute(query, values)

    return grievance_id


# ============================================================
# 7. TRACK GRIEVANCE
# ============================================================


def get_grievance(grievance_id):

    grievance_id = grievance_id.strip().upper()

    df = query_dataframe(
        """

        SELECT *

        FROM vw_grievance_details

        WHERE grievance_id = ?

    """,
        (grievance_id,),
    )

    if df.empty:
        return None

    return df.iloc[0].to_dict()


# ============================================================
# 8. RETRIEVE ALL GRIEVANCES
# ============================================================


def get_all_grievances():

    return query_dataframe("""

        SELECT *

        FROM vw_grievance_details

        ORDER BY
            submitted_date DESC,
            grievance_id DESC

    """)


# ============================================================
# 9. FILTER GRIEVANCES
# ============================================================


def filter_grievances(
    department=None, state=None, status=None, priority=None, search=None
):

    query = """

        SELECT *

        FROM vw_grievance_details

        WHERE 1 = 1

    """

    params = []

    filters = {
        "department": department,
        "state": state,
        "status": status,
        "priority": priority,
    }

    for column, value in filters.items():
        if value and value != "All":
            query += f" AND {column} = ?"

            params.append(value)

    if search:
        query += """

            AND (

                grievance_id LIKE ?

                OR complaint LIKE ?

            )

        """

        search_value = f"%{search.strip()}%"

        params.extend([search_value, search_value])

    query += """

        ORDER BY

            CASE priority

                WHEN 'Critical' THEN 1
                WHEN 'High' THEN 2
                WHEN 'Medium' THEN 3
                ELSE 4

            END,

            submitted_date DESC

    """

    return query_dataframe(query, tuple(params))


# ============================================================
# 10. UPDATE GRIEVANCE STATUS
# ============================================================


def update_grievance_status(grievance_id, new_status):

    if new_status not in VALID_STATUSES:
        raise ValueError("Invalid grievance status.")

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        record = connection.execute(
            """

            SELECT
                submitted_date,
                status,
                resolved_date,
                resolution_days

            FROM grievances

            WHERE grievance_id = ?

        """,
            (grievance_id,),
        ).fetchone()

        if record is None:
            raise ValueError("Grievance not found.")

        # Avoid changing an existing resolution date
        # when the status is unchanged.

        if record["status"] == new_status:
            return False

        # Resolved grievances are final in this prototype.

        if record["status"] == "Resolved":
            raise ValueError(
                "Resolved grievances cannot be reopened in this prototype."
            )

        if new_status == "Resolved":
            resolved_date = date.today()

            submitted_date = date.fromisoformat(record["submitted_date"])

            resolution_days = (resolved_date - submitted_date).days

            if resolution_days < 0:
                raise ValueError("Invalid resolution date.")

            connection.execute(
                """

                UPDATE grievances

                SET

                    status = ?,
                    resolved_date = ?,
                    resolution_days = ?

                WHERE grievance_id = ?

            """,
                (new_status, resolved_date.isoformat(), resolution_days, grievance_id),
            )

        else:
            connection.execute(
                """

                UPDATE grievances

                SET

                    status = ?,
                    resolved_date = NULL,
                    resolution_days = NULL,
                    satisfaction_rating = NULL

                WHERE grievance_id = ?

            """,
                (new_status, grievance_id),
            )

    return True


# ============================================================
# 11. UPDATE DEPARTMENT ASSIGNMENT
# ============================================================


def update_department(grievance_id, department_id):

    with get_connection() as connection:
        cursor = connection.execute(
            """

            UPDATE grievances

            SET department_id = ?

            WHERE grievance_id = ?

            AND status <> 'Resolved'

        """,
            (int(department_id), grievance_id),
        )

        if cursor.rowcount == 0:
            raise ValueError("Grievance not found or already resolved.")


# ============================================================
# 12. SAVE CITIZEN FEEDBACK
# ============================================================


def save_feedback(grievance_id, rating):

    if rating not in [1, 2, 3, 4, 5]:
        raise ValueError("Rating must be between 1 and 5.")

    with get_connection() as connection:
        cursor = connection.execute(
            """

            UPDATE grievances

            SET satisfaction_rating = ?

            WHERE grievance_id = ?

            AND status = 'Resolved'

            AND satisfaction_rating IS NULL

        """,
            (int(rating), grievance_id),
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Feedback requires a resolved grievance without an existing rating."
            )


# ============================================================
# 13. EXECUTIVE KPI REPORT
# ============================================================


def get_executive_kpis():

    df = query_dataframe("""

        SELECT

            COUNT(*) AS total_complaints,

            COUNT(
                CASE WHEN status = 'Resolved'
                THEN 1 END
            ) AS resolved_complaints,

            COUNT(
                CASE WHEN status = 'Pending'
                THEN 1 END
            ) AS pending_complaints,

            COUNT(
                CASE WHEN status = 'In Progress'
                THEN 1 END
            ) AS in_progress_complaints,

            COUNT(
                CASE WHEN status <> 'Resolved'
                THEN 1 END
            ) AS unresolved_complaints,

            ROUND(

                100.0 * COUNT(
                    CASE WHEN status = 'Resolved'
                    THEN 1 END
                )

                / NULLIF(COUNT(*), 0),

                2

            ) AS resolution_rate,

            ROUND(

                AVG(
                    CASE WHEN status = 'Resolved'
                    THEN resolution_days END
                ),

                2

            ) AS average_resolution_days,

            ROUND(

                AVG(
                    CASE WHEN status = 'Resolved'
                    THEN satisfaction_rating END
                ),

                2

            ) AS average_satisfaction,

            COUNT(

                CASE

                    WHEN priority = 'Critical'

                    AND status <> 'Resolved'

                    THEN 1

                END

            ) AS critical_unresolved

        FROM vw_grievance_details

    """)

    return df.iloc[0].to_dict()


# ============================================================
# 14. DEPARTMENT PERFORMANCE
# ============================================================


def get_department_performance():

    return query_dataframe("""

        SELECT

            department,

            COUNT(*) AS total_complaints,

            COUNT(

                CASE WHEN status = 'Resolved'

                THEN 1 END

            ) AS resolved_complaints,

            COUNT(

                CASE WHEN status <> 'Resolved'

                THEN 1 END

            ) AS unresolved_complaints,

            ROUND(

                100.0 * COUNT(

                    CASE WHEN status = 'Resolved'

                    THEN 1 END

                )

                / NULLIF(COUNT(*), 0),

                2

            ) AS resolution_rate,

            ROUND(
                AVG(resolution_days),
                2
            ) AS average_resolution_days,

            ROUND(
                AVG(satisfaction_rating),
                2
            ) AS average_satisfaction

        FROM vw_grievance_details

        GROUP BY department

        ORDER BY resolution_rate DESC

    """)


# ============================================================
# 15. MONTHLY COMPLAINT TRENDS
# ============================================================


def get_monthly_trends():

    return query_dataframe("""

        SELECT

            STRFTIME(
                '%Y-%m',
                submitted_date
            ) AS month,

            COUNT(*) AS total_complaints,

            COUNT(

                CASE WHEN status = 'Resolved'

                THEN 1 END

            ) AS resolved_complaints,

            COUNT(

                CASE WHEN status <> 'Resolved'

                THEN 1 END

            ) AS unresolved_complaints

        FROM grievances

        GROUP BY month

        ORDER BY month

    """)


# ============================================================
# 16. STATUS DISTRIBUTION
# ============================================================


def get_status_distribution():

    return query_dataframe("""

        SELECT

            status,

            COUNT(*) AS total_complaints

        FROM grievances

        GROUP BY status

    """)


# ============================================================
# 17. STATE DISTRIBUTION
# ============================================================


def get_state_distribution():

    return query_dataframe("""

        SELECT

            state,

            COUNT(*) AS total_complaints

        FROM vw_grievance_details

        GROUP BY state

        ORDER BY total_complaints DESC

    """)


# ============================================================
# 18. CRITICAL UNRESOLVED GRIEVANCES
# ============================================================


def get_critical_grievances():

    return query_dataframe("""

        SELECT

            grievance_id,
            complaint,
            department,
            state,
            district,
            submitted_date,
            status,
            priority

        FROM vw_grievance_details

        WHERE priority = 'Critical'

        AND status <> 'Resolved'

        ORDER BY submitted_date

    """)


# ============================================================
# 19. DATABASE HEALTH CHECK
# ============================================================


def database_health_check():

    with get_connection() as connection:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]

        foreign_keys = connection.execute("PRAGMA foreign_key_check").fetchall()

    return {
        "integrity": integrity,
        "foreign_key_issues": len(foreign_keys),
        "database_path": str(DB_PATH),
    }


# ============================================================
# 20. TEST DATABASE SERVICE
# ============================================================

if __name__ == "__main__":
    print("JANSEVA AI - DATABASE SERVICE")

    print("\nDatabase Health:")

    print(database_health_check())

    print("\nExecutive KPIs:")

    print(get_executive_kpis())

    print("\nDepartments:")

    print(get_departments().to_string(index=False))

    print("\nDatabase service test completed.")
