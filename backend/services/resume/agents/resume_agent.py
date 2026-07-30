from pydantic import BaseModel, Field
from typing import List
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from services.resume.config.llm import groq_llm

# Pydantic Schema for LLM Output
class ResumeAnalysisOutput(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    summary: str = ""
    skills: List[str] = []
    projects: List[str] = []
    education: List[str] = []
    experience: List[str] = []
    strengths: List[str] = []
    weaknesses: List[str] = []
    missing_skills: List[str] = []
    suggested_role: str = ""
    score: int = Field(ge=0, le=100, default=0)
    recommendations: List[str] = []

# Resume Agent
async def analyze_resume(resume_text: str) -> ResumeAnalysisOutput:
    structured_llm = groq_llm.with_structured_output(ResumeAnalysisOutput)
    
    system_message = SystemMessage(content="""
    You are an Expert ATS Resume Analyzer.
    Analyze the given resume and extract the following information:
    - Full Name, Email, Phone Number
    - Professional Summary
    - Technical Skills, Projects, Education, Experience
    - Strengths, Weaknesses, Missing Skills
    - Suggested Job Role
    - ATS Score (0-100)
    - Recommendations
    """)
    
    response = await structured_llm.ainvoke([system_message, HumanMessage(content=resume_text)])
    return response  # Already validated Pydantic object!
