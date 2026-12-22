from models.pet import Pet
from repositories.pets import PetRepository
from repositories.users import UserRepository
from services.errors import (
    PetAlreadyOwnedError,
    PetNotFoundError,
    UserNotFoundError,
)


class PetService:
    def __init__(self, pets: PetRepository, users: UserRepository) -> None:
        self._pets = pets
        self._users = users

    async def create_pet(self, name: str, species: str, age: int | None) -> Pet:
        return await self._pets.create(name.strip(), species.strip(), age)

    async def get_pet(self, pet_id: int) -> Pet:
        pet = await self._pets.get_by_id(pet_id)
        if pet is None:
            raise PetNotFoundError(f"Pet {pet_id} was not found")
        return pet

    async def list_pets(self) -> list[Pet]:
        return await self._pets.list_all()

    async def filter_by_species(self, species: str) -> list[Pet]:
        return await self._pets.list_by_species(species.strip())

    async def add_pet_to_user(
        self,
        user_id: int,
        name: str,
        species: str,
        age: int | None,
    ) -> Pet:
        await self._require_user(user_id)
        return await self._pets.create_for_user(
            user_id,
            name.strip(),
            species.strip(),
            age,
        )

    async def assign_pet_to_user(self, user_id: int, pet_id: int) -> Pet:
        await self._require_user(user_id)
        pet = await self._pets.assign_to_user(user_id, pet_id)
        if pet is not None:
            return pet

        existing_pet = await self._pets.get_by_id(pet_id)
        if existing_pet is None:
            raise PetNotFoundError(f"Pet {pet_id} was not found")
        raise PetAlreadyOwnedError(f"Pet {pet_id} already belongs to another user")

    async def get_user_pets(self, user_id: int) -> list[Pet]:
        await self._require_user(user_id)
        return await self._pets.list_by_owner(user_id)

    async def _require_user(self, user_id: int) -> None:
        if await self._users.get_by_id(user_id) is None:
            raise UserNotFoundError(f"User {user_id} was not found")
