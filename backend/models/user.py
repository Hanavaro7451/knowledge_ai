from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, validates

from backend.models.base import Base
from backend.models.mixins import CreatedAtMixin


class User(Base, CreatedAtMixin):
    __tablename__ = 'user'

    username: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        nullable=False,
    )
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )

    @validates('email')
    def validate_email(self, key: str, value: str) -> str:
        valid_email = value.strip().lower()
        return valid_email

    password_hash: Mapped[str] = mapped_column(
        String,
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )
