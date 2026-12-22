from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from api.dependencies import get_pet_service
from api.schemas.pets import PetCreate, PetRead
from services.errors import PetNotFoundError
from services.pets import PetService

router = APIRouter(prefix="/pets", tags=["Питомцы"])


@router.post("", response_model=PetRead, status_code=status.HTTP_201_CREATED)
async def create_pet(
    payload: PetCreate,
    service: Annotated[PetService, Depends(get_pet_service)],
) -> PetRead:
    pet = await service.create_pet(payload.name, payload.species, payload.age)
    return PetRead.model_validate(pet)


@router.get("/filter", response_model=list[PetRead])
async def filter_pets(
    species: Annotated[str, Query(min_length=1, max_length=80)],
    service: Annotated[PetService, Depends(get_pet_service)],
) -> list[PetRead]:
    pets = await service.filter_by_species(species)
    return [PetRead.model_validate(pet) for pet in pets]


@router.get("/{pet_id}", response_model=PetRead)
async def get_pet(
    pet_id: Annotated[int, Path(gt=0, description="Целочисленный ID питомца")],
    service: Annotated[PetService, Depends(get_pet_service)],
) -> PetRead:
    try:
        pet = await service.get_pet(pet_id)
    except PetNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Питомец не найден",
        ) from error
    return PetRead.model_validate(pet)


@router.get("", response_model=list[PetRead])
async def list_pets(
    service: Annotated[PetService, Depends(get_pet_service)],
) -> list[PetRead]:
    pets = await service.list_pets()
    return [PetRead.model_validate(pet) for pet in pets]
