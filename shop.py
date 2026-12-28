"""Интернет-магазин: сущности предметной области, состояние и поведение."""


class Product:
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

    def delivery_cost(self) -> float:
        """Стоимость доставки товара."""
        return self.weight * 10

    def add_review(self, review: "Review") -> None:
        self.reviews.append(review)

    def average_rating(self) -> float:
        if not self.reviews:
            return 0.0
        return sum(r.rating for r in self.reviews) / len(self.reviews)

    def describe(self) -> str:
        return f"{self.name}: {self.price} RUB"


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

    def leave_review(self, product: Product, rating: int, text: str) -> Review:
        review = Review(self, product, rating, text)
        product.add_review(review)
        return review


class Cart:
    """Корзина покупателя с товарами."""

    def __init__(self, owner: User) -> None:
        self.owner = owner
        self._items = []

    def add(self, product: Product, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        for _ in range(quantity):
            self._items.append(product)

    def remove(self, product: Product) -> None:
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


class FeedbackForm:
    """Форма обратной связи от покупателя."""

    def __init__(self, author: User) -> None:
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


ivan = User("ivan", "ivan@example.com")
book = HeavyProduct("Book", 500, weight=2.0)
ebook = DigitalProduct("Ebook", 300)

cart = Cart(ivan)
cart.add(book, 2)
cart.add(ebook)
print(cart)
print("Total:", cart.total())
print("Delivery:", cart.delivery_total())

for item in [book, ebook]:
    print(item.describe(), "->", item.delivery_cost())

review = ivan.leave_review(book, 5, "Great book!")
print("Review positive:", review.is_positive(), "| avg rating:", book.average_rating())

form = FeedbackForm(ivan)
form.fill("Love the shop")
print(form.send())
