import asyncpg

from models.user import User
from services.errors import DuplicateUserError


class UserRepository:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    async def find_conflicts(self, login: str, email: str) -> set[str]:
        row = await self._pool.fetchrow(
            """
            SELECT
                EXISTS (SELECT 1 FROM users WHERE lower(login) = lower($1)) AS login_exists,
                EXISTS (SELECT 1 FROM users WHERE lower(email) = lower($2)) AS email_exists
            """,
            login,
            email,
        )
        conflicts: set[str] = set()
        if row["login_exists"]:
            conflicts.add("login")
        if row["email_exists"]:
            conflicts.add("email")
        return conflicts

    async def create(self, login: str, email: str) -> User:
        try:
            row = await self._pool.fetchrow(
                """
                INSERT INTO users (login, email)
                VALUES ($1, $2)
                RETURNING id, login, email, created_at
                """,
                login,
                email,
            )
        except asyncpg.UniqueViolationError as error:
            if error.constraint_name == "users_login_ci_unique":
                raise DuplicateUserError({"login"}) from error
            if error.constraint_name == "users_email_ci_unique":
                raise DuplicateUserError({"email"}) from error
            raise DuplicateUserError({"login", "email"}) from error
        return User(**dict(row))

    async def get_by_id(self, user_id: int) -> User | None:
        row = await self._pool.fetchrow(
            "SELECT id, login, email, created_at FROM users WHERE id = $1",
            user_id,
        )
        return User(**dict(row)) if row is not None else None

    async def list_all(self) -> list[User]:
        rows = await self._pool.fetch(
            "SELECT id, login, email, created_at FROM users ORDER BY id"
        )
        return [User(**dict(row)) for row in rows]
