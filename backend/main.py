"""
main.py - FastAPI application entry point.

Initializes the app, enables CORS for frontend, and registers all routes.

Run with:
    uvicorn backend.main:app --reload
    or from project root:
    python -m uvicorn backend.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.music import router as music_router

# ── App initialization ────────────────────────────────────────────────────────
app = FastAPI(
    title       = "Deep Songwriter API",
    description = "AI Music & Lyrics Generator Backend",
    version     = "1.0.0",
)

# ── CORS middleware ───────────────────────────────────────────────────────────
# Allows the React frontend (localhost:3000) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],   # replace with specific origin in production
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── Register routes ───────────────────────────────────────────────────────────
app.include_router(music_router, prefix="/api", tags=["Music Generation"])


# ── Health check ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def health_check():
    """Simple health check endpoint."""
    return {
        "status"  : "running",
        "project" : "Deep Songwriter",
        "version" : "1.0.0",
    }


# ── Dev entry point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
