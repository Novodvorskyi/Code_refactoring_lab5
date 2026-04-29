"""Власні винятки для бібліотечної системи."""


class BookNotFoundError(Exception):
    """Виникає, коли запитувана книга не існує."""


class BookNotAvailableError(Exception):
    """Виникає при спробі взяти книгу, яка вже видана."""


class UserNotFoundError(Exception):
    """Виникає, коли запитуваний користувач не існує."""


class UserAlreadyExistsError(Exception):
    """Виникає при реєстрації користувача з вже зайнятою електронною адресою."""


class BookNotBorrowedByUserError(Exception):
    """Виникає, коли користувач намагається повернути книгу, яку він не брав."""
