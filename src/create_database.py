# ============================================================
# JANSEVA AI
# PHASE 5 - RELATIONAL DATABASE CREATION
# ============================================================

import sqlite3
from pathlib import Path

import pandas as pd

# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_grievances.csv"

DB_PATH = PROJECT_ROOT / "database" / "janseva.db"

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. LOAD CLEANED DATASET
# ============================================================


def load_dataset():

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    print("Dataset loaded successfully.")
    print("Total records:", len(df))
    print("Dataset shape:", df.shape)

    return df


# ============================================================
# 3. CREATE DATABASE CONNECTION
# ============================================================


def create_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.execute("PRAGMA foreign_keys = ON")

    print("Database connected successfully.")

    return conn


# ============================================================
# 4. CREATE DATABASE TABLES
# ============================================================


def create_tables(conn):

    cursor = conn.cursor()

    # Department master table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (

            department_id INTEGER PRIMARY KEY,

            department_name TEXT NOT NULL UNIQUE

        )
    """)

    # State master table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS states (

            state_id INTEGER PRIMARY KEY,

            state_name TEXT NOT NULL UNIQUE

        )
    """)

    # District master table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS districts (

            district_id INTEGER PRIMARY KEY,

            district_name TEXT NOT NULL,

            state_id INTEGER NOT NULL,

            FOREIGN KEY (state_id)
                REFERENCES states(state_id),

            UNIQUE (district_name, state_id)

        )
    """)

    # Priority master table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS priorities (

            priority_id INTEGER PRIMARY KEY,

            priority_name TEXT NOT NULL UNIQUE

        )
    """)

    # Submission channel master table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS channels (

            channel_id INTEGER PRIMARY KEY,

            channel_name TEXT NOT NULL UNIQUE

        )
    """)

    # Main grievance transaction table

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grievances (

            grievance_id TEXT PRIMARY KEY NOT NULL,

            complaint TEXT NOT NULL,

            department_id INTEGER NOT NULL,

            district_id INTEGER NOT NULL,

            priority_id INTEGER NOT NULL,

            channel_id INTEGER NOT NULL,

            submitted_date TEXT NOT NULL,

            resolved_date TEXT,

            status TEXT NOT NULL,

            resolution_days INTEGER,

            satisfaction_rating INTEGER,

            FOREIGN KEY (department_id)
                REFERENCES departments(department_id),

            FOREIGN KEY (district_id)
                REFERENCES districts(district_id),

            FOREIGN KEY (priority_id)
                REFERENCES priorities(priority_id),

            FOREIGN KEY (channel_id)
                REFERENCES channels(channel_id),

            CHECK (
                status IN (
                    'Resolved',
                    'Pending',
                    'In Progress'
                )
            ),

            CHECK (
                resolution_days IS NULL
                OR resolution_days >= 0
            ),

            CHECK (
                satisfaction_rating IS NULL
                OR satisfaction_rating BETWEEN 1 AND 5
            ),

            CHECK (
                resolved_date IS NULL
                OR resolved_date >= submitted_date
            ),

            CHECK (
                (
                    status = 'Resolved'
                    AND resolved_date IS NOT NULL
                    AND resolution_days IS NOT NULL
                )
                OR
                (
                    status IN ('Pending', 'In Progress')
                    AND resolved_date IS NULL
                    AND resolution_days IS NULL
                    AND satisfaction_rating IS NULL
                )
            )

        )
    """)

    print("All six database tables created.")


# ============================================================
# 5. INSERT MASTER DATA
# ============================================================


