class CatalogError(Exception):
    """Базовое исключение предметной области каталога."""
    pass


class InvalidEntityError(CatalogError):
    """Некорректная сущность (нарушены инварианты)."""
    pass


class DuplicateIdError(CatalogError):
    """Попытка добавить объект с уже существующим ID."""
    pass


class ItemNotFoundError(CatalogError):
    """Объект с указанным ID не найден в каталоге."""
    pass


class UnsupportedVersionError(CatalogError):
    """Неподдерживаемая версия формата файла."""
    pass


class CorruptedFileError(CatalogError):
    """Повреждённый или невалидный файл JSON."""
    pass
