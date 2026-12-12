
from datetime import date, datetime, timezone
from uuid import uuid5, NAMESPACE_DNS

from accesssentinel.core.database import get_connection


INACTIVE_DAYS = 90

# Example conflicting permission combination.
# These combinations can be configured for an organization's policies.
SOD_CONFLICTS = [
    ("P001", "P010"),
]


def create_finding(
    employee_id,
    rule_id,
    description,
    evidence,
    severity,
    recommended_action,
):
    finding_key = f"{employee_id}:{rule_id}:{evidence}"
    finding_id = str(uuid5(NAMESPACE_DNS, finding_key))

    return {
        "finding_id": finding_id,
        "employee_id": employee_id,
        "rule_id": rule_id,
        "description": description,
        "evidence": evidence,
        "severity": severity,
        "recommended_action": recommended_action,
        "review_status": "Open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def detect_terminated_accounts(users):
    findings = []

    for user in users:
        if (
            user["employment_status"] == "Terminated"
            and user["account_status"] == "Active"
        ):
            findings.append(
                create_finding(
                    user["employee_id"],
                    "DET-01",
                    "Active account belongs to a terminated employee.",
                    (
                        f"Employment status: {user['employment_status']}; "
                        f"Account status: {user['account_status']}"
                    ),
                    "Critical",
                    "Verify the termination and disable the account.",
                )
            )

    return findings


def detect_inactive_accounts(users):
    findings = []
    today = date.today()

    for user in users:
        if user["account_status"] != "Active":
            continue

        last_login = user["last_login"]

        if not last_login:
            continue

        try:
            login_date = date.fromisoformat(last_login)
        except ValueError:
            continue

        inactive_days = (today - login_date).days

        if inactive_days > INACTIVE_DAYS:
            findings.append(
                create_finding(
                    user["employee_id"],
                    "DET-02",
                    "Active account has been inactive beyond the allowed threshold.",
                    (
                        f"Last login: {last_login}; "
                        f"Inactive days: {inactive_days}; "
                        f"Threshold: {INACTIVE_DAYS} days"
                    ),
                    "Medium",
                    "Confirm whether the account is still required.",
                )
            )

    return findings


def detect_unapproved_permissions(assignments):
    findings = []

    for assignment in assignments:
        if not assignment["is_approved"]:
            findings.append(
                create_finding(
                    assignment["employee_id"],
                    "DET-03",
                    "Employee has a permission not approved for their assigned role.",
                    (
                        f"Role: {assignment['role_name']}; "
                        f"Permission: {assignment['permission_name']} "
                        f"({assignment['permission_id']})"
                    ),
                    "High",
                    "Review the permission and remove it if it is not required.",
                )
            )

    return findings


def detect_previous_role_access(assignments):
    findings = []

    for assignment in assignments:
        if assignment["role_name"] != assignment["job_role"]:
            findings.append(
                create_finding(
                    assignment["employee_id"],
                    "DET-04",
                    "Employee has an assigned role that does not match their current job role.",
                    (
                        f"Current job role: {assignment['job_role']}; "
                        f"Assigned role: {assignment['role_name']}"
                    ),
                    "High",
                    "Verify the role change and review access retained from the previous role.",
                )
            )

    return findings


def detect_separation_of_duties(assignments):
    findings = []
    employee_permissions = {}

    for assignment in assignments:
        employee_id = assignment["employee_id"]
        permission_id = assignment["permission_id"]

        employee_permissions.setdefault(employee_id, set()).add(
            permission_id
        )

    for employee_id, permissions in employee_permissions.items():
        for permission_a, permission_b in SOD_CONFLICTS:
            if permission_a in permissions and permission_b in permissions:
                findings.append(
                    create_finding(
                        employee_id,
                        "DET-05",
                        "Employee has a conflicting combination of permissions.",
                        (
                            f"Conflicting permissions: "
                            f"{permission_a} and {permission_b}"
                        ),
                        "High",
                        "Review the conflicting access and enforce separation of duties.",
                    )
                )

    return findings


def run_risk_assessment():
    connection = get_connection()

    try:
        users = connection.execute(
            "SELECT * FROM users"
        ).fetchall()

        assignments = connection.execute(
            """
            SELECT
                a.employee_id,
                a.role_id,
                a.permission_id,
                u.job_role,
                r.role_name,
                p.permission_name,
                CASE
                    WHEN rp.role_id IS NOT NULL THEN 1
                    ELSE 0
                END AS is_approved
            FROM assignments a
            JOIN users u ON a.employee_id = u.employee_id
            JOIN roles r ON a.role_id = r.role_id
            JOIN permissions p ON a.permission_id = p.permission_id
            LEFT JOIN role_permissions rp
                ON a.role_id = rp.role_id
                AND a.permission_id = rp.permission_id
            """
        ).fetchall()

        findings = []

        findings.extend(detect_terminated_accounts(users))
        findings.extend(detect_inactive_accounts(users))
        findings.extend(detect_unapproved_permissions(assignments))
        findings.extend(detect_previous_role_access(assignments))
        findings.extend(detect_separation_of_duties(assignments))

        connection.executemany(
            """
            INSERT OR REPLACE INTO findings (
                finding_id,
                employee_id,
                rule_id,
                description,
                evidence,
                severity,
                recommended_action,
                review_status,
                created_at
            )
            VALUES (
                :finding_id,
                :employee_id,
                :rule_id,
                :description,
                :evidence,
                :severity,
                :recommended_action,
                :review_status,
                :created_at
            )
            """,
            findings,
        )

        connection.commit()

        return {
            "status": "success",
            "total_findings": len(findings),
            "rules_executed": 5,
        }

    finally:
        connection.close()
