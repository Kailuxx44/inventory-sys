from database.database import init_db, get_connection
from models.user import User

init_db()
conn = get_connection()
row = conn.execute(
    "SELECT userID, name, surname, patronymic, login, passwordHash, userRole "
    "FROM User WHERE userID = 1"
).fetchone()
print(User(*row).full_name)