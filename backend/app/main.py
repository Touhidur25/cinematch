
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.services.recommendation_service import recommendation_service

from backend.app.api.routes.recommendations import router as recommendation_router
from backend.app.api.routes.movies import router as movies_router
from backend.app.api.routes.auth import router as auth_router
from backend.app.api.routes.ratings import router as ratings_router
from backend.app.api.routes.collections import router as collections_router
from backend.app.api.routes.admin import router as admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("\nStarting Movie Recommendation API...")

    recommendation_service.load_engine()
    app.state.recommendation_service = recommendation_service

    print("Movie Recommendation API is ready!")

    yield

    print("\nShutting down Movie Recommendation API...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Backend API for Movie Recommendation System",
    debug=settings.debug,
    lifespan=lifespan,
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API Routes
app.include_router(
    recommendation_router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    movies_router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    auth_router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    ratings_router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    collections_router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    admin_router,
    prefix=settings.api_v1_prefix,
)


@app.get("/")
def root():
    return {
        "message": "Movie Recommendation API is running!",
        "version": settings.app_version,
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "recommendation_engine": recommendation_service.get_status(),
    }
