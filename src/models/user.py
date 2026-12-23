from dataclasses import dataclass


@dataclass
class User:
    user_id: int
    name: str
    surname: str
    patronymic: str | None
    login: str
    password_hash: str
    user_role: int
    # служебное поле (в таблице User его нет, берётся из UserRole)
    role_name: str | None = None

    @property
    def full_name(self) -> str:
        parts = (self.surname, self.name, self.patronymic)
        return " ".join(p for p in parts if p)
