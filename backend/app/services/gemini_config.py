import os

DEFAULT_MODELS = (
    "gemini-flash-lite-latest,"
    "gemini-3.8-flash,"
    "gemini-3.5-flash"
)

MODEL_CANDIDATES = list(dict.fromkeys(
    model.strip()
    for model in os.getenv("GEMINI_MODELS", DEFAULT_MODELS).split(",")
    if model.strip()
))

if not MODEL_CANDIDATES:
    raise RuntimeError("GEMINI_MODELS must contain at least one model")

REQUEST_TIMEOUT_MS = 15000
