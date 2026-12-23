from database.database import fetch_all, fetch_one, insert, modify
from models.user import User

# Порядок столбцов совпадает с порядком полей модели User
_SELECT = """
    SELECT u.userID, u.name, u.surname, u.patronymic, u.login,
           u.passwordHash, u.userRole, r.name
    FROM User u
    JOIN UserRole r ON r.userRoleID = u.userRole
"""


def _map(row) -> User:
    return User(*row)


def create(name: str, surname: str, patronymic: str | None, login: str,
           password_hash: str, user_role: int) -> int:
    return insert(
        """INSERT INTO User(name, surname, patronymic, login, passwordHash, userRole)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (name, surname, patronymic, login, password_hash, user_role))


def get_by_id(user_id: int) -> User | None:
    row = fetch_one(_SELECT + " WHERE u.userID = ?", (user_id,))
    return _map(row) if row else None


def get_by_login(login: str) -> User | None:
    # lower() в SQLite не работает с кириллицей, поэтому сравниваем в Python
    wanted = login.casefold()
    return next((u for u in get_all() if u.login.casefold() == wanted), None)


def get_all() -> list[User]:
    return [_map(r) for r in fetch_all(_SELECT + " ORDER BY u.userID")]


def update(user_id: int, name: str, surname: str, patronymic: str | None,
           login: str, user_role: int) -> int:
    return modify(
        """UPDATE User
           SET name = ?, surname = ?, patronymic = ?, login = ?, userRole = ?
           WHERE userID = ?""",
        (name, surname, patronymic, login, user_role, user_id))


def update_password(user_id: int, password_hash: str) -> int:
    return modify("UPDATE User SET passwordHash = ? WHERE userID = ?",
                  (password_hash, user_id))


def delete(user_id: int) -> int:
    return modify("DELETE FROM User WHERE userID = ?", (user_id,))
