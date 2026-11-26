from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.db import get_session
from backend.services.user import UserService

SessionDependency = Annotated[AsyncSession, Depends(get_session)]

def get_user_service(session: SessionDependency) -> UserService:
    return UserService(session)

UserServiceDependency = Annotated[UserService, Depends(get_user_service)]