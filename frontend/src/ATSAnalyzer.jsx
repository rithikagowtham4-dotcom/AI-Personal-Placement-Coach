import { authFetch } from "./auth";
import { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000";

const card = {
  background: "#ffffff",
  border: "1px solid #e2e8f0",
  borderRadius: "16px",
  padding: "22px",
  marginTop: "20px",
};

const button = {
  background: "#2563eb",
  color: "#ffffff",
  border: "none",
  borderRadius: "8px",
  padding: "12px 20px",
  cursor: "pointer",
  fontWeight: "600",
};

const secondaryButton = {
  ...button,
  background: "#eef2ff",
  color: "#4338ca",
};

const textarea = {
  width: "100%",
  minHeight: "120px",
  padding: "12px",
  border: "1px solid #cbd5e1",
  borderRadius: "8px",
  boxSizing: "border-box",
  resize: "vertical",
};

const scoreBox = {
  background: "#eff6ff",
  borderRadius: "12px",
  padding: "20px",
  textAlign: "center",
};

const section = { marginTop: "22px" };

function formatLabel(value) {
  return String(value)
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function formatScore(value) {
  const score =
    typeof value === "object" && value !== null
      ? value.score
      : value;

  if (score === null || score === undefined) return "N/A";

  const number = Number(score);
  return Number.isFinite(number) ? number.toFixed(2) : "N/A";
}

function formatDate(value) {
  if (!value) return "Date unavailable";

  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? "Date unavailable"
    : date.toLocaleString();
}

function TextList({ items, emptyMessage }) {
  if (!Array.isArray(items) || items.length === 0) {
    return <p>{emptyMessage}</p>;
  }

  return (
    <ul style={{ paddingLeft: "22px", lineHeight: "1.8" }}>
      {items.map((item, index) => (
        <li key={index}>
          {typeof item === "object"
            ? JSON.stringify(item)
            : item}
        </li>
      ))}
    </ul>
  );
}

async function readResponse(response) {
  const data = await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Request failed."
    );
  }

  return data;
}

