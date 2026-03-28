from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.firebase_init import init_firebase
from app.config import settings
from app.routes import auth, health, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize Firebase
    try:
        init_firebase()
    except Exception:
        # Allow startup without Firebase in local dev
        if settings.environment != "development":
            raise
    yield
    # Shutdown: cleanup


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

# CORS — restrict in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
