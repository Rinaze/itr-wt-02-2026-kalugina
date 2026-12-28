import json
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.http.actions.posts.delete_post import DeletePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.post import Post
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTH = {"Authorization": "Bearer good"}


def make_action() -> tuple[DeletePost, InMemoryPostsRepository, User, Post]:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    other = User.create_from("petr", "secret", Name("Petr", "Petrov"))
    users.save(user)
    users.save(other)
    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + timedelta(days=1)))
    tokens.save(AuthToken("other", other.uuid, datetime.now(UTC) + timedelta(days=1)))
    posts = InMemoryPostsRepository()
    post = Post(UUID.random(), user.uuid, "Title", "Text")
    posts.save(post)
    return DeletePost(posts, BearerTokenAuthentication(tokens, users)), posts, user, post


def test_it_deletes_post_for_author() -> None:
    action, posts, _, post = make_action()

    response = action.handle(
        make_request("DELETE", "/posts/delete", query=f"uuid={post.uuid}", headers=AUTH)
    )

    assert response.status == 200
    assert json.loads(response.body())["success"] is True
    assert post.uuid not in posts.posts


def test_it_returns_403_for_other_user() -> None:
    action, _, _, post = make_action()

    response = action.handle(
        make_request(
            "DELETE",
            "/posts/delete",
            query=f"uuid={post.uuid}",
            headers={"Authorization": "Bearer other"},
        )
    )

    assert response.status == 403


def test_it_returns_401_without_token() -> None:
    action, _, _, post = make_action()

    response = action.handle(make_request("DELETE", "/posts/delete", query=f"uuid={post.uuid}"))

    assert response.status == 401


def test_it_returns_404_for_missing_post() -> None:
    action, _, _, _ = make_action()

    response = action.handle(
        make_request("DELETE", "/posts/delete", query=f"uuid={UUID.random()}", headers=AUTH)
    )

    assert response.status == 404
    assert json.loads(response.body())["reason"].startswith("Post not found")


def test_it_returns_400_for_missing_or_malformed_uuid() -> None:
    action, _, _, _ = make_action()

    no_param = action.handle(make_request("DELETE", "/posts/delete", headers=AUTH))
    bad_param = action.handle(
        make_request("DELETE", "/posts/delete", query="uuid=not-a-uuid", headers=AUTH)
    )

    assert no_param.status == 400
    assert "No such query param" in json.loads(no_param.body())["reason"]
    assert bad_param.status == 400
    assert "Malformed UUID" in json.loads(bad_param.body())["reason"]
