"""Демонстрация: замена реализации репозитория меняет одну строку.

Интерфейс UsersRepository гарантирует, что у любой реализации есть одинаковый
набор методов (save, get, get_by_username, delete, get_all) с одинаковой
семантикой, поэтому остальной код не знает, какая реализация используется.
"""

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID

USE_SQLITE = False

if USE_SQLITE:
    import sqlite3

    from blog.repositories.users.sqlite import SqliteUsersRepository
    from init_db import create_schema

    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    users_repository: UsersRepository = SqliteUsersRepository(connection)
else:
    users_repository = InMemoryUsersRepository()

first = User.create_from("ivan", "password", Name("Иван", "Иванов"))
second = User.create_from("maria", "password", Name("Мария", "Петрова"))

users_repository.save(first)
users_repository.save(second)

for user in users_repository.get_all():
    print(users_repository.get_by_username(user.username))
