import { authFetch, getToken, clearAuth } from "./auth";

import { useCallback, useEffect, useState } from "react";
import {
  LayoutDashboard,
  GraduationCap,
  Brain,
  Target,
  BookOpen,
  UserRound,
  RefreshCw,
  CheckCircle2,
  AlertCircle,
  Send,
  ChevronRight,
  Award,
  TrendingUp,
  Upload,
  FileText,
  BriefcaseBusiness,
  MessageSquare,
} from "lucide-react";
import "./App.css";
import ATSAnalyzer from "./ATSAnalyzer";
import Registration from "./Registration";

import { API } from "./config";

const ROLE_OPTIONS = [
  // Data and Analytics
  "Data Analyst",
  "Data Scientist",
  "Business Analyst",
  "Business Intelligence Analyst",
  "Data Engineer",

  // Software Development
  "Software Developer",
  "Python Developer",
  "Java Developer",
  "Backend Developer",
  "Frontend Developer",
  "Full Stack Developer",
  "C++ Developer",

  // AI and Machine Learning
  "AI/ML Engineer",
  "Machine Learning Engineer",
  "AI Engineer",
  "NLP Engineer",
  "Computer Vision Engineer",
  "Generative AI Engineer",

  // Cloud and Infrastructure
  "Cloud Engineer",
  "AWS Cloud Engineer",
  "DevOps Engineer",

  // Security and Testing
  "Cybersecurity Analyst",
  "QA Engineer",

  // Networking and Embedded Systems
  "Network Engineer",
  "IoT Developer",
];

const PRACTICE_SKILLS = [
  "Python",
  "SQL",
  "NumPy",
  "Pandas",
  "Scikit-learn",
  "Deep Learning",
  "TensorFlow",
  "PyTorch",
  "Git",
  "Docker",
];

const styles = {
  page: {
    minHeight: "100vh",
    display: "flex",
    background: "#f6f7fb",
    color: "#202033",
    fontFamily: "Arial, sans-serif",
    textAlign: "left",
  },
  sidebar: {
    width: 235,
    minWidth: 235,
    background: "#17152b",
    color: "#fff",
    padding: "25px 16px",
    display: "flex",
    flexDirection: "column",
    gap: 10,
  },
  brand: {
    fontSize: 19,
    fontWeight: 800,
    margin: "0 0 30px 8px",
  },
  navButton: {
    display: "flex",
    alignItems: "center",
    gap: 12,
    width: "100%",
    border: 0,
    borderRadius: 10,
    padding: "12px 13px",
    background: "transparent",
    color: "#c8c5d9",
    cursor: "pointer",
    fontSize: 14,
    textAlign: "left",
  },
  activeNav: {
    background: "#6d5dfc",
    color: "#fff",
  },
  main: {
    flex: 1,
    minWidth: 0,
    padding: "28px 34px",
  },
  topbar: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 15,
    marginBottom: 28,
    flexWrap: "wrap",
  },
  heading: {
    margin: 0,
    fontSize: 26,
    fontWeight: 800,
    color: "#201d35",
  },
  muted: {
    color: "#77758b",
    fontSize: 13,
    marginTop: 6,
  },
  card: {
    background: "#fff",
    border: "1px solid #e9e8f0",
    borderRadius: 15,
    padding: 20,
    boxShadow: "0 5px 18px rgba(30,25,70,.04)",
    minWidth: 0,
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(190px,1fr))",
    gap: 16,
    marginBottom: 20,
  },
  twoCol: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(280px,1fr))",
    gap: 18,
    marginBottom: 20,
  },
  metric: {
    fontSize: 29,
    fontWeight: 800,
    margin: "12px 0 4px",
  },
  label: {
    color: "#77758b",
    fontSize: 13,
  },
  sectionTitle: {
    fontSize: 17,
    fontWeight: 750,
    margin: "0 0 16px",
  },
  button: {
    border: 0,
    borderRadius: 9,
    background: "#6d5dfc",
    color: "#fff",
    padding: "10px 15px",
    fontWeight: 650,
    cursor: "pointer",
  },
  secondaryButton: {
    border: "1px solid #dedce8",
    borderRadius: 9,
    background: "#fff",
    color: "#5146bd",
    padding: "10px 15px",
    fontWeight: 650,
    cursor: "pointer",
  },
  input: {
    width: "100%",
    boxSizing: "border-box",
    padding: 12,
    border: "1px solid #dedce8",
    borderRadius: 9,
    font: "inherit",
    marginTop: 10,
    background: "#fff",
  },
  progressTrack: {
    height: 8,
    borderRadius: 20,
    background: "#eeedf5",
    overflow: "hidden",
    marginTop: 9,
  },
  smallText: {
    fontSize: 13,
    color: "#77758b",
  },
  pill: {
    display: "inline-block",
    borderRadius: 20,
    padding: "5px 9px",
    background: "#efedff",
    color: "#5c4de0",
    fontSize: 11,
    fontWeight: 700,
  },
};

async function apiGet(path) {
  const response = await authFetch(`${API}${path}`);
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const error = new Error(
      typeof data.detail === "string"
        ? data.detail
        : "Unable to load data."
    );
    error.status = response.status;
    throw error;
  }

  return data;
}

function getArray(data, possibleKeys = []) {
  if (Array.isArray(data)) return data;

  for (const key of possibleKeys) {
    if (Array.isArray(data?.[key])) {
      return data[key];
    }
  }

  return [];
}

function getSkillStatus(item) {
  const status = String(item.status || "")
    .trim()
    .toLowerCase()
    .replaceAll("-", "_")
    .replaceAll(" ", "_");

  const percentage = Number(
    item.completion_percentage ??
      item.progress_percentage ??
      item.progress ??
      0
  );

  if (status === "completed" || percentage >= 100) {
    return "completed";
  }

  if (
    status === "in_progress" ||
    status === "inprogress" ||
    (percentage > 0 && percentage < 100)
  ) {
    return "in_progress";
  }

  return "not_started";
}

function ProgressBar({ value = 0 }) {
  const safeValue = Math.max(
    0,
    Math.min(100, Number(value) || 0)
  );

  return (
    <div style={styles.progressTrack}>
      <div
        style={{
          width: `${safeValue}%`,
          height: "100%",
          background: "#6d5dfc",
          borderRadius: 20,
          transition: "width .3s ease",
        }}
      />
    </div>
  );
}

