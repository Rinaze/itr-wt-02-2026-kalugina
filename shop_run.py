"""Единая точка запуска примеров интернет-магазина."""

from shop.cart import Cart as ShoppingCart
from shop.feedback import FeedbackForm
from shop.product import DigitalProduct, HeavyProduct, Product, StandardProduct
from shop.user import User

if __name__ == "__main__":
    try:
        Product("Abstract", 100)
    except TypeError as error:
        print(f"Cannot create abstract class: {error}")

    ivan = User("ivan", "ivan@example.com")
    book = HeavyProduct("Book", 500, weight=2.0)
    standard = StandardProduct("Mug", 200, weight=0.5)
    ebook = DigitalProduct("Ebook", 300)

    cart = ShoppingCart(ivan)
    cart.add(book, 2)
    cart.add(ebook)
    print(cart)
    print("Total:", cart.total())
    print("Delivery:", cart.delivery_total())
    print("Len:", len(cart))

    for item in [book, standard, ebook]:
        print(item.describe(), "->", item.delivery_cost())

    review = ivan.leave_review(book, 5, "Great book!")
    print("Review positive:", review.is_positive(), "| avg rating:", book.average_rating())

    form = FeedbackForm(ivan)
    form.fill("Love the shop")
    print(form.send())
