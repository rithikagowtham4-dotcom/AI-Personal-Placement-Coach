import { useState } from "react";
import { saveToken } from "./auth";

const API = "http://127.0.0.1:8000";

const inputStyle = {
  width: "100%",
  padding: 11,
  border: "1px solid #d8d8e2",
  borderRadius: 8,
  boxSizing: "border-box",
};

export default function Registration({ onRegistered }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    degree: "B.Tech",
    branch: "",
    year: 3,
    cgpa: "",
    skills: "",
    target_role: "AI/ML Engineer",
    target_company: "",
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function update(event) {
    const { name, value } = event.target;
    setForm((previous) => ({ ...previous, [name]: value }));
  }

  function changeMode(nextMode) {
    setMode(nextMode);
    setError("");
  }

  async function submit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const isLogin = mode === "login";

      const payload = isLogin
        ? {
            email: form.email,
            password: form.password,
          }
        : {
            ...form,
            year: Number(form.year),
            cgpa: Number(form.cgpa),
            skills: form.skills
              .split(",")
              .map((skill) => skill.trim())
              .filter(Boolean),
          };

      const response = await fetch(
        `${API}${isLogin ? "/auth/login" : "/profile/"}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Please check your details."
        );
      }

      if (!isLogin) {
        setForm((previous) => ({
          ...previous,
          password: "",
        }));
        setMode("login");
        setError("Account created. Please sign in.");
        return;
      }

      if (!data.access_token || !data.student?.student_id) {
        throw new Error("Invalid login response.");
      }

      saveToken(data.access_token);
      onRegistered(data.student.student_id);
    } catch (err) {
      setError(err.message || "Authentication failed.");
    } finally {
      setLoading(false);
    }
  }

  const fields = mode === "login"
    ? [
        ["email", "Email address", "email"],
        ["password", "Password", "password"],
      ]
    : [
        ["name", "Full name", "text"],
        ["email", "Email address", "email"],
        ["password", "Password (at least 12 characters)", "password"],
        ["degree", "Degree", "text"],
        ["branch", "Branch / specialization", "text"],
        ["year", "Academic year", "number"],
        ["cgpa", "CGPA (0-10)", "number"],
        ["skills", "Skills (comma-separated)", "text"],
        ["target_role", "Target job role", "text"],
        ["target_company", "Target company", "text"],
      ];

  return (
    <main
      style={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        background: "#f6f7fb",
        padding: 20,
        fontFamily: "Arial, sans-serif",
      }}
    >
      <form
        onSubmit={submit}
        style={{
          width: "100%",
          maxWidth: 500,
          background: "white",
          padding: 28,
          borderRadius: 16,
          boxSizing: "border-box",
          boxShadow: "0 8px 30px #0000000a",
        }}
      >
        <h1>AI Personal Placement Coach</h1>
        <p>
          {mode === "login"
            ? "Sign in to continue."
            : "Create your student account."}
        </p>

        <div style={{ display: "grid", gap: 14 }}>
          {fields.map(([name, label, type]) => (
            <label key={name}>
              <span style={{ display: "block", marginBottom: 6 }}>
                {label}
              </span>
              <input
                name={name}
                type={type}
                value={form[name]}
                onChange={update}
                style={inputStyle}
                required={name !== "skills"}
                min={
                  name === "year" ? 1 :
                  name === "cgpa" ? 0 : undefined
                }
                max={
                  name === "year" ? 5 :
                  name === "cgpa" ? 10 : undefined
                }
                minLength={
                  name === "password" && mode === "register"
                    ? 12 : undefined
                }
                maxLength={
                  name === "password" ? 128 : undefined
                }
                step={name === "cgpa" ? 0.01 : undefined}
                autoComplete={
                  name === "password"
                    ? mode === "login"
                      ? "current-password"
                      : "new-password"
                    : undefined
                }
              />
            </label>
          ))}
        </div>

        {error && (
          <p role="status" style={{ color: "#b42318" }}>
            {error}
          </p>
        )}

        <button
          type="submit"
          disabled={loading}
          style={{
            width: "100%",
            marginTop: 20,
            padding: 12,
            background: "#5146e5",
            color: "white",
            border: 0,
            borderRadius: 8,
            cursor: "pointer",
          }}
        >
          {loading
            ? "Please wait..."
            : mode === "login"
              ? "Sign in"
              : "Create account"}
        </button>

        <button
          type="button"
          onClick={() =>
            changeMode(mode === "login" ? "register" : "login")
          }
          style={{
            marginTop: 14,
            background: "transparent",
            border: 0,
            cursor: "pointer",
            color: "#5146e5",
          }}
        >
          {mode === "login"
            ? "Need an account? Register"
            : "Already registered? Sign in"}
        </button>
      </form>
    </main>
  );
}
