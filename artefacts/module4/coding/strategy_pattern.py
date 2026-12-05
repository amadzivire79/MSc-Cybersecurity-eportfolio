from abc import ABC, abstractmethod


class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount):
        pass


class CreditCardPayment(PaymentStrategy):
    def pay(self, amount):
        return f"Credit card payment: £{amount:.2f}"


class PayPalPayment(PaymentStrategy):
    def pay(self, amount):
        return f"PayPal payment: £{amount:.2f}"


class PaymentProcessor:
    def __init__(self, strategy):
        self.strategy = strategy

    def set_strategy(self, strategy):
        self.strategy = strategy

    def process_payment(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")

        return self.strategy.pay(amount)


processor = PaymentProcessor(CreditCardPayment())
print(processor.process_payment(100))

processor.set_strategy(PayPalPayment())
print(processor.process_payment(150))







