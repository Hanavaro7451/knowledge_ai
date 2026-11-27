from datetime import datetime, timedelta
from datetime import timezone
from uuid import UUID

import jwt
from jwt import InvalidTokenError

from backend.core.config import settings
from backend.core.exceptions import InvalidAccessTokenError


def create_access_token(user_id: UUID) -> str:
    current_time = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": current_time,
        "exp": current_time + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        "token_type": "access",
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token


def access_token_checker(token: str) -> UUID:
    try:

        decode_token = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["sub", "iat", "exp", "token_type"]},
        )

        if decode_token["token_type"] != "access":
            raise InvalidAccessTokenError("Invalid token type")

        user_id = UUID(decode_token["sub"])
    except (ValueError, InvalidTokenError) as e:
        raise InvalidAccessTokenError("Token verification error") from e

    return user_id