from dataclasses import dataclass
from typing import Any, Dict

from .exceptions import InvalidEntityError


@dataclass(frozen=True)
class Classroom:
    item_id: str
    name: str
    category: str
    year: int
    capacity: int
    building: str
    has_projector: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.item_id, str) or not self.item_id.strip():
            raise InvalidEntityError("item_id должен быть непустой строкой")

        if not isinstance(self.name, str) or not self.name.strip():
            raise InvalidEntityError("name должен быть непустой строкой")

        if not isinstance(self.category, str) or not self.category.strip():
            raise InvalidEntityError("category должен быть непустой строкой")

        if isinstance(self.year, bool) or not isinstance(self.year, int):
            raise InvalidEntityError("year должен быть целым числом")
        if not (1800 <= self.year <= 2100):
            raise InvalidEntityError("year должен быть в диапазоне 1800..2100")

        if isinstance(self.capacity, bool) or not isinstance(self.capacity, int):
            raise InvalidEntityError("capacity должен быть целым числом")
        if self.capacity <= 0 or self.capacity > 2000:
            raise InvalidEntityError("capacity должен быть в диапазоне 1..2000")

        if not isinstance(self.building, str) or not self.building.strip():
            raise InvalidEntityError("building должен быть непустой строкой")

        if not isinstance(self.has_projector, bool):
            raise InvalidEntityError("has_projector должен быть типа bool")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "item_id": self.item_id,
            "name": self.name,
            "category": self.category,
            "year": self.year,
            "capacity": self.capacity,
            "building": self.building,
            "has_projector": self.has_projector,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Classroom":
        if not isinstance(data, dict):
            raise InvalidEntityError("Элемент должен быть JSON-объектом")

        required_fields = {
            "item_id",
            "name",
            "category",
            "year",
            "capacity",
            "building",
            "has_projector",
        }
        missing = required_fields - set(data.keys())
        if missing:
            raise InvalidEntityError(f"Отсутствуют поля: {sorted(missing)}")

        return cls(
            item_id=data["item_id"],
            name=data["name"],
            category=data["category"],
            year=data["year"],
            capacity=data["capacity"],
            building=data["building"],
            has_projector=data["has_projector"],
        )
