import asyncpg

from models.pet import Pet


class PetRepository:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    async def create(self, name: str, species: str, age: int | None) -> Pet:
        row = await self._pool.fetchrow(
            """
            INSERT INTO pets (name, species, age)
            VALUES ($1, $2, $3)
            RETURNING id, name, species, age, created_at, owner_id
            """,
            name,
            species,
            age,
        )
        return Pet(**dict(row))

    async def create_for_user(
        self,
        user_id: int,
        name: str,
        species: str,
        age: int | None,
    ) -> Pet:
        row = await self._pool.fetchrow(
            """
            INSERT INTO pets (owner_id, name, species, age)
            VALUES ($1, $2, $3, $4)
            RETURNING id, name, species, age, created_at, owner_id
            """,
            user_id,
            name,
            species,
            age,
        )
        return Pet(**dict(row))

    async def assign_to_user(self, user_id: int, pet_id: int) -> Pet | None:
        row = await self._pool.fetchrow(
            """
            UPDATE pets
            SET owner_id = $1
            WHERE id = $2 AND (owner_id IS NULL OR owner_id = $1)
            RETURNING id, name, species, age, created_at, owner_id
            """,
            user_id,
            pet_id,
        )
        return Pet(**dict(row)) if row is not None else None

    async def get_by_id(self, pet_id: int) -> Pet | None:
        row = await self._pool.fetchrow(
            """
            SELECT id, name, species, age, created_at, owner_id
            FROM pets
            WHERE id = $1
            """,
            pet_id,
        )
        return Pet(**dict(row)) if row is not None else None

    async def list_all(self) -> list[Pet]:
        rows = await self._pool.fetch(
            """
            SELECT id, name, species, age, created_at, owner_id
            FROM pets
            ORDER BY id
            """
        )
        return [Pet(**dict(row)) for row in rows]

    async def list_by_species(self, species: str) -> list[Pet]:
        rows = await self._pool.fetch(
            """
            SELECT id, name, species, age, created_at, owner_id
            FROM pets
            WHERE lower(species) = lower($1)
            ORDER BY id
            """,
            species,
        )
        return [Pet(**dict(row)) for row in rows]

    async def list_by_owner(self, user_id: int) -> list[Pet]:
        rows = await self._pool.fetch(
            """
            SELECT id, name, species, age, created_at, owner_id
            FROM pets
            WHERE owner_id = $1
            ORDER BY id
            """,
            user_id,
        )
        return [Pet(**dict(row)) for row in rows]
