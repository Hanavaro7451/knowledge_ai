from fastapi import APIRouter, HTTPException
from starlette import status

from backend.api.deps import UserServiceDependency
from backend.core.exceptions import RegistrationConflict, RegistrationError
from backend.schemas.user import RegisterSchema, UserResponseSchema

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponseSchema,
)
async def register(
        payload: RegisterSchema,
        service: UserServiceDependency
) -> UserResponseSchema:
    try:
        user = await service.create_user(payload)
    except RegistrationConflict as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User with that email or username already exists",
        ) from e
    except RegistrationError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed",
        ) from e
    return UserResponseSchema.model_validate(user)