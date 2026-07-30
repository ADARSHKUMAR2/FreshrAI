"""
Authentication routes for login, logout, and session management
"""
from fastapi import APIRouter, Response, Cookie, Depends, HTTPException
from services.auth.controllers.controller import (
    login_or_register,
    logout,
    get_session_user
)
from services.auth.models.auth_model import LoginRequest

router = APIRouter(prefix="/api", tags=["auth"])


@router.post("/login")
async def login(login_data: LoginRequest, response: Response):
    """
    Login or register user with Firebase token
    
    Body:
        {
            "token": "<firebase_id_token>"
        }
    
    Returns:
        - User data
        - Sets session cookie (httpOnly)
    """
    return await login_or_register(login_data, response)


@router.post("/logout")
async def logout_user(
    response: Response,
    session: str = Cookie(None, alias="session")
):
    """
    Logout user and clear session
    
    Requires:
        - session cookie
    
    Returns:
        - Success message
        - Clears session cookie
    """
    if not session:
        raise HTTPException(status_code=401, detail="No session found")
    
    return await logout(response, session)


@router.get("/me")
async def get_current_user(session: str = Cookie(None, alias="session")):
    """
    Get current authenticated user from session
    
    Requires:
        - session cookie
    
    Returns:
        - User data from session
    """
    if not session:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    return await get_session_user(session)


@router.get("/session/validate")
async def validate_session(session: str = Cookie(None, alias="session")):
    """
    Validate if session is still active
    
    Requires:
        - session cookie
    
    Returns:
        - valid: boolean
        - user: user data if valid
    """
    if not session:
        return {"valid": False}
    
    try:
        user_data = await get_session_user(session)
        return {
            "valid": True,
            "user": user_data
        }
    except:
        return {"valid": False}
