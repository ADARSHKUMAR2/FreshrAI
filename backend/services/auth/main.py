import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv
import uvicorn
from config.db import connect_db, disconnect_db 
from config.firebase import initialize_firebase

load_dotenv()

# Lifespan with DB connection
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🚀 Auth service starting up...")
    initialize_firebase()
    await connect_db()  # ✅ Connect to MongoDB here
    yield
    # Shutdown
    print("🛑 Auth service shutting down...")
    await disconnect_db()  # ✅ Disconnect here

app = FastAPI(
    title="Auth Service",
    version="1.0.0",
    lifespan=lifespan  # ✅ Use lifespan
)

PORT = int(os.getenv("PORT", 8001))

@app.get("/")
async def root():
    return {"message": "Hello from Auth-service"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "auth"}

if __name__ == "__main__":
    print(f"Auth-service started on {PORT}")
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
