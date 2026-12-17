## Лабароторная лаба № 3

# Запуск

Создаем вертуалку
python3 -m venv .venv
source .venv/bin/activate

# Запуск кода
Для его запуска нужно создать питоновский файл для примера demo.py
from classroom_catalog import Classroom, ClassroomCatalog

catalog = ClassroomCatalog()
catalog.add(Classroom(
    item_id="A-101",
    name="Лекционная 101",
    category="lecture",
    year=2015,
    capacity=120,
    building="Главный",
    has_projector=True,
))
catalog.add(Classroom(
    item_id="B-202",
    name="Лаборатория физики",
    category="lab",
    year=2019,
    capacity=30,
    building="Лабораторный",
    has_projector=True,
))
catalog.add(Classroom(
    item_id="C-303",
    name="Семинарская 303",
    category="seminar",
    year=2021,
    capacity=25,
    building="Гуманитарный",
    has_projector=False,
))
print("Все аудитории:")
for room in catalog:
    print(" ", room)
print("\nПоиск по имени (без учёта регистра) 'ФИЗИК':")
print(catalog.find_by_name("ФИЗИК"))
print("\nПоиск по категории 'lab':")
print(catalog.find_by_category("lab"))
catalog.save_to_json("catalog.json")
print("\nСохранено в catalog.json")
loaded = ClassroomCatalog()
loaded.load_from_json("catalog.json")
print("Загружено аудиторий:", len(loaded))

И сам запуск кода будет таков
python demo,py


# Запуск тестов
python -m pytest --cov=classroom_catalog --cov-report=term-missing tests/