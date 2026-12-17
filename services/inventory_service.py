import csv
import io
import json
import re
from dataclasses import asdict, fields
from pathlib import Path
from xml.etree import ElementTree as ET

from config import ADMIN_ROLE_ID, TRAINER_ROLE_ID
from models.inventory import Inventory
from models.user import User
from repositories import category_repository, inventory_repository, issue_repository
from services.access import require_role
from services.errors import ServiceError


_EXPORT_DIR = Path(__file__).resolve().parents[1] / "out"
_XML_NIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"
_INVALID_XML_TEXT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")
_YAML_ESCAPE = re.compile(r"[\x7f-\x9f\u2028\u2029\ufeff\ufffe\uffff]")


def _nest_category(record: dict) -> dict:
    record["category"] = {
        "id": record.pop("category_id"),
        "name": record.pop("category_name"),
    }
    return record


def _flatten(record: dict, prefix: str = "") -> dict:
    flat = {}
    for key, value in record.items():
        column = f"{prefix}{key}"
        if isinstance(value, dict):
            flat.update(_flatten(value, f"{column}_"))
        else:
            flat[column] = json.dumps(value) if isinstance(value, bool) else value
    return flat


def _csv_text(records: list[dict], columns: list[str]) -> str:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns)
    writer.writeheader()
    writer.writerows(_flatten(record) for record in records)
    return stream.getvalue()


def _append_xml(element: ET.Element, value) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            _append_xml(ET.SubElement(element, key), child)
    elif isinstance(value, list):
        for child in value:
            _append_xml(ET.SubElement(element, "item"), child)
    elif value is None:
        element.set(_XML_NIL, "true")
    else:
        element.text = value if isinstance(value, str) else json.dumps(value)
        if _INVALID_XML_TEXT.search(element.text):
            raise ServiceError("В инвентаре есть символы, недопустимые в XML 1.0")


def _xml_text(records: list[dict]) -> str:
    root = ET.Element("inventory")
    _append_xml(root, records)
    ET.indent(root)
    return ET.tostring(root, encoding="unicode", xml_declaration=True).replace("\r", "&#13;") + "\n"


def _yaml_scalar(value) -> str:
    # Кавычки сохраняют строковый тип значений вроде "null" и дат.
    text = json.dumps(value, ensure_ascii=False, allow_nan=False)
    return _YAML_ESCAPE.sub(lambda match: f"\\u{ord(match[0]):04x}", text)


def _yaml_lines(value, indent: int = 0):
    padding = " " * indent
    if isinstance(value, dict) and value:
        entries = ((_yaml_scalar(key) + ":", child) for key, child in value.items())
    elif isinstance(value, list) and value:
        entries = (("-", child) for child in value)
    else:
        yield padding + _yaml_scalar(value)
        return

    for marker, child in entries:
        if isinstance(child, (dict, list)) and child:
            yield padding + marker
            yield from _yaml_lines(child, indent + 2)
        else:
            yield f"{padding}{marker} {_yaml_scalar(child)}"


def export_inventory(actor: User) -> tuple[Path, int]:
    """Выгружает единый снимок инвентаря и категорий в четыре файла."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Отчёты доступны только администратору")
    records = [_nest_category(asdict(item)) for item in get_all_inventory()]
    empty_record = _nest_category(dict.fromkeys(field.name for field in fields(Inventory)))
    documents = {
        "data.json": json.dumps(records, ensure_ascii=False, indent=2) + "\n",
        "data.csv": _csv_text(records, list(_flatten(empty_record))),
        "data.xml": _xml_text(records),
        "data.yaml": "\n".join(_yaml_lines(records)) + "\n",
    }
    try:
        _EXPORT_DIR.mkdir(exist_ok=True)
        for name, content in documents.items():
            (_EXPORT_DIR / name).write_text(content, encoding="utf-8", newline="")
    except OSError as error:
        raise ServiceError(f"Не удалось записать выгрузку в {_EXPORT_DIR}: {error}") from error
    return _EXPORT_DIR, len(records)


def _check_fields(name: str, inventory_number: str, storage_place: str) -> None:
    """Проверка «Все поля заполнены?» из блок-схемы."""
    if not name.strip():
        raise ServiceError("Название не может быть пустым")
    if not inventory_number.strip():
        raise ServiceError("Инвентарный номер не может быть пустым")
    if not storage_place.strip():
        raise ServiceError("Место хранения не может быть пустым")


def get_all_inventory() -> list[Inventory]:
    return inventory_repository.get_all()


def get_inventory(inventory_id: int) -> Inventory:
    item = inventory_repository.get_by_id(inventory_id)
    if item is None:
        raise ServiceError("Инвентарь не найден")
    return item


def add_inventory(actor: User, name: str, inventory_number: str,
                  category_id: int, quantity: int, storage_place: str,
                  note: str | None = None) -> int:
    """Внесение инвентаря в БД (блок-схема «Внесение инвентаря в базу данных»).

    Доступно администратору («Добавление инвентаря») и тренеру («Внесение инвентаря в БД»).
    """
    require_role(actor, ADMIN_ROLE_ID, TRAINER_ROLE_ID,
                 message="Нет прав на добавление инвентаря")

    _check_fields(name, inventory_number, storage_place)
    if quantity < 1:
        raise ServiceError("Количество должно быть не меньше 1")
    if category_repository.get_by_id(category_id) is None:
        raise ServiceError("Категория не найдена")
    if inventory_repository.get_by_number(inventory_number.strip()) is not None:
        raise ServiceError("Инвентарь с таким инвентарным номером уже существует")

    return inventory_repository.create(
        name.strip(), inventory_number.strip(), category_id, quantity,
        storage_place.strip(), True, (note or "").strip() or None)


def update_inventory(actor: User, inventory_id: int, name: str,
                     inventory_number: str, category_id: int, quantity: int,
                     storage_place: str, is_usable: bool,
                     note: str | None) -> None:
    """Изменение данных инвентаря (только администратор)."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Изменять данные инвентаря может только администратор")

    get_inventory(inventory_id)  # проверка существования
    _check_fields(name, inventory_number, storage_place)
    if quantity < 0:
        raise ServiceError("Количество не может быть отрицательным")
    if category_repository.get_by_id(category_id) is None:
        raise ServiceError("Категория не найдена")
    same_number = inventory_repository.get_by_number(inventory_number.strip())
    if same_number is not None and same_number.inventory_id != inventory_id:
        raise ServiceError("Инвентарь с таким инвентарным номером уже существует")

    inventory_repository.update(
        inventory_id, name.strip(), inventory_number.strip(), category_id,
        quantity, storage_place.strip(), is_usable, (note or "").strip() or None)


def delete_inventory(actor: User, inventory_id: int) -> None:
    """Удаление инвентаря (только администратор)."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Удалять инвентарь может только администратор")

    get_inventory(inventory_id)
    if issue_repository.count_by_inventory(inventory_id) > 0:
        raise ServiceError(
            "Нельзя удалить: по этому инвентарю есть записи о выдаче")
    inventory_repository.delete(inventory_id)
