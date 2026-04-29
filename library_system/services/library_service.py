"""Сервіс бібліотеки, що містить всю основну бізнес-логіку."""

from datetime import datetime
from typing import List

from models.book import Book
from models.user import User
from models.exceptions import (
    BookNotAvailableError,
    BookNotBorrowedByUserError,
)
from repositories.book_repository import BookRepository
from repositories.user_repository import UserRepository
from dto import RegisterUserDTO, IssueBookDTO, ReturnBookDTO


class LibraryService:
    """
    Реалізує основні бізнес-сценарії бібліотечної системи:
      - register_user      : зареєструвати нового члена бібліотеки
      - issue_book         : видати доступну книгу користувачеві
      - return_book        : прийняти повернуту користувачем книгу
      - find_book_by_title : пошук у каталозі за ключовим словом у назві
      - find_book_by_author: пошук у каталозі за ключовим словом в імені автора
    """

    def __init__(
        self,
        book_repo: BookRepository,
        user_repo: UserRepository,
    ) -> None:
        self._book_repo = book_repo
        self._user_repo = user_repo

    # ------------------------------------------------------------------
    # Сценарій 1: Реєстрація нового користувача
    # ------------------------------------------------------------------
    def register_user(self, dto: RegisterUserDTO) -> User:
        """
        Зареєструвати нового члена бібліотеки.

        Бізнес-правила:
        - Ім'я та електронна адреса не можуть бути порожніми.
        - Електронна адреса має бути унікальною (перевіряється репозиторієм).
        """
        if not dto.name.strip():
            raise ValueError("User name must not be empty.")
        if not dto.email.strip():
            raise ValueError("User email must not be empty.")
        return self._user_repo.add(name=dto.name.strip(), email=dto.email.strip())

    # ------------------------------------------------------------------
    # Сценарій 2: Видача книги користувачеві
    # ------------------------------------------------------------------
    def issue_book(self, dto: IssueBookDTO) -> Book:
        """
        Видати книгу користувачеві.

        Бізнес-правила:
        - Книга має існувати (BookNotFoundError викидається репозиторієм).
        - Користувач має існувати (UserNotFoundError викидається репозиторієм).
        - Книга має бути доступною; інакше викидається BookNotAvailableError.
        - Позначити книгу як недоступну та записати, хто її взяв.
        - Додати книгу до списку взятих книг користувача.
        """
        book = self._book_repo.get_by_id(dto.book_id)
        user = self._user_repo.get_by_id(dto.user_id)

        if not book.is_available:
            raise BookNotAvailableError(
                f"Book '{book.title}' (id={book.book_id}) is already borrowed."
            )

        book.is_available = False
        book.borrowed_by = user.user_id
        book.borrowed_at = datetime.now()
        self._book_repo.save(book)

        user.borrowed_book_ids.append(book.book_id)
        self._user_repo.save(user)

        return book

    # ------------------------------------------------------------------
    # Сценарій 3: Повернення книги
    # ------------------------------------------------------------------
    def return_book(self, dto: ReturnBookDTO) -> Book:
        """
        Прийняти повернуту книгу від користувача.

        Бізнес-правила:
        - Книга має існувати.
        - Користувач має існувати.
        - Книга має бути видана саме цьому користувачеві;
          інакше викидається BookNotBorrowedByUserError.
        - Позначити книгу як доступну та очистити метадані видачі.
        - Видалити книгу зі списку взятих книг користувача.
        """
        book = self._book_repo.get_by_id(dto.book_id)
        user = self._user_repo.get_by_id(dto.user_id)

        if book.is_available or book.borrowed_by != user.user_id:
            raise BookNotBorrowedByUserError(
                f"Book '{book.title}' was not borrowed by user '{user.name}'."
            )

        book.is_available = True
        book.borrowed_by = None
        book.borrowed_at = None
        self._book_repo.save(book)

        user.borrowed_book_ids.remove(book.book_id)
        self._user_repo.save(user)

        return book

    # ------------------------------------------------------------------
    # Сценарій 4: Пошук книг
    # ------------------------------------------------------------------
    def find_book_by_title(self, title: str) -> List[Book]:
        """Повернути всі книги, назва яких містить задане ключове слово."""
        return self._book_repo.find_by_title(title)

    def find_book_by_author(self, author: str) -> List[Book]:
        """Повернути всі книги, ім'я автора яких містить задане ключове слово."""
        return self._book_repo.find_by_author(author)
