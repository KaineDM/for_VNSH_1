from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status

from api.dependencies import get_pet_service, get_user_service
from api.schemas.pets import PetCreate, PetRead
from api.schemas.users import UserCreate, UserRead
from services.errors import (
    DuplicateUserError,
    PetAlreadyOwnedError,
    PetNotFoundError,
    UserNotFoundError,
)
from services.pets import PetService
from services.users import UserService

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register_user(
    payload: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)],
) -> UserRead:
    try:
        user = await service.register(payload.login, str(payload.email))
    except DuplicateUserError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "message": "Пользователь с таким логином или email уже зарегистрирован",
                "fields": sorted(error.fields),
            },
        ) from error
    return UserRead.model_validate(user)


@router.get("", response_model=list[UserRead])
async def list_users(
    service: Annotated[UserService, Depends(get_user_service)],
) -> list[UserRead]:
    users = await service.list_users()
    return [UserRead.model_validate(user) for user in users]


@router.post(
    "/{user_id}/pets",
    response_model=PetRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_pet_to_user(
    user_id: Annotated[int, Path(gt=0, description="ID пользователя-владельца")],
    payload: PetCreate,
    service: Annotated[PetService, Depends(get_pet_service)],
) -> PetRead:
    try:
        pet = await service.add_pet_to_user(
            user_id,
            payload.name,
            payload.species,
            payload.age,
        )
    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        ) from error
    return PetRead.model_validate(pet)


@router.put("/{user_id}/pets/{pet_id}", response_model=PetRead)
async def assign_pet_to_user(
    user_id: Annotated[int, Path(gt=0, description="ID пользователя-владельца")],
    pet_id: Annotated[int, Path(gt=0, description="ID питомца")],
    service: Annotated[PetService, Depends(get_pet_service)],
) -> PetRead:
    try:
        pet = await service.assign_pet_to_user(user_id, pet_id)
    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        ) from error
    except PetNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Питомец не найден",
        ) from error
    except PetAlreadyOwnedError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Питомец уже принадлежит другому пользователю",
        ) from error
    return PetRead.model_validate(pet)


@router.get("/{user_id}/pets", response_model=list[PetRead])
async def get_user_pets(
    user_id: Annotated[int, Path(gt=0, description="ID пользователя-владельца")],
    service: Annotated[PetService, Depends(get_pet_service)],
) -> list[PetRead]:
    try:
        pets = await service.get_user_pets(user_id)
    except UserNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        ) from error
    return [PetRead.model_validate(pet) for pet in pets]
