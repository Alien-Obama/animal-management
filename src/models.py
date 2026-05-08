from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class Species(str, Enum):
    COW = "COW"
    HORSE = "HORSE"
    BUFFALO = "BUFFALO"
    DOG = "DOG"
    ELEPHANT = "ELEPHANT"
    GOAT = "GOAT"
    SHEEP = "SHEEP"
    CAT = "CAT"
    OTHER = "OTHER"


class Sex(str, Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"
    UNKNOWN = "UNKNOWN"


class AnimalBase(SQLModel):
    name: str = Field(min_length=1, max_length=80)
    species: Species
    sex: Optional[Sex] = Sex.UNKNOWN
    age_months: Optional[int] = Field(default=None, ge=0, le=600)
    tag_id: Optional[str] = Field(default=None, max_length=50, index=True)
    color: Optional[str] = Field(default=None, max_length=50)
    is_tamed: bool = True
    notes: Optional[str] = Field(default=None, max_length=1000)


class Animal(AnimalBase, table=True):
    __table_args__ = {"extend_existing": True}
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow, index=True)


class AnimalCreate(AnimalBase):
    pass


class AnimalUpdate(SQLModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=80)
    species: Optional[Species] = None
    sex: Optional[Sex] = None
    age_months: Optional[int] = Field(default=None, ge=0, le=600)
    tag_id: Optional[str] = Field(default=None, max_length=50)
    color: Optional[str] = Field(default=None, max_length=50)
    is_tamed: Optional[bool] = None
    notes: Optional[str] = Field(default=None, max_length=1000)
