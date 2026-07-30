from fastapi import Request, HTTPException, Cookie
from typing import Optional
import json
from shared.redis_client import get_redis_client

async def is_auth(request: Request, session: Optional[str] = Cookie(None)):
    """
    Authentication middleware to validate session from cookie
    
    Args:
        request: FastAPI Request object
        session: Session ID from cookie
        
    Returns:
        User data from session
        
    Raises:
        HTTPException: If unauthorized or session expired
    """
    try:
        # 1. Check if session cookie exists
        session_id = session
        
        if not session_id:
            raise HTTPException(
                status_code=401, 
                detail="Unauthorized"
            )
        
        # 2. Get session from Redis
        redis_client = await get_redis_client()
        session_data = await redis_client.get(f"session:{session_id}")
        
        if not session_data:
            raise HTTPException(
                status_code=401,
                detail="Session Expired"
            )
        
        # 3. Parse session data and attach to request
        user = json.loads(session_data)
        request.state.user = user
        
        return user
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
