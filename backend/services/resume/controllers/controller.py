from fastapi import UploadFile, File, HTTPException, Header
from services.resume.middleware.pdf_handler import validate_pdf_file, validate_file_size
from services.resume.utils.pdf import extract_text_from_pdf
from services.resume.models.resume_model import Resume
from services.resume.agents.resume_agent import analyze_resume
from services.resume.utils.cache import resume_cache
from datetime import datetime

async def upload_resume(file: UploadFile = File(...), 
                        x_user_id: str = Header(...)):
    """Upload and process resume"""
    try:
        # 1-3. Validation
        validate_pdf_file(file)
        contents = await file.read()
        validate_file_size(contents)
        
        # 4. Extract text
        extracted_text = extract_text_from_pdf(contents)
        
        # 5. Call LLM Agent
        ai_response = await analyze_resume(extracted_text)
        
        # 6. Prepare data
        resume_data = {
            **ai_response.model_dump(),
            "extracted_text": extracted_text,
            "updated_at": datetime.utcnow()
        }
        
        # 7. Upsert logic
        existing_resume = await Resume.find_one(Resume.user_id == x_user_id)
        
        if existing_resume:
            for key, value in resume_data.items():
                setattr(existing_resume, key, value)
            await existing_resume.save()
            resume = existing_resume
        else:
            resume = Resume(user_id=x_user_id, **resume_data)
            await resume.insert()

        # 8. Cache logic
        resume_dict = resume.model_dump(mode="json")
        await resume_cache.set_cached_resume(x_user_id, resume_dict)
        
        
        # 9. Return ALL data using model_dump()
        return {
            "success": True,
            "message": "Resume analyzed successfully",
            "data": resume_dict 
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")

async def get_resume(x_user_id: str = Header(...)):
    """Get resume with cache-first strategy"""
    try:
        # 1. Try cache first
        cached_resume = await resume_cache.get_cached_resume(x_user_id)
        
        if cached_resume:
            return {
                "success": True,
                "message": "Resume retrieved from cache",
                "data": cached_resume,
                "cached": True
            }
        
        # 2. Cache miss - query MongoDB
        resume = await Resume.find_one(Resume.user_id == x_user_id)
        
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        resume_dict = resume.model_dump(mode="json")
        
        # 3. Store in cache for next time
        await resume_cache.set_cached_resume(x_user_id, resume_dict)
        
        return {
            "success": True,
            "message": "Resume retrieved from database",
            "data": resume_dict,
            "cached": False
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving resume: {str(e)}")


async def delete_resume(user_id: str):
    """Delete resume and invalidate cache"""
    try:
        # 1. Delete from MongoDB
        resume = await Resume.find_one(Resume.user_id == user_id)
        
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        await resume.delete()
        
        # 2. Invalidate cache
        await resume_cache.invalidate_cache(user_id)
        
        return {
            "success": True,
            "message": "Resume deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting resume: {str(e)}")