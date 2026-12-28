from blog.exceptions import AuthException, UserNotFoundException
from blog.http.auth.authentication import PasswordAuthentication
from blog.http.request import Request
from blog.repositories.users.interface import UsersRepository
from blog.user import User


class JsonBodyPasswordAuthentication(PasswordAuthentication):
    def __init__(self, users_repository: UsersRepository) -> None:
        self._users_repository = users_repository

    def user(self, request: Request) -> User:
        # HttpException из json_body_string пробрасываем наверх: это ошибка
        # формата запроса (400), а не неудачная аутентификация (401).
        username = request.json_body_string("username")
        password = request.json_body_string("password")

        try:
            user = self._users_repository.get_by_username(username)
        except UserNotFoundException:
            # Одинаковое сообщение, чтобы нельзя было подбором узнать существующие логины
            raise AuthException("Wrong username or password") from None

        if not user.check_password(password):
            raise AuthException("Wrong username or password")

        return user
