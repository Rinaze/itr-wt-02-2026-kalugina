"""Товар в каталоге магазина и его наследники."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shop.review import Review


class Product(ABC):
    """Товар в каталоге магазина."""

    def __init__(self, name: str, price: float, weight: float = 0.0) -> None:
        self.name = name
        self.weight = weight
        self._price = 0.0
        self.price = price
        self.reviews = []

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Price must be positive")
        self._price = value

    @abstractmethod
    def delivery_cost(self) -> float:
        """Стоимость доставки товара."""

    def add_review(self, review: "Review") -> None:
        self.reviews.append(review)

    def average_rating(self) -> float:
        if not self.reviews:
            return 0.0
        return sum(r.rating for r in self.reviews) / len(self.reviews)

    def describe(self) -> str:
        return f"{self.name}: {self.price} RUB"


class StandardProduct(Product):
    """Обычный физический товар: доставка по весу."""

    def delivery_cost(self) -> float:
        return self.weight * 10


class DigitalProduct(Product):
    """Цифровой товар: отличается от обычного отсутствием доставки."""

    def __init__(self, name: str, price: float) -> None:
        super().__init__(name, price, weight=0.0)

    def delivery_cost(self) -> float:
        return 0.0

    def describe(self) -> str:
        return f"{self.name} (digital): {self.price} RUB"


class HeavyProduct(Product):
    """Тяжёлый товар: отличается от обычного доставкой по весу."""

    def __init__(self, name: str, price: float, weight: float) -> None:
        super().__init__(name, price, weight=weight)

    def delivery_cost(self) -> float:
        return self.weight * 50
