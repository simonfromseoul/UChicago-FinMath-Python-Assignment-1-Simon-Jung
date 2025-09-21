from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MarketDataPoint:
    timestamp: datetime
    symbol: str
    price: float


class OrderError(Exception):
    """Raised when an order has invalid fields (e.g., non-positive quantity)."""

    def __init__(self, message: str, field: str | None = None):
        super().__init__(message)
        self.field = field  # this is optional

    def __str__(self) -> str:
        return f"{super().__str__()} [field={self.field}]" if self.field else super().__str__()


class ExecutionError(Exception):
    """Raised when order execution fails (e.g., reject, timeout, venue outage)."""
    pass


class Order:
    def __init__(self, symbol: str, quantity: int, price: float, status: str = "NEW"):
        # Note that 'str' is mutable (can be changed after being created)
        self.symbol = symbol
        self.quantity = quantity
        self.price = price
        self.status = status

    def validate(self) -> None:
        if not self.symbol:
            raise OrderError("Symbol is required.")
        if self.quantity <= 0:
            raise OrderError("Quantity must be positive.")
        if self.price <= 0:
            raise OrderError("Price must be positive.")


