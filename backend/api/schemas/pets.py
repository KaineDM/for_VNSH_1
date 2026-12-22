from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PetCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120, description="Кличка питомца")
    species: str = Field(min_length=1, max_length=80, description="Вид животного")
    age: int | None = Field(default=None, ge=0, description="Возраст в годах")


class PetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    species: str
    age: int | None
    created_at: datetime
    owner_id: int | None
