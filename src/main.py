from config import ADMIN_ROLE_ID, TRAINER_ROLE_ID
from database.database import init_db
from ui import auth
from ui.admin_menu import admin_menu
from ui.trainer_menu import trainer_menu


def open_menu(user) -> None:
    """Открывает меню в зависимости от роли пользователя."""
    if user.user_role == ADMIN_ROLE_ID:
        admin_menu(user)
    elif user.user_role == TRAINER_ROLE_ID:
        trainer_menu(user)
    else:
        print("Для вашей роли меню не предусмотрено")


def main() -> None:
    init_db()
    print("=== Система учёта спортивного инвентаря ===")
    while True:
        print("\n1. Войти")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            user = auth.login()
            if user:
                print(f"Добро пожаловать, {user.full_name} ({user.role_name})")
                open_menu(user)
        elif choice == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестная команда")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nЗавершение работы")
