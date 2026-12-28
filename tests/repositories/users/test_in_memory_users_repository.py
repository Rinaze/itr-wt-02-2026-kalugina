import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str = "ivan") -> User:
    return User.create_from(username, "password", Name("ivan", "ivanov"))


def test_it_saves_and_returns_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user()

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_finds_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("petr")

    repository.save(user)

    assert repository.get_by_username("petr") == user


def test_it_throws_an_exception_when_user_not_found() -> None:
    repository = InMemoryUsersRepository()

    # Текст сообщения "User not found: nobody" не содержит регулярных
    # метасимволов, поэтому в match его можно не экранировать.
    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")


def test_it_deletes_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user()

    repository.save(user)
    repository.delete(user.uuid)

    with pytest.raises(UserNotFoundException, match=f"User not found: {user.uuid}"):
        repository.get(user.uuid)


def test_it_throws_an_exception_when_deleting_missing_user() -> None:
    repository = InMemoryUsersRepository()
    missing_uuid = UUID.random()

    with pytest.raises(UserNotFoundException, match=f"User not found: {missing_uuid}"):
        repository.delete(missing_uuid)


def test_it_returns_all_saved_users() -> None:
    repository = InMemoryUsersRepository()
    first = make_user("ivan")
    second = make_user("petr")

    repository.save(first)
    repository.save(second)

    assert repository.get_all() == [first, second]
