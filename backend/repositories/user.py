from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models import User


class UserRepository:

    def __init__(self, session: AsyncSession):
        self.session: AsyncSession = session

    async def create(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user

    async def get_by_id(self, user_id: UUID) -> User | None:
        query = select(User).where(User.id == user_id)
        user = await self.session.execute(query)
        return user.scalar_one_or_none()

    async def exists_by_username_or_email(self, username: str, email: str) -> bool:
        query = select(select(User).where((User.username == username) | (User.email == email)).exists())
        exists = await self.session.execute(query)
        return exists.scalar()

    async def get_active_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email, User.is_active == True)
        user = await self.session.execute(query)
        return user.scalar_one_or_none()

    async def get_by_id_for_update(self, user_id: UUID) -> User | None:
        query = select(User).where(User.id == user_id).with_for_update()
        user = await self.session.execute(query)
        return user.scalar_one_or_none()