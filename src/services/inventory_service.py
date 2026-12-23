from config import ADMIN_ROLE_ID, TRAINER_ROLE_ID
from models.inventory import Inventory
from models.user import User
from repositories import category_repository, inventory_repository, issue_repository
from services.access import require_role
from services.errors import ServiceError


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
