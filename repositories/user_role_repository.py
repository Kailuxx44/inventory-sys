from database.database import fetch_all, fetch_one, insert, modify
from models.user_role import UserRole

_SELECT = "SELECT userRoleID, name FROM UserRole"


def _map(row) -> UserRole:
    return UserRole(*row)


def create(name: str) -> int:
    return insert("INSERT INTO UserRole(name) VALUES (?)", (name,))


def get_by_id(user_role_id: int) -> UserRole | None:
    row = fetch_one(_SELECT + " WHERE userRoleID = ?", (user_role_id,))
    return _map(row) if row else None


def get_all() -> list[UserRole]:
    return [_map(r) for r in fetch_all(_SELECT + " ORDER BY userRoleID")]


def update(user_role_id: int, name: str) -> int:
    return modify("UPDATE UserRole SET name = ? WHERE userRoleID = ?",
                  (name, user_role_id))


def delete(user_role_id: int) -> int:
    return modify("DELETE FROM UserRole WHERE userRoleID = ?", (user_role_id,))
