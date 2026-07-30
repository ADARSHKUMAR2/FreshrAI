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

    print(f"🔍 is_auth called")
    print(f"🔍 Session cookie value: {session}")

    try:
        # 1. Check if session cookie exists
        session_id = session
        
        if not session_id:
            print(f"❌ No session cookie found")
            raise HTTPException(status_code=401, detail="Unauthorized")
        
        print(f"🔍 Looking up session in Redis: session:{session_id}")
        redis_client = await get_redis_client()
        session_data = await redis_client.get(f"session:{session_id}")
        
        print(f"🔍 Redis returned: {session_data}")
        
        if not session_data:
            print(f"❌ Session not found in Redis")
            raise HTTPException(status_code=401, detail="Session Expired")
        
        user = json.loads(session_data)
        print(f"✅ User authenticated: {user.get('email')}")
        return user
        
    except HTTPException:
        raise
    except Exception as error:
        print(f"❌ Unexpected error: {error}")
        raise HTTPException(status_code=500, detail=str(error))