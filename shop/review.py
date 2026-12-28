"""Отзыв покупателя о товаре."""

from typing import TYPE_CHECKING

from shop.product import Product

if TYPE_CHECKING:
    from shop.user import User


class Review:
    """Отзыв покупателя о товаре."""

    def __init__(self, author: "User", product: Product, rating: int, text: str) -> None:
        self.author = author
        self.product = product
        self._rating = 0
        self.rating = rating
        self.text = text

    @property
    def rating(self) -> int:
        return self._rating

    @rating.setter
    def rating(self, value: int) -> None:
        if not 1 <= value <= 5:
            raise ValueError("Rating must be between 1 and 5")
        self._rating = value

    def is_positive(self) -> bool:
        return self.rating >= 4
