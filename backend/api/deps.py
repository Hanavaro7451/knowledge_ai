from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jwt import InvalidTokenError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.db import get_session
from backend.core.exceptions import InvalidAccessTokenError, InvalidCredentialsError
from backend.models import User
from backend.plugins.token_manager import access_token_checker
from backend.services.jwt import JwtService
from backend.services.user import UserService

SessionDependency = Annotated[AsyncSession, Depends(get_session)]

def get_user_service(session: SessionDependency) -> UserService:
    return UserService(session)

UserServiceDependency = Annotated[UserService, Depends(get_user_service)]

def get_jwt_service(session: SessionDependency) -> JwtService:
    return JwtService(session)

JwtServiceDependency = Annotated[JwtService, Depends(get_jwt_service)]

async def get_current_user(
        service: UserServiceDependency,
        bearer: HTTPAuthorizationCredentials = Depends(HTTPBearer()),
) -> User:

    jwt = bearer.credentials
    try:
        user_id = access_token_checker(jwt)
        active_user = await service.get_active_user(user_id)
    except (InvalidAccessTokenError, InvalidCredentialsError) as e:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e

    return active_user