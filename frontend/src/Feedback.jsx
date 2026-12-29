import { useState } from "react";
import { authFetch } from "./auth";

export default function Feedback({ api }) {
  const [open, setOpen] = useState(false);
  const [rating, setRating] = useState(0);
  const [category, setCategory] = useState("");
  const [message, setMessage] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  const buttonStyle = {
    border: "none",
    borderRadius: "10px",
    padding: "10px 18px",
    background: "#6c5ce7",
    color: "#fff",
    cursor: "pointer",
    fontWeight: 600,
    fontSize: "14px",
  };

  const inputStyle = {
    width: "100%",
    boxSizing: "border-box",
    padding: "12px",
    border: "1px solid #d1d5db",
    borderRadius: "8px",
    background: "transparent",
    color: "inherit",
    font: "inherit",
  };

  async function submitFeedback(event) {
    event.preventDefault();

    setLoading(true);
    setStatus("");

    try {
      const response = await authFetch(`${api}/feedback/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          rating: rating || null,
          category: category || null,
          message: message.trim() || null,
        }),
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Feedback submission failed."
        );
      }

      setRating(0);
      setCategory("");
      setMessage("");
      setStatus("Thank you! Your feedback was saved.");
    } catch (error) {
      setStatus(error.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section
      style={{
        margin: "32px 0 16px",
        padding: "16px 0",
        borderTop: "1px solid #94a3b855",
      }}
    >
      {!open ? (
        <button
          type="button"
          onClick={() => setOpen(true)}
          style={{
            ...buttonStyle,
            background: "transparent",
            color: "inherit",
            border: "1px solid #94a3b8",
            fontWeight: 500,
          }}
        >
          ☆ Send Feedback
        </button>
      ) : (
        <div
          style={{
            maxWidth: "480px",
            padding: "24px",
            border: "1px solid #94a3b855",
            borderRadius: "16px",
          }}
        >
          <h3 style={{ marginTop: 0 }}>
            Help improve Placement Coach
          </h3>

          <p style={{ opacity: 0.7, fontSize: "14px" }}>
            If you're interested in helping me improve Placement Coach, I'd be grateful if you could share your experience. Your suggestions, honest opinions, and even small difficulties will help me understand what I can do better.
          </p>

          <form onSubmit={submitFeedback}
            style={{ display: "grid", gap: "16px" }}
          >
            <div>
              <p>How would you rate your experience?</p>

              <div style={{ display: "flex", gap: "10px" }}>
                {[1, 2, 3, 4, 5].map((value) => (
                  <button
                    key={value}
                    type="button"
                    aria-label={`Rate ${value} out of 5`}
                    aria-pressed={rating === value}
                    onClick={() => setRating(value)}
                    style={{
                      fontSize: "30px",
                      background: "transparent",
                      border: "none",
                      cursor: "pointer",
                      padding: "2px",
                      color:
                        value <= rating
                          ? "#eab308"
                          : "#94a3b8",
                    }}
                  >
                    {value <= rating ? "★" : "☆"}
                  </button>
                ))}
              </div>
            </div>

            <select
              value={category}
              onChange={(event) =>
                setCategory(event.target.value)
              }
              style={inputStyle}
            >
              <option value="">Select category</option>
              <option value="Bug">Bug</option>
              <option value="Feature Request">
                Feature Request
              </option>
              <option value="User Experience">
                User Experience
              </option>
              <option value="Other">Other</option>
            </select>

            <textarea
              value={message}
              onChange={(event) =>
                setMessage(event.target.value)
              }
              placeholder="What can we improve?"
              maxLength={1000}
              rows={4}
              style={inputStyle}
            />

            <div style={{ display: "flex", gap: "12px" }}>
              <button
                type="submit"
                disabled={loading}
                style={buttonStyle}
              >
                {loading ? "Submitting..." : "Submit Feedback"}
              </button>

              <button
                type="button"
                onClick={() => setOpen(false)}
                style={{
                  ...buttonStyle,
                  background: "transparent",
                  color: "inherit",
                  border: "1px solid #94a3b8",
                }}
              >
                Close
              </button>
            </div>
          </form>
        </div>
      )}

      {status && (
        <p role="status" style={{ fontSize: "14px" }}>
          {status}
        </p>
      )}
    </section>
  );
}
