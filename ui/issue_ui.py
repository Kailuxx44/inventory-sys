from services import inventory_service, issue_service, user_service
from ui.console import ask_int, print_inventory, print_issues, print_users, safe


@safe
def issue_flow(user) -> None:
    print("\n--- Выдача инвентаря ---")
    print_inventory(inventory_service.get_all_inventory())
    inventory_id = ask_int("ID инвентаря: ")
    if inventory_id is None:
        return
    print_users(user_service.get_recipients())
    recipient_id = ask_int("ID пользователя, которому выдаётся: ")
    if recipient_id is None:
        return
    issue_id = issue_service.issue_inventory(user, inventory_id, recipient_id)
    item = inventory_service.get_inventory(inventory_id)
    print(f"Выдача оформлена (№{issue_id}). Осталось «{item.name}»: {item.quantity}")


@safe
def issue_journal_flow(user) -> None:
    print_issues(issue_service.get_issue_journal(user))


@safe
def problem_inventory_flow(user) -> None:
    items = issue_service.get_problem_inventory(user)
    print("\nИнвентарь, которого нет в наличии или который требует ремонта:")
    print_inventory(items)
