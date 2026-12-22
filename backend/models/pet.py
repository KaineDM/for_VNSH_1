from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Pet:
    id: int
    name: str
    species: str
    age: int | None
    created_at: datetime
    owner_id: int | None
