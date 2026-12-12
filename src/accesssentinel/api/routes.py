
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel

from accesssentinel.core.database import get_connection
from accesssentinel.services.csv_importer import import_csv
from accesssentinel.services.risk_engine import run_risk_assessment
from accesssentinel.services.report_service import (
    generate_csv_report,
    generate_pdf_report,
)

router = APIRouter(prefix="/api", tags=["AccessSentinel"])

ALLOWED_DATASETS = {
    "users",
    "roles",
    "permissions",
    "assignments",
    "role_permissions",
}

ALLOWED_REVIEW_STATUSES = {
    "Open",
    "Under Review",
    "Resolved",
}

SEVERITIES = ["Critical", "High", "Medium", "Low"]


class ReviewStatusUpdate(BaseModel):
    review_status: str


@router.post("/import/{dataset_name}")
async def upload_dataset(dataset_name: str, file: UploadFile = File(...)):
    if dataset_name not in ALLOWED_DATASETS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported dataset name.",
        )

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file.",
        )

    temp_path = Path("data") / f"upload_{dataset_name}.csv"
    temp_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        content = await file.read()
        temp_path.write_bytes(content)
        return import_csv(dataset_name, temp_path)

    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    finally:
        await file.close()
        if temp_path.exists():
            temp_path.unlink()


@router.post("/assessment/run")
def run_assessment():
    try:
        return run_risk_assessment()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Risk assessment failed.",
        ) from error


@router.get("/findings")
def get_findings():
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT *
            FROM findings
            ORDER BY
                CASE severity
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                    ELSE 5
                END,
                created_at DESC
            """
        ).fetchall()

        return {
            "total_findings": len(rows),
            "findings": [dict(row) for row in rows],
        }

    finally:
        connection.close()


@router.patch("/findings/{finding_id}/status")
def update_finding_status(
    finding_id: str,
    update: ReviewStatusUpdate,
):
    if update.review_status not in ALLOWED_REVIEW_STATUSES:
        raise HTTPException(
            status_code=400,
            detail="Invalid review status.",
        )

    connection = get_connection()

    try:
        result = connection.execute(
            """
            UPDATE findings
            SET review_status = ?
            WHERE finding_id = ?
            """,
            (update.review_status, finding_id),
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Finding not found.",
            )

        connection.commit()

        return {
            "status": "success",
            "finding_id": finding_id,
            "review_status": update.review_status,
        }

    finally:
        connection.close()


@router.get("/dashboard/summary")
def get_dashboard_summary():
    connection = get_connection()

    try:
        total = connection.execute(
            "SELECT COUNT(*) FROM findings"
        ).fetchone()[0]

        severity_rows = connection.execute(
            """
            SELECT severity, COUNT(*) AS count
            FROM findings
            GROUP BY severity
            """
        ).fetchall()

        status_rows = connection.execute(
            """
            SELECT review_status, COUNT(*) AS count
            FROM findings
            GROUP BY review_status
            """
        ).fetchall()

        severity_counts = {severity: 0 for severity in SEVERITIES}
        severity_counts.update({
            row["severity"]: row["count"]
            for row in severity_rows
        })

        status_counts = {
            "Open": 0,
            "Under Review": 0,
            "Resolved": 0,
        }
        status_counts.update({
            row["review_status"]: row["count"]
            for row in status_rows
        })

        return {
            "total_findings": total,
            "by_severity": severity_counts,
            "by_review_status": status_counts,
        }

    finally:
        connection.close()


@router.get("/reports/findings.csv")
def download_csv_report():
    content = generate_csv_report()

    return Response(
        content=content,
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="accesssentinel-findings.csv"'
        },
    )


@router.get("/reports/findings.pdf")
def download_pdf_report():
    content = generate_pdf_report()

    return Response(
        content=content,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="accesssentinel-findings.pdf"'
        },
    )
