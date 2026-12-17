
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings
from app.db.mongodb import (
    connect_to_mongodb,
    close_mongodb,
    get_database
)

from api.routes.auth import router as auth_router
from app.websocket.routes import router as websocket_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    await connect_to_mongodb(
        settings.mongodb_uri,
        settings.mongodb_db
    )

    yield

    await close_mongodb()


app = FastAPI(
    title="MindSense Backend",
    version="0.2.0",
    description="Backend with JWT authentication.",
    lifespan=lifespan
)


# Authentication APIs
app.include_router(
    auth_router,
    prefix="/api/auth",
    tags=["Authentication"]
)


# WebSocket APIs
app.include_router(
    websocket_router,
    tags=["Realtime"]
)


@app.get("/")
async def root():

    return {
        "message": "MindSense backend is running"
    }


@app.get("/api/health")
async def health_check():

    database = get_database()

    await database.command("ping")

    return {
        "status": "ok",
        "database": "connected"
    }
