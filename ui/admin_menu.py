import auth
from services import user_service
from ui import inventory_ui, issue_ui
from ui.console import print_users, safe


@safe
def _show_users(user) -> None:
    print_users(user_service.get_all_users(user))


def _reports_menu(user) -> None:
    while True:
        print("\n--- Отчёты ---")
        print("1. Журнал выдач")
        print("2. Инвентарь: нет в наличии / требует ремонта")
        print("3. Экспорт всего инвентаря в JSON, CSV, XML и YAML")
        print("0. Назад")
        choice = input("Выберите действие: ").strip()
        if choice == "1":
            issue_ui.issue_journal_flow(user)
        elif choice == "2":
            issue_ui.problem_inventory_flow(user)
        elif choice == "3":
            inventory_ui.export_inventory_flow(user)
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")


def admin_menu(user) -> None:
    while True:
        print(f"\n===== Администратор ({user.login}) =====")
        print("1. Просмотр инвентаря")
        print("2. Добавление инвентаря")
        print("3. Изменение данных инвентаря")
        print("4. Удаление инвентаря")
        print("5. Добавление категории")
        print("6. Регистрация пользователя")
        print("7. Список пользователей")
        print("8. Отчёты")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            inventory_ui.show_inventory(user)
        elif choice == "2":
            inventory_ui.add_inventory_flow(user)
        elif choice == "3":
            inventory_ui.edit_inventory_flow(user)
        elif choice == "4":
            inventory_ui.delete_inventory_flow(user)
        elif choice == "5":
            inventory_ui.add_category_flow(user)
        elif choice == "6":
            auth.register_user_flow(user)
        elif choice == "7":
            _show_users(user)
        elif choice == "8":
            _reports_menu(user)
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")
