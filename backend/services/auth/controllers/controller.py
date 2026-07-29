from fastapi import HTTPException, Header
from config.firebase import verify_firebase_token, get_user_by_uid
from models.user import User

async def login_or_register(authorization: str = Header(...)):
    """
    Verify Firebase token and login/register user
    
    Header: Authorization: Bearer <firebase_token>
    """
    try:
        # Extract token from "Bearer <token>"
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Invalid authorization header")
        
        token = authorization.split("Bearer ")[1]
        
        # Verify Firebase token
        decoded_token = verify_firebase_token(token)
        firebase_uid = decoded_token['uid']
        email = decoded_token.get('email')
        name = decoded_token.get('name', email.split('@')[0])
        
        # Check if user exists in MongoDB
        user = await User.find_one(User.firebase_uid == firebase_uid)
        
        if not user:
            # Register new user
            user = User(
                firebase_uid=firebase_uid,
                name=name,
                email=email,
                interview_coin=150
            )
            await user.insert()
            print(f"✅ New user registered: {email}")
        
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
        
    except Exception as error:
        print(f"❌ Login error: {error}")
        raise HTTPException(status_code=401, detail="Invalid token")
