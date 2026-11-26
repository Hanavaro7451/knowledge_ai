from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.exceptions import RegistrationConflict, RegistrationError
from backend.models import User
from backend.plugins.password_hasher import Hasher
from backend.repositories.user import UserRepository
from backend.schemas.user import RegisterSchema


class UserService:

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = UserRepository(session)
        self.hasher = Hasher()

    async def create_user(self, user_in: RegisterSchema) -> User | None:

        if await self.repository.exists_by_username_or_email(
                user_in.username,
                user_in.email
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