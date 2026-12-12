
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATABASE_PATH = PROJECT_ROOT / "data" / "accesssentinel.db"


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                employee_id TEXT PRIMARY KEY,
                account_status TEXT NOT NULL,
                department TEXT NOT NULL,
                job_role TEXT NOT NULL,
                last_login TEXT,
                employment_status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS roles (
                role_id TEXT PRIMARY KEY,
                role_name TEXT NOT NULL,
                department TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS permissions (
                permission_id TEXT PRIMARY KEY,
                permission_name TEXT NOT NULL,
                description TEXT
            );

            CREATE TABLE IF NOT EXISTS assignments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id TEXT NOT NULL,
                role_id TEXT NOT NULL,
                permission_id TEXT NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES users(employee_id),
                FOREIGN KEY (role_id) REFERENCES roles(role_id),
                FOREIGN KEY (permission_id) REFERENCES permissions(permission_id),
                UNIQUE(employee_id, role_id, permission_id)
            );

            CREATE TABLE IF NOT EXISTS role_permissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role_id TEXT NOT NULL,
                permission_id TEXT NOT NULL,
                FOREIGN KEY (role_id) REFERENCES roles(role_id),
                FOREIGN KEY (permission_id) REFERENCES permissions(permission_id),
                UNIQUE(role_id, permission_id)
            );

            CREATE TABLE IF NOT EXISTS findings (
                finding_id TEXT PRIMARY KEY,
                employee_id TEXT NOT NULL,
                rule_id TEXT NOT NULL,
                description TEXT NOT NULL,
                evidence TEXT NOT NULL,
                severity TEXT NOT NULL,
                recommended_action TEXT NOT NULL,
                review_status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL
            );
            """
        )
