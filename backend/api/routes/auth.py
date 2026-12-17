
from datetime import datetime, timezone

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.mongodb import get_database

from app.models.schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

from app.core.config import settings


router = APIRouter()


# USER REGISTRATION
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register_user(user: UserRegister):

    database = get_database()

    email = str(user.email).lower()

    existing_user = await database.users.find_one(
        {"email": email}
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user_document = {
        "email": email,
        "hashed_password": hash_password(user.password),
        "role": "user",
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = await database.users.insert_one(
            user_document
        )

    except DuplicateKeyError:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    return {
        "id": str(result.inserted_id),
        "email": email,
        "role": "user",
        "created_at": user_document["created_at"]
    }


# USER LOGIN
@router.post(
    "/login",
    response_model=TokenResponse
)
async def login_user(user: UserLogin):

    database = get_database()

    email = str(user.email).lower()

    existing_user = await database.users.find_one(
        {"email": email}
    )

    if not existing_user:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        user.password,
        existing_user["hashed_password"]
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        str(existing_user["_id"])
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.access_token_expire_minutes * 60
    }


# GET CURRENT LOGGED-IN USER
@router.get(
    "/me",
    response_model=UserResponse
)
async def get_my_profile(
    current_user=Depends(get_current_user)
):

    return {
        "id": str(current_user["_id"]),
        "email": current_user["email"],
        "role": current_user["role"],
        "created_at": current_user["created_at"]
    }
