import json
from typing import Optional, Dict, Any
from shared.redis_client import get_redis_client

class ResumeCacheManager:
    """Cache manager for resume data"""
    
    def __init__(self):
        self.prefix = "resume"
        self.default_expiry = 60 * 60  # 1 hour
    
    def _get_cache_key(self, user_id: str) -> str:
        """Generate cache key for user"""
        return f"{self.prefix}:{user_id}"
    
    async def get_cached_resume(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Get resume from cache
        
        Returns:
            dict: Resume data if found, None if not in cache
        """
        try:
            redis_client = await get_redis_client()
            cache_key = self._get_cache_key(user_id)
            
            cached_data = await redis_client.get(cache_key)
            
            if cached_data:
                print(f"✅ Cache HIT for user: {user_id}")
                return json.loads(cached_data)
            
            print(f"❌ Cache MISS for user: {user_id}")
            return None
            
        except Exception as e:
            print(f"⚠️ Cache read error: {e}")
            return None  # Fail gracefully
    
    async def set_cached_resume(
        self, 
        user_id: str, 
        resume_data: Dict[str, Any],
        expiry_seconds: Optional[int] = None
    ) -> bool:
        """
        Cache resume data
        
        Args:
            user_id: User ID
            resume_data: Resume data to cache
            expiry_seconds: Cache expiry time
        
        Returns:
            bool: True if cached successfully
        """
        try:
            redis_client = await get_redis_client()
            cache_key = self._get_cache_key(user_id)
            expiry = expiry_seconds or self.default_expiry
            
            await redis_client.setex(
                cache_key,
                expiry,
                json.dumps(resume_data)
            )
            
            print(f"✅ Cached resume for user: {user_id}")
            return True
            
        except Exception as e:
            print(f"⚠️ Cache write error: {e}")
            return False  # Fail gracefully
    
    async def invalidate_cache(self, user_id: str) -> bool:
        """
        Remove resume from cache
        
        Args:
            user_id: User ID to invalidate
        
        Returns:
            bool: True if invalidated
        """
        try:
            redis_client = await get_redis_client()
            cache_key = self._get_cache_key(user_id)
            
            result = await redis_client.delete(cache_key)
            print(f"✅ Cache invalidated for user: {user_id}")
            return result > 0
            
        except Exception as e:
            print(f"⚠️ Cache invalidation error: {e}")
            return False

# Global instance
resume_cache = ResumeCacheManager()
