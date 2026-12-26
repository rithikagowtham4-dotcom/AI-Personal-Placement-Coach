import { useState } from "react";

const API = "http://127.0.0.1:8000";

const inputStyle = {
  width: "100%",
  padding: "11px",
  border: "1px solid #d8d8e2",
  borderRadius: 8,
  boxSizing: "border-box",
};

export default function Registration({ onRegistered }) {
  const [form, setForm] = useState({
    name: "",
    email: "",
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

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function register(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API}/profile/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          ...form,
          year: Number(form.year),
          cgpa: Number(form.cgpa),
          skills: form.skills
            .split(",")
            .map((skill) => skill.trim())
            .filter(Boolean),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Please check your registration details."
        );
      }

      if (!data.student_id) {
        throw new Error("Student ID was not returned.");
      }

      onRegistered(data.student_id);
    } catch (err) {
      setError(err.message || "Registration failed.");
    } finally {
      setLoading(false);
    }
  }

  const fields = [
    ["name", "Full name", "text"],
    ["email", "Email address", "email"],
    ["degree", "Degree", "text"],
    ["branch", "Branch / specialization", "text"],
    ["year", "Academic year", "number"],
    ["cgpa", "CGPA (0–10)", "number"],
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
        onSubmit={register}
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
        <p>Create your student profile to get started.</p>

        <div style={{ display: "grid", gap: 14 }}>
          {fields.map(([name, label, type]) => (
            <label key={name}>
              <span
                style={{
                  display: "block",
                  marginBottom: 6,
                  fontSize: 14,
                }}
              >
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
                  name === "year"
                    ? 1
                    : name === "cgpa"
                      ? 0
                      : undefined
                }
                max={
                  name === "year"
                    ? 5
                    : name === "cgpa"
                      ? 10
                      : undefined
                }
                step={name === "cgpa" ? 0.01 : undefined}
              />
            </label>
          ))}
        </div>

        {error && (
          <p style={{ color: "#b42318" }}>{error}</p>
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
          {loading ? "Creating profile..." : "Create profile"}
        </button>
      </form>
    </main>
  );
}