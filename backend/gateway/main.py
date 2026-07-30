import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from dotenv import load_dotenv
# Can import directly from package
from gateway.utils import setup_cors, register_proxy, register_proxy_with_header

import uvicorn

load_dotenv()

# Define lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Gateway starting up...")
    yield  # Application runs here
    # Shutdown
    print("🛑 Gateway shutting down...")
    if hasattr(app.state, "proxy_clients"):
        for client in app.state.proxy_clients:
            await client.aclose()
        print("✅ All proxy clients closed successfully")

# Initialize FastAPI with lifespan
app = FastAPI(
    title="API Gateway", 
    version="1.0.0",
    lifespan=lifespan  # ✅ Modern approach
)

setup_cors(app)

PORT = int(os.getenv("PORT", 8000))

# Register proxy routes
register_proxy(
    app, 
    path_prefix="/auth", 
    target_url=os.getenv("AUTH_SERVICE_URL", "http://127.0.0.1:8001")
)

@app.get("/")
async def root():
    return {"message": "Hello from Gateway", "status": "healthy"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "gateway"}

def main():
    print(f"🚀 Gateway server booting up on port {PORT}...")
    print(f"📍 Proxying /auth to {os.getenv('AUTH_SERVICE_URL', 'http://127.0.0.1:8001')}")
    uvicorn.run(
        "main:app", 
        host="0.0.0.0",
        port=PORT, 
        reload=True
    )

if __name__ == "__main__":
    main()
