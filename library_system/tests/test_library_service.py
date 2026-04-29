"""Unit tests for LibraryService — covers positive and negative scenarios."""

import pytest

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


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def service():
    """Create a fresh LibraryService with empty repositories for each test."""
    return LibraryService(BookRepository(), UserRepository())


@pytest.fixture
def seeded_service():
    """LibraryService pre-populated with one book and one user."""
    book_repo = BookRepository()
    user_repo = UserRepository()
    book_repo.add("Clean Code", "Robert Martin", "978-0132350884")
    svc = LibraryService(book_repo, user_repo)
    svc.register_user(RegisterUserDTO(name="Alice", email="alice@example.com"))
    return svc


# ---------------------------------------------------------------------------
# Test 1: Successful user registration
# ---------------------------------------------------------------------------

def test_register_user_success(service):
    user = service.register_user(RegisterUserDTO(name="Bob", email="bob@test.com"))
    assert user.user_id == 1
    assert user.name == "Bob"
    assert user.email == "bob@test.com"
    assert user.borrowed_book_ids == []


# ---------------------------------------------------------------------------
# Test 2: Duplicate email raises UserAlreadyExistsError
# ---------------------------------------------------------------------------

def test_register_user_duplicate_email_raises(service):
    service.register_user(RegisterUserDTO(name="Alice", email="alice@test.com"))
    with pytest.raises(UserAlreadyExistsError):
        service.register_user(RegisterUserDTO(name="Alice2", email="alice@test.com"))


# ---------------------------------------------------------------------------
# Test 3: Register user with empty name raises ValueError
# ---------------------------------------------------------------------------

def test_register_user_empty_name_raises(service):
    with pytest.raises(ValueError, match="name"):
        service.register_user(RegisterUserDTO(name="  ", email="x@test.com"))


# ---------------------------------------------------------------------------
# Test 4: Successful book issue
# ---------------------------------------------------------------------------

def test_issue_book_success(seeded_service):
    book = seeded_service.issue_book(IssueBookDTO(book_id=1, user_id=1))
    assert not book.is_available
    assert book.borrowed_by == 1
    assert book.borrowed_at is not None
    # User's borrowed list updated
    user = seeded_service._user_repo.get_by_id(1)
    assert 1 in user.borrowed_book_ids


# ---------------------------------------------------------------------------
# Test 5: Issue an already-borrowed book raises BookNotAvailableError
# ---------------------------------------------------------------------------

def test_issue_book_already_borrowed_raises(seeded_service):
    seeded_service._user_repo.add("Bob", "bob@test.com")  # user_id=2
    seeded_service.issue_book(IssueBookDTO(book_id=1, user_id=1))
    with pytest.raises(BookNotAvailableError):
        seeded_service.issue_book(IssueBookDTO(book_id=1, user_id=2))


# ---------------------------------------------------------------------------
# Test 6: Issue book to non-existent user raises UserNotFoundError
# ---------------------------------------------------------------------------

def test_issue_book_unknown_user_raises(seeded_service):
    with pytest.raises(UserNotFoundError):
        seeded_service.issue_book(IssueBookDTO(book_id=1, user_id=999))


# ---------------------------------------------------------------------------
# Test 7: Issue non-existent book raises BookNotFoundError
# ---------------------------------------------------------------------------

def test_issue_book_unknown_book_raises(seeded_service):
    with pytest.raises(BookNotFoundError):
        seeded_service.issue_book(IssueBookDTO(book_id=999, user_id=1))


# ---------------------------------------------------------------------------
# Test 8: Successful book return
# ---------------------------------------------------------------------------

def test_return_book_success(seeded_service):
    seeded_service.issue_book(IssueBookDTO(book_id=1, user_id=1))
    book = seeded_service.return_book(ReturnBookDTO(book_id=1, user_id=1))
    assert book.is_available
    assert book.borrowed_by is None
    assert book.borrowed_at is None
    user = seeded_service._user_repo.get_by_id(1)
    assert 1 not in user.borrowed_book_ids


# ---------------------------------------------------------------------------
# Test 9: Return book not borrowed by this user raises BookNotBorrowedByUserError
# ---------------------------------------------------------------------------

def test_return_book_wrong_user_raises(seeded_service):
    seeded_service._user_repo.add("Bob", "bob@test.com")  # user_id=2
    seeded_service.issue_book(IssueBookDTO(book_id=1, user_id=1))
    with pytest.raises(BookNotBorrowedByUserError):
        seeded_service.return_book(ReturnBookDTO(book_id=1, user_id=2))


# ---------------------------------------------------------------------------
# Test 10: Find book by title (case-insensitive)
# ---------------------------------------------------------------------------

def test_find_book_by_title(seeded_service):
    results = seeded_service.find_book_by_title("clean")
    assert len(results) == 1
    assert results[0].title == "Clean Code"


# ---------------------------------------------------------------------------
# Test 11: Find book by title returns empty list when no match
# ---------------------------------------------------------------------------

def test_find_book_by_title_no_match(seeded_service):
    results = seeded_service.find_book_by_title("nonexistent xyz")
    assert results == []


# ---------------------------------------------------------------------------
# Test 12: Find book by author
# ---------------------------------------------------------------------------

def test_find_book_by_author(seeded_service):
    results = seeded_service.find_book_by_author("martin")
    assert len(results) == 1
    assert results[0].author == "Robert Martin"
