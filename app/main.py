from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .auth import router as auth_router
from .ai.router import router as ai_router
from .api import api as api_router

app = FastAPI(
    title="B2B Fraud Platform — Backend Demo",
    version="0.1.0",
    description="Swagger-first backend demo with optional integrations in DEMO_MODE."
)

origins = [settings.CORS_ORIGINS]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(ai_router)
app.include_router(api_router)

@app.get("/health", tags=["meta"])
def health():
    return {"ok": True, "demo_mode": settings.DEMO_MODE}
