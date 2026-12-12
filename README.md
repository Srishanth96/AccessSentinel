# AccessSentinel

### IAM Security Review Tool

**Live Application:** https://access-sentinel-xi.vercel.app/

**Backend API:** https://accesssentinel-api.onrender.com/

AccessSentinel is a web-based Identity and Access Management (IAM) security review tool that identifies access-related risks in employee accounts, roles, and permissions. It supports automated risk assessments and security review workflows.

Built using React, Vite, FastAPI, and SQLite.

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

![AccessSentinel Dashboard](https://github.com/Srishanth96/AccessSentinel/raw/main/docs/screenshots/dashboard.jpeg)

## Detection Rules

| Rule ID | Description |
|---|---|
| DET-01 | Active account associated with a terminated employee |
| DET-02 | Inactive account with extended inactivity |
| DET-03 | Permission not approved for the assigned role |
| DET-04 | Mismatch between employee job role and assigned role |
| DET-05 | Conflicting permissions |

## Security References

Detection rules are informed by NIST SP 800-53 access-control principles:

- **AC-2** – Account Management
- **AC-3** – Access Enforcement
- **AC-5** – Separation of Duties
- **AC-6** – Least Privilege

The application uses fictional sample data for demonstration.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| Testing | Pytest |
| Version Control | Git and GitHub |

## Project Structure

```text
AccessSentinel/
├── data/
│   └── sample/
├── docs/
│   └── screenshots/
├── frontend/
├── src/
│   └── accesssentinel/
├── tests/
├── requirements.txt
└── README.md
```

## Running the Project Locally

### Prerequisites

- Python 3
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Srishanth96/AccessSentinel.git
cd AccessSentinel
```

### 2. Set up and start the backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn accesssentinel.main:app --reload --app-dir src
```

Backend API documentation:

http://127.0.0.1:8000/docs

### 3. Set up and start the frontend

Open another terminal from the project directory:

```bash
cd AccessSentinel/frontend
npm install
npm run dev
```

Open the local frontend URL shown in the terminal.

## Sample Data

Sample CSV datasets are available in `data/sample/`:

- `users.csv`
- `roles.csv`
- `permissions.csv`
- `assignments.csv`
- `role_permissions.csv`

Import the datasets through the application before running the assessment.

## Running Tests

From the project root:

```bash
PYTHONPATH=src .venv/bin/python -m pytest tests/ -q
```

## Production Build

From the project root:

```bash
cd frontend
npm run build
```

## Project Status

AccessSentinel is an academic portfolio project developed to demonstrate IAM fundamentals, access review workflows, and basic automated access risk detection.

It uses fictional sample data and is intended for demonstration and learning purposes.

## Author

**Srishanth Kurakula**

B.Tech – Computer Science and Engineering (AI & ML)

**GitHub:** https://github.com/Srishanth96/AccessSentinel

**Live Project:** https://access-sentinel-xi.vercel.app/
