import logging
from collections.abc import Iterable
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIApplication, WSGIEnvironment

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.auth.login import Login
from blog.http.actions.auth.logout import Logout
from blog.http.actions.posts.create_post import CreatePost
from blog.http.actions.posts.delete_post import DeletePost
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.delete_user import DeleteUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from bootstrap import build_container


def logged_application(application: WSGIApplication, logger: logging.Logger) -> WSGIApplication:
    """Обёртка WSGI-приложения: пишет в лог метод, путь и статус ответа."""

    def wrapper(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
        status_codes: list[str] = []

        def capturing_start_response(
            status: str, headers: list[tuple[str, str]], exc_info: object = None
        ) -> object:
            status_codes.append(status.split(" ", 1)[0])
            return start_response(status, headers, exc_info)  # type: ignore[arg-type]

        response = application(environ, capturing_start_response)  # type: ignore[arg-type]

        yield from response

        method = environ.get("REQUEST_METHOD", "?")
        path = environ.get("PATH_INFO", "?")
        code = status_codes[0] if status_codes else "?"
        logger.info("%s %s %s", method, path, code)

    return wrapper


container = build_container()
logger = container.get(logging.Logger)

routes: dict[str, dict[str, type[Action]]] = {
    "GET": {"/users/show": FindByUsername},
    "POST": {
        "/login": Login,
        "/logout": Logout,
        "/users/create": CreateUser,
        "/posts/create": CreatePost,
    },
    "DELETE": {"/users/delete": DeleteUser, "/posts/delete": DeletePost},
}


def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        logger.warning(str(error))
        return ErrorResponse(str(error)).send(start_response)

    allowed_methods = [m for m, table in routes.items() if path in table]

    if method not in routes or path not in routes[method]:
        if allowed_methods:
            message = f"Method not allowed: {method} {path}"
            logger.info(message)
            return ErrorResponse(
                message,
                status=405,
                headers=[("Allow", ", ".join(allowed_methods))],
            ).send(start_response)
        message = f"Route not found: {method} {path}"
        logger.info(message)
        return ErrorResponse(message, status=404).send(start_response)

    try:
        action = container.get(routes[method][path])
        response = action.handle(request)
    except Exception as error:
        logger.exception("Unhandled error")
        return ErrorResponse(str(error), status=500).send(start_response)

    return response.send(start_response)


if __name__ == "__main__":
    with make_server("0.0.0.0", 8000, logged_application(application, logger)) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()
