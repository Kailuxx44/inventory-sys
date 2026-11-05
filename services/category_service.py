from config import ADMIN_ROLE_ID
from models.category import Category
from models.user import User
from repositories import category_repository
from services.access import require_role
from services.errors import ServiceError


def get_all_categories() -> list[Category]:
    return category_repository.get_all()


def add_category(actor: User, name: str) -> int:
    require_role(actor, ADMIN_ROLE_ID,
                 message="Добавлять категории может только администратор")
    name = name.strip()
    if not name:
        raise ServiceError("Название категории не может быть пустым")
    if category_repository.get_by_name(name) is not None:
        raise ServiceError("Такая категория уже существует")
    return category_repository.create(name)
