from ui import inventory_ui, issue_ui


def trainer_menu(user) -> None:
    while True:
        print(f"\n===== Тренер ({user.login}) =====")
        print("1. Просмотр инвентаря")
        print("2. Внесение инвентаря в БД")
        print("3. Выдача инвентаря")
        print("0. Выход")
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            inventory_ui.show_inventory(user)
        elif choice == "2":
            inventory_ui.add_inventory_flow(user)
        elif choice == "3":
            issue_ui.issue_flow(user)
        elif choice == "0":
            break
        else:
            print("Неизвестная команда")
