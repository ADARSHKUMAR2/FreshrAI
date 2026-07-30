"""
CORS configuration for the API Gateway
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()


def setup_cors(app: FastAPI) -> None:
    """
    Configure CORS middleware for the FastAPI application
    
    Args:
        app: FastAPI application instance
    """
    # Get allowed origins from environment
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
    
    # Parse multiple origins if comma-separated
    allowed_origins = [
        origin.strip() 
        for origin in frontend_url.split(",")
    ]
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,  # Required for cookies/sessions
        allow_methods=["*"],      # Allow all HTTP methods
        allow_headers=["*"],      # Allow all headers
        max_age=600,              # Cache preflight requests for 10 minutes
    )
    
    print(f"✅ CORS enabled for origins: {', '.join(allowed_origins)}")


def setup_cors_production(app: FastAPI, allowed_origins: list[str]) -> None:
    """
    Configure CORS for production with specific origins
    
    Args:
        app: FastAPI application instance
        allowed_origins: List of allowed origin URLs
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
        allow_headers=["Content-Type", "Authorization", "Cookie"],
        max_age=3600,  # 1 hour
    )
    
    print(f"✅ Production CORS enabled for: {', '.join(allowed_origins)}")
