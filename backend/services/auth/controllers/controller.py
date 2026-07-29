from fastapi import HTTPException, Header, Response
from services.auth.config.firebase import verify_firebase_token
from shared.session_manager import session_manager
from services.auth.models.user import User


async def login_or_register(response: Response, authorization: str = Header(...)):
    """
    Verify Firebase token, login/register user, and create session
    """
    try:
        # 1. Extract and validate token
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        token = authorization.split("Bearer ")[1]
        
        # 2. Verify Firebase token
        decoded_token = verify_firebase_token(token)
        firebase_uid = decoded_token['uid']
        email = decoded_token.get('email')
        name = decoded_token.get('name', email.split('@')[0] if email else 'User')
        
        # 3. Find or create user
        user = await User.find_one(User.firebase_uid == firebase_uid)
        
        if not user:
            user = User(
                firebase_uid=firebase_uid,
                name=name,
                email=email,
                interview_coin=150
            )
            await user.insert()
            print(f"✅ New user registered: {email}")
        
        # 4. Create session with all user data
        session_data = {
            "userId": str(user.id),
            "firebaseUid": user.firebase_uid,
            "email": user.email,
            "name": user.name,
            "interviewCoin": user.interview_coin
        }
        
        session_id = await session_manager.create_session(session_data)
        
        # 5. Set session cookie
        response.set_cookie(
            key="session",
            value=session_id,
            httponly=True,
            secure=False,  # Set True in production with HTTPS
            samesite="strict",
            max_age=7 * 24 * 60 * 60  # 7 days
        )
        
        print(f"✅ User logged in: {email}")
        
        return {
            "message": "Login successful",
            "user": {
                "id": str(user.id),
                "firebase_uid": user.firebase_uid,
                "name": user.name,
                "email": user.email,
                "interview_coin": user.interview_coin
            }
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as error:
        print(f"❌ Login error: {error}")
        raise HTTPException(
            status_code=401,
            detail=f"Authentication failed: {str(error)}"
        )


async def logout(response: Response, session_id: str):
    """Logout user and delete session"""
    try:
        await session_manager.delete_session(session_id)
        response.delete_cookie(key="session")
        print(f"✅ User logged out successfully")
        return {"message": "Logged out successfully"}
    except Exception as error:
        print(f"❌ Logout error: {error}")
        # Still clear cookie even if Redis delete fails
        response.delete_cookie(key="session")
        raise HTTPException(
            status_code=500,
            detail="Logout failed, but session cleared locally"
        )


async def get_session_user(session_id: str) -> dict:
    """Get user data from session"""
    try:
        session_data = await session_manager.get_session(session_id)
        print(f"✅ Session retrieved for: {session_data.get('email', 'unknown')}")
        return session_data
    except Exception as error:
        print(f"❌ Session retrieval error: {error}")
        raise HTTPException(
            status_code=401,
            detail="Session expired or invalid"
        )
