"""Домашнее задание к уроку 2: абстрактный PaymentMethod и класс Money."""

from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    """Абстрактный способ оплаты."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def pay(self, amount: float) -> str:
        """Выполняет оплату на указанную сумму."""

    def describe(self) -> str:
        """Возвращает описание способа оплаты."""
        return f"Payment method: {self.name}"


class CardPayment(PaymentMethod):
    """Оплата банковской картой."""

    def __init__(self, card_number: str) -> None:
        super().__init__("card")
        self.card_number = card_number

    def pay(self, amount: float) -> str:
        return f"Paid {amount} RUB by card {self.card_number}"


class CashPayment(PaymentMethod):
    """Оплата наличными."""

    def __init__(self) -> None:
        super().__init__("cash")

    def pay(self, amount: float) -> str:
        return f"Paid {amount} RUB in cash"


class Money:
    """Сумма денег с валютой."""

    def __init__(self, amount: float, currency: str = "RUB") -> None:
        self.amount = amount
        self.currency = currency

    def __str__(self) -> str:
        return f"{self.amount} {self.currency}"

    def __repr__(self) -> str:
        return f"Money(amount={self.amount}, currency='{self.currency}')"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError(f"Cannot add {self.currency} and {other.currency}")
        return Money(self.amount + other.amount, self.currency)


if __name__ == "__main__":
    try:
        PaymentMethod()
    except TypeError as error:
        print(f"Cannot create abstract class: {error}")

    card = CardPayment("1234")
    cash = CashPayment()
    print(card.describe())
    print(card.pay(100))
    print(cash.describe())
    print(cash.pay(100))

    print(str(Money(5)), "|", repr(Money(5)))
    print(Money(5) == Money(5), Money(5) == Money(7), Money(5, "USD") == Money(5))
    print(Money(5) == 5)
    print(Money(5) + Money(7))
    try:
        Money(5) + Money(7, "USD")
    except ValueError as error:
        print(f"ValueError: {error}")
