import io
import json
from typing import Any
from wsgiref.util import setup_testing_defaults

from blog.http.request import Request


def make_environ(
    method: str = "GET",
    path: str = "/",
    query: str = "",
    body: object = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    if body is None:
        raw = b""
    elif isinstance(body, bytes):
        raw = body
    else:
        raw = json.dumps(body).encode()

    environ: dict[str, Any] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": query,
        "CONTENT_LENGTH": str(len(raw)),
        "wsgi.input": io.BytesIO(raw),
    }
    for name, value in (headers or {}).items():
        environ["HTTP_" + name.upper().replace("-", "_")] = value

    setup_testing_defaults(environ)
    return environ


def make_request(
    method: str = "GET",
    path: str = "/",
    query: str = "",
    body: object = None,
    headers: dict[str, str] | None = None,
) -> Request:
    return Request(make_environ(method, path, query, body, headers))
