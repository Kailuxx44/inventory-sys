from database.database import fetch_all, fetch_one, insert, modify
from models.category import Category

_SELECT = "SELECT categoryID, name FROM Category"


def _map(row) -> Category:
    return Category(*row)


def create(name: str) -> int:
    return insert("INSERT INTO Category(name) VALUES (?)", (name,))


def get_by_id(category_id: int) -> Category | None:
    row = fetch_one(_SELECT + " WHERE categoryID = ?", (category_id,))
    return _map(row) if row else None


def get_by_name(name: str) -> Category | None:
    # lower() в SQLite не работает с кириллицей, поэтому сравниваем в Python
    wanted = name.casefold()
    return next((c for c in get_all() if c.name.casefold() == wanted), None)


def get_all() -> list[Category]:
    return [_map(r) for r in fetch_all(_SELECT + " ORDER BY categoryID")]


def update(category_id: int, name: str) -> int:
    return modify("UPDATE Category SET name = ? WHERE categoryID = ?",
                  (name, category_id))


def delete(category_id: int) -> int:
    return modify("DELETE FROM Category WHERE categoryID = ?", (category_id,))
