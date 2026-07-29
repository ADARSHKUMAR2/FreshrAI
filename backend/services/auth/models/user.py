from beanie import Document
from pydantic import Field, EmailStr
from typing import Optional
from datetime import datetime

class User(Document):
    firebase_uid: str = Field(..., unique=True, description="Firebase UID")
    name: str = Field(..., min_length=1)
    email: EmailStr = Field(..., unique=True)
    interview_coin: int = Field(default=150, ge=0)
    
    # Timestamps (Beanie handles these automatically if you want)
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "users"  # MongoDB collection name
        # Beanie will create indexes for unique fields automatically
        indexes = [
            "firebase_uid",  # Index for fast lookups
            "email"
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "firebase_uid": "abc123xyz",
                "name": "John Doe",
                "email": "john@example.com",
                "interview_coin": 150
            }
        }
