
import csv
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from accesssentinel.core.database import get_connection


def get_all_findings():
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                finding_id,
                employee_id,
                rule_id,
                description,
                evidence,
                severity,
                recommended_action,
                review_status,
                created_at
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

        return [dict(row) for row in rows]

    finally:
        connection.close()


def generate_csv_report():
    findings = get_all_findings()

    output = io.StringIO()

    columns = [
        "finding_id",
        "employee_id",
        "rule_id",
        "description",
        "evidence",
        "severity",
        "recommended_action",
        "review_status",
        "created_at",
    ]

    writer = csv.DictWriter(output, fieldnames=columns)
    writer.writeheader()
    writer.writerows(findings)

    return output.getvalue().encode("utf-8-sig")


def generate_pdf_report():
    findings = get_all_findings()

    output = io.BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=landscape(A4),
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph(
            "AccessSentinel - IAM Security Findings Report",
            styles["Title"],
        )
    )

    elements.append(Spacer(1, 8 * mm))

    elements.append(
        Paragraph(f"Total findings: {len(findings)}", styles["Normal"])
    )

    elements.append(Spacer(1, 6 * mm))

    headers = [
        "Employee",
        "Rule",
        "Description",
        "Severity",
        "Evidence",
        "Recommended Action",
        "Review Status",
    ]

    data = [headers]

    for finding in findings:
        data.append([
            finding["employee_id"],
            finding["rule_id"],
            Paragraph(finding["description"], styles["BodyText"]),
            finding["severity"],
            Paragraph(finding["evidence"], styles["BodyText"]),
            Paragraph(finding["recommended_action"], styles["BodyText"]),
            finding["review_status"],
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[
            20 * mm,
            17 * mm,
            43 * mm,
            20 * mm,
            48 * mm,
            48 * mm,
            25 * mm,
        ],
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263746")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("LEADING", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#EEF2F5")]),
            ("PADDING", (0, 0), (-1, -1), 5),
        ])
    )

    elements.append(table)

    document.build(elements)

    return output.getvalue()
