from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.exceptions import RegistrationConflict, RegistrationError, InvalidCredentialsError
from backend.models import User
from backend.plugins.email_normalize import normalize_email
from backend.plugins.password_hasher import Hasher
from backend.plugins.token_manager import create_access_token
from backend.repositories.user import UserRepository
from backend.schemas.user import RegisterSchema, LoginSchema


class UserService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = UserRepository(session)
        self.hasher = Hasher()
        self.normalizer = normalize_email

    async def register(self, user_in: RegisterSchema) -> User | None:

        user_normalize_email = normalize_email(user_in.email)

        if await self.repository.exists_by_username_or_email(
                user_in.username,
                user_normalize_email
        ):
            raise RegistrationConflict("User with that email or username already exists")

        pwd_hash = self.hasher.hash_password(user_in.password)
        data = user_in.model_dump(exclude={"password"})
        user = User(
            **data,
            password_hash=pwd_hash
        )
        try:
            user_model = await self.repository.create(user)
            await self.session.commit()
            return user_model
        except IntegrityError as exc:
            await self.session.rollback()

            driver_error = exc.driver_exception
            sqlstate = getattr(driver_error, "sqlstate", None)
            constraint_name = getattr(driver_error, "constraint_name", None)

            registration_constraints = {
                "user_email_key",
                "user_username_key",
            }

            if sqlstate == "23505" and constraint_name in registration_constraints:
                raise RegistrationConflict(
                    "User with that email or username already exists"
                ) from exc

            raise RegistrationError("Registration failed")

    async def login(self, data: LoginSchema) -> str:

        user_normalize_email = normalize_email(data.email)

        user = await self.repository.get_active_by_email(user_normalize_email)

        if not user:
            raise InvalidCredentialsError("Invalid credentials")

        if self.hasher.verify_password(
                data.password,
                user.password_hash
        ) is False:
            raise InvalidCredentialsError("Invalid credentials")

        token = create_access_token(user.id)

        return token

    async def get_active_user(self, user_id: UUID) -> User:
       user = await self.repository.get_by_id(user_id)

       if not user or not user.is_active:
           raise InvalidCredentialsError("Invalid credentials")

       return user