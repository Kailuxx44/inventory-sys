from database.database import fetch_all, fetch_one, insert, modify
from models.inventory import Inventory

# Порядок столбцов совпадает с порядком полей модели Inventory
_SELECT = """
    SELECT i.inventoryID, i.name, i.inventoryNumber, i.categoryID,
           i.quantity, i.storagePlace, i.isUsable, i.dateAdded, i.note,
           c.name
    FROM Inventory i
    JOIN Category c ON c.categoryID = i.categoryID
"""


def _map(row) -> Inventory:
    item = Inventory(*row)
    item.is_usable = bool(item.is_usable)  # в SQLite хранится 0 / 1
    return item


def create(name: str, inventory_number: str, category_id: int, quantity: int,
           storage_place: str, is_usable: bool = True,
           note: str | None = None) -> int:
    return insert(
        """INSERT INTO Inventory(name, inventoryNumber, categoryID, quantity,
                                 storagePlace, isUsable, dateAdded, note)
           VALUES (?, ?, ?, ?, ?, ?, datetime('now', 'localtime'), ?)""",
        (name, inventory_number, category_id, quantity, storage_place,
         int(is_usable), note))


def get_by_id(inventory_id: int) -> Inventory | None:
    row = fetch_one(_SELECT + " WHERE i.inventoryID = ?", (inventory_id,))
    return _map(row) if row else None


def get_by_number(inventory_number: str) -> Inventory | None:
    # lower() в SQLite не работает с кириллицей, поэтому сравниваем в Python
    wanted = inventory_number.casefold()
    return next((i for i in get_all()
                 if i.inventory_number.casefold() == wanted), None)


def get_all() -> list[Inventory]:
    return [_map(r) for r in fetch_all(_SELECT + " ORDER BY i.inventoryID")]


def update(inventory_id: int, name: str, inventory_number: str,
           category_id: int, quantity: int, storage_place: str,
           is_usable: bool, note: str | None) -> int:
    return modify(
        """UPDATE Inventory
           SET name = ?, inventoryNumber = ?, categoryID = ?, quantity = ?,
               storagePlace = ?, isUsable = ?, note = ?
           WHERE inventoryID = ?""",
        (name, inventory_number, category_id, quantity, storage_place,
         int(is_usable), note, inventory_id))


def delete(inventory_id: int) -> int:
    return modify("DELETE FROM Inventory WHERE inventoryID = ?",
                  (inventory_id,))
