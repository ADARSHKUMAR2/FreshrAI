import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv
import uvicorn

from services.resume.config.db import connect_db, disconnect_db
from shared.redis_client import get_redis_client, close_redis_client
from services.resume.routes.routes import router as resume_router  
from shared.exception_handlers import register_exception_handlers
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Resume service starting up...")
    # initialize_firebase()
    await connect_db()
    await get_redis_client()  
    yield
    # Shutdown
    print("🛑 Resume service shutting down...")
    await disconnect_db()
    await close_redis_client() 

app = FastAPI(title="Resume Service", version="1.0.0", lifespan=lifespan)

app.include_router(resume_router)

register_exception_handlers(app, service_name="Resume Service")

PORT = int(os.getenv("PORT", 8002))

@app.get("/")
async def root():
    return {
        "message": "Resume Service API"
    }

@app.get("/health")
async def health():
    from shared.redis_client import health_check
    redis_healthy = await health_check()
    return {
        "status": "ok" if redis_healthy else "degraded",
        "redis": "connected" if redis_healthy else "disconnected",
        "service" : "resume"
    }

if __name__ == "__main__":
    uvicorn.run("services.resume.main:app", host="0.0.0.0", port=PORT, reload=True)
