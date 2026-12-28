import json

# Импорт http_server создаёт подключение к blog.sqlite и таблицу маршрутов
# на уровне модуля, поэтому тест не изолирован от файловой базы данных:
# действия, которые ходят в репозиторий, работают с реальной таблицей users.
# Для изоляции стоит вынести создание маршрутов и connection в фабрику
# (например, build_application(repository)), а в тестах подставлять
# InMemoryUsersRepository.
from http_server import application
from tests.http.helpers import make_environ


def call_application(environ: dict) -> tuple[str, dict[str, str], bytes]:
    captured: dict[str, object] = {}

    def start_response(status: str, headers: list[tuple[str, str]]) -> None:
        captured["status"] = status
        captured["headers"] = dict(headers)

    body = b"".join(application(environ, start_response))
    return captured["status"], captured["headers"], body


def test_it_returns_404_for_unknown_route() -> None:
    environ = make_environ("GET", "/nothing")

    status, headers, body = call_application(environ)

    assert status == "404 Not Found"
    assert headers["Content-Type"] == "application/json; charset=utf-8"
    assert json.loads(body) == {
        "success": False,
        "reason": "Route not found: GET /nothing",
    }


def test_it_returns_405_with_allow_header_for_known_path_other_method() -> None:
    environ = make_environ("POST", "/users/show", query="username=ivan")

    status, headers, body = call_application(environ)

    assert status == "405 Method Not Allowed"
    assert headers["Allow"] == "GET"
    assert json.loads(body)["success"] is False
