"""Действия с инвентарём: общие для администратора и тренера."""
from services import category_service, export_service, inventory_service
from ui.console import (ask_default, ask_int, ask_text, ask_yes_no, print_categories,
                        print_inventory, safe)


@safe
def show_inventory(user) -> None:
    print_inventory(inventory_service.get_all_inventory())


@safe
def export_inventory_flow(user) -> None:
    directory, count = export_service.export_inventory(user)
    print(f"Записей выгружено: {count}. Файлы JSON, CSV, XML и YAML: {directory}")


@safe
def add_inventory_flow(user) -> None:
    print("\n--- Внесение инвентаря ---")
    name = ask_text("Название: ")
    number = ask_text("Инвентарный номер: ")
    print_categories(category_service.get_all_categories())
    category_id = ask_int("ID категории: ")
    if category_id is None:
        return
    quantity = ask_int("Количество: ")
    if quantity is None:
        return
    place = ask_text("Место хранения: ")
    note = ask_text("Примечание (можно пропустить): ")
    new_id = inventory_service.add_inventory(
        user, name, number, category_id, quantity, place, note)
    print(f"Инвентарь добавлен (ID {new_id})")


@safe
def edit_inventory_flow(user) -> None:
    print("\n--- Изменение данных инвентаря ---")
    inventory_id = ask_int("ID инвентаря: ")
    if inventory_id is None:
        return
    item = inventory_service.get_inventory(inventory_id)
    print_inventory([item])
    print("Enter — оставить текущее значение")

    name = ask_default("Название", item.name)
    number = ask_default("Инвентарный номер", item.inventory_number)
    print_categories(category_service.get_all_categories())
    try:
        category_id = int(ask_default("ID категории", str(item.category_id)))
        quantity = int(ask_default("Количество", str(item.quantity)))
    except ValueError:
        print("Ошибка: нужно ввести целое число")
        return
    place = ask_default("Место хранения", item.storage_place)
    usable_text = ask_default("Пригоден к использованию (д/н)",
                              "д" if item.is_usable else "н")
    is_usable = usable_text.lower() in ("д", "да", "y", "yes")
    note = ask_default("Примечание", item.note or "")

    inventory_service.update_inventory(
        user, inventory_id, name, number, category_id, quantity, place,
        is_usable, note)
    print("Данные инвентаря обновлены")


@safe
def delete_inventory_flow(user) -> None:
    print("\n--- Удаление инвентаря ---")
    inventory_id = ask_int("ID инвентаря: ")
    if inventory_id is None:
        return
    item = inventory_service.get_inventory(inventory_id)
    print_inventory([item])
    if not ask_yes_no("Удалить этот инвентарь?"):
        print("Удаление отменено")
        return
    inventory_service.delete_inventory(user, inventory_id)
    print("Инвентарь удалён")


@safe
def add_category_flow(user) -> None:
    name = ask_text("Название новой категории: ")
    category_service.add_category(user, name)
    print("Категория добавлена")
