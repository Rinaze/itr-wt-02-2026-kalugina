"""Проверка методов delete и get_all для обеих реализаций репозитория."""

import sqlite3

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def check(repository: UsersRepository) -> None:
    user = User.create_from("check_user", "password", Name("Проверка", "Удаления"))
    repository.save(user)

    assert repository.get_all() == [user]
    assert list(repository.get_all()) is not repository.get_all()

    repository.delete(user.uuid)
    try:
        repository.get(user.uuid)
    except UserNotFoundException as error:
        print(f"delete: get после удаления бросает {error}")
    else:
        raise AssertionError("get не бросил UserNotFoundException")

    try:
        repository.delete(user.uuid)
    except UserNotFoundException as error:
        print(f"delete: повторное удаление бросает {error}")
    else:
        raise AssertionError("повторный delete не бросил UserNotFoundException")


memory_repository = InMemoryUsersRepository()
check(memory_repository)

connection = sqlite3.connect(":memory:")
create_schema(connection)
sqlite_repository = SqliteUsersRepository(connection)
check(sqlite_repository)
print("OK")