function getSkillNames(items) {
  if (!Array.isArray(items)) return [];

  return items
    .map((item) => {
      if (typeof item === "string") return item;
      return item?.skill || item?.name || "";
    })
    .filter(Boolean);
}

export default function App() {
  const [studentId, setStudentId] = useState(null);
  const [sessionLoading, setSessionLoading] = useState(true);
  const [sessionError, setSessionError] = useState("");
  const [sessionRetry, setSessionRetry] = useState(0);

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      if (!getToken()) {
        if (active) setSessionLoading(false);
        return;
      }

      try {
        const response = await authFetch(`${API}/auth/me`);

        if (response.status === 401) {
          clearAuth();
          return;
        }

        if (!response.ok) {
          throw new Error("Could not restore session");
        }

        const student = await response.json();

        if (active) {
          setStudentId(student.student_id);
        }
      } catch (error) {
        console.error(error);

        if (active) {
          setSessionError(
            "Unable to connect to the backend. Your session has not been deleted."
          );
        }
      } finally {
        if (active) setSessionLoading(false);
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, [sessionRetry]);

  function logout() {
    clearAuth();
    window.location.reload();
  }

  const [activePage, setActivePage] = useState("Dashboard");

  const [profile, setProfile] = useState(null);
  const [readiness, setReadiness] = useState(null);
  const [progress, setProgress] = useState([]);
  const [savingSkill, setSavingSkill] = useState(null);
  const [roadmapMessage, setRoadmapMessage] = useState("");

  const [roadmap, setRoadmap] = useState([]);
  const [skillGap, setSkillGap] = useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [selectedRole, setSelectedRole] = useState(
    "AI/ML Engineer"
  );
  const [roleSaving, setRoleSaving] = useState(false);
  const [roleMessage, setRoleMessage] = useState("");

  const [selectedResume, setSelectedResume] = useState(null);
  const [uploadingResume, setUploadingResume] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [uploadedResumeId, setUploadedResumeId] = useState(null);

  const [selectedSkill, setSelectedSkill] = useState("Python");
  const [question, setQuestion] = useState(null);
  const [answer, setAnswer] = useState("");
  const [result, setResult] = useState(null);
  const [practiceLoading, setPracticeLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  // Mock interview state.
  const [interviewType, setInterviewType] = useState("technical");
  const [interviewCount, setInterviewCount] = useState(5);
  const [interviewSession, setInterviewSession] = useState(null);
  const [interviewQuestion, setInterviewQuestion] = useState(null);
  const [interviewAnswer, setInterviewAnswer] = useState("");
  const [interviewResult, setInterviewResult] = useState(null);
  const [interviewReport, setInterviewReport] = useState(null);
  const [interviewHistory, setInterviewHistory] = useState([]);
  const [interviewLoading, setInterviewLoading] = useState(false);
  const [interviewSubmitting, setInterviewSubmitting] = useState(false);

  // Load all role-dependent dashboard information.
  const loadDashboard = useCallback(async () => {
    if (!studentId) {
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const results = await Promise.allSettled([
        apiGet(`/profile/${studentId}`),
        apiGet(`/readiness/${studentId}`),
        apiGet(`/skills/progress/${studentId}`),
        apiGet(`/skills/roadmap/${studentId}`),
        apiGet(`/skills/gap/${studentId}`),
      ]);

      if (results[0].status === "fulfilled") {
        setProfile(results[0].value);
        setSelectedRole(
          results[0].value.target_role || "AI/ML Engineer"
        );
      }

      if (results[1].status === "fulfilled") {
        setReadiness(results[1].value);
      }

      if (results[2].status === "fulfilled") {
        setProgress(
          getArray(results[2].value, [
            "progress",
            "skills",
            "items",
          ])
        );
      }

      if (results[3].status === "fulfilled") {
        setRoadmap(
          getArray(results[3].value, [
            "roadmap",
            "skills",
            "items",
          ])
        );
      }

      if (results[4].status === "fulfilled") {
        setSkillGap(results[4].value);
      }

      const failed = results.filter(
        (item, index) =>
          item.status === "rejected" &&
          !(
            index >= 2 &&
            item.reason?.status === 404 &&
            item.reason?.message === "Resume not found"
          )
      );

      if (failed.length === results.length) {
        setError(
          "Could not connect to the backend. Make sure FastAPI is running."
        );
      } else if (failed.length > 0) {
        setError(
          "Some dashboard sections could not load. Check the backend endpoints."
        );
      }
    } catch (err) {
      setError(err.message || "Dashboard loading failed.");
    } finally {
      setLoading(false);
    }
  }, [studentId]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  // Save selected target role in the student profile.
  const updateSkillProgress = async (skill, status) => {
    const percentages = {
      not_started: 0,
      in_progress: 50,
      completed: 100,
    };

    const percentage = percentages[status];
    const oldRoadmap = roadmap;
    const oldProgress = progress;

    setSavingSkill(skill);
    setRoadmapMessage(`Saving ${skill}...`);

    // Update the screen immediately.
    const updateItems = (items) =>
      items.map((item) =>
        item.skill === skill
          ? { ...item, status, completion_percentage: percentage }
          : item
      );

    setRoadmap(updateItems);
    setProgress(updateItems);

    try {
      const response = await authFetch(
        `${API}/skills/progress/${studentId}/${encodeURIComponent(skill)}`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            status,
            completion_percentage: percentage,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to save progress.");
      }

      // Refresh roadmap without hiding the whole dashboard.
      const updatedRoadmap = await apiGet(
        `/skills/roadmap/${studentId}`
      );

      const freshItems = getArray(
        updatedRoadmap,
        ["roadmap", "skills", "items"]
      );

      const mergedItems = freshItems.map((item) =>
        item.skill?.toLowerCase() === skill.toLowerCase()
          ? {
              ...item,
              status: data.status,
              completion_percentage: Number(data.completion_percentage),
            }
          : item
      );

      setRoadmap(mergedItems);
      setRoadmapMessage(`Saved: ${skill} is now ${data.completion_percentage}% complete.`);
    } catch (err) {
      setRoadmap(oldRoadmap);
      setProgress(oldProgress);
      setRoadmapMessage(`Could not save ${skill}: ${err.message}`);
    } finally {
      setSavingSkill(null);
    }
  };

  const saveTargetRole = async () => {
    if (!profile) {
      setRoleMessage("Student profile is not loaded.");
      return;
    }

    setRoleSaving(true);
    setRoleMessage("");
    setError("");

    try {
      const payload = {
        name: profile.name || "",
        email: profile.email || "",
        degree: profile.degree || "",
        branch: profile.branch || "",
        year: Number(profile.year || 3),
        cgpa: Number(profile.cgpa || 0),
        skills: Array.isArray(profile.skills)
          ? profile.skills
          : typeof profile.skills === "string"
            ? profile.skills.split(",").map((s) => s.trim()).filter(Boolean)
            : [],
        target_role: selectedRole,
        target_company: profile.target_company || "",
      };

      const response = await authFetch(
        `${API}/profile/${studentId}`,
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(payload),
        }
      );

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Could not save the selected role."
        );
      }

      // Reload role-specific data after the profile update.
      await loadDashboard();

      setRoleMessage(
        `Target role changed to ${selectedRole}. Dashboard refreshed.`
      );

      setQuestion(null);
      setResult(null);
    } catch (err) {
      setRoleMessage(
        err.message || "Unable to update target role."
      );
    } finally {
      setRoleSaving(false);
    }
  };

  // Upload one PDF resume.
  const uploadResume = async () => {
    if (!selectedResume) {
      setUploadMessage("Choose a PDF resume first.");
      return;
    }

    if (selectedResume.type !== "application/pdf") {
      setUploadMessage("Only PDF files are supported.");
      return;
    }

    setUploadingResume(true);
    setUploadMessage("");
    setError("");

    try {
      const formData = new FormData();
      formData.append("file", selectedResume);

      const response = await authFetch(`${API}/resume/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Resume upload failed."
        );
      }

      setUploadMessage(
        `Resume uploaded successfully. Resume ID: ${data.resume_id ?? "Saved"}`
      );

      if (data.resume_id == null) {
        throw new Error("Upload succeeded but no resume ID was returned.");
      }

      setUploadedResumeId(data.resume_id);
      setSelectedResume(null);

      // Refresh resume analysis and dashboard data.
      await loadDashboard();
    } catch (err) {
      setUploadMessage(
        err.message || "Unable to upload resume."
      );
    } finally {
      setUploadingResume(false);
    }
  };

  const loadQuestion = async (skill = selectedSkill) => {
    setPracticeLoading(true);
    setError("");
    setQuestion(null);
    setAnswer("");
    setResult(null);

    try {
      const data = await apiGet(
        `/practice/next/${studentId}/${encodeURIComponent(skill)}`
      );

      const id = Number(data.question_id ?? data.id);

      if (!Number.isInteger(id) || id <= 0) {
        throw new Error(
          "The backend returned an invalid question ID."
        );
      }

      setQuestion({
        ...data,
        id,
        question_id: id,
      });
    } catch (err) {
      setError(
        err.message || "Could not load a practice question."
      );
    } finally {
      setPracticeLoading(false);
    }
  };

  const submitAnswer = async () => {
    if (!question) {
      setError("Load a question first.");
      return;
    }

    if (!answer.trim()) {
      setError("Enter your answer before submitting.");
      return;
    }

    setSubmitting(true);
    setError("");

    try {
      const response = await authFetch(
        `${API}/practice/submit`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            student_id: studentId,
            question_id: question.question_id,
            submitted_answer: answer.trim(),
          }),
        }
      );

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Answer submission failed."
        );
      }

      setResult(data);
      await loadDashboard();
    } catch (err) {
      setError(
        err.message || "Unable to submit your answer."
      );
    } finally {
      setSubmitting(false);
    }
  };

  // Start a new mock interview.
  const startInterview = async () => {
    setInterviewLoading(true);
    setError("");
    setInterviewSession(null);
    setInterviewQuestion(null);
    setInterviewAnswer("");
    setInterviewResult(null);
    setInterviewReport(null);

    try {
      const response = await authFetch(`${API}/interviews/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          student_id: studentId,
          interview_type: interviewType,
          question_count: Number(interviewCount),
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Could not start the interview."
        );
      }

      setInterviewSession(data);
      await loadInterviewQuestion(data.session_id);
      await loadInterviewHistory();
    } catch (err) {
      setError(err.message || "Unable to start mock interview.");
    } finally {
      setInterviewLoading(false);
    }
  };

  // Load the current interview question.
  const loadInterviewQuestion = async (sessionId) => {
    if (!sessionId) return;

    setInterviewLoading(true);
    setError("");

    try {
      const data = await apiGet(`/interviews/${sessionId}/next`);

      if (data.completed) {
        setInterviewQuestion(null);
        const report = await apiGet(`/interviews/report/${sessionId}`);
        setInterviewReport(report);
        await loadInterviewHistory();
      } else {
        setInterviewQuestion(data);
        setInterviewAnswer("");
        setInterviewResult(null);
      }
    } catch (err) {
      setError(err.message || "Could not load interview question.");
    } finally {
      setInterviewLoading(false);
    }
  };

  // Submit the current interview answer.
  const submitInterviewAnswer = async () => {
    if (!interviewSession?.session_id || !interviewQuestion) {
      setError("Start an interview and load a question first.");
      return;
    }

    if (!interviewAnswer.trim()) {
      setError("Enter your answer before submitting.");
      return;
    }

    setInterviewSubmitting(true);
    setError("");

    try {
      const response = await authFetch(`${API}/interviews/answer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: interviewSession.session_id,
          submitted_answer: interviewAnswer.trim(),
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Interview answer submission failed."
        );
      }

      setInterviewResult(data);

      if (data.interview_completed) {
        const report = await apiGet(
          `/interviews/report/${interviewSession.session_id}`
        );
        setInterviewQuestion(null);
        setInterviewReport(report);
        await loadInterviewHistory();
      }
    } catch (err) {
      setError(err.message || "Unable to submit interview answer.");
    } finally {
      setInterviewSubmitting(false);
    }
  };

  // Load previous mock interview sessions.
  const loadInterviewHistory = async () => {
    try {
      const data = await apiGet(`/interviews/history/${studentId}`);
      setInterviewHistory(
        Array.isArray(data) ? data : data.sessions || data.history || []
      );
    } catch (err) {
      console.error("Interview history could not load:", err);
    }
  };

  const name = profile?.name || "Student";

  const score = Number(
    readiness?.readiness_score ?? 0
  );

  const readinessLevel =
    readiness?.readiness_level || "Not calculated";

  const roadmapItems = roadmap.length
    ? roadmap
    : progress;

  const completedSkills = roadmapItems.filter(
    (item) => getSkillStatus(item) === "completed"
  ).length;

  const inProgressSkills = roadmapItems.filter(
    (item) => getSkillStatus(item) === "in_progress"
  ).length;

  const notStartedSkills = roadmapItems.filter(
    (item) => getSkillStatus(item) === "not_started"
  ).length;

  const totalSkills = roadmapItems.length;

  const missingSkills = getSkillNames(
    skillGap?.missing_skills ||
      skillGap?.missing ||
      skillGap?.skills_to_learn ||
      []
  );

  const matchedSkills = getSkillNames(
    skillGap?.matched_skills ||
      skillGap?.matched ||
      []
  );

  const matchPercentage = Number(
    skillGap?.match_percentage ??
      skillGap?.resume_match_percentage ??
      skillGap?.match_score ??
      0
  );

  const navItems = [
    { label: "Dashboard", icon: LayoutDashboard },
    { label: "Roadmap", icon: Target },
    { label: "Practice", icon: Brain },
    { label: "Mock Interview", icon: MessageSquare },
    { label: "Profile", icon: UserRound },
  ];

  const pageTitle = {
    Dashboard: "Dashboard",
    Roadmap: "Your Learning Roadmap",
    Practice: "Practice Arena",
    "Mock Interview": "Mock Interview",
    Profile: "Student Profile",
  }[activePage];

  if (sessionLoading) {
    return <div style={{ padding: 24 }}>Checking session...</div>;
  }

  if (sessionError) {
    return (
      <div style={{ padding: 32 }}>
        <h2>Connection unavailable</h2>
        <p>{sessionError}</p>

        <button
          onClick={() => {
            setSessionError("");
            setSessionLoading(true);
            setSessionRetry((value) => value + 1);
          }}
        >
          Retry connection
        </button>

        <button onClick={logout} style={{ marginLeft: 12 }}>
          Sign out
        </button>
      </div>
    );
  }

  if (!studentId) {
    return (
      <Registration
        onRegistered={(id) => {
          setStudentId(id);
        }}
      />
    );
  }

  return (
    <div style={styles.page}>
      {/* SIDEBAR */}
      <aside style={styles.sidebar}>
        <div style={styles.brand}>
          <GraduationCap
            size={25}
            style={{ verticalAlign: "middle" }}
          />{" "}
          Placement Coach
        </div>

        <button onClick={logout} style={styles.navButton}>
          Sign out
        </button>

        {navItems.map(({ label, icon: Icon }) => (
          <button
            key={label}
            onClick={() => setActivePage(label)}
            style={{
              ...styles.navButton,
              ...(activePage === label
                ? styles.activeNav
                : {}),
            }}
          >
            <Icon size={18} />
            {label}
          </button>
        ))}

        <div style={{ flex: 1 }} />

        <div
          style={{
            color: "#aaa6c1",
            fontSize: 11,
            padding: 10,
          }}
        >
          AI PERSONAL PLACEMENT COACH
          <br />
          Student workspace
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <main style={styles.main}>
        <header style={styles.topbar}>
          <div>
            <h1 style={styles.heading}>{pageTitle}</h1>
            <p style={styles.muted}>
              Track your skills, practice, and placement
              readiness.
            </p>
          </div>

          <button
            style={styles.button}
            onClick={loadDashboard}
            disabled={loading}
          >
            <RefreshCw
              size={15}
              style={{ verticalAlign: "middle" }}
            />{" "}
            Refresh
          </button>
        </header>

        {/* ERROR MESSAGE */}
        {error && (
          <div
            style={{
              ...styles.card,
              color: "#a13b36",
              marginBottom: 18,
              display: "flex",
              gap: 9,
              alignItems: "center",
            }}
          >
            <AlertCircle size={18} />
            {error}
          </div>
        )}

        {loading ? (
          <div style={styles.card}>
            Loading your placement dashboard...
          </div>
        ) : (
          <>
            {/* DASHBOARD */}
            {activePage === "Dashboard" && (
              <>
                {/* TARGET ROLE SELECTOR */}
                <section
                  style={{
                    ...styles.card,
                    marginBottom: 20,
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 10,
                      marginBottom: 14,
                    }}
                  >
                    <BriefcaseBusiness color="#6d5dfc" />
                    <h3 style={styles.sectionTitle}>
                      Choose your target career role
                    </h3>
                  </div>

                  <p style={styles.smallText}>
                    Select a role to analyse your resume and
                    generate a role-specific learning roadmap.
                  </p>

                  <div
                    style={{
                      display: "flex",
                      gap: 12,
                      flexWrap: "wrap",
                      alignItems: "center",
                    }}
                  >
                    <select
                      value={selectedRole}
                      onChange={(event) => {
                        setSelectedRole(event.target.value);
                        setRoleMessage("");
                      }}
                      style={{
                        ...styles.input,
                        flex: "1 1 260px",
                        maxWidth: 420,
                        marginTop: 0,
                      }}
                      disabled={roleSaving}
                    >
                      {ROLE_OPTIONS.map((role) => (
                        <option key={role} value={role}>
                          {role}
                        </option>
                      ))}
                    </select>

                    <button
                      style={styles.button}
                      onClick={saveTargetRole}
                      disabled={
                        roleSaving ||
                        selectedRole === profile?.target_role
                      }
                    >
                      {roleSaving ? "Saving..." : "Save Role"}
                    </button>
                  </div>

                  {roleMessage && (
                    <p
                      style={{
                        color: roleMessage.toLowerCase().includes("unable") ||
                          roleMessage.toLowerCase().includes("could not")
                          ? "#b54747"
                          : "#239b68",
                        fontSize: 13,
                        marginTop: 12,
                      }}
                    >
                      {roleMessage}
                    </p>
                  )}

                  <p style={{ ...styles.smallText, marginTop: 12 }}>
                    Current saved role:{" "}
                    <strong>
                      {profile?.target_role || "Not set"}
                    </strong>
                  </p>
                </section>

                {/* RESUME UPLOAD */}
                <section
                  style={{
                    ...styles.card,
                    marginBottom: 20,
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      alignItems: "center",
                      gap: 10,
                      marginBottom: 12,
                    }}
                  >
                    <FileText color="#6d5dfc" />
                    <h3 style={styles.sectionTitle}>
                      Upload your resume
                    </h3>
                  </div>

                  <p style={styles.smallText}>
                    Upload your PDF resume once. The system
                    extracts your skills and compares them
                    with your selected target role.
                  </p>

                  <div
                    style={{
                      display: "flex",
                      gap: 12,
                      flexWrap: "wrap",
                      alignItems: "center",
                      marginTop: 14,
                    }}
                  >
                    <input
                      type="file"
                      accept=".pdf,application/pdf"
                      onChange={(event) => {
                        setSelectedResume(
                          event.target.files?.[0] || null
                        );
                        setUploadMessage("");
                      }}
                      style={{
                        ...styles.input,
                        flex: "1 1 250px",
                        maxWidth: 420,
                        marginTop: 0,
                      }}
                      disabled={uploadingResume}
                    />

                    <button
                      style={styles.button}
                      onClick={uploadResume}
                      disabled={uploadingResume || !selectedResume}
                    >
                      <Upload
                        size={15}
                        style={{ verticalAlign: "middle" }}
                      />{" "}
                      {uploadingResume
                        ? "Uploading..."
                        : "Upload Resume"}
                    </button>
                  </div>

                  {selectedResume && (
                    <p style={styles.smallText}>
                      Selected file: {selectedResume.name}
                    </p>
                  )}

                  {uploadMessage && (
                    <p
                      style={{
                        color:
                          uploadMessage.toLowerCase().includes("failed") ||
                          uploadMessage.toLowerCase().includes("unable") ||
                          uploadMessage.toLowerCase().includes("only pdf") ||
                          uploadMessage.toLowerCase().includes("choose")
                            ? "#b54747"
                            : "#239b68",
                        fontSize: 13,
                        marginTop: 12,
                      }}
                    >
                      {uploadMessage}
                    </p>
                  )}
                </section>

                {/* WELCOME CARD */}
                <section
                  style={{
                    ...styles.card,
                    marginBottom: 20,
                  }}
                >
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      gap: 15,
                      flexWrap: "wrap",
                    }}
                  >
                    <div>
                      <p style={styles.label}>WELCOME BACK</p>

                      <h2
                        style={{
                          margin: "7px 0",
                          fontSize: 23,
                        }}
                      >
                        Hello, {name} 👋
                      </h2>

                      <p style={styles.muted}>
                        {profile?.degree || "B.Tech"}{" "}
                        {profile?.branch
                          ? `· ${profile.branch}`
                          : "· AI & Data Science"}
                        {profile?.year
                          ? ` · Year ${profile.year}`
                          : ""}
                      </p>
                    </div>

                    <div style={{ textAlign: "right" }}>
                      <span style={styles.pill}>
                        {readinessLevel}
                      </span>

                      <div style={styles.metric}>
                        {score.toFixed(1)}%
                      </div>

                      <span style={styles.label}>
                        Placement readiness
                      </span>
                    </div>
                  </div>

                  <ProgressBar value={score} />
                </section>

                {/* SUMMARY CARDS */}
                <section style={styles.grid}>
                  <div style={styles.card}>
                    <Target color="#6d5dfc" />
                    <p style={styles.label}>Readiness score</p>
                    <div style={styles.metric}>
                      {score.toFixed(1)}%
                    </div>
                    <span style={styles.smallText}>
                      {readinessLevel}
                    </span>
                  </div>

                  <div style={styles.card}>
                    <BookOpen color="#6d5dfc" />
                    <p style={styles.label}>Roadmap Progress</p>

                    <div
                      style={{
                        display: "grid",
                        gridTemplateColumns:
                          "repeat(3, minmax(0, 1fr))",
                        gap: 8,
                        marginTop: 12,
                      }}
                    >
                      <div>
                        <div
                          style={{
                            ...styles.metric,
                            fontSize: 27,
                            color: "#239b68",
                          }}
                        >
                          {completedSkills}
                        </div>
                        <span style={styles.smallText}>
                          Completed
                        </span>
                      </div>

                      <div>
                        <div
                          style={{
                            ...styles.metric,
                            fontSize: 27,
                            color: "#6d5dfc",
                          }}
                        >
                          {inProgressSkills}
                        </div>
                        <span style={styles.smallText}>
                          In Progress
                        </span>
                      </div>

                      <div>
                        <div
                          style={{
                            ...styles.metric,
                            fontSize: 27,
                            color: "#77758b",
                          }}
                        >
                          {notStartedSkills}
                        </div>
                        <span style={styles.smallText}>
                          Not Started
                        </span>
                      </div>
                    </div>

                    <ProgressBar
                      value={
                        totalSkills > 0
                          ? (completedSkills / totalSkills) * 100
                          : 0
                      }
                    />

                    <p style={styles.smallText}>
                      Total: {totalSkills} skills
                    </p>
                  </div>

                  <div style={styles.card}>
                    <TrendingUp color="#6d5dfc" />
                    <p style={styles.label}>Practice average</p>
                    <div style={styles.metric}>
                      {Number(
                        readiness?.components?.practice_average ?? 0
                      ).toFixed(1)}
                      %
                    </div>
                    <span style={styles.smallText}>
                      Based on submitted attempts
                    </span>
                  </div>

                  <div style={styles.card}>
                    <Award color="#6d5dfc" />
                    <p style={styles.label}>Target role</p>
                    <div
                      style={{
                        ...styles.metric,
                        fontSize: 19,
                      }}
                    >
                      {profile?.target_role || "Not set"}
                    </div>
                    <span style={styles.smallText}>
                      Career goal
                    </span>
                  </div>
                </section>

                {/* RESUME MATCH ANALYSIS */}
                <section
                  style={{
                    ...styles.card,
                    marginBottom: 20,
                  }}
                >
                  <h3 style={styles.sectionTitle}>
                    Resume skill analysis
                  </h3>

                  <p style={styles.smallText}>
                    Resume match for{" "}
                    <strong>
                      {skillGap?.target_role ||
                        profile?.target_role ||
                        selectedRole}
                    </strong>
                  </p>

                  <div style={styles.metric}>
                    {matchPercentage.toFixed(1)}%
                  </div>

                  <span style={styles.label}>
                    Resume match percentage
                  </span>

                  <ProgressBar value={matchPercentage} />

                  <div
                    style={{
                      display: "grid",
                      gridTemplateColumns:
                        "repeat(auto-fit,minmax(220px,1fr))",
                      gap: 20,
                      marginTop: 22,
                    }}
                  >
                    <div>
                      <h4 style={{ color: "#239b68" }}>
                        <CheckCircle2
                          size={16}
                          style={{ verticalAlign: "middle" }}
                        />{" "}
                        Matched skills ({matchedSkills.length})
                      </h4>

                      {matchedSkills.length ? (
                        <p style={styles.smallText}>
                          {matchedSkills.join(", ")}
                        </p>
                      ) : (
                        <p style={styles.smallText}>
                          No matched skills returned.
                        </p>
                      )}
                    </div>

                    <div>
                      <h4 style={{ color: "#bd7a30" }}>
                        <AlertCircle
                          size={16}
                          style={{ verticalAlign: "middle" }}
                        />{" "}
                        Missing skills ({missingSkills.length})
                      </h4>

                      {missingSkills.length ? (
                        <p style={styles.smallText}>
                          {missingSkills.join(", ")}
                        </p>
                      ) : (
                        <p style={styles.smallText}>
                          No missing skills returned.
                        </p>
                      )}
                    </div>
                  </div>
                </section>

                <ATSAnalyzer
  key={selectedRole}
  resumeId={uploadedResumeId}
  targetRole={selectedRole}
  studentId={studentId}
/>

                {/* READINESS AND RECOMMENDATIONS */}
                <section style={styles.twoCol}>
                  <div style={styles.card}>
                    <h3 style={styles.sectionTitle}>
                      Readiness breakdown
                    </h3>

                    {Object.entries(
                      readiness?.components || {}
                    ).map(([key, value]) => (
                      <div
                        key={key}
                        style={{ marginBottom: 15 }}
                      >
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            gap: 10,
                          }}
                        >
                          <span
                            style={{
                              fontSize: 13,
                              textTransform: "capitalize",
                            }}
                          >
                            {key.replaceAll("_", " ")}
                          </span>

                          <strong style={{ fontSize: 13 }}>
                            {Number(value).toFixed(1)}%
                          </strong>
                        </div>

                        <ProgressBar value={value} />
                      </div>
                    ))}

                    {!readiness?.components && (
                      <p style={styles.smallText}>
                        Readiness details are unavailable.
                      </p>
                    )}
                  </div>

                  <div style={styles.card}>
                    <h3 style={styles.sectionTitle}>
                      Recommendations
                    </h3>

                    {readiness?.recommendations?.length ? (
                      readiness.recommendations.map(
                        (item, index) => (
                          <p
                            key={index}
                            style={{
                              fontSize: 13,
                              lineHeight: 1.6,
                              marginBottom: 10,
                            }}
                          >
                            <ChevronRight
                              size={14}
                              style={{ verticalAlign: "middle" }}
                            />{" "}
                            {item}
                          </p>
                        )
                      )
                    ) : (
                      <p style={styles.smallText}>
                        Complete your roadmap and practice
                        to receive recommendations.
                      </p>
                    )}

                    <button
                      style={{
                        ...styles.button,
                        marginTop: 10,
                      }}
                      onClick={() => setActivePage("Roadmap")}
                    >
                      View roadmap{" "}
                      <ChevronRight
                        size={15}
                        style={{ verticalAlign: "middle" }}
                      />
                    </button>
                  </div>
                </section>
              </>
            )}

            {/* ROADMAP */}
            {activePage === "Roadmap" && (
              <section style={styles.card}>
                {roadmapMessage && (
                  <p role="status" style={{ marginBottom: 12 }}>
                    {roadmapMessage}
                  </p>
                )}

                <h3 style={styles.sectionTitle}>
                  Skills to develop
                </h3>

                <p style={styles.smallText}>
                  Target role:{" "}
                  <strong>
                    {skillGap?.target_role ||
                      profile?.target_role ||
                      selectedRole}
                  </strong>
                </p>

                {roadmapItems.length ? (
                  roadmapItems.map((item, index) => {
                    const skill =
                      item.skill ||
                      item.name ||
                      `Skill ${index + 1}`;

                    const percent = Number(
                      item.completion_percentage ??
                        item.progress_percentage ??
                        item.progress ??
                        0
                    );

                    const status = getSkillStatus(item);

                    return (
                      <div
                        key={`${skill}-${index}`}
                        style={{
                          padding: "13px 0",
                          borderBottom: "1px solid #eeeef4",
                        }}
                      >
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            gap: 12,
                            flexWrap: "wrap",
                          }}
                        >
                          <strong>{skill}</strong>
                          <span style={styles.pill}>
                            {status.replaceAll("_", " ")}
                          </span>
                        </div>

                        <ProgressBar value={percent} />
                        <select
                          aria-label={`Update progress for ${skill}`}
                          value={status}
                          disabled={savingSkill !== null}
                          onChange={(event) =>
                            updateSkillProgress(skill, event.target.value)
                          }
                          style={{
                            ...styles.input,
                            marginTop: 10,
                            maxWidth: 180,
                          }}
                        >
                          <option value="not_started">Not started ? 0%</option>
                          <option value="in_progress">In progress ? 50%</option>
                          <option value="completed">Completed ? 100%</option>
                        </select>

                        {savingSkill === skill && (
                          <p style={styles.smallText}>Saving...</p>
                        )}


                        <p
                          style={{
                            ...styles.smallText,
                            marginTop: 6,
                          }}
                        >
                          {percent.toFixed(0)}% complete
                          {item.estimated_days
                            ? ` · ${item.estimated_days} estimated days`
                            : ""}
                        </p>
                      </div>
                    );
                  })
                ) : (
                  <p style={styles.smallText}>
                    No roadmap items were returned. Check
                    the skills roadmap endpoint.
                  </p>
                )}

                {missingSkills.length > 0 && (
                  <div style={{ marginTop: 20 }}>
                    <h3 style={styles.sectionTitle}>
                      Missing skills
                    </h3>

                    <p style={styles.smallText}>
                      {missingSkills.join(", ")}
                    </p>
                  </div>
                )}
              </section>
            )}

            {/* PRACTICE */}
            {activePage === "Practice" && (
              <section style={styles.card}>
                <h3 style={styles.sectionTitle}>
                  Adaptive skill practice
                </h3>

                <p style={styles.smallText}>
                  Choose a skill. The system selects a
                  question based on your recent performance.
                </p>

                <div
                  style={{
                    display: "flex",
                    gap: 10,
                    flexWrap: "wrap",
                    margin: "16px 0",
                  }}
                >
                  <select
                    value={selectedSkill}
                    onChange={(event) => {
                      setSelectedSkill(event.target.value);
                      setQuestion(null);
                      setResult(null);
                    }}
                    style={{
                      ...styles.input,
                      maxWidth: 230,
                      marginTop: 0,
                    }}
                  >
                    {PRACTICE_SKILLS.map((skill) => (
                      <option key={skill} value={skill}>
                        {skill}
                      </option>
                    ))}
                  </select>

                  <button
                    style={styles.button}
                    onClick={() => loadQuestion(selectedSkill)}
                    disabled={practiceLoading}
                  >
                    {practiceLoading
                      ? "Loading..."
                      : "Load question"}
                  </button>
                </div>

                {question && (
                  <div
                    style={{
                      background: "#f8f7ff",
                      borderRadius: 12,
                      padding: 18,
                    }}
                  >
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        gap: 10,
                        flexWrap: "wrap",
                      }}
                    >
                      <span style={styles.pill}>
                        {question.difficulty || "Practice"}
                      </span>

                      <span style={styles.smallText}>
                        Question ID: {question.question_id}
                      </span>
                    </div>

                    <h3
                      style={{
                        fontSize: 18,
                        lineHeight: 1.5,
                        margin: "15px 0",
                      }}
                    >
                      {question.question}
                    </h3>

                    <textarea
                      value={answer}
                      onChange={(event) =>
                        setAnswer(event.target.value)
                      }
                      placeholder="Type your answer here..."
                      rows={5}
                      style={{
                        ...styles.input,
                        resize: "vertical",
                        background: "#fff",
                      }}
                    />

                    <button
                      style={{
                        ...styles.button,
                        marginTop: 12,
                      }}
                      onClick={submitAnswer}
                      disabled={submitting}
                    >
                      <Send
                        size={14}
                        style={{ verticalAlign: "middle" }}
                      />{" "}
                      {submitting
                        ? "Submitting..."
                        : "Submit answer"}
                    </button>
                  </div>
                )}

                {result && (
                  <div
                    style={{
                      ...styles.card,
                      marginTop: 18,
                      borderColor: "#d8d2ff",
                    }}
                  >
                    <h3 style={styles.sectionTitle}>
                      <CheckCircle2
                        color="#239b68"
                        size={19}
                        style={{ verticalAlign: "middle" }}
                      />{" "}
                      Answer evaluated
                    </h3>

                    <div style={styles.metric}>
                      {Number(result.score ?? 0).toFixed(1)}%
                    </div>

                    <p style={styles.smallText}>
                      Your answer score
                    </p>

                    {result.matched_keywords && (
                      <p style={{ marginTop: 12, fontSize: 13 }}>
                        <strong>Matched:</strong>{" "}
                        {result.matched_keywords.join(", ") || "None"}
                      </p>
                    )}

                    {result.missing_keywords && (
                      <p style={{ marginTop: 8, fontSize: 13 }}>
                        <strong>Missing:</strong>{" "}
                        {result.missing_keywords.join(", ") || "None"}
                      </p>
                    )}

                    <button
                      style={{
                        ...styles.button,
                        marginTop: 15,
                      }}
                      onClick={() => loadQuestion(selectedSkill)}
                    >
                      Next question
                    </button>
                  </div>
                )}
              </section>
            )}

            {/* MOCK INTERVIEW */}
            {activePage === "Mock Interview" && (
              <section style={styles.card}>
                <h3 style={styles.sectionTitle}>
                  <MessageSquare
                    size={19}
                    style={{ verticalAlign: "middle" }}
                  />{" "}
                  Mock Interview Practice
                </h3>

                <p style={styles.smallText}>
                  Practice role-based technical, HR, or mixed interview
                  questions. Answers receive automated rubric-based
                  keyword evaluation.
                </p>

                <div
                  style={{
                    display: "flex",
                    gap: 12,
                    flexWrap: "wrap",
                    margin: "18px 0",
                  }}
                >
                  <div style={{ flex: "1 1 180px" }}>
                    <label style={styles.label}>Interview type</label>
                    <select
                      value={interviewType}
                      onChange={(event) =>
                        setInterviewType(event.target.value)
                      }
                      disabled={!!interviewSession && !interviewReport}
                      style={{ ...styles.input, marginTop: 7 }}
                    >
                      <option value="technical">Technical</option>
                      <option value="hr">HR</option>
                      <option value="mixed">Mixed</option>
                    </select>
                  </div>

                  <div style={{ flex: "1 1 140px" }}>
                    <label style={styles.label}>Number of questions</label>
                    <select
                      value={interviewCount}
                      onChange={(event) =>
                        setInterviewCount(Number(event.target.value))
                      }
                      disabled={!!interviewSession && !interviewReport}
                      style={{ ...styles.input, marginTop: 7 }}
                    >
                      {[3, 5, 8, 10, 15].map((count) => (
                        <option key={count} value={count}>
                          {count} questions
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <p style={styles.smallText}>
                  Target role:{" "}
                  <strong>
                    {profile?.target_role || selectedRole}
                  </strong>
                </p>

                <button
                  style={styles.button}
                  onClick={startInterview}
                  disabled={interviewLoading || (!!interviewSession && !interviewReport)}
                >
                  {interviewLoading
                    ? "Please wait..."
                    : interviewReport
                      ? "Start another interview"
                      : interviewSession
                        ? "Interview in progress"
                        : "Start mock interview"}
                </button>

                {interviewSession && (
                  <div
                    style={{
                      marginTop: 20,
                      padding: 15,
                      background: "#f8f7ff",
                      borderRadius: 12,
                    }}
                  >
                    <p style={styles.smallText}>
                      Session ID: {interviewSession.session_id}
                    </p>
                    <p style={styles.smallText}>
                      Type: {interviewSession.interview_type}
                    </p>
                    <p style={styles.smallText}>
                      Total questions: {interviewSession.total_questions}
                    </p>
                  </div>
                )}

                {interviewQuestion && (
                  <div
                    style={{
                      marginTop: 20,
                      padding: 20,
                      border: "1px solid #e3defd",
                      borderRadius: 12,
                    }}
                  >
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        gap: 10,
                        flexWrap: "wrap",
                      }}
                    >
                      <span style={styles.pill}>
                        Question {interviewQuestion.question_number} of{" "}
                        {interviewQuestion.total_questions}
                      </span>
                      <span style={styles.pill}>
                        {interviewQuestion.difficulty || "Interview"}
                      </span>
                    </div>

                    <p style={styles.smallText}>
                      Skill: {interviewQuestion.skill || "General"}
                    </p>

                    <h3 style={{ fontSize: 18, lineHeight: 1.5 }}>
                      {interviewQuestion.question}
                    </h3>

                    <textarea
                      value={interviewAnswer}
                      onChange={(event) =>
                        setInterviewAnswer(event.target.value)
                      }
                      rows={5}
                      placeholder="Write your interview answer here..."
                      disabled={!!interviewResult}
                      style={{
                        ...styles.input,
                        resize: "vertical",
                        background: "#fff",
                      }}
                    />

                    {!interviewResult && (
                      <button
                        style={{ ...styles.button, marginTop: 12 }}
                        onClick={submitInterviewAnswer}
                        disabled={interviewSubmitting}
                      >
                        {interviewSubmitting
                          ? "Evaluating..."
                          : "Submit interview answer"}
                      </button>
                    )}
                  </div>
                )}

                {interviewResult && (
                  <div
                    style={{
                      marginTop: 18,
                      padding: 18,
                      border: "1px solid #d8d2ff",
                      borderRadius: 12,
                    }}
                  >
                    <h3 style={styles.sectionTitle}>
                      Answer evaluation
                    </h3>
                    <div style={styles.metric}>
                      {Number(interviewResult.score ?? 0).toFixed(1)}%
                    </div>
                    <p style={styles.smallText}>
                      {interviewResult.feedback}
                    </p>

                    {interviewResult.matched_keywords && (
                      <p style={{ fontSize: 13 }}>
                        <strong>Matched:</strong>{" "}
                        {interviewResult.matched_keywords.join(", ") || "None"}
                      </p>
                    )}

                    {interviewResult.missing_keywords && (
                      <p style={{ fontSize: 13 }}>
                        <strong>Missing:</strong>{" "}
                        {interviewResult.missing_keywords.join(", ") || "None"}
                      </p>
                    )}

                    <p style={styles.smallText}>
                      Interview average:{" "}
                      {Number(interviewResult.average_score ?? 0).toFixed(2)}%
                    </p>

                    {interviewResult.interview_completed ? (
                      <p style={{ color: "#239b68", fontWeight: 700 }}>
                        Interview completed. Your report is ready below.
                      </p>
                    ) : (
                      <button
                        style={{ ...styles.button, marginTop: 10 }}
                        onClick={() =>
                          loadInterviewQuestion(interviewSession.session_id)
                        }
                        disabled={interviewLoading}
                      >
                        {interviewLoading ? "Loading..." : "Next question"}
                      </button>
                    )}
                  </div>
                )}

                {interviewReport && (
                  <div
                    style={{
                      marginTop: 22,
                      padding: 18,
                      border: "1px solid #d8d2ff",
                      borderRadius: 12,
                    }}
                  >
                    <h3 style={styles.sectionTitle}>
                      <Award
                        size={19}
                        style={{ verticalAlign: "middle" }}
                      />{" "}
                      Interview report
                    </h3>

                    <div style={styles.metric}>
                      {Number(interviewReport.average_score ?? 0).toFixed(2)}%
                    </div>

                    <p style={styles.smallText}>
                      {interviewReport.answered_questions} of{" "}
                      {interviewReport.total_questions} questions answered
                    </p>

                    {(interviewReport.results || []).map((item) => (
                      <div
                        key={item.question_number}
                        style={{
                          padding: "13px 0",
                          borderBottom: "1px solid #eeeef4",
                        }}
                      >
                        <strong>
                          Q{item.question_number}. {item.question}
                        </strong>
                        <p style={styles.smallText}>
                          Score: {Number(item.score ?? 0).toFixed(1)}%
                        </p>
                        <p style={styles.smallText}>
                          {item.feedback}
                        </p>
                      </div>
                    ))}
                  </div>
                )}

                <div style={{ marginTop: 24 }}>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: 10,
                    }}
                  >
                    <h3 style={styles.sectionTitle}>
                      Previous interviews
                    </h3>
                    <button
                      style={styles.secondaryButton}
                      onClick={loadInterviewHistory}
                    >
                      <RefreshCw size={14} /> Refresh
                    </button>
                  </div>

                  {interviewHistory.length === 0 ? (
                    <p style={styles.smallText}>
                      No previous interviews loaded. Start an interview
                      or click Refresh.
                    </p>
                  ) : (
                    interviewHistory.map((item, index) => (
                      <div
                        key={item.session_id || item.id || index}
                        style={{
                          padding: "12px 0",
                          borderBottom: "1px solid #eeeef4",
                        }}
                      >
                        <strong>
                          Session #{item.session_id || item.id}
                        </strong>
                        <p style={styles.smallText}>
                          {item.target_role || "Role not available"} ?{" "}
                          {item.interview_type || "Interview"} ?{" "}
                          {item.status || "Unknown"}
                        </p>
                        <p style={styles.smallText}>
                          Average score:{" "}
                          {Number(item.average_score ?? 0).toFixed(2)}%
                        </p>
                      </div>
                    ))
                  )}
                </div>
              </section>
            )}

            {/* PROFILE */}
            {activePage === "Profile" && (
              <section style={styles.card}>
                <h3 style={styles.sectionTitle}>
                  Student details
                </h3>

                {[
                  ["Name", profile?.name],
                  ["Email", profile?.email],
                  ["Degree", profile?.degree],
                  ["Branch", profile?.branch],
                  ["Year", profile?.year],
                  ["CGPA", profile?.cgpa],
                  ["Target role", profile?.target_role],
                  ["Target company", profile?.target_company],
                  [
                    "Skills",
                    Array.isArray(profile?.skills)
                      ? profile.skills.join(", ")
                      : profile?.skills,
                  ],
                ].map(([label, value]) => (
                  <div
                    key={label}
                    style={{
                      display: "grid",
                      gridTemplateColumns: "150px 1fr",
                      gap: 12,
                      padding: "12px 0",
                      borderBottom: "1px solid #eeeef4",
                    }}
                  >
                    <span style={styles.label}>{label}</span>

                    <strong
                      style={{
                        fontSize: 14,
                        overflowWrap: "anywhere",
                      }}
                    >
                      {value ?? "Not available"}
                    </strong>
                  </div>
                ))}
              </section>
            )}
          </>
        )}

        <footer
          style={{
            marginTop: 28,
            color: "#9693a6",
            fontSize: 11,
          }}
        >
          AI Personal Placement Coach · Prototype version
        </footer>
      </main>
    </div>
  );
}
