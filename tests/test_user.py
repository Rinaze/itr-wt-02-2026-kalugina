from blog.person.name import Name
from blog.user import User


def make_user() -> User:
    return User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))


def test_it_does_not_store_plain_password() -> None:
    user = make_user()

    assert user.hashed_password != "secret"
    assert user.hashed_password.startswith("scrypt$")


def test_it_checks_password() -> None:
    user = make_user()

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False


def test_it_gives_different_hashes_for_same_password_of_different_users() -> None:
    assert make_user().hashed_password != make_user().hashed_password


def test_it_accepts_legacy_sha256_hash() -> None:
    import hashlib

    user = make_user()
    legacy_hash = hashlib.sha256(f"{user.uuid}secret".encode()).hexdigest()
    legacy_user = User(user.uuid, user.username, legacy_hash, user.name)

    assert legacy_user.check_password("secret") is True
    assert legacy_user.check_password("wrong") is False


def test_it_hides_password_hash_in_repr() -> None:
    user = make_user()

    assert user.hashed_password not in repr(user)
