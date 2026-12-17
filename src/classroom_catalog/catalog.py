import json
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Union

from .exceptions import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidEntityError,
    ItemNotFoundError,
    UnsupportedVersionError,
)
from .models import Classroom
FORMAT_VERSION = 1
class ClassroomCatalog:
    def __init__(self) -> None:
        self._items: Dict[str, Classroom] = {}
        self._category_index: Dict[str, Dict[str, None]] = {}

    def add(self, item: Classroom) -> None:
        if not isinstance(item, Classroom):
            raise InvalidEntityError("В каталог можно добавлять только Classroom")

        if item.item_id in self._items:
            raise DuplicateIdError(f"Объект с ID '{item.item_id}' уже существует")

        self._items[item.item_id] = item
        self._category_index.setdefault(item.category, {})[item.item_id] = None

    def get(self, item_id: str) -> Classroom:
        if not isinstance(item_id, str) or item_id not in self._items:
            raise ItemNotFoundError(f"Объект с ID '{item_id}' не найден")
        return self._items[item_id]

    def remove(self, item_id: str) -> None:
        if not isinstance(item_id, str) or item_id not in self._items:
            raise ItemNotFoundError(f"Объект с ID '{item_id}' не найден")

        item = self._items.pop(item_id)

        cat_bucket = self._category_index.get(item.category)
        if cat_bucket is not None:
            cat_bucket.pop(item_id, None)
            if not cat_bucket:
                del self._category_index[item.category]

    def find_by_category(self, category: str) -> List[Classroom]:
        if not isinstance(category, str):
            return []
        ids = self._category_index.get(category, {})
        return [self._items[item_id] for item_id in ids]

    def find_by_name(self, query: str) -> List[Classroom]:
        if not isinstance(query, str) or not query.strip():
            return []
        q = query.casefold()
        return [
            item
            for item in self._items.values()
            if q in item.name.casefold()
        ]

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Classroom]:
        return iter(self._items.values())

    def __contains__(self, item_id: object) -> bool:
        return isinstance(item_id, str) and item_id in self._items

    def save_to_json(self, path: Union[str, Path]) -> None:
        payload = {
            "format_version": FORMAT_VERSION,
            "items": [item.to_dict() for item in self._items.values()],
        }
        Path(path).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_from_json(self, path: Union[str, Path]) -> None:
        try:
            raw_text = Path(path).read_text(encoding="utf-8")
            data = json.loads(raw_text)
        except (OSError, json.JSONDecodeError) as exc:
            raise CorruptedFileError(f"Не удалось прочитать JSON: {exc}") from exc

        if not isinstance(data, dict):
            raise CorruptedFileError("Корневой элемент JSON должен быть объектом")

        if "format_version" not in data:
            raise CorruptedFileError("Отсутствует поле format_version")

        version = data["format_version"]
        if not isinstance(version, int) or isinstance(version, bool):
            raise CorruptedFileError("format_version должен быть целым числом")

        if version != FORMAT_VERSION:
            raise UnsupportedVersionError(
                f"Неподдерживаемая версия формата: {version}"
            )

        raw_items = data.get("items")
        if not isinstance(raw_items, list):
            raise CorruptedFileError("Поле 'items' должно быть списком")
        
        new_items: Dict[str, Classroom] = {}
        new_category_index: Dict[str, Dict[str, None]] = {}

        for idx, entry in enumerate(raw_items):
            try:
                item = Classroom.from_dict(entry)
            except InvalidEntityError as exc:
                raise CorruptedFileError(
                    f"Ошибка в элементе #{idx}: {exc}"
                ) from exc

            if item.item_id in new_items:
                raise CorruptedFileError(
                    f"Дубликат ID '{item.item_id}' в файле"
                )

            new_items[item.item_id] = item
            new_category_index.setdefault(item.category, {})[item.item_id] = None

        self._items = new_items
        self._category_index = new_category_index
