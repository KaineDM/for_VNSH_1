from fastapi import Request

from repositories.pets import PetRepository
from repositories.users import UserRepository
from services.pets import PetService
from services.users import UserService


def get_user_service(request: Request) -> UserService:
    return UserService(UserRepository(request.app.state.pool))


def get_pet_service(request: Request) -> PetService:
    pool = request.app.state.pool
    return PetService(PetRepository(pool), UserRepository(pool))
