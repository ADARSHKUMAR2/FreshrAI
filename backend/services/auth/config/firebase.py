import os
import firebase_admin
from firebase_admin import credentials, auth
from dotenv import load_dotenv

load_dotenv()

# Global Firebase app instance
_firebase_app = None

def initialize_firebase():
    """Initialize Firebase Admin SDK with service account"""
    global _firebase_app
    
    if _firebase_app is not None:
        return _firebase_app
    
    try:
        # Path to your service account key
        cred_path = os.path.join(
            os.path.dirname(__file__), 
            "..", 
            "serviceAccountKey.json"
        )
        
        # Initialize with service account
        cred = credentials.Certificate(cred_path)
        _firebase_app = firebase_admin.initialize_app(cred)
        
        print("✅ Firebase Admin SDK initialized")
        return _firebase_app
        
    except Exception as error:
        print(f"❌ Firebase initialization error: {error}")
        raise

def verify_firebase_token(id_token: str) -> dict:
    """
    Verify Firebase ID token and return decoded user data
    
    Args:
        id_token: Firebase ID token from client
        
    Returns:
        dict: Decoded token with user info (uid, email, etc.)
        
    Raises:
        firebase_admin.auth.InvalidIdTokenError: If token is invalid
    """
    try:
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception as error:
        print(f"❌ Token verification failed: {error}")
        raise

def get_user_by_uid(uid: str):
    """Get Firebase user by UID"""
    try:
        user = auth.get_user(uid)
        return user
    except Exception as error:
        print(f"❌ Error fetching user: {error}")
        raise

def create_custom_token(uid: str) -> str:
    """Create a custom Firebase token for a user"""
    try:
        custom_token = auth.create_custom_token(uid)
        return custom_token.decode('utf-8')
    except Exception as error:
        print(f"❌ Error creating custom token: {error}")
        raise

def revoke_refresh_tokens(uid: str):
    """Revoke all refresh tokens for a user (logout)"""
    try:
        auth.revoke_refresh_tokens(uid)
        print(f"✅ Revoked tokens for user: {uid}")
    except Exception as error:
        print(f"❌ Error revoking tokens: {error}")
        raise
