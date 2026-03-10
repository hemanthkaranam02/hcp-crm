from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.database import create_tables
from routes.interactions import router as interactions_router
from routes.chat import router as chat_router

app = FastAPI(
    title="HCP CRM API",
    description="AI-First CRM for Healthcare Professional Interaction Management",
    version="1.0.0",
)

# ─── CORS ───────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Create DB tables on startup ─────────────
@app.on_event("startup")
def on_startup():
    create_tables()
    print("✅ Database tables created/verified")

# ─── Routes ──────────────────────────────────
app.include_router(interactions_router, prefix="/api")
app.include_router(chat_router, prefix="/api")

# ─── Health check ────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "message": "HCP CRM API is live",
        "docs": "/docs",
    }

@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
