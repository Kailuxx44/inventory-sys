import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "inventory.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_connection() -> sqlite3.Connection:
    """Возвращает подключение к БД с включёнными внешними ключами."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(force: bool = False) -> None:
    """Создаёт базу из schema.sql, если файла БД ещё нет (или force=True)."""
    if DB_PATH.exists() and not force:
        return
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()


# --- Вспомогательные функции: открыть соединение, выполнить запрос, закрыть ---

def fetch_one(sql: str, params: tuple = ()):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    row = cur.fetchone()
    conn.close()
    return row


def fetch_all(sql: str, params: tuple = ()) -> list:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return rows


def insert(sql: str, params: tuple = ()) -> int:
    """INSERT. Возвращает id новой записи."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def modify(sql: str, params: tuple = ()) -> int:
    """UPDATE / DELETE. Возвращает количество изменённых строк."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    count = cur.rowcount
    conn.close()
    return count
