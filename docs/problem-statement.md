# AccessSentinel

## Problem Statement

AccessSentinel is a small IAM access review tool for identifying risky or outdated access assignments in an organization.

### Background

In a growing organization, employee access changes over time. People move between departments, take on new responsibilities, or leave the company. Their accounts and permissions do not always get updated at the same time.

For example:
- An employee leaves, but their account remains active.
- An employee changes roles but keeps permissions from their previous role.
- An inactive account still has access to internal systems.
- A user receives administrative permissions that are not required for their job.
- One user can perform two actions that should be handled by separate people.

These issues can go unnoticed when access reviews are performed manually or infrequently.

### What AccessSentinel will do

The application will read user, role, permission and account activity data from CSV files. It will compare assigned access against defined role expectations and configured security rules.

For each detected issue, it will record:
- The affected account.
- The rule that was triggered.
- The data that supports the finding.
- The assigned risk level.
- A suggested action for review.

The purpose is to make access problems easier to identify and investigate, not to automatically make access decisions.

### Initial Scope

The first version will cover:

1. Orphaned accounts
2. Dormant accounts
3. Excessive privileges
4. Access drift after role changes
5. Separation of Duties conflicts

The application will also support data validation, risk classification, findings review and report export.

### Assumptions and Limitations

- The initial dataset will be synthetic.
- Role permissions and security rules will be explicitly defined.
- Inactivity thresholds will be configurable.
- Detection results may include false positives and require human verification.
- The initial version will not connect to live Active Directory, Entra ID or other production identity providers.
- The application will not automatically disable accounts or remove permissions.

### Intended Result

A working prototype that demonstrates how an organization can review identity and permission data, identify potential access risks, and retain evidence for follow-up and auditing.