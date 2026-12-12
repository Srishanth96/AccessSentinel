# AccessSentinel — Requirements

## 1. Purpose

AccessSentinel analyses identity and access data to identify accounts and permission assignments that may require review.

The initial release will operate on CSV files and use a defined set of IAM rules. It will not make changes to user accounts or permissions.

## 2. Input Data

The application will accept four CSV datasets:

- Users: employee ID, account status, department, job role, last login date and employment status.
- Roles: role ID, role name and department.
- Permissions: permission ID, permission name and description.
- Assignments: employee ID, role ID and assigned permission ID.

Input records must be validated before analysis begins.

## 3. Detection Requirements

| ID | Requirement |
|---|---|
| DET-01 | Identify active accounts belonging to employees whose employment status is terminated. |
| DET-02 | Identify active accounts with no login activity beyond a configurable inactivity threshold. |
| DET-03 | Identify permissions assigned to a user that are not included in their approved role permissions. |
| DET-04 | Identify users who retain permissions from a previous role after a role change. |
| DET-05 | Identify users who hold conflicting permissions defined in a Separation of Duties rule set. |

## 4. Data Validation

The application must:

- Check for required columns.
- Identify missing mandatory values.
- Detect duplicate employee and permission assignments.
- Validate account and employment status values.
- Validate dates and role references.
- Report invalid records instead of silently ignoring them.

## 5. Findings

Each finding must contain:

- A unique finding ID.
- The affected employee or account ID.
- The detection rule ID.
- A short description.
- Supporting evidence.
- A risk severity.
- A recommended review action.
- A review status.

Review statuses will initially include Open, Under Review and Resolved.

## 6. Risk Classification

Findings will be classified as Critical, High, Medium or Low using documented rules.

The risk engine must explain why a severity was assigned. Severity thresholds must be configurable rather than hidden in application code.

## 7. Reporting

The application must provide:

- A summary of findings by severity and detection category.
- A searchable list of findings.
- Details and evidence for individual findings.
- CSV export of findings.
- PDF export of an access review report.

## 8. Testing Requirements

Each detection rule must have tests covering:

- A record that should trigger the rule.
- A record that should not trigger the rule.
- Missing or invalid input data.
- Relevant boundary conditions.

## 9. Constraints

- The initial release will use synthetic data.
- SQLite will store findings and review information.
- No production identity provider integration is included.
- No automatic account disabling or permission removal is allowed.
- Findings are recommendations for human review, not proof of malicious activity.