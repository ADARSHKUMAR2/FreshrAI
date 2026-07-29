from fastapi import FastAPI
from dotenv import load_dotenv
import os
import uvicorn

load_dotenv()

app = FastAPI()

PORT = int(os.getenv("PORT", 8000))

@app.get("/")
async def root():
    return {"message": "Hello from Gateway"}

if __name__ == "__main__":
    print(f"Gateway started on {PORT}")
    uvicorn.run(
        "main:app",  
        host="0.0.0.0",
        port=PORT,
        reload=True  
    )