"""Репозиторій для управління даними книг."""

from typing import Dict, List

from models.book import Book
from models.exceptions import BookNotFoundError


class BookRepository:
    """Забезпечує всі операції доступу до даних сутності Book."""

    def __init__(self) -> None:
        self._books: Dict[int, Book] = {}
        self._next_id: int = 1

    def add(self, title: str, author: str, isbn: str) -> Book:
        """Додати нову книгу до репозиторію."""
        book = Book(
            book_id=self._next_id,
            title=title,
            author=author,
            isbn=isbn,
        )
        self._books[self._next_id] = book
        self._next_id += 1
        return book

    def get_by_id(self, book_id: int) -> Book:
        """Отримати книгу за її ID. Викидає BookNotFoundError, якщо не знайдено."""
        book = self._books.get(book_id)
        if book is None:
            raise BookNotFoundError(f"Book with id={book_id} not found.")
        return book

    def find_by_title(self, title: str) -> List[Book]:
        """Знайти всі книги, назва яких містить задану підстрічку (без урахування регістру)."""
        query = title.lower()
        return [b for b in self._books.values() if query in b.title.lower()]

    def find_by_author(self, author: str) -> List[Book]:
        """Знайти всі книги, ім'я автора яких містить задану підстрічку (без урахування регістру)."""
        query = author.lower()
        return [b for b in self._books.values() if query in b.author.lower()]

    def save(self, book: Book) -> Book:
        """Зберегти зміни в існуючій книзі."""
        if book.book_id not in self._books:
            raise BookNotFoundError(f"Book with id={book.book_id} not found.")
        self._books[book.book_id] = book
        return book

    def all(self) -> List[Book]:
        """Повернути всі книги з репозиторію."""
        return list(self._books.values())
