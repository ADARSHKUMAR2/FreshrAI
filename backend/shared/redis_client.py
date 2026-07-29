
"""
Shared Redis client for all microservices
Usage:
    from shared.redis_client import get_redis_client
"""
import os
import redis.asyncio as redis
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Global Redis client instance
_redis_client: Optional[redis.Redis] = None

# Connect to Redis
async def get_redis_client() -> redis.Redis:
    """
    Get or create Redis client (singleton pattern)
    
    Returns:
        redis.Redis: Async Redis client instance
    """
    global _redis_client
    
    if _redis_client is None:
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        redis_password = os.getenv("REDIS_PASSWORD", None)
        redis_db = int(os.getenv("REDIS_DB", "0"))
        
        _redis_client = redis.from_url(
            redis_url,
            password=redis_password,
            db=redis_db,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
            socket_keepalive=True,
            health_check_interval=30
        )
        
        # Test connection
        try:
            await _redis_client.ping()
            print(f"✅ Redis client connected to {redis_url}")
        except Exception as e:
            print(f"❌ Redis connection failed: {e}")
            raise
    
    return _redis_client

# Disconnect
async def close_redis_client():
    """Close Redis connection gracefully"""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None
        print("✅ Redis connection closed")

# Check if alive
async def health_check() -> bool:
    """Check if Redis is healthy"""
    try:
        client = await get_redis_client()
        await client.ping()
        return True
    except Exception as e:
        print(f"❌ Redis health check failed: {e}")
        return False
