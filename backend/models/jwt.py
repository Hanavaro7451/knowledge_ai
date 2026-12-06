import uuid
from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base
from backend.models.mixins import CreatedAtMixin


class RefreshSession(Base, CreatedAtMixin):
    __tablename__ = "refresh_session"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
    )
    family_id: Mapped[UUID] = mapped_column(
        index=True, default=uuid.uuid4
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
    )
    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
    )
