"""Консольный запуск выгрузки инвентаря без перехода по меню."""

from database.database import init_db
from ui.auth import login
from ui.inventory_ui import export_inventory_flow


def main() -> None:
    init_db()
    user = login()
    if user is not None:
        export_inventory_flow(user)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nЗавершение работы")
