"""Форма обратной связи от покупателя."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shop.user import User


class FeedbackForm:
    """Форма обратной связи от покупателя."""

    def __init__(self, author: "User") -> None:
        self.author = author
        self.message = ""
        self._sent = False

    @property
    def sent(self) -> bool:
        return self._sent

    def fill(self, message: str) -> None:
        if not message.strip():
            raise ValueError("Message must not be empty")
        self.message = message

    def send(self) -> str:
        if not self.message:
            raise ValueError("Message must be filled before sending")
        self._sent = True
        return f"Feedback from {self.author.username}: {self.message}"
