# AccessSentinel


## Live Demo

**Live Application:** https://access-sentinel-xi.vercel.app/

**Backend API:** https://accesssentinel-api.onrender.com/

## Project Overview

AccessSentinel is an Identity and Access Management (IAM) security review tool that identifies access risks, evaluates user-role assignments, and supports security review workflows.

Built using React, Vite, FastAPI, and SQLite.

## Security References

Detection rules are informed by NIST SP 800-53 access-control principles:

- AC-2 – Account Management
- AC-3 – Access Enforcement
- AC-5 – Separation of Duties
- AC-6 – Least Privilege

The application uses fictional sample data for demonstration.


### IAM Security Review Tool

AccessSentinel is a web-based Identity and Access Management (IAM) security review tool that helps identify access-related risks in employee accounts, roles, and permissions.

## Features


- Import IAM data using CSV files.
- Run automated access risk assessments.
- Identify security findings using predefined detection rules.
- View findings by severity and review status.
- Search and filter access findings.
- Update finding review statuses.
- View dashboard statistics.
- Export findings as CSV and PDF reports.
## Application Preview

![AccessSentinel Dashboard](docs/screenshots/dashboard.jpeg)


## Detection Rules

| Rule ID | Description |
|---|---|
| DET-01 | Active account associated with a terminated employee |
| DET-02 | Inactive account with extended inactivity |
| DET-03 | Permission not approved for the assigned role |
| DET-04 | Mismatch between employee job role and assigned role |
| DET-05 | Conflicting permissions |

## Technology Stack

**Frontend:** React, Vite, JavaScript, CSS

**Backend:** Python, FastAPI

**Database:** SQLite

**Testing:** Pytest

**Version Control:** Git and GitHub

## Project Structure

```text
AccessSentinel/
├── data/
│   └── sample/
├── docs/
├── frontend/
├── src/
│   └── accesssentinel/
├── tests/
├── requirements.txt
└── README.md
```

## Running the Project Locally

### 1. Clone the repository

```bash
git clone https://github.com/Srishanth96/AccessSentinel.git
cd AccessSentinel
```

### 2. Start the backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn accesssentinel.main:app --reload --app-dir src
```

Backend API documentation:

http://127.0.0.1:8000/docs

### 3. Start the frontend

Open another terminal:

```bash
cd AccessSentinel/frontend
npm install
npm run dev
```

Open the local frontend URL shown in the terminal.

## Sample Data

Sample CSV datasets are available in `data/sample/`:

- users.csv
- roles.csv
- permissions.csv
- assignments.csv
- role_permissions.csv

Import the datasets through the application before running the assessment.

## Running Tests

From the project root:

```bash
PYTHONPATH=src .venv/bin/python -m pytest tests/ -q
```

## Production Build

From the frontend directory:

```bash
npm run build
```

## Project Status

This is an academic portfolio project developed to demonstrate IAM fundamentals, access review workflows, and basic automated access risk detection.

## Author

**Srishanth Kurakula**

B.Tech – Computer Science and Engineering (AI & ML)

[GitHub Repository](https://github.com/Srishanth96/AccessSentinel)
