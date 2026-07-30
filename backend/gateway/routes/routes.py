"""User-related routes"""
from fastapi import APIRouter, Depends
from gateway.middleware.auth import is_auth
from gateway.controller.user_controller import get_user_data

router = APIRouter(prefix="/api", tags=["user"])


@router.get("/me")
async def get_me(user: dict = Depends(is_auth)):
    """Get current authenticated user"""
    return await get_user_data(user, include_stats=False)


@router.get("/profile")
async def get_profile(user: dict = Depends(is_auth)):
    """Get user profile with stats"""
    return await get_user_data(user, include_stats=True)