def insert_master_data(conn, df):

    cursor = conn.cursor()

    # Insert departments

    departments = sorted(df["Department"].unique())

    cursor.executemany(
        """
        INSERT INTO departments (
            department_name
        )
        VALUES (?)
        ON CONFLICT(department_name) DO NOTHING
    """,
        [(name,) for name in departments],
    )

    # Insert states

    states = sorted(df["State"].unique())

    cursor.executemany(
        """
        INSERT INTO states (
            state_name
        )
        VALUES (?)
        ON CONFLICT(state_name) DO NOTHING
    """,
        [(name,) for name in states],
    )

    # Create state ID mapping

    cursor.execute("""
        SELECT state_name, state_id
        FROM states
    """)

    state_map = dict(cursor.fetchall())

    # Insert districts

    districts = df[["District", "State"]].drop_duplicates()

    district_records = [
        (row["District"], state_map[row["State"]]) for _, row in districts.iterrows()
    ]

    cursor.executemany(
        """
        INSERT INTO districts (
            district_name,
            state_id
        )
        VALUES (?, ?)
        ON CONFLICT(district_name, state_id)
        DO NOTHING
    """,
        district_records,
    )

    # Insert priorities

    priorities = ["Low", "Medium", "High", "Critical"]

    cursor.executemany(
        """
        INSERT INTO priorities (
            priority_name
        )
        VALUES (?)
        ON CONFLICT(priority_name) DO NOTHING
    """,
        [(name,) for name in priorities],
    )

    # Insert channels

    channels = sorted(df["Channel"].unique())

    cursor.executemany(
        """
        INSERT INTO channels (
            channel_name
        )
        VALUES (?)
        ON CONFLICT(channel_name) DO NOTHING
    """,
        [(name,) for name in channels],
    )

    print("Master data inserted successfully.")


# ============================================================
# 6. CREATE ID MAPPINGS
# ============================================================


def get_mappings(conn):

    cursor = conn.cursor()

    cursor.execute("""
        SELECT department_name, department_id
        FROM departments
    """)

    department_map = dict(cursor.fetchall())

    cursor.execute("""
        SELECT priority_name, priority_id
        FROM priorities
    """)

    priority_map = dict(cursor.fetchall())

    cursor.execute("""
        SELECT channel_name, channel_id
        FROM channels
    """)

    channel_map = dict(cursor.fetchall())

    cursor.execute("""
        SELECT
            d.district_name,
            s.state_name,
            d.district_id

        FROM districts d

        JOIN states s
            ON d.state_id = s.state_id
    """)

    district_map = {
        (district, state): district_id
        for district, state, district_id in cursor.fetchall()
    }

    return (department_map, priority_map, channel_map, district_map)


# ============================================================
# 7. HANDLE MISSING VALUES
# ============================================================


def clean_value(value):

    if pd.isna(value):
        return None

    return value


def clean_integer(value):

    if pd.isna(value):
        return None

    return int(value)


# ============================================================
# 8. INSERT GRIEVANCE RECORDS
# ============================================================


def insert_grievances(conn, df):

    cursor = conn.cursor()

    (department_map, priority_map, channel_map, district_map) = get_mappings(conn)

    records = []

    for _, row in df.iterrows():
        record = (
            row["Grievance_ID"],
            row["Complaint"],
            department_map[row["Department"]],
            district_map[(row["District"], row["State"])],
            priority_map[row["Priority"]],
            channel_map[row["Channel"]],
            row["Submitted_Date"],
            clean_value(row["Resolved_Date"]),
            row["Status"],
            clean_integer(row["Resolution_Days"]),
            clean_integer(row["Satisfaction_Rating"]),
        )

        records.append(record)

    cursor.executemany(
        """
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

        ON CONFLICT(grievance_id) DO NOTHING

    """,
        records,
    )

    print("Grievance records inserted:", cursor.rowcount)


# ============================================================
# 9. CREATE DATABASE INDEXES
# ============================================================


