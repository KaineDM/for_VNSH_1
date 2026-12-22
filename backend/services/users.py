from models.user import User
from repositories.users import UserRepository
from services.errors import DuplicateUserError


class UserService:
    def __init__(self, users: UserRepository) -> None:
        self._users = users

    async def register(self, login: str, email: str) -> User:
        normalized_login = login.strip().casefold()
        normalized_email = email.strip().casefold()

        conflicts = await self._users.find_conflicts(normalized_login, normalized_email)
        if conflicts:
            raise DuplicateUserError(conflicts)

        # The database unique indexes are authoritative if two requests race after the check.
        return await self._users.create(normalized_login, normalized_email)

    async def list_users(self) -> list[User]:
        return await self._users.list_all()
