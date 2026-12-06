from datetime import datetime, timezone, timedelta

from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.config import settings
from backend.core.exceptions import InvalidRefreshTokenError
from backend.plugins.token_manager import refresh_token_checker, create_access_token, create_refresh_jwt_token
from backend.repositories.jwt import JwtRepository
from backend.repositories.user import UserRepository
from backend.models.jwt import RefreshSession

class JwtService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = JwtRepository(self.session)
        self.user_repo = UserRepository(self.session)

    async def update_token(self, refresh_token: str) -> dict[str, str]:
        user_id, session_id = refresh_token_checker(refresh_token)
        user = await self.user_repo.get_by_id_for_update(user_id)

        if user is None or user.is_active == False:
            raise InvalidRefreshTokenError("Invalid refresh token")

        refresh_session = await self.repo.get_by_id_for_update(session_id)
        current_time = datetime.now(timezone.utc)

        if (refresh_session is None or
                refresh_session.user_id != user_id or
            refresh_session.revoked_at is not None or
            refresh_session.expires_at <= current_time
        ):
            raise InvalidRefreshTokenError("Invalid refresh token")

        if refresh_session.used_at is not None:
            await self.repo.revoke_family(refresh_session.family_id, current_time)
            await self.session.commit()
            raise InvalidRefreshTokenError("Invalid refresh token")

        refresh_session.used_at = current_time
        expires_days = current_time + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        new_refresh_session = RefreshSession(
            user_id=refresh_session.user_id,
            family_id=refresh_session.family_id,
            expires_at=expires_days,
        )
        try:
            new_session = await self.repo.create(new_refresh_session)
            new_access = create_access_token(new_session.user_id)
            new_refresh = create_refresh_jwt_token(new_session.user_id, new_session.id, new_session.expires_at)
            await self.session.commit()
        except (IntegrityError, OperationalError):
            await self.session.rollback()
            raise

        return {
            "access_token": new_access,
            "refresh_token": new_refresh,
        }


    async def logout(self, refresh_token: str) -> None:
        user_id, session_id = refresh_token_checker(refresh_token)
        user = await self.user_repo.get_by_id_for_update(user_id)

        if user is None or user.is_active == False:
            raise InvalidRefreshTokenError("Invalid refresh token")

        refresh_session = await self.repo.get_by_id_for_update(session_id)
        current_time = datetime.now(timezone.utc)

        if (refresh_session is None or
                refresh_session.user_id != user_id or
            refresh_session.revoked_at is not None or
            refresh_session.expires_at <= current_time
        ):
            raise InvalidRefreshTokenError("Invalid refresh token")

        try:
            await self.repo.revoke_family(refresh_session.family_id, current_time)
            await self.session.commit()
        except (IntegrityError, OperationalError):
            await self.session.rollback()
            raise