def create_indexes(conn):

    cursor = conn.cursor()

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_grievance_department

        ON grievances(department_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_grievance_district

        ON grievances(district_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_grievance_status

        ON grievances(status)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_grievance_priority

        ON grievances(priority_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS
        idx_grievance_submitted_date

        ON grievances(submitted_date)
    """)

    print("Database indexes created.")


# ============================================================
# 10. CREATE ANALYTICAL SQL VIEW
# ============================================================


def create_views(conn):

    cursor = conn.cursor()

    cursor.execute("""
        CREATE VIEW IF NOT EXISTS vw_grievance_details AS

        SELECT

            g.grievance_id,

            g.complaint,

            dep.department_name AS department,

            s.state_name AS state,

            d.district_name AS district,

            g.submitted_date,

            g.resolved_date,

            g.status,

            p.priority_name AS priority,

            g.resolution_days,

            g.satisfaction_rating,

            c.channel_name AS channel

        FROM grievances g

        JOIN departments dep
            ON g.department_id = dep.department_id

        JOIN districts d
            ON g.district_id = d.district_id

        JOIN states s
            ON d.state_id = s.state_id

        JOIN priorities p
            ON g.priority_id = p.priority_id

        JOIN channels c
            ON g.channel_id = c.channel_id
    """)

    print("Analytical SQL view created.")


# ============================================================
# 11. DATABASE VALIDATION
# ============================================================


def validate_database(conn, expected_records):

    cursor = conn.cursor()

    tables = [
        "departments",
        "states",
        "districts",
        "priorities",
        "channels",
        "grievances",
    ]

    print("\nDATABASE VALIDATION REPORT")
    print("=" * 45)

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        count = cursor.fetchone()[0]

        print(f"{table}: {count} records")

    # Check grievance record count

    cursor.execute("""
        SELECT COUNT(*)
        FROM grievances
    """)

    actual_records = cursor.fetchone()[0]

    if actual_records != expected_records:
        raise ValueError(
            f"Expected {expected_records} records, found {actual_records}."
        )

    # Foreign key validation

    cursor.execute("PRAGMA foreign_key_check")

    foreign_key_issues = cursor.fetchall()

    print("\nForeign key issues:", len(foreign_key_issues))

    if foreign_key_issues:
        raise ValueError("Foreign key validation failed.")

    # Database integrity validation

    cursor.execute("PRAGMA integrity_check")

    integrity_result = cursor.fetchone()[0]

    print("Database integrity:", integrity_result)

    if integrity_result != "ok":
        raise ValueError("Database integrity check failed.")

    # Verify SQL view

    cursor.execute("""
        SELECT COUNT(*)
        FROM vw_grievance_details
    """)

    view_count = cursor.fetchone()[0]

    print("Analytical view records:", view_count)

    if view_count != expected_records:
        raise ValueError("Analytical view record count mismatch.")

    print("\nDatabase validation passed.")


# ============================================================
# 12. DISPLAY SAMPLE RECORDS
# ============================================================


def display_sample_records(conn):

    query = """
        SELECT

            grievance_id,
            department,
            state,
            status,
            priority

        FROM vw_grievance_details

        ORDER BY grievance_id

        LIMIT 5
    """

    sample = pd.read_sql_query(query, conn)

    print("\nSAMPLE DATABASE RECORDS")

    print(sample.to_string(index=False))


# ============================================================
# 13. MAIN FUNCTION
# ============================================================


def main():

    print("=" * 55)
    print("JANSEVA AI - DATABASE CREATION")
    print("=" * 55)

    df = load_dataset()

    conn = create_connection()

    try:
        conn.execute("BEGIN")

        create_tables(conn)

        insert_master_data(conn, df)

        insert_grievances(conn, df)

        create_indexes(conn)

        create_views(conn)

        validate_database(conn, len(df))

        conn.commit()

        display_sample_records(conn)

        print("\nDatabase saved at:", DB_PATH)

        print("\nDATABASE CREATION COMPLETED")

    except Exception as error:
        conn.rollback()

        print("\nDatabase creation failed:", error)

        raise

    finally:
        conn.close()

        print("Database connection closed.")


if __name__ == "__main__":
    main()
