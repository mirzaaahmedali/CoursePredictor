"""Fetch Supabase Postgres tables and save them as JSON.

Install the driver with `pip install "psycopg[binary]"`, set
SUPABASE_DB_PASSWORD, then run:
    python FetchEmployeeData.py
"""
import json
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

DB_HOST = "db.zovciykjgzrkaanprnts.supabase.co"
DB_PORT = 5432
DB_NAME = "postgres"
DB_USER = "postgres"
OUTPUT_DIR = Path(__file__).parent / "EmployeeData"


def connect_to_database() -> psycopg.Connection:
    password = os.environ.get("SUPABASE_DB_PASSWORD")
    if not password:
        raise RuntimeError(
            "Set the SUPABASE_DB_PASSWORD environment variable to your database password."
        )

    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=password,
        sslmode="require",
        row_factory=dict_row,
    )


def get_employees(connection: psycopg.Connection) -> list[dict]:
    return connection.execute('SELECT * FROM "Employees"').fetchall()


def search_employees_by_name(
    connection: psycopg.Connection,
    name: str,
) -> list[dict]:
    return connection.execute(
        'SELECT * FROM "Employees" '
        'WHERE STRPOS(LOWER("Name"), LOWER(%s)) > 0',
        (name,),
    ).fetchall()


def get_course_completed(connection: psycopg.Connection) -> list[dict]:
    return connection.execute('SELECT * FROM "Course_Completed"').fetchall()


def get_course_completed_for_employees(
    connection: psycopg.Connection,
    employee_ids: list[str],
) -> list[dict]:
    if not employee_ids:
        return []
    return connection.execute(
        'SELECT * FROM "Course_Completed" WHERE "Employee ID" = ANY(%s)',
        (employee_ids,),
    ).fetchall()


def get_employee_skills(connection: psycopg.Connection) -> list[dict]:
    return connection.execute('SELECT * FROM "Employee_Skills"').fetchall()


def get_employee_skills_for_employees(
    connection: psycopg.Connection,
    employee_ids: list[str],
) -> list[dict]:
    if not employee_ids:
        return []
    return connection.execute(
        'SELECT * FROM "Employee_Skills" WHERE "Employee ID" = ANY(%s)',
        (employee_ids,),
    ).fetchall()


def get_certifications(connection: psycopg.Connection) -> list[dict]:
    return connection.execute('SELECT * FROM "Certification"').fetchall()


def main() -> None:
    with connect_to_database() as connection:
        tables = {
            "Employees": get_employees(connection),
            "Course_Completed": get_course_completed(connection),
            "Employee_Skills": get_employee_skills(connection),
            "Certification": get_certifications(connection),
        }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for table, rows in tables.items():
        output_path = OUTPUT_DIR / f"{table}.json"
        output_path.write_text(
            json.dumps(rows, indent=2, default=str),
            encoding="utf-8",
        )
        print(f"Saved {len(rows)} rows to {output_path}")


if __name__ == "__main__":
    #main()
    pass    
