from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import campaigns, chat

app = FastAPI(title="Meta Ads Manager — Protótipo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(campaigns.router, prefix="/api")
app.include_router(chat.router, prefix="/api")


@app.get("/api/health")
async def health():
    settings = get_settings()
    return {
        "status": "ok",
        "meta_mode": settings.meta_mode,
        "agent_backend": settings.agent_backend,
        "model": settings.anthropic_model,
    }
