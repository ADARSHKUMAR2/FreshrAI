from fastapi import HTTPException, Header, Response
from services.auth.config.firebase import verify_firebase_token
from shared.session_manager import session_manager
from services.auth.models.user import User
from services.auth.models.auth_model import LoginRequest
from rich import print


async def login_or_register(login_data: LoginRequest , 
                            response: Response):
    """
    Verify Firebase token, login/register user, and create session
    Body: { "token": "<firebase_token>" }
    """
    try:
        # 1. Get token from body
        token = login_data.token
        
        if not token:
            raise HTTPException(status_code=401, detail="Token is required")
        
        # 2. Verify Firebase token
        decoded_token = verify_firebase_token(token)

        print(f"🔍 Full decoded token: {decoded_token}")
        print(f"🔍 Token keys: {list(decoded_token.keys())}")
        print(f"🔍 Token type: {type(decoded_token)}")

        firebase_uid = (
            decoded_token.get('uid') or 
            decoded_token.get('user_id') or 
            decoded_token.get('sub')
        )
        
        print(f"🔍 Extracted firebase_uid: {firebase_uid}")
        print(f"🔍 firebase_uid type: {type(firebase_uid)}")
        
        if not firebase_uid:
            # Debug: print what keys are actually in the token
            print(f"🔍 Decoded token keys: {decoded_token.keys()}")
            raise HTTPException(
                status_code=401, 
                detail="Firebase UID not found in token"
            )
        email = decoded_token.get('email')
        name = decoded_token.get('name', email.split('@')[0] if email else 'User')
        
        print(f"🔍 Creating/finding user with firebase_uid={firebase_uid}, email={email}, name={name}")
        
        # 3. Find or create user
        user = await User.find_one(User.firebase_uid == firebase_uid)
        
        if not user:
            print(f"🔍 User not found, creating new user...")
            try:
                user = User(
                    firebase_uid=firebase_uid,
                    name=name,
                    email=email,
                    interview_coin=150
                )
                print(f"🔍 User object created: {user}")
                await user.insert()
                print(f"✅ New user registered: {email}")
            except Exception as user_error:
                print(f"❌ Error creating user: {user_error}")
                print(f"❌ Error type: {type(user_error)}")
                raise
        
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
            samesite="lax",  # Changed from strict to lax for better compatibility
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
                "interview_coin": user.interview_coin,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None
            }
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except KeyError as e:
        # ✅ Better error handling for missing keys
        print(f"❌ KeyError: {e}")
        print(f"🔍 Available keys: {decoded_token.keys() if 'decoded_token' in locals() else 'No token'}")
        raise HTTPException(
            status_code=401,
            detail=f"Missing required field in token: {str(e)}"
        )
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
