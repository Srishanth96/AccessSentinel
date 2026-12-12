
from datetime import date, timedelta

from accesssentinel.services.risk_engine import (
    detect_terminated_accounts,
    detect_inactive_accounts,
    detect_unapproved_permissions,
    detect_previous_role_access,
    detect_separation_of_duties,
)


def test_detect_terminated_account():
    users = [
        {
            "employee_id": "E001",
            "employment_status": "Terminated",
            "account_status": "Active",
        }
    ]

    findings = detect_terminated_accounts(users)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "DET-01"
    assert findings[0]["severity"] == "Critical"


def test_no_finding_for_disabled_terminated_account():
    users = [
        {
            "employee_id": "E001",
            "employment_status": "Terminated",
            "account_status": "Disabled",
        }
    ]

    assert detect_terminated_accounts(users) == []


def test_detect_inactive_account():
    old_login = (date.today() - timedelta(days=120)).isoformat()

    users = [
        {
            "employee_id": "E002",
            "account_status": "Active",
            "last_login": old_login,
        }
    ]

    findings = detect_inactive_accounts(users)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "DET-02"


def test_no_finding_for_recent_login():
    recent_login = (date.today() - timedelta(days=30)).isoformat()

    users = [
        {
            "employee_id": "E003",
            "account_status": "Active",
            "last_login": recent_login,
        }
    ]

    assert detect_inactive_accounts(users) == []


def test_detect_unapproved_permission():
    assignments = [
        {
            "employee_id": "E004",
            "is_approved": 0,
            "role_name": "Developer",
            "permission_name": "Database Administration",
            "permission_id": "P009",
        }
    ]

    findings = detect_unapproved_permissions(assignments)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "DET-03"


def test_no_finding_for_approved_permission():
    assignments = [
        {
            "employee_id": "E005",
            "is_approved": 1,
            "role_name": "Accountant",
            "permission_name": "Financial Reports",
            "permission_id": "P002",
        }
    ]

    assert detect_unapproved_permissions(assignments) == []


def test_detect_role_mismatch():
    assignments = [
        {
            "employee_id": "E006",
            "role_name": "Developer",
            "job_role": "Security Analyst",
        }
    ]

    findings = detect_previous_role_access(assignments)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "DET-04"


def test_no_finding_for_matching_role():
    assignments = [
        {
            "employee_id": "E007",
            "role_name": "Developer",
            "job_role": "Developer",
        }
    ]

    assert detect_previous_role_access(assignments) == []


def test_detect_separation_of_duties_conflict():
    assignments = [
        {
            "employee_id": "E008",
            "permission_id": "P001",
        },
        {
            "employee_id": "E008",
            "permission_id": "P010",
        },
    ]

    findings = detect_separation_of_duties(assignments)

    assert len(findings) == 1
    assert findings[0]["rule_id"] == "DET-05"
    assert findings[0]["severity"] == "High"


def test_no_separation_of_duties_conflict():
    assignments = [
        {
            "employee_id": "E009",
            "permission_id": "P001",
        },
        {
            "employee_id": "E009",
            "permission_id": "P002",
        },
    ]

    assert detect_separation_of_duties(assignments) == []
