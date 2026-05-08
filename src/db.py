from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlmodel import Session, SQLModel, create_engine, select

from .models import Animal, AnimalCreate, AnimalUpdate, Sex, Species


DB_PATH = Path(__file__).resolve().parent.parent / "data.sqlite3"
ENGINE = create_engine(f"sqlite:///{DB_PATH}", echo=False, connect_args={"check_same_thread": False})


def init_db() -> None:
    SQLModel.metadata.create_all(ENGINE)


@contextmanager
def session_scope():
    with Session(ENGINE) as session:
        yield session


def seed_if_empty() -> None:
    init_db()
    with session_scope() as session:
        existing = session.exec(select(Animal).limit(1)).first()
        if existing is not None:
            return

        now = datetime.utcnow()
        animals: list[Animal] = [
            Animal(
                name="Lakshmi",
                species=Species.COW,
                sex=Sex.FEMALE,
                age_months=48,
                tag_id="COW-001",
                color="Brown",
                is_tamed=True,
                notes="Calm and friendly.",
                created_at=now,
                updated_at=now,
            ),
            Animal(
                name="Veer",
                species=Species.HORSE,
                sex=Sex.MALE,
                age_months=60,
                tag_id="HRS-013",
                color="Black",
                is_tamed=True,
                notes="Fast runner.",
                created_at=now,
                updated_at=now,
            ),
            Animal(
                name="Gauri",
                species=Species.BUFFALO,
                sex=Sex.FEMALE,
                age_months=72,
                tag_id="BUF-007",
                color="Dark",
                is_tamed=True,
                notes="Gives good milk.",
                created_at=now,
                updated_at=now,
            ),
            Animal(
                name="Sheru",
                species=Species.DOG,
                sex=Sex.MALE,
                age_months=30,
                tag_id="DOG-002",
                color="Golden",
                is_tamed=True,
                notes="Good guard dog.",
                created_at=now,
                updated_at=now,
            ),
            Animal(
                name="Moti",
                species=Species.ELEPHANT,
                sex=Sex.UNKNOWN,
                age_months=180,
                tag_id="ELP-001",
                color="Gray",
                is_tamed=True,
                notes="Gentle giant.",
                created_at=now,
                updated_at=now,
            ),
        ]
        session.add_all(animals)
        session.commit()


def list_animals(*, q: str = "", species: Optional[Species] = None) -> list[Animal]:
    init_db()
    with session_scope() as session:
        stmt = select(Animal)
        if species is not None:
            stmt = stmt.where(Animal.species == species)
        if q.strip():
            like = f"%{q.strip()}%"
            stmt = stmt.where((Animal.name.like(like)) | (Animal.tag_id.like(like)))
        stmt = stmt.order_by(Animal.updated_at.desc())
        return list(session.exec(stmt).all())


def get_animal(animal_id: int) -> Optional[Animal]:
    init_db()
    with session_scope() as session:
        return session.get(Animal, animal_id)


def create_animal(data: AnimalCreate) -> Animal:
    init_db()
    now = datetime.utcnow()
    animal = Animal(**data.model_dump(), created_at=now, updated_at=now)
    with session_scope() as session:
        if animal.tag_id:
            existing = session.exec(select(Animal).where(Animal.tag_id == animal.tag_id)).first()
            if existing is not None:
                raise ValueError("Tag ID already exists.")
        session.add(animal)
        session.commit()
        session.refresh(animal)
        return animal


def update_animal(animal_id: int, patch: AnimalUpdate) -> Optional[Animal]:
    init_db()
    with session_scope() as session:
        animal = session.get(Animal, animal_id)
        if animal is None:
            return None
        updates = patch.model_dump(exclude_unset=True)
        new_tag = updates.get("tag_id", None)
        if new_tag:
            existing = session.exec(select(Animal).where(Animal.tag_id == new_tag)).first()
            if existing is not None and existing.id != animal_id:
                raise ValueError("Tag ID already exists.")
        for k, v in updates.items():
            setattr(animal, k, v)
        animal.updated_at = datetime.utcnow()
        session.add(animal)
        session.commit()
        session.refresh(animal)
        return animal


def delete_animal(animal_id: int) -> bool:
    init_db()
    with session_scope() as session:
        animal = session.get(Animal, animal_id)
        if animal is None:
            return False
        session.delete(animal)
        session.commit()
        return True

