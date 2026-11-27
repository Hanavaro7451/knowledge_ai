from fastapi import APIRouter, Depends
from starlette import status

from backend.api.deps import get_current_user
from backend.models import User
from backend.schemas.user import UserResponseSchema

router = APIRouter()


@router.get(
    "/users/me",
    status_code=status.HTTP_200_OK,
    response_model=UserResponseSchema,
)
async def read_users_me(
        user: User = Depends(get_current_user)
) -> UserResponseSchema:
    return UserResponseSchema.model_validate(user)