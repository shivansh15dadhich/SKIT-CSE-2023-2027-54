
from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from bson import ObjectId

from app.core.config import settings
from app.db.mongodb import get_database


password_hash = PasswordHash.recommended()

bearer_scheme = HTTPBearer(auto_error=False)


# Password hashing
def hash_password(password: str) -> str:
    return password_hash.hash(password)


# Password verification
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        plain_password,
        hashed_password
    )


# JWT token generation
def create_access_token(user_id: str) -> str:

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        "sub": user_id,
        "exp": expires_at,
        "iat": datetime.now(timezone.utc),
        "type": "access"
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

    return token


# Get authenticated user
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(
        bearer_scheme
    )
):

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    if credentials is None:
        raise unauthorized

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm]
        )

        user_id = payload.get("sub")

        if not user_id or payload.get("type") != "access":
            raise unauthorized

        if not ObjectId.is_valid(user_id):
            raise unauthorized

    except InvalidTokenError:
        raise unauthorized

    database = get_database()

    user = await database.users.find_one(
        {"_id": ObjectId(user_id)}
    )

    if user is None:
        raise unauthorized

    return user


# Role-based authorization foundation
def require_role(required_role: str):

    async def role_checker(
        current_user=Depends(get_current_user)
    ):

        if current_user.get("role") != required_role:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission"
            )

        return current_user

    return role_checker
