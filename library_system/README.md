# Library System — Лабораторна робота 5

## Структура проєкту

```
library_system/
├── models/
│   ├── book.py           # Модель книги
│   ├── user.py           # Модель користувача
│   └── exceptions.py     # Кастомні винятки
├── dto/
│   └── __init__.py       # Data Transfer Objects
├── repositories/
│   ├── book_repository.py
│   └── user_repository.py
├── services/
│   └── library_service.py   # Бізнес-логіка
├── controllers/
│   └── library_controller.py  # CLI-контролер
└── tests/
    ├── conftest.py
    └── test_library_service.py  # 12 юніт-тестів
```

## Бізнес-сценарії

| # | Сценарій | Метод сервісу |
|---|----------|---------------|
| 1 | Реєстрація користувача | `register_user()` |
| 2 | Видача книги читачу | `issue_book()` |
| 3 | Повернення книги | `return_book()` |
| 4 | Пошук книги за назвою / автором | `find_book_by_title()`, `find_book_by_author()` |

## Запуск тестів

```bash
# Встановити pytest (якщо потрібно)
pip install pytest

# Запустити всі тести з детальним виводом
python -m pytest tests/ -v
```

### Приклад виводу тестів

```
============================= test session starts ==============================
collected 12 items

tests/test_library_service.py::test_register_user_success PASSED
tests/test_library_service.py::test_register_user_duplicate_email_raises PASSED
tests/test_library_service.py::test_register_user_empty_name_raises PASSED
tests/test_library_service.py::test_issue_book_success PASSED
tests/test_library_service.py::test_issue_book_already_borrowed_raises PASSED
tests/test_library_service.py::test_issue_book_unknown_user_raises PASSED
tests/test_library_service.py::test_issue_book_unknown_book_raises PASSED
tests/test_library_service.py::test_return_book_success PASSED
tests/test_library_service.py::test_return_book_wrong_user_raises PASSED
tests/test_library_service.py::test_find_book_by_title PASSED
tests/test_library_service.py::test_find_book_by_title_no_match PASSED
tests/test_library_service.py::test_find_book_by_author PASSED

============================== 12 passed in 0.06s ==============================
```

## Запуск демо-контролера

```bash
PYTHONPATH=. python controllers/library_controller.py
```

## Перевірка стилю коду

```bash
pip install flake8
flake8 . --max-line-length=100 --exclude=__pycache__
# Очікуваний результат: 0 попереджень
```
