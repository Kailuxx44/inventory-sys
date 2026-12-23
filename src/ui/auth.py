"""Авторизация и регистрация пользователей."""
from models.user import User
from services import user_service
from ui.console import ask_int, ask_text, safe


def login() -> User | None:
    login_value = input("Логин: ").strip()
    password_value = input("Пароль: ")

    user = user_service.authenticate(login_value, password_value)
    if not user:
        print("Неверный логин или пароль")
        return None
    return user


@safe
def register_user_flow(actor: User) -> None:
    """Регистрация пользователя (доступна администратору)."""
    print("\n--- Регистрация пользователя ---")
    name = ask_text("Имя: ")
    surname = ask_text("Фамилия: ")
    patronymic = ask_text("Отчество (можно пропустить): ")
    login_value = ask_text("Логин: ")
    password = input("Пароль: ")

    print("\nРоли:")
    for role in user_service.get_roles():
        print(f"  {role.user_role_id}. {role.name}")
    role_id = ask_int("ID роли: ")
    if role_id is None:
        return

    user_service.register_user(actor, name, surname, patronymic, login_value, password, role_id)
    print("Пользователь зарегистрирован")
