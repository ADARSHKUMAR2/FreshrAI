
"""
Shared session management utilities for all microservices
"""
import uuid
import json
from typing import Optional, Dict, Any
from fastapi import HTTPException
from .redis_client import get_redis_client

class SessionManager:
    """Session management using Redis"""
    
    def __init__(self, prefix: str = "session"):
        self.prefix = prefix
        self.default_expiry = 7 * 24 * 60 * 60  # 7 days
    
    async def create_session(self, user_data: Dict[str, Any], expiry_seconds: Optional[int] = None) -> str:
        """
        Create a new session and store in Redis
        
        Args:
            user_data: User information to store in session
            expiry_seconds: Session expiry time (defaults to 7 days)
        
        Returns:
            str: Session ID (UUID)
        """
        session_id = str(uuid.uuid4())
        expiry = expiry_seconds or self.default_expiry
        
        redis_client = await get_redis_client()
        session_key = f"{self.prefix}:{session_id}"
        
        # Store as JSON for better structure
        await redis_client.setex(
            session_key,
            expiry,
            json.dumps(user_data)
        )
        
        print(f"✅ Session created: {session_id}")
        return session_id
    
    async def get_session(self, session_id: str) -> Dict[str, Any]:
        """
        Retrieve session data from Redis
        
        Args:
            session_id: Session ID to retrieve
        
        Returns:
            dict: User data from session
        
        Raises:
            HTTPException: If session not found or expired
        """
        redis_client = await get_redis_client()
        session_key = f"{self.prefix}:{session_id}"
        
        session_data = await redis_client.get(session_key)
        
        if not session_data:
            raise HTTPException(status_code=401, detail="Session expired or invalid")
        
        return json.loads(session_data)
    
    async def delete_session(self, session_id: str) -> bool:
        """
        Delete a session from Redis
        
        Args:
            session_id: Session ID to delete
        
        Returns:
            bool: True if deleted, False if not found
        """
        redis_client = await get_redis_client()
        session_key = f"{self.prefix}:{session_id}"
        
        result = await redis_client.delete(session_key)
        print(f"✅ Session deleted: {session_id}")
        return result > 0
    
    async def refresh_session(self, session_id: str, expiry_seconds: Optional[int] = None) -> bool:
        """
        Refresh session expiry time
        
        Args:
            session_id: Session ID to refresh
            expiry_seconds: New expiry time (defaults to 7 days)
        
        Returns:
            bool: True if refreshed successfully
        """
        redis_client = await get_redis_client()
        session_key = f"{self.prefix}:{session_id}"
        expiry = expiry_seconds or self.default_expiry
        
        result = await redis_client.expire(session_key, expiry)
        return result
    
    async def update_session(self, session_id: str, user_data: Dict[str, Any]):
        """
        Update session data
        
        Args:
            session_id: Session ID to update
            user_data: New user data
        """
        redis_client = await get_redis_client()
        session_key = f"{self.prefix}:{session_id}"
        
        # Get current TTL to preserve expiry
        ttl = await redis_client.ttl(session_key)
        if ttl < 0:
            ttl = self.default_expiry
        
        await redis_client.setex(
            session_key,
            ttl,
            json.dumps(user_data)
        )

# Global session manager instance
session_manager = SessionManager()
