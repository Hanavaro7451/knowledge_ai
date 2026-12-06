from datetime import datetime
from uuid import UUID

from sqlalchemy import select, Null, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models import RefreshSession


class JwtRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, jwt: RefreshSession) -> RefreshSession:
        self.session.add(jwt)
        await self.session.flush()
        await self.session.refresh(jwt)
        return jwt

    async def get_by_id_for_update(self, session_id: UUID) -> RefreshSession | None:
        query = select(RefreshSession).where(RefreshSession.id == session_id).with_for_update()
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def revoke_family(self, family_id: UUID, revoke_at: datetime) -> None:
        query = update(RefreshSession).where(
            RefreshSession.family_id == family_id, RefreshSession.revoked_at.is_(None)
        ).values({"revoked_at": revoke_at})
        await self.session.execute(query)
