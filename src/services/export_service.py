from dataclasses import asdict, fields
from pathlib import Path

from config import ADMIN_ROLE_ID
from models.inventory import Inventory
from models.user import User
from services.access import require_role
from services.errors import ServiceError
from services.inventory_service import get_all_inventory
from services.serializers import serialize_records


_EXPORT_DIR = Path(__file__).resolve().parents[2] / "out"


def _nest_category(record: dict) -> dict:
    record["category"] = {
        "id": record.pop("category_id"),
        "name": record.pop("category_name"),
    }
    return record


def export_inventory(actor: User) -> tuple[Path, int]:
    """Выгружает единый снимок инвентаря и категорий в четыре файла."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Отчёты доступны только администратору")
    records = [_nest_category(asdict(item)) for item in get_all_inventory()]
    empty_record = _nest_category(dict.fromkeys(field.name for field in fields(Inventory)))
    documents = serialize_records(records, empty_record, "inventory")
    try:
        _EXPORT_DIR.mkdir(exist_ok=True)
        for name, content in documents.items():
            (_EXPORT_DIR / name).write_text(content, encoding="utf-8", newline="")
    except OSError as error:
        raise ServiceError(f"Не удалось записать выгрузку в {_EXPORT_DIR}: {error}") from error
    return _EXPORT_DIR, len(records)
