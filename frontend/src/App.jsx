
import { useEffect, useState } from "react";
import "./App.css";

const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

const DATASETS = [
  {
    value: "users",
    label: "Users",
    description: "Employee accounts, departments and employment status.",
    columns: "employee_id, account_status, department, job_role, last_login, employment_status",
  },
  {
    value: "roles",
    label: "Roles",
    description: "Organization roles and their departments.",
    columns: "role_id, role_name, department",
  },
  {
    value: "permissions",
    label: "Permissions",
    description: "Available permissions and their descriptions.",
    columns: "permission_id, permission_name, description",
  },
  {
    value: "role_permissions",
    label: "Role permissions",
    description: "Permissions approved for each role.",
    columns: "role_id, permission_id",
  },
  {
    value: "assignments",
    label: "Assignments",
    description: "Permissions currently assigned to employees.",
    columns: "employee_id, role_id, permission_id",
  },
];

const DEMO_DATA_URL = `${import.meta.env.BASE_URL}demo-data/`;

const STATUS_OPTIONS = ["Open", "Under Review", "Resolved"];

function App() {
  const [page, setPage] = useState("Dashboard");
  const [summary, setSummary] = useState(null);
  const [findings, setFindings] = useState([]);
  const [apiStatus, setApiStatus] = useState("connecting");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  const [search, setSearch] = useState("");
  const [severityFilter, setSeverityFilter] = useState("All");
  const [statusFilter, setStatusFilter] = useState("All");

  const [dataset, setDataset] = useState("users");
  const [selectedFile, setSelectedFile] = useState(null);

  const apiReady = apiStatus === "connected";
  const loading = apiStatus === "connecting";

  async function loadDashboard() {
    setApiStatus("connecting");
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 90000);

    try {
      setError("");

      const [summaryResponse, findingsResponse] = await Promise.all([
        fetch(`${API_URL}/api/dashboard/summary`, { signal: controller.signal }),
        fetch(`${API_URL}/api/findings`, { signal: controller.signal }),
      ]);

      if (!summaryResponse.ok || !findingsResponse.ok) {
        throw new Error("Unable to load dashboard data.");
      }

      const summaryData = await summaryResponse.json();
      const findingsData = await findingsResponse.json();

      setSummary(summaryData);
      setFindings(findingsData.findings || []);
      setApiStatus("connected");
    } catch {
      setApiStatus("offline");
    } finally {
      controller.abort();
      clearTimeout(timeout);
    }
  }

  useEffect(() => {
    // Let the initial workspace render before requesting live data.
    const timer = setTimeout(() => loadDashboard(), 0);
    return () => clearTimeout(timer);
  }, []);

  async function updateStatus(findingId, status) {
    try {
      setError("");

      const response = await fetch(
        `${API_URL}/api/findings/${findingId}/status`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ review_status: status }),
        }
      );

      if (!response.ok) {
        throw new Error("Status update failed.");
      }

      setNotice("Finding review status updated.");
      await loadDashboard();
    } catch {
      setError("Unable to update the finding status.");
    }
  }

  async function uploadDataset(event) {
    event.preventDefault();

    if (!selectedFile) {
      setError("Please select a CSV file before uploading.");
      return;
    }

    if (!selectedFile.name.toLowerCase().endsWith(".csv")) {
      setError("Only CSV files are supported.");
      return;
    }

    setBusy(true);
    setError("");
    setNotice("");

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(
        `${API_URL}/api/import/${dataset}`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          result.detail || "The dataset could not be imported."
        );
      }

      setNotice(
        `${result.records_imported} records imported successfully into ${dataset.replaceAll("_", " ")}.`
      );
      setSelectedFile(null);

      const fileInput = document.getElementById("dataset-file");
      if (fileInput) fileInput.value = "";

      await loadDashboard();
    } catch (uploadError) {
      setError(uploadError.message || "Dataset upload failed.");
    } finally {
      setBusy(false);
    }
  }

  async function runAssessment() {
    setBusy(true);
    setError("");
    setNotice("");

    try {
      const response = await fetch(`${API_URL}/api/assessment/run`, {
        method: "POST",
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          result.detail || "Risk assessment could not be completed."
        );
      }

      await loadDashboard();

      setNotice(
        `Assessment completed successfully. ${result.total_findings ?? 0} findings detected using ${result.rules_executed ?? 5} rules.`
      );

      setPage("Dashboard");
    } catch (assessmentError) {
      setError(
        assessmentError.message || "Risk assessment could not be completed."
      );
    } finally {
      setBusy(false);
    }
  }

  const severityClass = (severity) =>
    `severity severity-${String(severity || "low").toLowerCase()}`;

  const filteredFindings = findings.filter((finding) => {
    const searchText = search.toLowerCase();

    const searchableText = [
      finding.employee_id,
      finding.rule_id,
      finding.description,
      finding.evidence,
    ]
      .map((value) => String(value || "").toLowerCase())
      .join(" ");

    const matchesSearch = searchableText.includes(searchText);
    const matchesSeverity =
      severityFilter === "All" || finding.severity === severityFilter;
    const matchesStatus =
      statusFilter === "All" || finding.review_status === statusFilter;

    return matchesSearch && matchesSeverity && matchesStatus;
  });

  function FindingsTable({ items }) {
    if (!apiReady) {
      return (
        <div className="empty-state">
          <h3>{loading ? "Connecting to the backend…" : "Findings unavailable"}</h3>
          <p>Live findings will appear once the backend is connected.</p>
        </div>
      );
    }
    if (items.length === 0) {
      return (
        <div className="empty-state">
          <div className="empty-icon">✓</div>
          <h3>No findings to display</h3>
          <p>There are no matching access risks in this view.</p>
        </div>
      );
    }

    return (
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Employee</th>
              <th>Rule</th>
              <th>Description and evidence</th>
              <th>Severity</th>
              <th>Status</th>
              <th>Update review</th>
            </tr>
          </thead>
          <tbody>
            {items.map((finding) => (
              <tr key={finding.finding_id}>
                <td className="employee-id">{finding.employee_id}</td>
                <td>
                  <span className="rule-code">{finding.rule_id}</span>
                </td>
                <td className="description-cell">
                  <strong>{finding.description}</strong>
                  <small>{finding.evidence}</small>
                  {finding.recommended_action && (
                    <span className="recommended-action">
                      Recommended: {finding.recommended_action}
                    </span>
                  )}
                </td>
                <td>
                  <span className={severityClass(finding.severity)}>
                    {finding.severity}
                  </span>
                </td>
                <td>{finding.review_status}</td>
                <td>
                  <select
                    value={finding.review_status}
                    onChange={(event) =>
                      updateStatus(finding.finding_id, event.target.value)
                    }
                    disabled={!apiReady || busy}
                    aria-label={`Update status for ${finding.employee_id}`}
                  >
                    {STATUS_OPTIONS.map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  function renderDashboard() {
    return (
      <>
        <section className="welcome-section">
          <div>
            <span className="section-kicker">ORGANIZATION SECURITY</span>
            <h2>Security Overview</h2>
            <p>
              Monitor identity risks, review access assignments and track
              security findings across your organization.
            </p>
          </div>
          <div className="shield-icon">◇</div>
        </section>

        <section className="quick-actions demo-banner" aria-label="Sample dataset">
          <div>
            <span className="section-kicker">TRY THE DEMO</span>
            <h3>Explore AccessSentinel with fictional IAM data</h3>
            <p>Download the five ready-to-import CSV files and discover realistic access risks.</p>
          </div>
          <button className="primary-button" onClick={() => setPage("Data Import")}>
            Try sample dataset →
          </button>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-topline">
              <p>Total findings</p>
              <span className="stat-symbol">▤</span>
            </div>
            <h2>{apiReady ? (summary?.total_findings ?? "—") : "—"}</h2>
            <span>Identified access risks</span>
          </div>

          <div className="stat-card critical-card">
            <div className="stat-topline">
              <p>Critical</p>
              <span className="stat-symbol">!</span>
            </div>
            <h2>{apiReady ? (summary?.by_severity?.Critical ?? 0) : "—"}</h2>
            <span>Immediate attention</span>
          </div>

          <div className="stat-card high-card">
            <div className="stat-topline">
              <p>High</p>
              <span className="stat-symbol">↑</span>
            </div>
            <h2>{apiReady ? (summary?.by_severity?.High ?? 0) : "—"}</h2>
            <span>Priority review</span>
          </div>

          <div className="stat-card medium-card">
            <div className="stat-topline">
              <p>Medium</p>
              <span className="stat-symbol">○</span>
            </div>
            <h2>{apiReady ? (summary?.by_severity?.Medium ?? 0) : "—"}</h2>
            <span>Review recommended</span>
          </div>

          <div className="stat-card low-card">
            <div className="stat-topline">
              <p>Low</p>
              <span className="stat-symbol">↓</span>
            </div>
            <h2>{apiReady ? (summary?.by_severity?.Low ?? 0) : "—"}</h2>
            <span>Informational risks</span>
          </div>
        </section>

        <section className="findings-section">
          <div className="section-heading">
            <div>
              <h2>Recent security findings</h2>
              <p>Review the latest detected access risks.</p>
            </div>
            <button
              className="text-button"
              onClick={() => setPage("Access Findings")}
            >
              View all findings →
            </button>
          </div>

          <FindingsTable items={findings.slice(0, 5)} />
        </section>

        <section className="quick-actions">
          <div>
            <h3>Need to update your access data?</h3>
            <p>Import the latest organization datasets before running an assessment.</p>
          </div>
          <button className="primary-button" onClick={() => setPage("Data Import")}>
            Open Data Import
          </button>
        </section>
      </>
    );
  }

  function renderFindings() {
    return (
      <section className="findings-section">
        <div className="section-heading">
          <div>
            <h2>Access findings</h2>
            <p>Search, filter and manage detected access risks.</p>
          </div>
          <span className="finding-count">
            {apiReady ? `${filteredFindings.length} of ${findings.length} findings` : "Findings unavailable"}
          </span>
        </div>

        <div className="filter-bar">
          <input
            type="search"
            placeholder="Search employee, rule or description..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />

          <select
            value={severityFilter}
            onChange={(event) => setSeverityFilter(event.target.value)}
            aria-label="Filter by severity"
          >
            <option value="All">All severities</option>
            <option value="Critical">Critical</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>

          <select
            value={statusFilter}
            onChange={(event) => setStatusFilter(event.target.value)}
            aria-label="Filter by review status"
          >
            <option value="All">All statuses</option>
            {STATUS_OPTIONS.map((status) => (
              <option key={status} value={status}>
                {status}
              </option>
            ))}
          </select>
        </div>

        <FindingsTable items={filteredFindings} />
      </section>
    );
  }

  function renderImport() {
    const selectedDataset = DATASETS.find(
      (item) => item.value === dataset
    );

    return (
      <section className="import-layout">
        <div className="assessment-card demo-dataset-card">
          <div>
            <span className="section-kicker">SAMPLE DATASET</span>
            <h2>Try a real access review scenario</h2>
            <p>Download five fictional CSV files, then import each file in the order shown below.</p>
            <p className="demo-safety-note">This is a shared demo workspace. Never upload real employee or confidential data.</p>
          </div>
          <a
            className="primary-button"
            href={`${DEMO_DATA_URL}accesssentinel-sample-data.zip`}
            download="accesssentinel-sample-data.zip"
          >
            Download sample data (ZIP)
          </a>
        </div>
        <div className="import-card">
          <div className="section-heading">
            <div>
              <h2>Import organization data</h2>
              <p>
                Upload the CSV datasets used by the IAM risk assessment engine.
              </p>
            </div>
          </div>

          <form onSubmit={uploadDataset} className="import-form">
            <label htmlFor="dataset-select">Dataset type</label>
            <select
              id="dataset-select"
              value={dataset}
              onChange={(event) => {
                setDataset(event.target.value);
                setSelectedFile(null);
              }}
            >
              {DATASETS.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </select>

            <div className="dataset-description">
              <strong>{selectedDataset.label}</strong>
              <p>{selectedDataset.description}</p>
            </div>

            <label htmlFor="dataset-file">Select CSV file</label>
            <input
              id="dataset-file"
              type="file"
              accept=".csv,text/csv"
              onChange={(event) =>
                setSelectedFile(event.target.files?.[0] || null)
              }
            />

            {selectedFile && (
              <div className="selected-file">
                <span>Selected file</span>
                <strong>{selectedFile.name}</strong>
                <small>{(selectedFile.size / 1024).toFixed(1)} KB</small>
              </div>
            )}

            <button
              type="submit"
              className="primary-button"
              disabled={!apiReady || busy || !selectedFile}
            >
              {busy ? "Please wait..." : "Upload dataset"}
            </button>
          </form>
        </div>

        <div className="import-card dataset-guide">
          <h2>Required datasets</h2>
          <p className="guide-intro">
            Import all five datasets. Use the correct CSV headers for each file.
          </p>

          <div className="dataset-list">
            {DATASETS.map((item, index) => (
              <div className="dataset-item" key={item.value}>
                <span className="dataset-number">{index + 1}</span>
                <div className="dataset-item-details">
                  <strong>{item.label}</strong>
                  <small>{item.columns}</small>
                  <a className="sample-file-link" href={`${DEMO_DATA_URL}${item.value}.csv`} download={`${item.value}.csv`}>
                    Download {item.value}.csv
                  </a>
                </div>
              </div>
            ))}
          </div>

          <div className="import-warning">
            <strong>Important</strong>
            <p>
              Import related records in this order: Users, Roles, Permissions,
              Role permissions, then Assignments. This helps satisfy database
              references.
            </p>
          </div>
        </div>

        <div className="assessment-card">
          <div>
            <span className="section-kicker">NEXT STEP</span>
            <h2>Run IAM risk assessment</h2>
            <p>
              Analyze imported data using five detection rules and generate
              findings for review.
            </p>
          </div>
          <button
            className="primary-button assessment-button"
            onClick={runAssessment}
            disabled={!apiReady || busy}
          >
            {busy ? "Processing..." : "Run assessment →"}
          </button>
        </div>
      </section>
    );
  }

  function renderReports() {
    return (
      <section className="findings-section reports-section">
        <div className="section-heading">
          <div>
            <h2>Security reports</h2>
            <p>Export your current IAM security findings.</p>
          </div>
        </div>

        <div className="report-grid">
          <div className="report-card">
            <div className="report-icon">CSV</div>
            <h3>CSV findings report</h3>
            <p>
              Download findings as a spreadsheet-friendly CSV file, including
              severity, evidence and review status.
            </p>
            <a
              className="report-button"
              href={apiReady ? `${API_URL}/api/reports/findings.csv` : undefined}
              aria-disabled={!apiReady}
            >
              Download CSV
            </a>
          </div>

          <div className="report-card">
            <div className="report-icon pdf-icon">PDF</div>
            <h3>PDF findings report</h3>
            <p>
              Download a formatted report containing detected risks, evidence
              and recommended actions.
            </p>
            <a
              className="report-button"
              href={apiReady ? `${API_URL}/api/reports/findings.pdf` : undefined}
              aria-disabled={!apiReady}
            >
              Download PDF
            </a>
          </div>
        </div>

        <div className="report-note">
          <strong>Report information</strong>
          <p>
            Reports are generated from the findings currently stored in the
            AccessSentinel database.
          </p>
          <p>Total findings: {apiReady ? findings.length : "—"}</p>
        </div>
      </section>
    );
  }

  const navigation = [
    { label: "Dashboard", icon: "▦" },
    { label: "Data Import", icon: "⇧" },
    { label: "Access Findings", icon: "◈" },
    { label: "Reports", icon: "▤" },
  ];

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">A</div>
          <span>AccessSentinel</span>
        </div>

        <p className="nav-label">WORKSPACE</p>

        <nav className="navigation">
          {navigation.map((item) => (
            <button
              key={item.label}
              className={`nav-item ${page === item.label ? "active" : ""}`}
              onClick={() => {
                setPage(item.label);
                setError("");
                setNotice("");
              }}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-footer">
          <span className={`status-dot ${apiStatus}`} />
          <span>API monitoring</span>
          <span className="online-label" aria-live="polite">
            {loading ? "Connecting…" : apiReady ? "Connected" : "Offline"}
          </span>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">IDENTITY & ACCESS MANAGEMENT</p>
            <h1>{page}</h1>
          </div>

          <button
            className="refresh-button"
            onClick={() => loadDashboard()}
            disabled={busy || loading}
          >
            ↻ Refresh
          </button>
        </header>

        {!apiReady && (
          <div className="connection-banner" role="status">
            <div>
              <strong>{loading ? "Connecting to the backend" : "Backend unavailable"}</strong>
              <p>
                {loading
                  ? "The hosted API may take up to a minute to start. You can explore the workspace and download sample data while it connects."
                  : "Sample downloads are available. Live findings, uploads and reports require the API. Select Refresh to try again."}
              </p>
            </div>
          </div>
        )}

        {error && (
          <div className="error-banner" role="alert">
            <strong>Attention:</strong> {error}
            <button onClick={() => setError("")} aria-label="Dismiss error">
              ×
            </button>
          </div>
        )}

        {notice && (
          <div className="success-banner" role="status">
            <strong>Success:</strong> {notice}
            <button onClick={() => setNotice("")} aria-label="Dismiss message">
              ×
            </button>
          </div>
        )}

        {page === "Dashboard" && renderDashboard()}
        {page === "Data Import" && renderImport()}
        {page === "Access Findings" && renderFindings()}
        {page === "Reports" && renderReports()}

        <footer className="footer">
          AccessSentinel · IAM Security Review Tool
          <span>Version 1.0</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
