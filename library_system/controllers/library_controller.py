"""CLI-контролер — точка входу до бібліотечної системи."""

from repositories.book_repository import BookRepository
from repositories.user_repository import UserRepository
from services.library_service import LibraryService
from dto import RegisterUserDTO, IssueBookDTO, ReturnBookDTO
from models.exceptions import (
    BookNotFoundError,
    BookNotAvailableError,
    UserNotFoundError,
    UserAlreadyExistsError,
    BookNotBorrowedByUserError,
)


class LibraryController:
    """
    CLI-контролер, що обробляє взаємодію з користувачем.
    Делегує всю бізнес-логіку до LibraryService.
    Не містить власної бізнес-логіки.
    """

    def __init__(self, service: LibraryService) -> None:
        self._service = service

    def handle_register_user(self, name: str, email: str) -> None:
        try:
            user = self._service.register_user(RegisterUserDTO(name=name, email=email))
            print(f"[OK] Registered: {user}")
        except (UserAlreadyExistsError, ValueError) as exc:
            print(f"[ERROR] {exc}")

    def handle_issue_book(self, book_id: int, user_id: int) -> None:
        try:
            book = self._service.issue_book(IssueBookDTO(book_id=book_id, user_id=user_id))
            print(f"[OK] Issued: {book}")
        except (BookNotFoundError, UserNotFoundError, BookNotAvailableError) as exc:
            print(f"[ERROR] {exc}")

    def handle_return_book(self, book_id: int, user_id: int) -> None:
        try:
            book = self._service.return_book(ReturnBookDTO(book_id=book_id, user_id=user_id))
            print(f"[OK] Returned: {book}")
        except (BookNotFoundError, UserNotFoundError, BookNotBorrowedByUserError) as exc:
            print(f"[ERROR] {exc}")

    def handle_find_by_title(self, title: str) -> None:
        books = self._service.find_book_by_title(title)
        if books:
            for b in books:
                print(f"  {b}")
        else:
            print(f"  No books found for title query: '{title}'")

    def handle_find_by_author(self, author: str) -> None:
        books = self._service.find_book_by_author(author)
        if books:
            for b in books:
                print(f"  {b}")
        else:
            print(f"  No books found for author query: '{author}'")


def main() -> None:
    """Демонстраційний запуск бібліотечної системи через CLI-контролер."""
    book_repo = BookRepository()
    user_repo = UserRepository()
    service = LibraryService(book_repo, user_repo)
    controller = LibraryController(service)

    # Seed some books
    book_repo.add("Clean Code", "Robert Martin", "978-0132350884")
    book_repo.add("The Pragmatic Programmer", "David Thomas", "978-0135957059")
    book_repo.add("Design Patterns", "Gang of Four", "978-0201633610")

    print("=== Register users ===")
    controller.handle_register_user("Alice", "alice@example.com")
    controller.handle_register_user("Bob", "bob@example.com")
    controller.handle_register_user("Alice", "alice@example.com")  # duplicate

    print("\n=== Issue books ===")
    controller.handle_issue_book(book_id=1, user_id=1)
    controller.handle_issue_book(book_id=1, user_id=2)  # already borrowed
    controller.handle_issue_book(book_id=99, user_id=1)  # book not found

    print("\n=== Search books ===")
    controller.handle_find_by_title("code")
    controller.handle_find_by_author("Thomas")

    print("\n=== Return book ===")
    controller.handle_return_book(book_id=1, user_id=1)
    controller.handle_return_book(book_id=1, user_id=2)  # wasn't borrowed by user 2


if __name__ == "__main__":
    main()
