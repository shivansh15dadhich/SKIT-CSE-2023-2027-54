
from fastapi import FastAPI
from app.websocket.routes import router as websocket_router

app = FastAPI(
    title="MindSense Backend",
    version="0.1.0",
    description="Backend foundation for the MindSense project.",
)

# Register WebSocket router
app.include_router(websocket_router, tags=["realtime"])


@app.get("/")
async def root():
    return {"message": "MindSense backend is running"}


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "database": "not_connected"
    }
