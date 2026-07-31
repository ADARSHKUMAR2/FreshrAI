import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv
import uvicorn

from services.auth.config.db import connect_db, disconnect_db
from services.auth.config.firebase import initialize_firebase
from shared.redis_client import get_redis_client, close_redis_client

from services.auth.routes.routes import router as auth_router
from shared.exception_handlers import register_exception_handlers

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Auth service starting up...")
    initialize_firebase()
    await connect_db()
    await get_redis_client()  
    yield
    # Shutdown
    print("🛑 Auth service shutting down...")
    await disconnect_db()
    await close_redis_client() 

app = FastAPI(title="Auth Service", version="1.0.0", lifespan=lifespan)

app.include_router(auth_router)

PORT = int(os.getenv("PORT", 8001))

register_exception_handlers(app, service_name="Auth")

@app.get("/")
async def root():
    return {
        "message": "Auth Service API",
        "version": "1.0.0",
        "endpoints": {
            "login": "POST /api/login",
            "logout": "POST /api/logout",
            "me": "GET /api/me",
            "validate": "GET /api/session/validate",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health():
    from shared.redis_client import health_check
    redis_healthy = await health_check()
    return {
        "status": "ok" if redis_healthy else "degraded",
        "redis": "connected" if redis_healthy else "disconnected",
        "service" : "auth"
    }

if __name__ == "__main__":
    uvicorn.run("services.auth.main:app", host="0.0.0.0", port=PORT, reload=True)
