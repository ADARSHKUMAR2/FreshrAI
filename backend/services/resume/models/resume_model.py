from beanie import Document
from pydantic import Field
from typing import List, Optional
from datetime import datetime

class Resume(Document):
    user_id: str = Field(..., description="Firebase UID of the user")
    extracted_text: str = Field(..., description="Raw text extracted from resume")
    score: int = Field(default=0, ge=0, le=100)
    summary: str = ""
    name: str = ""
    email: str = ""
    phone: str = ""
    education: List[str] = []
    skills: List[str] = []
    projects: List[str] = []
    experience: List[str] = []
    strengths: List[str] = []
    weaknesses: List[str] = []
    missing_skills: List[str] = []
    suggested_role: str = ""
    recommendations: List[str] = []
    
    # Timestamps (Beanie handles these automatically if you want)
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "resumes"
        indexes = [
            "user_id"
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "abc123xyz",
                "extracted_text": "Full resume text...",
                "score": 85,
                "summary": "Experienced software engineer...",
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone": "123-456-7890",
                "education": ["B.Sc. in Computer Science"],
                "skills": ["Python", "FastAPI", "React"],
                "projects": ["Built a resume parser..."],
                "experience": ["Software Engineer at XYZ..."],
                "strengths": ["Problem-solving"],
                "weaknesses": ["Public speaking"],
                "missing_skills": ["Docker", "Kubernetes"],
                "suggested_role": "Senior Software Engineer",
                "recommendations": ["Add more details to projects"]
            }
        }
