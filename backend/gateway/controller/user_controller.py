"""Business logic for user operations"""
from typing import Optional

async def get_user_data(user: dict, include_stats: bool = False) -> dict:
    """
    Get user data with optional stats
    
    Args:
        user: User dict from session
        include_stats: Whether to include stats (for profile endpoint)
        
    Returns:
        User data with optional stats
    """
    response = {
        "user": user,
        "message": f"Hello {user.get('name', 'User')} from get_user_data"
    }
    
    if include_stats:
        response["stats"] = {
            "interview_coins": user.get("interviewCoin", 0)
        }
    
    return response
