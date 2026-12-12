
import csv
import sqlite3
from pathlib import Path

from accesssentinel.core.database import get_connection


DATASETS = {
    "users": {
        "columns": [
            "employee_id",
            "account_status",
            "department",
            "job_role",
            "last_login",
            "employment_status",
        ],
        "table": "users",
    },
    "roles": {
        "columns": ["role_id", "role_name", "department"],
        "table": "roles",
    },
    "permissions": {
        "columns": ["permission_id", "permission_name", "description"],
        "table": "permissions",
    },
    "assignments": {
        "columns": ["employee_id", "role_id", "permission_id"],
        "table": "assignments",
    },
    "role_permissions": {
        "columns": ["role_id", "permission_id"],
        "table": "role_permissions",
    },
}


def import_csv(dataset_name: str, file_path: Path):
    if dataset_name not in DATASETS:
        raise ValueError(f"Unsupported dataset: {dataset_name}")

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    dataset = DATASETS[dataset_name]
    columns = dataset["columns"]
    table = dataset["table"]

    with file_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if not reader.fieldnames:
            raise ValueError("The CSV file is empty.")

        missing_columns = set(columns) - set(reader.fieldnames)

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {', '.join(sorted(missing_columns))}"
            )

        records = []

        for row_number, row in enumerate(reader, start=2):
            record = {
                column: (row.get(column) or "").strip()
                for column in columns
            }

            if any(
                not value
                for column, value in record.items()
                if column not in {"description", "last_login"}
            ):
                raise ValueError(
                    f"Missing required value on CSV row {row_number}."
                )

            if dataset_name == "users":
                if record["account_status"] not in {"Active", "Disabled"}:
                    raise ValueError(
                        f"Invalid account status on row {row_number}."
                    )

                if record["employment_status"] not in {"Active", "Terminated"}:
                    raise ValueError(
                        f"Invalid employment status on row {row_number}."
                    )

            records.append(tuple(record[column] for column in columns))

    if not records:
        raise ValueError("The CSV file contains no data rows.")

    placeholders = ", ".join("?" for _ in columns)
    column_names = ", ".join(columns)

    query = (
        f"INSERT OR REPLACE INTO {table} ({column_names}) "
        f"VALUES ({placeholders})"
    )

    connection = get_connection()

    try:
        connection.executemany(query, records)
        connection.commit()
    except sqlite3.IntegrityError as error:
        connection.rollback()
        raise ValueError(
            f"Import failed because of invalid references: {error}"
        ) from error
    finally:
        connection.close()

    return {
        "dataset": dataset_name,
        "records_imported": len(records),
        "status": "success",
    }
