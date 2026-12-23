from models.user import User
from services.errors import ServiceError


def require_role(actor: User | None, *role_ids: int, message: str) -> None:
    """Проверка прав: действие доступно только пользователям с указанными ролями."""
    if actor is None or actor.user_role not in role_ids:
        raise ServiceError(message)
