"""Покупатель магазина."""

from typing import TYPE_CHECKING

from shop.product import Product

if TYPE_CHECKING:
    from shop.review import Review


class User:
    """Покупатель магазина."""

    def __init__(self, username: str, email: str) -> None:
        self.username = username
        self._email = ""
        self.email = email

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("Email must contain '@'")
        self._email = value

    def leave_review(self, product: Product, rating: int, text: str) -> "Review":
        from shop.review import Review

        review = Review(self, product, rating, text)
        product.add_review(review)
        return review
