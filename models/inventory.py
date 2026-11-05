from dataclasses import dataclass


@dataclass
class Inventory:
    inventory_id: int
    name: str
    inventory_number: str
    category_id: int
    quantity: int
    storage_place: str
    is_usable: bool
    date_added: str
    note: str | None
    # служебное поле (берётся из таблицы Category)
    category_name: str | None = None
