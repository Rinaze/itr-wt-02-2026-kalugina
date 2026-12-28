"""Корзина покупателя с товарами."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shop.product import Product
    from shop.user import User


class Cart:
    """Корзина покупателя с товарами."""

    def __init__(self, owner: "User") -> None:
        self.owner = owner
        self._items = []

    def add(self, product: "Product", quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        for _ in range(quantity):
            self._items.append(product)

    def remove(self, product: "Product") -> None:
        if product not in self._items:
            raise ValueError("Product is not in the cart")
        self._items.remove(product)

    def total(self) -> float:
        return sum(item.price for item in self._items)

    def delivery_total(self) -> float:
        return sum(item.delivery_cost() for item in self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __str__(self) -> str:
        return f"Cart of {self.owner.username}: {len(self)} items, total {self.total()} RUB"
