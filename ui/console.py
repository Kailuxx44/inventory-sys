"""Вспомогательные функции консольного интерфейса: ввод, вывод таблиц, обработка ошибок."""
import sqlite3
from functools import wraps

from services.errors import ServiceError


def safe(func):
    """Показывает ошибки бизнес-логики и БД пользователю, не завершая программу."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ServiceError as e:
            print(f"Ошибка: {e}")
        except sqlite3.Error as e:
            print(f"Ошибка базы данных: {e}")
    return wrapper


def ask_text(prompt: str) -> str:
    return input(prompt).strip()


def ask_int(prompt: str) -> int | None:
    value = input(prompt).strip()
    try:
        return int(value)
    except ValueError:
        print("Ошибка: нужно ввести целое число")
        return None


def ask_default(prompt: str, current: str) -> str:
    value = input(f"{prompt} [{current}]: ").strip()
    return value or current


def ask_yes_no(prompt: str) -> bool:
    return input(f"{prompt} (д/н): ").strip().lower() in ("д", "да", "y", "yes")


def _cut(value, width: int) -> str:
    text = "" if value is None else str(value)
    return (text[:width - 1] + "…") if len(text) > width else text.ljust(width)


def print_inventory(items) -> None:
    if not items:
        print("Инвентарь не найден")
        return
    print(f"\n{'ID':<4}{'Название':<26}{'Номер':<10}{'Категория':<12}"
          f"{'Кол-во':<8}{'Место':<14}{'Состояние'}")
    print("-" * 86)
    for i in items:
        state = "пригоден" if i.is_usable else "требуется ремонт"
        print(f"{i.inventory_id:<4}{_cut(i.name, 26)}{_cut(i.inventory_number, 10)}"
              f"{_cut(i.category_name, 12)}{i.quantity:<8}"
              f"{_cut(i.storage_place, 14)}{state}")


def print_categories(categories) -> None:
    print("\nКатегории:")
    for c in categories:
        print(f"  {c.category_id}. {c.name}")


def print_users(users) -> None:
    print(f"\n{'ID':<4}{'ФИО':<34}{'Логин':<14}{'Роль'}")
    print("-" * 66)
    for u in users:
        print(f"{u.user_id:<4}{_cut(u.full_name, 34)}{_cut(u.login, 14)}{u.role_name}")


def print_issues(issues) -> None:
    if not issues:
        print("Записей о выдаче нет")
        return
    print(f"\n{'№':<4}{'Дата и время':<21}{'Инвентарь':<26}{'Кому выдан'}")
    print("-" * 70)
    for s in issues:
        print(f"{s.issue_id:<4}{_cut(s.issued_at, 21)}"
              f"{_cut(s.inventory_name, 26)}{s.user_full_name}")
