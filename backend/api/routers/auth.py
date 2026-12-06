from fastapi import APIRouter, HTTPException, Response
from sqlalchemy.exc import IntegrityError, ProgrammingError, OperationalError
from starlette import status

from backend.api.deps import UserServiceDependency, JwtServiceDependency
from backend.core.exceptions import RegistrationConflict, RegistrationError, InvalidCredentialsError, \
    InvalidRefreshTokenError
from backend.schemas.user import RegisterSchema, UserResponseSchema, LoginResponseSchema, LoginSchema, RefreshSchema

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
        user = await service.register(payload)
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


@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    response_model=LoginResponseSchema,
)
async def login(
        payload: LoginSchema,
        service: UserServiceDependency
) -> LoginResponseSchema:
    try:
        tokens = await service.login(payload)
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        ) from e

    return LoginResponseSchema.model_validate(tokens)


@router.post(
        "/refresh",
        status_code=status.HTTP_200_OK,
        response_model=LoginResponseSchema
)
async def refresh(
        payload: RefreshSchema,
        service: JwtServiceDependency
) -> LoginResponseSchema:
    try:
        tokens = await service.update_token(payload.refresh_token)
    except InvalidRefreshTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    except (IntegrityError, ProgrammingError) as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
    except OperationalError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database error",
        )

    return LoginResponseSchema.model_validate(tokens)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def logout(
        payload: RefreshSchema,
        service: JwtServiceDependency
):
    try:
        await service.logout(payload.refresh_token)
    except InvalidRefreshTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    except (IntegrityError, ProgrammingError) as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error",
        )
    except OperationalError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database error",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)