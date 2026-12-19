"""
BITE & BLISS - Authentication & Security Layer
PBKDF2 Password Hashing and Native HMAC-SHA256 JWT Authentication for MongoDB.
"""
import os
import hmac
import hashlib
import json
import base64
import time
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from bite_bliss_backend.database import get_db

SECRET_KEY = os.getenv("SECRET_KEY", "bite-bliss-super-secret-jwt-key-2026-defying-gravity")
JWT_EXPIRATION_SECONDS = 60 * 60 * 24 * 7  # 7 days


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a unique random salt."""
    salt = os.urandom(16)
    pw_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return base64.b64encode(salt + pw_hash).decode('utf-8')


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plain password against the stored PBKDF2 salt + hash."""
    try:
        decoded = base64.b64decode(stored_hash.encode('utf-8'))
        salt = decoded[:16]
        expected_hash = decoded[16:]
        actual_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        return hmac.compare_digest(actual_hash, expected_hash)
    except Exception:
        return False


def _b64_url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('utf-8')


def _b64_url_decode(data_str: str) -> bytes:
    padding = '=' * (4 - len(data_str) % 4)
    return base64.urlsafe_b64decode(data_str + padding)


def create_jwt_token(payload: dict) -> str:
    """Generate a signed HMAC-SHA256 JWT string."""
    header = {"alg": "HS256", "typ": "JWT"}
    body = payload.copy()
    body.setdefault("exp", int(time.time()) + JWT_EXPIRATION_SECONDS)
    body.setdefault("iat", int(time.time()))

    header_enc = _b64_url_encode(json.dumps(header).encode('utf-8'))
    body_enc = _b64_url_encode(json.dumps(body).encode('utf-8'))

    signing_input = f"{header_enc}.{body_enc}".encode('utf-8')
    signature = hmac.new(SECRET_KEY.encode('utf-8'), signing_input, hashlib.sha256).digest()
    sig_enc = _b64_url_encode(signature)

    return f"{header_enc}.{body_enc}.{sig_enc}"


def decode_jwt_token(token: str) -> dict:
    """Decode and verify a signed JWT token."""
    parts = token.split('.')
    if len(parts) != 3:
        raise AuthenticationFailed("Malformed JWT token structure.")

    header_enc, body_enc, sig_enc = parts
    signing_input = f"{header_enc}.{body_enc}".encode('utf-8')
    expected_sig = hmac.new(SECRET_KEY.encode('utf-8'), signing_input, hashlib.sha256).digest()

    if not hmac.compare_digest(expected_sig, _b64_url_decode(sig_enc)):
        raise AuthenticationFailed("Invalid token signature.")

    body = json.loads(_b64_url_decode(body_enc).decode('utf-8'))
    if body.get("exp") and body["exp"] < time.time():
        raise AuthenticationFailed("JWT token has expired.")

    return body


class MongoUser:
    """Lightweight user object attached to request.user."""
    def __init__(self, doc):
        self.doc = doc
        self.user_id = str(doc.get("user_id") or doc.get("_id"))
        self.email = doc.get("email", "guest@bitebliss.ai")
        self.is_authenticated = True

    def __str__(self):
        return f"User({self.email})"


class MongoJWTAuthentication(BaseAuthentication):
    """
    DRF Custom Authentication reading 'Authorization: Bearer <token>'
    and hydrating request.user from MongoDB.
    """
    def authenticate(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None

        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return None

        token = parts[1]
        payload = decode_jwt_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            raise AuthenticationFailed("User ID missing from token.")

        db = get_db()
        user_doc = db.get_collection("users").find_one({"user_id": user_id})
        if not user_doc:
            # Check guest session
            user_doc = {"user_id": user_id, "email": payload.get("email", "guest@bitebliss.ai")}

        return (MongoUser(user_doc), token)
