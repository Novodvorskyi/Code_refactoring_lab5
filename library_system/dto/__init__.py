"""Об'єкти передачі даних (DTO) для бібліотечної системи."""

from dataclasses import dataclass


@dataclass
class RegisterUserDTO:
    """DTO для реєстрації нового користувача."""

    name: str
    email: str


@dataclass
class IssueBookDTO:
    """DTO для видачі книги користувачеві."""

    book_id: int
    user_id: int


@dataclass
class ReturnBookDTO:
    """DTO для повернення книги."""

    book_id: int
    user_id: int
