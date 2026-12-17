import json
import tempfile
import unittest
from pathlib import Path

from classroom_catalog import (
    Classroom,
    ClassroomCatalog,
    CorruptedFileError,
    DuplicateIdError,
    InvalidEntityError,
    ItemNotFoundError,
    UnsupportedVersionError,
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


class TestClassroomCatalog(unittest.TestCase):
    def test_entity_valid_and_invalid(self):
        c = make_classroom()
        self.assertEqual(c.item_id, "A-101")

        with self.assertRaises(InvalidEntityError):
            make_classroom(item_id="")

        with self.assertRaises(InvalidEntityError):
            make_classroom(capacity=0)

        with self.assertRaises(InvalidEntityError):
            make_classroom(year=1700)

        with self.assertRaises(InvalidEntityError):
            make_classroom(building="   ")

        with self.assertRaises(InvalidEntityError):
            make_classroom(has_projector="yes")

    def test_add_get_remove_and_duplicate(self):
        catalog = ClassroomCatalog()
        c1 = make_classroom(item_id="A-1", name="А-1")
        c2 = make_classroom(item_id="A-2", name="А-2")

        catalog.add(c1)
        catalog.add(c2)

        self.assertEqual(len(catalog), 2)
        self.assertIn("A-1", catalog)
        self.assertEqual(catalog.get("A-1"), c1)

        with self.assertRaises(DuplicateIdError):
            catalog.add(make_classroom(item_id="A-1", name="Дубль"))

        catalog.remove("A-1")
        self.assertNotIn("A-1", catalog)
        self.assertEqual(len(catalog), 1)

        with self.assertRaises(ItemNotFoundError):
            catalog.remove("A-1")

        with self.assertRaises(ItemNotFoundError):
            catalog.get("A-1")

    def test_search_and_immutability(self):
        catalog = ClassroomCatalog()
        catalog.add(make_classroom(item_id="1", name="Физика 101", category="lab"))
        catalog.add(make_classroom(item_id="2", name="Лекционная 202", category="lecture"))
        catalog.add(make_classroom(item_id="3", name="Химия 303", category="lab"))
        res = catalog.find_by_name("фИзИкА")
        self.assertEqual([c.item_id for c in res], ["1"])
        labs = catalog.find_by_category("lab")
        self.assertEqual([c.item_id for c in labs], ["1", "3"])
        labs.clear()
        self.assertEqual(len(catalog.find_by_category("lab")), 2)

    def test_iteration_order_deterministic(self):
        catalog = ClassroomCatalog()
        ids = ["B-2", "A-1", "C-3"]
        for i in ids:
            catalog.add(make_classroom(item_id=i, name=f"Ауд {i}"))

        first_pass = [c.item_id for c in catalog]
        second_pass = [c.item_id for c in catalog]
        self.assertEqual(first_pass, ids)
        self.assertEqual(first_pass, second_pass)

    def test_json_round_trip(self):
        catalog = ClassroomCatalog()
        catalog.add(make_classroom(item_id="1", name="Ауд 1", category="lab"))
        catalog.add(make_classroom(item_id="2", name="Ауд 2", category="lecture"))

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalog.json"
            catalog.save_to_json(path)

            loaded = ClassroomCatalog()
            loaded.load_from_json(path)

            self.assertEqual(len(loaded), 2)
            self.assertEqual(list(loaded), list(catalog))
            self.assertEqual(loaded.find_by_category("lab")[0].name, "Ауд 1")

    def test_corrupted_and_unknown_version_atomicity(self):
        catalog = ClassroomCatalog()
        catalog.add(make_classroom(item_id="ORIG-1", name="Исходная"))
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bad_ver = tmp_path / "bad_ver.json"
            bad_ver.write_text(
                json.dumps({"format_version": 999, "items": []}),
                encoding="utf-8",
            )
            with self.assertRaises(UnsupportedVersionError):
                catalog.load_from_json(bad_ver)
            self.assertEqual([c.item_id for c in catalog], ["ORIG-1"])
            partial_bad = tmp_path / "partial.json"
            partial_bad.write_text(
                json.dumps(
                    {
                        "format_version": 1,
                        "items": [
                            make_classroom(item_id="NEW-1").to_dict(),
                            {
                                "item_id": "NEW-2",
                                "name": "Сломанная",
                                "category": "lab",
                                "year": -5,
                                "capacity": 30,
                                "building": "B",
                                "has_projector": False,
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(CorruptedFileError):
                catalog.load_from_json(partial_bad)
            self.assertEqual(len(catalog), 1)
            self.assertEqual([c.item_id for c in catalog], ["ORIG-1"])
            self.assertNotIn("NEW-1", catalog)
            broken_json = tmp_path / "broken.json"
            broken_json.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(CorruptedFileError):
                catalog.load_from_json(broken_json)
            self.assertEqual([c.item_id for c in catalog], ["ORIG-1"])


if __name__ == "__main__":
    unittest.main()
