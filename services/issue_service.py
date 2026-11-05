from config import ADMIN_ROLE_ID, TRAINER_ROLE_ID
from models.inventory import Inventory
from models.issue import Issue
from models.user import User
from repositories import inventory_repository, issue_repository, user_repository
from services.access import require_role
from services.errors import ServiceError


def issue_inventory(actor: User, inventory_id: int, user_id: int) -> int:
    """Выдача инвентаря (блок-схема «Выдача инвентаря»). Доступна тренеру."""
    require_role(actor, TRAINER_ROLE_ID,
                 message="Выдавать инвентарь может только тренер")

    if user_repository.get_by_id(user_id) is None:
        raise ServiceError("Пользователь не найден")

    item = inventory_repository.get_by_id(inventory_id)
    if item is None:
        raise ServiceError("Инвентарь не найден")
    if item.quantity <= 0:                       # «Количество инвентаря > 0?»
        raise ServiceError("Инвентарь недоступен")
    if not item.is_usable:                       # «Состояние пригодно?»
        raise ServiceError("Требуется ремонт")

    try:
        # количество − 1 и запись о выдаче: одна транзакция
        return issue_repository.issue_item(inventory_id, user_id)
    except ValueError:
        raise ServiceError("Инвентарь недоступен")


def get_issue_journal(actor: User) -> list[Issue]:
    """Отчёт: журнал выдач (только администратор)."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Отчёты доступны только администратору")
    return issue_repository.get_all()


def get_problem_inventory(actor: User) -> list[Inventory]:
    """Отчёт: инвентарь, которого нет в наличии или который требует ремонта."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Отчёты доступны только администратору")
    return [i for i in inventory_repository.get_all()
            if i.quantity == 0 or not i.is_usable]
