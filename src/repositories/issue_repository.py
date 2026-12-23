from database.database import fetch_all, fetch_one, get_connection, insert, modify
from models.issue import Issue

# Порядок столбцов совпадает с порядком полей модели Issue
_SELECT = """
    SELECT s.issueID, s.inventoryID, s.userID, s.issuedAt,
           i.name, u.surname || ' ' || u.name
    FROM Issue s
    JOIN Inventory i ON i.inventoryID = s.inventoryID
    JOIN User u ON u.userID = s.userID
"""


def _map(row) -> Issue:
    return Issue(*row)


def create(inventory_id: int, user_id: int) -> int:
    return insert(
        """INSERT INTO Issue(inventoryID, userID, issuedAt)
           VALUES (?, ?, datetime('now', 'localtime'))""",
        (inventory_id, user_id))


def get_by_id(issue_id: int) -> Issue | None:
    row = fetch_one(_SELECT + " WHERE s.issueID = ?", (issue_id,))
    return _map(row) if row else None


def get_all() -> list[Issue]:
    rows = fetch_all(_SELECT + " ORDER BY s.issuedAt DESC, s.issueID DESC")
    return [_map(r) for r in rows]


def get_by_user(user_id: int) -> list[Issue]:
    rows = fetch_all(_SELECT + " WHERE s.userID = ? ORDER BY s.issuedAt DESC",
                     (user_id,))
    return [_map(r) for r in rows]


def count_by_inventory(inventory_id: int) -> int:
    return fetch_one("SELECT COUNT(*) FROM Issue WHERE inventoryID = ?",
                     (inventory_id,))[0]


def count_by_user(user_id: int) -> int:
    return fetch_one("SELECT COUNT(*) FROM Issue WHERE userID = ?",
                     (user_id,))[0]


def update(issue_id: int, inventory_id: int, user_id: int) -> int:
    return modify(
        "UPDATE Issue SET inventoryID = ?, userID = ? WHERE issueID = ?",
        (inventory_id, user_id, issue_id))


def delete(issue_id: int) -> int:
    return modify("DELETE FROM Issue WHERE issueID = ?", (issue_id,))


def issue_item(inventory_id: int, user_id: int) -> int:
    """Выдача: уменьшение количества на 1 и запись в Issue ОДНОЙ транзакцией.

    Если хотя бы один шаг не удался, откатываются оба.
    """
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """UPDATE Inventory SET quantity = quantity - 1
               WHERE inventoryID = ? AND quantity > 0""",
            (inventory_id,))
        if cur.rowcount != 1:
            raise ValueError("нет доступных единиц инвентаря")
        cur.execute(
            """INSERT INTO Issue(inventoryID, userID, issuedAt)
               VALUES (?, ?, datetime('now', 'localtime'))""",
            (inventory_id, user_id))
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
