"""Репозиторій для управління даними користувачів."""

from typing import Dict, List

from models.user import User
from models.exceptions import UserNotFoundError, UserAlreadyExistsError


class UserRepository:
    """Забезпечує всі операції доступу до даних сутності User."""

    def __init__(self) -> None:
        self._users: Dict[int, User] = {}
        self._next_id: int = 1

    def add(self, name: str, email: str) -> User:
        """
        Додати нового користувача до репозиторію.
        Викидає UserAlreadyExistsError, якщо електронна адреса вже зайнята.
        """
        if self._email_exists(email):
            raise UserAlreadyExistsError(f"User with email '{email}' already exists.")
        user = User(user_id=self._next_id, name=name, email=email)
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def get_by_id(self, user_id: int) -> User:
        """Отримати користувача за ID. Викидає UserNotFoundError, якщо не знайдено."""
        user = self._users.get(user_id)
        if user is None:
            raise UserNotFoundError(f"User with id={user_id} not found.")
        return user

    def save(self, user: User) -> User:
        """Зберегти зміни в існуючому користувачеві."""
        if user.user_id not in self._users:
            raise UserNotFoundError(f"User with id={user.user_id} not found.")
        self._users[user.user_id] = user
        return user

    def all(self) -> List[User]:
        """Повернути всіх користувачів з репозиторію."""
        return list(self._users.values())

    def _email_exists(self, email: str) -> bool:
        return any(u.email == email for u in self._users.values())
