import json
import tempfile
import unittest
from pathlib import Path

from classroom_catalog import (
    Classroom,
    ClassroomCatalog,
    CorruptedFileError,
    InvalidEntityError,
    ItemNotFoundError,
)


def make_classroom(
    item_id="A-101",
    name="Аудитория 101",
    category="lecture",
    year=2015,
    capacity=100,
    building="Главный",
    has_projector=True,
) -> Classroom:
    return Classroom(
        item_id=item_id,
        name=name,
        category=category,
        year=year,
        capacity=capacity,
        building=building,
        has_projector=has_projector,
    )


class TestEntityInvalidBranches(unittest.TestCase):

    def test_invalid_name(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(name="   ")
        with self.assertRaises(InvalidEntityError):
            make_classroom(name=123)

    def test_invalid_category(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(category="  ")
        with self.assertRaises(InvalidEntityError):
            make_classroom(category=123)

    def test_invalid_year_types(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(year=True)
        with self.assertRaises(InvalidEntityError):
            make_classroom(year="2015")

    def test_invalid_capacity_types(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(capacity=True)
        with self.assertRaises(InvalidEntityError):
            make_classroom(capacity=3000)
        with self.assertRaises(InvalidEntityError):
            make_classroom(capacity="100")

    def test_invalid_item_id_type(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(item_id=123)

    def test_invalid_building_type(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(building=123)

    def test_invalid_has_projector(self):
        with self.assertRaises(InvalidEntityError):
            make_classroom(has_projector="yes")

    def test_from_dict_non_dict(self):
        with self.assertRaises(InvalidEntityError):
            Classroom.from_dict("not a dict")

    def test_from_dict_missing_fields(self):
        with self.assertRaises(InvalidEntityError):
            Classroom.from_dict({"item_id": "1"})


class TestCatalogInvalidBranches(unittest.TestCase):
    def test_add_non_classroom(self):
        catalog = ClassroomCatalog()
        with self.assertRaises(InvalidEntityError):
            catalog.add("not a classroom")
        with self.assertRaises(InvalidEntityError):
            catalog.add(None)

    def test_get_non_string(self):
        catalog = ClassroomCatalog()
        with self.assertRaises(ItemNotFoundError):
            catalog.get(123)
        with self.assertRaises(ItemNotFoundError):
            catalog.get(None)

    def test_remove_non_string(self):
        catalog = ClassroomCatalog()
        with self.assertRaises(ItemNotFoundError):
            catalog.remove(123)

    def test_contains_non_string(self):
        catalog = ClassroomCatalog()
        self.assertNotIn(123, catalog)
        self.assertNotIn(None, catalog)

    def test_find_by_category_non_string_and_missing(self):
        catalog = ClassroomCatalog()
        self.assertEqual(catalog.find_by_category(123), [])
        self.assertEqual(catalog.find_by_category(None), [])
        self.assertEqual(catalog.find_by_category("unknown"), [])

    def test_find_by_name_non_string_and_empty(self):
        catalog = ClassroomCatalog()
        self.assertEqual(catalog.find_by_name(None), [])
        self.assertEqual(catalog.find_by_name(123), [])
        self.assertEqual(catalog.find_by_name(""), [])
        self.assertEqual(catalog.find_by_name("   "), [])

    def test_remove_last_item_cleans_category_index(self):
        """Проверяем ветку удаления пустой категории из индекса."""
        catalog = ClassroomCatalog()
        catalog.add(make_classroom(item_id="1", category="lab"))
        catalog.remove("1")
        self.assertEqual(catalog.find_by_category("lab"), [])
        self.assertEqual(catalog._category_index, {})


class TestLoadJsonInvalidBranches(unittest.TestCase):
    def test_missing_file(self):
        catalog = ClassroomCatalog()
        with self.assertRaises(CorruptedFileError):
            catalog.load_from_json("/nonexistent/path/file.json")

    def test_non_dict_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "arr.json"
            path.write_text("[1, 2, 3]", encoding="utf-8")
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)

    def test_missing_format_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "no_ver.json"
            path.write_text(json.dumps({"items": []}), encoding="utf-8")
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)

    def test_version_not_int(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad_ver.json"
            path.write_text(
                json.dumps({"format_version": "1", "items": []}),
                encoding="utf-8",
            )
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)

    def test_version_is_bool(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bool_ver.json"
            path.write_text(
                json.dumps({"format_version": True, "items": []}),
                encoding="utf-8",
            )
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)

    def test_items_not_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad_items.json"
            path.write_text(
                json.dumps({"format_version": 1, "items": {}}),
                encoding="utf-8",
            )
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)

    def test_duplicate_id_in_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dup.json"
            item = make_classroom().to_dict()
            path.write_text(
                json.dumps({"format_version": 1, "items": [item, item]}),
                encoding="utf-8",
            )
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)

    def test_non_dict_element_in_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad_el.json"
            path.write_text(
                json.dumps({"format_version": 1, "items": ["not a dict"]}),
                encoding="utf-8",
            )
            with self.assertRaises(CorruptedFileError):
                ClassroomCatalog().load_from_json(path)


if __name__ == "__main__":
    unittest.main()
