from fastapi import APIRouter, UploadFile, File, Header, HTTPException
from services.resume.controllers.controller import (
    upload_resume,
    get_resume,
    delete_resume
)

router = APIRouter(prefix="/api", tags=["resume"])

@router.post("/upload")
async def upload_resume_endpoint(
    file: UploadFile = File(...),
    x_user_id: str = Header(...)
):
    """
    Upload and analyze resume
    User ID is automatically injected by gateway via X-User-Id header
    """
    return await upload_resume(file, x_user_id)

@router.get("/getResume")
async def get_resume_endpoint(x_user_id: str = Header(...)):
    """Get user's resume with cache-first strategy"""
    return await get_resume(x_user_id)

@router.delete("/")
async def delete_resume_endpoint(x_user_id: str = Header(...)):
    """Delete user's resume and invalidate cache"""
    return await delete_resume(x_user_id)

@router.get("/stats")
async def get_resume_stats(x_user_id: str = Header(...)):
    """Get resume analysis statistics"""
    resume_data = await get_resume(x_user_id)
    
    if not resume_data["success"]:
        return resume_data
    
    data = resume_data["data"]
    
    # Compute counts for list fields
    list_fields = ["skills", "projects", "education", "experience", "strengths", "weaknesses", "missing_skills", "recommendations"]
    counts = {f"{field}_count": len(data.get(field, [])) for field in list_fields}
    
    return {
        **resume_data,  
        "stats": {
            "score": data.get("score", 0),
            "suggested_role": data.get("suggested_role", ""),
            **counts  
        }
    }

