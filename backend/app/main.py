"""
BlogAI — FastAPI application entry point.

Usage:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import init_db
from app.routes import auth, posts, categories, schedule, agents, settings

# ── Application factory ──────────────────────────────────────────────────────

app = FastAPI(
    title="BlogAI API",
    description="AI-powered blog management platform",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "https://blogai.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup ──────────────────────────────────────────────────────────────────

@app.on_event("startup")
def on_startup():
    """Initialise database tables on first run."""
    init_db()


# ── Health check ─────────────────────────────────────────────────────────────

@app.get("/api/health")
def health_check():
    return {"status": "ok", "version": "0.1.0"}


# ── Global error handler ─────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch unhandled exceptions and return a structured JSON error."""
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."},
    )


# ── Register routers ─────────────────────────────────────────────────────────

app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(categories.router)
app.include_router(schedule.router)
app.include_router(agents.router)
app.include_router(settings.router)
