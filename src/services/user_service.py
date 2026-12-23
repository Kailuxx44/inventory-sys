from config import ADMIN_ROLE_ID
from models.user import User
from models.user_role import UserRole
from repositories import user_repository, user_role_repository
from services.access import require_role
from services.errors import ServiceError
from services.security import hash_password, verify_password

MIN_PASSWORD_LENGTH = 4


def authenticate(login: str, password: str) -> User | None:
    """Вход в систему: возвращает пользователя или None."""
    user = user_repository.get_by_login(login.strip())
    if user and verify_password(password, user.password_hash):
        return user
    return None


def register_user(actor: User, name: str, surname: str, patronymic: str | None,
                  login: str, password: str, role_id: int) -> int:
    """Регистрация нового пользователя (только администратор)."""
    require_role(actor, ADMIN_ROLE_ID,
                 message="Регистрировать пользователей может только администратор")

    name, surname, login = name.strip(), surname.strip(), login.strip()
    patronymic = (patronymic or "").strip() or None

    if not name:
        raise ServiceError("Имя не может быть пустым")
    if not surname:
        raise ServiceError("Фамилия не может быть пустой")
    if not login:
        raise ServiceError("Логин не может быть пустым")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ServiceError(
            f"Пароль должен содержать не менее {MIN_PASSWORD_LENGTH} символов")
    if user_role_repository.get_by_id(role_id) is None:
        raise ServiceError("Роль не найдена")
    if user_repository.get_by_login(login) is not None:
        raise ServiceError("Пользователь с таким логином уже существует")

    return user_repository.create(name, surname, patronymic, login,
                                  hash_password(password), role_id)


def get_all_users(actor: User) -> list[User]:
    require_role(actor, ADMIN_ROLE_ID,
                 message="Список пользователей доступен только администратору")
    return user_repository.get_all()


def get_recipients() -> list[User]:
    """Пользователи, которым можно выдать инвентарь (для выбора при выдаче)."""
    return user_repository.get_all()


def get_roles() -> list[UserRole]:
    return user_role_repository.get_all()
