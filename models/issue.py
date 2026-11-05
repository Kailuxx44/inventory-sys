from dataclasses import dataclass


@dataclass
class Issue:
    issue_id: int
    inventory_id: int
    user_id: int
    issued_at: str
    # служебные поля для вывода (берутся из Inventory и User)
    inventory_name: str | None = None
    user_full_name: str | None = None