export default function ATSAnalyzer({
  resumeId,
  targetRole,
  studentId,
}) {
  const [jobDescription, setJobDescription] = useState("");
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);

  const [loading, setLoading] = useState(false);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [openingId, setOpeningId] = useState(null);

  const [error, setError] = useState("");
  const [historyError, setHistoryError] = useState("");

  useEffect(() => {
    if (!studentId) return;

    const controller = new AbortController();

    async function loadHistory() {
      setHistoryLoading(true);
      setHistoryError("");

      try {
        const response = await authFetch(
          `${API}/ats/history/${studentId}`,
          { signal: controller.signal }
        );

        const data = await readResponse(response);

        if (!Array.isArray(data.reports)) {
          throw new Error("Invalid history response.");
        }

        setHistory(data.reports);
      } catch (err) {
        if (err.name !== "AbortError") {
          setHistoryError(
            err.message || "Unable to load history."
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setHistoryLoading(false);
        }
      }
    }

    loadHistory();

    return () => controller.abort();
  }, [studentId]);

  async function refreshHistory() {
    const response = await authFetch(
      `${API}/ats/history/${studentId}`
    );

    const data = await readResponse(response);

    if (!Array.isArray(data.reports)) {
      throw new Error("Invalid history response.");
    }

    setHistory(data.reports);
  }

  async function analyzeResume() {
    if (!resumeId || !targetRole) {
      setError("Upload a resume and select a target role first.");
      return;
    }

    setLoading(true);
    setError("");
    setHistoryError("");

    try {
      const response = await authFetch(
        `${API}/ats/analyze/${resumeId}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            target_role: targetRole,
            job_description: jobDescription.trim() || null,
          }),
        }
      );

      const data = await readResponse(response);

      setReport(data);

      try {
        await refreshHistory();
      } catch {
        setHistoryError(
          "Analysis was saved, but history could not be refreshed."
        );
      }
    } catch (err) {
      setError(err.message || "Unable to analyze resume.");
    } finally {
      setLoading(false);
    }
  }

  async function openReport(analysisId) {
    setOpeningId(analysisId);
    setError("");

    try {
      const response = await authFetch(
        `${API}/ats/report/${analysisId}`
      );

      const data = await readResponse(response);

      setReport(data);
    } catch (err) {
      setError(err.message || "Unable to open report.");
    } finally {
      setOpeningId(null);
    }
  }

  const categoryScores = report?.category_scores || {};

  return (
    <section style={card}>
      <h2>AI Resume ATS Analyzer</h2>

      <p>
        Analyze your resume for ATS-style readability,
        role alignment, skill coverage and improvements.
      </p>

      <p>
        <strong>Target Role:</strong> {targetRole}
      </p>

      {resumeId ? (
        <>
          <p>
            <strong>Uploaded Resume ID:</strong> {resumeId}
          </p>

          <label htmlFor="ats-job-description">
            <strong>Job Description (Optional)</strong>
          </label>

          <textarea
            id="ats-job-description"
            style={{
              ...textarea,
              display: "block",
              marginTop: "10px",
            }}
            placeholder="Paste a job description for more specific analysis..."
            value={jobDescription}
            maxLength={12000}
            onChange={(event) =>
              setJobDescription(event.target.value)
            }
          />

          <p style={{ fontSize: "13px", color: "#64748b" }}>
            {jobDescription.length}/12000 characters
          </p>

          <button
            style={{
              ...button,
              opacity: loading ? 0.6 : 1,
            }}
            onClick={analyzeResume}
            disabled={loading}
          >
            {loading
              ? "Analyzing Resume..."
              : "Analyze Resume"}
          </button>
        </>
      ) : (
        <p style={{ color: "#64748b" }}>
          Upload a PDF resume above to generate a new report.
          You can still open previously saved reports below.
        </p>
      )}

      {loading && (
        <p>
          Checking resume structure, skills and achievements,
          and generating feedback...
        </p>
      )}

      <div style={section}>
        <h3>Saved ATS Reports</h3>

        {historyLoading && <p>Loading saved reports...</p>}

        {historyError && (
          <p role="alert" style={{ color: "#dc2626" }}>
            {historyError}
          </p>
        )}

        {!historyLoading &&
          !historyError &&
          history.length === 0 && (
            <p>No saved ATS reports yet.</p>
          )}

        {history.map((item) => (
          <div
            key={item.analysis_id}
            style={{
              border: "1px solid #e2e8f0",
              borderRadius: "10px",
              padding: "14px",
              marginBottom: "12px",
            }}
          >
            <strong>{item.target_role}</strong>

            <p>
              Estimated score:{" "}
              {formatScore(item.overall_score)}/100
            </p>

            <p style={{ fontSize: "13px" }}>
              Report ID: {item.analysis_id}
              {" | "}
              Resume ID: {item.resume_id}
              {" | "}
              {formatDate(item.created_at)}
            </p>

            <button
              style={secondaryButton}
              onClick={() => openReport(item.analysis_id)}
              disabled={openingId !== null}
            >
              {openingId === item.analysis_id
                ? "Opening..."
                : "View Report"}
            </button>
          </div>
        ))}
      </div>

      <ATSComparison history={history} />

      {error && (
        <p
          role="alert"
          style={{ color: "#dc2626", marginTop: "15px" }}
        >
          {error}
        </p>
      )}

      {report && (
        <div style={{ marginTop: "25px" }}>
          <div style={scoreBox}>
            <p style={{ margin: 0 }}>
              Estimated ATS Score
            </p>

            <h2
              style={{
                fontSize: "42px",
                margin: "10px 0",
                color: "#1d4ed8",
              }}
            >
              {formatScore(report.overall_score)}/100
            </h2>

            <p>Report ID: {report.analysis_id}</p>
            <p>Resume ID: {report.resume_id}</p>
            <p>Role: {report.target_role}</p>
            <p>{formatDate(report.created_at)}</p>
          </div>

          <div style={section}>
            <h3>Category Scores</h3>

            {Object.entries(categoryScores).map(
              ([category, score]) => {
                const formatted = formatScore(score);
                const numeric = Number(formatted);

                return (
                  <div
                    key={category}
                    style={{ marginBottom: "14px" }}
                  >
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        marginBottom: "6px",
                        gap: "12px",
                      }}
                    >
                      <span>{formatLabel(category)}</span>
                      <strong>{formatted}/100</strong>
                    </div>

                    <div
                      style={{
                        height: "8px",
                        background: "#e2e8f0",
                        borderRadius: "8px",
                        overflow: "hidden",
                      }}
                    >
                      <div
                        style={{
                          height: "100%",
                          width: `${
                            Number.isFinite(numeric)
                              ? Math.max(0, Math.min(100, numeric))
                              : 0
                          }%`,
                          background: "#2563eb",
                        }}
                      />
                    </div>
                  </div>
                );
              }
            )}
          </div>

          <div style={section}>
            <h3>Matched Keywords</h3>
            <TextList
              items={report.matched_keywords}
              emptyMessage="No matched keywords."
            />
          </div>

          <div style={section}>
            <h3>Missing Keywords</h3>
            <TextList
              items={report.missing_keywords}
              emptyMessage="No missing keywords identified."
            />
            <p style={{ fontSize: "13px" }}>
              Only add skills that you genuinely possess.
            </p>
          </div>

          <div style={section}>
            <h3>Resume Strengths</h3>
            <TextList
              items={report.strengths}
              emptyMessage="No additional strengths identified."
            />
          </div>

          <div style={section}>
            <h3>Issues Detected</h3>
            <TextList
              items={report.issues}
              emptyMessage="No major issues detected."
            />
          </div>

          <div style={section}>
            <h3>Recommended Improvements</h3>
            <TextList
              items={report.recommendations}
              emptyMessage="No additional recommendations."
            />
          </div>

          <div style={section}>
            <h3>AI Feedback</h3>

            <p
              style={{
                whiteSpace: "pre-wrap",
                lineHeight: "1.7",
              }}
            >
              {typeof report.ai_feedback === "string"
                ? report.ai_feedback
                : JSON.stringify(report.ai_feedback)}
            </p>

            <p style={{ fontSize: "13px" }}>
              Evaluation method: {report.evaluation_method}
            </p>

            {report.ai_model && (
              <p style={{ fontSize: "13px" }}>
                AI model: {report.ai_model}
              </p>
            )}
          </div>

          <p
            style={{
              marginTop: "20px",
              padding: "12px",
              background: "#f8fafc",
              borderRadius: "8px",
              fontSize: "13px",
            }}
          >
            {report.score_limitation ||
              "This is an estimated ATS-style score, not an official employer ATS result."}
          </p>
        </div>
      )}
    </section>
  );
}

function normalizeComparisonText(value) {
  return String(value || "").trim().replace(/\s+/g, " ").toLowerCase();
}

function getScoreNumber(value) {
  const score = typeof value === "object" && value !== null
    ? value.score
    : value;

  if (score === null || score === undefined || score === "") {
    return null;
  }

  const number = Number(score);
  return Number.isFinite(number) ? number : null;
}

function formatDifference(value) {
  if (value === null) return "N/A";
  if (Math.abs(value) < 0.005) return "0.00";
  return `${value > 0 ? "+" : "-"}${Math.abs(value).toFixed(2)}`;
}

function getKeywordDifference(first, second) {
  const existing = new Set(
    (Array.isArray(first) ? first : []).map(normalizeComparisonText)
  );

  return (Array.isArray(second) ? second : []).filter(
    (item) => !existing.has(normalizeComparisonText(item))
  );
}

function ATSComparison({ history }) {
  const [previousId, setPreviousId] = useState("");
  const [currentId, setCurrentId] = useState("");
  const [comparison, setComparison] = useState(null);
  const [compareError, setCompareError] = useState("");
  const [comparing, setComparing] = useState(false);

  function changePrevious(value) {
    setPreviousId(value);
    setComparison(null);
    setCompareError("");
  }

  function changeCurrent(value) {
    setCurrentId(value);
    setComparison(null);
    setCompareError("");
  }

  async function compareReports() {
    if (!previousId || !currentId) {
      setCompareError("Select both reports first.");
      return;
    }

    if (previousId === currentId) {
      setCompareError("Select two different reports.");
      return;
    }

    setComparing(true);
    setCompareError("");
    setComparison(null);

    try {
      const [previousResponse, currentResponse] = await Promise.all([
        authFetch(`${API}/ats/report/${previousId}`),
        authFetch(`${API}/ats/report/${currentId}`),
      ]);

      const [previous, current] = await Promise.all([
        readResponse(previousResponse),
        readResponse(currentResponse),
      ]);

      if (
        normalizeComparisonText(previous.target_role) !==
        normalizeComparisonText(current.target_role)
      ) {
        throw new Error(
          "These reports have different target roles. Select reports with the same role."
        );
      }

      if (
        normalizeComparisonText(previous.job_description) !==
        normalizeComparisonText(current.job_description)
      ) {
        throw new Error(
          "These reports use different job descriptions. Select reports with the same job description."
        );
      }

      const previousDate = Date.parse(previous.created_at);
      const currentDate = Date.parse(current.created_at);

      if (
        Number.isFinite(previousDate) &&
        Number.isFinite(currentDate) &&
        previousDate >= currentDate
      ) {
        throw new Error("Choose the older report first and the newer report second.");
      }

      const previousScore = getScoreNumber(previous.overall_score);
      const currentScore = getScoreNumber(current.overall_score);

      if (previousScore === null || currentScore === null) {
        throw new Error("One or both reports have no valid ATS score.");
      }

      setComparison({ previous, current, previousScore, currentScore });
    } catch (err) {
      setCompareError(err.message || "Unable to compare reports.");
    } finally {
      setComparing(false);
    }
  }

  const selectStyle = {
    ...textarea,
    minHeight: "auto",
    marginTop: "8px",
    marginBottom: "12px",
    background: "#ffffff",
  };

  const previousCategories = comparison?.previous.category_scores || {};
  const currentCategories = comparison?.current.category_scores || {};
  const categories = [
    ...new Set([
      ...Object.keys(previousCategories),
      ...Object.keys(currentCategories),
    ]),
  ];

  const delta = comparison
    ? comparison.currentScore - comparison.previousScore
    : null;

  return (
    <div style={{ ...section, borderTop: "1px solid #e2e8f0", paddingTop: "16px" }}>
      <h3>Compare ATS Reports</h3>
      <p>
        Select an earlier report and a later report with the same role
        and job description to track changes.
      </p>

      {history.length < 2 && (
        <p>Generate at least two ATS reports to start comparing.</p>
      )}

      <label htmlFor="ats-previous-report">Earlier report</label>
      <select
        id="ats-previous-report"
        disabled={comparing}
        style={selectStyle}
        value={previousId}
        onChange={(event) => changePrevious(event.target.value)}
      >
        <option value="">Select earlier report</option>
        {history.map((item) => (
          <option key={item.analysis_id} value={String(item.analysis_id)}>
            #{item.analysis_id} — {item.target_role} — {formatScore(item.overall_score)}/100
          </option>
        ))}
      </select>

      <label htmlFor="ats-current-report">Later report</label>
      <select
        id="ats-current-report"
        disabled={comparing}
        style={selectStyle}
        value={currentId}
        onChange={(event) => changeCurrent(event.target.value)}
      >
        <option value="">Select later report</option>
        {history.map((item) => (
          <option key={item.analysis_id} value={String(item.analysis_id)}>
            #{item.analysis_id} — {item.target_role} — {formatScore(item.overall_score)}/100
          </option>
        ))}
      </select>

      <button
        style={{ ...button, opacity: comparing ? 0.6 : 1 }}
        onClick={compareReports}
        disabled={comparing || history.length < 2}
      >
        {comparing ? "Comparing..." : "Compare Reports"}
      </button>

      {compareError && (
        <p role="alert" style={{ color: "#dc2626" }}>{compareError}</p>
      )}

      {comparison && (
        <div aria-live="polite" style={{ marginTop: "20px" }}>
          <div style={scoreBox}>
            <p>{comparison.previous.target_role}</p>
            <h3>
              {comparison.previousScore.toFixed(2)} → {comparison.currentScore.toFixed(2)}
            </h3>
            <p style={{
              color: delta > 0.005 ? "#15803d" : delta < -0.005 ? "#b91c1c" : "#475569",
              fontWeight: "600",
            }}>
              {delta > 0.005 ? "Score increased" : delta < -0.005 ? "Score decreased" : "No score change"}
              {" "}({formatDifference(delta)} points)
            </p>
            <p style={{ fontSize: "13px" }}>
              Report #{comparison.previous.analysis_id} → #{comparison.current.analysis_id}
            </p>
          </div>

          <h4>Category-wise Comparison</h4>
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse", textAlign: "left" }}>
              <thead>
                <tr>
                  <th style={{ padding: "8px" }}>Category</th>
                  <th style={{ padding: "8px" }}>Earlier</th>
                  <th style={{ padding: "8px" }}>Later</th>
                  <th style={{ padding: "8px" }}>Change</th>
                </tr>
              </thead>
              <tbody>
                {categories.map((category) => {
                  const oldScore = getScoreNumber(previousCategories[category]);
                  const newScore = getScoreNumber(currentCategories[category]);
                  const change = oldScore === null || newScore === null
                    ? null
                    : newScore - oldScore;

                  return (
                    <tr key={category} style={{ borderTop: "1px solid #e2e8f0" }}>
                      <td style={{ padding: "8px" }}>{formatLabel(category)}</td>
                      <td style={{ padding: "8px" }}>{oldScore === null ? "N/A" : oldScore.toFixed(2)}</td>
                      <td style={{ padding: "8px" }}>{newScore === null ? "N/A" : newScore.toFixed(2)}</td>
                      <td style={{ padding: "8px" }}>{formatDifference(change)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <h4>Newly Matched Keywords</h4>
          <TextList
            items={getKeywordDifference(
              comparison.previous.matched_keywords,
              comparison.current.matched_keywords
            )}
            emptyMessage="No newly matched keywords."
          />

          <h4>Remaining Missing Keywords</h4>
          <TextList
            items={comparison.current.missing_keywords}
            emptyMessage="No missing keywords identified."
          />

          <h4>Previously Matched Keywords No Longer Detected</h4>
          <TextList
            items={getKeywordDifference(
              comparison.current.matched_keywords,
              comparison.previous.matched_keywords
            )}
            emptyMessage="No previously matched keywords were lost."
          />

          <p style={{ fontSize: "13px", color: "#64748b" }}>
            {comparison.previous.evaluation_method !== comparison.current.evaluation_method
              ? "Evaluation methods differ between these reports. Interpret the score change cautiously."
              : "This compares estimated ATS-style scores, not actual employer ATS results."}
            {" "}Only add skills that you genuinely possess.
          </p>
        </div>
      )}
    </div>
  );
}
